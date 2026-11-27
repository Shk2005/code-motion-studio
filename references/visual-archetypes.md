# Visual archetypes and safe-area framing

Pick one distinct visual system per brand or video so outputs stay recognizable and never look like recycled templates.

## Six starting archetypes

| Archetype | Canvas & ink | Motion rhythm | Best fit |
|---|---|---|---|
| Editorial paper | Warm ivory (`#F5F2EB`), deep ink (`#15171A`), single muted accent | Calm exponential glides, 1px hairline wipes | Founder explainers, research breakdowns, B2B stories |
| Obsidian telemetry | Deep charcoal (`#0B0F14`), crisp light ink (`#F5F2EB`), luminous cyan/emerald accent | Snappy spring locks, crisp numeric counters | Dev tools, AI infrastructure, SaaS launches |
| Swiss kinetic type | Pure white (`#FFFFFF`), high-contrast black, bold vermilion or cobalt accent | Staccato beat cuts, masked scale reveals | 10-second ad hooks, event announcements |
| 3D product stage | Subtle studio gradient, real high-res UI screenshots tilted in CSS 3D or Three.js | Continuous single-camera dolly and perspective sweeps | App walkthroughs, feature launches |
| Tactile split-frame | Asymmetric 40/60 light and dark split panels | Synchronized opposing slide masks | Before-and-after benchmarks, product comparisons |
| Monochrome print | Newsprint grey (`#EAE6DF`), matte black ink, zero glow | Measured editorial pacing with serif pull-numbers | Annual recaps, technical post-mortems |

## Platform safe-area pixel coordinates

Keep all critical headlines, metrics, and CTAs inside the title-safe rectangle while letting ambient backgrounds bleed edge to edge.

| Preset | Resolution | Top danger zone | Bottom danger zone | Right danger zone | Safe title box |
|---|---|---|---|---|---|
| Instagram Reels (`reels`) | `1080x1920` | Top 14% (`269 px`) | Bottom 22% (`422 px`) | Right 16% (`173 px`) | `54, 269` to `907, 1498` (`853x1229`) |
| TikTok (`tiktok`) | `1080x1920` | Top 12% (`230 px`) | Bottom 25% (`480 px`) | Right 18% (`194 px`) | `54, 230` to `886, 1440` (`832x1210`) |
| YouTube Shorts (`shorts`) | `1080x1920` | Top 14% (`269 px`) | Bottom 24% (`461 px`) | Right 16% (`173 px`) | `54, 269` to `907, 1459` (`853x1190`) |
| YouTube / SaaS HD (`youtube`) | `1920x1080` | Top 8% (`86 px`) | Bottom 10% (`108 px`) | Right 6% (`115 px`) | `115, 86` to `1805, 972` (`1690x886`) |
| Square social (`square`) | `1080x1080` | Top 8% (`86 px`) | Bottom 10% (`108 px`) | Right 8% (`86 px`) | `86, 86` to `994, 972` (`908x886`) |

## Anti-template checklist

Review `contact_sheet.png` against these checks before running a full video render:

- Keep each shot under 16 visible words; split longer explanations into two consecutive beats.
- Use one primary visual focal element per beat instead of stacking cards, tables, and callouts on top of one another.
- Skip persistent corner watermarks, slide counters (`01 / 06`), pulsing status dots, and decorative emojis across the middle of the video; place the brand lockup cleanly on the closing slate.
- Transition between shots with continuous motion (scale, perspective tilt, clip-path mask, or camera slide) instead of hard black fades.
