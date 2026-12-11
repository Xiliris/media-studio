/* D11 Brand Reveal V2 · TikTok 9:16 — fast-cut promo for the free D11 Essentials.
   Hook (FREE FiveM UI) → one real d11_ui screen per cut on the beat → one theme, everything matches → FREE. FOREVER. → logo + URL. */
(function () {
  const C = window.D11Cine, T = window.T, L = window.LAYOUT, { $, $$, wordsIn, punch, flash } = window.V2;
  const W = T.W, H = T.H, K = T.cuts;
  const tl = gsap.timeline({ paused: true });
  const s2 = $("#s2"), cuts = $$(".cut", s2), fl = $(".flash", s2), wash = $("#wash");
  const end = (i) => (i + 1 < K.length ? K[i + 1] : T.s2[1]);

  /* ---- hard cuts on the beat: one group visible at a time */
  cuts.forEach((c, i) => {
    tl.set(c, { visibility: i === 0 ? "visible" : "hidden" }, 0);
    if (i > 0) tl.set(c, { visibility: "visible" }, K[i]);
    tl.set(c, { visibility: "hidden" }, end(i));
    if (i > 0) { flash(tl, fl, K[i], 0.35, 0.3); punch(tl, c, K[i], 0.05); }
  });

  /* every cut: the title slams in, the real UI lands with a short zoom and keeps drifting closer */
  cuts.forEach((c, i) => {
    if (i === 0 || i === 8) return;
    const at = K[i], len = end(i) - at;
    const ttl = $$(".kt", c)[0];
    wordsIn(tl, ttl, at, { each: 0.05, dur: 0.3 });
    const items = $$(".it", c);
    tl.fromTo(items, { autoAlpha: 0, scale: 1.18, y: 40, filter: "blur(14px)" },
      { autoAlpha: 1, scale: 1, y: 0, filter: "blur(0px)", duration: 0.38, ease: "power3.out", stagger: 0.07 }, at + 0.04);
    tl.to(items, { scale: 1.045, duration: len - 0.42, ease: "none" }, at + 0.42);
    const pan = $(".pan", c);
    if (pan) tl.fromTo(pan, { x: 170 }, { x: -170, duration: len, ease: "sine.inOut", immediateRender: false }, at);
    const sub = $(".subline", c);
    if (sub) tl.fromTo(sub, { autoAlpha: 0, y: 20 }, { autoAlpha: 1, y: 0, duration: 0.35, ease: "power2.out" }, at + 0.35);
  });

  /* ---- hook: FREE slams, the ESC menu sits behind it */
  const c0 = cuts[0];
  tl.fromTo($(".hookbg", c0), { autoAlpha: 0, y: 260, rotationX: 38, transformPerspective: 1400, filter: "blur(12px)" },
    { autoAlpha: 1, y: 0, rotationX: 14, filter: "blur(0px)", duration: 1.1, ease: "power3.out" }, 0.3);
  tl.to($(".hookbg", c0), { rotationX: 8, scale: 1.04, duration: 0.2, ease: "none" }, 1.4);
  tl.fromTo($$("#hA .wi", c0), { yPercent: 0, scale: 1.7, autoAlpha: 0, filter: "blur(18px)" },
    { scale: 1, autoAlpha: 1, filter: "blur(0px)", duration: 0.45, ease: "back.out(1.6)" }, 0.08);
  flash(tl, fl, 0.12, 0.6, 0.45);
  wordsIn(tl, $("#hB", c0), 0.48, { each: 0.08, dur: 0.38 });
  tl.fromTo($("#hC", c0), { autoAlpha: 0, y: 24, scale: 1.25 }, { autoAlpha: 1, y: 0, scale: 1, duration: 0.45, ease: "power3.out" }, 0.72);

  /* the FREE tag stays up through the feature cuts */
  const eb = $(".eyebrow-tt", s2);
  tl.fromTo(eb, { autoAlpha: 0, y: -10 }, { autoAlpha: 1, y: 0, duration: 0.3 }, K[1]);
  tl.to(eb, { autoAlpha: 0, duration: 0.15 }, K[7]);

  /* ---- one theme: the whole screen swaps preset on the beat */
  const c7 = cuts[7], groups = $$(".th", c7).map((g) => $$(".sl", g)), tints = $$(".tint-tt", c7), cls = $$(".cl", c7);
  const chip = $(".chipwrap", c7);
  tl.fromTo(chip, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.3 }, K[7] + 0.3);
  T.swaps.forEach((at, k) => {
    const n = k + 1;
    groups.forEach((ls) => ls.forEach((l, j) => tl.set(l, { opacity: j === n ? 1 : 0 }, at)));
    tints.forEach((l, j) => tl.set(l, { opacity: j === n ? 1 : 0 }, at));
    cls.forEach((l, j) => tl.set(l, { opacity: j === n ? 1 : 0 }, at));
    flash(tl, fl, at, 0.55, 0.32);
    punch(tl, c7, at, 0.035);
  });
  tl.set($$("#t7b .wi", c7), { autoAlpha: 0 }, 0);
  tl.to($$("#t7a .wi", c7), { yPercent: -110, autoAlpha: 0, duration: 0.2, ease: "power2.in" }, T.themeB - 0.2);
  wordsIn(tl, $("#t7b", c7), T.themeB, { each: 0.06, dur: 0.3 });

  /* ---- offer */
  const c8 = cuts[8];
  wordsIn(tl, $("#o1", c8), K[8] + 0.02, { each: 0.07, dur: 0.3 });
  tl.fromTo($("#o2", c8), { autoAlpha: 0, scale: 1.8, filter: "blur(20px) drop-shadow(0 0 60px rgba(30,155,255,.55))" },
    { autoAlpha: 1, scale: 1, filter: "blur(0px) drop-shadow(0 0 60px rgba(30,155,255,.55))", duration: 0.45, ease: "back.out(1.5)" }, T.free);
  flash(tl, fl, T.free + 0.12, 0.7, 0.5);
  wordsIn(tl, $("#o3", c8), T.forever, { each: 0.08, dur: 0.35 });
  tl.fromTo($("#o4", c8), { autoAlpha: 0, y: 24 }, { autoAlpha: 1, y: 0, duration: 0.4, ease: "power3.out" }, T.fwchips);
  tl.to(c8, { scale: 1.04, duration: T.s2[1] - T.free - 0.6, ease: "none" }, T.free + 0.6);
  tl.fromTo(wash, { opacity: 0 }, { opacity: 0.8, duration: 0.3, ease: "power2.in", immediateRender: false }, T.s6[0] - 0.15);
  tl.to(wash, { opacity: 0, duration: 0.6, ease: "power2.out" }, T.s6[0] + 0.15);

  /* ---- end card */
  const s6 = $("#s6"), R = T.reveal, sw0 = T.s6[0] + 0.1;
  tl.fromTo($(".rig5", s6), { rotationY: -16, z: -140 }, { rotationY: 0, z: 0, duration: 1.4, ease: "power2.out" }, sw0);
  tl.fromTo($(".logo5", s6), { "--m": "-40%" }, { "--m": "110%", duration: R - sw0 + 0.2, ease: "power2.inOut" }, sw0);
  C.drawLines(tl, $$(".f5 > *", s6), sw0 - 0.1, 0.5, 0.04);
  tl.to($(".f5", s6), { opacity: 0, duration: 0.5 }, R + 0.3);
  tl.fromTo($(".floor-glow", s6), { opacity: 0 }, { opacity: 1, duration: 0.7 }, R - 0.1);
  tl.fromTo($(".c5", s6), { opacity: 0 }, { opacity: 0.8, duration: 0.6 }, R);
  tl.fromTo($(".logo5", s6), { filter: "brightness(1)" }, { filter: "brightness(1.9)", duration: 0.06, ease: "none", immediateRender: false }, R + 0.2);
  tl.to($(".logo5", s6), { filter: "brightness(1)", duration: 0.6, ease: "power2.out" }, R + 0.26);
  tl.fromTo($(".logo5 .logo-sweep i", s6), { xPercent: -260 }, { xPercent: 260, duration: 0.9, ease: "power2.inOut" }, R + 0.3);
  const wm = $(".wordmark", s6), wch = C.splitLetters(wm), mid = (wch.length - 1) / 2;
  tl.set(wm, { opacity: 1 }, R + 0.2);
  tl.fromTo(wch, { opacity: 0, x: (i) => (i - mid) * 24, filter: "blur(8px)" },
    { opacity: 1, x: 0, filter: "blur(0px)", duration: 0.8, ease: "power3.out", stagger: { each: 0.012, from: "center" } }, R + 0.22);
  const cta = $(".cta", s6);
  tl.fromTo(cta, { opacity: 0, scale: 0.8, y: 24 }, { opacity: 1, scale: 1, y: 0, duration: 0.6, ease: "back.out(1.7)" }, T.btn);
  tl.fromTo($(".cta-sheen", s6), { xPercent: -200 }, { xPercent: 520, duration: 0.9, ease: "power2.inOut" }, T.btn + 0.35);
  tl.fromTo($(".fwrow", s6), { opacity: 0 }, { opacity: 1, duration: 0.5 }, T.fw);
  tl.fromTo($(".stage", s6), { scale: 1 }, { scale: 1.04, duration: T.dur - R - 0.8, ease: "none" }, R + 0.8);
  tl.fromTo($("#fadeblack"), { opacity: 0 }, { opacity: 1, duration: T.dur - T.fadeOut, ease: "power1.in" }, T.fadeOut);

  window.__timelines = window.__timelines || {};
  window.__timelines["main"] = tl;

  /* ---- per-frame: particles, end-card streaks and flare */
  const dustCtx = C.canvas($("#fxdust"), W, H), dust = C.dust({ W, H, n: 130 });
  const fx5 = C.canvas($("#fx5"), W, H), lg5 = L.logo5;
  const streaks5 = C.streaks({ cx: lg5.cx, cy: lg5.cy, W, from: T.s6[0], to: R + 0.2, n: 6, seed: 19, spreadY: 320 });
  const grain = C.grain($("#grain"));
  function frame(t) {
    const mtl = window.__timelines && window.__timelines.main;
    if (mtl && Math.abs(mtl.time() - t) > 1e-4) mtl.seek(t, false);
    dustCtx.clearRect(0, 0, W, H);
    dust.draw(dustCtx, t, 0.7);
    if (t >= T.s6[0] - 0.05) {
      fx5.clearRect(0, 0, W, H);
      streaks5.draw(fx5, t);
      C.flare(fx5, t, { at: R + 0.2, cx: lg5.cx, cy: lg5.cy, width: 1000, life: 0.9, strength: 0.8 });
    }
    grain.render(t);
  }
  frame(0);
  C.onSeek((t) => frame(t));
})();
