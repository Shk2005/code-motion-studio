# Deterministic motion contract

Screen-recording a live browser animation drops frames whenever garbage collection, font rasterization, or GPU compositing spikes. Code Motion Studio avoids dropped frames by turning every scene into a pure function of time `t`.

## Required globals on `window`

Every `scene.html` must define two required globals and one optional metadata object:

```js
window.DUR = 8.0; // Total video duration in seconds (must be > 0)

window.SCENE_META = {
  title: 'Product launch',
  width: 1920,
  height: 1080,
  fps: 60,
  preset: 'youtube',
};

window.renderAt = function renderAt(tSec) {
  // Mutate DOM, SVG, Canvas, or Three.js deterministically for timestamp tSec
};
```

## Rules for frame-accurate rendering

1. Never use CSS `@keyframes` or CSS `transition` properties for animated elements. The headless renderer jumps directly to frame `f = 0, 1, 2, ...` across multiple workers in parallel; real-time CSS animations ignore `tSec` and produce mismatched cuts at worker boundaries.
2. Never call `Date.now()`, `performance.now()`, or `Math.random()` inside `renderAt(t)`. For procedural particle motion or subtle camera drift, use deterministic math (`Math.sin`, `Math.cos`, or a seeded hash function of index and `t`).
3. Keep all layout transforms GPU-composited (`translate3d`, `scale`, `rotateX/Y/Z`, `opacity`, `clip-path`). Avoid animating `top`, `left`, `width`, or `height` per frame.
4. Hide interactive preview controls whenever `?render=1` is present in `window.location.search`. Both `storyboard_sheet.mjs` and `render_video.mjs` append `render=1` automatically.
5. Wait for custom fonts via `document.fonts.ready` (handled automatically by the renderer before frame 0 is captured). Self-host local font files or load commercial-safe fonts cleanly before capture.

## Recommended easing primitives

Drop these pure helpers directly into any scene:

```js
const clamp = (v, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, v));
const remap = (t, a, b) => clamp((t - a) / Math.max(1e-6, b - a));
const easeOutExpo = (x) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * clamp(x)));
const easeInOutQuart = (x) => {
  const t = clamp(x);
  return t < 0.5 ? 8 * t * t * t * t : 1 - Math.pow(-2 * t + 2, 4) / 2;
};
const springOut = (x, damping = 8, freq = 10) => {
  const t = clamp(x);
  if (t === 0 || t === 1) return t;
  return 1 - Math.exp(-damping * t) * Math.cos(freq * t);
};
```

## Parallel worker math

`render_video.mjs` partitions total frames `[0, Math.round(DUR * fps))` evenly across `--workers` independent Chromium tabs. Because `renderAt(t)` has zero hidden temporal state, worker 3 starting at frame 360 renders the exact same pixel output as a single-threaded run reaching frame 360 sequentially.
