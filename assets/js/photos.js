// Photo sets: lay each set out in rows that keep every photo's real shape, and open photos large in a viewer.
(function () {
  var section = document.getElementById("photo");
  if (!section) return;
  var links = Array.prototype.slice.call(section.querySelectorAll("a.photo-link"));

  var TARGET = 300;     // preferred row height, px
  var MAX_H = 480;      // a row never grows taller than this (a lone tall photo stays left-aligned)
  var GAP = 12;         // matches .photo-row gap
  var phone = window.matchMedia("(max-width: 720px)");

  function ratio(tile) {
    var r = parseFloat(tile.style.getPropertyValue("--r"));
    return r > 0 ? r : 1.5;
  }

  // Split one set's photos into rows that all fill the width and stay as close to TARGET height as possible.
  function layoutRow(row) {
    var tiles = Array.prototype.slice.call(row.querySelectorAll(".tile"));
    if (phone.matches || !tiles.length) {
      row.classList.remove("is-laid");
      tiles.forEach(function (t) { t.style.flex = ""; t.style.marginRight = ""; });
      return;
    }
    var W = row.clientWidth;
    var rs = tiles.map(ratio);
    var n = tiles.length;
    var best = [0], cut = [0];
    function height(i, j) { // photos i..j-1 in one row
      var sum = 0;
      for (var k = i; k < j; k++) sum += rs[k];
      return Math.min(MAX_H, (W - GAP * (j - i - 1)) / sum);
    }
    for (var j = 1; j <= n; j++) {
      best[j] = Infinity;
      for (var i = 0; i < j; i++) {
        var d = height(i, j) - TARGET;
        var cost = best[i] + d * d;
        if (cost < best[j]) { best[j] = cost; cut[j] = i; }
      }
    }
    var rows = [];
    for (var end = n; end > 0; end = cut[end]) rows.unshift([cut[end], end]);
    rows.forEach(function (rg) {
      var h = height(rg[0], rg[1]);
      var used = GAP * (rg[1] - rg[0] - 1);
      for (var k = rg[0]; k < rg[1]; k++) {
        var w = Math.floor(rs[k] * h * 100) / 100;
        used += w;
        tiles[k].style.flex = "0 0 " + w + "px";
        tiles[k].style.marginRight = "";
      }
      // A row held at MAX_H doesn't reach the edge: pad its last photo so the next row can't move up into the gap.
      if (W - used > 1) tiles[rg[1] - 1].style.marginRight = Math.floor(W - used) + "px";
    });
    row.classList.add("is-laid");
  }

  var rowsEls = Array.prototype.slice.call(section.querySelectorAll(".photo-row"));
  function layoutAll() { rowsEls.forEach(layoutRow); }
  var pending = 0;
  function schedule() {
    cancelAnimationFrame(pending);
    pending = requestAnimationFrame(layoutAll);
  }

  links.forEach(function (a) {
    var img = a.querySelector("img");
    var tile = a.closest(".tile");
    if (!img || !tile) return;
    function setRatio() {
      if (img.naturalWidth && img.naturalHeight) {
        tile.style.setProperty("--r", (img.naturalWidth / img.naturalHeight).toFixed(3));
        schedule();
      }
    }
    if (img.complete) setRatio();
    img.addEventListener("load", setRatio);
  });
  layoutAll();
  window.addEventListener("resize", schedule);
  if (phone.addEventListener) phone.addEventListener("change", schedule);

  var box = document.getElementById("lightbox");
  if (!box || typeof box.showModal !== "function" || !links.length) return;
  var figure = box.querySelector(".lb-figure");
  var count = box.querySelector(".lb-count");
  var big = document.createElement("img");
  figure.insertBefore(big, count);
  var index = 0;
  var opener = null;

  function show(i) {
    index = (i + links.length) % links.length;
    var thumb = links[index].querySelector("img");
    big.src = links[index].getAttribute("href");
    big.alt = thumb ? thumb.alt : "";
    count.textContent = (index + 1) + " / " + links.length;
  }

  links.forEach(function (a, i) {
    a.addEventListener("click", function (e) {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
      e.preventDefault();
      opener = a;
      show(i);
      box.showModal();
    });
  });

  box.querySelector(".lb-prev").addEventListener("click", function () { show(index - 1); });
  box.querySelector(".lb-next").addEventListener("click", function () { show(index + 1); });
  box.querySelector(".lb-close").addEventListener("click", function () { box.close(); });
  box.addEventListener("keydown", function (e) {
    if (e.key === "ArrowLeft") { e.preventDefault(); show(index - 1); }
    else if (e.key === "ArrowRight") { e.preventDefault(); show(index + 1); }
  });
  // A click on the dark area around the photo closes the viewer.
  box.addEventListener("click", function (e) { if (e.target === box) box.close(); });
  box.addEventListener("close", function () {
    if (opener) opener.focus();
  });
})();
