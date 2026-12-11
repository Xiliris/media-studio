"""D11 Development — Brand Reveal trailer. One source for both cuts.

    py projects/d11-brand-reveal/build.py            build 16x9 (35 s) and 9x16 (15 s): assets, index.html, score
    py projects/d11-brand-reveal/build.py 16x9       one orientation

Edit TIMING / LAYOUT / copy below, rebuild, then render with HyperFrames (see README in this folder).
Visual building blocks: templates/_shared/d11cine/ (d11cine.js + d11cine.css).
UI captures: media/d11/ui/<preset>/<component>.png (tools/capture_d11ui.py, real d11_ui Playground).
"""
import json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(STUDIO, "tools"))
from PIL import Image  # noqa: E402
import numpy as np  # noqa: E402

UI = os.path.join(STUDIO, "media", "d11", "ui")
CINE = os.path.join(STUDIO, "templates", "_shared", "d11cine")
BRAND = os.path.join(STUDIO, "brands", "d11")
THEMES = os.path.join(UI, "presets")  # snapshot of d11_ui/themes/presets, refreshed by tools/capture_d11ui.py

PRESET_LABEL = {"modern": "D11 MODERN", "tactical": "D11 TACTICAL", "minimal": "D11 MINIMAL", "classic": "D11 CLASSIC", "gaming": "D11 GAMING"}
MODULES = ["D11 UI", "D11 Target", "D11 Radial", "D11 Multicharacter", "D11 Loading", "D11 Minigames"]
ARCH = [  # top -> bottom
    ("Your resources", "ANY SCRIPT, ANY FRAMEWORK"),
    ("D11 UI", "THEME ENGINE · TOKENS · PRESETS"),
    ("D11 Core", "CORE · LIB · BRIDGE"),
    ("Qbox · QBCore · ESX", "FRAMEWORK BRIDGE"),
]
TOKEN_KEYS = [("color.accent", "color"), ("radius.md", "px"), ("font.heading", "str"), ("shape.panel", "str"), ("motion.duration", "ms")]

TIMING = {
    "16x9": {
        "W": 1920, "H": 1080, "dur": 35.0, "bpm": 120,
        "s1": [0, 5], "partStart": 0.9, "facetsAt": 2.0, "lock": 3.2, "line1": [3.6, 4.65],
        "s2": [5, 12], "presets": ["modern", "tactical", "minimal", "classic"], "morphs": [7.0, 8.5, 10.0], "line2": [10.3, 11.6],
        "s3": [12, 20], "appear0": 12.5, "step": 0.5, "alone": [15.5, 17.3], "together": [17.5, 19.55], "pulses": [18.0, 18.5, 19.0], "dive": [19.55, 20.0],
        "s4": [20, 28], "macro": [20, 22.15], "arch": [22.0, 24.1], "line4a": [22.3, 23.85], "tokens": [24.1, 26.05],
        "tokenSteps": [24.4, 24.85, 25.3], "tokenPresets": ["modern", "tactical", "minimal", "classic"],
        "line4b": [25.2, 27.45], "montage": [26.0, 26.2, 26.4, 26.6], "collapse": 27.0, "point": 27.4, "stretch": [27.45, 28.0],
        "s5": [28, 35], "breath": 0.5, "reveal": 30.5, "sub": 31.6, "url": 32.6, "fadeOut": 34.55,
    },
    "9x16": {
        "W": 1080, "H": 1920, "dur": 15.0, "bpm": 120,
        "s1": [0, 3], "partStart": 0.2, "facetsAt": 1.0, "lock": 2.0, "line1": [2.15, 2.85],
        "s2": [3, 6.5], "presets": ["modern", "tactical", "minimal"], "morphs": [3.9, 4.9], "line2": [5.0, 6.25],
        "s3": [6.5, 10], "appear0": 6.7, "step": 0.25, "alone": [8.2, 8.95], "together": [9.05, 9.75], "pulses": [9.15, 9.45], "dive": [9.65, 10.0],
        "s4": [10, 12], "macro": None, "arch": [10.0, 12.0], "line4a": [10.15, 10.95], "tokens": None, "tokenSteps": [], "tokenPresets": [],
        "line4b": [11.0, 11.85], "montage": [], "collapse": 11.45, "point": 11.68, "stretch": [11.72, 12.0],
        "s5": [12, 15], "breath": 0.0, "reveal": 13.0, "sub": 13.45, "url": 13.85, "fadeOut": 14.55,
    },
}

# planes: component, x, y, width, z   (composition px)
LAYOUT = {
    "16x9": {
        "logo1": {"cx": 960, "cy": 455, "w": 520}, "line1": {"y": 770, "size": 40},
        "planes": [("dialog", 120, 270, 540, -240), ("form_settings", 700, 215, 450, 0), ("toast_success", 1220, 200, 580, 150),
                   ("meters", 1180, 385, 720, 70), ("slots", 1250, 505, 500, -90), ("menu", 300, 600, 340, 210), ("progress", 1260, 840, 500, 40)],
        "line2": {"x": 140, "y": 868, "size": 78}, "chip": {"right": 140, "top": 960}, "scrimB": 430,
        "eco": {"cx": 960, "cy": 590, "rx": 700, "ry": 250}, "line3": {"y": 120, "size": 66},
        "macro": {"img": "slots", "preset": "modern", "x": -60, "y": 40, "w": 2050},
        "iso": {"cx": 640, "cy": 610, "size": 500, "gap": 150}, "alabel": {"x": 1080}, "line4a": {"x": 140, "y": 96, "size": 66},
        "tokPanel": {"x": 260, "y": 120, "w": 500}, "tokens": {"x": 900, "y": 290}, "line4b": {"y": 860, "yc": 470, "size": 78},
        "montage": [("toast_info", -560, -230, 820), ("meters", 520, 250, 1100), ("slots", 620, -230, 720), ("dialog", -560, 260, 820),
                    ("menu", -300, -300, 540), ("progress", 460, 330, 760), ("toast_warning", 640, 20, 820), ("form_settings", -660, 30, 600)],
        "logo5": {"cx": 960, "cy": 410, "w": 560}, "wordmark": {"y": 700, "size": 74, "track": ".2em"},
        "subline": {"y": 806, "size": 30}, "url": {"y": 880, "size": 28},
    },
    "9x16": {
        "logo1": {"cx": 540, "cy": 690, "w": 520}, "line1": {"y": 1000, "size": 40},
        "planes": [("toast_success", 290, 500, 500, 120), ("form_settings", 140, 630, 330, 0), ("slots", 520, 650, 340, -60),
                   ("menu", 590, 905, 250, 160), ("progress", 380, 1110, 420, 40)],
        "line2": {"x": 140, "y": 310, "size": 64, "two": True}, "chip": {"left": 140, "top": 1182}, "scrimB": 0,
        "eco": {"cx": 540, "cy": 800, "rx": 225, "ry": 300}, "line3": {"y": 300, "size": 56},
        "macro": None,
        "iso": {"cx": 650, "cy": 820, "size": 270, "gap": 92}, "alabel": {"x": 120, "narrow": True}, "line4a": {"x": 140, "y": 300, "size": 56},
        "tokPanel": None, "tokens": None, "line4b": {"y": 300, "yc": 300, "size": 56},
        "montage": [],
        "logo5": {"cx": 540, "cy": 640, "w": 500}, "wordmark": {"y": 905, "size": 44, "track": ".1em"},
        "subline": {"y": 1000, "size": 30, "two": True}, "url": {"y": 1150, "size": 24},
    },
}

COPY = {
    "line1": "A new standard is coming.",
    "line2": ("Your server.", "Your identity."),
    "line3a": "Standalone by design.", "line3b": "Better together.",
    "line4a": "Built for performance.", "line4b": "Designed for freedom.",
    "wordmark": "D11 DEVELOPMENT", "subline": ("The next generation of", "FiveM development."), "url": "D11DEVELOPMENT.COM",
}

HIDDEN = ' style="clip-path:inset(0% 100% 0% 0%)"'
GEM_SVG = ('<svg class="gem" viewBox="0 0 26 22"><path d="M6 1h14l5 6-12 14L1 7z" fill="rgba(30,155,255,.25)" stroke="#4fd1ff" stroke-width="1.4"/>'
           '<path d="M1 7h24M9 1l4 20M17 1l-4 20" stroke="rgba(160,220,255,.55)" stroke-width="1"/></svg>')
# construction lines around the logo, in the logo image's own pixel space (1042 x 784)
FACETS = ['<path d="M215 3 L828 3 L1039 222 L521 781 L3 222 Z"/>', '<path d="M3 222 L1039 222"/>',
          '<path d="M215 3 L300 222 L521 781"/>', '<path d="M828 3 L742 222 L521 781"/>', '<path d="M521 3 L521 200"/>',
          '<path class="thin" d="M300 222 L521 3 L742 222"/>', '<circle class="thin" cx="521" cy="392" r="470"/>',
          '<path class="thin" d="M-80 392 L120 392 M922 392 L1122 392 M521 -110 L521 -40"/>']


def img_size(preset, comp):
    with Image.open(os.path.join(UI, preset, comp + ".png")) as im:
        return im.size


def box_h(comp, w, presets):
    return max(w * img_size(p, comp)[1] / img_size(p, comp)[0] for p in presets)


def copy_assets(o_dir, T, L):
    a = os.path.join(o_dir, "assets")
    for sub in ("fonts", "img", "ui", "vendor", "audio"):
        os.makedirs(os.path.join(a, sub), exist_ok=True)
    for f in os.listdir(os.path.join(BRAND, "fonts")):
        if f.endswith(".woff2") or f.startswith("OFL"):
            shutil.copy2(os.path.join(BRAND, "fonts", f), os.path.join(a, "fonts", f))
    shutil.copy2(os.path.join(BRAND, "logo", "d11_logo.png"), os.path.join(a, "img", "logo.png"))
    shutil.copy2(os.path.join(STUDIO, "templates", "_shared", "gsap.min.js"), os.path.join(a, "vendor", "gsap.min.js"))
    shutil.copy2(os.path.join(CINE, "d11cine.js"), os.path.join(a, "vendor", "d11cine.js"))
    rng = np.random.default_rng(42)
    noise = (rng.normal(128, 46, (256, 256))).clip(0, 255).astype("uint8")
    Image.fromarray(noise, "L").save(os.path.join(a, "img", "noise.png"))
    used = set()
    for p in T["presets"] + T["tokenPresets"]:
        for c in [x[0] for x in L["planes"]] + ["form_settings"]:
            used.add((p, c))
    if L["macro"]:
        used.add((L["macro"]["preset"], L["macro"]["img"]))
    for i, m in enumerate(L["montage"]):
        used.add((["modern", "tactical", "minimal", "classic"][i % 4], m[0]))
    for p, c in used:
        os.makedirs(os.path.join(a, "ui", p), exist_ok=True)
        shutil.copy2(os.path.join(UI, p, c + ".png"), os.path.join(a, "ui", p, c + ".png"))


def fonts_css():
    out = []
    for line in open(os.path.join(BRAND, "brand.css"), encoding="utf-8"):
        if line.startswith("@font-face"):
            out.append(line.replace("assets/brand/fonts/", "assets/fonts/").rstrip())
    return "\n".join(out)


def text_line(id_, html, x=None, y=0, size=60, center=False, W=1920, extra=""):
    if center:
        style = f"left:0;width:{W}px;text-align:center;top:{y}px;font-size:{size}px;{extra}"
    else:
        style = f"left:{x}px;top:{y}px;font-size:{size}px;{extra}"
    return f'<div id="{id_}" class="t-line" style="{style}">{html}</div>'


def build(o):
    T, L = TIMING[o], LAYOUT[o]
    W, H = T["W"], T["H"]
    o_dir = os.path.join(HERE, o)
    os.makedirs(o_dir, exist_ok=True)
    copy_assets(o_dir, T, L)
    dur = T["dur"]
    vertical = H > W

    def clip(id_, a, b, cls, inner, track, style=""):
        return f'<div id="{id_}" class="{cls} clip" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="{track}" style="{style}">\n{inner}\n</div>'

    # ---------------- S1
    lg = L["logo1"]; lh = lg["w"] * 784 / 1042
    lx, ly = lg["cx"] - lg["w"] / 2, lg["cy"] - lh / 2
    s1 = f'''<canvas id="fx1" class="fx"></canvas>
<div class="cam1 full">
  <div class="cone" style="left:{lg['cx'] - 520}px;top:-120px;width:1040px;height:{ly + lh * .55 + 120:.0f}px;opacity:0"></div>
  <svg class="facets" viewBox="0 0 1042 784" style="left:{lx:.1f}px;top:{ly:.1f}px;width:{lg['w']}px;height:{lh:.1f}px">{''.join(FACETS)}</svg>
  <div class="logo logo1" style="left:{lx:.1f}px;top:{ly:.1f}px;width:{lg['w']}px;opacity:0"><img src="assets/img/logo.png" alt="D11 Development"><div class="logo-sweep"><i></i></div></div>
</div>
{text_line("line1", COPY["line1"], y=L["line1"]["y"], size=L["line1"]["size"], center=True, W=W, extra="font-weight:400;letter-spacing:.04em")}'''

    # ---------------- S2
    pres = T["presets"]
    planes_html = []
    for i, (comp, x, y, w, z) in enumerate(L["planes"]):
        h = box_h(comp, w, pres)
        layers = "".join(f'<div class="layer"{"" if k == 0 else HIDDEN}><img src="assets/ui/{p}/{comp}.png" alt=""></div>' for k, p in enumerate(pres))
        planes_html.append(f'<div class="pl" data-cx="{x + w / 2:.0f}" style="left:{x}px;top:{y}px;width:{w}px;height:{h:.0f}px;transform:translateZ({z}px)">'
                           f'<div class="pin"><div class="float" data-i="{i}">{layers}<div class="sheen"></div></div></div></div>')
    ch = L["chip"]
    chip_pos = f"right:{ch['right']}px;" if "right" in ch else f"left:{ch['left']}px;"
    chip_labels = "".join(f'<span class="cl" style="opacity:{1 if k == 0 else 0}">{PRESET_LABEL[p]}</span>' for k, p in enumerate(pres))
    l2 = L["line2"]
    l2html = f'{COPY["line2"][0]}<br><em>{COPY["line2"][1]}</em>' if l2.get("two") else f'{COPY["line2"][0]} <em>{COPY["line2"][1]}</em>'
    s2 = f'''<div class="stage"><div class="rig">
{chr(10).join(planes_html)}
</div></div>
<div class="blade" style="left:0"></div>
<div class="scrim-b" style="height:{L['scrimB']}px;opacity:0"></div>
<div class="chip" style="{chip_pos}top:{ch['top']}px;opacity:0">THEME <b>{chip_labels}</b></div>
{text_line("line2", l2html, x=l2["x"], y=l2["y"], size=l2["size"], extra="line-height:1.08;font-weight:700")}
<div class="point" style="position:absolute;left:{W / 2 - 6}px;top:{(L['eco']['cy']) - 6}px;width:12px;height:12px;border-radius:50%;background:#e8f6ff;box-shadow:0 0 30px 10px rgba(79,209,255,.7);opacity:0"></div>'''

    # ---------------- S3
    e = L["eco"]
    nodes = "".join(f'<div class="node"><div class="card">{GEM_SVG}<span class="nm">{m}</span><span class="badge-soon">SOON</span></div></div>' for m in MODULES)
    links = "".join(f'<line class="link" x1="{e["cx"]}" y1="{e["cy"]}" x2="{e["cx"]}" y2="{e["cy"]}"/>' for _ in MODULES)
    pulses = "".join(f'<circle class="pulse" r="5" cx="{e["cx"]}" cy="{e["cy"]}"/>' for _ in MODULES)
    l3 = L["line3"]
    s3 = f'''<div class="eco">
  <svg><defs><linearGradient id="linkGrad" x1="0" x2="1"><stop offset="0" stop-color="#4fd1ff" stop-opacity=".9"/><stop offset="1" stop-color="#1e9bff" stop-opacity=".35"/></linearGradient></defs>
    <ellipse class="ring2" cx="{e['cx']}" cy="{e['cy']}" rx="{e['rx'] * 1.22:.0f}" ry="{e['ry'] * 1.22:.0f}"/>
    <ellipse class="ring" cx="{e['cx']}" cy="{e['cy']}" rx="{e['rx']}" ry="{e['ry']}"/>
    {links}{pulses}</svg>
  <div class="core"><div class="core-in"><div class="halo"></div><img src="assets/img/logo.png" alt=""><div class="lbl">D11 CORE</div><div class="sub">CORE · LIB · BRIDGE</div></div></div>
  {nodes}
</div>
{text_line("line3a", COPY["line3a"], y=l3["y"], size=l3["size"], center=True, W=W, extra="font-weight:700")}
{text_line("line3b", "<em>" + COPY["line3b"] + "</em>", y=l3["y"], size=l3["size"], center=True, W=W, extra="font-weight:700")}'''

    # ---------------- S4
    parts = []
    if L["macro"]:
        m = L["macro"]
        iw, ih = img_size(m["preset"], m["img"])
        mh = m["w"] * ih / iw
        src = f'assets/ui/{m["preset"]}/{m["img"]}.png'
        parts.append(f'''<div class="macro" style="opacity:0"><div class="img-wrap" style="left:{m['x']}px;top:{m['y']}px;width:{m['w']}px;height:{mh:.0f}px">
  <div class="blur full"><img src="{src}" alt=""></div><div class="sharp full"><img src="{src}" alt=""></div></div></div>''')
    iso = L["iso"]; s = iso["size"]
    slabs = []
    for i in range(4):  # 0 = bottom
        cls = "slab core-slab" if i == 1 else "slab"
        tiles = ""
        if i == 3:
            tiles = "".join(f'<div class="tile" style="left:{a}%;top:{b}%;width:{c}%;height:{d}%"></div>' for a, b, c, d in ((10, 12, 34, 22), (52, 12, 38, 22), (10, 44, 80, 16), (10, 70, 46, 18), (62, 70, 28, 18)))
        if i == 2:
            tiles = "".join(f'<div class="tile" style="left:{a}%;top:{b}%;width:{c}%;height:{d}%;border-radius:50%"></div>' for a, b, c, d in ((14, 14, 16, 16), (42, 14, 16, 16), (70, 14, 16, 16), (14, 62, 72, 20)))
        slabs.append(f'<div class="{cls}" data-i="{i}">{tiles}</div>')
    labels = []
    for i, (nm, sub) in enumerate(ARCH):
        lvl = 3 - i
        y = iso["cy"] - (lvl - 1.5) * iso["gap"] * 0.848
        if L["alabel"].get("narrow"):
            labels.append(f'<div class="alabel" data-i="{lvl}" style="left:{L["alabel"]["x"]}px;top:{y - 30:.0f}px;opacity:0"><div><div class="nm" style="font-size:24px">{nm}</div><div class="sub" style="font-size:13px">{sub}</div></div></div>')
        else:
            labels.append(f'<div class="alabel" data-i="{lvl}" style="left:{L["alabel"]["x"]}px;top:{y - 34:.0f}px;opacity:0"><span class="tick"></span><div><div class="nm">{nm}</div><div class="sub">{sub}</div></div></div>')
    parts.append(f'''<div class="iso-wrap" style="left:{iso['cx'] - s / 2}px;top:{iso['cy'] - s / 2}px;width:{s}px;height:{s}px;opacity:0">
  <div class="iso-tilt"><div class="iso-spin">{''.join(slabs)}</div></div></div>
{''.join(labels)}''')
    l4 = L["line4a"]
    parts.append(text_line("line4a", COPY["line4a"], x=l4["x"], y=l4["y"], size=l4["size"], extra="font-weight:700"))
    if L["tokPanel"]:
        tp = L["tokPanel"]
        tpres = T["tokenPresets"]
        th = box_h("form_settings", tp["w"], tpres)
        layers = "".join(f'<div class="layer"{"" if k == 0 else HIDDEN}><img src="assets/ui/{p}/form_settings.png" alt=""></div>' for k, p in enumerate(tpres))
        parts.append(f'<div class="pl tokpanel" style="left:{tp["x"]}px;top:{tp["y"]}px;width:{tp["w"]}px;height:{th:.0f}px;opacity:0"><div class="pin"><div class="float">{layers}<div class="sheen"></div></div></div></div>')
        blocks = []
        for k, p in enumerate(tpres):
            tok = json.load(open(os.path.join(THEMES, p + ".json"), encoding="utf-8"))["tokens"]
            rows = [f'<div class="hdr">THEME · {PRESET_LABEL[p]}</div>']
            for key, kind in TOKEN_KEYS:
                v = tok.get(key)
                if kind == "color":
                    val = f'<i style="background:{v}"></i>{v}'
                elif kind == "px":
                    val = f"{v}px"
                elif kind == "ms":
                    val = f"{v}ms"
                else:
                    val = f'"{v}"'
                rows.append(f'<div class="row"><span class="k">{key}</span><span class="v">{val}</span></div>')
            blocks.append(f'<div class="blk" style="opacity:{1 if k == 0 else 0}">{"".join(rows)}</div>')
        tk = L["tokens"]
        parts.append(f'<div class="tokens" style="left:{tk["x"]}px;top:{tk["y"]}px;width:700px;height:360px;opacity:0">{"".join(blocks)}</div>')
        parts.append(f'<div class="blade bladeT" style="left:0;top:{tp["y"] - 30}px;height:{th + 60:.0f}px;z-index:20"></div>')
    for i, (comp, dx, dy, w) in enumerate(L["montage"]):
        p = ["modern", "tactical", "minimal", "classic"][i % 4]
        parts.append(f'<div class="mt" style="width:{w}px;margin-left:{dx - w / 2}px;margin-top:{dy - 60}px;opacity:0"><img src="assets/ui/{p}/{comp}.png" alt=""></div>')
    l4b = L["line4b"]
    parts.append(text_line("line4b", "<em>" + COPY["line4b"] + "</em>" if vertical else COPY["line4b"].replace("freedom.", "<em>freedom.</em>"),
                           x=None, y=l4b["y"], size=l4b["size"], center=True, W=W, extra="font-weight:700;z-index:50"))
    tcy = (l4b["yc"] if L["montage"] else l4b["y"]) + l4b["size"] * 0.62
    parts.append(f'<div class="hline cthread" style="left:{W / 2 - 450}px;width:900px;top:{tcy - 1:.0f}px;opacity:0;z-index:60"></div>')
    parts.append(f'<div class="cdot" style="position:absolute;left:{W / 2 - 7}px;top:{tcy - 7:.0f}px;width:14px;height:14px;border-radius:50%;'
                 f'background:#f2faff;box-shadow:0 0 22px 8px rgba(79,209,255,.75),0 0 80px 30px rgba(30,155,255,.25);opacity:0;z-index:61"></div>')
    s4 = '<div class="stage" style="perspective:1100px">\n' + "\n".join(parts) + "\n</div>"

    # ---------------- S5
    l5 = L["logo5"]; l5h = l5["w"] * 784 / 1042
    x5, y5 = l5["cx"] - l5["w"] / 2, l5["cy"] - l5h / 2
    wm, sl, ur = L["wordmark"], L["subline"], L["url"]
    sub_html = f'{COPY["subline"][0]}<br>{COPY["subline"][1]}' if sl.get("two") else f'{COPY["subline"][0]} {COPY["subline"][1]}'
    s5 = f'''<canvas id="fx5" class="fx"></canvas>
<div class="hline" style="left:{W / 2 - 450}px;width:900px;top:{l5['cy']}px;opacity:0"></div>
<div class="floor-glow" style="left:{l5['cx'] - 420}px;top:{y5 + l5h - 60:.0f}px;width:840px;height:200px;opacity:0"></div>
<div class="cone c5" style="left:{l5['cx'] - 560}px;top:-140px;width:1120px;height:{y5 + l5h * .6 + 140:.0f}px;opacity:0"></div>
<div class="stage" style="perspective:1400px"><div class="rig5 full" style="transform-style:preserve-3d">
  <div class="reflect" style="left:{x5:.1f}px;top:{y5 + l5h + 6:.1f}px;width:{l5['w']}px"><img src="assets/img/logo.png" alt="" style="width:100%;display:block;opacity:0" class="refimg"></div>
  <svg class="facets f5" viewBox="0 0 1042 784" style="left:{x5:.1f}px;top:{y5:.1f}px;width:{l5['w']}px;height:{l5h:.1f}px">{''.join(FACETS[:5])}</svg>
  <div class="logo logo5 reveal-logo" style="left:{x5:.1f}px;top:{y5:.1f}px;width:{l5['w']}px"><img src="assets/img/logo.png" alt="D11 Development"><div class="logo-sweep"><i></i></div></div>
</div></div>
<div class="wordmark" style="left:0;width:{W}px;top:{wm['y']}px;font-size:{wm['size']}px;letter-spacing:{wm['track']};opacity:0">{COPY["wordmark"]}</div>
<div class="subline" style="left:0;width:{W}px;top:{sl['y']}px;font-size:{sl['size']}px;line-height:1.3;opacity:0">{sub_html}</div>
<div class="url" style="left:{W / 2 - 330}px;width:660px;top:{ur['y']}px;font-size:{ur['size']}px;opacity:0">{COPY["url"]}<span class="ul"></span></div>'''

    css = open(os.path.join(CINE, "d11cine.css"), encoding="utf-8").read().replace("../img/", "assets/img/")
    a = {k: T[k] for k in ("s1", "s2", "s3", "s4", "s5")}
    html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<!-- Generated by projects/d11-brand-reveal/build.py. Edit TIMING/LAYOUT/COPY there and rebuild; one-off tweaks here are fine. -->
<script src="assets/vendor/gsap.min.js"></script>
<script src="assets/vendor/d11cine.js"></script>
<style>
{fonts_css()}
{css}
#root {{ width: {W}px; height: {H}px; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur}" data-width="{W}" data-height="{H}" data-layout-allow-overflow data-layout-allow-overlap>
  <div id="bg" data-layout-allow-occlusion class="bg clip" data-start="0" data-duration="{dur}" data-track-index="0"></div>
  <canvas id="fxdust" class="fx clip" data-start="0" data-duration="{dur}" data-track-index="1"></canvas>
  {clip("s1", *a["s1"], "scene", s1, 2)}
  {clip("s2", *a["s2"], "scene", s2, 2)}
  {clip("s3", *a["s3"], "scene", s3, 2)}
  {clip("s4", *a["s4"], "scene", s4, 2)}
  {clip("s5", *a["s5"], "scene", s5, 2)}
  <div id="vig" data-layout-allow-occlusion class="vignette clip" data-start="0" data-duration="{dur}" data-track-index="3"></div>
  <div id="grain" data-layout-allow-occlusion class="grain clip" data-start="0" data-duration="{dur}" data-track-index="4"></div>
  <div id="fadeblack" data-layout-allow-occlusion class="fade-black clip" data-start="0" data-duration="{dur}" data-track-index="5"></div>
  <audio id="score" class="clip" src="assets/audio/score.wav" data-start="0" data-duration="{dur}" data-track-index="6" data-volume="1"></audio>
</div>
<script>
window.T = {json.dumps(T)};
window.LAYOUT = {json.dumps({k: L[k] for k in ("logo1", "eco", "logo5", "iso", "line4b")})};
</script>
<script src="assets/vendor/timeline.js"></script>
</body>
</html>
'''
    with open(os.path.join(o_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)
    shutil.copy2(os.path.join(HERE, "timeline.js"), os.path.join(o_dir, "assets", "vendor", "timeline.js"))
    hj = os.path.join(o_dir, "hyperframes.json")
    if not os.path.exists(hj):
        src = os.path.join(STUDIO, "projects", "test-d11-showcase", "16x9", "hyperframes.json")
        if os.path.exists(src):
            shutil.copy2(src, hj)
    os.makedirs(os.path.join(o_dir, ".hyperframes"), exist_ok=True)
    with open(os.path.join(o_dir, ".hyperframes", "credit-limit.json"), "w") as f:
        json.dump({"credits": 0}, f)
    with open(os.path.join(o_dir, "studio.json"), "w", encoding="utf-8") as f:
        json.dump({"slug": "d11-brand-reveal", "orientation": o, "duration": dur, "bpm": T["bpm"], "brand": "d11",
                   "scenes": [{"id": k, "type": t} for k, t in (("s1", "logo"), ("s2", "media"), ("s3", "features"), ("s4", "features"), ("s5", "cta"))],
                   "cuts": [T["s2"][0], T["s3"][0], T["s4"][0], T["s5"][0]], "warnings": []}, f, indent=2)
    subprocess.run([sys.executable, os.path.join(HERE, "score.py"), o], check=True)
    print(f"built {o}: {o_dir}")


if __name__ == "__main__":
    for o in (sys.argv[1:] or ["16x9", "9x16"]):
        build(o)
