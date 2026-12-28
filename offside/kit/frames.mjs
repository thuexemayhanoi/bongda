// Where a landscape camera stands in each set so that no sign is cut by the edge of the picture:  node kit/frames.mjs  -> kit/frames.js
// A set is 200 x 200. The landscape picture is [-100, y, 200, 112.5]; y is 44 unless a sign would be cut in two.
import { createCanvas } from './node.mjs';
import fs from 'node:fs'; import { Pen, STORE } from './pen.js'; import './all.js';
const S = 4, c = createCanvas(200 * S, 200 * S), x = c.getContext('2d'), P = Object.getPrototypeOf(x), out = {}, left = [], H = 112.5;
let box = null; const real = P.fillText; P.fillText = function (t, a, b, ...r) { if (box && String(t).trim()) { const m = this.measureText(t), M = this.getTransform(), ys = [], xs = []; for (const X of [-m.actualBoundingBoxLeft, m.actualBoundingBoxRight]) for (const Y of [-m.actualBoundingBoxAscent, m.actualBoundingBoxDescent]) { xs.push(M.a * (a + X) + M.c * (b + Y) + M.e); ys.push(M.b * (a + X) + M.d * (b + Y) + M.f); } box.push([200 - Math.max(...ys) / S, 200 - Math.min(...ys) / S, Math.min(...xs) / S - 100, Math.max(...xs) / S - 100]); } return real.call(this, t, a, b, ...r); };
for (const id of Object.keys(STORE).filter(i => /^FB[CV]-/.test(i)).sort()) {
  x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, 800, 800); x.setTransform(S, 0, 0, S, 100 * S, 200 * S); box = []; const q = STORE[id], g = new Pen(x, { t: .6, lw: .55 }); q.draw ? q.draw(g) : g.draw(q.code);
  const T = box.filter(b => b[1] - b[0] > 2.2 && b[3] > -100 && b[2] < 100).map(b => [b[0] - (b[1] - b[0]) * .3, b[1] + (b[1] - b[0]) * .3]); box = null;
  const cost = y => T.reduce((s, [a, b]) => { const cut = (e) => Math.max(0, Math.min(e - a, b - e)) / (b - a); return s + (cut(y + H) + cut(y)) * 40; }, 0) + (y < 44 ? (44 - y) * .1 : (y - 44) * .35);
  let best = 44; for (let y = 24; y <= 60; y++) if (cost(y) < cost(best) - 1e-6) best = y;
  if (best !== 44) out[id] = best; if (T.some(([a, b]) => (best + H > a + .3 && best + H < b - .3) || (best > a + .3 && best < b - .3))) left.push(id);
}
fs.writeFileSync(new URL('./frames.js', import.meta.url), '// Lower edge of the landscape picture in the sets where 44 would cut a sign in two. Made by frames.mjs.\nexport default ' + JSON.stringify(out).replace(/,/g, ', ') + ';\n'); console.log(Object.keys(out).length, 'moved; still cut:', left.join(' '));
