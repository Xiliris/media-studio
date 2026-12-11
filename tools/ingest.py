"""Import real gameplay recordings and screenshots (FiveM: OBS, NVIDIA ShadowPlay/App, Medal, Rockstar Editor exports).

  python tools/ingest.py <file|folder> ... --brand godzilla --name winter_update [--fps 60] [--clip 4.0] [--top 8] [--keep-audio]

What it does (originals are never modified):
  1. probe every file; videos are converted to edit-friendly CFR H.264 (NVENC) in media/<brand>/<name>/
     (variable frame rate from game capture breaks sync, so this step is not optional)
  2. scene cuts + a contact sheet per clip (qc-style PNG you can look at)
  3. highlight candidates: windows of --clip seconds ranked by motion and loudness peaks
  4. screenshots: copied as PNG (sRGB, max 3840 px) + one contact sheet
  5. index.json: every clip with duration, cuts and ranked highlights, ready to drop into a template:
       studio.py new godzilla-trailer --media clip1=<path> ... and spec "media_start": <highlight start>
Checks to do by eye on the sheets: player names / IDs / IPs / staff UI visible, other people's faces, copyrighted
music playing in game (radio), HUD clutter. Mute or blur before publishing (ffmpeg-skill redact.py / crop).
"""
import argparse, glob, json, os, re, subprocess, sys
import numpy as np

STUDIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(STUDIO, "tools"))
VID = (".mp4", ".mkv", ".mov", ".webm", ".avi")
IMG = (".png", ".jpg", ".jpeg", ".webp", ".bmp")


def nvenc():
    r = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True)
    return ["-c:v", "h264_nvenc", "-preset", "p5", "-cq", "17", "-b:v", "0"] if "h264_nvenc" in r.stdout else ["-c:v", "libx264", "-crf", "17", "-preset", "fast"]


def analyse(path, fps=5):
    """Motion per sample (mean abs frame diff at 160x90) and loudness per sample."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={fps},scale=160:90", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8)
    n = len(fr) // (160 * 90)
    fr = fr[: n * 160 * 90].reshape(n, 90, 160).astype(np.float32)
    motion = np.r_[0, np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))] if n > 1 else np.zeros(n)
    bright = fr.mean(axis=(1, 2)) / 255.0 if n else np.zeros(0)
    a = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(a, np.int16).astype(np.float32) / 32768
    hop = 8000 // fps
    loud = np.array([np.sqrt((x[i * hop:(i + 1) * hop] ** 2).mean() + 1e-12) for i in range(n)]) if len(x) else np.zeros(n)
    return motion, loud, bright


def highlights(motion, loud, bright, fps, clip, top):
    """Best windows by motion + loudness. Windows holding black/fade frames or hard cuts are rejected:
    a fade to black is huge 'motion' but useless footage."""
    if len(motion) == 0:
        return []
    z = lambda v: (v - v.mean()) / (v.std() + 1e-6)
    dark = bright < 0.06
    jump = motion > (np.median(motion) * 6 + 8)          # hard cut inside the window
    m = np.where(dark | jump, np.median(motion), motion)  # don't reward cuts/fades
    score = z(m) * 0.6 + z(loud) * 0.4
    w = max(1, int(clip * fps))
    win = np.convolve(score, np.ones(w) / w, mode="valid")
    bad = np.convolve(dark.astype(float), np.ones(w), mode="valid") > 0
    win = np.where(bad, -1e9, win)
    out, used = [], np.zeros(len(win), bool)
    for i in np.argsort(win)[::-1]:
        if used[max(0, i - w): i + w].any():
            continue
        used[i] = True
        if win[i] < -1e8:
            break
        out.append({"start": round(i / fps, 2), "end": round(i / fps + clip, 2), "score": round(float(win[i]), 2)})
        if len(out) >= top:
            break
    return out


def scene_cuts(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vf", "scale=320:-2,select='gt(scene,0.35)',showinfo", "-an", "-f", "null", "-"], capture_output=True, text=True, errors="replace")
    return [round(float(t), 2) for t in re.findall(r"pts_time:([\d.]+)", r.stderr)]


def sheet(path, out, n=12):
    from PIL import Image, ImageDraw
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True).stdout or 0)
    tiles = []
    for k in range(n):
        t = d * (k + 0.5) / n
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1", "-vf", "scale=400:-2", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
        if r.stdout:
            import io
            tiles.append((t, Image.open(io.BytesIO(r.stdout)).convert("RGB")))
    if not tiles:
        return
    tw, th = tiles[0][1].size
    S = Image.new("RGB", (4 * (tw + 6) + 6, ((len(tiles) + 3) // 4) * (th + 26) + 6), (20, 20, 24))
    dr = ImageDraw.Draw(S)
    for i, (t, im) in enumerate(tiles):
        x, y = 6 + (i % 4) * (tw + 6), 6 + (i // 4) * (th + 26)
        S.paste(im, (x, y + 20)); dr.text((x + 3, y + 4), f"{t:7.2f}s", fill=(230, 230, 230))
    S.save(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", nargs="+"); ap.add_argument("--brand", required=True); ap.add_argument("--name", required=True)
    ap.add_argument("--fps", type=int, default=60); ap.add_argument("--clip", type=float, default=4.0); ap.add_argument("--top", type=int, default=8)
    ap.add_argument("--keep-audio", action="store_true", help="keep game audio (check for in-game radio music first)")
    a = ap.parse_args()
    files = []
    for i in a.inputs:
        files += sorted(glob.glob(os.path.join(i, "*"))) if os.path.isdir(i) else [i]
    dst = os.path.join(STUDIO, "media", a.brand, a.name)
    os.makedirs(os.path.join(dst, "sheets"), exist_ok=True)
    index = {"brand": a.brand, "name": a.name, "clips": [], "screenshots": []}
    shots = []
    for f in files:
        ext = os.path.splitext(f)[1].lower()
        base = re.sub(r"[^A-Za-z0-9_-]", "_", os.path.splitext(os.path.basename(f))[0])
        if ext in VID:
            out = os.path.join(dst, base + ".mp4")
            if not os.path.exists(out):
                print("  converting", f)
                audio = ["-c:a", "aac", "-b:a", "192k", "-ar", "48000"] if a.keep_audio else ["-an"]
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-vf", f"fps={a.fps},format=yuv420p", "-fps_mode", "cfr"] + nvenc() + audio + ["-movflags", "+faststart", out], check=True)
            m, l, br = analyse(f if not a.keep_audio else out)
            hl = highlights(m, l, br, 5, a.clip, a.top)
            cuts = scene_cuts(out)
            sp = os.path.join(dst, "sheets", base + ".png"); sheet(out, sp)
            dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out], capture_output=True, text=True).stdout)
            index["clips"].append({"file": os.path.relpath(out, STUDIO).replace("\\", "/"), "source": f, "duration": round(dur, 2), "cuts": cuts, "highlights": hl, "sheet": sp})
            print(f"  {base}: {dur:.1f}s, {len(cuts)} cuts, best window {hl[0]['start'] if hl else '-'}s")
        elif ext in IMG:
            from PIL import Image
            im = Image.open(f).convert("RGB")
            if max(im.size) > 3840:
                im.thumbnail((3840, 3840))
            out = os.path.join(dst, base + ".png"); im.save(out)
            shots.append(out)
            index["screenshots"].append(os.path.relpath(out, STUDIO).replace("\\", "/"))
    if shots:
        from PIL import Image
        ims = [Image.open(s).convert("RGB") for s in shots[:24]]
        for im in ims:
            im.thumbnail((400, 400))
        S = Image.new("RGB", (4 * 406 + 6, ((len(ims) + 3) // 4) * 236 + 6), (20, 20, 24))
        for i, im in enumerate(ims):
            S.paste(im, (6 + (i % 4) * 406, 6 + (i // 4) * 236))
        S.save(os.path.join(dst, "sheets", "_screenshots.png"))
    json.dump(index, open(os.path.join(dst, "index.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print("index:", os.path.join(dst, "index.json"))


if __name__ == "__main__":
    main()
