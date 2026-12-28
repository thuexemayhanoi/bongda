// Contact sheet:  node kit/sheet.mjs <out.jpg> <prefix> <from> <to> [columns] [cell] [t]
import { createCanvas } from './node.mjs';
import fs from 'node:fs'; import { Pen, STORE } from './pen.js'; import './all.js';
const [out, pre, a, b, cols = 10, cell = 190, t = 0.4, how = ''] = process.argv.slice(2), A = JSON.parse(fs.readFileSync(new URL('../assets.json', import.meta.url))), nm = Object.fromEntries(A.map(x => [x.id, x.name]));
const show = (g, id) => { const q = STORE[id]; if (q.draw) q.draw(g, how); else g.draw(q.code); }, MW = 1400, MH = 1000, MX = 700, MY = 760, MS = 0.5, m = createCanvas(MW, MH), y = m.getContext('2d', { willReadFrequently: true });
const ids = process.env.IDS ? process.env.IDS.split(',') : Object.keys(STORE).filter(i => i.startsWith(pre) && +i.slice(pre.length) >= +a && +i.slice(pre.length) <= +b).filter(i => process.env.ONLY !== 'code' || !STORE[i].spec).sort();
const C = +cols, S = +cell, c = createCanvas(C * S, Math.ceil(ids.length / C) * (S + 18)), x = c.getContext('2d'); x.fillStyle = '#e9eef3'; x.fillRect(0, 0, c.width, c.height);
ids.forEach((id, i) => {
  const X = (i % C) * S, Y = Math.floor(i / C) * (S + 18); x.strokeStyle = '#c4ccd6'; x.lineWidth = 1; x.strokeRect(X, Y, S, S + 18);
  // measure, then fit
  y.setTransform(1, 0, 0, 1, 0, 0); y.clearRect(0, 0, MW, MH); y.setTransform(MS, 0, 0, MS, MX, MY); try { show(new Pen(y, { t: +t, lw: 3.4 }), id); } catch (e) { console.log(id, e.message); return; } const d = new Uint32Array(y.getImageData(0, 0, MW, MH).data.buffer); let x0 = MW, x1 = 0, y0 = MH, y1 = 0; for (let j = 0; j < d.length; j++) if (d[j] >>> 27) { const u = j % MW, v = (j / MW) | 0; if (u < x0) x0 = u; if (u > x1) x1 = u; if (v < y0) y0 = v; if (v > y1) y1 = v; }
  const w = (x1 - x0) / MS, h = (y1 - y0) / MS, k = Math.min((S - 12) / w, (S - 12) / h, 1.8), cx = ((x0 + x1) / 2 - MX) / MS, cy = ((y0 + y1) / 2 - MY) / MS;
  x.save(); x.beginPath(); x.rect(X, Y, S, S); x.clip(); x.translate(X + S / 2 - cx * k, Y + S / 2 - cy * k); x.scale(k, k); show(new Pen(x, { t: +t, lw: STORE[id].draw ? 2.6 : 4 }), id); x.restore();
  x.fillStyle = '#12121c'; x.font = '15px Barlow'; x.textAlign = 'left'; x.fillText(id.slice(pre.length) + ' ' + (nm[id] || ''), X + 4, Y + S + 13);
});
fs.writeFileSync(out, c.toBuffer('image/jpeg', 88)); console.log(ids.length, c.width, c.height);
