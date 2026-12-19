"""Coletor diario do PS Plus.

Baixa os catalogos (Extra e Classicos pela loja, mensais pelo feed do site),
compara com o estado do dia anterior e grava:

  <saida>/estado/<regiao>.json        catalogo atual, com a data de entrada de cada jogo
  <saida>/historico/<data>-<regiao>.json   o que entrou e o que saiu nesse dia
  <saida>/publico/<regiao>.json       indice por App ID da Steam (se houver mapa-steam.json)

Se alguma lista vier vazia ou encolher demais, nao grava nada e sai com erro 1.
Assim o GitHub Pages continua servindo o ultimo arquivo bom.

uso: python3 coletor.py <pasta de saida> [regioes separadas por virgula]
"""
import json
import sys
import time
import urllib.parse
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

GRAPHQL = "https://web.np.playstation.com/api/graphql/v1/op"
HASH_GRID = "4ce7d410a4db2c8b635a48c1dcec375906ff63b19dadd87e073f8fd0c0481d35"
FEED = "https://www.playstation.com/bin/imagic/gameslist"

CATEGORIAS = {
    "extra": "3a7006fe-e26f-49fe-87e5-4473d7ed0fb2",
    "classicos": "8056ad23-7f30-485c-a628-b99f9d5aec5d",
}
# O feed mensal nao existe para pt-br; a lista e a mesma nas regioes testadas.
LOCALE_FEED = {"pt-BR": "en-us", "en-US": "en-us"}

MINIMO = {"extra": 100, "classicos": 50, "mensal": 1}
QUEDA_MAXIMA = 0.10  # mais de 10% a menos que ontem bloqueia a publicacao
UA = "ps-plus-steam-coletor/0.1"


class PublicacaoBloqueada(RuntimeError):
    pass


def _get_json(url, headers=None):
    ultimo = None
    for tentativa in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, **(headers or {})})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception as e:  # rede, 5xx, JSON quebrado
            ultimo = e
            time.sleep(3 * (tentativa + 1))
    raise RuntimeError(f"falhou depois de 4 tentativas: {url[:120]}: {ultimo}")


def grade(locale, categoria, offset, size=100):
    vars_ = {"id": categoria, "pageArgs": {"size": size, "offset": offset},
             "sortBy": {"name": "productReleaseDate", "isAscending": False},
             "filterBy": [], "facetOptions": []}
    ext = {"persistedQuery": {"version": 1, "sha256Hash": HASH_GRID}}
    url = GRAPHQL + "?" + urllib.parse.urlencode({
        "operationName": "categoryGridRetrieve",
        "variables": json.dumps(vars_), "extensions": json.dumps(ext)})
    d = _get_json(url, {"x-psn-store-locale-override": locale, "content-type": "application/json"})
    # A loja as vezes responde 200 com erro dentro do corpo.
    if d.get("errors"):
        raise RuntimeError(f"loja devolveu erro: {json.dumps(d['errors'])[:300]}")
    g = (d.get("data") or {}).get("categoryGridRetrieve")
    if not g:
        raise RuntimeError("resposta sem categoryGridRetrieve (hash mudou?)")
    return g


def baixar_categoria(locale, nivel):
    itens, offset = [], 0
    while True:
        g = grade(locale, CATEGORIAS[nivel], offset)
        pagina = g.get("products") or g.get("concepts") or []
        for p in pagina:
            itens.append({
                "titleId": p.get("npTitleId") or p["id"].split("-")[1],
                "productId": p["id"],
                "nome": p["name"].strip(),
                "plataformas": p.get("platforms") or [],
                "nivel": nivel,
                "rotuloLoja": (p.get("price") or {}).get("upsellText"),
            })
        if g["pageInfo"]["isLast"] or not pagina:
            return itens
        offset += len(pagina)
        time.sleep(1)


def baixar_mensais(locale):
    loc = LOCALE_FEED.get(locale, locale.lower())
    url = f"{FEED}?locale={loc}&categoryList=plus-monthly-games-list"
    itens = []
    for bloco in _get_json(url):
        for g in bloco.get("games", []):
            itens.append({
                "titleId": g["productId"].split("-")[1],
                "productId": g["productId"],
                "nome": (g.get("nameEn") or g["name"]).strip(),
                "plataformas": g.get("device") or [],
                "nivel": "mensal",
                "rotuloLoja": "Essential",
            })
    return itens


def chave(item):
    return f'{item["nivel"]}:{item["titleId"]}'


def conferir(novos, anterior):
    """Bloqueia lista vazia, abaixo do minimo ou com queda grande."""
    for nivel, minimo in MINIMO.items():
        n = sum(1 for i in novos if i["nivel"] == nivel)
        antes = sum(1 for i in anterior.values() if i["nivel"] == nivel)
        if n < minimo:
            raise PublicacaoBloqueada(f"{nivel}: {n} jogos, minimo {minimo}")
        # Os mensais trocam todos de uma vez no comeco do mes; nao vale a regra da queda.
        if nivel != "mensal" and antes and n < antes * (1 - QUEDA_MAXIMA):
            raise PublicacaoBloqueada(f"{nivel}: caiu de {antes} para {n}")


def comparar(novos, anterior, hoje):
    atual, entrou = {}, []
    for i in novos:
        k = chave(i)
        if k in anterior:
            i["desde"] = anterior[k]["desde"]
        else:
            i["desde"] = hoje
            entrou.append(i)
        atual[k] = i
    saiu = [{**v, "ate": hoje} for k, v in anterior.items() if k not in atual]
    return atual, entrou, saiu


def publicar_por_appid(atual, mapa):
    """mapa: {"titleId": appid}. Devolve {appid: [ {nivel, rotuloLoja, desde, nome} ]}."""
    saida = {}
    for i in atual.values():
        appid = mapa.get(i["titleId"])
        if appid:
            saida.setdefault(str(appid), []).append(
                {k: i[k] for k in ("nivel", "rotuloLoja", "desde", "nome")})
    return saida


def rodar(pasta: Path, regioes, hoje=None):
    hoje = hoje or date.today().isoformat()
    for sub in ("estado", "historico", "publico"):
        (pasta / sub).mkdir(parents=True, exist_ok=True)
    mapa_arq = pasta / "mapa-steam.json"
    mapa = json.loads(mapa_arq.read_text()) if mapa_arq.exists() else {}

    # Baixa e confere tudo antes de gravar qualquer coisa.
    lotes = {}
    for loc in regioes:
        novos = baixar_categoria(loc, "extra") + baixar_categoria(loc, "classicos") + baixar_mensais(loc)
        est = pasta / "estado" / f"{loc}.json"
        anterior = json.loads(est.read_text())["jogos"] if est.exists() else {}
        conferir(novos, anterior)
        lotes[loc] = (novos, anterior)

    resumo = {}
    for loc, (novos, anterior) in lotes.items():
        atual, entrou, saiu = comparar(novos, anterior, hoje)
        agora = datetime.now(timezone.utc).isoformat(timespec="seconds")
        (pasta / "estado" / f"{loc}.json").write_text(json.dumps(
            {"atualizado": agora, "jogos": atual}, ensure_ascii=False, indent=1))
        if anterior and (entrou or saiu):
            (pasta / "historico" / f"{hoje}-{loc}.json").write_text(json.dumps(
                {"entrou": entrou, "saiu": saiu}, ensure_ascii=False, indent=1))
        if mapa:
            (pasta / "publico" / f"{loc}.json").write_text(json.dumps(
                {"atualizado": agora, "jogos": publicar_por_appid(atual, mapa)},
                ensure_ascii=False, separators=(",", ":")))
        resumo[loc] = {"total": len(atual), "entrou": len(entrou) if anterior else None, "saiu": len(saiu)}
    return resumo


if __name__ == "__main__":
    pasta = Path(sys.argv[1])
    regioes = (sys.argv[2] if len(sys.argv) > 2 else "pt-BR,en-US").split(",")
    try:
        print(json.dumps(rodar(pasta, regioes), indent=1))
    except PublicacaoBloqueada as e:
        print("PUBLICACAO BLOQUEADA:", e, file=sys.stderr)
        sys.exit(1)
