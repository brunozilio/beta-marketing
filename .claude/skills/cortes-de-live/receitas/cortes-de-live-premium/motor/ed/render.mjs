// node render.mjs <S> stills 1.2,7.9,...   → cap/<S>_<t>.jpg  (rascunho rapido, 1 subquadro)
// node render.mjs <S> video out/<S>_video.mp4 [workers=6] [from] [to]   (motion blur: SUB=6 subquadros sempre, SUBF=12 nos trechos FAST)
import { chromium } from 'playwright';
import { spawn, execSync } from 'child_process';
import { pathToFileURL } from 'url';
import fs from 'fs';
const ANGLE = { win32: ['--use-angle=d3d11'], darwin: ['--use-angle=metal'] }[process.platform] ?? [];
const temNvidia = (() => { try { execSync(process.platform === 'win32' ? 'where nvidia-smi' : 'command -v nvidia-smi', { stdio: 'ignore' }); return true; } catch { return false; } })();
// Encoder pela maquina: VideoToolbox no macOS, NVENC com GPU NVIDIA, senao libx264.
const VENC = process.platform === 'darwin' ? ['-c:v', 'h264_videotoolbox', '-b:v', '40M']
  : temNvidia ? ['-c:v', 'h264_nvenc', '-preset', 'p7', '-rc', 'vbr', '-cq', '15', '-b:v', '0']
  : ['-c:v', 'libx264', '-preset', 'slow', '-crf', '16'];
for (const f of [process.env.PAGE || 'index.html', 'engine.js', 'fonts']) if (!fs.existsSync(f)) { console.error(`ERRO: falta ${f} na pasta ed/ do projeto. index.html e fonts/ nao estao nesta copia da skill: coloque-os em motor/ed/ da receita e rode novo_projeto.py de novo (ele tambem monta engine.js juntando engine.parte-1.js e engine.parte-2.js).`); process.exit(1); }
const [S, mode, a1, a2, a3, a4] = process.argv.slice(2);
const URL = pathToFileURL(process.env.PAGE || 'index.html').href + '?s=' + S;
const b = await chromium.launch({ args: ['--allow-file-access-from-files', '--disable-web-security', ...ANGLE, '--enable-gpu', '--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--enable-zero-copy', '--disable-software-rasterizer'] });
async function page() { const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => { if (m.type() === 'error') console.log('CONSOLE', m.text()); }); await p.goto(URL); await p.evaluate(() => window.ready); return p; }
fs.mkdirSync('cap', { recursive: true });
if (mode === 'stills') {
  const p = await page();
  for (const t of a1.split(',').map(Number)) { const f = Math.round(t * 30); const b64 = await p.evaluate(([f]) => window.renderFrame(f, 1), [f]); fs.writeFileSync(`cap/${S}_${t.toFixed(2)}.jpg`, Buffer.from(b64, 'base64')); }
} else {
  const out = a1, Wk = +(a2 || 4), FPS = 30;
  const p0 = await page(); const dur = await p0.evaluate(() => window.DURATION); const FAST = await p0.evaluate(() => window.FAST); await p0.close();
  const f0 = Math.round(+(a3 || 0) * FPS), f1 = Math.min(Math.round(+(a4 || dur) * FPS), Math.floor(dur * FPS));
  const per = Math.ceil((f1 - f0) / Wk); const t0 = Date.now(); let done = 0;
  fs.mkdirSync('chunks', { recursive: true });
  const jobs = Array.from({ length: Wk }, (_, w) => (async () => {
    const s = f0 + w * per, e = Math.min(f1, s + per); if (s >= e) return null;
    const p = await page(); const file = `chunks/${S}_c${String(w).padStart(2, '0')}.mp4`;
    const ff = spawn('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', ...VENC, '-pix_fmt', 'yuv420p', file]);
    ff.stderr.on('data', d => process.stderr.write(d));
    for (let f = s; f < e; f++) {
      const tf = f / FPS, fast = FAST.some(([a, b]) => tf >= a && tf <= b);
      const b64 = await p.evaluate(([f, sub]) => window.renderFrame(f, sub, .55), [f, fast ? +(process.env.SUBF || 12) : +(process.env.SUB || 6)]);
      if (!ff.stdin.write(Buffer.from(b64, 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
      if (++done % 150 === 0) console.log(`${done}/${f1 - f0}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r)); await p.close(); return file;
  })());
  const files = (await Promise.all(jobs)).filter(Boolean);
  fs.writeFileSync(`chunks/${S}_list.txt`, files.map(f => `file '${f.replace('chunks/', '')}'`).join('\n'));
  await new Promise(r => spawn('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', `chunks/${S}_list.txt`, '-c', 'copy', out], { stdio: 'inherit' }).on('close', r));
  console.log('pronto', out, ((Date.now() - t0) / 1000).toFixed(0) + 's');
}
await b.close();
