#!/usr/bin/env node
/**
 * Code Motion Studio - Multi-Worker Deterministic 60fps HTML-to-MP4 Renderer
 *
 * Steps any self-contained HTML scene exposing window.DUR and window.renderAt(t)
 * across parallel headless Chromium workers, piping frames into FFmpeg with
 * broadcast-safe H.264 settings (yuv420p, tv range, bt709, +faststart).
 *
 * Usage:
 *   node scripts/render_video.mjs --html scene.html --out output.mp4 \
 *     [--fps 60] [--width 1080] [--height 1920] [--preset reels|youtube|4k|square] \
 *     [--workers 4] [--crf 16] [--audio mix.wav] [--query "theme=dark"]
 */
import fs from 'fs';
import os from 'os';
import path from 'path';
import { spawn, execFileSync, execSync } from 'child_process';
import { createRequire } from 'module';

const require = createRequire(import.meta.url);

const PRESETS = {
  reels: { width: 1080, height: 1920 },
  youtube: { width: 1920, height: 1080 },
  '4k': { width: 3840, height: 2160 },
  square: { width: 1080, height: 1080 },
};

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
    // Ignore global lookup failures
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

const argv = process.argv.slice(2);
const opt = (k, d = null) => {
  const i = argv.indexOf(k);
  return i >= 0 && i + 1 < argv.length ? argv[i + 1] : d;
};

const htmlPath = path.resolve(opt('--html', ''));
const outPath = path.resolve(opt('--out', ''));
const audioPath = opt('--audio', null) ? path.resolve(opt('--audio')) : null;
const presetKey = opt('--preset', null);
const extraQuery = opt('--query', '');
const WORKERS = Math.max(1, Number(opt('--workers', String(Math.min(4, os.cpus().length)))));
const CRF = Number(opt('--crf', '16'));
const JPEG_Q = Number(opt('--jpeg-q', '93'));
const START_SEC = opt('--start-sec', null) !== null ? Number(opt('--start-sec')) : 0;
const END_SEC_OPT = opt('--end-sec', null) !== null ? Number(opt('--end-sec')) : null;

if (!htmlPath || !fs.existsSync(htmlPath) || !outPath) {
  console.error(
    'Usage: render_video.mjs --html <scene.html> --out <out.mp4> [--fps 60] [--width W] [--height H] [--preset reels|youtube|4k|square] [--workers 4] [--crf 16] [--audio track.wav]'
  );
  process.exit(2);
}

const { chromium } = loadPlaywright();
const queryStr = ['render=1', extraQuery].filter(Boolean).join('&');
const url = 'file://' + htmlPath + '?' + queryStr;

const launchArgs = [
  ...(process.platform === 'darwin' ? ['--use-angle=metal'] : []),
  '--enable-gpu',
  '--ignore-gpu-blocklist',
  '--font-render-hinting=none',
  '--force-color-profile=srgb',
];

async function openScenePage(width, height) {
  const browser = await chromium.launch({ headless: true, args: launchArgs });
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
  await page.goto(url, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(150);
  return { browser, page };
}

const tStart = Date.now();
const probe = await openScenePage(1280, 720);
const meta = await probe.page.evaluate(() => ({
  dur: window.DUR,
  width: window.SCENE_META?.width || 1080,
  height: window.SCENE_META?.height || 1920,
  fps: window.SCENE_META?.fps || 60,
}));
await probe.browser.close();

const DUR = Number(meta.dur);
if (!(DUR > 0)) {
  console.error(`Invalid window.DUR (${meta.dur}) in ${htmlPath}`);
  process.exit(1);
}

const presetDim = presetKey && PRESETS[presetKey] ? PRESETS[presetKey] : null;
const W = Number(opt('--width', String(presetDim ? presetDim.width : meta.width)));
const H = Number(opt('--height', String(presetDim ? presetDim.height : meta.height)));
const FPS = Number(opt('--fps', String(meta.fps)));

const END_SEC = END_SEC_OPT !== null ? Math.min(DUR, END_SEC_OPT) : DUR;
const START_FRAME = Math.round(START_SEC * FPS);
const END_FRAME = Math.round(END_SEC * FPS);
const TOTAL = END_FRAME - START_FRAME;
const perWorker = Math.ceil(TOTAL / WORKERS);

const segDir = fs.mkdtempSync(path.join(os.tmpdir(), 'code-motion-studio-'));
fs.mkdirSync(path.dirname(outPath), { recursive: true });

console.log(
  `Rendering ${path.basename(outPath)} (${W}x${H} @ ${FPS}fps, ${START_SEC.toFixed(2)}s..${END_SEC.toFixed(2)}s = ${TOTAL} frames, ${WORKERS} workers)...`
);

try {
  const segFiles = [];
  await Promise.all(
    Array.from({ length: WORKERS }, async (_, w) => {
      const startFrame = START_FRAME + w * perWorker;
      const endFrame = Math.min(END_FRAME, startFrame + perWorker);
      if (startFrame >= endFrame) return;

      const segFile = path.join(segDir, `seg_${String(w).padStart(2, '0')}.mp4`);
      segFiles[w] = segFile;

      const { browser, page } = await openScenePage(W, H);
      const cdp = await page.context().newCDPSession(page);

      const ff = spawn(
        'ffmpeg',
        [
          '-y', '-hide_banner', '-loglevel', 'error',
          '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
          '-vf', 'scale=in_range=full:out_range=tv,format=yuv420p',
          '-c:v', 'libx264', '-preset', 'medium', '-crf', String(CRF),
          '-x264-params', 'colorprim=bt709:transfer=bt709:colormatrix=bt709',
          '-pix_fmt', 'yuv420p', '-color_range', 'tv',
          '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
          segFile,
        ],
        { stdio: ['pipe', 'inherit', 'inherit'] }
      );

      const ffDone = new Promise((resolve, reject) => {
        ff.on('error', reject);
        ff.on('close', (code) => (code === 0 ? resolve() : reject(new Error(`FFmpeg worker ${w} exited ${code}`))));
      });

      for (let f = startFrame; f < endFrame; f++) {
        const t = f / FPS;
        await page.evaluate((ts) => window.renderAt(ts), t);
        const { data } = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: JPEG_Q });
        const buf = Buffer.from(data, 'base64');
        if (!ff.stdin.write(buf)) {
          await new Promise((r) => ff.stdin.once('drain', r));
        }
      }

      ff.stdin.end();
      await ffDone;
      await browser.close();
    })
  );

  const listPath = path.join(segDir, 'concat.txt');
  fs.writeFileSync(
    listPath,
    segFiles
      .filter(Boolean)
      .map((p) => `file '${p.replace(/'/g, "'\\''")}'`)
      .join('\n') + '\n'
  );

  const concatArgs = ['-y', '-hide_banner', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', listPath];
  if (audioPath && fs.existsSync(audioPath)) {
    concatArgs.push(
      '-i', audioPath,
      '-map', '0:v:0', '-map', '1:a:0',
      '-c:v', 'copy',
      '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
      '-shortest', '-movflags', '+faststart',
      outPath
    );
  } else {
    concatArgs.push('-c:v', 'copy', '-movflags', '+faststart', outPath);
  }

  execFileSync('ffmpeg', concatArgs, { stdio: 'inherit' });
  const elapsedSec = (Date.now() - tStart) / 1000;
  const sizeMb = (fs.statSync(outPath).size / (1024 * 1024)).toFixed(2);
  const fpsRate = (TOTAL / Math.max(0.1, elapsedSec)).toFixed(1);
  console.log(`Done: ${outPath} (${sizeMb} MB, ${elapsedSec.toFixed(1)}s, ${fpsRate} render fps)`);
} finally {
  fs.rmSync(segDir, { recursive: true, force: true });
}
