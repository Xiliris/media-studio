# media-studio

The video setup we use for D11 Development and Godzilla Roleplay: trailers, product showcases, install tutorials,
TikToks, loading screens, thumbnails. Videos are written as HTML + GSAP and rendered with
[HyperFrames](https://github.com/heygen-com/hyperframes), so every frame comes out the same on every machine and a
change is a code edit, not a re-export from an editor.

Most of the day-to-day work is done by talking to Claude Code inside this folder. The rules it follows are in
`CLAUDE.md` and `.claude/skills/media-studio/`, and they load on their own when you open the repo.

## Setup (Windows)

You need Python 3.11+, Git with LFS and FFmpeg (`winget install Gyan.FFmpeg`).

```
git clone https://github.com/Xiliris/media-studio.git
cd media-studio
setup.cmd
```

`setup.cmd` creates the Python venv, installs Playwright's Chromium, downloads a portable Node 22 (checksum verified)
and installs the pinned HyperFrames CLI. It takes a few minutes and about 1 GB of disk. Run it again any time
`requirements.txt` or `tools/hf/package.json` changes.

Subtitles and the English voice need two more packages (about 2 GB with the CUDA libraries), so they are not
installed by default:

```
.venv\Scripts\python -m pip install faster-whisper==1.2.1 kokoro-onnx==0.6.1
```

## How we work on a video

1. `git pull`
2. Ask Claude for the video, or edit the project yourself (`projects/<name>/`).
3. Open the review player and watch it before anything is rendered:
   ```
   review.cmd <project>
   ```
   It runs at http://127.0.0.1:8411/review/. Scrub, loop a range, step frames, and press `N` to leave a note at the
   current time. Notes are saved to `projects/<project>/review-notes.json`; the player reloads by itself after every
   rebuild.
4. Tell Claude "pogledaj bilješke" (or "check the notes"). It fixes each open note, writes what it changed under the
   note and marks it done.
5. Commit and push. Renders don't go into git.
6. Render the final only when the person who owns the video has signed it off in review.

## Commands

`py` below means `.venv\Scripts\python`.

```
py tools/studio.py templates                     list templates
py tools/studio.py new d11-product-launch --name radial-launch --formats 1080p,vertical ^
     --set product=Radial hook1="Install once." --media ui1=media/d11/radial.png
py tools/studio.py check radial-launch           lint, layout, contrast, safe zones
py tools/studio.py preview radial-launch         15 fps draft + QC sheet
py tools/studio.py final radial-launch --formats 1080p,1440p,4k,vertical
py tools/studio.py open radial-launch            HyperFrames Studio in the browser

py tools/record_web.py media/shots/d11_site.json            scripted recording of a website
py tools/ingest.py D:\Captures\*.mp4 --brand godzilla --name winter
py tools/voice.py "Line of copy" --out media/vo/x.wav --brand d11
py tools/subtitles.py renders\x.mp4 --brand godzilla --lang bs --burn out.mp4
py tools/thumb.py --brand d11 --title "Configure in-game" --bg media/d11/x.png --out media/thumbs/x.png --variants 3
py tools/capture_d11ui.py --src <path to d11_ui>             fresh PNGs of the real D11 UI
```

Custom projects like `projects/d11-brand-reveal` have their own `build.py` and `render.py`; see the README inside.

## What's where

```
brands/d11, brands/godzilla   colours, fonts (OFL), logos, sound kit, voice settings, safe zones
templates/                    11 templates; templates/_shared holds the motion code they share
projects/<name>/              one folder per video: 16x9/ and 9x16/ compositions, notes, build scripts
media/                        inputs: screen recordings, UI captures, gameplay, voiceovers
tools/                        studio.py, qc.py, audio.py, review.py and the rest
vendor/                       third-party reference material, each with its licence
.claude/skills/               skills Claude Code uses here (ours + HyperFrames + ffmpeg-skill)
docs/                         why each tool was picked, plans for in-game capture
```

## Templates

| template | brand | formats | length |
|---|---|---|---|
| d11-product-showcase | D11 | 1080p, vertical | ~37 s |
| d11-product-launch | D11 | 1080p, vertical | ~28 s |
| d11-installation-tutorial | D11 | 1080p | ~37 s |
| d11-feature-update | D11 | 1080p, vertical | ~24 s |
| d11-cinematic-intro | D11 | 1080p, vertical | 6 s |
| godzilla-trailer | Godzilla | 1080p, vertical | ~33 s |
| godzilla-update-showcase | Godzilla | 1080p, vertical | ~26 s |
| godzilla-loading-screen | Godzilla | 1080p | ~43 s loop |
| social-ad | either | vertical, 1080p | ~16 s |
| youtube-short | either | vertical | ~16 s |
| tiktok | either | vertical | ~15 s |

Formats: 1080p, 1440p, 4K (rendered at full size, not upscaled) and 1080x1920 vertical. On vertical, keep text between
y 288 and 1248 and x 140 and 865; that's the part TikTok, Shorts and Reels don't cover with their buttons.

## QC

`preview` and `final` run `tools/qc.py` and stop on a FAIL. It checks size, fps and length, black or frozen frames,
clipping, true peak, loudness (-14 LUFS for finals), silence, whether every cut actually changes the picture, text
near the edges or under the vertical UI, how much of the frame is on-brand colour, and HyperFrames' own layout and
contrast checks. Always open `sheet.png` as well; the numbers don't catch ugly.

## Ground rules

- Only music and SFX we made (`tools/audio.py` synthesises them) or that come with a licence. No commercial songs,
  no in-game radio.
- Fonts from the brand kits only. Footage is ours; blur player names, IPs and staff UI.
- Copy says only what's true. No made-up player counts, reviews or benchmarks.
- D11 and Godzilla don't share assets.
- Paid AI generation (HeyGen, fal.ai, ElevenLabs and so on) only after the cost has been agreed.
- Render with `--workers 3` unless your machine has RAM to spare; a 1440p60 render is heavy.
