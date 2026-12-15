# 第 2 课「角：看张口，拿直角比，垂直才出直角」
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
from correction_lib import *
import math

def P(x, y): return f'{x:.1f},{y:.1f}'

def ang_pic(cx, cy, a1, a2, L=170, ov_id=None, label=''):
    """顶点 (cx,cy)，一条边水平向右，第二条边逆时针转 a1+a2 度，中间虚线分成两块"""
    r1 = math.radians(a1); r2 = math.radians(a1 + a2)
    e1 = (cx + L, cy); m = (cx + L * math.cos(r1), cy - L * math.sin(r1)); e2 = (cx + L * math.cos(r2), cy - L * math.sin(r2))
    s = f'<path d="M{P(cx+34,cy)} A34,34 0 0 0 {P(cx+34*math.cos(r1),cy-34*math.sin(r1))} L{P(cx,cy)} Z" fill="#FDE68A" opacity=".8"/>'
    s += f'<path d="M{P(cx+34*math.cos(r1),cy-34*math.sin(r1))} A34,34 0 0 0 {P(cx+34*math.cos(r2),cy-34*math.sin(r2))} L{P(cx,cy)} Z" fill="#BFDBFE" opacity=".8"/>'
    s += f'<line x1="{cx}" y1="{cy}" x2="{P(*e1).split(",")[0]}" y2="{cy}" class="ln"/><line x1="{cx}" y1="{cy}" x2="{m[0]:.1f}" y2="{m[1]:.1f}" stroke="#64748B" stroke-width="3" stroke-dasharray="7 6"/>'
    s += f'<line x1="{cx}" y1="{cy}" x2="{e2[0]:.1f}" y2="{e2[1]:.1f}" class="ln"/><circle cx="{cx}" cy="{cy}" r="6" fill="#111827"/>'
    s += f'<text class="lab" x="{cx+40*math.cos(r1/2)+4:.0f}" y="{cy-40*math.sin(r1/2)+5:.0f}" fill="#92400E">{a1}°</text>'
    s += f'<text class="lab" x="{cx+52*math.cos((r1+r2)/2)-6:.0f}" y="{cy-52*math.sin((r1+r2)/2)+5:.0f}" fill="#1D4ED8">{a2}°</text>'
    if ov_id:
        s += f'<g id="{ov_id}" class="st"><line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy-L-10}" stroke="#DB2777" stroke-width="4" stroke-dasharray="9 6"/><polygon class="mk" points="{cx},{cy} {cx+16},{cy} {cx+16},{cy-16} {cx},{cy-16}" fill-opacity=".5"/>{label}</g>'
    return s

def tri_ruler(vx, vy, w, h, color, cid=''):
    return (f'<g {cid}><polygon points="{vx},{vy} {vx},{vy-h} {vx+w},{vy}" fill="{color}" fill-opacity=".35" stroke="{color}" stroke-width="4" stroke-linejoin="round"/>'
            f'<polygon class="mk" points="{vx},{vy} {vx+18},{vy} {vx+18},{vy-18} {vx},{vy-18}"/></g>')

def p01():
    body = f'''
<div id="titleCard" class="fx" style="position:absolute;left:150px;top:100px;width:700px;height:230px;border-radius:28px;background:#EFF6FF;border:3px solid #2563EB;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px">
  <svg width="120" height="80" viewBox="0 0 120 80"><path d="M14,70 L110,70 M14,70 L14,6" stroke="#1E293B" stroke-width="6" fill="none" stroke-linecap="round"/><polygon class="mk" points="14,70 32,70 32,52 14,52"/></svg>
  <div style="font-size:38px;font-weight:900;color:#1E3A8A">角：看张口，拿直角比，垂直才出直角</div>
  <div style="font-size:18px;font-weight:800;color:#475569">线和角改错课 · 第二部分</div></div>
<svg class="full" viewBox="0 0 1000 450">
 <g id="g1" class="st">
  <rect x="30" y="66" width="450" height="150" rx="16" fill="#FFFBEB" stroke="#F59E0B" stroke-width="3"/>
  <text class="t1" x="50" y="102">72 页 二.4　所有的直角都相等。（　）</text><text class="t1" x="50" y="150" fill="#7C3AED">小宇判：×</text><text x="170" y="152" font-size="28" fill="#EF4444" font-weight="900">✗</text>
  <text class="t2" x="50" y="192" style="fill:#B91C1C">他觉得大三角尺的直角更大</text>
  <rect x="510" y="66" width="460" height="150" rx="16" fill="#FFFBEB" stroke="#F59E0B" stroke-width="3"/>
  <text class="t1" x="530" y="102">72 页 二.1　两个角一定能拼成一个钝角。（　）</text><text class="t1" x="530" y="150" fill="#7C3AED">小宇判：√</text><text x="650" y="152" font-size="28" fill="#EF4444" font-weight="900">✗</text>
  <text class="t2" x="530" y="192" style="fill:#B91C1C">他觉得拼起来就一定变大很多</text>
  <rect x="30" y="232" width="940" height="56" rx="14" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="2"/>
  <text class="t2" x="50" y="267">同类：72 页 一.4 折扇合拢中间的角，先写锐角，后来改成直角（凭眼睛估，没拿直角比）</text>
 </g>
 <g id="g2" class="st">
  {tri_ruler(120, 330, 300, 230, '#2563EB')}
  <g id="small" style="transition:transform 1.4s ease;transform:translate(500px,0)">{tri_ruler(120, 330, 130, 100, '#F59E0B')}</g>
  <text class="t2" x="120" y="368">大三角尺</text><g id="smallT" class="st"><text class="t2" x="620" y="368">小三角尺</text></g>
  <g id="fitT" class="st"><text class="t1" x="150" y="80" fill="#047857">两个直角正好重合：一样大</text></g>
 </g>
 <g id="g3" class="st">
  <rect x="520" y="70" width="450" height="300" rx="16" fill="#EFF6FF" stroke="#2563EB" stroke-width="3"/>
  <path d="M570,320 L700,320 M570,320 L660,230" stroke="#1E293B" stroke-width="5" stroke-linecap="round" fill="none"/>
  <g id="longer" class="st"><path d="M700,320 L940,320 M660,230 L800,90" stroke="#1E293B" stroke-width="5" stroke-linecap="round" stroke-dasharray="10 7" fill="none"/></g>
  <path d="M610,320 A40,40 0 0 0 598.3,291.7" fill="none" stroke="#DB2777" stroke-width="4"/>
  <text class="t1" x="545" y="110">边画长了，张口一点没变</text><text class="t1" x="545" y="140" fill="#1D4ED8">角的大小只看张口</text>
 </g>
</svg>'''
    lines = [
        L(T, "第二部分讲角：看张口，拿直角比，垂直才出直角。", cls("#titleCard")),
        L(T, "先看两道判断题。所有的直角都相等，小宇判了错；两个角一定能拼成钝角，他判了对。两道都错了。", cls("#titleCard", "gone"), cls("#g1")),
        L(T, "大三角尺的直角和小三角尺的直角，哪个大？先想一想。", pauseAfter="大三角尺的直角和小三角尺的直角，哪个大？"),
        L(S, "大三角尺的直角大，它的边长。", pill(0), cls("#g1", "gone"), cls("#g2"), cls("#smallT")),
        L(T, "我们把小三角尺的直角叠到大三角尺的直角上，两个直角正好重合，一样大。", cls("#small", "fit"), cls("#smallT", "gone"), cls("#fitT")),
        L(T, "把角的两条边画长，张口一点也没变。角的大小只看张口，和边的长短没关系。", pill(1), cls("#g3"), cls("#longer")),
    ]
    css = '#small.fit{transform:translate(0,0)!important}'
    return dict(id='L2P01', title='发现问题：角的大小', obj='发现自己把边的长短当成角的大小；知道角的大小只看张口。',
                html=page('L2P01', '第二部分', '', '角：看张口，拿直角比，垂直才出直角', body, pills=('叠一叠', '画长边'), extra_css=css), lines=lines)

def p02():
    body = f'''
<svg class="full" viewBox="0 0 1000 450">
 <g id="c1" class="st"><rect x="30" y="66" width="450" height="110" rx="16" fill="#ECFDF5" stroke="#10B981" stroke-width="3"/>
  <text class="t1" x="50" y="102">所有的直角都相等。（ √ ）</text><text class="t2" x="50" y="140">叠在一起正好重合</text><text x="430" y="110" font-size="30" fill="#047857" font-weight="900">✓</text></g>
 <g id="c2" class="st"><rect x="510" y="66" width="460" height="110" rx="16" fill="#ECFDF5" stroke="#10B981" stroke-width="3"/>
  <text class="t1" x="530" y="102">两个角一定能拼成一个钝角。（ × ）</text><text class="t2" x="530" y="140">两个小锐角拼起来，可能还是锐角</text><text x="920" y="110" font-size="30" fill="#047857" font-weight="900">✓</text></g>
 <g id="demo" class="st">{ang_pic(560, 400, 30, 15, 190, 'dov', '<text class="lab" x="574" y="214" fill="#BE185D">直角在这里</text>')}
  <text class="t1" x="780" y="300" fill="#0369A1">拼起来还没到直角</text><text class="t1" x="780" y="330" fill="#0369A1">还是锐角</text></g>
 <g id="fan" class="st"><text class="t2" x="40" y="230">折扇那题也一样：</text><text class="t2" x="40" y="258">别凭眼睛估，拿直角比一比</text></g>
</svg>'''
    pics = ang_pic(110, 120, 30, 60, 85, 'ov1') + ang_pic(110, 230, 30, 45, 85, 'ov2') + ang_pic(110, 335, 45, 60, 85, 'ov3')
    pics += ''.join(f'<text class="t1" x="20" y="{y}">图 {n}</text>' for y, n in ((113, '①'), (223, '②'), (328, '③')))
    prac = f'''<div id="prac"><svg class="full" viewBox="0 0 1000 450">{pics}</svg><div id="frm" class="form" style="left:330px;top:62px;width:640px"></div></div>'''
    js = r"""Form({el:'frm',q:'新题：用一副三角尺上的两个角拼成一个角，拼出来的是什么角？',
 items:[{k:'tf',id:'a',label:'图①',opts:['锐角','直角','钝角'],ans:1},{k:'tf',id:'b',label:'图②',opts:['锐角','直角','钝角'],ans:0},{k:'tf',id:'c',label:'图③',opts:['锐角','直角','钝角'],ans:2}],
 hints:[{b:'提示：叠上直角比一比',t:'粉色虚线是直角的另一条边。正好重合是直角，没到是锐角，超过了是钝角。',show:['ov1','ov2','ov3']}],
 ok:'全对！下一页看讲解。'});"""
    lines = [
        L(T, "回到错题，改正。所有的直角都相等，对，叠在一起正好重合。", pill(0), cls("#c1")),
        L(T, "两个角一定能拼成钝角，错。两个小锐角拼起来，还没到直角，还是锐角。", cls("#c2"), cls("#demo"), cls("#dov")),
        L(T, "折扇那题也一样，别凭眼睛估，拿直角比一比。", cls("#fan")),
        L(T, "新题：用三角尺上的两个角拼成一个角，是什么角？请先点暂停，做完再继续。", pill(1), cls("#prac"),
          practice={"prompt": "三个拼角：锐角、直角还是钝角？", "sec": 20}),
    ]
    return dict(id='L2P02', title='改错：两道判断题＋新题', obj='改对两道判断；用直角去比，判断拼出来的角。',
                html=page('L2P02', '改错', 'fix', '改正两道判断题', body, js, ('form',), ('改错', '新题'), prac), lines=lines)

def p03():
    body = f'''
<svg class="full" viewBox="0 0 1000 450">
 {ang_pic(90, 230, 30, 60, 160, 'o1')}{ang_pic(410, 230, 30, 45, 160, 'o2')}{ang_pic(730, 230, 45, 60, 160, 'o3')}
 <g id="e1" class="st"><text class="t1" x="70" y="275" fill="#047857">正好重合：直角</text></g>
 <g id="e2" class="st"><text class="t1" x="390" y="275" fill="#0369A1">没到直角：锐角</text></g>
 <g id="e3" class="st"><text class="t1" x="690" y="275" fill="#B45309">超过直角：钝角</text></g>
 <g id="life" class="st"><g transform="translate(60,300)"><rect x="0" y="0" width="16" height="70" fill="#94A3B8"/><polygon points="16,0 60,14 60,84 16,70" fill="#FCD34D" stroke="#B45309" stroke-width="2"/></g>
  <text class="t2" x="140" y="340">门开一条缝是锐角，开到和墙垂直是直角，再开大是钝角</text></g>
</svg>'''
    lines = [
        L(T, "讲解。图一，三十度和六十度拼起来，和直角正好重合，是直角。", pill(0), cls("#o1"), cls("#e1")),
        L(T, "图二，三十度和四十五度拼起来，还没到直角，是锐角。", cls("#o2"), cls("#e2")),
        L(T, "图三，四十五度和六十度拼起来，超过了直角，是钝角。", cls("#o3"), cls("#e3")),
        L(T, "小结：比角的大小，只看张口，拿直角去比。", pill(1), pin("比角的大小，只看张口，拿直角去比。")),
        L(T, "生活里，门开一条缝是锐角，开到和墙垂直是直角，再开大就是钝角。", cls("#life")),
    ]
    return dict(id='L2P03', title='讲解新题＋小结：角的大小', obj='看懂三个拼角；记住拿直角去比。',
                html=page('L2P03', '讲解', 'sum', '新题讲解：拿直角比', body, pills=('讲解', '小结')), lines=lines)

# ---- U5 数直角 ----
def shift(poly, segs, dx, dy, k=1.0):
    f = lambda p: (round(p[0] * k + dx, 1), round(p[1] * k + dy, 1))
    return [f(p) for p in poly], [(f(a), f(b)) for a, b in segs]

E11 = ([(0, 0), (0, 130), (170, 130)], [])
E12 = ([(0, 0), (120, 0), (170, 50), (170, 130), (0, 130)], [])
E13 = ([(80, 130), (330, 130), (420, 220), (330, 310), (80, 310)], [((260, 130), (260, 310))])
E16 = ([(80, 120), (0, 0), (-60, 120)], [((0, 0), (0, 120))])
E17 = ([(0, 0), (110, 0), (170, 120), (0, 120)], [((55, 0), (55, 120))])
NEW = ([(70, 60), (470, 60), (560, 150), (560, 300), (70, 300)], [((250, 60), (250, 300)), ((70, 180), (250, 180)), ((400, 60), (360, 300))])

def fig_block(fig, dx, dy, k, gid, marks_only=None):
    poly, segs = shift(*fig, dx, dy, k); angs = angles_of(poly, segs)
    s = fig_svg(poly, segs, 3.5)
    s += f'<g id="{gid}a" class="st">{arcs_svg(angs, 18, "#F59E0B")}</g><g id="{gid}m" class="st">{marks_svg(angs, ("R",), 14)}</g>'
    return s, count(angs)

def p04():
    b11, c11 = fig_block(E11, 60, 110, 1, 'f11'); b12, c12 = fig_block(E12, 380, 110, 1, 'f12'); b13, c13 = fig_block(E13, 650, 60, .62, 'f13')
    assert (c11['R'], c12['R'], c13['R']) == (1, 3, 7), (c11, c12, c13)
    tot = lambda c: c['R'] + c['A'] + c['O']
    assert (tot(c11), tot(c12), tot(c13)) == (3, 5, 9)
    body = f'''
<svg class="full" viewBox="0 0 1000 450">
 <text class="t2" x="40" y="80">72 页 三.1　下面各图中有几个直角？</text>
 {b11}{b12}{b13}
 <text class="t1" x="60" y="290" fill="#7C3AED">小宇：3 个 <tspan fill="#EF4444">✗</tspan></text><text class="t1" x="380" y="290" fill="#7C3AED">小宇：5 个 <tspan fill="#EF4444">✗</tspan></text><text class="t1" x="680" y="290" fill="#7C3AED">小宇：9 个 <tspan fill="#EF4444">✗</tspan></text>
 <g id="same" class="st"><rect x="40" y="306" width="920" height="40" rx="12" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="2"/>
  <text class="t2" x="56" y="332">73 页还有两图也一样：三角形加一条高写了 7 个，直角梯形加一条竖线写了 8 个</text></g>
 <g id="all" class="st"><text class="t1" x="60" y="380" fill="#B91C1C">3、5、9：小宇数的是图里全部的角，不是直角</text></g>
</svg>'''
    def stepfig(dx):
        poly, segs = shift(*E12, dx, 205, 1.15); return poly, angles_of(poly, segs)
    (q1, a1), (q2, a2), (q3, a3) = stepfig(95), stepfig(410), stepfig(725)
    bl = q2[4]; ob = q2[2]
    pic1 = fig_svg(q1, [], 4) + arcs_svg(a1, 20, '#F59E0B') + f'<text class="t2" x="{q1[0][0]}" y="388">5 个角都标上了</text>'
    pic2 = (fig_svg(q2, [], 4) + tri_ruler(bl[0], bl[1], 78, 60, '#F59E0B') + f'<text class="lab" x="{bl[0]+84}" y="{bl[1]-16}" fill="#047857">正好重合 ✓</text>'
            + f'<polygon points="{ob[0]},{ob[1]} {ob[0]-62},{ob[1]} {ob[0]},{ob[1]+48}" fill="#94A3B8" fill-opacity=".45" stroke="#64748B" stroke-width="3" stroke-linejoin="round"/>'
            + f'<text class="lab" x="{ob[0]+26}" y="{ob[1]+14}" fill="#B91C1C">对不上 ✗</text>' + f'<text class="t2" x="{q2[0][0]}" y="388">一个角一个角地比</text>')
    pic3 = fig_svg(q3, [], 4) + marks_svg(a3, None, 22, labels=True) + f'<text class="t1" x="{q3[0][0]}" y="388" fill="#BE185D">直角 3 个<tspan fill="#92400E">　钝角 2 个不数</tspan></text>'
    prac = f'''<div id="steps" class="fx" style="position:absolute;left:0;top:0;width:1000px;height:450px;background:#fff;z-index:4">
 <div id="sc1" class="card fx" style="left:40px;top:62px;width:290px;height:100px"><b>① 先标出所有的角</b><p>每个拐角、每个丁字口，都画上小弧线</p></div>
 <div id="sc2" class="card orange fx" style="left:355px;top:62px;width:290px;height:100px"><b>② 拿直角去比</b><p>三角尺的直角对上去，正好重合才是直角</p></div>
 <div id="sc3" class="card green fx" style="left:670px;top:62px;width:290px;height:100px"><b>③ 只数直角</b><p>直角画上小方块再数，锐角、钝角不算</p></div>
 <svg class="full" viewBox="0 0 1000 450"><g id="sp1" class="st">{pic1}</g><g id="sp2" class="st">{pic2}</g><g id="sp3" class="st">{pic3}</g></svg></div>'''
    lines = [
        L(T, "第二个问题：数直角。七十二页这三个图问有几个直角，小宇写了三个、五个、九个，都错了。", pill(0)),
        L(T, "七十三页还有两个图，也是一样的错。", cls("#same")),
        L(T, "三、五、九，这些数有什么共同点？先想一想。", pauseAfter="三、五、九，这些数有什么共同点？"),
        L(T, "把每个角都画上小弧线，数一数：三个、五个、九个。小宇数的是全部的角，不是直角。", cls("#f11a"), cls("#f12a"), cls("#f13a"), cls("#all")),
        L(T, "数直角分三步。第一步，先标出所有的角，每个拐角都画上小弧线。", pill(1), cls("#steps"), cls("#sc1"), cls("#sp1")),
        L(T, "第二步，拿三角尺的直角去比，正好重合才是直角，对不上的不是。", cls("#sc2"), cls("#sp2")),
        L(T, "第三步，只数直角。这个图有三个直角，另外两个是钝角，不数。", cls("#sc3"), cls("#sp3")),
    ]
    return dict(id='L2P04', title='发现问题：数直角', obj='发现自己把全部的角都数进去了；学会数直角三步。',
                html=page('L2P04', '发现问题', 'fix', '72–73 页数直角：数成了全部的角', body, prac=prac, pills=('错题', '三步')), lines=lines)

def p05():
    b11, _ = fig_block(E11, 40, 90, .75, 'g11'); b12, _ = fig_block(E12, 40, 240, .75, 'g12')
    poly, segs = E13; poly, segs = shift(poly, segs, 220, -50, 1)
    angs = angles_of(poly, segs)
    big = fig_svg(poly, segs, 4) + f'<g id="ba" class="st">{arcs_svg(angs, 22)}</g><g id="bm" class="st">{marks_svg(angs, ("R",), 16)}</g><g id="bo" class="st">{marks_svg([a for a in angs if a["t"]!="R"], None, 26)}</g>'
    body = f'''
<svg class="full" viewBox="0 0 1000 450">
 {b11}{b12}<text class="t1" x="40" y="80">改正：</text>
 <g id="r11" class="st"><text class="t1" x="180" y="170" fill="#047857">1 个</text></g><g id="r12" class="st"><text class="t1" x="180" y="320" fill="#047857">3 个</text></g>
 {big}
 <g id="r13" class="st"><text class="t1" x="680" y="200" fill="#047857">9 个角里</text><text class="t1" x="680" y="232" fill="#047857">直角 7 个</text><text class="t2" x="680" y="264">2 个钝角不数</text></g>
</svg>'''
    angs_new = angles_of(*NEW)
    assert count(angs_new) == {'R': 11, 'A': 2, 'O': 4}
    prac = f'''<div id="prac"><svg id="psvg" class="full" viewBox="0 0 1000 450">{fig_svg(*NEW, 5)}<g id="parcs"></g><g id="pmarks"></g><g id="phits"></g>
 <text class="t1" x="620" y="110">新题：图中有几个直角？</text><text class="t2" x="620" y="142">把直角一个一个点出来</text>
 <text class="t1" x="620" y="188">直角 <tspan id="pnum" fill="#DB2777">0</tspan> 个</text>
 <text class="t1" x="620" y="218" fill="#0369A1">锐角 <tspan id="pnA">0</tspan> 个（蓝色，不数）</text><text class="t1" x="620" y="248" fill="#B45309">钝角 <tspan id="pnO">0</tspan> 个（黄色，不数）</text></svg>
 <div id="pmsg" style="position:absolute;left:620px;top:264px;width:380px;font-size:17px;font-weight:800;line-height:1.5"></div></div>'''
    js = 'Tap({arcs:"parcs",marks:"pmarks",hits:"phits",num:"pnum",numA:"pnA",numO:"pnO",msg:"pmsg",tip:"灰色小弧线是图里所有的角。一个一个点：是直角就画上小方块，不是直角会涂上颜色。",ok:"11 个直角全找到了！其余的也涂出来了：锐角 2 个，钝角 4 个。",angles:' + json.dumps(angs_new) + '});'
    lines = [
        L(T, "回到错题，改正。直角三角形只有一个直角；长方形切掉一个角，剩三个直角。", pill(0), cls("#g11a"), cls("#g11m"), cls("#r11"), cls("#g12a"), cls("#g12m"), cls("#r12")),
        L(T, "第三个图难一点。第一步，标出所有的角，一共九个。", cls("#ba")),
        L(T, "第二步拿直角比，第三步只数直角：两个拐角、两个丁字口各两个，还有右边这个尖角量下来也正好是直角，一共七个。", cls("#bm"), cls("#bo"), cls("#r13")),
        L(T, "新题：这个图有几个直角？把直角一个一个点出来。请先点暂停，做完再继续。", pill(1), cls("#prac"),
          practice={"prompt": "点出图中所有的直角", "sec": 30}),
    ]
    return dict(id='L2P05', title='改错：数直角＋新题', obj='用三步改对数直角；在更复杂的图里点出所有直角。',
                html=page('L2P05', '改错', 'fix', '改正：三步数直角', body, js, ('tap',), ('改错', '新题'), prac), lines=lines)

def p06():
    poly, segs = NEW; angs = angles_of(poly, segs)
    corners = [a for a in angs if tuple(a['p']) in [tuple(map(float, p)) for p in poly] and a['t'] == 'R']
    tees = [a for a in angs if a['t'] == 'R' and a not in corners]
    slant = [a for a in angs if a['p'] in ([400.0, 60.0], [360.0, 300.0])]
    others = [a for a in angs if a['t'] != 'R' and a not in slant]
    assert len(corners) == 3 and len(tees) == 8 and len(slant) == 4, (len(corners), len(tees), len(slant))
    body = f'''
<svg class="full" viewBox="0 0 1000 450">{fig_svg(poly, segs, 5)}
 <g id="m1" class="st">{marks_svg(corners, None)}</g><g id="m2" class="st">{marks_svg(tees, None)}</g><g id="m3" class="st">{marks_svg(slant, None, 26)}{marks_svg(others, None, 26)}</g>
 <g id="e1" class="st"><text class="t1" x="610" y="100">3 个拐角：3 个直角</text></g>
 <g id="e2" class="st"><text class="t1" x="610" y="140">4 个丁字口：每个 2 个直角</text><text class="t1" x="610" y="172">3 + 4 × 2 = 11 个</text></g>
 <g id="e3" class="st"><text class="t1" x="610" y="212"><tspan fill="#0369A1">锐角 2 个（蓝）</tspan>　<tspan fill="#B45309">钝角 4 个（黄）</tspan></text><text class="t2" x="610" y="238">斜线没和边垂直：分出 2 个锐角、2 个钝角</text><text class="t2" x="610" y="262">右上两个拐角也是钝角，都不数</text></g>
 <g id="life" class="st"><g transform="translate(620,284)"><rect width="110" height="90" fill="#E0F2FE" stroke="#0369A1" stroke-width="4"/><path d="M55,0V90M0,45H110" stroke="#0369A1" stroke-width="4"/></g>
  <text class="t2" x="745" y="322">窗户格子：一个十字口</text><text class="t2" x="745" y="348">就有 4 个直角</text></g>
</svg>'''
    lines = [
        L(T, "讲解。先看拐角：左上、左下、右下三个拐角是直角。", pill(0), cls("#m1"), cls("#e1")),
        L(T, "再看丁字口：四个丁字口，每个都有两个直角。三加四乘二，一共十一个。", cls("#m2"), cls("#e2")),
        L(T, "斜着的那条线没有和边垂直，分出来的是锐角和钝角。图里一共两个锐角、四个钝角，都不数。", cls("#m3"), cls("#e3")),
        L(T, "小结：先标出所有的角，再拿直角比，只数直角。", pill(1), pin("先标出所有的角，再拿直角比，只数直角。")),
        L(T, "生活里，窗户的格子，一个十字口就有四个直角。", cls("#life")),
    ]
    return dict(id='L2P06', title='讲解新题＋小结：数直角', obj='看懂 11 个直角怎么来；记住三步数直角。',
                html=page('L2P06', '讲解', 'sum', '新题讲解：11 个直角', body, pills=('讲解', '小结')), lines=lines)

# ---- U6 垂直才出直角 ----
PG = [(230, 70), (650, 70), (570, 290), (150, 290)]
def pg_small(dx, dy, k, inner):
    poly = [(x * k + dx, y * k + dy) for x, y in PG]
    s = f'<polygon class="pg" points="{" ".join(f"{x:.0f},{y:.0f}" for x, y in poly)}"/>'
    return s + inner

def kidfig(dx, dy, k, lines, gid):
    Tf = lambda q: (round(q[0] * k + dx, 1), round(q[1] * k + dy, 1))
    poly = [Tf(q) for q in PG]; segs = [(Tf(a), Tf(b)) for a, b in lines]
    angs = [a for a in angles_of(poly, segs) if not any(abs(a['p'][0] - v[0]) < 1 and abs(a['p'][1] - v[1]) < 1 for v in poly)]
    assert angs and all(a['t'] != 'R' for a in angs)
    out = f'<polygon class="pg" points="{" ".join(f"{x},{y}" for x, y in poly)}"/>' + ''.join(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" class="kid"/>' for a, b in segs)
    return out + f'<g id="{gid}" class="st">{marks_svg(angs, None, 19, labels=True)}</g>'

def p07():
    kid1 = kidfig(-48, 50, .72, [((330, 70), (290, 290)), ((500, 70), (560, 290))], 'ka1')
    kid2 = kidfig(432, 50, .72, [((330, 70), (250, 290)), ((480, 70), (560, 290))], 'ka2')
    body = f'''
<svg class="full" viewBox="0 0 1000 450">
 <g id="g1" class="st">
  <text class="t2" x="40" y="80">73 页 四　在图中加一条线段，使它有 3 个直角 / 4 个直角</text>
  {kid1}{kid2}<text class="t1" x="60" y="292" fill="#7C3AED">要 3 个直角：小宇画了两条斜线 <tspan fill="#EF4444">✗</tspan></text><text class="t1" x="540" y="292" fill="#7C3AED">要 4 个：也画了两条斜线 <tspan fill="#EF4444">✗</tspan></text>
  <g id="kcap" class="st"><text class="t1" x="60" y="326">线旁边的角：<tspan fill="#0369A1">蓝色是锐角</tspan>，<tspan fill="#B45309">黄色是钝角</tspan>，一个直角也没有</text></g>
  <text class="t2" x="60" y="358" style="fill:#B91C1C">两处错：题目只让加一条；线没有垂直，分出来的角不是直角</text>
 </g>
 <g id="g2" class="st">
  <g transform="translate(60,80)"><path d="M0,0 H120 M0,0 V100" class="ln"/><polygon class="mk" points="0,0 16,0 16,16 0,16"/><text class="t1" x="0" y="140">拐角：1 个</text></g>
  <g transform="translate(300,80)"><path d="M0,100 H160 M80,100 V0" class="ln"/><polygon class="mk" points="80,100 64,100 64,84 80,84"/><polygon class="mk" points="80,100 96,100 96,84 80,84"/><text class="t1" x="20" y="140">丁字：2 个</text></g>
  <g transform="translate(580,80)"><path d="M0,50 H160 M80,0 V100" class="ln"/><polygon class="mk" points="80,50 64,50 64,34 80,34"/><polygon class="mk" points="80,50 96,50 96,34 80,34"/><polygon class="mk" points="80,50 64,50 64,66 80,66"/><polygon class="mk" points="80,50 96,50 96,66 80,66"/><text class="t1" x="20" y="140">十字：4 个</text></g>
  <g id="slant" class="st"><g transform="translate(300,260)"><path d="M0,100 H200 M100,100 L150,0" class="ln"/>
   <path d="M100,100 L130,100 A30,30 0 0 0 113.4,73.2 Z" class="acute"/><path d="M100,100 L113.4,73.2 A30,30 0 0 0 70,100 Z" class="obtuse"/>
   <text class="lab" x="140" y="90" fill="#0369A1">锐角</text><text class="lab" x="30" y="86" fill="#92400E">钝角</text></g>
   <text class="t1" x="560" y="330">线歪了：分出一个锐角、一个钝角</text><text class="t1" x="560" y="362" fill="#B91C1C">线不垂直，分出来的就不是直角</text></g>
 </g>
</svg>'''
    lines = [
        L(T, "第三个问题：直角从哪里来。七十三页要加一条线段，得到三个直角、四个直角，小宇都画了两条斜线。", pill(0), cls("#g1")),
        L(T, "把他画的线旁边的角都标出来：蓝色是锐角，黄色是钝角，一个直角也没有。", cls("#ka1"), cls("#ka2"), cls("#kcap")),
        L(T, "怎样画，才能分出直角？先想一想。", pauseAfter="怎样画，才能分出直角？"),
        L(T, "两条线垂直才出直角：拐角处一个，丁字口两个，十字口四个。", pill(1), cls("#g1", "gone"), cls("#g2")),
        L(T, "线画歪了，分出来的是一个锐角、一个钝角。线不垂直，分出来的就不是直角。", pill(2), cls("#slant")),
    ]
    return dict(id='L2P07', title='发现问题：加一条线段', obj='发现线不垂直是错因；知道拐角 1、丁字 2、十字 4。',
                html=page('L2P07', '发现问题', 'fix', '73 页加一条线段：线不垂直', body, pills=('错题', '垂直才出直角', '歪了会怎样')), lines=lines)

TRAP = [[200, 70], [560, 70], [720, 300], [200, 300]]

def p08():
    k = .55
    f1 = pg_small(20, 60, k, '<g id="fix1" class="st"><line x1="146.5" y1="98.5" x2="146.5" y2="219.5" stroke="#DB2777" stroke-width="5"/><polygon class="mk" points="146.5,98.5 160,98.5 160,112 146.5,112"/><polygon class="mk" points="146.5,219.5 133,219.5 133,206 146.5,206"/><polygon class="mk" points="146.5,219.5 160,219.5 160,206 146.5,206"/><text class="t1" x="120" y="262" fill="#047857">从左上角垂直画下来：3 个</text></g>')
    f2 = pg_small(500, 60, k, '<g id="fix2" class="st"><line x1="720" y1="98.5" x2="720" y2="219.5" stroke="#DB2777" stroke-width="5"/><polygon class="mk" points="720,98.5 706.5,98.5 706.5,112 720,112"/><polygon class="mk" points="720,98.5 733.5,98.5 733.5,112 720,112"/><polygon class="mk" points="720,219.5 706.5,219.5 706.5,206 720,206"/><polygon class="mk" points="720,219.5 733.5,219.5 733.5,206 720,206"/><text class="t1" x="600" y="262" fill="#047857">上下两边中间画一条：4 个</text></g>')
    body = f'<svg class="full" viewBox="0 0 1000 450"><text class="t2" x="40" y="80">改正（只加一条，而且要垂直）：</text>{f1}{f2}</svg>'
    tp = ' '.join(f'{x},{y}' for x, y in TRAP)
    prac = f'''<div id="prac"><svg id="dsvg" class="full" viewBox="0 0 1000 450">
 <polygon class="pg" points="{tp}" style="stroke-width:5"/><polygon class="mk" points="200,70 218,70 218,88 200,88"/><polygon class="mk" points="200,300 218,300 218,282 200,282"/>
 <g id="dfans"></g><line id="dghost" stroke="#16A34A" stroke-width="4" stroke-dasharray="10 7" opacity="0"/><line id="dseg" stroke="#7C3AED" stroke-width="6" stroke-linecap="round"/><g id="dmarks"></g><g id="ddots"></g></svg>
 <div style="position:absolute;left:750px;top:62px;width:230px;font-size:17px;font-weight:900;line-height:1.5">新题：这个图形原来有 2 个直角。只加一条线段，让它有 <span style="color:#DB2777">5 个直角</span>。<div style="margin-top:8px">现在：<span id="dnum" style="color:#DB2777;font-size:22px">2</span> 个直角</div>
 <button id="dredo" class="opt" style="margin-top:6px">重画</button><div id="dmsg" style="margin-top:6px;font-size:15px;font-weight:800;line-height:1.5"></div></div></div>'''
    js = 'Draw({svg:"dsvg",V:' + json.dumps(TRAP) + ',base:[0,3],target:5,fans:"dfans",marks:"dmarks",dots:"ddots",ghost:"dghost",seg:"dseg",num:"dnum",msg:"dmsg",redo:"dredo",ok:"对了！5 个直角。",' \
         'say:function(n,bad){if(bad&&n<5)return "线不垂直：分出来的是锐角（蓝）和钝角（黄），不是直角。照着绿色虚线垂直画。";if(n===6)return "6 个直角，多了 1 个。想想从哪个角落出发，正好多出 3 个直角？";return "现在 "+n+" 个直角，还差 "+(5-n)+" 个。";}});'
    lines = [
        L(T, "回到错题，改正。题目只让加一条线段，而且要垂直。", pill(0)),
        L(T, "要三个直角：从左上角垂直画到下边。角落里分出一个直角，下边丁字口两个，一共三个。", cls("#fix1")),
        L(T, "要四个直角：在上下两条边中间垂直画一条，上下两个丁字口，一共四个。", cls("#fix2")),
        L(T, "新题：这个图形原来有两个直角，只加一条线段，让它有五个直角。请先点暂停，做完再继续。", pill(1), cls("#prac"),
          practice={"prompt": "只加一条线段，让它有 5 个直角", "sec": 30}),
    ]
    return dict(id='L2P08', title='改错：加一条线段＋新题', obj='改对两道画线题；在直角梯形里画出 5 个直角。',
                html=page('L2P08', '改错', 'fix', '改正：只加一条，要垂直', body, js, ('draw',), ('改错', '新题'), prac), lines=lines)

def p09():
    tp = ' '.join(f'{x},{y}' for x, y in TRAP)
    body = f'''
<svg class="full" viewBox="0 0 1000 450">
 <g transform="translate(-60,0) scale(.85)"><polygon class="pg" points="{tp}" style="stroke-width:5"/><polygon class="mk" points="200,70 218,70 218,88 200,88"/><polygon class="mk" points="200,300 218,300 218,282 200,282"/>
  <g id="a1" class="st"><line x1="560" y1="70" x2="560" y2="300" stroke="#DB2777" stroke-width="6"/><polygon class="mk" points="560,70 542,70 542,88 560,88"/>
   <path d="M560,70 L560,100 A30,30 0 0 0 572.2,97.4 Z" class="acute"/><polygon class="mk" points="560,300 542,300 542,282 560,282"/><polygon class="mk" points="560,300 578,300 578,282 560,282"/></g>
  <g id="a2" class="st"><line x1="380" y1="70" x2="380" y2="300" stroke="#94A3B8" stroke-width="5" stroke-dasharray="10 8"/></g></g>
 <g id="e1" class="st"><text class="t1" x="620" y="90">从右上角的钝角垂直画下来：</text><text class="t1" x="620" y="122">原来 2 个 + 角落 1 个 + 下边 2 个 = 5 个</text></g>
 <g id="e2" class="st"><text class="t2" x="620" y="164">如果从上边中间画（灰色虚线）：</text><text class="t2" x="620" y="190">2 + 2 + 2 = 6 个，多了</text></g>
 <g id="life" class="st"><g transform="translate(640,250)"><rect width="140" height="110" fill="none" stroke="#B45309" stroke-width="5"/><path d="M0,55H140M70,0V110" stroke="#B45309" stroke-width="5"/></g>
  <text class="t2" x="800" y="296">书架的隔板</text><text class="t2" x="800" y="322">要和侧板垂直</text><text class="t2" x="800" y="348">才放得稳</text></g>
</svg>'''
    lines = [
        L(T, "讲解。从右上角那个钝角出发，垂直画到下边：角落里分出一个直角，下边丁字口两个，加上原来两个，正好五个。", pill(0), cls("#a1"), cls("#e1")),
        L(T, "要是从上边中间画，上下两个丁字口一共四个，加上原来两个，是六个，多了。", cls("#a2"), cls("#e2")),
        L(T, "小结：线垂直才出直角，拐角一个，丁字两个，十字四个。", pill(1), pin("线垂直才出直角：拐角一个，丁字两个，十字四个。")),
        L(T, "生活里，书架的隔板要和侧板垂直，书才放得稳。", cls("#life")),
    ]
    return dict(id='L2P09', title='讲解新题＋小结：直角从哪里来', obj='看懂 5 个直角的画法；记住垂直才出直角。',
                html=page('L2P09', '讲解', 'sum', '新题讲解：5 个直角', body, pills=('讲解', '小结')), lines=lines)

def p10():
    def tri(pts, mk=None):
        poly = [tuple(map(float, q.split(','))) for q in pts.split()]
        angs = angles_of(poly, []); big = max(angs, key=lambda a: a['deg'])
        return f'<polygon class="pg" points="{pts}"/>' + marks_svg([big], None, 28)
    body = f'''
<svg class="full" viewBox="0 0 1000 450">
 <g id="g1" class="st"><rect x="30" y="66" width="940" height="90" rx="16" fill="#FFFBEB" stroke="#F59E0B" stroke-width="3"/>
  <text class="t1" x="50" y="100">73 页附加题　三角形分成锐角三角形、直角三角形、钝角三角形，是按什么分的？</text>
  <text class="t1" x="50" y="138" fill="#7C3AED">小宇：角的大小不同</text><text class="t2" x="260" y="138" style="fill:#B91C1C">方向对了，可是没说清看哪个角</text></g>
 <g id="g2" class="st">
  {tri("70,330 250,330 150,190", '<path d="M150,190 L135.3,213.1 A28,28 0 0 0 166,213.4 Z" class="acute"/>')}<text class="t1" x="70" y="370">最大的角是锐角</text><text class="t2" x="70" y="398">锐角三角形</text>
  {tri("370,330 560,330 370,200", '<polygon class="mk" points="370,330 388,330 388,312 370,312"/>')}<text class="t1" x="370" y="370">最大的角是直角</text><text class="t2" x="370" y="398">直角三角形</text>
  {tri("660,330 940,330 720,260", '<path d="M720,260 L695,269.4 A27,27 0 0 0 746.3,266.4 Z" class="obtuse"/>')}<text class="t1" x="660" y="370">最大的角是钝角</text><text class="t2" x="660" y="398">钝角三角形</text>
 </g>
 <g id="g3" class="st"><text class="t2" x="660" y="210" style="fill:#B45309">两个角是锐角，</text><text class="t2" x="660" y="236" style="fill:#B45309">它还是钝角三角形</text>
  {marks_svg([a for a in angles_of([(660,330),(940,330),(720,260)],[]) if a["t"]=="A"], None, 34)}</g>
</svg>'''
    body = body.replace('<g id="g2" class="st">', '<g id="g2" class="st" transform="translate(0,-50)">').replace('<g id="g3" class="st">', '<g id="g3" class="st" transform="translate(0,-50)">')
    lines = [
        L(T, "最后一题：三角形分成锐角三角形、直角三角形、钝角三角形，是按什么分的？小宇写了角的大小不同，方向对了，可是没说清看哪个角。", pill(0), cls("#g1")),
        L(T, "看最大的那个角：最大的角是锐角，就是锐角三角形；是直角，就是直角三角形；是钝角，就是钝角三角形。", pill(1), cls("#g1", "gone"), cls("#g2")),
        L(T, "考考你：一个三角形有两个角是锐角，它一定是锐角三角形吗？先想一想。", pauseAfter="有两个锐角的三角形，一定是锐角三角形吗？"),
        L(T, "不一定。看这个钝角三角形，它也有两个锐角，关键要看第三个、最大的那个角。", pill(2), cls("#g3")),
        L(T, "角这一部分学完了：看张口，拿直角比，垂直才出直角。", pin("看张口，拿直角比，垂直才出直角。")),
    ]
    return dict(id='L2P10', title='说出标准＋本课小结', obj='说清三角形按最大的角分类；回顾本课。',
                html=page('L2P10', '说标准', 'sum', '附加题：三角形按什么分', body, pills=('错题', '看最大的角', '考考你')), lines=lines)

PAGES = [p01(), p02(), p03(), p04(), p05(), p06(), p07(), p08(), p09(), p10()]
