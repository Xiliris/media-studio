# D11 Development — Brand Reveal Trailer · Storyboard & Production Plan

Master: 35.0 s · 2560×1440 · 60 fps · English · original audio
Cutdown: 15.0 s · 1080×1920 · 60 fps (TikTok / Shorts / Reels)
Tempo grid: 120 bpm (beat 0.5 s, bar 2 s) — every scene boundary (5 / 12 / 20 / 28 s) lands on a downbeat.

## Ground rules (verified before writing)

| Rule | Source |
| --- | --- |
| Logo = `brands/d11/logo/d11_logo.png` (diamond + 11), palette #04070d / #1e9bff / #4fd1ff, Sora + Inter + JetBrains Mono | site + brand kit |
| Every UI frame is a **real d11_ui component**, captured from the Component Playground in its 5 real presets (D11 Modern, Tactical, Gaming, Minimal, Classic) by `tools/capture_d11ui.py` | `d11-scripts/d11_ui` |
| Ecosystem: D11 Core in the centre; D11 UI, Target, Radial, Multicharacter, Loading, Minigames all marked **SOON**. None of them is released, and Core itself is not yet published, so the film claims no availability | d11-scripts state 11.12. |
| Architecture shown = what exists: d11_core = Core · Lib · Bridge in one resource; framework bridge Qbox / QBCore / ESX; d11_ui theme engine = tokens → presets → seasons | ARCHITECTURE / D11-007 |
| No numbers, benchmarks, FPS or "ms" claims. "Built for performance" stays a statement | brief |
| No stock, no samples: particles, light, geometry and all audio are generated | brief |

## Engine choice

| Need | Tool | Why |
| --- | --- | --- |
| Motion, 3D staging, type, lighting | HyperFrames + GSAP, CSS 3D (`perspective`, `preserve-3d`) | deterministic per-frame render, real perspective and parallax, crisp UI at 1440p |
| Particles, light streaks, dust | Canvas 2D driven by `hf-seek` (pure function of t, seeded) | thousands of particles, no clock |
| Score + sound design | `score.py` (numpy synth, our own) | synced to the same cue sheet as the picture |
| Encode, loudness, QC | FFmpeg (NVENC) + `qc.py` | -14 LUFS / -1 dBTP, black/clip/edge checks |
| Blender | not used | not installed; the film's 3D is UI-plane and geometric, which CSS 3D renders sharper and editable. Photoreal objects would need Blender (ask before install) |
| Remotion | not used | rejected in STACK-REVIEW (duplicate of HyperFrames, company licence) |

## Shot list

### S1 · The beginning · 0.0 – 5.0
| t | Picture | Sound |
| --- | --- | --- |
| 0.0 | Pure black. Faint dust in depth, almost invisible | sub drone A1 fades in, air noise |
| 0.6 | Anamorphic light streaks cross the frame toward the centre, camera dollies in | filtered whooshes, panned |
| 0.9 – 3.2 | 2 400 particles fall in from deep space, spiral and lock into the logo silhouette (sampled from the real logo alpha) | riser 1.6 s ending on 3.2 |
| 2.0 – 3.2 | Geometric construction lines (diamond outline, girdle, facets) draw around the forming shape | high glass ticks on line ends |
| **3.2** | Lock: real logo resolves through the particles, a single light sweep crosses the facets, top volumetric cone opens | **heavy impact** + glint |
| 3.6 – 4.7 | "A new standard is coming." letter-by-letter, blur to sharp | pad swells |
| 4.6 – 5.0 | Camera pushes into the logo, cut on the downbeat | whoosh |

### S2 · Design without limits · 5.0 – 12.0
| t | Picture | Sound |
| --- | --- | --- |
| 5.0 | Dark stage, 3D perspective. Real components float at different depths (settings card, toast, HUD meters, inventory slots, dialog, context menu, progress); slow lateral dolly, parallax | pulse starts, soft kick |
| 7.0 / 8.5 / 10.0 | A vertical light blade sweeps the stage; every component **transforms** into the next real preset as the blade passes: Modern → Tactical → Gaming → Minimal. Preset label chip updates | UI tick + whoosh on each blade |
| 10.3 – 11.8 | "Your server. Your identity." | |
| 11.5 – 12.0 | Components fly back in depth and collapse into one point of light | reverse swell |

### S3 · The ecosystem · 12.0 – 20.0
| t | Picture | Sound |
| --- | --- | --- |
| 12.0 | The point becomes **D11 Core**: a faceted core node on a tilted orbital plane | hit + sub drop |
| 12.5 – 15.0 | One module per beat lands on the orbit (UI, Target, Radial, Multicharacter, Loading, Minigames), each with a **SOON** badge; a light trail draws from the core to it | pitched UI pops (A-minor pentatonic) |
| 15.5 – 17.3 | "Standalone by design." Links dim, modules drift out on their own orbits | music thins, kick drops out |
| 17.5 – 19.6 | "Better together." Links re-light; three synchronized pulse waves run core → modules on 18.0 / 18.5 / 19.0; the system turns | full chord, pulse hits, riser |
| 19.6 – 20.0 | Camera dives into the core | impact on 20.0 |

### S4 · Engineered differently · 20.0 – 28.0
| t | Picture | Sound |
| --- | --- | --- |
| 20.0 – 22.0 | Macro: inventory slots at 3× scale, shallow depth of field, rack focus left → right | driving kick + hats |
| 22.0 – 24.0 | Exploded architecture: four isometric layers separate — Your resources · D11 UI theme engine · D11 Core (Core · Lib · Bridge) · Qbox / QBCore / ESX. "Built for performance." | whoosh on the separation |
| 24.0 – 26.0 | Customisation: a real settings panel with its tokens typed beside it (`radius.md`, `color.accent`, `font.heading`), panel switches preset on each beat | ticks per token |
| 25.2 – 27.4 | "Designed for freedom." | |
| 26.0 – 28.0 | Geometric montage: components from all five presets rush past the camera on the beat | hits each beat, riser into 28 |

### S5 · Brand reveal · 28.0 – 35.0
| t | Picture | Sound |
| --- | --- | --- |
| 28.0 – 28.5 | Hard black. One beat of silence | silence |
| 28.5 – 30.5 | Light from below draws the diamond facets, the logo appears through a moving light mask; camera orbit settles from -14° to 0°, floor reflection | low swell, riser |
| **30.5** | Full reveal, "D11 DEVELOPMENT" tracks in | **biggest impact**, A-minor chord |
| 31.6 | "The next generation of FiveM development." | glint |
| 32.6 | "D11DEVELOPMENT.COM" with an underline drawn | tick |
| 34.6 – 35.0 | Fade to black | tail |

## 15 s vertical cut (1080×1920, safe box y 288–1248)
0–3 particles → logo + "A new standard is coming." · 3–6.5 component transforms + "Your server. Your identity." · 6.5–10 ecosystem + "Standalone by design. Better together." · 10–12 "Built for performance. Designed for freedom." · 12–15 logo, "D11 DEVELOPMENT", URL.

## Reusable components (`templates/_shared/d11cine/`)
`d11cine.js`: `particlesToImage`, `streaks`, `dust` (canvas, seeded, hf-seek), `facetLines` (SVG draw), `themeMorph` (blade sweep between presets), `orbitNodes` + `pulseLinks` (ecosystem), `typeIn`, `lightSweep`. `d11cine.css`: stage, plane, chip, badge, type. A future product trailer swaps the UI captures and module list.

## QC plan
1. Section previews at 1080p/30 (`--start/--end`), frames inspected per scene.
2. `hyperframes check` + `qc.py`: black frames (only the planned beat at 28.0 is allowed), edges, safe zones, palette, clipping, LUFS.
3. Final 1440p60 with `--workers 3` (RAM cap), loudness master, QC again.
