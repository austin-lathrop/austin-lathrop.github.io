// Photo sets: size each tile by its photo's real shape, and open photos large in a viewer.
(function () {
  var section = document.getElementById("photo");
  if (!section) return;
  var links = Array.prototype.slice.call(section.querySelectorAll("a.photo-link"));

  // Each tile grows in proportion to its photo's width/height, so a row shares one height without cropping.
  links.forEach(function (a) {
    var img = a.querySelector("img");
    var tile = a.closest(".tile");
    if (!img || !tile) return;
    function setRatio() {
      if (img.naturalWidth && img.naturalHeight) {
        tile.style.setProperty("--r", (img.naturalWidth / img.naturalHeight).toFixed(3));
      }
    }
    if (img.complete) setRatio();
    img.addEventListener("load", setRatio);
  });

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
