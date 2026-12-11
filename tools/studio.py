"""Media Studio: one command line for D11 Development and Godzilla Roleplay videos.

  python tools/studio.py templates                                   list templates
  python tools/studio.py new <template> --name <slug> [--brand d11|godzilla] [--formats 1080p,vertical]
                         [--vars vars.json] [--set key=value ...] [--media slot=path[@start_seconds] ...]
  python tools/studio.py build <slug>                                rebuild HTML + audio after editing spec.json
  python tools/studio.py check <slug>                                HyperFrames lint + layout audit
  python tools/studio.py preview <slug>                              draft render (15 fps) + automatic QC
  python tools/studio.py final <slug> [--formats 1080p,1440p,4k,vertical]   GPU delivery render + loudness + QC
  python tools/studio.py open <slug>                                 HyperFrames Studio preview in the browser

Projects live in projects/<slug>/<orientation>/ (one HyperFrames project per aspect ratio).
Final files: projects/<slug>/renders/<slug>_<format>.mp4
"""
import argparse, copy, datetime, html, json, os, re, shutil, subprocess, sys

STUDIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(STUDIO, "tools")
sys.path.insert(0, TOOLS)
import audio  # noqa: E402

FORMATS = {
    "1080p": {"orientation": "16x9", "preset": "landscape", "w": 1920, "h": 1080},
    "1440p": {"orientation": "16x9", "preset": "landscape-1440p", "w": 2560, "h": 1440},
    "4k": {"orientation": "16x9", "preset": "landscape-4k", "w": 3840, "h": 2160},
    "vertical": {"orientation": "9x16", "preset": "portrait", "w": 1080, "h": 1920},
}
BASE = {"16x9": (1920, 1080), "9x16": (1080, 1920)}
VIDEO_EXT = (".mp4", ".mov", ".webm", ".mkv")
IMAGE_EXT = (".png", ".jpg", ".jpeg", ".webp")


def hf_env():
    env = dict(os.environ)
    env["PATH"] = os.pathsep.join([os.path.join(STUDIO, "tools", "node22"), os.path.join(STUDIO, "tools", "hf", "node_modules", ".bin"), env.get("PATH", "")])
    env.update({"HYPERFRAMES_NO_TELEMETRY": "1", "DO_NOT_TRACK": "1", "HYPERFRAMES_SKIP_SKILLS": "1",
                "HYPERFRAMES_PYTHON": os.path.join(STUDIO, ".venv", "Scripts", "python.exe")})
    return env


def hf(args, cwd, check=True, capture=False):
    exe = os.path.join(STUDIO, "tools", "hf", "node_modules", ".bin", "hyperframes.cmd" if os.name == "nt" else "hyperframes")
    print("  hyperframes", " ".join(args))
    return subprocess.run([exe] + args, cwd=cwd, env=hf_env(), check=check, text=True, encoding="utf-8", errors="replace", capture_output=capture, shell=False)


def load_json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def save_json(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)


def esc(s):
    return html.escape(str(s), quote=True)


def fill(obj, vars_):
    """Replace {name} placeholders in every string of the spec."""
    if isinstance(obj, str):
        return re.sub(r"\{(\w+)\}", lambda m: str(vars_.get(m.group(1), m.group(0))), obj)
    if isinstance(obj, list):
        return [fill(x, vars_) for x in obj]
    if isinstance(obj, dict):
        return {k: fill(v, vars_) for k, v in obj.items()}
    return obj


def words(text, cls="w"):
    out = []
    for i, w in enumerate(str(text).split(" ")):
        out.append(f'<span class="{cls}">{esc(w)}</span>')
    return " ".join(out)


def letters(text):
    return "".join(f'<span class="l">{esc(c)}</span>' for c in str(text))


# ---------------------------------------------------------------- scenes
class Ctx:
    def __init__(self, brand, orientation, proj):
        self.brand, self.orientation, self.proj = brand, orientation, proj
        self.b = audio.load_brand(brand)
        self.cues, self.hits, self.warnings, self.media_n = [], [], [], 0
        self.root_videos = []

    def cue(self, kind, t, **kw):
        self.cues.append(dict(kind=kind, t=round(t, 3), **kw))

    def media(self, path, sid, s0, sd, scene):
        """Copy a media file into the project; return (tag_html) or an abstract placeholder."""
        self.media_n += 1
        mid = f"{sid}-m{self.media_n}"
        if not path:
            self.warnings.append(f"scene {sid}: no media given -> abstract placeholder UI (replace before publishing)")
            return f'<div class="placeholder-ui" data-in="kb" data-placeholder="true">{placeholder_ui()}</div>'
        src = path if os.path.isabs(path) else os.path.join(STUDIO, path)
        if not os.path.exists(src):
            self.warnings.append(f"scene {sid}: media not found: {path} -> placeholder")
            return f'<div class="placeholder-ui" data-in="kb" data-placeholder="true">{placeholder_ui()}</div>'
        name = re.sub(r"[^A-Za-z0-9._-]", "_", os.path.basename(src))
        dst = os.path.join(self.proj, "assets", "media", name)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
            shutil.copy2(src, dst)
        rel = f"assets/media/{name}"
        fit = " contain" if scene.get("fit") == "contain" else ""
        if name.lower().endswith(VIDEO_EXT):
            ms = scene.get("media_start", 0)
            rate = scene.get("rate", 1)
            full = scene.get("type") == "footage"
            cls = "footage-video" if full else "follow-video"
            follow = "" if full else f' data-follow="{mid}-slot"'
            self.root_videos.append(f'<video id="{mid}" class="clip {cls}{fit}" src="{rel}" muted playsinline data-start="{s0:.3f}" '
                                    f'data-duration="{sd:.3f}" data-media-start="{ms}" data-playback-rate="{rate}" data-track-index="3"{follow}></video>')
            scene["_has_video"] = True
            return f'<div class="video-slot" id="{mid}-slot"></div>'
        return f'<img id="{mid}" class="media-fill{fit}" src="{rel}" alt="" data-in="kb" data-kb-dir="{scene.get("kb", "in")}" />'


def placeholder_ui():
    rows = "".join(f'<div class="ph-row" style="width:{w}%"></div>' for w in (62, 88, 74, 91, 55, 80, 68))
    cards = "".join('<div class="ph-card"><i></i><b></b><b></b></div>' for _ in range(3))
    return f'<div class="ph-side"></div><div class="ph-main"><div class="ph-head"></div><div class="ph-cards">{cards}</div>{rows}</div>'


def kicker_html(text, at=0.1):
    if not text:
        return ""
    return f'<div class="kicker" data-in="wipe" data-at="{at}"><span class="dash"></span>{esc(text)}</div>'


def scene_logo(c, sc, s0, sd, sid):
    logo = c.b["logo"].get(sc.get("logo", "primary"), c.b["logo"]["primary"])
    hit = 0.42 if c.brand == "d11" else 0.4
    c.hits.append(s0 + hit)
    c.cue("riser", s0 + hit, gain=0.8)
    c.cue("impact_heavy" if c.brand == "godzilla" else "impact", s0 + hit)
    if c.brand == "godzilla":
        c.cue("braam", s0 + hit, gain=0.7)
    c.cue("glint", s0 + 1.1)
    wm = sc.get("wordmark", "")
    for i in range(len(wm)):
        if wm[i] != " ":
            c.cue("tick", s0 + 1.15 + i * 0.045, gain=0.5, pan=0.3 if i % 2 else -0.3)
    big = " big" if sc.get("big") else ""
    return f'''<div class="inner center">
  <div class="logo-wrap{big}">
    <div class="logo-halo" data-in="fade" data-at="0" data-dur="1.2" data-out="none"></div>
    <div class="ring" data-in="ring" data-at="{hit}"></div>
    <img id="{sid}-logo" class="logo-img" src="assets/brand/{logo}" alt="" data-in="logo" data-at="0" />
    <div class="flash" data-in="flash" data-at="{hit}"></div>
    <div class="glint-mask"><div class="glint" data-in="glint" data-at="1.1"></div></div>
  </div>
  {f'<div class="wordmark" data-in="letters" data-at="1.15" data-dur="0.9">{letters(wm)}</div>' if wm else ''}
  {'<div class="rule" data-in="draw" data-at="1.6"></div>' if wm else ''}
  {f'<div class="tagline" data-in="fade" data-at="1.9">{esc(sc["tagline"])}</div>' if sc.get("tagline") else ''}
</div>'''


def scene_title(c, sc, s0, sd, sid):
    align = sc.get("align", "center")
    size = {"xl": " xl", "md": " md"}.get(sc.get("size", ""), "")
    anim = "slam" if (c.brand == "godzilla" and sc.get("slam", True)) else "words"
    if anim == "slam":
        c.cue("taiko", s0 + 0.25 + 0.38)
        c.hits.append(s0 + 0.63)
    return f'''<div class="inner {align}">
  {kicker_html(sc.get("kicker"))}
  <h1 class="title{size}" data-in="{anim}" data-at="0.25">{words(sc.get("title", ""))}</h1>
  {f'<p class="sub" data-in="rise" data-at="0.7">{esc(sc["sub"])}</p>' if sc.get("sub") else ''}
  {''.join(f'<div class="chips" data-in="rise" data-at="1.0">' + ''.join(f'<span class="chip">{esc(x)}</span>' for x in sc["chips"]) + '</div>' for _ in [0] if sc.get("chips"))}
</div>'''


def scene_hook(c, sc, s0, sd, sid):
    lines = sc.get("lines", [])
    step = min(sc.get("step", 0.55), max(0.3, (sd - 1.2) / max(len(lines), 1)))
    out = []
    for i, ln in enumerate(lines):
        t = 0.15 + i * step
        hot = ' accent-text' if i == len(lines) - 1 else ''
        anim = "slam" if c.brand == "godzilla" else "rise"
        c.cue("taiko" if c.brand == "godzilla" else "pop", s0 + t + (0.38 if anim == "slam" else 0.05), gain=1.0 if c.brand == "godzilla" else 0.9)
        out.append(f'<div class="title xl{hot}" data-in="{anim}" data-at="{t:.2f}">{esc(ln)}</div>')
    return f'<div class="inner center">{"".join(out)}</div>'


def scene_features(c, sc, s0, sd, sid):
    items = sc.get("items", [])
    cols = sc.get("cols") or (3 if len(items) in (3, 5, 6) else 2 if len(items) in (2, 4) else 3)
    cards = []
    for i, it in enumerate(items):
        t = 0.6 + i * 0.14
        c.cue("pop", s0 + t + 0.05, pan=-0.3 + 0.2 * (i % 4))
        ico = esc(it.get("icon", str(i + 1).zfill(2)))
        cards.append(f'<div class="card" data-in="rise" data-at="{t:.2f}"><div class="card-ico">{ico}</div><h3>{esc(it.get("title", ""))}</h3>'
                     + (f'<p>{esc(it["text"])}</p>' if it.get("text") else "") + "</div>")
    return f'''<div class="inner {sc.get("align", "center")}">
  {kicker_html(sc.get("kicker"))}
  <h2 class="title md" data-in="words" data-at="0.2">{words(sc.get("title", ""))}</h2>
  <div class="features" style="--cols:{cols}">{"".join(cards)}</div>
</div>'''


def frame_html(c, sc, s0, sd, sid):
    m = c.media(sc.get("media"), sid, s0, sd, sc)
    browser = sc.get("frame", "browser") == "browser"
    chrome = '<div class="dots"><i></i><i></i><i></i></div>' + (f'<div class="url">{esc(sc.get("url", c.b["url"]))}</div>' if sc.get("url", True) else "")
    label = f'<div class="label chip" data-in="rise" data-at="1.0">{esc(sc["label"])}</div>' if sc.get("label") else ""
    box_in = "fade" if sc.get("_has_video") else "scale"
    return f'<div class="media-box{" browser" if browser else ""}" data-in="{box_in}" data-at="0.35">{chrome if browser else ""}<div class="media-clip">{m}</div>{label}</div>'


def scene_media(c, sc, s0, sd, sid):
    c.cue("whoosh", s0 + 0.35, gain=0.5)
    head = ""
    if sc.get("title") or sc.get("kicker"):
        head = f'{kicker_html(sc.get("kicker"))}<h2 class="title md" data-in="words" data-at="0.15">{words(sc.get("title", ""))}</h2>'
    return f'<div class="inner {sc.get("align", "center")}">{head}{frame_html(c, sc, s0, sd, sid)}</div>'


def scene_split(c, sc, s0, sd, sid):
    bullets = "".join(f'<li data-in="rise" data-at="{0.9 + i * 0.18:.2f}">{esc(b)}</li>' for i, b in enumerate(sc.get("bullets", [])))
    for i, _ in enumerate(sc.get("bullets", [])):
        c.cue("tick", s0 + 0.95 + i * 0.18, gain=0.6)
    rev = " reverse" if sc.get("reverse") else ""
    return f'''<div class="inner left"><div class="split{rev}">
  {frame_html(c, sc, s0, sd, sid)}
  <div class="split-text">{kicker_html(sc.get("kicker"), 0.4)}<h2 class="title md" data-in="words" data-at="0.55">{words(sc.get("title", ""))}</h2><ul class="bullets">{bullets}</ul></div>
</div></div>'''


def scene_steps(c, sc, s0, sd, sid):
    steps = sc.get("steps", [])
    gap = min(1.1, max(0.35, (sd - 1.5) / max(len(steps), 1)))
    rows = []
    for i, st in enumerate(steps):
        t = 0.6 + i * gap
        c.cue("tick", s0 + t, gain=0.8)
        code = f'<code data-in="type" data-at="{t + 0.3:.2f}">{esc(st["code"])}</code>' if st.get("code") else ""
        rows.append(f'<li class="step" data-in="rise" data-at="{t:.2f}"><span class="num">{i + 1}</span><div><h4>{esc(st.get("title", ""))}</h4>{code}</div></li>')
    return f'''<div class="inner left">{kicker_html(sc.get("kicker"))}
  <h2 class="title md" data-in="words" data-at="0.2">{words(sc.get("title", ""))}</h2><ol class="steps">{"".join(rows)}</ol></div>'''


def scene_changelog(c, sc, s0, sd, sid):
    items = sc.get("items", [])
    rows = []
    for i, it in enumerate(items):
        t = 0.6 + i * 0.22
        c.cue("pop", s0 + t + 0.05, gain=0.8)
        tag = it.get("tag", "new").lower()
        rows.append(f'<li class="change card" data-in="rise" data-at="{t:.2f}"><span class="tag {esc(tag)}">{esc(tag)}</span><span class="txt">{esc(it.get("text", ""))}</span></li>')
    ver = f'<span class="chip mono">{esc(sc["version"])}</span>' if sc.get("version") else ""
    return f'''<div class="inner left">{kicker_html(sc.get("kicker"))}
  <h2 class="title md" data-in="words" data-at="0.2">{words(sc.get("title", ""))} {ver}</h2><ul class="changes">{"".join(rows)}</ul></div>'''


def scene_chips(c, sc, s0, sd, sid):
    chips = "".join(f'<span class="chip" data-in="pop" data-at="{0.7 + i * 0.12:.2f}">{esc(x)}</span>' for i, x in enumerate(sc.get("chips", [])))
    for i, _ in enumerate(sc.get("chips", [])):
        c.cue("pop", s0 + 0.75 + i * 0.12, gain=0.7)
    stats = "".join(f'<div class="stat" data-in="rise" data-at="{0.6 + i * 0.2:.2f}"><b data-in="count" data-at="{0.6 + i * 0.2:.2f}" data-to="{esc(s["value"])}" data-suffix="{esc(s.get("suffix", ""))}">{esc(s["value"])}{esc(s.get("suffix", ""))}</b><span>{esc(s.get("label", ""))}</span></div>' for i, s in enumerate(sc.get("stats", [])))
    return f'''<div class="inner center">{kicker_html(sc.get("kicker"))}
  <h2 class="title md" data-in="words" data-at="0.2">{words(sc.get("title", ""))}</h2>
  {f'<div class="chips">{chips}</div>' if chips else ''}{f'<div class="stats">{stats}</div>' if stats else ''}</div>'''


def scene_cta(c, sc, s0, sd, sid):
    c.cue("impact", s0 + 0.5, gain=0.6)
    logo = c.b["logo"].get(sc.get("logo", "primary"), c.b["logo"]["primary"])
    links = "".join(f'<span data-in="rise" data-at="{1.2 + i * 0.15:.2f}">{esc(x)}</span>' for i, x in enumerate(sc.get("links", [c.b["url"], c.b["discord"]])))
    return f'''<div class="inner center">
  <div class="logo-wrap"><div class="logo-halo" data-in="fade" data-at="0" data-out="none"></div><img id="{sid}-logo" class="logo-img cta-logo" src="assets/brand/{logo}" alt="" data-in="scale" data-at="0.1" /></div>
  <h2 class="title md" data-in="words" data-at="0.5">{words(sc.get("title", ""))}</h2>
  {f'<p class="sub" data-in="rise" data-at="0.8">{esc(sc["sub"])}</p>' if sc.get("sub") else ''}
  {f'<div class="btn" data-in="pop" data-at="1.0">{esc(sc["button"])}</div>' if sc.get("button") else ''}
  <div class="links">{links}</div></div>'''


def scene_footage(c, sc, s0, sd, sid):
    m = c.media(sc.get("media"), sid, s0, sd, sc)
    lb = '<div class="letterbox top" data-in="fade" data-at="0" data-out="none"></div><div class="letterbox bot" data-in="fade" data-at="0" data-out="none"></div>' if sc.get("letterbox", True) else ""
    lt = ""
    if sc.get("title"):
        c.cue("whoosh", s0 + 0.5, gain=0.4)
        lt = (f'<div class="lower-third" data-in="wipe" data-at="0.5"><div class="title">{esc(sc["title"])}</div>'
              + (f'<div class="sub">{esc(sc["sub"])}</div>' if sc.get("sub") else "") + "</div>")
    return f'<div class="footage">{m}</div><div class="footage-shade"></div>{lb}{lt}'


SCENES = {"logo": scene_logo, "title": scene_title, "hook": scene_hook, "features": scene_features, "media": scene_media,
          "split": scene_split, "steps": scene_steps, "changelog": scene_changelog, "chips": scene_chips, "cta": scene_cta, "footage": scene_footage}


# ---------------------------------------------------------------- build
def build_orientation(slug, spec, orientation):
    proj = os.path.join(STUDIO, "projects", slug, orientation)
    os.makedirs(proj, exist_ok=True)
    brand = spec["brand"]
    c = Ctx(brand, orientation, proj)
    W, H = BASE[orientation]
    bpm = spec.get("bpm") or c.b["sound"]["bpm"]
    beat = 60.0 / bpm

    # assets
    for sub, src in (("brand", os.path.join(STUDIO, "brands", brand)), ("vendor", os.path.join(STUDIO, "templates", "_shared"))):
        dst = os.path.join(proj, "assets", sub)
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("sound", "ttf", "*.md", "*.css"))
    os.makedirs(os.path.join(proj, ".hyperframes"), exist_ok=True)
    save_json(os.path.join(proj, ".hyperframes", "credit-limit.json"), {"credits": 0})  # paid HeyGen calls refuse at 0

    scenes_html, trs, t = [], [], 0.0
    scenes = [s for s in spec["scenes"] if orientation in s.get("only", [orientation])]
    tr_d = 0.8 if brand == "d11" else 0.5
    for i, sc in enumerate(scenes):
        sd = sc["seconds"] if "seconds" in sc else sc.get("beats", 8) * beat
        sid = f"s{i + 1}-{sc['type']}"
        inner = SCENES[sc["type"]](c, sc, t, sd, sid)
        scenes_html.append(f'<div id="{sid}" class="scene clip" data-scene-kind="{sc["type"]}" data-start="{t:.3f}" data-duration="{sd:.3f}" data-track-index="1"><div class="shake">{inner}</div></div>')
        if i > 0 and sc.get("transition", True):
            ts = max(0.0, t - tr_d / 2)
            kind = sc.get("transition_kind") or c.b["motion"].get("transition", "fade")
            parts = {"scan": '<div class="tr-veil"></div><div class="tr-bar"></div>',
                     "slam": '<div class="tr-a"></div><div class="tr-b"></div><div class="tr-bar"></div>',
                     "fade": '<div class="tr-veil"></div>'}.get(kind, '<div class="tr-veil"></div>')
            trs.append(f'<div id="tr{i}" class="tr clip" data-start="{ts:.3f}" data-duration="{tr_d:.3f}" data-track-index="2" data-kind="{kind}">{parts}</div>')
            c.cue("whoosh", t, gain=0.8)
            if brand == "godzilla":
                c.cue("impact", t, gain=0.45)
        t += sd
    total = round(t, 3)

    css = open(os.path.join(STUDIO, "brands", brand, "brand.css"), encoding="utf-8").read() + "\n" + open(os.path.join(STUDIO, "templates", "_shared", "studio.css"), encoding="utf-8").read()
    doc = f'''<!doctype html>
<html lang="{c.b["voice"]["language"]}" data-brand="{brand}">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<!-- Generated by media-studio/tools/studio.py from spec.json ({spec.get("template", "")}). Edit spec.json and run `studio.py build {slug}`, or edit here for one-off tweaks. -->
<script src="assets/vendor/gsap.min.js"></script>
<style>
{css}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="{W}" data-height="{H}">
  <div id="bg" class="bg clip" data-start="0" data-duration="{total}" data-track-index="0" data-layout-ignore><div class="bg-base"></div><div class="bg-pool-a"></div><div class="bg-pool-b"></div><div class="bg-grid"></div><div class="bg-vignette"></div></div>
  {chr(10).join("  " + s for s in scenes_html)}
  {chr(10).join("  " + v for v in c.root_videos)}
  {chr(10).join("  " + s for s in trs)}
  <div id="grain" class="grain clip" data-start="0" data-duration="{total}" data-track-index="4" data-layout-ignore></div>
  <audio id="mix" class="clip" src="assets/audio/mix.wav" data-start="0" data-duration="{total}" data-track-index="5" data-volume="1"></audio>
</div>
<script src="assets/vendor/studio.js"></script>
</body>
</html>
'''
    with open(os.path.join(proj, "index.html"), "w", encoding="utf-8") as f:
        f.write(doc)
    if not os.path.exists(os.path.join(proj, "hyperframes.json")):
        save_json(os.path.join(proj, "hyperframes.json"), {"paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}, "media": {"autoProxy": True}})

    voice = spec.get("voice")
    if voice and not os.path.isabs(voice):
        voice = os.path.join(STUDIO, voice)
    cues = {"brand": brand, "duration": total, "bpm": bpm, "hits": sorted(c.hits), "sfx": c.cues,
            "music_gain": spec.get("music_gain", 1.0), "voice": None, "voice_start": spec.get("voice_start", 0)}
    if voice and os.path.exists(voice):
        os.makedirs(os.path.join(proj, "assets", "audio"), exist_ok=True)
        shutil.copy2(voice, os.path.join(proj, "assets", "audio", "voice" + os.path.splitext(voice)[1]))
        cues["voice"] = "assets/audio/voice" + os.path.splitext(voice)[1]
    save_json(os.path.join(proj, "audio_cues.json"), cues)
    audio.build_mix(proj)
    meta = {"slug": slug, "orientation": orientation, "duration": total, "bpm": bpm, "brand": brand,
            "scenes": [{"id": f"s{i + 1}-{s['type']}", "type": s["type"]} for i, s in enumerate(scenes)],
            "cuts": [round(x, 3) for x in cut_times(scenes, beat)], "warnings": c.warnings, "built": datetime.datetime.now().isoformat(timespec="seconds")}
    save_json(os.path.join(proj, "studio.json"), meta)
    for w in c.warnings:
        print("  WARNING:", w)
    print(f"  built {orientation}: {total:.2f} s, {len(scenes)} scenes, {len(c.cues)} sound cues -> {proj}")
    return proj


def cut_times(scenes, beat):
    t, out = 0.0, []
    for i, sc in enumerate(scenes):
        if i:
            out.append(t)
        t += sc["seconds"] if "seconds" in sc else sc.get("beats", 8) * beat
    return out


def project_dir(slug):
    p = os.path.join(STUDIO, "projects", slug)
    if not os.path.isdir(p):
        sys.exit(f"no project {slug} in {os.path.join(STUDIO, 'projects')}")
    return p


def orientations(slug, fmts=None):
    spec = load_json(os.path.join(project_dir(slug), "spec.json"))
    fmts = fmts or spec["formats"]
    return sorted({FORMATS[f]["orientation"] for f in fmts}), fmts


def cmd_templates(_):
    for f in sorted(os.listdir(os.path.join(STUDIO, "templates"))):
        if f.endswith(".json"):
            t = load_json(os.path.join(STUDIO, "templates", f))
            print(f"{f[:-5]:28s} {t.get('brand', '?'):9s} {','.join(t.get('formats', [])):22s} {t.get('description', '')}")


def cmd_new(a):
    tpath = os.path.join(STUDIO, "templates", a.template + ".json")
    if not os.path.exists(tpath):
        sys.exit(f"unknown template {a.template}; see `studio.py templates`")
    spec = load_json(tpath)
    vars_ = dict(spec.get("vars", {}))
    if a.vars:
        vars_.update(load_json(a.vars))
    for kv in a.set or []:
        k, v = kv.split("=", 1)
        vars_[k] = v
    if a.brand:
        spec["brand"] = a.brand
    b = audio.load_brand(spec["brand"])
    vars_.setdefault("url", b["url"]); vars_.setdefault("discord", b["discord"]); vars_.setdefault("brand_name", b["name"])
    media = dict(kv.split("=", 1) for kv in (a.media or []))
    spec = fill(spec, vars_)
    for sc in spec["scenes"]:
        if sc.get("slot") in media:
            path, _, start = media[sc["slot"]].rpartition("@") if "@" in media[sc["slot"]] else (media[sc["slot"]], "", "")
            sc["media"] = path
            if start:
                sc["media_start"] = float(start)
    spec["formats"] = a.formats.split(",") if a.formats else spec.get("formats", ["1080p"])
    spec["template"] = a.template
    spec["vars"] = vars_
    root = os.path.join(STUDIO, "projects", a.name)
    if os.path.exists(os.path.join(root, "spec.json")) and not a.force:
        sys.exit(f"project {a.name} exists; use --force to overwrite its spec, or `build`")
    save_json(os.path.join(root, "spec.json"), spec)
    for o in sorted({FORMATS[f]["orientation"] for f in spec["formats"]}):
        build_orientation(a.name, spec, o)
    print(f"\nnext: python tools/studio.py check {a.name}  ->  preview {a.name}  ->  final {a.name}")


def cmd_build(a):
    spec = load_json(os.path.join(project_dir(a.slug), "spec.json"))
    for o in orientations(a.slug)[0]:
        build_orientation(a.slug, spec, o)


def cmd_check(a):
    ok = True
    for o in orientations(a.slug)[0]:
        p = os.path.join(project_dir(a.slug), o)
        r = hf(["check", "--json"], p, check=False, capture=True)
        try:
            js = json.loads(r.stdout[r.stdout.find("{"):])
        except ValueError:
            print(r.stdout[-3000:], r.stderr[-2000:]); ok = False; continue
        save_json(os.path.join(p, "qc", "check.json"), js)
        errs = [f for f in json.dumps(js).split('"severity"') if '"error"' in f[:12]]
        print(f"  {o}: ok={js.get('ok')}  errors={len(errs)}  (full report: {o}/qc/check.json)")
        ok = ok and bool(js.get("ok"))
    return ok


def cmd_preview(a):
    import qc
    root = project_dir(a.slug)
    for o in orientations(a.slug)[0]:
        p = os.path.join(root, o)
        out = os.path.join(p, "renders", "preview.mp4")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        hf(["render", "-o", out, "--quality", "draft", "--fps", str(a.fps), "--quiet"], p)
        qc.run(out, p, stage="preview")


def cmd_final(a):
    import qc
    root = project_dir(a.slug)
    oris, fmts = orientations(a.slug, a.formats.split(",") if a.formats else None)
    os.makedirs(os.path.join(root, "renders"), exist_ok=True)
    results = []
    for f in fmts:
        F = FORMATS[f]
        p = os.path.join(root, F["orientation"])
        raw = os.path.join(p, "renders", f"raw_{f}.mp4")
        args = ["render", "-o", raw, "--quality", "delivery", "--fps", str(a.fps), "--resolution", F["preset"], "--quiet"]
        if not a.cpu:
            args.append("--gpu")
        hf(args, p)
        out = os.path.join(root, "renders", f"{a.slug}_{f}.mp4")
        qc.master_loudness(raw, out)
        results.append(qc.run(out, p, stage=f"final_{f}"))
    bad = [r for r in results if not r["pass"]]
    print(f"\nfinal: {len(results) - len(bad)}/{len(results)} passed QC -> {os.path.join(root, 'renders')}")


def cmd_open(a):
    o = orientations(a.slug)[0][0]
    hf(["preview", "--background"], os.path.join(project_dir(a.slug), o))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("templates").set_defaults(fn=cmd_templates)
    n = sp.add_parser("new"); n.add_argument("template"); n.add_argument("--name", required=True); n.add_argument("--brand")
    n.add_argument("--formats"); n.add_argument("--vars"); n.add_argument("--set", nargs="*"); n.add_argument("--media", nargs="*"); n.add_argument("--force", action="store_true")
    n.set_defaults(fn=cmd_new)
    for name, fn in (("build", cmd_build), ("check", cmd_check), ("open", cmd_open)):
        x = sp.add_parser(name); x.add_argument("slug"); x.set_defaults(fn=fn)
    pv = sp.add_parser("preview"); pv.add_argument("slug"); pv.add_argument("--fps", type=int, default=15); pv.set_defaults(fn=cmd_preview)
    fi = sp.add_parser("final"); fi.add_argument("slug"); fi.add_argument("--formats"); fi.add_argument("--fps", type=int, default=30)
    fi.add_argument("--cpu", action="store_true", help="software encoder instead of NVENC"); fi.set_defaults(fn=cmd_final)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
