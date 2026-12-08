/* 平台自动配音：逐页点 OpenMAIC 自己的「重新生成全部配音」，配完一页再进下一页，直到全课配齐。
 * 声音由平台生成（主讲音色），不是控制台合成音频。由 AI 在浏览器里执行，用户不需要操作。
 *
 * 前提（2026-12-08 实测）：
 * - 必须在「工作台」里打开课程（课程页右上角「在工作台中打开」），再切到「编辑」。直接打开的播放页没有这个按钮。
 * - 按钮 data-testid="edit-voice-all"，只配当前这一页；文字为空格的静音留白会被跳过，不会被读出来。
 * - 配音进度只存在这个网页里：配音期间这个标签页不能离开、刷新，电脑不能休眠。
 * 用法：先执行本文件，再执行 MAIC_DUB.start('<stageId>')；随时用 MAIC_DUB.status() 看进度。
 * 它每 3 秒检查一次：按钮空闲时，读服务器上的课程，找到第一页还有没配音的台词，跳到那页再点按钮。
 */
window.MAIC_DUB = (function () {
  const st = { state: 'idle', log: [], todo: '', timer: null };
  const pageNo = () => { const e = [...document.querySelectorAll('span')].find(e => /^\s*\d+\s*\/\s*\d+\s*$/.test(e.textContent)); return e ? parseInt(e.textContent) : null; };
  const thumb = n => [...document.querySelectorAll('button,[role=button]')].find(b => new RegExp('^\\s*' + n + '\\s*\\n').test(b.innerText || ''));
  function start(stageId) {
    if (!new URL(location.href).searchParams.get('course')) throw new Error('请先在工作台中打开课程');
    clearInterval(st.timer); st.state = 'running'; let busy = false, phase = 'idle', ticks = 0;
    st.timer = setInterval(async () => {
      if (busy) return; busy = true;
      try {
        const b = document.querySelector('[data-testid=edit-voice-all]');
        if (!b) { if (++ticks % 10 === 0) st.log.push('找不到配音按钮：是否离开了编辑模式？'); return; }
        if (b.disabled) { phase = 'running'; ticks = 0; return; }
        if (phase === 'running') { phase = 'idle'; st.log.push('第 ' + pageNo() + ' 页一批结束 ' + new Date().toLocaleTimeString()); }
        if (phase === 'clicked') { if (++ticks < 6) return; st.log.push('点了没反应，停止'); stop(); return; }
        const d = await (await fetch('/api/persistence/documents/' + encodeURIComponent(stageId))).json();
        const todo = d.scenes.slice().sort((a, c) => a.order - c.order).map((s, i) => ({ n: i + 1, miss: s.actions.filter(a => a.type === 'speech' && (a.text || '').trim() && !a.audioId).length })).filter(x => x.miss);
        st.todo = todo.map(x => x.n + ':' + x.miss).join(' ');
        if (!todo.length) { st.state = 'finished'; st.log.push('全部配齐'); clearInterval(st.timer); return; }
        const target = todo[0].n;
        if (pageNo() !== target) { const t = thumb(target); if (t) { t.click(); st.log.push('跳到第 ' + target + ' 页'); } else st.log.push('找不到第 ' + target + ' 页的缩略图'); return; }
        b.click(); phase = 'clicked'; ticks = 0; st.log.push('开始配第 ' + target + ' 页');
      } catch (e) { st.log.push('出错：' + e); } finally { busy = false; }
    }, 3000);
    return 'started';
  }
  function stop() { clearInterval(st.timer); st.state = 'stopped'; }
  return { start, stop, status: () => ({ state: st.state, page: pageNo(), todo: st.todo, log: st.log.slice(-8) }) };
})();
'MAIC_DUB loaded';
