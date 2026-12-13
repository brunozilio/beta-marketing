// Riscos à mão sobre a foto. O mesmo desenho vai para a API (assets/markup/marcacao.png) e para o filme (assets/markup/tracos.json).
// Edite as coordenadas de GRUPOS para a sua foto, em pixels da imagem. A ordem dos grupos é a ordem em que a caneta desenha na tela.
// Rode da raiz do projeto: node testes/marcacao.mjs
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
const pw = process.env.PLAYWRIGHT_MODULE;
const { chromium } = await import(pw ? (/^[A-Za-z]:[\\/]/.test(pw) ? pathToFileURL(pw).href : pw) : "playwright");

const W = 2496, H = 1664;
let semente = 7;
const rnd = () => ((semente = (semente * 16807) % 2147483647) - 1) / 2147483646;
const treme = (v, a) => v + (rnd() - 0.5) * a;
function suave(pts, passos = 14, tremor = 2.2) {
  const s = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(pts.length - 1, i + 2)];
    for (let k = 0; k < passos; k++) {
      const t = k / passos, t2 = t * t, t3 = t2 * t;
      const f = (a, b, c, d) => 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (3 * b - a - 3 * c + d) * t3);
      s.push([treme(f(p0[0], p1[0], p2[0], p3[0]), tremor), treme(f(p0[1], p1[1], p2[1], p3[1]), tremor)]);
    }
  }
  s.push(pts[pts.length - 1]);
  return s;
}
const circulo = (cx, cy, r, ini = -1.8, volta = 6.5) => { const p = []; for (let i = 0; i <= 26; i++) { const a = ini + volta * i / 26, q = r * (1 + .012 * Math.sin(i * 1.7)); p.push([cx + Math.cos(a) * q, cy + Math.sin(a) * q]); } return p; };
const retangulo = (x0, y0, x1, y1) => [[x0, y0], [(x0 + x1) / 2, y0 - 4], [x1, y0], [x1 + 4, (y0 + y1) / 2], [x1, y1], [(x0 + x1) / 2, y1 + 4], [x0, y1], [x0 - 4, (y0 + y1) / 2], [x0 + 4, y0 - 4], [x0 + 50, y0]];

// Contorno das letras do logo, gerado por scripts/contorno_letras.py. Riscar o contorno faz o modelo manter o peso; riscar à mão fino faz a letra sair fina.
function contorno(arquivo, x0, y0, k = 1) {
  if (!existsSync(arquivo)) { console.log(`AVISO: ${arquivo} não existe. A palavra da marca ficou sem riscos; rode contorno_letras.py.`); return []; }
  return JSON.parse(readFileSync(arquivo, "utf8")).tr.map(q => {
    const p = q.map(([a, b]) => [x0 + a * k, y0 + b * k]); p.push(p[0]); const r = [];
    for (let i = 0; i < p.length - 1; i++) { const [a, b] = p[i], [c, d] = p[i + 1], n = Math.max(1, Math.round(Math.hypot(c - a, d - b) / 14)); for (let j = 0; j < n; j++) r.push([treme(a + (c - a) * j / n, 2.2), treme(b + (d - b) * j / n, 2.2)]); }
    r.push(p[0]); return r;
  });
}

const CX = 560, CY = 622, R = 272;
const disco = [suave(circulo(CX, CY, R), 7, 2.4)];
for (const [dy, f] of [[.1, .985], [.28, .93], [.45, .84], [.62, .71], [.78, .53]]) { const y = CY + dy * R, m = Math.sqrt(1 - dy * dy) * f * R; disco.push(suave([[CX - m, y + 3], [CX - m * .2, y - 4], [CX + m * .4, y + 3], [CX + m, y - 2]], 7, 1.6)); }
const GRUPOS = [
  { nome: "simbolo", tracos: disco },
  { nome: "palavra", tracos: contorno("assets/markup/contorno.json", 900, 498) },
  { nome: "porta", tracos: [suave(retangulo(1398, 1052, 1728, 1374), 10, 2.2)] },
  { nome: "calcada", tracos: [suave(retangulo(330, 1430, 1110, 1592), 10, 2.2)] },
];

const b = await chromium.launch({ headless: true }), p = await b.newPage();
const png = await p.evaluate(({ GRUPOS, W, H }) => { const c = document.createElement("canvas"); c.width = W; c.height = H; const x = c.getContext("2d"); x.strokeStyle = "#ff2a2a"; x.lineWidth = 11; x.lineCap = "round"; x.lineJoin = "round"; for (const g of GRUPOS) for (const t of g.tracos) { x.beginPath(); t.forEach(([a, e], i) => i ? x.lineTo(a, e) : x.moveTo(a, e)); x.stroke(); } return c.toDataURL("image/png"); }, { GRUPOS, W, H });
writeFileSync("assets/markup/marcacao.png", Buffer.from(png.split(",")[1], "base64"));
writeFileSync("assets/markup/tracos.json", JSON.stringify({ W, H, grupos: GRUPOS.map(g => ({ nome: g.nome, tracos: g.tracos.map(t => t.map(([a, e]) => [Math.round(a), Math.round(e)])) })) }));
await b.close(); console.log("ok", GRUPOS.map(g => g.nome + ":" + g.tracos.length).join(" "));
