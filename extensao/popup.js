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
