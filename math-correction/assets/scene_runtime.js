/* OpenMAIC 幕页面运行时 v1.1 —— 由 pack_maic.py 原样注入每一幕，不要手抄或改写。
   协议：父页面 postMessage {type:"SET_WIDGET_STATE", state}
     state.line = i      进入第 i 句，按该句时长播放 cues
     state.think = i     第 i 句之前的思考留白（显示倒计时卡片）
     state.practice = i  第 i 句之后的动手练习（显示练习计时卡片）
     state.tick          留白占位（仅 ticks 降级模式使用），忽略
     其他字段            作为状态补丁交给 window.SceneHooks.set(patch, instant)
   句内动作 cues：cam / stk（持续显示）/ pin（钉住结论）/ clr（清贴纸）/ pill / cls / w。
   跳转、重播、逐拍截图都走 rebuild(li)：从本幕第 0 句起把 li 之前所有 cues（含 stk、pin、clr）原样重放一遍。
   幕页面可选提供 window.SceneHooks = { set(patch, instant), reset(), practiceStart() }
   练习完成时幕页面调用 SceneRuntime.practiceDone()。 */
(function () {
  'use strict';
  var S = JSON.parse(document.getElementById('scene-data').textContent);
  var W = 1000, H = 562.5, LEAD = 0.3, SPC = S.secPerChar || 0.21, TH = S.thinkSec || 15;
  var stage = document.getElementById('stage'), hooks = window.SceneHooks || {}, speed = 1, paused = false;
  var st = {li: -1, t: 0, fired: 0, phase: 'idle', left: 0, total: 0, practiceDone: false};
  var CS = S.colorSystem || {};
  function $(s) { return stage.querySelector(s); }
  function all(s) { return Array.prototype.slice.call(stage.querySelectorAll(s)); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]; }); }
  var css = document.createElement('style');
  css.textContent = 'html,body{height:100%;margin:0;overflow:hidden}#stage{position:absolute;left:0;top:0;width:1000px;height:562.5px;overflow:hidden;transform-origin:0 0}' +
    '.cam{transform-origin:0 0;transition:transform 1.1s cubic-bezier(.22,1,.36,1)}.noanim,.noanim *{transition:none!important}' +
    '.stickers{position:absolute;inset:0;pointer-events:none}.rt-stk{position:absolute;max-width:480px}.rt-stk>div{background:#fff;border:3px solid var(--c,#F59E0B);border-radius:18px;padding:7px 16px;font-weight:800;font-size:19px;line-height:1.3;white-space:nowrap;box-shadow:0 8px 20px rgba(0,0,0,.12);animation:rtpop .5s cubic-bezier(.34,1.56,.64,1) both}' +
    '.rt-stk.still>div{animation:none}.rt-stk.out>div{animation:rtout .25s ease both}@keyframes rtpop{from{opacity:0;transform:scale(.4) translateY(14px)}}@keyframes rtout{to{opacity:0;transform:scale(.8)}}' +
    '.rt-tc{top:14px;left:50%;transform:translateX(-50%)}.rt-lt{top:20px;left:22px}.rt-lb{bottom:74px;left:22px}.rt-rt{top:20px;right:22px}.rt-rb{bottom:74px;right:22px}.rt-bb{bottom:14px;left:50%;transform:translateX(-50%)}.rt-c{top:45%;left:50%;transform:translate(-50%,-50%)}' +
    '.rt-card{position:absolute;left:0;right:0;bottom:22px;display:flex;justify-content:center;pointer-events:none;opacity:0;transform:translateY(26px);transition:all .45s cubic-bezier(.34,1.56,.64,1);z-index:50}.rt-card.on{opacity:1;transform:none}' +
    '.rt-card>div{display:flex;align-items:center;gap:16px;background:rgba(255,255,255,.97);border:3px solid var(--c,#0EA5E9);border-radius:24px;padding:12px 26px 12px 14px;max-width:820px;box-shadow:0 16px 40px rgba(0,0,0,.18)}' +
    '.rt-card b{width:58px;height:58px;border-radius:50%;border:6px solid var(--c,#0EA5E9);display:grid;place-items:center;font-size:24px;color:var(--c,#0EA5E9);flex:none}.rt-card small{color:var(--c,#0EA5E9);font-weight:800;font-size:13px}.rt-card p{margin:2px 0 0;font-size:20px;font-weight:800;line-height:1.35}' +
    '.rt-pin{left:22px;right:22px;bottom:12px;max-width:none}.rt-pin>div{white-space:normal;text-align:center;background:#F5F3FF;font-size:21px;padding:9px 18px}' +
    '.rt-card{bottom:7px;transform:none}.rt-card>div{gap:10px;border-radius:999px;padding:3px 20px 3px 5px;box-shadow:0 2px 8px rgba(0,0,0,.10);max-width:900px}'+'.rt-card b{width:36px;height:36px;border-width:4px;font-size:17px}.rt-card>div>div{display:flex;align-items:baseline;gap:10px}.rt-card small{font-size:12px;white-space:nowrap}.rt-card p{margin:0;font-size:16px;white-space:nowrap}'+'.rt-card.rt-hint b{display:none}.rt-card.rt-hint>div{padding:6px 22px}.rt-card.rt-hint p{font-size:18px;color:#047857}'+'.rt-pin>div{color:#6D28D9;font-weight:900;border-color:#7C3AED}'+
    '.rt-carding .s-pills,.rt-carding .s-pills *{visibility:hidden!important;transition:none!important}' +   /* 倒计时卡片出现时让出底部：胶囊和 pin 暂时隐藏 */
    '.rt-hl{outline:4px solid #F59E0B;outline-offset:3px}' +
    '.rt-card.rt-next b{font-size:34px;animation:rtnext 1s ease-in-out infinite}.rt-card.rt-small>div{padding:8px 20px 8px 10px}.rt-card.rt-small b{width:44px;height:44px}@keyframes rtnext{50%{transform:translateX(6px)}}';
  document.head.appendChild(css);
  var card = document.createElement('div'); card.className = 'rt-card'; card.innerHTML = '<div><b></b><div><small></small><p></p></div></div>'; stage.appendChild(card);
  function fit() { var k = Math.max(.1, Math.min(innerWidth / W, innerHeight / H)); stage.style.transform = 'translate(' + ((innerWidth - W * k) / 2).toFixed(1) + 'px,' + ((innerHeight - H * k) / 2).toFixed(1) + 'px) scale(' + k + ')'; }
  addEventListener('resize', fit); fit();
  function dur(i) { return (S.durs && S.durs[i]) || Math.max(2, S.lines[i].text.length * SPC); }
  function colorOf(kind) { return (CS[kind] && CS[kind].color) || kind || '#F59E0B'; }
  function setCam(v) { var c = $('.cam'); if (!c) return; var b = c.parentNode, bw = b.clientWidth, bh = b.clientHeight, s = v[0], tx = Math.min(0, Math.max(bw - bw * s, bw / 2 - v[1] / 100 * bw * s)), ty = Math.min(0, Math.max(bh - bh * s, bh / 2 - v[2] / 100 * bh * s)); c.style.transform = 'translate(' + tx.toFixed(1) + 'px,' + ty.toFixed(1) + 'px) scale(' + s + ')'; }
  function clearStk(soft, keepPin, pos) { all('.rt-stk').forEach(function (e) { var ep = e.getAttribute('data-pos'); if ((keepPin && ep === 'pin') || (pos && ep !== pos)) return; if (soft) { e.classList.add('out'); setTimeout(function () { e.remove(); }, 260); } else e.remove(); }); }
  function addStk(c, inst) { var layer = $('.stickers'); if (!layer) return; all('.rt-stk').forEach(function (e) { if (e.getAttribute('data-pos') === c.pos && !e.classList.contains('out')) e.remove(); }); var e = document.createElement('div'); e.className = 'rt-stk rt-' + c.pos + (inst ? ' still' : ''); e.setAttribute('data-pos', c.pos); e.style.setProperty('--c', colorOf(c.kind)); e.innerHTML = '<div>' + esc(c.text) + '</div>'; layer.appendChild(e); }
  var touched = [], issues = [];
  function issue(m) { if (issues.indexOf(m) < 0) issues.push(m); }
  function cls(c) { var hit = []; try { hit = all(c.sel); } catch (e) { issue('cls 选择器写法错误：' + c.sel); } if (!hit.length) issue('cls 选择器未命中任何元素：' + c.sel); hit.forEach(function (e) { if (e.__c0 === undefined) { e.__c0 = e.getAttribute('class') || ''; touched.push(e); } (c.add || '').split(/\s+/).forEach(function (n) { if (n) e.classList.add(n); }); (c.remove || '').split(/\s+/).forEach(function (n) { if (n) e.classList.remove(n); }); }); }
  function run(c, inst) {
    if (c.t === 'cam') { if (c.clear) clearStk(!inst, true); setCam(c.v); }
    else if (c.t === 'stk') addStk(c, inst);
    else if (c.t === 'pin') addStk({pos: 'pin', kind: c.kind || 'conclusion', text: c.text}, inst);
    else if (c.t === 'clr') clearStk(!inst, !c.all, c.pos);
    else if (c.t === 'pill') { if (!all('.s-pills > *')[c.v]) issue('pill 序号 ' + c.v + ' 没有对应的胶囊'); all('.s-pills > *').forEach(function (p, i) { p.classList.toggle('on', i === c.v); }); }
    else if (c.t === 'cls') cls(c);
    else if (c.t === 'w') { if (hooks.set) hooks.set(c.v, !!inst); else issue('有 w 动作但本幕没有提供 SceneHooks.set'); }
  }
  function instant(fn) { stage.classList.add('noanim'); fn(); void stage.offsetWidth; stage.classList.remove('noanim'); }
  function rebuild(li) { instant(function () { clearStk(false); touched.forEach(function (e) { e.setAttribute('class', e.__c0); }); setCam([1, 50, 50]); all('.s-pills > *').forEach(function (p) { p.classList.remove('on'); }); if (hooks.reset) hooks.reset(); for (var j = 0; j < li; j++) S.lines[j].cues.forEach(function (c) { run(c, true); }); }); }
  function flush() { if (st.li < 0 || st.phase !== 'line') return; var l = S.lines[st.li]; instant(function () { while (st.fired < l.cues.length) { var c = l.cues[st.fired++]; run(c, true); } }); }
  function showCard(label, text, color) { card.style.setProperty('--c', color); card.querySelector('small').textContent = label; card.querySelector('p').textContent = text; card.classList.add('on'); stage.classList.add('rt-carding'); }
  function hideCard() { st.ticked = false; card.classList.remove('on', 'rt-next', 'rt-small', 'rt-hint'); stage.classList.remove('rt-carding'); }
  function valid(i) { return typeof i === 'number' && i >= 0 && i < S.lines.length; }
  function enter(li) { if (!valid(li)) return; hideCard(); if (li === st.li + 1 && st.li >= 0 && st.phase !== 'idle') { flush(); } else if (!(li === st.li && st.phase === 'think')) rebuild(li); st.li = li; st.t = -LEAD; st.fired = 0; st.phase = 'line'; }
  function think(li) { if (!valid(li)) return; if (li === st.li + 1 && st.li >= 0 && st.phase === 'line') flush(); else rebuild(li); st.li = li; st.fired = 0; st.phase = 'think'; st.ticked = false; card.classList.remove('rt-next', 'rt-small', 'rt-hint'); st.left = st.total = TH; showCard('思考 ' + TH + ' 秒', S.lines[li].think || '', colorOf('think') === 'think' ? '#0EA5E9' : colorOf('think')); }
  function practice(li) { if (!valid(li)) return; if (st.li === li && st.phase === 'line') flush(); else { rebuild(li + 1); } st.li = li; st.phase = 'practice'; st.ticked = false; card.classList.remove('rt-next', 'rt-small', 'rt-hint'); st.practiceDone = false; var p = (S.practices || {})[li] || {}; st.left = st.total = p.sec || 60; showCard('动手练习 · 建议先点暂停', p.prompt || '', colorOf('practice') === 'practice' ? '#10B981' : colorOf('practice')); if (hooks.practiceStart) hooks.practiceStart(li); }
  function practiceDone() { if (st.practiceDone) return; st.practiceDone = true; card.querySelector('small').textContent = '练习完成 ✓'; card.querySelector('p').textContent = '下一页，看讲解'; card.classList.add('rt-hint'); try { parent.postMessage({type: 'PRACTICE_DONE', sceneId: S.id, line: st.li}, '*'); } catch (e) {} }
  /* v3.3 可暂停倒计时：平台每秒发一个 {tick, of}，暂停时不再发，数字就停住（不靠页面自己的时钟） */
  function onTick(s) { if (st.phase !== 'think' && st.phase !== 'practice') return; if (typeof s.of !== 'number') return; st.ticked = true; st.left = Math.max(0, s.of - s.tick); card.querySelector('b').textContent = st.left; }
  var NEXT = '点播放条上的 › 进入下一页';
  function timeUp(li) { st.phase = 'timeup'; st.ticked = false; card.querySelector('small').textContent = st.practiceDone ? '练习完成 ✓' : '时间到'; card.querySelector('p').textContent = '下一页，看讲解'; card.classList.add('on', 'rt-hint'); if (hooks.timeUp) hooks.timeUp(li); }
  function pageEnd() { }
  /* 暂停时冻结：cues 和倒计时停表（tick 里 dt=0），同时把页面上所有 CSS 动画 / 过渡停在当前帧；恢复时按倍速继续 */
  function freeze() { stage.classList.toggle('rt-paused', paused); if (!document.getAnimations) return; document.getAnimations().forEach(function (a) { try { if (paused) a.pause(); else { a.playbackRate = speed || 1; if (a.playState === 'paused') a.play(); } } catch (e) {} }); }
  /* 把当前这句剩余的 cues 立即执行完（逐拍体检 / 截图用） */
  function settle() { flush(); }
  var last = 0;
  function tick(now) {
    var dt = last && !paused ? Math.min(.25, (now - last) / 1000) * speed : 0; last = now;
    if (st.phase === 'think' || st.phase === 'practice') { if (!st.ticked) { st.left = Math.max(0, st.left - dt); card.querySelector('b').textContent = Math.ceil(st.left); } }
    else if (st.phase === 'line') { st.t += dt; var l = S.lines[st.li], d = dur(st.li); while (st.fired < l.cues.length && l.cues[st.fired].r * d <= st.t) run(l.cues[st.fired++], false); }
    if (paused && document.getAnimations) document.getAnimations().forEach(function (a) { if (a.playState === 'running') { try { a.pause(); } catch (e) {} } });
    requestAnimationFrame(tick);
  }
  addEventListener('message', function (e) {
    var m = e.data; if (!m || typeof m !== 'object' || !m.type) return;
    function pick() { try { return m.target ? stage.querySelector(m.target) : null; } catch (err) { return null; } }
    if (m.type === 'SET_WIDGET_STATE') { var s = m.state || {}; if (typeof s.think === 'number') think(s.think); else if (typeof s.practice === 'number') practice(s.practice); else if (typeof s.line === 'number') enter(s.line); else if ('tick' in s) { onTick(s); } else if (typeof s.timeup === 'number') timeUp(s.timeup); else if (s.pageEnd) pageEnd(); else if (hooks.set) hooks.set(s, false); }
    else if (m.type === 'HIGHLIGHT_ELEMENT' || m.type === 'ANNOTATE_ELEMENT') { var t = pick(); if (t) { t.classList.add('rt-hl'); setTimeout(function () { t.classList.remove('rt-hl'); }, 2400); } }
    else if (m.type === 'REVEAL_ELEMENT') { var r = pick(); if (r) { r.hidden = false; r.classList.add('on'); } }
    else if (m.type === 'OFFLINE_SPEED') { if (typeof m.speed === 'number' && m.speed >= 0) speed = m.speed; freeze(); }   /* 以下两种消息仅离线验收壳使用，平台不会发送 */
    else if (m.type === 'OFFLINE_PAUSE') { paused = !!m.paused; freeze(); }
  });
  window.SceneRuntime = {data: S, state: st, isPaused: function () { return paused; }, enter: enter, think: think, practice: practice, practiceDone: practiceDone, settle: settle, issues: issues};
  rebuild(0); instant(function () { S.lines[0].cues.forEach(function (c) { if (c.r === 0) run(c, true); }); });
  requestAnimationFrame(tick);
  try { parent.postMessage({type: 'SCENE_READY', sceneId: S.id}, '*'); } catch (e) {}
})();
