// MODELO DE STORYBOARD: o filme de referência do GPT Image 2.6 com a marca-exemplo BRUMA.
// Roda antes de existir imagem (placas provisórias). Reescreva cena por cena; o mapa está em references/cenas.md.
// Grade da trilha: 88 BPM, batida de 0,6818 s. Mantenha 88 BPM ou refaça os tempos; a grade se mede com scripts/batidas.py da skill.
//  0,00 lockup + slam do título         | 2,30 "Comece com um nome."       | 3,72 interface real, digitação, menus, clique
//  9,48 pixels formam o logo            | 10,53 logo em vetor              | 12,6 mergulho no disco vira céu
// 13,30 fachada, riscos, reveal         | 18,78 mesmo logo em 5 peças      | 21,51 texto com acento | 24,24 outdoor 4K
// 26,96 antes e depois, edição precisa  | 29,69 GIF: palavra com janelas, reação, parede de 9 loops
// a partir daqui tudo anda D (4 batidas): "Do nome a uma marca inteira" | vazio de grave | mural | clarão e lockup final
import { W, H, FPS, GPU, CAMD, clamp, lerp, prog, hash, E, kf, mola, bg, preto, anel, quad, brilho, camera, txt, canvasTex, IMG, loadImg, loadSvg, texCanvas, atualiza, renderiza, pixels, registraClipe, preparaClipes, quadroClipe, clipeInfo } from './motor.js';
import { LOGO, logoCanvas, vetorCanvas } from './marca.js';

const b = 60 / 88, T = n => .6 + n * b;
const D = 4 * b, FIM_GIF = 31.78 + D;
export const DUR = 43.62 + D;
const CEU = [62 / 255, 114 / 255, 199 / 255], COB = [.043, .184, .659];
const AZ = [.42, .71, .92], AZG = [.22, .55, 1.], GELO = [.86, .94, 1.];
const INK = { fonte: 'Inter Tight', peso: 600, trk: -.042, pad: .55 };
const mix = (a, c, p) => a.map((v, i) => lerp(v, c[i], p));
const zoomZ = z => CAMD * (1 - 1 / z);

const GEOM = { k: 1.35, cw: 1036, ch: 197.44, ta: { x: 102, y: 34 } };
let POS = [], JAN = { w: 1044, h: 384.67, x: -4, y: -183.04 };
const PL = (x, y) => [(x - GEOM.cw / 2) * GEOM.k, (y - GEOM.ch / 2) * GEOM.k];

// Nome do GIF e número de quadros. Pasta: assets/gif/q/<nome>/001.png...
const GIFS = [['g-letras', 16], ['g-disco', 16], ['g-expresso', 16], ['g-pilha', 16], ['h-acorda', 12], ['h-graos', 12], ['h-lata', 12], ['h-sacola', 12], ['h-fachada', 12], ['h-barista', 12]];
// Clipes de vídeo, para filme de modelo de vídeo: nome, pasta, quadros, fps. Ver references/produto-video.md.
const CLIPES = [];
// Em que tempo cada clipe toca: nome, início no filme, fim no filme.
const JANELAS_CLIPE = [];
const vq = (nome, t, ini) => quadroClipe(nome, Math.floor((t - ini) * clipeInfo(nome).fps));
const FOTOS = ['fachada-antes', 'fachada-depois', 'lata', 'lata-escura', 'copo', 'barista', 'sacola', 'avental', 'xicara', 'familia', 'cartaz', 'cardapio', 'cartao', 'outdoor', 'balcao', 'anuncio'];
const UI = ['vazio', 'digitado', 'menu_p', 'menu_p_h', 'depois_p', 'menu_q', 'menu_q_h', 'final'];
let cvZoom, ctxZoom, texZoom, cvRisco, ctxRisco, texRisco, TRACOS, PTS = [], GIF = {};
export async function carregar() {
  for (const [n, u, w] of [['Inter Tight', '/filme/a/InterTight.ttf', '100 900'], ['Panchang', '/filme/a/panchang-700-normal.woff2', '700']]) { try { const f = new FontFace(n, `url(${u})`, { weight: w }); await f.load(); document.fonts.add(f); } catch { console.log('fonte faltando: ' + u); } }
  for (const [n, p, q, f] of CLIPES) registraClipe(n, p, q, f);
  await Promise.all(FOTOS.map(n => loadImg(n, `/assets/final/${n}.jpg`)));
  await Promise.all(UI.map(n => loadImg(n, `/captura/ui/${n}.png`)));
  await loadImg('icones', '/filme/a/icones-vidro.png');
  await loadImg('zimlock', '/filme/a/zim-studio-logo.png');
  await loadSvg('mao', '/filme/a/svg-mao.svg', 700);
  const tp = await fetch('/captura/ui/tipo.json').then(r => r.ok ? r.json() : null); if (tp) { POS = tp.posicoes; GEOM.ta = tp.ta; } else POS = Array.from({ length: 37 }, (_, i) => (i + 1) * 8);
  const cl = await fetch('/captura/ui/clip.json').then(r => r.ok ? r.json() : null), ja = await fetch('/captura/ui/janela.json').then(r => r.ok ? r.json() : null);
  if (cl) { GEOM.cw = cl.width; GEOM.ch = cl.height; } if (cl && ja) JAN = { w: ja.width, h: ja.height, x: ja.x - cl.x, y: ja.y - cl.y };
  TRACOS = await fetch('/assets/markup/tracos.json').then(r => r.ok ? r.json() : null); if (!TRACOS) { window.PROVISORIAS.push('tracos.json'); TRACOS = { grupos: [{ tracos: [] }, { tracos: [] }, { tracos: [] }, { tracos: [] }] }; }
  for (const [g, n] of GIFS) { GIF[g] = []; for (let i = 1; i <= n; i++) GIF[g].push(await loadImg(`${g}${i}`, `/assets/gif/q/${g}/${String(i).padStart(3, '0')}.png`)); }
  cvZoom = document.createElement('canvas'); cvZoom.width = W; cvZoom.height = H; ctxZoom = cvZoom.getContext('2d'); texZoom = texCanvas(cvZoom);
  cvRisco = document.createElement('canvas'); cvRisco.width = 1248; cvRisco.height = 832; ctxRisco = cvRisco.getContext('2d'); texRisco = texCanvas(cvRisco);
  const PH = Math.round(400 * LOGO.h / LOGO.w), c = document.createElement('canvas'); c.width = 400; c.height = PH; const x = c.getContext('2d', { willReadFrequently: true }); logoCanvas(x, 400 / LOGO.w, -LOGO.x * 400 / LOGO.w, -LOGO.y * 400 / LOGO.w);
  const d = x.getImageData(0, 0, 400, PH).data, alvo = [];
  for (let j = 0; j < PH; j += 2) for (let i = 0; i < 400; i += 2) if (d[(j * 400 + i) * 4 + 3] > 128) alvo.push([i / 400 - .5, j / PH - .5]);
  for (let i = 0; i < 560; i++) { const a = hash(i * 1.3) * 6.283, v = 240 + hash(i * 2.1) * 1250, q = alvo[Math.floor(hash(i * 3.7) * alvo.length)]; PTS.push({ a, v, t: q, s: 6 + hash(i * 4.9) * 11, d: hash(i * 5.3) * .1, c: hash(i * 6.1) }); }
}

function linha(pal, st, cx) {
  const sp = txt(' ', st).adv; let tot = 0; const it = pal.map(p => { const k = txt(p, st); tot += k.adv; return k; }); tot += sp * (pal.length - 1);
  let x = (cx ?? 0) - tot / 2; return it.map(k => { const r = { k, x: x + k.adv / 2 }; x += k.adv + sp; return r; });
}
function frase(pal, st, o, t, t0, stag = .09) {
  const L = linha(pal, st, o.x ?? 0);
  L.forEach((r, i) => {
    const p = prog(t, t0 + i * stag, t0 + i * stag + .28), e = E.outC(p); if (p <= 0) return;
    const sai = o.sai ? E.inC(prog(t, o.sai, o.sai + .22)) : 0;
    const dest = (o.azul ?? []).includes(i);
    const q = { x: r.x, y: (o.y ?? 0) + (1 - e) * 14 - sai * 26, z: o.z ?? 0, op: e * (1 - sai), blur: (1 - e) * 10 + sai * 12, cor: dest ? AZ : [1, 1, 1] };
    if (dest || o.glow) brilho(r.k, { ...q, blur: 0 }, { blur: 30, cor: AZG, amt: .9 });
    quad(r.k, q);
  });
}
function scrim(op) { if (op <= 0) return; const k = canvasTex('scrim', 8, 256, (x, w, h) => { const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, 'rgba(2,4,10,0)'); g.addColorStop(.55, 'rgba(2,4,10,.62)'); g.addColorStop(1, 'rgba(2,4,10,.9)'); x.fillStyle = g; x.fillRect(0, 0, w, h); }); quad(k, { y: H / 2 - 190, w: W, h: 380, op }); }
function faixas(op = 1) { const h = 126; quad(null, { y: -H / 2 + h / 2, w: W, h, cor: [.006, .008, .014], op }); quad(null, { y: H / 2 - h / 2, w: W, h, cor: [.006, .008, .014], op }); }
function marca(t) {
  const a = (t > 34.69 && t < 36.05) ? .65 : 1;
  quad(IMG.zimlock, { x: 800, y: -474, w: 208, h: 48.7, op: .94 * a });
}

// ---------------- abertura
function lockup(t, o = {}) {
  const y = o.y ?? 0, s = o.s ?? 1, op = o.op ?? 1;
  quad(IMG.zimlock, { x: 0, y, w: 340 * s, h: 79.6 * s, op });
}
function titulo(t, o) {
  const st = { fonte: 'Panchang', peso: 700, tam: 170, trk: -.035, skew: -.24, pad:.35 };
  const tt = txt('GPT 2.6', st), base = { x: (o.x ?? 0) - 34 * (o.s ?? 1), y: o.y ?? 0, s: o.s ?? 1, op: o.op ?? 1 };
  if (o.ghost) { quad(tt, { ...base, x: base.x + 13, y: base.y + 7, cor: [.22, .52, .95], op: o.ghost, gl: o.gl, glS: o.glS, add: true }); }
  if (o.glow) brilho(tt, { ...base, rip: o.rip, ripF: 34, ripP: o.ripP, scan: o.scan }, { blur: 44, cor: AZG, amt: o.glow, expo: 1.4 });
  quad(tt, { ...base, cor: o.cor ?? [1, 1, 1], cor2: o.cor2, rip: o.rip, ripF: 34, ripP: o.ripP, scan: o.scan, gl: o.gl, glS: o.glS, ca: o.ca ?? 0 });
}
function s_abertura(t) {
  bg({});
  const p = t - T(0), fora = kf(t, [[T(0), 1], [2.1, .9, 'lin']]), push = kf(t, [[2.05, 1], [2.3, 1.75, 'inX']]);
  camera({ z: zoomZ(push), rz: kf(t, [[2.05, 0], [2.3, .03, 'inC']]) });
  const yL = kf(t, [[.5, 0], [.68, -176, 'outX'], [2.1, -158, 'lin']]), sL = kf(t, [[.5, 1.08], [.68, .82, 'outX'], [2.1, .78, 'lin']]);
  lockup(t, { y: yL + kf(t, [[0, 6], [.5, 0, 'lin']]), s: sL, op: 1 });
  if (p < 0) return;
  const s = kf(p, [[0, 1.75], [.07, 1.14, 'outC'], [.22, 1, 'outC']]) * fora;
  titulo(t, {
    y: kf(p, [[0, 34], [.2, 8, 'outC']]), s,
    rip: kf(p, [[0, 130], [.1, 64], [.24, 10], [.34, 0]]), ripP: t * 26, scan: kf(p, [[0, 120], [.12, 40], [.3, 0]]),
    cor: mix(AZ, [1, 1, 1], kf(p, [[.04, 0], [.3, 1]])), cor2: mix(AZ, [.74, .8, .88], kf(p, [[.04, 0], [.3, 1]])),
    gl: kf(p, [[.1, 0], [.15, 46], [.42, 30], [.56, 0]]), glS: Math.floor(t * 18) / 7, ghost: kf(p, [[.1, 0], [.17, .95], [.42, .7], [.5, 0]]), glow: kf(p, [[0, 1.], [.34, .46], [.9, .2]]), ca: kf(p, [[0, 14], [.3, 2], [.46, 0]]),
  });
  const q = t - T(1); if (q < 0) return;
  const wP = kf(q, [[0, 2200], [.3, 430, 'outX']]), yP = 186 * fora + 8;
  quad(null, { y: yP + 34, w: wP * fora * 1.2, h: 2, cor: AZ, op: .9 * (1 - prog(q, .3, .5) * .55) });
  if (q >.12) frase(['agora', 'no', 'Zim', 'Studio'], {...INK, tam: 40, peso: 500 }, { y: yP - 6, x: 0 }, t, T(1) +.14,.07);
  const ic = IMG.icones, cx = [238, 622, 1003, 1382, 1763], xs = [-540, -386, 386, 540, 694];
  cx.forEach((c, i) => {
    const m = mola(t - (T(1) + .36 + i * .07), 3.4, .5); if (m <= 0) return;
    const c0 = [(c - 186) / 2000, 232 / 859], c1 = [(c + 186) / 2000, 622 / 859];
    quad(ic, { x: xs[i] * fora, y: yP + (i % 2 ? -4 : 6), w: 124 * m * fora, h: 124 * m * fora, c0, c1, add: true, op: clamp(m), rz: (1 - m) * .4 });
  });
}
// ---------------- "Comece com um nome."
function s_nome(t) {
  bg({ bri: 1.05 });
  const p = t - 2.3;
  const r = kf(p, [[0, 30], [.5, 560, 'outC'], [1.05, 1200, 'lin']]), w = kf(p, [[0, 46], [.5, 92], [1, 170]]), amt = kf(p, [[0, 1.05], [.42, .86], [.95, 0]]);
  anel({ r, w, amt, cell: 15 });
  anel({ r: r * .28, w: w * .9, amt: kf(p, [[0, 1.6], [.24, 0]]), cell: 15 });
  const st = { ...INK, tam: 118, peso: 650 }, L1 = linha(['Comece', 'com'], st), L2 = linha(['um', 'nome.'], st), sai = E.inC(prog(t, 3.42, 3.76));
  const dy = -sai * 96;
  const voo = (Li, y, dir, t0) => Li.forEach((q, i) => {
    const f = E.outX(prog(t, t0, t0 + .46)), d = dir * (1 - f);
    const azul = (Li === L2 && i === 1) ? kf(t, [[2.5, 1], [3.05, 1], [3.5, 0]]) : 0;
    const o = { x: q.x + d * (430 + i * 130), y: y + (1 - f) * -70 * dir + dy, z: (1 - f) * 1300, ry: d * .95, rz: d * .05, op: clamp(f * 2) * (1 - sai), blur: (1 - f) * 18 + sai * 9, cor: mix([1, 1, 1], AZ, azul) };
    if (azul > 0) brilho(q.k, { ...o, blur: 0 }, { blur: 36, cor: AZG, amt: azul * 1.2 });
    else brilho(q.k, { ...o, blur: 0 }, { blur: 30, cor: AZG, amt: .42 });
    quad(q.k, o);
  });
  voo(L1, -62, 1, 2.3); voo(L2, 62, -1, 2.33);
}
// ---------------- compositor real
function placa(nome, o = {}) { quad(IMG, { w: GEOM.cw * GEOM.k, h: GEOM.ch * GEOM.k, rad: 14, bordW: 1.2, bord: [.55,.72, 1,.32],...o }); }
function s_ui(t) {
  bg({ bri: .9 });
  const cam = (x, y, z) => { camera({ x, y, z: zoomZ(z), rx: kf(t, [[3.7, .07], [4.6, .02], [7.8, -.01], [8.8, .03]]), ry: kf(t, [[3.7, -.11], [6.1, .015, 'lin'], [7.9, .02], [9.2, -.06]]) }); };
  const iT = 3.95, fT = 6.0, nCh = POS.length;
  const dig = clamp(Math.floor(prog(t, iT, fT) * nCh + hash(Math.floor(t * 30)) * .4), 0, nCh);
  const cont = prog(t, iT, fT) * nCh, ci = Math.floor(cont), pc = ci <= 0 ? POS[0] * cont : ci >= nCh ? POS[nCh - 1] : lerp(POS[ci - 1], POS[ci], cont - ci);
  const cx = PL(GEOM.ta.x + (dig ? POS[dig - 1] : 0), GEOM.ta.y + 10), cxS = PL(GEOM.ta.x + pc, GEOM.ta.y + 10);
  const [c1x, c1y] = PL(590, 150); const chipP = PL(306, 159), chipQ = PL(499, 159), gerar = PL(959, 159);
  const seg = kf(t, [[3.6, 0], [3.95, .0], [fT, 1, 'lin']]);
  let camX = lerp(PL(102 + 90, 40)[0], cxS[0] - 90, E.ioC(seg)), camY = cx[1] + 12, z = kf(t, [[3.6, 2.2], [3.98, 3.65, 'outX'], [fT, 3.9, 'lin']]);
  if (t >= 5.98) { const w = E.ioX(prog(t, 5.98, 6.3)), w2 = E.ioX(prog(t, 7.08, 7.36)), w3 = E.ioX(prog(t, 7.72, 8.14));
    camX = lerp(camX, chipP[0], w); camY = lerp(camY, chipP[1] - 150, w); z = lerp(z, 2.45, w);
    camX = lerp(camX, chipQ[0] + 10, w2); camY = lerp(camY, chipQ[1] - 70, w2);
    camX = lerp(camX, 0, w3); camY = lerp(camY, 8, w3); z = lerp(z, 1.18, w3); }
  if (t >= 8.8) { const w = E.ioC(prog(t, 8.8, 9.42)); camX = lerp(camX, gerar[0] - 60, w); camY = lerp(camY, gerar[1] - 12, w); z = lerp(z, 2.75, w); }
  cam(camX + Math.sin(t * 1.1) * 3, camY + Math.cos(t * .9) * 2, z);
  const nome = t < iT ? 'vazio' : t < 6.72 ? 'digitado' : t < 7.5 ? 'depois_p' : 'final';
  const blurUI = kf(t, [[7.72, 0], [7.92, 7], [8.1, 0]]) + kf(t, [[9.0, 0], [9.42, 0]]);
  const mos = t < 4.05 ? [11, E.outC(prog(t, 3.72, 4.05)), .7, 3] : undefined;
  placa(nome, { mos, blur: blurUI });
  if (nome === 'digitado' && dig < nCh) {
    const x0 = PL(GEOM.ta.x + (dig ? POS[dig - 1] : 0), 0)[0] + 1, x1 = PL(GEOM.ta.x + 380, 0)[0], [, y] = PL(0, GEOM.ta.y + 10);
    quad(IMG.digitado, { x: (x0 + x1) / 2, y, w: x1 - x0, h: 24 * GEOM.k, c0: [640 / GEOM.cw, 40 / GEOM.ch], c1: [760 / GEOM.cw, 64 / GEOM.ch] });
  }
  if (t >= iT && t < 6.0) { const pisca = dig < nCh ? 1 : (Math.floor(t * 3) % 2 ? .2 : 1); quad(null, { x: cx[0] + 2, y: cx[1], w: 1.8, h: 19 * GEOM.k, cor: [.9, .95, 1], op: pisca }); }
  const menu = (nomeM, cx0, cy0, cw, chh, ini, fim, alvoY) => {
    const a = E.outX(prog(t, ini, ini + .16)), f = E.inC(prog(t, fim, fim + .1)); if (a <= 0 || f >= 1) return;
    const [x, y] = PL(JAN.x + cx0 + cw / 2, JAN.y + cy0 + chh / 2);
    const m = { x, y: y + (1 - a) * 12 - f * 6, w: cw * GEOM.k, h: chh * GEOM.k, c0: [cx0 / JAN.w, cy0 / JAN.h], c1: [(cx0 + cw) / JAN.w, (cy0 + chh) / JAN.h], op: a * (1 - f), rad: 10 };
        quad(IMG[t > ini + .32 ? nomeM + '_h' : nomeM], m);
  };
  menu('menu_p', 400.33, 3.8, 68.2, 317.4, 6.26, 6.72, 300);
  menu('menu_q', 472, 225.5, 63, 96.5, 7.14, 7.5, 80);
  if (t > 8.72) mao(t, gerar);
}
const CLICK = 9.48;
function mao(t, g) {
  const a = E.outC(prog(t, 8.8, 9.3)), pr = t < CLICK ? E.inC(prog(t, CLICK - .1, CLICK)) : 1 - E.outC(prog(t, CLICK, CLICK + .2));
  const x = lerp(g[0] + 330, g[0] + 8, a) - pr * 2, y = lerp(g[1] + 330, g[1] + 26, a) + pr * 4, s = 50 * (1 - pr * .1);
  if (t > CLICK) { const r = E.outX(prog(t, CLICK, CLICK + .36)); quad(null, { x: g[0], y: g[1], w: 150 + r * 210, h: 50 + r * 120, rad: 30 + r * 60, cor: AZ, op: (1 - r) * .5, add: true }); }
  quad(IMG.mao, { x, y, w: s, h: s, rz: -.2 + (1 - a) * .3, op: 1 - prog(t, CLICK + .3, CLICK + .55) });
}
function s_pixels(t) {
  const p = t - CLICK, g = [PL(959, 159)[0], PL(959, 159)[1]], zoomG = 2.75;
  const ox = 0, oy = 0;
  PTS.forEach((q, i) => {
    const pt = clamp((p - q.d) / .52); if (p < q.d) return;
    const ex = E.outX(pt), vx = Math.cos(q.a) * q.v, vy = Math.sin(q.a) * q.v * .62;
    const conv = E.ioX(prog(t, 9.86 + q.d * 1.6, 10.5));
    const xE = ox + vx * ex, yE = oy + vy * ex, xA = q.t[0] * 1060, yA = q.t[1] * 1060 * LOGO.h / LOGO.w;
    const x = lerp(xE, xA, conv), y = lerp(yE, yA, conv);
    const cor = q.c < .5 ? AZ : q.c < .8 ? [.2, .5, .95] : [1, 1, 1];
    quad(null, { x, y, w: q.s * (1 - conv * .35), h: q.s * (1 - conv * .35), cor: mix(cor, [1, 1, 1], conv), op: clamp(pt * 6), add: true });
  });
}
// ---------------- logo vetor com mergulho
function s_logo(t) {
  const r = kf(t, [[10.53, 1], [12.45, 1.06, 'lin'], [13.28, 90, 'inX']]);
  if (t < 12.3) { bg({ bri: .85 }); } else { bg({ bri: .85 * (1 - prog(t, 12.8, 13.1)) }); }
  const L = 1060, s0 = L / LOGO.w, s = s0 * r;
  const foco = E.inC(prog(t, 12.45, 13.0));
  const px = lerp(W / 2 - LOGO.w / 2 * s, W / 2 - 207 * s, foco), py = lerp(H / 2 - LOGO.h / 2 * s, H / 2 - 118 * s, foco);
  const nos = prog(t, 11.15, 11.9) * (1 - prog(t, 12.34, 12.5)), m = prog(t, 12.86, 13.22);
  const cc = mix(mix([1, 1, 1], [.15, .17, .21], nos), CEU, m).map(v => Math.round(v * 255));
  ctxZoom.clearRect(0, 0, W, H); logoCanvas(ctxZoom, s, px, py, `rgb(${cc[0]},${cc[1]},${cc[2]})`); if (nos > 0) vetorCanvas(ctxZoom, s, px, py, nos); atualiza(texZoom, cvZoom);
  const fl = 1 - prog(t, 10.53, 10.75);
  quad(texZoom, { w: W, h: H, op: 1 });
  if (fl > 0) quad(texZoom, { w: W, h: H, blur: 9, add: true, op: fl * .6, cor: AZ });
  if (t < 12.6) {
    const s2 = 1 - prog(t, 12.3, 12.55);
    frase(['Vetor', 'de', 'verdade.'], { ...INK, tam: 46 }, { y: 200, azul: [0], sai: 12.3 }, t, 10.78, .09);
    const nome = txt('bruma-logo.svg', { fonte: 'Inter Tight', peso: 500, tam: 28, trk: 0, pad: .5 });
    quad(nome, { y: 262, op: prog(t, 11.1, 11.35) * s2 * .8 });
  }
}
// ---------------- fachada: riscos e loja aberta
const PRAZO = [[14.2, 14.92], [14.92, 15.62], [15.62, 15.96], [15.96, 16.3]];
function desenhaRiscos(t) {
  const c = ctxRisco; c.clearRect(0, 0, 1248, 832); c.strokeStyle = '#ff2a2a'; c.lineWidth = 5.6; c.lineCap = 'round'; c.lineJoin = 'round';
  TRACOS.grupos.forEach((g, i) => {
    const [a, f] = PRAZO[i], tot = g.tracos.reduce((s, q) => s + q.length, 0), n = prog(t, a, f) * tot; let usado = 0;
    for (const q of g.tracos) { const qt = Math.min(q.length, Math.floor(n - usado)); if (qt < 2) break; c.beginPath(); for (let j = 0; j < qt; j++) { const [x, y] = q[j]; j ? c.lineTo(x / 2, y / 2) : c.moveTo(x / 2, y / 2); } c.stroke(); usado += q.length; }
  });
  atualiza(texRisco, cvRisco);
}
function ponta(t) {
  for (let i = 0; i < 4; i++) { const [a, f] = PRAZO[i]; if (t >= a && t < f) { const g = TRACOS.grupos[i], tot = g.tracos.reduce((s, q) => s + q.length, 0); let n = Math.floor(prog(t, a, f) * tot); for (const q of g.tracos) { if (n < q.length) return q[Math.max(0, n)]; n -= q.length; } } }
  return null;
}
const REVEAL = 16.35;
function s_fachada(t) {
  preto(CEU);
  const wF = W, hF = wF * 1664 / 2496, esc = kf(t, [[13.3, 1.14], [14.14, 1.03, 'ioC'], [REVEAL, 1.04, 'lin'], [18.8, 1.1, 'lin']]);
  const vis = H / esc / 2, cima = -hF / 2 + vis, baixo = hF / 2 - vis;
  const yC = t < 14.14 ? kf(t, [[13.3, -1500], [14.14, cima, 'ioC']]) : lerp(cima, baixo, E.ioC(prog(t, 15.56, 16.1)));
  camera({ z: zoomZ(esc), y: yC + Math.sin(t * 1.3) * 1.2, x: Math.cos(t * 1.1) * 1.8 });
  const R = { w: wF, h: hF };
  quad(IMG['fachada-antes'], { x: 0, y: -hF / 2 - 1500, w: wF * 1.6, h: 3000, c0: [0, 0], c1: [1, .004], blur: 60 });
  quad(IMG['fachada-antes'], { ...R, sat: 1, op: 1 });
  if (t >= 14.2 && t < REVEAL + .5) { desenhaRiscos(t); quad(texRisco, { ...R }); }
  if (t >= REVEAL) quad(IMG['fachada-depois'], { ...R, mos: t < REVEAL + .55 ? [34, E.outC(prog(t, REVEAL, REVEAL + .5)), 1.4, 5] : undefined });
  camera({});
  frase(['Riscou,', 'mudou.'], { ...INK, tam: 74, peso: 650 }, { y: -418 - (yC - cima) * esc }, t, 14.34, .34);
}
// ---------------- uma referência, todas as peças: logo sempre no mesmo ponto
const TRAVA = [
  { n: 'lata', cx: .4983, cy: .6136, fw: .3232, l: 720 },
  { n: 'copo', cx: .5075, cy: .6333, fw: .3741, l: 720 },
  { n: 'sacola', cx: .3835, cy: .5525, fw: .1705, l: 720, rz: .125 },
  { n: 'fachada-depois', cx: .5333, cy: .3747, fw: .347, l: 720 },
  { n: 'avental', cx: .616, cy: .492, fw: .694, l: 1780 },
];
function s_trava(t) {
  const ini = 18.78, TT = [0, b, 2 * b, 3 * b, 3.5 * b], i = t - ini >= TT[4] ? 4 : t - ini >= TT[3] ? 3 : t - ini >= TT[2] ? 2 : t - ini >= TT[1] ? 1 : 0, P = TRAVA[i], im = IMG[P.n];
  const u = t - ini - TT[i], push = 1 + u * .05, wi = P.l / P.fw * push, hi = wi * im.h / im.w;
  preto([.04, .05, .08]);
  camera({ rz: P.rz ?? 0 });
  quad(im, { x: (.5 - P.cx) * wi, y: (.5 - P.cy) * hi, w: wi, h: hi });
  camera({});
  const fl = 1 - prog(u, 0, .09); if (fl > 0) quad(null, { w: W, h: H, op: fl * .34, add: true });
  faixas();
  frase(['Um', 'logo.', 'Todas', 'as', 'peças.'], { ...INK, tam: 58, peso: 650 }, { y: 476, azul: [3, 4], sai: 21.3 }, t, 18.92, .13);
}
// ---------------- cardápio
function s_cardapio(t) {
  preto([.02, .03, .05]);
  const im = IMG.cardapio, wi = 2500, hi = wi * im.h / im.w;
  const y = kf(t, [[21.51, -520], [22.1, -250, 'outX'], [23.25, 330, 'lin']]), x = kf(t, [[21.51, 230], [23.25, 300, 'lin']]);
  camera({ y, x, z: zoomZ(kf(t, [[21.51, 1.12], [22.1, 1, 'outX']])), rz: .09 });
  quad(im, { w: wi, h: hi });
  camera({});
  if (t >= 23.2) {
    const b1 = IMG.cartao, q = E.ioC(prog(t, 23.2, 24.24)), w = W * lerp(1.14, 1.06, q), h = w * b1.h / b1.w;
    quad(b1, { x: 10, y: lerp(150, -40, q), w, h });
  }
  faixas();
  frase(['Cada', 'acento', 'no', 'lugar.'], { ...INK, tam: 58, peso: 650 }, { y: 476, azul: [1], sai: 24.1 }, t, 21.9, .12);
}
// ---------------- outdoor 4K: abre colado na letra e recua até a rua
function s_outdoor(t) {
  preto([.01, .012, .02]);
  const im = IMG.outdoor, wi = W, hi = wi * im.h / im.w, r = E.ioX(prog(t, 24.5, 25.7));
  const z = lerp(3.1, 1.02, r), x = lerp(-345, 0, r), y = lerp(-226, 0, r);
  camera({ x, y, z: zoomZ(z + (t - 24.24) * .012) });
  quad(im, { w: wi, h: hi });
  camera({});
  faixas();
  frase(['4K,', 'até', 'no', 'outdoor.'], { ...INK, tam: 58, peso: 650 }, { y: 476, azul: [0], sai: 26.78 }, t, 25.72, .12);
}
// ---------------- vidro
function vidro(tex, o) {
  const { x, y, z = 0, ry = 0, rx = 0, rz = 0, w, h, blur = 0, c0, c1, op = 1 } = o, base = { x, y, ry, rx, rz, w, h, rad: 34, op };
  for (let i = 11; i >= 1; i--) quad(null, { ...base, z: z - i * 2.4, cor: [.55, .74, .92], op: .08 * op });
  quad(tex, { ...base, z, blur, c0, c1, sat: .97 });
  quad(null, { ...base, z: z + .5, cor: [1, 1, 1], cor2: [.8, .9, 1], op: .07 * op, add: true, bordW: 2, bord: [.72, .84, 1, .42] });
}
function etiqueta(texto, cor, o) {
  const st = { ...INK, peso: 800, it: true, tam: 44, trk: -.02 }, k = txt(texto, st);
  quad(null, { x: o.x, y: o.y, z: o.z, ry: o.ry, rz: o.rz, w: k.adv + 44, h: 62, rad: 7, cor: cor[0], cor2: cor[1], op: o.op });
  quad(k, { x: o.x, y: o.y, z: o.z + 1, ry: o.ry, rz: o.rz, op: o.op });
}
function s_antesDepois(t) {
  bg({ bri: .92 }); const u = t - 26.96;
  camera({ ry: Math.sin(t * .9) * .025, x: kf(u, [[0, 0], [2.7, 26, 'lin']]) });
  const iA = IMG.lata, iB = IMG['lata-escura'], zm = E.ioC(prog(u, .72, 1.5)), c0 = [lerp(.04, .34, zm), lerp(.22, .635, zm)], c1 = [lerp(.96, .66, zm), lerp(.74, .83, zm)];
  const nA = E.outX(prog(u, 0, .5)), nB = E.outX(prog(u, .1, .62)), foco = 1 - prog(u, .34, .72), trocaT = 1;
  const wP = 780, hP = wP / 1.33;
  vidro(iA, { x: -418, y: lerp(620, 6, nA), z: lerp(-500, 0, nA), ry: .36, rz: -.02, w: wP, h: hP, c0, c1, op: clamp(nA * 2) });
  vidro(iB, { x: 418, y: lerp(-620, -10, nB), z: lerp(-500, 0, nB), ry: -.36, rz: .02, w: wP, h: hP, c0, c1, blur: foco * 22, op: clamp(nB * 2) });
  etiqueta('Antes', [[.15, .42, .95], [.08, .26, .72]], { x: -680, y: 276, z: 120, ry: .36, rz: -.09, op: prog(u, .3, .44) });
  etiqueta('Depois', [[1, .22, .42], [.85, .07, .3]], { x: 690, y: 262, z: 120, ry: -.36, rz: -.07, op: prog(u, .4, .54) });
  frase(['Só', 'muda', 'o', 'que', 'você', 'pediu.'], { ...INK, tam: 66, peso: 650 }, { y: -404, azul: [4, 5] }, t, 27.42, .1);
}
function s_alterna(t) {
  preto([.02, .03, .05]); const u = t - 28.32, passo = b / 2, n = Math.floor(u / passo), depois = n % 2 === 1 || u >= passo * 3;
  const im = depois ? IMG['lata-escura'] : IMG.lata, c0 = [.333, .667], c1 = [.668, .818], w0 = 1930, push = 1 + u * .01;
  camera({ z: zoomZ(push) });
  quad(im, { w: w0, h: w0 * ((c1[1] - c0[1]) * im.h) / ((c1[0] - c0[0]) * im.w), c0, c1, sat: .97 });
  camera({});
  faixas();
  etiqueta(depois ? 'Depois' : 'Antes', depois ? [[1, .22, .42], [.85, .07, .3]] : [[.15, .42, .95], [.08, .26, .72]], { x: -330, y: -476, z: 0, ry: 0, rz: -.02, op: 1 });
  quad(txt('Pedido: torra escura, lote 015', { ...INK, tam: 36, peso: 500, trk: -.01 }), { x: 120, y: -476, op: .88 });
  const L = linha(['Só', 'muda', 'o', 'que', 'você', 'pediu.'], { ...INK, tam: 58, peso: 650 });
  L.forEach((r, i) => quad(r.k, { x: r.x, y: 476, cor: i >= 4 ? AZ : [1, 1, 1] }));
}
const HIT = [29.727, 29.897, 30.068], Z0 = 30.75, Z1 = 31.09, G0 = 30.69, BENTO = 32.03, PAREDE = 32.287, REPETE = 33.823, SEMI = b / 4, FORA = 34.33;
const gq = (nome, t, ini = G0) => { const q = t < REPETE ? t: REPETE + ((t - REPETE) % SEMI), n = GIF[nome].length, k = Math.floor((q - ini) / (2 * b / n)); return GIF[nome][((k % n) + n) % n]; };
let GL = null;
function mede(x, w, h) {
  let tam = 1400; x.font = `700 ${tam}px "Panchang"`; x.letterSpacing = '-20px';
  tam = tam * 3060 / x.measureText('GIF').width; x.font = `700 ${tam}px "Panchang"`;
  const larg = x.measureText('GIF').width, base = h / 2 + tam * .37, x0 = w / 2 - larg / 2 - tam * .05, a = x.measureText('G').width, c = x.measureText('GI').width;
  GL = { g: (x0 + a / 2 - w / 2) / 2, i: (x0 + (a + c) / 2 - w / 2) / 2, f: (x0 + (c + larg) / 2 - w / 2) / 2 };
  return { x0, base, of: { G: 0, I: a, F: c } };
}
const letra = l => canvasTex('letra-' + l, 3840, 2160, (x, w, h) => { const q = mede(x, w, h); x.fillStyle = '#fff'; x.setTransform(1, 0, -.2, 1, q.x0, q.base); x.fillText(l, q.of[l], 0); x.setTransform(1, 0, 0, 1, 0, 0); });
const janela = (X, wt, ht, es, xM) => [(X - wt / 2 - (xM - W * es / 2)) / (W * es), (-ht / 2 + H * es / 2) / (H * es), wt / (W * es), ht / (H * es)];
function etiquetaGif(x, y, s, op) {
  quad(null, { x, y, w: 84 * s, h: 42 * s, rad: 9 * s, cor: [1, 1, 1], op });
  quad(txt('GIF', { fonte: 'Inter Tight', peso: 800, tam: 26, trk: .02, pad: .4, cor: '#0B2FA8' }), { x, y, s, op });
}
const MG = 20, GAP = 16, CW = (W - 2 * MG - 3 * GAP) / 4, CH = (H - 2 * MG - 2 * GAP) / 3;
const cel = (c, l, nc = 1, nl = 1) => { const w = nc * CW + (nc - 1) * GAP, h = nl * CH + (nl - 1) * GAP; return { x: -W / 2 + MG + c * (CW + GAP) + w / 2, y: -H / 2 + MG + l * (CH + GAP) + h / 2, w, h }; };
const PAREDE_G = [['h-lata', 2, 0], ['h-barista', 0, 2], ['g-letras', 3, 0], ['g-expresso', 1, 2], ['g-disco', 3, 1], ['h-sacola', 2, 2], ['h-fachada', 2, 1], ['g-pilha', 3, 2]];
function ladrilho(nome, c, l, ini, f, dx, t) {
  const q = cel(c, l), w = q.w * f, h = q.h * f, x = q.x + dx, y = q.y, im = gq(nome, t, ini);
  if (nome === 'g-letras' || nome === 'g-disco') quad(null, { x, y, w, h, rad: 18, cor: [1, 1, 1] });
  if (nome === 'g-letras') quad(im, { x, y, w: w * .9, h: w * .9 * im.h / im.w });
  else if (nome === 'g-disco') quad(im, { x, y, w: h * .94, h: h * .94 });
  else { const cr = im.w / im.h, tc = q.w / q.h, c0 = cr > tc ? [(1 - tc / cr) / 2, 0] : [0, (1 - cr / tc) / 2], c1 = [1 - c0[0], 1 - c0[1]]; quad(im, { x, y, w, h, c0, c1, rad: 18 }); }
  etiquetaGif(x - w / 2 + 52 * f, y + h / 2 - 34 * f, .76 * f, clamp(f));
}
function s_gif(t) {
  preto(COB);
  const tG = letra('G'), tI = letra('I'), tF = letra('F'), z = t < Z0 ? 0 : E.inX(prog(t, Z0, Z1)), p2 = E.ioC(prog(t, Z0, Z1));
  if (t < Z1 + .01) {
    const pulso = HIT.reduce((v, h) => v + (t >= h ? .055 * Math.exp(-(t - h) * 16) : 0), 0);
    const es = (1 + pulso) * lerp(1, 34, z), xM = lerp(GL.i * (1 - es), -GL.i * es, p2), lado = 1 - prog(t, Z0, Z0 + .16);
    if (t >= HIT[0] && lado > 0) { const X = GL.g - 60; quad(gq('g-expresso', t), { x: X, w: 1020, h: 1020, mask: tG, maskR: janela(X, 1020, 1020, es, xM), op: lado }); }
    if (t >= HIT[2] && lado > 0) { const X = GL.f; quad(gq('h-graos', t), { x: X, w: 1120, h: 840, mask: tF, maskR: janela(X, 1120, 840, es, xM), op: lado }); }
    if (t >= HIT[1]) { const X = lerp(GL.i + 16, 0, p2), wT = lerp(1000, 1240, p2), hT = wT * .75; quad(gq('h-acorda', t), { x: X, w: wT, h: hT, rad: 26, mask: tI, maskR: janela(X, wT, hT, es, xM) }); }
    frase(['Também', 'faz'], { ...INK, tam: 66, peso: 650 }, { y: -404, x: -560, sai: Z0 - .02 }, t, 29.72, .08);
    return;
  }
  const b1 = E.ioX(prog(t, BENTO, BENTO + .26)), fora = E.inC(prog(t, FORA, FIM_GIF)), dx = -fora * 2400;
  const alvo = cel(0, 0, 2, 2), hit = t >= 31.6 ? .05 * Math.exp(-(t - 31.6) * 7) : 0, wB = lerp(1240, alvo.w, b1) * (1 + hit), hB = lerp(930, alvo.h, b1) * (1 + hit), xB = lerp(0, alvo.x, b1) + dx, yB = lerp(0, alvo.y, b1);
  quad(gq('h-acorda', t), { x: xB, y: yB, w: wB, h: hB, rad: 26 });
  etiquetaGif(xB - wB / 2 + 70, yB + hB / 2 - 44, lerp(1.25, 1, b1), 1);
  PAREDE_G.forEach(([n, c, l], i) => { const t0 = PAREDE + i * SEMI, f = Math.max(0, mola(t - t0, 3.6, .5)); if (f > 0) ladrilho(n, c, l, t0, f, dx, t); });
}
// ---------------- da frase à marca
function s_arvore(t) {
  bg({ bri: .92 }); const u = t - 31.78;
  const passou = E.ioX(prog(u, 1.28, 1.72));
  camera({ y: lerp(0, -30, passou) });
  const yC = lerp(lerp(620, 96, E.outX(prog(u, .18, .62))), -330, passou), wC = lerp(900, 330, passou), hC = wC * GEOM.ch / GEOM.cw * .86;
  frase(['Do', 'nome'], { ...INK, tam: 78, peso: 650 }, { y: -70, sai: 33.0 }, t, 31.86, .16);
  quad(IMG.digitado, { y: yC, w: wC, h: hC, c0: [.09, .10], c1: [.62, .46], rad: 12, bordW: 1.4, bord: [.6, .78, 1, .55], blur: 0 });
    if (passou > 0) {
    const dest = [[-410, 'balcao', 1.0, .37], [0, 'anuncio', 1.06], [410, 'cartaz', 1.0, .1]];
    dest.forEach(([x, n, s, ox], i) => {
      const a = E.outX(prog(u, 1.42 + i * .08, 1.86 + i * .08)), p = IMG[n], wP = 360 * s, hP = 450 * s;
      const cr = p.w / p.h, tc = wP / hP, fx = tc / cr, xi = ox ?? (1 - fx) / 2; const c0 = cr > tc ? [xi, 0] : [0, 0], c1 = cr > tc ? [xi + fx, 1] : [1, cr / tc];
      const lin = prog(u, 1.3, 1.6);
      if (lin > 0) { quad(null, { y: -256, w: 2, h: 92 * lin, cor: [.6, .78, 1], op: .55 }); const ym = -210; quad(null, { x: x / 2 * lin, y: ym, w: Math.abs(x) * lin + 2, h: 2, cor: [.6, .78, 1], op: .55 }); quad(null, { x: x * lin, y: ym + 26, w: 2, h: 52 * lin, cor: [.6, .78, 1], op: .55 }); }
      vidro(p, { x, y: lerp(320, 66, a), z: i === 1 ? 40 : 0, ry: -x / 2600, w: wP, h: hP, c0, c1, op: clamp(a * 2) });
    });
    frase(['a', 'uma', 'marca', 'inteira.'], { ...INK, tam: 74, peso: 650 }, { y: 412, azul: [2, 3], sai: 34.55 }, t, 33.22, .1);
  }
}
// ---------------- vazio de grave
function s_minutos(t) {
  bg({ bri: .95 }); const u = t - 34.69;
  const st = { ...INK, tam: 96, peso: 650 }, a = txt('12 peças,', st), c = txt('uma só marca.', st), sp = txt(' ', st).adv, tot = a.adv + sp + c.adv;
  const x0 = -tot / 2, xA = x0 + a.adv / 2, xC = x0 + a.adv + sp + c.adv / 2;
  const letras = clamp(prog(t, 34.72, 35.14)), dY = lerp(120, 0, E.outX(prog(t, 34.69, 35.0)));
  const n = Math.ceil(letras * 8), m = a.lw, frac = n / 8, marg = (m - a.adv) / 2 / m;
  quad(a, { x: xA, y: dY, rev: [0, marg + frac * (1 - 2 * marg), .004], blur: (1 - prog(u, 0, .16)) * 7 });
  const ini = .48, rAnel = kf(u, [[ini, 18], [ini + .4, 620, 'outC'], [1.36, 980, 'lin']]), am = kf(u, [[ini - .02, 0], [ini + .04, 1.2], [.98, .5], [1.36, 0]]);
  if (u > ini) anel({ cx: lerp(xC + c.adv * .46, 0, E.outC(prog(u, ini, ini + .34))), cy: lerp(36, 0, E.outC(prog(u, ini, ini + .34))), r: rAnel, w: kf(u, [[ini, 14], [ini + .4, 58], [1.3, 110]]), amt: am * .86, cell: 12 });
  if (u > ini + .02) { const e = E.outC(prog(u, ini + .02, ini + .26)), o = { x: xC, y: dY, op: e, blur: (1 - e) * 14, cor: AZ }; brilho(c, { ...o, blur: 0 }, { blur: 26, cor: AZG, amt: e * .55 }); quad(c, o); }
}
// ---------------- mural
const MURAL = ['anuncio', 'barista', 'cartaz', 'lata', 'sacola', 'outdoor', 'cardapio', 'balcao', 'familia', 'copo', 'xicara', 'cartao'];
const RECORTE = { outdoor: [.3, .02, .78, .98], cartaz: [.14, 0, .72, 1], balcao: [.36, 0, .94, 1], cartao: [.03, 0, .72, 1], barista: [.04, 0, .62, 1], familia: [.42, .06, 1, 1] };
function s_mural(t) {
  bg({ bri: .55, half: .7 });
  const u = t - 36.05, R = 2650, passos = [[0, 0], [1.02, 0], [1.36, .5], [2.04, .54], [2.38, 1.06], [3.06, 1.1], [3.4, 1.62], [4.09, 1.68]];
  const ang = kf(u, passos.map(([a, v], i) => [a, v, i % 2 ? 'ioX' : 'lin']));
  const zc = kf(u, [[0, 700], [.5, 80, 'outX'], [3.4, 160, 'lin'], [4.09, -400, 'inC']]);
  camera({ rz: kf(u, [[0, .05], [.7, 0, 'outC']]), z: zc, rx: Math.sin(t * .7) * .02 });
  const eye = CAMD;
  for (let c = -3; c < 18; c++) for (let l = -1; l <= 1; l++) {
    const idx = ((c * 5 + l + 48) % MURAL.length + MURAL.length) % MURAL.length, im = IMG[MURAL[idx]];
    const a = c * .202 + (l * .03) - ang, wC = 460, hC = 570, y = l * 610 + (c % 2 ? 90 : -40);
    const rg = RECORTE[MURAL[idx]] ?? [0, 0, 1, 1], rw = rg[2] - rg[0], rh = rg[3] - rg[1], cr = (im.w * rw) / (im.h * rh), tc = wC / hC;
    const mx = cr > tc ? rw * (1 - tc / cr) / 2 : 0, my = cr > tc ? 0 : rh * (1 - cr / tc) / 2, c0 = [rg[0] + mx, rg[1] + my], c1 = [rg[2] - mx, rg[3] - my];
    const x = R * Math.sin(a), z = eye - R * Math.cos(a); if (Math.abs(a) > 1.05) continue;
    quad(im, { x, y, z, ry: -a, w: wC, h: hC, c0, c1, rad: 8, sat: .95, op: 1 });
  }
}
// ---------------- final
function s_fim(t) {
  bg({ bri: kf(t, [[40.14, 1.05], [43.2, .72]]), half: .9 }); const u = t - 40.14;
  const sC = kf(u, [[0, 2.5], [.26, 1, 'outX'], [3.4, .95, 'lin']]);
  camera({});
  titulo(t, { y: 8, s: sC, cor: [1, 1, 1], cor2: [.8, .85, .92], glow: kf(u, [[0, 1.8], [.3, .9], [1.2, .24]]), ca: kf(u, [[0, 6], [.26, 0]]) });
  lockup(t, { y: -160 * sC, s: .78 * sC, op: kf(u, [[.14, 0], [.3, 1]]) });
  const e = E.outC(prog(u, .62, 1.1)), k = txt('disponível agora', { ...INK, tam: 46, peso: 600 });
  quad(k, { y: lerp(208, 168, e) * sC, op: e, blur: (1 - e) * 12 });
}

export function desenha(t0) {
  if (t0 >= 29.69 && t0 < FIM_GIF) { s_gif(t0); return; }
  const t = t0 >= FIM_GIF ? t0 - D : t0;
  if (t < 2.3) s_abertura(t);
  else if (t < 3.72) s_nome(t);
  else if (t < CLICK + .34) { s_ui(t); if (t >= CLICK) { camera({}); s_pixels(t); } }
  else if (t < 10.53) { bg({ bri: .85 }); camera({}); s_pixels(t); }
  else if (t < 13.3) s_logo(t);
  else if (t < 18.78) s_fachada(t);
  else if (t < 21.51) s_trava(t);
  else if (t < 24.24) s_cardapio(t);
  else if (t < 26.96) s_outdoor(t);
  else if (t < 28.32) s_antesDepois(t);
  else if (t < 29.69) s_alterna(t);
  else if (t < 34.69) s_arvore(t);
  else if (t < 36.05) s_minutos(t);
  else if (t < 40.14) s_mural(t);
  else s_fim(t);
  if (t > 2.3 && t < 36.05 && !(t >= 13.3 && t < 26.96) && !(t >= 28.32 && t < 29.69)) { camera({}); marca(t); }
}
const CORTES = [18.78, 21.51, 24.24, 26.96, 29.69, 34.69];
export function postAt(t0) {
  const gif = t0 >= 29.69 && t0 < FIM_GIF, t = t0 >= FIM_GIF ? t0 - D : t0;
  const P = { bloom: .55, thr: .8, ca: 0, radial: 0, flash: 0, fade: 1, grain: .022, vig: .34 };
  if (gif) { P.bloom = .05; P.thr = .97; P.vig = .14; P.grain = .014; P.radial = kf(t0, [[29.69, .24], [29.84, 0]]) + kf(t0, [[Z0, 0], [Z1 - .06, .4, 'inC'], [Z1 + .12, 0]]) + kf(t0, [[FORA, 0], [FIM_GIF, .34, 'inC']]); P.flash = (t0 >= 31.6 ? kf(t0, [[31.6, .08], [31.72, 0]]) : 0); return P; }
  const fim = r => { for (const c of CORTES) { const d = Math.abs(t - c); if (d < .13) { const k = 1 - d / .13; r.radial += .26 * k * k; r.ca += .012 * k * k; } } return r; };
  if (t < 2.3) { P.radial = kf(t, [[2.08, 0], [2.3, .34, 'inC']]); P.ca = kf(t, [[2.08, 0], [2.3, .022, 'inC']]); P.flash = t >= .6 ? kf(t, [[.6, .07], [.68, 0]]) : 0; P.bloom = .34; P.thr = .88; }
  else if (t < 3.72) { const u = t - 2.3; P.radial = kf(u, [[0, .62], [.24, 0, 'outC']]); P.ca = kf(u, [[0, .03], [.3, 0, 'outC']]); P.bloom = .42; P.thr = .8; }
  else if (t < 10.53) {
    P.radial = kf(t, [[7.74, 0], [7.9, .2], [8.12, 0]]) + kf(t, [[CLICK, .28], [CLICK + .26, 0]]) * (t >= CLICK ? 1 : 0); P.ca = kf(t, [[CLICK, .012], [CLICK + .3, 0]]) * (t >= CLICK ? 1 : 0);
    P.bloom = t >= CLICK ? .7 : .12; P.thr = t >= CLICK ? .78 : .98; P.flash = t >= CLICK ? kf(t, [[CLICK, .12], [CLICK + .1, 0]]) : 0;
  }
  else if (t < 13.3) { P.bloom = .16; P.thr = .9; P.flash = kf(t, [[10.53, .16], [10.72, 0]]); P.radial = kf(t, [[12.75, 0], [13.25, .3, 'inC']]); }
  else if (t < 24.24) { P.bloom = .04; P.thr = .96; P.vig = .1; P.grain = .016; if (t < 13.5) P.radial = kf(t, [[13.3, .3], [13.5, 0]]); }
  else if (t < 26.96) { P.bloom = .05; P.thr = .96; P.vig = .12; }
  else if (t < 29.69) { P.bloom = .2; P.thr = .9; }
  else if (t < 34.69) { P.bloom = .2; P.thr = .9; }
  else if (t < 36.05) { P.bloom = .85; P.thr = .72; }
  else if (t < 40.14) { const u = t - 36.05; P.bloom = .22; P.thr = .9; P.radial = kf(u, [[1.02, 0], [1.2, .1], [1.36, 0]]) + kf(u, [[2.04, 0], [2.22, .1], [2.38, 0]]) + kf(u, [[3.06, 0], [3.24, .1], [3.4, 0]]) + kf(u, [[3.7, 0], [4.09, .32, 'inC']]); P.flash = kf(u, [[3.86, 0], [4.09, .9, 'inC']]); }
  else { const u = t - 40.14; P.flash = kf(u, [[0, 1.], [.24, 0, 'outC']]); P.bloom = kf(u, [[0, 1.2], [.5, .5], [1.6, .2]]); P.thr = .7; P.fade = kf(u, [[2.45, 1], [3.46, 0, 'inC']]); }
  return fim(P);
}
const envia = n => fetch('/x?n=' + n, { method: 'POST', body: pixels() });
const prepara = t => { const pd = []; for (const [n, a, b2] of JANELAS_CLIPE) if (t >= a - .04 && t < b2 + .04) { const f = clipeInfo(n).fps, i = Math.floor((t - a) * f); pd.push([n, i - 1], [n, i], [n, i + 1]); } return preparaClipes(pd); };
window.still = async (t, S) => { await prepara(t); renderiza(t, desenha, postAt, S); await envia(String(Math.round(t * 100)).padStart(5, '0')); };
const RAPIDO = [[2.1, 2.5], [7.7, 8.2], [13.3, 14.2], [15.5, 16.15], [24.5, 25.7], [30.7, 31.2], [32, 32.3], [34.3, 34.55], ...[[36, 36.4], [37, 37.5], [38, 38.5], [39, 39.5], [39.7, 40.2]].map(q => q.map(v => v + D))];
window.frame = async (i, S) => { const t = i / FPS; await prepara(t); renderiza(t, desenha, postAt, RAPIDO.some(([a, c]) => t >= a && t < c) ? S * 3 : S); await envia(String(i).padStart(5, '0')); };
window.NFRAMES = Math.round(DUR * FPS);
carregar().then(() => { window.GPU = GPU; window.READY = true; }).catch(e => { console.log('ERRO boot', e.message, e.stack); window.FAIL = e.message || String(e); });
