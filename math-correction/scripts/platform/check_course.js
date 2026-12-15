/* 导入后 / 配音后的平台体检：读服务器上的课程，逐页报告。由 AI 在 open.maic.chat 页面里执行，只读不写。
 * 用法：await MAIC_CHECK('<stageId>', {leadName:'老陈', names:['阿卷'], pauseSec:10})
 */
window.MAIC_CHECK = async function (stageId, opt = {}) {
  const d = await (await fetch('/api/persistence/documents/' + encodeURIComponent(stageId))).json();
  const names = opt.names || [];
  const rows = d.scenes.slice().sort((a, b) => a.order - b.order).map((s, i) => {
    const sp = s.actions.filter(a => a.type === 'speech');
    const talk = sp.filter(a => (a.text || '').trim());
    const silent = sp.filter(a => !(a.text || '').trim());
    const html = (s.content && s.content.html) || '';
    const issues = [];
    if (html.includes('data-skeleton="1"')) issues.push('仍是骨架页');
    if (silent.some(a => !a.audioId)) issues.push('有静音留白丢了音频');
    if (sp.some(a => /^（(思考留白|动手练习时间)）$/.test(a.text || ''))) issues.push('留白文字会被读出来');
    talk.forEach((a, k) => { if (/[：:]\s*$/.test(a.text)) issues.push(`第 ${k + 1} 句以冒号结尾`); });
    return { page: i + 1, title: s.title, lines: talk.length, voiced: talk.filter(a => a.audioId).length, pauses: silent.length, prefixed: talk.filter(a => names.some(n => a.text.startsWith(n + '说：'))).length, issues };
  });
  return { name: d.stage && d.stage.name, scenes: rows.length, voiced: rows.reduce((n, r) => n + r.voiced, 0), lines: rows.reduce((n, r) => n + r.lines, 0), problems: rows.filter(r => r.issues.length || r.voiced < r.lines), rows };
};
'MAIC_CHECK loaded';
