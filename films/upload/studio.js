// what the upload page needs; travels inside the film (up.py), started with eval(M.lib)
window.__w = ms => new Promise(q => setTimeout(q, ms)); window.__q = (s, r) => (r || document).querySelector(s); window.__log = [];
window.__until = async (f, ms) => { for (let t = 0; t < (ms || 15000); t += 300) { const v = f(); if (v) return v; await __w(300); } return null; };
window.__run = f => { __log.length = 0; (async () => { try { await f(); __log.push('END'); } catch (e) { __log.push('ERR ' + e); } })(); return 'go'; };
window.__wait = async (n = 40) => { for (let t = 0; t < n && !__log.some(x => /^(END|ERR)/.test(x)); t++) await __w(1000); return JSON.stringify(__log); };
window.__b = t => [...document.querySelectorAll('ytcp-button, button, tp-yt-paper-item, [role=button], [role=menuitem]')].filter(e => e.offsetParent && e.innerText.trim().startsWith(t)).pop();
// 1. the film: __film(url, bytes of the video without the box)
window.__film = (url, size) => { window.__st = { got: 0, size, done: false, err: null }; (async () => { try { const P = 40e6, parts = [];
  for (let a = 0; a < size; a += P) { const b = Math.min(size, a + P) - 1; let ok = null; for (let k = 0; k < 6 && !ok; k++) { try { const r = await fetch(url, { headers: { Range: `bytes=${a}-${b}` } }); if (r.status === 206) ok = await r.blob(); } catch (e) { await __w(4000); } } if (!ok) throw new Error('part ' + a); parts.push(ok); __st.got = b + 1; }
  const f = new File(parts, M.name, { type: 'video/mp4', lastModified: 1798000000000 }), i = __q('input[name=Filedata]'), d = new DataTransfer(); d.items.add(f); i.files = d.files; i.dispatchEvent(new Event('change', { bubbles: true })); __st.done = true; } catch (e) { __st.err = String(e); } })(); return 'started'; };
window.__txt = async (sel, t) => { const e = __q(sel); e.focus(); document.execCommand('selectAll', false, null); document.execCommand('insertText', false, t); e.dispatchEvent(new Event('input', { bubbles: true })); await __w(500); };
// 2. texts, picture, list, tags
window.__fill = () => __run(async () => {
  await __until(() => __q('#title-textarea #textbox'), 60000); await __w(1500);
  await __txt('#title-textarea #textbox', M.title); await __txt('#description-textarea #textbox', M.desc);
  const th = new File([Uint8Array.from(atob(M.thumb), c => c.charCodeAt(0))], 'thumb.jpg', { type: 'image/jpeg' }), dt = new DataTransfer(); dt.items.add(th); const fl = __q('ytcp-uploads-dialog input#file-loader') || __q('input#file-loader'); fl.files = dt.files; fl.dispatchEvent(new Event('change', { bubbles: true })); await __w(2500);
  const nk = __q('tp-yt-paper-radio-button[name=VIDEO_MADE_FOR_KIDS_NOT_MFK]'); nk.scrollIntoView(); nk.click(); await __w(500);
  const pl = __q('ytcp-video-metadata-playlists ytcp-dropdown-trigger') || __q('ytcp-video-metadata-playlists [role=button]'); pl.click(); const pd = await __until(() => __q('ytcp-playlist-dialog ytcp-checkbox-lit') && __q('ytcp-playlist-dialog')); await __w(1200);
  const row = [...pd.querySelectorAll('ytcp-ve, li, label')].filter(e => e.innerText && e.innerText.trim() === M.list).pop() || [...pd.querySelectorAll('*')].filter(e => e.children.length === 0 && e.textContent.trim() === M.list).pop();
  if (!row) __log.push('NO LIST ' + M.list); else { const lab = row.closest('label') || row.closest('li') || row.parentElement, cb = lab.querySelector('ytcp-checkbox-lit') || lab.parentElement.querySelector('ytcp-checkbox-lit'); (cb || lab).click(); await __w(500); }
  const ok = [...pd.querySelectorAll('ytcp-button, button')].find(b => b.innerText.trim() === 'Xong'); ok && ok.click(); await __w(800);
  if (!__q('tp-yt-paper-radio-button[name=VIDEO_HAS_ALTERED_CONTENT_YES]') || !__q('#tags-container') || !__q('#tags-container').offsetParent) { __q('ytcp-uploads-dialog #toggle-button').click(); await __w(1500); }
  __q('tp-yt-paper-radio-button[name=VIDEO_HAS_ALTERED_CONTENT_YES]').click(); await __w(400);
  for (let k = 0; k < 30; k++) { const x = __q('#tags-container ytcp-chip #delete-icon') || __q('#tags-container #delete-icon'); if (!x) break; x.click(); await __w(120); }
  const ti = __q('#tags-container #text-input'); ti.focus(); ti.value = M.tags.join(',') + ','; ti.dispatchEvent(new Event('input', { bubbles: true })); await __w(300); ti.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', keyCode: 13, which: 13, bubbles: true })); await __w(900);
  const A = s => __q(s).getAttribute('aria-checked');
  __log.push('kids-no ' + A('tp-yt-paper-radio-button[name=VIDEO_MADE_FOR_KIDS_NOT_MFK]') + ', ai ' + A('tp-yt-paper-radio-button[name=VIDEO_HAS_ALTERED_CONTENT_YES]') + ', tags ' + document.querySelectorAll('#tags-container ytcp-chip').length + '/' + M.tags.length + ', list ' + __q('ytcp-video-metadata-playlists').innerText.replace(/\s+/g, ' ').trim() + ', desc ' + __q('#description-textarea #textbox').innerText.length + '/' + M.desc.length + ', title ' + __q('#title-textarea #textbox').innerText); });
// 3. the day; the hour is typed by hand (triple_click on the place it reports, 08:00, Return)
window.__sched = () => __run(async () => {
  for (let k = 0; k < 3; k++) { __q('ytcp-uploads-dialog #next-button').click(); await __w(1500); }
  (await __until(() => __q('#second-container-expand-button'))).click(); await __w(1200);
  const tr = __q('#datepicker-trigger ytcp-dropdown-trigger') || __q('#datepicker-trigger'); (tr.querySelector('[role=button]') || tr).click(); await __w(1200);
  const [Y, Mo, D] = M.day.split('-').map(Number), want = `thg ${Mo} ${Y}`; let cal = null;
  for (let k = 0; k < 14; k++) { cal = [...document.querySelectorAll('.calendar-month')].find(e => (e.querySelector('.calendar-month-label') || e).innerText.trim().toLowerCase().startsWith(want)); if (cal) break; __q('#next-month').click(); await __w(400); }
  [...cal.querySelectorAll('.calendar-day')].find(e => e.innerText.trim() === String(D)).click(); await __w(900);
  const ti = __q('ytcp-datetime-picker input'); ti.scrollIntoView({ block: 'center' }); await __w(700); const r = ti.getBoundingClientRect(); __log.push('date ' + __q('#datepicker-trigger').innerText.trim() + ' time at ' + Math.round(r.x + r.width / 2) + ',' + Math.round(r.y + r.height / 2)); });
// 3b. the hour, from the list that opens under the field
window.__hour = async () => { const ti = __q('ytcp-datetime-picker input'); ti.click(); ti.focus(); await __w(700); const it = await __until(() => [...document.querySelectorAll('tp-yt-paper-item')].filter(e => e.offsetParent && e.innerText.trim() === '08:00').pop(), 6000); it && it.click(); await __w(1200); return ti.value; };
// 4. press Schedule, remember the subtitles
window.__done = async () => { await __hour(); sessionStorage.setItem('srt', M.srt); await __w(700); const u = [...document.querySelectorAll('ytcp-uploads-dialog a')].map(a => a.innerText.trim()).find(h => /youtu/.test(h)), v = __q('ytcp-datetime-picker input').value, dd = __q('#datepicker-trigger').innerText.trim(), prog = __q('ytcp-video-upload-progress') ? __q('ytcp-video-upload-progress').innerText.trim() : ''; if (v !== '08:00') return 'HOUR ' + v; __q('#done-button').click(); await __w(4000); const g = __b('Đã hiểu'); g && g.click(); await __w(4000); const t = [...document.querySelectorAll('ytcp-video-share-dialog, ytcp-dialog')].filter(e => e.offsetParent || e.innerText).map(e => e.innerText.replace(/\s+/g, ' ').slice(0, 90)); return JSON.stringify([u && u.split('/').pop(), dd, v, prog, t]); };
// 5. on /video/ID/translations (new page: eval(sessionStorage.lib) first)
window.__subs = () => __run(async () => {
  const c = HTMLInputElement.prototype.__c || HTMLInputElement.prototype.click; HTMLInputElement.prototype.__c = c; let set = 0;
  HTMLInputElement.prototype.click = function () { if (this.type === 'file') { const d = new DataTransfer(); d.items.add(new File([sessionStorage.getItem('srt')], 'en.srt', { type: 'application/x-subrip' })); this.files = d.files; this.dispatchEvent(new Event('change', { bubbles: true })); set = 1; return; } return c.call(this); };
  (await __until(() => __b('Chỉnh sửa phụ đề'), 20000)).click(); const vis = q => __q(q) && __q(q).offsetParent; await __until(() => vis('#choose-upload-file') || vis('#more-actions-menu'), 30000); await __w(2500);
  if (!vis('#choose-upload-file')) { __q('#more-actions-menu').click(); await __w(1000); __b('Tải tệp lên').click(); } else __q('#choose-upload-file').click();
  await __w(2000); const go = __b('Tiếp tục'); go && go.click(); await __w(5000); const p = __q('#publish-button'); if (p.hasAttribute('disabled')) throw new Error('nothing to publish'); p.click(); await __w(5000); __log.push('subs ' + set + ' closed ' + !(__q('#publish-button') && __q('#publish-button').offsetParent)); });
sessionStorage.setItem('lib', (window.M && M.lib) || sessionStorage.getItem('lib') || '');
