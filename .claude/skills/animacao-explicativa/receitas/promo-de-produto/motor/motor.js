// Motor WebGL2 do filme: camadas em 3D, acumulação de subquadros (motion blur real), bloom e pós.
export const W = 1920, H = 1080, FPS = 30;
export const canvas = document.createElement('canvas');
canvas.width = W; canvas.height = H;
document.body.appendChild(canvas);
export const gl = canvas.getContext('webgl2', { antialias: false, alpha: false, depth: false, stencil: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
if (!gl) throw new Error('sem WebGL2');
gl.getExtension('EXT_color_buffer_float');
gl.getExtension('OES_texture_float_linear');
const ANISO = gl.getExtension('EXT_texture_filter_anisotropic');
const dbg = gl.getExtension('WEBGL_debug_renderer_info');
export const GPU = dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : '?';

export const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
export const lerp = (a, b, t) => a + (b - a) * t;
export const prog = (t, a, b) => clamp((t - a) / (b - a));
export const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
export const E = {
  lin: t => t,
  outC: t => 1 - Math.pow(1 - t, 3),
  inC: t => t * t * t,
  ioC: t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2,
  outX: t => t >= 1 ? 1 : 1 - Math.pow(2, -10 * t),
  inX: t => t <= 0 ? 0 : Math.pow(2, 10 * t - 10),
  ioX: t => t <= 0 ? 0 : t >= 1 ? 1 : t < .5 ? Math.pow(2, 20 * t - 10) / 2 : (2 - Math.pow(2, -20 * t + 10)) / 2,
  outB: t => { const c = 1.70158; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); },
};
export function kf(t, keys) {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    const [t1, v1, e] = keys[i], [t0, v0] = keys[i - 1];
    if (t <= t1) { const p = (E[e || 'ioC'])((t - t0) / (t1 - t0)); return Array.isArray(v0) ? v0.map((v, j) => lerp(v, v1[j], p)) : lerp(v0, v1, p); }
  }
  return keys[keys.length - 1][1];
}
export function mola(t, f = 4, z = .45) { if (t <= 0) return 0; const w = 2 * Math.PI * f; const d = Math.exp(-z * w * t); return 1 - d * Math.cos(w * Math.sqrt(1 - z * z) * t); }

const VS = `#version 300 es
in vec2 a; out vec2 vUv;
uniform mat4 uVP, uM; uniform float uCurve;
void main(){ vUv=a; vec3 p=vec3(a.x-.5,a.y-.5,0.);
 vec4 w=uM*vec4(p,1.);
 if(uCurve!=0.){ float th=w.x*uCurve; float r=1./uCurve; w=vec4(r*sin(th),w.y,w.z-r*(1.-cos(th)),1.); }
 gl_Position=uVP*w; }`;
const VSF = `#version 300 es
in vec2 a; out vec2 vUv; void main(){ vUv=a; gl_Position=vec4(a.x*2.-1.,a.y*2.-1.,0.,1.); }`;
const FS_LAYER = `#version 300 es
precision highp float; in vec2 vUv; out vec4 o;
uniform sampler2D uTex, uMask; uniform float uMaskOn; uniform vec4 uMaskR; uniform vec2 uTexSize, uSize, uC0, uC1;
uniform float uPreto,uOp,uRad,uBlur,uSat,uExpo,uSolid,uRip,uRipF,uRipP,uScan,uGl,uGlS,uCA,uBordW,uTime,uGradOn;
uniform vec4 uCol,uCol2,uBord,uRev,uMos;
float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y);}
vec4 samp(vec2 uv){ vec2 u=mix(uC0,uC1,uv);
 if(uBlur<.02) return texture(uTex,u);
 float tx=uBlur*uTexSize.x*(uC1.x-uC0.x)/uSize.x; float lod=max(0.,log2(max(tx,1.))-1.);
 vec4 s=textureLod(uTex,u,lod); float n=1.;
 for(int i=0;i<14;i++){ float a=float(i)*2.399963; float r=sqrt((float(i)+.5)/14.);
  vec2 d=vec2(cos(a),sin(a))*r*uBlur/uSize*(uC1-uC0); s+=textureLod(uTex,u+d,lod); n+=1.; }
 return s/n; }
void main(){ vec2 uv=vUv; vec2 px=uv*uSize;
 if(uRip>0.){ uv.x+=(uRip*sin(uv.y*uRipF+uRipP)+.55*uRip*sin(uv.y*uRipF*2.37-uRipP*1.6))/uSize.x; }
 if(uScan>0.){ float l=floor(px.y/3.); uv.x+=uScan*(h21(vec2(l,uRipP))-.5)/uSize.x; }
 if(uGl>0.){ float b=floor(uv.y*11.+uGlS*3.); float h=h21(vec2(b,floor(uGlS*7.))); if(h>.55) uv.x+=uGl*(h-.77)*4./uSize.x; }
 vec4 c;
 if(uSolid>.5) c=vec4(uCol.rgb,1.);
 else if(uCA>0.){ float d=uCA/uSize.x; vec4 r=samp(uv+vec2(d,0.)),g=samp(uv),b=samp(uv-vec2(d,0.)); c=vec4(r.r,g.g,b.b,max(r.a,max(g.a,b.a))); }
 else c=samp(uv);
 if(uSolid<.5) c.rgb*=uCol.rgb;
 if(uGradOn>0.) { vec3 g=mix(uCol.rgb,uCol2.rgb,vUv.y); if(uSolid>.5) c.rgb=g; else c.rgb=c.rgb/max(uCol.rgb,vec3(.001))*g; }
 if(uSat!=1.){ float l=dot(c.rgb,vec3(.3,.59,.11)); c.rgb=mix(vec3(l)*c.a,c.rgb,uSat); }
 c.rgb*=uExpo;
 if(uPreto>0.) c.rgb=max(c.rgb-uPreto*c.a,vec3(0.))/(1.-uPreto);
 float a=1.;
 if(uRad>0.){ vec2 q=abs(px-uSize*.5)-uSize*.5+uRad; float d=length(max(q,0.))+min(max(q.x,q.y),0.)-uRad; a=clamp(.5-d,0.,1.);
  if(uBordW>0.){ float e=clamp(1.-abs(d+uBordW*.5)/uBordW,0.,1.); c.rgb=mix(c.rgb,uBord.rgb*max(c.a,uBord.a),e*uBord.a); c.a=max(c.a,e*uBord.a);} }
 if(uRev.w>0.){ float x=vUv.x; a*=smoothstep(uRev.x-uRev.z,uRev.x,x)*(1.-smoothstep(uRev.y,uRev.y+uRev.z,x)); }
 if(uMos.x>0.){ vec2 cell=floor(px/uMos.x); float h=h21(cell+uMos.w); float f=cell.x*uMos.x/uSize.x; float lim=uMos.y*(1.+uMos.z)-f*uMos.z; float v=step(h,lim*1.0); a*=v;
  float borda=step(h,lim)*(1.-step(h,lim-.18)); c.rgb=mix(c.rgb,vec3(.42,.71,.95)*(.6+h),borda*.85*(1.-step(1.,uMos.y))); }
 if(uMaskOn>.5) a*=texture(uMask,uMaskR.xy+vUv*uMaskR.zw).a;
 o=c*a*uOp; }`;
const FS_BG = `#version 300 es
precision highp float; in vec2 vUv; out vec4 o;
uniform float uT,uHalf,uBri; uniform vec2 uRes; uniform vec3 uBase,uGlow;
float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){ float v=0.,a=.5; for(int i=0;i<4;i++){v+=a*n(p);p=p*2.03+7.1;a*=.5;} return v;}
void main(){ vec2 p=(vUv-.5)*vec2(uRes.x/uRes.y,1.);
 float w=fbm(p*.75+vec2(uT*.035,-uT*.022));
 float cc=smoothstep(.16,.92,length(p*vec2(.70,1.12)));
 float m=clamp(cc*.74+(w-.44)*2.1,0.,1.); m=m*m*(3.-2.*m);
 vec3 c=mix(uBase,uGlow,m*uBri);
 vec2 fc=gl_FragCoord.xy; float s=sin(.785),k=cos(.785); vec2 q=mat2(k,-s,s,k)*fc/9.5; vec2 f=fract(q)-.5;
 float r=.62*sqrt(clamp(m,0.,1.)); float d=smoothstep(r,r-.14,length(f));
 c*=mix(1.,.5+.95*d,smoothstep(.16,.62,m)*uHalf);
 o=vec4(c,1.); }`;
const FS_RING = `#version 300 es
precision highp float; in vec2 vUv; out vec4 o;
uniform vec2 uRes,uC; uniform float uR,uWd,uAmt,uCell; uniform vec3 uCor;
void main(){ vec2 fc=vUv*uRes; float r=length(fc-uC);
 float I=exp(-pow((r-uR)/uWd,2.))*uAmt;
 float s=sin(.785),k=cos(.785); vec2 q=mat2(k,-s,s,k)*fc/uCell; vec2 f=fract(q)-.5;
 float rad=.72*sqrt(clamp(I,0.,1.)); float d=smoothstep(rad,rad-.2,length(f));
 vec3 c=uCor*d*min(I*1.6,1.6)+uCor*.22*I*I; o=vec4(c,0.); }`;
const FS_COPY = `#version 300 es
precision highp float; in vec2 vUv; out vec4 o; uniform sampler2D t; uniform float g; void main(){ o=texture(t,vUv)*g; }`;
const FS_RAD = `#version 300 es
precision highp float; in vec2 vUv; out vec4 o; uniform sampler2D t; uniform float uS,uCA; uniform vec2 uC;
void main(){ vec2 d=vUv-uC; vec3 c=vec3(0.); const int N=26;
 for(int i=0;i<N;i++){ float f=float(i)/float(N-1)-.5;
  c.r+=texture(t,uC+d*(1.+uS*f*(1.+.16)+uCA*1.)).r;
  c.g+=texture(t,uC+d*(1.+uS*f)).g;
  c.b+=texture(t,uC+d*(1.+uS*f*(1.-.16)-uCA*1.)).b; }
 o=vec4(c/float(N),1.); }`;
const FS_DOWN = `#version 300 es
precision highp float; in vec2 vUv; out vec4 o; uniform sampler2D t; uniform vec2 px; uniform float thr;
void main(){ vec3 c=vec3(0.); vec2 d=px;
 c+=texture(t,vUv+d*vec2(-1,-1)).rgb+texture(t,vUv+d*vec2(1,-1)).rgb+texture(t,vUv+d*vec2(-1,1)).rgb+texture(t,vUv+d*vec2(1,1)).rgb; c*=.25;
 if(thr>0.){ float l=max(c.r,max(c.g,c.b)); float k=smoothstep(thr-.25,thr+.25,l); c*=k; }
 o=vec4(c,1.); }`;
const FS_UP = `#version 300 es
precision highp float; in vec2 vUv; out vec4 o; uniform sampler2D t; uniform vec2 px;
void main(){ vec3 c=vec3(0.); vec2 d=px*1.2;
 c+=texture(t,vUv+d*vec2(-1,-1)).rgb+texture(t,vUv+d*vec2(1,-1)).rgb+texture(t,vUv+d*vec2(-1,1)).rgb+texture(t,vUv+d*vec2(1,1)).rgb;
 c+=2.*(texture(t,vUv+d*vec2(-1,0)).rgb+texture(t,vUv+d*vec2(1,0)).rgb+texture(t,vUv+d*vec2(0,-1)).rgb+texture(t,vUv+d*vec2(0,1)).rgb);
 c+=4.*texture(t,vUv).rgb; o=vec4(c/16.,1.); }`;
const FS_FINAL = `#version 300 es
precision highp float; in vec2 vUv; out vec4 o; uniform sampler2D t,b;
uniform float uBloom,uFlash,uFade,uVig,uGrain,uT; uniform vec3 uBloomTint;
float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
void main(){ vec3 c=texture(t,vUv).rgb; vec3 bl=texture(b,vUv).rgb*uBloomTint; c+=bl*uBloom;
 c+=vec3(uFlash);
 vec2 p=vUv-.5; float v=1.-uVig*smoothstep(.3,.92,length(p*vec2(1.05,1.)));
 c*=v;
 c=mix(c,1.-exp(-(c-.72)*2.6)*.28,step(.72,c));
 c*=uFade;
 float g=h(vUv*vec2(1920.,1080.)+uT*37.3)+h(vUv*vec2(1080.,1920.)-uT*11.7)-1.;
 c+=g*uGrain*(.55+.45*(1.-dot(c,vec3(.33))));
 c+=(h(vUv*913.+uT)-.5)/255.;
 o=vec4(clamp(c,0.,1.),1.); }`;

function prog2(vs, fs) {
  const p = gl.createProgram();
  for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
    const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o);
    if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error('shader: ' + gl.getShaderInfoLog(o));
    gl.attachShader(p, o);
  }
  gl.bindAttribLocation(p, 0, 'a'); gl.linkProgram(p);
  if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error('link: ' + gl.getProgramInfoLog(p));
  const u = {}; const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
  for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(p, i); u[a.name] = gl.getUniformLocation(p, a.name); }
  return { p, u };
}
const P = { layer: prog2(VS, FS_LAYER), bg: prog2(VSF, FS_BG), ring: prog2(VSF, FS_RING), copy: prog2(VSF, FS_COPY), rad: prog2(VSF, FS_RAD), down: prog2(VSF, FS_DOWN), up: prog2(VSF, FS_UP), fin: prog2(VSF, FS_FINAL) };

function malha(nx) {
  const v = []; for (let i = 0; i < nx; i++) { const a = i / nx, b = (i + 1) / nx; v.push(a, 0, b, 0, a, 1, a, 1, b, 0, b, 1); }
  const vao = gl.createVertexArray(); gl.bindVertexArray(vao);
  const bo = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, bo); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(v), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  return { vao, n: v.length / 2 };
}
const Q1 = malha(1), Q40 = malha(40);

function rt(w, h, f = gl.RGBA16F) {
  const tx = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tx);
  gl.texStorage2D(gl.TEXTURE_2D, 1, f, w, h);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  const fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, tx, 0);
  if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) throw new Error('fbo');
  return { tx, fb, w, h };
}
const rtScene = rt(W, H), rtAcc = rt(W, H, gl.RGBA32F), rtRad = rt(W, H);
const BL = []; { let w = W >> 1, h = H >> 1; for (let i = 0; i < 6; i++) { BL.push(rt(w, h)); w = Math.max(2, w >> 1); h = Math.max(2, h >> 1); } }

function bindT(unit, tex) { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, tex); }
function full(p, target, set) {
  gl.bindFramebuffer(gl.FRAMEBUFFER, target ? target.fb : null);
  gl.viewport(0, 0, target ? target.w : W, target ? target.h : H);
  gl.useProgram(p.p); set && set(p.u);
  gl.bindVertexArray(Q1.vao); gl.drawArrays(gl.TRIANGLES, 0, Q1.n);
}

const M = {
  id: () => [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1],
  mul(a, b) { const o = new Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) o[c * 4 + r] = a[r] * b[c * 4] + a[r + 4] * b[c * 4 + 1] + a[r + 8] * b[c * 4 + 2] + a[r + 12] * b[c * 4 + 3]; return o; },
  tr: (x, y, z) => [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1],
  sc: (x, y, z) => [x, 0, 0, 0, 0, y, 0, 0, 0, 0, z, 0, 0, 0, 0, 1],
  rx(a) { const c = Math.cos(a), s = Math.sin(a); return [1, 0, 0, 0, 0, c, s, 0, 0, -s, c, 0, 0, 0, 0, 1]; },
  ry(a) { const c = Math.cos(a), s = Math.sin(a); return [c, 0, -s, 0, 0, 1, 0, 0, s, 0, c, 0, 0, 0, 0, 1]; },
  rz(a) { const c = Math.cos(a), s = Math.sin(a); return [c, s, 0, 0, -s, c, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]; },
  persp(fov, asp, n, f) { const t = 1 / Math.tan(fov / 2); return [t / asp, 0, 0, 0, 0, t, 0, 0, 0, 0, (f + n) / (n - f), -1, 0, 0, 2 * f * n / (n - f), 0]; },
};
const FOV = 30 * Math.PI / 180;
export const CAMD = (H / 2) / Math.tan(FOV / 2);
const PERSP = M.persp(FOV, W / H, 10, CAMD * 40);
let VP = M.id(), jx = 0, jy = 0;
const flip = M.sc(1, -1, 1);
export function camera(c = {}) {
  const { x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0 } = c;
  let v = M.tr(0, 0, -CAMD);
  v = M.mul(v, M.rz(rz)); v = M.mul(v, M.rx(rx)); v = M.mul(v, M.ry(ry)); v = M.mul(v, M.tr(-x, y, z));
  const j = M.tr(jx * 2 / W, -jy * 2 / H, 0);
  VP = M.mul(j, M.mul(PERSP, M.mul(v, flip)));
}

const white = (() => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([255, 255, 255, 255])); return t; })();
function texFrom(src, w, h, mips = true) {
  const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
  gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, src);
  gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
  if (mips) gl.generateMipmap(gl.TEXTURE_2D);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, mips ? gl.LINEAR_MIPMAP_LINEAR : gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
  if (ANISO) gl.texParameterf(gl.TEXTURE_2D, ANISO.TEXTURE_MAX_ANISOTROPY_EXT, 16);
  return { tex: t, w, h };
}
export const IMG = {};
window.PROVISORIAS = [];
function provisoria(nome) {
  window.PROVISORIAS.push(nome);
  const c = document.createElement('canvas'); c.width = 480; c.height = 320; const x = c.getContext('2d');
  x.fillStyle = '#16233f'; x.fillRect(0, 0, 480, 320); x.strokeStyle = '#3d6fd0'; x.lineWidth = 4; x.strokeRect(8, 8, 464, 304);
  x.fillStyle = '#cfe0ff'; x.font = '600 30px sans-serif'; x.textAlign = 'center'; x.fillText(nome, 240, 170);
  return texFrom(c, 480, 320);
}
export async function loadImg(nome, url) {
  const im = new Image(); im.src = url; try { await im.decode(); } catch (e) { IMG[nome] = provisoria(nome); return IMG[nome]; }
  IMG[nome] = texFrom(im, im.naturalWidth, im.naturalHeight);
  return IMG[nome];
}
export async function loadSvg(nome, url, larg, ajuste) {
  const resp = await fetch(url); if (!resp.ok) { IMG[nome] = provisoria(nome); return IMG[nome]; }
  let txt = await resp.text();
  if (ajuste) txt = ajuste(txt);
  const b = new Blob([txt], { type: 'image/svg+xml' }); const u = URL.createObjectURL(b);
  const im = new Image(); im.src = u; try { await im.decode(); } catch (e) { throw new Error('svg ' + url + ' ' + e.message + ' ' + txt.slice(0,120)); }
  const r = (im.naturalHeight || 1) / (im.naturalWidth || 1), c = document.createElement('canvas');
  c.width = larg; c.height = Math.round(larg * r); c.getContext('2d').drawImage(im, 0, 0, c.width, c.height);
  IMG[nome] = texFrom(c, c.width, c.height); return IMG[nome];
}
// Clipe de vídeo: pasta com 000001.jpg, 000002.jpg... Cada textura entra no quadro em que é usada e sai logo depois.
const CLIPES = new Map();
export function registraClipe(nome, pasta, total, fps = 30) { CLIPES.set(nome, { pasta, total, fps, tex: new Map() }); }
export async function preparaClipes(pedidos) {
  const manter = new Set();
  await Promise.all(pedidos.map(async ([nome, i]) => {
    const c = CLIPES.get(nome); if (!c) { provisoria(nome); return; }
    const k = Math.max(0, Math.min(c.total - 1, i)); manter.add(nome + '/' + k);
    if (c.tex.has(k)) return;
    const im = new Image(); im.src = `${c.pasta}/${String(k + 1).padStart(6, '0')}.jpg`;
    try { await im.decode(); c.tex.set(k, texFrom(im, im.naturalWidth, im.naturalHeight, false)); } catch { c.tex.set(k, provisoria(nome)); }
  }));
  for (const [nome, c] of CLIPES) for (const [k, t] of c.tex) if (!manter.has(nome + '/' + k)) { gl.deleteTexture(t.tex); c.tex.delete(k); }
}
export function quadroClipe(nome, i) { const c = CLIPES.get(nome), k = Math.max(0, Math.min(c.total - 1, i)); return c.tex.get(k); }
export const clipeInfo = nome => CLIPES.get(nome);
export function texCanvas(c) { return texFrom(c, c.width, c.height); }
export function atualiza(t, c) { gl.bindTexture(gl.TEXTURE_2D, t.tex); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, c); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.generateMipmap(gl.TEXTURE_2D); }

const cacheT = new Map();
export function txt(str, st = {}) {
  const k = JSON.stringify([str, st]); let r = cacheT.get(k); if (r) return r;
  const { fonte = 'Inter Tight', peso = 600, tam = 96, trk = -.035, it = false, cor = '#fff', pad = .5, skew = 0, esc = 2, larg = 1 } = st;
  const px = tam * esc, f = `${it ? 'italic ' : ''}${peso} ${px}px "${fonte}"`;
  const c = document.createElement('canvas'), x = c.getContext('2d');
  x.font = f; x.letterSpacing = (trk * px) + 'px'; x.fontKerning = 'normal';
  const m = x.measureText(str);
  const asc = m.fontBoundingBoxAscent ?? px * .9, desc = m.fontBoundingBoxDescent ?? px * .25;
  const pp = pad * px, wReal = m.width * larg, skewX = Math.abs(skew) * (asc + desc);
  c.width = Math.ceil(wReal + skewX + pp * 2); c.height = Math.ceil(asc + desc + pp * 2);
  x.font = f; x.letterSpacing = (trk * px) + 'px'; x.fontKerning = 'normal'; x.fillStyle = cor; x.textBaseline = 'alphabetic';
  x.setTransform(larg, 0, skew, 1, pp + (skew < 0 ? skewX : 0), pp + asc);
  x.fillText(str, 0, 0);
  r = { ...texFrom(c, c.width, c.height), lw: c.width / esc, lh: c.height / esc, adv: m.width * larg / esc, cx: 0 };
  cacheT.set(k, r); return r;
}
export function canvasTex(chave, w, h, desenha) {
  let r = cacheT.get(chave); if (r) return r;
  const c = document.createElement('canvas'); c.width = w; c.height = h; desenha(c.getContext('2d'), w, h);
  r = texFrom(c, w, h); cacheT.set(chave, r); return r;
}

let TIME = 0;
export function bg(o = {}) {
  gl.disable(gl.BLEND);
  full(P.bg, rtAtual, u => {
    gl.uniform1f(u.uT, o.t ?? TIME); gl.uniform1f(u.uHalf, o.half ?? 1); gl.uniform1f(u.uBri, o.bri ?? 1); gl.uniform2f(u.uRes, W, H);
    const b = o.base ?? [.012, .016, .032], g = o.glow ?? [.125, .30, .47]; gl.uniform3f(u.uBase, ...b); gl.uniform3f(u.uGlow, ...g);
  });
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
}
export function preto(c = [0, 0, 0]) { gl.bindFramebuffer(gl.FRAMEBUFFER, rtAtual.fb); gl.clearColor(c[0], c[1], c[2], 1); gl.clear(gl.COLOR_BUFFER_BIT); }
export function anel(o) {
  gl.blendFunc(gl.ONE, gl.ONE);
  full(P.ring, rtAtual, u => { gl.uniform2f(u.uRes, W, H); gl.uniform2f(u.uC, (o.cx ?? 0) + W / 2, H / 2 - (o.cy ?? 0)); gl.uniform1f(u.uR, o.r); gl.uniform1f(u.uWd, o.w); gl.uniform1f(u.uAmt, o.amt ?? 1); gl.uniform1f(u.uCell, o.cell ?? 13); gl.uniform3f(u.uCor, ...(o.cor ?? [.62, .92, 1.])); });
  gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
}
const DEF = { x: 0, y: 0, z: 0, rx: 0, ry: 0, rz: 0, op: 1, blur: 0, sat: 1, expo: 1, rad: 0, cor: [1, 1, 1], add: false, curve: 0 };
export function quad(t, o = {}) {
  const a = { ...DEF, ...o };
  const w = a.w ?? (t ? (t.lw ?? t.w) : 100) * (a.s ?? 1), h = a.h ?? (t ? (t.lh ?? t.h) : 100) * (a.s ?? 1);
  if (a.op <= 0.002) return;
  const p = P.layer, u = p.u;
  gl.bindFramebuffer(gl.FRAMEBUFFER, rtAtual.fb); gl.viewport(0, 0, W, H); gl.useProgram(p.p);
  gl.uniformMatrix4fv(u.uVP, false, VP);
  let m = M.tr(a.x, a.y, a.z); m = M.mul(m, M.rz(a.rz)); m = M.mul(m, M.ry(a.ry)); m = M.mul(m, M.rx(a.rx)); m = M.mul(m, M.sc(w, h, 1));
  gl.uniformMatrix4fv(u.uM, false, m); gl.uniform1f(u.uCurve, a.curve);
  if (a.mask) { bindT(2, a.mask.tex); gl.uniform1i(u.uMask, 2); gl.uniform1f(u.uMaskOn, 1); gl.uniform4f(u.uMaskR, ...a.maskR); } else gl.uniform1f(u.uMaskOn, 0);
  bindT(0, t ? t.tex : white); gl.uniform1i(u.uTex, 0);
  gl.uniform2f(u.uTexSize, t ? t.w : 1, t ? t.h : 1); gl.uniform2f(u.uSize, w, h);
  const c0 = a.c0 ?? [0, 0], c1 = a.c1 ?? [1, 1]; gl.uniform2f(u.uC0, ...c0); gl.uniform2f(u.uC1, ...c1);
  gl.uniform1f(u.uPreto, a.preto ?? 0); gl.uniform1f(u.uOp, a.op); gl.uniform1f(u.uRad, a.rad); gl.uniform1f(u.uBlur, a.blur); gl.uniform1f(u.uSat, a.sat); gl.uniform1f(u.uExpo, a.expo); gl.uniform1f(u.uSolid, t ? 0 : 1);
  gl.uniform1f(u.uRip, a.rip ?? 0); gl.uniform1f(u.uRipF, a.ripF ?? 40); gl.uniform1f(u.uRipP, a.ripP ?? 0); gl.uniform1f(u.uScan, a.scan ?? 0);
  gl.uniform1f(u.uGl, a.gl ?? 0); gl.uniform1f(u.uGlS, a.glS ?? 0); gl.uniform1f(u.uCA, a.ca ?? 0); gl.uniform1f(u.uBordW, a.bordW ?? 0); gl.uniform1f(u.uTime, TIME);
  gl.uniform1f(u.uGradOn, a.cor2 ? 1 : 0);
  gl.uniform4f(u.uCol, a.cor[0], a.cor[1], a.cor[2], 1); const c2 = a.cor2 ?? a.cor; gl.uniform4f(u.uCol2, c2[0], c2[1], c2[2], 1);
  const b = a.bord ?? [1, 1, 1, 1]; gl.uniform4f(u.uBord, b[0], b[1], b[2], b[3]);
  const r = a.rev; gl.uniform4f(u.uRev, r ? r[0] : 0, r ? r[1] : 1, r ? (r[2] ?? .02) : .02, r ? 1 : 0);
  const mo = a.mos; gl.uniform4f(u.uMos, mo ? mo[0] : 0, mo ? mo[1] : 0, mo ? (mo[2] ?? .6) : 0, mo ? (mo[3] ?? 0) : 0);
  gl.blendFunc(gl.ONE, a.add ? gl.ONE : gl.ONE_MINUS_SRC_ALPHA);
  const q = a.curve ? Q40 : Q1; gl.bindVertexArray(q.vao); gl.drawArrays(gl.TRIANGLES, 0, q.n);
  gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
}
export function brilho(t, o, g = {}) {
  quad(t, { ...o, blur: g.blur ?? 34, cor: g.cor ?? [.26, .62, 1], add: true, op: (o.op ?? 1) * (g.amt ?? 1), expo: g.expo ?? 1.6 });
}

let rtAtual = rtScene;
const pix = new Uint8Array(W * H * 4);
export function renderiza(t, desenha, postAt, S = 12, shutter = .5) {
  gl.bindFramebuffer(gl.FRAMEBUFFER, rtAcc.fb); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
  gl.enable(gl.BLEND);
  for (let i = 0; i < S; i++) {
    const f = (i + hash(i * 7.3 + t * 3.1)) / S, ts = t + (f - .5) * shutter / FPS;
    jx = hash(i * 1.7) - .5; jy = hash(i * 3.1 + 2.) - .5; TIME = ts;
    rtAtual = rtScene; gl.bindFramebuffer(gl.FRAMEBUFFER, rtScene.fb); gl.viewport(0, 0, W, H); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT);
    gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    camera({});
    desenha(ts);
    gl.blendFunc(gl.ONE, gl.ONE); bindT(0, rtScene.tx);
    full(P.copy, rtAcc, u => { gl.uniform1i(u.t, 0); gl.uniform1f(u.g, 1 / S); });
  }
  gl.disable(gl.BLEND);
  const p = { radial: 0, ca: 0, cx: .5, cy: .5, bloom: .5, thr: .78, tint: [.8, .92, 1.1], flash: 0, fade: 1, vig: .34, grain: .022, ...postAt(t) };
  let base = rtAcc;
  if (p.radial > 0 || p.ca > 0) { bindT(0, rtAcc.tx); full(P.rad, rtRad, u => { gl.uniform1i(u.t, 0); gl.uniform1f(u.uS, p.radial); gl.uniform1f(u.uCA, p.ca); gl.uniform2f(u.uC, p.cx, p.cy); }); base = rtRad; }
  let src = base;
  BL.forEach((d, i) => { bindT(0, src.tx); full(P.down, d, u => { gl.uniform1i(u.t, 0); gl.uniform2f(u.px, .5 / src.w, .5 / src.h); gl.uniform1f(u.thr, i === 0 ? p.thr : 0); }); src = d; });
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
  for (let i = BL.length - 1; i > 0; i--) { const a = BL[i], d = BL[i - 1]; bindT(0, a.tx); full(P.up, d, u => { gl.uniform1i(u.t, 0); gl.uniform2f(u.px, 1 / a.w, 1 / a.h); }); }
  gl.disable(gl.BLEND);
  bindT(0, base.tx); bindT(1, BL[0].tx);
  full(P.fin, null, u => { gl.uniform1i(u.t, 0); gl.uniform1i(u.b, 1); gl.uniform1f(u.uBloom, p.bloom); gl.uniform3f(u.uBloomTint, ...p.tint); gl.uniform1f(u.uFlash, p.flash); gl.uniform1f(u.uFade, p.fade); gl.uniform1f(u.uVig, p.vig); gl.uniform1f(u.uGrain, p.grain); gl.uniform1f(u.uT, t); });
}
export function pixels() { gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.readPixels(0, 0, W, H, gl.RGBA, gl.UNSIGNED_BYTE, pix); return pix; }
