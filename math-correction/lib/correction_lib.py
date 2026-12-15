# 数学改错课组件库：页面骨架、样式、互动引擎（Form / Sort / Tap / Draw / Cut / Seq / Hints）、
# 角的计算（angles_of / marks_svg）和 course.json 的台词写法。用法见 ../SKILL.md 和 ../examples/line-angle/
import json, os

CSS = r"""
body{background:#fff;font-family:"PingFang SC","Microsoft YaHei","Noto Sans SC",system-ui,sans-serif;color:#1E293B}
.s-title{height:52px;display:flex;align-items:center;gap:12px;padding:0 22px;font-size:21px;font-weight:800;border-bottom:2px solid #F1F5F9}
.s-title .no{color:#fff;border-radius:10px;padding:2px 10px;font-size:15px;background:#2563EB}
.s-title .no.fix{background:#EF4444}.s-title .no.new{background:#10B981}.s-title .no.sum{background:#7C3AED}
.s-title .star{color:#F59E0B;font-size:18px;letter-spacing:2px}
.s-art{position:absolute;left:0;top:52px;width:1000px;height:450px;overflow:hidden}
.cam{position:absolute;inset:0}
svg.full{position:absolute;left:0;top:0;width:1000px;height:450px;overflow:visible}
.st{opacity:0;transition:opacity .45s}.st.on{opacity:1}
.fx{opacity:0;transform:translateY(10px);transition:opacity .45s,transform .45s}.fx.on{opacity:1;transform:none}
.gone{opacity:0!important;pointer-events:none}
.dr{stroke-dasharray:1000;stroke-dashoffset:1000;opacity:0;transition:stroke-dashoffset .65s ease,opacity .15s,stroke-width .3s}.dr.on{stroke-dashoffset:0;opacity:1}.dr.cur{stroke-width:7}
.nm{opacity:0;transition:opacity .3s}.nm.on{opacity:1}.nm.cur{fill:#DB2777}
.t1{font-size:19px;font-weight:900}.t2{font-size:16px;font-weight:800;fill:#475569}.t3{font-size:22px;font-weight:900}
.mk{fill:#FBCFE8;stroke:#DB2777;stroke-width:3}
.acute{fill:#BAE6FD;fill-opacity:.85;stroke:#0284C7;stroke-width:2.5}
.obtuse{fill:#FDE68A;fill-opacity:.85;stroke:#B45309;stroke-width:2.5}
.pg{fill:#F8FAFC;stroke:#1E293B;stroke-width:4;stroke-linejoin:round}
.ray{stroke:#EA580C;stroke-width:5;stroke-linecap:round;fill:none}
.lin{stroke:#2563EB;stroke-width:5;stroke-linecap:round;fill:none}
.seg{stroke:#16A34A;stroke-width:5;stroke-linecap:round;fill:none}
.ln{stroke:#1E293B;stroke-width:4;stroke-linecap:round;fill:none}
.kid{stroke:#7C3AED;stroke-width:4;stroke-linecap:round;fill:none}
.x{stroke:#EF4444;stroke-width:5;stroke-linecap:round;fill:none}
.arc{fill:none;stroke:#94A3B8;stroke-width:3}
.lab{font-size:15px;font-weight:900;paint-order:stroke;stroke:#fff;stroke-width:5px}
.card{position:absolute;border-radius:16px;border:3px solid #2563EB;background:#fff;box-sizing:border-box;padding:8px 14px}
.card b{font-size:18px}.card p{margin:4px 0 0;font-size:17px;font-weight:800;line-height:1.45}
.card.orange{border-color:#F59E0B;background:#FFFBEB}.card.red{border-color:#EF4444;background:#FEF2F2}.card.green{border-color:#10B981;background:#ECFDF5}.card.purple{border-color:#7C3AED;background:#F5F3FF}
.wrong{color:#EF4444;font-weight:900}.right{color:#047857;font-weight:900}
#prac{position:absolute;inset:0;background:#fff;z-index:5;opacity:0;pointer-events:none;transition:opacity .4s}#prac.on{opacity:1;pointer-events:auto}
.form{position:absolute}
.fq{font-size:18px;font-weight:900;line-height:1.45;margin:0 0 6px}
.frow{display:flex;align-items:center;flex-wrap:wrap;gap:8px;margin:6px 0;font-size:17px;font-weight:800}
.frow input{width:54px;font-size:19px;font-weight:900;text-align:center;border:3px solid #CBD5E1;border-radius:10px;padding:2px}
.frow input.ok,.opt.ok{border-color:#10B981!important;background:#ECFDF5!important}.frow input.no,.opt.no{border-color:#EF4444!important;background:#FEF2F2!important}
.opt{font-size:16px;font-weight:900;border:2px solid #94A3B8;background:#fff;border-radius:10px;padding:3px 10px;cursor:pointer}
.opt.sel{border-color:#2563EB;background:#DBEAFE}
.go{font-size:17px;font-weight:900;background:#10B981;color:#fff;border:none;border-radius:12px;padding:5px 16px;cursor:pointer}
.hbtns{display:flex;gap:8px;margin-top:6px;flex-wrap:wrap}
.hbtn{font-size:14px;font-weight:900;border:2px solid #7C3AED;color:#7C3AED;background:#F5F3FF;border-radius:10px;padding:3px 9px;cursor:pointer}
.hbtn.used{background:#7C3AED;color:#fff}
.hbox{margin-top:6px;font-size:15px;font-weight:800;line-height:1.5;color:#4C1D95;background:#F5F3FF;border-radius:12px;padding:6px 10px;display:none}
.hbox.on{display:block}
.fb{margin-top:4px;font-size:16px;font-weight:900;min-height:24px;line-height:1.4}
.hit{fill:transparent;cursor:pointer}.hit:hover{fill:rgba(16,185,129,.14)}
.stickers{position:absolute;inset:0;pointer-events:none;z-index:6}
.s-pills{position:absolute;left:0;top:502px;width:1000px;height:60px;display:flex;align-items:center;justify-content:center;gap:14px}
.s-pills span{border:2px solid #E5E7EB;border-radius:999px;padding:6px 16px;font-weight:700;color:#64748B;transition:all .4s}
.s-pills span.on{background:#DBEAFE;border-color:#2563EB;color:#1E3A8A;transform:translateY(-3px) scale(1.06)}
"""

JS_BASE = r"""
var NS='http://www.w3.org/2000/svg';
function $(i){return document.getElementById(i);}
function el(t,a,p){var e=document.createElementNS(NS,t);for(var k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e;}
function on(i,v){var e=typeof i==='string'?$(i):i;if(e)e.classList.toggle('on',!!v);}
function sub(a,b){return[a[0]-b[0],a[1]-b[1]];}function dot(a,b){return a[0]*b[0]+a[1]*b[1];}
function len(a){return Math.hypot(a[0],a[1]);}function U(a){var l=len(a)||1;return[a[0]/l,a[1]/l];}
function f1(n){return(+n).toFixed(1);}
function pts(arr){return arr.map(function(q){return f1(q[0])+','+f1(q[1]);}).join(' ');}
function sqMark(p,u,d,s,parent){s=s||16;return el('polygon',{points:pts([p,[p[0]+u[0]*s,p[1]+u[1]*s],[p[0]+(u[0]+d[0])*s,p[1]+(u[1]+d[1])*s],[p[0]+d[0]*s,p[1]+d[1]*s]]),'class':'mk'},parent);}
function fanMark(p,u,d,cls,txt,parent,r){r=r||28;var a=[p[0]+u[0]*r,p[1]+u[1]*r],b=[p[0]+d[0]*r,p[1]+d[1]*r],cr=u[0]*d[1]-u[1]*d[0];
 el('path',{d:'M'+f1(p[0])+','+f1(p[1])+' L'+f1(a[0])+','+f1(a[1])+' A'+r+','+r+' 0 0 '+(cr>0?1:0)+' '+f1(b[0])+','+f1(b[1])+' Z','class':cls},parent);
 if(txt){var m=U([u[0]+d[0],u[1]+d[1]]);var t=el('text',{x:f1(p[0]+m[0]*(r+22)-15),y:f1(p[1]+m[1]*(r+22)+6),'class':'lab',fill:cls==='acute'?'#0369A1':'#92400E'},parent);t.textContent=txt;}}
function arcMark(p,u,d,r,parent,cls){var a=[p[0]+u[0]*r,p[1]+u[1]*r],b=[p[0]+d[0]*r,p[1]+d[1]*r],cr=u[0]*d[1]-u[1]*d[0];return el('path',{d:'M'+f1(a[0])+','+f1(a[1])+' A'+r+','+r+' 0 0 '+(cr>0?1:0)+' '+f1(b[0])+','+f1(b[1]),'class':cls||'arc'},parent);}
function svgPt(svg,ev){var pt=svg.createSVGPoint();pt.x=ev.clientX;pt.y=ev.clientY;var m=svg.getScreenCTM();if(!m)return null;var s=pt.matrixTransform(m.inverse());return[s.x,s.y];}
function done(){if(window.SceneRuntime)SceneRuntime.practiceDone();}
var RESETS=[],SETS=[];
window.SceneHooks={reset:function(){RESETS.forEach(function(f){f();});},set:function(p,i){SETS.forEach(function(f){f(p,i);});},practiceStart:function(){}};
"""

# 填数 / 选择 / 对错 + 隐藏提示
JS_FORM = r"""
function Form(c){var box=$(c.el);var st;
 function render(){st={sel:{},done:false,tries:0};var h='<div class="fq">'+c.q+'</div>';
  c.items.forEach(function(it){var ob='';if(it.k!=='num')it.opts.forEach(function(o,j){ob+=' <button class="opt" data-i="'+it.id+'" data-j="'+j+'">'+o+'</button>';});
   if(it.pre){h+='<div class="frow" style="flex-wrap:nowrap;align-items:flex-start"><span style="flex:none;display:flex;gap:6px">'+ob+'</span><span>'+it.label+'</span></div>';return;}
   h+='<div class="frow">'+(it.label||'');
   if(it.k==='num')h+=' <input id="in_'+it.id+'" inputmode="numeric" maxlength="4"> '+(it.suffix||'');else h+=ob;
   h+='</div>';});
  h+='<div class="frow"><button class="go" id="go_'+c.el+'">提交</button></div><div class="fb" id="fb_'+c.el+'"></div>';
  var hh='';if(c.hints&&c.hints.length){hh+='<div class="hbtns">';c.hints.forEach(function(x,j){hh+='<button class="hbtn" data-h="'+j+'">'+x.b+'</button>';});hh+='</div><div class="hbox" id="hb_'+c.el+'"></div>';}
  if(c.side){box.innerHTML=h;$(c.side).innerHTML=hh;}else box.innerHTML=h+hh;var hroot=c.side?$(c.side):box;(c.hints||[]).forEach(function(x){(x.show||[]).forEach(function(i){on(i,0);});});
  box.querySelectorAll('.opt').forEach(function(b){b.onclick=function(){if(st.done)return;var i=b.getAttribute('data-i');box.querySelectorAll('.opt[data-i="'+i+'"]').forEach(function(x){x.classList.remove('sel','ok','no');});b.classList.add('sel');st.sel[i]=+b.getAttribute('data-j');};});
  hroot.querySelectorAll('.hbtn').forEach(function(b){b.onclick=function(){var j=+b.getAttribute('data-h');b.classList.add('used');var hb=$('hb_'+c.el);hb.innerHTML=c.hints[j].t;hb.classList.add('on');c.hints.forEach(function(x,k){(x.show||[]).forEach(function(i){on(i,k===j);});});};});
  $('go_'+c.el).onclick=check;}
 function check(){if(st.done)return;st.tries++;var res={},all=true;
  c.items.forEach(function(it){var ok;if(it.k==='num'){var e=$('in_'+it.id);ok=e.value.trim()!==''&&+e.value===it.ans;e.className=ok?'ok':'no';}
   else{var j=st.sel[it.id];ok=j===it.ans;box.querySelectorAll('.opt[data-i="'+it.id+'"]').forEach(function(b){b.classList.remove('ok','no');if(+b.getAttribute('data-j')===j)b.classList.add(ok?'ok':'no');});}
   res[it.id]=ok;if(!ok)all=false;});
  var fb=$('fb_'+c.el);if(all){st.done=true;fb.style.color='#047857';fb.innerHTML=c.ok;done();}else{fb.style.color='#B91C1C';fb.innerHTML=(c.bad&&c.bad(res))||'还有不对的，再想想；可以点提示。';}}
 RESETS.push(render);render();}
"""

# 只有提示按钮（不带提交），用于自带判定的互动
JS_HINTS = r"""
function Hints(c){function render(){var h='<div class="hbtns">';c.hints.forEach(function(x,j){h+='<button class="hbtn" data-h="'+j+'">'+x.b+'</button>';});h+='</div><div class="hbox"></div>';$(c.el).innerHTML=h;
  c.hints.forEach(function(x){(x.show||[]).forEach(function(i){on(i,0);});});
  $(c.el).querySelectorAll('.hbtn').forEach(function(b){b.onclick=function(){var j=+b.getAttribute('data-h');b.classList.add('used');var hb=$(c.el).querySelector('.hbox');hb.innerHTML=c.hints[j].t;hb.classList.add('on');c.hints.forEach(function(x,k){(x.show||[]).forEach(function(i){on(i,k===j);});});};});}
 RESETS.push(render);render();}
"""

# 顺序动画：[data-seq=名字][data-i=序号] 的元素一个一个出现
JS_SEQ = r"""
var SEQT=[];
function seqAll(name){return [].slice.call(document.querySelectorAll('[data-seq="'+name+'"]'));}
function seqRun(name,ms,inst){var els=seqAll(name);els.forEach(function(e){var i=+e.getAttribute('data-i');if(inst||!ms){e.classList.add('on');e.classList.remove('cur');return;}
  SEQT.push(setTimeout(function(){els.forEach(function(x){x.classList.remove('cur');});e.classList.add('on');seqAll(name).forEach(function(x){if(x.getAttribute('data-i')===String(i))x.classList.add('cur');});},i*ms));});
 if(!inst&&ms){var mx=0;els.forEach(function(e){mx=Math.max(mx,+e.getAttribute('data-i'));});SEQT.push(setTimeout(function(){els.forEach(function(x){x.classList.remove('cur');});},(mx+1)*ms));}}
RESETS.push(function(){SEQT.forEach(clearTimeout);SEQT=[];[].forEach.call(document.querySelectorAll('[data-seq]'),function(e){e.classList.remove('on','cur');});});
SETS.push(function(p,inst){if(p.seq)(Array.isArray(p.seq)?p.seq:[p.seq]).forEach(function(n){seqRun(n,p.ms||800,inst);});});
"""

# 分一分：点卡片，再点盒子
JS_SORT = r"""
function Sort(c){var sel=-1,left=0;
 function render(){var cards=$(c.cards);cards.innerHTML='';sel=-1;left=c.items.length;document.querySelectorAll('#'+c.boxes+' .in').forEach(function(e){e.innerHTML='';});$(c.msg).textContent=c.tip;$(c.msg).style.color='#475569';
  c.items.forEach(function(it,i){var d=document.createElement('div');d.className='cd';d.innerHTML='<svg viewBox="0 0 120 56">'+it.svg+'</svg><span>第 '+(i+1)+' 条</span>';d.onclick=function(){cards.querySelectorAll('.cd').forEach(function(x){x.classList.remove('sel');});d.classList.add('sel');sel=i;};cards.appendChild(d);});}
 document.querySelectorAll('#'+c.boxes+' .bx').forEach(function(bx){bx.onclick=function(){var m=$(c.msg);if(sel<0){m.textContent='先点上面的一条线';return;}var it=c.items[sel],card=$(c.cards).children[sel];
  if(bx.getAttribute('data-k')===it.k){var s=document.createElementNS(NS,'svg');s.setAttribute('viewBox','0 0 120 56');s.innerHTML=it.svg;bx.querySelector('.in').appendChild(s);card.classList.remove('sel');card.classList.add('done');sel=-1;left--;m.style.color='#047857';m.textContent='对！'+it.why;if(!left){m.textContent=c.ok;done();}}
  else{bx.classList.remove('bad');void bx.offsetWidth;bx.classList.add('bad');m.style.color='#B91C1C';m.textContent=it.hint||'再看看：先问直不直，再数线头上的小圆点';}};});
 RESETS.push(render);render();}
"""

# 点出每一个直角（角已标好）
JS_TAP = r"""
function Tap(c){var found=0,nA=0,nO=0,fin=false,total=c.angles.filter(function(a){return a.t==='R';}).length;
 function cnt(){$(c.num).textContent=found;if(c.numA)$(c.numA).textContent=nA;if(c.numO)$(c.numO).textContent=nO;}
 function other(a){a.done=1;fanMark(a.p,a.u,a.v,a.t==='A'?'acute':'obtuse',a.t==='A'?'锐角':'钝角',$(c.marks),20);if(a.t==='A')nA++;else nO++;}
 function render(){$(c.arcs).innerHTML=$(c.marks).innerHTML=$(c.hits).innerHTML='';found=nA=nO=0;fin=false;cnt();$(c.msg).style.color='#475569';$(c.msg).textContent=c.tip;
  c.angles.forEach(function(a){a.done=0;arcMark(a.p,a.u,a.v,22,$(c.arcs));var b=U([a.u[0]+a.v[0],a.u[1]+a.v[1]]);
   var h=el('circle',{cx:f1(a.p[0]+b[0]*20),cy:f1(a.p[1]+b[1]*20),r:17,'class':'hit'},$(c.hits));
   h.addEventListener('click',function(){if(a.done||fin)return;var m=$(c.msg);
    if(a.t==='R'){a.done=1;found++;sqMark(a.p,a.u,a.v,15,$(c.marks));m.style.color='#047857';m.textContent='对，和直角尺正好重合，是直角。还有吗？';
     if(found===total){fin=true;c.angles.forEach(function(x){if(!x.done)other(x);});m.textContent=c.ok;done();}}
    else{other(a);m.style.color=a.t==='A'?'#0369A1':'#B45309';m.textContent=a.t==='A'?'这是锐角：比直角小，不数。已经涂成蓝色。':'这是钝角：比直角大，不数。已经涂成黄色。';}
    cnt();});});}
 RESETS.push(render);render();}
"""

# 在多边形里画一条线段：垂直出直角，不垂直标出锐角和钝角
JS_DRAW = r"""
function Draw(c){var V=c.V,E=V.map(function(v,i){return[i,(i+1)%V.length];}),N=V.length,P=null,Q=null,fin=false,svg=$(c.svg),SN=Math.sin(5*Math.PI/180);
 function near(pt){var best=null;V.forEach(function(v,i){var d=len(sub(pt,v));if(d<16&&(!best||d<best.d))best={d:d,p:v.slice(),vtx:i,e:-1};});if(best)return best;
  E.forEach(function(e,i){var a=V[e[0]],b=V[e[1]],ab=sub(b,a),t=Math.max(0,Math.min(1,dot(sub(pt,a),ab)/dot(ab,ab))),q=[a[0]+ab[0]*t,a[1]+ab[1]*t],d=len(sub(pt,q));if(d<24&&(!best||d<best.d))best={d:d,p:q,vtx:-1,e:i};});return best;}
 function dirs(X){if(X.vtx>=0){var i=X.vtx;return[U(sub(V[(i+1)%N],V[i])),U(sub(V[(i+N-1)%N],V[i]))];}var e=E[X.e],u=U(sub(V[e[1]],V[e[0]]));return[u,[-u[0],-u[1]]];}
 function edges(X){return X.vtx>=0?[X.vtx,(X.vtx+N-1)%N]:[X.e];}
 function foot(A,B){var r=null;edges(B).forEach(function(ei){if(r)return;var a=V[E[ei][0]],b=V[E[ei][1]],ab=sub(b,a),t=dot(sub(A.p,a),ab)/dot(ab,ab);if(t<-0.001||t>1.001)return;var f=[a[0]+ab[0]*t,a[1]+ab[1]*t];if(len(sub(f,A.p))>30)r={p:f,ei:ei};});return r;}
 function snap(A,B){var f=foot(A,B);if(!f)return false;var d=U(sub(B.p,A.p)),w=U(sub(f.p,A.p));if(Math.abs(d[0]*w[1]-d[1]*w[0])>SN)return false;var nb=near(f.p);B.p=f.p;B.vtx=nb&&nb.vtx>=0?nb.vtx:-1;B.e=B.vtx>=0?-1:f.ei;return true;}
 function clear(){$(c.fans).innerHTML=$(c.marks).innerHTML=$(c.dots).innerHTML='';$(c.ghost).setAttribute('opacity',0);['x1','y1','x2','y2'].forEach(function(k){$(c.seg).setAttribute(k,0);});}
 function dotAt(p){el('circle',{cx:f1(p[0]),cy:f1(p[1]),r:8,fill:'#111827'},$(c.dots));}
 function reset(){P=Q=null;fin=false;clear();$(c.num).textContent=c.base.length;$(c.msg).style.color='#475569';$(c.msg).textContent='在边上点第一个点，再点另一条边上的第二个点';}
 svg.addEventListener('click',function(ev){if(fin)return;var sp=svgPt(svg,ev);if(!sp)return;var hit=near(sp),m=$(c.msg);if(!hit){m.textContent='要点在图形的边上哦';return;}
  if(!P||Q){reset();P=hit;dotAt(P.p);m.textContent='再点另一条边上的第二个点';return;}
  if(edges(P).some(function(e){return edges(hit).indexOf(e)>=0;})){m.textContent='第二个点要在另一条边上';return;}
  Q=hit;snap(P,Q)||snap(Q,P);clear();$(c.seg).setAttribute('x1',f1(P.p[0]));$(c.seg).setAttribute('y1',f1(P.p[1]));$(c.seg).setAttribute('x2',f1(Q.p[0]));$(c.seg).setAttribute('y2',f1(Q.p[1]));dotAt(P.p);dotAt(Q.p);
  var n=0,bad=0,usedBase=false;[[P,Q],[Q,P]].forEach(function(pr){var X=pr[0],d=U(sub(pr[1].p,X.p));if(X.vtx>=0&&c.base.indexOf(X.vtx)>=0)usedBase=true;
   dirs(X).forEach(function(u){var k=dot(u,d);if(Math.abs(k)<0.02){n++;sqMark(X.p,u,d,16,$(c.marks));}else if(k>0){bad++;fanMark(X.p,u,d,'acute','锐角',$(c.fans));}else{bad++;fanMark(X.p,u,d,'obtuse','钝角',$(c.fans));}});});
  c.base.forEach(function(i){if(!((P.vtx===i)||(Q.vtx===i)))n++;});$(c.num).textContent=n;
  if(usedBase){m.style.color='#B45309';m.textContent='别从原来的直角角落出发，那样会把直角分开。换个地方。';return;}
  if(n===c.target){fin=true;m.style.color='#047857';m.textContent=c.ok;done();return;}
  if(bad){var A=foot(P,Q)?P:Q,B=A===P?Q:P,f=foot(A,B);if(f){$(c.ghost).setAttribute('x1',f1(A.p[0]));$(c.ghost).setAttribute('y1',f1(A.p[1]));$(c.ghost).setAttribute('x2',f1(f.p[0]));$(c.ghost).setAttribute('y2',f1(f.p[1]));$(c.ghost).setAttribute('opacity',1);}}
  m.style.color='#B45309';m.textContent=(c.say&&c.say(n,bad))||('现在 '+n+' 个直角。');});
 if(c.redo)$(c.redo).onclick=reset;RESETS.push(reset);reset();}
"""

# 正方形只剪一刀：算剩下的大块有几个直角、锐角、钝角
JS_CUT = r"""
function Cut(c){var S=c.S;
 function make(k){var g=$(c.ids[k]),o=c.org[k],sz=c.size,V=[[o[0],o[1]],[o[0]+sz,o[1]],[o[0]+sz,o[1]+sz],[o[0],o[1]+sz]],st={P:null,Q:null,ok:false};
  var lay=el('g',{},g),out=el('text',{x:o[0],y:o[1]+sz+28,'class':'t2'},g);
  function near(pt){var best=null;V.forEach(function(v,i){var d=len(sub(pt,v));if(d<14&&(!best||d<best.d))best={d:d,p:v.slice(),v:i,e:-1};});if(best)return best;
   for(var i=0;i<4;i++){var a=V[i],b=V[(i+1)%4],ab=sub(b,a),t=Math.max(0,Math.min(1,dot(sub(pt,a),ab)/dot(ab,ab))),q=[a[0]+ab[0]*t,a[1]+ab[1]*t],d=len(sub(pt,q));if(d<20&&(!best||d<best.d))best={d:d,p:q,v:-1,e:i,t:t};}return best;}
  function pos(X){return X.v>=0?X.v:X.e+X.t;}
  function split(a,b){var A=pos(a),B=pos(b),list=V.map(function(v,i){return{p:v,q:i};}).filter(function(x){return Math.abs(x.q-A)>1e-6&&Math.abs(x.q-B)>1e-6;});
   list.push({p:a.p,q:A,tag:'a'});list.push({p:b.p,q:B,tag:'b'});list.sort(function(x,y){return x.q-y.q;});
   function walk(from,to){var i0=list.findIndex(function(x){return x.tag===from;}),n=list.length,r=[];for(var k=0;k<n;k++){var x=list[(i0+k)%n];r.push(x.p);if(x.tag===to)break;}return r;}
   return[walk('a','b'),walk('b','a')];}
  function area(P){var s=0;for(var i=0;i<P.length;i++){var a=P[i],b=P[(i+1)%P.length];s+=a[0]*b[1]-b[0]*a[1];}return Math.abs(s)/2;}
  function kinds(P){var r={R:0,A:0,O:0},Q=[];P.forEach(function(p,i){var pr=P[(i+P.length-1)%P.length],nx=P[(i+1)%P.length],u=U(sub(pr,p)),w=U(sub(nx,p)),ang=Math.acos(Math.max(-1,Math.min(1,dot(u,w))))*180/Math.PI;if(ang>179)return;Q.push([p,u,w,ang]);if(Math.abs(ang-90)<2.5)r.R++;else if(ang<90)r.A++;else r.O++;});r.list=Q;return r;}
  function reset(){st={P:null,Q:null,ok:false};lay.innerHTML='';out.textContent=c.req[k];out.setAttribute('fill','#475569');}
  var rb=el('g',{style:'cursor:pointer'},g);el('rect',{x:o[0],y:o[1]+sz+38,width:64,height:28,rx:9,fill:'#fff',stroke:'#94A3B8','stroke-width':2},rb);var rt=el('text',{x:o[0]+32,y:o[1]+sz+58,'text-anchor':'middle','font-size':15,'font-weight':900,fill:'#334155'},rb);rt.textContent='重画';
  rb.addEventListener('click',function(ev){ev.stopPropagation();if(st.ok){S.okN=Math.max(0,S.okN-1);}reset();$(c.msg).style.color='#475569';$(c.msg).textContent=c.tip;});
  g.addEventListener('click',function(ev){if(st.ok)return;var sp=svgPt($(c.svg),ev);if(!sp)return;var h=near(sp);if(!h)return;
   if(!st.P||st.Q){lay.innerHTML='';st.P=h;st.Q=null;el('circle',{cx:f1(h.p[0]),cy:f1(h.p[1]),r:6,fill:'#111827'},lay);out.textContent='再点刀口的另一头';out.setAttribute('fill','#475569');return;}
   var a=pos(st.P),b=pos(h);if(Math.abs(a-b)<0.02){return;}
   var sameEdge=(st.P.v<0&&h.v<0&&st.P.e===h.e)||(st.P.v>=0&&h.v>=0&&(Math.abs(st.P.v-h.v)===1||Math.abs(st.P.v-h.v)===3))||(st.P.v>=0&&h.v<0&&(h.e===st.P.v||(h.e+1)%4===st.P.v))||(h.v>=0&&st.P.v<0&&(st.P.e===h.v||(st.P.e+1)%4===h.v));
   if(sameEdge){out.textContent='刀口两头不能在同一条边上';out.setAttribute('fill','#B91C1C');return;}
   st.Q=h;var sp2=split(st.P,st.Q),p1=sp2[0],p2=sp2[1],keep=area(p1)>=area(p2)-0.5?p1:p2,cutp=keep===p1?p2:p1;
   el('polygon',{points:pts(cutp),fill:'#FECACA','fill-opacity':.8,stroke:'#EF4444','stroke-width':2,'stroke-dasharray':'6 5'},lay);
   el('line',{x1:f1(st.P.p[0]),y1:f1(st.P.p[1]),x2:f1(h.p[0]),y2:f1(h.p[1]),stroke:'#7C3AED','stroke-width':4},lay);
   var r=kinds(keep);r.list.forEach(function(q){if(Math.abs(q[3]-90)<2.5)sqMark(q[0],q[1],q[2],11,lay);else fanMark(q[0],q[1],q[2],q[3]<90?'acute':'obtuse','',lay,16);});
   var want=c.want[k],ok=r.R===want[0]&&r.A===want[1]&&r.O===want[2];
   out.textContent='直角'+r.R+' 锐角'+r.A+' 钝角'+r.O+' ';out.setAttribute('fill',ok?'#047857':'#475569');var ts=el('tspan',{fill:ok?'#047857':'#EF4444','font-size':ok?18:19,'font-weight':900},out);ts.textContent=ok?'✓':'✗ 再试';
   if(ok){st.ok=true;S.okN++;if(S.okN===3){$(c.msg).style.color='#047857';$(c.msg).textContent=c.okMsg;done();}}else{$(c.msg).style.color='#B45309';$(c.msg).textContent=c.say(k,r);}});
  RESETS.push(reset);reset();}
 RESETS.push(function(){S.okN=0;$(c.msg).style.color='#475569';$(c.msg).textContent=c.tip;});
 for(var k=0;k<3;k++)make(k);}
"""

SORT_CSS = r"""
.cds{position:absolute;display:flex;gap:10px}
.cd{width:106px;height:88px;border:3px solid #CBD5E1;border-radius:14px;background:#fff;cursor:pointer;display:flex;flex-direction:column;align-items:center;justify-content:center;transition:all .25s}
.cd svg{width:96px;height:46px;overflow:visible}.cd span{font-size:13px;font-weight:800;color:#94A3B8}
.cd.sel{border-color:#10B981;box-shadow:0 0 0 4px #A7F3D0;transform:translateY(-4px)}.cd.done{opacity:.25;pointer-events:none}
.bxs{position:absolute;display:flex;gap:14px}
.bx{flex:1;height:130px;border:3px solid;border-radius:16px;box-sizing:border-box;padding:6px;cursor:pointer;display:flex;flex-direction:column;align-items:center}
.bx b{font-size:20px}.bx .in{display:flex;flex-wrap:wrap;gap:3px;justify-content:center;margin-top:3px}.bx .in svg{width:78px;height:34px;overflow:visible}
.bx.bad{animation:shake .4s}@keyframes shake{25%{transform:translateX(-8px)}75%{transform:translateX(8px)}}
"""

def page(pid, badge, badge_cls, title, body, js='', modules=(), pills=(), prac='', extra_css='', star=''):
    mods = {'seq': JS_SEQ, 'hints': JS_HINTS, 'form': JS_FORM, 'sort': JS_SORT, 'tap': JS_TAP, 'draw': JS_DRAW, 'cut': JS_CUT}
    js_all = JS_BASE + ''.join(mods[m] for m in modules) + '\n(function(){\n' + js + '\n})();'
    css = CSS + (SORT_CSS if 'sort' in modules else '') + extra_css
    pills_html = ''.join(f'<span>{p}</span>' for p in pills)
    star_html = f'<span class="star">{star}</span>' if star else ''
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{pid}</title>
<style>{css}</style>
</head>
<body>
<div id="stage">
  <div class="s-title"><span class="no {badge_cls}">{badge}</span>{title}{star_html}</div>
  <div class="s-art">
    <div class="cam">
{body}
    </div>
{prac}
    <div class="stickers"></div>
  </div>
  <div class="s-pills">{pills_html}</div>
</div>
<script type="application/json" id="scene-data">/*__SCENE_DATA__*/</script>
<script>{js_all}</script>
<script>
/*__RUNTIME__*/
</script>
</body>
</html>
"""

# ---- 台词写法 ----
T, S = 0, 1
def L(a, text, *cues, **kw):
    d = {"agentIndex": a, "text": text, "cues": list(cues)}; d.update(kw); return d
def cls(sel, add='on'): return {"r": 0, "t": "cls", "sel": sel, "add": add}
def stk(pos, kind, text): return {"r": 0, "t": "stk", "pos": pos, "kind": kind, "text": text}
def pin(text): return {"r": 0, "t": "pin", "text": text}
def pill(i): return {"r": 0, "t": "pill", "v": i}
def w(**v): return {"r": 0, "t": "w", "v": v}
def clr(**k): c = {"r": 0, "t": "clr"}; c.update(k); return c

COLORS = {"concept": {"color": "#2563EB", "label": "概念"}, "case": {"color": "#F59E0B", "label": "案例"}, "pitfall": {"color": "#EF4444", "label": "误区"},
          "practice": {"color": "#10B981", "label": "练习"}, "conclusion": {"color": "#7C3AED", "label": "结论"}, "think": {"color": "#0EA5E9", "label": "思考"}}
AGENTS = [{"name": "爸爸老师", "role": "teacher", "lead": True, "color": "#2563EB", "voice": "aiden", "persona": "孩子的爸爸当老师，说话慢，先让孩子说出想法再纠正。"},
          {"name": "小宇同学", "role": "student", "color": "#F59E0B", "voice": "vivian", "persona": "三年级男孩，说出作业里真实犯过的错误想法。"}]

def write_course(outdir, title, minutes, desc, pages, agents=None, audience='小学三年级（人教版三年级上册第五单元《线和角》）'):
    os.makedirs(os.path.join(outdir, 'scenes_src'), exist_ok=True)
    scenes, n = [], 0
    for p in pages:
        open(os.path.join(outdir, 'scenes_src', p['id'] + '.html'), 'w', encoding='utf-8').write(p['html'])
        for l in p['lines']:
            n += 1; l['n'] = n
        scenes.append({"id": p['id'], "title": p['title'], "type": "interactive", "objective": p['obj'], "lines": p['lines']})
    course = {"title": title, "audience": audience, "minutes": minutes, "mode": "practice", "thinkSec": 10,
              "description": desc, "colorSystem": COLORS, "agents": agents or AGENTS, "scenes": scenes}
    json.dump(course, open(os.path.join(outdir, 'course.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(title, 'pages', len(pages), 'lines', n, 'chars', sum(len(l['text']) for s in scenes for l in s['lines']))

# ---- 图形里所有的角（三年级口径：相邻两条边组成、开口朝图形里面、小于平角） ----
import math
def _pip(pt, poly):
    x, y = pt; ins = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: ins = not ins
    return ins

def angles_of(poly, segs):
    """poly: 外轮廓顶点；segs: 额外线段 [(p,q)]。返回 [{p,u,v,t,deg}]"""
    lines = [(poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly))] + list(segs)
    nodes = []
    for a, b in lines:
        for q in (a, b):
            if not any(abs(q[0] - n[0]) < .5 and abs(q[1] - n[1]) < .5 for n in nodes): nodes.append(tuple(q))
    def on(n, a, b):
        ab = (b[0] - a[0], b[1] - a[1]); an = (n[0] - a[0], n[1] - a[1]); L2 = ab[0] ** 2 + ab[1] ** 2
        t = (an[0] * ab[0] + an[1] * ab[1]) / L2; cr = abs(an[0] * ab[1] - an[1] * ab[0]) / math.sqrt(L2)
        return cr < .8 and -1e-6 <= t <= 1 + 1e-6, t
    out = []
    for n in nodes:
        dirs = []
        for a, b in lines:
            ok, t = on(n, a, b)
            if not ok: continue
            L = math.hypot(b[0] - a[0], b[1] - a[1]); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
            if t < 1 - 1e-3: dirs.append(u)
            if t > 1e-3: dirs.append((-u[0], -u[1]))
        dirs.sort(key=lambda d: math.atan2(d[1], d[0]))
        for i in range(len(dirs)):
            u, v = dirs[i], dirs[(i + 1) % len(dirs)]
            a1, a2 = math.atan2(u[1], u[0]), math.atan2(v[1], v[0])
            d = (a2 - a1) % (2 * math.pi)
            if len(dirs) == 1 or d > math.pi - 1e-3 or d < 1e-3: continue
            mid = a1 + d / 2; probe = (n[0] + math.cos(mid) * 6, n[1] + math.sin(mid) * 6)
            if not _pip(probe, poly): continue
            deg = math.degrees(d); t = 'R' if abs(deg - 90) < 1 else ('A' if deg < 90 else 'O')
            out.append({'p': [round(n[0], 1), round(n[1], 1)], 'u': [round(u[0], 4), round(u[1], 4)], 'v': [round(v[0], 4), round(v[1], 4)], 't': t, 'deg': round(deg)})
    return out

def count(angs): return {k: sum(1 for a in angs if a['t'] == k) for k in 'RAO'}

def marks_svg(angs, only=None, r=20, cls_r='mk', fan=True, labels=False):
    """静态标记：直角画小方块，其余画扇形（锐角蓝、钝角黄）"""
    s = ''
    for a in angs:
        if only and a['t'] not in only: continue
        p, u, v = a['p'], a['u'], a['v']
        if a['t'] == 'R':
            q = 15; s += f'<polygon class="{cls_r}" points="{p[0]},{p[1]} {p[0]+u[0]*q:.1f},{p[1]+u[1]*q:.1f} {p[0]+(u[0]+v[0])*q:.1f},{p[1]+(u[1]+v[1])*q:.1f} {p[0]+v[0]*q:.1f},{p[1]+v[1]*q:.1f}"/>'
        elif fan:
            A = (p[0] + u[0] * r, p[1] + u[1] * r); B = (p[0] + v[0] * r, p[1] + v[1] * r); cr = u[0] * v[1] - u[1] * v[0]
            s += f'<path class="{"acute" if a["t"]=="A" else "obtuse"}" d="M{p[0]},{p[1]} L{A[0]:.1f},{A[1]:.1f} A{r},{r} 0 0 {1 if cr>0 else 0} {B[0]:.1f},{B[1]:.1f} Z"/>'
            if labels:
                m = (u[0] + v[0], u[1] + v[1]); ml = math.hypot(*m) or 1
                s += f'<text class="lab" style="font-size:13px" text-anchor="middle" x="{p[0]+m[0]/ml*(r+17):.0f}" y="{p[1]+m[1]/ml*(r+17)+5:.0f}" fill="{"#0369A1" if a["t"]=="A" else "#92400E"}">{"锐角" if a["t"]=="A" else "钝角"}</text>'
    return s

def arcs_svg(angs, r=22, color='#94A3B8'):
    s = ''
    for a in angs:
        p, u, v = a['p'], a['u'], a['v']; A = (p[0] + u[0] * r, p[1] + u[1] * r); B = (p[0] + v[0] * r, p[1] + v[1] * r); cr = u[0] * v[1] - u[1] * v[0]
        s += f'<path d="M{A[0]:.1f},{A[1]:.1f} A{r},{r} 0 0 {1 if cr>0 else 0} {B[0]:.1f},{B[1]:.1f}" fill="none" stroke="{color}" stroke-width="3"/>'
    return s

def fig_svg(poly, segs, sw=4):
    s = f'<polygon class="pg" style="stroke-width:{sw}" points="{" ".join(f"{x},{y}" for x, y in poly)}"/>'
    for a, b in segs: s += f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#1E293B" stroke-width="{sw}" stroke-linecap="round"/>'
    return s
