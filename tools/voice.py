"""Voiceover. Local first.

  python tools/voice.py "<text>" --out media/vo/line.wav [--brand d11|godzilla] [--engine kokoro|edge] [--voice ID] [--speed 1.0]
  python tools/voice.py --script vo.txt --out media/vo/full.wav ...     (one paragraph per line; 0.35 s gaps)

Engines
  kokoro  Kokoro-82M on this PC through `hyperframes tts` (Apache-2.0 model, offline after the first download). English only
          (+ es, fr, it, pt, ja, zh, hi). Default for D11.
  edge    Microsoft Edge read-aloud voices via the edge-tts package (free, no key, but an online service whose terms
          are not a commercial licence: fine for drafts/social, ask before using in paid ads). Needed for Bosnian/Serbian/
          Croatian, so the default for Godzilla (sr-RS-NicholasNeural).
Paid voice APIs (ElevenLabs, HeyGen) are never called without explicit approval and a cost estimate.
After generating, run subtitles.py on the file to get word timings for animation sync.
"""
import argparse, asyncio, json, os, subprocess, sys, tempfile

STUDIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(STUDIO, "tools"))


def kokoro(text, out, voice, speed):
    from studio import hf
    tmp = tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8"); tmp.write(text); tmp.close()
    hf(["tts", "--text-file", tmp.name, "-o", out, "-v", voice, "-s", str(speed)], STUDIO)
    os.unlink(tmp.name)


def edge(text, out, voice, rate, pitch):
    import edge_tts
    mp3 = out + ".mp3"
    asyncio.run(edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(mp3))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-ar", "48000", "-ac", "1", out], check=True)
    os.remove(mp3)


def polish(path):
    """Light voice chain: rumble cut, presence, gentle compression, -18 LUFS (mix.py/qc master to -14 later)."""
    tmp = path + ".tmp.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-af",
                    "highpass=f=75,equalizer=f=200:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=3,loudnorm=I=-18:TP=-2",
                    "-ar", "48000", tmp], check=True)
    os.replace(tmp, path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("text", nargs="?"); ap.add_argument("--script"); ap.add_argument("--out", required=True)
    ap.add_argument("--brand", default="d11"); ap.add_argument("--engine"); ap.add_argument("--voice"); ap.add_argument("--speed", type=float, default=1.0)
    a = ap.parse_args()
    b = json.load(open(os.path.join(STUDIO, "brands", a.brand, "brand.json"), encoding="utf-8"))["voice"]
    engine = a.engine or ("kokoro" if b["language"] == "en" else "edge")
    out = a.out if os.path.isabs(a.out) else os.path.join(STUDIO, a.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    paras = [l.strip() for l in open(a.script, encoding="utf-8")] if a.script else [a.text]
    paras = [p for p in paras if p]
    parts = []
    for i, p in enumerate(paras):
        part = out if len(paras) == 1 else f"{out}.{i:02d}.wav"
        if engine == "kokoro":
            kokoro(p, part, a.voice or b["tts_kokoro"], a.speed)
        else:
            edge(p, part, a.voice or b["tts_edge"], b.get("tts_edge_rate", "+0%"), b.get("tts_edge_pitch", "+0Hz"))
        parts.append(part)
    if len(parts) > 1:
        lst = out + ".txt"
        sil = out + ".gap.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", "0.35", sil], check=True)
        with open(lst, "w", encoding="utf-8") as f:
            for p in parts:
                f.write(f"file '{p}'\nfile '{sil}'\n")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-ar", "48000", "-ac", "1", out], check=True)
        for p in parts + [lst, sil]:
            os.remove(p)
    polish(out)
    print(f"voice ({engine}): {out}")


if __name__ == "__main__":
    main()
