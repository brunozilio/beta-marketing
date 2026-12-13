SC.sparks = (c, s, t, th) => { if (t < s.t0 || t > s.t1) return; const { v } = inout(s, t, .3, .3); for (const p of s.pts) { const e = back((t - s.t0 - (p.d || 0)) / .5, 2); if (e <= 0) continue; c.save(); c.translate(p.x, p.y + Math.sin((t + p.x) * 1.6) * 6); c.rotate((t - s.t0) * .3); crossSpark(c, 0, 0, p.r * cl(e, 0, 1.2), v, th); c.restore(); } };
SC.swoosh = (c, s, t, th) => { const { v } = inout(s, t, .6, .3); if (v <= 0) return; arcSwoosh(c, s.cx ?? 540, s.cy ?? 760, (s.r ?? 620) * lerp(.9, 1, v), th, v); };
SC.flash = (c, s, t) => { const d = t - s.t0; if (d < -.06 || d > .4) return; const a = d < 0 ? (d + .06) / .06 : 1 - eo(d / .4); c.save(); c.globalCompositeOperation = 'lighter'; c.globalAlpha = cl(a) * (s.a ?? .9); const g = c.createRadialGradient(540, 900, 50, 540, 900, 1300); g.addColorStop(0, '#FFFFFF'); g.addColorStop(1, '#9CCBF0'); c.fillStyle = g; c.fillRect(0, 0, W, H); c.restore(); };
SC.flip = () => { };
SC.title = (c, s, t, th) => { const { v } = inout(s, t, s.din || .35, s.dout || .25); if (v <= 0) return; for (const L of s.lines) { if (t < (L.t ?? s.t0)) continue; const e = eo5((t - (L.t ?? s.t0)) / .3); c.save(); c.globalAlpha = v * e; if (e < 1) c.filter = `blur(${((1 - e) * 12).toFixed(1)}px)`; txt(c, L.text, L.x ?? 540, L.y + (1 - e) * 22, L.font, L.col || (isLight(th) ? COL.navy : '#fff'), L.align || 'center', L.ls ?? 0, L.glow); c.restore(); } };

// ---------- V4: mesa (papéis), objetos recortados, capa, lower third, tipografia cinética ----------
const PAPER = '#F6F5F1';
function noiseTex(c, w, h, k = .05) { const d = c.getImageData(0, 0, w, h); for (let i = 0; i < d.data.length; i += 4) { const n = (Math.random() - .5) * 255 * k; d.data[i] += n; d.data[i + 1] += n; d.data[i + 2] += n; } c.putImageData(d, 0, 0); }
function bakePaper(s) {
  if (s._cv) return s._cv;
  const w = s.w || 760, h = s.h || 900, cv2 = document.createElement('canvas'); cv2.width = w; cv2.height = h; const p = cv2.getContext('2d');
  p.fillStyle = PAPER; p.fillRect(0, 0, w, h); noiseTex(p, w, h, .035);
  const g = p.createLinearGradient(0, 0, w, h); g.addColorStop(0, 'rgba(255,255,255,.35)'); g.addColorStop(1, 'rgba(0,0,0,.04)'); p.fillStyle = g; p.fillRect(0, 0, w, h);
  const M = 56; let y = M + 10;
  p.fillStyle = COL.navy; p.fillRect(M, y - 10, 46, 8); p.fillStyle = COL.blue; p.fillRect(M + 52, y - 10, 18, 8);
  if (s.kicker) { p.font = '500 22px "Geist Mono"'; p.letterSpacing = '5px'; p.fillStyle = '#7C879F'; p.textAlign = 'right'; p.fillText(s.kicker.toUpperCase(), w - M, y); p.textAlign = 'left'; }
  y += 74; p.letterSpacing = '-1px'; p.font = `500 ${s.tsize || 54}px Sentient`; p.fillStyle = COL.navy; p.fillText(s.title || '', M, y);
  if (s.sub) { y += 46; p.font = 'italic 500 30px Sentient'; p.fillStyle = '#6A7693'; p.letterSpacing = '0px'; p.fillText(s.sub, M, y); }
  y += 34; p.fillStyle = 'rgba(9,29,69,.85)'; p.fillRect(M, y, w - 2 * M, 2); y += 22;
  s._rows = [];
  for (const r of (s.rows || [])) {
    const big = r.big, rh = big ? 176 : 86; y += rh;
    if (r.l) { p.font = big ? '500 30px Inter' : '500 30px Inter'; p.letterSpacing = '0px'; p.fillStyle = '#5A6684'; p.fillText(r.l, M, big ? y - 130 : y - 22); }
    p.textAlign = 'right'; p.font = big ? '800 104px Inter' : '700 40px Inter'; p.letterSpacing = big ? '-4px' : '-1px'; p.fillStyle = r.col || COL.navy; p.fillText(r.v || '', w - M, big ? y - 14 : y - 20); p.textAlign = 'left';
    p.letterSpacing = '0px'; const vw = (p.measureText(r.v || '').width);
    s._rows.push({ y: big ? y - 14 : y - 20, h: big ? 104 : 40, x1: w - M, vw, r });
    p.strokeStyle = 'rgba(9,29,69,.12)'; p.setLineDash([3, 7]); p.lineWidth = 2; p.beginPath(); p.moveTo(M, y); p.lineTo(w - M, y); p.stroke(); p.setLineDash([]);
  }
  if (s.footer) { p.font = '500 20px "Geist Mono"'; p.letterSpacing = '3px'; p.fillStyle = '#9AA3B6'; p.fillText(s.footer.toUpperCase(), M, h - 44); }
  // barras de "código" decorativas
  p.fillStyle = 'rgba(9,29,69,.55)'; for (let i = 0; i < 36; i++) { const bw = (hash(i + (s.seed || 1)) > .5 ? 3 : 1.5); p.fillRect(w - M - 200 + i * 5.6, h - 64, bw, 26); }
  s._cv = cv2; return cv2;
}
function paperPose(s, t) {
  const din = s.din ?? .75, dout = s.dout ?? .35; const a = expoO((t - s.t0) / din), b = ei((t - (s.t1 - dout)) / dout);
  const from = s.from || 'down'; let dx = 0, dy = 0, rot = s.rot ?? -.035;
  const D = 1700;
  if (from === 'down') dy = (1 - a) * D; else if (from === 'left') dx = -(1 - a) * D; else if (from === 'right') dx = (1 - a) * D; else dy = -(1 - a) * D;
  rot += (1 - a) * (from === 'left' ? -.25 : .25);
  const to = s.out || 'up'; if (b > 0) { if (to === 'up') dy -= b * D; else if (to === 'left') dx -= b * D; else if (to === 'right') dx += b * D; else dy += b * D; rot += b * .2; }
  const drift = (t - s.t0) * (s.drift ?? 6);
  return { x: (s.x ?? 540) + dx, y: (s.y ?? 760) + dy - drift, rot: rot + Math.sin((t - s.t0) * .6) * .004, a: 1 };
}
SC.paper = (c, s, t, th) => {
  const cv2 = bakePaper(s), w = cv2.width, h = cv2.height; const P = paperPose(s, t); const sc = s.scale ?? 1;
  c.save(); c.translate(P.x, P.y); c.rotate(P.rot); c.scale(sc, sc);
  c.save(); c.shadowColor = 'rgba(16,28,56,.32)'; c.shadowBlur = 70; c.shadowOffsetX = 26; c.shadowOffsetY = 44; c.fillStyle = PAPER; c.fillRect(-w / 2, -h / 2, w, h); c.restore();
  c.save(); c.shadowColor = 'rgba(16,28,56,.25)'; c.shadowBlur = 8; c.shadowOffsetY = 3; c.drawImage(cv2, -w / 2, -h / 2); c.restore();
  // marca-texto
  for (const R of (s._rows || [])) {
    if (R.r.hl == null || t < R.r.hl) continue; const p = eo((t - R.r.hl) / .38);
    c.save(); c.globalCompositeOperation = 'multiply'; c.fillStyle = R.r.hlCol || '#8FD0F8';
    const x1 = -w / 2 + R.x1 + 14, x0 = x1 - R.vw - 28, yy = -h / 2 + R.y - R.h * .82, hh = R.h * 1.02;
    c.beginPath(); c.moveTo(x0, yy + 4); c.lineTo(x0 + (x1 - x0) * p, yy); c.lineTo(x0 + (x1 - x0) * p + 4, yy + hh - 2); c.lineTo(x0 - 3, yy + hh); c.closePath(); c.globalAlpha = .9; c.fill(); c.restore();
  }
  if (s.stamp && t > s.stamp.t) { const e = back((t - s.stamp.t) / .4, 2.2); c.save(); c.globalCompositeOperation = 'multiply'; c.globalAlpha = cl((t - s.stamp.t) / .08) * .92; c.translate(s.stamp.x ?? w * .18, s.stamp.y ?? h * .2); c.rotate(-.14); const k = lerp(2.4, 1, cl(e, 0, 1)); c.scale(k, k); c.strokeStyle = s.stamp.col || COL.blue; c.lineWidth = 6; c.font = '800 54px Inter'; c.letterSpacing = '4px'; const tw = c.measureText(s.stamp.text).width + 50; rr(c, -tw / 2, -46, tw, 84, 14); c.stroke(); c.fillStyle = s.stamp.col || COL.blue; c.textAlign = 'center'; c.fillText(s.stamp.text, 0, 18); c.restore(); }
  c.restore();
};
SC.obj = (c, s, t, th) => {
  const im = IMG[s.img]; if (!im) return;
  const din = s.din ?? .8, dout = s.dout ?? .35; const b = ei((t - (s.t1 - dout)) / dout);
  const size = s.size || 520, w = size, h = size * im.height / im.width;
  let x = s.x ?? 540, y = s.y ?? 760, rot = s.rot ?? 0, sc = 1, al = 1, blur = 0, lift = 0;
  if (s.from === 'drop') { const e = spring((t - s.t0) / din, 6.5, 10.5); lift = (1 - cl(e, 0, 1.3)) * 1200; rot += (1 - cl(e)) * .3; sc = lerp(1.08, 1, cl(e)); }
  else { const a = expoO((t - s.t0) / din); lift = (1 - a) * -1500; rot += (1 - a) * -.35; }
  if (s.to) { const e = expoIO((t - s.to.t) / (s.to.d || .7)); x = lerp(x, s.to.x ?? x, e); y = lerp(y, s.to.y ?? y, e); sc *= lerp(1, s.to.s ?? 1, e); }
  if (b > 0) { if (s.exit === 'down') lift -= b * 1600; else lift += b * 1600; rot += b * .3; }
  y -= lift; rot += Math.sin((t - s.t0) * .9) * .012;
  const light = isLight(th);
  c.save();
  // sombra de contato + sombra projetada (luz de cima-esquerda)
  if (s.shadow !== false) {
    const gnd = (s.y ?? 760) + h * .46, near = cl(1 - Math.max(0, lift) / 900);
    c.save(); c.globalAlpha = (light ? .42 : .6) * near; const g = c.createRadialGradient(x + 20, gnd, 4, x + 20, gnd, w * .5); g.addColorStop(0, light ? 'rgba(14,26,52,.55)' : 'rgba(0,0,0,.8)'); g.addColorStop(1, 'rgba(14,26,52,0)'); c.fillStyle = g; c.translate(0, gnd); c.scale(1, .16); c.beginPath(); c.arc(x + 20, 0, w * .5, 0, 7); c.fill(); c.restore();
    if (light) { c.save(); c.globalAlpha = .26 * near; c.globalCompositeOperation = 'multiply'; c.filter = 'blur(26px) brightness(0)'; c.translate(x + 40 + Math.max(0, lift) * .1, y + 50 + Math.max(0, lift) * .15); c.rotate(rot); c.drawImage(im, -w / 2, -h / 2, w, h); c.restore(); }
  }
  if (!light && s.glow !== false) { const g = c.createRadialGradient(x, y, 10, x, y, w * .8); g.addColorStop(0, 'rgba(40,159,231,.22)'); g.addColorStop(1, 'rgba(40,159,231,0)'); c.fillStyle = g; c.fillRect(x - w, y - w, w * 2, w * 2); }
  c.globalAlpha = al; c.translate(x, y); c.rotate(rot); c.scale(sc, sc); if (blur > .4) c.filter = `blur(${blur.toFixed(1)}px)`;
  c.drawImage(im, -w / 2, -h / 2, w, h); c.filter = 'none';
  if (s.sweep != null) { const p = (t - s.sweep) / .9; if (p > 0 && p < 1) { T.clearRect(0, 0, W, H); T.save(); T.drawImage(im, 0, 0, w, h); T.globalCompositeOperation = 'source-atop'; const sx = lerp(-w * .5, w * 1.3, p); const g = T.createLinearGradient(sx, 0, sx + w * .3, h * .6); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(.5, 'rgba(255,255,255,.55)'); g.addColorStop(1, 'rgba(255,255,255,0)'); T.fillStyle = g; T.fillRect(0, 0, w, h); T.restore(); c.globalCompositeOperation = 'lighter'; c.drawImage(tmp, 0, 0, w, h, -w / 2, -h / 2, w, h); c.globalCompositeOperation = 'source-over'; } }
  c.restore();
};
function letters(c, text, x, y, font, ls, col, t0, t, per = .03, opt = {}) { // texto letra a letra centrado
  c.save(); c.font = font; c.letterSpacing = `${ls}px`; const tw = c.measureText(text).width; let x0 = opt.align === 'left' ? x : x - tw / 2; const chars = [...text];
  for (let i = 0; i < chars.length; i++) { const tl = t - t0 - i * per; if (tl < 0) continue; const e = eo5(tl / .32); const xx = x0 + (i ? c.measureText(chars.slice(0, i).join('')).width : 0);
    c.save(); c.globalAlpha = e * (opt.a ?? 1); c.filter = e < .98 ? `blur(${((1 - e) * 16).toFixed(1)}px)` : 'none'; c.fillStyle = col; if (opt.glow) { c.shadowColor = opt.glow; c.shadowBlur = 40; } c.translate(xx, y + (1 - e) * 30); c.fillText(chars[i], 0, 0); c.restore(); }
  c.restore(); return tw;
}
SC.cover = (c, s, t, th) => { // capa da pausa: sem foto, título central estilizado
  const out = ei((t - (s.t1 - .14)) / .14); if (out >= 1) return; const k = 1 - out;
  c.save(); c.globalAlpha = k; if (out > 0) c.filter = `blur(${(out * 14).toFixed(1)}px)`;
  const y0 = s.y ?? 880, light = isLight(th);
  const kc = light ? '#5A6684' : COL.ice, mc = light ? COL.navy : '#FFFFFF', ac = light ? COL.blue : COL.ice;
  const e = eo5((t - s.t0) / .6);
  c.save(); c.strokeStyle = kc; c.globalAlpha = k * .7; c.lineWidth = 2; const hw = 150 * e; c.beginPath(); c.moveTo(540 - 210 - hw, y0 - 180); c.lineTo(540 - 210, y0 - 180); c.moveTo(540 + 210, y0 - 180); c.lineTo(540 + 210 + hw, y0 - 180); c.stroke(); c.restore();
  letters(c, s.kicker.toUpperCase(), 540, y0 - 170, '500 26px "Geist Mono"', 8, kc, s.t0, t, .018);
  letters(c, s.l1, 540, y0 - 30, `500 ${s.s1 || 70}px`, -1, mc, s.t0 +.15, t,.02);
  letters(c, s.l2, 540, y0 + 150, `italic 600 ${s.s2 || 176}px Gambetta`, -4, ac, s.t0 + .38, t, .035, { glow: light ? null : 'rgba(40,159,231,.55)' });
  // brilho varrendo
  const p = (t - s.t0 - .9) / 1.0; if (p > 0 && p < 1) { c.save(); c.globalCompositeOperation = light ? 'source-over' : 'lighter'; const sx = lerp(-300, 1380, p); const g = c.createLinearGradient(sx - 120, 0, sx + 120, 0); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(.5, 'rgba(200,232,255,.12)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, y0 - 120, W, 320); c.restore(); }
  c.restore();
};
SC.lower = (c, s, t, th) => { // lower third com o nome
  const a = expoO((t - s.t0) / .6), b = ei((t - (s.t1 - .3)) / .3); if (a <= 0 || b >= 1) return; const k = 1 - b;
  const x = s.x ?? 96, y = s.y ?? 1440;
  c.save(); c.globalAlpha = k;
  c.fillStyle = COL.blue; c.fillRect(x, y - 92, 6, 112 * a);
  c.save(); c.beginPath(); c.rect(x + 14, y - 120, 900, 170); c.clip();
  c.globalAlpha = k; c.font = '800 52px Inter'; c.letterSpacing = '-1.5px'; c.fillStyle = '#FFFFFF'; c.shadowColor = 'rgba(2,8,26,.7)'; c.shadowBlur = 24; c.fillText(s.name, x + 28 - (1 - a) * 260, y - 40);
  c.font = 'italic 500 32px Sentient'; c.letterSpacing = '0px'; c.fillStyle = COL.ice; c.fillText(s.role, x + 28 - (1 - eo5((t - s.t0 -.15) /.6)) * 300, y + 6);
  c.restore(); c.restore();
};
SC.kin = (c, s, t, th) => { // palavras gigantes cinéticas (sem caixa), com troca de letra
  const out = ei((t - (s.t1 - .25)) / .25); if (out >= 1) return; const light = isLight(th);
  c.save(); c.globalAlpha = 1 - out; if (out > 0) c.filter = `blur(${(out * 16).toFixed(1)}px)`;
  for (const it of s.items) {
    if (t < it.t) continue; const col = it.col || (light ? COL.navy : '#FFFFFF');
    const font = it.font === 's' ? `italic 600 ${it.size}px Gambetta` : `800 ${it.size}px Inter`, ls = it.font === 's' ? -it.size * .02 : -it.size * .055;
    if (it.swap && t >= it.swap.t) { // troca de uma letra
      const pre = it.text.slice(0, it.swap.i), old = it.text[it.swap.i], post = it.text.slice(it.swap.i + 1), nw = it.swap.ch;
      c.save(); c.font = font; c.letterSpacing = `${ls}px`; const tw = c.measureText(pre + nw + post).width; const x0 = it.x - tw / 2; c.restore();
      letters(c, pre, x0, it.y, font, ls, col, it.t - 5, t, 0, { align: 'left' });
      c.save(); c.font = font; c.letterSpacing = `${ls}px`; const px = x0 + c.measureText(pre).width; const cw = c.measureText(nw).width; c.restore();
      const e = eo5((t - it.swap.t) / .35);
      c.save(); c.font = font; c.letterSpacing = `${ls}px`; c.globalAlpha = 1 - e; c.filter = `blur(${(e * 14).toFixed(1)}px)`; c.fillStyle = col; c.fillText(old, px, it.y - e * it.size * .6); c.restore();
      c.save(); c.font = font; c.letterSpacing = `${ls}px`; c.globalAlpha = e; c.filter = e < .98 ? `blur(${((1 - e) * 14).toFixed(1)}px)` : 'none'; c.fillStyle = it.swap.col || COL.blue; c.shadowColor = light ? 'transparent' : 'rgba(40,159,231,.6)'; c.shadowBlur = 40; c.fillText(nw, px, it.y + (1 - e) * it.size * .6); c.restore();
      letters(c, post, px + cw, it.y, font, ls, col, it.t - 5, t, 0, { align: 'left' });
    } else letters(c, it.text, it.x, it.y, font, ls, col, it.t, t, .03, { glow: light ? null : (it.glow || null) });
    if (it.sub && t > (it.subT ?? it.t +.25)) letters(c, it.sub, it.x, it.y + (it.subDy ?? 70), 'italic 500 42px Sentient', 0, light ? '#5A6684': COL.ice, it.subT ?? it.t +.25, t,.012);
    if (it.rule && t > it.rule) { const e = eo5((t - it.rule) / .5); c.save(); c.fillStyle = light ? COL.navy : COL.ice; c.globalAlpha = .5; c.fillRect(it.x - 220 * e, it.y + 30, 440 * e, 2); c.restore(); }
  }
  c.restore();
};

// ---------- quadro ----------
async function drawAt(t, fi) {
  const c = X, th = themeAt(t), cam = camAt(t);
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.filter = 'none';
  c.translate(540, 960); c.rotate(cam.rot); c.scale(cam.s, cam.s); c.translate(-540 + cam.dx, -960 + cam.dy);
  drawBG(c, th, t);
  for (const s of S.scenes) if (s.back && t >= s.t0 - .05 && t <= s.t1 + .05 && SC[s.type]) SC[s.type](c, s, t, th);
  await drawVideo(c, t, fi, th);
  for (const s of S.scenes) if (!s.back && !s.top && t >= s.t0 - .1 && t <= s.t1 + .1 && SC[s.type]) SC[s.type](c, s, t, th);
  drawLockups(c, t, th);
  if (th === 'light' && IMG.gobo) { c.save(); c.globalCompositeOperation = 'multiply'; c.globalAlpha = .42; const ox = Math.sin(t * .25) * 18, oy = Math.cos(t * .2) * 12; c.drawImage(IMG.gobo, -60 + ox, -80 + oy, W + 120, H + 160); c.restore(); }
  c.restore();
  c.save(); for (const s of S.scenes) if (s.top && t >= s.t0 - .1 && t <= s.t1 + .4 && SC[s.type]) SC[s.type](c, s, t, th); c.restore();
  if (!isLight(th)) X.drawImage(VIG_D, 0, 0);
}
window.renderFrame = async (f, sub = 1, shutter = .5) => {
  const fi = f + 1;
  if (sub <= 1) await drawAt(f / FPS, fi);
  else { for (let k = 0; k < sub; k++) { await drawAt(f / FPS + (k / sub - .5) * shutter / FPS, fi); A.globalAlpha = 1 / (k + 1); A.drawImage(cv, 0, 0); } A.globalAlpha = 1; X.drawImage(acc, 0, 0); }
  X.save(); X.globalAlpha = .04; X.globalCompositeOperation = 'overlay'; X.drawImage(GRAIN[f % 4], 0, 0); X.restore();
  return cv.toDataURL('image/jpeg', .94).slice(23);
};
window.ready = (async () => {
  const fs = [new FontFace('Inter', 'url(fonts/inter-var-normal.woff2)', { weight: '100 900' }), new FontFace('Inter', 'url(fonts/inter-var-italic.woff2)', { weight: '100 900', style: 'italic' }),
  new FontFace('Gambetta', 'url(fonts/gambetta-600-italic.woff2)', { weight: '600', style: 'italic' }), new FontFace('Sentient', 'url(fonts/sentient-500-normal.woff2)', { weight: '500' }),
  new FontFace('Sentient', 'url(fonts/sentient-500-italic.woff2)', { weight: '500', style: 'italic' }), new FontFace('Geist Mono', 'url(fonts/geist-mono-latin.woff2)', { weight: '100 900' })];
  for (const f of fs) { await f.load(); document.fonts.add(f); }
  prebake();
  for (const [k, v] of Object.entries(S.images || {})) IMG[k] = await imgLoad(v);
  window.DURATION = S.dur; window.FAST = S.fast || [];
  return true;
})();
