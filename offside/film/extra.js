// A few more things that only the films need: x1, x2 ... in a script. 100 units high, first the real height in cm.
import { STORE } from '../kit/pen.js';
const goat = STORE['FNV-221'].code;
const ALIVE = [2]; // these stand on the ground, breathe and talk
const X = {
  1: [70, '@shirt b w 40 11; R -24 12 16 16 y 1; {m; }; l -24 18 -28 18 r 2; l -8 22 -4 22 r 2; l -16 28 -16 32 r 2'], // the lucky shirt with the patch
  2: [80, goat + '; Q -35 32 -34 57 0 59 24 57 27 36 0 27 b; T -4 43 17 w 11; Q 20 56 24 74 34 70 40 56 b'], // the goat in the lucky shirt
};
for (const [n, [cm, code]] of Object.entries(X)) STORE['FDX-' + String(n).padStart(3, '0')] = { id: 'FDX-' + n, cm, code, alive: ALIVE.includes(+n) };
