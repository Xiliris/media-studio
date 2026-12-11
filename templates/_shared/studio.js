/* Media Studio motion engine.
 * Builds ONE paused GSAP timeline ("main") from data attributes written by studio.py.
 * Every value is a function of timeline time: no timers, no random, no network (HyperFrames contract).
 *
 * Scene:    <div class="scene clip" data-start="S" data-duration="D" data-scene-kind="...">
 * Element:  data-in="rise|fade|scale|slam|wipe|words|letters|draw|count|type|logo|ring|flash|glint|kb|pop"
 *           data-at="seconds after scene start"  data-dur="seconds" (optional)
 *           data-out="none" keeps it on screen to the scene's end (default: exits before the cut)
 * Transition: <div class="tr clip" data-start data-duration data-kind="scan|slam|fade">
 */
(function () {
  var root = document.getElementById("root");
  var brand = document.documentElement.getAttribute("data-brand") || "d11";
  var U = Math.min(window.innerWidth, window.innerHeight) / 1080;
  var M = {
    d11: { ease: "power3.out", easeOut: "power2.in", dur: 0.7, out: 0.35, stagger: 0.08, rise: 46 },
    godzilla: { ease: "power4.out", easeOut: "power3.in", dur: 0.45, out: 0.25, stagger: 0.06, rise: 30 },
  }[brand] || { ease: "power3.out", easeOut: "power2.in", dur: 0.6, out: 0.3, stagger: 0.07, rise: 40 };

  var tl = gsap.timeline({ paused: true });
  var num = function (v, d) { var n = parseFloat(v); return isNaN(n) ? d : n; };

  var IN = {
    fade: function (el, t, d) { tl.fromTo(el, { opacity: 0 }, { opacity: 1, duration: d, ease: "none" }, t); },
    rise: function (el, t, d) { tl.fromTo(el, { opacity: 0, y: M.rise * U }, { opacity: 1, y: 0, duration: d, ease: M.ease }, t); },
    scale: function (el, t, d) { tl.fromTo(el, { opacity: 0, scale: 0.92 }, { opacity: 1, scale: 1, duration: d, ease: M.ease }, t); },
    pop: function (el, t, d) { tl.fromTo(el, { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: d * 0.8, ease: "back.out(1.6)" }, t); },
    slam: function (el, t, d) {
      tl.fromTo(el, { opacity: 0, scale: 1.55 }, { opacity: 1, scale: 1, duration: Math.min(d, 0.38), ease: "power4.in" }, t);
      shake(t + Math.min(d, 0.38));
    },
    wipe: function (el, t, d) { tl.fromTo(el, { clipPath: "inset(0% 100% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: d, ease: "power2.inOut" }, t); },
    draw: function (el, t, d) { tl.fromTo(el, { scaleX: 0, transformOrigin: "0% 50%" }, { scaleX: 1, duration: d, ease: "power2.inOut" }, t); },
    words: function (el, t, d) {
      var parts = el.querySelectorAll(".w");
      tl.fromTo(parts, { opacity: 0, y: M.rise * 0.8 * U }, { opacity: 1, y: 0, duration: d * 0.8, ease: M.ease, stagger: M.stagger }, t);
    },
    letters: function (el, t, d) {
      var parts = el.querySelectorAll(".l");
      tl.fromTo(parts, { opacity: 0, y: 14 * U }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out", stagger: Math.min(0.06, d / Math.max(parts.length, 1)) }, t);
    },
    type: function (el, t, d) {
      var n = Math.max((el.textContent || "").length, 1);
      tl.fromTo(el, { clipPath: "inset(0% 100% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: Math.min(d * 2, n * 0.035), ease: "steps(" + n + ")" }, t);
    },
    count: function (el, t, d) {
      var to = num(el.getAttribute("data-to"), 0), suffix = el.getAttribute("data-suffix") || "", o = { v: 0 };
      el.textContent = "0" + suffix;
      tl.fromTo(o, { v: 0 }, { v: to, duration: Math.max(d, 1.2), ease: "power2.out", onUpdate: function () { el.textContent = Math.round(o.v) + suffix; } }, t);
    },
    logo: function (el, t, d) {
      if (brand === "godzilla") {
        tl.fromTo(el, { opacity: 0, scale: 1.35, filter: "brightness(3)" }, { opacity: 1, scale: 1, filter: "brightness(1)", duration: 0.4, ease: "power4.in" }, t);
        shake(t + 0.4);
      } else {
        tl.fromTo(el, { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1.04, duration: 0.42, ease: "power3.in" }, t);
        tl.to(el, { scale: 1, duration: 0.5, ease: "power2.out" }, t + 0.42);
      }
    },
    ring: function (el, t, d) {
      tl.fromTo(el, { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.5, ease: "power2.out" }, t);
      tl.to(el, { opacity: 0, scale: 1.9, duration: 0.9, ease: "power2.out" }, t + 0.5);
    },
    flash: function (el, t, d) {
      tl.fromTo(el, { opacity: 0, scale: 0.3 }, { opacity: 1, scale: 1, duration: 0.08, ease: "none" }, t);
      tl.to(el, { opacity: 0, scale: 1.4, duration: 0.6, ease: "power2.out" }, t + 0.08);
    },
    glint: function (el, t, d) { tl.fromTo(el, { xPercent: -120, opacity: 1 }, { xPercent: 120, duration: 0.9, ease: "power2.inOut" }, t); },
    kb: function (el, t, d) {
      var dir = el.getAttribute("data-kb-dir") === "out" ? [1.1, 1.0] : [1.0, 1.1];
      tl.fromTo(el, { scale: dir[0], xPercent: -1.2 }, { scale: dir[1], xPercent: 1.2, duration: d, ease: "none" }, t);
    },
  };

  // Camera shake on the active scene's .shake wrapper (deterministic, decaying).
  function shake(t) {
    var host = null;
    document.querySelectorAll(".scene").forEach(function (s) {
      var a = num(s.getAttribute("data-start"), 0), b = a + num(s.getAttribute("data-duration"), 0);
      if (t >= a && t < b) host = s.querySelector(".shake");
    });
    if (!host) return;
    var amp = (brand === "godzilla" ? 16 : 7) * U, k = [1, -0.8, 0.6, -0.4, 0.2, 0];
    k.forEach(function (f, i) { tl.to(host, { x: f * amp, y: -f * amp * 0.6, duration: 0.045, ease: "none" }, t + i * 0.045); });
  }

  // Root-level videos that sit inside a scene's media frame: measure the slot once (scene forced visible), pin the video there.
  document.querySelectorAll("video[data-follow]").forEach(function (v) {
    var slot = document.getElementById(v.getAttribute("data-follow"));
    if (!slot) return;
    var scene = slot.closest(".scene"), saved = scene ? [scene.style.display, scene.style.visibility, scene.style.opacity] : null;
    if (scene) { scene.style.display = "block"; scene.style.visibility = "visible"; }
    var r = slot.getBoundingClientRect(), rr = root.getBoundingClientRect();
    if (scene) { scene.style.display = saved[0]; scene.style.visibility = saved[1]; }
    var rad = getComputedStyle(slot.closest(".media-box") || slot).borderRadius || "0px";
    v.style.left = (r.left - rr.left) + "px"; v.style.top = (r.top - rr.top) + "px";
    v.style.width = r.width + "px"; v.style.height = r.height + "px";
    v.style.borderRadius = slot.closest(".media-box.browser") ? "0 0 " + rad + " " + rad : rad;
    var t0 = num(v.getAttribute("data-start"), 0), d = num(v.getAttribute("data-duration"), 0);
    tl.fromTo(v, { opacity: 0 }, { opacity: 1, duration: M.dur, ease: "none" }, t0 + 0.35);
    tl.to(v, { opacity: 0, duration: M.out, ease: "none" }, t0 + d - M.out - 0.02);
  });

  document.querySelectorAll(".scene").forEach(function (scene, idx, all) {
    var s0 = num(scene.getAttribute("data-start"), 0);
    var sd = num(scene.getAttribute("data-duration"), 0);
    var last = idx === all.length - 1 || scene.getAttribute("data-hold-end") === "true";
    // Slow camera push-in on every scene so no stretch of the film is dead still.
    var inner = scene.querySelector(".inner");
    if (inner && scene.getAttribute("data-scene-kind") !== "logo") {
      tl.fromTo(inner, { scale: 1 }, { scale: (window.innerHeight > window.innerWidth ? 0.4 : 1) * (brand === "godzilla" ? 0.04 : 0.025) + 1, duration: sd, ease: "none" }, s0);
    }
    scene.querySelectorAll("[data-in]").forEach(function (el) {
      var kinds = el.getAttribute("data-in").split(/\s+/);
      var t = s0 + num(el.getAttribute("data-at"), 0);
      var d = num(el.getAttribute("data-dur"), kinds[0] === "kb" ? sd : M.dur);
      kinds.forEach(function (k) { if (IN[k]) IN[k](el, k === "kb" ? s0 : t, k === "kb" ? sd : d); });
      var transient = /^(ring|flash|glint|kb)$/.test(kinds[0]);
      if (!last && !transient && el.getAttribute("data-out") !== "none") {
        tl.to(el, { opacity: 0, y: -M.rise * 0.5 * U, duration: M.out, ease: M.easeOut }, s0 + sd - M.out - 0.02);
      }
    });
  });

  // Background drift for the whole film.
  var total = num(root.getAttribute("data-duration"), 10);
  var pa = document.querySelector(".bg-pool-a"), pb = document.querySelector(".bg-pool-b"), grid = document.querySelector(".bg-grid");
  if (pa) tl.fromTo(pa, { x: 0, y: 0 }, { x: 160 * U, y: 120 * U, duration: total, ease: "sine.inOut" }, 0);
  if (pb) tl.fromTo(pb, { x: 0, y: 0 }, { x: -140 * U, y: -90 * U, duration: total, ease: "sine.inOut" }, 0);
  if (grid) tl.fromTo(grid, { backgroundPosition: "0px 0px" }, { backgroundPosition: "0px " + Math.round(72 * U * 2) + "px", duration: total, ease: "none" }, 0);

  // Transitions.
  document.querySelectorAll(".tr").forEach(function (tr) {
    var t = num(tr.getAttribute("data-start"), 0), d = num(tr.getAttribute("data-duration"), 0.8), mid = t + d / 2;
    var kind = tr.getAttribute("data-kind") || (brand === "godzilla" ? "slam" : "scan");
    var veil = tr.querySelector(".tr-veil"), bar = tr.querySelector(".tr-bar"), a = tr.querySelector(".tr-a"), b = tr.querySelector(".tr-b");
    if (kind === "scan" && bar && veil) {
      tl.fromTo(bar, { xPercent: -120, opacity: 1 }, { xPercent: 640, duration: d, ease: "power2.inOut" }, t);
      tl.fromTo(veil, { opacity: 0 }, { opacity: 0.85, duration: d / 2, ease: "power1.in" }, t);
      tl.to(veil, { opacity: 0, duration: d / 2, ease: "power1.out" }, mid);
    } else if (kind === "slam" && a && b && bar) {
      tl.fromTo(a, { yPercent: -100 }, { yPercent: 0, duration: d / 2, ease: "power4.in" }, t);
      tl.fromTo(b, { yPercent: 100 }, { yPercent: 0, duration: d / 2, ease: "power4.in" }, t);
      tl.fromTo(bar, { opacity: 0, scaleY: 0.2 }, { opacity: 1, scaleY: 1, duration: 0.06, ease: "none" }, mid - 0.03);
      tl.to(bar, { opacity: 0, duration: 0.3, ease: "power2.out" }, mid + 0.03);
      tl.to(a, { yPercent: -100, duration: d / 2, ease: "power3.out" }, mid + 0.02);
      tl.to(b, { yPercent: 100, duration: d / 2, ease: "power3.out" }, mid + 0.02);
    } else if (veil) {
      tl.fromTo(veil, { opacity: 0 }, { opacity: 1, duration: d / 2, ease: "none" }, t);
      tl.to(veil, { opacity: 0, duration: d / 2, ease: "none" }, mid);
    }
  });

  window.__timelines = window.__timelines || {};
  window.__timelines["main"] = tl;
  tl.seek(0);
})();
