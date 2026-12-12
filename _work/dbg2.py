import asyncio
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for run in range(2):
      ctx=await b.new_context(viewport={"width":320,"height":568})
      await ctx.add_init_script("""window.__s=[];new PerformanceObserver(l=>{for(const e of l.getEntries()){window.__s.push([e.value.toFixed(3),Math.round(e.startTime),e.sources.map(s=>(s.node&&(s.node.className||s.node.nodeName))+' '+JSON.stringify(s.previousRect)+'->'+JSON.stringify(s.currentRect)).join(' | ')])}}).observe({type:'layout-shift',buffered:true});""")
      await ctx.add_init_script("document.addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');s.textContent='html{font-size:200%!important}';document.head.appendChild(s)});")
      pg=await ctx.new_page(); await pg.goto("http://localhost:8642/about.html",wait_until="networkidle")
      await pg.evaluate("""async()=>{for(let y=0;y<document.body.scrollHeight;y+=400){scrollTo(0,y);await new Promise(r=>setTimeout(r,60))}}""")
      print(await pg.evaluate("window.__s"))
      print(await pg.evaluate("()=>[...document.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>321).map(e=>e.tagName+'.'+e.className).slice(0,5)"))
      await ctx.close()
    ctx=await b.new_context(viewport={"width":1440,"height":900}); pg=await ctx.new_page(); await pg.goto("http://localhost:8642/about.html")
    print(await pg.evaluate("()=>[...document.querySelectorAll('a,button,summary')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&(r.height<43.5||r.width<43.5)&&getComputedStyle(e).visibility!=='hidden'}).map(e=>e.outerHTML.slice(0,120))"))
    await b.close()
asyncio.run(main())
