<p align="center">
  <img src="assets/cover.png" alt="Code Motion Studio" width="100%" />
</p>

# Code motion studio

Open-source AI agent skill and local 60fps HTML-to-MP4 engine for SaaS product launches, kinetic text explainers, and vertical social reels. Write scenes in plain HTML, CSS 3D, SVG, Canvas, or Three.js with zero framework boilerplate, zero paid video generators, and zero dropped frames.

Works with Claude Code, Antigravity, Codex, and Cursor.

## Why this exists

Code-driven motion videos usually break in four predictable ways:

- Framework lock-in forces heavy React/bundler setups before you can animate a single headline.
- Screen-recording CSS animations drops frames and drifts away from narration.
- Agents burn minutes rendering 1,000+ frames before anyone checks whether copy clips off screen or hides behind Reels UI.
- Default headless browser exports ship `yuv444p` pixel formats or missing `+faststart` atoms that turn into black screens on iPhones.

Code Motion Studio replaces that loop with a four-script deterministic pipeline centered on `window.renderAt(t)`:

1. `scripts/init_project.py` scaffolds `brief.json`, a visual approval sheet (`storyboard.html`), and a deterministic `scene.html` with a live browser scrubber.
2. `scripts/validate_scene.py` checks timeline continuity, shot copy density, and deterministic `renderAt(t)` purity before capture.
3. `scripts/storyboard_sheet.mjs` renders a labeled 6-frame proof sheet PNG (with optional Reels, TikTok, or Shorts HUD danger masks) in roughly two seconds.
4. `scripts/render_video.mjs` steps every frame across parallel headless Chromium workers and pipes directly into FFmpeg with broadcast-safe `yuv420p`, `bt709`, `tv` range, and `+faststart`.

## Measured local test

Run against the included 8-second `1080x1920` `60 fps` demo (`examples/demo-launch`, 480 total frames, 4 Chromium workers, `--crf 18`) and audited with [Shk2005/motion-preflight-qa](https://github.com/Shk2005/motion-preflight-qa):

| Metric | Measured output |
|---|---|
| Static validation (`validate_scene.py`) | `PASS` (0 fails, 0 warnings) |
| Resolution and cadence | `1080x1920` @ `60.0 fps` (480 frames) |
| Render wall time (4 workers) | `31.1 s` (`15.4` render fps) |
| Output file size | `4.24 MB` for `8.00 s` |
| Codec and pixel format | `h264` / `yuv420p` (`tv` range, `bt709`) |
| Mobile web startup (`moov`) | `faststart` (`moov` precedes `mdat`) |
| Video preflight gates (`audit_video.py`) | 7 / 7 video gates PASS (`WARN` on silent track until `--audio` is muxed) |

### Keyframe safe-zone proof sheet (`storyboard_sheet.mjs`)

<p align="center">
  <img src="assets/demo_contact_sheet.png" alt="Six-frame Reels safe-zone contact sheet" width="78%" />
</p>

## Quick install

Clone the repository and copy the skill into your agent's skills directory (for example `~/.claude/skills/code-motion-studio`):

```bash
git clone https://github.com/Shk2005/code-motion-studio.git
mkdir -p ~/.claude/skills/code-motion-studio
cp -R code-motion-studio/SKILL.md code-motion-studio/scripts code-motion-studio/references ~/.claude/skills/code-motion-studio/
```

Install Playwright once if it is not already available on your machine:

```bash
cd code-motion-studio
npm install playwright
npx playwright install chromium
```

Prerequisites: Node.js 20+, FFmpeg on `PATH`, and Python 3.9+ (standard library only, zero pip installs).

## Usage

```bash
# 1. Scaffold a new project (presets: reels, youtube, 4k, square)
python3 scripts/init_project.py \
  --dir ./projects/launch-reel \
  --title "Ship clean renders" \
  --preset reels \
  --fps 60 \
  --theme dark

# 2. Validate brief timings, word density, and window.renderAt(t) purity
python3 scripts/validate_scene.py ./projects/launch-reel

# 3. Generate a 6-frame safe-zone contact sheet in ~2 seconds
node scripts/storyboard_sheet.mjs \
  --html ./projects/launch-reel/scene.html \
  --out ./projects/launch-reel/contact_sheet.png \
  --frames 6 \
  --safe-zone reels

# 4. Render frame-locked 60fps broadcast MP4 across 4 workers
node scripts/render_video.mjs \
  --html ./projects/launch-reel/scene.html \
  --out ./projects/launch-reel/output.mp4 \
  --workers 4 \
  --crf 16
```

Add `--audio mix.wav` to `render_video.mjs` to mux AAC audio (`192 kbps`, `48 kHz`) cleanly in the final pass. Open `scene.html` directly in Chrome at any point to scrub frames manually; `?render=1` hides the scrub bar automatically during export.

## Pair with Motion Preflight QA

Run final 8-gate broadcast checks and two-pass `-14.0 LUFS` loudness mastering with [Shk2005/motion-preflight-qa](https://github.com/Shk2005/motion-preflight-qa). More motion tooling is listed on [agensi.io/creators/srinath-nanda-kumar](https://www.agensi.io/creators/srinath-nanda-kumar).

## License

MIT License.
