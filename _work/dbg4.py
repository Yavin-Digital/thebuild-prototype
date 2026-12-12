import asyncio
from playwright.async_api import async_playwright
T="""(function(){function s(){document.documentElement.style.setProperty('font-size','200%','important')}if(document.documentElement)s();else new MutationObserver(function(m,o){if(document.documentElement){s();o.disconnect()}}).observe(document,{childList:true})})();"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
    ctx=await b.new_context(viewport={"width":320,"height":568},device_scale_factor=2); await ctx.add_init_script(T)
    for name in ["index.html","episodes.html","about.html","brand.html"]:
     pg=await ctx.new_page(); await pg.goto("http://localhost:8642/"+name,wait_until="networkidle")
     await pg.evaluate("""async()=>{for(let y=0;y<document.body.scrollHeight;y+=400){scrollTo(0,y);await new Promise(r=>setTimeout(r,60))}scrollTo(0,0)}""")
     r=await pg.evaluate("""()=>{const o=[];document.querySelectorAll('*').forEach(e=>{const r=e.getBoundingClientRect();if(r.right>320.5)o.push([Math.round(r.right*10)/10,e.tagName+'.'+e.className,getComputedStyle(e).transform])});return [document.documentElement.scrollWidth,o.slice(0,15)]}""")
     print(name,r)
    await b.close()
asyncio.run(main())
