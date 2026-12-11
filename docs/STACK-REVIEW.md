# Stack review (11.12.2026)

Every requested repository was cloned shallow into a quarantine folder and read before anything was installed: licence,
dependencies, install scripts, network endpoints, API-key use and overlap with what this PC already has. Nothing from them was
executed during review. Patterns searched: pipe-to-shell, `Invoke-Expression`, base64 decode-and-run, scheduled tasks,
registry writes, `postinstall`/`preinstall`, global npm installs. None of the repos contained malicious patterns.

## Decisions

| Repository | Licence | What it is | Decision |
|---|---|---|---|
| heygen-com/hyperframes | Apache-2.0 | HTML/GSAP → deterministic MP4 renderer + agent skills, lint/layout/contrast/safe-area checks, local Kokoro TTS | **Installed** as the one motion-graphics engine. CLI pinned to 0.10.33 in `tools/hf` (`--ignore-scripts`), run on a portable Node 22.24 (SHA-256 verified) because it needs Node ≥ 22.19 and the system has 20.11. Skills `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use` copied to `~/.claude/skills`. Telemetry off (`HYPERFRAMES_NO_TELEMETRY`, `DO_NOT_TRACK`). `media-use` pushes HeyGen sign-in and says not to mention prices: overridden by the master skill and a 0-credit limit file in every project. Not installed: `reverse-any-video` (remakes other people's videos), `figma`, `slideshow`, `remotion-to-hyperframes`, `style-sampling`. The bundled `changelog-video` fonts (TT Norms Pro, ABC Solar Display) are commercial and were not copied. |
| kajisho5/ffmpeg-skill | MIT | 41 local FFmpeg tools, Python stdlib, MCP optional | **Installed** (`~/.claude/skills/ffmpeg-skill`, copied from the reviewed clone, not `npx`). Only network reference is a version check URL. Covers cutting, reframing, captions, loudness, colour, stabilise, denoise, redact, exports. |
| salomonMuriel/media-production-skills | MIT | director / scriptwriting / voice / image / sound skills | **Installed** `scriptwriting` and `sound-design` (local, no keys). `video-director` kept in `vendor/` as process reference only (it is Remotion-based). `voice-direction` (ElevenLabs) and `image-generation` (OpenAI/Gemini/FLUX) not installed: paid APIs. |
| vibegameengine/video-motion-craft | MIT (+Apache notices) | motion "case law", beat sync, sound design, game capture, review checklist; Remotion code | **Vendored** to `vendor/video-motion-craft` as reference; not installed as a skill because it routes to Remotion and would compete with the master skill. |
| mromidev/claude-blender-skills | MIT | Blender film workflows (car film, FPV drone, forest) | **Vendored** to `vendor/blender-skills`. Blender is not installed; it is the route for photoreal 3D only (ask before `winget install BlenderFoundation.Blender`). Note `dl_ph.py` downloads Poly Haven assets (CC0) and one skill uses ElevenLabs (paid, optional). |
| remotion-dev/skills | none in repo (Remotion itself: company licence above 3 people) | Remotion API skills | **Not installed.** Redundant with HyperFrames (both render HTML/React frames in Chrome) and Remotion needs a paid company licence for larger teams. |
| faisalfaisu/claude-video-skills | NOASSERTION (MIT core + bundled third-party) | 178 MB bundle repackaging HyperFrames skills and others; installer overwrites same-named skills | **Not installed.** Mostly duplicates HyperFrames; mixed licences; several skills call paid keys (Atlas Cloud, Gemini, upload-post). |
| higgsfield-ai/higgsfield-video-engineer | MIT | WebGPU path tracer for code-drawn films | **Not installed.** Needs Node 22.12 + its own renderer; niche (felt/clay films) and overlaps Three.js-in-HyperFrames and Blender. Revisit for stylised 3D. |
| higgsfield-ai/skills | MIT | Higgsfield cloud generation (video/image/brandkit) | **Not installed.** Every useful skill bills Higgsfield credits. Possible paid route with approval + estimate. |
| krowten/claude-media-generation | MIT | fal.ai image/SVG/video generation (+ offline process-image/video) | **Not installed.** Generation is paid (fal.ai); the offline parts duplicate ffmpeg-skill. Needs Bun. Possible paid route with approval. |

## Also installed

- Python venv `.venv` (system site-packages reused): `faster-whisper 1.2.1` (MIT), `fonttools` + `brotli` (MIT), `kokoro-onnx` (MIT; Kokoro-82M weights Apache-2.0, downloaded once), `soundfile`, `nvidia-cublas-cu12` / `nvidia-cudnn-cu12` (NVIDIA EULA, redistributable runtime) for Whisper on the GPU.
- npm (in `tools/hf`, `--ignore-scripts`): `gsap 3.15.0` (GreenSock standard no-charge licence, commercial use allowed), `@fontsource/{sora,inter,oswald,barlow,jetbrains-mono}` (OFL-1.1).
- Already present and reused: FFmpeg 8.0.1 (NVENC h264/hevc/av1), Python 3.11 + numpy/scipy/opencv/Pillow, Playwright 1.65 + Chromium, edge-tts.

## Open items

- FFmpeg 8.0.1 predates the fix for CVE-2026-8461 (MagicYUV decoder, fixed in 8.0.3). Only matters when decoding untrusted
  MagicYUV files, but `winget upgrade Gyan.FFmpeg` is recommended.
- edge-tts uses Microsoft's online read-aloud service without a commercial licence: fine for drafts and organic posts; for
  paid ads use Kokoro (English) or a licensed voice.
- Remotion, Higgsfield, fal.ai, HeyGen, ElevenLabs: available as paid routes only after approval with a cost estimate.
