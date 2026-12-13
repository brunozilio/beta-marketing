// Motor do showreel premium 3D: servidor local + Chromium (GPU) + FFmpeg.
//   node run.mjs <PROJ> stills 0.5,2.1,13.9 [pasta]  -> PNGs (com motion blur) para revisão
//   node run.mjs <PROJ> video saida.mov [q0] [q1]     -> ProRes 422 HQ 1080x1920 24p (quadros q0..q1-1)
//   node run.mjs <PROJ> cues                          -> <MEDIA>/<PROJ>/audio/cues3.json (SFX + cobertura de palavras)
//   node run.mjs <PROJ> mapa                          -> <MEDIA>/<PROJ>/pessoa_quadros.json (quadros que precisam de recorte)
// PROJ: storyboard em <HOME>/projects/<PROJ>/ (scenes.js, config.json); mídia em <MEDIA>/<PROJ>/ (MEDIA_ID=outro p/ usar a mídia de outro projeto)
// HOME = pasta acima de motor/; MEDIA = env SHOWREEL_MEDIA > local.json "showreel_media" > <HOME>/media
import http from 'http';
import fs from 'fs';
import path from 'path';
import { spawn } from 'child_process';
import { chromium } from 'playwright';

const ROOT = path.dirname(decodeURIComponent(new URL(import.meta.url).pathname)).replace(/^\/([A-Za-z]:)/, '$1');
const PROJ = process.argv[2];
const HOME = path.resolve(ROOT, '..');
let LOC = {}; try { LOC = JSON.parse(fs.readFileSync(path.join(HOME, 'local.json'), 'utf8')); } catch (e) {}
const MEDIA_ROOT = process.env.SHOWREEL_MEDIA || LOC.showreel_media || path.join(HOME, 'media');
const PDIR = path.join(HOME, 'projects', PROJ);
const MEDIA = path.join(MEDIA_ROOT, process.env.MEDIA_ID || PROJ);
if (!PROJ || !fs.existsSync(PDIR)) { console.log('projeto inexistente:', PROJ); process.exit(1); }
const W = 1080, H = 1920, FPS = 24;
const [mode = 'stills', a1 = '', a2 = '', a3 = ''] = process.argv.slice(3);
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg',
  '.webp': 'image/webp', '.svg': 'image/svg+xml', '.ttf': 'font/ttf', '.otf': 'font/otf', '.woff2': 'font/woff2', '.wav': 'audio/wav', '.bin': 'application/octet-stream' };

let sink = async () => {};
const srv = http.createServer((req, res) => {
  const u = new URL(req.url, '(link)');
  if (req.method === 'POST') {
    const ch = [];
    req.on('data', c => ch.push(c));
    req.on('end', async () => {
      try { await sink(u, Buffer.concat(ch)); res.writeHead(200); res.end('ok'); }
      catch (e) { console.log('sink erro', e); res.writeHead(500); res.end(String(e)); }
    });
    return;
  }
  const p = decodeURIComponent(u.pathname);
  const f = p.startsWith('/media/') ? path.join(MEDIA, p.slice(7)) : p.startsWith('/proj/') ? path.join(PDIR, p.slice(6)) : path.join(ROOT, p);
  fs.readFile(f, (err, data) => {
    if (err) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'Content-Type': MIME[path.extname(f).toLowerCase()] || 'application/octet-stream', 'Cache-Control': 'no-store' });
    res.end(data);
  });
});
await new Promise(r => srv.listen(0, '127.0.0.1', r));
const PORT = srv.address().port;

const browser = await chromium.launch({
  headless: true,
  args: [`--use-angle=${process.platform === 'win32' ? 'd3d11' : process.platform === 'darwin' ? 'metal' : 'vulkan'}`, '--enable-gpu', '--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--enable-zero-copy',
    '--disable-software-rasterizer', '--js-flags=--max-old-space-size=12000', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'],
});
const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
page.on('console', m => console.log('[page]', m.text()));
page.on('pageerror', e => console.log('[ERRO pagina]', e.message, e.stack || ''));
await page.goto(`(link)`);
await page.waitForFunction('window.READY === true || window.FAIL', null, { timeout: 300000 });
if (await page.evaluate('window.FAIL')) { console.log('FALHOU no boot'); process.exit(1); }
console.log('GPU:', await page.evaluate('window.GPU'));

function ffmpegPng(file, buf) {
  return new Promise((ok, ko) => {
    const p = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${W}x${H}`, '-i', '-', '-vf', 'vflip', '-frames:v', '1', file]);
    p.on('close', c => c === 0 ? ok() : ko(new Error('ffmpeg png ' + c)));
    p.stdin.end(buf);
  });
}

const t0 = Date.now();
if (mode === 'stills') {
  const dir = a2 || path.join(PDIR, 'qa', 'stills');
  fs.mkdirSync(dir, { recursive: true });
  sink = async (u, buf) => { await ffmpegPng(path.join(dir, u.searchParams.get('n') + '.png'), buf); };
  for (const s of a1.split(',').filter(Boolean)) {
    const t = +s;
    await page.evaluate(t => window.still(t), t);
    console.log('still', t.toFixed(3), ((Date.now() - t0) / 1000).toFixed(1) + 's');
  }
} else if (mode === 'video') {
  const out = a1;
  const n = await page.evaluate('window.NFRAMES');
  const q0 = a2 ? +a2 : 0, q1 = a3 ? +a3 : n;
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${W}x${H}`, '-r', String(FPS), '-i', '-',
    '-vf', 'vflip,scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int', '-c:v', 'prores_ks', '-profile:v', '3', '-vendor', 'apl0',
    '-pix_fmt', 'yuv422p10le', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = new Promise(r => ff.on('close', r));
  sink = (u, buf) => new Promise(ok => { if (!ff.stdin.write(buf)) ff.stdin.once('drain', ok); else ok(); });
  for (let i = q0; i < q1; i++) {
    await page.evaluate(i => window.frame(i), i);
    if (i % 24 === 0 || i === q1 - 1) {
      const dt = (Date.now() - t0) / 1000, k = i - q0 + 1;
      console.log(`quadro ${i}/${q1 - 1}  ${dt.toFixed(0)}s  (${(dt / k).toFixed(2)} s/q, faltam ~${((q1 - 1 - i) * dt / k / 60).toFixed(1)} min)`);
    }
  }
  ff.stdin.end();
  await done;
} else if (mode === 'mapa') {
  const q = await page.evaluate(() => window.mapa());
  fs.writeFileSync(path.join(MEDIA, 'pessoa_quadros.json'), JSON.stringify(q));
  console.log('mapa:', q.length, 'quadros com recorte de', await page.evaluate('window.NFRAMES'));
} else if (mode === 'cues') {
  const c = await page.evaluate(() => window.cues());
  fs.mkdirSync(path.join(MEDIA, 'audio'), { recursive: true });
  fs.writeFileSync(path.join(MEDIA, 'audio', 'cues3.json'), JSON.stringify(c, null, 1));
  console.log('cues:', c.sfx.length, 'sfx; palavras sem visual:', JSON.stringify(c.faltam));
}
console.log('FIM', ((Date.now() - t0) / 1000).toFixed(1) + 's');
await browser.close();
srv.close();
process.exit(0);
