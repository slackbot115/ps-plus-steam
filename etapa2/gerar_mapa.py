"""Gera o mapa titleId -> App ID da Steam que o coletor usa.
Entra so o que o script ligou com certeza ("ligado") e o que esta em excecoes.json.
As "duvidas" ficam de fora ate alguem conferir e pôr em excecoes.json.
uso: python3 gerar_mapa.py resultado-ligacao.json ../dados/excecoes.json ../dados/mapa-steam.json"""
import json, sys
resultado, excecoes = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
mapa = {}
for j in resultado:
    appid = excecoes[j["nome"]] if j["nome"] in excecoes else (j["appid"] if j["status"] == "ligado" else None)
    if appid:
        for tid in [j["titleId"], *j.get("outrosTitleIds", [])]:
            mapa[tid] = appid
json.dump(dict(sorted(mapa.items())), open(sys.argv[3], "w"), indent=1)
print(len(mapa), "titleIds ligados a", len(set(mapa.values())), "App IDs")
