/* Photo carousel: Previous/Next buttons, arrow keys and the "3 / 17" counter.
   Without this script the photos are still a swipeable, scrollable strip. */
(function () {
  var roots = document.querySelectorAll(".carousel");
  Array.prototype.forEach.call(roots, function (root) {
    var track = root.querySelector(".carousel-track");
    var controls = root.querySelector(".carousel-controls");
    if (!track || !controls) return;
    var slides = Array.prototype.slice.call(track.querySelectorAll(".slide"));
    if (slides.length < 2) return;
    var prev = controls.querySelector(".carousel-prev");
    var next = controls.querySelector(".carousel-next");
    var now = controls.querySelector(".now");
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    function current() {
      var x = track.scrollLeft, best = 0, dist = Infinity;
      slides.forEach(function (s, i) {
        var d = Math.abs(s.offsetLeft - x);
        if (d < dist) { dist = d; best = i; }
      });
      return best;
    }
    var target = null, settle = 0;
    function here() { return target === null ? current() : target; }
    function go(i) {
      i = Math.max(0, Math.min(slides.length - 1, i));
      target = i;
      window.clearTimeout(settle);
      settle = window.setTimeout(function () { target = null; }, 700);
      track.scrollTo({ left: slides[i].offsetLeft, behavior: reduce ? "auto" : "smooth" });
    }
    function setDisabled(btn, off) {
      if (off) btn.setAttribute("aria-disabled", "true"); else btn.removeAttribute("aria-disabled");
    }
    var shown = -1;
    function update() {
      var i = current();
      if (i === shown) return;
      shown = i;
      now.textContent = String(i + 1);
      setDisabled(prev, i === 0);
      setDisabled(next, i === slides.length - 1);
    }

    var pending = false;
    track.addEventListener("scroll", function () {
      if (pending) return;
      pending = true;
      window.requestAnimationFrame(function () { pending = false; update(); });
    }, { passive: true });
    prev.addEventListener("click", function () { go(here() - 1); });
    next.addEventListener("click", function () { go(here() + 1); });
    track.addEventListener("scrollend", function () { target = null; });
    track.addEventListener("keydown", function (e) {
      if (e.key === "ArrowLeft") { e.preventDefault(); go(here() - 1); }
      else if (e.key === "ArrowRight") { e.preventDefault(); go(here() + 1); }
      else if (e.key === "Home") { e.preventDefault(); go(0); }
      else if (e.key === "End") { e.preventDefault(); go(slides.length - 1); }
    });

    controls.hidden = false;
    root.classList.add("is-ready");
    update();
  });
})();
