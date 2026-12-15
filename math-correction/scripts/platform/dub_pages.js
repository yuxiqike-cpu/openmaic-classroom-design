/* 平台自动配音：一页一页点「全部配音」，直到每句台词都有声音。
   先把工作台切到「编辑」模式，再执行 MAIC_DUB.start('<课程编号>')；用 MAIC_DUB.status() 看进度。
   计时用后台线程（Worker）：标签页不在前台时，页面定时器会被浏览器压到约一分钟一次，配音会慢好几倍。
   点了没反应会自动重试；网址里的课程编号变了会自动停。平台合成声音约 40 秒一页，这一段快不了。 */
window.MAIC_DUB = (function () {
  const st = { state: 'idle', log: [], todo: '', w: null };
  const pageNo = () => { const e = [...document.querySelectorAll('span')].find(e => /^\s*\d+\s*\/\s*\d+\s*$/.test(e.textContent)); return e ? parseInt(e.textContent) : null; };
  const thumb = n => [...document.querySelectorAll('button,[role=button]')].find(b => new RegExp('^\\s*' + n + '\\s*\\n').test(b.innerText || ''));
  function stopWorker() { if (st.w) { st.w.terminate(); st.w = null; } }
  function stop() { stopWorker(); if (st.state === 'running') st.state = 'stopped'; }
  function start(stageId) {
    stop(); st.state = 'running'; let busy = false, phase = 'idle', ticks = 0;
    const tick = async () => {
      if (busy || st.state !== 'running') return; busy = true;
      try {
        if (!location.href.includes(stageId)) { st.log.push('课程变了，停止'); stop(); return; }
        const b = document.querySelector('[data-testid=edit-voice-all]');
        if (!b) { if (++ticks % 10 === 0) st.log.push('找不到配音按钮（是否在编辑模式？）'); return; }
        if (b.disabled) { phase = 'running'; ticks = 0; return; }
        if (phase === 'running') { phase = 'idle'; st.log.push('第 ' + pageNo() + ' 页配完 ' + new Date().toLocaleTimeString()); }
        if (phase === 'clicked') { if (++ticks < 8) return; st.log.push('点了没反应，重试'); phase = 'idle'; return; }
        const d = await (await fetch('/api/persistence/documents/' + encodeURIComponent(stageId))).json();
        const todo = d.scenes.slice().sort((a, c) => a.order - c.order).map((s, i) => ({ n: i + 1, miss: s.actions.filter(a => a.type === 'speech' && (a.text || '').trim() && !a.audioId).length })).filter(x => x.miss);
        st.todo = todo.map(x => x.n + ':' + x.miss).join(' ');
        if (!todo.length) { st.state = 'finished'; st.log.push('全部配齐 ' + new Date().toLocaleTimeString()); stopWorker(); return; }
        const target = todo[0].n;
        if (pageNo() !== target) { const t = thumb(target); if (t) t.click(); else st.log.push('找不到第 ' + target + ' 页的缩略图'); return; }
        b.click(); phase = 'clicked'; ticks = 0;
      } catch (e) { st.log.push('出错：' + e); } finally { busy = false; }
    };
    st.w = new Worker(URL.createObjectURL(new Blob(['setInterval(()=>postMessage(1),1500)'], { type: 'text/javascript' }))); st.w.onmessage = tick;
    return 'started';
  }
  return { start, stop, status: () => ({ state: st.state, page: pageNo(), todo: st.todo, log: st.log.slice(-6) }) };
})();
