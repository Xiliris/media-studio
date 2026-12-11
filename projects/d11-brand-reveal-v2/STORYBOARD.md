# D11 Brand Reveal V2 — storyboard

V1 stays untouched in `projects/d11-brand-reveal`. V2 keeps the logo, Sora/Inter/JetBrains Mono, the navy and
electric-blue palette and the light-thread transition into the finale, and changes how the film moves:

- One continuous space instead of scenes fading to an empty background: the camera pushes, whips, cranes and dives
  from one scene into the next. A persistent floor grid, haze and dust tie the shots together.
- Real d11_ui components, captured at 4x (`media/d11/ui4x`), shown big and in close-up; the camera reframes
  between close-ups while it moves.
- Theme changes recolour the whole frame, not only the panels: the blade wipes the panels, a giant preset name and
  the background tint together, with a flash and a camera punch on each one.
- Word-by-word masked typography, slams and rail moves instead of letter fades.
- Four product benefits, each one stated on the website or visible in the product.
- A larger 3D ecosystem with a camera crane, and a CTA with an actual button.

## 16:9 · 36 s · 2560x1440 60 fps · 120 bpm

| time | shot | copy |
|---|---|---|
| 0.0–4.2 | Particles rush into the logo (locks 1.6 s), facet lines, flare. Camera pushes into the gem; it floods the frame blue | A new standard is coming. |
| 3.7–12.4 | Out of the blue: real UI in deep 3D, foreground/background parallax. Camera: wide drift → close-up of the settings panel → close-up of the slots and dialog → pull back. Theme changes at 6.0 / 7.6 / 9.2 (Modern → Tactical → Minimal → Classic): blade, flash, punch, tint, giant preset name. Whip pan out | Your server. Your identity. |
| 11.9–20.4 | Benefit rail, the camera trucks along it with motion blur (one beat per bar): 01 settings panel + "Saved" toast; 02 first-start checklist; 03 Qbox/QBCore/ESX into D11 Core with the real `framework: qbx (auto)` line; 04 buttons, slots and token values. Crane up | Configure in-game. / Installs itself. / Qbox. QBCore. ESX. / One theme. Every component. |
| 19.9–27.4 | Ecosystem from above, 1.3x bigger than V1: D11 Core and six modules (all SOON), camera tilts down while it orbits; standalone split, then connected pulses; dive into the core | Standalone by design. / Better together. |
| 27.0–30.0 | UI tunnel: components from all four themes fly past the lens; the line collapses into one point of light that stretches into the thread | Built for performance. / Designed for freedom. |
| 30.0–36.0 | Thread → logo reveal, wordmark, subline, CTA button with a sheen, URL, slow push, fade | D11 DEVELOPMENT / The next generation of FiveM development. / D11 Essentials. Free, forever. / button VISIT D11DEVELOPMENT.COM |

## 9:16 TikTok · 15 s · 1080x1920 60 fps (its own composition)

| time | shot | copy |
|---|---|---|
| 0.0–1.2 | Hook: opens on a huge settings panel flipping through four themes in under a second, slams | ONE UI. / EVERY STYLE. |
| 1.2–4.4 | Close-ups, camera pushes, two dramatic theme changes | Your server. / Your identity. |
| 4.4–9.2 | Vertical benefit rail, 1.6 s each | Configure in-game. / Installs itself. / Qbox. QBCore. ESX. |
| 9.2–11.8 | Modules cascade around D11 Core | Better together. |
| 11.8–15.0 | Small logo, wordmark, CTA button, URL | D11 Essentials. Free, forever. / button VISIT D11DEVELOPMENT.COM |

All type inside x 140–865, y 288–1248. Big decorative UI may run past the zone.

## Facts used
- Qbox, QBCore and ESX support; auto install (tables and items on first start); full configuration in game, saved
  live, no config files; D11 Essentials "Free forever" (site catalogue); d11_core auto-detects the framework (`framework: qbx (auto)` is its own log line).
  All from d11development.com or the product itself.
- Modules are shown as SOON. No numbers, benchmarks or reviews.
- Gameplay: there is no D11 in-game footage yet, and Godzilla footage can't go into D11 pieces. Drop clips into
  `media/d11/gameplay/*.mp4` and rebuild: they appear behind the benefit rail.

## Check before final
Snapshots at every cut and theme change, both formats; `hyperframes check`; QC report and sheet; review in
`review.cmd d11-brand-reveal-v2`; render only after sign-off.
