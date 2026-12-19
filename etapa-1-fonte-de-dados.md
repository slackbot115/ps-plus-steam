# PS Plus na Steam: etapa 1, fonte de dados

Data do levantamento: 19/12/2026.

## Conclusão

O projeto é viável. A PlayStation Store tem um endpoint GraphQL, sem login, que devolve o catálogo Extra completo por região, com paginação de 100 itens. Testei hoje no Brasil (480 jogos) e nos EUA (485). O risco não é técnico, é de dependência: o endpoint não é documentado e a Sony pode mudar a assinatura da consulta sem aviso.

## 1. API pública da Sony

Não existe. Nenhuma página da Sony documenta o catálogo para uso externo.

## 2. Endpoint interno da loja (testado)

* Endereço: `https://web.np.playstation.com/api/graphql/v1/op`, método GET.
* Operação `categoryGridRetrieve`, com consulta persistida (hash SHA256 `4ce7d410a4db...1d35`, tirado da biblioteca open source `mrt1m/playstation-store-api`, ainda válido hoje).
* Região pelo cabeçalho `x-psn-store-locale-override` (`pt-BR`, `en-US`).
* Categoria do catálogo Extra: `3a7006fe-e26f-49fe-87e5-4473d7ed0fb2` (nome interno `SPAR_GMA_PSGC_ALL_GAMES`).
* Cinco páginas de 100 itens bastam para o catálogo inteiro. Não houve bloqueio nem limite de requisição nas cerca de 15 chamadas feitas.
* Campos úteis por jogo: `id` do produto, `npTitleId`, `name`, `platforms` (PS4, PS5), preço e `upsellText` ("Extra"), imagens.
* Script de consulta e os dois catálogos baixados estão em `dados/`.

Categorias confirmadas (todas pela mesma consulta `categoryGridRetrieve`):

| Nível | ID da categoria | Brasil | EUA |
| --- | --- | --- | --- |
| Extra (catálogo) | `3a7006fe-e26f-49fe-87e5-4473d7ed0fb2` | 480 | 485 |
| Deluxe no Brasil, Premium nos EUA (clássicos) | `8056ad23-7f30-485c-a628-b99f9d5aec5d` | 179 | 181 |

O ID dos Clássicos veio do projeto `mheidari98/new-game-plus`, que os tirou das páginas públicas da loja. Testei os dois nas duas regiões. Os Clássicos são todos PS4 ou PS4 e PS5; os jogos de PS3, que só rodam por streaming, não aparecem nessa categoria.

O que a loja **não** traz:

* **Data de entrada ou de saída.** Nenhum campo de data. Procurei a categoria "Última chance de jogar" entre 51 IDs encontrados em quatro projetos e não achei; na web ela parece existir só no hub do PS Plus do console. Caminho proposto: o backend guarda a lista de cada dia e compara com a anterior. Isso dá "entrou" e "saiu" com no máximo um dia de atraso. O "sai em breve" fica fora do MVP, ou vem de uma tabela preenchida à mão quando a Sony anuncia as saídas no PlayStation Blog (por volta do dia 10 de cada mês).
* **Jogos mensais (Essential).** Não existem como categoria da loja. Veja abaixo.

## 2b. Feed dos jogos mensais (testado)

* Endereço: `https://www.playstation.com/bin/imagic/gameslist?locale=en-us&categoryList=plus-monthly-games-list`, sem login.
* Hoje traz os 3 jogos de dezembro: Amnesia: The Bunker, Dragon Ball Xenoverse 2 e Tony Hawk's Pro Skater 3 + 4.
* Cada jogo vem com `conceptId`, `productId`, `name`, **`nameEn`** (nome em inglês, útil para a etapa 2), plataformas e `streamingSupported`.
* **Não existe para o Brasil** (`pt-br` responde 404). EUA, México e Reino Unido trazem os mesmos 3 jogos, então a lista mensal é global na prática. O MVP pode usar a dos EUA para todos, com essa ressalva.
* Cuidado registrado pelo `new-game-plus`: em 19/09/2026 esse mesmo feed passou a cortar as listas do Extra e dos Clássicos (cerca de 55 de 500 jogos) e não voltou ao normal. Para Extra e Clássicos, a fonte certa é a loja (seção 2). O feed serve só para os mensais, e o backend precisa conferir se o número de jogos não caiu de repente antes de publicar.

## 3. Termos de uso

Os termos da PlayStation e do site não falam em raspagem de dados pelo nome, mas proíbem usar "software não autorizado" para acessar os serviços e permitem à Sony bloquear o acesso de quem violar os termos. Leitura de catálogo público, sem login e com poucas chamadas por dia, é de risco baixo, mas não é autorizada expressamente. Isso pesa a favor da arquitetura com backend (uma consulta por dia, de um só lugar) em vez de cada usuário consultar a Sony.

## 4. Projetos e bases da comunidade

* **mrt1m/playstation-store-api** (PHP, atualizado em junho de 2026): documenta o endpoint e os hashes. Foi a fonte do teste.
* **urostripunovic/PS-Plus-Randomizer**: raspa o catálogo com Puppeteer. Não consegui clonar (pediu login no GitHub).
* **PlatPrices, GameSpot, The Loadout**: listas mantidas, mas sem exportação em JSON.
* **Atores pagos no Apify**: existem, mas cobram por execução.
* Não existe nenhuma base que ligue jogo do PS Plus a App ID da Steam. Essa ligação vai ter de ser feita por nós (etapa 2).

## 5. Níveis

No Brasil os planos são **Essential, Extra e Deluxe**. O Premium é o nome do nível mais alto nos EUA e na Europa; o Deluxe é a versão sem streaming na nuvem. A própria loja confirma: o rótulo dos Clássicos vem como "Deluxe" no catálogo brasileiro e "Premium" no americano. A extensão deve mostrar o nome do nível que a loja devolve para a região escolhida, sem traduzir um no outro.

Como cada item do plano brasileiro aparece nas fontes:

| Item do plano | Nível mínimo | Fonte | Entra na extensão |
| --- | --- | --- | --- |
| Jogos mensais | Essential | feed `plus-monthly-games-list` (lista dos EUA) | sim |
| Catálogo de jogos | Extra | categoria `3a7006fe...` | sim |
| Ubisoft+ Classics | Extra | já vem dentro da mesma categoria do Extra (69 jogos da Ubisoft no catálogo brasileiro) | sim, sem fonte separada |
| Catálogo de clássicos | Deluxe | categoria `8056ad23...` | sim |
| Experimentação de jogos | Deluxe | não buscada | não: é teste por tempo limitado, não é jogo incluído no plano |
| Multijogador, descontos, conteúdo exclusivo, nuvem, Share Play | Essential | não se aplica | não: não são jogos |

Cuidado ao mostrar o selo: quem tem Deluxe tem tudo do Extra, e quem tem Extra tem os mensais. Um jogo do catálogo Extra deve aparecer como "Extra ou Deluxe".

O fim do app para PC (10/12/2026) não muda nada no Brasil, porque o Deluxe já não tinha streaming. Para quem compra na Steam, a extensão responde "você já tem esse jogo no PS Plus do console", não "dá para jogar no PC".

## 6. Região

A diferença real entre Brasil e EUA é pequena. No Extra: 474 títulos em comum, 5 só no Brasil e 7 só nos EUA (alguns são o mesmo jogo em versão PS4 num país e PS5 no outro). Nos Clássicos: 178 em comum, 1 só no Brasil e 3 só nos EUA. Mas **os nomes vêm traduzidos** no catálogo brasileiro ("A ascensão do Ronin", "Edição Digital de Starlink"). Consequência para a etapa 2: ligar os jogos pelo nome em inglês (catálogo dos EUA) e usar o `npTitleId` para saber se o jogo também está no catálogo do Brasil.

## 7. Atalho da alike03

* O código da extensão é aberto (GPL v3, atualizado em outubro de 2026), em Svelte, Manifest V3, Chrome e Firefox.
* **O servidor não é aberto.** A extensão só envia os App IDs da Steam para `sub.aligueler.com` e recebe pronto. Toda a parte difícil (catálogo e ligação com a Steam) fica no servidor dela.
* Então o fork aproveita só a parte de interface (selos na página, lista de desejos, busca, popup). Para colocar o PS Plus ali é preciso propor à autora ou montar o próprio servidor.
* O formato de dados dela serve de modelo: por jogo, `platform`, `entry`, `leave`, `leaving`, e estados `active`, `left`, `leaving`, `soon`.

## Situação da etapa 1

Fechada. Os três níveis têm fonte testada. O único ponto sem fonte é o aviso "sai em breve", que fica para depois do MVP.

## Projeto de referência

O `mheidari98/new-game-plus` (atualizado em 01/12/2026) já faz quase o mesmo backend que a opção B: GitHub Action diária, catálogo do PS Plus pela loja e pelo feed, site estático no GitHub Pages, sem servidor. Ele cobre só os EUA e não liga nada à Steam, mas o código do coletor (`crawler/ngp/store.py` e `psplus.py`, com controle de limite de requisição) pode servir de base. A licença é MIT, então dá para reaproveitar mantendo o aviso de copyright.

## Fontes

* Endpoint e hashes: https://github.com/mrt1m/playstation-store-api
* Categorias do PS Plus e feed mensal: https://github.com/mheidari98/new-game-plus (arquivo `crawler/categories.json` e `crawler/ngp/psplus.py`)
* Extensão da alike03: https://github.com/alike03/SubscriptionInfo
* PS Plus Randomizer: https://github.com/urostripunovic/PS-Plus-Randomizer
* Termos da PlayStation: https://www.playstation.com/legal/website-terms-of-use e https://www.playstation.com/en-ph/legal/psnterms/
* Fim do app para PC: https://kotaku.com/sony-kills-playstation-pc-app-most-people-never-heard-of-and-only-0-4-percent-of-players-used-2000755607 e https://hwbusters.com/news/sony-retires-the-playstation-plus-pc-app-on-december-10-ending-cloud-streaming-on-windows/
* Listas da comunidade: https://platprices.com/blog/12-ps-plus-extra-premium-games-list
