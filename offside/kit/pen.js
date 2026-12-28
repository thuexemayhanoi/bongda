// The pen of the Offside series: one look for every asset. Ink outline, flat colour, one soft shadow on the lower right.
// A drawing is a short text. Units: the thing is about 100 high, x = 0 in the middle, y = 0 on the ground, y grows upward.
//   R x y w h col [r]   box, lower left corner          C x y r col            circle
//   E x y rx ry col [a] ellipse, a = degrees             P x y ... col          polygon
//   V x y ... col       polygon mirrored over x = 0      Q / W                  the same two, smooth
//   L x y ... col w     thick line with outline          l / q x y ... [col] [w] thin ink line, straight / smooth
//   T x y size col text words (Anton), "/" = new line    t                      the same in Barlow
//   A x y r a0 a1 col   slice                            S x y r col [n]        star
//   H x y w h n [col]   n lines, as writing              J x y w h nx ny [col] [w]  grid, as a net
//   D x y w h col n [h] n stripes in a box               F x y size mood        face
//   B x y r             football                         U id x y size [a] [pose]  another drawing or person
//   G x y w h col1 col2 [h]  box that runs from one colour (top) to another     I number x y [size]  thing in its true size on a set ("N005" = shared thing, below 0 = mirrored)
//   {x y sx sy a; ... } moved, scaled, turned            {m; ... }              drawn twice, mirrored
//   {rot a s px py; }   swings by a degrees in s seconds around px py. Also spin, bob, sway, pulse, blink, shake, fall, drift
//   @name args          a ready part from PARTS. Colour + "_" = without outline and shadow. "~" before a mark = a line break in a macro
export const INK = '#12121c', CREAM = '#fff2db';
export const PAL = { r: '#e5342f', R: '#a81f26', b: '#2f6fde', B: '#1c3f94', y: '#ffdb33', Y: '#e6a817', g: '#43b048', G: '#23753a', w: '#ffffff', W: '#e3e8ef', k: '#12121c', K: '#3d3d50', n: '#a8683a', N: '#6e4124', o: '#ff8a2a', O: '#c95a12',
  p: '#8e55d6', P: '#5a2f99', i: '#ff8fb5', I: '#dc4f86', s: '#b9c0cb', S: '#7c8594', t: '#f3d9a8', T: '#d2a566', c: '#7fd0f5', C: '#3b9ccc', l: '#b6e34d', L: '#7db52a', e: '#fff2db', E: '#f0cfa6', m: '#3fc9b0', M: '#1f8a7b', z: 'rgba(255,255,255,.5)', x: 'rgba(18,18,28,.28)', h: 'rgba(127,208,245,.55)', v: '#c9b6f2', f: '#ffb27d' };
export const CM = 320; // centimetres that a drawing of 100 units covers on a set: a person of 170 cm is 53 units high there
export const colour = c => PAL[c] || c;
const PI = Math.PI, isN = s => s !== '' && !isNaN(s);
export const PARTS = {}, STORE = {};
const cache = new Map();
export function compile(code) {
  let c = cache.get(code); if (c) return c;
  c = [];
  for (let s of code.split(/;|\n/)) {
    s = s.trim(); if (!s) continue;
    if (s[0] === '@') { const [n, ...a] = s.slice(1).split(/\s+/); if (!PARTS[n]) throw Error('no part ' + n); c.push(...compile(PARTS[n](...a.map(v => (isN(v) ? +v : v))))); continue; }
    if (s[0] === '{') { const a = s.slice(1).trim().split(/\s+/); c.push(['{', ...a.map(v => (isN(v) ? +v : v))]); continue; }
    if (s[0] === '}') { c.push(['}']); continue; }
    const k = s[0], a = s.slice(1).trim().split(/\s+/);
    if (k === 'T' || k === 't') { c.push([k, +a[0], +a[1], +a[2], a[3], a.slice(4).join(' ')]); continue; }
    if (k === 'U') { const z = a.slice(1); let j = 0; while (j < z.length && isN(z[j])) j++; if (j < 3) throw Error('where? "' + s + '"'); c.push(['U', z.slice(0, j).map(Number), [a[0], z.slice(j).join(' ')]]); continue; }
    const n = [], w = []; for (const v of a) isN(v) ? n.push(+v) : w.push(v);
    if ('RCEPVQWLlqASHJDFBUGI'.indexOf(k) < 0) throw Error('no mark "' + s + '"');
    if (k !== 'U' && k !== 'F' && k !== 'I' && w.some(v => v.length > 1 && v[1] !== '_' && v[0] !== '#' && v !== 'h')) throw Error('colour? "' + s + '"');
    if (n.some(v => !isFinite(v))) throw Error('number? "' + s + '"');
    c.push([k, n, w]);
  }
  if (cache.size > 6000) cache.clear(); cache.set(code, c); return c;
}
const smooth = (p, q, closed) => {
  const n = q.length / 2, g = i => { i = closed ? (i + n * 2) % n : Math.max(0, Math.min(n - 1, i)); return [q[2 * i], -q[2 * i + 1]]; };
  p.moveTo(...g(0)); for (let i = 0; i < (closed ? n : n - 1); i++) { const a = g(i - 1), b = g(i), c = g(i + 1), d = g(i + 2); p.bezierCurveTo(b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6, c[0], c[1]); }
  if (closed) p.closePath();
};
const mirror = n => { const a = []; for (let i = n.length - 2; i >= 0; i -= 2) if (n[i] !== 0) a.push(-n[i], n[i + 1]); return n.concat(a); };
export class Pen {
  constructor(c, { lw = 4, t = 0, seed = 1 } = {}) { this.c = c; this.lw = lw; this.t = t; this.depth = 0; }
  body(p, col, w, h, plain) {
    const c = this.c, flat = plain || col.endsWith('_'); if (col === '#00000000') return this.edge(p, Math.min(this.lw, Math.max(this.lw * 0.35, Math.min(w, h) * 0.17))); c.fillStyle = colour(col.replace(/_$/, '')); c.fill(p); if (flat) return;
    const d = Math.min(Math.max(Math.min(w, h) * 0.15, 0.8), 9);
    c.save(); c.clip(p); const q = new Path2D(); q.rect(-4000, -4000, 8000, 8000); q.addPath(p, new DOMMatrix([1, 0, 0, 1, -d, -d])); c.fillStyle = 'rgba(20,14,50,.17)'; c.fill(q, 'evenodd'); c.restore();
    this.edge(p, Math.min(this.lw, Math.max(this.lw * 0.35, Math.min(w, h) * 0.17)));
  }
  edge(p, w = this.lw, col = INK) { const c = this.c; c.lineWidth = w; c.strokeStyle = col; c.lineJoin = c.lineCap = 'round'; c.stroke(p); }
  poly(n, col, sm) { const p = new Path2D(); if (sm) smooth(p, n, true); else { for (let i = 0; i < n.length; i += 2) i ? p.lineTo(n[i], -n[i + 1]) : p.moveTo(n[i], -n[i + 1]); p.closePath(); } let a = 1e9, b = -1e9, e = 1e9, f = -1e9; for (let i = 0; i < n.length; i += 2) { a = Math.min(a, n[i]); b = Math.max(b, n[i]); e = Math.min(e, n[i + 1]); f = Math.max(f, n[i + 1]); } this.body(p, col, b - a, f - e); return p; }
  draw(code) {
    const c = this.c, ops = typeof code === 'string' ? compile(code) : code, lw = this.lw; if (++this.depth > 8) throw Error('drawings in a circle');
    for (let i = 0; i < ops.length; i++) {
      const o = ops[i], k = o[0];
      if (k === '{') {
        let d = 1, j = i + 1; for (; j < ops.length && d; j++) d += ops[j][0] === '{' ? 1 : ops[j][0] === '}' ? -1 : 0; if (d) throw Error('group not closed');
        const inner = ops.slice(i + 1, j - 1), a = o.slice(1); i = j - 1; c.save();
        if (a[0] === 'm') { this.draw(inner); c.scale(-1, 1); this.draw(inner); }
        else if (typeof a[0] === 'string') {
          const [m, amp, per, x = 0, y = 0] = a, w = Math.sin(2 * PI * this.t / per), Y = -y; let show = true; c.translate(x, Y);
          if (m === 'rot') c.rotate(w * amp * PI / 180); else if (m === 'spin') c.rotate(2 * PI * this.t / per * Math.sign(amp || 1)); else if (m === 'bob') c.translate(0, w * amp); else if (m === 'sway') c.transform(1, 0, w * amp / 100, 1, 0, 0); else if (m === 'pulse') c.scale(1 + w * amp / 100, 1 + w * amp / 100);
          else if (m === 'blink') show = ((this.t / per) % 1) < amp; else if (m === 'shake') c.translate(Math.sin(this.t * 61 / per) * amp, Math.cos(this.t * 47 / per) * amp); else if (m === 'fall') c.translate(0, (this.t * amp) % per); else if (m === 'drift') c.translate((this.t * amp) % per, 0); else throw Error('no movement ' + m);
          c.translate(-x, -Y); if (show) this.draw(inner);
        } else { const [x = 0, y = 0, sx = 1, sy = sx, r = 0] = a, l = this.lw; c.translate(x, -y); c.rotate(-r * PI / 180); c.scale(sx, sy); this.lw = l / Math.sqrt(Math.abs(sx * sy)); this.draw(inner); this.lw = l; }
        c.restore(); continue;
      }
      if (k === 'T' || k === 't') { const [, x, y, s, col, txt] = o, L = txt.split('/'); c.fillStyle = colour(col.replace('_', '')); c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = `${s}px ${k === 'T' ? 'Anton' : 'Barlow'}`; const halo = this.halo && s >= 7.5 && k === 'T' && !col.endsWith('_'); if (halo) { c.lineJoin = 'round'; c.lineWidth = s * 0.22; c.strokeStyle = /^(k|K|b|B|N|G|P|R|p|n)$/.test(col) ? '#fff' : INK; } const M = c.getTransform(), back = M.a * M.d - M.b * M.c < 0; if (back) { c.save(); c.translate(2 * x, 0); c.scale(-1, 1); } /* words are never mirrored */ L.forEach((v, j) => { const Y = -y + (j - (L.length - 1) / 2) * s * 1.12 + (k === 'T' ? s * 0.07 : 0); if (halo) c.strokeText(v, x, Y); c.fillText(v, x, Y); }); if (back) c.restore(); continue; }
      const n = o[1], w = o[2], col = w[0] || 'k';
      if (k === 'R') { const p = new Path2D(), [x, y, W, H, r = 2] = n; p.roundRect(x, -y - H, W, H, Math.min(r, W / 2, H / 2)); this.body(p, col, W, H); }
      else if (k === 'C') { const p = new Path2D(); p.arc(n[0], -n[1], n[2], 0, 2 * PI); this.body(p, col, n[2] * 2, n[2] * 2); }
      else if (k === 'E') { const p = new Path2D(); p.ellipse(n[0], -n[1], n[2], n[3], -(n[4] || 0) * PI / 180, 0, 2 * PI); this.body(p, col, n[2] * 2, n[3] * 2); }
      else if (k === 'P') this.poly(n, col); else if (k === 'V') this.poly(mirror(n), col); else if (k === 'Q') this.poly(n, col, 1); else if (k === 'W') this.poly(mirror(n), col, 1);
      else if (k === 'L') { const odd = n.length % 2, W = odd ? n[n.length - 1] : 6, m = odd ? n.slice(0, -1) : n, p = new Path2D(); m.length > 4 ? smooth(p, m) : (p.moveTo(m[0], -m[1]), p.lineTo(m[2], -m[3])); if (!col.endsWith('_')) this.edge(p, W + lw * 2); this.edge(p, W, colour(col.replace('_', ''))); }
      else if (k === 'l' || k === 'q') { const odd = n.length % 2, W = odd ? n[n.length - 1] : lw * 0.75, m = odd ? n.slice(0, -1) : n, p = new Path2D(); if (k === 'q') smooth(p, m); else for (let j = 0; j < m.length; j += 2) j ? p.lineTo(m[j], -m[j + 1]) : p.moveTo(m[j], -m[j + 1]); this.edge(p, W, colour(col.replace('_', ''))); }
      else if (k === 'A') { const p = new Path2D(), [x, y, r, a, b] = n; p.moveTo(x, -y); p.arc(x, -y, r, -a * PI / 180, -b * PI / 180, true); p.closePath(); this.body(p, col, r, r); }
      else if (k === 'S') { const [x, y, r, N = 5, inr = 0.45] = n, q = []; for (let j = 0; j < N * 2; j++) { const a = PI / 2 + j * PI / N, R = j % 2 ? r * inr : r; q.push(x + Math.cos(a) * R, y + Math.sin(a) * R); } this.poly(q, col); }
      else if (k === 'H') { const [x, y, W, H, N] = n; for (let j = 0; j < N; j++) { const p = new Path2D(), Y = -(y + H - (N > 1 ? j * H / (N - 1) : H / 2)); p.moveTo(x, Y); p.lineTo(x + W * (j === N - 1 && N > 1 ? 0.6 : 1 - (j * 37 % 13) / 100), Y); this.edge(p, lw * 0.55, w[0] ? colour(col) : '#5b6070'); } }
      else if (k === 'J') { const [x, y, W, H, a, b, lwd = lw * 0.45] = n, p = new Path2D(); for (let j = 0; j <= a; j++) { p.moveTo(x + W * j / a, -y); p.lineTo(x + W * j / a, -y - H); } for (let j = 0; j <= b; j++) { p.moveTo(x, -y - H * j / b); p.lineTo(x + W, -y - H * j / b); } this.edge(p, lwd, colour(col)); }
      else if (k === 'D') { const [x, y, W, H, N] = n; c.fillStyle = colour(col.replace('_', '')); for (let j = 0; j < N; j++) w[1] === 'h' ? c.fillRect(x, -y - H * (2 * j + 1) / (2 * N) - H / (4 * N), W, H / (2 * N)) : c.fillRect(x + W * (2 * j + 1) / (2 * N) - W / (4 * N), -y - H, W / (2 * N), H); }
      else if (k === 'G') { const [x, y, W, H] = n, g = w[2] === 'h' ? c.createLinearGradient(x, 0, x + W, 0) : c.createLinearGradient(0, -y - H, 0, -y); g.addColorStop(0, colour(col.replace('_', ''))); g.addColorStop(1, colour((w[1] || 'w').replace('_', ''))); c.fillStyle = g; c.fillRect(x, -y - H, W, H); }
      else if (k === 'I') { const N = !!w[0], id = N ? 'FDN-' + w[0].slice(1) : 'FDC-' + String(n[0]).padStart(3, '0'), [x, y, z = 1, a = 0] = N ? n : n.slice(1), q = STORE[id]; if (!q) throw Error('no thing ' + id); const s = q.cm / CM * Math.abs(z), l = this.lw; c.save(); c.translate(x, -y); c.rotate(-a * PI / 180); c.scale(z < 0 ? -s : s, s); this.lw = l / s; this.draw(q.code); this.lw = l; c.restore(); }
      else if (k === 'F') face(this, n[0], n[1], n[2], w[0] || 'smile');
      else if (k === 'B') football(this, ...n);
      else if (k === 'U') { const [x, y, s, a = 0] = n, q = STORE[w[0]]; if (!q) throw Error('no drawing ' + w[0]); c.save(); c.translate(x, -y); c.rotate(-a * PI / 180); c.scale(s, Math.abs(s)); const l = this.lw; this.lw = Math.min(l / Math.abs(s), q.draw ? 5 : 9); if (q.draw) q.draw(this, w[1]); else this.draw(q.code); this.lw = l; c.restore(); }
    }
    this.depth--;
  }
}
// ---------- faces: brows, eyes, mouth. The ten faces of the channel and fourteen new ones
// brow [inner height, outer height, y], eye kind, mouth kind, extra
export const MOODS = { focus: [[-.10, .05, .34], 'dot', 'flat'], calm: [[0, 0, .4], 'dot', 'small'], smile: [[.04, 0, .42], 'dot', 'smile'], joy: [[.1, .04, .46], 'arc', 'open'], shout: [[-.12, .08, .36], 'dot', 'shout'], fear: [[.16, -.04, .46], 'wide', 'wavy'], sad: [[.14, -.05, .4], 'dot', 'frown'], cry: [[.16, -.06, .4], 'shut', 'cry', 'tears'], angry: [[-.2, .1, .32], 'dot', 'frown'], pain: [[-.14, .04, .32], 'tight', 'teeth'],
  blush: [[.12, 0, .44], 'side', 'small', 'cheeks'], doubt: [[-.08, .02, .28, .14], 'half', 'skew'], smug: [[-.04, .1, .36], 'half', 'smirk'], blank: [[0, 0, .5], 'ring', 'line'], glance: [[.02, .02, .42], 'side', 'flat'], sparkle: [[.12, .02, .5], 'stars', 'open', 'cheeks'], dizzy: [[.1, -.04, .46], 'spiral', 'wavy'], sleepy: [[.05, -.03, .3], 'lid', 'yawn'], jaw: [[.2, .1, .54], 'wide', 'drop'], hold: [[.02, .08, .42], 'arc', 'puff', 'cheeks'], grit: [[-.2, .1, .32], 'wide', 'teeth', 'vein'], quiver: [[.2, -.08, .42], 'wet', 'wavy'], count: [[-.04, .1, .38, .08], 'up', 'skew'], love: [[.1, 0, .48], 'hearts', 'smile', 'cheeks'] };
export function face(g, x, y, s, mood = 'smile', look = 0, talk = 0) {
  const M = MOODS[mood]; if (!M) throw Error('no face ' + mood); const [b, eye, mouth, ex] = M, c = g.c, u = s, W = Math.max(u * 0.075, g.lw * 0.35), t = g.t || 0; c.save(); c.translate(x, -y); c.lineCap = c.lineJoin = 'round'; c.strokeStyle = c.fillStyle = INK; c.lineWidth = W;
  const line = (...q) => { c.beginPath(); for (let i = 0; i < q.length; i += 2) i ? c.lineTo(q[i] * u, -q[i + 1] * u) : c.moveTo(q[i] * u, -q[i + 1] * u); c.stroke(); }, dot = (X, Y, r, f = INK, st) => { c.beginPath(); c.arc(X * u, -Y * u, r * u, 0, 2 * PI); c.fillStyle = f; c.fill(); if (st) c.stroke(); }, arc = (X, Y, r, a, e, up) => { c.beginPath(); c.arc(X * u, -Y * u, r * u, a * PI, e * PI, up); c.stroke(); };
  for (const m of [-1, 1]) {
    const e = 0.34 * m + look * 0.1, d = (m > 0 && b[3]) || 0; line(e - 0.17 * m, b[2] + b[0] + d, e + 0.17 * m, b[2] + b[1] + d);
    if (ex === 'cheeks') dot(e + 0.16 * m, -0.16, 0.13, 'rgba(240,90,110,.55)');
    if (eye === 'dot') dot(e, 0.1, 0.095); else if (eye === 'arc') arc(e, 0.04, 0.13, 1.08, 1.92); else if (eye === 'wide') { dot(e, 0.1, 0.18, '#fff', 1); dot(e + look * 0.05, 0.1, 0.07); } else if (eye === 'ring') { dot(e, 0.1, 0.15, '#fff', 1); dot(e, 0.1, 0.045); }
    else if (eye === 'shut') arc(e, 0.14, 0.13, 0.08, 0.92); else if (eye === 'tight') line(e - 0.13 * m, 0.2, e + 0.09 * m, 0.1, e - 0.13 * m, 0); else if (eye === 'side') { dot(e, 0.1, 0.16, '#fff', 1); dot(e + 0.08, 0.1, 0.075); } else if (eye === 'up') { dot(e, 0.1, 0.16, '#fff', 1); dot(e + 0.05, 0.18, 0.07); }
    else if (eye === 'half') { dot(e, 0.1, 0.15, '#fff', 1); dot(e + 0.04, 0.05, 0.075); c.fillStyle = INK; line(e - 0.17, 0.14, e + 0.17, 0.14); } else if (eye === 'lid') { line(e - 0.14, 0.09, e + 0.14, 0.09); arc(e, 0.1, 0.1, 0.1, 0.9); }
    else if (eye === 'stars') { dot(e, 0.1, 0.2, INK); dot(e - 0.06, 0.17, 0.07, '#fff'); dot(e + 0.07, 0.03, 0.04, '#fff'); } else if (eye === 'wet') { dot(e, 0.1, 0.17, INK); dot(e - 0.05, 0.16, 0.06, '#fff'); dot(e + 0.05, 0.0, 0.075, '#8fd6ff'); }
    else if (eye === 'spiral') { dot(e, 0.1, 0.2, '#fff', 1); c.beginPath(); for (let a = 0; a < 4.4 * PI; a += 0.3) { const r = 0.0118 * a * u, A = a + t * 5; c.lineTo(e * u + Math.cos(A) * r, -0.1 * u + Math.sin(A) * r); } c.lineWidth = W * 0.5; c.stroke(); c.lineWidth = W; } else if (eye === 'hearts') { c.fillStyle = PAL.r; const r = 0.11 * u, X = e * u, Y = -0.1 * u; c.beginPath(); c.moveTo(X, Y + r * 1.5); c.bezierCurveTo(X - r * 2.6, Y - r * 0.4, X - r, Y - r * 2.2, X, Y - r * 0.6); c.bezierCurveTo(X + r, Y - r * 2.2, X + r * 2.6, Y - r * 0.4, X, Y + r * 1.5); c.fill(); }
    if (ex === 'tears') { c.fillStyle = PAL.c; const f = (t * 0.9 + (m > 0 ? 0.4 : 0)) % 1; for (const q of [f, (f + 0.5) % 1]) { c.beginPath(); c.ellipse((e + 0.1 * m) * u, (0.02 + q * 0.55) * u, 0.06 * u, 0.09 * u, 0, 0, 2 * PI); c.fill(); } }
  }
  c.fillStyle = INK; c.strokeStyle = INK; const mk = f => { c.beginPath(); f(); }, D = '#7a1f2c', TO = '#ff7f86', L = look * 0.1 * u;
  c.translate(L, 0);
  if (talk > 0.05) { mk(() => c.ellipse(0, 0.36 * u, 0.17 * u, (0.05 + 0.17 * talk) * u, 0, 0, 2 * PI)); c.fillStyle = D; c.fill(); c.stroke(); }
  else if (mouth === 'flat' || mouth === 'line') line(mouth === 'flat' ? -0.15 : -0.2, -0.34, mouth === 'flat' ? 0.15 : 0.2, -0.34); else if (mouth === 'small') arc(0, -0.28, 0.1, 0.15, 0.85); else if (mouth === 'smile') arc(0, -0.16, 0.25, 0.12, 0.88); else if (mouth === 'frown') arc(0, -0.5, 0.2, 1.15, 1.85);
  else if (mouth === 'open') { mk(() => { c.moveTo(-0.28 * u, 0.18 * u); c.quadraticCurveTo(0, 0.86 * u, 0.28 * u, 0.18 * u); c.closePath(); }); c.fillStyle = D; c.fill(); c.save(); c.clip(); c.fillStyle = TO; c.beginPath(); c.ellipse(0, 0.52 * u, 0.15 * u, 0.12 * u, 0, 0, 2 * PI); c.fill(); c.restore(); c.stroke(); }
  else if (mouth === 'shout') { mk(() => c.ellipse(0, 0.38 * u, 0.2 * u, 0.26 * u, 0, 0, 2 * PI)); c.fillStyle = D; c.fill(); c.stroke(); } else if (mouth === 'drop') { mk(() => c.ellipse(0, 0.5 * u, 0.17 * u, 0.36 * u, 0, 0, 2 * PI)); c.fillStyle = D; c.fill(); c.stroke(); }
  else if (mouth === 'wavy') { mk(() => { for (let i = 0; i <= 16; i++) c.lineTo((-0.24 + i * 0.03) * u, (0.36 + Math.sin(i * 1.55 + t * 9) * 0.045) * u); }); c.stroke(); } else if (mouth === 'cry') { mk(() => { c.moveTo(-0.24 * u, 0.5 * u); c.quadraticCurveTo(0, 0.02 * u, 0.24 * u, 0.5 * u); c.closePath(); }); c.fillStyle = D; c.fill(); c.stroke(); }
  else if (mouth === 'teeth') { mk(() => c.roundRect(-0.24 * u, 0.24 * u, 0.48 * u, 0.22 * u, 0.07 * u)); c.fillStyle = '#fff'; c.fill(); c.stroke(); c.lineWidth = W * 0.6; line(-0.24, -0.35, 0.24, -0.35); for (const q of [-0.12, 0, 0.12]) line(q, -0.25, q, -0.45); c.lineWidth = W; }
  else if (mouth === 'skew') line(-0.17, -0.3, 0.02, -0.37, 0.18, -0.33); else if (mouth === 'smirk') { mk(() => { c.moveTo(-0.16 * u, 0.36 * u); c.quadraticCurveTo(0.1 * u, 0.42 * u, 0.24 * u, 0.2 * u); }); c.stroke(); } else if (mouth === 'yawn') { mk(() => c.ellipse(0, 0.38 * u, 0.13 * u, 0.19 * u, 0, 0, 2 * PI)); c.fillStyle = D; c.fill(); c.stroke(); } else if (mouth === 'puff') { line(-0.09, -0.32, 0.09, -0.32); arc(-0.2, -0.32, 0.12, 0.6, 1.4); arc(0.2, -0.32, 0.12, 1.6, 0.4); }
  if (ex === 'vein') { c.strokeStyle = PAL.r; c.translate(0.62 * u, -0.62 * u); for (let i = 0; i < 4; i++) { c.rotate(PI / 2); c.beginPath(); c.arc(0.12 * u, 0.12 * u, 0.09 * u, PI, 1.5 * PI); c.stroke(); } }
  c.restore();
}
export function football(g, x, y, r, a = 0, dark = '#1d3f8f') {
  const c = g.c, p = new Path2D(); p.arc(0, 0, r, 0, 2 * PI); c.save(); c.translate(x, -y); c.fillStyle = '#fff'; c.fill(p); c.save(); c.clip(p); c.rotate(-a * PI / 180); c.fillStyle = dark; c.strokeStyle = INK; c.lineWidth = Math.max(r * 0.045, 0.4);
  const pent = (X, Y, R, o) => { c.beginPath(); for (let i = 0; i < 5; i++) c.lineTo(X + Math.sin(o + i * 1.2566) * R, Y - Math.cos(o + i * 1.2566) * R); c.closePath(); c.fill(); };
  pent(0, 0, r * 0.36, 0); for (let i = 0; i < 5; i++) { const A = i * 1.2566, s = Math.sin(A), k = -Math.cos(A); c.beginPath(); c.moveTo(s * r * 0.36, k * r * 0.36); c.lineTo(s * r * 0.68, k * r * 0.68); c.stroke(); pent(Math.sin(A) * r * 0.98, -Math.cos(A) * r * 0.98, r * 0.34, A + PI); const B = A + 0.628; c.beginPath(); c.moveTo(s * r * 0.68, k * r * 0.68); c.lineTo(Math.sin(B) * r * 0.78, -Math.cos(B) * r * 0.78); c.lineTo(Math.sin(A + 1.2566) * r * 0.68, -Math.cos(A + 1.2566) * r * 0.68); c.stroke(); }
  c.restore(); const d = r * 0.2, q = new Path2D(); c.save(); c.clip(p); q.rect(-4000, -4000, 8000, 8000); q.arc(-d, -d, r, 0, 2 * PI); c.fillStyle = 'rgba(20,14,50,.17)'; c.fill(q, 'evenodd'); c.restore(); g.edge(p); c.restore();
}
