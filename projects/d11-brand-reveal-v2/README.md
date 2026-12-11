# D11 Brand Reveal V2

36 s commercial (2560x1440, 60 fps) and its own 15 s TikTok cut (1080x1920, 60 fps). V1 is untouched in
`projects/d11-brand-reveal`. Shot list and the facts the copy relies on: `STORYBOARD.md`.

```
py projects/d11-brand-reveal-v2/build.py          both cuts: assets, index.html, cues.json, score.wav
review.cmd d11-brand-reveal-v2                     watch and leave notes before rendering
py projects/d11-brand-reveal-v2/render.py          finals + loudness + QC -> renders/
```

| file | what it holds |
|---|---|
| build.py | TIMING for both cuts, layout of every shot, copy, sound cues |
| timeline16.js / timelineTT.js | camera moves and animation for each cut |
| v2lib.js | word-by-word type, camera punch, flash, motion blur |
| v2.css | look on top of `templates/_shared/d11cine/d11cine.css` |
| score.py | synthesised music and sound design, built from `<o>/cues.json` |
| thumbnail/thumb.html | YouTube thumbnail (V1 design, spacing tightened) |

The UI comes from `media/d11/ui4x`: real d11_ui captured at 4x (`tools/capture_d11ui.py --scale 4 --out media/d11/ui4x`).
To add gameplay, put clips in `media/d11/gameplay/*.mp4` and rebuild. The first one plays behind the benefit rail.
