"""Capture the real d11_ui components from the Component Playground gallery, per theme preset.

Transparent PNGs (2x pixel density) land in media/d11/ui/<preset>/<name>.png, plus a full
Playground screenshot per preset (media/d11/ui/<preset>/_playground.png).

    py tools/capture_d11ui.py [--src <d11_ui folder>] [--presets modern,tactical,...]
"""
import argparse, contextlib, functools, http.server, json, os, pathlib, shutil, socketserver, threading

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_SRC = pathlib.Path(os.environ.get("D11_UI_SRC", r"C:\Users\User\Desktop\godzilla-infrastructure\d11-scripts\d11_ui"))

# name -> CSS selector inside web/playground/gallery.html
TARGETS = {
    "buttons": "#buttons .d11-card",
    "form_text": "#forms .g-cols > .d11-card:nth-child(1)",
    "form_settings": "#forms .g-cols > .d11-card:nth-child(2)",
    "tabs": "#navigation .d11-tabs",
    "shell": "#navigation .d11-shell",
    "toast_info": "#static-toasts .d11-toast--info",
    "toast_success": "#static-toasts .d11-toast--success",
    "toast_warning": "#static-toasts .d11-toast--warning",
    "toast_error": "#static-toasts .d11-toast--error",
    "progress": "#feedback .d11-progress:nth-child(1)",
    "progress_seg": "#feedback .d11-progress:nth-child(2)",
    "textui": "#feedback .d11-textui",
    "meters": "#meters .d11-card",
    "table": "#data .g-cols > .d11-card:nth-child(1)",
    "slots": "#data .g-cols > .d11-card:nth-child(2)",
    "menu": "#overlays .d11-menu",
    "dialog": "#overlays .d11-dialog",
    "state_error": "#states .d11-state--error",
}


@contextlib.contextmanager
def serve(folder):
    class H(http.server.SimpleHTTPRequestHandler):
        extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map,
                          ".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css",
                          ".json": "application/json", ".woff2": "font/woff2", ".svg": "image/svg+xml"}
        def log_message(self, *a):
            pass
    handler = functools.partial(H, directory=str(folder))
    with socketserver.TCPServer(("127.0.0.1", 0), handler) as httpd:
        t = threading.Thread(target=httpd.serve_forever, daemon=True)
        t.start()
        try:
            yield f"http://127.0.0.1:{httpd.server_address[1]}"
        finally:
            httpd.shutdown()


def resolve(src, preset):
    schema = json.loads((src / "themes/schema.json").read_text(encoding="utf-8"))
    p = json.loads((src / f"themes/presets/{preset}.json").read_text(encoding="utf-8"))
    return {"api": schema["api"], "schema": schema["schema"], "preset": p["id"], "season": "none",
            "tokens": dict(p["tokens"]), "effects": {}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=str(DEFAULT_SRC))
    ap.add_argument("--presets", default="")
    ap.add_argument("--scale", type=float, default=2.0)
    ap.add_argument("--out", default="media/d11/ui", help="output folder, relative to the studio root")
    a = ap.parse_args()
    src = pathlib.Path(a.src)
    index = json.loads((src / "themes/index.json").read_text(encoding="utf-8"))
    presets = [x for x in a.presets.split(",") if x] or index["presets"]
    out_root = ROOT / a.out
    (out_root / "presets").mkdir(parents=True, exist_ok=True)
    for preset in presets:  # token snapshot for builds on machines without the d11_ui source
        shutil.copy2(src / f"themes/presets/{preset}.json", out_root / "presets" / f"{preset}.json")
    with serve(src) as base, sync_playwright() as pw:
        browser = pw.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1600, "height": 900}, device_scale_factor=a.scale)
        page = ctx.new_page()
        for preset in presets:
            out = out_root / preset
            out.mkdir(parents=True, exist_ok=True)
            theme = resolve(src, preset)
            page.goto(f"{base}/web/playground/gallery.html")
            page.wait_for_selector("#static-toasts .d11-toast", state="attached")
            page.evaluate("t => window.postMessage({type: 'd11:ui:theme', theme: t}, '*')", theme)
            page.add_style_tag(content="html,body{background:transparent!important}"
                                       "*{animation:none!important;transition:none!important}"
                                       "#meters .d11-card{max-width:720px}#meters .d11-meter{min-width:0}"
                                       ".is-indeterminate i{animation:none!important;width:45%!important}")
            page.wait_for_timeout(700)
            page.evaluate("document.fonts.ready")
            for name, sel in TARGETS.items():
                if name == "menu":
                    tmp = page.add_style_tag(content="#overlays .d11-backdrop{visibility:hidden}")
                if name == "dialog":
                    tmp.evaluate("e => e.remove()")
                    page.add_style_tag(content="#overlays .g-cols > .d11-stack{visibility:hidden}")
                el = page.query_selector(sel)
                if not el:
                    print(f"  ! {preset}/{name}: selector not found")
                    continue
                el.screenshot(path=str(out / f"{name}.png"), omit_background=True)
            # full Playground with this preset selected
            pg = ctx.new_page()
            pg.set_viewport_size({"width": 1920, "height": 1080})
            pg.goto(f"{base}/web/playground/index.html")
            pg.wait_for_timeout(900)
            pg.select_option("#preset", preset)
            pg.wait_for_timeout(900)
            pg.screenshot(path=str(out / "_playground.png"))
            pg.close()
            print(f"{preset}: {len(list(out.glob('*.png')))} png")
        browser.close()


if __name__ == "__main__":
    main()
