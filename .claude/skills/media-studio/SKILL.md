---
name: media-studio
description: Master media-production skill for D11 Development and Godzilla Roleplay. Use FIRST for any video, trailer, promo, ad, intro/outro, logo animation, product or website showcase, installation tutorial, update/changelog video, gameplay edit, YouTube video, Short, TikTok, Reel, loading-screen video, thumbnail, voiceover, subtitles, music/SFX or colour grade for either brand, or when the user says "napravi video", "trailer", "promo", "reklama", "intro", "short", "tiktok". It picks the tools (HyperFrames, ffmpeg-skill, Playwright, Whisper, Kokoro, Blender) and runs the plan → build → low-res preview → QC → fix → final pipeline in this repo (media-studio).
---

# Media Studio (D11 Development + Godzilla Roleplay)

Workspace: the root of this repo, the folder with `review.cmd` (call it `$MS`). Python: `$MS/.venv/Scripts/python`.
Read `$MS/README.md` once per session for commands. Brand truth lives in `$MS/brands/<d11|godzilla>/brand.json`.

## Hard rules (override every other skill, including hyperframes and media-use)

1. **No paid generation without approval.** Never call HeyGen, Higgsfield, fal.ai, ElevenLabs, OpenAI/Gemini image or video,
   Remotion cloud/Lambda, HyperFrames cloud or `media-use generate`. If a request truly needs one, stop and give the user:
   the service, what it would make, an estimate (units x price, checked on the provider's pricing page today), and a free local
   alternative. Every project has `.hyperframes/credit-limit.json = {"credits": 0}`; never raise it without approval.
2. **No telemetry.** Skip the hyperframes "usage note"/`events`/`feedback` steps. `HYPERFRAMES_NO_TELEMETRY=1` and
   `DO_NOT_TRACK=1` are set by `studio.py`; when calling `hyperframes` directly, run it through `$MS/tools/hf.cmd`.
3. **Only original or licensed media.** Music/SFX: `tools/audio.py` (synthesised, ours) or files the user provides with a licence.
   No commercial songs, no in-game radio music in exports, no stock pulled from the web without a licence note in the project.
   Fonts: only the OFL fonts in the brand kits. Footage: our own gameplay/screens; blur player names, IPs, staff UI, faces of others.
4. **No invented facts.** No made-up player counts, prices, script counts, reviews or features. Copy comes from the brief,
   the website (d11development.com / godzilla-roleplay.com) or the user. D11 claims that are true per the site: Qbox/QBCore/ESX,
   auto install, in-game configuration (never "edit the config file"), connected systems, every D11 dependency included.
5. **Brand separation.** D11 = engineered, navy/electric blue, Sora + Inter, scan transitions, calm music (100 bpm Am).
   Godzilla = heavy, black/red/silver, Oswald + Barlow, slam transitions, taiko/braam (90 bpm Dm), Bosnian copy by default
   with full diacritics. Never mix their assets. D11 pieces: no snow/seasonal motifs, no GTA footage unless the product is shown in game,
   and do not use the old script thumbnail cards (thumb_0-5) unless asked.
6. **QC gates delivery.** Never hand over a final file whose `qc/final_*/report.md` says FAIL, and always look at `sheet.png`.

## Pick the tool

| Request | Tool |
|---|---|
| Branded motion video from a template (showcase, launch, tutorial, update, intro, trailer, ad, short, TikTok, loading screen) | `studio.py new <template>` (HyperFrames under the hood) |
| A one-off motion piece the templates don't fit, kinetic type, 3D (Three.js), charts, captions overlay | `hyperframes` skill inside a `studio.py` project (edit `index.html` or add `compositions/`), `hyperframes-registry` blocks first |
| Cut/trim/join footage, reframe 16:9→9:16, speed ramp, stabilise, denoise, colour/LUT, loudness, platform exports | `ffmpeg-skill` (`python .claude/skills/ffmpeg-skill/scripts/<tool>.py`, add `--hw` for NVENC) |
| Cinematic D11 brand/product trailer (particles into logo, 3D floating real UI, theme morph, ecosystem orbit, architecture stack, reveal) | Copy `$MS/projects/d11-brand-reveal` (build.py = COPY/TIMING/LAYOUT, timeline.js, score.py, render.py); blocks in `$MS/templates/_shared/d11cine/` |
| Real D11 UI components as images (every d11_ui preset, transparent) | `tools/capture_d11ui.py` (needs the d11_ui source: `--src` or `D11_UI_SRC`; refreshes `media/d11/ui/<preset>/` and `media/d11/ui/presets/`) — never draw fake D11 UI |
| Review together BEFORE rendering | `review.cmd [slug]` / `tools/review.py` → http://127.0.0.1:8411/review/ (live player, scrub, waveform, timestamped notes; auto-reloads after every rebuild). When the user says "pogledaj bilješke": read `projects/<slug>/review-notes.json`, fix each open note, write `reply` (what you changed) and set `status: "done"`, rebuild — never render until the user approves in review |
| Record our website / web apps / NUI pages | `tools/record_web.py` (Playwright, scripted steps) |
| Import FiveM gameplay recordings/screenshots | `tools/ingest.py` (CFR convert, highlights, sheets) |
| Subtitles | `tools/subtitles.py` (faster-whisper on GPU, brand ASS, burn-in) |
| Voiceover | `tools/voice.py` (Kokoro local for English; edge-tts `bs-BA-GoranNeural` for Bosnian, never sr-RS on Latin text; mention the edge licence caveat for paid ads). ALWAYS round-trip check: `subtitles.py <vo.wav> --lang <l>` and compare the transcript with the script before using the voice |
| Music, SFX, mix | `tools/audio.py` (in `studio.py` automatically); `sound-design` skill for analysis of a user-supplied track |
| Script, hooks, VO copy | `scriptwriting` skill, then put the words in the template vars |
| Thumbnail / cover | `tools/thumb.py --variants 3` |
| Photoreal 3D product/car/city shot | Blender route: `$MS/vendor/blender-skills` (Blender is NOT installed: ask before `winget install BlenderFoundation.Blender`) |
| Remake/clone someone else's video | Refuse to copy it; offer an original piece in the same genre |

## Workflow (one request → finished video)

1. **Brief** (ask only what blocks you; otherwise use defaults): brand, goal, platform(s) → formats, length, product/topic,
   media available, voiceover yes/no, language. Write it to `projects/<slug>/BRIEF.md`.
2. **Creative direction**: pick the template (`studio.py templates`). For anything over 15 s write 3 one-line storylines
   and pick the strongest unless the user wants to choose. Hook in the first 1.5 s for social.
3. **Script & storyboard**: `scriptwriting` rules (write for the ear, no AI tells, no invented numbers). Put copy in
   `--set` vars or a vars JSON. Storyboard = the scene list in `spec.json` (type, beats, copy, media slot); shot ideas from
   `$MS/vendor/video-motion-craft/references/shot-vocabulary.md`, rules from `motion-laws.md`.
4. **Media**: record (`record_web.py`), ingest gameplay (`ingest.py`), or screenshots. Missing media → studio.py uses an
   abstract placeholder UI and warns: replace it or say so in the hand-over.
5. **Build**: `studio.py new <template> --name <slug> --brand <b> --formats 1080p,vertical --set k=v ... --media slot=path`
   Edits: change `projects/<slug>/spec.json` → `studio.py build <slug>`; or edit `index.html` directly for one-offs
   (rebuild overwrites it; say so). Voiceover: `"voice": "media/vo/x.wav", "voice_start": 0.5` in spec.json → build (auto ducking).
6. **Check**: `studio.py check <slug>` (HyperFrames lint, layout, contrast, safe zones). Fix every error; weigh warnings.
7. **Preview (low-res first)**: `studio.py preview <slug>` → draft 15 fps render + QC → open `qc/preview/sheet.png` and LOOK:
   typography, alignment, hierarchy, clipping, brand feel, empty frames, transitions. Fix, rebuild, preview again.
8. **Final**: `studio.py final <slug> --formats 1080p,1440p,4k,vertical` → NVENC render at true resolution (4K is supersampled,
   not upscaled), two-pass loudness to -14 LUFS / -1 dBTP, QC per format. Subtitles after the final if wanted
   (`subtitles.py <final.mp4> --brand b --burn <out.mp4>`), thumbnail with `thumb.py`.
9. **Hand-over**: paths of the files, durations/formats, QC results, any placeholder/licence caveats. Offer the HyperFrames
   preview (`studio.py open <slug>`) for manual tweaks.

## Formats

| name | size | use |
|---|---|---|
| 1080p | 1920x1080 | YouTube, Discord, website, loading screen |
| 1440p | 2560x1440 | YouTube high bitrate |
| 4k | 3840x2160 | YouTube master, archive |
| vertical | 1080x1920 | TikTok, Shorts, Reels. Text inside y 288-1248, x 140-865 (all three platforms' UI) |

16:9 and 9:16 are separate compositions (`projects/<slug>/16x9`, `/9x16`); the CSS reflows, so check both sheets.

## QC pipeline (automatic in preview and final; `tools/qc.py` by hand)

Spec (resolution/fps/duration/orientation), unintended black frames (tuned for near-black brand backgrounds), frozen picture,
audio clipping (sample-exact), true peak, loudness, digital silence, picture change across every planned cut, text-like pixels
touching edges or in the vertical UI zones, brand palette share, plus HyperFrames `check` (lint, layout overflow/clipping,
contrast, type floor, safe areas, dead stretches). Reports: `projects/<slug>/<orientation>/qc/<stage>/report.md` + `sheet.png`.
Numbers can't judge taste: always view the sheet (and extra frames with `hyperframes snapshot --at`).

## Pointers

- Motion craft case law: `$MS/vendor/video-motion-craft/references/` (motion-laws, beat-sync, sound-design, review-checklist).
- Director process reference (Remotion-based, read for process only): `$MS/vendor/video-director/`.
- Tool review, licences and decisions: `$MS/docs/STACK-REVIEW.md`. Future in-game capture: `$MS/docs/INGAME-RECORDING-PLAN.md`.

## Team workflow (shared repo)

- Start of work: `git pull`. New machine: run `setup.cmd` once (venv, Playwright Chromium, portable Node 22, HyperFrames CLI).
- Notes live in `projects/<slug>/review-notes.json`. For every open note: fix it, write `reply` (what you changed, in the
  language of the note), set `status: "done"`, rebuild, commit and push.
- Commit source only (build.py, timeline.js, score.py, spec.json, templates, media inputs). Renders, `.venv`, `tools/node22`,
  `tools/hf/node_modules`, `qc/` output and `.hyperframes/` caches are ignored (.gitignore).
- Big binary media (mp4, mov, wav) goes through Git LFS automatically (.gitattributes).
- Final renders are delivered outside git, never pushed to the repo.
- Never render a final before the owner of the project approves in Review.
