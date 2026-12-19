# Publicação nas lojas: ficha e passo a passo

Versão a enviar: **0.2.0**. Pacote: baixe `ps-plus-na-steam-0.2.0.zip` em [Releases](https://github.com/slackbot115/ps-plus-steam/releases) (ou rode `scripts/empacotar.sh`). É o mesmo arquivo para as duas lojas, e o validador da Mozilla não aponta erros.

## Endereços

| Campo | Valor |
| --- | --- |
| Política de privacidade | https://slackbot115.github.io/ps-plus-steam/privacidade.html |
| Página inicial | https://slackbot115.github.io/ps-plus-steam/ |
| Suporte | https://github.com/slackbot115/ps-plus-steam/issues |
| Código-fonte | https://github.com/slackbot115/ps-plus-steam |

## Textos

**Nome:** PS Plus na Steam

**Resumo** (Chrome: até 132 caracteres; Firefox: até 250):

> Mostra na loja da Steam se o jogo já está no seu PlayStation Plus (Essential, Extra, Deluxe ou Premium), no Brasil ou nos EUA.

**Descrição (português):**

> Antes de comprar um jogo na Steam, veja se ele já está no PlayStation Plus que você assina.
>
> • Na página do jogo, uma faixa diz se ele está no PS Plus Essential (jogos do mês), Extra ou Deluxe/Premium (clássicos), e se já está incluído no seu plano.
> • Na busca, na lista de desejos, nas promoções e nos carrosséis, um selo aparece sobre a capa dos jogos do catálogo.
> • Escolha a região do catálogo (Brasil ou Estados Unidos) e o seu plano no ícone da extensão.
>
> O catálogo é atualizado uma vez por dia direto da PlayStation Store. Os jogos do PS Plus são para PS4 e PS5: a extensão ajuda a não comprar no PC um jogo que você já pode jogar no console.
>
> Privacidade: a extensão não coleta nem envia nenhum dado. Ela baixa um arquivo público com o catálogo e faz a comparação dentro do seu navegador.
>
> Achou um selo errado ou faltando? Use o link "Avise" na própria página do jogo.
>
> Projeto independente e de código aberto, sem ligação com a Sony Interactive Entertainment nem com a Valve.

**Descrição (inglês),** para a ficha em inglês e para a equipe de revisão:

> Before buying a game on Steam, see whether it is already included in your PlayStation Plus subscription.
>
> • On a game's page, a banner shows whether it is in PS Plus Essential (monthly games), Extra, or Deluxe/Premium (classics), and whether your plan already includes it.
> • In search results, wishlist, sales and carousels, a badge appears on the cover of catalog games.
> • Choose the catalog region (Brazil or United States) and your plan from the extension icon.
>
> The catalog is updated daily from the PlayStation Store. PS Plus games are for PS4 and PS5: the extension helps you avoid buying on PC a game you can already play on console. Interface in Brazilian Portuguese.
>
> Privacy: no data is collected or sent. The extension downloads a public catalog file and does the matching locally in your browser.
>
> Independent open-source project, not affiliated with Sony Interactive Entertainment or Valve.

**Categoria:** Chrome: *Compras* (Shopping). Firefox: *Compras* (Shopping).

**Idioma da ficha:** português (Brasil). Adicione o inglês como segundo idioma, se quiser alcançar mais gente.

## Capturas (1280×800)

Em `loja/capturas/`:

1. `1-faixa.png`: faixa na página do jogo.
2. `2-busca.png`: selos na busca.
3. `3-popup.png`: popup com região e plano, e a faixa verde de "você já tem".

Ícone da loja: `extensao/icones/128.png`.

## Chrome Web Store: aba "Privacidade"

**Finalidade única:**

> Mostrar, nas páginas da loja da Steam, quais jogos estão no catálogo do PlayStation Plus da região escolhida pelo usuário.

**Justificativa de cada permissão:**

| Permissão | Justificativa |
| --- | --- |
| `storage` | Guardar a região e o plano escolhidos e o catálogo baixado, para não baixar de novo a cada página. |
| Acesso a `store.steampowered.com` | Ler os jogos da página da Steam para colocar o selo, e saber no popup qual jogo está aberto para o aviso de selo faltando. |
| Acesso a `slackbot115.github.io/ps-plus-steam` | Baixar o arquivo público com o catálogo do PS Plus. |

**Código remoto:** Não. Todo o código está no pacote; o arquivo baixado é só dados (JSON).

**Uso de dados:** não marque nenhum tipo de dado coletado. Marque as três declarações: não vende dados a terceiros, não usa nem transfere dados para fins não relacionados à finalidade única, e não usa dados para avaliar crédito ou conceder empréstimos.

## Firefox Add-ons

* A extensão já declara no manifesto que não coleta dados (`data_collection_permissions: none`).
* Código-fonte: não é preciso enviar, porque o pacote não passa por build nem minificação.
* Notas para a revisão (campo "Notes to Reviewer"):

> No build step: the package is the plain source in the `extensao/` folder of the public repository. The catalog file it downloads is generated daily by `backend/coletor.py` in the same repository and published on GitHub Pages. To test: open any Steam store page, e.g. https://store.steampowered.com/app/2215430/ (in the PS Plus Extra catalog).

## Passo a passo (feito por você)

**Firefox (grátis, revisão costuma levar de horas a poucos dias):**

1. Entre em https://addons.mozilla.org/developers/ com uma conta Firefox.
2. **Submit a New Add-on**, escolha **On this site** (listado na loja).
3. Envie o `.zip`, aceite os termos, cole os textos acima, a categoria, as capturas, a política de privacidade e as notas para a revisão.

**Chrome (taxa única de US$ 5, revisão de dias a algumas semanas):**

1. Entre em https://chrome.google.com/webstore/devconsole e pague o cadastro de desenvolvedor.
2. **Novo item**, envie o `.zip`.
3. Preencha a ficha (textos, categoria, capturas, ícone), a aba **Privacidade** (tabela acima) e a política de privacidade.
4. Em **Distribuição**, escolha **Público** ou **Não listado** (só quem tem o link instala; bom para uma primeira rodada de testes).

## Riscos na revisão

* **Marcas no nome.** "PS Plus" e "Steam" são marcas de terceiros. Extensões parecidas usam o mesmo padrão, e a ficha deixa claro que o projeto é independente; ainda assim, as lojas podem pedir outro nome. Alternativa pronta: **"Selo PS Plus para a loja Steam"**.
* **Permissão de acesso à Steam.** É a mesma que a extensão já usa para pôr os selos; a justificativa acima explica.
* **Interface só em português.** Não impede a publicação, mas limita o público fora do Brasil.

## A cada nova versão

1. Aumente `version` em `extensao/manifest.json` e envie para a `main`.
2. A action **Release da extensao** gera o pacote e publica em Releases (ou rode `scripts/empacotar.sh` localmente).
3. Envie o novo `.zip` nas duas lojas. Mudanças no catálogo ou na tabela de exceções **não** precisam de nova versão: chegam sozinhas pelo arquivo diário.
