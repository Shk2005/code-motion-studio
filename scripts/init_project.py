#!/usr/bin/env python3
"""Scaffold a deterministic code-motion project (brief.json, storyboard.html, scene.html)."""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

PRESETS = {
    "reels": {"width": 1080, "height": 1920, "label": "9:16 Vertical (Reels / Shorts / TikTok)"},
    "youtube": {"width": 1920, "height": 1080, "label": "16:9 HD (YouTube / SaaS Launch)"},
    "4k": {"width": 3840, "height": 2160, "label": "16:9 4K UHD"},
    "square": {"width": 1080, "height": 1080, "label": "1:1 Square Feed"},
}

THEMES = {
    "light": {
        "bg": "#F5F2EB",
        "surface": "#FDFCF9",
        "ink": "#15171A",
        "muted": "#5F5B54",
        "accent": "#007D92",
        "accentGlow": "rgba(0, 149, 173, 0.20)",
        "border": "rgba(21, 23, 26, 0.12)",
    },
    "dark": {
        "bg": "#0B0F14",
        "surface": "#121923",
        "ink": "#F5F2EB",
        "muted": "#9E9990",
        "accent": "#37CCE3",
        "accentGlow": "rgba(55, 204, 227, 0.22)",
        "border": "rgba(245, 242, 235, 0.14)",
    },
}


def default_brief(title: str, subtitle: str, preset_name: str, fps: int, theme_name: str) -> dict:
    preset = PRESETS[preset_name]
    palette = THEMES[theme_name]
    return {
        "title": title,
        "subtitle": subtitle,
        "preset": preset_name,
        "width": preset["width"],
        "height": preset["height"],
        "fps": fps,
        "durationSec": 8.0,
        "theme": theme_name,
        "palette": palette,
        "shots": [
            {
                "id": "01",
                "start": 0.0,
                "end": 2.4,
                "kicker": "Problem",
                "headline": "Video renders break on phones.",
                "subline": "Real-time captures drop frames and drift out of sync.",
                "metric": "0 dropped frames",
                "cameraMove": "Z-push from 0.92 to 1.00 with crisp reveal",
            },
            {
                "id": "02",
                "start": 2.4,
                "end": 5.4,
                "kicker": "Architecture",
                "headline": "Every frame runs on one clock.",
                "subline": "renderAt(t) steps HTML, CSS 3D, and SVG deterministically.",
                "metric": f"{fps} FPS locked",
                "cameraMove": "3D card plane tilt into glass telemetry module",
            },
            {
                "id": "03",
                "start": 5.4,
                "end": 8.0,
                "kicker": "Delivery",
                "headline": title,
                "subline": subtitle,
                "metric": "yuv420p · bt709",
                "cameraMove": "Settle to clean end slate with lockup",
            },
        ],
    }


def render_storyboard_html(brief: dict) -> str:
    pal = brief["palette"]
    cards = []
    for shot in brief["shots"]:
        dur = shot["end"] - shot["start"]
        words = len((shot["headline"] + " " + shot["subline"]).split())
        density_class = "warn" if words > 16 else "ok"
        cards.append(
            f"""
      <article class="shot-card">
        <div class="shot-top">
          <span class="shot-num">{html.escape(shot["id"])}</span>
          <span class="shot-time">{shot["start"]:.1f}s to {shot["end"]:.1f}s ({dur:.1f}s)</span>
        </div>
        <div class="shot-kicker">{html.escape(shot["kicker"])}</div>
        <h2>{html.escape(shot["headline"])}</h2>
        <p class="shot-sub">{html.escape(shot["subline"])}</p>
        <div class="shot-meta">
          <span>Camera: {html.escape(shot["cameraMove"])}</span>
          <span class="badge {density_class}">{words} words</span>
        </div>
      </article>"""
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Storyboard Approval - {html.escape(brief["title"])}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Plus Jakarta Sans", "Segoe UI", sans-serif;
    background: {pal["bg"]};
    color: {pal["ink"]};
    padding: 40px 32px 64px;
    line-height: 1.45;
  }}
  .wrap {{ max-width: 1120px; margin: 0 auto; }}
  header {{
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 16px;
    padding-bottom: 24px; border-bottom: 1px solid {pal["border"]}; margin-bottom: 28px;
  }}
  h1 {{ font-size: 32px; letter-spacing: -0.03em; }}
  .spec {{ font-size: 14px; color: {pal["muted"]}; font-weight: 600; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 18px; }}
  .shot-card {{
    background: {pal["surface"]}; border: 1px solid {pal["border"]}; border-radius: 14px;
    padding: 22px 24px; display: flex; flex-direction: column; gap: 10px;
  }}
  .shot-top {{ display: flex; justify-content: space-between; align-items: baseline; }}
  .shot-num {{ font-family: Georgia, serif; font-size: 34px; color: {pal["accent"]}; line-height: 1; }}
  .shot-time {{ font-size: 13px; color: {pal["muted"]}; font-variant-numeric: tabular-nums; }}
  .shot-kicker {{ font-size: 12px; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase; color: {pal["accent"]}; }}
  .shot-card h2 {{ font-size: 21px; letter-spacing: -0.02em; line-height: 1.2; }}
  .shot-sub {{ font-size: 14.5px; color: {pal["muted"]}; flex: 1; }}
  .shot-meta {{
    padding-top: 12px; border-top: 1px solid {pal["border"]};
    display: flex; justify-content: space-between; align-items: center; gap: 10px;
    font-size: 12.5px; color: {pal["muted"]};
  }}
  .badge {{ padding: 3px 9px; border-radius: 999px; font-weight: 700; font-size: 11.5px; }}
  .badge.ok {{ background: rgba(27, 110, 83, 0.14); color: #1B6E53; }}
  .badge.warn {{ background: rgba(184, 59, 46, 0.16); color: #B83B2E; }}
</style>
</head>
<body>
  <div class="wrap">
    <header>
      <div>
        <div class="shot-kicker">Storyboard sign-off</div>
        <h1>{html.escape(brief["title"])}</h1>
      </div>
      <div class="spec">{brief["width"]}x{brief["height"]} · {brief["fps"]} fps · {brief["durationSec"]:.1f}s · {len(brief["shots"])} shots</div>
    </header>
    <section class="grid">{"".join(cards)}
    </section>
  </div>
</body>
</html>
"""


def render_scene_html(brief: dict) -> str:
    pal = brief["palette"]
    brief_json = json.dumps(brief, indent=2)
    is_vertical = brief["height"] > brief["width"]
    pad_top = "16%" if is_vertical else "10%"
    pad_bottom = "24%" if is_vertical else "10%"
    pad_right = "17%" if is_vertical else "8%"
    pad_left = "7%" if is_vertical else "8%"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={brief["width"]}, initial-scale=1.0" />
<title>{html.escape(brief["title"])} - Deterministic Motion Scene</title>
<style>
  :root {{
    --bg: {pal["bg"]};
    --surface: {pal["surface"]};
    --ink: {pal["ink"]};
    --muted: {pal["muted"]};
    --accent: {pal["accent"]};
    --glow: {pal["accentGlow"]};
    --border: {pal["border"]};
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 100%;
    height: 100%;
    overflow: hidden;
    background: var(--bg);
    color: var(--ink);
    font-family: "Plus Jakarta Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .stage {{
    position: relative;
    width: 100vw;
    height: 100vh;
    overflow: hidden;
    perspective: 1400px;
    background: var(--bg);
  }}
  .dot-grid {{
    position: absolute;
    inset: -40px;
    background-image: radial-gradient(circle, var(--border) 1.3px, transparent 1.3px);
    background-size: 28px 28px;
    will-change: transform;
  }}
  .orb {{
    position: absolute;
    border-radius: 50%;
    pointer-events: none;
    will-change: transform;
  }}
  .orb-a {{
    width: 72vmax;
    height: 72vmax;
    right: -18vmax;
    top: -16vmax;
    background: radial-gradient(circle, var(--glow) 0%, transparent 68%);
  }}
  .orb-b {{
    width: 58vmax;
    height: 58vmax;
    left: -18vmax;
    bottom: -18vmax;
    background: radial-gradient(circle, rgba(214, 192, 158, 0.16) 0%, transparent 70%);
  }}
  .safe-frame {{
    position: absolute;
    inset: {pad_top} {pad_right} {pad_bottom} {pad_left};
    display: flex;
    flex-direction: column;
    justify-content: center;
    transform-style: preserve-3d;
  }}
  .shot-layer {{
    position: absolute;
    inset: 0;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 24px;
    opacity: 0;
    will-change: transform, opacity;
  }}
  .kicker {{
    font-size: clamp(14px, 1.5vmax, 22px);
    font-weight: 700;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: var(--accent);
  }}
  .headline {{
    font-size: clamp(46px, 5.4vmax, 92px);
    font-weight: 800;
    line-height: 1.03;
    letter-spacing: -0.036em;
    color: var(--ink);
    max-width: 14ch;
  }}
  .subline {{
    font-size: clamp(20px, 2.2vmax, 34px);
    font-weight: 500;
    line-height: 1.38;
    color: var(--muted);
    max-width: 34ch;
  }}
  .plate {{
    margin-top: 10px;
    align-self: flex-start;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 20px 28px;
    box-shadow: 0 24px 48px -20px rgba(0, 0, 0, 0.24);
    display: inline-flex;
    align-items: baseline;
    gap: 18px;
  }}
  .plate-num {{
    font-family: Georgia, "Instrument Serif", serif;
    font-style: italic;
    font-size: clamp(32px, 3.8vmax, 56px);
    line-height: 0.9;
    color: var(--accent);
  }}
  .plate-metric {{
    font-family: "IBM Plex Mono", ui-monospace, monospace;
    font-size: clamp(15px, 1.6vmax, 24px);
    font-weight: 600;
    color: var(--ink);
  }}

  /* Live browser scrubber (automatically hidden during ?render=1 export) */
  .scrubber {{
    position: fixed;
    left: 20px;
    right: 20px;
    bottom: 18px;
    z-index: 999;
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 16px;
    border-radius: 999px;
    background: rgba(15, 20, 27, 0.88);
    color: #F5F2EB;
    backdrop-filter: blur(12px);
    font-size: 13px;
    font-weight: 600;
  }}
  .scrubber button {{
    background: #0095AD;
    color: #FFFFFF;
    border: none;
    border-radius: 999px;
    padding: 6px 14px;
    font-weight: 700;
    cursor: pointer;
  }}
  .scrubber input[type="range"] {{ flex: 1; accent-color: #37CCE3; }}
  .scrubber .tc {{ font-family: ui-monospace, monospace; min-width: 92px; text-align: right; }}
  body.render-mode .scrubber {{ display: none !important; }}
</style>
</head>
<body>
  <div class="stage" id="stage">
    <div class="dot-grid" id="grid"></div>
    <div class="orb orb-a" id="orbA"></div>
    <div class="orb orb-b" id="orbB"></div>
    <div class="safe-frame" id="safeFrame"></div>
  </div>

  <div class="scrubber" id="scrubber">
    <button type="button" id="playBtn">Play</button>
    <input type="range" id="seekBar" min="0" max="1" step="0.001" value="0" />
    <span class="tc" id="timecode">0.00s</span>
  </div>

<script>
const BRIEF = {brief_json};

// Deterministic easing primitives
const clamp = (v, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, v));
const easeOutExpo = (x) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * clamp(x)));
const easeInOutQuart = (x) => {{
  const t = clamp(x);
  return t < 0.5 ? 8 * t * t * t * t : 1 - Math.pow(-2 * t + 2, 4) / 2;
}};

const safeFrame = document.getElementById('safeFrame');
const gridEl = document.getElementById('grid');
const orbA = document.getElementById('orbA');
const orbB = document.getElementById('orbB');

// Build deterministic shot DOM nodes from brief
const shotNodes = BRIEF.shots.map((shot) => {{
  const el = document.createElement('div');
  el.className = 'shot-layer';
  el.innerHTML = `
    <div class="kicker">${{shot.kicker}}</div>
    <h1 class="headline">${{shot.headline}}</h1>
    <p class="subline">${{shot.subline}}</p>
    <div class="plate">
      <span class="plate-num">${{shot.id}}</span>
      <span class="plate-metric">${{shot.metric}}</span>
    </div>
  `;
  safeFrame.appendChild(el);
  return {{ shot, el }};
}});

// Required deterministic motion contract
window.DUR = BRIEF.durationSec;
window.SCENE_META = {{
  title: BRIEF.title,
  width: BRIEF.width,
  height: BRIEF.height,
  fps: BRIEF.fps,
  preset: BRIEF.preset,
}};

window.renderAt = function renderAt(tSec) {{
  const t = clamp(tSec, 0, window.DUR);
  const progress = t / window.DUR;

  // Continuous parallax field across the full timeline
  gridEl.style.transform = `translate3d(${{(-progress * 26).toFixed(2)}}px, ${{(-progress * 18).toFixed(2)}}px, 0)`;
  orbA.style.transform = `translate3d(${{(Math.sin(progress * Math.PI) * -42).toFixed(2)}}px, ${{(progress * 34).toFixed(2)}}px, 0)`;
  orbB.style.transform = `translate3d(${{(progress * 44).toFixed(2)}}px, ${{(Math.cos(progress * Math.PI) * -28).toFixed(2)}}px, 0)`;

  for (let i = 0; i < shotNodes.length; i++) {{
    const {{ shot, el }} = shotNodes[i];
    const span = Math.max(0.01, shot.end - shot.start);
    const local = (t - shot.start) / span;
    const isLast = i === shotNodes.length - 1;

    if (t < shot.start - 0.15 || (!isLast && t > shot.end + 0.15)) {{
      el.style.opacity = '0';
      el.style.visibility = 'hidden';
      continue;
    }}

    el.style.visibility = 'visible';
    const enterP = easeOutExpo((t - shot.start) / 0.42);
    const exitP = isLast ? 0 : easeInOutQuart((t - (shot.end - 0.30)) / 0.30);

    const opacity = clamp(enterP * (1 - exitP));
    const yIn = (1 - enterP) * 44;
    const yOut = -exitP * 38;
    const scale = 0.96 + enterP * 0.04 - exitP * 0.03;
    const rotX = (1 - enterP) * 6 - exitP * 5;

    el.style.opacity = opacity.toFixed(4);
    el.style.transform = `translate3d(0, ${{(yIn + yOut).toFixed(2)}}px, 0) scale(${{scale.toFixed(4)}}) rotateX(${{rotX.toFixed(2)}}deg)`;
  }}
}};

// Interactive browser preview scrubber (disabled automatically under ?render=1)
const params = new URLSearchParams(window.location.search);
const isRenderMode = params.get('render') === '1';
if (isRenderMode) {{
  document.body.classList.add('render-mode');
  window.renderAt(0);
}} else {{
  const seekBar = document.getElementById('seekBar');
  const playBtn = document.getElementById('playBtn');
  const tcEl = document.getElementById('timecode');
  let playing = false;
  let curT = 0;
  let lastWall = 0;

  const paint = (t) => {{
    curT = clamp(t, 0, window.DUR);
    window.renderAt(curT);
    seekBar.value = (curT / window.DUR).toFixed(4);
    tcEl.textContent = `${{curT.toFixed(2)}}s / ${{window.DUR.toFixed(1)}}s`;
  }};

  const tick = (now) => {{
    if (!playing) return;
    if (!lastWall) lastWall = now;
    const dt = (now - lastWall) / 1000;
    lastWall = now;
    const next = curT + dt;
    paint(next > window.DUR ? 0 : next);
    requestAnimationFrame(tick);
  }};

  playBtn.addEventListener('click', () => {{
    playing = !playing;
    playBtn.textContent = playing ? 'Pause' : 'Play';
    lastWall = 0;
    if (playing) requestAnimationFrame(tick);
  }});
  seekBar.addEventListener('input', (e) => {{
    playing = false;
    playBtn.textContent = 'Play';
    paint(Number(e.target.value) * window.DUR);
  }});
  window.addEventListener('keydown', (e) => {{
    if (e.code === 'Space') {{
      e.preventDefault();
      playBtn.click();
    }}
  }});
  paint(0.6);
}}
</script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Scaffold a Code Motion Studio project.")
    parser.add_argument("--dir", required=True, help="Target project directory")
    parser.add_argument("--title", default="Code Motion Studio", help="Project title")
    parser.add_argument(
        "--subtitle",
        default="Deterministic 60fps HTML-to-MP4 motion scenes.",
        help="Closing shot subtitle",
    )
    parser.add_argument("--preset", choices=sorted(PRESETS.keys()), default="reels")
    parser.add_argument("--fps", type=int, default=60)
    parser.add_argument("--theme", choices=sorted(THEMES.keys()), default="dark")
    args = parser.parse_args()

    out_dir = Path(args.dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    brief = default_brief(args.title, args.subtitle, args.preset, args.fps, args.theme)
    (out_dir / "brief.json").write_text(json.dumps(brief, indent=2) + "\n", encoding="utf-8")
    (out_dir / "storyboard.html").write_text(render_storyboard_html(brief), encoding="utf-8")
    (out_dir / "scene.html").write_text(render_scene_html(brief), encoding="utf-8")

    print(f"Scaffolded {args.preset} ({brief['width']}x{brief['height']} @ {args.fps}fps) in {out_dir}")
    print("Files created: brief.json, storyboard.html, scene.html")


if __name__ == "__main__":
    main()
