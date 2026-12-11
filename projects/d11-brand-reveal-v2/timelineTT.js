/* D11 Brand Reveal V2 · TikTok 9:16 — one strong UI moment.
   A single huge d11_ui panel rises out of the dark, the camera orbits it in 3D and pushes into its toggles,
   the theme changes on the beat (whole scene recolours), then the panel flies off into the logo + URL. */
(function () {
  const C = window.D11Cine, T = window.T, L = window.LAYOUT, { $, $$, wordsIn, wordsOut, punch, flash, moveBlur } = window.V2;
  const W = T.W, H = T.H, M = T.morphs;
  const tl = gsap.timeline({ paused: true });
  const s2 = $("#s2"), rig = $(".rig", s2), stage2 = $(".stage", s2), wash = $("#wash");

  /* ---- the panel arrives: slow, out of the dark */
  tl.fromTo(rig, { rotationY: -38, rotationX: 12, x: 0, y: 80, z: -520 },
    { rotationY: -14, rotationX: 6, y: 0, z: 0, duration: 1.8, ease: "power3.out" }, 0);
  tl.fromTo($(".halo-tt", s2), { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 1.2, ease: "power2.out" }, 0.5);
  tl.fromTo($(".scrim-t", s2), { opacity: 0 }, { opacity: 1, duration: 0.6 }, 0.6);
  wordsIn(tl, $("#tA"), T.tA[0], { each: 0.14, dur: 0.8 });
  wordsOut(tl, $("#tA"), T.tA[1] - 0.25);
  const chip = $(".chipwrap", s2);
  tl.fromTo(chip, { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: 0.4, ease: "power2.out" }, M[0] - 0.2);
  tl.to(chip, { opacity: 0, duration: 0.25 }, T.tA[1] - 0.25);
  tl.to(chip, { opacity: 1, duration: 0.3 }, T.pull[1]);

  /* ---- camera: orbit, push into the toggles, pull back, orbit */
  tl.to(rig, { rotationY: 10, rotationX: 4, z: 90, duration: T.close[0] - 1.8, ease: "sine.inOut" }, 1.8);
  tl.to(rig, { x: -10, y: -150, z: 520, rotationY: -4, rotationX: 2, duration: T.close[1] - T.close[0], ease: "power3.inOut" }, T.close[0]);
  tl.to(rig, { x: -60, z: 580, rotationY: -9, duration: T.pull[0] - T.close[1], ease: "none" }, T.close[1]);
  tl.to(rig, { x: 0, y: 0, z: -30, rotationY: -16, rotationX: 6, duration: T.pull[1] - T.pull[0], ease: "power3.inOut" }, T.pull[0]);
  tl.to(rig, { rotationY: 12, z: 60, duration: T.fly[0] - T.pull[1], ease: "sine.inOut" }, T.pull[1]);
  wordsIn(tl, $("#tB"), T.tB[0], { each: 0.12, dur: 0.7 });
  wordsOut(tl, $("#tB"), T.tB[1]);
  M.forEach((m) => { flash(tl, $(".flash", s2), m + 0.03, 0.5, 0.4); punch(tl, stage2, m + 0.03, 0.04); });

  /* ---- the panel flies off, the logo takes its place */
  tl.to(rig, { rotationY: 80, z: -1100, x: 200, opacity: 0, duration: T.fly[1] - T.fly[0], ease: "power3.in" }, T.fly[0]);
  tl.to([$(".halo-tt", s2), $(".tintpl", s2), $(".scrim-t", s2)], { opacity: 0, duration: 0.4, ease: "power2.in" }, T.fly[0]);
  moveBlur(tl, s2, T.fly[0] + 0.05, 0.6, 16);
  tl.fromTo(wash, { opacity: 0 }, { opacity: 0.75, duration: 0.3, ease: "power2.in", immediateRender: false }, T.reveal - 0.3);
  tl.to(wash, { opacity: 0, duration: 0.6, ease: "power2.out" }, T.reveal);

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

  /* ---- per-frame: reveal blade, theme morph, particles */
  const dustCtx = C.canvas($("#fxdust"), W, H), dust = C.dust({ W, H, n: 130 });
  const fx5 = C.canvas($("#fx5"), W, H), lg5 = L.logo5;
  const streaks5 = C.streaks({ cx: lg5.cx, cy: lg5.cy, W, from: T.s6[0], to: R + 0.2, n: 6, seed: 19, spreadY: 320 });
  const pins = $$(".pl.hero .pin", s2), hero = $(".pl.hero .layer", s2), b0 = $(".b0", s2);
  const chipLabels = $$(".cl", chip), chipEl = $(".chip", chip);
  const morph = C.morph({ planes: $$("#s2 .pl .float"), times: M, sweeps: T.sweeps, x0: -40, x1: W + 40, blade: $(".bm", s2),
    onStep(k, bx, active) {
      const r = chipEl.getBoundingClientRect(), cx = r.left + r.width / 2;
      const idx = k < 0 ? 0 : active ? (bx >= cx ? k + 1 : k) : k + 1;
      chipLabels.forEach((l, i) => (l.style.opacity = i === idx ? "1" : "0"));
    } });
  const grain = C.grain($("#grain"));

  function frame(t) {
    const mtl = window.__timelines && window.__timelines.main;
    if (mtl && Math.abs(mtl.time() - t) > 1e-4) mtl.seek(t, false);
    dustCtx.clearRect(0, 0, W, H);
    dust.draw(dustCtx, t, 0.7);
    if (t <= T.s2[1] + 0.05) {
      // the panel is drawn on by a blade that follows its real on-screen box
      const u = C.clamp((t - T.reveal0) / T.revealDur), e = C.ease.inOut3(u);
      const r = hero.getBoundingClientRect(), bx = C.lerp(r.left - 30, r.right + 30, e);
      const f = C.clamp((bx - r.left) / r.width);
      pins.forEach((p) => (p.style.clipPath = u >= 1 ? "none" : `inset(-5% ${((1 - f) * 100).toFixed(2)}% -5% -5%)`));
      b0.style.opacity = u > 0 && u < 1 ? String(Math.min(1, Math.sin(u * Math.PI) * 2.2)) : "0";
      b0.style.transform = `translateX(${bx}px)`;
      morph.render(t);
    }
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
