let records = [];
function render() {
  const q = $("#filter").value.toLowerCase();
  const list = records.filter((r) => [r.created, r.city, r.location, r.property_type].join(" ").toLowerCase().includes(q));
  $("#rows").innerHTML = list.map((r, i) =>
    `<tr><td>${i + 1}</td><td>${esc(r.created.slice(0, 10))}</td><td>${esc(r.city)}</td><td>${esc(r.location)}</td><td>${esc(r.property_type)}</td>
     <td>${r.area} Marla</td><td>${r.bedrooms}</td><td><b>${pkr(r.price)}</b></td><td><button data-id="${r.id}">Delete</button></td></tr>`).join("")
    || '<tr><td colspan="9">No records found.</td></tr>';
}
$("#filter").oninput = render;
$("#rows").onclick = async (e) => {
  const id = e.target.dataset.id;
  if (!id || !confirm("Delete this record?")) return;
  try {
    await api("/api/history/" + id, { method: "DELETE" });
    records = records.filter((r) => r.id != id);
    render();
  } catch (err) { toast(err.message); }
};
(async () => {
  $("#filter").value = new URLSearchParams(location.search).get("q") || "";
  try { records = await api("/api/history"); render(); } catch (e) { toast(e.message); }
})();
