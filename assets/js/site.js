/* The Build motion engine v2 ("kinetic drafting table") + UI.
   Only transform, opacity, clip-path and SVG stroke-dashoffset move. Every hidden start state is gated by
   html.js-anim + prefers-reduced-motion:no-preference in CSS, so reduced motion, Pause motion, print and a
   failed script all show the finished page. Content is complete with JS off. */
(function () {
  window.__tbMotion = true;
  var root = document.documentElement, body = document.body;
  root.classList.add("js-anim");
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
  var fine = window.matchMedia("(hover: hover) and (pointer: fine)");
  try { if (localStorage.getItem("thebuild-motion") === "off") body.classList.add("motion-off"); } catch (e) {}
  function still() { return reduce.matches || body.classList.contains("motion-off"); }
  function each(sel, fn, ctx) { Array.prototype.forEach.call((ctx || document).querySelectorAll(sel), fn); }
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  var io = null, inView = function (el, cb, margin) { cb(el); };
  if ("IntersectionObserver" in window) {
    var cbs = new WeakMap();
    io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { var f = cbs.get(e.target); io.unobserve(e.target); if (f) f(e.target); } });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.01 });
    inView = function (el, cb) { cbs.set(el, cb); io.observe(el); };
  }
  /* sweep: anything already above the fold line (fast scroll, anchor jump) is revealed at once */
  var pending = [];
  function onEnter(el, cb) { pending.push([el, cb]); inView(el, function (t) { t.__done = 1; cb(t); }); }
  function sweep() {
    var h = innerHeight;
    pending = pending.filter(function (p) {
      if (p[0].__done) return false;
      if (p[0].getBoundingClientRect().top < h) { p[0].__done = 1; if (io) io.unobserve(p[0]); p[1](p[0]); return false; }
      return true;
    });
  }
  var addIn = function (el) { el.classList.add("in"); };

  /* ---------- 2a. Kinetic headline: split into words, slide up line by line ---------- */
  var heads = document.querySelectorAll("h1[data-assemble]");
  each("h1[data-assemble]", function (el) {
    var text = el.textContent.replace(/\s+/g, " ").trim();
    el.setAttribute("aria-label", text);
    el.innerHTML = text.split(" ").map(function (w) {
      return '<span class="kw" aria-hidden="true"><span class="kw-i">' + w.replace(/&/g, "&amp;").replace(/</g, "&lt;") + "</span></span>";
    }).join(" ");
    el.classList.add("split");
  });
  function playHeads() {
    each("h1.split", function (el) {
      var words = el.querySelectorAll(".kw"), line = -1, last = null, inLine = 0, maxD = 0;
      Array.prototype.forEach.call(words, function (w) {
        var t = w.offsetTop;
        if (last === null || Math.abs(t - last) > 4) { line++; inLine = 0; last = t; }
        var d = 120 + line * 170 + inLine * 55; inLine++; maxD = Math.max(maxD, d);
        w.firstChild.style.setProperty("--d", d + "ms");
      });
      requestAnimationFrame(function () { requestAnimationFrame(function () { el.classList.add("go"); }); });
      var wrap = el.parentNode, rule = wrap && wrap.querySelector(":scope > .rule3");
      if (rule) { rule.classList.add("snap"); rule.style.setProperty("--snapd", (maxD + 650) + "ms"); requestAnimationFrame(function () { rule.classList.add("in"); }); }
      var note = el.closest("section") && el.closest("section").querySelector(".note");
      if (note) note.style.setProperty("--nd", (maxD + 900) + "ms");
    });
  }
  var played = false;
  function playOnce() { if (!played) { played = true; playHeads(); } }
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(playOnce);
  setTimeout(playOnce, 700);

  /* ---------- 4. Staggered grid choreography ---------- */
  var RISE = ".label, .lede, .measure > p, .card, .short, .timeline li, .actions, .player, .ep-row, .scripture, .pull, .frame, .logo-tile, .swatch, .type-spec, .btn-demo, .do-dont, .cover-card, .dl-bar, .statement blockquote, .stats > div, .chapters li";
  each("main > section:not(.no-reveal)", function (section) {
    var n = 0;
    each(RISE, function (k) {
      if (k.closest(".hero") || k.closest(".rise")) return;
      var grid = k.matches(".card, .short, .swatch, .logo-tile, .stats > div");
      var i = n++;
      k.classList.add("rise");
      k.style.setProperty("--rise", (grid ? Math.min(i, 9) * 85 : Math.min(i % 6, 5) * 70) + "ms");
      if (grid) k.style.setProperty("--rot", (i % 2 ? 1.6 : -1.6) + "deg");
      onEnter(k, function (el) { el.classList.add("in"); setTimeout(function () { el.style.setProperty("--rise", "0ms"); }, 1400); });
    }, section);
  });
  /* Page-hero items (except the headline) rise too, right away */
  each(".page-hero .lede, .page-hero .actions, .page-hero .stats > div, .page-hero .frame, .hero .lede, .hero .actions, .hero .frame, .cover-card .measure, .cover-card .small, .dl-bar", function (k, i) {
    if (k.classList.contains("rise")) return;
    k.classList.add("rise"); k.style.setProperty("--rise", (500 + i * 110) + "ms");
    requestAnimationFrame(function () { requestAnimationFrame(function () { k.classList.add("in"); setTimeout(function () { k.style.setProperty("--rise", "0ms"); }, 2400); }); });
  });

  /* ---------- 2b. Section headings: curtain wipe + rule ---------- */
  each("main h2:not(.sr-only)", function (h, i) {
    h.classList.add("wipe"); onEnter(h, addIn);
  });
  /* rule3 draw-ins (non-hero) */
  each(".rule3", function (r) { if (r.closest(".hero, .page-hero, .cover-card")) return; r.classList.add("draw"); onEnter(r, addIn); });
  /* ---------- 2c. Ink notes ---------- */
  each(".note", function (n) { n.classList.add("ink"); onEnter(n, addIn); });

  /* ---------- 2d. Odometer counters ---------- */
  function odometer(el, getText, setText) {
    var final = getText(el);
    if (!/^\d+$/.test(final)) return;
    var p = el.parentNode, ds = p && getComputedStyle(p).display;
    if (ds && /flex|grid/.test(ds) && !/column/.test(getComputedStyle(p).flexDirection)) { var w = el.getBoundingClientRect().width; if (w) el.style.width = w + "px"; }
    onEnter(el, function () {
      if (still()) return;
      var digits = final.split(""), start = performance.now(), dur = 900 + digits.length * 180;
      el.classList.add("spin");
      (function tick(now) {
        var t = (now - start) / dur, out = "";
        for (var i = 0; i < digits.length; i++) {
          var lock = 0.35 + (i / digits.length) * 0.5;
          out += t >= lock ? digits[i] : String(Math.floor((now / 38 + i * 3) % 10));
        }
        if (t < 1) { setText(el, out); requestAnimationFrame(tick); }
        else { setText(el, final); el.classList.remove("spin"); }
      })(start);
    });
  }
  var txt = function (el) { return el.textContent.trim(); }, setTxt = function (el, v) { el.textContent = v; };
  each(".label .num, .section-title .num, [data-count]", function (el) { odometer(el, txt, setTxt); });
  each(".ep-num[data-n]", function (el) {
    odometer(el, function (e) { return e.getAttribute("data-n"); }, function (e, v) { e.setAttribute("data-n", v); });
  });

  /* ---------- 4b. Registration brackets + 3D tilt ---------- */
  var TILT = ".card, .short, .swatch, .logo-tile";
  each(TILT + ", .type-spec, .do-dont, .btn-demo", function (c) {
    var r = document.createElement("span"); r.className = "reg"; r.setAttribute("aria-hidden", "true");
    r.innerHTML = "<i></i><i></i><i></i><i></i>"; c.appendChild(r);
  });
  each(TILT, function (c) {
    var rect = null, raf = 0, lx = 0, ly = 0;
    c.addEventListener("pointerenter", function (e) {
      if (!fine.matches || still() || e.pointerType !== "mouse" || !c.classList.contains("in")) return;
      rect = c.getBoundingClientRect(); c.classList.add("tilt", "tilting");
    });
    c.addEventListener("pointermove", function (e) {
      if (!rect) return; lx = e.clientX; ly = e.clientY;
      if (raf) return;
      raf = requestAnimationFrame(function () {
        raf = 0; if (!rect) return;
        var px = clamp((lx - rect.left) / rect.width - 0.5, -0.5, 0.5), py = clamp((ly - rect.top) / rect.height - 0.5, -0.5, 0.5);
        c.style.transform = "perspective(900px) rotateX(" + (-py * 9).toFixed(2) + "deg) rotateY(" + (px * 11).toFixed(2) + "deg) translate3d(0,-6px,0)";
      });
    });
    c.addEventListener("pointerleave", function () {
      if (!rect) return; rect = null; c.classList.remove("tilting"); c.style.transform = "";
      setTimeout(function () { if (!rect) c.classList.remove("tilt"); }, 520);
    });
  });

  /* ---------- brand: click-to-copy hex with stamp ---------- */
  var live = document.createElement("p"); live.className = "sr-only"; live.setAttribute("aria-live", "polite"); body.appendChild(live);
  each(".hex[data-hex]", function (b) {
    var sw = b.closest(".swatch");
    b.setAttribute("aria-label", b.getAttribute("data-hex") + " Copy");
    var stamp = document.createElement("span"); stamp.className = "stamp"; stamp.setAttribute("aria-hidden", "true"); stamp.textContent = "Copied";
    if (sw) sw.appendChild(stamp);
    b.addEventListener("click", function () {
      var hex = b.getAttribute("data-hex"), done = function () {
        live.textContent = "Copied " + hex;
        if (sw) { sw.classList.remove("copied"); void sw.offsetWidth; sw.classList.add("copied"); clearTimeout(sw.__t); sw.__t = setTimeout(function () { sw.classList.remove("copied"); }, 1600); }
      };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(hex).then(done, function () { legacy(hex); done(); });
      else { legacy(hex); done(); }
    });
    if (sw) { var chip = sw.querySelector(".chip"); if (chip) { chip.style.cursor = "pointer"; chip.addEventListener("click", function () { b.click(); }); } }
  });
  function legacy(t) { try { var a = document.createElement("textarea"); a.value = t; a.setAttribute("readonly", ""); a.style.position = "fixed"; a.style.opacity = "0"; body.appendChild(a); a.select(); document.execCommand("copy"); a.remove(); } catch (e) {} }

  /* ---------- 5a. Magnetic buttons ---------- */
  each(".btn", function (b) {
    b.addEventListener("pointermove", function (e) {
      if (!fine.matches || still() || e.pointerType !== "mouse") return;
      var r = b.getBoundingClientRect();
      b.style.setProperty("--mx", (((e.clientX - r.left) / r.width - 0.5) * 12).toFixed(1) + "px");
      b.style.setProperty("--my", (((e.clientY - r.top) / r.height - 0.5) * 10).toFixed(1) + "px");
    });
    b.addEventListener("pointerleave", function () { b.style.removeProperty("--mx"); b.style.removeProperty("--my"); });
  });

  /* ---------- 5b. VU meters run only while on screen ---------- */
  if ("IntersectionObserver" in window) {
    var vio = new IntersectionObserver(function (es) { es.forEach(function (e) { e.target.classList.toggle("on", e.isIntersecting); }); });
    each(".vu", function (v) { vio.observe(v); });
  } else each(".vu", function (v) { v.classList.add("on"); });

  /* ---------- 5c. Nav sliding indicator ---------- */
  each(".nav", function (nav) {
    var ind = document.createElement("span"), node = document.createElement("span");
    ind.className = "nav-ind"; node.className = "nav-node"; ind.setAttribute("aria-hidden", "true"); node.setAttribute("aria-hidden", "true");
    nav.appendChild(ind); nav.appendChild(node); nav.classList.add("has-ind");
    var cur = nav.querySelector('a[aria-current="page"]');
    function moveTo(a) {
      if (!a) { nav.classList.remove("show"); return; }
      var nr = nav.getBoundingClientRect(), r = a.getBoundingClientRect(), x = r.left - nr.left;
      ind.style.transform = "translate3d(" + x + "px,0,0) scaleX(" + (r.width / 100) + ")";
      node.style.transform = "translate3d(" + (x + r.width) + "px,0,0)";
      nav.classList.add("show");
    }
    each("a:not(.btn)", function (a) {
      a.addEventListener("pointerenter", function () { moveTo(a); });
      a.addEventListener("focus", function () { moveTo(a); });
    }, nav);
    nav.addEventListener("pointerleave", function () { moveTo(cur); });
    nav.addEventListener("focusout", function (e) { if (!nav.contains(e.relatedTarget)) moveTo(cur); });
    var place = function () { var t = ind.style.transition, u = node.style.transition; ind.style.transition = node.style.transition = "none"; moveTo(cur); void ind.offsetWidth; ind.style.transition = t; node.style.transition = u; };
    place(); window.addEventListener("resize", place); if (document.fonts) document.fonts.ready.then(place);
  });

  /* ---------- Band drafting marks ---------- */
  each("main > section.band:not(.hero):not(.cover-page)", function (s) {
    s.insertAdjacentHTML("afterbegin", '<span class="bt" aria-hidden="true"></span><span class="xh l" aria-hidden="true"></span><span class="xh r" aria-hidden="true"></span>');
    onEnter(s, function (el) { el.classList.add("marks-in"); });
  });

  /* ---------- 1 + 3. One frame loop: ruler, blueprint parallax, tapes ---------- */
  var header = document.querySelector(".site-header");
  var readout = document.querySelector(".ruler-read b");
  var bps = Array.prototype.slice.call(document.querySelectorAll(".bp"));
  var tapes = [];
  each(".tape", function (t) {
    var rec = { el: t, vis: false, tracks: [] };
    each(".tape-track", function (tr) {
      var runs = tr.querySelectorAll(".tape-run");
      rec.tracks.push({ el: tr, run: runs[0], w: 0, x: 0, dir: +tr.getAttribute("data-dir") || -1, speed: +tr.getAttribute("data-speed") || 40 });
    }, t);
    tapes.push(rec);
  });
  function measureTapes() {
    tapes.forEach(function (rec) {
      rec.tracks.forEach(function (tk) {
        tk.w = tk.run.getBoundingClientRect().width;
        var need = rec.el.getBoundingClientRect().width * 1.25, have = tk.el.querySelectorAll(".tape-run").length;
        while (tk.w && tk.w * (have - 1) < need && have < 8) { tk.el.appendChild(tk.run.cloneNode(true)); have++; }
        Array.prototype.forEach.call(tk.el.querySelectorAll(".tape-run"), function (r, k) { if (k) r.style.transform = "translate3d(" + (k * 100) + "%,0,0)"; });
      });
    });
  }
  measureTapes();
  var tapesReady = function () { tapes.forEach(function (r) { r.el.classList.add("ready"); }); measureTapes(); };
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(tapesReady); else tapesReady();
  setTimeout(tapesReady, 3000);
  window.addEventListener("resize", measureTapes);
  if (document.fonts) document.fonts.ready.then(measureTapes);
  if ("IntersectionObserver" in window) {
    var tio = new IntersectionObserver(function (es) { es.forEach(function (e) { tapes.forEach(function (r) { if (r.el === e.target) r.vis = e.isIntersecting; }); }); }, { rootMargin: "100px 0px" });
    tapes.forEach(function (r) { tio.observe(r.el); });
  } else tapes.forEach(function (r) { r.vis = true; });

  var px = 0, py = 0, tpx = 0, tpy = 0, lastY = scrollY, vel = 0, flow = 1, lastT = performance.now(), lastPct = -1;
  window.addEventListener("pointermove", function (e) {
    if (!fine.matches || e.pointerType !== "mouse") return;
    tpx = e.clientX / innerWidth - 0.5; tpy = e.clientY / innerHeight - 0.5;
  }, { passive: true });
  var sweepT = 0;
  window.addEventListener("scroll", function () { clearTimeout(sweepT); sweepT = setTimeout(sweep, 120); }, { passive: true });
  setTimeout(sweep, 80);

  function frame(now) {
    var dt = Math.min(64, now - lastT) || 16; lastT = now;
    var y = scrollY, max = Math.max(1, root.scrollHeight - innerHeight), p = clamp(y / max, 0, 1);
    var dy = y - lastY; lastY = y;
    if (header) {
      header.style.setProperty("--p", p.toFixed(4));
      root.classList.toggle("scrolled", y > 24);
      var pct = Math.round(p * 100);
      if (readout && pct !== lastPct) { readout.textContent = ("00" + pct).slice(-3); lastPct = pct; }
    }
    if (still()) {
      tapes.forEach(function (r) { r.tracks.forEach(function (tk) { if (tk.el.style.transform) tk.el.style.transform = ""; }); });
      requestAnimationFrame(frame); return;
    }
    /* blueprint: cursor parallax (desktop) + scroll parallax (all) */
    px += (tpx - px) * 0.06; py += (tpy - py) * 0.06;
    bps.forEach(function (svg) {
      var sec = svg.parentNode, r = sec.getBoundingClientRect();
      if (r.bottom < 0 || r.top > innerHeight) return;
      var sy = clamp(-r.top / Math.max(1, r.height), -1, 1);
      sec.style.setProperty("--px", px.toFixed(4)); sec.style.setProperty("--py", py.toFixed(4)); sec.style.setProperty("--sy", sy.toFixed(4));
    });
    /* tapes: base glide, boosted and reversed by scroll velocity, skewed by speed */
    vel += ((dy / dt) * 16 - vel) * 0.18;
    var target = clamp(1 + vel * 0.09, -7, 9);
    flow += (target - flow) * 0.07;
    var skew = clamp((flow - 1) * -0.9, -8, 8);
    tapes.forEach(function (rec) {
      if (!rec.vis) return;
      rec.tracks.forEach(function (tk) {
        if (!tk.w) return;
        tk.x += tk.speed * tk.dir * flow * dt / 1000;
        tk.x = ((tk.x % tk.w) + tk.w) % tk.w;
        tk.el.style.transform = "translate3d(" + (-tk.x).toFixed(2) + "px,0,0) skewX(" + (skew * tk.dir * -1).toFixed(2) + "deg)";
      });
    });
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
  window.addEventListener("beforeprint", function () { each(".rise, .draw, h2.wipe, .note", addIn); each("main > section.band", function (s) { s.classList.add("marks-in"); }); });

  /* ---------- Mobile menu ---------- */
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

  /* ---------- Click-to-load YouTube ---------- */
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

  /* ---------- Pause motion toggle (persists) ---------- */
  document.querySelectorAll(".motion-toggle").forEach(function (t) {
    t.removeAttribute("aria-pressed");
    function label() { var off = body.classList.contains("motion-off"); t.querySelector("span").textContent = off ? "Play motion" : "Pause motion"; }
    label();
    t.addEventListener("click", function () {
      body.classList.toggle("motion-off");
      try { localStorage.setItem("thebuild-motion", body.classList.contains("motion-off") ? "off" : "on"); } catch (e) {}
      document.querySelectorAll(".motion-toggle").forEach(function (o) { o.dispatchEvent(new Event("sync")); });
      each(".tilt", function (c) { c.style.transform = ""; c.classList.remove("tilt", "tilting"); });
      label();
    });
    t.addEventListener("sync", label);
  });

  var yr = document.querySelector("[data-year]"); if (yr) yr.textContent = new Date().getFullYear();
})();
