#!/usr/bin/env node
// Plays a game built on game-loop.js to chosen seconds, saves a picture of each,
// joins them in one contact sheet and prints a JSON report. Exits 1 if something is wrong. MIT.
//
//   node shoot.mjs <folder or page.html> --t 0,5,20 [--seed 1] [--size 960x540] [--out shots] [--url-extra "quality=low"]
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { parseArgs } from 'node:util';
import { chromium } from 'playwright-core';

const { values: o, positionals } = parseArgs({
  allowPositionals: true,
  options: {
    t: { type: 'string', default: '0,2,5,10' }, seed: { type: 'string', default: '1' },
    size: { type: 'string', default: '960x540' }, out: { type: 'string', default: 'shots' },
    'url-extra': { type: 'string', default: '' }, timeout: { type: 'string', default: '60' },
  },
});
if (!positionals[0]) { console.error('Usage: node shoot.mjs <folder or page.html> --t 0,5,20'); process.exit(2); }

const target = path.resolve(positionals[0]);
const isFile = fs.statSync(target).isFile();
const root = isFile ? path.dirname(target) : target;
const page0 = isFile ? path.basename(target) : 'index.html';
const [width, height] = o.size.split('x').map(Number);
const times = o.t.split(',').map(Number).sort((a, b) => a - b);
const timeout = Number(o.timeout) * 1000;
const types = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.wasm': 'application/wasm', '.glb': 'model/gltf-binary',
  '.mp3': 'audio/mpeg', '.ogg': 'audio/ogg', '.wav': 'audio/wav', '.woff2': 'font/woff2' };

const server = http.createServer((req, res) => {
  const file = path.resolve(root, '.' + decodeURIComponent(new URL(req.url, 'http://x').pathname));
  if (file === path.join(root, 'favicon.ico')) return res.writeHead(204).end();
  if (!file.startsWith(root + path.sep) || !fs.existsSync(file) || !fs.statSync(file).isFile()) return res.writeHead(404).end();
  res.writeHead(200, { 'Content-Type': types[path.extname(file).toLowerCase()] || 'application/octet-stream' });
  fs.createReadStream(file).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));

async function launch() {
  const args = ['--ignore-gpu-blocklist', '--enable-gpu'];
  if (process.env.CHROME_PATH) return chromium.launch({ executablePath: process.env.CHROME_PATH, args });
  for (const channel of ['chrome', 'msedge']) {
    try { return await chromium.launch({ channel, args }); } catch { /* try the next browser */ }
  }
  throw new Error('No Chrome or Edge found. Set CHROME_PATH.');
}

const problems = [], shots = [];
let gpu = 'unknown', browser;
try {
  browser = await launch();
  const page = await browser.newPage({ viewport: { width, height } });
  page.setDefaultTimeout(timeout);
  page.on('pageerror', e => problems.push('page error: ' + e.message));
  page.on('console', m => { if (m.type() === 'error') problems.push('console: ' + m.text()); });
  page.on('requestfailed', r => problems.push('request failed: ' + r.url()));
  const extra = o['url-extra'] ? '&' + o['url-extra'] : '';
  await page.goto(`http://127.0.0.1:${server.address().port}/${page0}?manual&seed=${o.seed}${extra}`);
  await page.waitForFunction(() => window.game);
  gpu = await page.evaluate(() => {
    const gl = document.createElement('canvas').getContext('webgl2');
    const ext = gl?.getExtension('WEBGL_debug_renderer_info');
    return ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : 'no WebGL 2';
  });
  if (/swiftshader|software/i.test(gpu)) problems.push('drawing without the graphics card: ' + gpu);

  fs.mkdirSync(o.out, { recursive: true });
  let now = 0;
  for (const t of times) {
    const began = Date.now();
    // Half a second of game at a time, so a slow game reports its time instead of hanging the page.
    while (now < t - 1e-9) {
      const by = Math.min(0.5, t - now);
      await page.evaluate(s => window.game.advance(s), by);
      now += by;
      if (Date.now() - began > timeout) throw new Error(`reaching ${t} s took too long`);
    }
    await page.evaluate(() => new Promise(done => requestAnimationFrame(() => { window.game.render(); requestAnimationFrame(done); })));
    const file = path.join(o.out, `t${String(t).replace('.', '_')}.png`);
    const png = await page.screenshot({ path: file });
    const colors = await page.evaluate(async src => {
      const img = new Image(); img.src = src; await img.decode();
      const c = Object.assign(document.createElement('canvas'), { width: 64, height: 36 });
      const g = c.getContext('2d'); g.drawImage(img, 0, 0, 64, 36);
      const d = g.getImageData(0, 0, 64, 36).data, seen = new Set();
      for (let i = 0; i < d.length; i += 4) seen.add((d[i] >> 3) << 10 | (d[i + 1] >> 3) << 5 | d[i + 2] >> 3);
      return seen.size;
    }, 'data:image/png;base64,' + png.toString('base64'));
    if (colors < 4) problems.push(`picture at ${t} s is almost empty (${colors} colors)`);
    shots.push({ t, file, colors, png, summary: await page.evaluate(() => window.game.summary()) });
  }

  const cols = Math.ceil(Math.sqrt(shots.length)), w = 480, h = Math.round(w * height / width);
  const sheet = await browser.newPage({ viewport: { width: cols * w, height: Math.ceil(shots.length / cols) * h } });
  await sheet.setContent(`<body style="margin:0;display:grid;grid-template-columns:repeat(${cols},${w}px);font:16px sans-serif;color:#fff">` +
    shots.map(s => `<div style="position:relative;height:${h}px"><img style="width:100%;height:100%" src="data:image/png;base64,${s.png.toString('base64')}"><b style="position:absolute;right:6px;bottom:4px;background:#000a;padding:2px 6px">${s.t} s</b></div>`).join(''));
  await sheet.screenshot({ path: path.join(o.out, 'sheet.png') });
} catch (e) {
  problems.push(e.message.split('\n')[0]);
} finally {
  await browser?.close();
  server.close();
}
const report = { ok: !problems.length, gpu, sheet: path.join(o.out, 'sheet.png'), problems, shots: shots.map(({ png, ...s }) => s) };
console.log(JSON.stringify(report, null, 2));
process.exit(report.ok ? 0 : 1);
