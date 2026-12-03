/* OpenMAIC 多角色配音脚本（第三层兜底方案）
 *
 * 什么时候用：平台没有原生的逐句 / 分角色配音，且课堂包里没有带本地预生成的音频时。
 * 怎么用：在 OpenMAIC 打开这门课 → 打开浏览器开发者工具的 Console → 整段粘贴运行。
 *
 * 注意：
 *  - 它调用的是平台内部接口（/api/generate/tts、/api/persistence/…），不是公开文档里的功能，
 *    平台升级后可能失效（2026-12-03 在 open.maic.chat 实测可用）。失效时退回编辑器里的「重新生成全部配音」。
 *  - 会消耗当前账号的语音额度。运行期间不要关闭或刷新页面。
 *  - 可断点续传：中断后重新粘贴运行，已有配音的句子会跳过。要全部重配，把 FORCE 改成 true。
 *  - 音色从课堂的角色配置里读取（每个角色的 voiceConfig.voiceId），不在脚本里写死。
 *    要临时改音色，填 VOICE_OVERRIDE，例如 {"老师名": "aiden"}。
 */
(async () => {
  const FORCE = false;
  const VOICE_OVERRIDE = {};
  const CONCURRENCY = 3;

  const STAGE_ID = new URLSearchParams(location.search).get('course');
  if (!STAGE_ID) { console.error('请先打开要配音的课堂页面（地址栏应带 ?course=…）'); return; }
  const J = window.__maicTTS = {state: 'running', done: 0, skipped: 0, errors: [], startedAt: Date.now()};
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const api = '/api/persistence/documents/' + encodeURIComponent(STAGE_ID);
  const ac = new (window.AudioContext || window.webkitAudioContext)();

  const doc = await (await fetch(api)).json();
  const agents = (doc.stage && doc.stage.generatedAgentConfigs) || [];
  if (!agents.length) { console.error('读不到课堂的角色配置，无法确定音色'); J.state = 'failed'; return; }
  const voices = agents.map(a => VOICE_OVERRIDE[a.name] || (a.voiceConfig && a.voiceConfig.voiceId) || '');
  if (voices.some(v => !v)) { console.error('有角色没有配置音色：', agents.map((a, i) => a.name + '=' + (voices[i] || '未设置'))); J.state = 'failed'; return; }
  if (new Set(voices).size < voices.length) console.warn('有角色共用同一个音色：', voices);
  console.log('音色分配：', agents.map((a, i) => a.name + ' → ' + voices[i]).join('，'));

  async function tts(text, audioId, voice) {
    let last = '';
    for (let k = 0; k < 4; k++) {
      try {
        const r = await fetch('/api/generate/tts', {method: 'POST', headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({text, stageId: STAGE_ID, audioId, ttsVoice: voice, ttsSpeed: 1})});
        const j = await r.json().catch(() => null);
        if (r.ok && j && j.audioUrl) return j.audioUrl;
        last = r.status + ' ' + JSON.stringify(j || {}).slice(0, 160);
        if (r.status === 401 || r.status === 402 || r.status === 403) throw new Error('STOP ' + last);
      } catch (e) { if (String(e.message).startsWith('STOP')) throw e; last = String(e); }
      await sleep(1500 * (k + 1));
    }
    throw new Error('配音失败：' + last);
  }
  async function durOf(assetId) {
    // audioId 可能是资源 id（ast_…），也可能是完整 URL 或以 / 开头的相对路径
    const src = /^(https?:|\/)/.test(assetId) ? assetId : '/api/persistence/assets/' + assetId + '/content';
    try { const b = await (await fetch(src)).arrayBuffer(); return +(await ac.decodeAudioData(b)).duration.toFixed(2); }
    catch (e) { return 0; }
  }
  function sceneData(html) {
    const m = /<script type="application\/json" id="scene-data">([\s\S]*?)<\/script>/.exec(html || '');
    if (!m) return null;
    try { return JSON.parse(m[1].replace(/<\\\//g, '</')); } catch (e) { return null; }
  }

  const scenes = doc.scenes.slice().sort((a, b) => a.order - b.order);
  for (const s of scenes) {
    try {
      const url = api + '/scenes/' + encodeURIComponent(s.id);
      const scene = await (await fetch(url)).json();
      const data = sceneData(scene.content && scene.content.html) || {};
      const silent = data.silentTexts || ['（思考留白）', '（动手练习时间）'];
      // 说话人：优先读幕页面 scene-data.speakers，其次 widgetConfig.speakers，都没有则全部用第一个角色
      const who = data.speakers || ((scene.content || {}).widgetConfig || {}).speakers || [];
      const lines = scene.actions.filter(a => a.type === 'speech' && !silent.includes(a.text));
      if (who.length && who.length !== lines.length) console.warn(s.title, 'speakers 数量与台词数不一致，按可用部分分配');
      const durs = new Array(lines.length).fill(0);
      let idx = 0, changed = false;
      const worker = async () => {
        while (idx < lines.length) {
          const i = idx++, a = lines[i];
          if (a.audioId && !FORCE) { J.skipped++; }
          else { a.audioId = await tts(a.text, 'tts_request_s' + s.id + '_' + a.id, voices[+who[i] || 0]); delete a.audioUrl; changed = true; J.done++; }
          durs[i] = await durOf(a.audioId);
        }
      };
      await Promise.all(Array.from({length: CONCURRENCY}, worker));
      // 把真实音频时长写回幕页面，让画面时间轴与声音对齐
      if (durs.every(d => d > 0) && scene.content && /"durs":\[[^\]]*\]/.test(scene.content.html)) {
        const h = scene.content.html.replace(/"durs":\[[^\]]*\]/, '"durs":' + JSON.stringify(durs));
        if (h !== scene.content.html) { scene.content.html = h; changed = true; }
      }
      if (changed) {
        const p = await fetch(url, {method: 'PUT', headers: {'content-type': 'application/json'}, body: JSON.stringify(scene)});
        if (!p.ok) throw new Error('保存失败 ' + p.status);
      }
      console.log('✓', s.title);
    } catch (e) {
      J.errors.push(s.title + '：' + e.message);
      console.error('✗', s.title, e.message);
      if (String(e.message).startsWith('STOP')) { J.state = 'stopped'; console.error('额度不足或登录失效，已停止。处理后重新运行即可续传。'); return; }
    }
  }
  J.state = J.errors.length ? 'finished-with-errors' : 'finished';
  console.log('配音结束：新配 ' + J.done + ' 句，跳过 ' + J.skipped + ' 句，失败 ' + J.errors.length + ' 幕。请刷新页面后播放检查。', J.errors);
})();
