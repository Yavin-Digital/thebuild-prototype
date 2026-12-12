import asyncio,sys
from playwright.async_api import async_playwright
B="http://localhost:8642/"
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for w,h in [(1440,900),(390,844)]:
      for page in ["index.html","episodes.html","about.html","brand.html"]:
        ctx=await b.new_context(viewport={"width":w,"height":h})
        pg=await ctx.new_page(); errs=[]
        pg.on("console",lambda m: errs.append(m.text) if m.type=="error" else None)
        pg.on("pageerror",lambda e: errs.append(str(e)))
        await pg.goto(B+page,wait_until="networkidle"); await pg.wait_for_timeout(3200)
        await pg.screenshot(path=f"_work/motion/{page[:-5]}-{w}-atf.png")
        await pg.evaluate("scrollTo(0,1400)"); await pg.wait_for_timeout(1500)
        await pg.screenshot(path=f"_work/motion/{page[:-5]}-{w}-s1.png")
        print(w,page,"errs",errs,"docW",await pg.evaluate("document.documentElement.scrollWidth"))
        await ctx.close()
    await b.close()
asyncio.run(main())
