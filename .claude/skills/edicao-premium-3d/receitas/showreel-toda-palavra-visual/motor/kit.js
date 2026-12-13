// Kit de peças reutilizáveis do showreel: paleta, estilos, legendas por palavra, vidro 3D, UI vetorial.
import { THREE, W, H, L, Text, Vec, Sprite, Glass, anim, place, X, Y, E, kf, prog, clamp, lerp, spring, hash, rng, Wd, We, DATA, cover,
  loadTex, BACK, BACKDROP, CAMZ, noise1, hairC, face, PLATE_FN } from './core.js';

export const C = { navy: '#050915', navy2: '#0A0D14', navy3: '#0E1838', blue: '#1A4BFF', blue2: '#2D5CFF', blue3: '#5C8DFF', ice: '#8FB0FF', ice2: '#C9D8FF',
  white: '#F4F7FF', red: '#FF3B4E', red2: '#FF7A86' };
const SH = { blur: 22, color: 'rgba(1,4,18,0.62)', y: 4 };
export const GB = { angle: 90, stops: [[0, '#FFFFFF'], [0.55, '#C9D8FF'], [1, '#7FA2FF']] };          // branco -> gelo (vertical)
export const GBLUE = { angle: 90, stops: [[0, '#9DB8FF'], [0.5, '#4D7BFF'], [1, '#1A4BFF']] };
export const ST = {
  cap: { font: 'Geist', weight: 400, size: 56, color: C.white, shadow: SH, track: -0.005 },
  capL: { font: 'Geist', weight: 400, size: 54, color: C.ice2, shadow: SH, track: -0.01 },
  capB: { font: 'Gambetta', italic: true, weight: 600, size: 66, grad: GB, shadow: SH, track: -0.005 },
  head: { font: 'Geist', weight: 300, size: 96, color: C.white, shadow: SH, track: -0.035 },
  headX: { font: 'Gambetta', italic: true, weight: 600, size: 128, grad: GB, shadow: SH, track: -0.01 },
  serif: { font: 'Gambetta', italic: true, weight: 600, size: 104, grad: GB, shadow: SH, track: -0.01 },
  serifS: { font: 'Gambetta', italic: true, weight: 600, size: 70, color: C.ice2, shadow: SH },
  giant: { font: 'Newsreader', italic: true, weight: 500, size: 330, grad: GB, track: -0.02, res: 1.25 },
  mono: { font: 'GeistMono', weight: 500, size: 28, color: '#cfe0ff' },
};
export const st = (base, o = {}) => { const r = Object.assign({}, ST[base] || base, o); if (o.color && !('grad' in o)) r.grad = null; return r; };
export const before = i => Wd(i) - 0.19;
// conteúdo do A-roll (px) -> tela, pela câmera virtual daquele instante (sem tremor)
export function toScreen(t, px, py) {
  const P = Object.assign({ s: 1, x: 0, y: 0, r: 0, cx: 0.5, cy: 0.5 }, PLATE_FN(t));
  const u = px - W * P.cx, v = py - H * P.cy, c = Math.cos(P.r), s = Math.sin(P.r);
  return [(c * u + s * v) * P.s + W / 2 + P.x, (-s * u + c * v) * P.s + H / 2 + P.y];          // o centro da câmera (cx,cy) cai no centro da tela
}
export const hairY = t => toScreen(t, W / 2, hairC(t))[1];                     // topo do cabelo na tela
export function faceC(t) { const f = face(t); return toScreen(t, (f.x0 + f.x1) / 2, (f.top + f.chin) / 2); }
// centro y de uma palavra gigante atrás da cabeça: só ~hide da altura fica escondida pelo cabelo, no pior quadro do intervalo
export function giantY(t0, t1, cap, hide = 0.3) { let m = 1e9; for (let t = t0; t <= t1; t += 1 / 24) m = Math.min(m, hairY(t)); return m - cap * (0.5 - hide); }            // saída de uma legenda: some antes da próxima palavra entrar no mesmo lugar
export function word(i, o = {}) {
  let s = DATA.words[i].w;
  if (!o.punct) s = s.replace(/[.,!?;:]+$/, '');
  if (o.up) s = s.toUpperCase();
  if (o.low) s = s.toLowerCase();
  if (o.cap1) s = s[0].toUpperCase() + s.slice(1);
  return s;
}

// ------------------------------------------------------------------ legenda por palavra (cada palavra entra no início real da fala)
// lines: [[[i, estilo, {text, up, at, type, gap}], ...], ...]   o: {x, y, layer, align, lineGap, out, otype, type, stagger, lead, anchor}
export class Phrase extends THREE.Group {
  constructor(lines, o = {}) {
    super();
    this.o = o; this.items = [];
    const rows = [];
    for (const ln of lines) {
      const ws = ln.map(([i, s, op = {}]) => {
        const ids = Array.isArray(i) ? i : [i];
        const txt = new Text(op.text ?? ids.map(k => word(k, op)).join(' '), typeof s === 'string' ? ST[s] : s);
        ids.forEach(k => cover(k));
        return { txt, i: ids[0], op };
      });
      let total = 0;
      ws.forEach((w, k) => { if (k) total += (o.space ?? 0.27) * Math.min(w.txt.st.size, ws[k - 1].txt.st.size) * (w.op.gap ?? 1); total += w.txt.width; });
      rows.push({ ws, total, cap: Math.max(...ws.map(w => w.txt.cap)) });
    }
    let b = 0; const base = [];
    rows.forEach((r, k) => { if (k) b += (o.lineGap ?? 0.55) * Math.min(r.cap, rows[k - 1].cap); b += r.cap; base.push(b); });
    const hgt = b; this.blockH = hgt;
    rows.forEach((r, k) => {
      let x = o.align === 'left' ? 0 : o.align === 'right' ? -r.total : -r.total / 2;
      r.ws.forEach((w, j) => {
        if (j) x += (o.space ?? 0.27) * Math.min(w.txt.st.size, r.ws[j - 1].txt.st.size) * (w.op.gap ?? 1);
        const yb = (o.anchor === 'top' ? 0 : hgt / 2) - base[k];
        w.txt.position.set(x + w.txt.width / 2 + (w.op.dx || 0), yb + w.txt.cap / 2 + (w.op.dy || 0), 0);
        x += w.txt.width;
        this.add(w.txt); this.items.push(w);
      });
    });
    this.rows = rows;
    // o.local = posição em coordenadas locais do pai (sem place na tela)
    if (o.local) this.position.set(o.x ?? 0, -(o.y ?? 0), o.z ?? 0); else place(this, o.x ?? W / 2, o.y ?? 330, o.z ?? 0);
    (o.layer || L.front).add(this);
    this.t0 = Math.min(...this.items.map(w => w.op.at ?? Wd(w.i))) - 0.1;
  }
  get(i) { return this.items.find(w => w.i === i); }
  update(t) {
    const o = this.o;
    this.visible = t >= this.t0 - 0.2 && t <= (o.out ?? 1e9) + (o.odur ?? 0.3) + 0.3;
    if (!this.visible) return;
    for (const w of this.items) {
      const t0 = (w.op.at ?? Wd(w.i)) - (w.op.lead ?? o.lead ?? 0.05);
      anim(w.txt, t, t0, { type: w.op.type ?? o.type ?? 'rise', stagger: w.op.stagger ?? o.stagger ?? 0.02, dur: w.op.dur ?? o.dur ?? 0.36,
        out: w.op.out ?? o.out ?? Infinity, otype: w.op.otype ?? o.otype ?? 'up', odur: o.odur ?? 0.13, ostagger: 0.012, dist: w.op.dist, from: w.op.from,
        blur: w.op.blur, boost: w.op.boost ?? o.boost, ca: w.op.ca });
    }
  }
}

// ------------------------------------------------------------------ vidro sólido 3D (refração do que está atrás + borda fresnel + brilho)
export function glassSolid(o = {}) {
  BACKDROP.need = true;
  return new THREE.ShaderMaterial({
    transparent: true, depthWrite: true, depthTest: true, side: THREE.FrontSide,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    uniforms: { sharp: { value: BACK.sharp }, blur: { value: BACK.blur }, res: { value: new THREE.Vector2(W, H) }, tint: { value: new THREE.Color(o.tint ?? '#4d7bff') },
      tintA: { value: o.tintA ?? 0.32 }, rim: { value: new THREE.Color(o.rim ?? '#a9c4ff') }, rimK: { value: o.rimK ?? 1.6 }, refr: { value: o.refr ?? 60 }, frost: { value: o.frost ?? 0.35 },
      spec: { value: o.spec ?? 1.6 }, opacity: { value: 1 }, glow: { value: o.glow ?? 0 } },
    vertexShader: `varying vec3 vN; varying vec3 vV; void main(){ vec4 mv = modelViewMatrix * vec4(position, 1.0); vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform sampler2D sharp, blur; uniform vec2 res; uniform vec3 tint, rim; uniform float tintA, rimK, refr, frost, spec, opacity, glow; varying vec3 vN; varying vec3 vV;
      void main(){
        vec3 n = normalize(vN); vec3 v = normalize(vV); float nv = clamp(dot(n, v), 0.0, 1.0);
        vec2 suv = gl_FragCoord.xy / res; vec2 off = n.xy * refr / res * (1.0 - nv * 0.6);
        vec3 bg = mix(texture(sharp, suv - off).rgb, texture(blur, suv - off * 1.5).rgb, frost);
        float fr = pow(1.0 - nv, 3.0);
        vec3 col = mix(bg, bg * tint * 1.6 + tint * 0.08, tintA);
        col += rim * fr * rimK;
        vec3 l1 = normalize(vec3(-0.45, 0.7, 0.55)), l2 = normalize(vec3(0.7, -0.2, 0.6));
        col += vec3(1.0) * pow(max(dot(reflect(-l1, n), v), 0.0), 70.0) * spec;
        col += rim * pow(max(dot(reflect(-l2, n), v), 0.0), 18.0) * spec * 0.35;
        col += tint * glow;
        gl_FragColor = vec4(col * opacity, opacity);
      }`,
  });
}

// ------------------------------------------------------------------ texturas da marca
export const BRAND = {};
export async function loadBrand() {
  if (BRAND.ok) return BRAND;
  BRAND.pieces = await Promise.all([1, 2, 3, 4, 5, 6].map(k => loadTex(`/assets/pecas/peca_${k}.png`)));
  BRAND.pecas = await fetch('/assets/pecas/pecas.json').then(r => r.json());
  BRAND.symbol = await loadTex('/assets/simbolo3d-alfa-1200.png');
  BRAND.logo = await loadTex('/assets/logo-horizontal_3x.png');
  BRAND.ok = true;
  return BRAND;
}
// símbolo oficial em 6 peças (sprites 1200x1200 sobrepostos) — cada peça num grupo no seu centro (gira em torno de si)
export class Symbol extends THREE.Group {
  constructor(size = 700) {
    super();
    this.size = size; const k = size / 1200;
    this.parts = BRAND.pecas.map((p, i) => {
      const g = new THREE.Group();
      const s = new Sprite(BRAND.pieces[i], size, size);
      const cx = (p.cx - 600) * k, cy = -(p.cy - 600) * k;
      s.position.set(-cx, -cy, 0); g.add(s); g.userData.home = new THREE.Vector3(cx, cy, 0); g.position.copy(g.userData.home);
      g.userData.s = s; this.add(g); return g;
    });
  }
  each(fn) { this.parts.forEach((g, i) => fn(g, i, g.userData.s.material.uniforms)); }
}

// ------------------------------------------------------------------ desenho vetorial auxiliar
export function rr(c, x, y, w, h, r) { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
export function trim(c, pts, p, close = false) {          // polilinha desenhada até a fração p (trim path)
  const P = close ? [...pts, pts[0]] : pts; let tot = 0; const segs = [];
  for (let i = 1; i < P.length; i++) { const d = Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]); segs.push(d); tot += d; }
  let rem = p * tot; c.beginPath(); c.moveTo(...P[0]);
  for (let i = 1; i < P.length && rem > 0; i++) {
    const d = segs[i - 1], f = Math.min(1, rem / d);
    c.lineTo(P[i - 1][0] + (P[i][0] - P[i - 1][0]) * f, P[i - 1][1] + (P[i][1] - P[i - 1][1]) * f); rem -= d;
  }
  c.stroke();
}
export function glowStroke(c, fn, col = '#8FB0FF', w = 6, glow = 18) {
  c.save(); c.strokeStyle = col; c.lineCap = 'round'; c.lineJoin = 'round';
  c.shadowColor = col; c.shadowBlur = glow; c.lineWidth = w; fn(); c.shadowBlur = 0; c.lineWidth = w * 0.45; c.strokeStyle = '#ffffff'; fn(); c.restore();
}
export const ENV = { q: null };
export async function loadEnv() { if (!ENV.q) ENV.q = await fetch('/media/audio/env.json').then(r => r.json()); return ENV.q; }
export function bands(t) {                               // 24 bandas 0..1 no instante t (interpolado)
  const e = ENV.q; if (!e) return new Array(24).fill(0);
  const f = clamp(t * e.rate, 0, e.q.length - 1.001), i = Math.floor(f), a = f - i;
  return e.q[i].map((v, k) => lerp(v, e.q[i + 1][k], a));
}
