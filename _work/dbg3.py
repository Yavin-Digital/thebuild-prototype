import asyncio
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
    ctx=await b.new_context(viewport={"width":320,"height":568})
    await ctx.add_init_script("document.documentElement.style.setProperty('font-size','200%','important');")
    pg=await ctx.new_page(); await pg.goto("http://localhost:8642/brand.html",wait_until="networkidle")
    r=await pg.evaluate("""()=>[...document.querySelectorAll('body *')].map(e=>{const r=e.getBoundingClientRect();return [Math.round(r.right),e.tagName+'.'+e.className+' "'+(e.textContent||'').trim().slice(0,40)+'"',e.scrollWidth,e.clientWidth]}).filter(x=>x[0]>321||(x[2]>x[3]+2&&x[3]>1)).slice(0,12)""")
    [print(x) for x in r]; await b.close()
asyncio.run(main())
