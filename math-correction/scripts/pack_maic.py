#!/usr/bin/env python3
"""OpenMAIC 课堂打包器（只用 Python 标准库）

一条命令，从同一份 course.json + scenes_src/*.html 生成三样同源产物：
  dist/scenes/Sxx.html        每一幕的自包含网页（唯一真实来源）
  dist/offline_classroom.html 离线验收版（iframe 加载上面的幕页面，执行同一份 actions）
  dist/<课程名>.maic.zip       可直接导入 OpenMAIC 的课堂包

用法：
  python scripts/pack_maic.py course.json --src scenes_src [--images images] [--out dist]
                              [--dub platform|local --audio audio] [--runtime-url URL]
                              [--html-budget-kb 150] [--no-minify] [--no-zip]

--dub platform（默认）：配音导入后由 OpenMAIC 自动生成（平台只有主讲一个音色）。
             非主讲角色的台词自动加「名字说：」前缀；主讲不加。
--dub local + --audio DIR：本地预生成的分角色配音 audio-<n>.mp3（n = 台词全课序号）随包导入，不加前缀。
留白：一条文字为一个空格「 」、挂静音 MP3 的 speech（2026-12-08 实测：导入后保留、按时长停留、
      平台「重新生成全部配音」会跳过它，字幕显示为空白）。默认 10 秒，course.json 的 thinkSec 可改。
--runtime-url：把幕页面运行时改为外链（必须是公开可访问的地址，例如公开仓库的 jsDelivr 地址）。
--html-budget-kb：全课幕页面 HTML 总量超过这个值时，额外生成两段式导入用的
      <课程名>.skeleton.maic.zip 和 <课程名>.fill.json（见 references/platform_fast.md）。
"""
import argparse, base64, hashlib, json, mimetypes, os, random, re, string, sys, time, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, '..', 'assets')
WIDGET_MS = 0.3          # 平台每个 widget 动作固定等待 0.3 秒（已实测）
CHARS_PER_MIN = 270      # 平台中文 TTS 实测语速
SILENT_TEXT = ' '         # 留白 / 练习计时的 speech 文字：一个空格（平台配音会跳过，字幕显示为空白）
OLD_SILENT = ('（思考留白）', '（动手练习时间）')   # v3.1 的写法，平台「重新生成全部配音」会把它读出来，已废弃
THINK_TEXT, PRACTICE_TEXT = SILENT_TEXT, SILENT_TEXT
DEFAULT_THINK = 10       # 默认留白秒数
# 邀请学生思考的说法：这句话说完必须留白（pauseAfter），或下一句带 think
INVITE = re.compile(r'想一想|想想看|先想|想好了|思考一下|停下来|先暂停|点暂停|猜一猜|你觉得呢|你会怎么')
ID_RE = re.compile(r'^action_[A-Za-z0-9]{8}$')
TTS_RISK = re.compile(r'[+/×÷=#*①-⑳→←↔~–]|\d\s*%|(?<![\d.])\d\.\s')
# 数字写法：比例（1:500）、区间连字符（2025-2026）、5 位以上纯数字（100000）——配音常读成「一比五百」以外的东西或逐位念
TTS_NUM = [(re.compile(r'\d+\s*[:：]\s*\d+'), '数字比例，改成「一比五百」这样的说法'),
           (re.compile(r'\d+\s*[-—–~～]\s*\d+'), '数字区间，改成「二〇二五到二〇二六」「三到五」这样的说法'),
           (re.compile(r'(?<![\d.])\d{5,}(?![\d.])'), '5 位以上数字，改成「十万」「一百二十万」这样的说法')]
ABBR = re.compile(r'[A-Za-z]{2,}[A-Za-z0-9]*')
# 高频多音字：只做提示，请在实听配音时重点复核
POLY = '行重长调朝乐率省称处传弹角供载转数差还背薄量盛藏折卷倒担当降给假间禁尽劲圈累露落没蒙难宁强切曲塞散少舍似挑兴应着中种'
WIDGET_SEC = 0.3         # 平台每个 widget_setState 固定等待（实测）
MERGE_MAX = 80           # 一拍建议上限；超过 LONG_WARN 警告
LONG_WARN = 100
PUNCT = re.compile(r'[\s，。、：；！？「」『』“”"\'‘’（）()·—…,.!?:;《》<>【】\[\]-]')


def norm(t):
    return PUNCT.sub('', re.sub(r'<[^>]+>', '', t or ''))


def lead_index(c):
    for i, a in enumerate(c['agents']):
        if a.get('lead'):
            return i
    for i, a in enumerate(c['agents']):
        if a.get('role') == 'teacher':
            return i
    return 0


def spoken(c, l, dub):
    """这一拍实际交给配音的文字：平台单音色时，非主讲角色前加「名字说：」。"""
    t = l['text']
    if dub != 'platform' or l['agentIndex'] == lead_index(c):
        return t
    a = c['agents'][l['agentIndex']]
    pre = a.get('prefix') or f"{a['name']}说："
    return t if t.startswith(pre) else pre + t


def normalize_pauses(c):
    """pauseAfter（这句说完留白）统一改写成下一句的 think；幕末一句改为句后静音。"""
    for s in c['scenes']:
        L = s['lines']
        for li, l in enumerate(L):
            pa = l.get('pauseAfter')
            if not pa:
                continue
            label = pa if isinstance(pa, str) else '想一想'
            if li + 1 < len(L):
                L[li + 1].setdefault('think', label)
            else:
                l['_tailPause'] = label


DEIXIS = re.compile(r'大屏幕|屏幕上|看画面|这张图|左边|右边|上面那|下面那|红线|绿线|红框|绿色')


def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


# ---------- 音频工具 ----------
def silent_mp3(seconds):
    """生成指定时长的静音 MP3（MPEG-1 Layer III，44.1kHz，单声道，32kbps，全零帧）。"""
    frame = bytes([0xFF, 0xFB, 0x10, 0xC4]) + bytes(100)   # 104 字节 / 帧，1152 采样 / 帧
    n = int(round(seconds * 44100 / 1152))
    return frame * max(1, n)


_BR1 = [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320]
_BR2 = [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160]
_SR = {3: [44100, 48000, 32000], 2: [22050, 24000, 16000], 0: [11025, 12000, 8000]}


def mp3_duration(data):
    """逐帧解析 MP3 时长（秒）。解析失败返回 0。"""
    i = 0
    if data[:3] == b'ID3' and len(data) > 10:
        i = 10 + ((data[6] & 0x7F) << 21 | (data[7] & 0x7F) << 14 | (data[8] & 0x7F) << 7 | (data[9] & 0x7F))
    total, n = 0.0, len(data)
    while i + 4 <= n:
        b1, b2 = data[i + 1], data[i + 2]
        if data[i] != 0xFF or (b1 & 0xE0) != 0xE0:
            i += 1
            continue
        ver, layer = (b1 >> 3) & 3, (b1 >> 1) & 3
        bri, sri, pad = b2 >> 4, (b2 >> 2) & 3, (b2 >> 1) & 1
        if ver == 1 or layer != 1 or bri in (0, 15) or sri == 3:
            i += 1
            continue
        sr = _SR[ver][sri]
        br = (_BR1 if ver == 3 else _BR2)[bri] * 1000
        size = (144 if ver == 3 else 72) * br // sr + pad
        if size < 24:
            i += 1
            continue
        total += (1152 if ver == 3 else 576) / sr
        i += size
    return round(total, 2)


# ---------- 校验 course.json ----------
def check_course(c, errs, warns, notes=None):
    notes = notes if notes is not None else []
    for k in ('title', 'audience', 'minutes', 'mode', 'agents', 'scenes', 'colorSystem'):
        if k not in c:
            errs.append(f'course.json 缺少字段 {k}')
    if errs:
        return
    if c['mode'] not in ('auto', 'practice'):
        errs.append('mode 只能是 "auto" 或 "practice"')
    roles = [a.get('role') for a in c['agents']]
    if 'teacher' not in roles:
        errs.append('至少要有一位 role 为 teacher 的主讲')
    if sum(1 for a in c['agents'] if a.get('lead')) > 1:
        errs.append('只能有一位主讲（lead: true）')
    if len(c['agents']) > 4:
        warns.append(f'角色有 {len(c["agents"])} 位，单音色配音时听众难以分辨，建议不超过 3 位')
    for a in c['agents']:
        if a.get('role') not in ('teacher', 'assistant', 'student'):
            errs.append(f'角色 {a.get("name")} 的 role 只能是 teacher / assistant / student')
    for a in c['agents']:
        for k in ('name', 'role', 'color'):
            if not a.get(k):
                errs.append(f'agent 缺少 {k}: {a}')
    for k in ('concept', 'case', 'pitfall', 'conclusion'):
        if k not in c['colorSystem']:
            warns.append(f'colorSystem 建议包含 {k}')
    n_expect, chars, pauses, has_practice, ids = 1, 0, 0.0, False, set()
    n_widget, mergeable, abbr, poly = 0, [], {}, {}
    first_scene = True
    think_sec = c.get('thinkSec', DEFAULT_THINK)
    for s in c['scenes']:
        sid = s.get('id', '?')
        if sid in ids:
            errs.append(f'幕 id 重复：{sid}')
        ids.add(sid)
        if not s.get('title') or not s.get('lines'):
            errs.append(f'{sid} 缺少 title 或 lines')
            continue
        if not s.get('objective'):
            warns.append(f'{sid} 没有写 objective（学完能做到什么）')
        if not s['lines'][0].get('cues'):
            (errs if first_scene else warns).append(f'{sid} 第 1 句没有任何上屏动作：' + ('第一幕开场必须先出现课程标题' if first_scene else '每一幕开场屏幕上都要有内容'))
        first_scene = False
        idle = 0
        for li, l in enumerate(s['lines']):
            where = f'{sid} 第 {li + 1} 句'
            if l.get('n') != n_expect:
                errs.append(f'{where} 的 n 应为 {n_expect}（全课连续编号），实际 {l.get("n")}')
            n_expect += 1
            if not isinstance(l.get('agentIndex'), int) or not 0 <= l['agentIndex'] < len(c['agents']):
                errs.append(f'{where} agentIndex 无效')
            t = l.get('text', '')
            if not t.strip():
                errs.append(f'{where} 台词为空')
            if re.search(r'[*#`]|\*\(|^\s*[（(]', t):
                warns.append(f'{where} 台词含 Markdown 符号或舞台提示，配音会读出来')
            if len(t) > LONG_WARN:
                warns.append(f'{where} 台词 {len(t)} 字（建议一拍 ≤ {MERGE_MAX} 字）。一个视觉节拍为一拍：这段话里有新内容要上屏的地方就拆开')
            m = TTS_RISK.search(t)
            if m:
                warns.append(f'{where} 含配音容易读错或漏读的字符「{m.group(0)}」，请改成汉字说法')
            for rx, tip in TTS_NUM:
                m = rx.search(t)
                if m:
                    warns.append(f'{where} 含「{m.group(0)}」：{tip}')
            nxt = s['lines'][li + 1] if li + 1 < len(s['lines']) else {}
            if INVITE.search(t) and not (l.get('pauseAfter') or l.get('practice') or nxt.get('think')):
                errs.append(f'{where} 邀请学生思考（「{INVITE.search(t).group(0)}」），但说完没有留白：给这一句加 pauseAfter，或给下一句加 think')
            if re.search(r'[：:]\s*$', t):
                errs.append(f'{where} 台词以冒号结尾，话没说完（例：「这一页的结论是：」后面要把结论读出来）')
            for cu in l.get('cues', []):
                if cu.get('t') in ('pin', 'stk') and cu.get('text'):
                    said = norm(t)
                    shown = norm(cu['text'])
                    if cu['t'] == 'pin':
                        # 数字可以屏上写阿拉伯数字、口播写汉字：比较前把数字去掉
                        bad = bool(shown) and any(seg and seg not in said for seg in re.split(r'\d+', shown))
                    else:
                        bad = shown and sum(ch in said for ch in shown) / len(shown) < 0.5
                    if bad:
                        msg = f'{where} 屏幕上的{"结论条" if cu["t"] == "pin" else "贴纸"}「{cu["text"][:30]}」没有在这一拍的口播里读出来'
                        (errs if cu['t'] == 'pin' else warns).append(msg + ('：结论必须由口播说出，不能只靠字幕' if cu['t'] == 'pin' else '（贴纸可以是摘要，但用词要和口播一致）'))
            for w in ABBR.findall(t):
                abbr.setdefault(w, []).append(where)
            for ch in set(t) & set(POLY):
                poly.setdefault(ch, []).append(where)
            cues = l.get('cues', [])
            n_widget += 1 + (1 if l.get('think') else 0) + (1 if l.get('practice') else 0)
            if li > 0 and not cues and not l.get('think'):
                prev = s['lines'][li - 1]
                if prev['agentIndex'] == l.get('agentIndex') and not prev.get('practice') and len(prev.get('text', '')) + len(t) <= MERGE_MAX:
                    mergeable.append(where)
            if DEIXIS.search(t) and not cues:
                warns.append(f'{where} 口播提到了画面（「{DEIXIS.search(t).group(0)}」），但这一拍没有上屏动作：请确认屏幕上此刻确有其物')
            late = [cu for cu in cues if cu.get('t') in ('stk', 'pin', 'w', 'cls') and isinstance(cu.get('r'), (int, float)) and cu['r'] > 0.3]
            if late:
                warns.append(f'{where} 有 {len(late)} 个上屏动作排在句子后段（r>0.3）：文字应在说到它的那一拍开头出现，把句子拆短')
            idle = 0 if cues else idle + 1
            if idle == 5:
                warns.append(f'{where} 前后连续 5 句没有任何画面变化：检查这几句讲到的案例、列举项、结论是否都上屏了')
            chars += len(t)
            if l.get('think'):
                pauses += think_sec
            if l.get('_tailPause'):
                pauses += think_sec
            last = -1
            for cu in l.get('cues', []):
                if not isinstance(cu.get('r'), (int, float)) or not 0 <= cu['r'] <= 1:
                    errs.append(f'{where} cue 的 r 必须在 0–1 之间：{cu}')
                elif cu['r'] < last:
                    errs.append(f'{where} cues 必须按 r 从小到大排列')
                else:
                    last = cu['r']
                if cu.get('t') not in ('cam', 'stk', 'pin', 'clr', 'pill', 'cls', 'w'):
                    errs.append(f'{where} cue 类型未知：{cu.get("t")}')
            p = l.get('practice')
            if p:
                has_practice = True
                pauses += p.get('sec', 60)
                if not p.get('prompt'):
                    errs.append(f'{where} practice 缺少 prompt')
                if li != len(s['lines']) - 1:
                    errs.append(f'{where} 的 practice 必须放在该幕最后一句（线上播完时间窗会继续往下播）')
                if '暂停' not in t:
                    warns.append(f'{where} 是练习前的台词，应提醒学生「请先点暂停，做完再继续」')
    if c['mode'] == 'auto' and has_practice:
        errs.append('mode 为 auto（全程自动播放）时不应包含 practice')
    if c['mode'] == 'practice' and not has_practice:
        errs.append('mode 为 practice 时至少要有一处 practice')
    # 时长 = 台词字数 ÷ 语速 + 留白与练习 + 平台每个 widget 动作固定等待 0.3 秒
    est = chars / CHARS_PER_MIN + pauses / 60 + n_widget * WIDGET_SEC / 60
    if abs(est - c['minutes']) / c['minutes'] > 0.10:
        warns.append(f'预估时长 {est:.1f} 分钟（{chars} 字 ÷ {CHARS_PER_MIN} + 留白/练习 {pauses:.0f} 秒 + {n_widget} 个 widget 动作 × {WIDGET_SEC} 秒），'
                     f'与要求的 {c["minutes"]} 分钟偏差超过 10%')
    if mergeable:
        notes.append(f'有 {len(mergeable)} 拍与上一拍同一角色、自身没有画面动作、合并后 ≤ {MERGE_MAX} 字，可并入上一拍以减少配音条数（如 {"、".join(mergeable[:3])}）')
    if abbr:
        notes.append('请复核英文和缩写的读音：' + '、'.join(f'{k}×{len(v)}' for k, v in sorted(abbr.items(), key=lambda x: -len(x[1]))[:20]))
    if poly:
        top = sorted(poly.items(), key=lambda x: -len(x[1]))[:15]
        notes.append('配音后请重点听这些多音字所在的句子：' + '、'.join(f'{k}×{len(v)}' for k, v in top) + f'（例：{top[0][1][0]}）')
    return est


# ---------- 构建幕页面 ----------
def build_scene_html(c, s, src_dir, img_dir, durs, errs, warns, dub='platform', runtime_url=None):
    p = os.path.join(src_dir, s['id'] + '.html')
    if not os.path.exists(p):
        errs.append(f'找不到幕页面源文件 {p}')
        return ''
    html = read(p)
    for ph in ('/*__SCENE_DATA__*/', '/*__RUNTIME__*/', 'id="stage"', 'id="scene-data"'):
        if ph not in html:
            errs.append(f'{s["id"]}.html 缺少 {ph}（请从 assets/scene_template.html 起步）')
    data = {
        'id': s['id'], 'title': s['title'], 'thinkSec': c.get('thinkSec', DEFAULT_THINK), 'secPerChar': 0.21,
        'leadIndex': lead_index(c), 'dub': dub,
        'colorSystem': c['colorSystem'],
        'agents': [{'name': a['name'], 'role': a['role'], 'color': a['color']} for a in c['agents']],
        'speakers': [l['agentIndex'] for l in s['lines']],
        'silentTexts': [SILENT_TEXT] + list(OLD_SILENT),
        'practices': {str(li): l['practice'] for li, l in enumerate(s['lines']) if l.get('practice')},
        'lines': [{'n': l['n'], 'agentIndex': l['agentIndex'], 'text': spoken(c, l, dub), 'think': l.get('think', ''),
                   'cues': l.get('cues', [])} for l in s['lines']],
        'durs': durs,
    }
    dj = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    html = html.replace('/*__SCENE_DATA__*/', dj)
    if runtime_url:
        html = re.sub(r'<script>\s*/\*__RUNTIME__\*/\s*</script>', f'<script src="{runtime_url}"></script>', html)
    html = html.replace('/*__RUNTIME__*/', read(os.path.join(ASSETS, 'scene_runtime.js')))

    def img(m):
        name = m.group(1)
        ip = os.path.join(img_dir or '', name)
        if not img_dir or not os.path.exists(ip):
            errs.append(f'{s["id"]}.html 引用的图片不存在：{name}（故事插画须由生图工具产出后放入 images/）')
            return m.group(0)
        raw = open(ip, 'rb').read()
        if len(raw) > 300 * 1024:
            warns.append(f'图片 {name} 有 {len(raw) // 1024} KB，建议压到 200 KB 以内')
        mt = mimetypes.guess_type(name)[0] or 'image/jpeg'
        return f'data:{mt};base64,' + base64.b64encode(raw).decode()
    html = re.sub(r'__IMG:([^"\')\s]+?)__', img, html)
    check_scene_html(s['id'], html, errs, warns, [runtime_url] if runtime_url else [])
    return html


ESBUILD = [os.environ.get('ESBUILD_BIN', ''), '/opt/npm-tools/node_modules/esbuild/bin/esbuild']


def _esbuild():
    import shutil
    for b in ESBUILD + [shutil.which('esbuild') or '']:
        if b and os.path.exists(b):
            return b
    return None


def minify_html(html):
    """压缩幕页面：CSS / JS 用 esbuild（有就用），JSON 去空白，标签间换行去掉。画面不变（2026-12-08 逐帧比对过）。"""
    import subprocess
    eb = _esbuild()

    def run(code, loader):
        if not eb:
            return code if loader == 'js' else re.sub(r'/\*.*?\*/', '', code, flags=re.S)
        r = subprocess.run([eb, f'--loader={loader}', '--minify', '--log-level=error'] + (['--target=es2017'] if loader == 'js' else []),
                           input=code.encode(), capture_output=True)
        return r.stdout.decode().strip() if r.returncode == 0 else code
    html = re.sub(r'<style([^>]*)>(.*?)</style>', lambda m: f'<style{m.group(1)}>{run(m.group(2), "css")}</style>', html, flags=re.S)

    def sc(m):
        attrs, code = m.group(1), m.group(2)
        if 'json' in attrs:
            try:
                return f'<script{attrs}>' + json.dumps(json.loads(code.replace('<\\/', '</')), ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>'
            except Exception:
                return m.group(0)
        if 'src=' in attrs or not code.strip():
            return m.group(0)
        return f'<script{attrs}>{run(code, "js")}</script>'
    html = re.sub(r'<script([^>]*)>(.*?)</script>', sc, html, flags=re.S)
    html = re.sub(r'>[ \t]*\n\s*<', '><', html)
    return re.sub(r'<!--(?!\[).*?-->', '', html, flags=re.S).strip()


def check_scene_html(sid, html, errs, warns, allow=()):
    stripped = re.sub(r'data:[a-z]+/[a-z0-9.+-]+;base64,[A-Za-z0-9+/=]+', '', html)
    for u in allow:
        stripped = stripped.replace(u, '')
    for m in re.finditer(r'(?:src|href)\s*=\s*["\']\s*(?:https?:)?//[^"\']+|url\(\s*["\']?(?:https?:)?//[^)]+|@import\s+["\']?https?:', stripped, re.I):
        errs.append(f'{sid} 含外链，幕页面必须完全自包含：{m.group(0)[:80]}')
    if 'speechSynthesis' in stripped:
        errs.append(f'{sid} 使用了 speechSynthesis（禁止浏览器本机朗读）')
    if '__IMG:' in stripped:
        errs.append(f'{sid} 仍有未替换的图片占位符')
    if len(html) > 1024 * 1024:
        warns.append(f'{sid} 页面 {len(html) // 1024} KB，过大可能导致导入超时')


# ---------- 动作序列 ----------
class Ids:
    def __init__(self, seed):
        self.rng, self.used = random.Random(seed), set()

    def new(self):
        while True:
            i = 'action_' + ''.join(self.rng.choice(string.ascii_letters + string.digits) for _ in range(8))
            if i not in self.used:
                self.used.add(i)
                return i


def build_actions(c, s, ids, think_mode, audio_files, line_audio, dub='platform'):
    """返回 (actions, meta)。actions 写入 manifest；meta 仅供离线壳和校验使用。"""
    acts, meta, think_sec = [], [], c.get('thinkSec', DEFAULT_THINK)

    def silent(kind, li, sec, text):
        if think_mode == 'audio':
            ref = f'audio/{kind}-{sec}s.mp3'      # 同样时长的静音全课共用一个文件，导入时少传资源
            audio_files[ref] = silent_mp3(sec)
            acts.append({'id': ids.new(), 'type': 'speech', 'text': text, 'audioRef': ref})
            meta.append({'k': kind, 'li': li, 'sec': sec})
        elif think_mode == 'pausable':
            # v3.3：每秒一拍「widget_setState {tick} 0.3 秒 + 0.7 秒静音」。平台暂停时动作队列停住，tick 不再到达，
            # 幕页面的倒计时就跟着停（2026-12-09 读 OpenMAIC 源码：暂停只停动作队列，不给 iframe 发消息）。
            n = max(1, int(round(sec)))
            gap = 'audio/tick-gap-0.7s.mp3'
            audio_files[gap] = silent_mp3(1 - WIDGET_MS)
            for k in range(n):
                acts.append({'id': ids.new(), 'type': 'widget_setState', 'state': {'tick': k + 1, 'of': n, 'kind': kind}})
                meta.append({'k': kind + 'Tick', 'li': li, 'i': k + 1, 'n': n, 'sec': sec})
                acts.append({'id': ids.new(), 'type': 'speech', 'text': text, 'audioRef': gap})
                meta.append({'k': kind + 'Gap', 'li': li, 'sec': round(1 - WIDGET_MS, 2)})
        else:
            n = max(1, round(sec / WIDGET_MS) - 1)
            for k in range(n):
                acts.append({'id': ids.new(), 'type': 'widget_setState', 'state': {'tick': k + 1}})
                meta.append({'k': kind + 'Tick', 'li': li, 'i': k + 1, 'n': n, 'sec': sec})

    for li, l in enumerate(s['lines']):
        if l.get('think'):
            acts.append({'id': ids.new(), 'type': 'widget_setState', 'state': {'think': li}, 'content': '思考留白：' + l['think']})
            meta.append({'k': 'thinkState', 'li': li, 'sec': think_sec})
            silent('think', li, think_sec, THINK_TEXT)
        acts.append({'id': ids.new(), 'type': 'widget_setState', 'state': {'line': li}})
        meta.append({'k': 'state', 'li': li})
        a = {'id': ids.new(), 'type': 'speech', 'text': spoken(c, l, dub)}
        if l['n'] in line_audio:
            a['audioRef'] = f'audio/audio-{l["n"]}.mp3'
        acts.append(a)
        meta.append({'k': 'line', 'li': li})
        if l.get('practice'):
            acts.append({'id': ids.new(), 'type': 'widget_setState', 'state': {'practice': li}, 'content': '动手练习：' + l['practice']['prompt']})
            meta.append({'k': 'practiceState', 'li': li, 'sec': l['practice'].get('sec', 60)})
            silent('practice', li, l['practice'].get('sec', 60), PRACTICE_TEXT)
            # v3.3：练习时间到，幕页面提示「点播放条上的 › 进入下一页」（互动页播完不会自动翻页，页面也无法替学生翻页）
            acts.append({'id': ids.new(), 'type': 'widget_setState', 'state': {'timeup': li}})
            meta.append({'k': 'timeup', 'li': li})
        if l.get('_tailPause'):
            silent('think', li, think_sec, THINK_TEXT)
    # v3.3：本页最后一个动作。没有练习收尾的页面，播完后提示「这一页讲完了，点 › 进入下一页」
    if not s['lines'][-1].get('practice'):
        acts.append({'id': ids.new(), 'type': 'widget_setState', 'state': {'pageEnd': 1}})
        meta.append({'k': 'pageEnd', 'li': len(s['lines']) - 1})
    return acts, meta


AVATARS = {'teacher': '/avatars/teacher-2.png', 'assistant': '/avatars/assist.png', 'student': '/avatars/curious.png'}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('course')
    ap.add_argument('--src', required=True, help='幕页面源文件目录（Sxx.html）')
    ap.add_argument('--images', help='生图产出的底图目录')
    ap.add_argument('--audio', help='本地预生成配音目录（audio-<n>.mp3），配合 --dub local')
    ap.add_argument('--dub', choices=['platform', 'local'], help='platform（默认）：导入后由 OpenMAIC 配音；local：随包带本地配音')
    ap.add_argument('--out', default='dist')
    ap.add_argument('--think-mode', choices=['pausable', 'audio', 'ticks'], default='pausable')
    ap.add_argument('--runtime-url', help='幕页面运行时外链地址（必须公开可访问）')
    ap.add_argument('--html-budget-kb', type=int, default=150, help='全课 HTML 超过此值时生成两段式导入文件')
    ap.add_argument('--no-minify', action='store_true')
    ap.add_argument('--no-zip', action='store_true', help='只生成幕页面和离线验收版（第 5 步用）')
    a = ap.parse_args()
    dub = a.dub or ('local' if a.audio else 'platform')

    c = json.loads(read(a.course))
    errs, warns, notes = [], [], []
    normalize_pauses(c)
    est = check_course(c, errs, warns, notes)
    if errs:
        return finish(errs, warns)

    line_audio = {}
    if a.audio:
        for s in c['scenes']:
            for l in s['lines']:
                p = os.path.join(a.audio, f'audio-{l["n"]}.mp3')
                if os.path.exists(p):
                    line_audio[l['n']] = open(p, 'rb').read()
        total = sum(len(s['lines']) for s in c['scenes'])
        if len(line_audio) != total:
            warns.append(f'--audio 目录只找到 {len(line_audio)}/{total} 句配音，其余句子导入后需在平台补配')

    ids = Ids(hashlib.md5(c['title'].encode()).hexdigest())
    audio_files = {f'audio/audio-{n}.mp3': b for n, b in line_audio.items()}
    scenes, offline_scenes = [], []
    os.makedirs(os.path.join(a.out, 'scenes'), exist_ok=True)
    for i, s in enumerate(c['scenes']):
        durs = [mp3_duration(line_audio[l['n']]) if l['n'] in line_audio else 0 for l in s['lines']]
        if not all(durs):
            durs = []
        html = build_scene_html(c, s, a.src, a.images, durs, errs, warns, dub, a.runtime_url)
        if html and not a.no_minify:
            html = minify_html(html)
        acts, meta = build_actions(c, s, ids, a.think_mode, audio_files, line_audio, dub)
        with open(os.path.join(a.out, 'scenes', s['id'] + '.html'), 'w', encoding='utf-8') as f:
            f.write(html)
        scenes.append({'type': 'interactive', 'title': f'{s["id"]}｜{s["title"]}', 'order': i + 1,
                       'content': {'url': '', 'html': html, 'type': 'interactive', 'widgetType': 'game',
                                   'widgetConfig': {'type': 'game', 'sceneId': s['id'], 'speakers': [l['agentIndex'] for l in s['lines']]}},
                       'actions': acts})
        offline_scenes.append({'id': s['id'], 'title': s['title'], 'objective': s.get('objective', ''), 'html': html,
                               'lines': [{'n': l['n'], 'agentIndex': l['agentIndex'], 'text': spoken(c, l, dub), 'think': l.get('think', ''), 'cues': l.get('cues', [])} for l in s['lines']],
                               'actions': acts, 'meta': meta, 'durs': durs})
    if errs:
        return finish(errs, warns)

    # 打包前自检：动作 id 唯一且格式正确、语音数 = 台词数
    all_ids = [x['id'] for sc in scenes for x in sc['actions']]
    if len(all_ids) != len(set(all_ids)):
        errs.append('动作 id 出现重复')
    errs += [f'动作 id 格式错误：{x}' for x in all_ids if not ID_RE.match(x)]
    n_lines = sum(len(s['lines']) for s in c['scenes'])
    n_speech = sum(1 for sc in scenes for x in sc['actions'] if x['type'] == 'speech' and x['text'].strip())
    if n_speech != n_lines:
        errs.append(f'语音动作 {n_speech} 条 ≠ 台词 {n_lines} 句')
    if errs:
        return finish(errs, warns)

    off = {'title': c['title'], 'audience': c.get('audience', ''), 'secPerChar': 0.21,
           'agents': [{'name': x['name'], 'role': x['role'], 'color': x['color']} for x in c['agents']], 'scenes': offline_scenes}
    shell = read(os.path.join(ASSETS, 'offline_shell.html')).replace(
        '/*__OFFLINE_DATA__*/', json.dumps(off, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
    with open(os.path.join(a.out, 'offline_classroom.html'), 'w', encoding='utf-8') as f:
        f.write(shell)
    print(f'✓ 幕页面 {len(scenes)} 个 → {a.out}/scenes/')
    print(f'✓ 离线验收版 → {a.out}/offline_classroom.html')
    write_voice_plan(c, scenes, offline_scenes, dub, os.path.join(a.out, 'voice_plan.md'))
    print(f'✓ 配音规划表 → {a.out}/voice_plan.md（配音方式：{"平台自动配音，非主讲加「名字说：」" if dub == "platform" else "本地分角色配音随包导入"}）')

    if not a.no_zip:
        now = int(time.time() * 1000)
        agents = [{'name': x['name'], 'role': x['role'], 'persona': x.get('persona', ''), 'avatar': x.get('avatar') or AVATARS.get(x['role'], AVATARS['student']),
                   'color': x['color'], 'priority': 10 if x['role'] == 'teacher' else 5,
                   'voiceConfig': {'voiceId': x.get('voice', ''), 'providerId': x.get('voiceProvider', 'cogevol_maas_tts')},
                   'voiceDesign': x.get('voiceDesign', {})} for x in c['agents']]
        manifest = {'formatVersion': 1, 'exportedAt': time.strftime('%Y-%m-%dT%H:%M:%S.000Z', time.gmtime()), 'appVersion': '0.0.0',
                    'stage': {'name': c['title'], 'description': c.get('description', ''),
                              'language': c.get('language', f'面向{c["audience"]}，全程使用简体中文口语化讲解。'),
                              'style': 'professional', 'videoManifest': {}, 'createdAt': now, 'updatedAt': now},
                    'agents': agents, 'scenes': scenes,
                    'mediaIndex': {k: {'type': 'audio', 'format': 'mp3', 'mimeType': 'audio/mpeg'} for k in sorted(audio_files)}}
        safe = re.sub(r'[^\w一-鿿 .-]+', '', c['title']).strip() or 'classroom'
        zp = os.path.join(a.out, safe + '.maic.zip')
        write_zip(zp, manifest, audio_files)
        mb = os.path.getsize(zp) / 1e6
        html_kb = sum(len(sc['content']['html'].encode()) for sc in scenes) / 1024
        print(f'✓ 课堂包 → {zp}（{mb:.2f} MB，{len(all_ids)} 个动作，{n_lines} 句台词，{len(audio_files)} 个音频，幕页面 HTML 共 {html_kb:.0f} KB）')
        sys.path.insert(0, HERE)
        import validate_maic
        allow = [a.runtime_url] if a.runtime_url else []
        e2, w2 = validate_maic.validate(zp, os.path.join(a.out, 'scenes'), allow)
        errs += e2
        warns += w2
        if html_kb > a.html_budget_kb:
            sk = json.loads(json.dumps(manifest))
            fill = {'title': c['title'], 'scenes': []}
            for i, sc in enumerate(sk['scenes']):
                fill['scenes'].append({'order': i + 1, 'sceneId': sc['content']['widgetConfig']['sceneId'], 'html': sc['content']['html']})
                sc['content']['html'] = SKELETON_HTML.replace('__T__', sc['title'])
            sk['stage']['description'] = (sk['stage'].get('description') or '') + '（两段式导入：第一段骨架，页面内容待补全）'
            write_zip(os.path.join(a.out, safe + '.skeleton.maic.zip'), sk, audio_files)
            with open(os.path.join(a.out, safe + '.fill.json'), 'w', encoding='utf-8') as f:
                json.dump(fill, f, ensure_ascii=False, separators=(',', ':'))
            print(f'ℹ 幕页面 HTML {html_kb:.0f} KB > 预算 {a.html_budget_kb} KB：平台保存整课时可能超时或报 502（2026-12-08 实测 414 KB 两次 502）。'
                  f'已生成两段式导入文件 {safe}.skeleton.maic.zip + {safe}.fill.json，按 references/platform_fast.md导入。')
    if est is not None:
        print(f'预估时长 {est:.1f} 分钟 / 要求 {c["minutes"]} 分钟')
    if line_audio and len(line_audio) == n_lines:
        real = sum(mp3_duration(b) for b in line_audio.values())
        gaps = sum(1 for sc in scenes for x in sc['actions'] if x['type'] == 'widget_setState') * WIDGET_SEC
        hold = sum(m['sec'] for sc in offline_scenes for m in sc['meta'] if m['k'] in ('think', 'practice'))
        print(f'实测时长 {(real + gaps + hold) / 60:.1f} 分钟（真实配音 {real / 60:.1f} + 留白/练习 {hold / 60:.1f} + widget 等待 {gaps / 60:.1f}）')
    for n in notes:
        print('ℹ ' + n)
    return finish(errs, warns)


SKELETON_HTML = ('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"></head>'
                 '<body data-skeleton="1" style="margin:0;background:#eee;font:24px sans-serif;color:#666;display:flex;align-items:center;justify-content:center;height:100vh">'
                 '__T__ · 页面内容待补全</body></html>')


def write_zip(zp, manifest, audio_files):
    with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('manifest.json', json.dumps(manifest, ensure_ascii=False, separators=(',', ':')))
        for k in sorted(audio_files):
            z.writestr(k, audio_files[k])


def write_voice_plan(c, scenes, offline_scenes, dub, path):
    """配音规划表：每拍谁说、实际读出的文字、句首上屏什么、之后留白多久。导入后照它核对配音。"""
    think_sec = c.get('thinkSec', DEFAULT_THINK)
    out = [f'# 配音规划表：{c["title"]}', '',
           f'- 配音方式：{"OpenMAIC 平台自动配音（只有主讲一个音色）" if dub == "platform" else "本地分角色配音随包导入"}',
           f'- 主讲：{c["agents"][lead_index(c)]["name"]}（不加前缀）；其他角色：'
           + ('、'.join(f'{x["name"]}（读作「{x.get("prefix") or x["name"] + "说："}……」）' for i, x in enumerate(c['agents']) if i != lead_index(c)) if dub == 'platform' else '各用自己的音色'),
           f'- 留白：邀请思考的句子说完后静音 {think_sec} 秒（一条文字为空格的静音 speech，平台配音会跳过它）',
           '- 同步原则：每拍的画面动作都在这一拍开头触发，所以不管平台配出的语速快慢，画面都和这句话同时出现。', '']
    for s, src in zip(offline_scenes, c['scenes']):
        out += [f'## {s["id"]} {s["title"]}', '', '| 拍 | 说话人 | 实际读出的文字 | 句首上屏 | 之后 |', '| --: | :-- | :-- | :-- | :-- |']
        for li, l in enumerate(s['lines']):
            cues = '；'.join((cu.get('t') + ':' + str(cu.get('text') or cu.get('sel') or cu.get('pos') or '')) for cu in l.get('cues', []))
            nxt = s['lines'][li + 1] if li + 1 < len(s['lines']) else {}
            after = f'静音 {think_sec} 秒' if (nxt.get('think') or src['lines'][li].get('_tailPause')) else ''
            out.append(f'| {li + 1} | {c["agents"][l["agentIndex"]]["name"]} | {l["text"].replace("|", "/")} | {cues.replace("|", "/") or "—"} | {after} |')
        out.append('')
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out))


def finish(errs, warns):
    for w in warns:
        print('⚠ ' + w)
    for e in errs:
        print('✗ ' + e)
    print('自检通过' if not errs else f'自检未通过：{len(errs)} 个错误')
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main())
