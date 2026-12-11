/* D11 Cine — reusable cinematic building blocks for D11 product trailers (HyperFrames + GSAP).
 *
 * Everything is deterministic: canvas layers and per-frame layouts are pure functions of timeline
 * time, drawn from the HyperFrames `hf-seek` event; random choices come from a seeded generator.
 *
 *   D11Cine.onSeek(fn)                       call fn(t) on every seek (and once at t=0)
 *   D11Cine.canvas(el, W, H)                 DPR-aware 2D context sized to the composition
 *   D11Cine.samplePoints(src, opts)          Promise<[{x,y,r,g,b}]> target points from an image's alpha
 *   D11Cine.particlesToImage(opts)           {draw(ctx,t)} particles fly in from depth and lock into points
 *   D11Cine.streaks(opts)                    {draw(ctx,t)} anamorphic light streaks converging on a point
 *   D11Cine.dust(opts)                       {draw(ctx,t)} slow parallax dust
 *   D11Cine.flare(ctx, t, opts)              horizontal anamorphic flare pulse
 *   D11Cine.drawLines(tl, paths, at, dur)    SVG stroke draw-on
 *   D11Cine.typeIn(tl, el, at, opts)         letter-by-letter blur-to-sharp type
 *   D11Cine.lineOut(tl, el, at, dur)         soft exit for a text line
 *   D11Cine.morph(opts)                      {render(t)} frame-exact theme morph under a light blade (use this)
 *   D11Cine.themeMorph(tl, planes, times, opts)  older GSAP-only version (blade and wipe not locked together)
 *   D11Cine.orbit(opts)                      {render(t)} ecosystem: core + nodes on a tilted orbit, links, pulses
 *   D11Cine.grain(el)                        {render(t)} film grain that changes 24x a second
 */
(function () {
  "use strict";

  function rng(seed) {
    let a = seed >>> 0;
    return function () {
      a = (a + 0x6d2b79f5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const ease = {
    inOut3: (k) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2),
    out3: (k) => 1 - Math.pow(1 - k, 3),
    out5: (k) => 1 - Math.pow(1 - k, 5),
    in2: (k) => k * k,
    smooth: (k) => k * k * (3 - 2 * k),
  };
  const win = (t, a, b) => clamp((t - a) / (b - a));

  function onSeek(fn) {
    window.addEventListener("hf-seek", (e) => fn(e.detail.time));
    fn(0);
  }

  function buildReady(key, promise) {
    window.__hf = window.__hf || {};
    window.__hf.buildReady = window.__hf.buildReady || {};
    window.__hf.buildReady[key] = promise;
    return promise;
  }

  function canvas(el, W, H) {
    const dpr = Math.min(window.devicePixelRatio || 1, 2.5);
    el.width = Math.round(W * dpr);
    el.height = Math.round(H * dpr);
    const ctx = el.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.W = W;
    ctx.H = H;
    return ctx;
  }

  function loadImage(src) {
    return new Promise((res, rej) => {
      const im = new Image();
      im.onload = () => res(im);
      im.onerror = rej;
      im.src = src;
    });
  }

  /* Points from an image's opaque pixels, centred on the image, scaled to `width` px. */
  async function samplePoints(src, { width = 520, step = 3, count = 2400, seed = 7, minAlpha = 140 } = {}) {
    const im = await loadImage(src);
    const w = Math.round(width / step);
    const h = Math.round((im.height / im.width) * width / step);
    const c = document.createElement("canvas");
    c.width = w;
    c.height = h;
    const g = c.getContext("2d");
    g.drawImage(im, 0, 0, w, h);
    const d = g.getImageData(0, 0, w, h).data;
    const pts = [];
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        const i = (y * w + x) * 4;
        if (d[i + 3] >= minAlpha) pts.push({ x: (x - w / 2) * step, y: (y - h / 2) * step, r: d[i], g: d[i + 1], b: d[i + 2] });
      }
    const r = rng(seed);
    for (let i = pts.length - 1; i > 0; i--) {
      const j = Math.floor(r() * (i + 1));
      [pts[i], pts[j]] = [pts[j], pts[i]];
    }
    return pts.slice(0, count);
  }

  /* Particles start scattered deep in space and spiral into `points` around (cx, cy), all locked by `lock`. */
  function particlesToImage({ points, cx, cy, start, lock, fadeAfter = 0.6, seed = 11, focal = 900, spread = 1700, sizeK = 1 }) {
    const r = rng(seed);
    const P = points.map((p) => {
      const ang = r() * Math.PI * 2;
      const rad = spread * (0.35 + r() * 0.65);
      const delay = r() * (lock - start) * 0.42;
      const dur = (lock - start - delay) * (0.82 + r() * 0.18);
      const lum = (p.r + p.g + p.b) / 765;
      return {
        tx: p.x, ty: p.y,
        sx: Math.cos(ang) * rad, sy: Math.sin(ang) * rad * 0.62, sz: 1400 + r() * 2600,
        delay, dur, swirl: (r() < 0.5 ? -1 : 1) * (1.2 + r() * 2.2),
        size: (0.7 + r() * 1.3) * sizeK,
        col: lum > 0.62 ? "235,244,255" : lum > 0.3 ? "79,209,255" : "30,155,255",
        spark: r() < 0.12, sdx: (r() - 0.5) * 2, sdy: (r() - 0.5) * 2,
      };
    });
    function pos(p, t) {
      const k = clamp((t - start - p.delay) / p.dur);
      const e = ease.inOut3(k);
      const a = (1 - e) * (1 - e) * p.swirl;
      const ox = (p.sx - p.tx) * (1 - e), oy = (p.sy - p.ty) * (1 - e);
      const x = p.tx + ox * Math.cos(a) - oy * Math.sin(a);
      const y = p.ty + ox * Math.sin(a) + oy * Math.cos(a);
      const z = p.sz * Math.pow(1 - e, 1.6);
      const s = focal / (focal + z);
      return [cx + x * s, cy + y * s, s, k];
    }
    return {
      draw(ctx, t) {
        if (t < start || t > lock + fadeAfter + 1.2) return;
        ctx.save();
        ctx.globalCompositeOperation = "lighter";
        ctx.lineCap = "round";
        const fade = 1 - clamp((t - lock) / fadeAfter);
        for (const p of P) {
          const born = clamp((t - start - p.delay) / 0.25);
          if (born <= 0) continue;
          if (t > lock && p.spark) {
            const u = t - lock;
            const a = Math.exp(-u * 2.2) * 0.9;
            if (a < 0.02) continue;
            ctx.fillStyle = `rgba(${p.col},${a})`;
            ctx.beginPath();
            ctx.arc(cx + p.tx + p.sdx * u * 60, cy + p.ty + p.sdy * u * 60, p.size * 0.9, 0, 6.283);
            ctx.fill();
            continue;
          }
          if (fade <= 0) continue;
          const [x, y, s, k] = pos(p, t);
          const [px, py] = pos(p, t - 0.035);
          const alpha = born * fade * (0.35 + 0.65 * k);
          ctx.strokeStyle = `rgba(${p.col},${alpha})`;
          ctx.lineWidth = Math.max(0.6, p.size * s * (1 + (1 - k) * 1.5));
          ctx.beginPath();
          ctx.moveTo(px, py);
          ctx.lineTo(x + 0.01, y);
          ctx.stroke();
        }
        ctx.restore();
      },
    };
  }

  function streaks({ cx, cy, n = 14, from = 0.5, to = 3.0, seed = 5, W = 1920, spreadY = 280 }) {
    const r = rng(seed);
    const S = Array.from({ length: n }, () => {
      const left = r() < 0.5;
      return {
        left, y: cy + (r() - 0.5) * 2 * spreadY * (0.3 + r() * 0.7), t0: from + r() * (to - from - 0.7),
        dur: 0.55 + r() * 0.5, len: 260 + r() * 640, w: 0.8 + r() * 1.6, warm: r() < 0.25,
      };
    });
    return {
      draw(ctx, t) {
        ctx.save();
        ctx.globalCompositeOperation = "lighter";
        for (const s of S) {
          const k = (t - s.t0) / s.dur;
          if (k <= 0 || k >= 1) continue;
          const e = ease.in2(k);
          const head = s.left ? lerp(-s.len, cx - 40, e) : lerp(W + s.len, cx + 40, e);
          const tail = s.left ? head - s.len * (1 - e * 0.7) : head + s.len * (1 - e * 0.7);
          const yy = lerp(s.y, cy, e * 0.65);
          const a = Math.sin(k * Math.PI) * 0.85;
          const g = ctx.createLinearGradient(tail, yy, head, yy);
          const c = s.warm ? "255,255,255" : "79,209,255";
          g.addColorStop(0, `rgba(${c},0)`);
          g.addColorStop(1, `rgba(${c},${a})`);
          ctx.strokeStyle = g;
          ctx.lineWidth = s.w;
          ctx.beginPath();
          ctx.moveTo(tail, yy);
          ctx.lineTo(head, yy);
          ctx.stroke();
        }
        ctx.restore();
      },
    };
  }

  function dust({ W, H, n = 170, seed = 3, drift = 14 }) {
    const r = rng(seed);
    const D = Array.from({ length: n }, () => ({ x: r() * W, y: r() * H, z: 0.25 + r() * 0.75, ph: r() * 6.283, a: 0.05 + r() * 0.22 }));
    return {
      draw(ctx, t, level = 1) {
        if (level <= 0) return;
        ctx.save();
        ctx.globalCompositeOperation = "lighter";
        for (const d of D) {
          const x = (((d.x - t * drift * d.z) % W) + W) % W;
          const y = d.y + Math.sin(t * 0.35 + d.ph) * 10 * d.z;
          const a = d.a * level * (0.6 + 0.4 * Math.sin(t * 0.9 + d.ph * 3));
          ctx.fillStyle = `rgba(150,205,255,${a})`;
          ctx.beginPath();
          ctx.arc(x, y, 0.6 + d.z * 1.6, 0, 6.283);
          ctx.fill();
        }
        ctx.restore();
      },
    };
  }

  function flare(ctx, t, { at, cx, cy, width = 1400, life = 0.9, strength = 0.75 }) {
    const u = t - at;
    if (u < -0.08 || u > life) return;
    const a = (u < 0 ? (u + 0.08) / 0.08 : Math.exp(-u * 4.2)) * strength;
    ctx.save();
    ctx.globalCompositeOperation = "lighter";
    const g = ctx.createLinearGradient(cx - width / 2, 0, cx + width / 2, 0);
    g.addColorStop(0, "rgba(79,209,255,0)");
    g.addColorStop(0.5, `rgba(225,242,255,${a})`);
    g.addColorStop(1, "rgba(79,209,255,0)");
    ctx.fillStyle = g;
    ctx.fillRect(cx - width / 2, cy - 1.2, width, 2.4);
    const rg = ctx.createRadialGradient(cx, cy, 0, cx, cy, 160);
    rg.addColorStop(0, `rgba(120,200,255,${a * 0.35})`);
    rg.addColorStop(1, "rgba(120,200,255,0)");
    ctx.fillStyle = rg;
    ctx.fillRect(cx - 160, cy - 160, 320, 320);
    ctx.restore();
  }

  /* ------------------------------------------------------------------ GSAP helpers */
  function drawLines(tl, paths, at, dur, stagger = 0.08) {
    paths.forEach((p, i) => {
      const L = p.getTotalLength ? p.getTotalLength() : 1000;
      p.style.strokeDasharray = `${L} ${L}`;
      tl.fromTo(p, { strokeDashoffset: L }, { strokeDashoffset: 0, duration: dur, ease: "power2.inOut", immediateRender: true }, at + i * stagger);
    });
  }

  function splitLetters(el) {
    if (el.dataset.split) return el.querySelectorAll(".ch");
    const walk = (node) => {
      [...node.childNodes].forEach((c) => {
        if (c.nodeType === 3) {
          const frag = document.createDocumentFragment();
          for (const ch of c.textContent) {
            const s = document.createElement("span");
            s.className = "ch";
            s.textContent = ch === " " ? " " : ch;
            frag.appendChild(s);
          }
          c.replaceWith(frag);
        } else walk(c);
      });
    };
    walk(el);
    el.dataset.split = "1";
    return el.querySelectorAll(".ch");
  }

  function typeIn(tl, el, at, { each = 0.028, dur = 0.55, y = 14, blur = 10 } = {}) {
    const chars = splitLetters(el);
    tl.fromTo(chars, { opacity: 0, y, filter: `blur(${blur}px)` },
      { opacity: 1, y: 0, filter: "blur(0px)", duration: dur, ease: "power3.out", stagger: each, immediateRender: true }, at);
    return chars;
  }

  function lineOut(tl, el, at, dur = 0.45) {
    tl.to(el, { opacity: 0, y: -10, filter: "blur(8px)", duration: dur, ease: "power2.in" }, at);
  }

  /* Each plane holds stacked layers (.layer). At every time in `times`, a light blade sweeps across
     `bounds` (x from left to right in composition px) and reveals the next layer of each plane as the
     blade passes the plane's centre x. */
  function themeMorph(tl, planes, times, { blade, x0 = 0, x1 = 1920, sweep = 0.7 } = {}) {
    times.forEach((T, step) => {
      if (blade) {
        tl.fromTo(blade, { x: x0, opacity: 0 }, { x: x1, duration: sweep, ease: "power2.inOut", immediateRender: false }, T);
        tl.to(blade, { opacity: 1, duration: 0.12, ease: "none" }, T);
        tl.to(blade, { opacity: 0, duration: 0.15, ease: "none" }, T + sweep - 0.15);
      }
      planes.forEach((pl) => {
        const layers = pl.el.querySelectorAll(".layer");
        const next = layers[step + 1], prev = layers[step];
        if (!next) return;
        const k = clamp((pl.cx - x0) / (x1 - x0));
        const at = T + ease.inOut3(k) * sweep - 0.06;
        tl.fromTo(next, { clipPath: "inset(0% 100% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 0.32, ease: "power2.out", immediateRender: true }, at);
        tl.fromTo(prev, { clipPath: "inset(0% 0% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 100%)", duration: 0.32, ease: "power2.out", immediateRender: false }, at);
        const sheen = pl.el.querySelector(".sheen");
        if (sheen) tl.fromTo(sheen, { xPercent: -120, opacity: 0.9 }, { xPercent: 120, opacity: 0, duration: 0.5, ease: "power2.out", immediateRender: false }, at);
      });
    });
  }

  /* Frame-exact theme morph. A light blade sweeps from x0 to x1 (screen px) at each time in `times`;
     on every plane the edge between the old and the new layer sits exactly under the blade, measured
     from the plane's real on-screen box (works for planes rotated in 3D). `onStep(k, bx, active)` lets
     labels/values switch when the blade passes them. Call render(t) from hf-seek AFTER transforms are set.
     local: true sweeps the blade across the (single) plane's own box instead of x0..x1. */
  function morph({ planes, times, sweep = 0.7, sweeps = null, x0 = 0, x1 = 1920, blade, local = false, pad = 24, onStep }) {
    const P = planes.map((el) => ({ el, layers: [...el.querySelectorAll(".layer")], sheen: el.querySelector(".sheen") }));
    return {
      render(t) {
        let k = -1, u = 1;
        for (let i = 0; i < times.length; i++) if (t >= times[i]) { k = i; u = clamp((t - times[i]) / (sweeps ? sweeps[i] : sweep)); }
        const active = k >= 0 && u < 1;
        const e = ease.inOut3(u);
        let a = x0, b = x1;
        if (local && P[0]) { const r = P[0].layers[0].getBoundingClientRect(); a = r.left - pad; b = r.right + pad; }
        const bx = lerp(a, b, e);
        if (blade) {
          blade.style.opacity = active ? String(Math.min(1, Math.sin(u * Math.PI) * 2.5)) : "0";
          blade.style.transform = `translateX(${bx}px)`;
        }
        const state = active ? k : k + 1;
        for (const p of P) {
          const r = p.layers[0].getBoundingClientRect();
          const f = active ? clamp((bx - r.left) / Math.max(1, r.width)) : 0;
          p.layers.forEach((ly, i) => {
            if (active && i === k + 1) { ly.style.opacity = "1"; ly.style.clipPath = `inset(0% ${((1 - f) * 100).toFixed(3)}% 0% 0%)`; }
            else if (active && i === k) { ly.style.opacity = "1"; ly.style.clipPath = `inset(0% 0% 0% ${(f * 100).toFixed(3)}%)`; }
            else if (!active && i === state) { ly.style.opacity = "1"; ly.style.clipPath = "none"; }
            else { ly.style.opacity = "0"; ly.style.clipPath = "none"; }
          });
          if (p.sheen) {
            const on = active && f > 0 && f < 1;
            p.sheen.style.opacity = on ? "0.9" : "0";
            p.sheen.style.transform = `translateX(${((f - 0.5) * 100).toFixed(2)}%)`;
          }
        }
        if (onStep) onStep(k, bx, active);
      },
    };
  }

  /* ------------------------------------------------------------------ ecosystem */
  function orbit({ root, core, nodes, links, pulses, ring, cx, cy, rx, ry, rot0 = -1.5708, spin = 0.1,
    appear0, step, alone, together, pulseTimes, dive, pulseDur = 0.42 }) {
    const N = nodes.length;
    const smooth = (t, a, b) => ease.smooth(win(t, a, b));
    return {
      render(t) {
        const sep = alone ? smooth(t, alone[0], alone[0] + 0.7) - smooth(t, together[0] - 0.2, together[0] + 0.5) : 0;
        const rot = rot0 + spin * (t - appear0) + (together ? 0.35 * ease.inOut3(win(t, together[0], together[1])) : 0);
        const kx = rx * (1 + 0.2 * sep), ky = ry * (1 + 0.2 * sep);
        const pts = [];
        for (let i = 0; i < N; i++) {
          const th = rot + (i * 2 * Math.PI) / N;
          const x = cx + kx * Math.cos(th), y = cy + ky * Math.sin(th);
          const depth = (Math.sin(th) + 1) / 2;
          const ap = ease.out3(win(t, appear0 + i * step, appear0 + i * step + 0.45));
          const scale = (0.8 + 0.28 * depth) * (0.65 + 0.35 * ap);
          let flash = 0;
          for (const pt of pulseTimes || []) flash = Math.max(flash, Math.exp(-Math.pow((t - (pt + pulseDur)) / 0.12, 2)));
          const n = nodes[i];
          n.style.transform = `translate(${x}px, ${y}px) translate(-50%, -50%) scale(${scale})`;
          n.style.opacity = String(ap * (0.55 + 0.45 * depth));
          n.style.zIndex = String(10 + Math.round(depth * 10));
          n.style.setProperty("--flash", flash.toFixed(3));
          pts.push([x, y, ap, depth]);
          const L = links[i];
          const lk = ease.inOut3(win(t, appear0 + i * step - 0.1, appear0 + i * step + 0.3));
          L.setAttribute("x1", cx); L.setAttribute("y1", cy);
          L.setAttribute("x2", lerp(cx, x, lk)); L.setAttribute("y2", lerp(cy, y, lk));
          L.style.opacity = String(lk * (1 - 0.82 * sep) * (0.45 + 0.55 * depth) + flash * 0.5);
        }
        if (pulses) {
          pulses.forEach((dot, i) => {
            let best = -1;
            for (const pt of pulseTimes || []) { const k = (t - pt) / pulseDur; if (k >= 0 && k <= 1) best = k; }
            if (best < 0) { dot.style.opacity = "0"; return; }
            const [x, y] = pts[i];
            const k = ease.inOut3(best);
            dot.setAttribute("cx", lerp(cx, x, k)); dot.setAttribute("cy", lerp(cy, y, k));
            dot.style.opacity = String(Math.sin(best * Math.PI));
          });
        }
        if (ring) ring.style.strokeDashoffset = String(-t * 26);
        if (core) {
          const br = 1 + 0.025 * Math.sin(t * 2.6);
          core.style.transform = `translate(${cx}px, ${cy}px) translate(-50%, -50%) scale(${br})`;
        }
        if (root && dive) {
          const d = ease.in2(win(t, dive[0], dive[1]));
          root.style.transform = `scale(${1 + d * 2.6})`;
          root.style.transformOrigin = `${cx}px ${cy}px`;
          root.style.opacity = String(1 - win(t, dive[1] - 0.18, dive[1]));
        }
      },
    };
  }

  function grain(el) {
    return {
      render(t) {
        const f = Math.floor(t * 24);
        const r = rng(f * 7919 + 13);
        el.style.backgroundPosition = `${Math.floor(r() * 256)}px ${Math.floor(r() * 256)}px`;
      },
    };
  }

  window.D11Cine = { rng, clamp, lerp, ease, win, onSeek, buildReady, canvas, loadImage, samplePoints, particlesToImage,
    streaks, dust, flare, drawLines, splitLetters, typeIn, lineOut, themeMorph, morph, orbit, grain };
})();
