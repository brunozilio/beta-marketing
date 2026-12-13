// Renderiza a cena do projeto: o Chromium (Playwright) fotografa cada subquadro e o FFmpeg junta.
// Borrão de movimento de verdade pela média de subquadros (tmix):
//   modo rápido:  4 subquadros por quadro (obturador 0,5)
//   modo premium: 8 por quadro (obturador 0,6) e 16 nas janelas "rapidos" do projeto (obturador 0,85)
//
// Uso (pelo td, que acha o Node e o Playwright do kit):
//      render.mjs --projeto DIR --from 0 --to 5.6 --out DIR/out/seg/s0.mp4 [--sub N]
//      render.mjs --projeto DIR --stills 1.0,5.2,12 --out DIR/out/stills
//      render.mjs --projeto DIR --sons DIR/dados/sfx_auto.json      (sons que as cenas anotaram, para o td mix)
//      render.mjs --projeto DIR --checar                            (confere o plano curto cenas.json e mostra o resumo)
import http from 'http';
import fs from 'fs';
import path from 'path';
import { spawn } from 'child_process';
import { fileURLToPath, pathToFileURL } from 'url';
import { createRequire } from 'module';

const AQUI = path.dirname(fileURLToPath(import.meta.url));
async function carregarPlaywright() {
  const cands = [path.join(AQUI, 'node_modules'), process.env.ZIMKIT_NODE_MODULES, ...(process.env.NODE_PATH || '').split(path.delimiter),
    process.env.TD_NODE_MODULES, path.join(process.env.HOME || '', '.tela-dividida', 'node_modules')].filter(Boolean);
  for (const d of cands) {
    const f = path.join(d, 'playwright', 'index.mjs');
    if (fs.existsSync(f)) return import(pathToFileURL(f).href);
  }
  try { return createRequire(import.meta.url)('playwright'); } catch (e) {
    console.error('FALTA ALGO: Playwright não encontrado. Rode: kit verificar (o instalador do kit traz o Playwright e o Chromium).');
    process.exit(2);
  }
}
const { chromium } = await carregarPlaywright();

const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1] : d; };
const ROOT = path.resolve(arg('projeto', '.'));
const PJ = JSON.parse(fs.readFileSync(path.join(ROOT, 'dados/projeto.json'), 'utf8'));
fs.writeFileSync(path.join(ROOT, 'dados/projeto.js'), 'window.PROJETO = ' + JSON.stringify(PJ) + ';\n');   // o json manda
// o plano curto do vídeo (cenas.json, escrito pelo Claude) vira dados/cenas_plano.js para a página
const PLANO_F = path.join(ROOT, 'cenas.json');
let PLANO = null;
if (fs.existsSync(PLANO_F)) {
  const txt = fs.readFileSync(PLANO_F, 'utf8');
  try { PLANO = JSON.parse(txt); } catch (e) {
    const m = String(e.message).match(/position (\d+)/); let onde = '';
    if (m) { const pos = +m[1], antes = txt.slice(0, pos); onde = ` (linha ${antes.split('\n').length}, coluna ${pos - antes.lastIndexOf('\n')})`; }
    console.error(`ERRO NO PLANO: cenas.json não é um JSON válido${onde}: ${e.message}. Confira vírgulas, aspas e colchetes (JSON não aceita comentário nem vírgula sobrando no fim da lista)`);
    process.exit(4);
  }
}
fs.writeFileSync(path.join(ROOT, 'dados/cenas_plano.js'), 'window.PLANO_CENAS = ' + JSON.stringify(PLANO) + ';\n');
const FPS = +arg('fps', PJ.fps);
const PREMIUM = (PJ.modo || 'rapido') === 'premium';
const SUB_FORCA = arg('sub', null);
const SUB = SUB_FORCA ? +SUB_FORCA : PREMIUM ? 16 : 4;                     // subquadros que entram no tmix por quadro
const from = +arg('from', 0), to = +arg('to', PJ.dur);
const out = arg('out', path.join(ROOT, 'out/seg.mp4'));
const stills = arg('stills', null);
const sons = arg('sons', null);
const CHECAR = process.argv.includes('--checar');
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
let erros = 0;
page.on('pageerror', e => { erros++; console.error('ERRO NA PÁGINA:', e.message); });
page.on('console', m => { if (m.type() === 'error') console.error('console:', m.text()); });
await page.goto(`(link)`);
await page.evaluate(() => window.ready);
// relatório do plano: erros param o render; avisos e resumo aparecem no td cenas e no td stills
const REL = await page.evaluate(() => (window.relatorioPlano ? window.relatorioPlano() : { erros: [], avisos: [], linhas: [], arquivos: [] }));
for (const f of REL.arquivos || []) if (!fs.existsSync(path.join(ROOT, f))) REL.erros.push(`o arquivo ${f} não existe na pasta do projeto (td capturar-site --url ... --saida ${path.join(ROOT, f)})`);
const RENDER_FINAL = !stills && !sons && !CHECAR;
if (CHECAR || stills) for (const l of REL.linhas || []) console.log(l);
if (!RENDER_FINAL || from === 0) {
  for (const a of REL.avisos || []) console.error('AVISO: ' + a);
  for (const a of await page.evaluate(() => (window.avisosLegenda ? window.avisosLegenda() : []))) console.error('AVISO: ' + a);
}
for (const e of REL.erros || []) console.error('ERRO NO PLANO: ' + e);
if (REL.erros && REL.erros.length && (RENDER_FINAL || CHECAR)) {
  await browser.close(); server.close();
  process.exit(4);
}
const FAST = (await page.evaluate(() => (window.rapidos ? window.rapidos() : null))) || PJ.rapidos || [];
const isFast = t => FAST.some(([a, b]) => t >= a && t < b);
// foto PNG pelo protocolo do Chromium com compressão rápida: mesmos pixels, ~2x mais rápida que page.screenshot
let cdp = null;
try { cdp = await page.context().newCDPSession(page); } catch (e) { cdp = null; }
const foto = async () => {
  if (cdp) { try { return Buffer.from((await cdp.send('Page.captureScreenshot', { format: 'png', optimizeForSpeed: true })).data, 'base64'); } catch (e) { cdp = null; } }
  return page.screenshot({ type: 'png' });
};
const shot = async t => { await page.evaluate(t => window.renderFrame(t), t); return foto(); };

if (CHECAR) {
  if (erros) console.error('ERRO: a página quebrou (veja acima); se você mexeu no cenas.js, desfaça');
  else console.log(`plano ok: ${REL.cenas} cenas` + (REL.avisos.length ? `, ${REL.avisos.length} aviso(s)` : ''));
} else if (sons) {
  const ev = await page.evaluate(() => (window.sonsDoVideo ? window.sonsDoVideo() : []));
  fs.writeFileSync(sons, JSON.stringify(ev));
  console.log(`${ev.length} sons anotados pelas cenas`);
} else if (stills) {
  fs.mkdirSync(out, { recursive: true });
  for (const s of stills.split(',').map(Number)) fs.writeFileSync(path.join(out, `t${s.toFixed(2).padStart(6, '0')}.png`), await shot(s));
  console.log('stills ok');
} else {
  fs.mkdirSync(path.dirname(out), { recursive: true });
  const n0 = Math.round(from * FPS), n1 = Math.round(to * FPS);
  const ff = spawn(FF, ['-hide_banner', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS * SUB), '-reinit_filter', '0', '-i', '-',
    '-vf', `format=rgb24,tmix=frames=${SUB},select='eq(mod(n\\,${SUB})\\,${SUB - 1})',setpts=N/${FPS}/TB`,
    '-r', String(FPS), '-c:v', 'libx264', '-preset', 'medium', '-crf', '12', '-pix_fmt', 'yuv444p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const t0 = Date.now(); let fotos = 0;
  for (let n = n0; n < n1; n++) {
    const fast = isFast(n / FPS) || isFast((n + 1) / FPS);
    const k = SUB_FORCA ? SUB : PREMIUM ? (fast ? 16 : 8) : 4, shutter = PREMIUM ? (fast ? 0.85 : 0.6) : 0.5;
    const bufs = [];
    for (let s = 0; s < k; s++) bufs.push(await shot((n + (s / k) * shutter) / FPS));
    fotos += k;
    for (let j = 0; j < SUB; j++) { const buf = bufs[Math.floor((j * k) / SUB)]; if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); }
    if ((n - n0) % 30 === 0) console.log(`${path.basename(out)}: quadro ${n - n0}/${n1 - n0}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  console.log(`${path.basename(out)}: pronto em ${((Date.now() - t0) / 1000).toFixed(0)}s (${fotos} fotos, ${n1 - n0} quadros)`);
}
await browser.close();
server.close();
if (erros) process.exitCode = 3;
else if (REL.erros && REL.erros.length) process.exitCode = 4;
