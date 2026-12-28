// Reads the drawings: every line is "number height-in-cm | drawing".
import { STORE, compile } from './pen.js';
import './parts.js';
export function load(text, prefix) {
  const ids = [], bad = [];
  for (const s of text.split('\n')) {
    const i = s.indexOf('|'); if (i < 0) { if (s.trim()) throw Error('line without | : ' + s); continue; }
    const [n, cm] = s.slice(0, i).trim().split(/\s+/), id = prefix + n, code = s.slice(i + 1);
    if (STORE[id]) throw Error('twice ' + id); try { compile(code); } catch (e) { bad.push(id + ': ' + e.message); }
    STORE[id] = { id, cm: +cm, code }; ids.push(id);
  }
  if (bad.length) throw Error(bad.join('\n'));
  return ids;
}
