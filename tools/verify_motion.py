"""Motion QA for The Build: animation systems are live, CLS stays 0 on slow/blocked fonts,
reduced motion / print / JS-off / failsafe all show the finished page."""
import asyncio, json
from playwright.async_api import async_playwright
B = "http://localhost:8642/"
PAGES = ["index.html", "episodes.html", "about.html", "brand.html"]
CLS_INIT = """window.__cls=0;window.__shifts=[];new PerformanceObserver(l=>{for(const e of l.getEntries()){if(!e.hadRecentInput){window.__cls+=e.value;window.__shifts.push([e.value,(e.sources||[]).map(s=>s.node&&(s.node.className||s.node.nodeName)).join('|')])}}}).observe({type:'layout-shift',buffered:true});"""
SCROLL = """async()=>{for(let y=0;y<document.body.scrollHeight;y+=350){scrollTo(0,y);await new Promise(r=>setTimeout(r,70))}scrollTo(0,document.body.scrollHeight);await new Promise(r=>setTimeout(r,600));scrollTo(0,0);await new Promise(r=>setTimeout(r,400))}"""
R = {}
def log(k, v):
    R[k] = v; print(f"{k}: {v}")

async def cls_run(b, page, w, h, mode):
    ctx = await b.new_context(viewport={"width": w, "height": h})
    await ctx.add_init_script(CLS_INIT)
    if mode == "slow":
        async def slow(route):
            await asyncio.sleep(2.5); await route.continue_()
        await ctx.route("**/*.woff2", slow)
    elif mode == "blocked":
        await ctx.route("**/*.woff2", lambda r: r.abort())
    pg = await ctx.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" and "woff2" not in m.text and "Failed to load resource" not in m.text else None)
    await pg.goto(B + page, wait_until="load"); await pg.wait_for_timeout(3200 if mode == "slow" else 1200)
    await pg.evaluate(SCROLL)
    r = await pg.evaluate("({cls:window.__cls,shifts:window.__shifts.slice(0,5),docW:document.documentElement.scrollWidth,vw:document.documentElement.clientWidth})")
    await ctx.close(); r["errs"] = errs; return r

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        # ---------- CLS on normal, slow-font and blocked-font loads ----------
        rows = []
        for mode in ("normal", "slow", "blocked"):
            for page in PAGES:
                for w, h in ((1440, 900), (390, 844), (320, 568)):
                    r = await cls_run(b, page, w, h, mode)
                    rows.append((mode, page, w, r["cls"], r["docW"] - r["vw"], len(r["errs"])))
                    print(f"CLS {mode:7} {page:14} {w:5} cls={r['cls']:.4f} overflowPx={r['docW']-r['vw']} errs={len(r['errs'])}" + (f" shifts={r['shifts']}" if r['cls'] > 0 else "") + (f" {r['errs']}" if r['errs'] else ""))
        R["cls_rows"] = rows
        log("cls_max", max(x[3] for x in rows)); log("overflow_max_px", max(x[4] for x in rows)); log("cls_errs", sum(x[5] for x in rows))

        # ---------- live animation probes (desktop) ----------
        ctx = await b.new_context(viewport={"width": 1440, "height": 900}, permissions=["clipboard-read", "clipboard-write"])
        pg = await ctx.new_page()
        await pg.goto(B + "index.html", wait_until="domcontentloaded"); await pg.wait_for_timeout(250)
        early = await pg.evaluate("""()=>{const d=[...document.querySelectorAll('.bp .d')];return {paths:d.length,drawing:d.filter(e=>parseFloat(getComputedStyle(e).strokeDashoffset)>0.01).length,
          kw:[...document.querySelectorAll('h1 .kw-i')].filter(e=>getComputedStyle(e).transform!=='none').length}}""")
        await pg.wait_for_timeout(3600)
        late = await pg.evaluate("""()=>{const d=[...document.querySelectorAll('.bp .d')];const ring=getComputedStyle(document.querySelector('.bp .ring')).transform;
          return {drawn:d.filter(e=>parseFloat(getComputedStyle(e).strokeDashoffset)<0.01).length,paths:d.length,kwSettled:[...document.querySelectorAll('h1 .kw-i')].every(e=>getComputedStyle(e).transform==='none'),
          ring,scan:getComputedStyle(document.querySelector('.bp .scan')).animationName,rule:getComputedStyle(document.querySelector('.hero .rule3')).animationName,
          note:getComputedStyle(document.querySelector('.note')).clipPath}}""")
        ring2 = await pg.evaluate("getComputedStyle(document.querySelector('.bp .ring')).transform")
        log("blueprint_early", early); log("blueprint_late", late); log("ring_rotating", ring2 != late["ring"])
        # cursor parallax
        await pg.mouse.move(100, 100); await pg.wait_for_timeout(600)
        a = await pg.evaluate("getComputedStyle(document.querySelector('.bp .l3')).transform")
        await pg.mouse.move(1300, 800); await pg.wait_for_timeout(900)
        c = await pg.evaluate("getComputedStyle(document.querySelector('.bp .l3')).transform")
        log("cursor_parallax", {"before": a, "after": c, "moved": a != c})
        # ruler + readout
        r0 = await pg.evaluate("document.querySelector('.ruler-read b').textContent")
        await pg.evaluate("scrollTo(0,(document.documentElement.scrollHeight-innerHeight)/2)"); await pg.wait_for_timeout(500)
        r50 = await pg.evaluate("[document.querySelector('.ruler-read b').textContent,getComputedStyle(document.querySelector('.ruler-fill')).transform,getComputedStyle(document.querySelector('.ruler-read')).opacity]")
        await pg.evaluate("scrollTo(0,document.documentElement.scrollHeight)"); await pg.wait_for_timeout(500)
        r100 = await pg.evaluate("document.querySelector('.ruler-read b').textContent")
        log("ruler", {"top": r0, "middle": r50, "bottom": r100})
        # tape glide + scroll velocity reversal
        await pg.evaluate("document.querySelector('.tape').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(700)
        tx = "new DOMMatrix(getComputedStyle(document.querySelector('.tape .tape-track')).transform).m41"
        t1 = await pg.evaluate(tx); await pg.wait_for_timeout(500); t2 = await pg.evaluate(tx)
        base = t2 - t1
        await pg.evaluate("(async()=>{for(let i=0;i<14;i++){scrollBy(0,-40);await new Promise(r=>requestAnimationFrame(r))}})()")
        t3 = await pg.evaluate(tx); await pg.wait_for_timeout(120); t4 = await pg.evaluate(tx)
        log("tape", {"idle_px_per_500ms": round(base, 1), "while_scrolling_up_px_per_120ms": round(t4 - t3, 1),
                     "skew": await pg.evaluate("getComputedStyle(document.querySelector('.tape .tape-track')).transform"), "runs": await pg.evaluate("document.querySelectorAll('.tape .r1 .tape-run').length")})
        # h2 wipe, odometer, cards
        await pg.goto(B + "index.html", wait_until="networkidle"); await pg.wait_for_timeout(400)
        h2b = await pg.evaluate("(()=>{const h=[...document.querySelectorAll('h2.wipe')].pop();return [getComputedStyle(h).clipPath,h.classList.contains('in')]})()")
        await pg.evaluate("document.querySelector('#meet').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(250)
        odo_mid = await pg.evaluate("document.querySelector('[data-count]').textContent")
        await pg.wait_for_timeout(1800)
        odo_end = await pg.evaluate("document.querySelector('[data-count]').textContent")
        h2a = await pg.evaluate("(()=>{const h=document.querySelector('#meet');return [getComputedStyle(h).clipPath,h.classList.contains('in'),getComputedStyle(h,'::after').transform]})()")
        log("h2_wipe", {"offscreen": h2b, "after": h2a}); log("odometer_2011", {"mid": odo_mid, "end": odo_end})
        # card choreography + tilt + brackets
        await pg.evaluate("document.querySelector('.co').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(1600)
        box = await pg.evaluate("(()=>{const r=document.querySelector('.co').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
        await pg.mouse.move(box[0] + 5, box[1] + 5); await pg.mouse.move(box[0] + box[2] * .85, box[1] + box[3] * .2, steps=6); await pg.wait_for_timeout(400)
        tilt = await pg.evaluate("(()=>{const c=document.querySelector('.co');return [c.style.transform,getComputedStyle(c.querySelector('.reg i')).opacity]})()")
        log("card_tilt_and_brackets", tilt)
        # magnetic button + shutter
        await pg.evaluate("scrollTo(0,0)"); await pg.wait_for_timeout(400)
        bb = await pg.evaluate("(()=>{const r=document.querySelector('.hero .btn').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
        await pg.mouse.move(bb[0] + 3, bb[1] + 3); await pg.mouse.move(bb[0] + bb[2] - 4, bb[1] + bb[3] - 4, steps=4); await pg.wait_for_timeout(600)
        mag = await pg.evaluate("(()=>{const b=document.querySelector('.hero .btn');return [b.style.getPropertyValue('--mx'),b.style.getPropertyValue('--my'),getComputedStyle(b).transform,getComputedStyle(b,'::before').transform]})()")
        log("magnetic_button", mag)
        # nav indicator
        await pg.hover(".nav a[href='episodes.html']"); await pg.wait_for_timeout(600)
        nav = await pg.evaluate("[document.querySelector('.nav').classList.contains('show'),getComputedStyle(document.querySelector('.nav-ind')).transform]")
        log("nav_indicator", nav)
        # VU
        vu = await pg.evaluate("(()=>{const v=[...document.querySelectorAll('.vu')];return {count:v.length,anim:getComputedStyle(v[0].querySelector('i')).animationName}})()")
        log("vu_meters_index", vu)
        # episodes: ghost number odometer + stats
        await pg.goto(B + "episodes.html", wait_until="domcontentloaded"); await pg.wait_for_timeout(300)
        st_mid = await pg.evaluate("[...document.querySelectorAll('.stats dd')].map(e=>e.textContent)")
        await pg.wait_for_timeout(2200)
        st_end = await pg.evaluate("[...document.querySelectorAll('.stats dd')].map(e=>e.textContent)")
        log("stats_odometer", {"mid": st_mid, "end": st_end})
        log("vu_meters_episodes", await pg.evaluate("document.querySelectorAll('.vu').length"))
        # brand: swatch fan + copy stamp
        await pg.goto(B + "brand.html", wait_until="networkidle")
        sw0 = await pg.evaluate("getComputedStyle(document.querySelector('.swatch')).transform")
        await pg.evaluate("document.querySelector('#color').scrollIntoView()"); await pg.wait_for_timeout(1800)
        await pg.click(".hex >> nth=2"); await pg.wait_for_timeout(300)
        cp = await pg.evaluate("(async()=>[await navigator.clipboard.readText(),document.querySelectorAll('.swatch')[2].classList.contains('copied'),getComputedStyle(document.querySelectorAll('.swatch .stamp')[2]).opacity,document.querySelector('[aria-live]').textContent])()")
        log("swatch_fan_start_transform", sw0); log("copy_hex", cp)
        await ctx.close()

        # ---------- reduced motion ----------
        rm = {}
        for page in PAGES:
            ctx = await b.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce"); pg = await ctx.new_page()
            await pg.goto(B + page, wait_until="networkidle"); await pg.wait_for_timeout(900)
            rm[page] = await pg.evaluate("""()=>({hidden:[...document.querySelectorAll('.rise,.kw-i,h1,h2,.note,.xh,.bt')].filter(e=>getComputedStyle(e).opacity!=='1').length,
               transformed:[...document.querySelectorAll('.rise,.kw-i,h2.wipe,.tape-track')].filter(e=>getComputedStyle(e).transform!=='none').length,
               clipped:[...document.querySelectorAll('h2.wipe,.note')].filter(e=>getComputedStyle(e).clipPath!=='none').length,
               undrawn:[...document.querySelectorAll('.bp .d')].filter(e=>parseFloat(getComputedStyle(e).strokeDashoffset)>0.001).length,
               animating:[...document.querySelectorAll('*')].filter(e=>getComputedStyle(e).animationName!=='none').length})""")
            await ctx.close()
        log("reduced_motion", rm)
        # ---------- print media ----------
        ctx = await b.new_context(viewport={"width": 1440, "height": 900}); pg = await ctx.new_page()
        await pg.goto(B + "brand.html", wait_until="domcontentloaded"); await pg.emulate_media(media="print")
        log("print_brand", await pg.evaluate("""()=>({hidden:[...document.querySelectorAll('.rise,.kw-i,h1,h2,.note')].filter(e=>getComputedStyle(e).opacity!=='1').length,
            transformed:[...document.querySelectorAll('.rise,.kw-i,h2.wipe')].filter(e=>getComputedStyle(e).transform!=='none').length,
            tapesShown:[...document.querySelectorAll('.tape,.bp,.ruler')].filter(e=>getComputedStyle(e).display!=='none').length})"""))
        await ctx.close()
        # ---------- JS off ----------
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, java_script_enabled=False); pg = await ctx.new_page()
        await pg.goto(B + "index.html", wait_until="networkidle")
        log("js_off", await pg.evaluate("({jsAnim:document.documentElement.classList.contains('js-anim'),h1:getComputedStyle(document.querySelector('h1')).opacity})"))
        await ctx.close()
        # ---------- failsafe: site.js blocked ----------
        ctx = await b.new_context(viewport={"width": 1440, "height": 900}); await ctx.route("**/site.js", lambda r: r.abort())
        pg = await ctx.new_page(); await pg.goto(B + "index.html", wait_until="load"); await pg.wait_for_timeout(3400)
        log("failsafe_sitejs_blocked", await pg.evaluate("({jsAnim:document.documentElement.classList.contains('js-anim'),hidden:[...document.querySelectorAll('h1,h2,.card,.note,.lede')].filter(e=>getComputedStyle(e).opacity!=='1').length,undrawn:[...document.querySelectorAll('.bp .d')].filter(e=>parseFloat(getComputedStyle(e).strokeDashoffset)>0.001).length})"))
        await ctx.close()
        # ---------- Pause motion toggle ----------
        ctx = await b.new_context(viewport={"width": 1440, "height": 900}); pg = await ctx.new_page()
        await pg.goto(B + "index.html", wait_until="networkidle"); await pg.click(".motion-toggle"); await pg.wait_for_timeout(500)
        await pg.evaluate("scrollTo(0,0)"); await pg.wait_for_timeout(300)
        log("pause_motion", await pg.evaluate("({off:document.body.classList.contains('motion-off'),hidden:[...document.querySelectorAll('.rise,.kw-i,h2,.note')].filter(e=>getComputedStyle(e).opacity!=='1').length,tape:getComputedStyle(document.querySelector('.tape-track')).transform})"))
        await ctx.close()
        await b.close()
    json.dump(R, open("/workspace/thebuild-prototype/_work/verify-motion.json", "w"), indent=1, default=str)
asyncio.run(main())
