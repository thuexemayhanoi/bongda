// shorts.js: on /video/ID/edit of a Short: await __short({title, cover, related}). Sets the cover (address of a jpg) and the related video (start of the
// title of a video that is public already), saves, and says what the page shows afterwards. Never touches the title, the date or who may see it.
window.__short = async ({ id, title, cover, related }) => {
  const w = ms => new Promise(q => setTimeout(q, ms)), $ = s => document.querySelector(s), t = e => e ? e.innerText.replace(/\s+/g, ' ').trim() : '';
  const until = async (f, ms = 15000) => { for (let k = 0; k < ms / 250; k++) { const x = f(); if (x) return x; await w(250); } return null; };
  if (!location.pathname.includes('/video/' + id + '/')) throw new Error('not the page of ' + id);
  await until(() => t($('#title-textarea #textbox')) && $('#linked-video-editor-link') && $('ytcp-video-metadata-visibility'));
  const name = t($('#title-textarea #textbox')), vis = () => t($('ytcp-video-metadata-visibility')), before = vis(), link = () => t($('#linked-video-editor-link')), save = () => $('ytcp-button#save'), log = [];
  if (!name.startsWith(title)) throw new Error('title is ' + name);
  if (cover) {
    const r = await fetch(cover); if (!r.ok) throw new Error('cover ' + r.status);
    const d = new DataTransfer(); d.items.add(new File([await r.blob()], 'cover.jpg', { type: 'image/jpeg' })); const i = $('ytcp-thumbnail-uploader input#file-loader'); if (!i) throw new Error('no place for a cover');
    i.files = d.files; i.dispatchEvent(new Event('change', { bubbles: true })); await w(3500); log.push('cover set');
    const bad = [...document.querySelectorAll('ytcp-dialog, tp-yt-paper-toast, ytcp-toast-manager')].map(t).filter(x => /hình thu nhỏ|giới hạn|limit/i.test(x)); if (bad.length) log.push('SAYS ' + bad[0].slice(0, 160));
  }
  if (related && !link().includes(related)) {
    const e = $('#linked-video-editor-link'); e.scrollIntoView({ block: 'center' }); (e.querySelector('[role=button],button,.container') || e).click();
    const card = () => { const d = $('ytcp-video-pick-dialog'); return d && [...d.querySelectorAll('ytcp-entity-card')].find(c => c.innerText.trim().startsWith(related)); };
    let c = await until(card, 7000);
    if (!c) { const q = $('ytcp-video-pick-dialog input'); if (q) { q.focus(); q.value = related; q.dispatchEvent(new Event('input', { bubbles: true })); q.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', keyCode: 13, which: 13, bubbles: true })); c = await until(card, 8000); } }
    if (!c) { const x = $('ytcp-video-pick-dialog #close-button'); x && x.click(); log.push('related NOT FOUND'); } else { c.click(); await until(() => link().includes(related), 6000); log.push('related set'); }
  }
  await w(800);
  if (save() && !save().hasAttribute('disabled')) { if (vis() !== before) throw new Error('visibility changed: ' + vis()); save().click(); const ok = await until(() => save().hasAttribute('disabled'), 20000); await w(1500); log.push(ok ? 'saved' : 'NOT SAVED'); } else log.push('nothing to save');
  return [name.slice(0, 50), log.join(', '), 'visible: ' + before.replace('Chế độ hiển thị ', '') + ' -> ' + vis().replace('Chế độ hiển thị ', ''), 'related: ' + link().replace('Video có liên quan ', '').slice(0, 44)].join(' | ').replace(/https?:\S+/g, '').replace(/[=&?]/g, ' ');
};
