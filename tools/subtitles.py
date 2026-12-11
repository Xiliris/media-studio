"""Automatic subtitles: local faster-whisper (GPU when available) -> words.json, .srt, brand-styled .ass, optional burn-in.

  python tools/subtitles.py <media> [--lang en|bs|auto] [--brand d11|godzilla] [--model large-v3|medium|small]
                            [--burn out.mp4] [--words-per-line 4] [--style pop|clean]

Outputs next to the media: <name>.words.json, <name>.srt, <name>.ass
- Vertical video: lines sit at y ~1180 of 1920 (inside the TikTok/Shorts/Reels safe box), 2-4 words per line.
- Landscape: lower third, up to 7 words per line.
- style "pop": the word being spoken is highlighted in the brand accent (karaoke), "clean": plain lines.
Model files download once from Hugging Face (free) into the user cache.
"""
import argparse, json, os, subprocess, sys

STUDIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def cuda_dlls():
    """cuBLAS / cuDNN come as pip wheels (nvidia-cublas-cu12, nvidia-cudnn-cu12) in the studio venv."""
    import glob
    for d in glob.glob(os.path.join(sys.prefix, "Lib", "site-packages", "nvidia", "*", "bin")):
        os.add_dll_directory(d)
        os.environ["PATH"] = d + os.pathsep + os.environ.get("PATH", "")


def transcribe(path, lang, model_name):
    cuda_dlls()
    from faster_whisper import WhisperModel
    try:
        model = WhisperModel(model_name, device="cuda", compute_type="float16")
        device = "cuda"
        segs, info = model.transcribe(path, language=None if lang == "auto" else lang, word_timestamps=True, vad_filter=True)
        segs = list(segs)
    except Exception as e:  # missing cuBLAS/cuDNN or other CUDA trouble -> CPU
        print("  GPU whisper unavailable (" + str(e).splitlines()[0][:120] + "), using CPU int8")
        model = WhisperModel(model_name if model_name != "large-v3" else "medium", device="cpu", compute_type="int8")
        device = "cpu"
        segs, info = model.transcribe(path, language=None if lang == "auto" else lang, word_timestamps=True, vad_filter=True)
        segs = list(segs)
    words = [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3), "p": round(w.probability, 3)} for sg in segs for w in (sg.words or []) if w.word.strip()]
    print(f"  whisper {model_name} on {device}: {len(words)} words, language {info.language}")
    return words, info.language


def lines_from_words(words, n):
    lines, cur = [], []
    for w in words:
        cur.append(w)
        end_sentence = w["w"][-1:] in ".!?,"
        if len(cur) >= n or end_sentence or (len(cur) > 1 and w["s"] - cur[-2]["e"] > 0.6):
            lines.append(cur); cur = []
    if cur:
        lines.append(cur)
    return lines


def ts_srt(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", ",")


def ts_ass(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def ass_color(hexc, alpha=0):
    h = hexc.lstrip("#")
    return f"&H{alpha:02X}{h[4:6]}{h[2:4]}{h[0:2]}".upper()


def probe_wh(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", path], capture_output=True, text=True)
    try:
        w, h = r.stdout.strip().split(",")[:2]; return int(w), int(h)
    except ValueError:
        return 1920, 1080


def write_ass(lines, path, brand, W, H, style):
    b = json.load(open(os.path.join(STUDIO, "brands", brand, "brand.json"), encoding="utf-8"))
    c = b["colors"]
    font = "Oswald" if brand == "godzilla" else "Sora"
    vertical = H > W
    size = int((76 if vertical else 58) * (W if vertical else H) / (1080))
    margin_v = int(H - 1180 * H / 1920) if vertical else int(H * 0.08)
    upper = brand == "godzilla"
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,{font},{size},{ass_color(c['text'])},{ass_color(c['accent'])},{ass_color('#000000', 0x20)},{ass_color('#000000', 0x80)},-1,0,0,0,100,100,{1 if upper else 0},0,1,{max(3, size // 14)},{max(2, size // 22)},2,{int(W * 0.12)},{int(W * 0.18) if vertical else int(W * 0.12)},{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    hi = ass_color(c["accent2"] if brand == "d11" else c["accent"])
    for ln in lines:
        s, e = ln[0]["s"], max(ln[-1]["e"], ln[0]["s"] + 0.5)
        txt = lambda w: (w["w"].upper() if upper else w["w"]).replace("{", "(").replace("}", ")")
        if style == "pop":
            for i, w in enumerate(ln):
                ws, we = w["s"], (ln[i + 1]["s"] if i + 1 < len(ln) else e)
                parts = [("{\\c" + hi + "&\\fscx108\\fscy108}" + txt(x) + "{\\r}") if j == i else txt(x) for j, x in enumerate(ln)]
                ev.append(f"Dialogue: 0,{ts_ass(ws if i else s)},{ts_ass(we)},Main,,0,0,0,,{' '.join(parts)}")
        else:
            ev.append(f"Dialogue: 0,{ts_ass(s)},{ts_ass(e)},Main,,0,0,0,,{{\\fad(80,80)}}{' '.join(txt(w) for w in ln)}")
    open(path, "w", encoding="utf-8").write(head + "\n".join(ev) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("media"); ap.add_argument("--lang", default="auto"); ap.add_argument("--brand", default="d11")
    ap.add_argument("--model", default="large-v3"); ap.add_argument("--burn"); ap.add_argument("--words-per-line", type=int)
    ap.add_argument("--style", default="pop", choices=["pop", "clean"])
    a = ap.parse_args()
    base = os.path.splitext(a.media)[0]
    wj = base + ".words.json"
    if os.path.exists(wj):
        words = json.load(open(wj, encoding="utf-8"))["words"]
    else:
        words, lang = transcribe(a.media, a.lang, a.model)
        json.dump({"language": lang, "words": words}, open(wj, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    W, H = probe_wh(a.media)
    n = a.words_per_line or (4 if H > W else 7)
    lines = lines_from_words(words, n)
    with open(base + ".srt", "w", encoding="utf-8") as f:
        for i, ln in enumerate(lines, 1):
            f.write(f"{i}\n{ts_srt(ln[0]['s'])} --> {ts_srt(max(ln[-1]['e'], ln[0]['s'] + 0.5))}\n{' '.join(w['w'] for w in ln)}\n\n")
    write_ass(lines, base + ".ass", a.brand, W, H, a.style)
    low = [w for w in words if w["p"] < 0.5]
    print(f"  {len(lines)} lines -> {base}.srt / .ass" + (f"; {len(low)} low-confidence words, check: " + ", ".join(w['w'] for w in low[:12]) if low else ""))
    if a.burn:
        fonts = os.path.join(STUDIO, "brands", a.brand, "fonts", "ttf").replace("\\", "/").replace(":", "\\:")
        ass = (base + ".ass").replace("\\", "/").replace(":", "\\:")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.media, "-vf", f"ass='{ass}':fontsdir='{fonts}'", "-c:v", "h264_nvenc", "-preset", "p6", "-cq", "18",
                        "-c:a", "copy", "-movflags", "+faststart", a.burn], check=True)
        print("  burned:", a.burn)


if __name__ == "__main__":
    main()
