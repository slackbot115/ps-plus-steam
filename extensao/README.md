# Extensão PS Plus na Steam (versão 0.2.0)

Mostra na loja da Steam se o jogo está no PlayStation Plus da região escolhida.

* **Página do jogo:** faixa acima da área de compra. Fica verde quando o jogo já está no plano que você assina.
* **Listas** (busca, lista de desejos, promoções, carrosséis, recomendações): selo sobre a capa.
* **Popup:** região do catálogo (Brasil ou Estados Unidos) e o seu plano (Essential, Extra, Deluxe ou Premium).
* **Avisar erro:** "Selo errado? Avise" na faixa, e "Este jogo está no PS Plus e não tem selo? Avise" no popup, quando a aba aberta é de um jogo sem selo. Os dois abrem uma issue nova no GitHub já preenchida (jogo, App ID, selo mostrado, região e versão). Nada é enviado sozinho: a pessoa confere e envia, com a conta dela no GitHub. Para corrigir, edite `dados/excecoes.json`.

## Permissões

* `storage`: guardar a região, o plano e o catálogo baixado.
* Acesso a `store.steampowered.com`: pôr os selos e, no popup, saber qual jogo está aberto.
* Acesso a `slackbot115.github.io/ps-plus-steam`: baixar o catálogo.

Os dados vêm de `https://slackbot115.github.io/ps-plus-steam/<região>.json`, gerado uma vez por dia pelo coletor. A extensão baixa o arquivo da região a cada 12 horas e consulta no próprio navegador: não envia a ninguém quais jogos você está vendo.

## Instalar para testar

O pacote pronto de cada versão fica em **[Releases](https://github.com/slackbot115/ps-plus-steam/releases)**, com as instruções de instalação. Ele é gerado pela action `Release da extensao` sempre que a versão em `manifest.json` muda.

Para instalar a partir do código, sem baixar o pacote:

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

Em 19/12/2026, no Chromium, em páginas reais da Steam: página do jogo (com e sem o plano), busca, popup e os dois avisos de erro. Capturas em `../docs/`.

Ainda não testado: Firefox, lista de desejos (precisa de login) e páginas de promoção.
