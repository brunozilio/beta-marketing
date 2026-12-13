// demo-motion / STYLE FRAMES V3 — helpers (base: styleframes/gerar.jsx + part-c/lib.jsx)
// Paleta estrita: preto #000, branco #FFF e UM destaque (dourado quente GOLD).
var ROOT = (typeof SKILL != "undefined" ? SKILL : (function () { throw new Error("SKILL não definido: monte pelo engine/build.sh (o prep.py escreve var SKILL)"); })()) + "/";  // assets live in <skill>/assets/3d
var Z = ROOT + "styleframes/work/seq_rgba/";  // Z não é usado pelo engine
var W = 1920, H = 1080, FPS = (typeof SPEC_FPS != "undefined" ? SPEC_FPS : 60), DUR = 2, TR = 1.0;
var CAMZ = 1600, M = 120;
var GOLD = "#E2A63E", GOLD_HI = "#F7D592", GOLD_DEEP = "#8F6220";
var INK = "#0A0A0B", BLACK = "#000000", WHITE = "#FFFFFF";
var THEME = "dark";
// palette defaults = original black/gold demo; palette.jsx (loaded after part_lib.jsx) overrides PAL + GOLD*
var PAL = { litLo: "#9B9B9B", litMid: "#E4E4E4", litHi: "#FFFFFF", inkGrad: [[0, "#000000"], [0.6, "#141416"], [1, "#2A2A2D"]], inkText: INK, lightBg: "#FFFFFF", lightEdge: "#F2F1EE", darkBg: "#000000" };

var LIB = [
  "function cl(x){return x<0?0:(x>1?1:x);}",
  "function bz(x1,y1,x2,y2,p){if(p<=0)return 0;if(p>=1)return 1;var lo=0,hi=1,t=p;for(var i=0;i<22;i++){t=(lo+hi)/2;var x=3*x1*t*(1-t)*(1-t)+3*x2*t*t*(1-t)+t*t*t;if(x<p)lo=t;else hi=t;}return 3*y1*t*(1-t)*(1-t)+3*y2*t*t*(1-t)+t*t*t;}",
  "function E(k,p){p=cl(p);if(k=='saas')return bz(.86,0,.07,1,p);if(k=='out')return bz(.1,0,0,1,p);if(k=='io')return bz(.45,0,.55,1,p);if(k=='in')return bz(.7,0,1,1,p);return p;}",
  ""
].join("\n");

// ---------- utilitários ----------
var C, seed = 11, QCL = [], CAMP = null;
function rnd() { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; }
function P(l, p) {
  var s = p.split("/");
  for (var i = 0; i < s.length; i++) {
    var k = s[i];
    if (k.charAt(0) == "#") k = parseInt(k.substring(1), 10);
    var n = l.property(k);
    if (!n) throw new Error("sem propriedade '" + p + "' em " + l.name);
    l = n;
  }
  return l;
}
function setp(L, path, v) { app.run("prop.set", { comp: C.id, layer: L.__id, path: path, value: v }); }
function setu(L, prop, v) { app.run("prop.set", { comp: C.id, layer: L.__id, prop: prop.__uid, value: v }); }
function exl(L, path, code) { P(L, path).expression = LIB + code; }
function hex(h) { return [parseInt(h.substring(1, 3), 16) / 255, parseInt(h.substring(3, 5), 16) / 255, parseInt(h.substring(5, 7), 16) / 255]; }
function hexa(h) { return hex(h).concat([1]); }
function fx(L, name, vals) {
  L.property("ADBE Effect Parade").addProperty(name);
  var k = L.property("ADBE Effect Parade").numProperties;
  for (var key in vals) setp(L, "effects/#" + k + "/" + key, vals[key]);
  return k;
}
function style(L, name, vals) {
  app.run("layer.style.add", { comp: C.id, style: name, layers: [L.__id] });
  for (var key in vals) setp(L, "layerStyles/" + name + "/" + key, vals[key]);
}
function xf(L, o) {
  if (o.pos) P(L, "transform/position").setValue(o.pos);
  if (o.scale !== undefined) P(L, "transform/scale").setValue(o.scale);
  if (o.rx) P(L, "transform/rotationX").setValue(o.rx);
  if (o.ry) P(L, "transform/rotationY").setValue(o.ry);
  if (o.rz) P(L, "transform/rotation").setValue(o.rz);
  if (o.op !== undefined) P(L, "transform/opacity").setValue(o.op);
}

// ---------- formas ----------
function shapeLayer(name, threeD) {
  var L = C.layers.addShape();
  L.name = name;
  if (threeD) L.threeDLayer = true;
  L.motionBlur = true;
  return L;
}
function grp(container) { return container.addProperty("ADBE Vector Group"); }
function root(L) { return L.property("ADBE Root Vectors Group"); }
function kids(g) { return g.property("ADBE Vectors Group"); }
function rect(gc, w, h, r, pos) {
  var s = gc.addProperty("ADBE Vector Shape - Rect");
  s.property("ADBE Vector Rect Size").setValue([w, h]);
  s.property("ADBE Vector Rect").setValue(r || 0);
  if (pos) s.property("ADBE Vector Rect Position").setValue(pos);
  return s;
}
function ell(gc, w, h, pos) {
  var s = gc.addProperty("ADBE Vector Shape - Ellipse");
  s.property("ADBE Vector Ellipse Size").setValue([w, h === undefined ? w : h]);
  if (pos) s.property("ADBE Vector Ellipse Position").setValue(pos);
  return s;
}
function path(gc, verts, closed) {
  var s = gc.addProperty("ADBE Vector Shape - Group");
  var sh = new Shape(); sh.vertices = verts; sh.closed = closed !== false;
  s.property("ADBE Vector Shape").setValue(sh);
  return s;
}
function fill(gc, col, op) {
  var f = gc.addProperty("ADBE Vector Graphic - Fill");
  f.property("ADBE Vector Fill Color").setValue(typeof col == "string" ? hex(col) : col);
  if (op !== undefined) f.property("ADBE Vector Fill Opacity").setValue(op);
  return f;
}
function stroke(gc, col, w, op) {
  var s = gc.addProperty("ADBE Vector Graphic - Stroke");
  s.property("ADBE Vector Stroke Color").setValue(typeof col == "string" ? hex(col) : col);
  s.property("ADBE Vector Stroke Width").setValue(w);
  if (op !== undefined) s.property("ADBE Vector Stroke Opacity").setValue(op);
  try { s.property("ADBE Vector Stroke Line Cap").setValue(2); } catch (e) {}
  return s;
}
function gradv(o) {
  var cs = [];
  for (var i = 0; i < o.colors.length; i++) {
    var c = o.colors[i][1];
    var rgb = typeof c == "string" ? hex(c) : c;
    cs.push([o.colors[i][0], [rgb[0], rgb[1], rgb[2], 1]]);
  }
  return { colors: cs, opacities: o.opac || [[0, 1], [1, 1]] };
}
function gfill(L, gc, o) {
  var f = gc.addProperty("ADBE Vector Graphic - G-Fill");
  f.property("type").setValue(o.type || 1);
  f.property("start").setValue(o.start);
  f.property("end").setValue(o.end);
  setu(L, f.property("colors"), gradv(o));
  return f;
}
function gstroke(L, gc, o, w) {
  var s = gc.addProperty("ADBE Vector Graphic - G-Stroke");
  s.property("type").setValue(o.type || 1);
  s.property("start").setValue(o.start);
  s.property("end").setValue(o.end);
  setu(L, s.property("colors"), gradv(o));
  s.property("width").setValue(w);
  return s;
}
function blob(name, G) {
  var gl = shapeLayer(name, false);
  ell(kids(grp(root(gl))), G.w, G.h || G.w * 0.6);
  fill(kids(root(gl).property(1)), G.c, 100);
  xf(gl, { pos: [G.x, G.y], op: G.op, rz: G.rz });
  if (G.mode) gl.blendingMode = G.mode;
  gl.motionBlur = false;
  fx(gl, "Fast Box Blur", { radius: G.blur || 200, iterations: 3 });
  return gl;
}

// ---------- footage ----------
var FOOT = {};
function foot(file) {
  if (!FOOT[file]) FOOT[file] = app.project.importFile(new ImportOptions(new File(file)));
  return FOOT[file];
}
// sequência 3D do Blender; o quadro `frame` cai em t = TR (+ vel: quadros/s a mais para girar)
var SEQ = {};
function seq3d(name, frame) {
  var have = (typeof AVAIL != "undefined" && AVAIL[name]) || 1;
  if (frame > have) frame = have;
  if (!SEQ[name]) {
    var io = new ImportOptions(new File(((typeof SEQDIR != "undefined" && SEQDIR[name]) ? SEQDIR[name] + "/" : ROOT + "assets/3d/") + name + "/" + name + "_0001.png"));
    io.sequence = true;
    SEQ[name] = app.project.importFile(io);
    app.run("file.interpretFootage", { items: [SEQ[name].id], frameRate: FPS, alpha: "straight" });
  }
  var L = C.layers.add(SEQ[name]);
  L.startTime = TR - (frame - 1) / FPS;
  return L;
}
function sprite(L, o) {
  L.threeDLayer = true;
  L.motionBlur = true;
  L.name = o.name || L.name;
  var s = o.w ? o.w / L.source.width * 100 : o.h / L.source.height * 100;
  L.__s = s;
  xf(L, { pos: [o.x, o.y, o.z || 0], scale: [s, s, s], rx: o.rx, ry: o.ry, rz: o.rz, op: o.op });
  return L;
}
function img(file, o) { return sprite(C.layers.add(foot(file)), o); }
// cromo/vidro neutro: tira toda a cor violeta/ciano dos assets
function mono(L, o) {
  o = o || {};
  fx(L, "Black & White", {});
  if (o.contrast || o.bright) fx(L, "Brightness & Contrast", { brightness: o.bright || 0, contrast: o.contrast || 0 });
  if (o.warm) fx(L, "Tritone", { highlights: hexa("#FFFFFF"), midtones: hexa(o.warm), shadows: hexa("#000000"), blend: o.blend || 0 });
  return L;
}
// coordenadas de tela -> mundo na profundidade z (câmera frontal em z = -CAMZ)
function atScreen(o) {
  var k = CAMZ / (o.z + CAMZ);
  o.x = 960 + (o.sx - 960) / k; o.y = 540 + (o.sy - 540) / k; o.w = o.sw / k;
  return o;
}
// objeto 3D de vidro flutuando no primeiro plano extremo ou no fundo (o DOF da câmera desfoca)
// posição/tamanho em pixels de tela: sx, sy, sw
function floater(frame, o) {
  if (o.sx !== undefined) atScreen(o);
  var L = sprite(seq3d("glass", frame), o);
  L.name = o.name || "FLOATER";
  mono(L, { contrast: o.contrast || 10, bright: o.bright || 0 });
  // no branco, vidro escuro desfocado vira mancha suja: sobe o preto para um prata claro
  if (THEME == "light") fx(L, "Levels", { outBlack: 0.5, gamma: 1.15 });
  if (o.vx || o.vy) exl(L, "transform/position", "value+[" + (o.vx || 0) + "*(time-" + TR + ")," + (o.vy || 0) + "*(time-" + TR + "),0]");
  if (o.spin) exl(L, "transform/rotation", "value+" + o.spin + "*(time-" + TR + ")");
  return L;
}

// ---------- tipografia ----------
// impacto: Host Grotesk 800; acento: Newsreader Italic; apoio: Inter Tight
function type(str, o) {
  var L = C.layers.addText(str);
  L.name = o.name || str;
  L.threeDLayer = !o.flat;
  L.motionBlur = true;
  var serif = !!o.serif;
  var heavy = !serif && (o.w || 760) >= 780;
  var light = THEME == "light";
  var col = o.color || (light ? PAL.inkText : WHITE);
  app.run("layer.setText", {
    comp: C.id, layer: L.__id, font: serif ? "Newsreader" : (heavy ? "Host Grotesk" : "Inter Tight"), style: serif ? "Italic" : "Regular",
    size: o.size, fill: col, tracking: o.track !== undefined ? o.track : (serif ? -14 : -34),
    variations: serif ? { wght: o.w || 380, opsz: 72 } : (heavy ? { wght: 800 } : { wght: o.w || 600 }), justify: o.justify || "left",
    figureWidth: o.tabular ? "tabular" : "default"
  });
  if (o.maxW) {
    var r0 = L.sourceRectAtTime(0, false);
    if (r0.width > o.maxW) { o.size = Math.floor(o.size * o.maxW / r0.width); app.run("layer.setText", { comp: C.id, layer: L.__id, size: o.size }); }
  }
  var r = L.sourceRectAtTime(0, false);
  L.__w = r.width; L.__left = r.left; L.__top = r.top; L.__h = r.height; L.__size = o.size;
  xf(L, { pos: [o.x || 0, o.y || 0, o.z || 0], rx: o.rx, ry: o.ry, rz: o.rz, op: o.op });
  if (o.lit !== false && !o.small) { if (light) ink(L, o); else lit(L, o); }
  else if (!light) style(L, "dropShadow", { color: [0, 0, 0, 1], opacity: 60, distance: 3, size: o.size * 0.3, useGlobalLight: false, angle: 90 });
  if (!o.noqc) QCL.push(L);
  return L;
}
// tema escuro: tipo 3D iluminado (gradiente prata neutro + bevel + sombra)
function lit(L, o) {
  var sz = o.size;
  var cols = o.grad || [[0, o.lo || PAL.litLo], [0.45, PAL.litMid], [1, o.hi || PAL.litHi]];
  style(L, "gradientOverlay", { colors: { colors: cols, opacities: [[0, 1], [1, 1]] }, angle: o.gangle || 90 });
  if (sz >= 60 && o.bevel !== false) {
    style(L, "bevelEmboss", {
      size: Math.max(2, sz * 0.011), depth: 120, soften: Math.max(1, sz * 0.005), useGlobalLight: false, angle: 100, altitude: 62,
      highlightOpacity: 70, shadowOpacity: 28, shadowColor: hexa("#1A1A1A")
    });
  }
  style(L, "dropShadow", { color: [0, 0, 0, 1], opacity: o.shadow || 65, distance: sz * 0.1, size: sz * 0.32, useGlobalLight: false, angle: 90 });
}
// tema claro: tinta preta com volume sutil (gradiente quase imperceptível + sombra macia longa)
function ink(L, o) {
  var sz = o.size;
  style(L, "gradientOverlay", { colors: { colors: PAL.inkGrad, opacities: [[0, 1], [1, 1]] }, angle: 90 });
  style(L, "dropShadow", { color: [0, 0, 0, 1], opacity: o.shadow || 14, distance: sz * 0.07, size: sz * 0.3, useGlobalLight: false, angle: 90 });
}
// palavras numa linha, centradas em cx (o = opções comuns; per[i] = opções da palavra i)
function line(words, o, cx, per) {
  var Ls = [], tot = 0, gap = o.gap || o.size * 0.26;
  for (var i = 0; i < words.length; i++) {
    var oo = {}; for (var k in o) oo[k] = o[k];
    if (per && per[i]) for (var k2 in per[i]) oo[k2] = per[i][k2];
    var L = type(words[i], oo);
    Ls.push(L); tot += L.__w + (i ? gap : 0);
  }
  var x = cx - tot / 2;
  for (var j = 0; j < Ls.length; j++) {
    var p = P(Ls[j], "transform/position").value;
    P(Ls[j], "transform/position").setValue([x - Ls[j].__left, p[1], p[2]]);
    Ls[j].__x0 = x; Ls[j].__x1 = x + Ls[j].__w;
    x += Ls[j].__w + gap;
  }
  return Ls;
}
function place(L, x, y, z) { P(L, "transform/position").setValue([x - L.__left, y, z || 0]); L.__x0 = x; L.__x1 = x + L.__w; }

// cursor de digitação (elemento vivo da peça): barra dourada fina na altura das maiúsculas
function cursor(x, base, size, o) {
  o = o || {};
  var cu = shapeLayer("CURSOR", !o.flat);
  var cc = kids(grp(root(cu)));
  var h = size * 0.86, w = Math.max(4, size * 0.055);
  rect(cc, w, h, w / 2, [0, 0]);
  fill(cc, o.color || GOLD, 100);
  xf(cu, { pos: [x + w / 2, base - size * 0.33, o.z || 0] });
  style(cu, "outerGlow", { color: hexa(o.color || GOLD), opacity: THEME == "light" ? 35 : 55, size: size * 0.18 });
  // pisca (aceso em t = TR)
  exl(cu, "transform/opacity", "var f=(time-" + TR + "+0.2)%1.06;f<0.62?100:0");
  return cu;
}

// ---------- pílula de vidro estilo visionOS ----------
// o: x,y (centro), w,h, theme, button (true -> botão dourado com seta), blur (desfoque do fundo)
function stadium(x0, y0, x1, y1) {
  var r = (y1 - y0) / 2, k = r * 0.5523, cy = (y0 + y1) / 2;
  return {
    v: [[x0 + r, y0], [x1 - r, y0], [x1, cy], [x1 - r, y1], [x0 + r, y1], [x0, cy]],
    i: [[0, 0], [-0, 0], [0, -k], [k, 0], [0, 0], [0, k]],
    o: [[0, 0], [k, 0], [0, k], [0, 0], [-k, 0], [0, -k]]
  };
}
function glassPill(o) {
  var x0 = o.x - o.w / 2, y0 = o.y - o.h / 2, x1 = o.x + o.w / 2, y1 = o.y + o.h / 2, r = o.h / 2;
  var light = THEME == "light";
  // fundo desfocado (vidro fosco de verdade): camada de ajuste com máscara em pílula
  var bd = C.layers.addSolid([1, 1, 1], "PILL_BACKDROP", W, H, 1, DUR);
  bd.adjustmentLayer = true;
  var st = stadium(x0, y0, x1, y1);
  app.run("mask.new", { comp: C.id, layer: bd.__id, vertices: st.v, inTangents: st.i, outTangents: st.o, closed: true });
  fx(bd, "Gaussian Blur", { blurriness: o.blur || 48, repeatEdge: true });
  fx(bd, "Brightness & Contrast", { brightness: light ? 6 : 10, contrast: -6 });
  // sombra de contato macia
  var sh = shapeLayer("PILL_SHADOW", false);
  var sc = kids(grp(root(sh)));
  rect(sc, o.w * 0.92, o.h * 0.7, r, [o.x, y1 + o.h * 0.12]);
  fill(sc, "#000000", 100);
  xf(sh, { pos: [0, 0], op: light ? 16 : 55 });
  fx(sh, "Fast Box Blur", { radius: o.h * 0.35, iterations: 3 });
  sh.moveBefore(bd);
  // corpo: véu claro em gradiente vertical (mais claro no topo)
  var body = shapeLayer("PILL_BODY", false);
  var bc = kids(grp(root(body)));
  rect(bc, o.w, o.h, r, [o.x, o.y]);
  gfill(body, bc, { type: 1, start: [o.x, y0], end: [o.x, y1], colors: [[0, WHITE], [1, WHITE]], opac: light ? [[0, 0.62], [1, 0.38]] : [[0, 0.17], [1, 0.05]] });
  xf(body, { pos: [0, 0] });
  style(body, "innerGlow", { color: [1, 1, 1, 1], opacity: light ? 70 : 32, size: o.h * 0.16 });
  // borda de refração: traço com brilho forte no alto-esquerda e no baixo-direita
  var rim = shapeLayer("PILL_RIM", false);
  var rc = kids(grp(root(rim)));
  rect(rc, o.w - 2, o.h - 2, r - 1, [o.x, o.y]);
  gstroke(rim, rc, { type: 1, start: [x0 + o.w * 0.15, y0], end: [x1 - o.w * 0.15, y1], colors: [[0, WHITE], [0.5, WHITE], [1, WHITE]],
    opac: light ? [[0, 1], [0.45, 0.35], [1, 0.9]] : [[0, 0.95], [0.45, 0.12], [1, 0.7]] }, 2.2);
  xf(rim, { pos: [0, 0] });
  // borda interna (o vidro tem espessura): segundo traço recuado, borrado
  var rin = shapeLayer("PILL_INNER", false);
  var ic = kids(grp(root(rin)));
  rect(ic, o.w - 14, o.h - 14, r - 7, [o.x, o.y]);
  gstroke(rin, ic, { type: 1, start: [o.x, y0], end: [o.x, y1], colors: [[0, WHITE], [1, WHITE]], opac: [[0, 0.05], [1, light ? 0.8 : 0.35]] }, 3);
  xf(rin, { pos: [0, 0] });
  fx(rin, "Gaussian Blur", { blurriness: 3 });
  // especular no topo
  var sp = shapeLayer("PILL_SPEC", false);
  var spc = kids(grp(root(sp)));
  rect(spc, o.w - r * 1.4, o.h * 0.14, o.h * 0.07, [o.x - o.w * 0.04, y0 + o.h * 0.15]);
  fill(spc, WHITE, 100);
  xf(sp, { pos: [0, 0], op: light ? 70 : 30 });
  fx(sp, "Gaussian Blur", { blurriness: 6 });
  var out = { x0: x0, y0: y0, x1: x1, y1: y1 };
  if (o.button) {
    var d = o.h - 26, bx = x1 - 13 - d / 2;
    var bt = shapeLayer("PILL_BUTTON", false);
    var btc = kids(grp(root(bt)));
    ell(btc, d, d, [bx, o.y]);
    gfill(bt, btc, { type: 2, start: [bx - d * 0.2, o.y - d * 0.3], end: [bx + d * 0.6, o.y + d * 0.5], colors: [[0, GOLD_HI], [0.55, GOLD], [1, GOLD_DEEP]] });
    xf(bt, { pos: [0, 0] });
    style(bt, "innerGlow", { color: hexa("#FFF4DA"), opacity: 55, size: d * 0.12 });
    style(bt, "dropShadow", { color: hexa(light ? "#8F6220" : "#000000"), opacity: light ? 30 : 60, distance: d * 0.06, size: d * 0.25, useGlobalLight: false, angle: 90 });
    var ar = shapeLayer("PILL_ARROW", false);
    var ac = kids(grp(root(ar)));
    var a = d * 0.2;
    path(ac, [[bx, o.y + a * 1.1], [bx, o.y - a * 1.1]], false);
    path(ac, [[bx - a * 0.9, o.y - a * 0.2], [bx, o.y - a * 1.1], [bx + a * 0.9, o.y - a * 0.2]], false);
    stroke(ac, "#0A0A0A", d * 0.075, 100);
    xf(ar, { pos: [0, 0] });
    out.bx0 = bx - d / 2;
  }
  return out;
}

// ---------- palcos ----------
function stageLight(o) {
  var bg = C.layers.addSolid(hex(PAL.lightBg), "BG", W, H, 1, DUR);
  fx(bg, "Gradient Ramp", { start: [(o.cx || 960) / W, (o.cy || 500) / H], startColor: hexa(PAL.lightBg), end: [(o.cx || 960) / W + 0.75, (o.cy || 500) / H + 0.6], endColor: hexa(PAL.lightEdge), shape: 1, scatter: 4 });
  // vazamentos de luz dourada (cor de destaque) desfocados nas bordas
  var L = o.leaks || [];
  for (var i = 0; i < L.length; i++) blob("LEAK_" + i, { c: L[i].c || GOLD, x: L[i].x, y: L[i].y, w: L[i].w, h: L[i].h, op: L[i].op, blur: L[i].blur || 260, rz: L[i].rz, mode: BlendingMode.MULTIPLY });
  // núcleo luminoso atrás do assunto
  blob("HOTSPOT", { c: WHITE, x: o.hx || 960, y: o.hy || 520, w: 1400, h: 800, op: 90, blur: 220 });
}
function stageDark(o) {
  var bg = C.layers.addSolid(hex(PAL.darkBg), "BG", W, H, 1, DUR);
  // poça de luz neutra quase invisível atrás do assunto
  blob("POOL", { c: "#FFFFFF", x: o.px || 960, y: o.py || 520, w: o.pw || 1500, h: o.ph || 900, op: o.pop || 6, blur: 300, mode: BlendingMode.SCREEN });
  // flares sutis nas bordas, na cor de destaque
  var F = o.flares || [];
  for (var i = 0; i < F.length; i++) blob("FLARE_" + i, { c: F[i].c || GOLD, x: F[i].x, y: F[i].y, w: F[i].w, h: F[i].h, op: F[i].op, blur: F[i].blur || 180, rz: F[i].rz, mode: BlendingMode.SCREEN });
  // arco de luz rasante na borda (lente)
  if (o.arc) {
    var a = shapeLayer("ARC", false);
    var ac = kids(grp(root(a)));
    ell(ac, o.arc.d, o.arc.d * (o.arc.k || 0.55));
    var tr = ac.addProperty("ADBE Vector Filter - Trim");
    tr.property("ADBE Vector Trim Start").setValue(o.arc.t0 || 0);
    tr.property("ADBE Vector Trim End").setValue(o.arc.t1 || 30);
    stroke(ac, GOLD_HI, o.arc.wd || 3, 100);
    xf(a, { pos: [o.arc.x, o.arc.y], rz: o.arc.rz || 0, op: o.arc.op || 55 });
    a.blendingMode = BlendingMode.SCREEN;
    fx(a, "Gaussian Blur", { blurriness: 4 });
    fx(a, "Glow", { threshold: 10, radius: 40, intensity: 1.2 });
  }
}
// poeira 3D (só branco e um ou outro grão dourado)
function dust(n, z0, z1, area, op) {
  for (var i = 0; i < n; i++) {
    var b = shapeLayer("DUST_" + i, true);
    var z = z0 + rnd() * (z1 - z0);
    ell(kids(grp(root(b))), z < 0 ? 10 + rnd() * 14 : 4 + rnd() * 7);
    fill(kids(root(b).property(1)), rnd() < 0.8 ? WHITE : GOLD_HI, 100);
    xf(b, { pos: [area[0] + rnd() * (area[2] - area[0]), area[1] + rnd() * (area[3] - area[1]), z], op: op[0] + rnd() * (op[1] - op[0]) });
    b.motionBlur = false;
  }
}

function camera(o) {
  o = o || {};
  app.run("layer.newCamera", { comp: C.id, name: "CAM", type: "oneNode", zoom: CAMZ, position: [960, 540, -CAMZ], dof: true, focusDistance: CAMZ + (o.focusZ || 0), aperture: o.aperture || 100, blurLevel: 100 });
  var cam = C.layer("CAM");
  setp(cam, "cameraOptions/irisShape", 8);
  setp(cam, "cameraOptions/irisRoundness", 100);
  setp(cam, "cameraOptions/highlightGain", 25);
  setp(cam, "cameraOptions/highlightThreshold", 210);
  setp(cam, "cameraOptions/highlightSaturation", 20);
  CAMP = [960 + (o.dx || 0), 540 + (o.dy || 0), -CAMZ + (o.dz || 0)];
  xf(cam, { pos: CAMP, rx: o.rx, ry: o.ry, rz: o.rz });
  return cam;
}

function finish(o) {
  o = o || {};
  if (THEME == "dark") {
    var bl = C.layers.addSolid([1, 1, 1], "BLOOM", W, H, 1, DUR);
    bl.adjustmentLayer = true;
    fx(bl, "Glow", { threshold: o.bloomT || 75, radius: 70, intensity: 0.4 });
    var vg = shapeLayer("VIGNETTE", false);
    xf(vg, { pos: [0, 0] });
    var vc = kids(grp(root(vg)));
    rect(vc, W + 40, H + 40, 0, [W / 2, H / 2]);
    gfill(vg, vc, { type: 2, start: [W / 2, H / 2], end: [W / 2 + 1250, H / 2], colors: [[0, "#000000"], [1, "#000000"]], opac: [[0, 0], [0.6, 0.15], [1, 0.8]] });
    vg.motionBlur = false;
  }
  var gr = C.layers.addSolid([1, 1, 1], "GRAIN", W, H, 1, DUR);
  gr.adjustmentLayer = true;
  fx(gr, "Add Grain", { "tweaking/intensity": THEME == "dark" ? 0.3 : 0.18, "tweaking/size": 1.1, "tweaking/softness": 0.3, "color/monochromatic": true });
}

function newComp(name, theme) {
  THEME = theme;
  QCL = [];
  C = app.project.items.addComp(name, W, H, 1, DUR, FPS);
  C.bgColor = theme == "light" ? hex(PAL.lightBg) : hex(PAL.darkBg);
  app.run("comp.settings", { comp: C.id, shutterAngle: 270, shutterPhase: -135, motionBlurSamples: 32, adaptiveSampleLimit: 128 });
  C.motionBlur = true;
  seed = 11 + app.project.numItems * 7;
  return C;
}

// ---------- QC: margem segura (120 px) e zero sobreposição entre textos ----------
function rectOf(L) {
  var p = P(L, "transform/position").value;
  var r = L.sourceRectAtTime(TR, false);
  if (!L.threeDLayer || !CAMP) return [p[0] + r.left, p[1] + r.top, p[0] + r.left + r.width, p[1] + r.top + r.height];
  var k = CAMZ / (p[2] - CAMP[2]);
  var sx = function (x) { return 960 + (x - CAMP[0]) * k; };
  var sy = function (y) { return 540 + (y - CAMP[1]) * k; };
  return [sx(p[0] + r.left), sy(p[1] + r.top), sx(p[0] + r.left + r.width), sy(p[1] + r.top + r.height)];
}
function qc() {
  var R = [], bad = 0;
  for (var i = 0; i < QCL.length; i++) {
    var b = rectOf(QCL[i]); R.push(b);
    if (b[0] < M || b[1] < M || b[2] > W - M || b[3] > H - M) { writeLn("QC " + C.name + " MARGEM '" + QCL[i].name + "' " + b.join(",")); bad++; }
  }
  for (var a = 0; a < R.length; a++) for (var c = a + 1; c < R.length; c++) {
    var A1 = R[a], B1 = R[c], pad = 6;
    if (A1[0] < B1[2] + pad && B1[0] < A1[2] + pad && A1[1] < B1[3] + pad && B1[1] < A1[3] + pad) { writeLn("QC " + C.name + " SOBREPOE '" + QCL[a].name + "' x '" + QCL[c].name + "'"); bad++; }
  }
  writeLn("QC " + C.name + (bad ? " " + bad + " problema(s)" : " ok") + " (" + QCL.length + " textos)");
}
