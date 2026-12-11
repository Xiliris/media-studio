/* D11 Brand Reveal — direction. Reads window.T (timing) and window.LAYOUT from index.html.
   GSAP drives DOM motion; canvas layers and the ecosystem are drawn per frame from hf-seek. */
(function () {
  const C = window.D11Cine, T = window.T, L = window.LAYOUT;
  const W = T.W, H = T.H, V = H > W;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const tl = gsap.timeline({ paused: true });
  const end = (s) => T[s][1];

  /* ================================================================ S1 · The beginning */
  const s1 = $("#s1");
  const push1 = end("s1") - T.s1[0] - 0.45;
  tl.fromTo($(".cam1", s1), { scale: 0.9 }, { scale: 1.05, duration: push1, ease: "none" }, T.s1[0]);
  C.drawLines(tl, $$(".facets > *", s1), T.facetsAt, 0.9, 0.07);
  tl.to($(".facets", s1), { opacity: 0.22, duration: 0.8, ease: "power2.out" }, T.lock + 0.25);
  tl.fromTo($(".logo1", s1), { opacity: 0, scale: 0.965, filter: "brightness(2.4) blur(8px)" },
    { opacity: 1, scale: 1, filter: "brightness(1) blur(0px)", duration: 0.55, ease: "power3.out" }, T.lock - 0.06);
  tl.fromTo($(".logo1 .logo-sweep i", s1), { xPercent: -260 }, { xPercent: 260, duration: 0.95, ease: "power2.inOut" }, T.lock + 0.05);
  tl.fromTo($(".cone", s1), { opacity: 0 }, { opacity: 1, duration: 0.7, ease: "power2.out" }, T.lock - 0.1);
  C.typeIn(tl, $("#line1"), T.line1[0], { each: 0.026, dur: 0.5 });
  C.lineOut(tl, $("#line1"), T.line1[1], 0.3);
  tl.to($(".cam1", s1), { scale: 2.4, opacity: 0, duration: 0.45, ease: "power3.in" }, end("s1") - 0.45);

  /* ================================================================ S2 · Design without limits */
  const s2 = $("#s2");
  const len2 = end("s2") - T.s2[0];
  tl.fromTo($(".rig", s2), { rotationY: V ? -10 : -13, rotationX: V ? 10 : 6, x: V ? 40 : 90, z: -120 },
    { rotationY: V ? 6 : -3, rotationX: 3, x: V ? -30 : -70, z: 0, duration: len2, ease: "none" }, T.s2[0]);
  const pins = $$(".pl .pin", s2);
  tl.fromTo(pins, { opacity: 0, z: -700, rotationY: -12 },
    { opacity: 1, z: 0, rotationY: 0, duration: 1.1, ease: "power3.out", stagger: 0.09 }, T.s2[0]);
  const chip = $(".chip", s2), cl = $$(".cl", chip);
  tl.fromTo(chip, { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }, T.s2[0] + 0.8);
  tl.to($(".scrim-b", s2), { opacity: 1, duration: 0.6, ease: "power2.out" }, T.line2[0] - 0.4);
  C.typeIn(tl, $("#line2"), T.line2[0], { each: 0.03, dur: 0.55, y: 22 });
  C.lineOut(tl, $("#line2"), T.line2[1], 0.3);
  tl.to(chip, { opacity: 0, duration: 0.3 }, T.line2[1]);
  tl.to($(".rig", s2), { scale: 0.04, opacity: 0, duration: 0.5, ease: "power3.in" }, end("s2") - 0.5);
  tl.fromTo($(".point", s2), { opacity: 0, scale: 0.2 }, { opacity: 1, scale: 1.6, duration: 0.35, ease: "power2.in" }, end("s2") - 0.35);

  /* ================================================================ S3 · The ecosystem */
  const s3 = $("#s3"), E = L.eco;
  tl.fromTo($(".core-in", s3), { scale: 0.15, opacity: 0, filter: "brightness(3)" },
    { scale: 1, opacity: 1, filter: "brightness(1)", duration: 0.6, ease: "power3.out" }, T.s3[0]);
  C.drawLines(tl, $$(".ring, .ring2", s3), T.s3[0] + 0.1, 1.1, 0.15);
  $$(".ring", s3).forEach((r) => (r.style.strokeDasharray = "3 9"));
  const orbit = C.orbit({
    root: $(".eco", s3), core: $(".core", s3), nodes: $$(".node", s3), links: $$(".link", s3), pulses: $$(".pulse", s3),
    cx: E.cx, cy: E.cy, rx: E.rx, ry: E.ry, appear0: T.appear0, step: T.step, alone: T.alone, together: T.together,
    pulseTimes: T.pulses, dive: T.dive, spin: V ? 0.16 : 0.09,
  });
  C.typeIn(tl, $("#line3a"), T.alone[0], { each: 0.028, dur: 0.5 });
  C.lineOut(tl, $("#line3a"), T.alone[1], 0.3);
  C.typeIn(tl, $("#line3b"), T.together[0], { each: 0.03, dur: 0.5 });
  C.lineOut(tl, $("#line3b"), T.dive[0], 0.25);

  /* ================================================================ S4 · Engineered differently */
  const s4 = $("#s4");
  if (T.macro) {
    const mac = $(".macro", s4);
    tl.fromTo(mac, { opacity: 0 }, { opacity: 1, duration: 0.25, ease: "none" }, T.macro[0]);
    tl.fromTo($(".img-wrap", mac), { x: 0, scale: 1 }, { x: -300, scale: 1.07, duration: T.macro[1] - T.macro[0], ease: "none" }, T.macro[0]);
    tl.fromTo(mac, { "--f": "8%" }, { "--f": "86%", duration: T.macro[1] - T.macro[0] - 0.2, ease: "power1.inOut" }, T.macro[0] + 0.1);
    tl.to(mac, { opacity: 0, duration: 0.3, ease: "power2.in" }, T.macro[1] - 0.3);
  }
  const iso = $(".iso-wrap", s4), slabs = $$(".slab", s4), alabels = $$(".alabel", s4);
  const A = T.arch, gap = L.iso.gap;
  tl.fromTo(iso, { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.45, ease: "power2.out" }, A[0]);
  tl.fromTo($(".iso-spin", s4), { rotationZ: -52 }, { rotationZ: -38, duration: A[1] - A[0], ease: "none" }, A[0]);
  slabs.forEach((sl, i) => {
    tl.fromTo(sl, { z: i * 12 }, { z: (i - 1.5) * gap, duration: 0.9, ease: "power3.inOut" }, A[0] + 0.25);
  });
  alabels.forEach((lb) => {
    const i = +lb.dataset.i;
    tl.fromTo(lb, { opacity: 0, x: -16 }, { opacity: 1, x: 0, duration: 0.4, ease: "power2.out" }, A[0] + 0.85 + (3 - i) * 0.09);
  });
  C.typeIn(tl, $("#line4a"), T.line4a[0], { each: 0.025, dur: 0.45 });
  C.lineOut(tl, $("#line4a"), T.line4a[1], 0.3);
  if (T.tokens) {
    tl.to([iso, ...alabels], { opacity: 0, y: -30, duration: 0.35, ease: "power2.in" }, A[1] - 0.35);
    const tp = $(".tokpanel", s4), tk = $(".tokens", s4), blks = $$(".blk", tk);
    tl.fromTo([tp, tk], { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.45, ease: "power2.out", stagger: 0.08 }, T.tokens[0]);
    tl.to([tp, tk], { opacity: 0, scale: 0.92, duration: 0.35, ease: "power2.in" }, T.tokens[1] - 0.35);
  } else {
    tl.to([iso, ...alabels], { opacity: 0, duration: 0.3, ease: "power2.in" }, A[1] - 0.3);
  }
  const l4b = $("#line4b");
  C.typeIn(tl, l4b, T.line4b[0], { each: 0.028, dur: 0.5 });
  if (T.montage.length) {
    const dy = L.line4b.yc - L.line4b.y;
    tl.to(l4b, { y: dy, duration: 0.6, ease: "power3.inOut" }, T.montage[0] - 0.1);
    const mts = $$(".mt", s4);
    mts.forEach((m, i) => {
      const per = Math.ceil(mts.length / T.montage.length);
      const at = T.montage[Math.floor(i / per)] + (i % per) * 0.08;
      tl.fromTo(m, { z: -1400, opacity: 0, rotationY: (i % 2 ? 1 : -1) * 14 },
        { z: 480, rotationY: 0, duration: 0.62, ease: "power2.in", immediateRender: true }, at);
      tl.to(m, { opacity: 1, duration: 0.15, ease: "none" }, at);
      tl.to(m, { opacity: 0, duration: 0.12, ease: "none" }, Math.min(at + 0.46, T.collapse ? T.collapse - 0.12 : 99));
    });
  }
  if (T.collapse) {
    /* the line is pulled into one point of light, which stretches into the thread that opens the finale */
    const chars = $$(".ch", l4b), th = $(".cthread", s4), dot = $(".cdot", s4);
    const tcy = (T.montage.length ? L.line4b.yc : L.line4b.y) + L.line4b.size * 0.62;
    const toLogo = L.logo5.cy - tcy, sDur = T.stretch[1] - T.stretch[0];
    tl.fromTo(chars, { x: 0, scale: 1, opacity: 1, filter: "blur(0px) brightness(1)" },
      { x: (i, el) => W / 2 - (el.offsetLeft + el.offsetWidth / 2), scale: 0.25, opacity: 0,
        filter: "blur(6px) brightness(1.6)", duration: T.point - T.collapse + 0.05, ease: "power3.in",
        stagger: { each: 0.004, from: "edges" }, immediateRender: false }, T.collapse);
    tl.fromTo(dot, { opacity: 0, scale: 0.2 }, { opacity: 1, scale: 1.5, duration: 0.22, ease: "power2.out" }, T.point - 0.12);
    tl.to(dot, { y: toLogo, scale: 0.7, opacity: 0, duration: sDur, ease: "power3.inOut" }, T.stretch[0]);
    tl.fromTo(th, { opacity: 0, scaleX: 0.01, y: 0 }, { opacity: 1, scaleX: 1, y: toLogo, duration: sDur, ease: "power3.inOut" }, T.stretch[0]);
  } else {
    C.lineOut(tl, l4b, T.line4b[1], 0.35);
  }

  /* ================================================================ S5 · Brand reveal */
  const s5 = $("#s5"), b0 = T.s5[0], sw0 = b0 + T.breath, R = T.reveal;
  const hl = $(".hline", s5);
  // the thread from S4 continues here unchanged, then breathes through the silent beat
  const half = Math.max(0.2, T.breath / 2);
  tl.fromTo(hl, { opacity: 1, scaleX: 1 }, { opacity: 0.7, scaleX: 1.06, duration: half, ease: "sine.inOut" }, b0);
  tl.to(hl, { opacity: 1, scaleX: 1.1, duration: half, ease: "sine.inOut" }, b0 + half);
  tl.to(hl, { opacity: 0, scaleX: 1.4, duration: 0.6, ease: "power2.in" }, sw0 + 0.25);
  tl.fromTo($(".rig5", s5), { rotationY: -14, z: -120 }, { rotationY: 0, z: 0, duration: R - sw0 + 1.4, ease: "power2.out" }, sw0);
  tl.fromTo($(".logo5", s5), { "--m": "-40%" }, { "--m": "110%", duration: R - sw0, ease: "power2.inOut" }, sw0);
  C.drawLines(tl, $$(".f5 > *", s5), sw0, Math.max(0.6, R - sw0 - 0.2), 0.08);
  tl.to($(".f5", s5), { opacity: 0.0, duration: 0.6, ease: "power2.out" }, R + 0.1);
  tl.fromTo($(".refimg", s5), { opacity: 0 }, { opacity: 1, duration: 0.8, ease: "power2.out" }, R - 0.4);
  tl.fromTo($(".floor-glow", s5), { opacity: 0 }, { opacity: 1, duration: 0.8, ease: "power2.out" }, R - 0.3);
  tl.fromTo($(".c5", s5), { opacity: 0 }, { opacity: 0.85, duration: 0.6, ease: "power2.out" }, R - 0.1);
  tl.fromTo($(".logo5", s5), { filter: "brightness(1)" }, { filter: "brightness(1.9)", duration: 0.06, ease: "none", immediateRender: false }, R);
  tl.to($(".logo5", s5), { filter: "brightness(1)", duration: 0.7, ease: "power2.out" }, R + 0.06);
  tl.fromTo($(".logo5 .logo-sweep i", s5), { xPercent: -260 }, { xPercent: 260, duration: 1.0, ease: "power2.inOut" }, R + 0.1);
  const wm = $(".wordmark", s5);
  const wch = C.splitLetters(wm), mid = (wch.length - 1) / 2, spread = V ? 22 : 34;
  tl.fromTo(wch, { opacity: 0, x: (i) => (i - mid) * spread, filter: "blur(10px)" },
    { opacity: 1, x: 0, filter: "blur(0px)", duration: 0.95, ease: "power3.out", stagger: { each: 0.012, from: "center" } }, R + 0.02);
  tl.set(wm, { opacity: 1 }, R);
  tl.fromTo($(".subline", s5), { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.6, ease: "power3.out" }, T.sub);
  tl.fromTo($(".url", s5), { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: 0.5, ease: "power3.out" }, T.url);
  tl.fromTo($(".url .ul", s5), { scaleX: 0 }, { scaleX: 1, duration: 0.7, ease: "power3.inOut" }, T.url + 0.1);
  // keep the end card alive: slow push on the logo rig and a breathing light until the fade
  tl.fromTo($(".stage", s5), { scale: 1 }, { scale: 1.045, duration: T.dur - (R + 1.4), ease: "none" }, R + 1.4);
  tl.to($(".c5", s5), { opacity: 0.55, duration: T.dur - (R + 1.4), ease: "sine.inOut" }, R + 1.4);
  tl.to($(".floor-glow", s5), { opacity: 0.6, scaleX: 1.15, duration: T.dur - (R + 1.4), ease: "sine.inOut" }, R + 1.4);
  tl.fromTo($("#fadeblack"), { opacity: 0 }, { opacity: 1, duration: T.dur - T.fadeOut, ease: "power1.in" }, T.fadeOut);

  window.__timelines = window.__timelines || {};
  window.__timelines["main"] = tl;

  /* ================================================================ per-frame layers (hf-seek) */
  const dustCtx = C.canvas($("#fxdust"), W, H), dust = C.dust({ W, H, n: V ? 150 : 190 });
  const fx1 = C.canvas($("#fx1"), W, H), fx5 = C.canvas($("#fx5"), W, H);
  const lg1 = L.logo1, lg5 = L.logo5;
  const streaks1 = C.streaks({ cx: lg1.cx, cy: lg1.cy, W, from: T.partStart - 0.3, to: T.lock, n: V ? 10 : 16, spreadY: V ? 380 : 300 });
  const streaks5 = C.streaks({ cx: lg5.cx, cy: lg5.cy, W, from: T.s5[0] + T.breath, to: T.reveal, n: V ? 6 : 10, seed: 19, spreadY: 200 });
  const floats = $$("#s2 .float");
  /* theme morphs: the new theme's edge is always exactly under the light blade */
  const chipEl = $("#s2 .chip"), chipLabels = $$("#s2 .cl");
  const morph2 = C.morph({ planes: $$("#s2 .pl .float"), times: T.morphs, sweep: 0.7, x0: -40, x1: W + 40, blade: $("#s2 .blade"),
    onStep(k, bx, active) {
      const r = chipEl.getBoundingClientRect(), cx = r.left + r.width / 2;
      const idx = k < 0 ? 0 : active ? (bx >= cx ? k + 1 : k) : k + 1;
      chipLabels.forEach((l, i) => (l.style.opacity = i === idx ? "1" : "0"));
    } });
  const blks = $$("#s4 .tokens .blk");
  const morph4 = T.tokens ? C.morph({ planes: [$("#s4 .tokpanel .float")], times: T.tokenSteps, sweep: 0.36, local: true, blade: $("#s4 .bladeT"),
    onStep(k, bx, active) {
      const r = $("#s4 .tokpanel .layer").getBoundingClientRect();
      const f = active ? D11Cine.clamp((bx - r.left) / r.width) : 1;
      const from = Math.max(0, k), to = k + 1;
      blks.forEach((b, i) => {
        let o = 0;
        if (k < 0) o = i === 0 ? 1 : 0;
        else if (!active) o = i === to ? 1 : 0;
        else if (i === from) o = 1 - D11Cine.ease.smooth(D11Cine.clamp((f - 0.35) / 0.3));
        else if (i === to) o = D11Cine.ease.smooth(D11Cine.clamp((f - 0.35) / 0.3));
        b.style.opacity = o.toFixed(3);
        b.style.transform = `translateX(${(i === to && active ? (1 - o) * 12 : 0).toFixed(1)}px)`;
      });
    } }) : null;
  const grain = C.grain($("#grain"));
  let parts = null;
  const ready = C.samplePoints("assets/img/logo.png", { width: lg1.w, step: 3, count: V ? 1900 : 2600, seed: 7 }).then((pts) => {
    parts = C.particlesToImage({ points: pts, cx: lg1.cx, cy: lg1.cy, start: T.partStart, lock: T.lock, spread: V ? 1300 : 1800, sizeK: 1.05 });
  });
  C.buildReady("d11-particles", ready);

  function frame(t) {
    const mtl = window.__timelines && window.__timelines.main;
    if (mtl && Math.abs(mtl.time() - t) > 1e-4) mtl.seek(t, false); // transforms must match t before measuring
    const lvl = t < T.s2[0] ? 1 : t >= T.s5[0] ? 0.9 : 0.55;
    dustCtx.clearRect(0, 0, W, H);
    dust.draw(dustCtx, t, lvl);
    if (t <= end("s1") + 0.05) {
      fx1.clearRect(0, 0, W, H);
      streaks1.draw(fx1, t);
      if (parts) parts.draw(fx1, t);
      C.flare(fx1, t, { at: T.lock, cx: lg1.cx, cy: lg1.cy, width: V ? 1000 : 1500 });
    }
    if (t >= T.s5[0] - 0.05) {
      fx5.clearRect(0, 0, W, H);
      streaks5.draw(fx5, t);
      C.flare(fx5, t, { at: T.reveal, cx: lg5.cx, cy: lg5.cy, width: V ? 1000 : 1700, life: 1.1, strength: 0.85 });
    }
    if (t >= T.s2[0] - 0.05 && t <= end("s2") + 0.05)
    {
      floats.forEach((f) => { const i = +f.dataset.i; f.style.transform = `translateY(${Math.sin(t * 0.9 + i * 1.7) * 7}px)`; });
      morph2.render(t);
    }
    if (morph4 && t >= T.tokens[0] - 0.05 && t <= T.tokens[1] + 0.05) morph4.render(t);
    if (t >= T.s3[0] - 0.05 && t <= end("s3") + 0.05) orbit.render(t);
    grain.render(t);
  }
  ready.then(() => frame(window.__hfLastT || 0));
  C.onSeek((t) => { window.__hfLastT = t; frame(t); });
})();
