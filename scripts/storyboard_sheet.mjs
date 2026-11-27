#!/usr/bin/env node
/**
 * Code Motion Studio - Fast Keyframe Contact Sheet & Safe-Zone Inspector
 *
 * Captures 6 key timestamps from any deterministic scene.html (?render=1)
 * and composites a labeled proof sheet PNG in ~2 seconds before full rendering.
 *
 * Usage:
 *   node scripts/storyboard_sheet.mjs --html scene.html --out contact_sheet.png \
 *     [--width 1080] [--height 1920] [--frames 6] [--safe-zone reels|tiktok|shorts|none]
 */
import fs from 'fs';
import os from 'os';
import path from 'path';
import { execSync } from 'child_process';
import { createRequire } from 'module';

const require = createRequire(import.meta.url);

function loadPlaywright() {
  const candidates = [
    process.env.PLAYWRIGHT_MODULE_PATH,
    'playwright',
    'playwright-core',
    path.join(process.cwd(), 'node_modules', 'playwright'),
    path.join(process.cwd(), 'node_modules', 'playwright-core'),
  ].filter(Boolean);

  try {
    const globalRoot = execSync('npm root -g', { encoding: 'utf-8', stdio: ['ignore', 'pipe', 'ignore'] }).trim();
    if (globalRoot) {
      candidates.push(path.join(globalRoot, 'playwright'), path.join(globalRoot, 'playwright-core'));
    }
  } catch {
    // Ignore global npm lookup failure
  }

  for (const mod of candidates) {
    try {
      return require(mod);
    } catch {
      // Try next candidate
    }
  }
  throw new Error(
    'Playwright not found. Install it with `npm install playwright` or set PLAYWRIGHT_MODULE_PATH.'
  );
}

const SAFE_ZONES = {
  reels: { top: 0.14, bottom: 0.22, right: 0.16, left: 0.05, label: 'Reels 9:16 safe box' },
  tiktok: { top: 0.12, bottom: 0.25, right: 0.18, left: 0.05, label: 'TikTok 9:16 safe box' },
  shorts: { top: 0.14, bottom: 0.24, right: 0.16, left: 0.05, label: 'Shorts 9:16 safe box' },
  none: null,
};

const argv = process.argv.slice(2);
const opt = (k, d = null) => {
  const i = argv.indexOf(k);
  return i >= 0 && i + 1 < argv.length ? argv[i + 1] : d;
};

const htmlPath = path.resolve(opt('--html', ''));
const outPath = path.resolve(opt('--out', 'contact_sheet.png'));
const COUNT = Math.max(2, Math.min(12, Number(opt('--frames', '6'))));
const SAFE_KEY = (opt('--safe-zone', 'none') || 'none').toLowerCase();

if (!htmlPath || !fs.existsSync(htmlPath)) {
  console.error('Usage: storyboard_sheet.mjs --html <scene.html> --out <sheet.png> [--width W] [--height H] [--frames 6] [--safe-zone reels|tiktok|shorts|none]');
  process.exit(2);
}

const { chromium } = loadPlaywright();
const launchArgs = [
  ...(process.platform === 'darwin' ? ['--use-angle=metal'] : []),
  '--font-render-hinting=none',
  '--force-color-profile=srgb',
];

const browser = await chromium.launch({ headless: true, args: launchArgs });
try {
  // Probe dimensions & duration from scene metadata when not overridden
  const probePage = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  await probePage.goto('file://' + htmlPath + '?render=1', { waitUntil: 'networkidle' });
  const meta = await probePage.evaluate(() => ({
    dur: window.DUR,
    width: window.SCENE_META?.width || 1080,
    height: window.SCENE_META?.height || 1920,
    fps: window.SCENE_META?.fps || 60,
    title: window.SCENE_META?.title || document.title,
  }));
  await probePage.close();

  const W = Number(opt('--width', String(meta.width)));
  const H = Number(opt('--height', String(meta.height)));
  const DUR = Number(meta.dur);
  if (!(DUR > 0)) throw new Error(`Invalid window.DUR (${meta.dur}) in ${htmlPath}`);

  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  await page.goto('file://' + htmlPath + '?render=1', { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);

  const times = Array.from({ length: COUNT }, (_, i) => {
    if (i === 0) return Math.min(0.35, DUR * 0.08);
    if (i === COUNT - 1) return Math.max(0, DUR - 0.15);
    return Number(((DUR * i) / (COUNT - 1)).toFixed(3));
  });

  const shots = [];
  for (const t of times) {
    await page.evaluate((ts) => window.renderAt(ts), t);
    const buf = await page.screenshot({ type: 'jpeg', quality: 90 });
    shots.push({
      t,
      frame: Math.round(t * meta.fps),
      dataUri: 'data:image/jpeg;base64,' + buf.toString('base64'),
    });
  }
  await page.close();

  const cols = COUNT <= 4 ? COUNT : 3;
  const rows = Math.ceil(COUNT / cols);
  const aspect = W / H;
  const tileW = aspect < 1 ? 300 : 480;
  const tileH = Math.round(tileW / aspect);
  const sheetW = cols * tileW + (cols + 1) * 28;
  const sheetH = 88 + rows * (tileH + 46) + 28;

  const zone = SAFE_ZONES[SAFE_KEY] || null;
  const overlayCss = zone
    ? `
      .sz-top { position:absolute; top:0; left:0; right:0; height:${(zone.top * 100).toFixed(1)}%; background:rgba(212,88,74,0.28); border-bottom:1px dashed rgba(212,88,74,0.85); }
      .sz-bot { position:absolute; bottom:0; left:0; right:0; height:${(zone.bottom * 100).toFixed(1)}%; background:rgba(212,88,74,0.28); border-top:1px dashed rgba(212,88,74,0.85); }
      .sz-right { position:absolute; top:${(zone.top * 100).toFixed(1)}%; bottom:${(zone.bottom * 100).toFixed(1)}%; right:0; width:${(zone.right * 100).toFixed(1)}%; background:rgba(212,88,74,0.20); border-left:1px dashed rgba(212,88,74,0.75); }
      .sz-box { position:absolute; top:${(zone.top * 100).toFixed(1)}%; bottom:${(zone.bottom * 100).toFixed(1)}%; left:${(zone.left * 100).toFixed(1)}%; right:${(zone.right * 100).toFixed(1)}%; border:1.5px solid #37CCE3; }
    `
    : '';

  const tilesHtml = shots
    .map(
      (s, idx) => `
      <div class="tile">
        <div class="frame-box">
          <img src="${s.dataUri}" alt="Frame ${idx + 1}" />
          ${zone ? '<div class="sz-top"></div><div class="sz-bot"></div><div class="sz-right"></div><div class="sz-box"></div>' : ''}
        </div>
        <div class="cap">
          <span>#${String(idx + 1).padStart(2, '0')} · ${s.t.toFixed(2)}s</span>
          <span>Frame ${s.frame}</span>
        </div>
      </div>`
    )
    .join('');

  const sheetHtml = `<!DOCTYPE html><html><head><meta charset="UTF-8"><style>
    * { box-sizing:border-box; margin:0; padding:0; }
    body { width:${sheetW}px; height:${sheetH}px; background:#0B0F14; color:#F5F2EB; font-family:-apple-system,BlinkMacSystemFont,"Plus Jakarta Sans",sans-serif; padding:28px; }
    header { display:flex; justify-content:space-between; align-items:baseline; margin-bottom:22px; padding-bottom:14px; border-bottom:1px solid rgba(245,242,235,0.14); }
    h1 { font-size:20px; font-weight:700; letter-spacing:-0.02em; }
    .meta { font-size:13px; color:#9D9890; }
    .grid { display:grid; grid-template-columns:repeat(${cols}, ${tileW}px); gap:28px; }
    .frame-box { position:relative; width:${tileW}px; height:${tileH}px; border-radius:10px; overflow:hidden; border:1px solid rgba(245,242,235,0.16); background:#111720; }
    .frame-box img { width:100%; height:100%; object-fit:cover; display:block; }
    .cap { margin-top:10px; display:flex; justify-content:space-between; font-family:ui-monospace,monospace; font-size:12px; color:#B4AFA7; }
    ${overlayCss}
  </style></head><body>
    <header>
      <h1>${meta.title} · Keyframe Contact Sheet</h1>
      <div class="meta">${W}x${H} · ${DUR.toFixed(2)}s · ${meta.fps} fps${zone ? ' · ' + zone.label : ''}</div>
    </header>
    <div class="grid">${tilesHtml}</div>
  </body></html>`;

  const tmpHtml = path.join(os.tmpdir(), `cms-sheet-${Date.now()}.html`);
  fs.writeFileSync(tmpHtml, sheetHtml, 'utf-8');
  fs.mkdirSync(path.dirname(outPath), { recursive: true });

  const sheetPage = await browser.newPage({ viewport: { width: sheetW, height: sheetH }, deviceScaleFactor: 1 });
  await sheetPage.goto('file://' + tmpHtml, { waitUntil: 'load' });
  await sheetPage.screenshot({ path: outPath, type: 'png' });
  await sheetPage.close();
  fs.rmSync(tmpHtml, { force: true });

  console.log(`Saved ${COUNT}-frame contact sheet (${sheetW}x${sheetH}) -> ${outPath}`);
} finally {
  await browser.close();
}
