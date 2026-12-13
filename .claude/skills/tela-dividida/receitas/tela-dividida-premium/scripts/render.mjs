// Renderiza a cena do projeto: o Playwright fotografa cada subquadro e o FFmpeg junta.
// Borrão de movimento de verdade: 8 subquadros em todo quadro (obturador 0,6) e 16 nos trechos
// rápidos listados em dados/projeto.json -> "rapidos" (obturador 0,85). O tmix tira a média.
//
// Uso: node render.mjs --projeto DIR --from 0 --to 5.6 --out DIR/out/seg/s0.mp4
//      node render.mjs --projeto DIR --stills 1.0,5.2,12 --out DIR/out/stills
// Precisa de: npm i playwright (dentro da pasta scripts da skill) e ffmpeg no PATH.
import { chromium } from 'playwright';
import http from 'http';
import fs from 'fs';
import path from 'path';
import { spawn } from 'child_process';

const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1] : d; };
const ROOT = path.resolve(arg('projeto', '.'));
const PJ = JSON.parse(fs.readFileSync(path.join(ROOT, 'dados/projeto.json'), 'utf8'));
fs.writeFileSync(path.join(ROOT, 'dados/projeto.js'), 'window.PROJETO = ' + JSON.stringify(PJ) + ';\n');   // o json manda
const FPS = +arg('fps', PJ.fps), SUB = 16;
const FAST = PJ.rapidos || [];
const isFast = t => FAST.some(([a, b]) => t >= a && t < b);
const from = +arg('from', 0), to = +arg('to', PJ.dur);
const out = arg('out', path.join(ROOT, 'out/seg.mp4'));
const stills = arg('stills', null);
const FF = process.env.FFMPEG || 'ffmpeg';

const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.woff2': 'font/woff2', '.jpg': 'image/jpeg', '.png': 'image/png', '.svg': 'image/svg+xml', '.ttf': 'font/ttf', '.webp': 'image/webp', '.json': 'application/json' };
const server = http.createServer((req, res) => {
  const f = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  if (!f.startsWith(ROOT) || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream', 'Cache-Control': 'max-age=3600' });
  fs.createReadStream(f).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const port = server.address().port;
const browser = await chromium.launch({ args: ['--force-color-profile=srgb', '--disable-lcd-text', '--font-render-hinting=none'] });
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
page.on('pageerror', e => console.error('ERRO NA PÁGINA:', e.message));
page.on('console', m => { if (m.type() === 'error') console.error('console:', m.text()); });
await page.goto(`http://127.0.0.1:${port}/scene/index.html`);
await page.evaluate(() => window.ready);
// captura pelo CDP com PNG rápido (mesmos pixels, compressão menor): ~2,5x mais rápido que page.screenshot
const cdp = await page.context().newCDPSession(page);
const shot = async t => {
  await page.evaluate(t => window.renderFrame(t), t);
  try { return Buffer.from((await cdp.send('Page.captureScreenshot', { format: 'png', optimizeForSpeed: true })).data, 'base64'); }
  catch (e) { return page.screenshot({ type: 'png' }); }
};

if (stills) {
  fs.mkdirSync(out, { recursive: true });
  for (const s of stills.split(',').map(Number)) fs.writeFileSync(path.join(out, `t${s.toFixed(2).padStart(6, '0')}.png`), await shot(s));
  console.log('stills ok');
} else {
  fs.mkdirSync(path.dirname(out), { recursive: true });
  const n0 = Math.round(from * FPS), n1 = Math.round(to * FPS);
  const ff = spawn(FF, ['-hide_banner', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS * SUB), '-reinit_filter', '0', '-i', '-',
    '-vf', `format=rgb24,tmix=frames=${SUB},select='eq(mod(n\\,${SUB})\\,${SUB - 1})',setpts=N/${FPS}/TB`,
    '-r', String(FPS), '-c:v', 'libx264', '-preset', 'medium', '-crf', '12', '-pix_fmt', 'yuv444p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const t0 = Date.now();
  for (let n = n0; n < n1; n++) {
    const fast = isFast(n / FPS) || isFast((n + 1) / FPS);
    const k = fast ? 16 : 8, shutter = fast ? 0.85 : 0.6;
    const bufs = [];
    for (let s = 0; s < k; s++) bufs.push(await shot((n + (s / k) * shutter) / FPS));
    for (let j = 0; j < SUB; j++) { const buf = bufs[Math.floor((j * k) / SUB)]; if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); }
    if ((n - n0) % 30 === 0) console.log(`${path.basename(out)}: quadro ${n - n0}/${n1 - n0}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  console.log(`${path.basename(out)}: pronto em ${((Date.now() - t0) / 1000).toFixed(0)}s`);
}
await browser.close();
server.close();
