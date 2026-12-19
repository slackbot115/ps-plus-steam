"""Liga jogos do PS Plus a App IDs da Steam pela busca da loja.
Script da medição da etapa 2 (19/12/2026). A versão em uso todo dia é backend/ligacao.py.
uso: python3 ligar.py <pasta dados> <saida.json>"""
import json, re, sys, time, unicodedata, urllib.parse, urllib.request
from pathlib import Path
from rapidfuzz import fuzz

EDICOES = r"(standard|deluxe|digital|definitive|complete|gold|ultimate|enhanced|anniversary|game of the year|goty|director'?s cut|cross-gen|console|remastered collection|legacy|special|premium)"
RUIDO = [
    r"\((ps1|ps2|ps3|psp|ps one)\)",
    r"\(playstation plus\)", r"\bfor ps[45]\b", r"\bps4\s*(&|and|e)\s*ps5\b", r"\bps5\s*(&|and|e)\s*ps4\b",
    r"\bplaystation\s*[45]?\s*edition\b", r"\bps[45]\s*edition\b", r"\bps[45]\b", r"\bplaystation\s*(4|5|vr2?)\b",
    rf"\b{EDICOES}\s*(edition|edicao|version)\b", r"\b(edition|version)\b$",
]

def norm(s: str) -> str:
    s = re.sub(r"[\u2122\u00ae\u00a9]", "", s)          # tm, (r), (c)
    s = re.sub(r"['\u2019\u2018`]", "", s)                # apostrofos
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = s.lower().replace("&", " and ")
    for r in RUIDO:
        s = re.sub(r, " ", s)
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def carregar(pasta: Path):
    jogos = {}
    def add(tid, nome, nivel, pid):
        j = jogos.setdefault(tid, {"titleId": tid, "nome": nome, "niveis": set(), "productId": pid})
        j["niveis"].add(nivel)
    for nivel, arq in (("extra", "catalogo-extra-us"), ("classicos", "catalogo-classicos-us")):
        for l in open(next(pasta.glob(arq + "*.ndjson"))):
            p = json.loads(l); add(p["npTitleId"], p["name"], nivel, p["id"])
    for bloco in json.load(open(next(pasta.glob("jogos-mensais-us*.json")))):
        for g in bloco["games"]:
            tid = g["productId"].split("-")[1]
            add(tid, g.get("nameEn") or g["name"], "mensal", g["productId"])
    # mesmo jogo em PS4 e PS5 tem titleIds diferentes: junta pelo nome normalizado
    por_nome = {}
    for j in jogos.values():
        k = norm(j["nome"])
        if k in por_nome:
            por_nome[k]["niveis"] |= j["niveis"]; por_nome[k].setdefault("outrosTitleIds", []).append(j["titleId"])
        else:
            por_nome[k] = j
    return list(por_nome.values())

def buscar(termo):
    url = "https://store.steampowered.com/api/storesearch/?" + urllib.parse.urlencode({"term": termo, "l": "english", "cc": "US"})
    for tentativa in range(4):
        try:
            with urllib.request.urlopen(url, timeout=20) as r:
                return json.load(r).get("items", [])
        except Exception:
            time.sleep(5 * (tentativa + 1))
    return None

def ligar(j):
    alvo = norm(j["nome"])
    itens = buscar(alvo) or []
    melhor = None
    for it in itens:
        if it.get("type") != "app":
            continue
        n = norm(it["name"])
        s = 100.0 if n == alvo else fuzz.ratio(alvo, n)
        if melhor is None or s > melhor[0]:
            melhor = (s, it["id"], it["name"])
    if melhor is None:
        return {"status": "sem_resultado", "score": 0, "appid": None, "nomeSteam": None}
    s, appid, nome = melhor
    status = "ligado" if s >= 92 else ("duvida" if s >= 80 else "nao_ligado")
    return {"status": status, "score": round(s, 1), "appid": appid, "nomeSteam": nome}

if __name__ == "__main__":
    pasta, saida = Path(sys.argv[1]), Path(sys.argv[2])
    jogos = carregar(pasta)
    print(len(jogos), "jogos unicos", flush=True)
    out = []
    for i, j in enumerate(jogos):
        r = ligar(j)
        out.append({**j, "niveis": sorted(j["niveis"]), "normalizado": norm(j["nome"]), **r})
        if i % 50 == 0:
            print(i, j["nome"], "->", r["status"], r["nomeSteam"], flush=True)
        time.sleep(0.8)
    saida.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print("fim", flush=True)
