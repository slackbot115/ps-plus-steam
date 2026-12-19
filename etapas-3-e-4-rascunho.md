# Etapas 3 e 4: arquitetura e páginas da Steam

Feito enquanto a ligação da etapa 2 rodava. A conclusão consolidada está em `ANALISE.md`.

## Etapa 3: arquitetura

| | A. Só cliente | B. Backend com JSON estático |
| --- | --- | --- |
| Quem consulta a Sony | cada usuário, no navegador | um robô, uma vez por dia |
| Custo | zero | zero (GitHub Actions e GitHub Pages) |
| CORS | a loja precisa aceitar chamadas vindas da extensão; com `host_permissions` dá, mas cada usuário faz cerca de 10 chamadas | não se aplica |
| Limite e termos da Sony | muitas origens chamando um endpoint não documentado | uma origem, poucas chamadas por dia |
| Ligação com a Steam | a tabela de ligação teria de ir junto na extensão, e cada correção exige nova versão na loja de extensões | fica no repositório; corrigir é editar um arquivo |
| "Entrou" e "saiu" | só se cada navegador guardar histórico | o robô guarda o histórico para todos |
| Privacidade | nada sai do navegador além das chamadas à Sony | a extensão baixa o arquivo inteiro da região (cerca de 30 a 60 KB) e consulta localmente; não envia quais jogos o usuário vê |
| Quando a Sony muda a consulta | todo mundo quebra até sair nova versão | quebra o robô, o Pages segue servindo o último arquivo bom |

**Recomendação: B.** Diferença em relação à alike03: em vez de mandar os App IDs da página para um servidor, a extensão baixa o arquivo da região uma vez por dia e consulta localmente. É mais simples (não precisa de servidor com API) e melhor para a privacidade.

Já existe um protótipo do coletor em `backend/coletor.py`, testado com dados reais hoje:

* baixa Extra e Clássicos pela loja e os mensais pelo feed, por região;
* grava a data de entrada de cada jogo e, por dia, o que entrou e o que saiu;
* bloqueia a publicação se uma lista vier abaixo do mínimo ou cair mais de 10% (testado com o caso de setembro: Extra com 55 jogos foi bloqueado);
* trata a resposta 200 com erro dentro do JSON, que a loja às vezes devolve;
* gera `publico/<região>.json` indexado por App ID quando houver o `mapa-steam.json` da etapa 2.

O agendamento está em `.github/workflows/coletar.yml`.

## Etapa 4: onde a Steam mostra jogos

Tirado do código da alike03 (`src/page/content/index.ts`, versão 3.0.4, outubro de 2026). Cada área tem um jeito diferente de achar o App ID:

| Área | Como achar | App ID vem de |
| --- | --- | --- |
| Página do jogo | URL `/app/<id>`; selo antes de `.page_content_ctn > .page_content` | URL |
| Busca | `#search_resultsRows a[data-ds-appid]`; recarrega com rolagem, voltar e envio do formulário | `data-ds-appid` |
| Lista de desejos | `#StoreTemplate .Panel .Panel a[href*="/app/"]` (só os que têm imagem) | link |
| Promoções | `[class^="salepreviewwidgets_"]`, `.SaleSectionContainer .Panel` | link |
| Listas dinâmicas em geral | `[data-ds-appid]:not(.gutter_item)` | `data-ds-appid` |
| Cápsulas em React (calendário, categorias, recomendações) | `a[href*="/app/"]` com `.CapsuleImageCtn` ou `.HeroCapsuleImageContainer` | link |
| Carrosséis da página inicial | `.carousel__inner-slide a[href*="/app/"]`, `.VideoRow a[href*="/app/"]` | link |
| Mais vendidos | `tr a[href*="/app/"]` | link |

Lições do código dela:

* A Steam recicla elementos ao rolar e troca o `data-ds-appid`; o selo precisa ser refeito quando o App ID muda.
* As classes em React da Steam mudam de nome a cada versão (hash). Só os seletores sem hash acima são estáveis.
* Um `MutationObserver` com limite de uma execução por segundo cobre todas as áreas dinâmicas.
* A licença é GPL v3: copiar o código obriga a extensão a ser GPL v3 também. Usar só como referência de seletores não obriga.
