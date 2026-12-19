# PS Plus na Steam: análise de viabilidade

19/12/2026. Resumo das etapas 1 a 4. Os detalhes estão em `etapa-1-fonte-de-dados.md`, `etapa-2-ligacao-steam.md` e `etapas-3-e-4-rascunho.md`.

## Veredito

**O projeto é viável, e o MVP já funciona.** Os três níveis do PS Plus têm fonte pública, sem login. A ligação com a Steam pelo nome acerta 98% das vezes. O backend roda de graça no GitHub. A extensão 0.1.0 foi testada em páginas reais da Steam.

O risco principal não é técnico, é de dependência: a fonte é um endpoint não documentado da Sony, que pode mudar sem aviso. O coletor foi feito para falhar sem estragar nada: se os dados vierem errados, ele não publica, e a extensão continua com o último arquivo bom.

## 1. Fontes de dados

| Nível no Brasil | Fonte | Situação | Jogos (BR / EUA) |
| --- | --- | --- | --- |
| Essential (jogos mensais) | feed `plus-monthly-games-list` do site playstation.com | funciona; não existe para o Brasil, então usa a lista dos EUA, que é igual em todas as regiões testadas | 3 / 3 |
| Extra (catálogo de jogos e Ubisoft+ Classics) | categoria `3a7006fe...` da PlayStation Store (GraphQL `categoryGridRetrieve`) | funciona | 480 / 485 |
| Deluxe no Brasil, Premium nos EUA (clássicos) | categoria `8056ad23...` da mesma loja | funciona | 179 / 181 |
| Experimentação de jogos (Deluxe) | não buscada | fora do escopo: é teste por tempo limitado | |

* **API oficial:** não existe.
* **Termos de uso:** não proíbem leitura de catálogo pelo nome, mas vetam "software não autorizado". Por isso a arquitetura faz uma única coleta por dia, de um só lugar.
* **Datas de entrada e saída:** nenhuma fonte traz. O coletor guarda a lista de cada dia e compara com a anterior. O aviso "sai em breve" ficou fora do MVP.
* **Regiões:** a diferença entre Brasil e EUA é pequena (cerca de 1% dos jogos), mas os nomes vêm traduzidos no Brasil. A ligação usa o nome em inglês.
* **Mudança de mercado:** a Sony encerrou o app do PS Plus para PC em 10/12/2026. A extensão responde "você já tem este jogo no PS Plus do console", e não "dá para jogar no PC".

## 2. Ligação com a Steam

Não existe identificador comum. A ligação é pelo nome: normalização, busca na loja da Steam, comparação aproximada e uma tabela de exceções corrigida à mão.

| Medida, na amostra de 100 jogos conferida à mão | Resultado |
| --- | --- |
| Ligações automáticas certas | 63 de 64 (98%) |
| Jogos da Steam encontrados | 63 de 66 (95%) |

Resultado hoje: 421 jogos da Steam com selo no Brasil (423 nos EUA), de 637 jogos do PS Plus. A maior parte dos que ficam de fora são clássicos (PS1, PS2, PSP) e exclusivos da Sony, que não existem na Steam.

Revisão completa dos clássicos e das ligações de nome só parecido: 6 selos errados no total (1,4%), todos corrigidos. Exemplos: o Resident Evil 2 clássico ligado ao remake e o Spider-Man de 2018 ligado ao Spider-Man 2. A regra automática ficou mais rígida: só liga sozinho com nome idêntico, e clássico sempre passa por conferência. As dúvidas viram issue no repositório, e os usuários podem avisar erros pela extensão.

## 3. Arquitetura escolhida: backend com arquivo estático

```
PlayStation Store + feed mensal
        │  1 vez por dia (GitHub Actions, 06:17 de Brasília)
        ▼
backend/coletor.py ── confere o tamanho das listas; se algo cair, não publica
        │  liga à Steam os jogos novos (backend/ligacao.py) e abre issue com as dúvidas
        │  + dados/mapa-steam.json e dados/excecoes.json
        ▼
GitHub Pages: pt-BR.json e en-US.json (cerca de 46 KB cada, indexados por App ID)
        │  a extensão baixa a cada 12 horas
        ▼
Extensão: consulta no próprio navegador e põe o selo
```

* **Custo:** zero (repositório público, Actions e Pages gratuitos).
* **Privacidade:** a extensão não envia a ninguém os jogos que o usuário vê. É melhor que a alike03, que manda os App IDs para o servidor dela.
* **Manutenção:** corrigir uma ligação é editar `dados/excecoes.json`; não exige nova versão da extensão.
* **Em produção desde 19/12/2026:** https://slackbot115.github.io/ps-plus-steam/pt-BR.json

A opção só cliente foi descartada: cada usuário chamaria o endpoint da Sony, cada correção de ligação exigiria publicar uma versão nova e não haveria histórico de entradas e saídas.

## 4. Escopo do MVP

| Item | Situação |
| --- | --- |
| Coletor diário com trava contra dados ruins | pronto, rodando |
| Arquivo público por região | pronto, no ar |
| Ligação com a Steam e tabela de exceções | pronta (425 jogos) |
| Extensão: faixa na página do jogo | pronta, testada |
| Extensão: selo na busca e nas listas | pronto, testado na busca |
| Extensão: popup com região e plano | pronto, testado |
| Firefox | não testado |
| Lista de desejos e páginas de promoção | não testadas (a regra é a mesma da busca) |
| Ligação automática de jogos novos no catálogo | pronta: o coletor busca na Steam todo jogo sem App ID; dúvidas viram issue no repositório |
| Botão "reportar erro" | pronto: abre issue preenchida no GitHub, para selo errado (na faixa) e selo faltando (no popup) |
| Publicação nas lojas de extensões | preparada: pacote validado, política de privacidade no ar, ficha e capturas em `loja/`; falta o envio, com a sua conta |
| Aviso "sai em breve" | fora do MVP |

## 5. Próximos passos, em ordem

1. **Testar no seu navegador**, no Chrome e no Firefox, incluindo a lista de desejos com login.
2. **Publicar:** Firefox Add-ons (grátis) e Chrome Web Store (taxa única de US$ 5), com uma página de política de privacidade dizendo que a extensão não coleta dados.
3. **Manutenção:** atualizar as ações do GitHub (aviso de Node.js 20 descontinuado) e ficar de olho no hash da consulta da Sony. Se a consulta mudar, o coletor bloqueia e o Actions avisa por e-mail.

## Onde está cada coisa

| Caminho | Conteúdo |
| --- | --- |
| `extensao/` | a extensão e como instalar |
| `backend/coletor.py` | coletor diário |
| `.github/workflows/coletar.yml` | agendamento e publicação |
| `etapa2/` | ligação com a Steam, amostra, gabarito e exceções |
| `dados/` | catálogos, estado diário, mapa e arquivos públicos |
| `docs/` | capturas da extensão em funcionamento |
