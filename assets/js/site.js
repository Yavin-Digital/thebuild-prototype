/* The Build motion and UI layer (Orion pattern, rebuilt for The Build).
   Scroll reveals via IntersectionObserver, letter-assemble headline, rule draw-in, mobile menu,
   click-to-load YouTube player, and a site-wide Pause motion toggle. Everything is still under
   prefers-reduced-motion or when the visitor pauses motion. Content is visible with JS off. */
(function () {
  var root = document.documentElement, body = document.body;
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
  try { if (localStorage.getItem("thebuild-motion") === "off") body.classList.add("motion-off"); } catch (e) {}
  function still() { return reduce.matches || body.classList.contains("motion-off"); }
  root.classList.add("motion-ready");

  /* 1. Letter-assemble headline */
  document.querySelectorAll("[data-assemble]").forEach(function (el) {
    var text = el.textContent.replace(/\s+/g, " ").trim();
    el.setAttribute("aria-label", text);
    var i = 0;
    el.innerHTML = text.split(" ").map(function (word) {
      return '<span class="as-word" aria-hidden="true">' + word.split("").map(function (ch) {
        var n = i++, x = ((n * 37) % 23) - 11, y = ((n * 53) % 17) - 8;
        return '<span class="as-ch" style="--d:' + (n * 26) + "ms;--x:" + x + "px;--y:" + y + 'px">' + ch + "</span>";
      }).join("") + "</span>";
    }).join(" ");
    requestAnimationFrame(function () { requestAnimationFrame(function () { el.classList.add("is-assembled"); }); });
  });

  /* 2. Staggered reveals inside each band (70ms steps, capped) */
  document.querySelectorAll("main > section:not(.no-reveal)").forEach(function (section) {
    var kids = section.querySelectorAll(".label, h2, .lede, .measure > p, .card, .short, .timeline li, .actions, .player, .ep-row, .scripture, .pull, .frame, .logo-tile, .swatch, .type-spec, .btn-demo, .do-dont, .cover-card, .dl-bar, .statement blockquote");
    Array.prototype.forEach.call(kids, function (k, i) {
      if (k.closest(".hero")) return;
      k.classList.add("rise"); k.style.setProperty("--rise", Math.min(i % 6, 5) * 70 + "ms");
    });
  });
  var rules = document.querySelectorAll(".rule3");
  rules.forEach(function (r) { r.classList.add("draw"); });
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.01 });
    document.querySelectorAll(".rise, .draw").forEach(function (el) { io.observe(el); });
    var sweep = function () { document.querySelectorAll(".rise:not(.in), .draw:not(.in)").forEach(function (el) { if (el.getBoundingClientRect().top < innerHeight) el.classList.add("in"); }); };
    setTimeout(sweep, 80);
    window.addEventListener("scroll", function () { setTimeout(sweep, 400); }, { passive: true });
  } else {
    document.querySelectorAll(".rise, .draw").forEach(function (el) { el.classList.add("in"); });
  }
  window.addEventListener("beforeprint", function () { document.querySelectorAll(".rise, .draw").forEach(function (el) { el.classList.add("in"); }); });

  /* 3. Mobile menu */
  var btn = document.querySelector(".menu-btn"), menu = document.getElementById("mobile-menu");
  if (btn && menu) {
    function setOpen(open) {
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      btn.setAttribute("aria-label", open ? "Close menu" : "Open menu");
      menu.classList.toggle("open", open);
      if (open) { menu.removeAttribute("inert"); var f = menu.querySelector("a"); if (f) f.focus(); }
      else { menu.setAttribute("inert", ""); }
      document.querySelectorAll("main, .site-footer").forEach(function (el) { el.inert = open; });
    }
    setOpen(false);
    btn.addEventListener("click", function () { setOpen(btn.getAttribute("aria-expanded") !== "true"); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && btn.getAttribute("aria-expanded") === "true") { setOpen(false); btn.focus(); } });
    menu.querySelectorAll("a").forEach(function (a) { a.addEventListener("click", function () { setOpen(false); }); });
    document.addEventListener("click", function (e) { if (btn.getAttribute("aria-expanded") === "true" && !menu.contains(e.target) && !btn.contains(e.target)) setOpen(false); });
    var wide = window.matchMedia("(min-width: 64em)");
    var onWide = function () { if (wide.matches && btn.getAttribute("aria-expanded") === "true") setOpen(false); };
    if (wide.addEventListener) wide.addEventListener("change", onWide); else if (wide.addListener) wide.addListener(onWide);
  }

  /* 4. Click-to-load YouTube (keeps phones fast; nothing loads from YouTube until a tap) */
  document.querySelectorAll(".player[data-yt]").forEach(function (p) {
    var b = p.querySelector("button");
    if (!b) return;
    b.addEventListener("click", function () {
      var f = document.createElement("iframe");
      f.src = "https://www.youtube-nocookie.com/embed/" + p.getAttribute("data-yt") + "?autoplay=1&rel=0";
      f.title = p.getAttribute("data-title") || "YouTube video player";
      f.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
      f.allowFullscreen = true;
      f.referrerPolicy = "strict-origin-when-cross-origin";
      p.innerHTML = ""; p.appendChild(f); f.focus();
    });
  });

  /* 5. Pause motion toggle (persists) */
  document.querySelectorAll(".motion-toggle").forEach(function (t) {
    t.removeAttribute("aria-pressed"); /* the visible label already says what a tap does */
    function label() { var off = body.classList.contains("motion-off"); t.querySelector("span").textContent = off ? "Play motion" : "Pause motion"; }
    label();
    t.addEventListener("click", function () {
      body.classList.toggle("motion-off");
      try { localStorage.setItem("thebuild-motion", body.classList.contains("motion-off") ? "off" : "on"); } catch (e) {}
      document.querySelectorAll(".motion-toggle").forEach(function (o) { o.dispatchEvent(new Event("sync")); });
      label();
    });
    t.addEventListener("sync", label);
  });

  /* 6. Footer year */
  var y = document.querySelector("[data-year]"); if (y) y.textContent = new Date().getFullYear();
})();
