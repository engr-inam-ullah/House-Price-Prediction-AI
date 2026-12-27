(async () => {
  try {
    const a = await api("/api/analytics");
    $("#notice").hidden = !a.sample;
    barChart($("#city"), a.city);
    donutChart($("#types"), a.types);
    const trend = Object.entries(a.trend).map(([label, value]) => ({ label, value }));
    trend.length ? lineChart($("#trend"), trend) : empty($("#trend"), "Your dataset has no date_added column.");
    barChart($("#area"), a.area);
  } catch (e) { toast(e.message); }
})();
