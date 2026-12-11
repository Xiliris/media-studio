"""Automatic quality control for Media Studio renders.

  python tools/qc.py <video.mp4> [<hyperframes project dir>] [--stage name]

Writes <project>/qc/<stage>/ : report.json, report.md, frames/*.png, sheet.png (contact sheet to LOOK at).
Errors fail the stage; warnings are for a human (or Claude) to judge on the frames.

Checks
  spec      resolution, fps, duration vs studio.json, audio stream present
  black     unintended black frames (brand backgrounds are near-black, so "black" means no content at all)
  freeze    frozen picture > 2.5 s (warning: holds can be intentional)
  audio     integrated loudness, true peak, clipped samples, digital silence
  edges     bright content touching the frame edge (clipped text), vertical: content outside y 288-1248 / x 120-888
  palette   share of graphic pixels that sit on the brand palette (brand consistency)
  timing    detected cuts vs planned cuts
"""
import json, os, re, subprocess, sys
import numpy as np

STUDIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sh(args):
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")


def probe(path):
    r = sh(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels:format=duration", "-of", "json", path])
    js = json.loads(r.stdout)
    v = next((s for s in js["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in js["streams"] if s["codec_type"] == "audio"), None)
    num, den = (v["r_frame_rate"].split("/") + ["1"])[:2] if v else ("0", "1")
    return {"duration": float(js["format"]["duration"]), "w": v and v["width"], "h": v and v["height"], "fps": float(num) / float(den or 1),
            "vcodec": v and v["codec_name"], "acodec": a and a["codec_name"], "audio": a is not None}


def gray_frames(path, fps=10, w=160, h=90):
    """Small grayscale + colour samples for statistics."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={fps},scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    arr = np.frombuffer(r.stdout, np.uint8)
    n = len(arr) // (w * h * 3)
    return arr[: n * w * h * 3].reshape(n, h, w, 3).astype(np.float32) / 255.0


def segments(mask, fps, min_len):
    out, start = [], None
    for i, m in enumerate(list(mask) + [False]):
        if m and start is None:
            start = i
        if not m and start is not None:
            if (i - start) / fps >= min_len:
                out.append((round(start / fps, 2), round(i / fps, 2)))
            start = None
    return out


def near(t, points, tol):
    return any(abs(t - p) <= tol for p in points)


def check_black(rgb, fps, meta, dur):
    lum = rgb.mean(axis=3)
    mx = np.percentile(lum.reshape(len(lum), -1), 99.5, axis=1)
    std = lum.reshape(len(lum), -1).std(axis=1)
    black = (mx < 0.06) & (std < 0.012)
    segs = segments(black, fps, 0.1)
    allowed = [0.0, dur] + meta.get("cuts", [])
    bad = [s for s in segs if not (s[0] <= 0.35 or s[1] >= dur - 0.8 or near((s[0] + s[1]) / 2, meta.get("cuts", []), 0.25))]
    return segs, bad


def check_freeze(path):
    r = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vf", "freezedetect=n=0.002:d=2.5", "-an", "-f", "null", "-"])
    starts = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"freeze_end: ([\d.]+)", r.stderr)]
    return [(round(s, 2), round(e, 2)) for s, e in zip(starts, ends + [None] * (len(starts) - len(ends))) if e]


def check_audio(path):
    r = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "ebur128=peak=true,astats=metadata=0:measure_overall=Peak_level+Number_of_samples", "-f", "null", "-"])
    err = r.stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    tp = re.findall(r"Peak:\s+(-?[\d.inf]+) dBFS", err)
    peak = re.findall(r"Peak level dB:\s*(-?[\d.inf]+)", err)
    s = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "silencedetect=n=-60dB:d=1.5", "-f", "null", "-"]).stderr
    sil = list(zip([float(x) for x in re.findall(r"silence_start: ([\d.]+)", s)], [float(x) for x in re.findall(r"silence_end: ([\d.]+)", s)]))
    # sample-accurate clipping count
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-f", "s16le", "-ac", "2", "-ar", "48000", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16)
    clipped = int((np.abs(x.astype(np.int32)) >= 32760).sum())
    return {"lufs": float(I[-1]) if I else None, "true_peak": float(tp[-1]) if tp and tp[-1] != "-inf" else None,
            "sample_peak_db": float(peak[-1]) if peak and "inf" not in peak[-1] else None, "clipped_samples": clipped,
            "silences": [(round(a, 2), round(b, 2)) for a, b in sil]}


def scene_cuts(path):
    r = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vf", "scale=320:-2,select='gt(scene,0.28)',showinfo", "-an", "-f", "null", "-"])
    return [round(float(t), 2) for t in re.findall(r"pts_time:([\d.]+)", r.stderr)]


def hex2rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i : i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0


def palette_score(rgb_frames, palette):
    """Share of coloured pixels (saturation > 0.25) whose hue sits near a brand colour. Greys always pass."""
    pal = np.stack([hex2rgb(p) for p in palette])
    px = rgb_frames.reshape(-1, 3)
    mx, mn = px.max(1), px.min(1)
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    col = px[(sat > 0.25) & (mx > 0.15)]
    if len(col) == 0:
        return 1.0, 0
    cn = col / np.maximum(col.max(1, keepdims=True), 1e-6)
    pn = pal / np.maximum(pal.max(1, keepdims=True), 1e-6)
    d = np.sqrt(((cn[:, None, :] - pn[None, :, :]) ** 2).sum(2)).min(1)
    return float((d < 0.28).mean()), int(len(col))


def edge_report(frame_rgb, vertical, media_scene):
    """frame_rgb full-res HxWx3 float. Bright, low-saturation 'ink' near edges suggests clipped text."""
    H, W, _ = frame_rgb.shape
    lum = frame_rgb.mean(2)
    sat = frame_rgb.max(2) - frame_rgb.min(2)
    ink = (lum > 0.78) & (sat < 0.2)
    issues = []
    m = int(min(H, W) * 0.02)
    border = np.zeros_like(ink); border[:m] = border[-m:] = True; border[:, :m] = border[:, -m:] = True
    if not media_scene and (ink & border).sum() > 40:
        issues.append("bright text-like pixels touch the frame edge (possible clipping)")
    if vertical and not media_scene:
        # TikTok + Shorts + Reels clear area at 1080x1920: y 288-1248, x 120-888; below y 840 x < 780
        sy, sx = H / 1920, W / 1080
        if ink[int(1248 * sy) :, :].sum() > 400:
            issues.append("text-like pixels below y 1248 (TikTok/Shorts/Reels caption + button zone)")
        if ink[: int(288 * sy), :].sum() > 400:
            issues.append("text-like pixels above y 288 (platform top bar)")
        if ink[:, int(888 * sx) :].sum() > 300 or ink[int(840 * sy) :, int(780 * sx) :].sum() > 300:
            issues.append("text-like pixels in the right-side action rail")
    return issues


def extract(path, t, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", out], check=False)
    return os.path.exists(out)


def contact_sheet(frames, out, cols=4):
    from PIL import Image, ImageDraw
    ims = [(t, Image.open(p).convert("RGB")) for t, p, _ in frames]
    if not ims:
        return
    tw = 480
    th = int(tw * ims[0][1].height / ims[0][1].width)
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (tw + 8) + 8, rows * (th + 34) + 8), (24, 24, 28))
    d = ImageDraw.Draw(sheet)
    for i, (t, im) in enumerate(ims):
        x, y = 8 + (i % cols) * (tw + 8), 8 + (i // cols) * (th + 34)
        sheet.paste(im.resize((tw, th)), (x, y + 26))
        d.text((x + 4, y + 6), f"{t:6.2f}s  {frames[i][2]}", fill=(230, 230, 230))
    sheet.save(out)


def run(video, project=None, stage="manual"):
    project = project or os.path.dirname(os.path.abspath(video))
    out = os.path.join(project, "qc", stage)
    os.makedirs(os.path.join(out, "frames"), exist_ok=True)
    meta_p = os.path.join(project, "studio.json")
    meta = json.load(open(meta_p, encoding="utf-8")) if os.path.exists(meta_p) else {}
    brand = meta.get("brand")
    pal = json.load(open(os.path.join(STUDIO, "brands", brand, "brand.json"), encoding="utf-8"))["palette_for_qc"] if brand else None
    errors, warnings, info = [], [], {}

    p = probe(video)
    info["probe"] = p
    if meta:
        if abs(p["duration"] - meta["duration"]) > 0.15:
            errors.append(f"duration {p['duration']:.2f}s != planned {meta['duration']:.2f}s")
        exp_vertical = meta.get("orientation") == "9x16"
        if exp_vertical != (p["h"] > p["w"]):
            errors.append(f"orientation mismatch: {p['w']}x{p['h']}")
        m = re.search(r"final_(\w+)", stage)
        if m:
            want = {"1080p": (1920, 1080), "1440p": (2560, 1440), "4k": (3840, 2160), "vertical": (1080, 1920)}.get(m.group(1))
            if want and (p["w"], p["h"]) != want:
                errors.append(f"resolution {p['w']}x{p['h']} != {want[0]}x{want[1]}")
    if not p["audio"]:
        errors.append("no audio stream")

    fps = 10
    rgb = gray_frames(video, fps)
    segs, bad = check_black(rgb, fps, meta, p["duration"])
    info["black_segments"] = segs
    for s in bad:
        errors.append(f"unintended black frames {s[0]}-{s[1]} s")
    fr = check_freeze(video)
    info["freezes"] = fr
    for s in fr:
        warnings.append(f"picture frozen {s[0]}-{s[1]} s (fine if it is a deliberate hold)")

    if p["audio"]:
        a = check_audio(video)
        info["audio"] = a
        if a["clipped_samples"] > 0:
            errors.append(f"audio clipping: {a['clipped_samples']} clipped samples")
        if a["true_peak"] is not None and a["true_peak"] > -0.5:
            errors.append(f"true peak {a['true_peak']} dBTP > -0.5")
        if stage.startswith("final") and a["lufs"] is not None and abs(a["lufs"] + 14) > 1.0:
            errors.append(f"loudness {a['lufs']} LUFS, delivery target -14 +/-1")
        for s0, s1 in a["silences"]:
            if s0 > 0.5 and s1 < p["duration"] - 1.0:
                warnings.append(f"audio silent {s0}-{s1} s")

    # timing: the picture must actually change across every planned cut (0.6 s either side)
    cut_change = {}
    for c in meta.get("cuts", []):
        i0, i1 = int((c - 0.6) * fps), int((c + 0.6) * fps)
        if 0 <= i0 and i1 < len(rgb):
            d = float(np.abs(rgb[i1] - rgb[i0]).mean())
            cut_change[f"{c:.2f}"] = round(d, 4)
            if d < 0.012:
                warnings.append(f"cut at {c:.2f}s: picture barely changes across the cut (diff {d:.3f}) - scenes look alike or the cut is mistimed")
    info["cut_change"] = cut_change

    # representative frames: each scene start+0.35, middle, end-0.45; plus mid-transition
    samples, t, scenes = [], 0.0, meta.get("scenes", [])
    bounds = [0.0] + meta.get("cuts", []) + [p["duration"]]
    for i in range(len(bounds) - 1):
        a_, b_ = bounds[i], bounds[i + 1]
        kind = scenes[i]["type"] if i < len(scenes) else "?"
        for tt in sorted({min(a_ + 0.35, b_ - 0.05), (a_ + b_) / 2, max(b_ - 0.45, a_ + 0.05)}):
            samples.append((round(tt, 2), kind))
    if not samples:
        samples = [(round(p["duration"] * k / 8, 2), "?") for k in range(1, 8)]
    frames = []
    from PIL import Image
    for tt, kind in samples:
        fp = os.path.join(out, "frames", f"t{tt:07.2f}.png")
        if extract(video, tt, fp):
            frames.append((tt, fp, kind))
            im = np.asarray(Image.open(fp).convert("RGB"), np.float32) / 255.0
            for iss in edge_report(im, p["h"] > p["w"], kind in ("media", "footage", "split")):
                warnings.append(f"{tt:.2f}s [{kind}]: {iss}")
    contact_sheet(frames, os.path.join(out, "sheet.png"))

    if pal:
        graphic = [f for f in frames if f[2] not in ("media", "footage", "split")]
        if graphic:
            arr = np.stack([np.asarray(Image.open(f[1]).convert("RGB").resize((320, 180 if p["w"] > p["h"] else 568)), np.float32) / 255.0 for f in graphic])
            score, n = palette_score(arr, pal)
            info["palette_score"] = round(score, 3)
            if n > 500 and score < 0.8:
                warnings.append(f"only {score:.0%} of coloured pixels on graphic scenes match the {brand} palette")

    chk = os.path.join(project, "qc", "check.json")
    if os.path.exists(chk):
        js = json.load(open(chk, encoding="utf-8"))
        info["hyperframes_check_ok"] = js.get("ok")
        if js.get("ok") is False:
            warnings.append("hyperframes check reported problems: see qc/check.json")
    for w in meta.get("warnings", []):
        warnings.append("build: " + w)

    rep = {"video": video, "stage": stage, "pass": not errors, "errors": errors, "warnings": warnings, "info": info,
           "sheet": os.path.join(out, "sheet.png"), "frames": [f[1] for f in frames]}
    json.dump(rep, open(os.path.join(out, "report.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    md = [f"# QC {stage}: {'PASS' if not errors else 'FAIL'}", f"`{video}`", "",
          f"{p['w']}x{p['h']} {p['fps']:.2f} fps {p['duration']:.2f}s v:{p['vcodec']} a:{p['acodec']}"]
    if p["audio"] and "audio" in info:
        md.append(f"audio: {info['audio']['lufs']} LUFS, true peak {info['audio']['true_peak']} dBTP, clipped samples {info['audio']['clipped_samples']}")
    if "palette_score" in info:
        md.append(f"brand palette match: {info['palette_score']:.0%}")
    md += ["", "## Errors"] + [f"- {e}" for e in errors or ["none"]] + ["", "## Warnings"] + [f"- {w}" for w in warnings or ["none"]]
    md += ["", f"Contact sheet: {rep['sheet']}", "Look at the sheet: typography, alignment, hierarchy, brand feel, transitions. The numbers cannot judge taste."]
    open(os.path.join(out, "report.md"), "w", encoding="utf-8").write("\n".join(md))
    print(f"  QC {stage}: {'PASS' if not errors else 'FAIL'}  errors={len(errors)} warnings={len(warnings)}  -> {os.path.join(out, 'report.md')}")
    for e in errors:
        print("    ERROR:", e)
    for w in warnings[:12]:
        print("    warn:", w)
    return rep


def master_loudness(src, dst, lufs=-14, tp=-1.0):
    """Two-pass loudnorm on the audio, video stream copied."""
    r = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", src, "-vn", "-af", f"loudnorm=I={lufs}:TP={tp}:LRA=11:print_format=json", "-f", "null", "-"])
    js = json.loads(r.stderr[r.stderr.rfind("{") : r.stderr.rfind("}") + 1])
    ln = (f"loudnorm=I={lufs}:TP={tp}:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
          f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,aresample=48000")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-map", "0:v", "-map", "0:a", "-c:v", "copy", "-af", ln, "-c:a", "aac", "-b:a", "256k",
                    "-movflags", "+faststart", dst], check=True)
    return dst


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("project", nargs="?"); ap.add_argument("--stage", default="manual")
    a = ap.parse_args()
    r = run(a.video, a.project, a.stage)
    sys.exit(0 if r["pass"] else 1)
