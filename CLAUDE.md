# Media Studio: D11 Development + Godzilla Roleplay (shared repo)

Video studio driven by Claude Code. All production rules are in the project skill
`.claude/skills/media-studio/SKILL.md`; load it for any video, trailer, thumbnail, voiceover or review-note task.
Commands and layout: `README.md`.

## First time on a machine
`setup.cmd` (Python venv, Playwright Chromium, portable Node 22, HyperFrames CLI). Python is `.venv\Scripts\python`.
FFmpeg must be on PATH.

## Working together
1. `git pull` before you start.
2. Watch and comment before rendering: `review.cmd <slug>` opens http://127.0.0.1:8411/review/ (live player, waveform,
   timestamped notes saved in `projects/<slug>/review-notes.json`).
3. "Pogledaj bilješke" / "check the notes": fix every `status: "open"` note, write `reply` (what changed), set
   `status: "done"`, rebuild the project (`py projects/<slug>/build.py` or `py tools/studio.py build <slug>`).
4. Commit source and notes, push. Renders, qc output and machine folders are ignored; mp4/mov/wav go through Git LFS.
5. Final render only after the project owner approves in Review. Deliver finals outside git.

## Never
- Paid generation APIs (HeyGen, fal.ai, ElevenLabs, OpenAI/Gemini image/video, HyperFrames cloud) without the owner's approval.
- Unlicensed music, fonts, stock or other people's footage.
- Invented numbers, reviews or features in copy.
- Mixing D11 and Godzilla brand assets.
- Commits with AI co-author / "Generated with" lines.
