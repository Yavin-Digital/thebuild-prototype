import asyncio
from playwright.async_api import async_playwright
H='<div style="width:100%;font:600 8px Figtree,Arial,sans-serif;letter-spacing:.14em;text-transform:uppercase;color:#666259;padding:0 0.6in;display:flex;justify-content:space-between"><span>The Build &mdash; Brand Guide</span><span>Prepared by The Tribe Maker</span></div>'
F='<div style="width:100%;font:500 8px Figtree,Arial,sans-serif;color:#666259;padding:0 0.6in;display:flex;justify-content:space-between"><span>mike@thetribemaker.com</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        ctx=await b.new_context(reduced_motion="reduce"); pg=await ctx.new_page()
        await pg.goto("http://localhost:8642/brand.html",wait_until="networkidle")
        await pg.emulate_media(media="print")
        await pg.pdf(path="TheBuild-Brand-Standards.pdf",format="Letter",print_background=True,display_header_footer=True,header_template=H,footer_template=F,margin={"top":"0.75in","bottom":"0.7in","left":"0.6in","right":"0.6in"})
        await b.close()
asyncio.run(main())
