// Marca do filme. Troque este arquivo a cada projeto: geometria do SVG que o modelo gerou, âncoras e desenho.
// O exemplo é a BRUMA do filme de referência. Contrato usado pelas cenas:
//   LOGO { x, y, w, h }                     caixa do lockup, em unidades do SVG
//   logoCanvas(ctx, escala, ox, oy, cor)    pinta o lockup inteiro numa cor sólida
//   vetorCanvas(ctx, escala, ox, oy, p)     contornos, alças e âncoras, com p de 0 a 1
// Marca: disco e palavra saídos do GPT 2.6 em SVG, posicionados lado a lado.
export const LOGO = { x: 0, y: 0, w: 1928, h: 418 };
const KD = 207 / 432, DXP = 438, DYP = -292;
const P_TOPO = 'M80 512a432 432 0 0 1 864 0Z';
const FAIXAS = [[530, 56], [614, 40], [688, 28], [756, 20], [821, 13], [882, 6], [940, 1]];
const P_PAL = [
  'M46 292H131V556H46Z',
  'M196 406a150 150 0 1 1 0 300 150 150 0 1 1 0-300Zm0 85a65 65 0 1 0 0 130 65 65 0 1 0 0-130Z',
  'M352 699V554a143 143 0 0 1 143-143v84a59 59 0 0 0-57 59v145Z',
  'M505 411h86v167a43 43 0 0 0 86 0V411h88v167a130 130 0 0 1-260 0Z',
  'M773 699V530A122 122 0 0 1 974 437A122.5 122.5 0 0 1 1176 530V699H1090V530A36.5 36.5 0 0 0 1017 530V699H931V530A36 36 0 0 0 859 530V699Z',
  'M1334 406a150 150 0 1 1 0 300 150 150 0 1 1 0-300Zm0 85a65 65 0 1 0 0 130 65 65 0 1 0 0-130Z',
  'M1360 411h130v288h-86V491h-44Z',
];
const pD = (x, y) => [(x - 80) * KD, (y - 80) * KD], pW = (x, y) => [x + DXP, y + DYP];
const corda = y => Math.sqrt(Math.max(0, 432 * 432 - (y - 512) * (y - 512)));
const ANCORAS = [
  ...[[80, 512], [512, 80], [944, 512]].map(q => pD(...q)),
  ...FAIXAS.flatMap(([y, h]) => [[512 - corda(y), y], [512 + corda(y), y], [512 + corda(y + h), y + h], [512 - corda(y + h), y + h]]).map(q => pD(...q)),
  ...[[46, 292], [131, 292], [196, 406], [346, 556], [196, 706], [46, 556], [196, 491], [261, 556], [196, 621], [131, 556],
    [352, 699], [352, 554], [495, 411], [495, 495], [438, 554], [438, 699],
    [505, 411], [591, 411], [591, 578], [634, 621], [677, 578], [677, 411], [765, 411], [765, 578], [635, 708], [505, 578],
    [773, 699], [773, 530], [895, 408], [974, 437], [1053, 408], [1176, 530], [1176, 699], [1090, 699], [1090, 530], [1053, 494], [1017, 530], [1017, 699], [931, 699], [931, 530], [895, 494], [859, 530], [859, 699],
    [1334, 406], [1484, 556], [1334, 706], [1184, 556], [1334, 491], [1399, 556], [1334, 621], [1269, 556], [1360, 411], [1490, 411], [1490, 699], [1404, 699], [1404, 491], [1360, 491]].map(q => pW(...q)),
];
const ALCAS = [
  ...[[196, 406, 83, 0], [346, 556, 0, 83], [196, 706, 83, 0], [1334, 406, 83, 0], [1184, 556, 0, 83], [1334, 706, 83, 0], [895, 408, 67, 0], [635, 708, 72, 0]].map(([x, y, a, c]) => [...pW(x, y), a, c]),
  [...pD(512, 80), 238 * KD, 0],
];
function marcaFill(ctx, cor) {
  ctx.fillStyle = cor;
  ctx.save(); ctx.scale(KD, KD); ctx.translate(-80, -80); ctx.fill(new Path2D(P_TOPO));
  const cl = new Path2D(); cl.arc(512, 512, 432, 0, 7); ctx.save(); ctx.clip(cl); for (const [y, h] of FAIXAS) ctx.fillRect(80, y, 864, h); ctx.restore(); ctx.restore();
  ctx.save(); ctx.translate(DXP, DYP); for (const q of P_PAL) ctx.fill(new Path2D(q), 'evenodd'); ctx.restore();
}
export function vetorCanvas(ctx, s, ox, oy, p) {
  ctx.setTransform(s, 0, 0, s, ox, oy); ctx.strokeStyle = 'rgba(110,180,240,' + (.9 * p) + ')';
  ctx.save(); ctx.scale(KD, KD); ctx.translate(-80, -80); ctx.lineWidth = 1.6 / (s * KD); ctx.stroke(new Path2D(P_TOPO));
  for (const [y, h] of FAIXAS) { const a = corda(y), c = corda(y + h); ctx.beginPath(); ctx.moveTo(512 - a, y); ctx.lineTo(512 + a, y); ctx.lineTo(512 + c, y + h); ctx.lineTo(512 - c, y + h); ctx.closePath(); ctx.stroke(); }
  ctx.restore();
  ctx.save(); ctx.translate(DXP, DYP); ctx.lineWidth = 1.6 / s; for (const q of P_PAL) ctx.stroke(new Path2D(q)); ctx.restore();
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.lineWidth = 1;
  ctx.strokeStyle = 'rgba(150,205,250,' + (.8 * p) + ')'; ctx.fillStyle = '#9fd0f5';
  ALCAS.slice(0, Math.floor(ALCAS.length * p)).forEach(([x, y, a, c]) => { const X = ox + x * s, Y = oy + y * s, A = a * s, C = c * s; ctx.beginPath(); ctx.moveTo(X - A, Y - C); ctx.lineTo(X + A, Y + C); ctx.stroke(); for (const k of [-1, 1]) { ctx.beginPath(); ctx.arc(X + k * A, Y + k * C, 3, 0, 7); ctx.fill(); } });
  ctx.fillStyle = '#6cb4e4'; ctx.strokeStyle = '#04070f';
  const n = Math.floor(ANCORAS.length * p);
  for (let i = 0; i < n; i++) { const [x, y] = ANCORAS[i], X = ox + x * s, Y = oy + y * s; ctx.fillRect(X - 3, Y - 3, 6, 6); ctx.strokeRect(X - 3, Y - 3, 6, 6); }
}
export function logoCanvas(ctx, s, ox, oy, cor = '#fff') {
  ctx.setTransform(s, 0, 0, s, ox, oy); marcaFill(ctx, cor); ctx.setTransform(1, 0, 0, 1, 0, 0);
}
