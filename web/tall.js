// Words on a tall phone picture (1080 x 1920). Called by stage.js when a picture carries o.v, see engine/shootout.py and engine/skill_short.py.
// Kept free: the lowest 420 px and the right edge below the middle, where the phone app puts its own buttons.
export function tall(s, v, T, { W, H, INK, WHITE, YELLOW, inkOn, ease }) {
  const c = s.c, K = s.kits, N = s.w.names, font = (n, f = 'Anton') => (c.font = f === 'Anton' ? `${n}px Anton` : `700 ${n}px "Barlow Condensed"`);
  const pop = k => Math.max(0.05, Math.min(1, k / 0.12)) * (1 + 0.45 * Math.exp(-9 * k) * Math.cos(16 * k));
  const inked = (t, x, y, col, w) => { c.lineJoin = 'round'; c.lineWidth = w; c.strokeStyle = INK; c.strokeText(t, x, y); c.fillStyle = col; c.fillText(t, x, y); };
  const box = (x, y, w, h, col, r = 10) => { c.fillStyle = col; c.beginPath(); c.roundRect(x, y, w, h, r); c.fill(); };
  if (v.shade) { const g = c.createLinearGradient(0, 0, 0, 760); g.addColorStop(0, 'rgba(10,10,20,.72)'); g.addColorStop(1, 'rgba(10,10,20,0)'); c.fillStyle = g; c.fillRect(0, 0, W, 760); }
  if (v.confetti) s.confetti(...v.confetti);
  if (v.hud) { // the shoot-out, kick by kick
    const [A, B, turn] = v.hud, n = Math.max(5, A.length, B.length, v.n || 5), y0 = 150, x0 = 60, w = 960;
    font(34, 'B'); c.textAlign = 'center'; inked(v.comp, W / 2, y0 - 18, YELLOW, 9);
    [A, B].forEach((L, i) => {
      const y = y0 + i * 78, k = K[i]; box(x0, y, w, 72, 'rgba(13,13,23,.9)', 8); c.fillStyle = k.sh_; c.fillRect(x0, y, 318, 72); s.swatch(k, x0, y + 60, 318, 12);
      s.text(N[i], x0 + 159, y + 50, 46, inkOn(k.sh), { al: 0.5, max: 292 });
      const step = Math.min(84, 520 / n);
      for (let j = 0; j < n; j++) { const X = x0 + 366 + j * step, m = L[j], r = Math.min(23, step * 0.36);
        if (m === undefined) { c.lineWidth = 4; c.strokeStyle = turn === i && j === L.length ? YELLOW : '#6d7080'; c.beginPath(); c.arc(X, y + 36, r - 2 + (turn === i && j === L.length ? 2.5 * Math.sin(T * 7) : 0), 0, 7); c.stroke(); }
        else { s.disc(X, y + 36, r, m ? '#35c866' : '#ea3a30'); c.lineWidth = 5; c.strokeStyle = WHITE; c.beginPath(); if (m) { c.moveTo(X - r * 0.42, y + 37); c.lineTo(X - r * 0.1, y + 36 + r * 0.38); c.lineTo(X + r * 0.45, y + 36 - r * 0.36); } else { const q = r * 0.36; c.moveTo(X - q, y + 36 - q); c.lineTo(X + q, y + 36 + q); c.moveTo(X + q, y + 36 - q); c.lineTo(X - q, y + 36 + q); } c.stroke(); } }
      s.text(String(L.reduce((a, b) => a + b, 0)), x0 + w - 42, y + 57, 58, WHITE, { al: 0.5, font: 'Anton' });
    });
  }
  if (v.strap) { // who is that?
    const [name, no, t, tag, hot, k] = v.strap, y = 330, k0 = ease(k / 0.25), kit = K[t]; c.save(); c.globalAlpha = k0; c.translate(-60 * (1 - k0), 0);
    font(74); const nm = name.toUpperCase(), size = Math.min(74, 74 * 720 / c.measureText(nm).width); font(size); const w = c.measureText(nm).width + 56, nw = no ? 118 : 22;
    c.fillStyle = kit.sh_; c.fillRect(60, y, nw, 108); if (no) { s.swatch(kit, 60, y + 94, nw, 14); s.text(String(no), 60 + nw / 2, y + 80, 68, inkOn(kit.sh), { al: 0.5, font: 'Anton' }); }
    c.fillStyle = 'rgba(13,13,23,.92)'; c.fillRect(60 + nw, y, w, 108); font(size); c.textAlign = 'left'; c.fillStyle = WHITE; c.fillText(nm, 60 + nw + 28, y + 54 + size * 0.36);
    if (tag) { font(44, 'B'); const tw = c.measureText(tag).width + 44, p = hot ? 1 + 0.03 * Math.sin(T * 8) : 1; c.save(); c.translate(60, y + 122); c.scale(p, p); box(0, 0, tw, 62, hot === 2 ? '#ea3a30' : hot ? YELLOW : 'rgba(13,13,23,.88)', 6); s.text(tag, tw / 2, 46, 44, hot === 1 ? INK : WHITE, { al: 0.5 }); c.restore(); }
    c.restore();
  }
  if (v.info) { // where and when
    const [L, k] = v.info; c.save(); c.globalAlpha = ease(k / 0.3); let y = v.infoY || 340; L.forEach(([t, z, col]) => { font(z); const m = c.measureText(t).width, q = m > 940 ? z * 940 / m : z; font(q); c.textAlign = 'center'; inked(t, W / 2, y + q, col === 1 ? YELLOW : WHITE, q * 0.16); y += q * 1.26; }); c.restore();
  }
  if (v.hook) { // the big words of the first seconds
    const [L, k] = v.hook; let y = v.hookY || 330; const z = Math.min(168, ...L.map(t => { font(168); return 168 * 960 / c.measureText(t).width; }));
    L.forEach((t, i) => { const q = k - i * 0.16; if (q <= 0) { y += z * 1.16; return; } const p = pop(q); c.save(); c.translate(W / 2, y + z * 0.5); c.scale(p, p); font(z); c.textAlign = 'center'; inked(t, 0, z * 0.38, i % 2 ? YELLOW : WHITE, z * 0.17); c.restore(); y += z * 1.16; });
  }
  if (v.big) { const [t, k, col] = v.big, p = pop(k); font(250); const z = Math.min(250, 250 * 940 / c.measureText(t).width); c.save(); c.translate(W / 2, v.bigY || 470); c.rotate(-0.05 + 0.015 * Math.sin(k * 8)); c.scale(p, p); c.font = `italic ${z}px Anton`; c.textAlign = 'center'; inked(t, 0, z * 0.36, { g: '#46e07c', r: '#ff5a4d', y: YELLOW }[col] || YELLOW, z * 0.15); c.restore(); }
  if (v.rep) { font(40, 'B'); const t = v.rep, w = c.measureText(t).width + 92, y = v.step || v.fact ? 170 : 560, x = v.step || v.fact ? (W - w) / 2 : 60; box(x, y, w, 60, 'rgba(13,13,23,.9)', 6); if (T % 1 < 0.65) s.disc(x + 30, y + 30, 11, '#ea3a30'); s.text(t, x + 56, y + 44, 40, WHITE); }
  if (v.notes) for (const [x, y, z, t, side, k] of v.notes) { // a remark with a line to the thing it is about
    const p = s.P(x, y, z); if (p[2] < 0.4) continue; const e = ease(k / 0.25), X = side < 0 ? 80 : W - 80, Y = v.noteY || 520; font(54, 'B'); const w = c.measureText(t).width + 48, bx = side < 0 ? 60 : W - 60 - w; c.save(); c.globalAlpha = e;
    c.lineWidth = 9; c.strokeStyle = INK; c.beginPath(); c.moveTo(bx + w / 2, Y + 72); c.lineTo(p[0], p[1]); c.stroke(); c.lineWidth = 5; c.strokeStyle = YELLOW; c.stroke(); s.disc(p[0], p[1], 15, INK); s.disc(p[0], p[1], 10, YELLOW); box(bx, Y, w, 76, 'rgba(13,13,23,.93)', 8); s.text(t, bx + 24, Y + 56, 54, WHITE); c.restore(); }
  if (v.step) { // point 1, 2, 3 of a technique film, with a line to the part of the body
    const [n, t, k, x, y, z] = v.step, e = ease(k / 0.25), Y = 300, R = 66; font(84); const m = c.measureText(t).width, q = Math.min(84, 84 * 720 / m), w = Math.min(m, 720) + 60; const X = (W - w - R * 2 + 16) / 2; const p = s.P(x, y, z);
    if (p[2] > 0.4 && k > 0.35) { const g = ease((k - 0.35) / 0.35), ax = Math.max(X + R * 2, Math.min(X + R * 2 + w - 40, p[0])), ay = Y + 116, bx = ax + (p[0] - ax) * g, by = ay + (p[1] - ay) * g; for (const [lw, col] of [[15, INK], [8, YELLOW]]) { c.lineWidth = lw; c.strokeStyle = col; c.beginPath(); c.moveTo(ax, ay); c.lineTo(bx, by); c.stroke(); }
      if (g >= 1) { const u = 30 + 8 * Math.sin(k * 7); for (const [lw, col] of [[17, INK], [9, YELLOW]]) { c.lineWidth = lw; c.strokeStyle = col; c.beginPath(); c.arc(p[0], p[1], u, 0, 7); c.stroke(); } } }
    c.save(); c.globalAlpha = e; c.translate(-80 * (1 - e), 0); box(X + R, Y, w + R, 116, 'rgba(13,13,23,.94)', 12); font(q); c.textAlign = 'left'; c.fillStyle = WHITE; c.fillText(t, X + R * 2 + 14, Y + 58 + q * 0.37); s.disc(X + R, Y + 58, R + 8, INK); s.disc(X + R, Y + 58, R, YELLOW); s.text(String(n), X + R, Y + 96, 104, INK, { al: 0.5, font: 'Anton' }); c.restore();
  }
  if (v.fact) { // one fact in two lines; kind 1: the usual mistake
    const [t, u, k, bad] = v.fact, e = ease(k / 0.25), Y = 290; c.save(); c.globalAlpha = e; c.translate(0, -50 * (1 - e)); font(112); let q = Math.min(112, 112 * (bad ? 780 : 900) / c.measureText(t).width); font(q); const w = c.measureText(t).width; c.textAlign = 'center';
    if (bad) { const tw = w + 150, x = (W - tw) / 2; box(x - 24, Y - 12, tw + 48, 144, '#d92d2a', 14); c.lineWidth = 17; c.strokeStyle = WHITE; c.lineCap = 'round'; c.beginPath(); c.moveTo(x + 16, Y + 26); c.lineTo(x + 84, Y + 94); c.moveTo(x + 84, Y + 26); c.lineTo(x + 16, Y + 94); c.stroke(); font(q); c.textAlign = 'left'; c.fillStyle = WHITE; c.fillText(t, x + 126, Y + 60 + q * 0.37); }
    else { inked(t, W / 2, Y + 60 + q * 0.37, YELLOW, q * 0.17); if (u) { font(66, 'B'); const z = Math.min(66, 66 * 880 / c.measureText(u).width); font(z, 'B'); const uw = c.measureText(u).width + 56; box((W - uw) / 2, Y + 146, uw, 84, 'rgba(13,13,23,.92)', 10); c.fillStyle = WHITE; c.textAlign = 'center'; c.fillText(u, W / 2, Y + 210); } } c.restore();
  }
  if (v.end) { // the last board
    const [A, B, line, k] = v.end, e = ease(k / 0.4), y = 420 - 60 * (1 - e); c.save(); c.globalAlpha = e; box(60, y, 960, 420, 'rgba(13,13,23,.93)', 16); s.text(v.endTitle || 'ON PENALTIES', W / 2, y + 64, 46, YELLOW, { al: 0.5 });
    [0, 1].forEach(i => { const x = 60 + i * 480; c.fillStyle = K[i].sh_; c.fillRect(x + 24, y + 92, 432, 84); s.swatch(K[i], x + 24, y + 162, 432, 14); s.text(N[i], x + 240, y + 152, 56, inkOn(K[i].sh), { al: 0.5, max: 400 }); s.text(String([A, B][i]), x + 240, y + 370, 190, WHITE, { al: 0.5, font: 'Anton' }); }); s.text('-', W / 2, y + 340, 120, WHITE, { al: 0.5, font: 'Anton' });
    if (line) { const Y = y + 480; line.forEach((t, i) => { font(80); const z = Math.min(80, 80 * 940 / c.measureText(t).width); font(z); c.textAlign = 'center'; inked(t, W / 2, Y + 40 + i * 96, i % 2 ? YELLOW : WHITE, z * 0.17); }); } c.restore();
  }
  if (v.cap) { // spoken words, the one that is being said in yellow
    const [w, now] = v.cap; let z = 84; font(z, 'B'); const sp = 20, W1 = w.map(t => c.measureText(t).width), sum = a => a.reduce((x, y) => x + y, 0) + sp * (a.length - 1), max = 860; let cut = w.length;
    if (sum(W1) > max) { let best = 1e9; for (let i = 1; i < w.length; i++) { const m = Math.max(sum(W1.slice(0, i)), sum(W1.slice(i))); if (m < best) { best = m; cut = i; } } }
    const L = cut < w.length ? [[0, cut], [cut, w.length]] : [[0, w.length]], y0 = (v.capY || 1400) - (L.length - 1) * 96; c.textAlign = 'left';
    L.forEach(([a, b], r) => { let q = Math.min(1, max / sum(W1.slice(a, b))), x = W / 2 - 20 - sum(W1.slice(a, b)) * q / 2; font(z * q, 'B'); for (let i = a; i < b; i++) { inked(w[i], x, y0 + r * 96, i === now ? YELLOW : WHITE, 17); x += (W1[i] + sp) * q; } });
  }
}
