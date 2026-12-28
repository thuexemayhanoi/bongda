// Puts the people into the store: FCH main cast, FTP their other clothes, FMG building blocks, FAO club kits, FNM faces, FNV townspeople.
import { STORE, MOODS } from './pen.js';
import { read, person, heightOf, pose } from './person.js';
import { CAST, OUTFITS, MODULES, KITS } from './cast.js';
import PEOPLE from './people.js';
import BEASTS from './beasts.js';
import { load } from './store.js';
const lines = t => t.split('\n').filter(s => s.includes('|')).map(s => { const i = s.indexOf('|'); return [s.slice(0, i).trim(), s.slice(i + 1)]; });
const bad = [], put = (id, spec) => { if (STORE[id]) bad.push('twice ' + id); try { read(spec); const cm = heightOf(spec); STORE[id] = { id, cm: 100, tall: cm, spec, draw: (g, po) => person(g, spec, typeof po === 'string' ? (po ? pose(po) : {}) : po || {}) }; } catch (e) { bad.push(id + ': ' + e.message); } };
// new parts take the place of the old ones of the same kind; "n:" alone takes a part away; "on:" adds
export const wear = (base, over) => { const [b, ...be] = base.split('|'), [o, ...oe] = over.split('|'), K = new Map(), on = []; for (const [src, tk] of [...b.trim().split(/\s+/).map(v => [0, v]), ...o.trim().split(/\s+/).map(v => [1, v])]) { if (!tk) continue; const k = tk.slice(0, tk.indexOf(':')); if (k === 'on') { if (tk === 'on:') continue; if (src || !/^on:(whistle|scarf)/.test(tk) || !/on:scarf/.test(o)) on.push(tk); } else if (k === 'in' && src === 0) K.set('in', tk); else K.set(k, tk); } return [...K.values()].filter(v => !/^\w+:$/.test(v)).concat([...new Set(on)]).join(' ') + [...be, ...oe].map(e => ' |' + e).join(''); };
const cast = {}; for (const [n, s] of lines(CAST)) { cast[+n] = s; put('FCH-' + n, s); }
for (const [n, s] of lines(OUTFITS)) { const i = s.indexOf('|'); put('FTP-' + n, wear(cast[+s.slice(0, i)], s.slice(i + 1))); }
for (const [n, s] of lines(MODULES)) put('FMG-' + n, s);
for (const [n, s] of lines(KITS)) put('FAO-' + n, s);
Object.keys(MOODS).slice(10).forEach((k, i) => { const id = 'FNM-' + String(i + 1).padStart(3, '0'), s = wear(cast[1], 'm:' + k); STORE[id] = { id, cm: 100, mood: k, draw: g => g.draw(`{0 50; C 0 0 46 e; F 0 0 48 ${k}; }`) }; });
for (const [n, s] of lines(PEOPLE)) put('FNV-' + n, s);
load(BEASTS, 'FNV-');
if (bad.length) throw Error(bad.join('\n'));
export { cast };
