# 第 1 课「线：看端点，懂无限，会有序数」
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
from correction_lib import *

# 66 页那 9 条线（viewBox 0 0 90 40）
D = lambda x, y: f'<circle cx="{x}" cy="{y}" r="5" fill="#111827"/>'
LINES9 = {
 1: '<line x1="5" y1="28" x2="85" y2="20" class="ln"/>',
 2: '<line x1="10" y1="28" x2="85" y2="24" class="ln"/>' + D(10, 28),
 3: '<line x1="10" y1="24" x2="80" y2="24" class="ln"/>' + D(10, 24) + D(80, 24),
 4: '<line x1="5" y1="14" x2="80" y2="30" class="ln"/>' + D(80, 30),
 5: '<line x1="8" y1="34" x2="82" y2="8" class="ln"/>',
 6: '<path d="M5,26 C22,6 36,40 52,18 S78,10 86,22" class="ln"/>',
 7: '<path d="M12,10 Q45,48 78,10" class="ln"/>' + D(12, 10) + D(78, 10),
 8: '<line x1="12" y1="34" x2="82" y2="8" class="ln"/>' + D(12, 34),
 9: '<line x1="10" y1="26" x2="84" y2="18" class="ln"/>' + D(10, 26),
}
CIR = '①②③④⑤⑥⑦⑧⑨'

def icon(k, x, y, w=72, extra=''):
    return f'<svg x="{x}" y="{y}" width="{w}" height="{w*40/90:.0f}" viewBox="0 0 90 40" overflow="visible" {extra}>{LINES9[k]}</svg>'

def row9(y=70):
    s = ''
    for i in range(1, 10):
        x = 30 + (i - 1) * 106
        s += icon(i, x, y, 88) + f'<text class="t2" x="{x+36}" y="{y+62}">{CIR[i-1]}</text>'
    return s

def box(x, y, w, h, name, color):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#fff" stroke="{color}" stroke-width="3"/>'
            f'<text class="t1" x="{x+w/2}" y="{y+26}" text-anchor="middle" fill="{color}">{name}</text>')

BX = [(30, '直线', '#2563EB'), (270, '线段', '#16A34A'), (510, '射线', '#EA580C'), (750, '都不是', '#64748B')]

def p01():
    body = f'''
<div id="titleCard" class="fx" style="position:absolute;left:150px;top:100px;width:700px;height:230px;border-radius:28px;background:#EFF6FF;border:3px solid #2563EB;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px">
  <svg width="220" height="60" viewBox="0 0 220 60"><line x1="10" y1="40" x2="200" y2="40" class="ray"/><circle cx="10" cy="40" r="7" fill="#111827"/><path d="M200,30 L214,40 L200,50" fill="none" stroke="#EA580C" stroke-width="4"/></svg>
  <div style="font-size:44px;font-weight:900;color:#1E3A8A">线和角改错课</div>
  <div style="font-size:19px;font-weight:800;color:#475569">第一部分 线　·　第二部分 角　·　第三部分 闯关</div></div>
<svg class="full" viewBox="0 0 1000 450">
 <g id="g1" class="st">
  <text class="t2" x="30" y="56">66 页 一.1　分一分，填一填（填序号）</text>
  {row9(70)}
  <g id="kidbox" class="st">
   {box(60,175,260,110,'直线','#2563EB')}{box(370,175,260,110,'线段','#16A34A')}{box(680,175,260,110,'射线','#EA580C')}
   <text class="t3" x="190" y="250" text-anchor="middle" fill="#7C3AED">① ⑤ <tspan fill="#EF4444">⑥</tspan></text>
   <text class="t3" x="500" y="250" text-anchor="middle" fill="#7C3AED"><tspan fill="#EF4444">⑨</tspan> ③ <tspan fill="#EF4444">⑦</tspan></text>
   <text class="t3" x="810" y="250" text-anchor="middle" fill="#7C3AED">② ④ ⑧</text>
   <path class="x" d="M300,182 l20,20 M320,182 l-20,20 M610,182 l20,20 M630,182 l-20,20"/>
   <text class="t2" x="60" y="315">小宇的答案（紫色），红色是放错的</text>
   <circle cx="560" cy="95" r="40" fill="none" stroke="#EF4444" stroke-width="3"/><circle cx="666" cy="95" r="40" fill="none" stroke="#EF4444" stroke-width="3"/><circle cx="878" cy="95" r="40" fill="none" stroke="#EF4444" stroke-width="3"/>
  </g>
 </g>
 <g id="g2" class="st">
  <g id="q1" class="st"><rect x="30" y="70" width="420" height="90" rx="16" fill="#EFF6FF" stroke="#2563EB" stroke-width="3"/>
   <text class="t1" x="50" y="105">第一问：直不直？</text><text class="t2" x="50" y="138">弯的线：直线、射线、线段都不算</text>
   <path d="M340,120 C356,92 372,140 388,108 S410,100 420,112" class="ln"/><path class="x" d="M396,80 l18,18 M414,80 l-18,18"/></g>
  <g id="q2" class="st"><rect x="30" y="180" width="420" height="90" rx="16" fill="#EFF6FF" stroke="#2563EB" stroke-width="3"/>
   <text class="t1" x="50" y="215">第二问：有几个端点？</text><text class="t2" x="50" y="248">端点 = 线头上画的小圆点</text>
   <line x1="340" y1="230" x2="420" y2="230" class="seg"/><circle cx="340" cy="230" r="7" fill="#111827"/><circle cx="420" cy="230" r="7" fill="#111827"/><circle cx="340" cy="230" r="14" fill="none" stroke="#DB2777" stroke-width="3"/></g>
  <g id="rows" class="st">
   <rect x="480" y="76" width="70" height="38" rx="10" fill="#16A34A"/><text class="t1" x="515" y="102" text-anchor="middle" fill="#fff">线段</text>
   <line x1="580" y1="95" x2="800" y2="95" class="seg"/><circle cx="580" cy="95" r="7" fill="#111827"/><circle cx="800" cy="95" r="7" fill="#111827"/><text class="t2" x="820" y="101">2 个端点</text>
   <rect x="480" y="156" width="70" height="38" rx="10" fill="#EA580C"/><text class="t1" x="515" y="182" text-anchor="middle" fill="#fff">射线</text>
   <g transform="translate(560,163)"><rect x="0" y="4" width="20" height="16" rx="3" fill="#64748B"/><path d="M20,0 L30,6 V18 L20,24 Z" fill="#94A3B8"/></g>
   <line x1="600" y1="175" x2="800" y2="175" class="ray"/><circle cx="600" cy="175" r="7" fill="#111827"/><path d="M800,166 L812,175 L800,184" fill="none" stroke="#EA580C" stroke-width="4"/><text class="t2" x="820" y="181">1 个端点</text>
   <rect x="480" y="236" width="70" height="38" rx="10" fill="#2563EB"/><text class="t1" x="515" y="262" text-anchor="middle" fill="#fff">直线</text>
   <line x1="580" y1="255" x2="800" y2="255" class="lin"/><path d="M580,246 L568,255 L580,264 M800,246 L812,255 L800,264" fill="none" stroke="#2563EB" stroke-width="4"/><text class="t2" x="820" y="261">0 个端点</text>
  </g>
  <g id="beam" class="st"><line x1="812" y1="175" x2="985" y2="175" stroke="#EA580C" stroke-width="4" stroke-dasharray="8 8"><animate attributeName="stroke-dashoffset" from="0" to="-32" dur="1s" repeatCount="indefinite"/></line>
   <text class="t2" x="600" y="320">没画小圆点的那一头：还能一直画下去，像手电筒的光</text></g>
 </g>
</svg>'''
    lines = [
        L(T, "这堂改错课分三部分：线、角、闯关。先讲线：看端点，懂无限，会有序数。", cls("#titleCard")),
        L(T, "先看小宇的错题。六十六页第一题，把九条线分成直线、线段、射线。", cls("#titleCard", "gone"), cls("#g1")),
        L(T, "小宇把弯弯的六号放进了直线，把七号和九号放进了线段，打了叉。", cls("#kidbox")),
        L(T, "你觉得错在哪？先想一想。", pauseAfter="六号、七号、九号，错在哪？"),
        L(T, "判断一条线，只问两个问题。第一问，直不直？弯的线，直线、射线、线段都不算。", pill(0), cls("#g1", "gone"), cls("#g2"), cls("#q1")),
        L(T, "第二问，有几个端点？端点就是线头上画的小圆点：两个是线段，一个是射线，没有是直线。", pill(1), cls("#q2"), cls("#rows")),
        L(T, "没画小圆点的那一头，表示还能一直画下去，就像手电筒射出的光。", cls("#beam")),
    ]
    return dict(id='L1P01', title='发现问题：66页分一分', obj='看到自己分错的三条线，学会判断线的两个问题。',
                html=page('L1P01', '第一部分', '', '线：看端点，懂无限，会有序数', body, pills=('直不直', '几个端点')), lines=lines)

def p02():
    kid = {6: (0, 2), 7: (1, 2), 9: (1, 0)}       # 放错的：在哪个盒子、第几个位置
    keep = {1: (0, 0), 5: (0, 1), 3: (1, 1), 2: (2, 0), 4: (2, 1), 8: (2, 2)}
    fix = {6: (3, 0), 7: (3, 1), 9: (2, 3)}
    def at(b, j): return BX[b][0] + 12 + (j % 3) * 68, 205 + (j // 3) * 44
    s = row9(66)
    s += ''.join(box(x, 160, 220, 150, n, c) for x, n, c in BX)
    for k, (b, j) in keep.items(): x, y = at(b, j); s += icon(k, x, y, 58)
    for k, (b, j) in kid.items(): x, y = at(b, j); s += f'<g id="k{k}"><rect x="{x-4}" y="{y-6}" width="66" height="38" rx="8" fill="#FEE2E2"/>{icon(k, x, y, 58)}</g>'
    for k, (b, j) in fix.items(): x, y = at(b, j); s += f'<g id="f{k}" class="st"><rect x="{x-4}" y="{y-6}" width="66" height="38" rx="8" fill="#DCFCE7"/>{icon(k, x, y, 58)}</g>'
    s += ('<g id="q9" class="st"><circle cx="958" cy="84" r="22" fill="none" stroke="#EF4444" stroke-width="3"/><text x="948" y="58" font-size="30" font-weight="900" fill="#EF4444">?</text></g>'
          '<g id="ext9" class="st"><line x1="916" y1="81" x2="990" y2="73" stroke="#2563EB" stroke-width="3" stroke-dasharray="7 6"/><text class="t2" x="40" y="345" style="fill:#1D4ED8">⑨ 停的地方没有小圆点 → 还能一直画下去 → 只有 1 个端点，是射线</text></g>'
          '<g id="okst" class="st"><text class="t1" x="40" y="385" fill="#047857">改好了：直线 ①⑤　线段 ③　射线 ②④⑧⑨　都不是 ⑥⑦</text></g>')
    prac_items = [
        ('lin', '<line x1="4" y1="28" x2="116" y2="28" stroke="#475569" stroke-width="4"/><circle cx="60" cy="28" r="6" fill="#111827"/>', '小圆点在中间，线头上没有点，还是直线', '看线头上有没有小圆点，中间的点不是端点'),
        ('ray', '<line x1="6" y1="30" x2="110" y2="30" stroke="#475569" stroke-width="4"/><circle cx="110" cy="30" r="6" fill="#111827"/>', '朝左的射线：只有右头一个端点', ''),
        ('seg', '<line x1="40" y1="30" x2="80" y2="30" stroke="#475569" stroke-width="4"/><circle cx="40" cy="30" r="6" fill="#111827"/><circle cx="80" cy="30" r="6" fill="#111827"/>', '很短，两个端点，是线段', ''),
        ('no', '<path d="M10,32 Q35,20 60,32 T110,30" fill="none" stroke="#475569" stroke-width="4"/><circle cx="10" cy="32" r="6" fill="#111827"/><circle cx="110" cy="30" r="6" fill="#111827"/>', '有两个点，可它有点弯，不是线段', '第一问：它直不直？'),
        ('lin', '<line x1="10" y1="48" x2="110" y2="8" stroke="#475569" stroke-width="4"/>', '没有小圆点，两头都能画，是直线', ''),
        ('ray', '<line x1="60" y1="12" x2="96" y2="46" stroke="#475569" stroke-width="4"/><circle cx="60" cy="12" r="6" fill="#111827"/>', '很短，可只有一个端点，是射线', ''),
        ('no', '<path d="M8,40 C30,0 60,56 112,14" fill="none" stroke="#475569" stroke-width="4"/>', '弯的，哪类都不是', ''),
        ('seg', '<line x1="14" y1="44" x2="104" y2="12" stroke="#475569" stroke-width="4"/><circle cx="14" cy="44" r="6" fill="#111827"/><circle cx="104" cy="12" r="6" fill="#111827"/>', '两个端点，是线段', ''),
    ]
    items_js = json.dumps([{'k': k, 'svg': v, 'why': why, 'hint': h} for k, v, why, h in prac_items], ensure_ascii=False)
    prac = '''<div id="prac"><div id="cards" class="cds" style="left:30px;top:60px"></div>
 <div id="bxs" class="bxs" style="left:30px;top:166px;width:940px">
  <div class="bx" data-k="lin" style="border-color:#2563EB"><b style="color:#2563EB">直线</b><div class="in"></div></div>
  <div class="bx" data-k="seg" style="border-color:#16A34A"><b style="color:#16A34A">线段</b><div class="in"></div></div>
  <div class="bx" data-k="ray" style="border-color:#EA580C"><b style="color:#EA580C">射线</b><div class="in"></div></div>
  <div class="bx" data-k="no" style="border-color:#94A3B8"><b style="color:#64748B">都不是</b><div class="in"></div></div></div>
 <div id="smsg" style="position:absolute;left:30px;top:306px;width:940px;text-align:center;font-size:18px;font-weight:800"></div></div>'''
    js = f"Sort({{cards:'cards',boxes:'bxs',msg:'smsg',tip:'先点一条线，再点它该去的盒子',ok:'全对！两个陷阱都躲过去了。',items:{items_js}}});"
    body = f'<svg class="full" viewBox="0 0 1000 450">{s}</svg>'
    lines = [
        L(T, "回到错题，一条一条改。六号是弯的，第一问就没过，从直线盒子拿出来，放进都不是。", pill(0), cls("#k6", "gone"), cls("#f6")),
        L(T, "七号有两个小圆点，可它也是弯的，也放进都不是。", cls("#k7", "gone"), cls("#f7")),
        L(S, "九号画到这里就停了，我以为停的地方就是端点。", cls("#q9")),
        L(T, "停的地方没有小圆点，不是端点。九号只有一个端点，是射线。", cls("#q9", "gone"), cls("#k9", "gone"), cls("#f9"), cls("#ext9")),
        L(T, "改好了：直线一号五号，线段三号，射线二四八九，六号七号都不是。", cls("#okst")),
        L(T, "新题，比错题难一点：把这八条线分一分，里面藏着两个陷阱。请先点暂停，做完再继续。", pill(1), cls("#prac"),
          practice={"prompt": "先点一条线，再点它该去的盒子", "sec": 30}),
    ]
    return dict(id='L1P02', title='改错：66页分一分＋新题', obj='把分错的三条线改对；在有陷阱的新题上分对。',
                html=page('L1P02', '改错', 'fix', '66 页分一分：一条一条改', body, js, ('sort',), ('改错', '新题'), prac), lines=lines)

def p03():
    def it(svg, x, y, cid=''):
        return f'<svg {cid} x="{x}" y="{y}" width="110" height="52" viewBox="0 0 120 56" overflow="visible">{svg}</svg>'
    s = ''.join(box(x, 70, 220, 170, n, c) for x, n, c in BX)
    s += it('<line x1="4" y1="28" x2="116" y2="28" stroke="#475569" stroke-width="4"/><circle cx="60" cy="28" r="6" fill="#111827"/>', 50, 110)
    s += it('<line x1="10" y1="48" x2="110" y2="8" stroke="#475569" stroke-width="4"/>', 50, 170)
    s += it('<line x1="40" y1="30" x2="80" y2="30" stroke="#475569" stroke-width="4"/><circle cx="40" cy="30" r="6" fill="#111827"/><circle cx="80" cy="30" r="6" fill="#111827"/>', 290, 110)
    s += it('<line x1="14" y1="44" x2="104" y2="12" stroke="#475569" stroke-width="4"/><circle cx="14" cy="44" r="6" fill="#111827"/><circle cx="104" cy="12" r="6" fill="#111827"/>', 290, 170)
    s += it('<line x1="6" y1="30" x2="110" y2="30" stroke="#475569" stroke-width="4"/><circle cx="110" cy="30" r="6" fill="#111827"/>', 530, 110)
    s += it('<line x1="60" y1="12" x2="96" y2="46" stroke="#475569" stroke-width="4"/><circle cx="60" cy="12" r="6" fill="#111827"/>', 530, 170)
    s += it('<path d="M10,32 Q35,20 60,32 T110,30" fill="none" stroke="#475569" stroke-width="4"/><circle cx="10" cy="32" r="6" fill="#111827"/><circle cx="110" cy="30" r="6" fill="#111827"/>', 770, 110)
    s += it('<path d="M8,40 C30,0 60,56 112,14" fill="none" stroke="#475569" stroke-width="4"/>', 770, 170)
    s += ('<g id="t1" class="st"><rect x="44" y="104" width="122" height="62" rx="10" fill="none" stroke="#DB2777" stroke-width="3"/><text class="t2" x="40" y="268" style="fill:#BE185D">陷阱 1：点在中间不是端点</text></g>'
          '<g id="t2" class="st"><rect x="524" y="104" width="122" height="62" rx="10" fill="none" stroke="#DB2777" stroke-width="3"/><text class="t2" x="520" y="268" style="fill:#BE185D">陷阱 2：朝左朝右都行，只数端点</text></g>'
          '<g id="t3" class="st"><text class="t2" x="40" y="300">其余：两个点是线段，一个点是射线，弯的都不是</text></g>'
          '<g id="life" class="st"><g transform="translate(600,282)"><rect x="0" y="6" width="26" height="20" rx="4" fill="#64748B"/><path d="M26,0 L40,8 V24 L26,32 Z" fill="#94A3B8"/><line x1="44" y1="16" x2="120" y2="16" stroke="#F59E0B" stroke-width="5" stroke-dasharray="10 6"/></g>'
          '<text class="t2" x="740" y="304">手电筒的光：射线</text>'
          '<g transform="translate(600,326)"><rect width="120" height="22" rx="3" fill="#FEF3C7" stroke="#B45309" stroke-width="2"/><path d="M12,0v9M24,0v6M36,0v9M48,0v6M60,0v9M72,0v6M84,0v9M96,0v6M108,0v9" stroke="#B45309" stroke-width="2"/></g>'
          '<text class="t2" x="740" y="343">尺子量的一段：线段</text></g>')
    body = f'<svg class="full" viewBox="0 0 1000 450">{s}</svg>'
    lines = [
        L(T, "讲解新题。第一个陷阱：小圆点画在线的中间，线头上没有点，它还是直线。", pill(0), cls("#t1")),
        L(T, "第二个陷阱：射线可以朝左，也可以朝右，只看有几个端点，不看朝哪边。", cls("#t2")),
        L(T, "其余的：两个小圆点是线段，一个是射线，弯的都不是。", cls("#t3")),
        L(T, "小结：先看直不直，再数线头上的小圆点。", pill(1), pin("先看直不直，再数线头上的小圆点。")),
        L(T, "生活里，手电筒的光像射线，尺子上量出来的一段是线段。", cls("#life")),
    ]
    return dict(id='L1P03', title='讲解新题＋小结：认线', obj='看懂新题的两个陷阱，记住判断线的两个问题。',
                html=page('L1P03', '讲解', 'sum', '新题讲解：两个陷阱', body, pills=('讲解', '小结')), lines=lines)

ROT_JS = r"""
var A=[300,240],Bp=[500,160],timers=[],ANGS=[];for(var a=20;a<200;a+=12)ANGS.push(a);
function setL(e,p,deg){var r=deg*Math.PI/180,dx=Math.cos(r)*900,dy=-Math.sin(r)*900;e.setAttribute('x1',p[0]-dx);e.setAttribute('y1',p[1]-dy);e.setAttribute('x2',p[0]+dx);e.setAttribute('y2',p[1]+dy);}
function trace(d){var l=el('line',{stroke:'#93C5FD','stroke-width':3},$('traces'));setL(l,A,d);}
function clearT(){timers.forEach(clearTimeout);timers=[];}
RESETS.push(function(){clearT();$('traces').innerHTML='';$('traces').setAttribute('opacity',1);['cur','pA','tA','pB','tB','l1','l2'].forEach(function(i){$(i).setAttribute('opacity',0);});setL($('cur'),A,20);$('cur').setAttribute('stroke','#2563EB');});
SETS.push(function(p,inst){
 if(p.rot){['pA','tA','cur'].forEach(function(i){$(i).setAttribute('opacity',1);});clearT();
  if(inst){ANGS.forEach(trace);setL($('cur'),A,ANGS[ANGS.length-1]);$('l1').setAttribute('opacity',1);return;}
  ANGS.forEach(function(d,i){timers.push(setTimeout(function(){trace(d);setL($('cur'),A,d);if(i===ANGS.length-1)$('l1').setAttribute('opacity',1);},400+i*220));});}
 if(p.two){clearT();if(!$('traces').children.length)ANGS.forEach(trace);$('traces').setAttribute('opacity',.25);var dg=Math.atan2(A[1]-Bp[1],Bp[0]-A[0])*180/Math.PI;setL($('cur'),A,dg);$('cur').setAttribute('stroke','#EA580C');['pA','tA','cur','pB','tB','l1','l2'].forEach(function(i){$(i).setAttribute('opacity',1);});}
});
SceneHooks.reset();
"""

def p04():
    body = '''
<svg class="full" viewBox="0 0 1000 450">
 <g id="g1" class="st">
  <rect x="30" y="70" width="450" height="200" rx="16" fill="#FFFBEB" stroke="#F59E0B" stroke-width="3"/>
  <text class="t1" x="50" y="106">66 页 二.1　过任意一点可以画（　）条直线。</text>
  <text class="t2" x="50" y="146">A. 1　　B. 2　　C. 无数</text>
  <text class="t1" x="50" y="200" fill="#7C3AED">小宇选：B</text><text x="170" y="202" font-size="28" fill="#EF4444" font-weight="900">✗</text>
  <rect x="510" y="70" width="460" height="200" rx="16" fill="#FFFBEB" stroke="#F59E0B" stroke-width="3"/>
  <text class="t1" x="530" y="106">66 页 二.2　下列说法中，不正确的是（　）。</text>
  <text class="t2" x="530" y="140">A. 射线可以看作直线的一部分</text><text class="t2" x="530" y="166">B. 线段可以看作直线的一部分</text><text class="t2" x="530" y="192">C. 直线的长度大于射线的长度</text>
  <text class="t1" x="530" y="240" fill="#7C3AED">小宇选：B</text><text x="650" y="242" font-size="28" fill="#EF4444" font-weight="900">✗</text>
  <g id="mk1" class="st"><text class="t2" x="50" y="250" style="fill:#B91C1C">他只想到横着、竖着两条</text><text class="t2" x="700" y="240" style="fill:#B91C1C">他觉得 C 是对的</text></g>
 </g>
 <g id="g2" class="st">
  <defs><clipPath id="clip"><rect x="20" y="62" width="620" height="318"/></clipPath></defs>
  <g clip-path="url(#clip)"><g id="traces"></g><line id="cur" stroke="#2563EB" stroke-width="6" stroke-linecap="round" opacity="0"/></g>
  <circle id="pA" cx="300" cy="240" r="10" fill="#111827" opacity="0"/><text id="tA" class="t1" x="270" y="282" opacity="0">A</text>
  <circle id="pB" cx="500" cy="160" r="10" fill="#111827" opacity="0"/><text id="tB" class="t1" x="510" y="196" opacity="0">B</text>
  <text id="l1" class="t1 lab" x="40" y="365" fill="#1D4ED8" opacity="0" style="font-size:21px">过一个点：无数条直线</text>
  <text id="l2" class="t1 lab" x="380" y="365" fill="#EA580C" opacity="0" style="font-size:21px">过两个点：只有一条</text>
  <g id="side" class="st"><rect x="660" y="76" width="310" height="280" rx="16" fill="#EFF6FF" stroke="#2563EB" stroke-width="3"/>
   <line x1="690" y1="120" x2="850" y2="120" class="ray"/><circle cx="690" cy="120" r="6" fill="#111827"/><path d="M850,112 L862,120 L850,128" fill="none" stroke="#EA580C" stroke-width="4"/><text class="t2" x="880" y="126">射线</text>
   <line x1="690" y1="165" x2="850" y2="165" class="lin"/><path d="M690,157 L678,165 L690,173 M850,157 L862,165 L850,173" fill="none" stroke="#2563EB" stroke-width="4"/><text class="t2" x="880" y="171">直线</text>
   <text class="t1" x="680" y="214">都没有尽头：</text><text class="t1" x="680" y="242">不能量，也不能比谁长</text>
   <line x1="690" y1="288" x2="840" y2="288" class="seg"/><circle cx="690" cy="288" r="6" fill="#111827"/><circle cx="840" cy="288" r="6" fill="#111827"/><rect x="705" y="300" width="120" height="14" rx="2" fill="#FEF3C7" stroke="#B45309" stroke-width="2"/>
   <text class="t2" x="860" y="294" style="fill:#15803D">线段能量</text></g>
 </g>
</svg>'''
    lines = [
        L(T, "第二个问题，和无限有关。这两道选择题，小宇都选错了。", pill(0), cls("#g1")),
        L(T, "过一点能画几条直线，他选了两条；直线比射线长这句话，他没看出是错的。", cls("#mk1")),
        L(T, "应该选什么？先想一想。", pauseAfter="过一点能画几条直线？直线比射线长吗？"),
        L(T, "看这个点，过它画一条直线，再让直线绕着点转，每转一下就是一条新的直线，转也转不完。", pill(1), cls("#g1", "gone"), cls("#g2"), w(rot=1)),
        L(T, "再加一个点，要同时穿过两个点，就只剩一条了。", w(two=1)),
        L(T, "直线和射线都没有尽头，不能量，也不能比谁长。能量出长度的，只有线段。", pill(2), cls("#side")),
    ]
    return dict(id='L1P04', title='发现问题：两道选择题（无限）', obj='想清楚为什么过一点有无数条直线、直线和射线不能比长短。',
                html=page('L1P04', '发现问题', 'fix', '66 页两道选择题：和「无限」有关', body, ROT_JS, (), ('错题', '转一转', '能不能量')), lines=lines)

def p05():
    body = '''
<svg class="full" viewBox="0 0 1000 450">
 <g id="c1" class="st"><rect x="30" y="66" width="460" height="120" rx="16" fill="#ECFDF5" stroke="#10B981" stroke-width="3"/>
  <text class="t1" x="50" y="100">过任意一点可以画（ 无数 ）条直线</text><text class="t2" x="50" y="140">直线能绕着这个点一直转</text><text x="440" y="110" font-size="30" fill="#047857" font-weight="900">✓</text></g>
 <g id="c2" class="st"><rect x="510" y="66" width="460" height="120" rx="16" fill="#ECFDF5" stroke="#10B981" stroke-width="3"/>
  <text class="t1" x="530" y="100">不正确的是（ C ）直线比射线长</text><text class="t2" x="530" y="140">两个都没有尽头，没法比</text><text x="920" y="110" font-size="30" fill="#047857" font-weight="900">✓</text></g>
 <g id="c34" class="st"><rect x="30" y="206" width="940" height="100" rx="16" fill="#EFF6FF" stroke="#2563EB" stroke-width="3"/>
  <text class="t1" x="50" y="242">同样的道理：画了一条 30 厘米长的（ 线段 ）　　直线上可以找到无数个点（ √ ）</text>
  <text class="t2" x="50" y="280">这两题小宇先写错、后来自己改对了</text></g>
</svg>'''
    prac = '<div id="prac"><div id="frm" class="form" style="left:40px;top:62px;width:920px"></div></div>'
    js = r"""Form({el:'frm',q:'新题：判断下面四句话，对的点「对」，错的点「错」，再提交。',
 items:[{k:'tf',id:'a',label:'① 把射线有端点的那头延长 2 厘米，它就变成直线了。',opts:['对','错'],ans:1},
  {k:'tf',id:'b',label:'② 经过 A 点可以画无数条射线。',opts:['对','错'],ans:0},
  {k:'tf',id:'c',label:'③ 把一条线段向两端无限延长，就得到一条直线。',opts:['对','错'],ans:0},
  {k:'tf',id:'d',label:'④ 射线比线段长。',opts:['对','错'],ans:1}],
 hints:[{b:'提示 1：①',t:'延长完以后，数一数还剩几个端点。'},{b:'提示 2：②',t:'从 A 点出发，可以朝哪些方向画？'},{b:'提示 3：④',t:'没有尽头的线，能量出长度吗？能和别的线比长短吗？'}],
 ok:'全对！下一页看讲解。'});"""
    lines = [
        L(T, "回到错题，改正。过一点能画无数条直线，选无数。", pill(0), cls("#c1")),
        L(T, "第二题，直线比射线长这句话不对，两个都没有尽头，没法比，所以不正确的是它。", cls("#c2")),
        L(T, "同样的道理：画一条三十厘米长的，只能是线段；直线上能找到无数个点。", cls("#c34")),
        L(T, "新题：下面四句话，哪句对、哪句错？点一点再提交。请先点暂停，做完再继续。", pill(1), cls("#prac"),
          practice={"prompt": "四句话判断对错，再提交", "sec": 30}),
    ]
    return dict(id='L1P05', title='改错：两道选择题＋新题', obj='改对两道选择题；在新的四句判断里用上「无限」。',
                html=page('L1P05', '改错', 'fix', '改正两道选择题', body, js, ('form',), ('改错', '新题'), prac), lines=lines)

def p06():
    body = '''
<svg class="full" viewBox="0 0 1000 450">
 <g id="r1" class="st"><text class="t1" x="40" y="96">① 错：延长有端点那头，还有一个端点</text>
  <line x1="560" y1="90" x2="800" y2="90" class="ray"/><path d="M800,82 L812,90 L800,98" fill="none" stroke="#EA580C" stroke-width="4"/>
  <line x1="500" y1="90" x2="560" y2="90" stroke="#EA580C" stroke-width="5" stroke-dasharray="6 5"/><circle cx="500" cy="90" r="7" fill="#111827"/><text class="t2" x="830" y="96">还是射线</text></g>
 <g id="r2" class="st"><text class="t1" x="40" y="168">② 对：从 A 出发朝哪个方向都行</text>
  <g transform="translate(650,160)"><circle r="6" fill="#111827"/><path d="M0,0 L60,0 M0,0 L42,-30 M0,0 L0,-36 M0,0 L-42,-30 M0,0 L-60,0 M0,0 L-42,24 M0,0 L0,30 M0,0 L42,24" stroke="#EA580C" stroke-width="3"/></g><text class="t2" x="740" y="166">无数条射线</text></g>
 <g id="r3" class="st"><text class="t1" x="40" y="236">③ 对：两头都无限延长，就是直线</text>
  <line x1="540" y1="230" x2="800" y2="230" class="lin"/><path d="M540,222 L528,230 L540,238 M800,222 L812,230 L800,238" fill="none" stroke="#2563EB" stroke-width="4"/></g>
 <g id="r4" class="st"><text class="t1" x="40" y="304">④ 错：射线没有尽头，不能量，不能和线段比</text></g>
</svg>'''
    lines = [
        L(T, "讲解。第一句：把射线有端点的那头延长，延长完还是有一个端点，还是射线，错。", pill(0), cls("#r1")),
        L(T, "第二句：从A点出发，朝哪个方向都能画，射线有无数条，对。", cls("#r2")),
        L(T, "第三句：线段两头都无限延长，两头都没有尽头，就是直线，对。", cls("#r3")),
        L(T, "第四句：射线没有尽头，不能量，不能和线段比长短，错。", cls("#r4")),
        L(T, "小结：直线和射线没有尽头，不能量也不能比；能量长度的只有线段。", pill(1), pin("直线和射线没有尽头，不能量也不能比；能量长度的只有线段。")),
    ]
    return dict(id='L1P06', title='讲解新题＋小结：无限', obj='看懂四句判断的理由，记住无限长的线不能量、不能比。',
                html=page('L1P06', '讲解', 'sum', '新题讲解：四句判断', body, pills=('讲解', '小结')), lines=lines)

COUNT_JS = r"""
var PX={A:220,B:420,C:620},rayG={};
['A','B','C'].forEach(function(k,i){var g=el('g',{'class':'st'},$('rays')),y1=150+i*62,y2=y1+24,x=PX[k];
 el('line',{x1:x,y1:y1,x2:40,y2:y1,'class':'ray'},g);el('path',{d:'M40,'+(y1-8)+' L28,'+y1+' L40,'+(y1+8),fill:'none',stroke:'#EA580C','stroke-width':4},g);
 el('line',{x1:x,y1:y2,x2:780,y2:y2,'class':'ray'},g);el('path',{d:'M780,'+(y2-8)+' L792,'+y2+' L780,'+(y2+8),fill:'none',stroke:'#EA580C','stroke-width':4},g);
 el('circle',{cx:x,cy:y1,r:6,fill:'#111827'},g);el('circle',{cx:x,cy:y2,r:6,fill:'#111827'},g);rayG[k]=g;});
var X=[120,290,460,630,800],COL=['#16A34A','#2563EB','#A16207','#7C3AED'],arcG=[[],[],[],[]];
for(var i=0;i<4;i++)for(var j=i+1;j<5;j++){var h=18+(X[j]-X[i])*0.15,mx=(X[i]+X[j])/2;arcG[i].push(el('path',{d:'M'+X[i]+',128 Q'+mx+','+(128+h*2)+' '+X[j]+',128',fill:'none','stroke-width':4,stroke:COL[i],'class':'st'},$('arcs')));}
RESETS.push(function(){for(var k in rayG)on(rayG[k],0);arcG.forEach(function(a){a.forEach(function(e){on(e,0);});});});
SETS.push(function(p){if(p.ray)p.ray.forEach(function(k){on(rayG[k],1);});if(p.seg)p.seg.forEach(function(i){arcG[i].forEach(function(e){on(e,1);});});});
"""

def count_body(show_problems=True):
    probs = '''<g id="g1" class="st">
  <rect x="30" y="70" width="450" height="190" rx="16" fill="#FFFBEB" stroke="#F59E0B" stroke-width="3"/>
  <text class="t1" x="50" y="106">67 页 五.2　下图中共有（　）条射线</text>
  <line x1="70" y1="160" x2="440" y2="160" class="ln"/><circle cx="140" cy="160" r="6" fill="#111827"/><circle cx="255" cy="160" r="6" fill="#111827"/><circle cx="370" cy="160" r="6" fill="#111827"/>
  <text class="t2" x="134" y="190">A</text><text class="t2" x="249" y="190">B</text><text class="t2" x="364" y="190">C</text><text class="t1" x="50" y="236" fill="#7C3AED">小宇：空着</text>
  <rect x="510" y="70" width="460" height="190" rx="16" fill="#FFFBEB" stroke="#F59E0B" stroke-width="3"/>
  <text class="t1" x="530" y="106">67 页 五.3　下图中共有（　）条线段</text>
  <line x1="550" y1="160" x2="940" y2="160" class="ln"/>''' + ''.join(f'<circle cx="{550+k*97.5}" cy="160" r="6" fill="#111827"/><text class="t2" x="{545+k*97.5}" y="190">{"ABCDE"[k]}</text>' for k in range(5)) + '''
  <text class="t1" x="530" y="236" fill="#7C3AED">小宇：空着</text></g>'''
    demo = '''<g id="g2" class="st">
  <g id="half1"><line x1="40" y1="100" x2="780" y2="100" class="lin"/><path d="M40,90 L26,100 L40,110 M780,90 L794,100 L780,110" fill="none" stroke="#2563EB" stroke-width="4"/>
   <circle cx="220" cy="100" r="8" fill="#111827"/><circle cx="420" cy="100" r="8" fill="#111827"/><circle cx="620" cy="100" r="8" fill="#111827"/>
   <text class="t1" x="213" y="84">A</text><text class="t1" x="413" y="84">B</text><text class="t1" x="613" y="84">C</text><g id="rays"></g></g>
 </g>
 <g id="g3" class="st"><line x1="120" y1="120" x2="800" y2="120" class="ln"/><g id="arcs"></g>''' + ''.join(f'<circle cx="{x}" cy="120" r="8" fill="#111827"/><text class="t1" x="{x-7}" y="104">{"ABCDE"[k]}</text>' for k, x in enumerate([120, 290, 460, 630, 800])) + '</g>'
    return probs + demo

def p07():
    body = f'<svg class="full" viewBox="0 0 1000 450">{count_body()}</svg>'
    lines = [
        L(T, "第三个问题：数线。这两道题小宇空着没写。", pill(0), cls("#g1")),
        L(T, "从哪里开始数，才能不重复也不漏掉？先想一想。", pauseAfter="三个点有几条射线？五个点有几条线段？"),
        L(T, "数之前先定顺序。数射线：每个点都能当端点，向左射出一条，向右射出一条。", pill(1), cls("#g1", "gone"), cls("#g2"), w(ray=["A"])),
        L(T, "数线段：从第一个点出发，往后连到每一个点；再从第二个点出发往后连，一个一个来。", cls("#g2", "gone"), cls("#g3"), w(seg=[0])),
    ]
    return dict(id='L1P07', title='发现问题：数射线和线段', obj='知道数线之前要先定顺序：射线每点两条，线段从第一个点往后连。',
                html=page('L1P07', '发现问题', 'fix', '67 页两道数一数：空着没写', body, COUNT_JS, (), ('错题', '先定顺序')), lines=lines)

def p08():
    six = ''.join(f'<circle cx="{180+k*130}" cy="36" r="7" fill="#111827"/><text class="t2" x="{175+k*130}" y="64">{"ABCDEF"[k]}</text>' for k in range(6))
    body = f'<svg class="full" viewBox="0 0 1000 450">{count_body()}</svg>'
    body = body.replace('</svg>', '<g id="sum6" class="st"><text class="t1" x="40" y="370" fill="#047857">射线：2 + 2 + 2 = 6 条</text></g><g id="sum10" class="st"><text class="t1" x="120" y="330" fill="#047857">线段：4 + 3 + 2 + 1 = 10 条</text></g></svg>')
    prac = f'''<div id="prac"><svg class="full" viewBox="0 0 1000 450"><line x1="120" y1="36" x2="880" y2="36" class="lin"/><path d="M120,26 L106,36 L120,46 M880,26 L894,36 L880,46" fill="none" stroke="#2563EB" stroke-width="4"/>{six}</svg>
 <div id="frm" class="form" style="left:40px;top:84px;width:920px"></div></div>'''
    js = COUNT_JS + r"""Form({el:'frm',q:'新题：一条直线上有 6 个点。图中有几条射线？几条线段？',
 items:[{k:'num',id:'r',label:'射线',ans:12,suffix:'条'},{k:'num',id:'s',label:'线段',ans:15,suffix:'条'}],
 hints:[{b:'提示 1：射线',t:'每个点向左一条、向右一条。'},{b:'提示 2：线段',t:'从 A 出发能连几条？从 B 出发往后呢？'},{b:'提示 3：加起来',t:'把每个点出发的条数加起来。'}],
 ok:'全对！下一页看讲解。',bad:function(r){return !r.r?'射线不对：每个点两条，6 个点呢？':'线段不对：从 A 出发 5 条，接着呢？';}});"""
    lines = [
        L(T, "回到错题，改正。三个点，每个点两条射线，二加二加二，一共六条。", pill(0), cls("#g2"), w(ray=["A", "B", "C"]), cls("#sum6")),
        L(T, "五个点：从A出发四条，从B出发三条，从C两条，从D一条，四加三加二加一，一共十条。", cls("#g2", "gone"), cls("#sum6", "gone"), cls("#g3"), w(seg=[0, 1, 2, 3]), cls("#sum10")),
        L(T, "新题：一条直线上有六个点，有几条射线？有几条线段？请先点暂停，做完再继续。", pill(1), cls("#prac"),
          practice={"prompt": "6 个点：几条射线？几条线段？", "sec": 30}),
    ]
    return dict(id='L1P08', title='改错：数射线和线段＋新题', obj='算出两道空题；在 6 个点的新题上有序计数。',
                html=page('L1P08', '改错', 'fix', '改正：先定顺序再数', body, js, ('form',), ('改错', '新题'), prac), lines=lines)

def p09():
    six = ''.join(f'<circle cx="{150+k*140}" cy="110" r="8" fill="#111827"/><text class="t1" x="{143+k*140}" y="94">{"ABCDEF"[k]}</text><g id="two{k}" class="st"><text class="t2" x="{143+k*140}" y="142" style="fill:#EA580C">2</text></g>' for k in range(6))
    COL = ['#16A34A', '#2563EB', '#A16207', '#7C3AED', '#DB2777']
    arcs = ''
    for i in range(5):
        g = f'<g id="ag{i}" class="st">'
        for j in range(i + 1, 6):
            x1, x2 = 150 + i * 140, 150 + j * 140; h = 14 + (x2 - x1) * 0.12
            g += f'<path d="M{x1},118 Q{(x1+x2)/2},{118+h*2} {x2},118" fill="none" stroke="{COL[i]}" stroke-width="3"/>'
        arcs += g + '</g>'
    body = f'''<svg class="full" viewBox="0 0 1000 450"><line x1="90" y1="110" x2="910" y2="110" class="lin"/>{six}{arcs}
 <g id="e1" class="st"><text class="t1" x="40" y="262">射线：6 个点 × 2 条 = 12 条</text></g>
 <g id="e2" class="st"><text class="t1" x="500" y="262">线段：5 + 4 + 3 + 2 + 1 = 15 条</text></g>
 <g id="life" class="st"><rect x="24" y="282" width="952" height="92" rx="14" fill="#F0F9FF" stroke="#BAE6FD" stroke-width="2"/><line x1="60" y1="322" x2="390" y2="322" stroke="#0369A1" stroke-width="5"/><circle cx="60" cy="322" r="9" fill="#fff" stroke="#0369A1" stroke-width="4"/><text class="t2" x="60" y="352" text-anchor="middle">东门</text><circle cx="170" cy="322" r="9" fill="#fff" stroke="#0369A1" stroke-width="4"/><text class="t2" x="170" y="352" text-anchor="middle">学校</text><circle cx="280" cy="322" r="9" fill="#fff" stroke="#0369A1" stroke-width="4"/><text class="t2" x="280" y="352" text-anchor="middle">公园</text><circle cx="390" cy="322" r="9" fill="#fff" stroke="#0369A1" stroke-width="4"/><text class="t2" x="390" y="352" text-anchor="middle">书店</text>
  <text class="t2" x="40" y="304" style="fill:#0369A1">3 路公交车</text>
  <text class="t1" x="440" y="310" style="font-size:17px">生活里：4 个站，从前面的站坐到后面的站，有几种坐法？</text></g>
 <g id="life2" class="st"><text class="t1" x="440" y="338" style="font-size:16px;fill:#475569">东门出发 3 种，学校出发 2 种，公园出发 1 种</text><text class="t1" x="440" y="364" style="font-size:17px" fill="#047857">3 + 2 + 1 = 6 种，和数线段一样</text></g></svg>'''
    lines = [
        L(T, "讲解。六个点，每个点向左一条、向右一条，六个二，一共十二条射线。", pill(0), *[cls(f"#two{k}") for k in range(6)], cls("#e1")),
        L(T, "线段：从第一个点出发五条，然后四条、三条、两条、一条，五加四加三加二加一，一共十五条。", *[cls(f"#ag{i}") for i in range(5)], cls("#e2")),
        L(T, "小结：先定好顺序，一个一个数，不重不漏。", pill(1), pin("先定好顺序，一个一个数，不重不漏。")),
        L(T, "生活里也这样数。三路公交车有四个站，从前面的站坐到后面的站，一共有几种坐法？", cls("#life")),
        L(T, "东门出发三种，学校出发两种，公园出发一种，三加二加一，一共六种，和数线段一样。", cls("#life2")),
        L(T, "线这一部分学完了：看端点，懂无限，会有序数。"),
    ]
    return dict(id='L1P09', title='讲解新题＋本课小结', obj='看懂 6 个点的数法；记住先定顺序、不重不漏。',
                html=page('L1P09', '讲解', 'sum', '新题讲解：6 个点', body, pills=('讲解', '小结')), lines=lines)

PAGES = [p01(), p02(), p03(), p04(), p05(), p06(), p07(), p08(), p09()]
