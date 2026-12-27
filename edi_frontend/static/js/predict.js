const form = $("#predictForm");
let cities = {};

const fill = (select, list) => (select.innerHTML = list.map((v) => `<option>${esc(v)}</option>`).join(""));
function fillLocations() {
  $("#locations").innerHTML = (cities[form.city.value] || []).map((v) => `<option value="${esc(v)}">`).join("");
  form.location.value = (cities[form.city.value] || [""])[0];
}

(async () => {
  try {
    const o = await api("/api/options");
    cities = o.cities;
    fill(form.property_type, o.property_types);
    fill(form.city, Object.keys(cities));
    fillLocations();
  } catch (e) { toast(e.message); }
})();
form.city.onchange = fillLocations;

form.onsubmit = async (event) => {
  event.preventDefault();
  let ok = true;
  form.querySelectorAll("input,select").forEach((el) => {
    const bad = !el.checkValidity() || !el.value.trim();
    el.classList.toggle("invalid", bad);
    if (bad) ok = false;
  });
  $("#error").textContent = ok ? "" : "Please correct the highlighted fields.";
  if (!ok) return;

  const data = Object.fromEntries(new FormData(form));
  const button = form.querySelector("button");
  button.disabled = true;
  $("#result").classList.add("loading");
  $("#crore").textContent = "Calculating...";
  try {
    const r = await api("/api/predict", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) });
    countUp($("#price"), r.predicted_price, pkr);
    $("#crore").textContent = "≈ " + short(r.predicted_price);
    $("#summary").textContent = `${data.Area_in_Marla} Marla ${data.property_type} · ${data.location}, ${data.city}`;
    toast("Prediction saved to history");
  } catch (e) {
    $("#price").textContent = "PKR —";
    $("#crore").textContent = "Failed";
    $("#summary").textContent = "";
    $("#error").textContent = e.message;
  } finally {
    button.disabled = false;
    $("#result").classList.remove("loading");
  }
};
