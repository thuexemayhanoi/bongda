// Reads a script (shorts/S01/script.txt) and turns it into a plan:  node film/script.mjs shorts/S01/script.txt [plan.json]
// The way of writing is explained in film/README.md. Every wrong name, face, pose or asset is an error with its line number.
import fs from 'node:fs'; import { fileURLToPath } from 'node:url';
import '../kit/node.mjs'; import { STORE, MOODS } from '../kit/pen.js'; import '../kit/all.js'; import './extra.js'; import { STANCE, pose, read as clothes } from '../kit/person.js';
const WHO = { pip: 'FCH-001', ger: 'FCH-002', gus: 'FCH-003', til: 'FCH-004', baz: 'FCH-005', bog: 'FCH-006', ref: 'FCH-007', nan: 'FCH-008' };
const KIND = { n: 'FNV', p: 'FDC', d: 'FDN', b: 'FBG', t: 'FTP', a: 'FAO', c: 'FCC', f: 'FHU', g: 'FMG', x: 'FDX' };
const FLAGS = new Set('l run walk talk feet hands still'.split(' ')), ATTR = new Set('to run fly roll at till pop hop jump shake float spin grow rot flip drop swing in out f b w u bg solo pulse blink trail slow'.split(' '));
const COL = 'r R b B y Y g G w W k K n N o O p P i I s S t T c C l L e E m M'.split(' ');
export function idOf(a) { if (WHO[a]) return WHO[a]; if (a === 'ball') return 'ball'; const m = /^([npdbtacfgx])(\d+)$/.exec(a); return m ? KIND[m[1]] + '-' + m[2].padStart(3, '0') : null; }
const num = (v, w) => { if (v === undefined || v === '' || !isFinite(+v)) throw Error('number? ' + w); return +v; };
const WORN = ['top', 'bot', 'so', 'sl', 'sl2', 'sh', 'n', 'hat', 'gl', 'on', 'belt']; // other clothes on the same person: .W53 those of FNV-053, .w(top:shirt,r,w_n:7) these
export function dress(spec, other, all) { const t = s => s.split('|')[0].trim().split(/\s+/), k = v => v.split(':')[0], O = t(other).filter(v => WORN.includes(k(v))), has = new Set(O.map(k)); return [...t(spec).filter(v => !(all ? WORN.includes(k(v)) || k(v) === 'in' : has.has(k(v)) || k(v) === 'in' && /(^|\s)in:(\s|$)/.test(other))), ...O].join(' '); }
function actor(tok) { // pip.run.joy:2@-20,50*1.2^to=30^at=1
  const m = /^("[^"]*"|law"[^"]*"|[a-z]+\d*)(:[a-z0-9]+)?((?:\.(?:w?\([^)]*\)|[A-Za-z_0-9\-]+))*)(@-?[\d.]+(?:,-?[\d.]+)?)?(\*[\d.]+)?((?:\^[a-z]+(?:=[-\d.,]+)?)*)$/.exec(tok); if (!m) throw Error('cannot read "' + tok + '"');
  const [, who, key = '', mods, at, size, attrs] = m, o = { key: who + key }; let words = (mods || '').match(/w?\([^)]*\)|[A-Za-z_0-9\-]+/g) || [];
  if (who[0] === '"' || who.startsWith('law"')) { o.type = who[0] === '"' ? 'sign' : 'law'; o.text = who.replace(/^law/, '').slice(1, -1).replace(/_/g, ' '); o.key = who.replace(/[^A-Za-z0-9"]/g, '') + key; for (const w of words) { if (COL.includes(w)) o.col = w; else if (w === 'no') o.bare = 1; else throw Error('colour? ' + w); } }
  else { const id = idOf(who); if (!id || id !== 'ball' && !STORE[id]) throw Error('nobody is called ' + who); o.id = id; const g = id.slice(0, 3);
    o.type = id === 'ball' ? 'ball' : id === 'FCH-002' ? 'ger' : STORE[id].spec ? 'man' : g === 'FCC' ? 'trick' : g === 'FHU' ? 'fx' : g === 'FBG' ? 'look' : g === 'FNV' || STORE[id].alive ? 'beast' : 'thing';
    let raw = ''; for (const w of words) { if (w[0] === '(') raw += ' ' + w.slice(1, -1).replace(/_/g, ' '); else if (/^T\d+$/.test(w)) { o.id = 'FTP-' + w.slice(1).padStart(3, '0'); if (!STORE[o.id]) throw Error('no costume ' + w); delete o.spec; } else if (/^W\d+$/.test(w) || w.startsWith('w(')) { const c = w[0] === 'W' ? STORE['FNV-' + w.slice(1).padStart(3, '0')]?.spec : w.slice(2, -1).replace(/_/g, ' '); if (!c) throw Error('no clothes ' + w); o.spec = dress(STORE[o.id].spec, c, w[0] === 'W'); clothes(o.spec); } else if (/^M\d+$/.test(w)) { o.move = 'FDT-' + w.slice(1).padStart(3, '0'); if (!STORE[o.move]) throw Error('no move ' + w); } else if (FLAGS.has(w)) { o[w === 'l' ? 'left' : w] = 1; if (w === 'run') o.stance = 'run'; if (w === 'walk') o.stance = 'walk'; } else if (MOODS[w]) o.mood = w; else if (STANCE[w]) o.stance = w; else throw Error('no pose or face "' + w + '"'); }
    if (raw) { pose(raw); o.raw = raw.trim(); } }
  if (at) { const [x, y] = at.slice(1).split(','); o.x = num(x, tok); if (y !== undefined) o.y = num(y, tok); } if (size) o.size = num(size.slice(1), tok);
  o.at = {}; for (const a of attrs.split('^').filter(Boolean)) { const [k, v] = a.split('='); if (/^m\d$/.test(k)) { o.mark = +k[1]; continue; } if (!ATTR.has(k)) throw Error('no movement ^' + k); o.at[k] = v === undefined ? true : v.split(',').map(q => num(q, a)); }
  return o;
}
const split = s => { const r = []; let q = 0, d = 0, c = ''; for (const h of s) { if (h === '"') q ^= 1; if (h === '(') d++; if (h === ')') d--; if (h === ' ' && !q && !d) { if (c) r.push(c); c = ''; } else c += h; } if (c) r.push(c); return r; };
function speech(s) { // -> { segs: [{ who, up, text }], items: [{ kind, at: word number, ... }] }
  const segs = [], items = []; let n = 0, who = '', buf = '', acc = 0; const add = o => { if (/[A-Za-z0-9]/.test(buf)) acc = 0; items.push({ ...o, at: count(), gap: +acc.toFixed(2) }); }, wait = v => { const had = /[A-Za-z0-9]/.test(buf); flush(); if (had) acc = 0; for (const o of items) if (o.at === n && o.gap !== undefined) o.hold = 1; if (segs.length) segs[segs.length - 1].rest = +((had ? 0 : segs[segs.length - 1].rest || 0) + v).toFixed(2); else items.push({ kind: 'lead', s: v, at: 0 }); acc += v; };
  const flush = () => { const t = buf.replace(/\s+/g, ' ').trim(); if (/[A-Za-z0-9]/.test(t)) { segs.push({ who, text: t }); n += t.split(' ').filter(w => /[A-Za-z0-9]/.test(w)).length; } else if (t && segs.length) segs[segs.length - 1].text += t; buf = ''; };
  const count = () => n + buf.split(/\s+/).filter(w => /[A-Za-z0-9]/.test(w)).length;
  const re = /<(\d)>|~([ac])(\d+)(?:\*([\d.]+))?|\{\{([^}]+)\}\}(?::([a-zA-Z]))?|\((\.?\d[\d.]*)\)|([a-z]+\d*(?::\w+)?)"([^"]*)"|([^<~{(a-z"]+|[a-z]+\d*(?::\w+)?(?=")|[a-z]+\d*|.)/gs; let m;
  while ((m = re.exec(s))) {
    if (m[1]) add({ kind: 'mark', n: +m[1] }); else if (m[2]) add({ kind: 'sfx', id: (m[2] === 'a' ? 'FAT-' : 'FTC-') + m[3].padStart(3, '0'), vol: +(m[4] || 1) }); else if (m[5]) add({ kind: 'pop', text: m[5].trim(), col: m[6] || 'y' });
    else if (m[7]) wait(+m[7]); else if (m[8] !== undefined && m[9] !== undefined) { if (!idOf(m[8].split(':')[0])) throw Error('who speaks? ' + m[8]); flush(); who = m[8]; for (const q of m[9].split(/(<\d>|~[ac]\d+(?:\*[\d.]+)?|\(\.?\d[\d.]*\)|\{\{[^}]+\}\}(?::[a-zA-Z])?)/)) { let k; if ((k = /^<(\d)>$/.exec(q))) add({ kind: 'mark', n: +k[1] }); else if ((k = /^~([ac])(\d+)(?:\*([\d.]+))?$/.exec(q))) add({ kind: 'sfx', id: (k[1] === 'a' ? 'FAT-' : 'FTC-') + k[2].padStart(3, '0'), vol: +(k[3] || 1) }); else if ((k = /^\((\.?\d[\d.]*)\)$/.exec(q))) wait(+k[1]); else if ((k = /^\{\{([^}]+)\}\}(?::([a-zA-Z]))?$/.exec(q))) add({ kind: 'pop', text: k[1].trim(), col: k[2] || 'y' }); else buf += q; } flush(); who = ''; } else buf += m[0];
  }
  flush(); return { segs, items, words: n };
}
export function read(file) { const p = parse(fs.readFileSync(file, 'utf8'), file); if (p.head.poster) { const q = parse(`id: x\ntitle: x\nthumb: x\nhook: x\ndesc: x\ntags: x\npin: x\nrule: x\n---\n${p.head.poster} | x`, file + ' poster'); p.bad.push(...q.bad); p.poster = q.beats[0]; } else p.bad.push(`${file}: no poster:`); return p; }
function parse(text, file) {
  const L = text.split('\n'), H = {}, B = [], bad = []; let chapter = '', i = 0, music = null, set = null, cast = new Map(), n = 0;
  for (; i < L.length && L[i].trim() !== '---'; i++) { const k = L[i].indexOf(':'); if (k > 0) H[L[i].slice(0, k).trim()] = L[i].slice(k + 1).trim(); }
  if (H.end) L.push('# 1 .9', `${H.endset || 3} wide | pip.wave.joy@-9,46 til.wave.joy@9,46 | ${H.end}`);
  for (i++; i < L.length; i++) { const s = L[i].trim(); if (!s || s.startsWith('//')) continue; try {
    if (s[0] === '#') { const [id, vol] = s.slice(1).trim().split(/\s+/); music = { id: /^\d+$/.test(id) ? 'FNH-' + id.padStart(3, '0') : id, vol: +(vol || 1) }; if (!fs.existsSync(new URL(`../sound/files/${music.id}.ogg`, import.meta.url))) throw Error('no music ' + id); continue; }
    if (s.startsWith('== ')) { chapter = s.slice(3).trim(); if (chapter.length > 40) throw Error('chapter longer than 40'); continue; }
    const P = s.split('|').map(v => v.trim()); if (P.length !== 3) throw Error('three parts: set and camera | cast | words');
    const b = { n: ++n, line: i + 1, cam: 'auto', cam2: '' }; let fresh = false;
    for (const w of P[0].split(/\s+/).filter(Boolean)) { const q = /^(?:([a-z]?)(\d{1,3}))$/.exec(w); if (q) { const id = (q[1] === 'v' ? 'FBV-' : q[1] === 's' ? 'FTR-' : 'FBC-') + q[2].padStart(3, '0'); if (!STORE[id]) throw Error('no set ' + w); if (id !== set) { fresh = true; set = id; } } else { const c = /^(wide|mid|auto|cu|top|low|as)(?:=(-?[a-z0-9":.]+(?:,-?[a-z\d.:]+)*))?([+\-!=<>~]*)$/.exec(w); if (!c) throw Error('camera? ' + w); b.cam = c[1]; if (c[2]) b.on = c[2]; b.cam2 = c[3] || ''; } }
    if (!set) throw Error('no set yet'); if (fresh) cast = new Map(); b.set = set; b.fresh = fresh;
    const next = new Map([...cast].map(([k, v]) => [k, { ...v, was: 1, at: Object.fromEntries(Object.entries(v.at).filter(([q]) => ['rot', 'flip', 'f', 'b', 'float', 'swing', 'w', 'bg', 'pulse'].includes(q))), mark: undefined, ...(v.at.to ? { x: v.at.to[0], y: v.at.to[1] ?? v.y, left: v.at.to[0] < v.x ? 1 : 0, stance: ['run', 'walk'].includes(v.stance) ? 'stand' : v.stance, run: 0, walk: 0 } : {}), ...(v.at.fly ? { x: v.at.fly[0], y: v.at.fly[1] ?? v.y } : {}), ...(v.at.roll ? { x: v.at.roll[0] } : {}), ...(v.at.grow ? { size: (v.size ?? 1) * v.at.grow[0] } : {}) }]).filter(([, v]) => !['fx', 'trick', 'law'].includes(v.type) && !v.gone));
    for (const [k, v] of cast) if (v.at.out) next.delete(k);
    for (const t of split(P[1])) { if (t === '!') { next.clear(); continue; } if (t[0] === '-') { const k = t[1] === '"' ? t.slice(1).replace(/^("[^"]*")/, v => v.replace(/[^A-Za-z0-9"]/g, '')) : t.slice(1); if (!next.has(k)) throw Error('not here: ' + k); next.delete(k); continue; } const o = actor(t), old = next.get(o.key); if (o.x === undefined && !old && !['trick', 'law'].includes(o.type)) throw Error('where does it stand? ' + t);
      if (old) { const { at, ...r } = o; const c = { ...old, ...r, id: o.spec || o.id !== idOf(o.key.split(':')[0]) ? o.id : old.id, at: { ...old.at, ...at }, was: 1 }; if (o.stance || o.raw || o.move) { if (!o.move) delete c.move; if (!o.raw) delete c.raw; if (!o.run) c.run = 0; if (!o.walk) c.walk = 0; if (!o.stance && o.move) c.stance = undefined; } if (!o.left && (o.stance || o.x !== undefined || o.mood === undefined)) c.left = /\.l(\.|@|\^|\*|$)/.test(t) ? 1 : o.x !== undefined || o.stance ? 0 : old.left; c.talk = o.talk || 0; next.set(o.key, c); } else next.set(o.key, o); }
    cast = next; b.cast = [...next.values()].map(v => ({ ...v })); Object.assign(b, speech(P[2])); if (!b.segs.length) throw Error('nobody says anything'); b.music = music; if (chapter) { b.chapter = chapter; chapter = ''; } B.push(b);
    for (const it of b.items) if (it.kind === 'sfx' && !fs.existsSync(new URL(`../sound/files/${it.id}.ogg`, import.meta.url))) throw Error('no sound ' + it.id);
  } catch (e) { bad.push(`${file}:${i + 1}: ${e.message}`); } }
  if (H.id?.[0] === 'L' && !H.end) bad.push(`${file}: no end:`);
  for (const k of ['id', 'title', 'thumb', 'hook', 'desc', 'tags', 'pin', 'rule']) if (!H[k]) bad.push(`${file}: no ${k}:`);
  if (H.title && H.title.length > 95) bad.push(`${file}: title longer than 95`);
  return { head: H, close: !!H.end, beats: B, bad, words: B.reduce((a, b) => a + b.words, 0), rests: +B.reduce((a, b) => a + b.segs.reduce((q, x) => q + (x.rest || 0), 0), 0).toFixed(1) };
}
if (process.argv[1] === fileURLToPath(import.meta.url)) { let e = 0; for (const f of process.argv.slice(2).filter(a => a.endsWith('.txt'))) { const p = read(f), o = process.argv.slice(2).find(a => a.endsWith('.json')); if (p.bad.length) { console.log(p.bad.join('\n')); e = 1; } else if (o) fs.writeFileSync(o, JSON.stringify(p)); console.log(p.head.id, p.beats.length, 'beats', p.words, 'words', p.rests, 's of pauses', new Set(p.beats.map(b => b.set)).size, 'sets'); } process.exit(e); }
