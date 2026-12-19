#!/usr/bin/env bash
# Monta o pacote da extensao para enviar as lojas (o mesmo .zip serve para Chrome e Firefox).
# uso: scripts/empacotar.sh   ->  dist/ps-plus-na-steam-<versao>.zip
set -euo pipefail
raiz="$(cd "$(dirname "$0")/.." && pwd)"
versao="$(python3 -c "import json;print(json.load(open('$raiz/extensao/manifest.json'))['version'])")"
mkdir -p "$raiz/dist"
saida="$raiz/dist/ps-plus-na-steam-$versao.zip"
rm -f "$saida"
(cd "$raiz/extensao" && zip -q -r -X "$saida" . -x 'README.md' -x '*.DS_Store')
echo "$saida"
unzip -l "$saida" | tail -n +4 | head -n -2 | awk '{print "  " $4}'
