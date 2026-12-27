// Pictures and video from the three.js stage.
//   node web/render.mjs still <dir> <out.jpg folder> 1302.5 1303 ...      pictures at these seconds
//   node web/render.mjs chunk <dir> <i> [...]                             10 second pieces: <dir>/v_00012.mp4, skips what is there
//   node web/render.mjs all   <dir> <out.jpg folder>                    every picture of f_00000.json, see export.py --at
//   node web/render.mjs time  <dir> 1302.5 ...                            how long one picture takes
import { chromium } from 'playwright-core';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';

const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), [cmd, dir, ...rest] = process.argv.slice(2);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.ttf': 'font/ttf' };
let sink = null;
const srv = http.createServer((q, s) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  if (q.method === 'POST') { const b = []; q.on('data', d => b.push(d)); q.on('end', () => { sink.write(Buffer.concat(b), () => { s.writeHead(204); s.end(); }); }); return; }
  const f = u.startsWith('/data/') ? path.join(path.resolve(dir), u.slice(6)) : path.join(ROOT, u);
  if (!f.startsWith(ROOT) && !f.startsWith(path.resolve(dir))) { s.writeHead(403); return s.end(); }
  fs.readFile(f, (e, d) => { if (e) { s.writeHead(404); return s.end(); } s.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' }); s.end(d); });
});
await new Promise(ok => srv.listen(0, '127.0.0.1', ok));
const base = `http://127.0.0.1:${srv.address().port}`, world = JSON.parse(fs.readFileSync(path.join(dir, 'world.json'))), C = world.chunk;
const exe = process.env.CHROME || ['/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', 'C:/Program Files/Google/Chrome/Application/chrome.exe'].find(f => fs.existsSync(f));
const gpu = process.env.GPU === '1'; // a computer with a graphics card: GPU=1 node web/render.mjs ...
const br = await chromium.launch({ executablePath: exe, args: gpu ? ['--ignore-gpu-blocklist', '--enable-gpu'] : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const open = async cards => { const p = await br.newPage({ viewport: { width: 640, height: 360 } }); p.on('pageerror', e => { console.error('PAGE', e.message); process.exitCode = 1; }); p.on('console', m => m.type() === 'error' && !/404/.test(m.text()) && console.error('PAGE', m.text())); await p.goto(`${base}/web/capture.html?dir=/data/&scale=${process.env.SCALE || 1}&cards=${cards.join(',')}&aa=${process.env.AA || 0}&gs=${process.env.GS || 1}`); await p.waitForFunction('window.ready === true', null, { timeout: 180000 }); return p; };
const need = L => { const s = new Set(); for (const i of L) for (const m of fs.readFileSync(path.join(dir, `f_${String(i).padStart(5, '0')}.json`), 'utf8').matchAll(/"png":"([^"]+)"/g)) s.add(m[1]); return [...s]; };
try {
  if (cmd === 'still' || cmd === 'time') {
    const out = cmd === 'still' ? rest.shift() : null, T = rest.map(v => { const n = Math.min(world.frames - 1, Math.round(+v * 30)); return [v, Math.floor(n / C), n % C]; }), p = await open(need(new Set(T.map(t => t[1]))));
    if (out) fs.mkdirSync(out, { recursive: true });
    for (const [v, i, n] of T) if (out) fs.writeFileSync(path.join(out, `s_${(+v).toFixed(2).padStart(7, '0')}.jpg`), Buffer.from((await p.evaluate(([i, n]) => still(i, n), [i, n])).split(',')[1], 'base64')); else console.log(v, Math.round(await p.evaluate(([i, n]) => time(i, n), [i, n])), 'ms');
  } else if (cmd === 'all') {
    const out = rest[0], n = JSON.parse(fs.readFileSync(path.join(dir, 'f_00000.json'))).length, p = await open(need([0])); fs.mkdirSync(out, { recursive: true });
    for (let i = 0; i < n; i++) fs.writeFileSync(path.join(out, `p_${String(i).padStart(3, '0')}.jpg`), Buffer.from((await p.evaluate(([i, n]) => still(i, n), [0, i])).split(',')[1], 'base64'));
  } else if (cmd === 'chunk') {
    const L = rest.map(Number).filter(i => !fs.existsSync(path.join(dir, `v_${String(i).padStart(5, '0')}.mp4`))); if (L.length) {
      const p = await open(need(L));
      for (const i of L) {
        const o = path.join(dir, `v_${String(i).padStart(5, '0')}`), t0 = Date.now();
        const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', '30', '-i', '-', '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-preset', process.env.PRESET || 'faster', '-crf', process.env.CRF || '23', '-maxrate', `${process.env.RATE || 9}M`, '-bufsize', `${2 * (process.env.RATE || 9)}M`, '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-video_track_timescale', '30000', '-f', 'mp4', o + '.tmp'], { stdio: ['pipe', 'inherit', 'inherit'] });
        sink = ff.stdin; const done = new Promise((ok, no) => ff.on('close', c => (c ? no(new Error('ffmpeg ' + c)) : ok()))); await p.evaluate(([i, C, u]) => run(i, 0, C, u), [i, C, base + '/frame']); ff.stdin.end(); await done; fs.renameSync(o + '.tmp', o + '.mp4'); console.log(`chunk ${i} ${((Date.now() - t0) / 1000).toFixed(1)} s`);
      }
    }
  } else if (cmd === 'parts' || cmd === 'exp') { const T = rest.map(v => { const n = Math.round(+v * 30); return [v, Math.floor(n / C), n % C]; }), p = await open(need(new Set(T.map(t => t[1])))); for (const [v, i, n] of T) console.log(v, await p.evaluate(([i, n, c]) => globalThis[c](i, n), [i, n, cmd]));
  } else console.log('still | chunk | time | parts');
} finally { await br.close(); srv.close(); }
