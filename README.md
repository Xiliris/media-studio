# Media Studio: D11 Development + Godzilla Roleplay

Local AI video studio. One request to Claude ("napravi D11 launch video za Radial, 16:9 i TikTok") runs:
brief → script → template build → low-res preview → automatic QC → fixes → GPU final in every format → hand-over.
Claude's entry point is the `media-studio` skill (`~/.claude/skills/media-studio/SKILL.md`).

## Layout

```
media-studio/
  brands/d11/, brands/godzilla/   brand.json (colours, type, motion, sound, voice, safe zones), brand.css,
                                  fonts/ (OFL woff2 + ttf/ for subtitles), logo/, sound/ (synthesised SFX kit + music loop)
  templates/*.json                11 video templates (scene lists in musical beats); templates/_shared = motion engine
  tools/studio.py                 new / build / check / preview / final / open
  tools/qc.py                     automatic QC (runs inside preview and final)
  tools/audio.py                  original music beds, SFX, voice ducking, brand sound kits
  tools/record_web.py             Playwright recordings + screenshots of our sites, web apps, NUI pages
  tools/ingest.py                 FiveM gameplay/screenshot import with highlight detection
  tools/subtitles.py              faster-whisper subtitles (SRT + brand ASS + burn-in)
  tools/voice.py                  voiceover: Kokoro (local, English) / edge-tts (Bosnian/Serbian/Croatian)
  tools/thumb.py                  YouTube thumbnails and vertical covers
  tools/hf.cmd                    HyperFrames CLI (pinned 0.10.33, portable Node 22, telemetry off)
  media/                          recordings, gameplay, voiceovers, thumbnails (inputs)
  projects/<slug>/                spec.json + 16x9/ and 9x16/ HyperFrames projects + renders/ (outputs)
  vendor/                         reviewed reference skills (motion craft, director process, Blender) with licences
  docs/STACK-REVIEW.md            what was installed, rejected and why (licences, security)
  docs/INGAME-RECORDING-PLAN.md   future automated FiveM capture
```

## Commands (from this folder; `py` = `.venv\Scripts\python`)

```
py tools/studio.py templates
py tools/studio.py new d11-product-launch --name radial-launch --formats 1080p,vertical ^
     --set product=Radial hook1="Install once." --media ui1=media/d11/radial.png clip1=media/godzilla/x/clip.mp4@12.5
py tools/studio.py check radial-launch
py tools/studio.py preview radial-launch            # draft 15 fps + QC -> projects/radial-launch/<o>/qc/preview/sheet.png
py tools/studio.py final radial-launch --formats 1080p,1440p,4k,vertical
py tools/studio.py open radial-launch               # HyperFrames Studio in the browser for hand tweaks

py tools/record_web.py media/shots/d11_site.json    # scripted site walkthrough
py tools/ingest.py D:\Captures\*.mp4 --brand godzilla --name winter
py tools/voice.py "Line of copy" --out media/vo/x.wav --brand d11
py tools/subtitles.py projects/x/renders/x_vertical.mp4 --brand godzilla --lang bs --burn out.mp4
py tools/thumb.py --brand d11 --title "Configure in-game" --bg media/d11/x.png --out media/thumbs/x.png --variants 3
py tools/audio.py kit d11
```

Voiceover in a video: add `"voice": "media/vo/x.wav", "voice_start": 0.6` to `projects/<slug>/spec.json`, then `build`.
Scene edits: change `spec.json` (copy, `beats`, `media`, `media_start`, `transition_kind`) → `build`.

## Templates

| template | brand | default formats | length |
|---|---|---|---|
| d11-product-showcase | D11 | 1080p, vertical | ~37 s |
| d11-product-launch | D11 | 1080p, vertical | ~28 s |
| d11-installation-tutorial | D11 | 1080p | ~37 s |
| d11-feature-update | D11 | 1080p, vertical | ~24 s |
| d11-cinematic-intro | D11 | 1080p, vertical | 6 s |
| godzilla-trailer | Godzilla | 1080p, vertical | ~33 s |
| godzilla-update-showcase | Godzilla | 1080p, vertical | ~26 s |
| godzilla-loading-screen | Godzilla | 1080p | ~43 s loop |
| social-ad | either (`--brand`) | vertical, 1080p | ~16 s |
| youtube-short | either | vertical | ~16 s |
| tiktok | either | vertical | ~15 s |

Scene types for custom specs: logo, title, hook, features, media, split, steps, changelog, chips, cta, footage.

## Formats

1080p 1920x1080 · 1440p 2560x1440 · 4k 3840x2160 (rendered at true resolution, supersampled) · vertical 1080x1920.
Vertical text stays inside y 288-1248 / x 140-865, the area TikTok, Shorts and Reels all leave clear.

## Quality control

`preview` and `final` run `tools/qc.py`: spec (size, fps, duration), unintended black frames, frozen picture, audio clipping,
true peak, -14 LUFS loudness (final), digital silence, picture change across each cut, text at frame edges / in the vertical
UI zones, brand palette share, plus `hyperframes check` (lint, layout overflow and text clipping, contrast, type size,
safe areas, dead stretches). FAIL blocks delivery. `sheet.png` is the contact sheet to look at.

## Rules

- No paid generation APIs without approval and a cost estimate. Projects carry a 0-credit HeyGen limit.
- Only original or licensed media: music/SFX are synthesised by `audio.py`; fonts are OFL; footage is our own.
- Local and GPU first: NVENC encodes, GPU Chrome capture, Whisper on CUDA, Kokoro on device.
