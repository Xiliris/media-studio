"""Thumbnails and covers in brand style.

  python tools/thumb.py --brand d11 --title "Radial menu" [--kicker "New script"] [--bg media/x.png | --bg video.mp4@12.5]
                        [--size 1280x720|1080x1920|1920x1080] --out media/thumbs/radial.png [--variants 3]

Rules baked in: 2-5 words of title, huge type, one focal image, logo small in a corner, nothing important in the
bottom-right 20% (YouTube time stamp). --variants renders A/B/C layouts (left text, centred, big image) to compare.
"""
import argparse, base64, html, json, os, subprocess, sys, tempfile

STUDIO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def frame_from(bg, tmpdir):
    if not bg:
        return None
    path, _, t = bg.partition("@")
    path = path if os.path.isabs(path) else os.path.join(STUDIO, path)
    if path.lower().endswith((".mp4", ".mov", ".mkv", ".webm")):
        out = os.path.join(tmpdir, "bg.png")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", t or "1", "-i", path, "-frames:v", "1", out], check=True)
        return out
    return path


def data_uri(p):
    return "data:image/png;base64," + base64.b64encode(open(p, "rb").read()).decode()


def page(brand, title, kicker, bg, W, H, layout):
    bdir = os.path.join(STUDIO, "brands", brand)
    css = open(os.path.join(bdir, "brand.css"), encoding="utf-8").read().replace('url("assets/brand/', 'url("' + bdir.replace("\\", "/") + "/")
    b = json.load(open(os.path.join(bdir, "brand.json"), encoding="utf-8"))
    logo = data_uri(os.path.join(bdir, b["logo"]["primary"]))
    bgimg = f'<img class="bgimg" src="{data_uri(bg)}">' if bg else ""
    vertical = H > W
    align = {"A": "left", "B": "center", "C": "left"}[layout]
    size = 150 if layout != "C" else 120
    if vertical:
        size = 140
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{css}
*{{margin:0;padding:0;box-sizing:border-box}} :root{{--u:{min(W, H) / 1080}px}}
body{{width:{W}px;height:{H}px;overflow:hidden;background:var(--bg);font-family:var(--font-body)}}
.bgimg{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;{'filter:saturate(1.15) contrast(1.08);' }}}
.shade{{position:absolute;inset:0;background:{'linear-gradient(90deg,rgba(0,0,0,.95) 0%,rgba(0,0,0,.86) 42%,rgba(0,0,0,.25) 72%,rgba(0,0,0,.05) 100%)' if align == 'left' and not vertical else 'radial-gradient(80% 70% at 50% 50%,rgba(0,0,0,.35),rgba(0,0,0,.85))'}}}
.glow{{position:absolute;width:{W}px;height:{W}px;left:{-W * .35}px;top:{-W * .3}px}}
.txt{{position:absolute;{'left:6%;top:50%;transform:translateY(-55%);width:56%;text-align:left' if align == 'left' and not vertical else 'left:8%;right:8%;top:' + ('22%' if vertical else '50%') + ';transform:translateY(-50%);text-align:center'}}}
.k{{font-family:var(--font-display);font-weight:700;letter-spacing:.2em;text-transform:uppercase;color:var(--accent2);font-size:{int(size * .3)}px;margin-bottom:{int(size * .15)}px}}
.t{{font-family:var(--font-display);font-weight:var(--title-weight);text-transform:var(--title-case);font-size:{size}px;line-height:.98;color:#fff;
   text-shadow:0 6px 30px rgba(0,0,0,.8),0 0 2px rgba(0,0,0,.9)}}
.t em{{font-style:normal;color:var(--accent)}}
.logo{{position:absolute;{'left:4%;top:5%' if not vertical else 'left:50%;transform:translateX(-50%);top:10%'};height:{int(H * (0.14 if not vertical else 0.07))}px}}
.bar{{position:absolute;left:0;right:0;bottom:0;height:{max(6, H // 90)}px;background:linear-gradient(90deg,var(--accent),var(--accent2))}}
</style></head><body>{bgimg}<div class="shade"></div><div class="glow bg-pool-a"></div>
<img class="logo" src="{logo}"><div class="txt">{f'<div class="k">{html.escape(kicker)}</div>' if kicker else ''}<div class="t">{title}</div></div><div class="bar"></div></body></html>"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--brand", default="d11"); ap.add_argument("--title", required=True); ap.add_argument("--kicker", default="")
    ap.add_argument("--bg"); ap.add_argument("--size", default="1280x720"); ap.add_argument("--out", required=True); ap.add_argument("--variants", type=int, default=1)
    a = ap.parse_args()
    W, H = map(int, a.size.split("x"))
    words = html.escape(a.title).split(" ")
    title = " ".join(words[:-1] + [f"<em>{words[-1]}</em>"]) if len(words) > 1 else words[0]
    from playwright.sync_api import sync_playwright
    with tempfile.TemporaryDirectory() as td, sync_playwright() as p:
        bg = frame_from(a.bg, td)
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": W, "height": H})
        out = a.out if os.path.isabs(a.out) else os.path.join(STUDIO, a.out)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        for i, lay in enumerate("ABC"[: max(1, min(3, a.variants))]):
            hp = os.path.join(td, f"t{i}.html"); open(hp, "w", encoding="utf-8").write(page(a.brand, title, a.kicker, bg, W, H, lay))
            pg.goto("file:///" + hp.replace("\\", "/")); pg.wait_for_timeout(300)
            o = out if a.variants == 1 else out.replace(".png", f"_{lay}.png")
            pg.screenshot(path=o); print("thumbnail:", o)
        br.close()


if __name__ == "__main__":
    main()
