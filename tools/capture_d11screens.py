"""Capture full d11_ui screens (HUD, chat, ESC menu, notifications, HUD settings) from the
browser demo modes built into d11_ui/web, per theme preset. Transparent 1920x1080 PNGs at 2x.

    py tools/capture_d11screens.py [--src <d11_ui folder>] [--presets modern,tactical] [--out media/d11/screens]
"""
import argparse, json, pathlib, sys

from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from capture_d11ui import DEFAULT_SRC, ROOT, resolve, serve  # noqa: E402

# name -> query string for web/index.html (each demo is a real d11_ui module with demo data)
SCREENS = {
    "hud": "",
    "hud_vitals_rings": "vitals=rings&speedo=classic",
    "hud_settings": "settings=1",
    "chat": "demo=chat",
    "pause": "demo=pause",
    "interface": "demo=interface",
}
# single windows, captured alone (everything else hidden): name -> (query, selector)
WINDOWS = {
    "w_pause": ("demo=pause", ".ui-pause .up-frame"),
    "w_settings": ("settings=1", ".hud-settings .hs"),
}

# single HUD parts cut out of the full screens: name -> (screen, CSS px box); saved as c_<name>.png
CROPS = {
    "speedo": ("hud", (1460, 770, 1915, 1080)),
    "vitals": ("hud", (270, 940, 925, 1075)),
    "idcards": ("hud", (1495, 10, 1915, 258)),
    "compass": ("hud", (880, 5, 1075, 145)),
    "weapon": ("hud", (1725, 365, 1912, 502)),
    "chat": ("chat", (0, 48, 610, 290)),
}


def crop_parts(out, scale):
    for name, (src, box) in CROPS.items():
        im = Image.open(out / f"{src}.png")
        c = im.crop(tuple(round(v * scale) for v in box))
        bb = c.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox()
        if bb:
            c = c.crop((max(0, bb[0] - 8), max(0, bb[1] - 8), min(c.width, bb[2] + 8), min(c.height, bb[3] + 8)))
        c.save(out / f"c_{name}.png")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(DEFAULT_SRC))
    ap.add_argument("--presets", default="modern,tactical,minimal,classic")
    ap.add_argument("--scale", type=float, default=2.0)
    ap.add_argument("--out", default="media/d11/screens")
    a = ap.parse_args()
    src = pathlib.Path(a.src)
    with serve(src) as base, sync_playwright() as pw:
        browser = pw.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=a.scale)
        warm = ctx.new_page()  # the very first load never draws the HUD (cold module/font cache): load once and throw away
        warm.goto(f"{base}/web/index.html")
        warm.wait_for_timeout(1500)
        warm.close()
        for preset in [p for p in a.presets.split(",") if p]:
            out = ROOT / a.out / preset
            out.mkdir(parents=True, exist_ok=True)
            theme = resolve(src, preset)
            for name, q in SCREENS.items():
                page = ctx.new_page()
                errs = []
                page.on("pageerror", lambda e: errs.append(str(e)))
                page.goto(f"{base}/web/index.html?{q}")
                page.wait_for_timeout(500)
                page.evaluate("t => window.postMessage({type: 'd11:ui:theme', theme: t}, '*')", theme)
                page.add_style_tag(content="html,body{background:transparent!important}")
                page.wait_for_timeout(1400)
                page.evaluate("document.fonts.ready")
                for _ in range(5):  # the first load can land before the HUD has drawn: retry until something is on screen
                    page.screenshot(path=str(out / f"{name}.png"), omit_background=True)
                    if Image.open(out / f"{name}.png").getchannel("A").getbbox():
                        break
                    page.wait_for_timeout(1000)
                if errs:
                    print(f"  ! {preset}/{name}: {errs[:2]}")
                page.close()
            for name, (q, sel) in WINDOWS.items():
                page = ctx.new_page()
                page.goto(f"{base}/web/index.html?{q}")
                page.wait_for_timeout(500)
                page.evaluate("t => window.postMessage({type: 'd11:ui:theme', theme: t}, '*')", theme)
                page.add_style_tag(content=f"html,body{{background:transparent!important}}body *{{visibility:hidden}}"
                                           f"{sel},{sel} *{{visibility:visible}}")
                page.wait_for_timeout(1400)
                page.locator(sel).first.screenshot(path=str(out / f"{name}.png"), omit_background=True)
                page.close()
            crop_parts(out, a.scale)
            print(f"{preset}: {len(SCREENS) + len(WINDOWS)} screens, {len(CROPS)} parts")
        browser.close()


if __name__ == "__main__":
    main()
