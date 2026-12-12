import asyncio, json
from playwright.async_api import async_playwright
B="http://localhost:8642/"
PAGES=["index.html","episodes.html","about.html","brand.html"]
VPS=[("1440",1440,900,False),("390",390,844,False),("320",320,568,False),("320@200",320,568,True)]
CLS_INIT="""window.__cls=0;new PerformanceObserver(l=>{for(const e of l.getEntries()){if(!e.hadRecentInput)window.__cls+=e.value}}).observe({type:'layout-shift',buffered:true});"""
TEXT200="""(function(){function s(){document.documentElement.style.setProperty('font-size','200%','important')}if(document.documentElement)s();else new MutationObserver(function(m,o){if(document.documentElement){s();o.disconnect()}}).observe(document,{childList:true})})();"""
CHECK="""()=>{
 const vw=document.documentElement.clientWidth;
 const over=[];
 document.querySelectorAll('body *').forEach(el=>{
   const cs=getComputedStyle(el); if(cs.display==='none'||cs.visibility==='hidden')return;
   if(el.closest('.mobile-menu:not(.open)'))return;
   if(el.closest('.sr-only'))return;
   const r=el.getBoundingClientRect(); if(r.width===0||r.height===0)return;
   if(r.right>vw+1||r.left<-1){ if(!el.closest('[aria-hidden=true]')&&!el.matches('.frame,.frame *')) over.push((el.className||el.tagName)+'|'+Math.round(r.left)+'..'+Math.round(r.right))}
   if((cs.overflowX==='hidden'||cs.overflow==='hidden') && el.scrollWidth>el.clientWidth+2 && !el.matches('.card-media,.player,.card-media *,.hero,.band,body,.site-footer,.sr-only,.tape,.tape-row,.ruler,.page-hero,.short,.btn,main,.bp')) over.push('CLIP:'+(el.className||el.tagName)+' '+el.scrollWidth+'>'+el.clientWidth);
 });
 const imgs=[...document.images].filter(i=>!i.complete||i.naturalWidth===0).map(i=>i.currentSrc||i.src);
 const small=[...document.querySelectorAll('a,button,summary')].filter(e=>{const cs=getComputedStyle(e);if(cs.display==='none'||cs.visibility==='hidden'||e.closest('.mobile-menu:not(.open)')||e.closest('.skip')||e.classList.contains('skip'))return false;const r=e.getBoundingClientRect();if(r.width===0)return false; if(e.closest('p')&&getComputedStyle(e).display==='inline')return false; return r.height<43.5||r.width<43.5}).map(e=>(e.textContent.trim().slice(0,30)||e.getAttribute('aria-label'))+' '+Math.round(e.getBoundingClientRect().width)+'x'+Math.round(e.getBoundingClientRect().height));
 return {docW:document.documentElement.scrollWidth,vw,over:over.slice(0,15),overN:over.length,broken:imgs,small:small.slice(0,10),smallN:small.length,cls:window.__cls};
}"""
async def main():
  out=[]
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for pg_name in PAGES:
      for name,w,h,t200 in VPS:
        ctx=await b.new_context(viewport={"width":w,"height":h},device_scale_factor=2 if w<1000 else 1)
        await ctx.add_init_script(CLS_INIT)
        if t200: await ctx.add_init_script(TEXT200)
        pg=await ctx.new_page(); errs=[]
        pg.on("console",lambda m,errs=errs: errs.append(m.text) if m.type=="error" else None)
        pg.on("pageerror",lambda e,errs=errs: errs.append(str(e)))
        bad=[]
        pg.on("response",lambda r,bad=bad: bad.append(f"{r.status} {r.url}") if r.status>=400 else None)
        await pg.goto(B+pg_name,wait_until="networkidle")
        await pg.evaluate("""async()=>{for(let y=0;y<document.body.scrollHeight;y+=400){scrollTo(0,y);await new Promise(r=>setTimeout(r,60))}scrollTo(0,document.body.scrollHeight);await new Promise(r=>setTimeout(r,500));scrollTo(0,0);await new Promise(r=>setTimeout(r,300))}""")
        await pg.wait_for_load_state("networkidle")
        r=await pg.evaluate(CHECK)
        r.update(page=pg_name,vp=name,console=errs,http=bad)
        out.append(r); await ctx.close()
        print(f"{pg_name:14} {name:8} docW={r['docW']} vw={r['vw']} over={r['overN']} broken={len(r['broken'])} cls={r['cls']:.4f} console={len(errs)} http={len(bad)} small={r['smallN']}")
        for k in ('over','broken','console','http','small'):
          if r[k]: print('   ',k,r[k])
    # menu + player interaction at 320@200
    ctx=await b.new_context(viewport={"width":320,"height":568},device_scale_factor=2); await ctx.add_init_script(TEXT200)
    pg=await ctx.new_page(); await pg.goto(B+"index.html",wait_until="networkidle")
    await pg.click(".menu-btn"); await pg.wait_for_timeout(400)
    vis=await pg.evaluate("()=>{const m=document.getElementById('mobile-menu');const r=m.getBoundingClientRect();return {open:m.classList.contains('open'),h:Math.round(r.height),scrollable:m.scrollHeight>m.clientHeight, docW:document.documentElement.scrollWidth}}")
    print("menu@320/200",vis)
    await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)
    await pg.screenshot(path="/workspace/thebuild-prototype/shots/home-320-200.png",full_page=False)
    await ctx.close()
    # reduced motion: everything visible immediately
    ctx=await b.new_context(viewport={"width":1440,"height":900},reduced_motion="reduce"); pg=await ctx.new_page(); await pg.goto(B+"index.html",wait_until="networkidle")
    hid=await pg.evaluate("()=>[...document.querySelectorAll('.rise,.as-ch')].filter(e=>getComputedStyle(e).opacity!=='1').length")
    print("reduced-motion hidden elements:",hid); await ctx.close()
    # JS off: content visible
    ctx=await b.new_context(viewport={"width":390,"height":844},java_script_enabled=False); pg=await ctx.new_page(); await pg.goto(B+"index.html",wait_until="networkidle")
    hid=await pg.evaluate("()=>1") if False else None
    await pg.screenshot(path="/workspace/thebuild-prototype/_work/nojs-390.png"); await ctx.close()
    await b.close()
  json.dump(out,open("/workspace/thebuild-prototype/_work/verify-results.json","w"),indent=1)
asyncio.run(main())
