// demo-motion V2 / PART_C — 18.20–28.50 s da timeline (618 quadros a 60 fps). Tempo local = timeline − 18.20.
// Porta os style frames: v3 SF_07 (direção e qualidade, claro) e v3b SF_08B (CTA, iPhone + pílula, escuro).
// "E ninguém percebe que é IA," não tem style frame: mesmo kit, mesma luz, na estação 1 do mesmo canvas claro do SF_07.
// Gerar: ./run.sh   (prep.py -> work/_prep.jsx; concatena lib.jsx + lib_v3b.jsx + layout.jsx + part_lib.jsx + este arquivo)
// Entra saindo do whip da part-b; corte seco claro→escuro no pico do whip em 4.40; fade final 9.90–10.30.

var CUT1 = 4.40, FADE0 = PART - 0.4;
// vidro de primeiro plano: o DOF sozinho deixa o objeto reconhecível; desfoque extra vira bokeh
function bokeh(L, r) { fx(L, "Gaussian Blur", { blurriness: r }); return L; }

// =====================================================================
// C1 — (claro) 0.00–4.40: canvas contínuo com duas estações
//   estação 1 (x − 2400): "E ninguém / percebe" + toro de vidro 3D; a pílula digita "que é IA," e o backspace apaga "IA,"
//   travelling + órbita até a estação 2 (SF_07): "porque tem / direção / e qualidade / de verdade." + sublinhado dourado
// =====================================================================
newComp("C1_PERCEBE", "light");
KEYT = [];
(function () {
  var S1X = -2400, X1 = 960 + S1X;
  function s1(sx) { return sx + S1X; }
  function shift(L, dx) { var v = P(L, "transform/position").value; v[0] += dx; P(L, "transform/position").setValue(v); }

  stageLight({ leaks: [
    { x: 1920, y: 540, w: 900, h: 1300, op: 50, rz: 10 },
    { x: 0, y: 0, w: 1100, h: 600, op: 40, rz: -15 },
    { c: GOLD_HI, x: 300, y: 1080, w: 900, h: 400, op: 30 }
  ], hy: 560 });
  for (var i = 0; i < 3; i++) exl(C.layer("LEAK_" + i), "transform/position", "value+[DR(40,.3," + i + "),DR(24,.26," + (i + 1) + ")]");
  // vidro de fundo compartilhado (z 4200: anda só ~660 px de tela no travelling = parallax)
  floaterA(10, { name: "BG_GLASS", sx: 1700, sy: 170, sw: 300, z: 4200, rz: -20, op: 70, vx: -20, spin: 4, t0: 0 });

  // ---------- estação 1 ----------
  var X = 168;
  var kk = type("E ninguém", { serif: true, size: 120, w: 360, x: 0, y: 0, color: "#3A3A3C" });
  kk.name = "C1_KICK";
  place(kk, s1(X), 330, 0);
  typeOn(kk, "E ninguém", sched([[0.24, "E"], [0.40, " ninguém"]], 0.035));
  var pc = type("percebe", { size: 230, w: 800, x: 0, y: 0, maxW: 960 });
  pc.name = "C1_PERCEBE";
  place(pc, s1(X - 6), 560, 0);
  wordIn(pc, 0.56, { spring: true, dy: 80, dz: 180, blur: 22, fade: 0.1 });
  writeLn("C1 percebe " + pc.__size + "px x1=" + Math.round(pc.__x1 - S1X));

  // o toro de vidro (sequência Blender girando): chega do fundo depois do "percebe"; some para o fundo quando "IA," é apagado
  var TT = 0.68, TB = 1.94;
  var to = seqL("glass", "1+((time*20)%59)", { name: "TORUS3D", tin: 0 });
  placeBB(to, "glass/20", { x: 1480, y: 520, pw: 500, z: 160 });
  shift(to, S1X);
  mono(to, { contrast: 12, bright: 2 });
  exl(to, "transform/position", "var p=SP(time-" + TT + ",0.34);var q=E('io',(time-" + TB + ")/0.6);value+[220*(1-p),-90*(1-p),1500*(1-p)]+[60*q,-40*q,1100*q]+[0,10*Math.sin(time*1.7),0]");
  exl(to, "transform/opacity", "100*cl((time-" + TT + ")/0.12)*(1-E('io',(time-" + TB + ")/0.6))");
  exl(to, "transform/rotation", "var p=SP(time-" + TT + ",0.34);-50*(1-p)+4*Math.sin(time*0.8)");

  // pílula de vidro (clara): "que é IA," digitado; backspace apaga "IA," e as letras somem como fantasmas
  var STR = "que é IA,", PS = 84, PH = 170, padX = 64, PCY = 790, TP0 = 1.08;
  var pt = type(STR, { size: PS, w: 560, x: 0, y: 0, flat: true, lit: false, color: INK, track: -14 });
  pt.name = "C1_PILLTXT";
  var pw = padX * 2 + pt.__w, pcx = X + pw / 2;
  var n0 = C.numLayers;
  blob("C1_BEHIND_GOLD", { c: GOLD, x: pcx + pw * 0.22, y: PCY + 14, w: pw * 1.0, h: PH * 1.5, op: 42, blur: 70, mode: BlendingMode.MULTIPLY });
  var pill = glassPill({ x: pcx, y: PCY, w: pw, h: PH, blur: 40 });
  var PL = [];
  for (var q = 1; q <= C.numLayers - n0; q++) PL.push(C.layer(q));
  pt.moveToBeginning();
  var tx0 = pill.x0 + padX, BL = PCY + PS * 0.35;
  place(pt, tx0, BL, 0);
  var SP1 = sched([[1.14, "que"], [1.36, " é"], [1.54, " IA,"]], 0.04);
  var BS = [TB, TB + 0.06, TB + 0.12];
  for (var b = 0; b < BS.length; b++) { SP1.push([BS[b], STR.length - 1 - b]); KEYT.push(BS[b]); }
  typeOn(pt, STR, SP1);
  var GH = [];
  for (var g = 0; g < BS.length; g++) {
    var idx = STR.length - 1 - g, te = BS[g];
    var rr = measure(STR.substring(0, idx), { size: PS, w: 560, track: -14 });
    var gl = type(STR.charAt(idx), { size: PS, w: 560, x: 0, y: 0, flat: true, lit: false, color: INK, track: -14, noqc: true });
    gl.name = "C1_GHOST_" + g;
    place(gl, tx0 + rr.left + rr.width, BL, 0);
    exl(gl, "transform/opacity", "time<" + te + "?0:30*Math.exp(-(time-" + te + ")*5)");
    exl(gl, "transform/position", "var u=Math.max(0,time-" + te + ");value+[" + (14 + g * 8) + "*E('out',u/0.4),-60*E('out',u/0.4)-60*u]");
    var kb = fx(gl, "Gaussian Blur", { blurriness: 0 });
    exl(gl, "effects/#" + kb + "/blurriness", "time<" + te + "?0:5+40*(time-" + te + ")");
    GH.push(gl);
  }
  KEYT.push(0);
  caret([[0, "C1_KICK", 120, s1(X)]], { name: "CURSOR_A", on: 0.02, off: TP0 + 0.04 });
  var cuP = caret([[0, "C1_PILLTXT", PS, tx0]], { name: "CURSOR_P", flat: true, on: TP0 + 0.06, off: 2.22 });
  var R = pillRig(pcx, PCY, TP0, "_C1", S1X);
  for (var m = 0; m < PL.length; m++) {
    exl(PL[m], "transform/opacity", "value*cl((time-" + TP0 + ")/0.16)");
    adopt(PL[m], R);
  }
  adopt(pt, R);
  adopt(cuP, R);
  for (var gg = 0; gg < GH.length; gg++) adopt(GH[gg], R);
  bokeh(floaterA(12, { name: "FG_GLASS_S1", sx: 1840, sy: 1040, sw: 700, z: -650, rz: 120, vx: -30, vy: -10, op: 90, spin: 8, t0: 0,
    opk: [[0, 1], [1.1, 1], [1.3, 0, "io"], [1.8, 0], [2.0, 1, "io"]] }), 30);
  shift(C.layer("FG_GLASS_S1"), S1X);

  // QC da estação 1 no enquadramento aberto (1.92–2.08: pivô em X1, distância 1600)
  CAMP = [X1, 540, -CAMZ]; TR = 2.04;
  qc(); qcObj();
  QCL = [];

  // ---------- estação 2 (SF_07) ----------
  var pq = type("porque tem", { size: 42, w: 600, small: true, x: 0, y: 0, color: "#8A8A8D", track: 60 });
  pq.name = "C2_PQ";
  place(pq, 960 - pq.__w / 2, 292, 0);
  typeOn(pq, "porque tem", sched([[2.20, "porque"], [2.34, " tem"]], 0.03));
  var di = type("direção", { serif: true, size: 176, w: 360, justify: "center", x: 960, y: 472 });
  di.name = "C2_DIRECAO";
  wordIn(di, 2.56, { spring: true, dy: 70, dz: 160, blur: 20, fade: 0.1 });
  var eq = line(["e", "qualidade"], { size: 170, w: 800, y: 684 }, 960);
  eq[0].name = "C2_E"; eq[1].name = "C2_QUALIDADE";
  wordIn(eq[0], 3.04, { dy: 40, dz: 80, blur: 12, fade: 0.14, d: 0.35 });
  wordIn(eq[1], 3.24, { spring: true, dy: 70, dz: 160, blur: 20, fade: 0.1 });
  var dv = line(["de", "verdade."], { serif: true, size: 120, w: 380, y: 878 }, 960);
  dv[0].name = "C2_DE"; dv[1].name = "C2_VERDADE";
  wordIn(dv[0], 3.66, { dy: 36, dz: 70, blur: 12, fade: 0.14, d: 0.35 });
  wordIn(dv[1], 3.88, { dy: 40, dz: 90, blur: 14, fade: 0.14, d: 0.4 });
  var TU = 3.98;
  var ul = shapeLayer("UNDERLINE", true);
  var uc = kids(grp(root(ul)));
  var ux0 = dv[1].__x0 + 6, ux1 = dv[1].__x1 - 18;
  path(uc, [[ux0, 0], [ux1, 0]], false);
  stroke(uc, GOLD, 6, 100);
  var utr = uc.addProperty("ADBE Vector Filter - Trim");
  xf(ul, { pos: [0, 908, 0] });
  utr.property("ADBE Vector Trim End").expression = LIB + "100*E('out',(time-" + TU + ")/0.36)";
  style(ul, "outerGlow", { color: hexa(GOLD), opacity: 40, size: 14 });
  KEYT.push(2.18);
  caret([[0, "C2_PQ", 42, 960 - pq.__w / 2]], { name: "CURSOR_B", on: 2.18, off: 2.60 });
  bokeh(floaterA(55, { name: "FG_GLASS_A", sx: 1800, sy: 100, sw: 720, z: -650, rz: 220, vx: -30, vy: 6, op: 90, spin: 5, t0: 2.6,
    opk: [[0, 1], [2.3, 1], [2.5, 0, "io"], [3.4, 0], [3.8, 1, "io"]] }), 30);
  bokeh(floaterA(30, { name: "FG_GLASS_B", sx: 110, sy: 1000, sw: 640, z: -650, rz: 10, vx: 24, op: 85, spin: -5, t0: 2.6,
    opk: [[0, 1], [2.3, 1], [2.5, 0, "io"], [3.4, 0], [3.8, 1, "io"]] }), 30);

  rigCam({
    pos: [[0, [s1(-120), 300, 0]], [0.30, [s1(520), 360, 0], "out"], [0.50, [s1(540), 372, 0], "lin"], [0.95, [s1(760), 470, 0], "io"],
      [1.20, [s1(600), 700, 0], "saas"], [1.54, [s1(560), 770, 0], "io"], [1.62, [s1(566), 772, 0], "out"], [1.92, [X1, 540, 0], "saas"], [2.14, [X1 + 4, 540, 0], "lin"],
      [2.62, [960, 420, 0], "saas"], [2.80, [960, 428, 0], "lin"], [3.30, [960, 590, 0], "io"], [3.56, [960, 600, 0], "lin"], [3.98, [960, 540, 0], "saas"], [4.22, [962, 540, 0], "lin"],
      [CUT1, [1700, 560, 0], "in"]],
    rot: [[0, [1, -18, 0]], [0.30, [1.5, -5, 0], "out"], [0.95, [1, 3, 0], "io"], [1.20, [3, 2, 0], "saas"], [1.54, [2.5, 4, 0], "io"], [1.92, [0.6, 0.5, 0], "saas"], [2.14, [0.6, 0.6, 0], "lin"],
      [2.38, [0, 14, -2], "io"], [2.62, [-2, -4, 0], "io"], [3.30, [-1.5, -2, 0], "io"], [3.98, [-1.2, 0.8, 0], "saas"], [4.22, [-1.2, 1, 0], "lin"], [CUT1, [1, 16, -2], "in"]],
    dist: [[0, 1250], [0.30, 900, "out"], [0.50, 910, "lin"], [0.95, 1250, "io"], [1.20, 1100, "saas"], [1.54, 860, "io"], [1.62, 850, "out"], [1.92, 1600, "saas"], [2.14, 1600, "lin"],
      [2.38, 1900, "io"], [2.62, 1080, "io"], [2.80, 1090, "lin"], [3.30, 1300, "io"], [3.56, 1330, "lin"], [3.98, 1600, "saas"], [4.22, 1585, "lin"], [CUT1, 1480, "in"]],
    // rack focus: texto -> toro (atrás) quando a câmera recua no "percebe" -> texto
    focus: [[0, 0], [0.70, 0], [0.90, 160, "io"], [1.12, 0, "io"]],
    shake: [[0.56, 8], [1.54, 6], [2.56, 7]],
    aperture: 120
  });
  TR = 4.10; qc();
  finish();
})();

// =====================================================================
// C2 — (escuro) 4.40–10.30: SF_08B. "Quer aprender a criar um motion assim?" digitado com cursor (câmera colada) ->
// iPhone 3D (sequência Blender girando) entra no "assim?" -> "Comenta" -> pílula de vidro digita "MOTION" -> toque no botão
// -> "aqui embaixo" + chevron -> a câmera recua e orbita até o enquadramento do SF_08B, segura e o PART_C faz fade
// =====================================================================
newComp("C2_CTA", "dark");
KEYT = [];
(function () {
  stageDark({ px: 1100, py: 560, pop: 8, flares: [
    { x: 1920, y: 1080, w: 1000, h: 520, op: 28, rz: -25 },
    { x: 0, y: 0, w: 700, h: 360, op: 12 }
  ], arc: { x: 260, y: -120, d: 1400, k: 0.5, t0: 2, t1: 20, rz: 10, op: 45 } });
  for (var i = 0; i < 2; i++) exl(C.layer("FLARE_" + i), "transform/position", "value+[DR(40,.3," + i + "),DR(25,.25," + (i + 1) + ")]");
  dust(14, 1200, 2600, [-300, -100, 2300, 1000], [10, 28]);

  var CX = LAY08.cx;
  // iPhone: entra no "assim?" com mola pesada vindo da esquerda/fundo, girando na sequência do Blender
  var TPH = 5.86;
  var ph = seqL("iphone", "8+37*E('out',(time-" + TPH + ")/2.4)+Math.max(0,time-" + (TPH + 2.4) + ")*1.4", { name: "IPHONE3D", tin: TPH - 0.05 });
  placeBB(ph, "iphone/45", { x: LAY08.x, y: LAY08.y, ph: LAY08.h });
  exl(ph, "transform/position", "var p=SP(time-" + TPH + ",0.34);value+[-760*(1-p),160*(1-p),360*(1-p)]+[0,10*Math.sin(time*1.6),0]");
  exl(ph, "transform/rotationY", "var p=SP(time-" + TPH + ",0.34);value-28*(1-p)");
  exl(ph, "transform/opacity", "100*cl((time-" + (TPH - 0.05) + ")/0.1)");
  var kps = fx(ph, "CC Light Sweep", { center: [0.45, 0.3], direction: -32, width: 70, sweepIntensity: 30, edgeIntensity: 0, lightColor: [1, 1, 1, 1] });
  exl(ph, "effects/#" + kps + "/center", "[-0.3+1.6*E('io',(time-8.50)/0.9),0.3]");

  // pergunta (apoio, 3D): digitada palavra a palavra, alinhada para terminar centrada em CX como no SF_08B
  var QS = "Quer aprender a criar um motion assim?";
  var qq = type(QS, { size: 38, w: 520, small: true, x: 0, y: 0, color: "#A9A9A9", track: -6 });
  qq.name = "C2_Q";
  place(qq, CX - qq.__w / 2, 300, 0);
  typeOn(qq, QS, sched([[4.44, "Quer"], [4.56, " aprender"], [4.96, " a"], [5.16, " criar"], [5.32, " um"], [5.56, " motion"], [5.82, " assim?"]], 0.03));
  KEYT.push(CUT1);
  caret([[0, "C2_Q", 38, CX - qq.__w / 2]], { name: "CURSOR_Q", on: CUT1, off: 6.50 });

  var co = type("Comenta", { serif: true, size: 150, w: 360, justify: "center", x: CX, y: 492 });
  co.name = "C2_COMENTA";
  wordIn(co, 6.44, { spring: true, dy: 60, dz: 140, blur: 18, fade: 0.1 });

  // pílula: nasce logo antes do "motion" (6.76) com mola, digita "MOTION", o botão afunda no fim da palavra
  var T0 = 6.66, TAP = 7.36, PY = 662, PHH = 176;
  var gls = seqL("glass", "20+(time-" + T0 + ")*6", { name: "BEHIND_GLASS", tin: T0 - 0.05 });
  sprite(gls, atScreen({ sx: CX - 190, sy: PY, sw: 300, z: 800, rz: 20 }));
  mono(gls, { contrast: 20 });
  exl(gls, "transform/opacity", "100*cl((time-" + T0 + ")/0.25)");
  var mo = type("MOTION", { size: 104, w: 800, x: 0, y: 0, flat: true, track: -10 });
  mo.name = "C2_MOTION";
  var bd = 150, pw = 76 + mo.__w + 40 + bd + 13;
  var n0 = C.numLayers;
  blob("BEHIND_GOLD", { c: GOLD, x: CX + 220, y: PY, w: 460, h: 220, op: 65, blur: 60, mode: BlendingMode.SCREEN });
  var pill = glassPill({ x: CX, y: PY, w: pw, h: PHH, button: true, blur: 50 });
  // onda dourada do toque saindo do botão
  var bx = pill.x1 - 13 - (PHH - 26) / 2;
  var rp = shapeLayer("TAP_RIPPLE", false);
  var rpc = kids(grp(root(rp)));
  ell(rpc, PHH - 26, PHH - 26, [0, 0]);
  stroke(rpc, GOLD_HI, 4, 100);
  xf(rp, { pos: [bx, PY] });
  exl(rp, "transform/scale", "var u=Math.max(0,time-" + TAP + ");var s=100+170*E('out',u/0.6);[s,s]");
  exl(rp, "transform/opacity", "var u=time-" + TAP + ";u<0?0:90*(1-cl(u/0.6))");
  rp.blendingMode = BlendingMode.ADD;
  var PL = [];
  for (var q = 1; q <= C.numLayers - n0; q++) PL.push(C.layer(q));
  mo.moveToBeginning();
  place(mo, pill.x0 + 76, PY + 104 * 0.36, 0);
  typeOn(mo, "MOTION", sched([[6.76, "MOTION"]], 0.055));
  var cuM = caret([[0, "C2_MOTION", 104, pill.x0 + 76]], { name: "CURSOR_M", flat: true, color: "#FFFFFF", on: 6.70, off: TAP });
  var R = pillRig(CX, PY, T0, "_M");
  for (var m = 0; m < PL.length; m++) {
    var L = PL[m];
    if (L.name == "PILL_BUTTON" || L.name == "PILL_ARROW") {
      P(L, "transform/anchorPoint").setValue([bx, PY]);
      P(L, "transform/position").setValue([bx, PY]);
      exl(L, "transform/scale", "var u=time-" + TAP + ",s=100;if(u>0)s=u<0.07?100-6*u/0.07:94+6*SP(u-0.07,0.12);[s,s]");
    }
    if (L.name == "TAP_RIPPLE") { adopt(L, R); continue; }
    if (L.name == "BEHIND_GOLD") exl(L, "transform/opacity", "var u=time-" + TAP + ";value*cl((time-" + T0 + ")/0.3)*(1+(u>0?1.2*Math.exp(-u*7):0))");
    else exl(L, "transform/opacity", "value*cl((time-" + T0 + ")/0.16)");
    adopt(L, R);
  }
  adopt(mo, R);
  adopt(cuM, R);

  // "aqui embaixo" + chevron que quica para baixo
  var aq = line(["aqui", "embaixo"], { size: 40, w: 520, small: true, color: "#D6D6D6", track: 0, y: 852, gap: 11 }, CX);
  aq[0].name = "C2_AQUI"; aq[1].name = "C2_EMBAIXO";
  wordIn(aq[0], 7.42, { dy: 24, dz: 40, fade: 0.14, d: 0.3 });
  wordIn(aq[1], 7.78, { dy: 24, dz: 40, fade: 0.14, d: 0.3 });
  var TCH = 7.92;
  var chev = shapeLayer("CHEVRON", true);
  var cc = kids(grp(root(chev)));
  path(cc, [[-16, -8], [0, 8], [16, -8]], false);
  stroke(cc, GOLD, 3.5, 100);
  xf(chev, { pos: [CX, 900, 0] });
  exl(chev, "transform/position", "var p=SP(time-" + TCH + ",0.25);value+[0,-30*(1-p),0]+[0,time>" + (TCH + 0.6) + "?8*Math.abs(Math.sin((time-" + (TCH + 0.6) + ")*3.4)):0,0]");
  exl(chev, "transform/opacity", "100*cl((time-" + TCH + ")/0.12)");
  style(chev, "outerGlow", { color: hexa(GOLD), opacity: 50, size: 10 });

  bokeh(floaterA(44, { name: "FG_GLASS", sx: 1840, sy: 110, sw: 720, z: -650, rz: 100, vx: -24, vy: 6, op: 88, spin: 5, t0: 7.6,
    opk: [[0, 0], [7.8, 0], [8.2, 1, "io"]] }), 30);

  rigCam({
    pos: [[CUT1, [CX - 1100, 300, 0]], [4.62, [CX - 230, 296, 0], "out"], [4.70, [CX - 220, 298, 0], "lin"], [5.80, [CX + 120, 306, 0], "io"],
      [6.30, [CX - 120, 440, 0], "saas"], [6.50, [CX - 100, 470, 0], "lin"], [6.90, [CX, 630, 0], "saas"], [7.36, [CX + 20, 640, 0], "lin"],
      [8.20, [960, 540, 0], "saas"], [PART, [962, 540, 0], "lin"]],
    rot: [[CUT1, [1, -18, 0]], [4.62, [1.2, -5, 0], "out"], [5.80, [0.8, -2, 0], "io"], [6.30, [2.5, 6, 0], "saas"], [6.50, [2.4, 5.6, 0], "lin"],
      [6.90, [1.4, -3, 0], "saas"], [7.36, [1.4, -3.4, 0], "lin"], [8.20, [0.6, 1.4, 0], "saas"], [PART, [0.6, 2.2, 0], "lin"]],
    dist: [[CUT1, 1100], [4.62, 720, "out"], [4.70, 725, "lin"], [5.80, 780, "io"], [6.30, 1250, "saas"], [6.50, 1240, "lin"], [6.90, 960, "saas"], [7.36, 940, "lin"],
      [8.20, 1600, "saas"], [PART, 1540, "lin"]],
    // rack focus: a pílula vai para o vidro de trás (z 800) no toque e volta
    focus: [[0, 0]],
    shake: [[6.44, 5], [6.76, 6], [TAP, 7]],
    aperture: 105
  });
  TR = 8.40; qc(); qcObj();
  finish();
})();

// =====================================================================
// PART_C — comp principal: as cenas em sequência, corte seco no pico do whip, fade nos últimos 0.4 s
// =====================================================================
(function () {
  var M = app.project.items.addComp("PART_C", W, H, 1, PART, FPS);
  M.bgColor = [0, 0, 0];
  app.run("comp.settings", { comp: M.id, shutterAngle: 270, shutterPhase: -135, motionBlurSamples: 32, adaptiveSampleLimit: 128 });
  M.motionBlur = true;
  var names = ["C1_PERCEBE", "C2_CTA"], T = [0, CUT1, PART];
  var items = {};
  for (var i = 1; i <= app.project.numItems; i++) items[app.project.item(i).name] = app.project.item(i);
  for (var j = 0; j < names.length; j++) {
    var L = M.layers.add(items[names[j]]);
    L.startTime = 0;
    L.inPoint = T[j];
    L.outPoint = T[j + 1];
    L.motionBlur = true;
    writeLn("PART_C " + names[j] + " " + L.inPoint + "–" + L.outPoint);
  }
  var fd = M.layers.addSolid([0, 0, 0], "FADE_OUT", W, H, 1, PART);
  P(fd, "transform/opacity").expression = LIB + "100*cl((time-" + FADE0 + ")/0.4)";
  writeLn("PART_C fade " + FADE0 + "–" + PART);
})();
