// demo-motion V2 / PART_A — 0.00–9.60 s da timeline (576 quadros a 60 fps). Tempo local = timeline − 0.
// Porta os style frames: v3 SF_01 (hook claro), v3b SF_02B (Claude e GrokBOT), SF_03B (compu|tador + iPhone), SF_04B (Pelo celular + pílula).
// Gerar: ./run.sh   (prep.py -> work/_prep.jsx; concatena lib.jsx + lib_v3b.jsx + part_lib.jsx + este arquivo)
// Cortes secos claro/escuro no pico de cada chicote de câmera: 2.70 · 5.08 · 7.86; whip de saída 9.44–9.60.

var CUT1 = 2.70, CUT2 = 5.08, CUT3 = 7.86;

// =====================================================================
// S1 — HOOK (claro) 0.00–2.70: "Você sabia que / este vídeo foi feito|" — o cursor dourado digita a frase
// =====================================================================
newComp("A1_HOOK", "light");
KEYT = [];
(function () {
  stageLight({ leaks: [
    { x: 1840, y: 60, w: 1300, h: 900, op: 70, rz: -20 },
    { x: 60, y: 1080, w: 1200, h: 700, op: 45, rz: 15 },
    { c: GOLD_HI, x: 1500, y: 980, w: 900, h: 420, op: 30 }
  ], hy: 500 });
  for (var i = 0; i < 3; i++) exl(C.layer("LEAK_" + i), "transform/position", "value+[DR(36,.32," + i + "),DR(22,.27," + (i + 2) + ")]");
  floaterA(30, { name: "FG_GLASS", sx: 1800, sy: 1010, sw: 680, z: -500, rz: 30, vx: -40, vy: -12, spin: 6, t0: 1.5 });
  floaterA(10, { name: "BG_GLASS", sx: 1600, sy: 230, sw: 360, z: 4200, rz: -20, op: 75, vx: -30, t0: 1.5 });

  var k1 = type("Você sabia que", { serif: true, size: 92, w: 360, justify: "left", x: 0, y: 0, color: "#3A3A3C" });
  k1.name = "S1_L1";
  var Ls = line(["este", "vídeo", "foi", "feito"], { size: 158, w: 800, y: 612, gap: 36 }, 960, [{}, {}, { serif: true, size: 170, w: 360 }, { serif: true, size: 170, w: 360 }]);
  place(k1, 960 - k1.__w / 2, 410, 0);
  typeOn(k1, "Você sabia que", sched([[0.80, "Você"], [1.22, " sabia"], [1.56, " que"]], 0.045));
  var WT = [1.80, 2.00, 2.28, 2.46], WS = ["este", "vídeo", "foi", "feito"], slots = [[0, "S1_L1", 92, k1.__x0]];
  for (var j = 0; j < 4; j++) {
    Ls[j].name = "S1_W" + j;
    typeOn(Ls[j], WS[j], sched([[WT[j], WS[j]]], 0.035));
    wordIn(Ls[j], WT[j], { dx: 46, dz: 40, fade: 0.1, d: 0.32 });
    slots.push([WT[j], "S1_W" + j, j < 2 ? 158 : 170, Ls[j].__x0]);
  }
  KEYT.push(0.0);
  caret(slots, { on: 0, off: CUT1 });

  var x0 = k1.__x0;
  rigCam({
    pos: [[0, [x0 + 110, 405, 0]], [0.8, [x0 + 130, 410, 0], "io"], [1.8, [900, 480, 0], "io"], [2.46, [960, 540, 0], "io"], [2.52, [962, 540, 0], "lin"], [CUT1, [1700, 560, 0], "in"]],
    rot: [[0, [4, -14, 0]], [1.8, [2, -6, 0], "io"], [2.46, [1.2, -2.2, 0], "io"], [2.52, [1.2, -2.4, 0], "lin"], [CUT1, [1, -16, 0], "in"]],
    dist: [[0, 1000], [0.8, 1060, "io"], [1.8, 1400, "io"], [2.46, 1600, "io"], [2.52, 1600, "lin"], [CUT1, 1480, "in"]],
    aperture: 120
  });
  TR = 2.6; qc();
  finish();
})();

// =====================================================================
// S2 — HOOK (escuro) 2.70–5.08: "feito inteiro pelo / [logo] Claude e [logo] GrokBOT"
// =====================================================================
newComp("A2_LOGOS", "dark");
KEYT = [];
(function () {
  stageDark({ px: 960, py: 540, pop: 7, flares: [
    { x: 1900, y: 1080, w: 900, h: 520, op: 34, rz: -25 },
    { x: 0, y: 0, w: 700, h: 380, op: 14, rz: 20 }
  ], arc: { x: 1700, y: 1180, d: 1500, k: 0.5, t0: 52, t1: 72, rz: -12, op: 60 } });
  for (var i = 0; i < 2; i++) exl(C.layer("FLARE_" + i), "transform/position", "value+[DR(40,.3," + i + "),DR(25,.25," + (i + 1) + ")]");
  dust(14, 1200, 2600, [-300, -100, 2300, 1000], [12, 32]);
  floaterA(44, { name: "FG_GLASS", sx: 150, sy: 130, sw: 640, z: -400, rz: 160, vx: 70, vy: 14, op: 85, t0: 3.5, tout: 4.97 });

  var BASE = 640, SZ = LAY02.size;
  var kick = type("feito inteiro pelo", { serif: true, size: 64, w: 360, justify: "left", x: 0, y: 0, color: "#FFFFFF", lo: "#8A8A8A", hi: "#E8E8E8", bevel: false, shadow: 50 });
  kick.name = "S2_KICK";
  var cl = type("Claude", { size: SZ, w: 800, x: 0, y: BASE });
  var ee = type("e", { serif: true, size: SZ * 0.62, w: 360, x: 0, y: BASE, color: "#FFFFFF", lo: "#7A7A7A", hi: "#CFCFCF", bevel: false, shadow: 50 });
  var gk = type("GrokBOT", { size: SZ, w: 800, x: 0, y: BASE });
  var LH = SZ * LAY02.logo, CY = BASE - SZ * 0.36;
  var bc = SB["logo_claude/60"], bg = SB["logo_grok/60"];
  var wc = (bc[2] - bc[0]) * LH / (bc[3] - bc[1]), wg = (bg[2] - bg[0]) * LH / (bg[3] - bg[1]);
  var g1 = SZ * LAY02.g1, g2 = SZ * LAY02.g2;
  var total = wc + g1 + cl.__w + g2 + ee.__w + g2 + wg + g1 + gk.__w;
  var x = 960 - total / 2;
  var xc = x + wc / 2; x += wc + g1;
  place(cl, x, BASE, 0); x += cl.__w + g2;
  place(ee, x, BASE, 0); x += ee.__w + g2;
  var xg = x + wg / 2; x += wg + g1;
  place(gk, x, BASE, 0);
  place(kick, 960 - kick.__w / 2, 360, 0);
  var cxL = (xc - wc / 2 + cl.__x1) / 2, cxR = (xg - wg / 2 + gk.__x1) / 2;

  // a frase continua: "feito" já está lá no corte, "inteiro" e "pelo" entram na palavra
  typeOn(kick, "feito inteiro pelo", [[0, 5]].concat(sched([[2.72, " inteiro"], [3.18, " pelo"]], 0.035, 5)));
  KEYT.push(CUT1);
  caret([[0, "S2_KICK", 64, kick.__x0]], { on: CUT1, off: 3.44 });

  var TC = 3.42, TG = 4.32, TE = 3.92;
  var core1 = blob("CORE_C", { c: GOLD, x: xc, y: CY, w: LH * 1.3, h: LH * 1.3, op: 26, blur: 60, mode: BlendingMode.SCREEN });
  var core2 = blob("CORE_G", { c: GOLD, x: xg, y: CY, w: LH * 1.3, h: LH * 1.3, op: 26, blur: 60, mode: BlendingMode.SCREEN });
  exl(core1, "transform/opacity", "value*cl((time-" + (TC + 0.1) + ")/0.4)");
  exl(core2, "transform/opacity", "value*cl((time-" + (TG + 0.1) + ")/0.4)");
  var lc = seqL("logo_claude", "1+(time-" + (TC - 0.06) + ")*60", { name: "LOGO_CLAUDE3D", tin: TC - 0.06 });
  placeBB(lc, "logo_claude/60", { x: xc, y: CY, ph: LH });
  var lg = seqL("logo_grok", "1+(time-" + (TG - 0.06) + ")*60", { name: "LOGO_GROK3D", tin: TG - 0.06 });
  placeBB(lg, "logo_grok/60", { x: xg, y: CY, ph: LH });
  var LGS = [lc, lg], LT = [TC, TG];
  for (var j = 0; j < 2; j++) {
    fx(LGS[j], "Brightness & Contrast", { brightness: 10, contrast: 16 });
    var k = fx(LGS[j], "CC Light Sweep", { center: [0.4, 0.3], direction: -32, width: 60, sweepIntensity: 40, edgeIntensity: 0, lightColor: [1, 1, 1, 1] });
    exl(LGS[j], "effects/#" + k + "/center", "[-0.3+1.6*E('io',(time-" + (LT[j] + 0.42) + ")/0.7),0.3]");
    exl(LGS[j], "transform/position", "value+[0,6*Math.sin(time*2.1+" + (j * 1.3) + "),0]");
  }
  wordIn(cl, TC, { spring: true, dy: 64, dz: 140, blur: 18, fade: 0.12 });
  wordIn(ee, TE, { dy: 26, dz: 40, fade: 0.2, d: 0.35 });
  wordIn(gk, TG, { spring: true, dy: 64, dz: 140, blur: 18, fade: 0.12 });

  rigCam({
    pos: [[CUT1, [300, 380, 0]], [3.00, [960, 372, 0], "out"], [3.40, [975, 385, 0], "io"], [3.72, [cxL, 560, 0], "saas"], [4.22, [cxL + 70, 562, 0], "lin"],
      [4.56, [cxR, 560, 0], "saas"], [4.76, [960, 540, 0], "io"], [4.95, [960, 540, 0], "lin"], [CUT2, [960, 548, 0], "in"]],
    rot: [[CUT1, [0, -12, 0]], [3.05, [0.5, -4, 0], "out"], [3.42, [0.6, -2, 0], "io"], [3.72, [0.8, 3, 0], "saas"], [4.22, [0.8, 2, 0], "lin"],
      [4.56, [0.8, -3, 0], "saas"], [4.76, [0.6, 0, 0], "io"], [4.95, [0.6, 0.6, 0], "lin"], [CUT2, [0, 5, 0], "in"]],
    dist: [[CUT1, 1050], [3.00, 860, "out"], [3.40, 900, "io"], [3.72, 1160, "saas"], [4.22, 1110, "lin"], [4.56, 1160, "saas"], [4.76, 1600, "io"], [4.95, 1560, "lin"], [CUT2, 760, "in"]],
    aperture: 110
  });
  TR = 4.9; qc(); qcObj(10);
  finish();
})();

// =====================================================================
// S3 — CENA 2 (claro) 5.08–7.86: "Nenhum editor. / Nem mesmo um / compu|tador" (backspace) + iPhone 3D entra no lugar do computador
// =====================================================================
newComp("A3_COMPUTADOR", "light");
KEYT = [];
(function () {
  stageLight({ leaks: [
    { x: 1900, y: 1060, w: 1300, h: 800, op: 60, rz: 25 },
    { x: 0, y: -40, w: 1000, h: 520, op: 35, rz: -10 }
  ], hx: 1300, hy: 520 });
  for (var i = 0; i < 2; i++) exl(C.layer("LEAK_" + i), "transform/position", "value+[DR(40,.3," + i + "),DR(24,.26," + (i + 1) + ")]");
  floaterA(20, { name: "FG_GLASS", sx: 30, sy: 40, sw: 520, z: -250, rz: 200, vx: 40, t0: 6.5 });
  var X = 168;
  var sm = type("Nenhum editor.", { size: 54, w: 600, small: true, x: X, y: 362, color: "#9C9C9F", track: -10 });
  sm.name = "S3_SMALL";
  var l2 = type("Nem mesmo um", { size: 128, w: 800, x: 0, y: 0 });
  l2.name = "S3_L2";
  place(l2, X, 540, 0);
  var SZ3 = 196, WORD = "computador";
  var l3 = type(WORD, { size: SZ3, w: 800, x: 0, y: 0 });
  l3.name = "S3_L3";
  place(l3, X, 770, 0);
  writeLn("S3 computador largura " + Math.round(l3.__w) + " x1=" + Math.round(l3.__x1));
  typeOn(sm, "Nenhum editor.", sched([[5.16, "Nenhum"], [5.40, " editor."]], 0.035));
  typeOn(l2, "Nem mesmo um", sched([[6.08, "Nem"], [6.22, " mesmo"], [6.48, " um"]], 0.035));
  var S = sched([[6.68, WORD]], 0.04);
  var BS = [7.30, 7.37, 7.44, 7.51, 7.58];
  for (var b = 0; b < BS.length; b++) { S.push([BS[b], WORD.length - 1 - b]); KEYT.push(BS[b]); }
  typeOn(l3, WORD, S);
  // letras apagadas viram fantasmas: sobem, recuam em Z e desfocam (a mais recente ainda visível)
  for (var g = 0; g < BS.length; g++) {
    var idx = WORD.length - 1 - g, te = BS[g];
    var r = measure(WORD.substring(0, idx), { size: SZ3, w: 800 });
    var gl = type(WORD.charAt(idx), { size: SZ3, w: 800, x: 0, y: 0, noqc: true, shadow: 4 });
    gl.name = "GHOST_" + WORD.charAt(idx);
    place(gl, X + r.left + r.width, 770, 0);
    exl(gl, "transform/opacity", "time<" + te + "?0:44*Math.exp(-(time-" + te + ")*2.6)");
    exl(gl, "transform/position", "var u=Math.max(0,time-" + te + ");value+[" + (8 + g * 3) + "*E('out',u/0.5),-70*u," + (40 + g * 30) + "*E('out',u/0.6)]");
    var kb = fx(gl, "Gaussian Blur", { blurriness: 0 });
    exl(gl, "effects/#" + kb + "/blurriness", "time<" + te + "?0:3+16*(time-" + te + ")");
  }
  KEYT.push(CUT2);
  caret([[0, "S3_SMALL", 54, X], [6.08, "S3_L2", 128, X], [6.68, "S3_L3", SZ3, X]], { on: CUT2, off: CUT3 });

  // o iPhone entra no lugar do computador (sequência Blender girando de verdade), com mola pesada
  var PX = LAY03.x, PY = 518, PHH = 860, TP = 7.30, PZ = 150;
  var shd = blob("PHONE_SHADOW", { c: "#000000", x: PX + 10, y: PY + PHH / 2 + 26, w: PHH * 0.46, h: 56, op: 22, blur: 40 });
  exl(shd, "transform/opacity", "value*cl((time-" + (TP + 0.15) + ")/0.35)");
  exl(shd, "transform/position", "var p=SP(time-" + TP + ",0.34);value+[700*(1-p),0]");
  var ph = seqL("iphone", "1+(time-" + TP + ")*34", { name: "IPHONE3D", tin: TP });
  placeBB(ph, "iphone/15", { x: PX, y: PY, ph: PHH, z: PZ, rz: 2 });
  exl(ph, "transform/position", "var p=SP(time-" + TP + ",0.34);value+[760*(1-p),140*(1-p),-120*(1-p)]+[0,-20*(time-" + TP + "),0]");
  exl(ph, "transform/rotationY", "var p=SP(time-" + TP + ",0.34);value-26*(1-p)");
  exl(ph, "transform/rotation", "var p=SP(time-" + TP + ",0.34);value+9*(1-p)");

  rigCam({
    pos: [[CUT2, [380, 360, 0]], [5.55, [420, 350, 0], "out"], [5.95, [470, 352, 0], "lin"], [6.20, [680, 460, 0], "io"], [6.60, [800, 560, 0], "io"], [7.10, [900, 640, 0], "io"], [7.30, [910, 640, 0], "lin"],
      [7.65, [960, 540, 0], "saas"], [7.72, [962, 541, 0], "lin"], [CUT3, [1650, 560, 0], "in"]],
    rot: [[CUT2, [2, -10, 0]], [5.60, [1.5, -5, 0], "out"], [7.10, [1, -2, 0], "io"], [7.30, [1, -2.2, 0], "lin"], [7.65, [1, -3.2, 0], "saas"], [7.72, [1, -3.4, 0], "lin"], [CUT3, [1, -17, 0], "in"]],
    dist: [[CUT2, 1300], [5.55, 640, "out"], [5.95, 700, "lin"], [6.20, 1200, "io"], [6.60, 1420, "io"], [7.10, 1300, "io"], [7.30, 1300, "lin"], [7.65, 1600, "saas"], [7.72, 1600, "lin"], [CUT3, 1500, "in"]],
    focus: [[0, 0], [7.36, 0], [7.70, 70, "io"]],
    aperture: 115
  });
  TR = 7.7; qc(); qcObj();
  finish();
})();

// =====================================================================
// S4 — CENA 2 (escuro) 7.86–9.60: "Pelo celular," + iPhone + pílula de vidro digitando "você manda ele fazer." -> toque no botão -> whip de saída
// =====================================================================
newComp("A4_CELULAR", "dark");
KEYT = [];
(function () {
  stageDark({ px: 1200, py: 560, pop: 8, flares: [
    { x: 0, y: 1080, w: 900, h: 500, op: 26, rz: 20 },
    { x: 1920, y: 0, w: 700, h: 360, op: 12 }
  ] });
  for (var i = 0; i < 2; i++) exl(C.layer("FLARE_" + i), "transform/position", "value+[DR(40,.3," + i + "),DR(25,.25," + (i + 1) + ")]");
  dust(12, 1200, 2600, [-300, -100, 2300, 1000], [10, 28]);
  var PX = LAY04.x, PY = LAY04.y, PHH = LAY04.h;
  var pg = blob("PHONE_GLOW", { c: GOLD, x: PX + 60, y: PY + 120, w: 700, h: 600, op: 10, blur: 200, mode: BlendingMode.SCREEN });
  var ph = seqL("iphone", "30+(time-" + CUT3 + ")*17", { name: "IPHONE3D", tin: 0 });
  placeBB(ph, "iphone/45", { x: PX, y: PY, ph: PHH, z: 25 });
  exl(ph, "transform/position", "value+[0,8*Math.sin(time*1.6),0]");

  // "Pelo celular," palavra a palavra (Newsreader Italic, 3D)
  var HS = 150, hx = LAY04.headX;
  var w1 = type("Pelo", { serif: true, size: HS, w: 360, x: 0, y: 0 });
  var w2 = type("celular,", { serif: true, size: HS, w: 360, x: 0, y: 0 });
  place(w1, hx, LAY04.head, 0);
  place(w2, w1.__x1 + HS * 0.24, LAY04.head, 0);
  wordIn(w1, 7.92, { dy: 40, dz: 70, blur: 12, fade: 0.16, d: 0.4 });
  wordIn(w2, 8.04, { dy: 40, dz: 70, blur: 12, fade: 0.16, d: 0.4 });

  // pílula: nasce no "você" (8.70) com mola, digita a frase, o botão afunda no fim
  var T0 = 8.66, TP = 9.46;
  var t = type("você manda ele fazer.", { size: 66, w: 560, x: 0, y: 0, flat: true, lit: false, color: "#FFFFFF", track: -14 });
  t.name = "S4_PILLTXT";
  var bd = 154, pw = 84 + t.__w + 34 + bd + 13, PYL = LAY04.pill;
  var pcx = LAY04.pillX + pw / 2;
  var n0 = C.numLayers;
  var gold = blob("BEHIND_GOLD", { c: GOLD, x: pcx + pw / 2 - 120, y: PYL, w: 460, h: 220, op: 55, blur: 70, mode: BlendingMode.SCREEN });
  var pill = glassPill({ x: pcx, y: PYL, w: pw, h: 180, button: true, blur: 50 });
  var PL = [];
  for (var q = 1; q <= C.numLayers - n0; q++) PL.push(C.layer(q));
  var bx = pill.x1 - 13 - (180 - 26) / 2;
  t.moveToBeginning();
  place(t, pill.x0 + 84, PYL + 66 * 0.35, 0);
  typeOn(t, "você manda ele fazer.", sched([[8.70, "você"], [8.90, " manda"], [9.12, " ele"], [9.26, " fazer."]], 0.035));
  var cu = caret([[0, "S4_PILLTXT", 66, pill.x0 + 84]], { flat: true, color: "#FFFFFF", on: 8.70, off: DUR });
  var R = pillRig(pcx, PYL, T0);
  for (var m = 0; m < PL.length; m++) {
    var L = PL[m];
    if (L.name == "PILL_BUTTON" || L.name == "PILL_ARROW") {
      P(L, "transform/anchorPoint").setValue([bx, PYL]);
      P(L, "transform/position").setValue([bx, PYL]);
      exl(L, "transform/scale", "var u=time-" + TP + ",s=100;if(u>0)s=u<0.07?100-6*u/0.07:94+6*SP(u-0.07,0.12);[s,s]");
    }
    if (L.name == "BEHIND_GOLD") exl(L, "transform/opacity", "var u=time-" + TP + ";value*cl((time-" + T0 + ")/0.3)*(1+(u>0?1.2*Math.exp(-u*7):0))");
    else exl(L, "transform/opacity", "value*cl((time-" + T0 + ")/0.16)");
    adopt(L, R);
  }
  adopt(t, R);
  adopt(cu, R);
  ph.__allow = { "S4_PILLTXT": true };

  floaterA(44, { name: "FG_GLASS", sx: 70, sy: 1050, sw: 560, z: -400, rz: 40, vx: 40, vy: -10, op: 80, t0: 8.7 });
  rigCam({
    pos: [[CUT3, [380, 560, 0]], [8.30, [940, 545, 0], "out"], [8.65, [960, 540, 0], "io"], [9.00, [960, 540, 0], "lin"], [9.40, [900, 660, 0], "io"], [9.44, [902, 661, 0], "lin"], [PART, [1750, 600, 0], "in"]],
    rot: [[CUT3, [1.5, -14, 0]], [8.30, [0.6, -2.5, 0], "out"], [8.65, [0, 0, 0], "io"], [9.00, [0, 0.4, 0], "lin"], [9.40, [0.8, 2.4, 0], "io"], [9.44, [0.8, 2.5, 0], "lin"], [PART, [1, 16, -2], "in"]],
    dist: [[CUT3, 1400], [8.30, 1600, "out"], [9.00, 1580, "lin"], [9.40, 1420, "io"], [9.44, 1415, "lin"], [PART, 1250, "in"]],
    aperture: 110
  });
  TR = 9.45; qc(); qcObj();
  finish();
})();

// =====================================================================
// PART_A — comp principal: as cenas em sequência, cortes secos no pico dos chicotes
// =====================================================================
(function () {
  var M = app.project.items.addComp("PART_A", W, H, 1, PART, FPS);
  M.bgColor = [0, 0, 0];
  app.run("comp.settings", { comp: M.id, shutterAngle: 270, shutterPhase: -135, motionBlurSamples: 32, adaptiveSampleLimit: 128 });
  M.motionBlur = true;
  var names = ["A1_HOOK", "A2_LOGOS", "A3_COMPUTADOR", "A4_CELULAR"], T = [0, CUT1, CUT2, CUT3, PART];
  var items = {};
  for (var i = 1; i <= app.project.numItems; i++) items[app.project.item(i).name] = app.project.item(i);
  for (var j = 0; j < names.length; j++) {
    var L = M.layers.add(items[names[j]]);
    L.startTime = 0;
    L.inPoint = T[j];
    L.outPoint = T[j + 1];
    // o motion blur das cenas só passa se a camada da precomp também tiver a chave ligada
    L.motionBlur = true;
    writeLn("PART_A " + names[j] + " " + L.inPoint + "–" + L.outPoint);
  }
})();
