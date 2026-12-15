#!/usr/bin/env python3
"""OpenMAIC 课堂包校验器（只用 Python 标准库）

用法：python scripts/validate_maic.py 课程名.maic.zip [--scenes dist/scenes]
退出码 0 = 通过，1 = 有错误。--scenes 用于核对包内幕页面与 dist/scenes 逐字节一致（同源渲染）。
"""
import argparse, json, os, re, sys, zipfile

ID_RE = re.compile(r'^action_[A-Za-z0-9]{8}$')
ACTION_TYPES = {'speech', 'spotlight', 'laser', 'play_video', 'discussion', 'widget_highlight', 'widget_setState',
                'widget_annotation', 'widget_reveal', 'wb_open', 'wb_draw_text', 'wb_draw_shape', 'wb_draw_chart',
                'wb_draw_latex', 'wb_draw_table', 'wb_draw_line', 'wb_draw_code', 'wb_edit_code', 'wb_clear', 'wb_delete', 'wb_close'}
OLD_SILENT = ('（思考留白）', '（动手练习时间）')   # v3.1 写法：平台配音会读出来，已废弃
HTML_BUDGET_KB = 150


def validate(zip_path, scenes_dir=None, allow=()):
    errs, warns = [], []
    try:
        z = zipfile.ZipFile(zip_path)
    except Exception as e:
        return [f'不是有效的 zip：{e}'], warns
    names = set(z.namelist())
    if 'manifest.json' not in names:
        return ['zip 根目录缺少 manifest.json'], warns
    raw = z.read('manifest.json')
    try:
        m = json.loads(raw.decode('utf-8'))
    except Exception as e:
        return [f'manifest.json 不是合法 JSON：{e}'], warns
    try:
        html_kb = sum(len((s.get('content') or {}).get('html', '').encode()) for s in json.loads(raw.decode('utf-8')).get('scenes', [])) / 1024
    except Exception:
        html_kb = 0
    if html_kb > HTML_BUDGET_KB:
        warns.append(f'全课幕页面 HTML {html_kb:.0f} KB，超过 {HTML_BUDGET_KB} KB：平台保存整课可能超时或返回 502，网页会误报「无效文件」。'
                     '用两段式导入（references/platform_fast.md），或把运行时外链、拆包')
    if m.get('formatVersion') != 1:
        errs.append('formatVersion 应为 1')
    for k in ('stage', 'agents', 'scenes', 'mediaIndex'):
        if k not in m:
            errs.append(f'manifest 缺少 {k}')
    if errs:
        return errs, warns
    if not m['stage'].get('name'):
        errs.append('stage.name 为空')
    if not m['agents']:
        errs.append('agents 为空')
    for a in m['agents']:
        for k in ('name', 'role', 'avatar', 'color', 'voiceConfig'):
            if k not in a:
                errs.append(f'agent {a.get("name")} 缺少 {k}')
        if a.get('role') not in ('teacher', 'assistant', 'student'):
            errs.append(f'agent {a.get("name")} 的 role 无效')
        if not (a.get('voiceConfig') or {}).get('voiceId'):
            warns.append(f'agent {a.get("name")} 没有指定 voiceId，配音时将用平台默认音色')
    voices = [(a.get('voiceConfig') or {}).get('voiceId') for a in m['agents']]
    if len(m['agents']) > 1 and len(set(voices)) < len(voices):
        warns.append('有角色共用同一个音色，要求是不同角色不同音色')

    ids, media_used = set(), set()
    for i, s in enumerate(m['scenes']):
        tag = f'第 {i + 1} 幕'
        if s.get('order') != i + 1:
            errs.append(f'{tag} order 应为 {i + 1}')
        if s.get('type') != 'interactive':
            errs.append(f'{tag} type 应为 interactive')
        c = s.get('content') or {}
        html = c.get('html')
        if not isinstance(html, str) or not html.lstrip().lower().startswith('<!doctype html'):
            errs.append(f'{tag} content.html 缺失或不是完整网页')
            continue
        skeleton = 'data-skeleton="1"' in html
        if c.get('type') != 'interactive' or 'widgetType' not in c or (c.get('widgetConfig') or {}).get('type') is None:
            errs.append(f'{tag} content 缺少 type / widgetType / widgetConfig.type')
        stripped = re.sub(r'data:[a-z]+/[a-z0-9.+-]+;base64,[A-Za-z0-9+/=]+', '', html)
        for u in allow:
            stripped = stripped.replace(u, '')
        if re.search(r'(?:src|href)\s*=\s*["\']\s*(?:https?:)?//|url\(\s*["\']?(?:https?:)?//|@import\s+["\']?https?:', stripped, re.I):
            errs.append(f'{tag} 幕页面含外链')
        if 'speechSynthesis' in stripped:
            errs.append(f'{tag} 幕页面使用了 speechSynthesis')
        if not skeleton and 'SET_WIDGET_STATE' not in stripped and not allow:
            errs.append(f'{tag} 幕页面没有监听 SET_WIDGET_STATE，画面无法与配音同步')
        if '__IMG:' in stripped or '/*__SCENE_DATA__*/' in stripped or '/*__RUNTIME__*/' in stripped:
            errs.append(f'{tag} 幕页面还有未替换的占位符')
        sd = re.search(r'<script type="application/json" id="scene-data">(.*?)</script>', html, re.S)
        data = None
        if skeleton:
            pass
        elif not sd:
            errs.append(f'{tag} 幕页面缺少 scene-data')
        else:
            try:
                data = json.loads(sd.group(1).replace('<\\/', '</'))
            except Exception as e:
                errs.append(f'{tag} scene-data 不是合法 JSON：{e}')
        if scenes_dir and data:
            p = os.path.join(scenes_dir, data.get('id', '') + '.html')
            if not os.path.exists(p) or open(p, encoding='utf-8').read() != html:
                errs.append(f'{tag} 包内幕页面与 {p} 不一致（违反同源渲染）')

        acts = s.get('actions') or []
        lines, expect_line = [], 0
        for j, a in enumerate(acts):
            aid = a.get('id', '')
            if not ID_RE.match(aid):
                errs.append(f'{tag} 动作 id 格式错误：{aid}')
            if aid in ids:
                errs.append(f'{tag} 动作 id 重复：{aid}')
            ids.add(aid)
            if a.get('type') not in ACTION_TYPES:
                errs.append(f'{tag} 动作类型未知：{a.get("type")}')
            if a.get('type') == 'speech':
                ref = a.get('audioRef')
                silent = not (a.get('text') or '').strip()
                if silent and not ref:
                    errs.append(f'{tag} 第 {j + 1} 个动作 speech 文本为空且没有静音音频')
                if ref:
                    media_used.add(ref)
                    if ref not in names:
                        errs.append(f'{tag} audioRef 指向的文件不在包里：{ref}')
                    if ref not in m['mediaIndex']:
                        errs.append(f'{tag} audioRef 未登记到 mediaIndex：{ref}')
                if a.get('text') in OLD_SILENT:
                    errs.append(f'{tag} 留白写成了「{a["text"]}」：平台「重新生成全部配音」会把它读出来。改用一个空格作文字')
                    continue
                if silent:
                    if a.get('text') != ' ':
                        warns.append(f'{tag} 静音 speech 的文字建议是一个空格（空字符串时平台字幕会显示上一句的旧文字）')
                    continue
                prev = acts[j - 1] if j else {}
                if prev.get('type') != 'widget_setState' or (prev.get('state') or {}).get('line') != expect_line:
                    errs.append(f'{tag} 第 {expect_line + 1} 句台词前缺少 widget_setState {{"line": {expect_line}}}')
                expect_line += 1
                lines.append(a['text'])
            elif a.get('type') == 'widget_setState' and not isinstance(a.get('state'), dict):
                errs.append(f'{tag} widget_setState 缺少 state')
        if data:
            lead = data.get('leadIndex', 0)
            if data.get('dub') == 'platform':
                ags = data.get('agents', [])
                for k, l in enumerate(data.get('lines', [])):
                    ai = l.get('agentIndex', 0)
                    if ai != lead and ai < len(ags) and not l.get('text', '').startswith(ags[ai]['name']):
                        errs.append(f'{tag} 第 {k + 1} 句是 {ags[ai]["name"]} 说的，平台单音色配音时要以「{ags[ai]["name"]}说：」开头')
                    if ai == lead and re.match(r'^\S{1,6}说：', l.get('text', '')) and l['text'].startswith(ags[lead]['name']):
                        warns.append(f'{tag} 第 {k + 1} 句是主讲说的，不需要加前缀')
            if [l.get('text') for l in data.get('lines', [])] != lines:
                errs.append(f'{tag} scene-data 的台词与 actions 的 speech 不一致')
            if len(data.get('speakers', [])) != len(lines):
                errs.append(f'{tag} scene-data.speakers 长度 {len(data.get("speakers", []))} ≠ 台词数 {len(lines)}')
            if 'durs' not in data:
                errs.append(f'{tag} scene-data 缺少 durs 字段（配音脚本要回写真实时长）')
        ticks = sum(1 for a in acts if a.get('type') == 'widget_setState' and 'tick' in (a.get('state') or {}))
        if ticks and not any(isinstance((a.get('state') or {}).get('of'), int) for a in acts if a.get('type') == 'widget_setState'):
            warns.append(f'{tag} 使用了 {ticks} 个 tick 空动作（降级留白方案，会让编辑器时间轴变长）')

    for k in m['mediaIndex']:
        if k not in names:
            errs.append(f'mediaIndex 登记了不存在的文件：{k}')
        elif k not in media_used:
            warns.append(f'音频未被任何动作引用：{k}')
    return errs, warns


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('zip')
    ap.add_argument('--scenes')
    ap.add_argument('--runtime-url', help='打包时用了 --runtime-url 的话，传同一个地址：放行这个外链，并认可运行时在外链里监听 SET_WIDGET_STATE')
    a = ap.parse_args()
    errs, warns = validate(a.zip, a.scenes, (a.runtime_url,) if a.runtime_url else ())
    for w in warns:
        print('⚠ ' + w)
    for e in errs:
        print('✗ ' + e)
    print('校验通过' if not errs else f'校验未通过：{len(errs)} 个错误')
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main())
