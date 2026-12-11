"""D11 Brand Reveal V2: a 36 s 16:9 commercial and an independent 15 s TikTok cut.

    py projects/d11-brand-reveal-v2/build.py            build both (assets, index.html, cues, score)
    py projects/d11-brand-reveal-v2/build.py 16x9       one composition

Layout and timing live in TIMING / the two build functions below; direction in timeline16.js / timelineTT.js
(shared helpers in v2lib.js); look in v2.css. Real UI: media/d11/ui4x (tools/capture_d11ui.py --scale 4).
Gameplay: drop clips into media/d11/gameplay/*.mp4 and rebuild; the first one runs behind the benefit rail.
"""
import glob, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(STUDIO, "tools"))
from PIL import Image  # noqa: E402
import numpy as np  # noqa: E402

UI4 = os.path.join(STUDIO, "media", "d11", "ui4x")
THEMES = os.path.join(STUDIO, "media", "d11", "ui", "presets")
CINE = os.path.join(STUDIO, "templates", "_shared", "d11cine")
BRAND = os.path.join(STUDIO, "brands", "d11")
GAMEPLAY = sorted(glob.glob(os.path.join(STUDIO, "media", "d11", "gameplay", "*.mp4")))

PRESETS = ["modern", "tactical", "minimal", "classic"]
NAME = {"modern": "MODERN", "tactical": "TACTICAL", "minimal": "MINIMAL", "classic": "CLASSIC"}
MODULES = ["D11 UI", "D11 Target", "D11 Radial", "D11 Multicharacter", "D11 Loading", "D11 Minigames"]
TOKEN_KEYS = [("color.accent", "color"), ("radius.md", "px"), ("font.heading", "str"), ("shape.panel", "str"), ("motion.duration", "ms")]
GEM_SVG = ('<svg class="gem" viewBox="0 0 26 22"><path d="M6 1h14l5 6-12 14L1 7z" fill="rgba(30,155,255,.25)" stroke="#4fd1ff" stroke-width="1.4"/>'
           '<path d="M1 7h24M9 1l4 20M17 1l-4 20" stroke="rgba(160,220,255,.55)" stroke-width="1"/></svg>')
FACETS = ['<path d="M215 3 L828 3 L1039 222 L521 781 L3 222 Z"/>', '<path d="M3 222 L1039 222"/>',
          '<path d="M215 3 L300 222 L521 781"/>', '<path d="M828 3 L742 222 L521 781"/>', '<path d="M521 3 L521 200"/>',
          '<path class="thin" d="M300 222 L521 3 L742 222"/>', '<circle class="thin" cx="521" cy="392" r="470"/>']
HIDDEN = ' style="opacity:0"'
LOGO_AR = 784 / 1042

TIMING = {
    "16x9": {
        "W": 1920, "H": 1080, "dur": 36.0, "bpm": 120,
        "s1": [0, 4.2], "partStart": 0.12, "facetsAt": 0.7, "lock": 1.6, "line1": [1.85, 3.3], "push": [3.35, 4.15],
        "s2": [3.7, 12.4], "presets": PRESETS, "morphs": [6.0, 7.6, 9.2], "sweep": 0.62,
        "s2a": 4.15, "s2b": 4.55, "s2out": 5.75, "whip": [11.75, 12.4],
        "s3": [11.9, 20.4], "beats": [12.2, 14.2, 16.2, 18.2], "move": 0.62, "b4morph": 18.95, "crane": [19.75, 20.45],
        "s4": [19.9, 27.4], "appear0": 20.5, "step": 0.2, "alone": [22.6, 24.2], "together": [24.3, 26.5],
        "pulses": [24.8, 25.3, 25.8], "dive": [26.75, 27.4],
        "s5": [27.0, 30.0], "s5a": 27.25, "s5b": 28.2, "collapse": 29.15, "point": 29.5, "stretch": [29.55, 30.0],
        "s6": [30.0, 36.0], "breath": 0.25, "reveal": 31.0, "sub": 31.6, "cta": 32.15, "btn": 32.75, "fw": 33.3, "fadeOut": 35.35,
    },
    "9x16": {
        "W": 1080, "H": 1920, "dur": 15.0, "bpm": 120,
        "s2": [0, 4.65], "presets": ["modern", "tactical", "minimal", "classic", "modern", "tactical"],
        "morphs": [0.2, 0.44, 0.68, 2.7, 3.7], "sweeps": [0.2, 0.2, 0.2, 0.45, 0.45],
        "hookA": 0.04, "hookB": 0.5, "hookOut": 1.25, "s2a": 1.45, "s2b": 1.8, "s2out": 3.95, "whip": [4.2, 4.65],
        "s3": [4.4, 9.45], "beats": [4.6, 6.2, 7.8], "move": 0.5, "crane": [9.1, 9.45],
        "s4": [9.2, 12.0], "appear0": 9.45, "step": 0.12, "line": 9.5, "pulses": [10.75, 11.15], "dive": [11.55, 12.0],
        "s6": [11.8, 15.0], "reveal": 12.2, "cta": 12.75, "btn": 13.2, "fw": 13.6, "fadeOut": 14.55,
    },
}

USED = set()


# ---------------------------------------------------------------- helpers
def isize(comp, preset="modern"):
    with Image.open(os.path.join(UI4, preset, comp + ".png")) as im:
        return im.size


def hfor(comp, w, presets=("modern",)):
    return max(w * isize(comp, p)[1] / isize(comp, p)[0] for p in set(presets))


def accent(p):
    return json.load(open(os.path.join(THEMES, p + ".json"), encoding="utf-8"))["tokens"]["color.accent"]


def rgba(hex_, a):
    h = hex_.lstrip("#")
    return f"rgba({int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)},{a})"


def kt(id_, text, x=0, y=0, size=80, center=False, W=1920, extra="", cls=""):
    """Kinetic line: each word sits in a mask (.w) so it can rise in / out. *word* = accent colour, \\n = new line."""
    lines = []
    for line in text.replace("|", "\n").split("\n"):
        ws = []
        for w in line.split(" "):
            em = w.startswith("*")
            w = w.strip("*")
            ws.append(f'<span class="w"><span class="wi{" em" if em else ""}">{w}</span></span>')
        lines.append(" ".join(ws))
    pos = f"left:0;width:{W}px;text-align:center;" if center else f"left:{x}px;"
    return f'<div id="{id_}" class="kt {cls}" style="{pos}top:{y}px;font-size:{size}px;{extra}">{"<br>".join(lines)}</div>'


def plane(comp, x, y, w, z, presets, cls="", i=0, rot=""):
    for p in set(presets):
        USED.add((p, comp))
    h = hfor(comp, w, presets)
    layers = "".join(f'<div class="layer"{"" if k == 0 else HIDDEN}><img src="assets/ui/{p}/{comp}.png" alt=""></div>' for k, p in enumerate(presets))
    return (f'<div class="pl {cls}" style="left:{x}px;top:{y}px;width:{w}px;height:{h:.0f}px;transform:translateZ({z}px){rot}">'
            f'<div class="pin"><div class="float" data-i="{i}">{layers}<div class="sheen"></div></div></div></div>')


def img(comp, x, y, w, preset="modern", cls="", style=""):
    USED.add((preset, comp))
    return f'<img class="ui {cls}" src="assets/ui/{preset}/{comp}.png" alt="" style="left:{x}px;top:{y}px;width:{w}px;{style}">'


def tint_plane(W, H, presets, cx="62%", cy="48%"):
    layers = "".join(f'<div class="layer"{"" if k == 0 else HIDDEN}><div class="tint-in" style="background:radial-gradient(ellipse 75% 70% at {cx} {cy},'
                     f'{rgba(accent(p), .34)},{rgba(accent(p), .08)} 45%,transparent 72%)"></div></div>' for k, p in enumerate(presets))
    return f'<div class="pl tintpl" style="left:0;top:0;width:{W}px;height:{H}px"><div class="pin"><div class="float">{layers}</div></div></div>'


def name_plane(x, y, w, h, size, presets):
    layers = "".join(f'<div class="layer"{"" if k == 0 else HIDDEN}><div class="bigname-in" style="font-size:{size}px;-webkit-text-stroke-color:{rgba(accent(p), .55)}">'
                     f'{NAME[p]}</div></div>' for k, p in enumerate(presets))
    return f'<div class="pl bigname" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;opacity:0"><div class="pin"><div class="float">{layers}</div></div></div>'


def token_blocks(presets, size=26):
    out = []
    for k, p in enumerate(presets):
        tok = json.load(open(os.path.join(THEMES, p + ".json"), encoding="utf-8"))["tokens"]
        rows = [f'<div class="hdr">THEME · D11 {NAME[p]}</div>']
        for key, kind in TOKEN_KEYS:
            v = tok.get(key)
            val = (f'<i style="background:{v}"></i>{v}' if kind == "color" else f"{v}px" if kind == "px" else f"{v}ms" if kind == "ms" else f'"{v}"')
            rows.append(f'<div class="row"><span class="k">{key}</span><span class="v">{val}</span></div>')
        out.append(f'<div class="blk" style="opacity:{1 if k == 0 else 0};font-size:{size}px">{"".join(rows)}</div>')
    return "".join(out)


def logo_block(cls, cx, cy, w, mask=False):
    h = w * LOGO_AR
    return (f'<div class="logo {cls}{" reveal-logo" if mask else ""}" style="left:{cx - w / 2:.1f}px;top:{cy - h / 2:.1f}px;width:{w}px">'
            f'<img src="assets/img/logo.png" alt="D11 Development"><div class="logo-sweep"><i></i></div></div>')


def facets(cls, cx, cy, w, n=None):
    h = w * LOGO_AR
    return f'<svg class="facets {cls}" viewBox="0 0 1042 784" style="left:{cx - w / 2:.1f}px;top:{cy - h / 2:.1f}px;width:{w}px;height:{h:.1f}px">{"".join(FACETS[:n])}</svg>'


def eco_nodes(e):
    nodes = "".join(f'<div class="node"><div class="card">{GEM_SVG}<span class="nm">{m}</span><span class="badge-soon">SOON</span></div></div>' for m in MODULES)
    links = "".join(f'<line class="link" x1="{e["cx"]}" y1="{e["cy"]}" x2="{e["cx"]}" y2="{e["cy"]}"/>' for _ in MODULES)
    pulses = "".join(f'<circle class="pulse" r="6" cx="{e["cx"]}" cy="{e["cy"]}"/>' for _ in MODULES)
    return nodes, links, pulses


def term_card(x, y, w, h, size):
    rows = [("muted", "&gt; ensure d11_core"), ("ok", "✓ Database tables created"), ("ok", "✓ Items registered"), ("go", "✓ Ready")]
    r = "".join(f'<div class="tl {c}">{t}</div>' for c, t in rows)
    return (f'<div class="term" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;font-size:{size}px">'
            f'<div class="bar"><i></i><i></i><i></i><span>server console · first start</span></div><div class="tbody">{r}</div></div>')


def fw_graphic(chips, hub, size, logw, logline_y, vertical=False):
    """Qbox / QBCore / ESX chips wired into D11 Core. chips: [(x, y, w, h)], hub: (cx, cy)."""
    names = ["Qbox", "QBCore", "ESX"]
    hx, hy = hub
    cs = "".join(f'<div class="fwchip" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;font-size:{size}px">{n}</div>' for (x, y, w, h), n in zip(chips, names))
    paths = []
    for (x, y, w, h) in chips:
        sx, sy = (x + w / 2, y + h) if vertical else (x + w, y + h / 2)
        mx = (sx + hx) / 2
        d = f"M{sx:.0f} {sy:.0f} C{sx:.0f} {(sy + hy) / 2:.0f} {hx:.0f} {(sy + hy) / 2:.0f} {hx:.0f} {hy - logw * .3:.0f}" if vertical else \
            f"M{sx:.0f} {sy:.0f} C{mx:.0f} {sy:.0f} {mx:.0f} {hy:.0f} {hx - logw * .42:.0f} {hy:.0f}"
        paths.append(f'<path class="fwl" d="{d}"/>')
    lh = logw * LOGO_AR
    hubh = (f'<div class="fwhub" style="left:{hx - logw / 2:.0f}px;top:{hy - lh / 2:.0f}px;width:{logw}px"><img src="assets/img/logo.png" alt="">'
            f'<div class="lbl">D11 CORE</div></div>')
    log = f'<div class="logline" style="left:{hx - 400:.0f}px;width:800px;top:{logline_y}px">[d11_core] framework: <b>qbx</b> (auto)</div>'
    return f'<svg class="fwsvg">{"".join(paths)}</svg>{cs}{hubh}{log}'


# ---------------------------------------------------------------- 16:9
def build_16(T):
    W, H = T["W"], T["H"]
    P = T["presets"]
    sec = {}
    # S1 · logo forms, camera pushes through the gem
    sec["s1"] = f'''<canvas id="fx1" class="fx"></canvas>
<div class="cam1 full">
  <div class="cone" style="left:440px;top:-120px;width:1040px;height:560px;opacity:0"></div>
  {facets("f1", 960, 430, 560)}
  {logo_block("logo1", 960, 430, 560)}
</div>
{kt("line1", "A new standard is *coming.*", y=760, size=50, center=True, W=W, extra="font-weight:500;letter-spacing:.01em")}'''

    # S2 · real UI in deep 3D, close-ups, dramatic theme changes
    planes = [("meters", 160, 60, 980, -760, "bgp"), ("table", 60, 640, 540, -420, "bgp"), ("menu", 1520, 760, 380, -520, "bgp"),
              ("form_settings", 1020, 110, 560, 0, ""), ("dialog", 560, 720, 640, 90, ""), ("slots", 1470, 470, 470, 190, ""),
              ("toast_success", 1150, 0, 600, 330, "fgp")]
    ph = "\n".join(plane(c, x, y, w, z, P, cls, i) for i, (c, x, y, w, z, cls) in enumerate(planes))
    chips = "".join(f'<span class="cl" style="opacity:{1 if k == 0 else 0}">D11 {NAME[p]}</span>' for k, p in enumerate(P))
    sec["s2"] = f'''{tint_plane(W, H, P)}
{name_plane(40, 700, 1840, 330, 300, P)}
<div class="stage" style="perspective:1500px;perspective-origin:50% 45%"><div class="rig">
{ph}
</div></div>
<div class="scrim-l" style="width:1100px;opacity:0"></div>
{kt("s2a", "Your server.", x=140, y=320, size=110, extra="font-weight:700")}
{kt("s2b", "Your *identity.*", x=140, y=448, size=110, extra="font-weight:700")}
<div class="blade" style="left:0"></div>
<div class="flash full"></div>
<div class="chip big" style="left:140px;top:972px;opacity:0">THEME <b>{chips}</b></div>'''

    # S3 · benefit rail
    panels = []
    copy3 = [("01 / 04", "Configure\n*in-game.*", "Every option lives in an in-game panel.<br>Changes save live. No config files."),
             ("02 / 04", "Installs\n*itself.*", "Tables and items are created on first start.<br>Drop it in, ensure it, play."),
             ("03 / 04", "Qbox. QBCore.\n*ESX.*", "Native support for all three.<br>D11 Core detects your framework."),
             ("04 / 04", "One theme.\n*Every component.*", "Every component reads design tokens.<br>Change the theme once, the whole UI follows.")]
    ui3 = [
        f'{img("form_settings", 1150, 70, 560, cls="b1a")}{img("toast_success", 930, 800, 640, cls="b1b")}',
        term_card(1010, 210, 860, 520, 40),
        fw_graphic([(960, 270, 290, 96), (960, 450, 290, 96), (960, 630, 290, 96)], (1600, 470), 40, 300, 700),
        f'''<div class="b4ui">{plane("dialog", 1040, 120, 840, 0, ["modern", "tactical"], "b4p", 0)}{plane("slots", 1040, 470, 460, 0, ["modern", "tactical"], "b4p", 1)}
<div class="tokens" style="left:1540px;top:500px;width:420px;height:320px">{token_blocks(["modern", "tactical"], 23)}</div>
<div class="blade bladeB" style="left:0;top:90px;height:720px"></div></div>''',
    ]
    for i, ((num, head, sub), ui) in enumerate(zip(copy3, ui3)):
        panels.append(f'''<div class="bpanel" data-i="{i}" style="left:{i * W}px;width:{W}px;height:{H}px">
  <div class="bui">{ui}</div>
  <div class="btxt"><div class="bnum">{num}</div>{kt(f"b{i}h", head, x=0, y=60, size=88, extra="font-weight:700;line-height:1.04")}
  <div class="bsub" style="top:300px">{sub}</div></div>
</div>''')
    gp = ""
    if GAMEPLAY:
        gp = '<div class="gpwrap full"><div class="gpshade full"></div></div>'
    sec["s3"] = f'''{gp}<div class="stage3"><div class="rail" style="width:{W * 4}px">
{chr(10).join(panels)}
</div></div>'''

    # S4 · ecosystem from above
    e = {"cx": 960, "cy": 610, "rx": 620, "ry": 245}
    nodes, links, pulses = eco_nodes(e)
    sec["s4"] = f'''<div class="stage" style="perspective:1600px;perspective-origin:50% 40%"><div class="ecocam full">
  <div class="eco v2">
    <svg><defs><linearGradient id="linkGrad" x1="0" x2="1"><stop offset="0" stop-color="#4fd1ff" stop-opacity=".95"/><stop offset="1" stop-color="#1e9bff" stop-opacity=".35"/></linearGradient></defs>
      <ellipse class="ring2" cx="{e['cx']}" cy="{e['cy']}" rx="{e['rx'] * 1.25:.0f}" ry="{e['ry'] * 1.25:.0f}"/>
      <ellipse class="ring" cx="{e['cx']}" cy="{e['cy']}" rx="{e['rx']}" ry="{e['ry']}"/>
      {links}{pulses}</svg>
    <div class="core"><div class="core-in"><div class="halo"></div><img src="assets/img/logo.png" alt=""><div class="lbl">D11 CORE</div><div class="sub">CORE · LIB · BRIDGE</div></div></div>
    {nodes}
  </div>
</div></div>
{kt("s4a", "Standalone by *design.*", y=84, size=78, center=True, W=W, extra="font-weight:700")}
{kt("s4b", "Better *together.*", y=84, size=78, center=True, W=W, extra="font-weight:700")}'''

    # S5 · UI tunnel, line collapses into the thread
    tun = ["dialog", "slots", "menu", "toast_info", "meters", "table", "form_settings", "progress", "textui", "toast_warning", "state_error", "progress_seg", "form_text", "toast_success"]
    items = []
    for i, c in enumerate(tun):
        a = i * 2.39996
        r = 560 + (i % 3) * 100
        w = 520 + (i % 4) * 70
        p = PRESETS[i % 4]
        USED.add((p, c))
        items.append(f'<div class="tn" style="left:{960 + np.cos(a) * r * 1.3 - w / 2:.0f}px;top:{540 + np.sin(a) * r * .72 - 120:.0f}px;width:{w}px;opacity:0">'
                     f'<img src="assets/ui/{p}/{c}.png" alt=""></div>')
    tcy = 470 + 92 * 0.62
    sec["s5"] = f'''<div class="stage" style="perspective:900px"><div class="tunnel full">{"".join(items)}</div></div>
<div class="scrim-c full"></div>
{kt("s5a", "Built for *performance.*", y=470, size=92, center=True, W=W, extra="font-weight:700")}
{kt("s5b", "Designed for *freedom.*", y=470, size=92, center=True, W=W, extra="font-weight:700;z-index:50")}
<div class="hline cthread" style="left:{W / 2 - 450}px;width:900px;top:{tcy - 1:.0f}px;opacity:0;z-index:60"></div>
<div class="cdot" style="left:{W / 2 - 7}px;top:{tcy - 7:.0f}px"></div>'''

    # S6 · reveal + CTA
    l5 = {"cx": 960, "cy": 318, "w": 470}
    lh = l5["w"] * LOGO_AR
    sec["s6"] = f'''<canvas id="fx5" class="fx"></canvas>
<div class="hline h6" style="left:{W / 2 - 450}px;width:900px;top:{l5['cy']}px;opacity:0"></div>
<div class="floor-glow" style="left:{l5['cx'] - 420}px;top:{l5['cy'] + lh / 2 - 70:.0f}px;width:840px;height:180px;opacity:0"></div>
<div class="cone c5" style="left:{l5['cx'] - 540}px;top:-140px;width:1080px;height:{l5['cy'] + lh * .2 + 140:.0f}px;opacity:0"></div>
<div class="stage" style="perspective:1400px"><div class="rig5 full">
  {facets("f5", l5["cx"], l5["cy"], l5["w"], 5)}
  {logo_block("logo5", l5["cx"], l5["cy"], l5["w"], mask=True)}
</div></div>
<div class="wordmark" style="left:0;width:{W}px;top:540px;font-size:66px;letter-spacing:.2em;opacity:0">D11 DEVELOPMENT</div>
<div class="subline" style="left:0;width:{W}px;top:636px;font-size:28px;opacity:0">The next generation of FiveM development.</div>
{kt("ctal", "D11 Essentials. *Free, forever.*", y=708, size=50, center=True, W=W, extra="font-weight:700")}
<div class="cta" style="left:{W / 2 - 380}px;top:806px;width:760px;height:100px;font-size:31px;opacity:0"><span>VISIT D11DEVELOPMENT.COM</span><b>→</b><i class="cta-sheen"></i></div>
<div class="fwrow" style="left:0;width:{W}px;top:950px;font-size:20px;opacity:0">QBOX · QBCORE · ESX</div>'''
    layout = {"logo1": {"cx": 960, "cy": 430, "w": 560}, "eco": e, "logo5": l5, "tcy": tcy}
    return sec, layout


# ---------------------------------------------------------------- 9:16 (independent composition)
def build_tt(T):
    W, H = T["W"], T["H"]
    P = T["presets"]
    sec = {}
    planes = [("menu", 640, 220, 360, -620, "bgp"), ("form_settings", 150, 600, 780, 0, ""), ("slots", 540, 1230, 560, 200, ""),
              ("toast_success", 40, 1560, 780, 300, "fgp")]
    ph = "\n".join(plane(c, x, y, w, z, P, cls, i) for i, (c, x, y, w, z, cls) in enumerate(planes))
    chips = "".join(f'<span class="cl" style="opacity:{1 if k == 0 else 0}">D11 {NAME[p]}</span>' for k, p in enumerate(P))
    sec["s2"] = f'''{tint_plane(W, H, P, cx="50%", cy="58%")}
{name_plane(0, 1330, W, 260, 196, P)}
<div class="stage" style="perspective:1400px;perspective-origin:50% 55%"><div class="rig">
{ph}
</div></div>
<div class="scrim-t" style="height:760px;opacity:0"></div>
{kt("hookA", "ONE UI.", y=290, size=156, center=True, W=W, extra="font-weight:800;letter-spacing:-.02em")}
{kt("hookB", "EVERY *STYLE.*", y=470, size=104, center=True, W=W, extra="font-weight:800;letter-spacing:-.01em")}
{kt("s2a", "Your server.", y=300, size=96, center=True, W=W, extra="font-weight:700")}
{kt("s2b", "Your *identity.*", y=420, size=96, center=True, W=W, extra="font-weight:700")}
<div class="blade" style="left:0"></div>
<div class="flash full"></div>
<div class="chip big" style="left:140px;top:1150px;opacity:0">THEME <b>{chips}</b></div>'''

    copy3 = [("01", "Configure\n*in-game.*", "Every option in an in-game panel.<br>Saves live. No config files."),
             ("02", "Installs\n*itself.*", "Tables and items are created<br>on first start."),
             ("03", "Qbox. QBCore.\n*ESX.*", "Native support for all three.<br>Your framework is detected.")]
    ui3 = [
        f'{img("form_settings", 150, 720, 800, cls="b1a")}{img("toast_success", 110, 1230, 860, cls="b1b")}',
        term_card(120, 760, 840, 560, 44),
        fw_graphic([(140, 770, 225, 110), (393, 770, 225, 110), (646, 770, 225, 110)], (540, 1090), 42, 340, 1290, vertical=True),
    ]
    panels = []
    for i, ((num, head, sub), ui) in enumerate(zip(copy3, ui3)):
        panels.append(f'''<div class="bpanel" data-i="{i}" style="top:{i * H}px;left:0;width:{W}px;height:{H}px">
  <div class="bui">{ui}</div>
  <div class="btxt tt"><div class="bnum">{num}</div>{kt(f"b{i}h", head, x=0, y=46, size=100, extra="font-weight:800;line-height:1.02")}
  <div class="bsub" style="top:274px">{sub}</div></div>
</div>''')
    gp = '<div class="gpwrap full"><div class="gpshade full"></div></div>' if GAMEPLAY else ""
    sec["s3"] = f'''{gp}<div class="stage3"><div class="rail" style="height:{H * 3}px;width:{W}px">
{chr(10).join(panels)}
</div></div>'''

    # ecosystem: core + modules cascade (2 columns)
    cards = []
    for i, m in enumerate(MODULES):
        cx, cy = (140 if i % 2 == 0 else 513), 900 + (i // 2) * 118
        cards.append(f'<div class="mcard" data-i="{i}" style="left:{cx}px;top:{cy}px;width:352px"><div class="card">{GEM_SVG}<span class="nm">{m.replace("D11 ", "")}</span><span class="badge-soon">SOON</span></div></div>')
    hub = (540, 700)
    def mpath(i):
        tx, ty = (316 if i % 2 == 0 else 689), 900 + (i // 2) * 118 + 40
        return f'<path class="mline" d="M{hub[0]} {hub[1] + 110} C{hub[0]} {hub[1] + 170} {tx} {hub[1] + 150} {tx} {ty}"/>'
    lines = "".join(mpath(i) for i in range(6))
    lw = 300
    sec["s4"] = f'''<div class="stage" style="perspective:1300px"><div class="ecocam full">
<svg class="msvg">{lines}</svg>
<div class="core tt" style="left:{hub[0] - lw / 2}px;top:{hub[1] - lw * LOGO_AR / 2 - 20:.0f}px;width:{lw}px"><div class="halo"></div><img src="assets/img/logo.png" alt=""><div class="lbl">D11 CORE</div></div>
{"".join(cards)}
</div></div>
{kt("s4b", "Better|*together.*", y=290, size=104, center=True, W=W, extra="font-weight:800;line-height:1.02")}'''

    l5 = {"cx": 540, "cy": 520, "w": 380}
    lh = l5["w"] * LOGO_AR
    sec["s6"] = f'''<canvas id="fx5" class="fx"></canvas>
<div class="floor-glow" style="left:{l5['cx'] - 340}px;top:{l5['cy'] + lh / 2 - 60:.0f}px;width:680px;height:160px;opacity:0"></div>
<div class="cone c5" style="left:{l5['cx'] - 430}px;top:-100px;width:860px;height:{l5['cy'] + 100:.0f}px;opacity:0"></div>
<div class="stage" style="perspective:1400px"><div class="rig5 full">
  {facets("f5", l5["cx"], l5["cy"], l5["w"], 5)}
  {logo_block("logo5", l5["cx"], l5["cy"], l5["w"], mask=True)}
</div></div>
<div class="wordmark" style="left:0;width:{W}px;top:716px;font-size:54px;letter-spacing:.1em;opacity:0">D11 DEVELOPMENT</div>
{kt("ctal", "D11 Essentials.|*Free, forever.*", y=826, size=66, center=True, W=W, extra="font-weight:800;line-height:1.08")}
<div class="cta" style="left:{W / 2 - 360}px;top:1032px;width:720px;height:100px;font-size:31px;opacity:0"><span>D11DEVELOPMENT.COM</span><b>→</b><i class="cta-sheen"></i></div>
<div class="fwrow" style="left:0;width:{W}px;top:1170px;font-size:22px;opacity:0">QBOX · QBCORE · ESX</div>'''
    layout = {"eco": {"hub": hub}, "logo5": l5}
    return sec, layout


# ---------------------------------------------------------------- page
def copy_assets(o_dir):
    a = os.path.join(o_dir, "assets")
    for sub in ("fonts", "img", "ui", "vendor", "audio", "media"):
        os.makedirs(os.path.join(a, sub), exist_ok=True)
    for f in os.listdir(os.path.join(BRAND, "fonts")):
        if f.endswith(".woff2") or f.startswith("OFL"):
            shutil.copy2(os.path.join(BRAND, "fonts", f), os.path.join(a, "fonts", f))
    shutil.copy2(os.path.join(BRAND, "logo", "d11_logo.png"), os.path.join(a, "img", "logo.png"))
    shutil.copy2(os.path.join(STUDIO, "templates", "_shared", "gsap.min.js"), os.path.join(a, "vendor", "gsap.min.js"))
    shutil.copy2(os.path.join(CINE, "d11cine.js"), os.path.join(a, "vendor", "d11cine.js"))
    for f in ("v2lib.js", "timeline16.js", "timelineTT.js"):
        shutil.copy2(os.path.join(HERE, f), os.path.join(a, "vendor", f))
    rng = np.random.default_rng(42)
    Image.fromarray(rng.normal(128, 46, (256, 256)).clip(0, 255).astype("uint8"), "L").save(os.path.join(a, "img", "noise.png"))
    for p, c in USED:
        os.makedirs(os.path.join(a, "ui", p), exist_ok=True)
        shutil.copy2(os.path.join(UI4, p, c + ".png"), os.path.join(a, "ui", p, c + ".png"))
    if GAMEPLAY:
        shutil.copy2(GAMEPLAY[0], os.path.join(a, "media", "gameplay.mp4"))


def fonts_css():
    return "\n".join(l.replace("assets/brand/fonts/", "assets/fonts/").rstrip() for l in open(os.path.join(BRAND, "brand.css"), encoding="utf-8") if l.startswith("@font-face"))


def cues(o, T):
    """Sound cues the score is built from, in seconds."""
    if o == "16x9":
        return {
            "sections": [[0, T["lock"], 0], [T["lock"], T["s2"][0] + .3, 1], [T["s2"][0] + .3, T["s3"][0] + .3, 2], [T["s3"][0] + .3, T["s4"][0] + .5, 3],
                         [T["s4"][0] + .5, T["together"][0], 1], [T["together"][0], T["s5"][0], 2], [T["s5"][0], T["s6"][0], 3], [T["s6"][0], T["dur"], 0]],
            "risers": [[T["lock"], 1.4, .5], [T["s2"][0] + .35, .9, .4], [T["s3"][0] + .3, .7, .35], [T["s4"][0] + .5, .8, .35], [T["s6"][0], 1.2, .3], [T["reveal"], T["reveal"] - T["s6"][0] - .05, .5]],
            "hits": [[T["lock"], 1.0, 1], [T["s2"][0] + .35, .6, 0]] + [[m, .45, 0] for m in T["morphs"]] + [[b, .4, 0] for b in T["beats"]]
                    + [[T["s4"][0] + .5, .55, 0], [T["together"][0], .5, 0], [T["s5"][0], .55, 0], [T["s6"][0], .35, 0], [T["reveal"], 1.0, 1]],
            "subs": [T["lock"], T["s2"][0] + .35, T["s4"][0] + .5, T["s6"][0], T["reveal"]],
            "whoosh": [[T["push"][0] + .3, .8, .5], [T["whip"][0] + .25, .6, .5], [T["crane"][0] + .3, .7, .45], [T["dive"][0] + .3, .65, .5]]
                      + [[b - .1, .55, .3] for b in T["beats"][1:]] + [[m + .3, .6, .3] for m in T["morphs"]] + [[T["s5"][0] + .4 + i * .45, .5, .2] for i in range(5)],
            "suck": [T["collapse"], T["point"] - T["collapse"] + .1, .55], "shimmer": T["stretch"],
            "ticks": [[T["s2a"], 2600, .1], [T["s2b"], 2800, .1]] + [[b + .1, 2400, .12] for b in T["beats"]] + [[T["b4morph"] + .25, 2800, .12]]
                     + [[T["appear0"] + i * T["step"], 1800 + i * 220, .1] for i in range(6)] + [[T["btn"] + .1, 2200, .14]],
            "glints": [T["lock"] + .04, T["point"], T["reveal"] + .08, T["sub"], T["btn"] + .3] + T["pulses"],
            "braam": T["reveal"],
        }
    return {
        "sections": [[0, 1.25, 3], [1.25, T["s3"][0] + .2, 2], [T["s3"][0] + .2, T["s4"][0] + .25, 3], [T["s4"][0] + .25, T["s6"][0], 2], [T["s6"][0], T["dur"], 0]],
        "risers": [[T["s3"][0] + .2, .5, .3], [T["s4"][0] + .25, .5, .3], [T["reveal"], .6, .45]],
        "hits": [[0.02, 1.0, 1]] + [[m, .5 if m < 1 else .45, 0] for m in T["morphs"]] + [[T["hookB"], .7, 0], [T["s2a"], .4, 0]] + [[b, .45, 0] for b in T["beats"]]
                + [[T["s4"][0] + .25, .5, 0], [T["reveal"], 1.0, 1]],
        "subs": [0.02, T["s4"][0] + .25, T["reveal"]],
        "whoosh": [[T["whip"][0] + .2, .5, .5], [T["crane"][0] + .2, .5, .45], [T["dive"][0] + .25, .5, .5]] + [[b - .1, .45, .3] for b in T["beats"][1:]] + [[m + .25, .45, .25] for m in T["morphs"][3:]],
        "ticks": [[T["appear0"] + i * T["step"], 1800 + i * 220, .1] for i in range(6)] + [[b + .1, 2400, .12] for b in T["beats"]] + [[T["btn"] + .1, 2200, .14]],
        "glints": [T["reveal"] + .08, T["btn"] + .3] + T["pulses"],
        "braam": T["reveal"],
    }


def build(o):
    global USED
    USED = set()
    T = TIMING[o]
    W, H, dur = T["W"], T["H"], T["dur"]
    sec, layout = (build_16 if o == "16x9" else build_tt)(T)
    o_dir = os.path.join(HERE, o)
    os.makedirs(o_dir, exist_ok=True)
    copy_assets(o_dir)
    css = open(os.path.join(CINE, "d11cine.css"), encoding="utf-8").read().replace("../img/", "assets/img/")
    css += "\n" + open(os.path.join(HERE, "v2.css"), encoding="utf-8").read()
    order = [k for k in ("s1", "s2", "s3", "s4", "s5", "s6") if k in sec]
    clips = []
    for i, k in enumerate(order):
        a, b = T[k]
        clips.append(f'<div id="{k}" class="scene clip" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="{2 + i % 2}">\n{sec[k]}\n</div>')
    gp = ""
    if GAMEPLAY:
        a, b = T["s3"]
        gp = f'<video id="gp" class="clip gpvid" src="assets/media/gameplay.mp4" muted playsinline data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="8" data-volume="0"></video>'
    html = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<!-- Generated by projects/d11-brand-reveal-v2/build.py. Edit there and rebuild. -->
<script src="assets/vendor/gsap.min.js"></script>
<script src="assets/vendor/d11cine.js"></script>
<script src="assets/vendor/v2lib.js"></script>
<style>
{fonts_css()}
{css}
#root {{ width: {W}px; height: {H}px; }}
</style>
</head>
<body>
<div id="root" class="{'v' if H > W else 'h'}" data-composition-id="main" data-start="0" data-duration="{dur}" data-width="{W}" data-height="{H}" data-layout-allow-overflow data-layout-allow-overlap>
  <div id="bg" data-layout-allow-occlusion class="bg clip" data-start="0" data-duration="{dur}" data-track-index="0"></div>
  <div id="floor" data-layout-allow-occlusion class="floor clip" data-start="0" data-duration="{dur}" data-track-index="1"><div class="grid"></div></div>
  <canvas id="fxdust" class="fx clip" data-start="0" data-duration="{dur}" data-track-index="7"></canvas>
  {gp}
  {chr(10).join(clips)}
  <div id="wash" data-layout-allow-occlusion class="wash clip" data-start="0" data-duration="{dur}" data-track-index="9"></div>
  <div id="vig" data-layout-allow-occlusion class="vignette clip" data-start="0" data-duration="{dur}" data-track-index="10"></div>
  <div id="grain" data-layout-allow-occlusion class="grain clip" data-start="0" data-duration="{dur}" data-track-index="11"></div>
  <div id="fadeblack" data-layout-allow-occlusion class="fade-black clip" data-start="0" data-duration="{dur}" data-track-index="12"></div>
  <audio id="score" class="clip" src="assets/audio/score.wav" data-start="0" data-duration="{dur}" data-track-index="13" data-volume="1"></audio>
</div>
<script>
window.T = {json.dumps(T)};
window.LAYOUT = {json.dumps(layout)};
</script>
<script src="assets/vendor/{'timeline16.js' if o == '16x9' else 'timelineTT.js'}"></script>
</body>
</html>
'''
    with open(os.path.join(o_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)
    hj = os.path.join(o_dir, "hyperframes.json")
    if not os.path.exists(hj):
        shutil.copy2(os.path.join(STUDIO, "projects", "d11-brand-reveal", "16x9", "hyperframes.json"), hj)
    os.makedirs(os.path.join(o_dir, ".hyperframes"), exist_ok=True)
    json.dump({"credits": 0}, open(os.path.join(o_dir, ".hyperframes", "credit-limit.json"), "w"))
    cuts = [T[k][0] for k in order[1:]]
    json.dump({"slug": "d11-brand-reveal-v2", "orientation": o, "duration": dur, "bpm": T["bpm"], "brand": "d11",
               "scenes": [{"id": k, "type": "scene"} for k in order], "cuts": cuts, "warnings": []},
              open(os.path.join(o_dir, "studio.json"), "w", encoding="utf-8"), indent=2)
    json.dump(cues(o, T), open(os.path.join(o_dir, "cues.json"), "w"), indent=1)
    subprocess.run([sys.executable, os.path.join(HERE, "score.py"), o], check=True)
    print(f"built {o}: {o_dir}")


if __name__ == "__main__":
    for o in (sys.argv[1:] or ["16x9", "9x16"]):
        build(o)
