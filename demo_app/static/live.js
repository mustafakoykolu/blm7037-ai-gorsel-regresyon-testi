// Canlı öğeler: footer saati (testte maskelenir) ve dynamic_data senaryosundaki sayaç.
function pad(n) { return String(n).padStart(2, "0"); }

function timeText(d) {
  return pad(d.getHours()) + ":" + pad(d.getMinutes()) + ":" + pad(d.getSeconds());
}

function updateClock() {
  var clock = document.getElementById("footer-clock");
  if (clock) { clock.textContent = timeText(new Date()); }
}

function updateLiveOrders() {
  var count = document.getElementById("order-count");
  if (!count || !document.body.classList.contains("sc-dynamic_data")) { return; }
  var now = new Date();
  count.textContent = 1248 + (now.getMinutes() * 60 + now.getSeconds()) % 97 + 3;
  document.getElementById("last-update").textContent = "Son güncelleme: " + timeText(now);
}

document.addEventListener("DOMContentLoaded", function () {
  updateClock();
  updateLiveOrders();
  setInterval(updateClock, 1000);
  // Selenium bu işaretin varlığını bekler: sayfa ve canlı öğeler hazır.
  var ready = document.createElement("div");
  ready.id = "page-ready";
  ready.hidden = true;
  document.body.appendChild(ready);
});
