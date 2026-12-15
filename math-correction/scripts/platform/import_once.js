/* 一次上传、两段导入（在 open.maic.chat 任意页面的控制台/脚本工具里执行）
   用法：
   1) MAIC_UP_PREPARE()            → 建一个隐藏的多文件框 #__maic_up
   2) 用浏览器工具把 <课程名>.skeleton.maic.zip 和 <课程名>.fill.json 一次传进 #__maic_up（只需批准一次）
   3) 等上传结果回来后，再执行：await MAIC_IMPORT('<课程名>')
      → 把骨架包交给平台自己的导入框，等新课出现，并行写回每一页，返回 {id, pages, skeletonLeft}
   只写回带 data-skeleton="1" 的骨架页；课程名、页数、sceneId 任一不一致就停。 */
window.MAIC_UP_PREPARE = function () {
  let el = document.getElementById('__maic_up');
  if (!el) { el = document.createElement('input'); el.type = 'file'; el.id = '__maic_up'; el.multiple = true; el.style.display = 'none'; document.body.appendChild(el); }
  return 'ready';
};
window.MAIC_IMPORT = async function (expectedName, opt = {}) {
  const up = document.getElementById('__maic_up');
  const files = up ? [...up.files] : [];
  const zip = files.find(f => f.name.endsWith('.zip')), js = files.find(f => f.name.endsWith('.json'));
  if (!zip || !js) throw new Error('先把 skeleton.maic.zip 和 fill.json 传进 #__maic_up');
  const fill = JSON.parse(await js.text());
  if (fill.title !== expectedName) throw new Error('fill.json 的课程名不是 ' + expectedName);
  const list = async () => { const j = await (await fetch('/api/stages')).json(); return j.stages || j; };
  const before = (await list()).map(s => s.id);
  const inp = [...document.querySelectorAll('input[type=file]')].find(i => i.accept === '.zip');
  if (!inp) throw new Error('找不到平台的 .zip 导入框（先打开首页或工作台）');
  const dt = new DataTransfer(); dt.items.add(zip); inp.files = dt.files; inp.dispatchEvent(new Event('change', { bubbles: true }));
  let neu = null;
  for (let i = 0; i < 12 && !neu; i++) { await new Promise(r => setTimeout(r, 2000)); neu = (await list()).find(s => !before.includes(s.id)); }
  if (!neu) throw new Error('30 秒内没有出现新课，导入可能失败');
  const base = '/api/persistence/documents/' + encodeURIComponent(neu.id);
  const doc = await (await fetch(base)).json();
  if (doc.stage.name !== expectedName || doc.scenes.length !== fill.scenes.length) throw new Error('导入的课与 fill.json 不一致，停止');
  const jobs = doc.scenes.map(sc => async () => {
    const f = fill.scenes.find(x => x.sceneId === (sc.content.widgetConfig || {}).sceneId);
    if (!f) return 'NOFILL';
    if (!String(sc.content.html || '').includes('data-skeleton="1"')) return 'skip';
    const n = JSON.parse(JSON.stringify(sc)); n.content.html = f.html;
    for (let k = 0; k < 3; k++) { const r = await fetch(base + '/scenes/' + encodeURIComponent(sc.id), { method: 'PUT', headers: { 'content-type': 'application/json' }, body: JSON.stringify(n) }); if (r.ok) return 'ok'; await new Promise(r2 => setTimeout(r2, 1500)); }
    return 'FAIL';
  });
  const res = []; let i = 0;
  await Promise.all(Array.from({ length: opt.parallel || 5 }, async () => { while (i < jobs.length) { const k = i++; res[k] = await jobs[k](); } }));
  const d2 = await (await fetch(base)).json();
  return { id: neu.id, pages: res.join(','), skeletonLeft: d2.scenes.filter(s => String(s.content.html || '').includes('data-skeleton="1"')).length };
};
/* 只改了画面、台词没变时：把 fill.json 里的页面写回已有的课（配音保留）。pages 例：['L2P05','L3P05']，不传则全部 */
window.MAIC_REFILL = async function (stageId, expectedName, pages) {
  const js = [...document.getElementById('__maic_up').files].find(f => f.name.endsWith('.json'));
  const fill = JSON.parse(await js.text()); const base = '/api/persistence/documents/' + encodeURIComponent(stageId);
  const doc = await (await fetch(base)).json(); if (doc.stage.name !== expectedName) throw new Error('课程名不一致，停止');
  const out = [];
  for (const sc of doc.scenes) { const sid = (sc.content.widgetConfig || {}).sceneId; if (pages && !pages.includes(sid)) continue; const f = fill.scenes.find(x => x.sceneId === sid); if (!f) continue;
    const n = JSON.parse(JSON.stringify(sc)); n.content.html = f.html; const r = await fetch(base + '/scenes/' + encodeURIComponent(sc.id), { method: 'PUT', headers: { 'content-type': 'application/json' }, body: JSON.stringify(n) }); out.push(sid + ':' + r.status); }
  return out;
};
