"""Original, deterministic music beds, SFX and mixing for Media Studio.

Everything here is synthesised from sine waves and filtered noise, so every sound is our own
(no samples, no licensing). Derived from the D11 intro/promo generators of 11.12.2026.

  python audio.py kit <d11|godzilla>                 write the brand sound kit to brands/<b>/sound/
  python audio.py mix <project_dir>                  build assets/audio/mix.wav from audio_cues.json
"""
import json, math, os, subprocess, sys, wave
import numpy as np

SR = 48000
STUDIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOTE = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}


def chord_freqs(name, octave=3):
    """'Am' -> root, third, fifth in Hz around octave 3."""
    minor = name.endswith("m")
    root = name[:-1] if minor else name
    midi = 12 * (octave + 1) + NOTE[root]
    ivs = (0, 3, 7) if minor else (0, 4, 7)
    return tuple(440.0 * 2 ** ((midi + i - 69) / 12) for i in ivs)


def kt(d):
    return np.arange(int(d * SR)) / SR


def bp(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))


class Track:
    def __init__(self, dur):
        self.n = int(SR * dur)
        self.buf = np.zeros((self.n, 2))

    def add(self, t0, sig, g=1.0, pan=0.0):
        i = int(round(t0 * SR))
        if i >= self.n:
            return
        if i < 0:
            sig = sig[-i:]
            i = 0
        sig = sig[: self.n - i]
        if len(sig) == 0:
            return
        if sig.ndim == 1:
            sig = np.stack([sig * (1 - max(0, pan)), sig * (1 + min(0, pan))], 1)
        self.buf[i : i + len(sig)] += sig * g


# ---------------------------------------------------------------- SFX vocabulary
def sfx_whoosh(rng, d=0.7):
    k = kt(d); q = k / d
    e = np.where(q < 0.45, (q / 0.45) ** 2, ((1 - q) / 0.55) ** 1.5)
    nz = bp(rng.standard_normal(len(k)), 250, 3500) * e * 0.45
    return np.stack([nz * (1 - q * 0.6), nz * (0.4 + q * 0.6)], 1)


def sfx_impact(rng, heavy=False):
    k = kt(2.5)
    f0 = 32 if heavy else 38
    boom = np.sin(2 * np.pi * (f0 * k + 90 * 0.08 * (1 - np.exp(-k / 0.08)))) * np.exp(-k / (0.8 if heavy else 0.6))
    crack = bp(rng.standard_normal(len(k)), 80, 4000) * np.exp(-k / 0.06) * 0.9
    ring = sum(np.sin(2 * np.pi * f * k) * g for f, g in ((1760, 0.05), (2637, 0.04), (3520, 0.03))) * np.exp(-k / 0.7)
    return boom + crack + (0 if heavy else ring)


def sfx_riser(rng, d=1.6):
    k = kt(d); q = k / d
    nz = bp(rng.standard_normal(len(k)), 400, 9000) * q ** 2.5 * 0.5
    sw = np.sin(2 * np.pi * (150 * k + 900 * d * q ** 3 / 3)) * q ** 2 * 0.18
    return nz + sw


def sfx_tick(rng, f=2300):
    k = kt(0.05)
    return np.sin(2 * np.pi * f * k) * np.exp(-k / 0.008) + bp(rng.standard_normal(len(k)), 2000, 9000) * np.exp(-k / 0.004) * 0.3


def sfx_pop(rng):
    k = kt(0.12)
    return np.sin(2 * np.pi * (700 * k + 2600 * k ** 2)) * np.exp(-k / 0.03)


def sfx_glint(rng):
    k = kt(0.9)
    return sum(np.sin(2 * np.pi * f * k) * g for f, g in ((2093, 0.2), (3136, 0.14), (4186, 0.1))) * np.exp(-k / 0.35) * np.clip(k / 0.01, 0, 1)


def sfx_braam(rng, root=73.42):
    """Detuned low brass-like hit (Godzilla)."""
    k = kt(3.0)
    e = np.clip(k / 0.04, 0, 1) * np.exp(-k / 1.4)
    s = np.zeros_like(k)
    for det in (0.994, 1.0, 1.006):
        for h in range(1, 14):
            s += np.sin(2 * np.pi * root * det * h * k) / h ** 1.15
    s = bp(s, 30, 2200) * e * 0.35
    return s + np.sin(2 * np.pi * root / 2 * k) * e * 0.4


def sfx_subdrop(rng, d=1.2):
    k = kt(d)
    return np.sin(2 * np.pi * (90 * k - 30 * k ** 2 / d)) * np.exp(-k / 0.5) * 0.9


def sfx_taiko(rng):
    k = kt(1.0)
    body = np.sin(2 * np.pi * (60 * k + 60 * 0.03 * (1 - np.exp(-k / 0.03)))) * np.exp(-k / 0.25)
    skin = bp(rng.standard_normal(len(k)), 100, 1500) * np.exp(-k / 0.03) * 0.5
    return body + skin


SFX = {
    "whoosh": lambda r: sfx_whoosh(r), "impact": lambda r: sfx_impact(r), "impact_heavy": lambda r: sfx_impact(r, True),
    "riser": lambda r: sfx_riser(r), "tick": lambda r: sfx_tick(r), "pop": lambda r: sfx_pop(r), "glint": lambda r: sfx_glint(r),
    "braam": lambda r: sfx_braam(r), "subdrop": lambda r: sfx_subdrop(r), "taiko": lambda r: sfx_taiko(r),
}
SFX_GAIN = {"whoosh": 0.9, "impact": 1.0, "impact_heavy": 1.0, "riser": 0.9, "tick": 0.15, "pop": 0.14, "glint": 0.5, "braam": 0.9, "subdrop": 0.8, "taiko": 0.7}
SFX_LEAD = {"whoosh": 0.3, "riser": None}  # seconds before the cue; riser ends on the cue


# ---------------------------------------------------------------- music bed
def music(brand, dur, bpm, hits=(), quiet=()):
    """Chord pad + drone + pulse. Energy steps up at the first hit; silent gaps in `quiet` ranges."""
    b = load_brand(brand)
    prog = [chord_freqs(c) for c in b["sound"]["progression"]]
    rng = np.random.default_rng(7)
    beat = 60.0 / bpm
    bar = beat * 4
    tr = Track(dur)
    T = np.arange(tr.n) / SR
    first = hits[0] if hits else 0.0
    dark = brand == "godzilla"

    # drone
    env = np.clip(T / 2.5, 0, 1)
    root = prog[0][0] / 2
    for f, g in ((root, 0.18), (root * 1.5, 0.06), (root * 2, 0.05)):
        tr.buf[:, 0] += np.sin(2 * np.pi * f * T * 1.001) * g * env
        tr.buf[:, 1] += np.sin(2 * np.pi * f * T * 0.999) * g * env

    # pads, one chord per bar
    i = 0
    while i * bar < dur:
        t0 = i * bar
        ch = prog[i % len(prog)]
        d = bar + 0.8
        k = kt(d)
        e = np.clip(k / 0.5, 0, 1) * np.clip((d - k) / 0.8, 0, 1)
        sig = np.zeros((len(k), 2))
        for f in ch:
            harm = ((1, 1), (2, 0.3), (3, 0.12)) if not dark else ((1, 1), (2, 0.5), (3, 0.3), (5, 0.12))
            for h, gh in harm:
                sig[:, 0] += np.sin(2 * np.pi * f * 2 * h * k * 1.003) * gh
                sig[:, 1] += np.sin(2 * np.pi * f * 2 * h * k * 0.997) * gh
        g = 0.035 if t0 < first else 0.05
        tr.add(t0, sig * e[:, None], g)
        i += 1

    # rhythm after the first hit
    kick_k = kt(0.5)
    kick = np.sin(2 * np.pi * (45 * kick_k + 80 * 0.04 * (1 - np.exp(-kick_k / 0.04)))) * np.exp(-kick_k / 0.28) + rng.standard_normal(len(kick_k)) * np.exp(-kick_k / 0.004) * 0.25
    hat = bp(rng.standard_normal(int(0.06 * SR)), 6000, 16000) * np.exp(-kt(0.06) / 0.012)
    taiko = sfx_taiko(rng)
    n_beats = int((dur - first) / beat)
    for j in range(n_beats):
        tb = first + j * beat
        ch = prog[int(tb / bar) % len(prog)]
        if dark:
            if j % 2 == 0: tr.add(tb, taiko, 0.5)
            if j % 4 == 3: tr.add(tb + beat / 2, taiko, 0.25, 0.3)
            for s in range(4):
                if j > 8 and (j * 4 + s) % 3 == 0: tr.add(tb + s * beat / 4, hat, 0.05, 0.3 if s % 2 else -0.3)
        else:
            if j > 0: tr.add(tb, kick, 0.5)
            tr.add(tb + beat / 2, hat, 0.06, 0.25)
            if j >= 8:
                for s in range(4):
                    f = ch[(j * 4 + s) % 3] * 4
                    k = kt(0.25)
                    s_ = (np.sin(2 * np.pi * f * k) + 0.3 * np.sin(2 * np.pi * f * 2 * k)) * np.exp(-k / 0.09) * np.clip(k / 0.002, 0, 1)
                    tr.add(tb + s * beat / 4, s_, 0.04, 0.45 if s % 2 else -0.45)
        # bass on eighths
        for e8 in (0, beat / 2):
            r = ch[0] / 2
            k = kt(beat * 0.45)
            s_ = sum(np.sin(2 * np.pi * r * h * k) / h ** 1.6 for h in range(1, 9))
            tr.add(tb + e8, s_ * np.clip(k / 0.005, 0, 1) * np.exp(-k / 0.16), 0.15)

    gate = np.ones(tr.n)
    for a, z in quiet:
        gate[int(a * SR) : int(z * SR)] = 0.0
    gate = np.convolve(gate, np.ones(int(0.05 * SR)) / int(0.05 * SR), mode="same")
    tr.buf *= gate[:, None]
    return tr.buf


def reverb(x, sec, mix, seed=3):
    rng = np.random.default_rng(seed)
    n = int(sec * SR)
    ir = rng.standard_normal((n, 2)) * np.exp(-np.arange(n) / (SR * sec / 3.5))[:, None]
    ir /= np.abs(ir).sum(0) ** 0.5 * 6
    L = len(x) + n
    y = x.copy()
    for c in (0, 1):
        y[:, c] += np.fft.irfft(np.fft.rfft(x[:, c], L) * np.fft.rfft(ir[:, c], L), L)[: len(x)] * mix
    return y


def write_wav(path, x):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    x = np.clip(x, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def load_brand(brand):
    with open(os.path.join(STUDIO, "brands", brand, "brand.json"), encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------- project mix
def build_mix(project):
    with open(os.path.join(project, "audio_cues.json"), encoding="utf-8") as f:
        c = json.load(f)
    dur, brand = c["duration"], c["brand"]
    rng = np.random.default_rng(11)
    mus = music(brand, dur, c["bpm"], c.get("hits", []), c.get("quiet", [])) * c.get("music_gain", 1.0)
    fx = Track(dur)
    for cue in c.get("sfx", []):
        kind, t = cue["kind"], cue["t"]
        sig = SFX[kind](rng)
        lead = SFX_LEAD.get(kind, 0.0)
        if lead is None:
            lead = len(sig) / SR
        fx.add(t - lead, sig, SFX_GAIN[kind] * cue.get("gain", 1.0), cue.get("pan", 0.0))
    mix = reverb(mus, 1.6, 0.35) + reverb(fx.buf, 1.2, 0.4)
    T = np.arange(len(mix)) / SR
    mix *= np.clip((dur - T) / c.get("fade_out", 1.5), 0, 1)[:, None]
    mix = np.tanh(mix * 1.3) / np.tanh(1.3)
    mix *= 0.89 / max(np.abs(mix).max(), 1e-9)
    bed = os.path.join(project, "assets", "audio", "bed.wav")
    write_wav(bed, mix)
    out = os.path.join(project, "assets", "audio", "mix.wav")
    voice = c.get("voice")
    if voice and os.path.exists(os.path.join(project, voice)):
        vo = os.path.join(project, voice)
        delay = int(c.get("voice_start", 0) * 1000)
        fl = (f"[1:a]aresample=48000,aformat=channel_layouts=stereo,adelay={delay}|{delay},"
              "highpass=f=75,equalizer=f=180:t=q:w=1:g=2,equalizer=f=3200:t=q:w=1.2:g=2,"
              f"acompressor=threshold=-22dB:ratio=3.5:attack=4:release=90:makeup=4,apad=whole_dur={dur},asplit=2[vo][sc];"
              "[0:a]volume=0.55[m];[m][sc]sidechaincompress=threshold=0.02:ratio=5:attack=25:release=350[md];"
              f"[vo][md]amix=inputs=2:normalize=0:duration=first,atrim=0:{dur}[o]")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", bed, "-i", vo, "-filter_complex", fl, "-map", "[o]", "-c:a", "pcm_s16le", out], check=True)
    else:
        os.replace(bed, out)
    print("mix ok:", out)
    return out


def write_kit(brand):
    rng = np.random.default_rng(5)
    out = os.path.join(STUDIO, "brands", brand, "sound")
    names = ["whoosh", "impact", "riser", "tick", "pop", "glint"] + (["braam", "subdrop", "taiko", "impact_heavy"] if brand == "godzilla" else [])
    for n in names:
        s = SFX[n](rng)
        if s.ndim == 1:
            s = np.stack([s, s], 1)
        s = reverb(s, 1.0, 0.3)
        s *= 0.89 / max(np.abs(s).max(), 1e-9)
        write_wav(os.path.join(out, f"{brand}_{n}.wav"), s)
    b = load_brand(brand)
    loop = music(brand, 16 * 60 / b["sound"]["bpm"] * 4, b["sound"]["bpm"], hits=[0.0])
    loop = reverb(loop, 1.6, 0.35)
    loop *= 0.89 / max(np.abs(loop).max(), 1e-9)
    write_wav(os.path.join(out, f"{brand}_music_loop_{b['sound']['bpm']}bpm.wav"), loop)
    print("kit ok:", out, len(names) + 1, "files")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    if sys.argv[1] == "kit":
        write_kit(sys.argv[2])
    elif sys.argv[1] == "mix":
        build_mix(sys.argv[2])
    else:
        sys.exit(__doc__)
