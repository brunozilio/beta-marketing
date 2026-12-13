// animações de entrada/saída letra a letra (função pura de t)
export function anim(txt, t, t0, o = {}) {
  const st = o.stagger ?? 0.03, dur = o.dur ?? 0.38, n = txt.meshes.length, type = o.type || 'rise';
  const order = o.order === 'center' ? (i => Math.abs(i - (n - 1) / 2)) : o.order === 'rev' ? (i => n - 1 - i) : o.order === 'rand' ? (i => hash(i * 7.3 + (o.seed || 0)) * n) : (i => i);
  const out = o.out ?? Infinity, odur = o.odur ?? 0.25, otype = o.otype || 'fade';
  txt.each((m, i, u) => {
    const h = m.userData.home, k = (t - t0 - order(i) * st) / dur, p = clamp(k);
    let y = 0, x = 0, z = 0, sc = 1, sy = 1, rx = 0, ry = 0, rz = 0, op = 1, bl = 0, ca = 0;
    if (type === 'rise') { const e = E.snap(p); y = (1 - e) * -(o.dist ?? 0.55) * txt.st.size; sy = lerp(1.35, 1, E.outC(p)); op = E.outQ(clamp(k * 2.2)); bl = (1 - E.outC(p)) * (o.blur ?? 14); }
    else if (type === 'drop') { const e = spring(Math.max(0, (t - t0 - order(i) * st)), 2.6, 0.42); y = (1 - e) * (o.dist ?? 1.1) * txt.st.size; op = clamp(k * 4); bl = (1 - clamp(e)) * 10; }
    else if (type === 'pop') { const e = E.outBackS(p); sc = lerp(o.from ?? 0.25, 1, e); op = clamp(k * 3.5); bl = (1 - E.outC(p)) * (o.blur ?? 18); }
    else if (type === 'slam') { const e = E.outX(p); sc = lerp(o.from ?? 2.6, 1, e); op = clamp(k * 5); bl = (1 - e) * 26; ca = (1 - e) * 20; }
    else if (type === 'flip') { const e = E.snap(p); rx = (1 - e) * -1.45; y = (1 - e) * -0.25 * txt.st.size; op = clamp(k * 2.5); bl = (1 - e) * 8; }
    else if (type === 'fade') { op = E.outQ(p); bl = (1 - p) * 10; }
    else if (type === 'blur') { op = E.outQ(p); bl = (1 - E.outC(p)) * (o.blur ?? 30); sc = lerp(1.12, 1, E.outC(p)); }
    else if (type === 'type') { op = k >= 0 ? 1 : 0; }
    else if (type === 'slide') { const e = E.snap(p); x = (1 - e) * (o.dist ?? 0.6) * txt.st.size; op = clamp(k * 3); bl = (1 - e) * 16; }
    else if (type === 'zoom') { const e = E.snap(p); z = (1 - e) * (o.dist ?? 1600); op = clamp(k * 2.5); bl = (1 - e) * 12; }
    // saída
    const ko = (t - out - (o.oorder ? o.oorder(i) : order(i) * (o.ostagger ?? st * 0.5))) / odur;
    if (ko > 0) {
      const q = clamp(ko);
      if (otype === 'fade') { op *= 1 - E.inQ(q); bl += q * 12; }
      else if (otype === 'up') { y += E.inC(q) * 0.6 * txt.st.size; op *= 1 - q; bl += q * 14; }
      else if (otype === 'down') { y -= E.inC(q) * 0.6 * txt.st.size; op *= 1 - q; bl += q * 14; }
      else if (otype === 'zoom') { z += E.inQ(q) * 2600; op *= 1 - q; bl += q * 14; }
      else if (otype === 'blur') { op *= 1 - E.inQ(q); bl += q * 36; sc *= lerp(1, 1.18, q); }
      else if (otype === 'scale') { sc *= 1 - E.inBack(q) * 0.9; op *= 1 - E.inQ(q); }
      else if (otype === 'cut') { op *= ko > 0 ? 0 : 1; }
    }
    m.position.set(h.x + x, h.y + y, h.z + z);
    m.scale.set(m.w * sc, m.h * sc * sy, 1);
    m.rotation.set(rx, ry, rz);
    u.opacity.value = op * (o.op ?? 1); m.visible = u.opacity.value > 0.003;
    u.blur.value = bl; u.ca.value = ca + (o.ca ?? 0);
    if (o.boost !== undefined) u.boost.value = o.boost;
  });
}

// ------------------------------------------------------------------ canvas vetorial redesenhado por subquadro
// 'Vec' segue o 'streakVec' de references/motor-api.md
export class Vec extends Sprite {
  constructor(w, h, draw, o = {}) {
    const RS = o.res ?? 1.5, cv = new OffscreenCanvas(Math.ceil(w * RS), Math.ceil(h * RS));
    const tx = new THREE.CanvasTexture(cv);
    tx.colorSpace = THREE.SRGBColorSpace; tx.premultiplyAlpha = true; tx.generateMipmaps = false; tx.minFilter = THREE.LinearFilter;
    tx.userData.w = w; tx.userData.h = h;
    super(tx, w, h, o);
    this.cv = cv; this.ctx = cv.getContext('2d'); this.draw = draw; this.RS = RS; this.last = null;
  }
  update(t, ...a) {
    const key = JSON.stringify([Math.round(t * 2400), a]);
    if (key === this.last) return;
    this.last = key;
    const c = this.ctx; c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, this.cv.width, this.cv.height); c.setTransform(this.RS, 0, 0, this.RS, 0, 0);
    this.draw(c, t, ...a);
    this.material.uniforms.map.value.needsUpdate = true;
  }
}

// ------------------------------------------------------------------ vidro (cartão) com refração do que está atrás
const glassFS = `
  uniform sampler2D back, sharp; uniform vec2 size, res; uniform float radius, frost, refr, opacity, edge, sheen, tintA, shadow, grainA;
  uniform vec3 tint, rim; varying vec2 vUv;
  float sdR(vec2 p, vec2 b, float r){ vec2 q = abs(p) - b + r; return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r; }
  float h12(vec2 p){ vec3 p3 = fract(vec3(p.xyx) * .1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
  void main(){
    vec2 p = (vUv - 0.5) * size; float d = sdR(p, size * 0.5, radius);
    float aa = max(fwidth(d), 0.6); float inside = 1.0 - smoothstep(-aa, aa, d);
    if (inside <= 0.0) discard;
    float bw = min(26.0, radius * 0.9 + 6.0); float e = clamp(-d / bw, 0.0, 1.0);
    vec2 inner = size * 0.5 - radius; vec2 n = p - clamp(p, -inner, inner); n = length(n) > 1e-3 ? normalize(n) : vec2(0.0);
    float bev = pow(1.0 - e, 2.2);
    vec2 suv = gl_FragCoord.xy / res;
    vec2 off = -n * bev * refr / res;
    vec3 bg = mix(texture(sharp, suv + off).rgb, texture(back, suv + off * 1.4).rgb, frost);
    vec3 col = mix(bg, tint, tintA);
    col += rim * pow(1.0 - e, 6.0) * edge * (0.55 + 0.45 * dot(n, normalize(vec2(-0.6, 0.8))));
    col += rim * 0.06 * edge * smoothstep(0.0, 1.0, vUv.y);
    float sx = (vUv.x + vUv.y * 0.35) / 1.35; col += vec3(0.75) * sheen * exp(-pow((sx - 0.5) / 0.06, 2.0));
    col += (h12(gl_FragCoord.xy) - 0.5) * grainA;
    float a = inside * opacity;
    gl_FragColor = vec4(col * a, a);
  }`;
export const BACKDROP = { need: false };
export function glassMat(w, h, o = {}) {
  BACKDROP.need = true;
  return new THREE.ShaderMaterial({
    vertexShader: spriteVS, fragmentShader: glassFS, transparent: true, depthWrite: false, depthTest: false,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    uniforms: { back: { value: rtBackA.texture }, sharp: { value: rtSharp.texture }, size: { value: new THREE.Vector2(w, h) }, res: { value: new THREE.Vector2(W, H) },
      radius: { value: o.radius ?? 44 }, frost: { value: o.frost ?? 0.85 }, refr: { value: o.refr ?? 34 }, opacity: { value: 1 }, edge: { value: o.edge ?? 1 }, sheen: { value: 0 },
      tintA: { value: o.tintA ?? 0.35 }, tint: { value: new THREE.Color(o.tint ?? '#0b1430') }, rim: { value: new THREE.Color(o.rim ?? '#9fc0ff') }, shadow: { value: 0 }, grainA: { value: 0.012 } },
  });
}
export class Glass extends THREE.Mesh {
  constructor(w, h, o = {}) { super(unitPlane, glassMat(w, h, o)); this.scale.set(w, h, 1); this.frustumCulled = false; this.w = w; this.h = h; }
  get u() { return this.material.uniforms; }
  set opacity(v) { this.material.uniforms.opacity.value = v; this.visible = v > 0.002; }
  setSize(w, h) { this.w = w; this.h = h; this.scale.set(w, h, 1); this.material.uniforms.size.value.set(w, h); }
}

// ------------------------------------------------------------------ 3D: ambiente de estúdio (reflexos) e texto extrudado
export let ENV = null;
function buildEnv() {
  const env = new THREE.Scene();
  env.background = new THREE.Color('#02030a');
  const strip = (w, h, col, k, pos, look = [0, 0, 0]) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(col).multiplyScalar(k), side: THREE.DoubleSide }));
    m.position.set(...pos); m.lookAt(...look); env.add(m); return m;
  };
  strip(40, 3, '#ffffff', 3.2, [0, 14, 4]);
  strip(3, 30, '#e8eeff', 2.0, [-16, 2, 6]);
  strip(2, 30, '#3d6bff', 4.5, [17, 0, 2]);
  strip(2, 30, '#1a4bff', 3.5, [-18, -2, -6]);
  strip(30, 10, '#13245e', 1.2, [0, -12, 8]);
  strip(12, 2, '#ffffff', 5.0, [6, 6, 16]);
  const pm = new THREE.PMREMGenerator(renderer);
  ENV = pm.fromScene(env, 0.03).texture;
}
export const FONTS3D = {};
export async function loadFont3D(name, url) { const json = await new TTFLoader().loadAsync(url); FONTS3D[name] = new Font(json); }
export function chrome(o = {}) {
  return new THREE.MeshPhysicalMaterial({ color: new THREE.Color(o.color ?? '#d6e2ff'), metalness: o.metal ?? 1, roughness: o.rough ?? 0.16, envMap: ENV, envMapIntensity: o.env ?? 1.5,
    clearcoat: o.clearcoat ?? 0.6, clearcoatRoughness: 0.08, emissive: new THREE.Color(o.emissive ?? '#000000'), emissiveIntensity: o.ei ?? 1, transparent: true, opacity: 1 });
}
// texto 3D: uma malha por letra, posições pelo canvas (com kerning) — st.font = família do canvas, font3d = nome em FONTS3D
export class Text3D extends THREE.Group {
  constructor(str, { font3d = 'clash', canvasFont = 'Clash', weight = 700, size = 200, depth = 60, bevel = 6, track = 0, mat } = {}) {
    super();
    const F = FONTS3D[font3d];
    mctx.font = `${weight} ${size}px ${canvasFont}`; mctx.fontKerning = 'normal';
    const chars = [...str]; const pre = [0]; let acc = '';
    for (let i = 0; i < chars.length; i++) { acc += chars[i]; pre.push(mctx.measureText(acc).width + track * size * (i + 1)); }
    this.width = pre[chars.length] - track * size;
    this.cap = mctx.measureText('H').actualBoundingBoxAscent;
    this.letters = [];
    chars.forEach((c, i) => {
      if (c === ' ') return;
      const g = new TextGeometry(c, { font: F, size: size * 0.72, depth, curveSegments: 10, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel * 0.75, bevelSegments: 4 });
      g.computeBoundingBox(); const bb = g.boundingBox;
      const gx = (bb.min.x + bb.max.x) / 2, gy = this.cap / 2, gz = depth / 2;
      g.translate(-gx, -gy, -gz);
      const m = new THREE.Mesh(g, mat || chrome());
      const hx = pre[i] - this.width / 2 + gx;
      m.position.set(hx, 0, 0); m.userData.home = m.position.clone();
      this.add(m); this.letters.push(m);
    });
  }
}

// ------------------------------------------------------------------ partículas (GPU, determinísticas)
export function particles(n, spawn, o = {}) {
  const P = new Float32Array(n * 3), V = new Float32Array(n * 3), T = new Float32Array(n * 4), C = new Float32Array(n * 3);
  const r = rng(o.seed ?? 1);
  for (let i = 0; i < n; i++) {
    const s = spawn(i, r);
    P.set(s.p, i * 3); V.set(s.v, i * 3); T.set([s.t0, s.life, s.size, s.drag ?? 0], i * 4); C.set(s.c ?? [1, 1, 1], i * 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('vel', new THREE.BufferAttribute(V, 3));
  g.setAttribute('tl', new THREE.BufferAttribute(T, 4)); g.setAttribute('col', new THREE.BufferAttribute(C, 3));
  const m = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, depthTest: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
    uniforms: { time: { value: 0 }, grav: { value: o.grav ?? 0 }, boost: { value: o.boost ?? 2 }, op: { value: 1 }, scaleK: { value: CAMZ } },
    vertexShader: `attribute vec3 vel; attribute vec4 tl; attribute vec3 col; uniform float time, grav, scaleK; varying float vA; varying vec3 vC;
      void main(){ float age = time - tl.x; float life = tl.y; float dr = tl.w;
        if (age < 0.0 || age > life) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); gl_PointSize = 0.0; vA = 0.0; return; }
        float k = dr > 0.0 ? (1.0 - exp(-dr * age)) / dr : age;
        vec3 p = position + vel * k + vec3(0.0, -grav * age * age * 0.5, 0.0);
        vec4 mv = modelViewMatrix * vec4(p, 1.0); gl_Position = projectionMatrix * mv;
        float x = age / life; vA = smoothstep(0.0, 0.08, x) * (1.0 - smoothstep(0.55, 1.0, x)); vC = col;
        gl_PointSize = tl.z * scaleK / -mv.z * (1.0 - 0.5 * x); }`,
    fragmentShader: `uniform float boost, op; varying float vA; varying vec3 vC;
      void main(){ vec2 d = gl_PointCoord - 0.5; float r = length(d); float a = smoothstep(0.5, 0.0, r); a = a * a * vA * op;
        gl_FragColor = vec4(vC * boost * a, a); }`,
  });
  const pts = new THREE.Points(g, m); pts.frustumCulled = false;
  return pts;
}

// ------------------------------------------------------------------ camadas e cenas
export const L = { bg: new THREE.Scene(), behind: new THREE.Scene(), front: new THREE.Scene(), top: new THREE.Scene() };
for (const k in L) L[k].matrixWorldAutoUpdate = true;
const personScene = new THREE.Scene(); personScene.add(platePerson);
L.bg.add(plateFull);
export const SCENES = [];
export function scene(name, t0, t1, build) { SCENES.push({ name, t0, t1, build, built: null, update: null }); }
export const FX = { impacts: [], flashes: [], cas: [], fast: [], sfx: [], cover: new Set(), blooms: [] };
export const sfx = (name, t, db = 0, o = {}) => FX.sfx.push({ name, t: +t.toFixed(4), db, ...o });
export const cover = (a, b = a) => { for (let i = a; i <= b; i++) FX.cover.add(i); };
export const impact = (t, amp = 14, dur = 0.35, freq = 26) => FX.impacts.push({ t, amp, dur, freq });
export const flash = (t, amt = 0.6, dur = 0.25, col = [1, 1, 1], att = 0.02) => FX.flashes.push({ t, amt, dur, col, att });
export const caHit = (t, amt = 1, dur = 0.3) => FX.cas.push({ t, amt, dur });
export const fast = (t0, t1, n = 20) => FX.fast.push([t0, t1, n]);
export let PLATE_FN = () => ({});
export const setPlateFn = f => { PLATE_FN = f; };
export let POST_FN = () => ({});
export const setPostFn = f => { POST_FN = f; };

function shakeAt(t) {
  let x = 0, y = 0, r = 0;
  for (const s of FX.impacts) {
    const a = t - s.t; if (a < 0 || a > s.dur) continue;
    const env = Math.pow(1 - a / s.dur, 2.2) * s.amp;
    x += noise1(a * s.freq + s.t * 13) * env; y += noise1(a * s.freq + 71 + s.t * 7) * env; r += noise1(a * s.freq * 0.7 + 33) * env * 0.0009;
  }
  return [x, y, r];
}
function flashAt(t) {
  let a = 0; const c = [0, 0, 0];
  for (const f of FX.flashes) {
    const d = t - f.t; if (d < -f.att || d > f.dur) continue;
    const v = d < 0 ? f.amt * (1 + d / f.att) : f.amt * Math.pow(1 - d / f.dur, 2.4);
    a += v; c[0] += f.col[0] * v; c[1] += f.col[1] * v; c[2] += f.col[2] * v;
  }
  return a > 0 ? [a, c.map(x => x / a)] : [0, [1, 1, 1]];
}
function caAt(t) { let a = 0; for (const c of FX.cas) { const d = t - c.t; if (d >= 0 && d <= c.dur) a += c.amt * Math.pow(1 - d / c.dur, 2); } return a; }
export function subframes(t) { let n = 8; for (const [a, b, k] of FX.fast) if (t >= a - 0.05 && t <= b + 0.05) n = Math.max(n, k); return n; }

async function ensureScenes(t, all = false) {
  for (const s of SCENES) {
    const on = all || (t >= s.t0 - 0.25 && t <= s.t1 + 0.25);
    if (on && !s.built) { s.built = true; s.update = await s.build(); s.update(-1e9); s.wasOn = false; }
  }
}

// ------------------------------------------------------------------ desenho de um subquadro
let curTex = null, curMatte = null, curLog = null, frameNo = 0;
export const CUR = () => ({ tex: curTex, matte: curMatte });
function setPlateUniforms(u, P, t) {
  u.map.value = curTex; u.matte.value = curMatte; u.logMap.value = curLog || curTex;
  u.xf.value.set(P.s, P.x, -P.y, 0); u.rot.value = P.r; u.ctr.value.set(P.cx, 1 - P.cy);
  u.expo.value = P.expo; u.sat.value = P.sat; u.blurPx.value = P.blur; u.split.value = P.split; u.vig.value = P.vig; u.scrim.value = P.scrim;
  u.darkBg.value = P.darkBg; u.glitch.value = P.glitch; u.seed.value = Math.floor(t * 24 * 2) % 97; u.wipe.value = P.wipe; u.logOn.value = (P.logOn && curLog) ? 1 : 0;
  u.tint.value.setRGB(...P.tint); u.tintAmt.value = P.tintAmt; u.alphaMul.value = 1 - P.hide;
}
function drawComposite(t) {
  // estado global (câmera virtual do A-roll + tremor)
  const P = Object.assign({ s: 1, x: 0, y: 0, r: 0, cx: 0.5, cy: 0.5, expo: 1, sat: 1, blur: 0, split: 0, vig: 0, scrim: 0, darkBg: 0, glitch: 0, tint: [1, 1, 1], tintAmt: 0, wipe: -1, logOn: 0, hide: 0, bgCol: '#050915' }, PLATE_FN(t));
  const [sx, sy, sr] = shakeAt(t);
  P.x += sx; P.y += sy; P.r += sr; P.s *= 1 + (Math.abs(sx) + Math.abs(sy)) / 900;
  const is3d = P.p3d > 0.5 && P3D.tex;
  // câmera 3D: translação (ox, oy) em px de tela e avanço dz; cada camada escala/desloca pela sua profundidade
  const zc = CAMZ - (is3d ? P.dz : 0), kP = CAMZ / zc, kB = (CAMZ + P.zb) / (zc + P.zb) * 1.0;
  const offP = is3d ? [-P.ox * kP, -P.oy * kP] : [0, 0], offB = is3d ? [-P.ox * CAMZ / (zc + P.zb), -P.oy * CAMZ / (zc + P.zb)] : [0, 0];
  const PP = Object.assign({}, P, is3d ? { s: P.s * kP, x: P.x * kP + offP[0], y: P.y * kP + offP[1], blur: P.blur + P.personBlur } : {});
  const PB = Object.assign({}, P, is3d ? { s: P.s * kB, x: P.x * kB + offB[0], y: P.y * kB + offB[1], blur: P.blur + P.bgBlur, expo: P.expo * P.bgExpo } : {});
  Object.assign(PLATE, PP);
  cam.position.set(sx * 0.6 + (is3d ? P.ox : 0), -sy * 0.6 - (is3d ? P.oy : 0), zc); cam.rotation.set(0, 0, -sr * 0.6); cam.updateMatrixWorld();
  setPlateUniforms(plateFull.material.uniforms, PB, t);
  setPlateUniforms(platePerson.material.uniforms, PP, t);
  const useOrig = is3d && !(P.bgVid && curVid) && !P.plateBg;
  if (useOrig) {                                       // fundo = quadro ORIGINAL com a mesma câmera da pessoa; luz trocada por gradação (sem recorte)
    setPlateUniforms(plateFull.material.uniforms, PP, t);
    for (const m of [plateFull.material.uniforms, platePerson.material.uniforms]) {
      const alt = P.alt && P3D.alt[P.alt]; const M = shotM(Math.round(t * FPS));
      m.relOn.value = M ? 1 : 0; m.relP.value = P3D.tex; m.relA.value = alt || P3D.tex; m.relMix.value = alt ? (P.altMix || 0) : 0;
      if (M) m.pm.value.set(M[0][0], M[0][1], M[0][2], M[1][0], M[1][1], M[1][2], 0, 0, 1);
      m.pmOn.value = 0; m.mix2.value = 0; m.bgBlurPx.value = P.bgBlur || 0;
    }
  } else if (is3d) { platePerson.material.uniforms.relOn.value = 0; plateFull.material.uniforms.relOn.value = 0; plateFull.material.uniforms.bgBlurPx.value = 0;
    const u = plateFull.material.uniforms; u.map.value = (P.bgVid && curVid) ? curVid : P3D.tex; u.matte.value = P3D.black; u.logMap.value = P3D.tex;
    const alt = P.alt && P3D.alt[P.alt]; u.map2.value = alt || P3D.tex; u.mix2.value = alt ? (P.altMix || 0) : 0;
    const M = shotM(Math.round(t * FPS)); if (M) { u.pm.value.set(M[0][0], M[0][1], M[0][2], M[1][0], M[1][1], M[1][2], 0, 0, 1); u.pmOn.value = 1; } else u.pmOn.value = 0; }
  else { plateFull.material.uniforms.mix2.value = 0; plateFull.material.uniforms.pmOn.value = 0; plateFull.material.uniforms.relOn.value = 0; platePerson.material.uniforms.relOn.value = 0; }
  platePerson.material.uniforms.mix2.value = 0; platePerson.material.uniforms.map2.value = curTex;
  platePerson.material.uniforms.wrapTex.value = plateFull.material.uniforms.map.value; platePerson.material.uniforms.wrapAmt.value = is3d ? Math.min(P.wrap ?? 0, 0.12) : 0; platePerson.material.uniforms.edgeFix.value = is3d ? 1 : 0; COMP.useOrig = useOrig;
  plateFull.visible = P.hide < 0.999;
  for (const s of SCENES) if (s.update) {
    const on = t >= s.t0 && t <= s.t1;
    if (on) s.update(t); else if (s.wasOn) s.update(-1e9);
    s.wasOn = on;
  }
  renderer.setRenderTarget(rtMain);
  renderer.setClearColor(new THREE.Color(P.bgCol), 1); renderer.clear(true, true, false);
  renderer.render(L.bg, cam);
  const behindOn = L.behind.children.some(c => c.visible);
  if (behindOn) { renderer.clearDepth(); renderer.render(L.behind, cam); }
  if ((behindOn || (is3d && !COMP.useOrig)) && P.hide < 0.999 && !P.noPerson) renderer.render(personScene, cam);   // recorte só quando algo passa atrás
  if (BACKDROP.need && L.front.children.some(c => c.visible)) {
    copyMat.uniforms.tex.value = rtMain.texture; fsPass(copyMat, rtSharp);
    kawaseMat.uniforms.tex.value = rtMain.texture; kawaseMat.uniforms.px.value.set(1 / W, 1 / H); kawaseMat.uniforms.o.value = 1.5; fsPass(kawaseMat, rtBackA);
    let a = rtBackA, b = rtBackB;
    for (const o of [2.5, 3.5, 4.5, 5.5]) { kawaseMat.uniforms.tex.value = a.texture; kawaseMat.uniforms.px.value.set(2 / W, 2 / H); kawaseMat.uniforms.o.value = o; fsPass(kawaseMat, b); [a, b] = [b, a]; }
    if (a !== rtBackA) { copyMat.uniforms.tex.value = a.texture; fsPass(copyMat, rtBackA); }
    renderer.setRenderTarget(rtMain);
  }
  renderer.clearDepth(); renderer.render(L.front, cam);
  renderer.clearDepth(); renderer.render(L.top, cam);
  return P;
}
function postProcess(t) {
  // bloom: limiar HDR + pirâmide
  bloomPre.uniforms.tex.value = rtAcc.texture; bloomPre.uniforms.px.value.set(1 / W, 1 / H);
  const PF = Object.assign({}, POST, POST_FN(t));
  bloomPre.uniforms.thr.value = PF.bloomThr; fsPass(bloomPre, rtBloom[0]);
  for (let i = 1; i < BLOOM_N; i++) { bloomDown.uniforms.tex.value = rtBloom[i - 1].texture; bloomDown.uniforms.px.value.set(1 / rtBloom[i - 1].width, 1 / rtBloom[i - 1].height); fsPass(bloomDown, rtBloom[i]); }
  let src = rtBloom[BLOOM_N - 1];
  for (let i = BLOOM_N - 2; i >= 0; i--) {
    bloomUp.uniforms.tex.value = src.texture; bloomUp.uniforms.base.value = rtBloom[i].texture; bloomUp.uniforms.px.value.set(1 / src.width, 1 / src.height); bloomUp.uniforms.w.value = 1;
    fsPass(bloomUp, rtBloomUp[i]); src = rtBloomUp[i];
  }
  streakMat.uniforms.tex.value = rtBloom[2].texture; streakMat.uniforms.px.value.set(1 / rtStreakA.width, 1 / rtStreakA.height); streakMat.uniforms.o.value = 1.5; fsPass(streakMat, rtStreakA);
  for (const o of [4, 10, 22]) { streakMat.uniforms.tex.value = rtStreakA.texture; streakMat.uniforms.o.value = o; fsPass(streakMat, rtStreakB); copyMat.uniforms.tex.value = rtStreakB.texture; fsPass(copyMat, rtStreakA); }
  const [fa, fc] = flashAt(t);
  const u = finalMat.uniforms;
  u.streak.value = rtStreakA.texture; u.streakAmt.value = PF.streak;
  u.bloom.value = src.texture; u.bloomAmt.value = PF.bloom; u.caAmt.value = PF.ca + caAt(t); u.vigAmt.value = PF.vig; u.grainAmt.value = PF.grain;
  u.flashAmt.value = fa + PF.flash; u.flashCol.value.setRGB(...fc); u.frame.value = frameNo; u.expo.value = PF.expo; u.spill.value = PF.spill;
  fsPass(finalMat, rtOut);
}

const pix = new Uint8Array(W * H * 4);
export async function renderFrameAt(i, tOverride = null, S = null) {
  const fi = clamp(i, 0, NFRAMES - 1);
  const t = tOverride ?? i / FPS;
  frameNo = i;
  const qi = clamp(Math.round(t * FPS - (tOverride !== null ? 0 : 0)), 0, NFRAMES - 1);
  [curTex, curMatte] = await Promise.all([AROLL.get(tOverride !== null ? qi : fi), MATTE.get(tOverride !== null ? qi : fi)]);
  const q = tOverride !== null ? qi : fi;
  curLog = (q >= LOG_RANGE[0] && q < LOG_RANGE[1]) ? await LOGSEQ.get(q) : null;
  await ensureScenes(t);
  await Promise.all(PRELOAD.map(b => b.prep(t)));
  { const pv = PLATE_FN(t); curVid = null; if (pv.bgVid && VIDS[pv.bgVid]) { const V = VIDS[pv.bgVid]; curVid = await V.fs.get(clamp(Math.round((pv.bgT || 0) * FPS), 0, V.n - 1)); } }
  const n = S ?? subframes(t);
  renderer.setRenderTarget(rtAcc); renderer.setClearColor(0x000000, 0); renderer.clear(true, false, false);
  for (let s = 0; s < n; s++) {
    let ts = t + ((s + 0.5) / n - 0.5) * SHUTTER / FPS;
    for (const c of CUTS) { const tc = c / FPS; if (t >= tc && ts < tc) ts = tc; else if (t < tc && ts >= tc) ts = tc - 1e-4; }   // obturador não atravessa corte (senão a pessoa aparece em dobro)
    drawComposite(ts);
    accMat.uniforms.tex.value = rtMain.texture; accMat.uniforms.k.value = 1 / n; fsPass(accMat, rtAcc, false);
  }
  postProcess(t);
  await renderer.readRenderTargetPixelsAsync(rtOut, 0, 0, W, H, pix);
  return pix;
}

// ------------------------------------------------------------------ boot
export async function boot({ fonts, fonts3d = [] }) {
  const [words, faceData] = await Promise.all([fetch('/media/audio/palavras.json').then(r => r.json()), fetch('/media/rosto.json').then(r => r.json())]);
  DATA.words = words; DATA.face = faceData;
  await loadFonts(fonts);
  for (const [n, u] of fonts3d) await loadFont3D(n, u);
  buildEnv();
  window.NFRAMES = NFRAMES;
  window.frame = async i => { const p = await renderFrameAt(i); await fetch('/frame?i=' + i, { method: 'POST', body: p }); };
  window.still = async t => { const p = await renderFrameAt(Math.round(t * FPS), t); await fetch('/still?n=' + t.toFixed(3), { method: 'POST', body: p }); };
  window.mapa = async () => {            // quadros em que a pessoa RECORTADA aparece (algo atrás dela ou fundo de IA) → precisam de recorte bom
    const out = [];
    for (let i = 0; i < NFRAMES; i++) {
      const t = i / FPS; await ensureScenes(t);
      const P = Object.assign({ hide: 0 }, PLATE_FN(t));
      for (const s of SCENES) if (s.update) { const on = t >= s.t0 && t <= s.t1; if (on) s.update(t); else if (s.wasOn) s.update(-1e9); s.wasOn = on; }
      let behind = false;
      L.behind.traverseVisible(o => { if (behind || !o.isMesh && !o.isPoints) return; const u = o.material && o.material.uniforms;
        const op = u && u.opacity ? u.opacity.value : (o.material && o.material.opacity != null ? o.material.opacity : 1); if (op > 0.03) behind = true; });
      const ia = P.p3d > 0.5 && !!P.bgVid && !P.noPerson;
      if ((behind || ia) && P.hide < 0.999 && !P.noPerson) out.push(i);
    }
    return out;
  };
  window.cues = async () => {
    await ensureScenes(0, true);
    const faltam = []; for (let i = 0; i < DATA.words.length; i++) if (!FX.cover.has(i)) faltam.push(i + ':' + DATA.words[i].w);
    return { sfx: FX.sfx.sort((a, b) => a.t - b.t), faltam, fast: FX.fast };
  };
}
