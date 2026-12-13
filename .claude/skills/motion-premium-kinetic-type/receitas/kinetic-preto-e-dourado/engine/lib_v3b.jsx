// demo-motion / STYLE FRAMES V3b — extensões sobre ../v3/lib.jsx (que entra inteiro antes deste arquivo)
// still 3D do Blender (RGBA) posicionado pela caixa do alfa (BB, gerado por bbox.py):
// o: x,y = centro do objeto na tela; ph (altura na tela) ou pw (largura); z; rz; op
var QOBJ = [];
function still3d(rel, o) {
  var bb = BB[rel];
  if (!bb) throw new Error("sem still " + rel);
  var F = foot(ROOT + "assets/3d/" + rel + ".png");
  if (!F.__interp) { app.run("file.interpretFootage", { items: [F.id], alpha: "straight" }); F.__interp = true; }
  var L = C.layers.add(F);
  L.threeDLayer = true;
  L.motionBlur = true;
  L.name = o.name || rel;
  var bw = bb[2] - bb[0], bh = bb[3] - bb[1];
  var k = o.ph ? o.ph / bh : o.pw / bw;
  var ox = ((bb[0] + bb[2]) / 2 - bb[4] / 2) * k, oy = ((bb[1] + bb[3]) / 2 - bb[5] / 2) * k;
  var z = o.z || 0, kz = CAMZ / (z + CAMZ), s = k * 100 / kz;
  xf(L, { pos: [960 + (o.x - ox - 960) / kz, 540 + (o.y - oy - 540) / kz, z], scale: [s, s, s], rz: o.rz, op: o.op });
  L.__box = [o.x - bw * k / 2, o.y - bh * k / 2, o.x + bw * k / 2, o.y + bh * k / 2];
  L.__w = bw * k; L.__h = bh * k;
  if (!o.noqc) QOBJ.push(L);
  return L;
}

// QC extra: objetos 3D dentro do quadro (sem cortar, salvo bleed) e sem encostar em texto
function qcObj(pad) {
  pad = pad || 16;
  var bad = 0;
  for (var i = 0; i < QOBJ.length; i++) {
    var b = QOBJ[i].__box;
    if (!QOBJ[i].__bleed && (b[0] < 40 || b[1] < 20 || b[2] > W - 40 || b[3] > H - 20)) { writeLn("QC " + C.name + " OBJ_BORDA '" + QOBJ[i].name + "' " + b.join(",")); bad++; }
    for (var j = 0; j < QCL.length; j++) {
      if (QOBJ[i].__allow && QOBJ[i].__allow[QCL[j].name]) continue;
      var t = rectOf(QCL[j]);
      if (b[0] < t[2] + pad && t[0] < b[2] + pad && b[1] < t[3] + pad && t[1] < b[3] + pad) { writeLn("QC " + C.name + " OBJ_SOBRE '" + QOBJ[i].name + "' x '" + QCL[j].name + "'"); bad++; }
    }
  }
  writeLn("QC " + C.name + (bad ? " obj " + bad + " problema(s)" : " obj ok") + " (" + QOBJ.length + " objetos)");
  QOBJ = [];
}
