"""Render the D11 Brand Reveal V2: 1440p60 master + 1080x1920 60 fps cut, loudness master, QC.

    py render.py [16x9|9x16 ...] [--workers 3] [--draft]
Output: renders/D11_Brand_Reveal_V2_1440p60.mp4, renders/D11_Brand_Reveal_V2_TikTok_1080x1920.mp4 (+ qc in <o>/qc/)
"""
import argparse, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "tools"))
import qc  # noqa: E402
from studio import hf  # noqa: E402

JOBS = {"16x9": ("landscape-1440p", "D11_Brand_Reveal_V2_1440p60.mp4"), "9x16": ("portrait", "D11_Brand_Reveal_V2_TikTok_1080x1920.mp4")}

ap = argparse.ArgumentParser()
ap.add_argument("which", nargs="*", default=["16x9", "9x16"])
ap.add_argument("--workers", default="3")
ap.add_argument("--draft", action="store_true")
a = ap.parse_args()
os.makedirs(os.path.join(HERE, "renders"), exist_ok=True)
for o in a.which:
    preset, name = JOBS[o]
    p = os.path.join(HERE, o)
    raw = os.path.join(p, "renders", ("draft_" if a.draft else "raw_") + name)
    args = ["render", "-o", raw, "--fps", "30" if a.draft else "60", "--workers", a.workers, "--quiet"]
    args += ["--quality", "draft"] if a.draft else ["--quality", "delivery", "--resolution", preset, "--gpu"]
    hf(args, p)
    out = os.path.join(HERE, "renders", ("DRAFT_" if a.draft else "") + name)
    qc.master_loudness(raw, out)
    r = qc.run(out, p, stage=("draft_" if a.draft else "final_") + o)
    print(o, "QC", "PASS" if r["pass"] else "FAIL", out)
