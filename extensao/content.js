// Coloca o selo do PS Plus nas páginas da loja da Steam.
//
// Regra para as listas: todo link para /app/<id> que tem imagem é a capa de um jogo
// (busca, lista de desejos, promoções, carrosséis, recomendações). A página do
// próprio jogo ganha uma faixa acima da área de compra.

(() => {
  const ATRIB = "data-psplus-appid";
  const INICIO_COLETA = "2026-12-19"; // antes disso não há histórico: "desde" não diz nada
  const conhecidos = new Map(); // appid -> entradas[] ou null (não está no PS Plus)
  let opcoes = PSPLUS.OPCOES_PADRAO;

  const appidDoLink = (href) => {
    const m = /\/app\/(\d+)/.exec(href || "");
    return m ? m[1] : null;
  };

  function nomeDoPlano(entrada) {
    // No Brasil o nível mais alto se chama Deluxe; nos EUA, Premium. Usa o que a loja disse.
    if (entrada.nivel === "classicos") return entrada.rotuloLoja || "Deluxe";
    if (entrada.nivel === "mensal") return "Essential";
    return entrada.rotuloLoja || "Extra";
  }

  const incluidoNoPlano = (entrada) => opcoes.plano >= (PSPLUS.PLANO_MINIMO[entrada.nivel] || 9);

  function dataBR(iso) {
    const [a, m, d] = iso.split("-");
    return `${d}/${m}/${a}`;
  }

  // ---------- selo nas capas ----------

  function seloCapa(entradas) {
    const e = PSPLUS.melhorEntrada(entradas);
    const el = document.createElement("span");
    el.className = "psplus-selo" + (incluidoNoPlano(e) ? " psplus-incluido" : "");
    el.textContent = incluidoNoPlano(e) ? "No seu PS Plus" : `PS Plus ${nomeDoPlano(e)}`;
    el.title = entradas.map(PSPLUS.rotulo).join("\n");
    return el;
  }

  function marcarCapa(link, appid) {
    link.querySelectorAll(":scope .psplus-selo").forEach((s) => s.remove());
    link.setAttribute(ATRIB, appid);
    const entradas = conhecidos.get(appid);
    if (!entradas) return;
    const img = link.querySelector("img");
    const moldura = img?.parentElement || link;
    if (getComputedStyle(moldura).position === "static") moldura.classList.add("psplus-moldura");
    moldura.appendChild(seloCapa(entradas));
  }

  // ---------- faixa na página do jogo ----------

  function nomeDoJogoNaPagina() {
    return (
      document.querySelector("#appHubAppName")?.textContent?.trim() ||
      document.title.replace(/\s+(on|no) Steam$/i, "").trim()
    );
  }

  function faixaDoJogo(appid) {
    document.querySelector(".psplus-faixa")?.remove();
    const entradas = conhecidos.get(appid);
    if (!entradas) return;
    const e = PSPLUS.melhorEntrada(entradas);
    const regiao = PSPLUS.CATALOGO_DE[opcoes.regiao] || opcoes.regiao;

    const faixa = document.createElement("div");
    faixa.className = "psplus-faixa" + (incluidoNoPlano(e) ? " psplus-incluido" : "");

    const titulo = document.createElement("strong");
    titulo.textContent = incluidoNoPlano(e)
      ? `Você já tem este jogo no PS Plus ${nomeDoPlano(e)} (console)`
      : `Este jogo está no PS Plus ${nomeDoPlano(e)}`;
    faixa.appendChild(titulo);

    const detalhe = document.createElement("span");
    const partes = [`${PSPLUS.rotulo(e)}, catálogo ${regiao}`];
    if (e.desde > INICIO_COLETA) partes.push(`no catálogo desde ${dataBR(e.desde)}`);
    if (!incluidoNoPlano(e)) partes.push(`a partir do plano ${nomeDoPlano(e)}`);
    partes.push("para jogar no PS4 ou PS5, não no PC");
    detalhe.textContent = partes.join(" · ");
    faixa.appendChild(detalhe);

    const reportar = document.createElement("a");
    reportar.className = "psplus-reportar";
    reportar.textContent = "Selo errado? Avise";
    reportar.title = "Abre uma issue no GitHub já preenchida. Você confere antes de enviar.";
    reportar.target = "_blank";
    reportar.rel = "noopener noreferrer";
    reportar.href = PSPLUS.issueSeloErrado({
      appid,
      nomeSteam: nomeDoJogoNaPagina(),
      entradas,
      regiao: PSPLUS.REGIOES[opcoes.regiao] || opcoes.regiao,
    });
    faixa.appendChild(reportar);

    const alvo =
      document.querySelector("#game_area_purchase") ||
      document.querySelector(".page_content_ctn .page_content");
    alvo?.parentElement?.insertBefore(faixa, alvo);
  }

  // ---------- coleta e consulta ----------

  function capasNaPagina() {
    const capas = [];
    for (const a of document.querySelectorAll('a[href*="/app/"]')) {
      if (!a.querySelector("img")) continue;
      const appid = appidDoLink(a.getAttribute("href"));
      // Na página do jogo, os links para ele mesmo (recompensas, DLC) já têm a faixa.
      if (appid === appidDaPagina) continue;
      // A Steam recicla elementos ao rolar e troca o link: refaz se o appid mudou.
      if (appid && a.getAttribute(ATRIB) !== appid) capas.push([a, appid]);
    }
    return capas;
  }

  async function consultar(appids) {
    const novos = [...new Set(appids)].filter((id) => !conhecidos.has(id));
    if (!novos.length) return;
    const achados = await ext.runtime.sendMessage({
      tipo: "consultar",
      regiao: opcoes.regiao,
      appids: novos,
    });
    for (const id of novos) conhecidos.set(id, achados?.[id] || null);
  }

  const appidDaPagina = appidDoLink(location.pathname);

  async function processar() {
    const capas = capasNaPagina();
    const ids = capas.map(([, id]) => id);
    if (appidDaPagina && !document.querySelector(".psplus-faixa")) ids.push(appidDaPagina);
    if (!ids.length) return;
    await consultar(ids);
    for (const [link, id] of capas) marcarCapa(link, id);
    if (appidDaPagina && !document.querySelector(".psplus-faixa")) faixaDoJogo(appidDaPagina);
  }

  function refazerTudo() {
    conhecidos.clear();
    document.querySelectorAll(".psplus-selo, .psplus-faixa").forEach((e) => e.remove());
    document.querySelectorAll(`[${ATRIB}]`).forEach((e) => e.removeAttribute(ATRIB));
    processar();
  }

  // No máximo uma passada por segundo, por mais que a página mude.
  let agendado = false;
  function agendar() {
    if (agendado) return;
    agendado = true;
    setTimeout(() => {
      agendado = false;
      processar().catch((e) => console.warn("PS Plus na Steam:", e));
    }, 1000);
  }

  // O popup pede o nome do jogo aberto (o título da aba traz texto de promoção).
  ext.runtime.onMessage.addListener((msg, _r, responder) => {
    if (msg?.tipo === "nomeDoJogo") responder(nomeDoJogoNaPagina());
  });

  ext.storage.onChanged.addListener(async (mudou, area) => {
    if (area === "sync" && (mudou.regiao || mudou.plano)) {
      opcoes = await PSPLUS.opcoes();
      refazerTudo();
    }
  });

  (async () => {
    opcoes = await PSPLUS.opcoes();
    await processar();
    new MutationObserver(agendar).observe(document.body, { childList: true, subtree: true });
  })();
})();
