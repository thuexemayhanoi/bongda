// Pictures of sets:  node kit/setsheet.mjs <out.jpg> <prefix> <from> <to> [columns] [width] [mode: sq | wide | tall] [t]
import { createCanvas } from './node.mjs';
import fs from 'node:fs'; import { Pen, STORE } from './pen.js'; import './all.js';
const [out, pre, a, b, cols = 6, W = 300, mode = 'sq', t = 0.6] = process.argv.slice(2), A = JSON.parse(fs.readFileSync(new URL('../assets.json', import.meta.url))), nm = Object.fromEntries(A.map(x => [x.id, x.name]));
const V = { sq: [-100, 0, 200, 200], wide: [-100, 44, 200, 112.5], tall: [-56.25, 0, 112.5, 200] }[mode], w = +W, h = Math.round(w * V[3] / V[2]), k = w / V[2];
const ids = process.env.IDS ? process.env.IDS.split(',') : Object.keys(STORE).filter(i => i.startsWith(pre) && +i.slice(pre.length) >= +a && +i.slice(pre.length) <= +b).sort(), C = +cols, c = createCanvas(C * w, Math.ceil(ids.length / C) * (h + 16)), x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height);
ids.forEach((id, i) => {
  const VV = mode === 'wide' && STORE[id].wide || V, X = (i % C) * w, Y = Math.floor(i / C) * (h + 16); x.save(); x.beginPath(); x.rect(X + 1, Y, w - 2, h); x.clip(); x.translate(X - VV[0] * k, Y + (VV[1] + VV[3]) * k); x.scale(k, k);
  try { new Pen(x, { t: +t, lw: 0.55 }).draw(STORE[id].code); } catch (e) { console.log(id, e.message); } x.restore(); x.restore?.();
  x.fillStyle = '#12121c'; x.font = '14px Barlow'; x.textAlign = 'left'; x.textBaseline = 'alphabetic'; x.fillText(id.slice(pre.length) + ' ' + (nm[id] || ''), X + 4, Y + h + 12);
});
fs.writeFileSync(out, c.toBuffer('image/jpeg', 88)); console.log(ids.length, c.width, c.height);
