/* D11 Brand Reveal V2 · TikTok 9:16 direction (its own cut: hook in the first second, big type, fast). */
(function () {
  const C = window.D11Cine, T = window.T, L = window.LAYOUT, { $, $$, wordsIn, wordsOut, punch, flash, moveBlur } = window.V2;
  const W = T.W, H = T.H;
  const tl = gsap.timeline({ paused: true });
  const wash = $("#wash");

  /* ============================================================ hook + identity */
  const s2 = $("#s2"), rig = $(".rig", s2), stage2 = $(".stage", s2), M = T.morphs;
  tl.fromTo(rig, { rotationY: -10, rotationX: 7, x: 0, y: 60, z: 260 },
    { rotationY: -6, rotationX: 5, x: 0, y: 30, z: 180, duration: 1.2, ease: "power2.out" }, 0);
  tl.fromTo($$(".pl .pin", rig), { opacity: 0, z: -500 }, { opacity: 1, z: 0, duration: 0.45, ease: "expo.out", stagger: 0.04 }, 0);
  tl.fromTo($(".scrim-t", s2), { opacity: 0 }, { opacity: 1, duration: 0.2 }, 0);
  wordsIn(tl, $("#hookA"), T.hookA, { each: 0.06, dur: 0.45, slam: true });
  wordsIn(tl, $("#hookB"), T.hookB, { each: 0.07, dur: 0.45, slam: true });
  wordsOut(tl, $("#hookA"), T.hookOut - 0.05);
  wordsOut(tl, $("#hookB"), T.hookOut);
  tl.to(rig, { rotationY: -12, rotationX: 4, y: 0, z: -60, duration: 1.0, ease: "power3.inOut" }, T.hookOut);
  wordsIn(tl, $("#s2a"), T.s2a, { each: 0.08 });
  wordsIn(tl, $("#s2b"), T.s2b, { each: 0.08 });
  wordsOut(tl, $("#s2a"), T.s2out);
  wordsOut(tl, $("#s2b"), T.s2out + 0.05);
  const big = $(".bigname", s2), chip = $(".chip", s2);
  tl.fromTo(big, { opacity: 0 }, { opacity: 1, duration: 0.3 }, 0.15);
  tl.fromTo(big, { x: 40 }, { x: -60, duration: T.whip[0], ease: "none" }, 0);
  tl.fromTo(chip, { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }, 0.3);
  const shot = (at, to, dur = 0.6) => tl.to(rig, { ...to, duration: dur, ease: "power3.inOut" }, at);
  shot(M[3] + 0.04, { x: 0, y: 117, z: 430, rotationY: -4, rotationX: 3 });
  tl.to(rig, { z: 480, duration: M[4] - M[3] - 0.65, ease: "none" }, M[3] + 0.64);
  shot(M[4] + 0.04, { x: -265, y: -327, z: 390, rotationY: 10, rotationX: -2 });
  tl.to(rig, { x: -300, z: 430, duration: T.whip[0] - M[4] - 0.65, ease: "none" }, M[4] + 0.64);
  M.forEach((m, i) => { flash(tl, $(".flash", s2), m + 0.02, i < 3 ? 0.4 : 0.55, i < 3 ? 0.2 : 0.4); punch(tl, stage2, m + 0.02, i < 3 ? 0.025 : 0.045); });
  tl.to(rig, { y: -2400, duration: T.whip[1] - T.whip[0], ease: "power3.in" }, T.whip[0]);
  tl.to([chip, big, $(".scrim-t", s2)], { opacity: 0, duration: 0.25 }, T.whip[0]);
  moveBlur(tl, s2, T.whip[0] + 0.05, 0.7, 18);

  /* ============================================================ benefit rail (moves up) */
  const s3 = $("#s3"), rail = $(".rail", s3), B = T.beats, panels = $$(".bpanel", s3);
  tl.fromTo(rail, { y: 1900 }, { y: 0, duration: B[0] - T.s3[0] + 0.1, ease: "power3.out" }, T.s3[0]);
  moveBlur(tl, rail, T.s3[0], B[0] - T.s3[0] + 0.25, 16);
  for (let i = 1; i < B.length; i++) {
    tl.to(rail, { y: -i * H, duration: T.move, ease: "power3.inOut" }, B[i] - 0.28);
    moveBlur(tl, rail, B[i] - 0.28, T.move, 12);
  }
  panels.forEach((p, i) => {
    const b = B[i], a = i === 0 ? T.s3[0] : b - 0.5, z = (B[i + 1] || T.crane[1]) + 0.25;
    tl.fromTo($(".bui", p), { y: 200 }, { y: -200, duration: z - a, ease: "none" }, a);
    tl.fromTo($(".btxt", p), { y: 50 }, { y: -50, duration: z - a, ease: "none" }, a);
    tl.fromTo($(".bnum", p), { opacity: 0 }, { opacity: 1, duration: 0.3 }, b - 0.05);
    wordsIn(tl, $(`#b${i}h`), b, { each: 0.06, dur: 0.5 });
    tl.fromTo($(".bsub", p), { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }, b + 0.3);
  });
  tl.fromTo($(".b1a", s3), { opacity: 0, y: 80 }, { opacity: 1, y: 0, duration: 0.55, ease: "power3.out" }, B[0] - 0.1);
  tl.fromTo($(".b1b", s3), { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.7)" }, B[0] + 0.55);
  tl.fromTo($(".term", s3), { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }, B[1] - 0.1);
  tl.fromTo($$(".term .tl", s3), { opacity: 0, x: -14 }, { opacity: 1, x: 0, duration: 0.25, ease: "power2.out", stagger: 0.22 }, B[1] + 0.2);
  tl.fromTo($$(".fwchip", s3), { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.4, ease: "power3.out", stagger: 0.08 }, B[2] - 0.1);
  C.drawLines(tl, $$(".fwl", s3), B[2] + 0.2, 0.45, 0.06);
  tl.fromTo($(".fwhub", s3), { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.5)" }, B[2] + 0.45);
  tl.fromTo($(".logline", s3), { opacity: 0 }, { opacity: 1, duration: 0.3 }, B[2] + 0.8);
  tl.to(rail, { y: `-=${H * 0.5}`, opacity: 0, duration: T.crane[1] - T.crane[0], ease: "power3.in" }, T.crane[0]);
  moveBlur(tl, rail, T.crane[0], T.crane[1] - T.crane[0] + 0.1, 14);

  /* ============================================================ modules around D11 Core */
  const s4 = $("#s4"), ecocam = $(".ecocam", s4), cards = $$(".mcard", s4), hub = L.eco.hub;
  tl.fromTo(ecocam, { y: 900, rotationX: 30 }, { y: 0, rotationX: 8, duration: 0.55, ease: "power3.out" }, T.s4[0]);
  tl.to(ecocam, { rotationX: 0, scale: 1.03, duration: T.dive[0] - T.s4[0] - 0.55, ease: "sine.inOut" }, T.s4[0] + 0.55);
  tl.fromTo($(".core", s4), { opacity: 0, scale: 0.4, filter: "brightness(3)" }, { opacity: 1, scale: 1, filter: "brightness(1)", duration: 0.5, ease: "power3.out" }, T.s4[0] + 0.15);
  cards.forEach((c, i) => {
    const s = i % 2 ? 1 : -1;
    tl.fromTo(c, { opacity: 0, x: s * 160, rotationY: s * -55 }, { opacity: 1, x: 0, rotationY: 0, duration: 0.5, ease: "power3.out" }, T.appear0 + i * T.step);
  });
  C.drawLines(tl, $$(".mline", s4), T.appear0 + 0.1, 0.5, T.step);
  T.pulses.forEach((p) => tl.fromTo($$(".mcard .card", s4), { filter: "brightness(1)" },
    { filter: "brightness(1.7)", duration: 0.1, yoyo: true, repeat: 1, ease: "power2.out", stagger: 0.03, immediateRender: false }, p));
  wordsIn(tl, $("#s4b"), T.line, { each: 0.1 });
  wordsOut(tl, $("#s4b"), T.dive[0]);
  tl.to(ecocam, { scale: 3.2, opacity: 0, transformOrigin: `${hub[0]}px ${hub[1]}px`, duration: T.dive[1] - T.dive[0], ease: "power3.in" }, T.dive[0]);
  tl.fromTo(wash, { opacity: 0 }, { opacity: 0.9, duration: 0.25, ease: "power2.in", immediateRender: false }, T.dive[1] - 0.25);
  tl.to(wash, { opacity: 0, duration: 0.45, ease: "power2.out" }, T.dive[1]);

  /* ============================================================ CTA */
  const s6 = $("#s6"), R = T.reveal, sw0 = T.s6[0] + 0.1;
  tl.fromTo($(".rig5", s6), { rotationY: -14, z: -100 }, { rotationY: 0, z: 0, duration: 1.2, ease: "power2.out" }, sw0);
  tl.fromTo($(".logo5", s6), { "--m": "-40%" }, { "--m": "110%", duration: R - sw0, ease: "power2.inOut" }, sw0);
  C.drawLines(tl, $$(".f5 > *", s6), sw0 - 0.1, 0.4, 0.04);
  tl.to($(".f5", s6), { opacity: 0, duration: 0.5 }, R + 0.1);
  tl.fromTo($(".floor-glow", s6), { opacity: 0 }, { opacity: 1, duration: 0.6 }, R - 0.2);
  tl.fromTo($(".c5", s6), { opacity: 0 }, { opacity: 0.8, duration: 0.5 }, R - 0.1);
  tl.fromTo($(".logo5", s6), { filter: "brightness(1)" }, { filter: "brightness(1.9)", duration: 0.06, ease: "none", immediateRender: false }, R);
  tl.to($(".logo5", s6), { filter: "brightness(1)", duration: 0.6, ease: "power2.out" }, R + 0.06);
  tl.fromTo($(".logo5 .logo-sweep i", s6), { xPercent: -260 }, { xPercent: 260, duration: 0.9, ease: "power2.inOut" }, R + 0.1);
  const wm = $(".wordmark", s6), wch = C.splitLetters(wm), mid = (wch.length - 1) / 2;
  tl.set(wm, { opacity: 1 }, R);
  tl.fromTo(wch, { opacity: 0, x: (i) => (i - mid) * 22, filter: "blur(8px)" },
    { opacity: 1, x: 0, filter: "blur(0px)", duration: 0.7, ease: "power3.out", stagger: { each: 0.01, from: "center" } }, R + 0.02);
  wordsIn(tl, $("#ctal"), T.cta, { each: 0.07 });
  const cta = $(".cta", s6);
  tl.fromTo(cta, { opacity: 0, scale: 0.8, y: 20 }, { opacity: 1, scale: 1, y: 0, duration: 0.55, ease: "back.out(1.8)" }, T.btn);
  tl.fromTo($(".cta-sheen", s6), { xPercent: -200 }, { xPercent: 520, duration: 0.8, ease: "power2.inOut" }, T.btn + 0.3);
  tl.fromTo($(".fwrow", s6), { opacity: 0 }, { opacity: 1, duration: 0.4 }, T.fw);
  tl.fromTo($(".stage", s6), { scale: 1 }, { scale: 1.04, duration: T.dur - R - 1, ease: "none" }, R + 1);
  tl.fromTo($("#fadeblack"), { opacity: 0 }, { opacity: 1, duration: T.dur - T.fadeOut, ease: "power1.in" }, T.fadeOut);

  window.__timelines = window.__timelines || {};
  window.__timelines["main"] = tl;

  /* ============================================================ per-frame */
  const dustCtx = C.canvas($("#fxdust"), W, H), dust = C.dust({ W, H, n: 150 });
  const fx5 = C.canvas($("#fx5"), W, H), lg5 = L.logo5;
  const streaks5 = C.streaks({ cx: lg5.cx, cy: lg5.cy, W, from: T.s6[0], to: R, n: 6, seed: 19, spreadY: 300 });
  const floats = $$("#s2 .float[data-i]"), chipLabels = $$("#s2 .cl");
  const morph = C.morph({ planes: $$("#s2 .pl .float"), times: M, sweeps: T.sweeps, x0: -40, x1: W + 40, blade: $("#s2 .blade"),
    onStep(k, bx, active) {
      const r = chip.getBoundingClientRect(), cx = r.left + r.width / 2;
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
      floats.forEach((f) => { const i = +f.dataset.i; f.style.transform = `translateY(${Math.sin(t * 1.1 + i * 1.7) * 6}px)`; });
      morph.render(t);
    }
    if (t >= T.s6[0] - 0.05) {
      fx5.clearRect(0, 0, W, H);
      streaks5.draw(fx5, t);
      C.flare(fx5, t, { at: R, cx: lg5.cx, cy: lg5.cy, width: 1000, life: 0.9, strength: 0.8 });
    }
    grain.render(t);
  }
  frame(0);
  C.onSeek((t) => frame(t));
})();
