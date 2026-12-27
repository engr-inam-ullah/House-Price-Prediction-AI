(async () => {
  try {
    const { models } = await api("/api/metrics");
    const num = (v, d) => typeof v === "number" ? v.toLocaleString("en-US", { maximumFractionDigits: d }) : "Not available";
    $("#metrics").innerHTML = models.map((m) =>
      `<tr><td><b>${esc(m.name)}</b></td><td>${num(m.r2, 3)}</td><td>${num(m.mae, 2)}</td><td>${num(m.rmse, 2)}</td></tr>`).join("");
    const r2 = Object.fromEntries(models.filter((m) => typeof m.r2 === "number").map((m) => [m.name, m.r2]));
    $("#notice").hidden = Object.keys(r2).length > 0;
    Object.keys(r2).length ? barChart($("#r2"), r2, (v) => v.toFixed(3)) : empty($("#r2"), "No results added yet.");
  } catch (e) { toast(e.message); }
})();
