import asyncio, json
from playwright.async_api import async_playwright
import os, sys
HERE=os.path.dirname(os.path.abspath(__file__))
B='file://'+HERE+'/'
async def open_(b, path):
    pg = await b.new_page(viewport={'width':1000,'height':563}); errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(B+path); await pg.wait_for_timeout(400)
    await pg.evaluate("""()=>{window.__done=0;var R=window.SceneRuntime||(window.SceneRuntime={});var o=R.practiceDone;R.practiceDone=function(){window.__done++;try{o&&o.apply(R,arguments)}catch(e){}};var p=document.getElementById('prac');if(p)p.classList.add('on');}""")
    await pg.wait_for_timeout(450); return pg, errs
async def svgclick(pg, sid, x, y):
    p = await pg.evaluate("""([sid,x,y])=>{var s=document.getElementById(sid);var pt=s.createSVGPoint();pt.x=x;pt.y=y;var q=pt.matrixTransform(s.getScreenCTM());return [q.x,q.y]}""", [sid, x, y])
    await pg.mouse.click(p[0], p[1]); await pg.wait_for_timeout(60)
async def txt(pg, i): return await pg.evaluate(f"document.getElementById('{i}').textContent")
async def done(pg): return await pg.evaluate("window.__done")
async def form(pg, el, vals, opts):
    for k,v in vals.items(): await pg.fill('#in_'+k, str(v))
    for k,j in opts.items(): await pg.click(f'#{el} .opt[data-i="{k}"][data-j="{j}"]')
    await pg.click('#go_'+el); await pg.wait_for_timeout(100)
    return await txt(pg, 'fb_'+el)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); R=[]
        # L1P02 sort
        pg,e = await open_(b,'out/dist/scenes/L1P02.html')
        items = await pg.evaluate("Array.from(document.querySelectorAll('#cards .cd')).length")
        await pg.click('#cards .cd:nth-child(1)'); await pg.click('#bxs .bx[data-k="ray"]'); w=await txt(pg,'smsg')
        ks=['lin','ray','seg','no','lin','ray','no','seg']
        for i,k in enumerate(ks): await pg.click(f'#cards .cd:nth-child({i+1})'); await pg.click(f'#bxs .bx[data-k="{k}"]')
        R.append(('L1P02 sort', items, w, await txt(pg,'smsg'), await done(pg), e))
        # L1P05 tf
        pg,e = await open_(b,'out/dist/scenes/L1P05.html')
        bad = await form(pg,'frm',{}, {'a':0,'b':0,'c':0,'d':1})
        await pg.evaluate("SceneHooks.reset()"); ok = await form(pg,'frm',{}, {'a':1,'b':0,'c':0,'d':1})
        R.append(('L1P05', bad, ok, await done(pg), e))
        # L1P08 num
        pg,e = await open_(b,'out/dist/scenes/L1P08.html')
        bad = await form(pg,'frm',{'r':12,'s':10},{}); ok = await form(pg,'frm',{'r':12,'s':15},{})
        await pg.click('#frm ~ * .hbtn, .hbtn >> nth=1'); h = await pg.evaluate("document.querySelector('.hbox').textContent")
        R.append(('L1P08', bad, ok, h, await done(pg), e))
        # L2P02
        pg,e = await open_(b,'out/dist/scenes/L2P02.html')
        await pg.click('.hbtn >> nth=0'); ov = await pg.evaluate("['ov1','ov2','ov3'].map(i=>document.getElementById(i).classList.contains('on'))")
        bad = await form(pg,'frm',{},{'a':1,'b':1,'c':2}); ok = await form(pg,'frm',{},{'a':1,'b':0,'c':2})
        R.append(('L2P02', ov, bad, ok, await done(pg), e))
        # L2P05 tap
        pg,e = await open_(b,'out/dist/scenes/L2P05.html')
        angs = await pg.evaluate("Array.from(document.querySelectorAll('#phits circle')).map(c=>[+c.getAttribute('cx'),+c.getAttribute('cy')])")
        sys.path.insert(0,HERE); sys.path.insert(0,os.path.join(HERE,'..','..','lib')); from correction_lib import angles_of; import lesson2
        types=[a['t'] for a in angles_of(*lesson2.NEW)]
        ai=[i for i,t in enumerate(types) if t!='R'][0]; await svgclick(pg,'psvg',*angs[ai]); wmsg=await txt(pg,'pmsg')
        for i,t in enumerate(types):
            if t=='R': await svgclick(pg,'psvg',*angs[i])
        R.append(('L2P05', len(types), wmsg, await txt(pg,'pnum'), await txt(pg,'pmsg'), await done(pg), e))
        # L2P08 draw
        pg,e = await open_(b,'out/dist/scenes/L2P08.html')
        await svgclick(pg,'dsvg',400,70); await svgclick(pg,'dsvg',470,300)
        s1 = (await txt(pg,'dnum'), await pg.evaluate("document.getElementById('dfans').children.length"), await txt(pg,'dmsg'), await pg.evaluate("document.getElementById('dghost').getAttribute('opacity')"))
        await svgclick(pg,'dsvg',380,70); await svgclick(pg,'dsvg',382,300); s2=(await txt(pg,'dnum'), await txt(pg,'dmsg'))
        await svgclick(pg,'dsvg',200,70); await svgclick(pg,'dsvg',500,300); s3=await txt(pg,'dmsg')
        await svgclick(pg,'dsvg',561,72); await svgclick(pg,'dsvg',566,300); s4=(await txt(pg,'dnum'), await txt(pg,'dmsg'))
        R.append(('L2P08', s1, s2, s3, s4, await done(pg), e))
        # L3P01
        pg,e = await open_(b,'out/dist/scenes/L3P01.html')
        await pg.click('#side .hbtn >> nth=0'); h=await pg.evaluate("document.querySelector('#side .hbox').classList.contains('on')")
        ok = await form(pg,'frm',{},{'a':1,'b':1,'c':0,'d':0}); R.append(('L3P01', h, ok, await done(pg), e))
        # L3P03
        pg,e = await open_(b,'out/dist/scenes/L3P03.html')
        bad = await form(pg,'frm',{'t':15,'a':15,'o':0},{}); ok = await form(pg,'frm',{'t':15,'a':14,'o':1},{}); R.append(('L3P03', bad, ok, await done(pg), e))
        # L3P05 cut
        pg,e = await open_(b,'out/dist/scenes/L3P05.html')
        await svgclick(pg,'csvg',60,100); await svgclick(pg,'csvg',300+150,100+90); m0=await pg.evaluate("Array.from(document.querySelectorAll('#csvg text.t2')).map(t=>t.textContent)")
        await svgclick(pg,'csvg',60,100); await svgclick(pg,'csvg',210,250)
        await svgclick(pg,'csvg',300,100); await svgclick(pg,'csvg',450,190)
        await svgclick(pg,'csvg',630,100); await svgclick(pg,'csvg',690,160)
        m1=await pg.evaluate("Array.from(document.querySelectorAll('#csvg text.t2')).map(t=>t.textContent)")
        R.append(('L3P05', m0, m1, await txt(pg,'cmsg'), await done(pg), e))
        # L3P07, L3P09
        pg,e = await open_(b,'out/dist/scenes/L3P07.html'); ok=await form(pg,'frm',{'b':15},{'a':1,'c':2}); R.append(('L3P07', ok, await done(pg), e))
        pg,e = await open_(b,'out/dist/scenes/L3P09.html'); ok=await form(pg,'frm',{'a':6,'b':10},{'c':1,'d':1}); R.append(('L3P09', ok, await done(pg), e))
        for r in R: print(r)
        await b.close()
asyncio.run(main())
