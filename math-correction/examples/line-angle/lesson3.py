# 第 3 课「闯关：线和角」5 关，每关一页题目 + 一页分步讲解
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
from correction_lib import *
import math

L3CSS = '.sw{transition:transform 1.3s ease .7s}#life.on .sw1{transform:translate(16px,-12px)}#life.on .sw2{transform:translate(-16px,12px)}.side{position:absolute}.form .frow{margin:4px 0}.hbox table{border-collapse:collapse;margin-top:4px}.hbox td{border:1px solid #C4B5FD;padding:1px 7px;text-align:center}'
STARS = ['★★★', '★★★★', '★★★★', '★★★★', '★★★★★']

def qpage(pid, n, title, body, js, mods, prac, lines, obj):
    return dict(id=pid, title=f'第{n}关：{title}', obj=obj, lines=lines,
                html=page(pid, f'第 {n} 关', 'new', title, body, js, mods, ('题目', '提示', '动手'), prac, L3CSS, STARS[n - 1]))

def spage(pid, n, title, body, lines, obj, pills=('第一步', '第二步', '第三步')):
    return dict(id=pid, title=f'第{n}关讲解：{title}', obj=obj, lines=lines,
                html=page(pid, f'第 {n} 关讲解', 'sum', title, body, '', ('seq',), pills, '', L3CSS))

# ---------- 第 1 关 谁说得对 ----------
def q1():
    lv = ''.join(f'<g transform="translate({90+i*190},170)"><circle r="44" fill="{"#ECFDF5" if i else "#10B981"}" stroke="#10B981" stroke-width="4"/>'
                 f'<text y="10" text-anchor="middle" font-size="30" font-weight="900" fill="{"#047857" if i else "#fff"}">{i+1}</text>'
                 f'<text y="76" text-anchor="middle" class="t2">{t}</text><text y="102" text-anchor="middle" font-size="15" fill="#F59E0B">{STARS[i]}</text></g>'
                 for i, t in enumerate(['谁说得对', '扇形里的角', '只剪一刀', '钟面上的角', '小区修小路']))
    lv += ''.join(f'<path d="M{136+i*190},170 H{232+i*190}" stroke="#A7F3D0" stroke-width="5" stroke-dasharray="8 6"/>' for i in range(4))
    body = f'''<svg class="full" viewBox="0 0 1000 450"><g id="map" class="st"><text class="t1" x="40" y="88">闯关：把三课学的线和角连起来用，最后两关用到生活里</text>{lv}
 <text class="t2" x="40" y="330">每关都有提示按钮，想不出来再点；做完翻到下一页，看分步讲解</text></g></svg>'''
    prac = '''<div id="prac"><div id="frm" class="form" style="left:30px;top:56px;width:610px"></div><div id="side" class="side" style="left:660px;top:60px;width:315px"></div></div>'''
    js = r"""Form({el:'frm',side:'side',q:'四个同学在说线。谁说得对？对的点「对」，错的点「错」。',
 items:[{k:'tf',id:'a',label:'小明：把射线有端点的那头延长 5 厘米，就变成直线了。',opts:['对','错'],ans:1,pre:1},
  {k:'tf',id:'b',label:'小红：射线比线段长。',opts:['对','错'],ans:1,pre:1},
  {k:'tf',id:'c',label:'小刚：过 A、B 两点能画一条直线；过 A、B、C 三点，有时一条也画不出。',opts:['对','错'],ans:0,pre:1},
  {k:'tf',id:'d',label:'小丽：一条 5 厘米的线段，两头各延长 1 厘米，还是线段，长 7 厘米。',opts:['对','错'],ans:0,pre:1}],
 hints:[{b:'提示 1',t:'<svg width="250" height="40"><circle cx="20" cy="20" r="5" fill="#111"/><line x1="20" y1="20" x2="230" y2="20" stroke="#EA580C" stroke-width="4"/><path d="M230,13 L240,20 L230,27" fill="none" stroke="#EA580C" stroke-width="3"/></svg><br>延长以后，先数端点还剩几个。'},
  {b:'提示 2',t:'没有尽头的线，能量出长度吗？能拿来比长短吗？'},
  {b:'提示 3',t:'<svg width="250" height="70"><circle cx="30" cy="50" r="5" fill="#111"/><circle cx="120" cy="20" r="5" fill="#111"/><circle cx="210" cy="52" r="5" fill="#111"/><line x1="10" y1="57" x2="140" y2="13" stroke="#2563EB" stroke-width="3"/><text x="200" y="40" font-size="13">C</text></svg><br>三个点不在一条直线上时，一条直线穿不过三个点。'}],
 ok:'四句全判对！下一页看讲解。'});"""
    lines = [
        L(T, "第三部分，闯关。一共五关，把三课学的线和角连起来用，最后两关用到生活里。", cls("#map")),
        L(T, "每关都有提示按钮，想不出来再点。做完翻到下一页，看分步讲解。"),
        L(T, "第一关，四个同学在说线，谁说得对？请先点暂停，做完再继续。", pill(2), cls("#prac"), practice={"prompt": "四句话：谁说得对？", "sec": 60}),
    ]
    return qpage('L3P01', 1, '谁说得对', body, js, ('form',), prac, lines, '综合判断端点、无限、两点确定一条直线。')

def q1s():
    body = '''<svg class="full" viewBox="0 0 1000 450">
 <g id="s1" class="st"><text class="t1" x="40" y="92">小明 <tspan fill="#EF4444">错</tspan>：延长有端点那头，延长完还有一个端点，还是射线</text>
  <circle cx="660" cy="122" r="6" fill="#111"/><line x1="660" y1="122" x2="720" y2="122" stroke="#EA580C" stroke-width="4" stroke-dasharray="6 5"/><line x1="720" y1="122" x2="940" y2="122" class="ray"/><path d="M940,114 L952,122 L940,130" fill="none" stroke="#EA580C" stroke-width="4"/></g>
 <g id="s2" class="st"><text class="t1" x="40" y="170">小红 <tspan fill="#EF4444">错</tspan>：射线没有尽头，不能量，不能和线段比长短</text></g>
 <g id="s3" class="st"><text class="t1" x="40" y="230">小刚 <tspan fill="#047857">对</tspan>：两点只能画一条直线；三点不在一条直线上，就一条也画不出</text>
  <circle cx="660" cy="290" r="6" fill="#111"/><circle cx="760" cy="252" r="6" fill="#111"/><circle cx="860" cy="292" r="6" fill="#111"/><line x1="630" y1="301" x2="800" y2="237" stroke="#2563EB" stroke-width="3"/><text class="lab" x="870" y="290" fill="#B91C1C">C 不在线上</text></g>
 <g id="s4" class="st"><text class="t1" x="40" y="330">小丽 <tspan fill="#047857">对</tspan>：两头各延长 1 厘米，还是两个端点，5 + 1 + 1 = 7 厘米</text>
  <line x1="660" y1="360" x2="900" y2="360" class="seg"/><circle cx="660" cy="360" r="6" fill="#111"/><circle cx="900" cy="360" r="6" fill="#111"/><line x1="694" y1="360" x2="866" y2="360" stroke="#111" stroke-width="2"/></g>
</svg>'''
    lines = [
        L(T, "第一关讲解。小明错：延长有端点的那头，延长完还有一个端点，还是射线。", pill(0), cls("#s1")),
        L(T, "小红错：射线没有尽头，不能量，也不能和线段比长短。", cls("#s2")),
        L(T, "小刚对：过两点只能画一条直线；三个点不在一条直线上时，一条也画不出。", pill(1), cls("#s3")),
        L(T, "小丽对：两头各延长一厘米，还是两个端点，五加一加一，是七厘米。小结：判断线先数端点，没有尽头的线不能量、不能比。", pill(2), cls("#s4"), pin("判断线先数端点，没有尽头的线不能量、不能比。")),
    ]
    return spage('L3P02', 1, '谁说得对', body, lines, '逐句说清对错的理由。')

# ---------- 第 2 关 扇形里的角 ----------
O = (90, 330); RL = 300
def ray_end(deg, r=RL): return (O[0] + r * math.cos(math.radians(deg)), O[1] - r * math.sin(math.radians(deg)))
def fan_rays(labels=True):
    s = ''
    for i, d in enumerate(range(0, 101, 20)):
        x, y = ray_end(d); s += f'<line x1="{O[0]}" y1="{O[1]}" x2="{x:.1f}" y2="{y:.1f}" class="ray"/>'
        if labels: lx, ly = ray_end(d, RL + 18); s += f'<text class="lab" x="{lx-6:.0f}" y="{ly+6:.0f}" fill="#9A3412">{"ABCDEF"[i]}</text>'
    for d in range(0, 100, 20):
        a, b = ray_end(d, 70), ray_end(d + 20, 70); m = ray_end(d + 10, 92)
        s += f'<path d="M{a[0]:.1f},{a[1]:.1f} A70,70 0 0 0 {b[0]:.1f},{b[1]:.1f}" fill="none" stroke="#0EA5E9" stroke-width="2.5"/><text font-size="13" font-weight="900" fill="#0369A1" x="{m[0]-10:.0f}" y="{m[1]+5:.0f}">20°</text>'
    return s + f'<circle cx="{O[0]}" cy="{O[1]}" r="8" fill="#111827"/><text class="t1" x="62" y="356">O</text>'

def arc_from(d0, d1, r, color, w=3):
    a, b = ray_end(d0, r), ray_end(d1, r)
    return f'<path d="M{a[0]:.1f},{a[1]:.1f} A{r},{r} 0 0 0 {b[0]:.1f},{b[1]:.1f}" fill="none" stroke="{color}" stroke-width="{w}"/>'

def q2():
    h1 = ''.join(arc_from(0, d, 110 + i * 22, '#16A34A') for i, d in enumerate(range(20, 101, 20)))
    x9, y9 = ray_end(90, 320)
    over = f'<g id="h1" class="st">{h1}</g><g id="h3" class="st"><line x1="{O[0]}" y1="{O[1]}" x2="{x9:.0f}" y2="{y9:.0f}" stroke="#DB2777" stroke-width="3" stroke-dasharray="9 6"/><text class="lab" x="20" y="40" fill="#BE185D">直角在这里</text></g>'
    prac = f'''<div id="prac"><svg class="full" viewBox="0 0 1000 450">{fan_rays()}{over}</svg>
 <div id="frm" class="form" style="left:480px;top:56px;width:500px"></div></div>'''
    js = r"""Form({el:'frm',q:'从 O 点出发画了 6 条射线，经过 A、B、C、D、E、F，相邻两条组成的小角都是 20°。图中一共有几个角？其中几个锐角？几个钝角？',
 items:[{k:'num',id:'t',label:'一共',ans:15,suffix:'个角'},{k:'num',id:'a',label:'锐角',ans:14,suffix:'个'},{k:'num',id:'o',label:'钝角',ans:1,suffix:'个'}],
 hints:[{b:'提示 1：怎么数',t:'先定顺序：从边 A 出发，和后面每条边都组成一个角（绿色弧线）：角A-B、角A-C……有几个？再从边 B 出发……',show:['h1']},
  {b:'提示 2：多大',t:'每个角由几个 20° 组成？<table><tr><td>1 个</td><td>2 个</td><td>3 个</td><td>4 个</td><td>5 个</td></tr><tr><td>20°</td><td>40°</td><td>60°</td><td>80°</td><td>100°</td></tr></table>'},
  {b:'提示 3：比一比',t:'粉色虚线是直角（90°）。比它小的是锐角，比它大的是钝角。',show:['h3']}],
 ok:'全对！下一页看分步讲解。',bad:function(r){return !r.t?'一共几个角不对：先定顺序，从边 A 数起。':'锐角、钝角再比一比：哪些角超过了直角？';}});"""
    lines = [
        L(T, "第二关：扇形里的角。六条射线，相邻两条组成的小角都是二十度。要数出一共几个角，还要分清锐角和钝角。请先点暂停，做完再继续。",
          pill(2), cls("#prac"), practice={"prompt": "一共几个角？几个锐角、几个钝角？", "sec": 90}),
    ]
    return qpage('L3P03', 2, '扇形里的角', '<svg class="full" viewBox="0 0 1000 450"></svg>', js, ('form',), prac, lines, '有序数角，再拿直角判断锐角、钝角。')

def q2s():
    cols = ['#16A34A', '#2563EB', '#A16207', '#7C3AED', '#DB2777']; LET = 'ABCDEF'
    arcs = ''; names = ''; idxA = 2; idxB = 0
    X0, STEP = 556, 60
    for i in range(5):
        y = 96 + i * 22
        names += f'<text class="t2" x="470" y="{y}" style="fill:{cols[i]}">从 {LET[i]} 出发：</text>'
        for j in range(i + 1, 6):
            seq, k = ('fa', idxA) if i == 0 else ('fb', idxB)
            if i == 0: idxA += 1
            else: idxB += 1
            r = 96 + i * 38 + (j - i - 1) * 7
            a, b = ray_end(i * 20, r), ray_end(j * 20, r)
            arcs += f'<path class="dr" pathLength="1000" data-seq="{seq}" data-i="{k}" d="M{a[0]:.1f},{a[1]:.1f} A{r},{r} 0 0 0 {b[0]:.1f},{b[1]:.1f}" fill="none" stroke="{cols[i]}" stroke-width="3.5"/>'
            names += f'<text class="t2 nm" data-seq="{seq}" data-i="{k}" x="{X0+(j-i-1)*STEP}" y="{y}">角{LET[i]}-{LET[j]}</text>'
            if j == 5: names += f'<text class="t1 nm" data-seq="{seq}" data-i="{k}" x="{X0+(5-i)*STEP+6}" y="{y}" style="font-size:16px;fill:{cols[i]}">{5-i} 个</text>'
    names += f'<text class="t1 nm" data-seq="fb" data-i="{idxB}" x="470" y="210" fill="#047857" style="font-size:18px">5 + 4 + 3 + 2 + 1 = 15 个角，不重不漏</text>'
    rows2 = ''
    for n in range(1, 6):
        y = 258 + (n - 1) * 22; nm = '　'.join(f'角{LET[a]}-{LET[a+n]}' for a in range(0, 6 - n))
        col = '#B45309' if n == 5 else '#475569'
        rows2 += f'<text class="t2" x="470" y="{y}" style="fill:{col}"><tspan font-weight="900">{n*20}°</tspan>（{n} 个小角）：{nm}　<tspan font-weight="900">{6-n} 个</tspan></text>'
    x9, y9 = ray_end(90, 320); ra, rb = ray_end(0, 96), ray_end(100, 96)
    body = f"""<svg class="full" viewBox="0 0 1000 450">{fan_rays()}{arcs}
 <g id="n90" class="st"><line x1="{O[0]}" y1="{O[1]}" x2="{x9:.0f}" y2="{y9:.0f}" stroke="#DB2777" stroke-width="4" stroke-dasharray="9 6"/><text class="lab" x="100" y="22" fill="#BE185D">直角在这里</text>
  <path d="M{ra[0]:.1f},{ra[1]:.1f} A96,96 0 0 0 {rb[0]:.1f},{rb[1]:.1f}" fill="none" stroke="#EF4444" stroke-width="7"/></g>
 <g id="e1" class="st"><text class="t1" x="470" y="70" style="font-size:17px">① 先定顺序：从一条边出发，和后面的每条边组成一个角</text></g>
 {names}
 <g id="e2" class="st"><text class="t1" x="470" y="236" style="font-size:17px">② 算大小：每个小角 20°，看它由几个小角拼成</text>{rows2}</g>
 <g id="e3" class="st"><text class="t1" x="470" y="372" style="font-size:17px">③ 拿直角比：<tspan fill="#B45309">钝角 1 个（角A-F，100°）</tspan>，<tspan fill="#0369A1">锐角 14 个</tspan></text></g>
 <g id="life" class="st"><text class="t2" x="150" y="372">折扇：每两根扇骨之间都是一个角</text></g>
</svg>"""
    lines = [
        L(T, "第二关讲解。这道题最怕数漏、数重，所以第一步先定顺序，一条边一条边地数。", pill(0), cls("#e1")),
        L(T, "从边A出发，和后面的每条边组成一个角：角AB、角AC、角AD、角AE、角AF，五个。", w(seq="fa", ms=1500)),
        L(T, "再从边B出发，四个；边C出发，三个；边D出发，两个；边E出发，一个。五加四加三加二加一，一共十五个角。", w(seq="fb", ms=900)),
        L(T, "第二步，算大小。一个小角二十度，有五个；两个小角拼成四十度，有四个；六十度三个，八十度两个；最大的角AF是一百度，只有一个。", pill(1), cls("#e2")),
        L(T, "第三步，拿直角比。只有一百度的角AF比直角大，是钝角，一个；其余十四个都是锐角。", pill(2), cls("#n90"), cls("#e3")),
        L(T, "小结：数角先定顺序，再拿直角比大小。生活里，折扇打开，每两根扇骨之间都是一个角。", cls("#life"), pin("数角先定顺序，再拿直角比大小。")),
    ]
    d = spage('L3P04', 2, '扇形里的角', body, lines, '用动画按顺序数出 15 个角，写出每个角的名字，再分大小。')
    return d

# ---------- 第 3 关 只剪一刀 ----------
SZ = 150; ORG = [(60, 100), (300, 100), (540, 100)]
REQ = ['剩下：1 直角、2 锐角', '剩下：2 直角、1 锐角、1 钝角', '剩下：3 直角、2 钝角']
def q3():
    sq = ''
    for k, (x, y) in enumerate(ORG):
        ov = ['<line x1="{0}" y1="{1}" x2="{2}" y2="{3}" stroke="#7C3AED" stroke-width="3" stroke-dasharray="8 6"/>'.format(x, y, x + SZ, y + SZ),
              '<line x1="{0}" y1="{1}" x2="{2}" y2="{3}" stroke="#7C3AED" stroke-width="3" stroke-dasharray="8 6"/>'.format(x, y, x + SZ, y + SZ * .6),
              '<line x1="{0}" y1="{1}" x2="{2}" y2="{3}" stroke="#7C3AED" stroke-width="3" stroke-dasharray="8 6"/>'.format(x + SZ * .6, y, x + SZ, y + SZ * .4)][k]
        sq += (f'<g id="sq{k}"><rect x="{x-26}" y="{y-26}" width="{SZ+52}" height="{SZ+52}" fill="transparent"/>'
               f'<rect x="{x}" y="{y}" width="{SZ}" height="{SZ}" fill="#F8FAFC" stroke="#1E293B" stroke-width="4"/>'
               f'<g id="ov{k}" class="st" style="pointer-events:none">{ov}</g></g>')
    prac = f'''<div id="prac"><svg id="csvg" class="full" viewBox="0 0 1000 450">
 <text class="t1" x="40" y="44">每个正方形只剪一刀（点刀口的两头），让剩下的大块正好符合要求。</text>{sq}</svg>
 <div id="cmsg" style="position:absolute;left:40px;top:334px;width:700px;font-size:17px;font-weight:800;line-height:1.5"></div>
 <div id="chint" class="side" style="left:770px;top:70px;width:210px"></div></div>'''
    js = 'var S={okN:0};Cut({S:S,svg:"csvg",ids:["sq0","sq1","sq2"],org:' + json.dumps(ORG) + f',size:{SZ},req:' + json.dumps(REQ, ensure_ascii=False) + \
         ',want:[[1,2,0],[2,1,1],[3,0,2]],msg:"cmsg",tip:"点正方形边上的一点，再点另一条边上的一点，就剪一刀。想重来就点下面的「重画」。",okMsg:"三刀都对！下一页看讲解。",' \
         'say:function(k,r){if(k===0)return "要剩 3 个角的三角形：刀口两头都要落在正方形的角上。";if(k===1)return "从一个角出发，剪到对面那条边上试试。";return "剪掉一个小角：刀口两头落在相邻的两条边上。";}});' \
         'Hints({el:"chint",hints:[{b:"提示 1",t:"剩 1 个直角：沿对角线剪（看虚线）",show:["ov0"]},{b:"提示 2",t:"剩 4 个角：从一个角剪到对边（看虚线）",show:["ov1"]},{b:"提示 3",t:"剩 5 个角：剪掉一个小角（看虚线）",show:["ov2"]}]});'
    lines = [
        L(T, "第三关：只剪一刀。三个正方形，每个只剪一刀，让剩下的大块正好有题目要的角。请先点暂停，做完再继续。",
          pill(2), cls("#prac"), practice={"prompt": "每个正方形只剪一刀", "sec": 90}),
    ]
    return qpage('L3P05', 3, '只剪一刀', '<svg class="full" viewBox="0 0 1000 450"></svg>', js, ('hints', 'cut'), prac, lines, '想清楚剪一刀后角的个数和种类怎么变。')

def q3s():
    def sqr(x, y, extra, gid):
        return f'<g id="{gid}" class="st"><rect x="{x}" y="{y}" width="{SZ}" height="{SZ}" fill="#F8FAFC" stroke="#1E293B" stroke-width="4"/>{extra}</g>'
    (x0, y0), (x1, y1), (x2, y2) = ORG
    def kept(poly):
        a = angles_of(poly, []); return marks_svg(a, None, 18)
    c0 = f'<polygon points="{x0},{y0} {x0+SZ},{y0} {x0+SZ},{y0+SZ}" fill="#FECACA" opacity=".7"/><line x1="{x0}" y1="{y0}" x2="{x0+SZ}" y2="{y0+SZ}" stroke="#7C3AED" stroke-width="4"/>' + kept([(x0, y0), (x0 + SZ, y0 + SZ), (x0, y0 + SZ)])
    py = y1 + SZ * .6
    c1 = f'<polygon points="{x1},{y1} {x1+SZ},{y1} {x1+SZ},{py}" fill="#FECACA" opacity=".7"/><line x1="{x1}" y1="{y1}" x2="{x1+SZ}" y2="{py}" stroke="#7C3AED" stroke-width="4"/>' + kept([(x1, y1), (x1 + SZ, py), (x1 + SZ, y1 + SZ), (x1, y1 + SZ)])
    c2 = f'<polygon points="{x2+SZ*.6},{y2} {x2+SZ},{y2} {x2+SZ},{y2+SZ*.4}" fill="#FECACA" opacity=".7"/><line x1="{x2+SZ*.6}" y1="{y2}" x2="{x2+SZ}" y2="{y2+SZ*.4}" stroke="#7C3AED" stroke-width="4"/>' + kept([(x2, y2), (x2 + SZ * .6, y2), (x2 + SZ, y2 + SZ * .4), (x2 + SZ, y2 + SZ), (x2, y2 + SZ)])
    body = f'''<svg class="full" viewBox="0 0 1000 450">{sqr(x0, y0, c0, "c0")}{sqr(x1, y1, c1, "c1")}{sqr(x2, y2, c2, "c2")}
 <g id="t0" class="st"><text class="t2" x="{x0}" y="290">刀口两头在两个角上</text><text class="t2" x="{x0}" y="314">剩 3 个角：1 直 2 锐</text></g>
 <g id="t1" class="st"><text class="t2" x="{x1}" y="290">一头在角上，一头在边上</text><text class="t2" x="{x1}" y="314">剩 4 个角：2 直 1 锐 1 钝</text></g>
 <g id="t2" class="st"><text class="t2" x="{x2}" y="290">两头在相邻两条边上</text><text class="t2" x="{x2}" y="314">剩 5 个角：3 直 2 钝</text></g>
 <g id="life" class="st"><g transform="translate(770,112)"><g class="sw sw1"><polygon points="0,0 150,0 150,150" fill="#FEF3C7" stroke="#B45309" stroke-width="3" stroke-linejoin="round"/><polygon class="mk" points="150,0 136,0 136,14 150,14"/></g>
   <g class="sw sw2"><polygon points="0,0 150,150 0,150" fill="#FDE68A" stroke="#B45309" stroke-width="3" stroke-linejoin="round"/><polygon class="mk" points="0,150 14,150 14,136 0,136"/></g></g>
  <text class="t2" x="760" y="296">三明治斜着切一刀</text><text class="t2" x="760" y="320">分成两块直角三角形</text></g>
</svg>'''
    lines = [
        L(T, "第三关讲解。要剩一个直角、两个锐角，是个三角形，只有三个角，所以刀口两头都要落在角上，沿对角线剪。", pill(0), cls("#c0"), cls("#t0")),
        L(T, "要剩四个角：从一个角出发，剪到对面的边上。剩下两个直角，刀口两头分出一个锐角、一个钝角。", pill(1), cls("#c1"), cls("#t1")),
        L(T, "要剩五个角：剪掉一个小角，刀口两头落在相邻两条边上，剩三个直角，新多出两个钝角。", pill(2), cls("#c2"), cls("#t2")),
        L(T, "生活里切三明治，斜着切一刀，刀口两头都落在角上，正好分成两块直角三角形。", cls("#life")),
        L(T, "小结：刀口落在角上，那个角就没了；落在边上，就多出一个新的角。", pin("刀口落在角上，那个角就没了；落在边上，就多出一个新的角。")),
    ]
    return spage('L3P06', 3, '只剪一刀', body, lines, '分三步讲清三种剪法和规律。')

# ---------- 第 4 关 钟面上的角 ----------
CX, CY, CR = 200, 210, 150
def cp(deg, r):  # 钟面角度：从 12 点顺时针
    return (CX + r * math.sin(math.radians(deg)), CY - r * math.cos(math.radians(deg)))
def clock(hour_deg, min_deg, extra=''):
    s = f'<circle cx="{CX}" cy="{CY}" r="{CR}" fill="#fff" stroke="#1E293B" stroke-width="5"/>'
    for i in range(12):
        x, y = cp(i * 30, CR - 24); s += f'<text x="{x:.0f}" y="{y+7:.0f}" text-anchor="middle" font-size="20" font-weight="900" fill="#334155">{i or 12}</text>'
        a, b = cp(i * 30, CR - 6), cp(i * 30, CR); s += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#1E293B" stroke-width="3"/>'
    s += extra
    h, m = cp(hour_deg, 78), cp(min_deg, 118)
    s += f'<line x1="{CX}" y1="{CY}" x2="{h[0]:.1f}" y2="{h[1]:.1f}" stroke="#1E293B" stroke-width="9" stroke-linecap="round"/>'
    s += f'<line x1="{CX}" y1="{CY}" x2="{m[0]:.1f}" y2="{m[1]:.1f}" stroke="#2563EB" stroke-width="6" stroke-linecap="round"/><circle cx="{CX}" cy="{CY}" r="8" fill="#1E293B"/>'
    return s
def sector(d0, d1, r, cls_):
    a, b = cp(d0, r), cp(d1, r); big = 1 if (d1 - d0) % 360 > 180 else 0
    return f'<path d="M{CX},{CY} L{a[0]:.1f},{a[1]:.1f} A{r},{r} 0 {big} 1 {b[0]:.1f},{b[1]:.1f} Z" class="{cls_}"/>'

def q4():
    m3 = cp(90, 118)
    ex = (f'<g id="k1" class="st">{sector(0, 90, 60, "mk")}<text class="lab" x="230" y="120" fill="#BE185D">隔 3 个数 = 1 个直角</text></g>'
          f'<g id="k2" class="st"><path d="M{cp(8,128)[0]:.0f},{cp(8,128)[1]:.0f} A128,128 0 0 1 {cp(82,128)[0]:.0f},{cp(82,128)[1]:.0f}" fill="none" stroke="#DB2777" stroke-width="4" marker-end="url(#ar)"/>'
          f'<line x1="{CX}" y1="{CY}" x2="{m3[0]:.0f}" y2="{m3[1]:.0f}" stroke="#2563EB" stroke-width="5" stroke-dasharray="8 6"/></g>'
          f'<g id="k3" class="st">{sector(90, 247.5, 50, "obtuse")}<line x1="{CX}" y1="{CY}" x2="{m3[0]:.0f}" y2="{m3[1]:.0f}" stroke="#2563EB" stroke-width="5" stroke-dasharray="8 6"/></g>')
    defs = '<defs><marker id="ar" markerWidth="8" markerHeight="8" refX="4" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 Z" fill="#DB2777"/></marker></defs>'
    prac = f'''<div id="prac"><svg class="full" viewBox="0 0 1000 450">{defs}{clock(240, 0, ex)}<text class="t1" x="20" y="40">现在 8:00</text></svg>
 <div id="frm" class="form" style="left:420px;top:56px;width:560px"></div></div>'''
    js = r"""Form({el:'frm',q:'钟面上的角。',
 items:[{k:'tf',id:'a',label:'① 9:00 时，时针和分针组成',opts:['锐角','直角','钝角'],ans:1},
  {k:'num',id:'b',label:'② 从 8:00 开始，分针顺时针转了一个直角，这时是 8 时',ans:15,suffix:'分'},
  {k:'tf',id:'c',label:'③ 这时时针和分针组成',opts:['锐角','直角','钝角'],ans:2}],
 hints:[{b:'提示 1',t:'钟面上相隔 3 个数，两针组成一个直角（粉色）。',show:['k1']},
  {b:'提示 2',t:'分针从 12 转一个直角，转到几？转到 3 是多少分？',show:['k2']},
  {b:'提示 3',t:'8:15 时，时针在 8 和 9 之间，分针指着 3。两针之间隔了 5 个多数，和直角比一比。',show:['k3']}],
 ok:'全对！下一页看分步讲解。'});"""
    lines = [
        L(T, "第四关：钟面上的角。把认钟表和角放在一起想，现在是八点。请先点暂停，做完再继续。",
          pill(2), cls("#prac"), practice={"prompt": "钟面上的角：三个小问", "sec": 60}),
    ]
    return qpage('L3P07', 4, '钟面上的角', '<svg class="full" viewBox="0 0 1000 450"></svg>', js, ('form',), prac, lines, '用直角去看钟面：隔 3 个数是直角；分针转直角是 15 分。')

def q4s():
    m3 = cp(90, 118)
    ex = (f'<g id="a1" class="st">{sector(0, 90, 60, "mk")}</g>'
          f'<g id="a2" class="st"><line x1="{CX}" y1="{CY}" x2="{m3[0]:.0f}" y2="{m3[1]:.0f}" stroke="#2563EB" stroke-width="6" stroke-linecap="round"/></g>'
          f'<g id="a3" class="st">{sector(90, 247.5, 52, "obtuse")}</g>')
    body = f'''<svg class="full" viewBox="0 0 1000 450">{clock(240, 0, ex)}
 <g id="e1" class="st"><text class="t1" x="420" y="92">① 9:00：分针指 12，时针指 9，隔 3 个数</text><text class="t1" x="420" y="122" fill="#047857">正好一个直角</text></g>
 <g id="e2" class="st"><text class="t1" x="420" y="172">② 分针转一个直角：从 12 转到 3</text><text class="t1" x="420" y="202" fill="#047857">走了 15 分钟，是 8:15</text></g>
 <g id="e3" class="st"><text class="t1" x="420" y="252">③ 8:15：时针在 8 和 9 之间，分针指 3</text><text class="t1" x="420" y="282">隔了 5 个多数，比直角大</text><text class="t1" x="420" y="312" fill="#047857">是钝角</text></g>
 <g id="life" class="st"><text class="t2" x="420" y="350">看钟面：隔 3 个数是直角，少于 3 个是锐角，多于 3 个（不到 6 个）是钝角</text></g>
</svg>'''
    lines = [
        L(T, "第四关讲解。第一步，九点：分针指十二，时针指九，隔三个数，正好一个直角。", pill(0), cls("#a1"), cls("#e1")),
        L(T, "第二步，分针转一个直角，从十二转到三，走了十五分钟，是八点十五分。", pill(1), cls("#a2"), cls("#e2")),
        L(T, "第三步，八点十五分，时针在八和九之间，分针指三，中间隔了五个多数，比直角大，是钝角。", pill(2), cls("#a3"), cls("#e3")),
        L(T, "看钟面：隔三个数是直角，少于三个是锐角，多于三个、不到六个是钝角。", cls("#life"), pin("看钟面：隔三个数是直角。")),
    ]
    return spage('L3P08', 4, '钟面上的角', body, lines, '分三步讲清钟面上的直角和钝角。')

# ---------- 第 5 关 小区修小路 ----------
A, B, C, D, E = (90, 80), (330, 80), (330, 320), (90, 320), (210, 130)
def pt(p, n, col='#111827'): return f'<g><rect x="{p[0]-16}" y="{p[1]-16}" width="32" height="32" rx="6" fill="#DBEAFE" stroke="#2563EB" stroke-width="3"/><text x="{p[0]}" y="{p[1]+7}" text-anchor="middle" font-size="18" font-weight="900" fill="#1E3A8A">{n}</text></g>'
def ln(p, q, col, w=4, dash=''):
    return f'<line x1="{p[0]}" y1="{p[1]}" x2="{q[0]}" y2="{q[1]}" stroke="{col}" stroke-width="{w}" {"stroke-dasharray=" + chr(34) + dash + chr(34) if dash else ""}/>'

def town(extra=''):
    s = f'<rect x="40" y="40" width="340" height="320" rx="18" fill="#F0FDF4" stroke="#BBF7D0" stroke-width="3"/>' + extra
    s += pt(A, 'A') + pt(B, 'B') + pt(C, 'C') + pt(D, 'D')
    s += f'<g><circle cx="{E[0]}" cy="{E[1]}" r="17" fill="#FEF3C7" stroke="#F59E0B" stroke-width="3"/><text x="{E[0]}" y="{E[1]+6}" text-anchor="middle" font-size="16" font-weight="900" fill="#92400E">E</text></g>'
    return s

def q5():
    six = ''.join(ln(p, q, c) for p, q, c in [(A, B, '#16A34A'), (A, C, '#16A34A'), (A, D, '#16A34A'), (B, C, '#2563EB'), (B, D, '#2563EB'), (C, D, '#A16207')])
    four = ''.join(ln(E, q, '#F59E0B', 4, '7 5') for q in (A, B, C, D))
    ov = f'<g id="w1" class="st">{six}</g><g id="w2" class="st">{four}</g><g id="w3" class="st">{ln(A, B, "#94A3B8", 5)}{ln(B, C, "#94A3B8", 5)}{ln(A, C, "#DB2777", 5)}</g>' \
         f'<g id="w4" class="st">{ln(A, C, "#DB2777", 4)}{ln(B, D, "#DB2777", 4)}<polygon class="mk" points="210,200 222,212 210,224 198,212"/></g>'
    prac = f'''<div id="prac"><svg class="full" viewBox="0 0 1000 450">{town(ov)}</svg>
 <div id="frm" class="form" style="left:410px;top:56px;width:570px"></div></div>'''
    js = r"""Form({el:'frm',q:'A、B、C、D 四栋楼在正方形的四个角上，E 是快递站，每条路都是直的。',
 items:[{k:'num',id:'a',label:'① 每两栋楼之间修一条路，一共要修',ans:6,suffix:'条'},
  {k:'num',id:'b',label:'② 快递站 E 再和每栋楼各修一条，现在一共',ans:10,suffix:'条'},
  {k:'tf',id:'c',label:'③ 从 A 到 C，哪样走最近？',opts:['A→B→C','直接 A→C','一样近'],ans:1},
  {k:'tf',id:'d',label:'④ 两条斜路 AC 和 BD 交叉，组成的角是',opts:['锐角','直角','钝角'],ans:1}],
 hints:[{b:'提示 1：①',t:'先定顺序：A 连 B、C、D 三条，B 再连……',show:['w1']},{b:'提示 2：②',t:'E 又连出几条？加上原来的。',show:['w2']},
  {b:'提示 3：③',t:'拐弯走两段，和直直走过去，比一比哪个短。',show:['w3']},{b:'提示 4：④',t:'把正方形纸沿两条对角线对折，看交叉的地方，拿三角尺的直角比一比。',show:['w4']}],
 ok:'通关！下一页看分步讲解。'});"""
    lines = [
        L(T, "最后一关：小区修小路。四栋楼在正方形的四个角上，中间有个快递站，路都是直的。用上数线段、比长短、看直角。请先点暂停，做完再继续。",
          pill(2), cls("#prac"), practice={"prompt": "小区修小路：四个小问", "sec": 90}),
    ]
    return qpage('L3P09', 5, '小区修小路', '<svg class="full" viewBox="0 0 1000 450"></svg>', js, ('form',), prac, lines, '在生活情境里用上有序数线段、线段最短和垂直。')

def q5s():
    P = {'A': A, 'B': B, 'C': C, 'D': D, 'E': E}; cols = {'A': '#16A34A', 'B': '#2563EB', 'C': '#A16207', 'E': '#F59E0B'}
    roads = ''; names = ''; k = 1
    for r, (st_, ends) in enumerate([('A', 'BCD'), ('B', 'CD'), ('C', 'D')]):
        y = 106 + r * 24
        names += f'<text class="t2" x="410" y="{y}" style="fill:{cols[st_]}">从 {st_} 出发：</text>'
        for n, e in enumerate(ends):
            a, b = P[st_], P[e]
            roads += f'<line class="dr" pathLength="1000" data-seq="ra" data-i="{k}" x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{cols[st_]}" stroke-width="4"/>'
            names += f'<text class="t2 nm" data-seq="ra" data-i="{k}" x="{500+n*48}" y="{y}">{st_}{e}</text>'
            if n == len(ends) - 1: names += f'<text class="t1 nm" data-seq="ra" data-i="{k}" x="{500+len(ends)*48+4}" y="{y}" style="font-size:16px;fill:{cols[st_]}">{len(ends)} 条</text>'
            k += 1
    names += f'<text class="t1 nm" data-seq="ra" data-i="{k}" x="700" y="154" fill="#047857" style="font-size:18px">3 + 2 + 1 = 6 条</text>'
    k = 2
    for n, e in enumerate('ABCD'):
        b = P[e]
        roads += f'<line class="dr" pathLength="1000" data-seq="rb" data-i="{k}" x1="{E[0]}" y1="{E[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{cols["E"]}" stroke-width="4"/>'
        names += f'<text class="t2 nm" data-seq="rb" data-i="{k}" x="{500+n*48}" y="214">E{e}</text>'
        k += 1
    names += f'<text class="t1 nm" data-seq="rb" data-i="{k-1}" x="696" y="214" style="font-size:16px;fill:#B45309">4 条</text><text class="t1 nm" data-seq="rb" data-i="{k}" x="760" y="214" fill="#047857" style="font-size:18px">6 + 4 = 10 条</text>'
    ex = roads + f'<g id="b3" class="st">{ln(A, B, "#94A3B8", 7)}{ln(B, C, "#94A3B8", 7)}{ln(A, C, "#DB2777", 7)}</g><g id="b4" class="st">{ln(A, C, "#DB2777", 5)}{ln(B, D, "#DB2777", 5)}<polygon class="mk" points="210,186 224,200 210,214 196,200"/></g>'
    body = f"""<svg class="full" viewBox="0 0 1000 450">{town(ex)}
 <g id="e1" class="st"><text class="t1" x="410" y="78" style="font-size:17px">① 先定顺序：一栋楼一栋楼地连，写下每条路的名字</text></g>
 <g id="e2" class="st"><text class="t1" x="410" y="188" style="font-size:17px">② 快递站 E 再和每栋楼各连一条</text><text class="t2" x="410" y="214" style="fill:#B45309">从 E 出发：</text></g>
 {names}
 <g id="e3" class="st"><text class="t1" x="410" y="252" style="font-size:17px">③ A 到 C：走线段 <tspan fill="#DB2777">AC</tspan> 最近</text><text class="t2" x="410" y="276">A→B→C 要走 AB、BC 两段，拐了弯，绕远了</text></g>
 <g id="e4" class="st"><text class="t1" x="410" y="312" style="font-size:17px">④ <tspan fill="#DB2777">AC 和 BD</tspan> 交叉：组成直角</text><text class="t2" x="410" y="336">把正方形纸对折，交叉处的角能完全重合</text></g>
 <g id="life" class="st"><text class="t2" x="410" y="368" style="fill:#6D28D9">生活里：手电筒的光、尺子量的一段、门开多大、钟面两针、书架隔板</text></g>
</svg>"""
    lines = [
        L(T, "最后一关讲解。第一步，数路也要先定顺序，一栋楼一栋楼地连，把每条路的名字写下来。", pill(0), cls("#e1")),
        L(T, "从A出发：AB、AC、AD，三条。从B出发：BC、BD，两条。从C出发：CD，一条。三加二加一，一共六条。", w(seq="ra", ms=1600)),
        L(T, "第二步，快递站E再和每栋楼各连一条：EA、EB、EC、ED，四条。六加四，一共十条。", cls("#e2"), w(seq="rb", ms=1300)),
        L(T, "第三步，从A到C，走线段AC最近。先到B再到C，要走AB、BC两段，拐了弯，绕远了。", pill(1), cls("#e3"), cls("#b3")),
        L(T, "第四步，AC和BD交叉，把正方形纸对折，交叉处的角能完全重合，组成的是直角。", cls("#b3", "gone"), cls("#e4"), cls("#b4")),
        L(T, "五关都闯过了。生活里到处是线和角：手电筒的光、尺子量的一段、门开多大、钟面两针、书架隔板。生活里遇到线和角，先认清是什么，再用标准去比。",
          pill(2), cls("#life"), pin("生活里遇到线和角，先认清是什么，再用标准去比。")),
    ]
    return spage('L3P10', 5, '小区修小路', body, lines, '用动画按顺序连出每条路并写出名字，分步讲清四个小问，回到生活。', ('数路', '比长短·看直角', '生活里'))

PAGES = [q1(), q1s(), q2(), q2s(), q3(), q3s(), q4(), q4s(), q5(), q5s()]
