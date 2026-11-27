---
name: code-motion-studio
description: Build and render deterministic 60fps HTML-to-MP4 motion graphics, SaaS product launches, and vertical social explainers locally with zero paid video generators and zero framework lock-in. Enforces a storyboard-first approval gate, live browser scrubbing, 2-second keyframe safe-zone contact sheets, and multi-worker broadcast H.264 rendering (`yuv420p`, `bt709`, `+faststart`). Use whenever the user asks for a code-based promo video, SaaS launch animation, kinetic explainer, Reels/Shorts/YouTube motion graphic, or frame-accurate HTML video render.
---

# Code motion studio

Build motion graphics and product animations as plain HTML, CSS 3D, SVG, Canvas, or Three.js driven by a single deterministic clock (`window.renderAt(t)`), inspect every beat on a 2-second contact sheet, and render broadcast-safe MP4 files across parallel local workers.

No After Effects, no Remotion or HyperFrames boilerplate, and no paid AI video generators.

## Five-gate production workflow

Never jump straight to rendering 1,000+ frames. Follow these five gates in order.

### Gate 1: Brief and verified facts

Confirm five inputs before writing files:
- Subject, audience, and closing action (website, repo, app install, or callout).
- Format preset: `reels` (`1080x1920`), `youtube` (`1920x1080`), `4k` (`3840x2160`), or `square` (`1080x1080`).
- Length (typically 8 to 30 seconds) and frame rate (`30` or `60` fps).
- Visual direction from `references/visual-archetypes.md` plus any real brand logo, fonts, palette hex codes, or product screenshots supplied by the user.
- Voiceover or audio track, if any. When narration exists, measure spoken line timestamps first and derive shot boundaries from the voiceover rather than guessing durations.

Never invent product metrics, testimonials, customer counts, or fake dashboards. Use supplied facts or visible `[TBD]` placeholders until confirmed.

### Gate 2: Scaffold and storyboard sign-off

Generate a clean project folder using the stdlib Python initializer:

```bash
python3 scripts/init_project.py \
  --dir ./projects/launch-reel \
  --title "Ship clean renders" \
  --preset reels \
  --fps 60 \
  --theme dark
```

Edit `brief.json` with the exact shots, start/end timestamps, concise copy (keep each shot under 16 words total), and camera moves. Regenerate or update `storyboard.html`, screenshot it, and wait for explicit approval before coding the full scene or rendering video.

### Gate 3: Build deterministic `scene.html` and validate

Build the visual animation inside `scene.html` following `references/motion-contract.md`:
- Expose `window.DUR` (positive number in seconds), `window.SCENE_META` (`width`, `height`, `fps`, `title`), and `window.renderAt(t)` as a pure function of timestamp `t`.
- Drive every transform, opacity, clip-path, SVG stroke offset, or Canvas draw directly from `t`. Do not rely on CSS `@keyframes`, `setInterval`, `Date.now()`, or `Math.random()` inside `renderAt(t)`.
- Keep the interactive browser scrubber enabled by default so the user can drag frames in Chrome, and hide scrubber chrome automatically when `?render=1` is present.

Run static validation before capturing screenshots:

```bash
python3 scripts/validate_scene.py ./projects/launch-reel
```

Fix every `FAIL` and review any copy-density `WARN` before proceeding.

### Gate 4: Two-second keyframe contact sheet inspection

Capture 6 keyframes across the full timeline (with optional HUD safe-zone masks for vertical platforms):

```bash
node scripts/storyboard_sheet.mjs \
  --html ./projects/launch-reel/scene.html \
  --out ./projects/launch-reel/contact_sheet.png \
  --frames 6 \
  --safe-zone reels
```

Visually inspect `contact_sheet.png`. Confirm zero clipped text, zero off-center cards, clean contrast, and zero overlap with Reels, TikTok, or Shorts UI chrome before spending time on full rendering.

### Gate 5: Multi-worker broadcast render and delivery QA

Render the full MP4 across parallel Chromium workers piped straight into FFmpeg (`yuv420p`, `tv` color range, `bt709`, `+faststart`):

```bash
node scripts/render_video.mjs \
  --html ./projects/launch-reel/scene.html \
  --out ./projects/launch-reel/output.mp4 \
  --workers 4 \
  --crf 16
```

Add `--audio mix.wav` to mux voiceover or music during concatenation. For final 8-gate broadcast auditing and two-pass `-14.0 LUFS` loudness mastering, pass the rendered MP4 through `Shk2005/motion-preflight-qa` (`references/delivery-and-audio.md`).

## Requirements

- Node.js 20+ and Playwright (`npm install playwright` or set `PLAYWRIGHT_MODULE_PATH`).
- FFmpeg on `PATH` (for H.264 encoding and audio muxing).
- Python 3.9+ (standard library only, zero pip packages required).

## Reference files

- `references/motion-contract.md`: deterministic `renderAt(t)` specification, easing formulas, and browser preview rules.
- `references/visual-archetypes.md`: six visual archetypes, safe-zone pixel coordinates, and anti-template checks.
- `references/delivery-and-audio.md`: voiceover-first timeline alignment, audio muxing, and `motion-preflight-qa` handoff.
