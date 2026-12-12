import asyncio
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for page in ["brand.html","episodes.html"]:
      ctx=await b.new_context(viewport={"width":320,"height":568})
      await ctx.add_init_script("document.addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');s.textContent='html{font-size:200%!important}';document.head.appendChild(s)});")
      pg=await ctx.new_page(); await pg.goto("http://localhost:8642/"+page,wait_until="networkidle")
      r=await pg.evaluate("""()=>{const vw=320;return [...document.querySelectorAll('body *')].map(e=>{const r=e.getBoundingClientRect();return [r.right,e.tagName+'.'+e.className+' "'+(e.textContent||'').trim().slice(0,40)+'"',e.scrollWidth,e.clientWidth]}).filter(x=>x[0]>321||x[2]>x[3]+2&&x[3]>0).slice(0,12)}""")
      print(page); [print('  ',x) for x in r]
      await ctx.close()
    await b.close()
asyncio.run(main())
