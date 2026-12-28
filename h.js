window.H = (() => {
  const RAW = 'https://raw.githubusercontent.com/thuexemayhanoi/bongda/', z = s => new Promise(r => setTimeout(r, s)), D = () => document.querySelector('ytcp-uploads-dialog'), vis = e => e && e.getClientRects().length > 0;
  const until = async (f, ms = 20000) => { const t = Date.now(); for (;;) { const v = f(); if (v) return v; if (Date.now() - t > ms) return null; await z(250); } };
  const S = { p: null, f: null, e: null };
  const load = async v => { S.M = await (await fetch(`${RAW}tam-meta/meta.json?v=${v}`, { cache: 'no-store' })).json(); return Object.keys(S.M).length; };
  const get = n => { const m = S.M[n]; Object.assign(S, { n, p: [0, m.k], f: null, e: null }); (async () => { const B = []; for (let i = 0; i < m.k; i++) { let r; for (let t = 0; t < 4; t++) { try { r = await fetch(`${RAW}tam-${n}/p${String(i).padStart(2, '0')}`); if (r.ok) break; } catch (e) { r = null; } await z(2000); } if (!r || !r.ok) throw new Error('piece ' + i); B.push(await r.blob()); S.p[0] = i + 1; } const f = new File(B, m.file, { type: 'video/mp4', lastModified: Date.now() }); if (f.size !== m.size) throw new Error('size ' + f.size); S.f = f; })().catch(e => { S.e = String(e); }); return 'get ' + n; };
  const put = (inp, f) => { const d = new DataTransfer(); d.items.add(f); inp.files = d.files; inp.dispatchEvent(new Event('change', { bubbles: true })); };
  const type = (box, t) => { box.focus(); const s = getSelection(), r = document.createRange(); r.selectNodeContents(box); s.removeAllRanges(); s.addRange(r); document.execCommand('insertText', false, t); box.dispatchEvent(new Event('input', { bubbles: true })); box.blur(); };
  const radio = n => { const r = D().querySelector(`tp-yt-paper-radio-button[name="${n}"]`); if (r && r.getAttribute('aria-checked') !== 'true') r.click(); return r && r.getAttribute('aria-checked'); };
  const start = async () => { const i = await until(() => document.querySelector('ytcp-uploads-dialog input[type=file][name=Filedata]')); if (!i || !S.f) return 'no input/file'; put(i, S.f); return (await until(() => D().querySelectorAll('#textbox').length >= 2, 40000)) ? 'dialog' : 'no dialog'; };
  const fill = async (n, pl) => {
    const m = S.M[n], d = D(), tb = d.querySelectorAll('#textbox'); type(tb[0], m.title); await z(300); type(tb[1], m.desc.replace('__PL__', pl || '__PL__')); await z(300);
    const more = d.querySelector('#toggle-button'); if (more && /Hiện thêm/.test(more.innerText)) { (more.querySelector('button') || more).click(); await z(1500); }
    const R = [radio('VIDEO_MADE_FOR_KIDS_NOT_MFK'), radio('VIDEO_HAS_ALTERED_CONTENT_YES'), radio('VIDEO_PAID_PRODUCT_PLACEMENT_NO')];
    const tg = d.querySelector('#tags-container') || d.querySelector('ytcp-form-input-container#tags-container'); const cl = tg && tg.querySelector('#clear-button'); if (vis(cl)) { cl.click(); await z(500); }
    const ti = tg && tg.querySelector('input#text-input, input'); if (ti) { ti.focus(); const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set; set.call(ti, m.tags.join(',') + ','); ti.dispatchEvent(new Event('input', { bubbles: true })); await z(600); ti.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', keyCode: 13, which: 13, bubbles: true, composed: true })); await z(400); ti.blur(); }
    return state();
  };
  const state = () => { const d = D(); if (!d) return 'closed'; const tb = d.querySelectorAll('#textbox'); return { title: tb[0] && tb[0].innerText.trim(), desc: tb[1] && tb[1].innerText.trim().length, tags: d.querySelectorAll('#tags-container ytcp-chip').length, radios: ['VIDEO_MADE_FOR_KIDS_NOT_MFK', 'VIDEO_HAS_ALTERED_CONTENT_YES', 'VIDEO_PAID_PRODUCT_PLACEMENT_NO'].map(n => { const r = d.querySelector(`tp-yt-paper-radio-button[name="${n}"]`); return r && r.getAttribute('aria-checked'); }).join(), prog: prog() }; };
  const prog = () => { const d = D(); const e = d && d.querySelector('ytcp-video-upload-progress'); return e ? e.innerText.trim().replace(/\s+/g, ' ').slice(0, 90) : ''; };
  return { S, z, D, until, load, get, put, type, radio, start, fill, state, prog, vis };
})(); 'H';
