#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""逐拍审片：机器查每一拍，人只看「画面真的变了」的关键帧。

用法：
  python scripts/beat_review.py course.json --dist dist            # 对照表 + 逐拍 DOM 体检
  python scripts/beat_review.py course.json --dist dist --shots    # 另外输出去重后的关键帧、3×3 拼图和审片页
  python scripts/beat_review.py course.json --dist dist --only S03 S07
  python scripts/beat_review.py course.json --dist dist --no-browser   # 只出对照表（没有无头浏览器时）

产出（都在 --dist 目录下）：
  beat_review.md          每拍一行的「口播—画面」对照表 + 脚本猜的疑点
  beat_dom_report.md      逐拍 DOM 体检报告（✗ 必须改，⚠ 需人工判断）
  beat_keyframes/         （--shots）按视觉变化去重后的关键帧截图
  beat_sheets/            （--shots）3×3 拼图 PNG，每格下方带这一帧覆盖的口播
  beat_review.html        （--shots）同样内容的审片页

逐拍 DOM 体检（在无头浏览器里把每一拍、每个思考卡、每个练习卡都走一遍）：
  ① 裁切    可见文字 / 贴纸 / 卡片超出 1000×562.5 画布，或被 overflow:hidden 的祖先切掉        ✗
  ② 遮挡    可见文字块互相重叠；文字被贴纸 / pin / 倒计时卡片盖住；文字被别的元素挡住一部分      ✗
            （被页面自己的面板整块盖住的旧内容视为有意收起，不报）
  ③ 选择器  cls 的 sel 没有命中任何元素；pill 序号没有对应胶囊；有 w 动作却没有 SceneHooks.set   ✗
  ④ 图片    <img> 加载失败（naturalWidth === 0）或 __IMG:占位符__ 没被替换                       ✗
  ⑤ 报错    幕页面内出现 JS 报错或 console.error                                                 ✗
  ⑥ 无变化  这一拍带上屏动作，但画面和上一拍一模一样                                             ⚠
确属有意的重叠 / 裁切，在元素上加 data-allow-overlap / data-allow-clip（对其后代同样生效）。

需要 playwright（pip install playwright && playwright install chromium）；--shots 的去重另需 Pillow
（没有 Pillow 时退化为「截图字节完全相同才算重复」）。有 ✗ 时退出码为 1。
"""
import argparse, hashlib, html, io, json, os, re, shutil, sys

DEIXIS = re.compile(r'大屏幕|屏幕上|看画面|这张图|这幅图|图上|图里|左边|右边|上面这|下面这|红线|绿线|这条线|这根柱')
ENUM = re.compile(r'第[一二三四五六七八九十]+[，、：:个条件步问点是]|[一二三四五六七八九十]是|首先|其次|最后一[个条点]')
QUOTE = re.compile(r'[“「][^”」]{6,}[”」]')
CONCL = re.compile(r'记住|一句话|所以说|结论|本质|说白了|换句话说|总结')
VISUAL = ('stk', 'pin', 'cls', 'w', 'clr', 'cam', 'pill')
ONSCREEN = ('stk', 'pin', 'cls', 'w')

# 在幕页面里执行：返回这一刻的体检结果
DOM_CHECK = r"""
() => {
  const stage = document.getElementById('stage'); if (!stage) return {errs: ['找不到 #stage'], sig: ''};
  const SR = stage.getBoundingClientRect(), k = SR.width / 1000 || 1, errs = [];
  const px = v => Math.round(v / k);
  const visible = e => { for (let n = e; n && n.nodeType === 1; n = n.parentElement) { const c = getComputedStyle(n); if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity < 0.05) return false; if (n === stage) break; } const r = e.getBoundingClientRect(); return r.width > 1 && r.height > 1; };
  const name = e => { const t = (e.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 16); const c = (e.getAttribute('class') || '').split(/\s+/).filter(Boolean).slice(0, 2).join('.'); return '<' + e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (c ? '.' + c : '') + '>' + (t ? '「' + t + '」' : ''); };
  const ownText = e => { for (const n of e.childNodes) if (n.nodeType === 3 && n.textContent.trim()) return true; return false; };
  const allow = (e, a) => !!e.closest('[' + a + ']');
  const overlay = e => e.matches('.rt-stk > div, .rt-card.on > div');
  // 参与检查的块：带自有文字的可见元素 + 运行时的贴纸 / pin / 倒计时卡片
  const blocks = [];
  stage.querySelectorAll('*').forEach(e => {
    if (/^(SCRIPT|STYLE|TEMPLATE|TITLE|DESC|DEFS)$/i.test(e.tagName)) return;
    if (e.closest('.rt-stk.out')) return;
    if (!(overlay(e) || ownText(e)) || !visible(e)) return;
    blocks.push({e, r: e.getBoundingClientRect(), ov: overlay(e)});
  });
  // 命中测试：一个块的 5 个取样点上，最上层画的是不是它自己（或它的祖先 / 后代）
  const pe = document.createElement('style'); pe.textContent = '*{pointer-events:auto!important}'; document.head.appendChild(pe);
  const related = (a, b) => a === b || a.contains(b) || b.contains(a);
  blocks.forEach(b => {
    const r = b.r, pts = [[.5, .5], [.2, .25], [.8, .25], [.2, .75], [.8, .75]]; b.ok = 0; b.cover = [];
    pts.forEach(q => { const x = r.left + r.width * q[0], y = r.top + r.height * q[1]; if (x < SR.left || x > SR.right || y < SR.top || y > SR.bottom) return; const top = document.elementsFromPoint(x, y).find(t => stage.contains(t) && visible(t));   /* 跳过透明、隐藏的元素 */ if (!top || !stage.contains(top) || related(top, b.e)) b.ok++; else if (b.cover.indexOf(top) < 0) b.cover.push(top); });
  });
  pe.remove();
  const isOverlay = e => !!e.closest('.rt-stk, .rt-card');
  const paired = new Set();
  blocks.forEach(b => {
    if (!b.cover.length || allow(b.e, 'data-allow-overlap')) return;
    const by = b.cover.filter(x => !allow(x, 'data-allow-overlap')); if (!by.length) return;
    const ov = by.find(isOverlay);
    if (b.ok === 0 && !ov && !b.ov) { b.hidden = true; return; }      // 被页面自己的面板整块盖住：视为有意收起，不报
    const x = ov || by[0];
    errs.push('② 遮挡：' + name(b.e) + (b.ok === 0 ? ' 被 ' : ' 被部分挡住，挡它的是 ') + name(x) + (b.ok === 0 ? ' 完全盖住' : ''));
    blocks.forEach(o => { if (related(o.e, x)) paired.add(blocks.indexOf(b) + ':' + blocks.indexOf(o)).add(blocks.indexOf(o) + ':' + blocks.indexOf(b)); });
  });
  // ① 裁切：画布边界 + overflow 不为 visible 的祖先
  blocks.forEach(b => {
    if (b.hidden || allow(b.e, 'data-allow-clip') || b.e.closest('.cam')) return;
    let L = SR.left, T = SR.top, R = SR.right, B = SR.bottom, who = '画布';
    for (let n = b.e.parentElement; n && n !== stage; n = n.parentElement) { const c = getComputedStyle(n); if (c.overflowX !== 'visible' || c.overflowY !== 'visible') { const q = n.getBoundingClientRect(); if (q.left > L || q.top > T || q.right < R || q.bottom < B) who = name(n); L = Math.max(L, q.left); T = Math.max(T, q.top); R = Math.min(R, q.right); B = Math.min(B, q.bottom); } }
    const d = [L - b.r.left, T - b.r.top, b.r.right - R, b.r.bottom - B].map(px), side = ['左', '上', '右', '下'];
    const out = d.map((v, i) => v > 2 ? side[i] + v + 'px' : '').filter(Boolean);
    if (out.length) errs.push('① 裁切：' + name(b.e) + ' 超出' + who + '（' + out.join('、') + '）');
  });
  // ② 遮挡
  for (let i = 0; i < blocks.length; i++) for (let j = i + 1; j < blocks.length; j++) {
    const a = blocks[i], b = blocks[j];
    if (a.hidden || b.hidden || paired.has(i + ':' + j) || a.e.contains(b.e) || b.e.contains(a.e)) continue;
    if (allow(a.e, 'data-allow-overlap') || allow(b.e, 'data-allow-overlap')) continue;
    const w = Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left), h = Math.min(a.r.bottom, b.r.bottom) - Math.max(a.r.top, b.r.top);
    if (w <= 2 || h <= 2) continue;
    const frac = w * h / Math.min(a.r.width * a.r.height, b.r.width * b.r.height);
    if (frac < (a.ov || b.ov ? 0.05 : 0.2)) continue;
    errs.push('② 遮挡：' + name(a.e) + ' 与 ' + name(b.e) + ' 重叠 ' + Math.round(frac * 100) + '%');
  }
  // ④ 图片
  stage.querySelectorAll('img').forEach(im => { if (!visible(im)) return; const src = im.getAttribute('src') || ''; if (src.indexOf('__IMG:') >= 0) errs.push('④ 图片：占位符未替换 ' + src.slice(0, 40)); else if (im.complete && im.naturalWidth === 0) errs.push('④ 图片：加载失败 ' + name(im)); });
  // ③ 运行时记录的选择器 / hooks 问题
  const rt = window.SceneRuntime; (rt && rt.issues || []).forEach(m => errs.push('③ 选择器：' + m));
  return {errs: Array.from(new Set(errs))};
}
"""


def cue_text(cu):
    t = cu.get('t')
    if t == 'stk':
        return f"贴纸[{cu.get('pos')}]：{cu.get('text', '')}"
    if t == 'pin':
        return f"钉住：{cu.get('text', '')}"
    if t == 'cls':
        return f"显示/变化 {cu.get('sel')}" + (f" +{cu['add']}" if cu.get('add') else '') + (f" -{cu['remove']}" if cu.get('remove') else '')
    if t == 'w':
        return '状态 ' + json.dumps(cu.get('v'), ensure_ascii=False)
    if t == 'cam':
        return f"镜头 {cu.get('v')}"
    if t == 'pill':
        return f"胶囊 {cu.get('v')}"
    if t == 'clr':
        return '清贴纸' + (f"[{cu['pos']}]" if cu.get('pos') else '')
    return str(cu)


def flags(line, first_of_scene):
    t, cues = line['text'], line.get('cues', [])
    vis = [c for c in cues if c.get('t') in ONSCREEN]
    out = []
    if first_of_scene and not vis:
        out.append('开场空屏？')
    if DEIXIS.search(t) and not vis:
        out.append(f"指着画面说（{DEIXIS.search(t).group(0)}），但这一拍没上屏")
    if ENUM.search(t) and not vis:
        out.append('列举项没上屏？')
    if QUOTE.search(t) and not vis:
        out.append('引语没上屏？')
    if CONCL.search(t) and not any(c.get('t') in ('pin', 'stk') for c in cues):
        out.append('结论句没钉住？')
    if any(isinstance(c.get('r'), (int, float)) and c['r'] > 0.3 for c in vis):
        out.append('上屏偏晚（r>0.3）')
    if len(t) > 100:
        out.append('一拍太长，按视觉节拍拆开')
    return out


def differ(a, b):
    """两张截图是否有可见差别。有 Pillow 时按像素比较（忽略 <0.05% 的抖动），否则比字节。"""
    if a is None or b is None:
        return True
    if a == b:
        return False
    try:
        from PIL import Image, ImageChops
    except ImportError:
        return True
    x, y = Image.open(io.BytesIO(a)).convert('L'), Image.open(io.BytesIO(b)).convert('L')
    if x.size != y.size:
        return True
    d = ImageChops.difference(x, y).point(lambda v: 255 if v > 24 else 0)
    hist = d.histogram()
    return hist[255] / float(x.size[0] * x.size[1]) > 0.0005


def main():
    ap = argparse.ArgumentParser(description='逐拍审片：对照表 + DOM 体检 + 关键帧拼图')
    ap.add_argument('course')
    ap.add_argument('--dist', default='dist')
    ap.add_argument('--shots', action='store_true', help='输出去重后的关键帧、3×3 拼图和审片页')
    ap.add_argument('--only', nargs='*', help='只审这些幕，如 S03 S07')
    ap.add_argument('--no-browser', action='store_true', help='只出对照表，不做 DOM 体检')
    ap.add_argument('--settle-ms', type=int, default=160, help='每拍执行完动作后等待的毫秒数（默认 160）')
    a = ap.parse_args()
    c = json.load(open(a.course, encoding='utf-8'))
    names = [g['name'] for g in c['agents']]
    scenes = [s for s in c['scenes'] if not a.only or s['id'] in a.only]

    # ---------- 1 对照表 ----------
    nbeat = nflag = 0
    md = [f"# 逐拍审片对照表 · {c['title']}", '',
          '每行一拍。逐行核对：说到的在不在屏上、屏上的有没有说到、结论有没有留住。「疑点」列是脚本猜的，要人工判断。', '']
    for s in scenes:
        md += [f"## {s['id']} {s['title']}", '', '| 拍 | 谁 | 口播 | 这一拍新上屏 | 疑点 |', '| --: | :-- | :-- | :-- | :-- |']
        for i, l in enumerate(s['lines']):
            f = flags(l, i == 0)
            nflag += len(f)
            nbeat += 1
            cues = '；'.join(cue_text(cu) for cu in l.get('cues', [])) or '—'
            md.append(f"| {i + 1} | {names[l['agentIndex']]} | {l['text']} | {cues.replace('|', '/')} | {'；'.join(f)} |")
        md.append('')
    os.makedirs(a.dist, exist_ok=True)
    p = os.path.join(a.dist, 'beat_review.md')
    open(p, 'w', encoding='utf-8').write('\n'.join(md))
    print(f'✓ 对照表 {p}（{nbeat} 拍，{nflag} 处疑点待人工判断）')
    if a.no_browser:
        print('⚠ 未做 DOM 体检（--no-browser）。请在自检报告里写明。')
        return 0

    # ---------- 2 逐拍 DOM 体检 ----------
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print('⚠ 没有安装 playwright：只生成了对照表，未做 DOM 体检。请在自检报告里写明。')
        return 0
    errs, warns, frames = [], [], []      # frames: 关键帧 {sid,title,first,last,label,png,texts}
    nstate = 0
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        pg = br.new_page(viewport={'width': 1000, 'height': 563})
        js_errors = []
        pg.on('pageerror', lambda e: js_errors.append('JS 报错：' + str(e).split('\n')[0][:160]))
        pg.on('console', lambda m: js_errors.append('console.error：' + m.text[:160]) if m.type == 'error' else None)

        def inspect(where, expect_change, label, sid, title, beat, text, prev_png):
            nonlocal nstate
            nstate += 1
            pg.wait_for_timeout(a.settle_ms)
            r = pg.evaluate(DOM_CHECK)
            for m in r['errs']:
                errs.append(f'{where} {m}')
            while js_errors:
                errs.append(f'{where} ⑤ 报错：{js_errors.pop(0)}')
            png = pg.screenshot()
            changed = differ(prev_png, png)
            if expect_change and prev_png is not None and not changed:
                warns.append(f'{where} ⑥ 无变化：这一拍带上屏动作，但画面和上一拍完全一样（动作没生效，或内容早已在屏上）')
            if changed:
                frames.append({'sid': sid, 'title': title, 'first': beat, 'last': beat, 'label': label, 'png': png, 'texts': [text]})
            else:
                frames[-1]['last'] = beat
                frames[-1]['texts'].append(text)
            return png

        for s in scenes:
            sid, path = s['id'], os.path.abspath(os.path.join(a.dist, 'scenes', s['id'] + '.html'))
            if not os.path.exists(path):
                errs.append(f'{sid} 找不到 {path}（先运行 pack_maic.py）')
                continue
            pg.goto('file://' + path)
            try:
                pg.wait_for_function('window.SceneRuntime', timeout=8000)
            except Exception:
                errs.append(f'{sid} ⑤ 报错：幕页面没有启动 SceneRuntime')
                continue
            pg.evaluate("window.postMessage({type:'OFFLINE_PAUSE', paused:false}, '*')")
            prev = None
            for i, l in enumerate(s['lines']):
                who = names[l['agentIndex']]
                if l.get('think'):
                    pg.evaluate(f'SceneRuntime.think({i})')
                    prev = inspect(f'{sid} 第 {i + 1} 拍前的思考卡', False, '思考卡', sid, s['title'], i + 1, f'（思考留白）{l["think"]}', prev)
                pg.evaluate(f'SceneRuntime.enter({i}); SceneRuntime.settle()')
                has_vis = any(cu.get('t') in VISUAL for cu in l.get('cues', []))
                prev = inspect(f'{sid} 第 {i + 1} 拍', has_vis and i > 0, '', sid, s['title'], i + 1, f'{who}：{l["text"]}', prev)
                if l.get('practice'):
                    pg.evaluate(f'SceneRuntime.practice({i})')
                    prev = inspect(f'{sid} 第 {i + 1} 拍后的练习卡', False, '练习卡', sid, s['title'], i + 1, f'（动手练习）{l["practice"].get("prompt", "")}', prev)

        # ---------- 3 报告 ----------
        rep = [f"# 逐拍 DOM 体检报告 · {c['title']}", '',
               f'检查了 {len(scenes)} 幕、{nbeat} 拍、{nstate} 个画面状态（含思考卡、练习卡）；视觉关键帧 {len(frames)} 个。', '',
               f'- ✗ 必须修改：{len(errs)} 处', f'- ⚠ 需人工判断：{len(warns)} 处', '',
               '检查项：① 裁切 ② 遮挡 ③ 选择器未命中 ④ 图片加载失败 ⑤ JS 报错 ⑥ 上屏动作无变化', '']
        def group(items):
            # 同一幕里连续多拍重复出现的同一条问题合并成一行：「S21 第 15–21 拍 …」
            out, order = {}, []
            for it in items:
                m = re.match(r'(\S+) 第 (\d+) 拍(\S*) (.*)', it)
                if not m:
                    order.append(it); out[it] = None
                    continue
                key = (m.group(1), m.group(3), m.group(4))
                if key not in out:
                    out[key] = []; order.append(key)
                out[key].append(int(m.group(2)))
            res = []
            for key in order:
                if out[key] is None:
                    res.append(key)
                    continue
                b = sorted(set(out[key]))
                span = f'第 {b[0]} 拍' if len(b) == 1 else f'第 {b[0]}–{b[-1]} 拍（共 {len(b)} 拍）'
                res.append(f'{key[0]} {span}{key[1]} {key[2]}')
            return res
        gerrs, gwarns = group(errs), group(warns)
        rep[4] = f'- ✗ 必须修改：{len(gerrs)} 类（逐拍累计 {len(errs)} 次）'
        rep[5] = f'- ⚠ 需人工判断：{len(gwarns)} 类（逐拍累计 {len(warns)} 次）'
        rep += ['## ✗ 必须修改', ''] + ([f'- {e}' for e in gerrs] or ['（无）']) + ['', '## ⚠ 需人工判断', ''] + ([f'- {w}' for w in gwarns] or ['（无）']) + ['']
        p = os.path.join(a.dist, 'beat_dom_report.md')
        open(p, 'w', encoding='utf-8').write('\n'.join(rep))
        for w in gwarns[:30]:
            print('⚠ ' + w)
        for e in gerrs[:60]:
            print('✗ ' + e)
        if len(gerrs) > 60 or len(gwarns) > 30:
            print(f'…… 其余见 {p}')
        print(f'{"✓" if not errs else "✗"} DOM 体检 {p}：{nstate} 个画面状态，✗ {len(gerrs)} 类，⚠ {len(gwarns)} 类；视觉关键帧 {len(frames)} 个（{nbeat} 拍去重后）')

        # ---------- 4 关键帧 + 3×3 拼图 ----------
        if a.shots:
            kd, sd = os.path.join(a.dist, 'beat_keyframes'), os.path.join(a.dist, 'beat_sheets')
            for d in (kd, sd, os.path.join(a.dist, 'beat_shots')):
                shutil.rmtree(d, ignore_errors=True)
            os.makedirs(kd)
            os.makedirs(sd)
            for n, f in enumerate(frames):
                f['file'] = f"{f['sid']}_{f['first']:03d}{'_think' if f['label'] == '思考卡' else '_practice' if f['label'] == '练习卡' else ''}.png"
                open(os.path.join(kd, f['file']), 'wb').write(f['png'])
            css = ('body{font:14px/1.5 "PingFang SC","Microsoft YaHei","Noto Sans SC","Noto Sans CJK SC",system-ui,sans-serif;margin:16px;background:#f6f6f4;color:#1e293b}'
                   'h1{font-size:20px}.sheet{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;background:#fff;border:1px solid #ddd;border-radius:10px;padding:10px;margin:0 0 18px;width:1780px;box-sizing:border-box}'
                   '.cell{min-width:0}.cell img{width:100%;border:1px solid #e5e5e5;border-radius:6px;display:block}.cap{font-weight:700;margin:4px 0 2px;color:#0369a1}'
                   '.cell p{margin:0 0 2px;font-size:12.5px;color:#334155}.sh{grid-column:1/-1;font-weight:800;color:#92400e}')
            parts = [f'<!doctype html><meta charset="utf-8"><title>关键帧审片</title><style>{css}</style>',
                     f'<h1>关键帧审片 · {html.escape(c["title"])}</h1><p>{nbeat} 拍去重后剩 {len(frames)} 个「画面真的变了」的关键帧，每 9 个一张拼图。'
                     '每格下方是这一帧显示期间说的全部口播。核对：说到的在不在屏上、屏上的有没有说到、结论有没有留住。</p>']
            for k in range(0, len(frames), 9):
                grp = frames[k:k + 9]
                parts.append(f'<div class="sheet" id="sheet{k // 9 + 1}"><div class="sh">拼图 {k // 9 + 1} / {(len(frames) + 8) // 9}</div>')
                for f in grp:
                    rng = f"第 {f['first']} 拍" if f['first'] == f['last'] else f"第 {f['first']}–{f['last']} 拍"
                    parts.append(f'<div class="cell"><img src="beat_keyframes/{f["file"]}"><div class="cap">{f["sid"]} {rng}{" · " + f["label"] if f["label"] else ""}</div>'
                                 + ''.join(f'<p>{html.escape(t)}</p>' for t in f['texts']) + '</div>')
                parts.append('</div>')
            hp = os.path.join(a.dist, 'beat_review.html')
            open(hp, 'w', encoding='utf-8').write('\n'.join(parts))
            sp = br.new_page(viewport={'width': 1812, 'height': 1200})
            sp.goto('file://' + os.path.abspath(hp))
            sp.wait_for_load_state('networkidle')
            n = sp.locator('.sheet').count()
            for i in range(n):
                sp.locator('.sheet').nth(i).screenshot(path=os.path.join(sd, f'sheet_{i + 1:02d}.png'))
            print(f'✓ 关键帧 {len(frames)} 张 → {kd}/；3×3 拼图 {n} 张 → {sd}/；审片页 {hp}')
        br.close()
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main())
