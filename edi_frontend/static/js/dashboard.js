(async () => {
  try {
    const s = await api("/api/stats");
    countUp($("#total"), s.total);
    if (s.total) countUp($("#average"), s.average, (n) => "PKR " + short(n));
    $("#popular").textContent = s.popular || "—";
    lineChart($("#trend"), s.trend);
    donutChart($("#types"), s.types);
    barChart($("#city"), s.by_city);
    $("#recent").innerHTML = s.recent.map((r) =>
      `<tr><td>${esc(r.property_type)}</td><td>${esc(r.location)}</td><td>${esc(r.city)}</td><td><b>${pkr(r.price)}</b></td><td>${esc(r.created.slice(0, 10))}</td></tr>`).join("")
      || '<tr><td colspan="5">No predictions yet.</td></tr>';
  } catch (e) { toast(e.message); }
})();
