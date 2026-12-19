# PS Plus na Steam

Extensão de navegador que mostra, na loja da Steam, se o jogo já está no PlayStation Plus (Essential, Extra, Deluxe/Premium) da região escolhida.

* `ANALISE.md`: **comece por aqui.** Viabilidade, taxa de acerto, arquitetura e escopo do MVP.
* `etapa-1-fonte-de-dados.md`: de onde vêm os catálogos (loja da PlayStation e feed dos jogos mensais).
* `etapas-3-e-4-rascunho.md`: arquitetura e áreas da Steam.
* `extensao/`: a extensão (Chrome e Firefox). O pacote pronto fica em [Releases](https://github.com/slackbot115/ps-plus-steam/releases); como instalar está em `extensao/README.md`.
* `loja/ficha.md`: textos, capturas e passo a passo para publicar no Chrome e no Firefox. `scripts/empacotar.sh` monta o pacote.
* `site/`: página inicial e política de privacidade, publicadas no Pages.
* `backend/coletor.py`: coletor diário dos catálogos, publicado em https://slackbot115.github.io/ps-plus-steam/pt-BR.json e `en-US.json`.
* `etapa-2-ligacao-steam.md` e `etapa2/`: ligação dos jogos do PS Plus aos App IDs da Steam (98% de precisão na amostra).
* `dados/`: catálogos baixados em 19/12/2026.
* `.github/workflows/coletar.yml`: roda o coletor uma vez por dia.
