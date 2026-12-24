// The 3D page for a phone: plays one scene live and lets the viewer turn the camera. Built by: python3 make.py preview 2014 1290 1312
import { Stage, fonts } from './stage.js';

const $ = id => document.getElementById(id), note = $('note');
let got = 0;
const get = async (u, k) => { // with progress
  const r = await fetch(u); if (!r.ok) throw new Error(u);
  const R = r.body.getReader(), L = []; for (let q; !(q = await R.read()).done;) { L.push(q.value); got += q.value.length; note.textContent = `Đang tải sân… ${Math.min(99, Math.round(100 * got / +document.body.dataset.bytes))}%`; }
  return new Response(new Blob(L))[k]();
};
try {
  const [world, crowd, F] = await Promise.all([get('scene/world.json', 'json'), get('scene/crowd.dat', 'arrayBuffer'), get('scene/frames.json', 'json'), fonts('fonts/')]);
  const phone = Math.min(innerWidth, innerHeight) < 600, stage = new Stage(world, new Float32Array(crowd), {}, { scale: phone ? 0.5 : 0.667, aa: true });
  $('pitch').prepend(stage.out);
  let t = 0, on = !matchMedia('(prefers-reduced-motion: reduce)').matches, rate = 1, yaw = 0, tilt = 0, zoom = 1, last = 0, dirty = true;
  $('bar').max = F.length - 1;
  const turn = q => { // the camera of the film, moved round the point it looks at
    if (!yaw && !tilt && zoom === 1) return q;
    const c = [...q.c], d = [c[0] - c[3], c[1] - c[4], c[2] - c[5]], r = Math.hypot(...d), a = Math.atan2(d[1], d[0]) + yaw, e = Math.min(1.35, Math.max(0.03, Math.asin(d[2] / r) + tilt));
    c[0] = c[3] + r * Math.cos(e) * Math.cos(a); c[1] = c[4] + r * Math.cos(e) * Math.sin(a); c[2] = Math.max(0.6, c[5] + r * Math.sin(e)); c[6] *= zoom; return { ...q, c };
  };
  const label = () => { $('play').textContent = on ? 'Dừng' : 'Chạy'; };
  const loop = now => {
    const dt = Math.min(0.1, (now - last) / 1000 || 0); last = now;
    if (on) { t = (t + dt * 30 * rate) % F.length; dirty = true; }
    if (dirty) { const i = Math.floor(t); stage.draw(turn(F[i])); $('bar').value = i; dirty = false; }
    requestAnimationFrame(loop);
  };
  $('play').onclick = () => { on = !on; label(); };
  $('slow').onclick = e => { rate = rate === 1 ? 0.35 : 1; e.currentTarget.setAttribute('aria-pressed', rate !== 1); };
  $('free').onclick = () => { yaw = tilt = 0; zoom = 1; dirty = true; };
  $('bar').oninput = e => { t = +e.target.value; on = false; dirty = true; label(); };
  const P = new Map(), box = $('pitch');
  box.onpointerdown = e => { P.set(e.pointerId, [e.clientX, e.clientY]); box.setPointerCapture(e.pointerId); };
  box.onpointerup = box.onpointercancel = e => P.delete(e.pointerId);
  box.onpointermove = e => {
    const a = P.get(e.pointerId); if (!a) return;
    const o = [...P].find(([k]) => k !== e.pointerId)?.[1], b = [e.clientX, e.clientY];
    if (o) zoom = Math.min(4, Math.max(0.5, zoom * Math.hypot(b[0] - o[0], b[1] - o[1]) / Math.max(1, Math.hypot(a[0] - o[0], a[1] - o[1])))); else { yaw -= (b[0] - a[0]) * 0.006; tilt += (b[1] - a[1]) * 0.004; }
    P.set(e.pointerId, b); dirty = true;
  };
  box.onwheel = e => { e.preventDefault(); zoom = Math.min(4, Math.max(0.5, zoom * Math.exp(-e.deltaY * 0.001))); dirty = true; };
  label(); note.hidden = true; requestAnimationFrame(loop); window.ready = true;
} catch (e) { note.textContent = 'Không mở được sân 3D trên máy này. Hãy thử trình duyệt khác hoặc tải lại trang.'; console.error(e); }
