// EXAMPLE PART (5.0 s): scene 1 light 0–2.50 typed kicker + word-by-word headline; scene 2 dark 2.50–5.00 big lit word with spring.
// Pattern copied from demo-motion v6 part-a (A1_HOOK / A2_LOGOS). Times = LOCAL part time; in a real piece take them from words json
// (word enters 1–5 frames before it is spoken). Every scene: stage + drifting leaks/flares + glass floaters (DOF) + text + rigCam + qc + finish.
var CUT1 = 2.50;

// ---------- S1 light ----------
newComp("S1_HOOK", "light");
KEYT = [];
(function () {
  stageLight({ leaks: [ { x: 1840, y: 60, w: 1300, h: 900, op: 42, rz: -20 }, { x: 60, y: 1080, w: 1200, h: 700, op: 28, rz: 15 }, { c: GOLD_HI, x: 1500, y: 980, w: 900, h: 420, op: 20 } ], hy: 500 });
  for (var i = 0; i < 3; i++) exl(C.layer("LEAK_" + i), "transform/position", "value+[DR(36,.32," + i + "),DR(22,.27," + (i + 2) + ")]");
  floaterA(30, { name: "FG_GLASS", sx: 1800, sy: 1010, sw: 680, z: -500, rz: 30, vx: -40, vy: -12, spin: 6, t0: 1.0 });
  floaterA(10, { name: "BG_GLASS", sx: 1600, sy: 230, sw: 360, z: 4200, rz: -20, op: 75, vx: -30, t0: 1.0 });

  var k1 = type("Você sabia que", { serif: true, size: 92, w: 360, x: 0, y: 0, color: PAL.kicker });
  k1.name = "S1_L1";
  var WS = ["este", "vídeo", "é", "novo"], WT = [1.05, 1.28, 1.55, 1.70];
  var Ls = line(WS, { size: 158, w: 800, y: 612, gap: 36 }, 960, [{}, {}, { serif: true, size: 170, w: 360 }, { serif: true, size: 170, w: 360 }]);
  place(k1, 960 - k1.__w / 2, 410, 0);
  typeOn(k1, "Você sabia que", sched([[0.20, "Você"], [0.50, " sabia"], [0.80, " que"]], 0.045));
  var slots = [[0, "S1_L1", 92, k1.__x0]];
  for (var j = 0; j < WS.length; j++) {
    Ls[j].name = "S1_W" + j;
    typeOn(Ls[j], WS[j], sched([[WT[j], WS[j]]], 0.035));
    wordIn(Ls[j], WT[j], { dx: 46, dz: 40, fade: 0.1, d: 0.32 });
    slots.push([WT[j], "S1_W" + j, j < 2 ? 158 : 170, Ls[j].__x0]);
  }
  KEYT.push(0.0);
  caret(slots, { on: 0, off: CUT1 });
  var x0 = k1.__x0;
  rigCam({
    pos: [[0, [x0 + 110, 405, 0]], [0.5, [x0 + 130, 410, 0], "io"], [1.2, [900, 480, 0], "io"], [2.1, [960, 540, 0], "io"], [2.36, [962, 540, 0], "lin"], [CUT1, [1700, 560, 0], "in"]],
    rot: [[0, [4, -14, 0]], [1.2, [2, -6, 0], "io"], [2.1, [1.2, -2.2, 0], "io"], [2.36, [1.2, -2.4, 0], "lin"], [CUT1, [1, -16, 0], "in"]],
    dist: [[0, 1000], [0.5, 1060, "io"], [1.2, 1400, "io"], [2.1, 1600, "io"], [2.36, 1600, "lin"], [CUT1, 1480, "in"]],
    aperture: 120
  });
  TR = 2.2; qc();
  finish();
})();

// ---------- S2 dark ----------
newComp("S2_IMPACT", "dark");
KEYT = [];
(function () {
  stageDark({ px: 960, py: 540, pop: 7, flares: [ { x: 1900, y: 1080, w: 900, h: 520, op: 34, rz: -25 }, { x: 0, y: 0, w: 700, h: 380, op: 14, rz: 20 } ],
    arc: { x: 1700, y: 1180, d: 1500, k: 0.5, t0: 52, t1: 72, rz: -12, op: 60 } });
  for (var i = 0; i < 2; i++) exl(C.layer("FLARE_" + i), "transform/position", "value+[DR(40,.3," + i + "),DR(25,.25," + (i + 1) + ")]");
  dust(14, 1200, 2600, [-300, -100, 2300, 1000], [12, 32]);
  floaterA(44, { name: "FG_GLASS", sx: 150, sy: 130, sw: 640, z: -400, rz: 160, vx: 70, vy: 14, op: 85, t0: 3.0 });

  var kick = type("feito com", { serif: true, size: 64, w: 360, x: 0, y: 0, color: "#FFFFFF", lo: "#8A8A8A", hi: "#E8E8E8", bevel: false, shadow: 50 });
  kick.name = "S2_KICK";
  var big = type("direção", { size: 190, w: 800, x: 0, y: 0 });
  var acc = type("de verdade", { serif: true, size: 110, w: 360, x: 0, y: 0, grad: [[0, GOLD_DEEP], [0.5, GOLD], [1, GOLD_HI]], bevel: false });
  place(kick, 960 - kick.__w / 2, 380, 0);
  place(big, 960 - big.__w / 2, 600, 0);
  place(acc, 960 - acc.__w / 2, 780, 0);
  typeOn(kick, "feito com", sched([[2.55, "feito"], [2.80, " com"]], 0.035));
  caret([[0, "S2_KICK", 64, kick.__x0]], { on: CUT1, off: 3.05 });
  wordIn(big, 3.05, { spring: true, dy: 64, dz: 140, blur: 18, fade: 0.12 });
  wordIn(acc, 3.70, { dy: 26, dz: 40, fade: 0.2, d: 0.35, blur: 10 });
  rigCam({
    pos: [[CUT1, [300, 380, 0]], [2.85, [960, 390, 0], "out"], [3.05, [965, 400, 0], "io"], [3.40, [960, 560, 0], "saas"], [4.6, [960, 600, 0], "io"], [PART, [962, 600, 0], "lin"]],
    rot: [[CUT1, [0, -12, 0]], [2.85, [0.5, -4, 0], "out"], [3.40, [0.8, 2, 0], "saas"], [4.6, [0.6, -1, 0], "io"], [PART, [0.6, -1.1, 0], "lin"]],
    dist: [[CUT1, 1050], [2.85, 860, "out"], [3.05, 900, "io"], [3.40, 1300, "saas"], [4.6, 1600, "io"], [PART, 1610, "lin"]],
    aperture: 110
  });
  TR = 4.5; qc();
  finish();
})();

// ---------- MAIN: scenes in sequence, hard cuts on the whip peak ----------
(function () {
  var MC = app.project.items.addComp("MAIN", W, H, 1, PART, FPS);
  MC.bgColor = [0, 0, 0];
  app.run("comp.settings", { comp: MC.id, shutterAngle: 270, shutterPhase: -135, motionBlurSamples: 32, adaptiveSampleLimit: 128 });
  MC.motionBlur = true;
  var names = ["S1_HOOK", "S2_IMPACT"], T = [0, CUT1, PART], items = {};
  for (var i = 1; i <= app.project.numItems; i++) items[app.project.item(i).name] = app.project.item(i);
  for (var j = 0; j < names.length; j++) {
    var L = MC.layers.add(items[names[j]]);
    L.startTime = 0; L.inPoint = T[j]; L.outPoint = T[j + 1];
    L.motionBlur = true;   // precomp layer switch must be ON or scene motion blur is lost
    writeLn("MAIN " + names[j] + " " + L.inPoint + "-" + L.outPoint);
  }
})();
