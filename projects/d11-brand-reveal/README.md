# D11 Development — Brand Reveal

| Deliverable | File |
| --- | --- |
| Master 35 s, 2560×1440, 60 fps | `renders/D11_Brand_Reveal_1440p60.mp4` |
| TikTok / Shorts / Reels 15 s, 1080×1920, 60 fps | `renders/D11_Brand_Reveal_TikTok_1080x1920.mp4` |
| YouTube thumbnail | `thumbnail/D11_Brand_Reveal_thumbnail_1280x720.jpg` (+ 2560×1440 PNG, source `thumb.html`) |
| Storyboard + production plan | `STORYBOARD.md` |
| QC reports | `16x9/qc/final_16x9/`, `9x16/qc/final_9x16/` (report.md, sheet.png) |

## Edit and rebuild

```
cd C:\Users\User\Desktop\Projekti\media-studio
.venv\Scripts\python projects\d11-brand-reveal\build.py          # both cuts: assets, index.html, score.wav, studio.json
.venv\Scripts\python projects\d11-brand-reveal\render.py --draft # quick 1080p30 + QC
.venv\Scripts\python projects\d11-brand-reveal\render.py         # final 1440p60 + vertical, loudness, QC
tools\hf.cmd preview projects\d11-brand-reveal\16x9              # HyperFrames preview in the browser
```

| What to change | Where |
| --- | --- |
| Copy (every line of text) | `COPY` in `build.py` |
| Timing of every beat, both cuts | `TIMING` in `build.py` (120 bpm, beat = 0.5 s) — the score follows automatically |
| Positions / sizes | `LAYOUT` in `build.py` |
| Motion (eases, camera moves) | `timeline.js` |
| Module list in the ecosystem | `MODULES` in `build.py` (all marked SOON until released) |
| Architecture layers | `ARCH` in `build.py` |
| Music and sound design | `score.py` |
| UI shown | real d11_ui captures: re-run `tools/capture_d11ui.py` after the d11_ui design changes |

## Reusable for the next D11 product trailer

- `templates/_shared/d11cine/d11cine.js` + `d11cine.css` — particles into a logo, light streaks, dust, anamorphic flare, facet line draw, letter type-in, theme morph (light blade swaps a component to its next preset), ecosystem orbit with links and pulses, film grain. All deterministic (seeded, driven by `hf-seek`).
- `tools/capture_d11ui.py` — transparent PNGs of every d11_ui component in every preset, from the real Playground.
- Copy this folder, change `COPY` / `MODULES` / `TIMING`, swap the component list in `LAYOUT.planes`.

## Facts the film relies on (check before publishing)

- No product is presented as available: all six modules carry SOON; D11 Core is shown as the centre, not as "out now".
- Architecture labels match the repo: d11_core = Core · Lib · Bridge, framework bridge Qbox / QBCore / ESX, d11_ui theme engine with tokens and presets.
- No numbers or benchmark claims. Theme presets shown: D11 Modern, Tactical, Minimal, Classic (Gaming left out: magenta).
- Audio is fully synthesised in `score.py`; fonts are OFL (Sora, Inter, JetBrains Mono); logo and UI are D11's own.
