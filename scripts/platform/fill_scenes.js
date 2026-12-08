/* 两段式导入 · 第二段：把 <课程名>.fill.json 里的整页 HTML 逐页写回平台上刚导入的骨架课。
 * 由 AI 在 open.maic.chat 页面里用浏览器工具执行，用户不需要操作。走的是平台编辑器保存页面时用的同一个接口，
 * 每次只写一页（2026-12-08 实测每页 0.7–5.7 秒，15 页全部 204），不会撞上整课保存的超时 / 502。
 *
 * 步骤：
 * 1. 先执行本文件，定义 MAIC_FILL。
 * 2. 执行 MAIC_FILL_PREPARE()，页面里会出现一个隐藏的文件框 #__maic_fill；用浏览器工具的「上传文件」把 fill.json 交给它。
 * 3. 执行 await MAIC_FILL('<骨架课的 stageId>', '<课程名>')，返回逐页结果；任何一页失败就停下报告。
 * 安全：只写名字完全一致、且页面带 data-skeleton 标记的课；绝不碰用户自己的其他课程。
 */
window.MAIC_FILL_PREPARE = function () {
  let el = document.getElementById('__maic_fill');
  if (!el) { el = document.createElement('input'); el.type = 'file'; el.id = '__maic_fill'; el.accept = '.json'; el.style.display = 'none'; document.body.appendChild(el); }
  return 'ready: upload fill.json to #__maic_fill';
};
window.MAIC_FILL = async function (stageId, expectedName) {
  const el = document.getElementById('__maic_fill');
  if (!el || !el.files || !el.files[0]) throw new Error('先上传 fill.json 到 #__maic_fill');
  const fill = JSON.parse(await el.files[0].text());
  const base = '/api/persistence/documents/' + encodeURIComponent(stageId);
  const doc = await (await fetch(base)).json();
  if (!doc.stage || doc.stage.name !== expectedName || fill.title !== expectedName) throw new Error('课程名不一致，停止：' + (doc.stage && doc.stage.name));
  const scenes = doc.scenes.slice().sort((a, b) => a.order - b.order);
  if (scenes.length !== fill.scenes.length) throw new Error(`页数不一致：平台 ${scenes.length}，fill ${fill.scenes.length}`);
  const log = [];
  for (let i = 0; i < scenes.length; i++) {
    const sc = scenes[i], f = fill.scenes[i];
    const cfg = (sc.content && sc.content.widgetConfig) || {};
    if (cfg.sceneId !== f.sceneId) throw new Error(`第 ${i + 1} 页 sceneId 不一致：${cfg.sceneId} / ${f.sceneId}`);
    if (!String(sc.content.html || '').includes('data-skeleton="1"') && sc.content.html === f.html) { log.push(`${i + 1}: 已是完整页面，跳过`); continue; }
    if (!String(sc.content.html || '').includes('data-skeleton="1"')) throw new Error(`第 ${i + 1} 页不是骨架页，停止（防止覆盖别的内容）`);
    const next = JSON.parse(JSON.stringify(sc)); next.content.html = f.html;
    let ok = false, ms = 0;
    for (let k = 0; k < 3 && !ok; k++) {
      const t0 = performance.now();
      const r = await fetch(base + '/scenes/' + encodeURIComponent(sc.id), { method: 'PUT', headers: { 'content-type': 'application/json' }, body: JSON.stringify(next) });
      ms = Math.round(performance.now() - t0); ok = r.ok;
      if (!ok) await new Promise(res => setTimeout(res, 3000));
    }
    log.push(`${i + 1}: ${ok ? 'OK' : '失败'} ${ms}ms`);
    if (!ok) break;
  }
  return log;
};
'MAIC_FILL loaded';
