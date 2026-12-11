/* D11 Brand Reveal V2 · 16:9 direction. Reads window.T / window.LAYOUT. GSAP drives DOM motion;
   canvas layers, the theme morph engine and the ecosystem are drawn per frame on hf-seek. */
(function () {
  const C = window.D11Cine, T = window.T, L = window.LAYOUT, { $, $$, wordsIn, wordsOut, punch, flash, moveBlur } = window.V2;
  const W = T.W, H = T.H;
  const tl = gsap.timeline({ paused: true });

  /* ============================================================ S1 · the logo forms, camera pushes through it */
  const s1 = $("#s1"), cam1 = $(".cam1", s1);
  tl.fromTo(cam1, { scale: 0.92 }, { scale: 1.04, duration: T.push[0], ease: "none" }, 0);
  C.drawLines(tl, $$(".f1 > *", s1), T.facetsAt, 0.8, 0.05);
  tl.to($(".f1", s1), { opacity: 0.22, duration: 0.6, ease: "power2.out" }, T.lock + 0.2);
  tl.fromTo($(".logo1", s1), { opacity: 0, scale: 0.96, filter: "brightness(2.6) blur(8px)" },
    { opacity: 1, scale: 1, filter: "brightness(1) blur(0px)", duration: 0.5, ease: "power3.out" }, T.lock - 0.06);
  tl.fromTo($(".logo1 .logo-sweep i", s1), { xPercent: -260 }, { xPercent: 260, duration: 0.9, ease: "power2.inOut" }, T.lock + 0.05);
  tl.fromTo($(".cone", s1), { opacity: 0 }, { opacity: 1, duration: 0.6, ease: "power2.out" }, T.lock - 0.1);
  wordsIn(tl, $("#line1"), T.line1[0], { each: 0.08 });
  wordsOut(tl, $("#line1"), T.line1[1] - 0.15);
  tl.to(cam1, { scale: 7, filter: "blur(10px) brightness(2)", duration: T.push[1] - T.push[0], ease: "power3.in" }, T.push[0]);
  const wash = $("#wash");
  tl.fromTo(wash, { opacity: 0 }, { opacity: 1, duration: 0.32, ease: "power2.in", immediateRender: false }, T.push[1] - 0.4);
  tl.to(wash, { opacity: 0, duration: 0.7, ease: "power2.out" }, T.push[1] - 0.08);

  /* ============================================================ S2 · real UI in 3D, close-ups, theme changes */
  const s2 = $("#s2"), rig = $(".rig", s2), stage2 = $(".stage", s2), a2 = T.s2[0];
  tl.fromTo(rig, { rotationY: -18, rotationX: 6, x: 60, y: 20, z: -60 },
    { rotationY: -10, rotationX: 4, x: -40, y: 0, z: 170, duration: T.morphs[0] + 0.05 - a2, ease: "power2.out" }, a2);
  tl.fromTo($$(".pl .pin", rig), { opacity: 0, z: -900 }, { opacity: 1, z: 0, duration: 1.0, ease: "power3.out", stagger: 0.06 }, a2 + 0.05);
  tl.fromTo($(".scrim-l", s2), { opacity: 0 }, { opacity: 1, duration: 0.4, ease: "power2.out" }, a2 + 0.3);
  tl.to($(".scrim-l", s2), { opacity: 0, duration: 0.5, ease: "power2.in" }, T.s2out + 0.2);
  wordsIn(tl, $("#s2a"), T.s2a, { each: 0.08 });
  wordsIn(tl, $("#s2b"), T.s2b, { each: 0.08 });
  wordsOut(tl, $("#s2a"), T.s2out);
  wordsOut(tl, $("#s2b"), T.s2out + 0.06);
  const big = $(".bigname", s2);
  tl.fromTo(big, { opacity: 0, x: 120 }, { opacity: 1, x: -60, duration: 1.2, ease: "power2.out" }, T.s2out - 0.2);
  tl.to(big, { x: -260, duration: T.whip[0] - T.s2out - 1.0, ease: "none" }, T.s2out + 1.0);
  const chip = $(".chip", s2);
  tl.fromTo(chip, { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.45, ease: "power2.out" }, T.s2out);
  // camera: close-up on the settings panel, then on the slots, then pull back
  const shot = (at, to, dur = 0.75) => tl.to(rig, { ...to, duration: dur, ease: "power3.inOut" }, at);
  const M = T.morphs;
  shot(M[0] + 0.05, { x: -314, y: 145, z: 520, rotationY: -6, rotationX: 3 });
  tl.to(rig, { z: 590, x: -340, duration: M[1] - M[0] - 0.85, ease: "none" }, M[0] + 0.8);
  shot(M[1] + 0.05, { x: -660, y: -80, z: 420, rotationY: 12, rotationX: -2 });
  tl.to(rig, { x: -720, z: 470, duration: M[2] - M[1] - 0.85, ease: "none" }, M[1] + 0.8);
  shot(M[2] + 0.05, { x: -120, y: 10, z: 40, rotationY: -5, rotationX: 3 }, 0.9);
  tl.to(rig, { x: -220, z: 120, rotationY: -9, duration: T.whip[0] - M[2] - 0.95, ease: "none" }, M[2] + 0.95);
  M.forEach((m) => { flash(tl, $(".flash", s2), m + 0.04, 0.55); punch(tl, stage2, m + 0.04, 0.04); });
  // whip pan out
  tl.to(rig, { x: -2020, duration: T.whip[1] - T.whip[0], ease: "power3.in" }, T.whip[0]);
  tl.to([chip, big], { opacity: 0, duration: 0.3, ease: "power2.in" }, T.whip[0]);
  moveBlur(tl, s2, T.whip[0] + 0.05, 0.9, 18);

  /* ============================================================ S3 · benefit rail */
  const s3 = $("#s3"), rail = $(".rail", s3), B = T.beats, panels = $$(".bpanel", s3);
  tl.fromTo(rail, { x: 1700 }, { x: 0, duration: B[0] - T.s3[0] + 0.15, ease: "power3.out" }, T.s3[0]);
  moveBlur(tl, rail, T.s3[0], B[0] - T.s3[0] + 0.3, 16);
  for (let i = 1; i < B.length; i++) {
    tl.to(rail, { x: -i * W, duration: T.move, ease: "power3.inOut" }, B[i] - 0.34);
    moveBlur(tl, rail, B[i] - 0.34, T.move, 12);
  }
  panels.forEach((p, i) => {
    const b = B[i], a = i === 0 ? T.s3[0] : b - 0.6, z = (B[i + 1] || T.crane[1]) + 0.3;
    tl.fromTo($(".bui", p), { x: 200 }, { x: -240, duration: z - a, ease: "none" }, a);
    tl.fromTo($(".btxt", p), { x: 110 }, { x: -110, duration: z - a, ease: "none" }, a);
    tl.fromTo($(".bnum", p), { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: 0.4, ease: "power2.out" }, b - 0.05);
    wordsIn(tl, $(`#b${i}h`), b + 0.02, { each: 0.07 });
    tl.fromTo($(".bsub", p), { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.5, ease: "power3.out" }, b + 0.4);
  });
  // 01 settings panel + saved toast
  tl.fromTo($(".b1a", s3), { opacity: 0, y: 70 }, { opacity: 1, y: 0, duration: 0.7, ease: "power3.out" }, B[0] - 0.1);
  tl.fromTo($(".b1b", s3), { opacity: 0, scale: 0.88, x: 60 }, { opacity: 1, scale: 1, x: 0, duration: 0.5, ease: "back.out(1.6)" }, B[0] + 0.7);
  // 02 first start
  tl.fromTo($(".term", s3), { opacity: 0, y: 50 }, { opacity: 1, y: 0, duration: 0.55, ease: "power3.out" }, B[1] - 0.15);
  tl.fromTo($$(".term .tl", s3), { opacity: 0, x: -16 }, { opacity: 1, x: 0, duration: 0.3, ease: "power2.out", stagger: 0.3 }, B[1] + 0.25);
  // 03 frameworks into D11 Core
  tl.fromTo($$(".fwchip", s3), { opacity: 0, x: -40 }, { opacity: 1, x: 0, duration: 0.45, ease: "power3.out", stagger: 0.1 }, B[2] - 0.1);
  C.drawLines(tl, $$(".fwl", s3), B[2] + 0.25, 0.55, 0.08);
  tl.fromTo($(".fwhub", s3), { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.55, ease: "back.out(1.5)" }, B[2] + 0.55);
  tl.fromTo($(".logline", s3), { opacity: 0 }, { opacity: 1, duration: 0.4, ease: "power2.out" }, B[2] + 0.95);
  // 04 buttons, slots, tokens
  tl.fromTo($$(".b4p .pin", s3), { opacity: 0, y: 50 }, { opacity: 1, y: 0, duration: 0.55, ease: "power3.out", stagger: 0.1 }, B[3] - 0.15);
  tl.fromTo($(".b4ui .tokens", s3), { opacity: 0, x: 30 }, { opacity: 1, x: 0, duration: 0.5, ease: "power3.out" }, B[3] + 0.2);
  // crane up into the ecosystem
  tl.to(rail, { y: 900, opacity: 0, duration: T.crane[1] - T.crane[0], ease: "power3.in" }, T.crane[0]);
  moveBlur(tl, rail, T.crane[0], T.crane[1] - T.crane[0] + 0.1, 14);

  /* ============================================================ S4 · ecosystem */
  const s4 = $("#s4"), E = L.eco, ecocam = $(".ecocam", s4);
  tl.fromTo(ecocam, { y: -650, rotationX: 48, scale: 0.85, opacity: 0 },
    { y: 0, rotationX: 24, scale: 0.95, opacity: 1, duration: 1.0, ease: "power3.out" }, T.s4[0]);
  tl.to(ecocam, { rotationX: 8, scale: 1.04, duration: T.dive[0] - T.s4[0] - 1.0, ease: "sine.inOut" }, T.s4[0] + 1.0);
  tl.fromTo($(".core-in", s4), { scale: 0.15, opacity: 0, filter: "brightness(3)" },
    { scale: 1, opacity: 1, filter: "brightness(1)", duration: 0.6, ease: "power3.out" }, T.s4[0] + 0.3);
  C.drawLines(tl, $$(".ring, .ring2", s4), T.s4[0] + 0.4, 1.0, 0.15);
  $$(".ring", s4).forEach((r) => (r.style.strokeDasharray = "3 9"));
  const orbit = C.orbit({
    root: $(".eco", s4), core: $(".core", s4), nodes: $$(".node", s4), links: $$(".link", s4), pulses: $$(".pulse", s4),
    cx: E.cx, cy: E.cy, rx: E.rx, ry: E.ry, appear0: T.appear0, step: T.step, alone: T.alone, together: T.together,
    pulseTimes: T.pulses, dive: T.dive, spin: 0.11,
  });
  wordsIn(tl, $("#s4a"), T.alone[0], { each: 0.07 });
  wordsOut(tl, $("#s4a"), T.alone[1] - 0.1);
  wordsIn(tl, $("#s4b"), T.together[0], { each: 0.08 });
  wordsOut(tl, $("#s4b"), T.dive[0]);
  tl.fromTo(wash, { opacity: 0 }, { opacity: 0.85, duration: 0.3, ease: "power2.in", immediateRender: false }, T.dive[1] - 0.3);
  tl.to(wash, { opacity: 0, duration: 0.5, ease: "power2.out" }, T.dive[1]);

  /* ============================================================ S5 · UI tunnel, the line becomes the thread */
  const s5 = $("#s5"), tns = $$(".tn", s5);
  tl.fromTo($(".tunnel", s5), { rotationZ: -6 }, { rotationZ: 10, duration: T.s5[1] - T.s5[0], ease: "none" }, T.s5[0]);
  tns.forEach((n, i) => {
    const at = T.s5[0] - 0.1 + i * 0.13, d = 1.5;
    tl.fromTo(n, { z: -1700, opacity: 0, rotationY: (i % 2 ? 1 : -1) * 18 },
      { z: 700, rotationY: 0, duration: d, ease: "power1.in", immediateRender: true }, at);
    tl.to(n, { opacity: 1, duration: 0.2, ease: "none" }, at);
    tl.to(n, { opacity: 0, duration: 0.2, ease: "none" }, Math.min(at + d - 0.25, T.collapse - 0.1));
  });
  tl.fromTo($(".scrim-c", s5), { opacity: 0 }, { opacity: 1, duration: 0.4 }, T.s5[0]);
  tl.to($(".scrim-c", s5), { opacity: 0, duration: 0.3 }, T.collapse);
  wordsIn(tl, $("#s5a"), T.s5a, { each: 0.08 });
  wordsOut(tl, $("#s5a"), T.s5b - 0.18);
  wordsIn(tl, $("#s5b"), T.s5b, { each: 0.08 });
  const ws = $$("#s5b .w"), th = $(".cthread", s5), dot = $(".cdot", s5);
  const toLogo = L.logo5.cy - L.tcy, sDur = T.stretch[1] - T.stretch[0];
  tl.fromTo(ws, { x: 0, scale: 1, opacity: 1, filter: "blur(0px) brightness(1)" },
    { x: (i, el) => W / 2 - (el.offsetLeft + el.offsetWidth / 2), scale: 0.2, opacity: 0, filter: "blur(6px) brightness(1.6)",
      duration: T.point - T.collapse + 0.05, ease: "power3.in", stagger: { each: 0.01, from: "edges" }, immediateRender: false }, T.collapse);
  tl.fromTo(dot, { opacity: 0, scale: 0.2 }, { opacity: 1, scale: 1.5, duration: 0.22, ease: "power2.out" }, T.point - 0.12);
  tl.to(dot, { y: toLogo, scale: 0.7, opacity: 0, duration: sDur, ease: "power3.inOut" }, T.stretch[0]);
  tl.fromTo(th, { opacity: 0, scaleX: 0.01, y: 0 }, { opacity: 1, scaleX: 1, y: toLogo, duration: sDur, ease: "power3.inOut" }, T.stretch[0]);

  /* ============================================================ S6 · reveal + call to action */
  const s6 = $("#s6"), b0 = T.s6[0], sw0 = b0 + T.breath, R = T.reveal;
  const hl = $(".h6", s6);
  tl.fromTo(hl, { opacity: 1, scaleX: 1 }, { opacity: 0.75, scaleX: 1.08, duration: T.breath, ease: "sine.inOut" }, b0);
  tl.to(hl, { opacity: 0, scaleX: 1.4, duration: 0.5, ease: "power2.in" }, sw0 + 0.15);
  tl.fromTo($(".rig5", s6), { rotationY: -14, z: -120 }, { rotationY: 0, z: 0, duration: R - sw0 + 1.2, ease: "power2.out" }, sw0);
  tl.fromTo($(".logo5", s6), { "--m": "-40%" }, { "--m": "110%", duration: R - sw0, ease: "power2.inOut" }, sw0);
  C.drawLines(tl, $$(".f5 > *", s6), sw0, Math.max(0.5, R - sw0 - 0.1), 0.06);
  tl.to($(".f5", s6), { opacity: 0, duration: 0.6, ease: "power2.out" }, R + 0.1);
  tl.fromTo($(".floor-glow", s6), { opacity: 0 }, { opacity: 1, duration: 0.8, ease: "power2.out" }, R - 0.3);
  tl.fromTo($(".c5", s6), { opacity: 0 }, { opacity: 0.85, duration: 0.6, ease: "power2.out" }, R - 0.1);
  tl.fromTo($(".logo5", s6), { filter: "brightness(1)" }, { filter: "brightness(1.9)", duration: 0.06, ease: "none", immediateRender: false }, R);
  tl.to($(".logo5", s6), { filter: "brightness(1)", duration: 0.7, ease: "power2.out" }, R + 0.06);
  tl.fromTo($(".logo5 .logo-sweep i", s6), { xPercent: -260 }, { xPercent: 260, duration: 1.0, ease: "power2.inOut" }, R + 0.1);
  const wm = $(".wordmark", s6), wch = C.splitLetters(wm), mid = (wch.length - 1) / 2;
  tl.set(wm, { opacity: 1 }, R);
  tl.fromTo(wch, { opacity: 0, x: (i) => (i - mid) * 34, filter: "blur(10px)" },
    { opacity: 1, x: 0, filter: "blur(0px)", duration: 0.9, ease: "power3.out", stagger: { each: 0.012, from: "center" } }, R + 0.02);
  tl.fromTo($(".subline", s6), { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.55, ease: "power3.out" }, T.sub);
  wordsIn(tl, $("#ctal"), T.cta, { each: 0.07 });
  const cta = $(".cta", s6);
  tl.fromTo(cta, { opacity: 0, scale: 0.82, y: 20 }, { opacity: 1, scale: 1, y: 0, duration: 0.6, ease: "back.out(1.7)" }, T.btn);
  tl.fromTo($(".cta-sheen", s6), { xPercent: -200 }, { xPercent: 520, duration: 0.9, ease: "power2.inOut" }, T.btn + 0.35);
  tl.to($(".cta-sheen", s6), { xPercent: 1100, duration: 0.01 }, T.btn + 1.3);
  tl.fromTo($(".cta-sheen", s6), { xPercent: -200 }, { xPercent: 520, duration: 0.9, ease: "power2.inOut", immediateRender: false }, T.fadeOut - 1.3);
  tl.fromTo($(".fwrow", s6), { opacity: 0 }, { opacity: 1, duration: 0.5, ease: "power2.out" }, T.fw);
  const hold = T.dur - (R + 1.3);
  tl.fromTo($(".stage", s6), { scale: 1 }, { scale: 1.04, duration: hold, ease: "none" }, R + 1.3);
  tl.to($(".c5", s6), { opacity: 0.55, duration: hold, ease: "sine.inOut" }, R + 1.3);
  tl.fromTo($("#fadeblack"), { opacity: 0 }, { opacity: 1, duration: T.dur - T.fadeOut, ease: "power1.in" }, T.fadeOut);

  window.__timelines = window.__timelines || {};
  window.__timelines["main"] = tl;

  /* ============================================================ per-frame layers */
  const dustCtx = C.canvas($("#fxdust"), W, H), dust = C.dust({ W, H, n: 200 });
  const fx1 = C.canvas($("#fx1"), W, H), fx5 = C.canvas($("#fx5"), W, H);
  const lg1 = L.logo1, lg5 = L.logo5;
  const streaks1 = C.streaks({ cx: lg1.cx, cy: lg1.cy, W, from: 0, to: T.lock, n: 18, spreadY: 320 });
  const streaks5 = C.streaks({ cx: lg5.cx, cy: lg5.cy, W, from: T.s6[0] + T.breath, to: T.reveal, n: 10, seed: 19, spreadY: 200 });
  const floats = $$("#s2 .float[data-i]");
  const chipLabels = $$("#s2 .cl");
  const morph2 = C.morph({ planes: $$("#s2 .pl .float"), times: T.morphs, sweep: T.sweep, x0: -40, x1: W + 40, blade: $("#s2 .blade"),
    onStep(k, bx, active) {
      const r = chip.getBoundingClientRect(), cx = r.left + r.width / 2;
      const idx = k < 0 ? 0 : active ? (bx >= cx ? k + 1 : k) : k + 1;
      chipLabels.forEach((l, i) => (l.style.opacity = i === idx ? "1" : "0"));
    } });
  const bladeB = $("#s3 .bladeB");
  s3.appendChild(bladeB); // screen-space blade, outside the moving rail
  const tok = $("#s3 .b4ui .tokens"), blks = $$(".blk", tok);
  const morphB = C.morph({ planes: $$("#s3 .b4p .float"), times: [T.b4morph], sweep: 0.55, local: true, blade: bladeB,
    onStep(k, bx, active) {
      const r = tok.getBoundingClientRect();
      const f = k < 0 ? 0 : active ? C.clamp((bx - r.left) / r.width) : 1;
      const o = C.ease.smooth(C.clamp((f - 0.2) / 0.5));
      blks[0].style.opacity = (1 - o).toFixed(3);
      blks[1].style.opacity = o.toFixed(3);
      blks[1].style.transform = `translateX(${((1 - o) * 14).toFixed(1)}px)`;
    } });
  const grain = C.grain($("#grain"));
  let parts = null;
  const ready = C.samplePoints("assets/img/logo.png", { width: lg1.w, step: 3, count: 2800, seed: 7 }).then((pts) => {
    parts = C.particlesToImage({ points: pts, cx: lg1.cx, cy: lg1.cy, start: T.partStart, lock: T.lock, spread: 1900, sizeK: 1.05 });
  });
  C.buildReady("d11-particles", ready);

  function frame(t) {
    const mtl = window.__timelines && window.__timelines.main;
    if (mtl && Math.abs(mtl.time() - t) > 1e-4) mtl.seek(t, false); // transforms must match t before measuring
    dustCtx.clearRect(0, 0, W, H);
    dust.draw(dustCtx, t, t < T.s2[0] ? 1 : t >= T.s6[0] ? 0.9 : 0.6);
    if (t <= T.s1[1] + 0.05) {
      fx1.clearRect(0, 0, W, H);
      streaks1.draw(fx1, t);
      if (parts) parts.draw(fx1, t);
      C.flare(fx1, t, { at: T.lock, cx: lg1.cx, cy: lg1.cy, width: 1600 });
    }
    if (t >= T.s6[0] - 0.05) {
      fx5.clearRect(0, 0, W, H);
      streaks5.draw(fx5, t);
      C.flare(fx5, t, { at: T.reveal, cx: lg5.cx, cy: lg5.cy, width: 1700, life: 1.1, strength: 0.85 });
    }
    if (t >= T.s2[0] - 0.05 && t <= T.s2[1] + 0.05) {
      floats.forEach((f) => { const i = +f.dataset.i; f.style.transform = `translateY(${Math.sin(t * 0.9 + i * 1.7) * 7}px)`; });
      morph2.render(t);
    }
    if (t >= T.beats[3] - 1 && t <= T.s3[1] + 0.05) morphB.render(t);
    if (t >= T.s4[0] - 0.05 && t <= T.s4[1] + 0.05) orbit.render(t);
    grain.render(t);
  }
  ready.then(() => frame(window.__hfLastT || 0));
  C.onSeek((t) => { window.__hfLastT = t; frame(t); });
})();
