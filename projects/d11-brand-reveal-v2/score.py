"""Original score + sound design for D11 Brand Reveal V2, built from <o>/cues.json (written by build.py from TIMING).

    py score.py 16x9|9x16     -> <o>/assets/audio/score.wav

120 bpm, A minor (Am - F - C - G). Synthesised here: no samples, no third-party music.
Section levels: 0 = drone/pads only, 1 = + pulse, 2 = + kick and plucks, 3 = full (kick, bass, 16th hats).
Loudness is mastered after render (-14 LUFS, -1 dBTP).
"""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "tools"))
import audio as A  # noqa: E402
from audio import SR, kt, bp, Track  # noqa: E402

PROG = ["Am", "F", "C", "G"]


def env(points, n):
    t = np.arange(n) / SR
    xs, ys = zip(*points)
    return np.interp(t, xs, ys)


def kick(rng, hard=False):
    k = kt(0.55)
    body = np.sin(2 * np.pi * (44 * k + (120 if hard else 85) * 0.035 * (1 - np.exp(-k / 0.035)))) * np.exp(-k / (0.32 if hard else 0.24))
    return body + bp(rng.standard_normal(len(k)), 1500, 7000) * np.exp(-k / 0.003) * 0.25


def hat(rng, d=0.05):
    return bp(rng.standard_normal(int(d * SR)), 7000, 16000) * np.exp(-kt(d) / (d / 4))


def pluck(f, d=0.3):
    k = kt(d)
    s = np.sin(2 * np.pi * f * k) + 0.35 * np.sin(2 * np.pi * 2 * f * k) + 0.12 * np.sin(2 * np.pi * 3 * f * k)
    return s * np.exp(-k / 0.09) * np.clip(k / 0.002, 0, 1)


def pad(freqs, d, bright=0.5):
    k = kt(d)
    sig = np.zeros((len(k), 2))
    for f in freqs:
        for h in range(1, 7):
            g = (1 / h) * (bright if h > 2 else 1)
            sig[:, 0] += np.sin(2 * np.pi * f * h * k * 1.0035 + h) * g
            sig[:, 1] += np.sin(2 * np.pi * f * h * k * 0.9965 + 2 * h) * g
    return sig * (np.clip(k / 0.5, 0, 1) * np.clip((d - k) / 0.9, 0, 1))[:, None] / len(freqs)


def ui_tick(rng, f=2600):
    a, b = A.sfx_tick(rng, f) * 0.9, A.sfx_pop(rng) * 0.25
    out = np.zeros(max(len(a), len(b)))
    out[: len(a)] += a
    out[: len(b)] += b
    return out


def score(o):
    from build import TIMING
    T = TIMING[o]
    Q = json.load(open(os.path.join(HERE, o, "cues.json")))
    dur, beat = T["dur"], 60.0 / T["bpm"]
    bar = beat * 4
    rng = np.random.default_rng(31)
    mus, sfx = Track(dur + 3), Track(dur + 3)
    n = mus.n
    t = np.arange(n) / SR

    def level(tt):
        for a, b, lv in Q["sections"]:
            if a <= tt < b:
                return lv
        return 0

    # drone + air for the whole film, a little lift with the level
    lv_curve = np.array([level(x) for x in np.arange(0, dur + 3, 0.05)])
    lv_env = np.interp(t, np.arange(0, dur + 3, 0.05), lv_curve)
    dr = env([(0, 0), (0.3, .7), (dur - .6, .8), (dur + .5, 0), (dur + 3, 0)], n) * (0.75 + 0.08 * lv_env)
    for f, g in ((55, .2), (82.41, .07), (110, .06), (164.8, .025)):
        mus.buf[:, 0] += np.sin(2 * np.pi * f * t * 1.0012) * g * dr
        mus.buf[:, 1] += np.sin(2 * np.pi * f * t * 0.9988) * g * dr
    air = bp(rng.standard_normal(n), 300, 5000) * 0.016 * dr
    mus.buf += np.stack([air, np.roll(air, 900)], 1)

    # pads, one chord per bar, brighter with the level
    pad_bus = Track(dur + 3)
    i = 0
    while i * bar < dur + 1:
        ch = A.chord_freqs(PROG[i % 4], octave=3)
        pad_bus.add(i * bar, pad([f * 2 for f in ch] + [ch[0]], bar + 1.0, bright=.4 + .1 * level(i * bar)), .055)
        i += 1
    mus.buf += pad_bus.buf * (0.7 + 0.15 * lv_env)[:, None]

    # rhythm per section level
    kk, kh, hh = kick(rng), kick(rng, True), hat(rng)
    for j in range(int(dur / beat) + 1):
        tb = j * beat
        lv = level(tb)
        ch = A.chord_freqs(PROG[int(tb / bar) % 4], octave=2)
        if lv >= 1:
            mus.add(tb + beat / 2, hh, .03 + .006 * lv, .3)
        if lv >= 2:
            mus.add(tb, kh if lv == 3 else kk, .44 if lv == 3 else .34)
            for s in range(4 if lv == 3 else 2):
                f = A.chord_freqs(PROG[int(tb / bar) % 4], octave=4)[(j * 4 + s) % 3]
                mus.add(tb + s * beat / (4 if lv == 3 else 2), pluck(f, .2), .034, .45 if s % 2 else -.45)
        if lv == 3:
            for s in (1, 3):
                mus.add(tb + s * beat / 4, hh, .035, -.3)
            for e8 in (0, beat / 2):
                k = kt(beat * .42)
                r = ch[0]
                b = sum(np.sin(2 * np.pi * r * h * k) / h ** 1.7 for h in range(1, 8)) * np.clip(k / .004, 0, 1) * np.exp(-k / .14)
                mus.add(tb + e8, b, .15)
    mus.buf = A.reverb(mus.buf, 2.2, .3)

    # sound design from cues
    for at, d, g in Q.get("risers", []):
        if d > 0.15:
            sfx.add(at - d, A.sfx_riser(rng, d), g)
    for at, g, heavy in Q.get("hits", []):
        sfx.add(at, A.sfx_impact(rng, heavy=bool(heavy)), g)
    for at in Q.get("subs", []):
        sfx.add(at, A.sfx_subdrop(rng, 1.3), .45)
    for at, d, g in Q.get("whoosh", []):
        sfx.add(at - d * .45, A.sfx_whoosh(rng, d), g)
    for at, f, g in Q.get("ticks", []):
        sfx.add(at, ui_tick(rng, f), g)
    for at in Q.get("glints", []):
        sfx.add(at, A.sfx_glint(rng), .2)
    if Q.get("suck"):
        at, d, g = Q["suck"]
        sfx.add(at, np.flip(A.sfx_whoosh(rng, d), 0), g)
    if Q.get("shimmer"):
        a, b = Q["shimmer"]
        k = kt(b - a + .25)
        q = k / k[-1]
        tone = np.sin(2 * np.pi * (900 * k + 900 * k * q / 2)) * np.sin(np.pi * q) * .12
        sfx.add(a, np.stack([tone, np.roll(tone, 240)], 1), .5)
    if Q.get("braam"):
        sfx.add(Q["braam"], A.sfx_braam(rng, root=55.0), .7)
    sfx.buf = A.reverb(sfx.buf, 1.5, .2, seed=9)

    mix = mus.buf + sfx.buf
    mix *= env([(0, 1), (T["fadeOut"], 1), (dur, 0), (dur + 3, 0)], n)[:, None]
    mix = mix[: int(dur * SR)]
    mix *= .89 / max(1e-6, np.abs(mix).max())
    out = os.path.join(HERE, o, "assets", "audio", "score.wav")
    A.write_wav(out, mix)
    print("score:", out, f"{dur:.1f}s")


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    score(sys.argv[1] if len(sys.argv) > 1 else "16x9")
