"""Sorteia 100 jogos do resultado (semente fixa) e imprime para conferencia."""
import json, random, sys
r = json.load(open(sys.argv[1]))
random.seed(20261219)
am = random.sample(r, 100)
for i, j in enumerate(am, 1):
    print(f"{i:3} | {j['status']:13} | {j['score']:5} | {j['nome'][:55]:55} | {j['appid']} | {j['nomeSteam']}")
json.dump(am, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
