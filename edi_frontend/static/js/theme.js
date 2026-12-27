// Loaded in <head> so the saved color applies before the page paints
(function () {
  try {
    var c = localStorage.getItem("edi-color");
    if (c) document.documentElement.style.setProperty("--primary", c);
  } catch (e) {}
})();
