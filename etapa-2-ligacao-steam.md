# PS Plus na Steam: etapa 2, ligação com a Steam

Data: 19/12/2026.

## Conclusão

A ligação pelo nome funciona bem o bastante para seguir. Na amostra de 100 jogos conferida à mão:

| Medida | Resultado |
| --- | --- |
| Precisão (das ligações automáticas, quantas estão certas) | 63 de 64, **98%** |
| Cobertura (dos jogos que existem na Steam, quantos foram achados) | 63 de 66, **95%** |
| Decisão certa (ligou certo ou recusou certo) | 96 de 100 |

O erro que importa mais é o selo no jogo errado (falta de precisão), porque engana o usuário. Esse ficou em 1 caso de 64.

## Como foi feito

1. Lista única de 637 jogos: Extra, Clássicos e mensais do catálogo dos EUA, que vem com os nomes em inglês. O mesmo jogo em PS4 e PS5 conta uma vez só.
2. Normalização do nome (`etapa2/ligar.py`): tira ™, ® e ©, apóstrofos, acentos, "PS4 & PS5", "PlayStation 4 Edition", "Console Edition", "(PS1)", e edições como Standard, Deluxe, Digital, Definitive, Cross-Gen.
3. Busca de cada jogo na loja da Steam (`store.steampowered.com/api/storesearch`), sem chave. A lista completa de apps da Steam deixou de ser aberta: a Valve passou a exigir chave.
4. Comparação aproximada (rapidfuzz) entre o nome normalizado do PS Plus e o de cada resultado:
   * 92 ou mais: **ligado**;
   * 80 a 91: **dúvida**, que fica fora até alguém conferir;
   * abaixo de 80: **não ligado**.
5. Sorteio de 100 jogos (semente fixa `20261219`, em `etapa2/amostra.py`) e conferência de cada um. As ligações de nome idêntico foram aceitas; os casos suspeitos e todos os não ligados foram conferidos na Steam ou pelo conhecimento do jogo. O gabarito está em `etapa2/gabarito-amostra-100.json`.

Tempo: cerca de 25 minutos para os 637 jogos, com pausa de 0,8 s entre buscas. Nenhum bloqueio da Steam.

## Resultado nos 637 jogos

| Situação | Jogos |
| --- | --- |
| Ligado | 421 |
| Dúvida | 14 (conferidas uma a uma: 7 certas, 7 erradas) |
| Não ligado (o melhor resultado era outro jogo) | 42 |
| Sem resultado | 160 |

Por nível: Extra 385 de 457 ligados, Clássicos 33 de 178, mensais 3 de 3. Os Clássicos ligam pouco porque a maioria (PS1, PS2, PSP, exclusivos da Sony) não existe na Steam. Isso é esperado, não é falha.

## Os erros encontrados e o que ensinam

| Jogo | Erro | Causa | Correção |
| --- | --- | --- | --- |
| Ghosthunter (PS2) | ligou a "GhostHunter", party game de 2021 | nome curto e genérico, igual por coincidência | exceção manual |
| Riven (PS1) | não achou "Riven (1997)" | sufixo "(PS1)" | normalização agora tira o sufixo |
| Surgeon Simulator: A&E Anniversary Edition | não achou "Surgeon Simulator" | subtítulo da versão de console | exceção manual |
| Destiny 2: Legacy Collection | não achou "Destiny 2" | é um pacote de DLC | exceção manual |
| World War Z: Year 1 Edition | caiu num DLC | a busca devolve DLC como "app" | ligado ao jogo base que a Steam indica |
| The Last of Us Remastered, FantaVision, Kinetica, HUMANITY, Wheel of Fortune | nome parecido com outro jogo | remake ou jogo diferente com nome próximo | as dúvidas ficam fora, e estas viraram exceção "não está na Steam" |

Todas as correções estão em `etapa2/excecoes.json`, a tabela de exceções corrigida à mão que o plano previa.

## Riscos que ficam

* **Clássicos com nome curto** são o maior risco de selo errado (o caso do Ghosthunter). Proposta: em todo Clássico ligado, conferir o ano de lançamento na Steam, ou revisar à mão os 33 (lista pequena).
* **DLC devolvido como jogo.** Melhoria simples: quando o resultado for DLC, consultar `appdetails` e usar o jogo base (`fullgame`).
* **A amostra é de 100.** Projetando para os 637, devem existir cerca de 6 selos errados e cerca de 20 jogos da Steam sem selo. Conforme os usuários reportarem, os casos vão para a tabela de exceções (a alike03 tem um botão "reportar erro" que vale copiar).
* **Jogos novos no catálogo** passam pela mesma ligação automática. O coletor pode rodar a busca só para os jogos que entraram no dia.

## Entregue

* `dados/mapa-steam.json`: 450 IDs de título do PS Plus ligados a 424 App IDs da Steam, só com ligações seguras e exceções. É o arquivo que o coletor usa para gerar o índice público por App ID.
* `etapa2/resultado-ligacao.json`: resultado completo dos 637 jogos.
* `etapa2/gerar_mapa.py`: gera o mapa a partir do resultado e das exceções.
