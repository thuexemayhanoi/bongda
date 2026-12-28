// Every drawing of the kit, loaded once.
import { load } from './store.js';
import { STORE, MOODS } from './pen.js';
import p1 from './props1.js'; import p2 from './props2.js'; import p3 from './props3.js'; import p4 from './props4.js'; import p5 from './props5.js';
import p6 from './props6.js'; import p7 from './props7.js'; import p8 from './props8.js'; import p9 from './props9.js'; import p0 from './props0.js';
for (const p of [p1, p2, p3, p4, p5, p6, p7, p8, p9]) load(p, 'FDC-');
load(p0, 'FDN-');
import './scene.js';
import s1 from './sets1.js';
import s2 from './sets2.js';
import s3 from './sets3.js';
import s4 from './sets4.js';
for (const p of [s1, s2, s3, s4]) load(p, 'FBC-');
const { default: looks } = await import('./looks.js'); // needs the sets above
export { looks };
import frames from './frames.js';
for (const id of Object.keys(STORE)) if (/^FB[CV]-/.test(id)) STORE[id].wide = [-100, frames[id] ?? 44, 200, 112.5]; // the landscape picture of a set; the upright one is always [-56.25, 0, 112.5, 200]
export { cast, wear } from './roster.js';
export { default as moves } from './moves.js';
import balls from './balls.js';
load(balls, 'FBG-');
// Gerald, the ball with a face and one patch. How he is drawn: a mood, then "feet" and "hands" when he needs them: U FCH-002 0 0 1 joy feet hands
STORE['FCH-002'] = { id: 'FCH-002', cm: 22, draw: (g, how) => { const w = String(how || '').split(/\s+/).filter(Boolean), m = w.find(k => MOODS[k]) || 'smile'; g.draw(`${w.includes('feet') ? '@feet; ' : ''}@ger ${m}${w.includes('hands') ? '; @hands' : ''}`); } };
export { default as tricks } from './tricks.js';
export { default as effects } from './fx.js';
export { shot } from './camera.js';
