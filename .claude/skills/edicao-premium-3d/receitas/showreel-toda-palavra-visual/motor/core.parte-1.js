// Núcleo do motor (three.js / WebGL2 na GPU): composição em camadas, recorte da pessoa, motion blur por
// acumulação de subquadros, bloom HDR, pós (CA, flash, vinheta, grão) e leitura dos pixels para o FFmpeg.
import * as THREE from 'three';
import { TTFLoader } from 'three/addons/loaders/TTFLoader.js';
import { Font } from 'three/addons/loaders/FontLoader.js';
import { TextGeometry } from 'three/addons/geometries/TextGeometry.js';
export { THREE };

export const W = 1080, H = 1920, FPS = 24;
export let NFRAMES = 852, DUR = NFRAMES / FPS;
export function setProject(cfg) { NFRAMES = cfg.nframes; DUR = NFRAMES / FPS; LOG_RANGE = cfg.logRange || [-1, -1]; CUTS.length = 0; CUTS.push(...(cfg.cuts || [])); }
export const SHUTTER = 0.5;                                   // 180 graus
export const CUTS = [];                                         // cortes de imagem do A-roll (quadros) — vem do config do projeto

// ------------------------------------------------------------------ matemática / easing / ruído
export const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
export const lerp = (a, b, t) => a + (b - a) * t;
export const prog = (t, t0, t1) => clamp((t - t0) / (t1 - t0));
export const sstep = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const E = {
  lin: x => x,
  inQ: x => x * x, outQ: x => 1 - (1 - x) * (1 - x), ioQ: x => x < .5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2,
  inC: x => x * x * x, outC: x => 1 - Math.pow(1 - x, 3), ioC: x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2,
  outQt: x => 1 - Math.pow(1 - x, 4), ioQt: x => x < .5 ? 8 * x ** 4 : 1 - Math.pow(-2 * x + 2, 4) / 2,
  outQn: x => 1 - Math.pow(1 - x, 5), ioQn: x => x < .5 ? 16 * x ** 5 : 1 - Math.pow(-2 * x + 2, 5) / 2,
  inX: x => x <= 0 ? 0 : Math.pow(2, 10 * x - 10), outX: x => x >= 1 ? 1 : 1 - Math.pow(2, -10 * x),
  ioX: x => x <= 0 ? 0 : x >= 1 ? 1 : x < .5 ? Math.pow(2, 20 * x - 10) / 2 : (2 - Math.pow(2, -20 * x + 10)) / 2,
  outBack: x => { const s = 1.70158; return 1 + (s + 1) * Math.pow(x - 1, 3) + s * Math.pow(x - 1, 2); },
  outBackS: x => { const s = 2.6; return 1 + (s + 1) * Math.pow(x - 1, 3) + s * Math.pow(x - 1, 2); },
  inBack: x => { const s = 1.70158; return (s + 1) * x * x * x - s * x * x; },
  outCirc: x => Math.sqrt(1 - Math.pow(x - 1, 2)), ioSine: x => -(Math.cos(Math.PI * x) - 1) / 2,
  outElastic: x => x <= 0 ? 0 : x >= 1 ? 1 : Math.pow(2, -10 * x) * Math.sin((x * 10 - 0.75) * (2 * Math.PI) / 3) + 1,
};
export function bez(x1, y1, x2, y2) {                          // cubic-bezier(x1,y1,x2,y2) igual ao CSS/AE
  const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx, cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
  const sx = t => ((ax * t + bx) * t + cx) * t, sy = t => ((ay * t + by) * t + cy) * t, dx = t => (3 * ax * t + 2 * bx) * t + cx;
  return x => { x = clamp(x); let t = x; for (let i = 0; i < 8; i++) { const e = sx(t) - x; if (Math.abs(e) < 1e-5) break; const d = dx(t); if (Math.abs(d) < 1e-6) break; t -= e / d; } return sy(clamp(t)); };
}
E.snap = bez(0.16, 1, 0.3, 1);          // ease-out "expo" do AE (chegada firme)
E.whip = bez(0.7, 0, 0.2, 1);           // aceleração forte + freada
E.glide = bez(0.45, 0, 0.15, 1);
export function kf(t, keys) {           // keys: [[t, v], [t, v, ease], ...]  (v número ou array)
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    const [tb, vb, e] = keys[i];
    if (t <= tb) {
      const [ta, va] = keys[i - 1];
      const p = (e || E.ioC)((t - ta) / Math.max(1e-6, tb - ta));
      return Array.isArray(va) ? va.map((v, j) => lerp(v, vb[j], p)) : lerp(va, vb, p);
    }
  }
  return keys[keys.length - 1][1];
}
export function spring(t, f = 3, z = 0.4) {   // resposta ao degrau 0->1 (mola amortecida), t em s
  if (t <= 0) return 0;
  const w = 2 * Math.PI * f;
  if (z < 1) { const wd = w * Math.sqrt(1 - z * z); return 1 - Math.exp(-z * w * t) * (Math.cos(wd * t) + (z * w / wd) * Math.sin(wd * t)); }
  return 1 - Math.exp(-w * t) * (1 + w * t);
}
export const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
export const noise1 = x => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return lerp(hash(i), hash(i + 1), u) * 2 - 1; };
export function rng(seed) { let s = (Math.floor(seed * 9301 + 49297) % 233280 + 233280) % 233280 || 1; return () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; }; }

// ------------------------------------------------------------------ dados (palavras, rosto)
export const DATA = {};
export const Wd = i => DATA.words[i].ini;                       // início da palavra i (s)
export const We = i => DATA.words[i].fim;
export function hairC(t) { const q = DATA.hair.q; return q[clamp(Math.round(t * FPS), 0, q.length - 1)] * H; }   // topo do cabelo no quadro do A-roll (px)
export function face(t) {                                       // caixa do rosto no quadro do A-roll (px 1080x1920, sem câmera virtual)
  const q = DATA.face.q[clamp(Math.round(t * FPS), 0, NFRAMES - 1)];
  return { x0: q[0] * W, y0: q[1] * H, x1: q[2] * W, y1: q[3] * H, mx: q[4] * W, my: q[5] * H, ex: q[6] * W, ey: q[7] * H, chin: q[8] * H, top: q[9] * H };
}

// ------------------------------------------------------------------ renderer / alvos
export const renderer = new THREE.WebGLRenderer({ antialias: false, alpha: false, depth: true, stencil: false, powerPreference: 'high-performance' });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.autoClear = false;
renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
renderer.toneMapping = THREE.NoToneMapping;
document.body.appendChild(renderer.domElement);
const gl = renderer.getContext();
try { const ext = gl.getExtension('WEBGL_debug_renderer_info'); window.GPU = ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER); } catch (e) { window.GPU = '?'; }

const RT = (w, h, o = {}) => new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, depthBuffer: false, ...o });
const rtMain = RT(W, H, { samples: 4, depthBuffer: true });
const rtAcc = RT(W, H);
const rtBackA = RT(W / 2, H / 2), rtBackB = RT(W / 2, H / 2), rtSharp = RT(W, H);
export const BACK = { sharp: rtSharp.texture, blur: rtBackA.texture };
const rtOut = new THREE.WebGLRenderTarget(W, H, { type: THREE.UnsignedByteType, format: THREE.RGBAFormat, depthBuffer: false });
const BLOOM_N = 6;
const rtBloom = [];
for (let i = 0; i < BLOOM_N; i++) rtBloom.push(RT(Math.ceil(W / 2 ** (i + 1)), Math.ceil(H / 2 ** (i + 1))));
const rtStreakA = RT(Math.ceil(W / 8), Math.ceil(H / 8)), rtStreakB = RT(Math.ceil(W / 8), Math.ceil(H / 8));
const rtBloomUp = [];
for (let i = 0; i < BLOOM_N - 1; i++) rtBloomUp.push(RT(Math.ceil(W / 2 ** (i + 1)), Math.ceil(H / 2 ** (i + 1))));

// ------------------------------------------------------------------ passes de tela cheia
const fsScene = new THREE.Scene(), fsCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
const fsMesh = new THREE.Mesh(new THREE.PlaneGeometry(2, 2));
fsMesh.frustumCulled = false; fsScene.add(fsMesh);
const VS_FS = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`;
function fsMat(fs, uniforms, blending = THREE.NoBlending) {
  return new THREE.ShaderMaterial({ vertexShader: VS_FS, fragmentShader: fs, uniforms, blending, depthTest: false, depthWrite: false, transparent: blending !== THREE.NoBlending });
}
function fsPass(mat, target, clear = true) {
  fsMesh.material = mat;
  renderer.setRenderTarget(target);
  if (clear) { renderer.setClearColor(0x000000, 0); renderer.clear(true, false, false); }
  renderer.render(fsScene, fsCam);
}
const copyMat = fsMat(`uniform sampler2D tex; varying vec2 vUv; void main(){ gl_FragColor = texture(tex, vUv); }`, { tex: { value: null } });
const accMat = fsMat(`uniform sampler2D tex; uniform float k; varying vec2 vUv; void main(){ gl_FragColor = texture(tex, vUv) * k; }`,
  { tex: { value: null }, k: { value: 1 } }, THREE.AdditiveBlending);
accMat.blending = THREE.CustomBlending; accMat.blendSrc = THREE.OneFactor; accMat.blendDst = THREE.OneFactor; accMat.blendEquation = THREE.AddEquation;
const kawaseMat = fsMat(`uniform sampler2D tex; uniform vec2 px; uniform float o; varying vec2 vUv;
  void main(){ vec4 c = texture(tex, vUv + vec2(-o,-o)*px) + texture(tex, vUv + vec2(o,-o)*px) + texture(tex, vUv + vec2(-o,o)*px) + texture(tex, vUv + vec2(o,o)*px);
  gl_FragColor = c * 0.25; }`, { tex: { value: null }, px: { value: new THREE.Vector2() }, o: { value: 1 } });
const bloomPre = fsMat(`uniform sampler2D tex; uniform float thr; uniform vec2 px; varying vec2 vUv;
  void main(){ vec3 c = vec3(0.0);
    c += texture(tex, vUv + vec2(-0.5,-0.5)*px).rgb; c += texture(tex, vUv + vec2(0.5,-0.5)*px).rgb;
    c += texture(tex, vUv + vec2(-0.5,0.5)*px).rgb; c += texture(tex, vUv + vec2(0.5,0.5)*px).rgb; c *= 0.25;
    float b = max(c.r, max(c.g, c.b)); float k = max(b - thr, 0.0); k = k * k / (k + 0.35);
    gl_FragColor = vec4(c * (k / max(b, 1e-4)), 1.0); }`, { tex: { value: null }, thr: { value: 1.0 }, px: { value: new THREE.Vector2() } });
const bloomDown = fsMat(`uniform sampler2D tex; uniform vec2 px; varying vec2 vUv;
  void main(){ vec3 c = texture(tex, vUv).rgb * 4.0;
    c += texture(tex, vUv + vec2(-1.0,-1.0)*px).rgb + texture(tex, vUv + vec2(1.0,-1.0)*px).rgb + texture(tex, vUv + vec2(-1.0,1.0)*px).rgb + texture(tex, vUv + vec2(1.0,1.0)*px).rgb;
    c += (texture(tex, vUv + vec2(-2.0,0.0)*px).rgb + texture(tex, vUv + vec2(2.0,0.0)*px).rgb + texture(tex, vUv + vec2(0.0,-2.0)*px).rgb + texture(tex, vUv + vec2(0.0,2.0)*px).rgb) * 0.5;
    gl_FragColor = vec4(c / 10.0, 1.0); }`, { tex: { value: null }, px: { value: new THREE.Vector2() } });
const bloomUp = fsMat(`uniform sampler2D tex, base; uniform vec2 px; uniform float w; varying vec2 vUv;
  void main(){ vec3 c = vec3(0.0);
    c += texture(tex, vUv + vec2(-1.0,-1.0)*px).rgb; c += texture(tex, vUv + vec2(0.0,-1.0)*px).rgb * 2.0; c += texture(tex, vUv + vec2(1.0,-1.0)*px).rgb;
    c += texture(tex, vUv + vec2(-1.0,0.0)*px).rgb * 2.0; c += texture(tex, vUv).rgb * 4.0; c += texture(tex, vUv + vec2(1.0,0.0)*px).rgb * 2.0;
    c += texture(tex, vUv + vec2(-1.0,1.0)*px).rgb; c += texture(tex, vUv + vec2(0.0,1.0)*px).rgb * 2.0; c += texture(tex, vUv + vec2(1.0,1.0)*px).rgb;
    gl_FragColor = vec4(c / 16.0 + texture(base, vUv).rgb * w, 1.0); }`,
  { tex: { value: null }, base: { value: null }, px: { value: new THREE.Vector2() }, w: { value: 1 } });
export const POST = { bloom: 0.9, bloomThr: 1.0, ca: 0, vig: 0.22, grain: 0.035, flash: 0, flashCol: new THREE.Color(1, 1, 1), expo: 1, spill: 0.32, streak: 0.35 };
const streakMat = fsMat(`uniform sampler2D tex; uniform vec2 px; uniform float o; varying vec2 vUv;
  void main(){ vec3 c = vec3(0.0); float tw = 0.0; for (int i = -6; i <= 6; i++) { float w = exp(-float(i * i) / 18.0); c += texture(tex, vUv + vec2(float(i) * o * px.x, 0.0)).rgb * w; tw += w; }
  gl_FragColor = vec4(c / tw, 1.0); }`, { tex: { value: null }, px: { value: new THREE.Vector2() }, o: { value: 1 } });
const finalMat = fsMat(`uniform sampler2D acc, bloom, streak; uniform float streakAmt, bloomAmt, caAmt, vigAmt, grainAmt, flashAmt, frame, expo, spill; uniform vec3 flashCol;
  varying vec2 vUv;
  float h12(vec2 p){ vec3 p3 = fract(vec3(p.xyx) * .1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
  vec3 srgb(vec3 c){ c = clamp(c, 0.0, 1.0); return mix(c * 12.92, 1.055 * pow(c, vec3(1.0/2.4)) - 0.055, step(0.0031308, c)); }
  void main(){
    vec2 d = vUv - 0.5; vec3 c;
    if (caAmt > 0.001) { vec2 o = d * caAmt * 0.012; c = vec3(texture(acc, vUv + o).r, texture(acc, vUv).g, texture(acc, vUv - o).b); }
    else c = texture(acc, vUv).rgb;
    c += texture(bloom, vUv).rgb * bloomAmt;
    c += texture(streak, vUv).rgb * vec3(0.55, 0.7, 1.25) * streakAmt;
    c *= expo;
    float m = max(c.r, max(c.g, c.b)); c += vec3(max(m - 1.0, 0.0) * spill);          // núcleo HDR estoura p/ branco
    float v = length(d * vec2(1.0, 0.62)); c *= 1.0 - vigAmt * smoothstep(0.25, 0.75, v);
    vec3 s = srgb(c);
    s = 1.0 - (1.0 - s) * (1.0 - clamp(flashCol * flashAmt, 0.0, 1.0));   // flash em tela no espaço de exibição: 0,1 = 10% (no linear, 0,05 já lavava o preto a 25%)
    float n = h12(gl_FragCoord.xy + frame * 37.17) + h12(gl_FragCoord.yx * 1.31 + frame * 11.3) - 1.0;
    s += n * grainAmt * (0.35 + 0.65 * (1.0 - s));
    gl_FragColor = vec4(clamp(s, 0.0, 1.0), 1.0);
  }`, { acc: { value: rtAcc.texture }, bloom: { value: null }, streak: { value: null }, streakAmt: { value: 0.3 }, bloomAmt: { value: 1 }, caAmt: { value: 0 }, vigAmt: { value: 0.2 }, grainAmt: { value: 0.03 },
  flashAmt: { value: 0 }, flashCol: { value: new THREE.Color(1, 1, 1) }, frame: { value: 0 }, expo: { value: 1 }, spill: { value: 0.3 } });

// ------------------------------------------------------------------ câmera e coordenadas (px de tela, y para baixo)
export const FOV = 30;
export const CAMZ = (H / 2) / Math.tan(THREE.MathUtils.degToRad(FOV / 2));
export const cam = new THREE.PerspectiveCamera(FOV, W / H, 20, CAMZ * 8);
cam.position.set(0, 0, CAMZ);
export const X = x => x - W / 2, Y = y => H / 2 - y;           // px de tela -> mundo (z = 0)
export function place(o, x, y, z = 0) { o.position.set(X(x), Y(y), z); return o; }

// ------------------------------------------------------------------ texturas de quadros (A-roll, recorte, LOG)
class FrameSeq {
  constructor(url, { srgb = true, ahead = 3 } = {}) { this.url = url; this.srgb = srgb; this.ahead = ahead; this.cache = new Map(); }
  load(i) {
    if (this.cache.has(i)) return this.cache.get(i);
    const p = fetch(this.url(i)).then(r => { if (!r.ok) { if (this.optional) return null; throw new Error('404 ' + this.url(i)); } return r.blob(); })
      .then(b => b ? createImageBitmap(b, { imageOrientation: 'flipY', premultiplyAlpha: this.premult ? 'premultiply' : 'none', colorSpaceConversion: 'none' }) : null)
      .then(bmp => {
        if (!bmp) { const t = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); t.needsUpdate = true; t.userData.bmp = { close() {} }; return t; }   // recorte ainda não pronto: sem pessoa
        const tx = new THREE.Texture(bmp);
        tx.flipY = false; tx.colorSpace = this.srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
        tx.generateMipmaps = true; tx.minFilter = THREE.LinearMipmapLinearFilter; tx.magFilter = THREE.LinearFilter;
        tx.wrapS = tx.wrapT = this.premult ? THREE.ClampToEdgeWrapping : THREE.MirroredRepeatWrapping; tx.anisotropy = 8; tx.needsUpdate = true; tx.userData.bmp = bmp;
        return tx;
      });
    this.cache.set(i, p);
    return p;
  }
  async get(i) {
    for (let k = 1; k <= this.ahead; k++) if (i + k < (this.max ?? NFRAMES)) this.load(i + k);   // max: nº de quadros da sequência (vídeos de fundo)
    const tx = await this.load(i);
    for (const [j, p] of this.cache) if (j < i - 1 || j > i + this.ahead + 1) { this.cache.delete(j); p.then(t => { t.dispose(); t.userData.bmp.close(); }); }
    return tx;
  }
}
const pad4 = i => String(i).padStart(4, '0');
export const AROLL = new FrameSeq(i => `/media/aroll/${pad4(i)}.jpg`);
export const MATTE = new FrameSeq(i => `/media/matte_final/${pad4(i)}.png`, { srgb: false });
MATTE.optional = true;
export const LOGSEQ = new FrameSeq(i => `/media/log/${pad4(i)}.jpg`, { ahead: 2 });
export let LOG_RANGE = [-1, -1];

export async function loadTex(url, { srgb = true, mip = true, premult = true } = {}) {
  const b = await fetch(url).then(r => { if (!r.ok) throw new Error('404 ' + url); return r.blob(); });
  const bmp = await createImageBitmap(b, { imageOrientation: 'flipY', premultiplyAlpha: premult ? 'premultiply' : 'none', colorSpaceConversion: 'none' });
  const tx = new THREE.Texture(bmp);
  tx.flipY = false; tx.premultiplyAlpha = false; tx.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  tx.generateMipmaps = mip; tx.minFilter = mip ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; tx.anisotropy = 8; tx.needsUpdate = true;
  tx.userData.w = bmp.width; tx.userData.h = bmp.height;
  return tx;
}

// ------------------------------------------------------------------ material do A-roll (plate) em espaço de tela
export const PLATE = { s: 1, x: 0, y: 0, r: 0, cx: 0.5, cy: 0.5, expo: 1, sat: 1, blur: 0, split: 0, vig: 0, scrim: 0, darkBg: 0, glitch: 0,
  tint: [1, 1, 1], tintAmt: 0, wipe: -1, logOn: 0, bgOnly: 0, hide: 0,
  p3d: 0, ox: 0, oy: 0, dz: 0, zb: 1700, bgBlur: 0, personBlur: 0, bgExpo: 1 };
// fundo limpo (sem a pessoa) p/ câmera 3D: a pessoa vira um plano em z=0 e o quarto uma placa em z=-zb (parallax e foco reais)
export const COMP = { useOrig: false };
export const P3D = { tex: null, black: null, alt: {} };
export async function loadPlateAlt(name, url) { const t = await loadTex(url, { premult: false }); t.wrapS = t.wrapT = THREE.MirroredRepeatWrapping; t.needsUpdate = true; P3D.alt[name] = t; }
export async function loadShots(url) { try { const j = await fetch(url).then(r => r.json()); P3D.shots = j.shots.filter(s => s.M); } catch (e) { P3D.shots = []; } }
function shotM(q) { const s = (P3D.shots || []).find(s => q >= s.q0 && q < s.q1) || (P3D.shots || [])[0]; return s ? s.M : null; }
// quarto do projeto: placa limpa + versões reiluminadas (Muse) + alinhamento por plano (placa.json)
export async function setupRoom() { await Promise.all([loadPlate3D('/media/plate.png'), loadPlateAlt('branco', '/media/relit_branco.png'), loadPlateAlt('azul', '/media/relit_azul.png'), loadShots('/media/placa.json')]); }
export async function loadPlate3D(url) { P3D.tex = await loadTex(url, { premult: false }); P3D.tex.wrapS = P3D.tex.wrapT = THREE.MirroredRepeatWrapping; P3D.tex.needsUpdate = true;
  const t = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); t.needsUpdate = true; P3D.black = t; }
// sequências RGBA renderizadas no Blender (pré-carregadas antes de cada quadro)
export const PRELOAD = [];
// vídeos de fundo (planos gerados por IA a partir da placa): /media/vid/<nome>/0000.jpg… a 24 fps. PLATE_FN devolve bgVid + bgT (s dentro do clipe)
export const VIDS = {}; let curVid = null;
export function addVid(name, n) { const fs = new FrameSeq(i => `/media/vid/${name}/${String(i).padStart(4, '0')}.jpg`, { ahead: 3 }); fs.max = n; VIDS[name] = { fs, n }; }
export class BSeq {
  constructor(dir, { fps = 24, n = 0, start = 0, ext = 'png' } = {}) { this.fs = new FrameSeq(i => `${dir}/${String(i).padStart(4, '0')}.${ext}`, { ahead: 2 }); this.fs.premult = true; this.fs.optional = true; this.fps = fps; this.n = n; this.start = start; this.tex = null; this.active = [-1e9, -1e9]; PRELOAD.push(this); }
  idx(t) { return clamp(Math.floor((t - this.start) * this.fps + 1e-4), 0, this.n - 1); }
  async prep(t) { if (t < this.active[0] - 0.1 || t > this.active[1] + 0.1) return; this.tex = await this.fs.get(this.idx(t)); }
}

const PD16 = `const vec2 PD[16] = vec2[](vec2(-0.613,0.617),vec2(0.170,-0.040),vec2(-0.299,-0.791),vec2(0.645,0.493),vec2(-0.651,0.717),vec2(0.421,0.027),
  vec2(-0.817,-0.271),vec2(-0.705,-0.668),vec2(0.977,-0.108),vec2(0.063,-0.832),vec2(0.159,0.124),vec2(-0.433,-0.205),vec2(0.506,-0.718),vec2(0.032,0.903),
  vec2(0.788,0.444),vec2(-0.372,0.335));`;
const plateFS = `
  uniform sampler2D map, matte, logMap, map2, wrapTex, relP, relA; uniform mat3 pm; uniform float relOn, relMix, bgBlurPx, edgeFix, wrapAmt, pmOn, mix2, mode, expo, sat, blurPx, split, vig, scrim, darkBg, glitch, seed, wipe, logOn, tintAmt, alphaMul;
  uniform vec3 tint; uniform vec4 xf; uniform float rot; uniform vec2 ctr; varying vec2 vUv; ${PD16}
  vec3 S(sampler2D m, vec2 uv){
    if (blurPx < 0.5) return texture(m, uv).rgb;
    float lod = max(0.0, log2(blurPx * 0.6)); vec3 a = vec3(0.0);
    for (int i = 0; i < 16; i++) a += textureLod(m, uv + PD[i] * blurPx * vec2(1.0/1080.0, 1.0/1920.0), lod).rgb;
    return a / 16.0;
  }
  void main(){
    // câmera virtual: escala/rotação em torno de ctr + deslocamento (px)
    vec2 p = (vUv - 0.5) * vec2(1080.0, 1920.0) - xf.yz;
    float c = cos(-rot), s = sin(-rot); p = vec2(c*p.x - s*p.y, s*p.x + c*p.y) / xf.x;
    vec2 uv = p / vec2(1080.0, 1920.0) + ctr;
    if (pmOn > 0.5 && relOn < 0.5) { vec3 r = pm * vec3(uv.x, 1.0 - uv.y, 1.0); uv = vec2(r.x, 1.0 - r.y); }
    if (glitch > 0.001) { float band = floor(uv.y * 26.0 + seed * 7.0); float h = fract(sin(band * 91.7 + seed * 13.1) * 4375.5);
      if (h < glitch * 0.55) uv.x += (fract(h * 37.0) - 0.5) * 0.09 * glitch; }
    vec3 col;
    if (split > 0.05) { vec2 o = vec2(split / 1080.0, 0.0); col = vec3(S(map, uv + o).r, S(map, uv).g, S(map, uv - o).b); }
    else col = S(map, uv);
    if (mix2 > 0.001) col = mix(col, S(map2, uv), mix2);
    if (logOn > 0.5) { vec3 lg = S(logMap, uv); float m = smoothstep(wipe - 0.0015, wipe + 0.0015, vUv.x); col = mix(col, lg, m); }
    float l = dot(col, vec3(0.2126, 0.7152, 0.0722)); col = mix(vec3(l), col, sat); col *= expo;
    col = mix(col, col * tint, tintAmt);
    float mt = texture(matte, uv).r;
    float ms = textureLod(matte, uv, 4.0).r;                               // recorte bem suave (só para luz/desfoque, nunca borda dura)
    if (relOn > 0.5) {
      if (mode < 0.5 && bgBlurPx > 0.5) {                                   // profundidade de campo sem recorte: desfoca o fundo com peso suave
        float lod = max(0.0, log2(bgBlurPx * 0.6)); vec3 bl = vec3(0.0);
        for (int i = 0; i < 16; i++) bl += textureLod(map, uv + PD[i] * bgBlurPx * vec2(1.0/1080.0, 1.0/1920.0), lod).rgb;
        bl /= 16.0; float l2 = dot(bl, vec3(0.2126, 0.7152, 0.0722)); bl = mix(vec3(l2), bl, sat) * expo; bl = mix(bl, bl * tint, tintAmt);
        col = mix(col, bl, clamp(1.0 - ms * 1.6, 0.0, 1.0));
      }
      vec3 r = pm * vec3(uv.x, 1.0 - uv.y, 1.0); vec2 pu = vec2(r.x, 1.0 - r.y);   // reiluminação: razão de baixa frequência placa-reiluminada / placa original
      vec3 ra = textureLod(relA, pu, 4.5).rgb, rp = textureLod(relP, pu, 4.5).rgb;
      float la = dot(ra, vec3(0.2126, 0.7152, 0.0722)), lp = dot(rp, vec3(0.2126, 0.7152, 0.0722));
      float lr = clamp((la + 0.015) / (lp + 0.015), 0.2, 2.6);             // onde a luz nova acende/apaga (só luminância, sem matiz estranho)
      vec3 hue = textureLod(relA, pu, 7.5).rgb; hue /= max(dot(hue, vec3(0.2126, 0.7152, 0.0722)), 1e-4);   // cor dominante da luz nova
      float lc = dot(col, vec3(0.2126, 0.7152, 0.0722));
      float k = relMix * (1.0 - ms * 0.6);
      col = mix(col, lc * mix(vec3(1.0), hue, 0.85), k * 0.85) * mix(1.0, lr, k);
    }
    if (mode > 0.5 && mode < 1.5 && edgeFix > 0.5) {                     // recorte limpo: borda erodida + suave (tira a franja do fundo original)
      float mb = textureLod(matte, uv, 1.6).r; mt = smoothstep(0.50, 0.97, min(mt, mb) * 0.5 + mb * 0.5); }
    if (wrapAmt > 0.001 && mode > 0.5 && mode < 1.5) {                  // light wrap: a luz do fundo (vídeo/placa) invade a borda da pessoa
      float mb = textureLod(matte, uv, 5.0).r; float edge = clamp((1.0 - mb) * 2.2, 0.0, 1.0) * mt;
      vec3 bgc = textureLod(wrapTex, vUv, 6.0).rgb; col = mix(col, col + bgc * 1.4, edge * wrapAmt); }
    col *= mix(1.0 - darkBg, 1.0, relOn > 0.5 ? ms : mt);
    col *= 1.0 - scrim * smoothstep(0.52, 1.0, vUv.y) * mix(1.0, 0.35, mt);
    vec2 d = vUv - 0.5; col *= 1.0 - vig * smoothstep(0.2, 0.8, length(d * vec2(1.0, 0.6)) * 1.4);
    float a = mode > 1.5 ? 1.0 - mt : (mode > 0.5 ? mt : 1.0);
    a *= alphaMul;
    gl_FragColor = vec4(col * a, a);
  }`;
function plateMat(mode) {
  return new THREE.ShaderMaterial({
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`,
    fragmentShader: plateFS, depthTest: false, depthWrite: false, transparent: true,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    uniforms: { map: { value: null }, map2: { value: null }, wrapTex: { value: null }, wrapAmt: { value: 0 }, edgeFix: { value: 0 }, relP: { value: null }, relA: { value: null }, relOn: { value: 0 }, relMix: { value: 0 }, bgBlurPx: { value: 0 }, mix2: { value: 0 }, pm: { value: new THREE.Matrix3() }, pmOn: { value: 0 }, matte: { value: null }, logMap: { value: null }, mode: { value: mode }, expo: { value: 1 }, sat: { value: 1 }, blurPx: { value: 0 },
      split: { value: 0 }, vig: { value: 0 }, scrim: { value: 0 }, darkBg: { value: 0 }, glitch: { value: 0 }, seed: { value: 0 }, wipe: { value: -1 }, logOn: { value: 0 },
      tintAmt: { value: 0 }, tint: { value: new THREE.Color(1, 1, 1) }, alphaMul: { value: 1 }, xf: { value: new THREE.Vector4(1, 0, 0, 0) }, rot: { value: 0 }, ctr: { value: new THREE.Vector2(0.5, 0.5) } },
  });
}
const plateFull = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), plateMat(0)); plateFull.frustumCulled = false; plateFull.renderOrder = -1000;
const platePerson = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), plateMat(1)); platePerson.frustumCulled = false;
export function plateToScreen(px, py) {                        // ponto do quadro do A-roll (px) -> tela (px), com câmera virtual
  const u = px - W * PLATE.cx, v = py - H * PLATE.cy;           // em px (y para baixo)
  const c = Math.cos(PLATE.r), s = Math.sin(PLATE.r);
  const vx = (c * u + s * v) * PLATE.s, vy = (-s * u + c * v) * PLATE.s;    // y para baixo inverte o sentido da rotação
  return [vx + W / 2 + PLATE.x, vy + H / 2 + PLATE.y];
}
export function faceScreen(t) {
  const f = face(t), a = plateToScreen(f.x0, f.top), b = plateToScreen(f.x1, f.chin), m = plateToScreen(f.mx, f.my), e = plateToScreen(f.ex, f.ey);
  return { x0: Math.min(a[0], b[0]), x1: Math.max(a[0], b[0]), top: Math.min(a[1], b[1]), chin: Math.max(a[1], b[1]), mx: m[0], my: m[1], ex: e[0], ey: e[1], cx: (a[0] + b[0]) / 2 };
}

// ------------------------------------------------------------------ material de sprite (letras, imagens, vetores) — alfa pré-multiplicado
const spriteFS = `
  uniform sampler2D map; uniform vec2 texel; uniform float opacity, blur, ca, boost, tintAmt, sweepPos, sweepW, sweepAmt, dissolve, seed, revealOn, clipOn, satur;
  uniform vec3 tint, rnd; uniform vec4 uvRect, clipRect, reveal; uniform vec2 caDir, res; varying vec2 vUv; ${PD16}
  float sdR(vec2 p, vec2 b, float r){ vec2 q = abs(p) - b + r; return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r; }
  vec2 R(vec2 uv){ return mix(uvRect.xy, uvRect.zw, uv); }
  vec4 S(vec2 uv){
    if (blur < 0.35) return texture(map, R(uv));
    float lod = max(0.0, log2(blur * 0.45)); vec4 a = vec4(0.0);
    for (int i = 0; i < 16; i++) a += textureLod(map, R(uv + PD[i] * blur * texel), lod);
    return a / 16.0;
  }
  float h12(vec2 p){ vec3 p3 = fract(vec3(p.xyx) * .1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
  void main(){
    if (clipOn > 0.5) { vec2 fc = vec2(gl_FragCoord.x, res.y - gl_FragCoord.y); if (fc.x < clipRect.x || fc.x > clipRect.z || fc.y < clipRect.y || fc.y > clipRect.w) discard; }
    vec4 c;
    if (ca > 0.05) { vec2 o = caDir * ca * texel; vec4 r = S(vUv + o), g = S(vUv), b = S(vUv - o); c = vec4(r.r, g.g, b.b, max(max(r.a, g.a), b.a)); }
    else c = S(vUv);
    float a = c.a; vec3 rgb = c.rgb / max(a, 1e-4);
    float l = dot(rgb, vec3(0.2126, 0.7152, 0.0722)); rgb = mix(vec3(l), rgb, satur);
    rgb = mix(rgb, tint, tintAmt);
    vec2 sd = normalize(vec2(1.0, 0.35)); float sx = dot(vUv, sd) / (sd.x + sd.y);
    rgb += vec3(sweepAmt * exp(-pow((sx - sweepPos) / max(sweepW, 1e-3), 2.0)));
    rgb *= boost;
    if (revealOn > 0.5) { float sv = dot(vUv - 0.5, reveal.xy) + 0.5; a *= clamp((reveal.z * (1.0 + reveal.w) - sv) / max(reveal.w, 1e-3), 0.0, 1.0); }
    if (dissolve > 0.001) { float n = h12(floor(vUv / texel / 3.0) + seed); a *= smoothstep(dissolve - 0.08, dissolve + 0.08, n); }
    if (rnd.z > 0.0) { vec2 pp = (vUv - 0.5) * rnd.xy; a *= 1.0 - smoothstep(-0.75, 0.75, sdR(pp, rnd.xy * 0.5, rnd.z)); }
    a *= opacity;
    gl_FragColor = vec4(rgb * a, a);
  }`;
const spriteVS = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
export function spriteMat(map, o = {}) {
  const m = new THREE.ShaderMaterial({
    vertexShader: spriteVS, fragmentShader: spriteFS, transparent: true, depthWrite: false, depthTest: o.depthTest ?? false, side: THREE.DoubleSide,
    blending: o.additive ? THREE.CustomBlending : THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: o.additive ? THREE.OneFactor : THREE.OneMinusSrcAlphaFactor,
    uniforms: { map: { value: map }, texel: { value: new THREE.Vector2(1 / 512, 1 / 512) }, opacity: { value: 1 }, blur: { value: 0 }, ca: { value: 0 }, caDir: { value: new THREE.Vector2(1, 0) },
      boost: { value: 1 }, tint: { value: new THREE.Color(1, 1, 1) }, tintAmt: { value: 0 }, sweepPos: { value: -1 }, sweepW: { value: 0.12 }, sweepAmt: { value: 0 },
      dissolve: { value: 0 }, seed: { value: 0 }, revealOn: { value: 0 }, reveal: { value: new THREE.Vector4(1, 0, 1, 0.15) }, clipOn: { value: 0 }, clipRect: { value: new THREE.Vector4(0, 0, W, H) },
      res: { value: new THREE.Vector2(W, H) }, uvRect: { value: new THREE.Vector4(0, 0, 1, 1) }, satur: { value: 1 }, rnd: { value: new THREE.Vector3(0, 0, 0) } },
  });
  return m;
}
const unitPlane = new THREE.PlaneGeometry(1, 1);
export class Sprite extends THREE.Mesh {                       // plano w x h px com spriteMat
  constructor(map, w, h, o = {}) {
    super(unitPlane, spriteMat(map, o));
    this.w = w; this.h = h; this.scale.set(w, h, 1); this.frustumCulled = false;
    const tw = (map && map.userData && map.userData.w) || w, th = (map && map.userData && map.userData.h) || h;
    this.material.uniforms.texel.value.set(1 / tw, 1 / th);
  }
  get u() { return this.material.uniforms; }
  set opacity(v) { this.material.uniforms.opacity.value = v; this.visible = v > 0.002; }
  setSize(w, h) { this.w = w; this.h = h; this.scale.set(w, h, 1); }
}

// ------------------------------------------------------------------ fontes
export async function loadFonts(list) {
  await Promise.all(list.map(async ([fam, url, desc]) => { const f = new FontFace(fam, `url(${url})`, desc || {}); await f.load(); document.fonts.add(f); }));
}
const mcv = new OffscreenCanvas(64, 64), mctx = mcv.getContext('2d');
function fontStr(st, size) { return `${st.italic ? 'italic ' : ''}${st.weight || 400} ${size}px ${st.font.includes(' ') ? `"${st.font}"` : st.font}`; }
function makeFill(ctx, st, x0, w, top, h) {                    // cor ou degradê (em coordenadas da palavra)
  if (!st.grad) return st.color || '#fff';
  const a = (st.grad.angle ?? 90) * Math.PI / 180, cx = x0 + w / 2, cy = top + h / 2, r = Math.abs(Math.cos(a)) * w / 2 + Math.abs(Math.sin(a)) * h / 2;
  const g = ctx.createLinearGradient(cx - Math.cos(a) * r, cy - Math.sin(a) * r, cx + Math.cos(a) * r, cy + Math.sin(a) * r);
  for (const [o, c] of st.grad.stops) g.addColorStop(o, c);
  return g;
}

// ------------------------------------------------------------------ texto letra a letra
// st: {font, weight, size, italic, track (em), color | grad:{angle, stops}, stroke:{w, color}, strokeOnly, shadow:{blur, color, y}, res}
export class Text extends THREE.Group {
  constructor(str, st, o = {}) {
    super();
    this.str = str; this.st = st;
    const RS = st.res ?? 1.6, size = st.size, F = size * RS, track = (st.track || 0) * size;
    mctx.font = fontStr(st, F); mctx.fontKerning = 'normal';
    const fm = mctx.measureText('ÁHgjpq'), A = fm.fontBoundingBoxAscent / RS, D = fm.fontBoundingBoxDescent / RS;
    this.cap = mctx.measureText('H').actualBoundingBoxAscent / RS;
    this.xh = mctx.measureText('x').actualBoundingBoxAscent / RS;
    const chars = [...str];
    const pre = [0]; let acc = '';
    for (let i = 0; i < chars.length; i++) { acc += chars[i]; pre.push(mctx.measureText(acc).width / RS + track * (i + 1)); }
    this.width = pre[chars.length] - track;
    const pad = Math.ceil(size * 0.12 + (st.shadow ? st.shadow.blur * 1.5 + Math.abs(st.shadow.y || 0) : 0) + (st.stroke ? st.stroke.w : 0) + (o.pad || 0));
    this.letters = [];
    const baseY = -this.cap / 2;                                  // centro da altura de maiúscula na origem
    const single = o.single;
    const groups = single ? [[0, chars.length]] : chars.map((c, i) => [i, i + 1]);
    for (const [i0, i1] of groups) {
      const sub = chars.slice(i0, i1).join('');
      if (sub.trim() === '' && !single) { this.letters.push({ ch: sub, mesh: null, x: pre[i0] - this.width / 2, w: pre[i1] - pre[i0] }); continue; }
      const m = mctx.measureText(sub);
      const bl = Math.ceil(m.actualBoundingBoxLeft / RS + 1), br = Math.ceil(m.actualBoundingBoxRight / RS + 1) + (single ? track * (i1 - i0) : 0);
      const Ta = Math.max(A, m.actualBoundingBoxAscent / RS + 3), Tb = Math.max(D, m.actualBoundingBoxDescent / RS + 3);   // acento acima da caixa da fonte
      const cw = bl + br + 2 * pad, ch = Math.ceil(Ta + Tb) + 2 * pad;
      const cv = new OffscreenCanvas(Math.ceil(cw * RS), Math.ceil(ch * RS)), ctx = cv.getContext('2d');
      ctx.scale(RS, RS); ctx.font = fontStr(st, size); ctx.fontKerning = 'normal';
      if (single && track) ctx.letterSpacing = `${track}px`;
      const ox = pad + bl, oy = pad + Ta;                          // origem (caneta) dentro do canvas
      const wordX0 = -pre[i0];                                    // degradê contínuo na palavra inteira
      ctx.fillStyle = makeFill(ctx, st, ox + wordX0, this.width, oy - this.cap, this.cap);
      if (st.shadow) { ctx.shadowColor = st.shadow.color || 'rgba(0,0,0,0.55)'; ctx.shadowBlur = st.shadow.blur * RS; ctx.shadowOffsetY = (st.shadow.y || 0) * RS; }
      if (!st.strokeOnly) ctx.fillText(sub, ox, oy);
      if (st.stroke) { ctx.shadowColor = 'transparent'; ctx.lineJoin = 'round'; ctx.lineWidth = st.stroke.w; ctx.strokeStyle = st.stroke.color || ctx.fillStyle; ctx.strokeText(sub, ox, oy); }
      const tx = new THREE.CanvasTexture(cv);
      tx.colorSpace = THREE.SRGBColorSpace; tx.premultiplyAlpha = true; tx.generateMipmaps = true; tx.minFilter = THREE.LinearMipmapLinearFilter; tx.anisotropy = 8;
      tx.userData.w = cw; tx.userData.h = ch;
      const mesh = new Sprite(tx, cw, ch, o);
      const x = pre[i0] - this.width / 2 - bl - pad + cw / 2, y = baseY + Ta + pad - ch / 2;
      mesh.position.set(x, y, 0);
      mesh.userData.home = new THREE.Vector3(x, y, 0);
      mesh.userData.i = this.letters.length;
      this.add(mesh);
      this.letters.push({ ch: sub, mesh, x: pre[i0] - this.width / 2, w: pre[i1] - pre[i0], cx: (pre[i0] + pre[i1]) / 2 - this.width / 2 });
    }
    this.meshes = this.letters.filter(l => l.mesh).map(l => l.mesh);
    this.height = this.cap;
  }
  each(fn) { this.meshes.forEach((m, i) => fn(m, i, m.material.uniforms)); }
  dispose() { this.each(m => { m.material.uniforms.map.value.dispose(); m.material.dispose(); }); }
}
