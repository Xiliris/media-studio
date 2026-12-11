/* D11 Brand Reveal V2 — shared direction helpers (kinetic type, camera moves). Uses GSAP + D11Cine. */
(function () {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];

  /* words rise out of their masks; slam = drop in from big + blur */
  function wordsIn(tl, el, at, { each = 0.07, dur = 0.6, slam = false } = {}) {
    const wi = $$(".wi", el);
    if (slam) {
      tl.fromTo(wi, { yPercent: 0, scale: 1.9, autoAlpha: 0, filter: "blur(14px)" },
        { scale: 1, autoAlpha: 1, filter: "blur(0px)", duration: dur, ease: "expo.out", stagger: each, immediateRender: true }, at);
    } else {
      // hidden (autoAlpha 0) while parked below the mask, so checks don't count it as visible text
      tl.fromTo(wi, { yPercent: 118, rotation: 5, autoAlpha: 0 },
        { yPercent: 0, rotation: 0, autoAlpha: 1, duration: dur, ease: "expo.out", stagger: each, immediateRender: true }, at);
    }
    return wi;
  }

  function wordsOut(tl, el, at, { each = 0.035, dur = 0.38, dir = -1 } = {}) {
    const wi = $$(".wi", el);
    tl.to(wi, { yPercent: 118 * dir, rotation: -3 * dir, duration: dur, ease: "power3.in", stagger: each }, at);
    tl.set(wi, { autoAlpha: 0 }, at + dur + each * wi.length);
  }

  /* a short camera punch on a container (scale in, settle) */
  function punch(tl, el, at, k = 0.035) {
    tl.fromTo(el, { scale: 1 }, { scale: 1 + k, duration: 0.09, ease: "power2.out", immediateRender: false }, at);
    tl.to(el, { scale: 1, duration: 0.45, ease: "power3.out" }, at + 0.09);
  }

  function flash(tl, el, at, peak = 0.5, dur = 0.42) {
    tl.fromTo(el, { opacity: 0 }, { opacity: peak, duration: 0.07, ease: "power2.out", immediateRender: false }, at);
    tl.to(el, { opacity: 0, duration: dur, ease: "power2.out" }, at + 0.07);
  }

  /* motion blur during a move: blur up, then back to sharp */
  function moveBlur(tl, el, at, dur, px = 10) {
    tl.fromTo(el, { filter: "blur(0px)" }, { filter: `blur(${px}px)`, duration: dur / 2, ease: "power2.in", immediateRender: false }, at);
    tl.to(el, { filter: "blur(0px)", duration: dur / 2, ease: "power2.out" }, at + dur / 2);
  }

  window.V2 = { $, $$, wordsIn, wordsOut, punch, flash, moveBlur };
})();
