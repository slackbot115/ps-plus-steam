const $regiao = document.getElementById("regiao");
const $plano = document.getElementById("plano");
const $info = document.getElementById("info");

for (const [valor, nome] of Object.entries(PSPLUS.REGIOES)) $regiao.add(new Option(nome, valor));
for (const [valor, nome] of Object.entries(PSPLUS.NOME_PLANO)) $plano.add(new Option(nome, valor));

async function mostrarInfo(regiao) {
  // Pede um jogo qualquer só para garantir que o catálogo foi baixado.
  await ext.runtime.sendMessage({ tipo: "consultar", regiao, appids: [] });
  const info = await ext.runtime.sendMessage({ tipo: "info", regiao });
  if (!info) {
    $info.textContent = "Não foi possível baixar o catálogo agora.";
    return;
  }
  const quando = new Date(info.atualizado).toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" });
  $info.textContent = `${info.total} jogos da Steam no catálogo. Atualizado em ${quando}.`;
}

(async () => {
  const o = await PSPLUS.opcoes();
  $regiao.value = o.regiao;
  $plano.value = String(o.plano);
  mostrarInfo(o.regiao);
})();

$regiao.addEventListener("change", () => {
  ext.storage.sync.set({ regiao: $regiao.value });
  mostrarInfo($regiao.value);
});
$plano.addEventListener("change", () => ext.storage.sync.set({ plano: Number($plano.value) }));

// Na página de um jogo sem selo, oferece avisar que ele está faltando.
(async () => {
  const [aba] = await ext.tabs.query({ active: true, currentWindow: true });
  const appid = /^https:\/\/store\.steampowered\.com\/app\/(\d+)/.exec(aba?.url || "")?.[1];
  if (!appid) return;
  const o = await PSPLUS.opcoes();
  const achados = await ext.runtime.sendMessage({ tipo: "consultar", regiao: o.regiao, appids: [appid] });
  if (achados?.[appid]) return; // tem selo: o aviso de selo errado fica na própria faixa
  const nomeSteam =
    (await ext.tabs.sendMessage(aba.id, { tipo: "nomeDoJogo" }).catch(() => null)) ||
    (aba.title || "")
      .replace(/\s+(on|no) Steam$/i, "")
      .replace(/^(Economize|Save)\s+\d+%\s+(em|on)\s+/i, "")
      .trim() ||
    `App ${appid}`;
  document.getElementById("link-faltando").href = PSPLUS.issueSeloFaltando({
    appid, nomeSteam, regiao: PSPLUS.REGIOES[o.regiao] || o.regiao,
  });
  document.getElementById("faltando").hidden = false;
})();
