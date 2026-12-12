import asyncio, sys
from playwright.async_api import async_playwright
B="http://localhost:8642/"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for page,w,h,name,full in [("index.html",1440,900,"home-1440",True),("index.html",390,844,"home-390",True),("episodes.html",1440,900,"episodes-1440",True),("about.html",1440,900,"about-1440",True),("brand.html",1440,900,"brand-1440",True),("index.html",390,844,"home-390-atf",False),("index.html",1440,900,"home-1440-atf",False)]:
            ctx=await b.new_context(viewport={"width":w,"height":h},device_scale_factor=1 if w>1000 else 2, reduced_motion="reduce")
            pg=await ctx.new_page(); await pg.goto(B+page,wait_until="networkidle")
            if full:
                await pg.evaluate("""async()=>{for(let y=0;y<document.body.scrollHeight;y+=600){scrollTo(0,y);await new Promise(r=>setTimeout(r,40))}scrollTo(0,0)}""")
                await pg.wait_for_timeout(300)
            await pg.screenshot(path=f"/workspace/thebuild-prototype/shots/{name}.png",full_page=full)
            await ctx.close()
        await b.close()
asyncio.run(main())
