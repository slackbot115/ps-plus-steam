# Extensão PS Plus na Steam (versão 0.1.0)

Mostra na loja da Steam se o jogo está no PlayStation Plus da região escolhida.

* **Página do jogo:** faixa acima da área de compra. Fica verde quando o jogo já está no plano que você assina.
* **Listas** (busca, lista de desejos, promoções, carrosséis, recomendações): selo sobre a capa.
* **Popup:** região do catálogo (Brasil ou Estados Unidos) e o seu plano (Essential, Extra, Deluxe ou Premium).

Os dados vêm de `https://slackbot115.github.io/ps-plus-steam/<região>.json`, gerado uma vez por dia pelo coletor. A extensão baixa o arquivo da região a cada 12 horas e consulta no próprio navegador: não envia a ninguém quais jogos você está vendo.

## Instalar para testar

**Chrome, Edge, Brave:**

1. Abra `chrome://extensions`.
2. Ative o **Modo do desenvolvedor**.
3. Clique em **Carregar sem compactação** e escolha esta pasta `extensao`.

**Firefox:**

1. Abra `about:debugging#/runtime/this-firefox`.
2. Clique em **Carregar extensão temporária** e escolha o arquivo `manifest.json` desta pasta.
3. A extensão some quando o Firefox fecha.

## Arquivos

| Arquivo | O que faz |
| --- | --- |
| `manifest.json` | Manifest V3, o mesmo para Chrome e Firefox |
| `background.js` | baixa e guarda o catálogo da região |
| `content.js`, `content.css` | acham os jogos na página e colocam o selo e a faixa |
| `comum.js` | níveis, planos e textos, usados pela página e pelo popup |
| `popup.html`, `popup.js` | escolha de região e plano |

## Testado

Em 19/12/2026, no Chromium, em páginas reais da Steam: página do jogo (com e sem o plano), busca e popup. Capturas em `../docs/`.

Ainda não testado: Firefox, lista de desejos (precisa de login) e páginas de promoção.
