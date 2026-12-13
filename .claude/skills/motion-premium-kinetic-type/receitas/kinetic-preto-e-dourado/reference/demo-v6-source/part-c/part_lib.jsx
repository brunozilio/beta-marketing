// demo-motion V2 / part-c — extensões sobre styleframes/v3/lib.jsx + v3b/lib_v3b.jsx (que entram antes)
// Todas as comps de cena têm a duração da parte e usam o tempo LOCAL da parte (= timeline − 18.20).
var PART = 10.3;
DUR = PART;
GOLD = "#D4A55A"; GOLD_HI = "#F0CD8A"; GOLD_DEEP = "#86602A";

LIB = LIB + [
  // chaves [[t, valor, curva]] (curva do trecho que chega na chave); valor número ou vetor
  "function KF(K){var n=K.length;if(time<=K[0][0])return K[0][1];for(var i=1;i<n;i++){if(time<=K[i][0]){var a=K[i-1],b=K[i];var p=E(b[2]||'io',(time-a[0])/(b[0]-a[0]));if(typeof a[1]=='number')return a[1]+(b[1]-a[1])*p;var r=[];for(var j=0;j<a[1].length;j++)r.push(a[1][j]+(b[1][j]-a[1][j])*p);return r;}}return K[n-1][1];}",
  // mola: duas chaves lineares em d + overshoot (amp .05, freq 2, decay 4) -> passa ~12% e assenta em ~0.6 s
  "function SP(t,d){if(t<=0)return 0;if(t<d)return t/d;var s=t-d;return 1+(1/d)*0.05*Math.sin(2*s*2*Math.PI)/Math.exp(4*s);}",
  // deriva viva (sem parada morta)
  "function DR(a,f,ph){return a*Math.sin(time*f+ph)+a*0.5*Math.sin(time*f*2.3+ph*1.7);}",
  // tremor de impacto: I = [[t, amplitude px]], decai em ~0.35 s
  "function SHK(I,ax){var s=0;for(var i=0;i<I.length;i++){var u=time-I[i][0];if(u>0&&u<0.6)s+=I[i][1]*Math.exp(-u*11)*Math.sin(u*(ax?61:47)+ax);}return s;}",
  ""
].join("\n");

function J(v) { return JSON.stringify(v); }
function setExpr(prop, code) { prop.expression = LIB + code; }

// ---------- câmera: null pivô (órbita/pan) + câmera filha (dolly) + foco ----------
// o.pos [[t,[x,y,z],c]], o.rot [[t,[rx,ry,rz],c]], o.dist [[t,D,c]], o.focus [[t,dz,c]] (desvio do foco em relação ao pivô)
function rigCam(o) {
  var R = C.layers.addNull();
  R.name = "CAM_RIG";
  R.threeDLayer = true;
  try { P(R, "transform/anchorPoint").setValue([0, 0, 0]); } catch (e) {}
  var SH = J(o.shake || []);
  exl(R, "transform/position", "var v=KF(" + J(o.pos) + ");[v[0]+DR(5,.8,1)+SHK(" + SH + ",0),v[1]+DR(3.5,.65,2)+SHK(" + SH + ",1.3),v[2]]");
  exl(R, "transform/rotationX", "KF(" + J(o.rot) + ")[0]+DR(.22,.55,.3)");
  exl(R, "transform/rotationY", "KF(" + J(o.rot) + ")[1]+DR(.3,.47,1.1)");
  exl(R, "transform/rotation", "KF(" + J(o.rot) + ")[2]+DR(.12,.5,2.2)");
  app.run("layer.newCamera", { comp: C.id, name: "CAM", type: "oneNode", zoom: CAMZ, position: [0, 0, -CAMZ], dof: true, focusDistance: CAMZ, aperture: o.aperture || 110, blurLevel: 100 });
  var cam = C.layer("CAM");
  setp(cam, "cameraOptions/irisShape", 8);
  setp(cam, "cameraOptions/irisRoundness", 100);
  setp(cam, "cameraOptions/highlightGain", 25);
  setp(cam, "cameraOptions/highlightThreshold", 210);
  setp(cam, "cameraOptions/highlightSaturation", 20);
  cam.parent = R;
  P(cam, "transform/position").setValue([0, 0, -CAMZ]);
  // a câmera nasce orientada para o ponto de interesse padrão (centro da comp); no espaço do pivô isso a inclina ~31°
  try { P(cam, "transform/pointOfInterest").setValue([0, 0, 0]); } catch (e) {}
  P(cam, "transform/orientation").setValue([0, 0, 0]);
  exl(cam, "transform/position", "[0,0,-KF(" + J(o.dist) + ")]");
  exl(cam, "cameraOptions/focusDistance", "KF(" + J(o.dist) + ")+KF(" + J(o.focus || [[0, 0]]) + ")");
  CAMP = [960, 540, -CAMZ];
  return cam;
}

// ---------- sequências Blender com remapeamento de tempo (quadro = f(time)) ----------
var SEQF = {};
function seqL(name, frameExpr, o) {
  o = o || {};
  if (!SEQF[name]) {
    var io = new ImportOptions(new File(ROOT + "assets/3d/" + name + "/" + name + "_0001.png"));
    io.sequence = true;
    SEQF[name] = app.project.importFile(io);
    app.run("file.interpretFootage", { items: [SEQF[name].id], frameRate: FPS, alpha: "straight" });
  }
  var L = C.layers.add(SEQF[name]);
  L.startTime = 0;
  L.timeRemapEnabled = true;
  var n = AVAIL[name] || 60;
  setExpr(L.property("ADBE Time Remapping"), "var F=(" + frameExpr + ");F=Math.max(1,Math.min(" + n + ",Math.floor(F)));(F-1+0.5)/" + FPS);
  L.inPoint = o.tin !== undefined ? o.tin : 0;
  L.outPoint = o.tout !== undefined ? o.tout : DUR;
  L.threeDLayer = true;
  L.motionBlur = true;
  L.name = o.name || name;
  return L;
}
// posiciona pela caixa do alfa de um quadro de referência (SB): x,y = centro na tela (câmera de repouso), ph = altura na tela
function placeBB(L, key, o) {
  var bb = SB[key];
  var bw = bb[2] - bb[0], bh = bb[3] - bb[1];
  var k = o.ph ? o.ph / bh : o.pw / bw;
  var ox = ((bb[0] + bb[2]) / 2 - bb[4] / 2) * k, oy = ((bb[1] + bb[3]) / 2 - bb[5] / 2) * k;
  var z = o.z || 0, kz = CAMZ / (z + CAMZ), s = k * 100 / kz;
  xf(L, { pos: [960 + (o.x - ox - 960) / kz, 540 + (o.y - oy - 540) / kz, z], scale: [s, s, s], rx: o.rx, ry: o.ry, rz: o.rz, op: o.op });
  L.__box = [o.x - bw * k / 2, o.y - bh * k / 2, o.x + bw * k / 2, o.y + bh * k / 2];
  L.__w = bw * k; L.__h = bh * k;
  if (!o.noqc) QOBJ.push(L);
  return L;
}
// vidro desfocado no primeiro plano / fundo (quadro fixo), com deriva a partir de t0
function floaterA(frame, o) {
  if (o.sx !== undefined) atScreen(o);
  var L = seqL("glass", "" + frame, { name: o.name || "FLOATER", tin: o.tin, tout: o.tout });
  sprite(L, o);
  mono(L, { contrast: o.contrast || 10, bright: o.bright || 0 });
  if (THEME == "light") fx(L, "Levels", { outBlack: 0.5, gamma: 1.15 });
  var t0 = o.t0 || 0;
  exl(L, "transform/position", "value+[" + (o.vx || 0) + "*(time-" + t0 + ")," + (o.vy || 0) + "*(time-" + t0 + "),0]");
  if (o.spin) exl(L, "transform/rotation", "value+" + o.spin + "*(time-" + t0 + ")");
  // opk [[t, 0..1, curva]]: some quando a câmera passa perto (vidro de primeiro plano não pode tampar o assunto)
  if (o.opk) exl(L, "transform/opacity", "value*KF(" + J(o.opk) + ")");
  return L;
}

// ---------- digitação ----------
// largura de um texto com as mesmas fontes do type() (camada temporária)
function measure(str, o) {
  var L = C.layers.addText(str);
  var serif = !!o.serif, heavy = !serif && (o.w || 760) >= 780;
  app.run("layer.setText", {
    comp: C.id, layer: L.__id, font: serif ? "Newsreader" : (heavy ? "Host Grotesk" : "Inter Tight"), style: serif ? "Italic" : "Regular",
    size: o.size, fill: "#000000", tracking: o.track !== undefined ? o.track : (serif ? -14 : -34),
    variations: serif ? { wght: o.w || 380, opsz: 72 } : (heavy ? { wght: 800 } : { wght: o.w || 600 }), justify: "left"
  });
  var r = L.sourceRectAtTime(0, false);
  L.remove();
  return r;
}
// agenda de digitação: words [[t, "texto"]] -> passos [[t, n]] (n = caracteres visíveis), dt por letra
var KEYT = [];
function sched(words, dt, n0) {
  var S = [], n = n0 || 0;
  for (var i = 0; i < words.length; i++) {
    var w = words[i][1];
    for (var c = 0; c < w.length; c++) { n++; var t = words[i][0] + c * (dt || 0.04); S.push([Math.round(t * 1000) / 1000, n]); KEYT.push(t); }
  }
  return S;
}
function typeOn(L, str, S) {
  L.property("ADBE Text Properties").property("ADBE Text Document").expression =
    "var S=" + J(S) + ",n=0;for(var i=0;i<S.length;i++)if(time>=S[i][0])n=S[i][1];" + J(str) + ".substring(0,n)";
}
// cursor (elemento vivo): segue o fim do texto da camada ativa. slots [[t, nomeCamada, tamanho, xVazio]]
// on/off: janela visível; keys: instantes de tecla (fica aceso enquanto digita, pisca parado)
function caret(slots, o) {
  o = o || {};
  var REF = 170;
  var cu = shapeLayer(o.name || "CURSOR", !o.flat);
  var cc = kids(grp(root(cu)));
  var w = REF * 0.055, h = REF * 0.86;
  rect(cc, w, h, w / 2, [0, 0]);
  fill(cc, o.color || GOLD, 100);
  style(cu, "outerGlow", { color: hexa(o.color || GOLD), opacity: THEME == "light" ? 35 : 55, size: 26 });
  var pick = "var S=" + J(slots) + ",k=0;for(var i=0;i<S.length;i++)if(time>=S[i][0])k=i;var s=S[k];var L=thisComp.layer(s[1]);";
  exl(cu, "transform/position", pick + "var r=L.sourceRectAtTime(time,false);var p=L.transform.position;var x=r.width>1?p[0]+r.left+r.width+s[2]*0.07:s[3];" +
    (o.flat ? "[x+" + (w / 2) + "*s[2]/" + REF + ",p[1]-s[2]*0.33]" : "[x+" + (w / 2) + "*s[2]/" + REF + ",p[1]-s[2]*0.33,p[2]]"));
  exl(cu, "transform/scale", pick + "var q=s[2]/" + REF + "*100;" + (o.flat ? "[q,q]" : "[q,q,q]"));
  var K = (o.keys || KEYT).slice(0).sort(function (a, b) { return a - b; });
  for (var i = 0; i < K.length; i++) K[i] = Math.round(K[i] * 1000) / 1000;
  exl(cu, "transform/opacity", "var K=" + J(K) + ",last=-9,r=0;for(var i=0;i<K.length;i++)if(K[i]<=time)last=K[i];" +
    "if(time<" + (o.on || 0) + "||time>=" + (o.off || DUR) + ")r=0;else if(time-last<0.45)r=100;else{var f=(time-Math.max(last," + (o.on || 0) + "))%1.0;r=f<0.56?100:0;}r");
  return cu;
}

// entrada de palavra: opacidade + deslize (dx,dy,dz -> 0) + desfoque que limpa
function wordIn(L, t0, o) {
  o = o || {};
  var d = o.d || 0.3;
  exl(L, "transform/opacity", "value*cl((time-" + t0 + ")/" + (o.fade || 0.14) + ")");
  if (o.spring) exl(L, "transform/position", "var p=SP(time-" + t0 + ",0.25);value+[" + (o.dx || 0) + "*(1-p)," + (o.dy || 0) + "*(1-p)," + (o.dz || 0) + "*(1-p)]");
  else exl(L, "transform/position", "var p=E('out',(time-" + t0 + ")/" + d + ");value+[" + (o.dx || 0) + "*(1-p)," + (o.dy || 0) + "*(1-p)," + (o.dz || 0) + "*(1-p)]");
  if (o.blur) {
    var k = fx(L, "Gaussian Blur", { blurriness: 0 });
    exl(L, "effects/#" + k + "/blurriness", o.blur + "*(1-cl((time-" + t0 + ")/" + (o.bd || 0.22) + "))");
  }
}

// ---------- pílula de vidro que acompanha a câmera ----------
// a pílula do lib é 2D (camada de ajuste com máscara para o vidro fosco); um null 2D segue um âncora 3D via toComp
// wx: deslocamento do âncora no mundo (pílula desenhada em cx,cy de tela, mas morando em outra estação do canvas)
function pillRig(cx, cy, t0, tag, wx) {
  tag = tag || "";
  var an = "PILL_ANCHOR3D" + tag;
  var A = C.layers.addNull();
  A.name = an;
  A.threeDLayer = true;
  try { P(A, "transform/anchorPoint").setValue([0, 0, 0]); } catch (e) {}
  xf(A, { pos: [cx + (wx || 0), cy, 0] });
  var R = C.layers.addNull();
  R.name = "PILL_RIG" + tag;
  try { P(R, "transform/anchorPoint").setValue([cx, cy]); } catch (e) {}
  exl(R, "transform/position", "var a=thisComp.layer('" + an + "');var p=a.toComp([0,0,0]);var s=SP(time-" + t0 + ",0.25);[p[0],p[1]+46*(1-s)]");
  exl(R, "transform/scale", "var a=thisComp.layer('" + an + "');var p=a.toComp([0,0,0]),q=a.toComp([100,0,0]);var k=Math.sqrt((q[0]-p[0])*(q[0]-p[0])+(q[1]-p[1])*(q[1]-p[1]))/100;var s=SP(time-" + t0 + ",0.25);var m=k*100*(0.86+0.14*s);[m,m]");
  return R;
}
// pílula completa (vidro + texto digitado + cursor) presa a um âncora 3D; devolve {R, t, x0, x1}
function pillTyped(tag, cx, cy, str, words, o) {
  var t = type(str, { size: o.size, w: 560, x: 0, y: 0, flat: true, lit: false, color: "#FFFFFF", track: -14 });
  t.name = "PILLTXT" + tag;
  var padX = o.padX || 60, pw = padX * 2 + t.__w;
  var n0 = C.numLayers;
  var gold = blob("BEHIND_GOLD" + tag, { c: GOLD, x: cx + pw * 0.28, y: cy, w: pw * 0.7, h: o.h * 1.3, op: o.goldOp || 40, blur: 60, mode: BlendingMode.SCREEN });
  var pill = glassPill({ x: cx, y: cy, w: pw, h: o.h, blur: 46 });
  var PL = [];
  for (var q = 1; q <= C.numLayers - n0; q++) PL.push(C.layer(q));
  t.moveToBeginning();
  place(t, pill.x0 + padX, cy + o.size * 0.35, 0);
  typeOn(t, str, sched(words, 0.032));
  var cu = caret([[0, t.name, o.size, pill.x0 + padX]], { name: "CURSOR" + tag, flat: true, color: "#FFFFFF", on: o.t0 + 0.04, off: o.off || DUR, keys: o.keys });
  var R = pillRig(cx, cy, o.t0, tag);
  for (var m = 0; m < PL.length; m++) {
    exl(PL[m], "transform/opacity", "value*cl((time-" + o.t0 + ")/0.16)");
    adopt(PL[m], R);
  }
  adopt(t, R);
  adopt(cu, R);
  return { R: R, t: t, x0: pill.x0, x1: pill.x1 };
}
// o parent compensa posição E escala (o rig nasce a 86%): restaura as duas
function adopt(L, R) {
  var p = P(L, "transform/position").value, s = P(L, "transform/scale").value;
  L.parent = R;
  P(L, "transform/position").setValue(p);
  P(L, "transform/scale").setValue(s);
}
