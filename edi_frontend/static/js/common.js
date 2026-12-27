const $ = (s) => document.querySelector(s);
const DEFAULT_COLOR = "#0f9b8e";

// Always escape text that came from users or files before putting it in HTML
const esc = (v) => String(v).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const pkr = (n) => "PKR " + Math.round(n).toLocaleString("en-US");
const short = (n) => n >= 1e7 ? (n / 1e7).toFixed(2) + " Cr" : n >= 1e5 ? (n / 1e5).toFixed(1) + " Lac" : Math.round(n).toLocaleString("en-US");

async function api(url, options) {
  let res, data;
  try {
    res = await fetch(url, options);
    data = await res.json();
  } catch (e) {
    throw new Error("Server not reachable or sent a bad response");
  }
  if (!res.ok) throw new Error(data.error || "Request failed");
  return data;
}

function toast(msg) {
  const t = $("#toast");
  t.textContent = msg;
  t.classList.add("show");
  setTimeout(() => t.classList.remove("show"), 3000);
}

function countUp(el, to, format = (n) => Math.round(n).toLocaleString("en-US")) {
  const start = performance.now();
  (function step(now) {
    const p = Math.max(0, Math.min((now - start) / 900, 1));
    el.textContent = format(to * (1 - Math.pow(1 - p, 3)));
    if (p < 1) requestAnimationFrame(step);
  })(start);
}

/* ---------- Animated charts (no external library, follow the theme color) ---------- */
const empty = (el, msg = "No data yet. Make a prediction first.") => (el.innerHTML = `<div class="empty">${msg}</div>`);

function barChart(el, data, format = short) {
  const entries = Object.entries(data);
  if (!entries.length) return empty(el);
  const max = Math.max(...entries.map((e) => e[1]), 0) || 1;
  el.innerHTML = '<div class="bars">' + entries.map(([k, v], i) =>
    `<div class="bar" title="${esc(k)}: ${format(v)}"><b>${format(v)}</b><i style="height:${Math.max(v, 0) / max * 75}%;animation-delay:${i * .1}s"></i><span>${esc(k)}</span></div>`).join("") + "</div>";
}

function donutChart(el, data) {
  const entries = Object.entries(data);
  const total = entries.reduce((s, e) => s + e[1], 0);
  if (!total) return empty(el);
  const colors = ["var(--primary)", "#f5a524", "var(--dark)", "var(--bright)", "#94a3b8"];
  let at = 0;
  const stops = entries.map(([, v], i) => {
    const from = at;
    at += v / total * 100;
    return `${colors[i % 5]} ${from}% ${at}%`;
  });
  el.innerHTML = `<div class="donut-wrap"><div class="donut" style="background:conic-gradient(${stops})"></div><div class="legend">` +
    entries.map(([k, v], i) => `<div><i style="background:${colors[i % 5]}"></i>${esc(k)} <b>${Math.round(v / total * 100)}%</b></div>`).join("") + "</div></div>";
}

function lineChart(el, points) {
  if (!points.length) return empty(el);
  const W = 600, H = 200, max = Math.max(...points.map((p) => p.value)) * 1.15 || 1;
  const x = (i) => points.length === 1 ? W / 2 : 30 + i * (W - 60) / (points.length - 1);
  const y = (v) => H - 25 - v / max * (H - 45);
  el.innerHTML = `<svg class="line" viewBox="0 0 ${W} ${H}">
    <polyline pathLength="1" points="${points.map((p, i) => x(i) + "," + y(p.value)).join(" ")}"/>` +
    points.map((p, i) => `<circle cx="${x(i)}" cy="${y(p.value)}" r="5"><title>${esc(p.label)}: ${pkr(p.value)}</title></circle>
      <text x="${x(i)}" y="${y(p.value) - 12}" text-anchor="middle">${short(p.value)}</text>
      <text x="${x(i)}" y="${H - 4}" text-anchor="middle">${esc(p.label)}</text>`).join("") + "</svg>";
}

/* ---------- Color changer ---------- */
const panel = $("#themePanel");
function setColor(c) {
  document.documentElement.style.setProperty("--primary", c);
  $("#customColor").value = c;
  try { localStorage.setItem("edi-color", c); } catch (e) {}
}
try { $("#customColor").value = localStorage.getItem("edi-color") || DEFAULT_COLOR; } catch (e) {}
$("#themeBtn").onclick = () => (panel.hidden = !panel.hidden);
panel.querySelectorAll("[data-color]").forEach((b) => (b.onclick = () => setColor(b.dataset.color)));
$("#customColor").oninput = (e) => setColor(e.target.value);
$("#resetColor").onclick = () => setColor(DEFAULT_COLOR);

/* ---------- Mobile menu and profile photo ---------- */
$("#menuBtn").onclick = (e) => { e.stopPropagation(); $("#sidebar").classList.toggle("open"); };
document.addEventListener("click", (e) => {
  if (!$("#sidebar").contains(e.target)) $("#sidebar").classList.remove("open");
  if (!panel.contains(e.target) && !$("#themeBtn").contains(e.target)) panel.hidden = true;
});
function showPhoto(src) {
  document.querySelectorAll("[data-avatar]").forEach((a) => { a.style.backgroundImage = `url(${src})`; a.textContent = ""; });
}
try { const p = localStorage.getItem("edi-photo"); if (p) showPhoto(p); } catch (e) {}
