"""Original score + sound design for the D11 Brand Reveal, generated from the same TIMING as the picture.

    py score.py 16x9|9x16     -> <o>/assets/audio/score.wav

120 bpm, A minor (Am - F - C - G, one chord per bar). Everything is synthesised here (sine/noise),
no samples, no third-party music. Loudness is mastered after render (-14 LUFS, -1 dBTP).
"""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "tools"))
import audio as A  # noqa: E402
from audio import SR, kt, bp, Track  # noqa: E402
from build import TIMING, MODULES  # noqa: E402

PROG = ["Am", "F", "C", "G"]
PENTA = [440.0 * 2 ** (n / 12) for n in (0, 3, 5, 7, 10, 12, 15)]  # A C D E G A C (octave 4-5)


def env_curve(points, n):
    """Piecewise-linear gain curve from [(t, g), ...]."""
    t = np.arange(n) / SR
    xs, ys = zip(*points)
    return np.interp(t, xs, ys)


def kick(rng, hard=False):
    k = kt(0.55)
    body = np.sin(2 * np.pi * (44 * k + (120 if hard else 85) * 0.035 * (1 - np.exp(-k / 0.035)))) * np.exp(-k / (0.32 if hard else 0.24))
    click = bp(rng.standard_normal(len(k)), 1500, 7000) * np.exp(-k / 0.003) * 0.25
    return body + click


def hat(rng, d=0.05):
    return bp(rng.standard_normal(int(d * SR)), 7000, 16000) * np.exp(-kt(d) / (d / 4))


def pluck(f, d=0.32):
    k = kt(d)
    s = np.sin(2 * np.pi * f * k) + 0.35 * np.sin(2 * np.pi * 2 * f * k) + 0.12 * np.sin(2 * np.pi * 3 * f * k)
    return s * np.exp(-k / 0.1) * np.clip(k / 0.002, 0, 1)


def pad(freqs, d, bright=0.5):
    k = kt(d)
    sig = np.zeros((len(k), 2))
    for f in freqs:
        for h in range(1, 7):
            g = (1 / h) * (bright if h > 2 else 1)
            sig[:, 0] += np.sin(2 * np.pi * f * h * k * 1.0035 + h) * g
            sig[:, 1] += np.sin(2 * np.pi * f * h * k * 0.9965 + 2 * h) * g
    e = np.clip(k / 0.6, 0, 1) * np.clip((d - k) / 0.9, 0, 1)
    return sig * e[:, None] / len(freqs)


def ui_tick(rng, f=2600):
    a, b = A.sfx_tick(rng, f) * 0.9, A.sfx_pop(rng) * 0.25
    out = np.zeros(max(len(a), len(b)))
    out[: len(a)] += a
    out[: len(b)] += b
    return out


def score(o):
    T = TIMING[o]
    dur, beat = T["dur"], 60.0 / T["bpm"]
    bar = beat * 4
    rng = np.random.default_rng(23)
    mus, sfx = Track(dur + 3), Track(dur + 3)
    n = mus.n
    t = np.arange(n) / SR
    s1, s2, s3, s4, s5 = (T[k] for k in ("s1", "s2", "s3", "s4", "s5"))
    lock, R = T["lock"], T["reveal"]
    breath_end = s5[0] + T["breath"]
    tail = min(.5, (R - s5[0]) * .35)          # how long the music rings out after the thread lands
    hold = max(breath_end, s5[0] + tail) + .01

    # ------------------------------------------------ drone + air (whole film)
    dr = env_curve([(0, 0), (1.2, .55), (lock, .7), (lock + .2, 1), (s2[0], .7), (s5[0] - .01, .8), (s5[0] + tail, .22), (hold, .22),
                    (R, .7), (R + .1, 1.0), (dur, .55), (dur + 3, 0)], n)
    for f, g in ((55, .22), (82.41, .07), (110, .06), (164.8, .025)):
        mus.buf[:, 0] += np.sin(2 * np.pi * f * t * 1.0012) * g * dr
        mus.buf[:, 1] += np.sin(2 * np.pi * f * t * 0.9988) * g * dr
    air = bp(rng.standard_normal(n), 300, 5000) * 0.018 * env_curve([(0, 0), (1, 1), (s5[0], 1), (s5[0] + tail, .35), (hold, .35), (R, 1), (dur + 3, 0)], n)
    mus.buf += np.stack([air, np.roll(air, 900)], 1)

    # ------------------------------------------------ pads, one chord per bar, from lock onwards
    g_pad = env_curve([(0, 0), (lock - .2, 0), (lock, .9), (s2[0], .7), (s3[0], .9), (T["alone"][0], .55), (T["together"][0], 1.0),
                       (s4[0], .8), (s5[0] - .02, .9), (s5[0] + tail, 0), (hold, 0), (R - .5, .3), (R, 1.2), (dur, .9)], n)
    pad_bus = Track(dur + 3)
    i = 0
    while i * bar < dur + 1:
        ch = A.chord_freqs(PROG[i % 4], octave=3)
        pad_bus.add(i * bar, pad([f * 2 for f in ch] + [ch[0]], bar + 1.0, bright=.45 if i * bar < s4[0] else .7), .055)
        i += 1
    mus.buf += pad_bus.buf * g_pad[:, None]

    # ------------------------------------------------ rhythm
    kk, kh = kick(rng), kick(rng, True)
    hh = hat(rng)
    alone = T["alone"]
    for j in range(int(dur / beat) + 1):
        tb = j * beat
        ch = A.chord_freqs(PROG[int(tb / bar) % 4], octave=2)
        in_alone = alone[0] + .2 <= tb < T["together"][0]
        if s2[0] <= tb < s3[0] - .01:
            mus.add(tb, kk, .32 if tb >= s2[0] + bar else .2)
            mus.add(tb + beat / 2, hh, .03, .3)
        elif s3[0] <= tb < s4[0] - .01:
            if not in_alone:
                mus.add(tb, kk, .38)
                mus.add(tb + beat / 2, hh, .04, .3)
            for s in range(4 if not in_alone else 2):
                f = ch[(j * 4 + s) % 3] * 4
                mus.add(tb + s * beat / (4 if not in_alone else 2), pluck(f), .05 if not in_alone else .035, .4 if s % 2 else -.4)
        elif s4[0] <= tb < s5[0] - .01:
            mus.add(tb, kh, .5)
            for s in range(2 if tb < s5[0] - bar else 4):
                mus.add(tb + s * beat / (2 if tb < s5[0] - bar else 4), hh, .045, .3 if s % 2 else -.3)
            for e8 in (0, beat / 2):  # bass
                r = ch[0]
                k = kt(beat * .42)
                b = sum(np.sin(2 * np.pi * r * h * k) / h ** 1.7 for h in range(1, 8)) * np.clip(k / .004, 0, 1) * np.exp(-k / .14)
                mus.add(tb + e8, b, .16)
            for s in range(4):
                f = A.chord_freqs(PROG[int(tb / bar) % 4], octave=4)[(j * 4 + s) % 3]
                mus.add(tb + s * beat / 4, pluck(f, .2), .035, .45 if s % 2 else -.45)

    # no hard gate at s5: the rhythm already stops a beat earlier, drone/pads/air ring out via their envelopes
    mus.buf = A.reverb(mus.buf, 2.4, .32)

    # ------------------------------------------------ sound design
    def riser_to(at, d=1.6, g=.55):
        sfx.add(at - d, A.sfx_riser(rng, d), g)

    def whoosh(at, d=.7, g=.5, pan=0):
        w = A.sfx_whoosh(rng, d)
        sfx.add(at - d * .45, w, g)

    # S1
    for k in range(5 if o == "16x9" else 3):
        whoosh(T["partStart"] + .2 + k * (lock - T["partStart"]) / 5, .8, .22)
    riser_to(lock, min(1.8, lock - .2), .5)
    sfx.add(lock, A.sfx_impact(rng, heavy=True), .9)
    sfx.add(lock, A.sfx_subdrop(rng, 1.4), .55)
    sfx.add(lock + .04, A.sfx_glint(rng), .35)
    for k in range(5):
        sfx.add(T["facetsAt"] + .9 + k * .07, A.sfx_tick(rng, 3200 + k * 260), .06)
    whoosh(s1[1], .6, .45)
    # S2
    for m_ in T["morphs"]:
        whoosh(m_ + .35, .7, .3)
        sfx.add(m_ + .3, ui_tick(rng, 2400), .14)
        sfx.add(m_ + .42, A.sfx_pop(rng), .08)
    sfx.add(s2[1] - .5, A.sfx_riser(rng, .5)[::-1] * .8, .35)  # reverse swell into the point
    # S3
    sfx.add(s3[0], A.sfx_impact(rng), .55)
    sfx.add(s3[0], A.sfx_subdrop(rng, 1.0), .5)
    for i_ in range(len(MODULES)):
        f = PENTA[i_ % len(PENTA)] * 2
        sfx.add(T["appear0"] + i_ * T["step"], pluck(f, .4) * .8 + np.pad(A.sfx_pop(rng) * .2, (0, len(kt(.4)) - len(kt(.12)))), .14, -.5 + i_ * .2)
    for p in T["pulses"]:
        sfx.add(p, A.sfx_glint(rng), .22)
        sfx.add(p + .42, ui_tick(rng, 3000), .08)
    riser_to(s4[0], 1.2 if o == "16x9" else .5, .5)
    # S4
    sfx.add(s4[0], A.sfx_impact(rng), .7)
    if T["macro"]:
        sfx.add(T["macro"][0] + .1, A.sfx_glint(rng), .15)
    whoosh(T["arch"][0] + .3, .9, .4)
    for i_ in range(4):
        sfx.add(T["arch"][0] + .85 + i_ * .09, A.sfx_tick(rng, 1800 + i_ * 300), .07)
    for st in T["tokenSteps"]:
        sfx.add(st, ui_tick(rng, 2800), .12)
    for mt in T["montage"]:
        whoosh(mt + .45, .45, .3)
        sfx.add(mt, A.sfx_impact(rng), .16)
    if T.get("collapse"):
        d = T["point"] - T["collapse"] + .1
        suck = np.flip(A.sfx_whoosh(rng, d), 0)  # reversed whoosh: the line is pulled in
        sfx.add(T["collapse"], suck, .55)
        sfx.add(T["point"], A.sfx_glint(rng), .3)
        k = kt(T["stretch"][1] - T["stretch"][0] + .25)
        q = k / k[-1]
        tone = np.sin(2 * np.pi * (900 * k + 900 * k * q / 2)) * np.sin(np.pi * q) * .12  # rising shimmer as the thread stretches
        sfx.add(T["stretch"][0], np.stack([tone, np.roll(tone, 240)], 1), .5)
    riser_to(s5[0], 1.6 if o == "16x9" else 1.0, .35)
    # S5
    # the thread lands: a soft low hit catches the S4 riser, its tail carries the breath, the reveal riser starts right away
    sfx.add(s5[0], A.sfx_impact(rng), .38)
    sfx.add(s5[0], A.sfx_subdrop(rng, 1.2), .42)
    sfx.add(s5[0] + .02, A.sfx_glint(rng), .12)
    rd = R - s5[0] - .05
    rise = A.sfx_riser(rng, rd)
    rise = rise * (np.linspace(0, 1, len(rise)) ** 1.6)[:, None] if rise.ndim == 2 else rise * np.linspace(0, 1, len(rise)) ** 1.6
    sfx.add(s5[0] + .05, rise, .5)
    sfx.add(R, A.sfx_impact(rng, heavy=True), 1.0)
    sfx.add(R, A.sfx_braam(rng, root=55.0), .75)
    sfx.add(R, A.sfx_subdrop(rng, 1.8), .6)
    sfx.add(R + .08, A.sfx_glint(rng), .4)
    sfx.add(T["sub"], A.sfx_glint(rng), .18)
    sfx.add(T["url"], ui_tick(rng, 2200), .1)
    sfx.buf = A.reverb(sfx.buf, 1.6, .2, seed=9)

    mix = mus.buf + sfx.buf
    fade = env_curve([(0, 1), (T["fadeOut"], 1), (dur, .0), (dur + 3, 0)], n)
    mix *= fade[:, None]
    mix = mix[: int(dur * SR)]
    mix *= .89 / max(1e-6, np.abs(mix).max())
    out = os.path.join(HERE, o, "assets", "audio", "score.wav")
    A.write_wav(out, mix)
    print("score:", out, f"{dur:.1f}s")


if __name__ == "__main__":
    score(sys.argv[1] if len(sys.argv) > 1 else "16x9")
