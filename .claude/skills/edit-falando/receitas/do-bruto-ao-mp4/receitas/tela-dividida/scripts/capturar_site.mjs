// Captura uma página pública inteira para o bloco janela-site-rolando (B.janelaSite).
// Uso: td capturar-site --url (link) --saida PASTA/assets/site.png [--largura 1280] [--altura-max 7000]
// Regras: só página pública, sem login. Avisos de cookie são escondidos, nunca aceitos.
// A tela de um site de terceiro dentro do seu vídeo é responsabilidade de quem publica: prefira o seu próprio site.
import fs from 'fs';
import path from 'path';
import { fileURLToPath, pathToFileURL } from 'url';
import { createRequire } from 'module';

const AQUI = path.dirname(fileURLToPath(import.meta.url));
async function carregarPlaywright() {
  const cands = [path.join(AQUI, 'node_modules'), process.env.ZIMKIT_NODE_MODULES, ...(process.env.NODE_PATH || '').split(path.delimiter), process.env.TD_NODE_MODULES].filter(Boolean);
  for (const d of cands) {
    const f = path.join(d, 'playwright', 'index.mjs');
    if (fs.existsSync(f)) return import(pathToFileURL(f).href);
  }
  try { return createRequire(import.meta.url)('playwright'); } catch (e) {
    console.error('FALTA ALGO: Playwright não encontrado. Rode: kit verificar.');
    process.exit(2);
  }
}
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1] : d; };
const url = arg('url'), saida = arg('saida');
if (!url || !saida || !/^https?:\/\//.test(url)) { console.error('ERRO: use --url https://... --saida arquivo.png'); process.exit(1); }
const larg = +arg('largura', 1280), altMax = +arg('altura-max', 7000);
const { chromium } = await carregarPlaywright();
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: larg, height: 800 }, deviceScaleFactor: 1, locale: 'pt-BR' });
try {
  await page.goto(url, { waitUntil: 'networkidle', timeout: 45000 });
} catch (e) {
  console.error('AVISO: a página não terminou de carregar em 45 s; capturando o que apareceu');
}
await page.addStyleTag({ content: `[id*="cookie" i],[class*="cookie" i],[id*="consent" i],[class*="consent" i],[aria-label*="cookie" i],#onetrust-banner-sdk,.cc-window,[class*="gdpr" i]{display:none!important}` });
// rola até o fim para carregar imagens preguiçosas, depois volta ao topo
await page.evaluate(async lim => { for (let y = 0; y < Math.min(document.body.scrollHeight, lim); y += 600) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 120)); } window.scrollTo(0, 0); }, altMax);
await page.waitForTimeout(600);
const alt = Math.min(await page.evaluate(() => document.documentElement.scrollHeight), altMax);
fs.mkdirSync(path.dirname(path.resolve(saida)), { recursive: true });
await page.screenshot({ path: saida, fullPage: true, clip: { x: 0, y: 0, width: larg, height: alt } });
await browser.close();
console.log(`página capturada: ${saida} (${larg} x ${alt} px). No cenas.js: B.janelaSite(c, { imagem: '../assets/${path.basename(saida)}', dominio: '${new URL(url).hostname}' })`);
