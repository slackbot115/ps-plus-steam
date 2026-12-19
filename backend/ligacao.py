"""Ligação de jogos do PS Plus a App IDs da Steam, pelo nome.

Normaliza o nome, busca na loja da Steam e compara:
  nome idêntico depois de normalizar -> ligado
  parecido (nota 80 ou mais)         -> duvida (fica fora até alguém conferir)
  o resto                            -> nao_ligado

Revisão de 19/12/2026: das 8 ligações automáticas da etapa 2 com nome só
parecido (nota 92 a 99), 4 estavam erradas (vApe Escape, Echo Shift,
Blood Omen 2 no lugar do 1, Spider-Man 2 no lugar do 1). Por isso só nome
idêntico liga sozinho. Nos clássicos, até nome idêntico engana (Resident Evil 2
de 1998 contra o remake de 2019), então clássico sempre vai para conferência.
"""
import json
import re
import time
import unicodedata
import urllib.parse
import urllib.request

from rapidfuzz import fuzz

LIMIAR_DUVIDA = 80
UA = "ps-plus-steam-coletor/0.1"

EDICOES = (r"(standard|deluxe|digital|definitive|complete|gold|ultimate|enhanced|anniversary|"
           r"game of the year|goty|director'?s cut|cross-gen|console|remastered collection|"
           r"legacy|special|premium)")
RUIDO = [
    r"\((ps1|ps2|ps3|psp|ps one)\)",
    r"\(playstation plus\)", r"\bfor ps[45]\b", r"\bps4\s*(&|and|e)\s*ps5\b", r"\bps5\s*(&|and|e)\s*ps4\b",
    r"\bplaystation\s*[45]?\s*edition\b", r"\bps[45]\s*edition\b", r"\bps[45]\b", r"\bplaystation\s*(4|5|vr2?)\b",
    rf"\b{EDICOES}\s*(edition|edicao|version)\b", r"\b(edition|version)\b$",
]


def norm(s: str, para_busca=False) -> str:
    """Nome normalizado. para_busca=True devolve o texto que vai para a busca da Steam."""
    s = re.sub(r"[\u2122\u00ae\u00a9]", "", s)          # tm, (r), (c)
    s = re.sub(r"['\u2019\u2018`]", "", s)                # apóstrofos
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = s.lower().replace("&", " and ")
    for r in RUIDO:
        s = re.sub(r, " ", s)
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    if para_busca:
        return re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"(?<=[a-z])(?=\d)|(?<=\d)(?=[a-z]{3,})", " ", s)   # persona5 -> persona 5
    s = re.sub(r"\s+", " ", s).strip()
    return re.sub(r"^the ", "", s)


def _get_json(url):
    """Devolve o JSON, ou None se a Steam não respondeu depois de 4 tentativas."""
    for tentativa in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.load(r)
        except Exception:
            time.sleep(5 * (tentativa + 1))
    return None


def buscar(termo):
    url = "https://store.steampowered.com/api/storesearch/?" + urllib.parse.urlencode(
        {"term": termo, "l": "english", "cc": "US"})
    d = _get_json(url)
    return None if d is None else d.get("items", [])


def jogo_base(appid):
    """Se o App ID for um DLC, devolve o App ID do jogo base. Senão, o próprio."""
    d = _get_json(f"https://store.steampowered.com/api/appdetails?appids={appid}&filters=basic")
    dados = ((d or {}).get(str(appid)) or {}).get("data") or {}
    if dados.get("type") == "dlc" and (dados.get("fullgame") or {}).get("appid"):
        return int(dados["fullgame"]["appid"])
    return appid


def ligar(nome, classico=False):
    """Devolve dict com status, score, appid e nomeSteam. status "erro" = Steam fora do ar."""
    alvo = norm(nome)
    itens = buscar(norm(nome, para_busca=True))
    if itens is None:
        return {"status": "erro", "score": 0, "appid": None, "nomeSteam": None}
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
    s, appid, nome_steam = melhor
    if s == 100.0:
        status = "duvida" if classico else "ligado"
    else:
        status = "duvida" if s >= LIMIAR_DUVIDA else "nao_ligado"
    r = {"status": status, "score": round(s, 1), "appid": appid, "nomeSteam": nome_steam}
    if classico and s == 100.0:
        r["motivo"] = "clássico: conferir se é a mesma versão"
    return r
