// Captura real da interface em 6×, com cada estado clicado de verdade. Saída em captura/ui, lida pela cena s_ui.
// Modelo feito para a tela /image do estúdio (URL em CAPTURA_URL). Para outra tela, troque as constantes abaixo. Tela com outro formato pede refazer a câmera de s_ui (references/cenas.md).
// Rode da raiz do projeto: node testes/capturar_ui.mjs
import { mkdirSync, writeFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
const pw = process.env.PLAYWRIGHT_MODULE;
const { chromium } = await import(pw ? (/^[A-Za-z]:[\\/]/.test(pw) ? pathToFileURL(pw).href : pw) : "playwright");

const URL = process.env.CAPTURA_URL;
if (!URL) { console.error("Defina CAPTURA_URL com o endereço da tela a capturar (ex.: CAPTURA_URL=https://exemplo.com.br/image)."); process.exit(1); }
const PROMPT = "Marca de cafés especiais chamada Bruma";
const P = "captura/ui";
const COMPOSITOR = ".zim-compositor", MENU = ".zim-menu-da-casa", BOTAO_P = "4:5", ITEM_P = "16:9", BOTAO_Q = "2K", ITEM_Q = "4K";
mkdirSync(P, { recursive: true });
const b = await chromium.launch({ headless: true, args: ["--enable-gpu", "--ignore-gpu-blocklist", "--enable-gpu-rasterization"] });
const p = await b.newPage({ viewport: { width: 1600, height: 1000 }, deviceScaleFactor: 6 });
await p.goto(URL, { waitUntil: "domcontentloaded", timeout: 60000 });
await p.waitForTimeout(5000);
await p.addStyleTag({ content: `.vst-pilula,[class*="vst-"]{display:none!important} [aria-label="Abrir suporte"]{display:none!important}` });
await p.evaluate(() => { for (const e of document.querySelectorAll("body *")) { const t = e.innerText || ""; if (/Explorando sem conta/.test(t) && t.length < 80) e.style.display = "none"; } });
await p.getByRole("button", { name: "Diminuir variações" }).first().click().catch(() => {});
await p.waitForTimeout(400);
const r = await p.evaluate(sel => { const e = document.querySelector(sel); if (!e) throw new Error(`Não achei ${sel}: confira COMPOSITOR para esta tela`); const c = e.getBoundingClientRect(); return { x: c.x, y: c.y, width: c.width, height: c.height }; }, COMPOSITOR);
const clip = { x: r.x - 6, y: r.y - 6, width: r.width + 12, height: r.height + 12 };
writeFileSync(`${P}/clip.json`, JSON.stringify(clip));
await p.screenshot({ path: `${P}/vazio.png`, clip });
const ta = p.locator("textarea").first(), caixa = await ta.boundingBox();
await ta.click();
const posicoes = [];
for (let i = 1; i <= PROMPT.length; i++) {
  await p.keyboard.type(PROMPT[i - 1]);
  posicoes.push(await p.evaluate(s => { const q = document.querySelector("textarea"), st = getComputedStyle(q), c = document.createElement("canvas").getContext("2d"); c.font = `${st.fontWeight} ${st.fontSize} ${st.fontFamily}`; c.letterSpacing = st.letterSpacing; return c.measureText(s).width; }, PROMPT.slice(0, i)));
}
await p.screenshot({ path: `${P}/digitado.png`, clip });
writeFileSync(`${P}/tipo.json`, JSON.stringify({ ta: { x: caixa.x - clip.x, y: caixa.y - clip.y, w: caixa.width, h: caixa.height }, posicoes }));
const caixaMenu = () => p.evaluate(sel => { const m = document.querySelector(sel); if (!m) return null; const q = m.getBoundingClientRect(); return { x: q.x, y: q.y, width: q.width, height: q.height }; }, MENU);
await p.getByRole("button", { name: BOTAO_P }).first().click(); await p.waitForTimeout(500);
const m = await caixaMenu(); console.log("menu proporção", JSON.stringify(m));
const f = { x: Math.min(clip.x, m.x) - 4, y: m.y - 4, width: Math.max(clip.x + clip.width, m.x + m.width) - Math.min(clip.x, m.x) + 8, height: clip.y + clip.height - m.y + 8 };
writeFileSync(`${P}/janela.json`, JSON.stringify(f));
await p.screenshot({ path: `${P}/menu_p.png`, clip: f });
const item = async (nome, acao) => { await p.getByRole("menuitem", { name: nome }).first()[acao]().catch(async () => { await p.getByText(nome, { exact: true }).first()[acao](); }); };
await item(ITEM_P, "hover"); await p.waitForTimeout(250); await p.screenshot({ path: `${P}/menu_p_h.png`, clip: f });
await item(ITEM_P, "click"); await p.waitForTimeout(500); await p.screenshot({ path: `${P}/depois_p.png`, clip });
await p.getByRole("button", { name: BOTAO_Q }).first().click(); await p.waitForTimeout(500); await p.screenshot({ path: `${P}/menu_q.png`, clip: f });
await item(ITEM_Q, "hover"); await p.waitForTimeout(250); await p.screenshot({ path: `${P}/menu_q_h.png`, clip: f });
await item(ITEM_Q, "click"); await p.waitForTimeout(500); await p.mouse.move(10, 10); await p.waitForTimeout(200);
await p.screenshot({ path: `${P}/final.png`, clip });
const g = await p.evaluate(() => { const e = [...document.querySelectorAll("button")].find(q => /^Gerar/.test(q.innerText || "")), q = e.getBoundingClientRect(); return { t: e.innerText.replace(/\n/g, " "), x: q.x, y: q.y, w: q.width, h: q.height }; });
writeFileSync(`${P}/gerar.json`, JSON.stringify({ ...g, clip })); console.log("gerar", JSON.stringify(g));
await b.close();
