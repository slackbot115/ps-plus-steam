const ext = globalThis.browser ?? globalThis.chrome;

// Baixa o arquivo da região no GitHub Pages e guarda por 12 horas.
// A consulta é feita aqui, no navegador: nenhum dado da página sai daqui.

const BASE = "https://slackbot115.github.io/ps-plus-steam/";
const VALIDADE_MS = 12 * 60 * 60 * 1000;

const emAndamento = new Map(); // regiao -> Promise, evita baixar duas vezes ao mesmo tempo

async function catalogo(regiao) {
  const chave = `catalogo:${regiao}`;
  const guardado = (await ext.storage.local.get(chave))[chave];
  if (guardado && Date.now() - guardado.baixadoEm < VALIDADE_MS) return guardado.jogos;

  if (!emAndamento.has(regiao)) {
    emAndamento.set(regiao, (async () => {
      try {
        const r = await fetch(`${BASE}${regiao}.json`, { cache: "no-cache" });
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        const dados = await r.json();
        await ext.storage.local.set({
          [chave]: { baixadoEm: Date.now(), atualizado: dados.atualizado, jogos: dados.jogos },
        });
        return dados.jogos;
      } catch (e) {
        console.warn("PS Plus na Steam: falha ao baixar o catálogo", e);
        // Sem rede: usa o que tiver, mesmo vencido.
        return guardado ? guardado.jogos : {};
      } finally {
        emAndamento.delete(regiao);
      }
    })());
  }
  return emAndamento.get(regiao);
}

ext.runtime.onMessage.addListener((msg, _remetente, responder) => {
  if (msg?.tipo === "consultar") {
    catalogo(msg.regiao).then((jogos) => {
      const achados = {};
      for (const id of msg.appids) if (jogos[id]) achados[id] = jogos[id];
      responder(achados);
    });
    return true; // resposta assíncrona
  }
  if (msg?.tipo === "info") {
    const chave = `catalogo:${msg.regiao}`;
    ext.storage.local.get(chave).then((g) => {
      const c = g[chave];
      responder(c ? { atualizado: c.atualizado, total: Object.keys(c.jogos).length } : null);
    });
    return true;
  }
});
