"""Scripted browser recording of our web apps and UI components (Playwright, local Chromium).

  python tools/record_web.py <shot.json>               record a scripted walkthrough to MP4
  python tools/record_web.py --shot <url> <out.png> [--w 1920 --h 1080 --selector CSS --scale 2]

shot.json:
{
  "url": "https://www.d11development.com",
  "out": "media/d11_site_walk.mp4",          (relative to media-studio/)
  "width": 1920, "height": 1080, "scale": 1,  (scale 2 = retina-sharp; the video is then downscaled cleanly)
  "dark": true,
  "hide": [".cookie-banner"],                  (CSS selectors hidden before recording)
  "steps": [
    {"wait": 1.5},
    {"scroll": 900, "duration": 2.5},          (smooth eased scroll by N px)
    {"scroll_to": "#pricing", "duration": 2.0},
    {"hover": ".shop-card >> nth=0", "wait": 0.8},
    {"click": "text=Police Job", "wait": 2},
    {"type": "#search", "text": "police", "delay": 0.07},
    {"screenshot": "media/d11_card.png", "selector": ".shop-card >> nth=0"}
  ]
}
Output: a 60 fps-smooth recording re-encoded to H.264 CFR (NVENC when available) and the first 0.6 s trimmed
(page paint). Local web apps work too: start the dev server first and record http://localhost:3000.
FiveM NUI pages can be recorded the same way from their html files (file:///...) with mock data.
"""
import argparse, json, os, shutil, subprocess, sys, tempfile, time

STUDIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SMOOTH_SCROLL = """async ([dy, ms]) => {
  const y0 = window.scrollY, t0 = performance.now();
  const ease = t => t < .5 ? 4*t*t*t : 1 - Math.pow(-2*t + 2, 3) / 2;
  await new Promise(res => { function f(now){ const p = Math.min(1, (now - t0) / ms); window.scrollTo(0, y0 + dy * ease(p)); p < 1 ? requestAnimationFrame(f) : res(); } requestAnimationFrame(f); });
}"""


def abspath(p):
    return p if os.path.isabs(p) else os.path.join(STUDIO, p)


def encoder():
    r = subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True)
    return ["-c:v", "h264_nvenc", "-preset", "p6", "-cq", "18"] if "h264_nvenc" in r.stdout else ["-c:v", "libx264", "-crf", "16", "-preset", "medium"]


def record(spec):
    from playwright.sync_api import sync_playwright
    W, H, scale = spec.get("width", 1920), spec.get("height", 1080), spec.get("scale", 1)
    out = abspath(spec["out"])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="rec_")
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--force-color-profile=srgb", "--hide-scrollbars"])
        ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=scale, color_scheme="dark" if spec.get("dark", True) else "light",
                            record_video_dir=tmp, record_video_size={"width": W, "height": H}, reduced_motion="no-preference")
        page = ctx.new_page()
        page.goto(spec["url"], wait_until="networkidle", timeout=60000)
        for sel in spec.get("hide", []):
            page.add_style_tag(content=f"{sel}{{display:none!important}}")
        page.add_style_tag(content="html{scroll-behavior:auto!important} ::-webkit-scrollbar{display:none}")
        for st in spec.get("steps", []):
            if "scroll" in st:
                page.evaluate(SMOOTH_SCROLL, [st["scroll"], int(st.get("duration", 2) * 1000)])
            if "scroll_to" in st:
                dy = page.evaluate("s => document.querySelector(s).getBoundingClientRect().top - 80", st["scroll_to"])
                page.evaluate(SMOOTH_SCROLL, [dy, int(st.get("duration", 2) * 1000)])
            if "hover" in st:
                page.hover(st["hover"])
            if "click" in st:
                page.click(st["click"])
            if "type" in st:
                page.type(st["type"], st["text"], delay=int(st.get("delay", 0.06) * 1000))
            if "screenshot" in st:
                shot = abspath(st["screenshot"]); os.makedirs(os.path.dirname(shot), exist_ok=True)
                (page.locator(st["selector"]) if st.get("selector") else page).screenshot(path=shot)
                print("screenshot:", shot)
            if "wait" in st:
                page.wait_for_timeout(int(st["wait"] * 1000))
        page.wait_for_timeout(600)
        video_path = page.video.path()
        ctx.close(); b.close()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(spec.get("trim_start", 0.6)), "-i", video_path, "-vf", "fps=60,format=yuv420p", "-an"] + encoder() + ["-movflags", "+faststart", out], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print("recording:", out)
    return out


def screenshot(url, out, w, h, selector=None, scale=2, wait=1.0):
    from playwright.sync_api import sync_playwright
    out = abspath(out); os.makedirs(os.path.dirname(out), exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--force-color-profile=srgb", "--hide-scrollbars"])
        page = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=scale, color_scheme="dark")
        page.goto(url, wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(int(wait * 1000))
        (page.locator(selector).first if selector else page).screenshot(path=out)
        b.close()
    print("screenshot:", out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec", nargs="?")
    ap.add_argument("--shot", nargs=2, metavar=("URL", "OUT"))
    ap.add_argument("--w", type=int, default=1920); ap.add_argument("--h", type=int, default=1080)
    ap.add_argument("--selector"); ap.add_argument("--scale", type=int, default=2)
    a = ap.parse_args()
    if a.shot:
        screenshot(a.shot[0], a.shot[1], a.w, a.h, a.selector, a.scale)
    elif a.spec:
        record(json.load(open(abspath(a.spec), encoding="utf-8")))
    else:
        ap.print_help()
