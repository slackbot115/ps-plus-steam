// Firefox expõe "browser"; Chrome, "chrome". Os dois aceitam promessas no MV3.
var ext = globalThis.browser ?? globalThis.chrome;

// Coisas usadas pelo script da página e pelo popup.
// "var" de propósito: no content script, os arquivos dividem o mesmo escopo.
var PSPLUS = {
  REGIOES: { "pt-BR": "Brasil", "en-US": "Estados Unidos" },
  // Para frases: "catálogo do Brasil", "catálogo dos Estados Unidos".
  CATALOGO_DE: { "pt-BR": "do Brasil", "en-US": "dos Estados Unidos" },

  // Plano mínimo que dá acesso a cada nível do catálogo.
  // 1 Essential, 2 Extra, 3 Deluxe (Brasil) ou Premium (EUA).
  PLANO_MINIMO: { mensal: 1, extra: 2, classicos: 3 },

  NOME_PLANO: { 0: "Não assino", 1: "Essential", 2: "Extra", 3: "Deluxe / Premium" },

  OPCOES_PADRAO: { regiao: "pt-BR", plano: 0 },

  async opcoes() {
    const o = await ext.storage.sync.get(PSPLUS.OPCOES_PADRAO);
    return { ...PSPLUS.OPCOES_PADRAO, ...o };
  },

  // Texto do selo para uma entrada do arquivo público.
  rotulo(entrada) {
    if (entrada.nivel === "mensal") return "PS Plus Essential · jogo do mês";
    if (entrada.nivel === "classicos") return `PS Plus ${entrada.rotuloLoja || "Deluxe"} · clássico`;
    return `PS Plus ${entrada.rotuloLoja || "Extra"}`;
  },

  // Página "nova issue" do repositório, já preenchida. Nada é enviado sozinho:
  // a pessoa vê o texto no GitHub e decide se envia.
  REPOSITORIO: "https://github.com/slackbot115/ps-plus-steam",

  urlIssue(titulo, corpo) {
    const q = new URLSearchParams({ title: titulo, body: corpo });
    return `${PSPLUS.REPOSITORIO}/issues/new?${q}`;
  },

  rodapeIssue(regiao) {
    const versao = ext.runtime.getManifest().version;
    return `\n---\nRegião do catálogo: ${regiao} · extensão ${versao}`;
  },

  issueSeloErrado({ appid, nomeSteam, entradas, regiao }) {
    const linhas = entradas.map((e) => `- ${PSPLUS.rotulo(e)}: "${e.nome}"`).join("\n");
    return PSPLUS.urlIssue(
      `Selo errado: ${nomeSteam} (${appid})`,
      `**Jogo na Steam:** [${nomeSteam}](https://store.steampowered.com/app/${appid}/) (App ID ${appid})\n\n` +
        `**Selo mostrado:**\n${linhas}\n\n` +
        `**O que está errado?** (marque com x)\n` +
        `- [ ] Não é o mesmo jogo\n- [ ] O jogo já saiu do PS Plus\n- [ ] O nível está errado\n- [ ] Outro:\n\n` +
        `**Detalhes (opcional):**\n` +
        PSPLUS.rodapeIssue(regiao)
    );
  },

  issueSeloFaltando({ appid, nomeSteam, regiao }) {
    return PSPLUS.urlIssue(
      `Selo faltando: ${nomeSteam} (${appid})`,
      `**Jogo na Steam:** [${nomeSteam}](https://store.steampowered.com/app/${appid}/) (App ID ${appid})\n\n` +
        `Este jogo está no PS Plus, mas a extensão não mostra o selo.\n\n` +
        `**Nome do jogo na PlayStation Store (se souber):**\n\n` +
        `**Nível (se souber):** Essential / Extra / Deluxe ou Premium\n` +
        PSPLUS.rodapeIssue(regiao)
    );
  },

  // Entre as entradas de um jogo, a que exige o plano mais barato.
  melhorEntrada(entradas) {
    return [...entradas].sort(
      (a, b) => (PSPLUS.PLANO_MINIMO[a.nivel] || 9) - (PSPLUS.PLANO_MINIMO[b.nivel] || 9)
    )[0];
  },
};
