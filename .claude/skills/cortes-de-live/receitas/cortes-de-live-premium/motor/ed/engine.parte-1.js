// Motor V2 — look de motion graphics (ref. "He never raised his voice" e theeditroom)
// mundos claro/preto/navy, câmera com whip e motion blur real (subquadros), lockup tipográfico encaixado.
const W = 1080, H = 1920, FPS = 30;
const COL = { navy: '#091D45', ink: '#0B1631', deep: '#040C22', blue: '#289FE7', ice: '#95CFF3', white: '#FFFFFF', slate: '#4A5672', mist: '#9AA6BD' };
const SAFE = { top: 250, bot: 1500, l: 70, r: 1025, rLow: 887, split: 1110 };
const cv = document.getElementById('c'), X = cv.getContext('2d');
const acc = document.createElement('canvas'); acc.width = W; acc.height = H; const A = acc.getContext('2d');
const tmp = document.createElement('canvas'); tmp.width = W; tmp.height = H; const T = tmp.getContext('2d');
const lay = document.createElement('canvas'); lay.width = W; lay.height = H; const LY = lay.getContext('2d');
const S = window.SPEC;

const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const eo = t => 1 - Math.pow(1 - cl(t), 3);
const eo5 = t => 1 - Math.pow(1 - cl(t), 5);
const ei = t => Math.pow(cl(t), 3);
const eio = t => { t = cl(t); return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
const expoO = t => { t = cl(t); return t === 1 ? 1 : 1 - Math.pow(2, -10 * t); };
const expoI = t => { t = cl(t); return t === 0 ? 0 : Math.pow(2, 10 * t - 10); };
const expoIO = t => { t = cl(t); return t === 0 ? 0 : t === 1 ? 1 : t < .5 ? Math.pow(2, 20 * t - 10) / 2 : (2 - Math.pow(2, -20 * t + 10)) / 2; };
const back = (t, s = 1.7) => { t = cl(t); const c3 = s + 1; return 1 + c3 * Math.pow(t - 1, 3) + s * Math.pow(t - 1, 2); };
const spring = (t, k = 7, w = 11) => t <= 0 ? 0 : 1 - Math.exp(-k * t) * Math.cos(w * t);
const win = (t, a, b) => t >= a && t < b;
function rr(c, x, y, w, h, r) { r = Math.min(r, w / 2, h / 2); c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
function hex2rgb(h) { const n = parseInt(h.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; }
function mix(a, b, t) { const A1 = hex2rgb(a), B1 = hex2rgb(b); return `rgb(${A1.map((v, i) => Math.round(lerp(v, B1[i], cl(t)))).join(',')})`; }
function fmt(n) { return Math.round(n).toLocaleString('en-US'); }
function hash(n) { const x = Math.sin(n * 127.1) * 43758.5453; return x - Math.floor(x); }

// ---------- recursos ----------
const IMG = {};
function imgLoad(src) { return new Promise((ok, err) => { const im = new Image(); im.onload = () => im.decode().then(() => ok(im), () => ok(im)); im.onerror = () => err(new Error('img ' + src)); im.src = src; }); }
const fc = {};
function frame(dir, i, n) { i = Math.max(1, Math.min(n, i)); const key = dir + i; if (!fc[key]) { fc[key] = imgLoad(`${dir}/${String(i).padStart(5, '0')}.jpg`); const ks = Object.keys(fc); if (ks.length > 24) delete fc[ks[0]]; } return fc[key]; }
let DOTS, DOTS_N, VIG_D, GRAIN = [];
function prebake() {
  const mk = f => { const c = document.createElement('canvas'); c.width = W; c.height = H; f(c.getContext('2d')); return c; };
  DOTS = mk(c => { c.fillStyle = '#FFFFFF'; for (let y = 9; y < H; y += 18) for (let x = 9; x < W; x += 18) { c.beginPath(); c.arc(x, y, 1.4, 0, 7); c.fill(); } });
  DOTS_N = mk(c => { c.fillStyle = COL.navy; for (let y = 9; y < H; y += 18) for (let x = 9; x < W; x += 18) { c.beginPath(); c.arc(x, y, 1.4, 0, 7); c.fill(); } });
  VIG_D = mk(c => { const g = c.createRadialGradient(540, 900, 450, 540, 960, 1250); g.addColorStop(0, 'rgba(2,6,18,0)'); g.addColorStop(1, 'rgba(2,6,18,.6)'); c.fillStyle = g; c.fillRect(0, 0, W, H); });
  for (let k = 0; k < 4; k++) GRAIN.push(mk(c => { const d = c.createImageData(W, H); for (let i = 0; i < d.data.length; i += 4) { const v = Math.random() * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } c.putImageData(d, 0, 0); }));
}

// ---------- tema / batida ----------
function beatIdx(t) { const b = S.beats; let i = 0; while (i < b.length && b[i] <= t) i++; return i - 1; }
function themeAt(t) {
  for (const s of S.scenes) if (s.type === 'flip' && win(t, s.t0, s.t1)) { const k = beatIdx(t) - beatIdx(s.t0); return (k % 2 === 0) ? (s.a || 'light') : (s.b || 'black'); }
  let th = 'navy'; for (const [tt, v] of S.bg) if (tt <= t) th = v; return th;
}
const isLight = th => th === 'light';

// ---------- câmera (whips com motion blur real) ----------
function camAt(t) {
  let dx = 0, dy = 0, s = 1, rot = 0;
  for (const w of (S.whips || [])) {
    const T0 = w.t, D = w.d ?? 760, dir = w.dir || 'up', din = w.din ?? .14, dout = w.dout ?? .4;
    let k = 0;
    if (t >= T0 - din && t < T0) k = -expoI((t - (T0 - din)) / din);
    else if (t >= T0 && t < T0 + dout) k = 1 - expoO((t - T0) / dout);
    if (k) { const v = k * D; if (dir === 'up') dy -= v; else if (dir === 'down') dy += v; else if (dir === 'left') dx -= v; else dx += v; s *= 1 + Math.abs(k) * (w.zoom ?? .1); rot += k * (w.rot ?? 0); }
  }
  for (const z of (S.camzoom || [])) { if (t >= z.t0 && t <= z.t1) { const e = eio((t - z.t0) / (z.t1 - z.t0)); s *= lerp(z.from ?? 1, z.to, e); } }
  return { dx, dy, s, rot };
}

// ---------- fundo ----------
function drawBG(c, th, t) {
  if (th === 'light') {
    const g = c.createLinearGradient(0, 0, W, H); g.addColorStop(0, '#F7F8FB'); g.addColorStop(1, '#E2E7EF'); c.fillStyle = g; c.fillRect(-1600, -1600, W + 3200, H + 3200);
    if (IMG.gobo) { c.save(); c.globalCompositeOperation = 'multiply'; c.globalAlpha = .7; const ox = Math.sin(t * .25) * 18, oy = Math.cos(t * .2) * 12; c.drawImage(IMG.gobo, -60 + ox, -80 + oy, W + 120, H + 160); c.restore(); }
    c.save(); c.globalAlpha = .05; c.drawImage(DOTS_N, 0, 0); c.restore();
  } else if (th === 'black') {
    const g = c.createRadialGradient(540, 820, 40, 540, 900, 1250); g.addColorStop(0, '#111A2C'); g.addColorStop(.5, '#070B14'); g.addColorStop(1, '#010204'); c.fillStyle = g; c.fillRect(-1600, -1600, W + 3200, H + 3200);
    const g2 = c.createRadialGradient(540, 1500, 10, 540, 1500, 700); g2.addColorStop(0, 'rgba(40,159,231,.16)'); g2.addColorStop(1, 'rgba(40,159,231,0)'); c.fillStyle = g2; c.fillRect(0, 0, W, H);
  } else {
    const g = c.createRadialGradient(540, 760, 60, 540, 900, 1350); g.addColorStop(0, '#163E86'); g.addColorStop(.42, '#0A1F4C'); g.addColorStop(1, '#030A1D'); c.fillStyle = g; c.fillRect(-1600, -1600, W + 3200, H + 3200);
    c.save(); c.globalAlpha = .07; c.drawImage(DOTS, 0, 0); c.restore();
  }
}

// ---------- vídeo ----------
const MODES = {
  full: { x: 0, y: 0, w: W, h: H, r: 0, a: 1 },
  card: { x: 170, y: 250, w: 740, h: 925, r: 46, a: 1 },
  mini: { x: 300, y: 270, w: 480, h: 600, r: 40, a: 1 },
  circle: { x: 310, y: 330, w: 460, h: 460, r: 230, a: 1 },
};
function modeRect(k) { if (k.mode === 'hide') return { ...(MODES[k.from || 'card']), a: 0, s: .9 }; const m = { ...(MODES[k.mode] || MODES.card) }; if (k.rect) Object.assign(m, k.rect); return m; }
function videoState(t) {
  const K = S.video; let i = 0; while (i + 1 < K.length && K[i + 1].t <= t) i++;
  const k = K[i], cur = modeRect(k), tr = k.tr ?? .5;
  if (i > 0 && t < k.t + tr && tr > 0) {
    const prev = modeRect(K[i - 1]); const e = expoIO((t - k.t) / tr); const o = {};
    for (const p of ['x', 'y', 'w', 'h', 'r', 'a']) o[p] = lerp(prev[p] ?? 1, cur[p] ?? 1, e);
    o.s = lerp(prev.s ?? 1, cur.s ?? 1, e); o.e = e; return { ...o, k, mode: k.mode, prevMode: K[i - 1].mode, tin: t - k.t };
  }
  return { ...cur, s: cur.s ?? 1, e: 1, k, mode: k.mode, prevMode: i > 0 ? K[i - 1].mode : null, tin: t - k.t };
}
function panAt(t) { const P = S.pans || []; let o = .5, prev = .5, t0 = -9; for (const [tp, v] of P) if (tp <= t) { prev = o; o = v; t0 = tp; } const e = eio((t - t0) / 1.1); return lerp(prev, o, e) + Math.sin(t * .35) * .012; }
function zoomAt(t) { let z = 1, tz0 = 0; for (const [tz, v] of (S.zooms || [])) if (tz <= t) { z = v; tz0 = tz; } return { z, since: t - tz0 }; }
async function drawVideo(c, t, fi, th) {
  const v = videoState(t); if (v.a <= .002) return v;
  const wideness = (v.w * v.h) / (W * H);
  const useFull = v.mode === 'full' && wideness > .97;
  const img = useFull ? await frame(S.framesP, fi, S.nframes) : await frame(S.framesW, fi, S.nframes);
  c.save(); c.globalAlpha = v.a;
  const cx = v.x + v.w / 2, cy = v.y + v.h / 2; c.translate(cx, cy); c.scale(v.s, v.s); c.translate(-cx, -cy);
  if (v.r > 1) { // sombra física
    c.save(); c.shadowColor = isLight(th) ? 'rgba(18,32,64,.28)' : 'rgba(0,0,0,.65)'; c.shadowBlur = 110; c.shadowOffsetY = 50; rr(c, v.x, v.y, v.w, v.h, v.r); c.fillStyle = '#0A1430'; c.fill(); c.restore();
    if (isLight(th)) { c.save(); c.shadowColor = 'rgba(18,32,64,.25)'; c.shadowBlur = 18; c.shadowOffsetY = 8; rr(c, v.x, v.y, v.w, v.h, v.r); c.fill(); c.restore(); }
  }
  rr(c, v.x, v.y, v.w, v.h, v.r); c.clip();
  let z = 1, blur = 0;
  if (v.mode === 'full') { const zz = zoomAt(t); z = zz.z * (1 + .03 * cl(v.tin / 9)); const pe = eo5(zz.since / .2); if (zz.since < .2 && zz.since >= 0 && t > .1) z *= lerp(1.05, 1, pe); }
  if (v.k.defocus) { const e = eio(v.tin / .55); blur = Math.max(blur, e * 16); z *= 1 + .05 * cl(v.tin / 1.6); }
  if (v.mode === 'full' && v.prevMode && v.prevMode !== 'full' && v.tin < .3) { const e = eo5(v.tin / .3); z *= lerp(1.12, 1, e); blur = (1 - e) * 10; }
  const iw = img.width, ih = img.height, a = v.w / v.h;
  let sw, sh; if (a > iw / ih) { sw = iw / z; sh = sw / a; } else { sh = ih / z; sw = sh * a; }
  let sx = (iw - sw) / 2, sy;
  if (useFull) { const o = panAt(t); sx = cl(iw * .495 - o * sw, 0, iw - sw); sy = cl((ih - sh) / 2 - (z - 1) * 120, 0, ih - sh); }
  else sy = cl((ih - sh) * (v.mode === 'circle' ? .18 : .3), 0, ih - sh);
  c.filter = `contrast(1.06) saturate(0.88)${v.k.dim ? ` brightness(${1 - v.k.dim})` : ''}${blur > .4 ? ` blur(${blur.toFixed(1)}px)` : ''}`;
  c.drawImage(img, sx, sy, sw, sh, v.x, v.y, v.w, v.h); c.filter = 'none';
  c.globalCompositeOperation = 'soft-light'; c.fillStyle = 'rgba(40,159,231,.16)'; c.fillRect(v.x, v.y, v.w, v.h);
  if (useFull) { c.globalCompositeOperation = 'screen'; c.globalAlpha = v.a * .10; c.filter = 'blur(22px) brightness(1.25)'; c.drawImage(img, sx, sy, sw, sh, v.x, v.y, v.w, v.h); c.filter = 'none'; c.globalAlpha = v.a; }
  c.globalCompositeOperation = 'source-over';
  if (v.mode === 'full') {
    const g = c.createLinearGradient(0, 1000, 0, H); g.addColorStop(0, 'rgba(3,9,26,0)'); g.addColorStop(.42, 'rgba(3,9,26,.55)'); g.addColorStop(1, 'rgba(3,9,26,.86)'); c.fillStyle = g; c.fillRect(0, 1000, W, H - 1000);
    const g2 = c.createLinearGradient(0, 0, 0, 320); g2.addColorStop(0, 'rgba(3,9,26,.4)'); g2.addColorStop(1, 'rgba(3,9,26,0)'); c.fillStyle = g2; c.fillRect(0, 0, W, 320);
  }
  if (v.k.dimNavy) { c.fillStyle = `rgba(3,9,26,${v.k.dimNavy})`; c.fillRect(v.x, v.y, v.w, v.h); }
  // brilho de vidro na borda (só em fundo escuro)
  c.restore();
  if (v.r > 1 && !isLight(th)) { c.save(); c.globalAlpha = v.a * .8; c.translate(cx, cy); c.scale(v.s, v.s); c.translate(-cx, -cy); rr(c, v.x + 1, v.y + 1, v.w - 2, v.h - 2, v.r); const g = c.createLinearGradient(v.x, v.y, v.x, v.y + v.h); g.addColorStop(0, 'rgba(255,255,255,.35)'); g.addColorStop(.3, 'rgba(255,255,255,.04)'); g.addColorStop(1, 'rgba(149,207,243,.18)'); c.strokeStyle = g; c.lineWidth = 2; c.stroke(); c.restore(); }
  return v;
}

// ---------- tipografia: lockup encaixado ----------
// papéis: lead (serifa pequena) / key (grotesca 800 encaixada na largura) / acento (itálico azul) / tail (serifa pequena)
const KEYS = new Set(['k', 'K', 'b', 'B', 's', 'S']);
function fontFor(role, w, size) {
  if (role === 'lead' || role === 'tail') return { f: `500 ${size}px Sentient`, ls: -.012 * size };
  if (w.st === 's' || w.st === 'S') return { f: `italic 600 ${size}px Gambetta`, ls: -.02 * size };
  if (w.st === 'b' || w.st === 'B') return { f: `italic 800 ${size}px Inter`, ls: -.045 * size };
  return { f: `800 ${size}px Inter`, ls: -.05 * size };
}
function mw(c, txt, f) { c.font = f.f; c.letterSpacing = `${f.ls.toFixed(2)}px`; return c.measureText(txt).width; }
// lockup sequencial: cada trecho vira linha na ordem da fala; ligações curtas ficam inline com a palavra-chave
function isKeyW(w) { return KEYS.has(w.st); }
function itemFont(it) { return it.role === 'key' ? fontFor('key', it.w, it.size): (it.w.acc ? { f: `italic 500 ${it.size}px Sentient`, ls: -.01 * it.size }: fontFor('lead', it.w, it.size)); }
function gapBetween(a, b) { const s = Math.min(a.size, b.size); return (a.role === 'key' && b.role === 'key') ? a.size * .2 : s * .3; }
function layoutLockup(c, ph) {
  if (ph._L) return ph._L;
  const ws = ph.w, yc = ph.y ?? 1300;
  const maxW = ph.maxW || (yc > SAFE.split ? 780 : 900);
  const LS = ph.lead || 52;
  const runs = [];
  for (const w of ws) { const k = isKeyW(w); if (runs.length && runs[runs.length - 1].key === k) runs[runs.length - 1].ws.push(w); else runs.push({ key: k, ws: [w] }); }
  const short = r => r && !r.key && r.ws.length <= 2 && r.ws.reduce((a, w) => a + w.x.length, 0) <= 7;
  const keyRuns = runs.filter(r => r.key);
  const leadNat = Math.max(0, ...runs.filter(r => !r.key).map(r => r.ws.reduce((a, w) => a + mw(c, w.x, fontFor('lead', w, LS)), 0) + LS * .26 * (r.ws.length - 1)));
  const kmin = ph.kmin || 100, kmax = ph.kmax || (ws.some(w => /[KBS]/.test(w.st)) ? 250 : 190);
  let KS = kmax;
  for (const r of keyRuns) {
    const nat = s => r.ws.reduce((a, w) => a + mw(c, w.x, fontFor('key', w, s)), 0) + s * .2 * (r.ws.length - 1);
    const target = Math.min(maxW, Math.max(Math.min(leadNat, maxW), 460));
    KS = Math.min(KS, cl(160 * target / nat(160), kmin, kmax));
    if (nat(KS) > maxW) KS *= maxW / nat(KS);
  }
  const lines = []; let i = 0;
  const pushLead = r => {
    const items = r.ws.map(w => ({ w, role: 'lead', size: LS }));
    const tw = items.reduce((a, it) => a + mw(c, it.w.x, itemFont(it)), 0) + LS * .26 * (items.length - 1);
    if (tw <= maxW * .92) { lines.push({ items }); return; }
    let best = 1, bd = 1e9, acc2 = 0;
    for (let k = 1; k < items.length; k++) { acc2 += mw(c, items[k - 1].w.x, itemFont(items[k - 1])) + LS * .26; const d = Math.abs(acc2 - (tw - acc2)); if (d < bd) { bd = d; best = k; } }
    lines.push({ items: items.slice(0, best) }); lines.push({ items: items.slice(best) });
  };
  while (i < runs.length) {
    const r = runs[i];
    if (!r.key) {
      if (short(r) && runs[i + 1] && runs[i + 1].key) {
        const k = runs[i + 1]; const items = [...r.ws.map(w => ({ w, role: 'lead', size: LS })), ...k.ws.map(w => ({ w, role: 'key', size: KS }))];
        if (short(runs[i + 2])) { items.push(...runs[i + 2].ws.map(w => ({ w, role: 'lead', size: LS }))); i++; }
        lines.push({ items }); i += 2; continue;
      }
      pushLead(r); i++; continue;
    }
    const items = r.ws.map(w => ({ w, role: 'key', size: KS }));
    if (short(runs[i + 1])) { items.push(...runs[i + 1].ws.map(w => ({ w, role: 'lead', size: LS }))); i++; }
    lines.push({ items }); i++;
  }
  for (const L of lines) { L.hasKey = L.items.some(it => it.role === 'key'); L.size = L.hasKey ? KS : LS; L.asc = L.size * (L.hasKey ? .73 : .72); L.desc = L.size * (L.hasKey ? .04 : .12); }
  let tot = 0;
  lines.forEach((L, k) => { L.gapB = k ? (L.hasKey ? (lines[k - 1].hasKey ? KS * .02 : KS * .035) : (lines[k - 1].hasKey ? LS * .42 : LS * .14)) : 0; tot += L.asc + L.desc + L.gapB; });
  const xc = ph.x ?? ((yc > SAFE.split) ? (SAFE.l + SAFE.rLow) / 2 : (SAFE.l + SAFE.r) / 2);
  let y = yc - tot / 2;
  for (const L of lines) {
    y += L.gapB; L.base = y + L.asc;
    let lw = 0; L.items.forEach((it, k) => { it.f = itemFont(it); it.wd = mw(c, it.w.x, it.f); lw += it.wd + (k ? gapBetween(L.items[k - 1], it) : 0); });
    let x = ph.align === 'left' ? (ph.x ?? 96) : xc - lw / 2;
    L.items.forEach((it, k) => { if (k) x += gapBetween(L.items[k - 1], it); it.x0 = x; x += it.wd; });
    y += L.asc + L.desc;
  }
  ph._L = lines; return lines;
}

function txtCol(th, w, role) {
  const light = isLight(th);
  if (role === 'key') { if (w.st === 'b' || w.st === 'B') return COL.blue; if (w.st === 's' || w.st === 'S') return light ? COL.blue : COL.ice; return light ? COL.navy : '#FFFFFF'; }
  return light ? '#3B4763' : 'rgba(255,255,255,.92)';
}
function drawLockups(c, t, th) {
  for (const ph of S.phrases) {
    const t0 = ph.w[0].t - .06, end = ph.exitT + .2; if (t < t0 || t > end) continue;
    const L = layoutLockup(c, ph); const light = isLight(th);
    let ex = 0; if (t > ph.exitT) ex = eo((t - ph.exitT) / .18);
    for (const Ln of L) for (const it of Ln.items) {
      const w = it.w, role = it.role; const te = t - (w.t - .03); if (te < 0) continue;
      let col = txtCol(th, w, role); if (role !== 'key' && w.acc) col = light ? COL.blue : COL.ice;
      const grey = light ? '#B9C2D3' : '#5E6C8C';
      c.save(); c.font = it.f.f; c.letterSpacing = `${it.f.ls.toFixed(2)}px`;
      if (!light && ph.shadow !== false) { c.shadowColor = role === 'key' ? 'rgba(40,159,231,.28)' : 'rgba(2,8,26,.6)'; c.shadowBlur = role === 'key' ? 38 : 30; c.shadowOffsetY = role === 'key' ? 0 : 6; }
      const exDy = -ex * 34, exBlur = ex * 12, exA = 1 - ex;
      if (role === 'key') {
        const chars = [...w.x]; const per = Math.min(.035, .22 / chars.length);
        for (let i = 0; i < chars.length; i++) {
          const ch = chars[i]; const xx = it.x0 + (i ? c.measureText(chars.slice(0, i).join('')).width : 0); const tl = te - i * per; if (tl < 0) continue;
          const e = eo5(tl / .2), e2 = eo(tl / .32);
          const bl = (1 - e) * 14 + exBlur; c.filter = bl > .4 ? `blur(${bl.toFixed(1)}px)` : 'none';
          c.fillStyle = mix(grey, col.startsWith('#') ? col : '#FFFFFF', e2);
          const fl = 1 - .18 * Math.max(0, Math.sin(tl * 90)) * (1 - cl(tl / .25)); c.globalAlpha = e * exA * fl;
          c.save(); c.translate(xx, Ln.base + (1 - e) * it.size * .22 + exDy); const sc = lerp(1.06, 1, e); c.scale(sc, sc);
          const ca = 1.6 + (1 - e2) * 7;
          if (!light) { c.save(); c.globalCompositeOperation = 'lighter'; c.globalAlpha = e * exA * .22; c.fillStyle = '#FF3B5C'; c.fillText(ch, -ca, 0); c.fillStyle = '#2FD3FF'; c.fillText(ch, ca, 0); c.restore(); }
          else { c.save(); c.globalCompositeOperation = 'multiply'; c.globalAlpha = e * exA * .16; c.fillStyle = '#FF6A8A'; c.fillText(ch, -ca, 0); c.fillStyle = '#4FC9FF'; c.fillText(ch, ca, 0); c.restore(); }
          c.fillText(ch, 0, 0); c.restore();
        }
      } else {
        const e = eo5(te / .22), e2 = eo(te / .35);
        c.globalAlpha = e * exA * (light ? 1 : .96); const bl = (1 - e) * 10 + exBlur; c.filter = bl > .4 ? `blur(${bl.toFixed(1)}px)` : 'none';
        const base = w.acc ? col : (light ? '#3B4763' : '#F2F6FF');
        c.fillStyle = base.startsWith('#') ? mix(grey, base, e2) : base;
        c.fillText(w.x, it.x0 + (1 - e) * 16, Ln.base + exDy);
      }
      c.restore();
    }
  }
}

// ---------- materiais ----------
function softShadow(c, x, y, w, h, r, th, k = 1) { c.save(); c.shadowColor = isLight(th) ? `rgba(18,32,64,${.22 * k})` : `rgba(0,0,0,${.6 * k})`; c.shadowBlur = 90; c.shadowOffsetY = 40; rr(c, x, y, w, h, r); c.fillStyle = isLight(th) ? '#FFFFFF' : '#0A1430'; c.fill(); c.restore(); }
function panel(c, x, y, w, h, r, th, o = {}) { // painel físico: branco fosco no claro, vidro escuro no escuro
  softShadow(c, x, y, w, h, r, th, o.sh ?? 1);
  c.save(); rr(c, x, y, w, h, r); c.clip();
  if (isLight(th)) { const g = c.createLinearGradient(x, y, x, y + h); g.addColorStop(0, '#FFFFFF'); g.addColorStop(1, '#F1F4F9'); c.fillStyle = g; c.fillRect(x, y, w, h); }
  else { T.clearRect(0, 0, W, H); T.drawImage(c.canvas, 0, 0); c.filter = 'blur(28px) saturate(1.4)'; c.drawImage(tmp, x - 60, y - 60, w + 120, h + 120, x - 60, y - 60, w + 120, h + 120); c.filter = 'none'; const g = c.createLinearGradient(x, y, x + w * .5, y + h); g.addColorStop(0, 'rgba(255,255,255,.13)'); g.addColorStop(1, 'rgba(255,255,255,.03)'); c.fillStyle = g; c.fillRect(x, y, w, h); }
  if (o.fill) { c.fillStyle = o.fill; c.fillRect(x, y, w, h); }
  const hl = c.createLinearGradient(x, y, x, y + 60); hl.addColorStop(0, isLight(th) ? 'rgba(255,255,255,.9)' : 'rgba(255,255,255,.22)'); hl.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = hl; c.fillRect(x, y, w, 60);
  c.restore();
  if (!isLight(th)) { c.save(); rr(c, x + 1, y + 1, w - 2, h - 2, r); c.strokeStyle = 'rgba(255,255,255,.12)'; c.lineWidth = 2; c.stroke(); c.restore(); }
}
function txt(c, s, x, y, font, col, align = 'center', ls = 0, glow) { c.save(); c.font = font; c.letterSpacing = `${ls}px`; c.textAlign = align; c.fillStyle = col; if (glow) { c.shadowColor = glow; c.shadowBlur = 34; } c.fillText(s, x, y); c.restore(); }
function arcSwoosh(c, cx, cy, R, th, a = 1) { c.save(); c.globalAlpha = a; c.lineWidth = 120; c.lineCap = 'round'; const g = c.createLinearGradient(cx - R, 0, cx + R, 0); const col = isLight(th) ? '9,29,69' : '149,207,243'; g.addColorStop(0, `rgba(${col},0)`); g.addColorStop(.5, `rgba(${col},${isLight(th) ? .07 : .07})`); g.addColorStop(1, `rgba(${col},0)`); c.strokeStyle = g; c.beginPath(); c.arc(cx, cy + R * .9, R, Math.PI * 1.12, Math.PI * 1.88); c.stroke(); c.restore(); }
function crossSpark(c, x, y, r, a, th) { c.save(); c.globalAlpha = a; c.translate(x, y); c.strokeStyle = isLight(th) ? 'rgba(9,29,69,.55)' : 'rgba(234,246,255,.85)'; c.lineWidth = 2; c.beginPath(); c.moveTo(-r, 0); c.lineTo(r, 0); c.moveTo(0, -r); c.lineTo(0, r); c.stroke(); c.fillStyle = c.strokeStyle; c.beginPath(); c.arc(0, 0, 3, 0, 7); c.fill(); c.restore(); }

// ---------- cenas ----------
const SC = {};
function inout(s, t, din = .5, dout = .3) { const a = eo5((t - s.t0) / din), b = 1 - ei((t - (s.t1 - dout)) / dout); return { a, b, v: Math.min(a, b) }; }

SC.asset = (c, s, t, th) => {
  const im = IMG[s.img]; if (!im) return;
  const { a, b } = inout(s, t, s.din || .7, s.dout || .35);
  const size = s.size || 600, ar = im.height / im.width, w = size, h = size * ar;
  let x = s.x ?? 540, y = s.y ?? 760, sc = 1, rot = Math.sin((t - s.t0) * 1.1) * .03, blur = 0, al = 1;
  const fl = Math.sin((t - s.t0) * 1.7) * 9; y += fl;
  if (s.from === 'drop') { const e = spring((t - s.t0) / .95, 6.5, 10.5); y = lerp(-h * .8, y, e); rot += (1 - cl(e)) * .25; }
  else { sc = lerp(.55, 1, back(a, 1.25)); blur = (1 - a) * 26; al = cl(a * 1.4); y += (1 - a) * 120; }
  if (s.to) { const e = expoIO((t - s.to.t) / (s.to.d || .6)); x = lerp(x, s.to.x ?? x, e); y = lerp(y, s.to.y ?? y, e); sc *= lerp(1, s.to.s ?? 1, e); }
  if (b < 1) { const e = 1 - b; if (s.exit === 'up') y -= e * 1500; else if (s.exit === 'down') y += e * 1500; else { al *= b; sc *= lerp(1, 1.2, e); blur += e * 20; } }
  c.save();
  if (s.floor && !isLight(th)) { // spot + reflexo
    const g = c.createRadialGradient(x, y - h * .9, 20, x, y, h * 1.2); g.addColorStop(0, `rgba(149,207,243,${.22 * al})`); g.addColorStop(1, 'rgba(149,207,243,0)'); c.fillStyle = g; c.fillRect(0, 0, W, H);
  }
  if (isLight(th) && s.shadow !== false) { const sy = (s.floorY ?? (s.y ?? 760) + h * .5) ; const sw = w * .55 * (1 - Math.min(.4, Math.max(0, (sy - (y + h * .5)) / 900))); c.save(); c.globalAlpha = al * .5; const g = c.createRadialGradient(x, sy, 2, x, sy, sw); g.addColorStop(0, 'rgba(15,28,58,.45)'); g.addColorStop(1, 'rgba(15,28,58,0)'); c.fillStyle = g; c.scale(1, .22); c.beginPath(); c.arc(x, sy / .22, sw, 0, 7); c.fill(); c.restore(); }
  c.globalAlpha = al; c.translate(x, y); c.rotate(rot); c.scale(sc, sc); if (blur > .4) c.filter = `blur(${blur.toFixed(1)}px)`;
  if (s.card) { const pw = w * 1.0, ph = h * 1.0; panel(c, -pw / 2, -ph / 2, pw, ph, 40, th); c.save(); rr(c, -pw / 2, -ph / 2, pw, ph, 40); c.clip(); c.globalCompositeOperation = 'multiply'; c.drawImage(im, -w / 2, -h / 2, w, h); c.restore(); }
  else { if (s.multiply) c.globalCompositeOperation = 'multiply'; c.drawImage(im, -w / 2, -h / 2, w, h); }
  if (false) c.filter = 'none'; c.globalCompositeOperation = 'source-over';
  if (s.floor && !isLight(th)) { c.save(); T.clearRect(0, 0, W, H); T.save(); T.drawImage(im, 0, 0, w, h); T.globalCompositeOperation = 'destination-in'; const gm = T.createLinearGradient(0, h, 0, h * .45); gm.addColorStop(0, 'rgba(0,0,0,.35)'); gm.addColorStop(1, 'rgba(0,0,0,0)'); T.fillStyle = gm; T.fillRect(0, 0, w, h); T.restore(); c.translate(0, h - 8); c.scale(1, -1); c.drawImage(tmp, 0, 0, w, h, -w / 2, -h / 2, w, h); c.restore(); }
  if (s.sweep != null) { const p = (t - s.sweep) / .9; if (p > 0 && p < 1) { T.clearRect(0, 0, W, H); T.save(); T.drawImage(im, 0, 0, w, h); T.globalCompositeOperation = 'source-atop'; const sx = lerp(-w * .5, w * 1.3, p); const g = T.createLinearGradient(sx, 0, sx + w * .3, h * .6); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(.5, 'rgba(255,255,255,.5)'); g.addColorStop(1, 'rgba(255,255,255,0)'); T.fillStyle = g; T.fillRect(0, 0, w, h); T.restore(); c.globalCompositeOperation = 'lighter'; c.drawImage(tmp, 0, 0, w, h, -w / 2, -h / 2, w, h); c.globalCompositeOperation = 'source-over'; } }
  c.restore();
};

SC.label = (c, s, t, th) => { // rótulo pequeno (mono/serifa) que nasce com blur
  if (t < s.t0) return; const { b } = inout(s, t, .1, .25); const e = eo5((t - s.t0) / .3);
  c.save(); c.globalAlpha = e * b; if (e < 1) c.filter = `blur(${((1 - e) * 10).toFixed(1)}px)`;
  const col = s.col || (isLight(th) ? (s.strong ? COL.navy : '#5A6684') : (s.strong ? '#fff' : COL.ice));
  txt(c, s.text, s.x, s.y + (1 - e) * 18, s.font || '600 30px Inter', col, s.align || 'center', s.ls ?? 0);
  c.restore();
};

SC.odo = (c, s, t, th) => {
  const { v } = inout(s, t, .45, .25); if (v <= 0) return;
  const p = eio((t - (s.ta ?? s.t0)) / ((s.tb ?? s.t0 + 1.2) - (s.ta ?? s.t0)));
  const val = lerp(s.from || 0, s.to, p); const str = (s.prefix || '') + (s.fmt === 'raw' ? Math.round(val) : fmt(val)) + (s.suffix || '');
  const size = s.size || 190, x = s.x ?? 540, y = s.y ?? 700;
  c.save(); c.globalAlpha = v; c.translate(x, y + (1 - v) * 30);
  c.font = `800 ${size}px Inter`; c.letterSpacing = `${-.05 * size}px`; c.textAlign = 'center';
  if (!isLight(th)) { c.shadowColor = 'rgba(40,159,231,.5)'; c.shadowBlur = 40; }
  const m = c.measureText(str).width; const g = c.createLinearGradient(-m / 2, -size, m / 2, 0);
  if (isLight(th)) { g.addColorStop(0, COL.navy); g.addColorStop(1, '#1A4FA3'); } else { g.addColorStop(0, '#FFFFFF'); g.addColorStop(1, COL.ice); }
  c.fillStyle = s.col || g; c.fillText(str, 0, size * .36);
  if (s.label) { c.shadowBlur = 0; txt(c, s.label, 0, -size *.5, '500 40px Sentient', isLight(th) ? '#5A6684': COL.ice); }
  c.restore();
};

SC.tiles = (c, s, t, th) => { // painéis físicos com número grande
  const { b } = inout(s, t, .3, .3);
  s.items.forEach((it, i) => {
    if (t < it.t) return; const e = back((t - it.t) / .55, 1.3); const a = cl((t - it.t) / .18) * b;
    const w = it.w ?? 400, h = it.h ?? 300, x = it.x, y = it.y + (1 - cl(e)) * 110;
    c.save(); c.globalAlpha = a; c.translate(x + w / 2, y + h / 2); const sc = lerp(.86, 1, cl(e)); c.scale(sc, sc); c.rotate((1 - cl(e)) * (i % 2 ? .06 : -.06));
    panel(c, -w / 2, -h / 2, w, h, 36, th);
    txt(c, it.text, 0, 30, `800 ${it.size || 110}px Inter`, isLight(th) ? COL.navy : '#fff', 'center', -(it.size || 110) * .05);
    if (it.sub) txt(c, it.sub, 0, h / 2 - 44, '500 34px Sentient', isLight(th) ? '#6A7693': COL.ice);
    if (it.top) txt(c, it.top, 0, -h / 2 + 62, '700 24px Inter', COL.blue, 'center', 4);
    c.restore();
  });
};

SC.chart = (c, s, t, th) => {
  const { v } = inout(s, t, .5, .35); if (v <= 0) return; const light = isLight(th);
  const [bx, by, bw, bh] = s.box; const [x0, x1] = s.xr, [y0, y1] = s.yr;
  const P = ([dx, dy]) => [bx + (dx - x0) / (x1 - x0) * bw, by + bh - (dy - y0) / (y1 - y0) * bh];
  c.save(); c.globalAlpha = v;
  if (s.zoom) { const e = expoIO((t - s.zoom.t) / (s.zoom.d || .9)); const [px, py] = P(s.zoom.at); const sc = lerp(1, s.zoom.s, e); c.translate(lerp(0, 540 - px, e * .85), lerp(0, (s.zoom.y ?? 700) - py, e * .85)); c.translate(px, py); c.scale(sc, sc); c.translate(-px, -py); }
  const gridC = light ? 'rgba(9,29,69,.08)' : 'rgba(149,207,243,.1)', labC = light ? '#7A86A2' : 'rgba(149,207,243,.7)';
  c.lineWidth = 2; for (const [yv, lab] of (s.ylabels || [])) { const [, yy] = P([x0, yv]); c.strokeStyle = gridC; c.beginPath(); c.moveTo(bx, yy); c.lineTo(bx + bw, yy); c.stroke(); txt(c, lab, bx - 18, yy + 10, '600 28px Inter', labC, 'right'); }
  for (const [xv, lab] of (s.xlabels || [])) { const [xx] = P([xv, y0]); txt(c, lab, xx, by + bh + 52, '600 28px Inter', labC); }
  const pr = eio((t - s.draw[0]) / (s.draw[1] - s.draw[0])); const pts = s.pts.map(P); const n = pts.length - 1, upto = pr * n;
  const vis = [pts[0]]; let head = pts[0];
  for (let i = 1; i <= n; i++) { if (i <= upto) { vis.push(pts[i]); head = pts[i]; } else { const f = upto - (i - 1); if (f > 0) { head = [lerp(pts[i - 1][0], pts[i][0], f), lerp(pts[i - 1][1], pts[i][1], f)]; vis.push(head); } break; } }
  const path = new Path2D(); path.moveTo(...vis[0]); for (let i = 1; i < vis.length; i++) { const p0 = vis[i - 1], p1 = vis[i]; const mx = (p0[0] + p1[0]) / 2; if (s.smooth === false) path.lineTo(...p1); else path.bezierCurveTo(mx, p0[1], mx, p1[1], p1[0], p1[1]); }
  if (pr > 0) { const ar = new Path2D(path); ar.lineTo(head[0], by + bh); ar.lineTo(pts[0][0], by + bh); ar.closePath(); const g = c.createLinearGradient(0, by, 0, by + bh); g.addColorStop(0, light ? 'rgba(40,159,231,.22)' : 'rgba(40,159,231,.32)'); g.addColorStop(1, 'rgba(40,159,231,0)'); c.fillStyle = g; c.fill(ar); }
  c.lineJoin = 'round'; c.lineCap = 'round';
  if (!light) { c.save(); c.shadowColor = COL.blue; c.shadowBlur = 36; c.strokeStyle = 'rgba(40,159,231,.85)'; c.lineWidth = 12; c.stroke(path); c.restore(); c.strokeStyle = '#EAF6FF'; c.lineWidth = 5; c.stroke(path); }
  else { c.save(); c.shadowColor = 'rgba(40,159,231,.45)'; c.shadowBlur = 24; c.shadowOffsetY = 10; c.strokeStyle = COL.blue; c.lineWidth = 9; c.stroke(path); c.restore(); }
  if (pr > 0 && pr < 1) { c.save(); c.shadowColor = light ? 'rgba(40,159,231,.6)' : '#fff'; c.shadowBlur = 26; c.fillStyle = light ? COL.blue : '#fff'; c.beginPath(); c.arc(head[0], head[1], 13, 0, 7); c.fill(); c.restore(); }
  for (const m of (s.marks || [])) {
    if (t < m.t) continue; const e = back((t - m.t) / .5, 1.6); const [mx, my] = P(m.at);
    c.save(); c.globalAlpha = cl((t - m.t) / .15);
    c.fillStyle = light ? COL.navy : '#fff'; c.beginPath(); c.arc(mx, my, 14 * cl(e, 0, 1.3), 0, 7); c.fill(); c.fillStyle = COL.blue; c.beginPath(); c.arc(mx, my, 7 * cl(e, 0, 1.3), 0, 7); c.fill();
    if (m.label) { const lx = cl(mx + (m.dx ?? 0), 200, 880), ly = my + (m.dy ?? -80); c.translate(lx, ly); const k = cl(e, 0, 1.15); c.scale(k, k); txt(c, m.label, 0, 0, `800 ${m.size || 92}px Inter`, light ? COL.navy: '#fff', 'center', -(m.size || 92) *.05, light ? null: 'rgba(40,159,231,.7)'); if (m.sub) txt(c, m.sub, 0, 50, '500 34px', light ? '#5A6684': COL.ice); }
    c.restore();
  }
  c.restore();
};

SC.ring = (c, s, t, th) => {
  const { v } = inout(s, t, .55, .3); if (v <= 0) return;
  const cx = s.cx ?? 540, cy = s.cy ?? 560, R = (s.r ?? 290) * lerp(.8, 1, eo5((t - s.t0) / .6));
  let pct = 0; for (let i = 0; i < s.keys.length; i++) { const [tk, pk] = s.keys[i]; const prev = i ? s.keys[i - 1][1] : 0; if (t >= tk) pct = lerp(prev, pk, eio((t - tk) / (s.dur || 1.0))); }
  c.save(); c.globalAlpha = v; c.lineWidth = s.lw ?? 54; c.lineCap = 'round';
  c.strokeStyle = isLight(th) ? 'rgba(9,29,69,.08)' : 'rgba(255,255,255,.07)'; c.beginPath(); c.arc(cx, cy, R, 0, Math.PI * 2); c.stroke();
  const a0 = -Math.PI / 2, a1 = a0 + Math.PI * 2 * pct / 100;
  if (s.restCol && pct > 0) { c.lineCap = 'butt'; c.strokeStyle = s.restCol; c.beginPath(); c.arc(cx, cy, R, a1 + .05, a0 + Math.PI * 2 - .05); c.stroke(); c.lineCap = 'round'; }
  if (pct > .3) { c.save(); c.shadowColor = COL.blue; c.shadowBlur = 44; const g = c.createConicGradient(a0, cx, cy); g.addColorStop(0, COL.ice); g.addColorStop(Math.max(.01, pct / 100), COL.blue); g.addColorStop(1, COL.blue); c.strokeStyle = g; c.beginPath(); c.arc(cx, cy, R, a0, a1); c.stroke(); c.restore(); }
  // ponteiro
  if (pct > .3) { const hx = cx + Math.cos(a1) * R, hy = cy + Math.sin(a1) * R; c.fillStyle = '#fff'; c.shadowColor = '#fff'; c.shadowBlur = 20; c.beginPath(); c.arc(hx, hy, (s.lw ?? 54) * .32, 0, 7); c.fill(); c.shadowBlur = 0; }
  for (const L of (s.tags || [])) { if (t < L.t) continue; const e = eo5((t - L.t) /.35); c.save(); c.globalAlpha = e; c.filter = e < 1 ? `blur(${((1 - e) * 8).toFixed(1)}px)`: 'none'; txt(c, L.text, L.x, L.y, L.font || '800 46px Inter', L.col || (isLight(th) ? COL.navy: '#fff'), L.align || 'center', -1.5); if (L.sub) txt(c, L.sub, L.x, L.y + 48, '500 36px Sentient', isLight(th) ? '#5A6684': COL.ice, L.align || 'center'); c.restore(); }
  c.restore();
};

SC.bill = (c, s, t, th) => {
  const { v } = inout(s, t, .45, .25); if (v <= 0) return;
  const w = 800, h = 440, x = 540, y = s.y ?? 760; const sp = (s.ts != null && t > s.ts) ? (t - s.ts) : 0;
  T.clearRect(0, 0, W, H); T.save(); T.translate(W / 2, H / 2);
  const g = T.createLinearGradient(-w / 2, -h / 2, w / 2, h / 2); g.addColorStop(0, '#1E5FB8'); g.addColorStop(.55, '#0F3577'); g.addColorStop(1, '#081F4E');
  rr(T, -w / 2, -h / 2, w, h, 36); T.fillStyle = g; T.fill();
  T.save(); rr(T, -w / 2, -h / 2, w, h, 36); T.clip(); T.strokeStyle = 'rgba(149,207,243,.13)'; T.lineWidth = 1.5; for (let r = 30; r < 700; r += 22) { T.beginPath(); T.arc(w * .32, -h * .1, r, 0, 7); T.stroke(); }
  const hl = T.createLinearGradient(0, -h / 2, 0, h / 2); hl.addColorStop(0, 'rgba(255,255,255,.18)'); hl.addColorStop(.4, 'rgba(255,255,255,0)'); T.fillStyle = hl; T.fillRect(-w / 2, -h / 2, w, h); T.restore();
  txt(T, s.text || '$1,000,000', 0, 54, '800 150px Inter', '#fff', 'center', -7); txt(T, s.caption || 'Your retirement', -w / 2 + 56, -h / 2 + 76, '500 38px', COL.ice, 'left');
  T.restore();
  const sc = lerp(.9, 1, v); const e = sp ? eo(sp / .6) : 0, f = sp ? ei(cl((sp - .08) / 1.0)) : 0;
  const half = (dx, dy, rot, left) => { c.save(); c.translate(x + dx, y + dy); c.rotate(rot); c.scale(sc, sc); if (isLight(th)) { c.shadowColor = 'rgba(18,32,64,.3)'; c.shadowBlur = 80; c.shadowOffsetY = 40; } c.beginPath(); if (left) c.rect(-w / 2 - 80, -h / 2 - 80, w / 2 + 80, h + 160); else c.rect(0, -h / 2 - 80, w / 2 + 80, h + 160); c.clip(); c.drawImage(tmp, W / 2 - w / 2 - 80, H / 2 - h / 2 - 80, w + 160, h + 160, -w / 2 - 80, -h / 2 - 80, w + 160, h + 160); c.restore(); };
  c.save(); c.globalAlpha = v; half(-e * 20, 0, -e * .025, true); half(e * 40 + f * 200, f * 1600, e * .07 + f * .55, false);
  if (sp && sp < .22) { c.globalCompositeOperation = 'lighter'; c.globalAlpha = 1 - sp / .22; c.fillStyle = '#EAF6FF'; c.shadowColor = '#fff'; c.shadowBlur = 40; c.fillRect(x - 3, y - h / 2 - 90, 6, h + 180); }
  c.restore();
};

SC.timeline = (c, s, t, th) => {
  const { v } = inout(s, t, .45, .3); if (v <= 0) return; const light = isLight(th);
  const x0 = 140, x1 = 940, y = s.y ?? 760; const X1 = a => lerp(x0, x1, (a - 65) / (92 - 65));
  c.save(); c.globalAlpha = v;
  const grow = eo5((t - s.t0) / .9); c.strokeStyle = light ? 'rgba(9,29,69,.14)' : 'rgba(255,255,255,.16)'; c.lineWidth = 8; c.lineCap = 'round'; c.beginPath(); c.moveTo(x0, y); c.lineTo(lerp(x0, x1, grow), y); c.stroke();
  const pD = eio((t - s.drain[0]) / (s.drain[1] - s.drain[0])); const bw = X1(72) - x0;
  if (t > s.drain[0] - .5) { const e = eo5((t - (s.drain[0] - .5)) / .5); c.save(); c.shadowColor = 'rgba(40,159,231,.55)'; c.shadowBlur = 34; const g = c.createLinearGradient(x0, 0, x0 + bw, 0); g.addColorStop(0, COL.ice); g.addColorStop(1, COL.blue); c.fillStyle = g; rr(c, x0, y - 56 * e, Math.max(2, bw * (1 - pD)), 112 * e, 28); c.fill(); c.restore(); }
  if (t > s.gapT) { const e = eo((t - s.gapT) /.9); c.save(); c.setLineDash([2, 22]); c.lineCap = 'round'; c.strokeStyle = light ? COL.navy: COL.ice; c.lineWidth = 10; c.beginPath(); c.moveTo(X1(72) + 10, y); c.lineTo(lerp(X1(72) + 10, X1(92), e), y); c.stroke(); c.restore(); if (e >.5) txt(c, s.gapLabel || '20 years, no money', (X1(72) + X1(92)) / 2, y - 80, 'italic 500 40px Sentient', light ? '#5A6684': COL.ice); }
  for (const [age, ta] of s.ages) { if (t < ta) continue; const e = back((t - ta) /.5, 1.7); const xx = X1(age); c.save(); c.translate(xx, y); c.fillStyle = light ? COL.navy: '#fff'; c.beginPath(); c.arc(0, 0, 18 * cl(e, 0, 1.3), 0, 7); c.fill(); c.fillStyle = COL.blue; c.beginPath(); c.arc(0, 0, 8 * cl(e, 0, 1.3), 0, 7); c.fill(); const k = cl(e, 0, 1.15); c.scale(k, k); txt(c, String(age), 0, 160, '800 120px Inter', light ? COL.navy: '#fff', 'center', -6); txt(c, 'age', 0, 210, '500 34px', light ? '#5A6684': COL.ice); c.restore(); }
  c.restore();
};
