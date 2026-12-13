// demo-motion V2 / PART_B — 9.60–18.20 s da timeline (516 quadros a 60 fps). Tempo local = timeline − 9.60.
// Porta os style frames: v3 SF_05 (agente automático, claro) e SF_06 (lockup + cronômetro, escuro);
// B3 (ícones de vidro + pílulas visionOS, escuro) usa o mesmo kit (lib.jsx) sem style frame próprio.
// Gerar: ./run.sh   (prep.py -> work/_prep.jsx; concatena lib.jsx + lib_v3b.jsx + layout.jsx + part_lib.jsx + este arquivo)
// Cortes secos no pico de cada chicote de câmera: 3.16 · 5.84; entra saindo do whip da part-a; whip de saída 8.44–8.60.

var CUT1 = 3.16, CUT2 = 5.84;

// =====================================================================
// B1 — (claro) 0.00–3.16: "É um agente de motion design totalmente automático."
// orb 3D pousa no "agente" com onda de choque; "É um" é apagado e vira "motion design"; "totalmente" é apagado e redigitado como "automático."
// =====================================================================
newComp("B1_AGENTE", "light");
KEYT = [];
(function () {
  stageLight({ leaks: [
    { x: 0, y: 1080, w: 1300, h: 800, op: 55, rz: 20 },
    { x: 1920, y: 0, w: 1000, h: 600, op: 45, rz: -20 }
  ], hx: 760, hy: 520 });
  for (var i = 0; i < 2; i++) exl(C.layer("LEAK_" + i), "transform/position", "value+[DR(40,.3," + i + "),DR(24,.26," + (i + 1) + ")]");
  floaterA(55, { name: "BG_GLASS", sx: 1680, sy: 170, sw: 340, z: 4200, rz: 30, op: 75, vx: -25, spin: 4, t0: 1.5 });

  // orb: um pouco atrás do plano do texto (z = 220) para o rack focus ter o que fazer; mesmo tamanho de tela do SF_05
  var OX = 650, OY = 530, OZ = 220, TA = 0.42;
  var core = blob("ORB_CORE", { c: GOLD, x: OX, y: OY, w: 360, h: 360, op: 40, blur: 90, mode: BlendingMode.MULTIPLY });
  exl(core, "transform/opacity", "value*cl((time-" + TA + ")/0.3)");
  var shd = blob("ORB_SHADOW", { c: "#000000", x: OX, y: 960, w: 520, h: 60, op: 18, blur: 40 });
  exl(shd, "transform/opacity", "value*cl((time-" + (TA + 0.1) + ")/0.3)");
  var orb = seqL("orb", "1+48*E('out',(time-0.30)/2.8)", { name: "ORB3D", tin: 0.30 });
  sprite(orb, atScreen({ sx: OX, sy: OY, sw: 780, z: OZ }));
  mono(orb, { contrast: 10, bright: 4 });
  // pouso: vem do fundo girando, mola pesada; depois flutua
  exl(orb, "transform/position", "var p=SP(time-" + (TA - 0.12) + ",0.34);value+[-160*(1-p),-60*(1-p),1400*(1-p)]+[0,9*Math.sin(time*1.9),0]");
  exl(orb, "transform/opacity", "100*cl((time-" + (TA - 0.12) + ")/0.12)");
  exl(orb, "transform/rotation", "var p=SP(time-" + (TA - 0.12) + ",0.34);-40*(1-p)+3*Math.sin(time*0.9)");
  // anel dourado: onda de choque no pouso que assenta como órbita (o anel do SF_05); segundo pulso no "automático."
  var rings = [[TA + 0.08, 330, 60, 1], [2.44, 470, 0, 0.9]];
  for (var r = 0; r < rings.length; r++) {
    var R = rings[r];
    var sw = shapeLayer("SHOCK_" + r, true);
    var swc = kids(grp(root(sw)));
    ell(swc, 260);
    stroke(swc, GOLD, r ? 3 : 4, 100);
    xf(sw, { pos: [OX, OY, OZ * 0.5], rx: 72, ry: -8 });
    exl(sw, "transform/scale", "var s=40+" + (R[1] - 40) + "*E('out',(time-" + R[0] + ")/" + R[3] + ");[s,s,s]");
    exl(sw, "transform/opacity", "var u=(time-" + R[0] + ")/" + R[3] + ";time<" + R[0] + "?0:" + R[2] + "+(95-" + R[2] + ")*(1-cl(u))");
    exl(sw, "transform/rotation", "time*8");
  }

  // texto: coluna do SF_05 (X = 1140)
  var X = 1140;
  var k1 = type("É um", { size: 40, w: 600, small: true, x: X + 4, y: 388, color: "#7A7A7D", track: 60, noqc: true });
  k1.name = "B1_K1";
  var S1 = sched([[0.14, "É"], [0.24, " um"]], 0.04);
  var BS1 = [0.60, 0.64, 0.68, 0.72, 0.76];
  for (var b = 0; b < BS1.length; b++) { S1.push([BS1[b], 4 - b]); KEYT.push(BS1[b]); }
  typeOn(k1, "É um", S1);
  var k2 = type("motion design", { size: 40, w: 600, small: true, x: X + 4, y: 388, color: "#7A7A7D", track: 60 });
  k2.name = "B1_K2";
  typeOn(k2, "motion design", sched([[0.94, "motion"], [1.26, " design"]], 0.034));

  var ag = type("agente", { size: 210, w: 800, x: X - 8, y: 588, maxW: 660 });
  ag.name = "B1_AGENTE";
  wordIn(ag, TA, { spring: true, dy: 70, dz: 160, blur: 20, fade: 0.1 });

  var T1 = "totalmente", T2 = "automático.";
  var au = type(T2, { serif: true, size: 150, w: 360, x: X, y: 812, maxW: 660 });
  au.name = "B1_AUTO";
  var SZ = au.__size;
  var tt = type(T1, { serif: true, size: SZ, w: 360, x: X, y: 812, noqc: true });
  tt.name = "B1_TOTAL";
  var ST = sched([[1.76, T1]], 0.034);
  var BS2 = [];
  for (var c = 0; c < T1.length; c++) { var tb = 2.22 + c * 0.02; BS2.push(tb); ST.push([Math.round(tb * 1000) / 1000, T1.length - 1 - c]); KEYT.push(tb); }
  typeOn(tt, T1, ST);
  // letras apagadas viram fantasmas que sobem e desfocam
  for (var g = 0; g < T1.length; g += 2) {
    var idx = T1.length - 1 - g, te = BS2[g];
    var rr = measure(T1.substring(0, idx), { serif: true, size: SZ, w: 360 });
    var gl = type(T1.charAt(idx), { serif: true, size: SZ, w: 360, x: 0, y: 0, noqc: true, shadow: 4 });
    gl.name = "GHOST_" + g;
    place(gl, X + rr.left + rr.width, 812, 0);
    exl(gl, "transform/opacity", "time<" + te + "?0:20*Math.exp(-(time-" + te + ")*3.2)");
    exl(gl, "transform/position", "var u=Math.max(0,time-" + te + ");value+[" + (6 + g * 2) + "*E('out',u/0.5),-80*u," + (60 + g * 16) + "*E('out',u/0.6)]");
    var kb = fx(gl, "Gaussian Blur", { blurriness: 0 });
    exl(gl, "effects/#" + kb + "/blurriness", "time<" + te + "?0:4+18*(time-" + te + ")");
  }
  typeOn(au, T2, sched([[2.44, T2]], 0.034));
  KEYT.push(0);
  caret([[0, "B1_K1", 40, X + 4], [0.94, "B1_K2", 40, X + 4], [1.76, "B1_TOTAL", tt.__size, X], [2.44, "B1_AUTO", tt.__size, X]], { on: 0, off: CUT1 });

  // primeiro plano extremo: vidro muito desfocado entrando pelas bordas
  floaterA(12, { name: "FG_GLASS_A", sx: 1880, sy: 1080, sw: 620, z: -500, rz: 120, vx: -30, vy: -10, op: 92, spin: 8, t0: 2.9,
    opk: [[0, 1], [1.6, 1], [1.9, 0, "io"], [2.6, 0], [2.9, 1, "io"]] });
  floaterA(48, { name: "FG_GLASS_B", sx: 80, sy: 70, sw: 600, z: -500, rz: -40, vx: 24, vy: 6, op: 90, spin: -6, t0: 2.9 });

  rigCam({
    pos: [[0, [260, 470, 0]], [0.30, [1300, 430, 0], "out"], [0.40, [1310, 434, 0], "lin"], [0.80, [1180, 520, 0], "saas"], [1.60, [1200, 540, 0], "io"],
      [2.20, [1330, 690, 0], "io"], [2.44, [1335, 692, 0], "lin"], [2.92, [960, 540, 0], "saas"], [3.00, [962, 540, 0], "lin"], [CUT1, [1700, 560, 0], "in"]],
    rot: [[0, [1, -18, 0]], [0.30, [1.5, 4, 0], "out"], [0.40, [1.5, 4.2, 0], "lin"], [0.80, [1, 8, 0], "saas"], [1.60, [0.8, 5, 0], "io"],
      [2.20, [0.2, 3, 0], "io"], [2.44, [0.2, 3, 0], "lin"], [2.92, [0.6, 2.4, 0], "saas"], [3.00, [0.6, 2.2, 0], "lin"], [CUT1, [1, -16, 0], "in"]],
    dist: [[0, 1200], [0.30, 820, "out"], [0.40, 830, "lin"], [0.80, 1250, "saas"], [1.60, 1300, "io"], [2.20, 1050, "io"], [2.44, 1040, "lin"], [2.92, 1600, "saas"], [3.00, 1600, "lin"], [CUT1, 1480, "in"]],
    // rack focus: texto -> orb (atrás) no pouso -> texto
    focus: [[0, 0], [0.45, 0], [0.70, OZ, "io"], [0.88, OZ, "lin"], [1.10, 0, "io"]],
    shake: [[TA, 7]],
    aperture: 140
  });
  TR = 2.98; qc();
  finish();
})();

// =====================================================================
// B2 — (escuro) 3.16–5.84: lockup "Ele cria animações / como esta / em minutos" + cronômetro com contador DENTRO do mostrador
// =====================================================================
newComp("B2_MINUTOS", "dark");
KEYT = [];
(function () {
  stageDark({ px: 1460, py: 560, pop: 9, flares: [
    { x: 1920, y: 1080, w: 900, h: 500, op: 22, rz: -25 },
    { x: 0, y: 0, w: 800, h: 400, op: 10 }
  ] });
  for (var i = 0; i < 2; i++) exl(C.layer("FLARE_" + i), "transform/position", "value+[DR(40,.3," + i + "),DR(25,.25," + (i + 1) + ")]");
  dust(14, 1200, 2600, [-300, -100, 2300, 1000], [10, 28]);

  // cronômetro: entra no "em" (4.98) com mola pesada vindo da direita/fundo; o contador corre no "minutos" (5.18)
  var TS = 4.98, TM = 5.18;
  var ENT = "var p=SP(time-" + (TS - 0.06) + ",0.34);value+[640*(1-p),80*(1-p),420*(1-p)]";
  var OPIN = "value*cl((time-" + (TS - 0.06) + ")/0.1)";
  var SWH = 880, SWX = 1452, SWY = 548;
  var sw = img(Z + "stopwatch_dial.png", { name: "STOPWATCH", x: SWX, y: SWY, z: 0, h: SWH });
  mono(sw, { contrast: 14 });
  sw.inPoint = TS - 0.08;
  exl(sw, "transform/position", ENT);
  exl(sw, "transform/rotationY", "var p=SP(time-" + (TS - 0.06) + ",0.34);-34*(1-p)+2*Math.sin(time*1.1)");
  var s = sw.__s / 100;
  var dcx = SWX + (907 - 820) * s, dcy = SWY + (1041 - 969) * s, winW = 874 * s, winH = 1034 * s;
  var ks = fx(sw, "CC Light Sweep", { center: [0.3, 0.35], direction: -35, width: 160, sweepIntensity: 35, edgeIntensity: 0, lightColor: [1, 1, 1, 1] });
  exl(sw, "effects/#" + ks + "/center", "[-0.2+1.3*E('io',(time-" + (TM + 0.1) + ")/0.8),0.35]");
  // ponteiro de luz dourado correndo dentro do aro (rastro = motion blur)
  var hand = shapeLayer("SWEEP_HAND", true);
  var hc = kids(grp(root(hand)));
  ell(hc, winW * 0.86, winH * 0.86);
  stroke(hc, GOLD_HI, 5, 100);
  var ht = hc.addProperty("ADBE Vector Filter - Trim");
  ht.property("ADBE Vector Trim End").setValue(7);
  xf(hand, { pos: [dcx, dcy, -6] });
  hand.inPoint = TS - 0.08;
  exl(hand, "transform/position", ENT);
  exl(hand, "transform/opacity", OPIN);
  exl(hand, "transform/rotation", "var u=Math.max(0,time-" + TM + ");120+u*300+540*E('out',u/0.5)");
  hand.blendingMode = BlendingMode.ADD;
  fx(hand, "Glow", { threshold: 10, radius: 18, intensity: 1.6 });
  // dígitos: largura <= 56% da janela -> bem dentro do mostrador
  var NS = 120, maxDW = winW * 0.56;
  var dg = type("04:12", { size: NS, w: 800, x: 0, y: 0, tabular: true, track: -6, noqc: true });
  dg.name = "COUNTER";
  if (dg.__w > maxDW) {
    NS = Math.floor(NS * maxDW / dg.__w);
    app.run("layer.setText", { comp: C.id, layer: dg.__id, size: NS });
    var r1 = dg.sourceRectAtTime(0, false);
    dg.__w = r1.width; dg.__left = r1.left;
  }
  var BL = dcy + NS * 0.34;
  place(dg, dcx - dg.__w / 2, BL, -14);
  dg.inPoint = TS - 0.08;
  dg.property("ADBE Text Properties").property("ADBE Text Document").expression = LIB +
    "var v=Math.round(252*E('out',(time-" + TM + ")/0.4));var m=Math.floor(v/60),s=v%60;'0'+m+':'+(s<10?'0':'')+s";
  exl(dg, "transform/position", ENT);
  exl(dg, "transform/opacity", OPIN);
  var mn = type("min", { size: 28, w: 600, small: true, justify: "center", x: dcx, y: BL + 56, z: -14, color: "#BDBDBD", track: 120, noqc: true });
  mn.inPoint = TS - 0.08;
  exl(mn, "transform/position", ENT);
  exl(mn, "transform/opacity", OPIN);
  var pulse = blob("DIAL_PULSE", { c: GOLD, x: dcx, y: dcy, w: winW * 0.7, h: winH * 0.6, op: 0, blur: 90, mode: BlendingMode.SCREEN });
  exl(pulse, "transform/opacity", "var u=time-" + (TM + 0.4) + ";u<0?0:40*Math.exp(-u*4)");
  writeLn("B2 digitos " + NS + "px largura " + Math.round(dg.__w) + " (max " + Math.round(maxDW) + ") janela " + Math.round(winW) + "x" + Math.round(winH));

  // lockup do SF_06: uma coluna, alinhada à esquerda, três níveis
  var X = 150;
  var l1 = type("Ele cria animações", { size: 58, w: 560, small: true, x: X + 4, y: 352, color: "#C9C9C9", track: -12 });
  l1.name = "B2_L1";
  typeOn(l1, "Ele cria animações", sched([[3.22, "Ele"], [3.44, " cria"], [3.72, " animações"]], 0.034));
  var co = type("como", { serif: true, size: 132, w: 360, x: X + 2, y: 504 });
  co.name = "B2_COMO";
  place(co, X + 2, 504, 0);
  var es = type("esta", { serif: true, size: 132, w: 360, x: 0, y: 504 });
  es.name = "B2_ESTA";
  place(es, co.__x1 + 132 * 0.24, 504, 0);
  var em = type("em", { serif: true, size: 150, w: 360, x: X + 4, y: 716 });
  em.name = "B2_EM";
  var mi = type("minutos", { size: 196, w: 800, x: 0, y: 716, maxW: 850 - em.__w });
  mi.name = "B2_MIN";
  place(mi, X + 4 + em.__w + 34, 716, 0);
  wordIn(co, 4.34, { dy: 40, dz: 80, blur: 14, fade: 0.16, d: 0.4 });
  wordIn(es, 4.66, { dy: 40, dz: 80, blur: 14, fade: 0.16, d: 0.4 });
  wordIn(em, 4.98, { dy: 40, dz: 80, blur: 14, fade: 0.16, d: 0.4 });
  wordIn(mi, TM, { spring: true, dy: 80, dz: 180, blur: 22, fade: 0.1 });
  KEYT.push(CUT1);
  caret([[0, "B2_L1", 58, X + 4]], { on: CUT1, off: 4.34 });

  floaterA(20, { name: "FG_GLASS", sx: 70, sy: 1040, sw: 560, z: -450, rz: 60, vx: 20, vy: -6, op: 85, spin: 6, t0: 5.6,
    opk: [[0, 0], [4.9, 0], [5.3, 1, "io"]] });
  rigCam({
    pos: [[CUT1, [-260, 380, 0]], [3.46, [480, 395, 0], "out"], [3.56, [488, 398, 0], "lin"], [4.30, [560, 500, 0], "io"], [4.40, [566, 520, 0], "out"],
      [4.90, [600, 600, 0], "io"], [5.30, [960, 540, 0], "saas"], [5.70, [968, 540, 0], "lin"], [CUT2, [1700, 560, 0], "in"]],
    rot: [[CUT1, [1, -18, 0]], [3.46, [1, -5, 0], "out"], [4.30, [0.8, -3, 0], "io"], [4.90, [0.6, 3, 0], "io"], [5.30, [0.5, -1.6, 0], "saas"], [5.70, [0.5, -1.9, 0], "lin"], [CUT2, [1, -16, 0], "in"]],
    dist: [[CUT1, 1150], [3.46, 880, "out"], [3.56, 885, "lin"], [4.30, 1080, "io"], [4.40, 1020, "out"], [4.90, 1100, "io"], [5.30, 1660, "saas"], [5.70, 1630, "lin"], [CUT2, 1480, "in"]],
    focus: [[0, 0]],
    shake: [[TM, 9], [TS + 0.3, 4]],
    aperture: 105
  });
  TR = 5.66; qc();
  finish();
})();

// =====================================================================
// B3 — (escuro) 5.84–8.60: "com motion blur, narração e efeitos sonoros." — três ícones de vidro cromado,
// cada um com sua pílula de vidro visionOS onde o rótulo é digitado; a câmera viaja de um para o outro e recua
// =====================================================================
newComp("B3_RECURSOS", "dark");
KEYT = [];
(function () {
  stageDark({ px: 960, py: 520, pop: 8, flares: [
    { x: 0, y: 1080, w: 900, h: 500, op: 24, rz: 20 },
    { x: 1920, y: 0, w: 800, h: 380, op: 14 }
  ], arc: { x: 960, y: 1240, d: 1900, k: 0.42, t0: 40, t1: 60, rz: 0, op: 40 } });
  for (var i = 0; i < 2; i++) exl(C.layer("FLARE_" + i), "transform/position", "value+[DR(40,.3," + i + "),DR(25,.25," + (i + 1) + ")]");
  dust(16, 1200, 2600, [-300, -100, 2300, 1000], [10, 28]);
  floaterA(30, { name: "BG_GLASS", sx: 1640, sy: 200, sw: 300, z: 4200, rz: 10, op: 70, vx: -20, spin: 5, t0: 8.4 });

  var CX = [440, 960, 1480], CY = 420, CW = 300, PY = 716;
  var TT = [6.02, 6.92, 7.76];
  var LB = ["motion blur", "narração", "efeitos sonoros"];
  var WD = [[[6.02, "motion"], [6.40, " blur"]], [[6.92, "narração"]], [[7.76, "efeitos"], [8.14, " sonoros"]]];
  // tamanho único dos rótulos: a pílula mais larga cabe na coluna (480 px) com folga
  var LS = 50, wmax = 0;
  for (var q = 0; q < 3; q++) { var mr = measure(LB[q], { size: LS, w: 560, track: -14 }); if (mr.width > wmax) wmax = mr.width; }
  if (wmax + 120 > 460) LS = Math.floor(LS * (460 - 120) / wmax);
  writeLn("B3 rótulos " + LS + "px (maior " + Math.round(wmax) + ")");

  // entradas de cada ícone (cada uma diz o que é): 0 = chega de lado com rastro de motion blur, 1 = sobe e pulsa como voz, 2 = estoura e solta ondas de som
  var ENT = [
    "var p=SP(time-" + TT[0] + ",0.16);value+[-900*(1-p),0,0]",
    "var p=SP(time-" + TT[1] + ",0.25);value+[0,220*(1-p),260*(1-p)]",
    "var p=SP(time-" + TT[2] + ",0.22);value+[0,40*(1-p),600*(1-p)]"
  ];
  var CH = [];
  for (var j = 0; j < 3; j++) {
    var cg = blob("CHIP_GLOW_" + j, { c: GOLD, x: CX[j], y: CY + 10, w: CW * 1.1, h: CW * 0.9, op: 0, blur: 80, mode: BlendingMode.SCREEN });
    exl(cg, "transform/opacity", "var u=time-" + (TT[j] + 0.12) + ";u<0?0:14+30*Math.exp(-u*3.5)");
    var ch = img(Z + "chip_" + j + ".png", { name: "CHIP_" + j, x: CX[j], y: CY, z: 0, w: CW });
    ch.inPoint = TT[j] - 0.1;
    mono(ch, { contrast: 22, bright: 6 });
    fx(ch, "Tritone", { highlights: hexa("#FFFFFF"), midtones: hexa("#9A8A6E"), shadows: hexa("#000000"), blend: 55 });
    var kls = fx(ch, "CC Light Sweep", { center: [0.4, 0.3], direction: -32, width: 50, sweepIntensity: 45, edgeIntensity: 0, lightColor: [1, 1, 1, 1] });
    exl(ch, "effects/#" + kls + "/center", "[-0.3+1.6*E('io',(time-" + (TT[j] + 0.25) + ")/0.6),0.3]");
    exl(ch, "transform/position", ENT[j] + "+[0,7*Math.sin(time*1.7+" + j * 1.9 + "),0]");
    exl(ch, "transform/opacity", "100*cl((time-" + (TT[j] - 0.06) + ")/0.08)");
    exl(ch, "transform/rotationY", "9*Math.sin(time*1.1+" + j * 1.3 + ")");
    if (j == 1) exl(ch, "transform/scale", "var u=time-" + (TT[1] + 0.3) + ",k=0;if(u>0&&u<0.7)k=3.5*Math.abs(Math.sin(u*22))*Math.exp(-u*2.5);[value[0]+k,value[1]+k,value[2]]");
    if (j == 2) exl(ch, "transform/scale", "var u=time-8.14,k=0;if(u>0)k=-6*Math.exp(-u*9)*Math.cos(u*30);[value[0]+k,value[1]+k,value[2]]");
    CH.push(ch);
  }
  // ondas de som douradas saindo do alto-falante no "sonoros"
  for (var w = 0; w < 3; w++) {
    var wv = shapeLayer("SOUND_WAVE_" + w, true);
    var wc = kids(grp(root(wv)));
    ell(wc, CW * 0.9);
    var wtr = wc.addProperty("ADBE Vector Filter - Trim");
    wtr.property("ADBE Vector Trim Start").setValue(38);
    wtr.property("ADBE Vector Trim End").setValue(62);
    stroke(wc, GOLD_HI, 4, 100);
    var t0w = 8.14 + w * 0.09;
    xf(wv, { pos: [CX[2] + 10, CY, -4], rz: -90 });
    exl(wv, "transform/scale", "var u=Math.max(0,time-" + t0w + ");var s=60+110*E('out',u/0.7);[s,s,s]");
    exl(wv, "transform/opacity", "var u=time-" + t0w + ";u<0?0:90*(1-cl(u/0.7))");
    wv.blendingMode = BlendingMode.ADD;
    fx(wv, "Glow", { threshold: 10, radius: 16, intensity: 1.4 });
  }

  // pílulas (cada cursor só vive enquanto a sua pílula digita)
  var OFF = [TT[1], TT[2], DUR];
  for (var k = 0; k < 3; k++) pillTyped("_" + k, CX[k], PY, LB[k], WD[k], { size: LS, h: Math.round(LS * 2.1), t0: TT[k] - 0.02, off: OFF[k], goldOp: 34 });

  floaterA(44, { name: "FG_GLASS", sx: 1800, sy: 1030, sw: 620, z: -450, rz: 40, vx: -24, vy: -8, op: 88, spin: 7, t0: 8.4,
    opk: [[0, 0], [7.9, 0], [8.3, 1, "io"]] });
  floaterA(20, { name: "FG_GLASS_B", sx: 90, sy: 60, sw: 480, z: -450, rz: 200, vx: 16, op: 80, spin: -5, t0: 8.4,
    opk: [[0, 0], [7.9, 0], [8.3, 1, "io"]] });

  rigCam({
    pos: [[CUT2, [-500, 560, 0]], [6.12, [CX[0], 570, 0], "out"], [6.20, [CX[0] + 6, 572, 0], "lin"], [6.66, [CX[0] + 60, 576, 0], "io"],
      [6.94, [CX[1], 576, 0], "saas"], [7.50, [CX[1] + 60, 580, 0], "io"], [7.78, [CX[2], 580, 0], "saas"], [8.12, [CX[2] - 30, 576, 0], "io"],
      [8.40, [960, 540, 0], "saas"], [8.44, [962, 540, 0], "lin"], [PART, [1750, 600, 0], "in"]],
    rot: [[CUT2, [1, -18, 0]], [6.12, [1.5, -4, 0], "out"], [6.66, [1.2, -2, 0], "io"], [6.94, [1, 3, 0], "saas"], [7.50, [1, 1.5, 0], "io"],
      [7.78, [1, 5, 0], "saas"], [8.12, [1, 3.5, 0], "io"], [8.40, [0.6, 0, 0], "saas"], [8.44, [0.6, 0.2, 0], "lin"], [PART, [1, 16, -2], "in"]],
    dist: [[CUT2, 1300], [6.12, 900, "out"], [6.20, 905, "lin"], [6.66, 960, "io"], [6.94, 920, "saas"], [7.50, 980, "io"], [7.78, 900, "saas"], [8.12, 960, "io"],
      [8.40, 1600, "saas"], [8.44, 1590, "lin"], [PART, 1300, "in"]],
    focus: [[0, 0]],
    shake: [[TT[0] + 0.12, 8], [8.14, 5]],
    aperture: 120
  });
  TR = 8.42; qc();
  finish();
})();

// =====================================================================
// PART_B — comp principal: as cenas em sequência, cortes secos no pico dos chicotes
// =====================================================================
(function () {
  var M = app.project.items.addComp("PART_B", W, H, 1, PART, FPS);
  M.bgColor = [0, 0, 0];
  app.run("comp.settings", { comp: M.id, shutterAngle: 270, shutterPhase: -135, motionBlurSamples: 32, adaptiveSampleLimit: 128 });
  M.motionBlur = true;
  var names = ["B1_AGENTE", "B2_MINUTOS", "B3_RECURSOS"], T = [0, CUT1, CUT2, PART];
  var items = {};
  for (var i = 1; i <= app.project.numItems; i++) items[app.project.item(i).name] = app.project.item(i);
  for (var j = 0; j < names.length; j++) {
    var L = M.layers.add(items[names[j]]);
    L.startTime = 0;
    L.inPoint = T[j];
    L.outPoint = T[j + 1];
    L.motionBlur = true;
    writeLn("PART_B " + names[j] + " " + L.inPoint + "–" + L.outPoint);
  }
})();
