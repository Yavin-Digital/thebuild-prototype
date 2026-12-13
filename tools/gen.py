#!/usr/bin/env python3
"""Generates the four prototype pages from shared partials and real channel data.
Data sources: _work/videos.json (TubeAlfred read of @TheBuildNow, Dec 11 2026), brand-kit, Mike's Ep1 script."""
import json, html, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape

YT_CHANNEL = "https://www.youtube.com/@TheBuildNow"
YT_SUB = "https://www.youtube.com/@TheBuildNow?sub_confirmation=1"
SPOTIFY = "https://open.spotify.com/search/The%20Build%20Mike%20Montes/podcasts"   # show URL not found yet: search link until Mike sends it
TIKTOK = "https://www.tiktok.com/@mikebmontes"

I = {
 "arrow": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
 "ext": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square" aria-hidden="true"><path d="M14 4h6v6M20 4l-9 9M18 14v6H4V6h6"/></svg>',
 "play": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 4.5v15l13-7.5z"/></svg>',
 "clock": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
 "cal": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3.5" y="5" width="17" height="15"/><path d="M3.5 10h17M8 3v4M16 3v4"/></svg>',
 "book": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><path d="M12 6.5C10 5 7 4.5 3 4.8v13.4c4-.3 7 .2 9 1.8 2-1.6 5-2.1 9-1.8V4.8c-4-.3-7 .2-9 1.7zM12 6.5V20"/></svg>',
 "home": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><path d="M3 11 12 4l9 7"/><path d="M5.5 9.5V20h13V9.5"/><path d="M10 20v-5.5h4V20"/></svg>',
 "foundation": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M3 20h18M5 20v-4h14v4M7 16v-4h10v4M9 12V8h6v4M12 3v5"/></svg>',
 "door": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><path d="M4 20h16M6 20V4h9l3 1.5V20"/><path d="M15 4v16"/><circle cx="12.5" cy="12.5" r=".9" fill="currentColor"/></svg>',
 "compass": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="m15.5 8.5-2 5-5 2 2-5z"/></svg>',
 "users": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-3.6 2.7-6 6-6s6 2.4 6 6"/><circle cx="17" cy="9" r="2.4"/><path d="M16 14.2c2.9.2 5 2.4 5 5.8"/></svg>',
 "target": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.2" fill="currentColor"/></svg>',
 "layout": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="3" y="4" width="18" height="16"/><path d="M3 9h18M9 9v11"/></svg>',
 "shirt": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><path d="M8 3.5 3 6.5l2 4 2-1V20h10V9.5l2 1 2-4-5-3c-.5 1.7-2 2.8-4 2.8S8.5 5.2 8 3.5z"/></svg>',
 "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M12 21s-6.5-6.1-6.5-11.2a6.5 6.5 0 0 1 13 0C18.5 14.9 12 21 12 21z"/><circle cx="12" cy="9.8" r="2.3"/></svg>',
 "printer": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M7 8V3.5h10V8M7 17H4v-7.5h16V17h-3"/><rect x="7" y="14" width="10" height="6.5"/></svg>',
 "radio": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="12" cy="12" r="2"/><path d="M8.2 15.8a5.4 5.4 0 0 1 0-7.6M15.8 8.2a5.4 5.4 0 0 1 0 7.6M5.3 18.7a9.5 9.5 0 0 1 0-13.4M18.7 5.3a9.5 9.5 0 0 1 0 13.4"/></svg>',
 "handshake": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><path d="M2.5 11 6 7.5l3 1 3-2 3.5 1 3 -1 3 3.5"/><path d="m6 7.5 6.5 7a1.6 1.6 0 0 0 2.3-2.2M10.5 14.5l2 2a1.6 1.6 0 0 0 2.3-2.2M8.5 15.5l1.5 1.5a1.5 1.5 0 0 0 2.1-2.1M2.5 11 6 15M21.5 11 17 15.5"/></svg>',
 "shield": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><path d="M12 3 4.5 6v5.5c0 4.6 3.2 8.2 7.5 9.5 4.3-1.3 7.5-4.9 7.5-9.5V6z"/><path d="m8.8 12 2.2 2.2 4.2-4.4"/></svg>',
 "check": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="square" aria-hidden="true"><path d="m4.5 12.5 5 5 10-11"/></svg>',
 "x": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="square" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>',
 "dl": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square" aria-hidden="true"><path d="M12 4v11M7 10l5 5 5-5M4.5 20h15"/></svg>',
 "pause": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 5h3.5v14H7zM13.5 5H17v14h-3.5z"/></svg>',
 "youtube": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><rect x="2.5" y="5.5" width="19" height="13" rx="3.5"/><path d="M10 9.2v5.6l4.8-2.8z" fill="currentColor"/></svg>',
 "spotify": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9.5"/><path d="M7 9.3c3.4-1 7.3-.7 10.2.9M7.6 12.6c2.8-.8 5.9-.5 8.3.8M8.3 15.7c2.1-.6 4.4-.4 6.2.6"/></svg>',
 "tiktok": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><path d="M14 3v11.5a3.5 3.5 0 1 1-3.5-3.5"/><path d="M14 3c.4 2.6 2.3 4.4 5 4.6"/></svg>',
 "menu": '<svg class="i-open" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg><svg class="i-close" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>',
}

vids = {v["id"]: v for v in json.load(open(os.path.join(ROOT, "_work/videos.json")))}

def parse(desc):
    paras, chapters, scripture = [], [], ""
    for block in desc.split("\n\n"):
        lines = [l.strip() for l in block.strip().split("\n") if l.strip()]
        if not lines: continue
        if lines[0] == "Chapters": lines = lines[1:]
        if all(re.match(r"^\d+:\d\d ", l) for l in lines):
            chapters += [tuple(l.split(" ", 1)) for l in lines]; continue
        txt = " ".join(lines)
        if txt.startswith("Scripture in this video"): scripture = txt; continue
        if txt.startswith("#") or txt.startswith("The Build. One life") or txt.startswith("From Mike Montes"): continue
        paras.append(txt)
    return paras, chapters, scripture

EPISODES = []
for num, vid, date_iso, date_txt, length in [
    (3, "pBUWPjw35Mk", "2026-12-11", "Dec 11, 2026", "6:01"),
    (2, "2qBFw2ANRN0", "2026-12-04", "Dec 4, 2026", "6:57"),
    (1, "V0fmNdVxw8g", "2026-11-28", "Nov 28, 2026", "6:28")]:
    v = vids[vid]; paras, ch, sc = parse(v["description"])
    EPISODES.append(dict(num=num, id=vid, title=v["title"], date_iso=date_iso, date=date_txt, length=length,
                         paras=paras, chapters=ch, scripture=sc, img=f"ep0{num}"))

SHORTS = []
for sid in ["LD4bfxZVNmg","9i_xHKCb7UY","SpIzZTbKGKI","zDWLcPkx4Kk","tpUUehNdtrU","ItDw-wgcsEw","Q-oMEjRqWXQ","UGgH3ofo0cE","XqVPBrlT6a4","Dg5PsGV9TCk"]:
    v = vids[sid]; t = v["title"].replace(" #Shorts", "")
    ep = 2 if "2qBFw2ANRN0" in v["description"] else 1
    SHORTS.append(dict(id=sid, title=t, secs=round(v["duration_ms"]/1000), ep=ep))

OWNED = [
 ("Yavin Digital", "layout", "A strategic business partner: marketing, consulting, development, coaching and printing.", "Digital agency", "https://yavindigital.com/", "yavindigital.com"),
 ("The Tribe Maker", "users", "Helps faith-driven and local businesses build brands, websites, print and marketing systems that earn trust.", "A Yavin Digital company", "https://thetribemaker.com/", "thetribemaker.com"),
 ("Niche Agency", "target", "Websites, SEO and digital marketing from Southlake, Texas.", "Southlake, TX · since 2011", "https://nicheagency.co/", "nicheagency.co"),
 ("Breakthrough to Impact", "compass", "The coaching behind my book, Your 45-minute Breakthrough to Impact.", "Coaching", "https://thetribemaker.com/", "via thetribemaker.com"),
 ("Texas Threads", "shirt", "Premium Texas lifestyle apparel. Shirts, hats and more.", "Apparel", "https://weartexasthreads.com/", "weartexasthreads.com"),
 ("Doorstep Local", "pin", "Local directory websites for DFW neighborhoods: businesses, events and community groups near you.", "DFW neighborhoods", "https://doorsteplocal.com/", "doorsteplocal.com"),
 ("Fishbowl Radio Network", "radio", "Live radio programming and professional shows from a real studio.", "Radio network", "https://fbrn.us/", "fbrn.us"),
]
HOME_OWNED = [c for c in OWNED if c[0] != "Breakthrough to Impact"]  # home grid stays 3 x 2; Breakthrough to Impact (domain redirects to The Tribe Maker) is on about.html
PRINTTHRU = ("PrintThru", "printer", "Details coming soon.", "Owned", None, None)
PARTNERS = [("FreedomPlace", "door"), ("CapLife Invest", "shield"), ("Apex Peptide IQ", "foundation"), ("DrinkFr&#275;", "handshake")]

def head(title, desc, path):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{E(desc)}">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#F2EEE5">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="assets/img/og-the-build.jpg">
<meta property="og:type" content="website">
<link rel="icon" href="assets/brand/the-build-avatar-stacked-dark-1024.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
<link rel="preload" href="assets/fonts/Figtree-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/Figtree-ExtraBold.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/BarlowCondensed-ExtraBold.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/Figtree-SemiBold.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/css/site.css">
<script>(function(d){{d.classList.add("js-anim");setTimeout(function(){{if(!window.__tbMotion)d.classList.remove("js-anim")}},3000)}})(document.documentElement)</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
'''

def header(cur):
    def a(href, label, key):
        c = ' aria-current="page"' if key == cur else ''
        return f'<li><a href="{href}"{c}>{label}</a></li>'
    links = a("episodes.html", "Episodes", "episodes") + a("about.html", "My story", "about") + a("about.html#companies", "Companies", "companies")
    return f'''<header class="site-header">
  <div class="wrap">
    <a class="brand-link" href="index.html" aria-label="The Build, home"><img src="assets/brand/the-build-wordmark-dark-transparent.svg" alt="The Build" width="210" height="46"><span class="brand-sub">MikeMontes.com</span></a>
    <nav class="nav" aria-label="Main">
      <ul>{links}<li><a class="btn" href="{YT_SUB}" target="_blank" rel="noopener">Subscribe</a></li></ul>
    </nav>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="mobile-menu" aria-label="Open menu">{I["menu"]}</button>
  </div>
  <div class="ruler" aria-hidden="true"><span class="ruler-fill"></span><span class="ruler-ticks"></span><span class="ruler-read">ELEV <b>000</b>%</span></div>
</header>
<div class="mobile-menu" id="mobile-menu">
  <div class="wrap">
    <nav aria-label="Mobile"><ul>{a("index.html","Home","home")}{links}</ul></nav>
    <a class="btn" href="{YT_SUB}" target="_blank" rel="noopener">{I["youtube"]} Subscribe on YouTube</a>
  </div>
</div>
'''

def footer():
    return f'''<footer class="site-footer">
  <div class="wrap">
    <img class="f-logo" src="assets/brand/the-build-stacked-tagline-light-transparent.svg" alt="The Build. One life. Every part of it." width="300" height="89">
    <div class="f-cols">
      <div class="f-wide">
        <p class="small" style="max-width:30rem;color:var(--paper)">Mike Montes on faith, family, freedom and the legacy you leave. For men 40 and older who own or run something.</p>
      </div>
      <div>
        <h2>Watch and listen</h2>
        <ul>
          <li><a href="{YT_CHANNEL}" target="_blank" rel="noopener">YouTube</a></li>
          <li><a href="{SPOTIFY}" target="_blank" rel="noopener">Spotify</a></li>
          <li><a href="{TIKTOK}" target="_blank" rel="noopener">TikTok</a></li>
        </ul>
      </div>
      <div>
        <h2>Site</h2>
        <ul>
          <li><a href="episodes.html">Episodes</a></li>
          <li><a href="about.html">My story</a></li>
          <li><a href="about.html#companies">Companies</a></li>
          <li><a href="brand.html">Brand standards</a></li>
        </ul>
      </div>
    </div>
    <div class="f-base">
      <p style="margin:0">&copy; <span data-year>2026</span> Mike Montes. One life. Every part of it.</p>
      <button class="motion-toggle" type="button" aria-pressed="false">{I["pause"]}<span>Pause motion</span></button>
    </div>
  </div>
</footer>
<script src="assets/js/site.js" defer></script>
</body>
</html>
'''

def ep_card(e, heading="h3"):
    return f'''<article class="card">
  <a class="card-media" href="https://www.youtube.com/watch?v={e["id"]}" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true">
    <img src="assets/img/{e["img"]}-640.webp" srcset="assets/img/{e["img"]}-640.webp 640w, assets/img/{e["img"]}-1280.webp 1280w" sizes="(min-width:1024px) 34vw, (min-width:640px) 42vw, 88vw" width="640" height="360" alt="" loading="lazy" decoding="async">
  </a>
  <div class="card-body">
    <p class="ref" style="margin:0 0 .5rem">Episode {e["num"]}</p>
    <{heading}><a href="https://www.youtube.com/watch?v={e["id"]}" target="_blank" rel="noopener">{E(e["title"])}</a></{heading}>
    <p>{E(e["paras"][0])}</p>
    <div class="card-foot"><span><time datetime="{e["date_iso"]}">{e["date"]}</time> · {e["length"]}</span><span class="go">Watch {I["arrow"]}</span></div>
  </div>
</article>'''

def co_card(c, home=False):
    name, icon, line, detail, url, host = c
    pending = url is None
    foot = (f'<a class="go" href="{url}" target="_blank" rel="noopener">Visit {E(host).replace(".", "<wbr>.")} {I["ext"]}<span class="sr-only"> (opens in a new tab)</span></a>' if url
            else '<span>Site coming soon</span>')
    note = ''
    return f'''<article class="card co{' pending' if pending else ''}">
  <span class="icon">{I[icon]}</span><span class="bar" aria-hidden="true"></span>
  <h3>{name}</h3>
  <p class="detail">{E(detail)}</p>
  <p>{E(line)}</p>{note}
  <div class="card-foot">{foot}</div>
</article>'''

def platform_cards():
    return f'''<div class="cards c3">
  <article class="card platform">
    <span class="icon">{I["youtube"]}</span>{VU}
    <h3>YouTube</h3>
    <p class="handle">@TheBuildNow</p>
    <p>Full episodes on Fridays, Shorts most mornings. This is the home of The Build.</p>
    <div class="card-foot" style="width:100%"><a class="go" href="{YT_SUB}" target="_blank" rel="noopener">Subscribe {I["ext"]}<span class="sr-only"> (opens in a new tab)</span></a></div>
  </article>
  <article class="card platform">
    <span class="icon">{I["spotify"]}</span>{VU}
    <h3>Spotify</h3>
    <p class="handle">The Build podcast</p>
    <p>The same episodes as audio, for the truck, the gym or the job site.</p>
    <p class="small muted">Show page coming soon. For now, Listen opens a Spotify search for The Build.</p>
    <div class="card-foot" style="width:100%"><a class="go" href="{SPOTIFY}" target="_blank" rel="noopener">Listen {I["ext"]}<span class="sr-only"> (opens in a new tab)</span></a></div>
  </article>
  <article class="card platform">
    <span class="icon">{I["tiktok"]}</span>{VU}
    <h3>TikTok</h3>
    <p class="handle">@mikebmontes</p>
    <p>Short cuts from each episode. Every one points back to the full conversation on YouTube.</p>
    <div class="card-foot" style="width:100%"><a class="go" href="{TIKTOK}" target="_blank" rel="noopener">Follow {I["ext"]}<span class="sr-only"> (opens in a new tab)</span></a></div>
  </article>
</div>'''


VU = '<span class="vu" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></span>'

def _slashes(pts):
    return "".join(f"M{x-7} {y+7}L{x+7} {y-7}" for x, y in pts)

def blueprint(kind="hero"):
    """Decorative drafting overlay. Every stroke uses pathLength=1 so CSS can draw it with stroke-dashoffset.
    No text and no data: only dimension lines, brackets, ticks, a compass ring and a crosshair."""
    W, H = 1440, 900
    fx, fy = (1110, 470) if kind == "hero" else (1150, 430)
    ticks = "".join(f"M{x} {H-70}V{H-(58 if x % 120 else 44) - 12}" for x in range(80, W-70, 24))
    vt = "".join(f"M{W-48} {y}H{W-(60 if y % 120 else 74)}" for y in range(150, H-110, 24))
    ring = "".join(
        f'<line x1="{fx}" y1="{fy-238}" x2="{fx}" y2="{fy-(222 if a % 30 else 206)}" transform="rotate({a} {fx} {fy})"/>'
        for a in range(0, 360, 6))
    d = lambda path, i, extra="": f'<path class="d" pathLength="1" style="--bd:{i*110}ms" d="{path}"{extra}/>'
    return f'''<svg class="bp bp-{kind}" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">
      <g class="l1">
        {d(f"M80 118H{W-80}M80 96V170M{W-80} 96V170" + _slashes([(80,118),(W-80,118),(720,118)]), 0)}
        {d(f"M{W-110} 150V{H-110}M{W-132} 150H{W-88}M{W-132} {H-110}H{W-88}" + _slashes([(W-110,150),(W-110,H-110)]), 1)}
        {d(f"M240 40V{H}M600 40V{H}M960 40V{H}", 2, ' class="d faint"')}
        <g class="bubbles">{"".join(f'<circle class="d" pathLength="1" style="--bd:{300+i*120}ms" cx="{x}" cy="40" r="16"/>' for i, x in enumerate((240, 600, 960)))}</g>
      </g>
      <g class="l2">
        {d(f"M{fx-300} {fy-250}h60M{fx-300} {fy-250}v60M{fx+300} {fy-250}h-60M{fx+300} {fy-250}v60M{fx-300} {fy+300}h60M{fx-300} {fy+300}v-60M{fx+300} {fy+300}h-60M{fx+300} {fy+300}v-60", 3, ' class="d rust"')}
        <g class="ring">{ring}</g>
        <circle class="d" pathLength="1" style="--bd:500ms" cx="{fx}" cy="{fy}" r="238"/>
        {d(f"M{fx} {fy-238}A238 238 0 0 1 {fx+238} {fy}", 5, ' class="d rust"')}
      </g>
      <g class="l3">
        {d(f"M{fx-46} {fy}H{fx+46}M{fx} {fy-46}V{fy+46}", 6, ' class="d rust"')}
        <circle class="d rust" pathLength="1" style="--bd:700ms" cx="{fx}" cy="{fy}" r="14"/>
        {d(ticks, 4)}
        {d(vt, 5)}
        {d(f"M60 {H-150}L360 {H-450}M60 {H-150}h80M60 {H-150}v-80", 7, ' class="d rust faint"')}
      </g>
      <line class="scan" x1="0" y1="0" x2="{W}" y2="0"/>
    </svg>'''

def tape(row1, row2, extra=""):
    """Dual-track marquee. Decorative duplicate of facts that are already on the page, so aria-hidden."""
    sep = '<span class="tape-sep"></span>'
    run = lambda items: '<div class="tape-run">' + "".join(f'<span class="tape-item">{t}</span>{sep}' for t in items) + '</div>'
    return f'''  <div class="tape no-print{extra}" aria-hidden="true">
    <div class="tape-row r1"><div class="tape-track" data-dir="-1" data-speed="46">{run(row1)}{run(row1)}</div></div>
    <div class="tape-row r2"><div class="tape-track" data-dir="1" data-speed="34">{run(row2)}{run(row2)}</div></div>
  </div>
'''

def write(name, s):
    open(os.path.join(ROOT, name), "w").write(s)
    print("wrote", name, len(s))


EP_TITLES = [E(e["title"].split(":")[0]) for e in sorted(EPISODES, key=lambda e: e["num"])]
EP_META = [f'Episode {e["num"]:02d} &middot; {e["date"]} &middot; {e["length"]}' for e in sorted(EPISODES, key=lambda e: e["num"])]
SCHED = ["New full episodes Fridays 9am Central", "Shorts most mornings 7am Central"]
THEMES = ["Legacy", "Faith", "Family", "Freedom"]
TAPE_HOME = tape(EP_TITLES, EP_META + SCHED)
TAPE_THEMES = tape(["One life. Every part of it."] + THEMES, THEMES + SCHED + ["YouTube &middot; Spotify &middot; TikTok"], " tape-alt")

# ---------------- index.html ----------------
L = EPISODES[0]
territories = [
 ("foundation", "Legacy", "The question underneath the rest. When you're gone, what did you actually build?"),
 ("book", "Faith", "Not as a hobby, and not as a substitute for doing your job. Work hard. Trust God. Let what you believe show up in the week."),
 ("home", "Family", "The house is part of the build. If you lead a company and neglect the table, you are not a serious builder."),
 ("door", "Freedom", "Family, work, responsibility, integrity, freedom: values worth holding without shame. This is not a party channel."),
]
tcards = "\n".join(f'''<article class="card tcard"><span class="icon">{I[ic]}</span><h3>{t}</h3><span class="rule3" aria-hidden="true"></span><p>{E(p)}</p></article>''' for ic, t, p in territories)

index = head("The Build with Mike Montes | One life. Every part of it.", "The Build is Mike Montes on faith, family, freedom and the legacy you leave. Full episodes on YouTube and Spotify.", "index") + header("home") + f'''
<main id="main">
  <section class="band hero tex-field no-reveal" aria-labelledby="hero-title">
    {blueprint("hero")}
    <div class="wrap grid">
      <div class="lg-7">
        <p class="label"><span class="num">The Build</span> with Mike Montes</p>
        <h1 id="hero-title" class="display" data-assemble>A living is not a life.</h1>
        <span class="rule3" aria-hidden="true"></span>
        <p class="lede">You can spend twenty years building a business and still fail to build a life. I'm Mike Montes. I'm a husband, a dad, a grandfather, and I run a business. This is The Build.</p>
        <div class="actions">
          <a class="btn" href="#latest">{I["play"]} Watch the latest episode</a>
          <a class="link" href="about.html">Read my story {I["arrow"]}</a>
        </div>
      </div>
      <figure class="hero-photo lg-5 frame-wrap">
        <div class="frame">
          <img src="assets/img/mike-outdoor-540.webp" srcset="assets/img/mike-outdoor-540.webp 540w, assets/img/mike-outdoor-810.webp 810w" sizes="(min-width:1024px) 30rem, 88vw" width="540" height="675" alt="Mike Montes outdoors in natural light, wearing a navy button-down shirt" fetchpriority="high" decoding="async">
        </div>
        <figcaption><span class="note">One life. Every part of it.</span></figcaption>
      </figure>
    </div>
  </section>

{TAPE_HOME}  <section class="band band-shade latest" id="latest" aria-labelledby="latest-title">
    <div class="wrap">
      <p class="label"><span class="num">01</span> Latest episode</p>
      <div class="grid">
        <div class="lg-7">
          <div class="player" data-yt="{L["id"]}" data-title="{E(L["title"])}">
            <img src="assets/img/{L["img"]}-1280.webp" srcset="assets/img/{L["img"]}-640.webp 640w, assets/img/{L["img"]}-1280.webp 1280w" sizes="(min-width:1024px) 46vw, 88vw" width="1280" height="720" alt="" loading="lazy" decoding="async">
            <span class="vu vu-big" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i><i></i></span>
            <button type="button" aria-label="Play episode {L["num"]}: {E(L["title"])}"><span class="play">{I["play"]}</span></button>
          </div>
        </div>
        <div class="lg-5">
          <p class="ep-meta"><span>{VU}Episode {L["num"]}</span><span>{I["cal"]}<time datetime="{L["date_iso"]}">{L["date"]}</time></span><span>{I["clock"]}{L["length"]}</span></p>
          <h2 id="latest-title" class="sr-only">Latest episode</h2>
          <h3>{E(L["title"])}</h3>
          <p>{E(L["paras"][0])}</p>
          <p class="small muted">{E(L["scripture"])}</p>
          <div class="actions" style="margin-top:1.25rem">
            <a class="btn" href="https://www.youtube.com/watch?v={L["id"]}" target="_blank" rel="noopener">{I["youtube"]} Watch on YouTube</a>
            <a class="link" href="{SPOTIFY}" target="_blank" rel="noopener">Listen on Spotify {I["arrow"]}</a>
          </div>
        </div>
      </div>
      <div style="margin-top:clamp(3rem,2rem + 3vw,5rem)">
        <p class="label"><span class="num">Earlier</span> Full episodes</p>
        <div class="cards c2">
          {ep_card(EPISODES[1])}
          {ep_card(EPISODES[2])}
        </div>
        <div class="actions"><a class="link" href="episodes.html">See every episode and Short {I["arrow"]}</a></div>
      </div>
    </div>
  </section>

  <section class="band band-paper tex-grid" aria-labelledby="about-build">
    <div class="wrap">
      <div class="center">
        <p class="label"><span class="num">02</span> What The Build is</p>
        <h2 id="about-build" class="display-m">One life. Every part of it.</h2>
        <span class="rule3" aria-hidden="true"></span>
        <p class="lede measure">This is for a man still in the work, still responsible for people, and still able to do something about what he leaves behind.</p>
      </div>
      <div class="cards c4" style="margin-top:3rem">
        {tcards}
      </div>
      <p class="center small muted" style="margin-top:2.5rem">New full episodes Fridays at 9am Central. Shorts most mornings at 7am Central.</p>
    </div>
  </section>

  <section class="band band-black tex-black statement" aria-labelledby="march">
    <div class="wrap">
      <p class="label"><span class="num">03</span> March 2020</p>
      <h2 id="march" class="sr-only">March 2020</h2>
      <blockquote>
        <p class="display-m">If God spared Tabbie's life, I would never again confuse providing for my family with pursuing them.</p>
      </blockquote>
      <p class="ref" style="margin-top:2rem">From Episode 1, A Living Is Not a Life</p>
      <div class="actions"><a class="btn btn-outline" href="https://www.youtube.com/watch?v=V0fmNdVxw8g" target="_blank" rel="noopener">{I["play"]} Watch Episode 1</a></div>
    </div>
  </section>

{TAPE_THEMES}  <section class="band band-shade" aria-labelledby="meet">
    <div class="wrap grid" style="align-items:center">
      <div class="lg-5">
        <div class="frame" style="max-width:min(28rem,448px);margin:0 auto">
          <img src="assets/img/mike-studio-480.webp" srcset="assets/img/mike-studio-480.webp 480w, assets/img/mike-studio-800.webp 800w" sizes="(min-width:1024px) 28rem, 88vw" width="480" height="600" alt="Portrait of Mike Montes in a navy suit and tie" loading="lazy" decoding="async">
        </div>
      </div>
      <div class="lg-6 lg-start-7">
        <p class="label"><span class="num">04</span> Meet Mike</p>
        <h2 id="meet">I'm not here to sell you a website.</h2>
        <div class="measure">
          <p>And I'm not here to preach a tidy three-point talk. I started in graphic design at Gateway Church, spent years in creative direction, web development and agency leadership, built a company and sold it, and now run several. I'm here to talk about building a life around faith, family and freedom, and the legacy that comes out of that.</p>
        </div>
        <ol class="timeline">
          <li><span class="when">Mid-2000s</span><span class="what">Graphic design at Gateway Church</span></li>
          <li><span class="when" data-count>2011</span><span class="what">Started the agency that became Niche Agency</span></li>
          <li><span class="when">2017 to 2020</span><span class="what">Co-founded EnsureWP, sold in January 2020</span></li>
          <li><span class="when">Today</span><span class="what">Yavin Digital, The Tribe Maker, and The Build</span></li>
        </ol>
        <div class="actions"><a class="btn btn-outline" href="about.html">Read my story {I["arrow"]}</a></div>
      </div>
    </div>
  </section>

  <section class="band band-paper tex-manuscript" aria-labelledby="cos">
    <div class="wrap">
      <div class="center">
        <p class="label"><span class="num">05</span> The companies</p>
        <h2 id="cos" class="display-m">What I'm building.</h2>
        <span class="rule3" aria-hidden="true"></span>
        <p class="lede measure">The companies are part of the build. They are not the whole life.</p>
      </div>
      <div class="cards c3" style="margin-top:3rem">
        {"".join(co_card(c) for c in HOME_OWNED)}
      </div>
      <div class="actions center" style="justify-content:center"><a class="link" href="about.html#companies">All companies and partnerships {I["arrow"]}</a></div>
    </div>
  </section>

  <section class="band band-shade" aria-labelledby="everywhere">
    <div class="wrap">
      <p class="label"><span class="num">06</span> Watch and listen</p>
      <h2 id="everywhere" style="margin-bottom:2.5rem">Find The Build wherever you are.</h2>
      {platform_cards()}
    </div>
  </section>

  <section class="band band-paper tex-field center" aria-labelledby="close">
    <div class="wrap">
      <img class="hero-logo" style="margin:0 auto 2rem" src="assets/brand/the-build-stacked-tagline-dark-transparent.svg" alt="" width="420" height="125">
      <h2 id="close" class="display-m">Build the whole life.<br>Not just the part that pays you.</h2>
      <div class="actions"><a class="btn" href="{YT_SUB}" target="_blank" rel="noopener">{I["youtube"]} Subscribe on YouTube</a></div>
    </div>
  </section>
</main>
''' + footer()
write("index.html", index)

# ---------------- episodes.html ----------------
def ep_row(e):
    paras = "".join(f"<p>{E(p)}</p>" for p in e["paras"])
    ch = "".join(f'<li><time>{t}</time><span>{E(n)}</span></li>' for t, n in e["chapters"])
    return f'''<article class="ep-row" id="episode-{e["num"]}">
  <div class="ep-media">
    <div class="player" data-yt="{e["id"]}" data-title="{E(e["title"])}">
      <img src="assets/img/{e["img"]}-1280.webp" srcset="assets/img/{e["img"]}-640.webp 640w, assets/img/{e["img"]}-1280.webp 1280w" sizes="(min-width:1024px) 40vw, 88vw" width="1280" height="720" alt="" loading="{"eager" if e is EPISODES[0] else "lazy"}" decoding="async">
      <button type="button" aria-label="Play episode {e["num"]}: {E(e["title"])}"><span class="play">{I["play"]}</span></button>
    </div>
  </div>
  <div class="ep-text">
    <p class="ep-num" aria-hidden="true" data-n="{e["num"]:02d}"></p>
    <p class="ep-meta" style="margin-top:0"><span>{VU}Episode {e["num"]}</span><span>{I["cal"]}<time datetime="{e["date_iso"]}">{e["date"]}</time></span><span>{I["clock"]}{e["length"]}</span></p>
    <h2 style="font-size:clamp(1.5rem,1.1rem + 1.2vw,2.125rem)">{E(e["title"])}</h2>
    {paras}
    <p class="small muted">{E(e["scripture"])}</p>
    <div class="actions" style="margin-top:1.25rem">
      <a class="btn" href="https://www.youtube.com/watch?v={e["id"]}" target="_blank" rel="noopener">{I["youtube"]} Watch on YouTube</a>
      <a class="link" href="{SPOTIFY}" target="_blank" rel="noopener">Listen on Spotify {I["arrow"]}</a>
    </div>
    <details class="more"><summary>Chapters</summary><ol class="chapters">{ch}</ol></details>
  </div>
</article>'''

shorts = "".join(f'''<a class="short" href="https://www.youtube.com/shorts/{s["id"]}" target="_blank" rel="noopener">
  <img src="assets/img/short-{s["id"]}-360.webp" srcset="assets/img/short-{s["id"]}-360.webp 360w, assets/img/short-{s["id"]}-540.webp 540w" sizes="(min-width:1024px) 16vw, (min-width:640px) 27vw, 42vw" width="360" height="640" alt="" loading="lazy" decoding="async">
  <span>{E(s["title"])}<small>{s["secs"]} sec · From Episode {s["ep"]}</small></span>
</a>''' for s in SHORTS)

episodes = head("Episodes | The Build with Mike Montes", "Every full episode and Short of The Build with Mike Montes, with chapters and Scripture references.", "episodes") + header("episodes") + f'''
<main id="main">
  <section class="page-hero band-paper tex-field no-reveal" aria-labelledby="ep-title">
    {blueprint("page")}
    <div class="wrap">
      <p class="label"><span class="num">Episodes</span> The Build with Mike Montes</p>
      <h1 id="ep-title" class="display" data-assemble>Every episode.</h1>
      <span class="rule3" aria-hidden="true"></span>
      <p class="lede measure" style="margin-left:0">Three full episodes and ten Shorts so far, newest first. New full episodes Fridays at 9am Central on YouTube and Spotify.</p>
      <dl class="stats">
        <div><dt>Full episodes</dt><dd data-count>{len(EPISODES)}</dd></div>
        <div><dt>Shorts</dt><dd data-count>{len(SHORTS)}</dd></div>
        <div><dt>Core themes</dt><dd data-count>4</dd></div>
      </dl>
      <div class="actions"><a class="btn" href="{YT_SUB}" target="_blank" rel="noopener">{I["youtube"]} Subscribe on YouTube</a></div>
    </div>
  </section>

{TAPE_HOME}  <section class="band band-paper" aria-label="Full episodes">
    <div class="wrap">
      <p class="label"><span class="num">01</span> Full episodes</p>
      {"".join(ep_row(e) for e in EPISODES)}
    </div>
  </section>

  <section class="band band-shade" aria-labelledby="shorts-title">
    <div class="wrap">
      <p class="label"><span class="num">02</span> Shorts</p>
      <h2 id="shorts-title" style="margin-bottom:.75rem">One idea, under a minute.</h2>
      <p class="measure" style="margin:0 0 2.5rem">Each Short is cut from a full episode. Tap one to watch on YouTube.</p>
      <div class="shorts">{shorts}</div>
    </div>
  </section>

  <section class="band band-paper" aria-labelledby="everywhere">
    <div class="wrap">
      <p class="label"><span class="num">03</span> Watch and listen</p>
      <h2 id="everywhere" style="margin-bottom:2.5rem">Take it with you.</h2>
      {platform_cards()}
    </div>
  </section>
</main>
''' + footer()
write("episodes.html", episodes)

# ---------------- about.html ----------------
partners = "".join(f'''<article class="card co"><span class="icon">{I[ic]}</span><span class="bar" aria-hidden="true"></span><span class="tag">Partner</span><h3>{n}</h3><p class="detail" style="margin-bottom:0">Partnership stake, not owned outright</p></article>''' for n, ic in PARTNERS)

about = head("My story | Mike Montes, The Build", "Mike Montes: graphic designer, agency builder, husband, dad and grandfather. The story behind The Build, and the companies he owns.", "about") + header("about") + f'''
<main id="main">
  <section class="page-hero band-paper tex-field no-reveal" aria-labelledby="story-title">
    {blueprint("page")}
    <div class="wrap grid" style="align-items:center">
      <div class="lg-7">
        <p class="label"><span class="num">My story</span> Mike Montes</p>
        <h1 id="story-title" class="display" data-assemble>I'm Mike Montes.</h1>
        <span class="rule3" aria-hidden="true"></span>
        <p class="lede">I'm a husband, a dad, a grandfather, and I run a business. I have spent much of my life solving problems. That is how I am wired. Find the issue. Make a plan. Fix it.</p>
      </div>
      <figure class="hero-photo lg-5">
        <div class="frame"><img src="assets/img/mike-studio-480.webp" srcset="assets/img/mike-studio-480.webp 480w, assets/img/mike-studio-800.webp 800w" sizes="(min-width:1024px) 30rem, 88vw" width="480" height="600" alt="Portrait of Mike Montes in a navy suit and tie" fetchpriority="high" decoding="async"></div>
      </figure>
    </div>
  </section>

{TAPE_THEMES}  <section class="band band-paper chapter" aria-labelledby="ch1">
    <div class="wrap grid">
      <div class="lg-4"><p class="ch-num">Chapter 01</p><h2 id="ch1">Learning the craft.</h2></div>
      <div class="lg-7 lg-start-6 measure">
        <p>I started in graphic design at Gateway Church in the mid-2000s. From there the work grew into creative direction, web development and agency leadership, with stops at Daystar Television Network, The Infinite Agency, The Loomis Agency and Sabre Corporation.</p>
        <p>Every one of those rooms taught me the same thing: good work is built one decision at a time, and the people around the work matter more than the work.</p>
      </div>
    </div>
  </section>

  <section class="band band-shade chapter" aria-labelledby="ch2">
    <div class="wrap grid">
      <div class="lg-4"><p class="ch-num">Chapter 02</p><h2 id="ch2">Going out on my own.</h2></div>
      <div class="lg-7 lg-start-6 measure">
        <p>In 2011 I started the North Texas agency that became Niche Agency. Then came Yavin Digital. In 2017 I co-founded EnsureWP, born out of client after client asking for help with hacked sites and content changes. We sold EnsureWP in January 2020.</p>
        <p class="pull">The company got built. The calendar stayed full.</p>
      </div>
    </div>
  </section>

  <section class="band band-black tex-black chapter" aria-labelledby="ch3">
    <div class="wrap grid">
      <div class="lg-4"><p class="ch-num" style="color:var(--ink)">Chapter 03</p><h2 id="ch3">March 2020.</h2></div>
      <div class="lg-7 lg-start-6 measure">
        <p>Two months after the sale, Tabbie went into labor with our youngest son. We expected to leave the hospital celebrating a birth. Instead, we found ourselves fighting for her life.</p>
        <p>None of my problem-solving mattered in that room. Because of the restrictions at the time, I had to leave the hospital. I did not know if my wife would still be alive the next morning.</p>
        <p>On the drive home I was not thinking about business goals. I was thinking about conversations we never had because I was too busy. I loved my wife. That was never the question. But love and pursuit are not the same thing.</p>
        <p class="display-m" style="font-size:clamp(1.75rem,1.2rem + 2vw,2.75rem);margin:2rem 0">Providing is not pursuing.</p>
        <p>He answered that prayer. Tabbie came home. Our son came home. And I could not go back to treating the people I loved most as if they would always be there.</p>
      </div>
    </div>
  </section>

  <section class="band band-paper chapter tex-grid" aria-labelledby="ch4">
    <div class="wrap grid">
      <div class="lg-4"><p class="ch-num">Chapter 04</p><h2 id="ch4">Faith that shows up in the week.</h2></div>
      <div class="lg-7 lg-start-6 measure">
        <p>Faith is not a hobby, and it is not a substitute for doing your job. Work hard. Trust God. Let what you believe show up in the week. That faith carried us through 2020, and it is the lens I see the rest of life through. I hold a Doctorate of Theology.</p>
        <figure class="scripture">
          <blockquote><p>A good man leaves an inheritance to his children's children, but the sinner's wealth is laid up for the righteous.</p></blockquote>
          <figcaption class="ref">Proverbs 13:22 ESV</figcaption>
        </figure>
        <p>Inheritance, in that verse, is not only money. The better inheritance is a name they can carry.</p>
      </div>
    </div>
  </section>

  <section class="band band-shade chapter" aria-labelledby="ch5">
    <div class="wrap grid">
      <div class="lg-4"><p class="ch-num">Chapter 05</p><h2 id="ch5">Why The Build.</h2></div>
      <div class="lg-7 lg-start-6 measure">
        <p>A life built on one cylinder will eventually show the strain. The people closest to you feel it first. The Build is for a man who has enough years behind him to know what empty success feels like, and enough years ahead to change what he is leaving.</p>
        <p>You don't have to fix all of it this week. You do have to stop calling the business the whole life.</p>
        <div class="actions"><a class="btn" href="https://www.youtube.com/watch?v=V0fmNdVxw8g" target="_blank" rel="noopener">{I["play"]} Start with Episode 1</a><a class="link" href="episodes.html">All episodes {I["arrow"]}</a></div>
      </div>
    </div>
  </section>

  <section class="band band-paper tex-manuscript" id="companies" aria-labelledby="cos">
    <div class="wrap">
      <div class="center">
        <p class="label"><span class="num">Companies</span> What I own and run</p>
        <h2 id="cos" class="display-m">What I'm building.</h2>
        <span class="rule3" aria-hidden="true"></span>
        <p class="lede measure">I've spent my career building companies. Here's what I own and run today.</p>
      </div>
      <div class="cards c3" style="margin-top:3rem">
        {"".join(co_card(c) for c in OWNED)}
        {co_card(PRINTTHRU)}
      </div>
    </div>
  </section>

  <section class="band band-shade" aria-labelledby="partners">
    <div class="wrap">
      <p class="label"><span class="num">Partnerships</span> Stakes, not sole ownership</p>
      <h2 id="partners" style="margin-bottom:.75rem">Where I'm a partner.</h2>
      <p class="measure" style="margin:0 0 2.5rem">These are partnerships. I hold a stake alongside other owners.</p>
      <div class="cards c4">{partners}</div>
    </div>
  </section>

  <section class="band band-paper" aria-labelledby="sold">
    <div class="wrap grid" style="align-items:center">
      <div class="lg-6">
        <p class="label"><span class="num">Built and sold</span> 2017 to 2020</p>
        <h2 id="sold">EnsureWP.</h2>
        <p class="measure">Co-founded in 2017 to keep client WordPress sites secure and up to date. Sold in January 2020.</p>
      </div>
      <div class="lg-5 lg-start-8">
        <article class="card co"><span class="icon">{I["shield"]}</span><span class="bar" aria-hidden="true"></span><span class="tag">Sold January 2020</span><h3>EnsureWP</h3><p class="detail">Co-founded 2017</p><div class="card-foot"><a class="go" href="https://ensurewp.com/" target="_blank" rel="noopener">Visit ensurewp<wbr>.com {I["ext"]}<span class="sr-only"> (opens in a new tab)</span></a></div></article>
      </div>
    </div>
  </section>

  <section class="band band-black tex-black center" aria-labelledby="close">
    <div class="wrap">
      <img class="hero-logo" style="margin:0 auto 2rem" src="assets/brand/the-build-stacked-tagline-light-transparent.svg" alt="" width="420" height="125">
      <h2 id="close" class="display-m">When you're gone, what did you actually build?</h2>
      <div class="actions"><a class="btn" href="{YT_SUB}" target="_blank" rel="noopener">{I["youtube"]} Subscribe on YouTube</a></div>
    </div>
  </section>
</main>
''' + footer()
write("about.html", about)

# ---------------- brand.html ----------------
def logo_tile(title, desc, stage, src, base, sq=False):
    return f'''<article class="logo-tile">
  <div class="stage {stage}"><img src="assets/brand/{src}" alt="{E(title)}" {'class="sq" width="160" height="160"' if sq else 'width="420" height="125"'} loading="lazy"></div>
  <div class="meta"><h3>{E(title)}</h3><p>{E(desc)}</p>
    <div class="dl-links"><a href="assets/brand/{base}.svg" download>{I["dl"]} SVG</a><a href="assets/brand/{base}.png" download>{I["dl"]} PNG</a></div></div>
</article>'''

logos = "".join([
 logo_tile("Wordmark, Charcoal", "Primary. Charcoal wordmark with the rust rule, on Paper.", "paper", "the-build-wordmark-dark-transparent.svg", "the-build-wordmark-dark-transparent"),
 logo_tile("Wordmark, Paper", "For Cut Black and dark video. Rust rule stays rust.", "dark", "the-build-wordmark-light-transparent.svg", "the-build-wordmark-light-transparent"),
 logo_tile("Stacked with tagline, Charcoal", "Covers, end cards, page closes.", "shade", "the-build-stacked-tagline-dark-transparent.svg", "the-build-stacked-tagline-dark-transparent"),
 logo_tile("Stacked with tagline, Paper", "The same lockup on Cut Black.", "dark", "the-build-stacked-tagline-light-transparent.svg", "the-build-stacked-tagline-light-transparent"),
 logo_tile("Avatar, Cut Black", "Channel and social profile image.", "shade", "the-build-avatar-stacked-dark-1024.svg", "the-build-avatar-stacked-dark-1024", True),
 logo_tile("Avatar, Paper", "Profile image on light surfaces.", "dark", "the-build-avatar-stacked-paper-1024.svg", "the-build-avatar-stacked-paper-1024", True),
])

COLORS = [
 ("Paper", "#F2EEE5", "Primary background. Every card, page and panel."),
 ("Charcoal", "#484848", "Wordmark, headlines and body text on Paper. 7.9:1 on Paper."),
 ("Rust", "#AD512C", "Accent only: the rule, the three blocks, highlights, Subscribe. Paper on Rust 4.55:1."),
 ("Paper Shade", "#E6E0D3", "Secondary panels and alternating bands."),
 ("Blueprint Line", "#C5C1B6", "Grid lines, dividers, card frames."),
 ("Manuscript Ink", "#A7A193", "Handwriting texture, faint notes, labels on Cut Black."),
 ("Margin Gray", "#666259", "Small caps labels, Scripture references, captions. 5.25:1 on Paper."),
 ("Cut Black", "#0D0D0D", "Statement rooms and the footer only."),
]
swatches = "".join(f'''<article class="swatch"><div class="chip" style="background:{h}"></div><div class="info"><h3>{n}</h3><button class="hex" type="button" data-hex="{h}"><code>{h}</code><span class="hex-cta">Copy</span></button><p>{E(r)}</p></div></article>''' for n, h, r in COLORS)

brand = head("Brand Standards | The Build", "The Build brand standards: logo, color, type, buttons, voice and usage rules.", "brand") + header("brand") + f'''
<main id="main">
  <section class="band band-paper tex-field no-reveal cover-page" aria-labelledby="brand-title" style="padding-top:clamp(3rem,2rem + 4vw,6rem);padding-bottom:clamp(3rem,2rem + 4vw,6rem)">
    {blueprint("page")}
    <div class="wrap">
      <div class="cover-card">
        <p class="label" style="justify-content:center;width:100%"><span class="num">Brand Guide</span> Prepared by The Tribe Maker</p>
        <img class="hero-logo" src="assets/brand/the-build-stacked-tagline-dark-transparent.svg" alt="The Build. One life. Every part of it." width="420" height="125">
        <h1 id="brand-title" class="display-m" data-assemble>Brand standards</h1>
        <span class="rule3" aria-hidden="true"></span>
        <p class="measure" style="margin-left:auto;margin-right:auto">The Build is Mike Montes's channel, podcast and personal brand. Paper first, Charcoal type, Rust as jewelry. Real artifacts, plain words.</p>
        <p class="small muted" style="margin-bottom:0">mike<wbr>@thetribemaker<wbr>.com · Source: The Build brand kit, Nov 2026</p>
      </div>
      <div class="dl-bar no-print">
        <p>Download the Brand Standards PDF. Logos download one file at a time below (SVG outlined paths, PNG transparent).</p>
        <a class="btn" href="TheBuild-Brand-Standards.pdf" download>{I["dl"]} Brand Standards PDF</a>
      </div>
    </div>
  </section>

{tape([n + " " + h for n, h, r in COLORS], ["Figtree", "Barlow Condensed", "Caveat", "Paper first", "Charcoal type", "Rust as jewelry"], " tape-alt")}  <section class="band band-paper print-page" id="logo" aria-labelledby="s-logo">
    <div class="wrap">
      <div class="section-title"><span class="num">01</span><h2 id="s-logo">Logo</h2></div>
      <div class="cards c3">{logos}</div>
      <div class="grid keep" style="margin-top:2.5rem">
        <div class="lg-6"><h3>Clear space</h3><p>Keep the height of the "T" clear on every side. Nothing touches the rule.</p></div>
        <div class="lg-6"><h3>Minimum size</h3><p>240 px wide on screen for the wordmark. Smaller than that, use the avatar.</p></div>
      </div>
    </div>
  </section>

  <section class="band band-shade print-page keep" id="color" aria-labelledby="s-color">
    <div class="wrap">
      <div class="section-title"><span class="num">02</span><h2 id="s-color">Color palette</h2></div>
      <div class="cards c4">{swatches}</div>
      <div class="ratio-bar" role="img" aria-label="Color ratio: about 80 percent Paper, 15 percent Charcoal, 5 percent Rust"><span style="flex:80;background:var(--paper)"></span><span style="flex:15;background:var(--charcoal)"></span><span style="flex:5;background:var(--rust)"></span></div>
      <p class="small muted">About 80% Paper, 15% Charcoal, 5% Rust. Rust is an accent, never a background or a gradient.</p>
    </div>
  </section>

  <section class="band band-paper print-page keep" id="type" aria-labelledby="s-type">
    <div class="wrap">
      <div class="section-title"><span class="num">03</span><h2 id="s-type">Typography</h2></div>
      <div class="cards c2">
        <article class="type-spec"><div class="meta"><span>Display statements</span><span>Barlow Condensed ExtraBold</span></div><p class="sample display-m" style="margin:0">Providing is not the same as pursuing.</p><p class="small muted">All caps, one line at a time. Charcoal on Paper or Paper on Cut Black.</p></article>
        <article class="type-spec"><div class="meta"><span>Headlines</span><span>Figtree ExtraBold</span></div><p class="sample" style="margin:0;font-family:var(--f-head);font-weight:800;font-size:var(--t-h2);line-height:1.1">A living is not a life.</p><p class="small muted">Sentence case. Page titles, card titles, section heads.</p></article>
        <article class="type-spec"><div class="meta"><span>Body and labels</span><span>Figtree Regular, SemiBold</span></div><p class="sample" style="margin:0 0 1rem">You can spend twenty years building a business and still fail to build a life.</p><p class="ref" style="margin:0">Proverbs 13:22 ESV</p><p class="small muted">Body 1.25rem (20px) at 1.6 line height. Labels SemiBold caps, tracked wide, Margin Gray.</p></article>
        <article class="type-spec"><div class="meta"><span>Margin notes</span><span>Caveat Medium</span></div><p class="sample note" style="margin:0;font-size:2.25rem">start here</p><p class="small muted">Optional. One short note at a time, never body copy.</p></article>
      </div>
      <p class="small muted" style="margin-top:2rem">All three type families (Figtree, Barlow Condensed and Caveat) are open source under the SIL Open Font License. Licenses: <a href="assets/fonts/OFL-figtree.txt">Figtree</a>, <a href="assets/fonts/OFL-barlowcondensed.txt">Barlow Condensed</a>, <a href="assets/fonts/OFL-caveat.txt">Caveat</a>.</p>
    </div>
  </section>

  <section class="band band-shade print-page keep" id="buttons" aria-labelledby="s-buttons">
    <div class="wrap">
      <div class="section-title"><span class="num">04</span><h2 id="s-buttons">Buttons</h2></div>
      <div class="cards c2">
        <div class="btn-demo"><a class="btn" href="#buttons">{I["play"]} Watch the latest episode</a><a class="btn btn-outline" href="#buttons">Read my story</a><a class="link" href="#buttons">Text link {I["arrow"]}</a></div>
        <div class="btn-demo dark band-black"><a class="btn" href="#buttons">{I["youtube"]} Subscribe</a><a class="btn btn-outline" href="#buttons">Watch Episode 1</a></div>
      </div>
      <pre class="code" tabindex="0" style="margin-top:1.5rem">.btn {{ background:#AD512C; color:#F2EEE5; border:2px solid #AD512C;
  padding:1rem 1.75rem; min-height:2.75rem; font:600 1.0625rem/1.2 Figtree; border-radius:0; }}
.btn:hover {{ background:#8F4123; border-color:#8F4123; }}
.btn-outline {{ background:transparent; color:#484848; border-color:#484848; }}
/* One primary (Rust) button per band. No shadows, glow or gradients. */</pre>
    </div>
  </section>

  <section class="band band-paper print-page keep" id="voice" aria-labelledby="s-voice">
    <div class="wrap">
      <div class="section-title"><span class="num">05</span><h2 id="s-voice">Voice and tone</h2></div>
      <div class="grid">
        <div class="lg-5"><p class="voice-q">A man at the kitchen table, not a pulpit or a stage.</p><span class="rule3" aria-hidden="true"></span></div>
        <div class="lg-6 lg-start-7">
          <p>Operator voice: experienced, direct, decisive, personal. Bold, never cheesy. Encouraging without being soft. Conservative values stated plainly, never a cheer for a party.</p>
          <p>One idea per piece, with a strong first line. No corporate language, cliches, fake vulnerability, engagement bait or "hey guys" intros.</p>
          <p>Scripture is ESV only, quoted exactly, always with its reference. The verse is never set in Rust.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band band-shade print-page keep" id="usage" aria-labelledby="s-usage">
    <div class="wrap">
      <div class="section-title"><span class="num">06</span><h2 id="s-usage">Usage rules</h2></div>
      <div class="cards c2">
        <article class="do-dont do"><h3>{I["check"]} Do</h3><ul>
          <li>Use the logo files as supplied: Charcoal on Paper, Paper on Cut Black.</li>
          <li>Use real footage and real artifacts: hands, the truck, the kitchen table, the job site, real pages and notes.</li>
          <li>Shoot from behind or the side, in natural light, unstaged.</li>
          <li>Use the kit's paper, blueprint grid and manuscript textures.</li>
          <li>Keep Rust to the rule, the three blocks, a highlight or the Subscribe button.</li>
        </ul></article>
        <article class="do-dont dont"><h3>{I["x"]} Don't</h3><ul>
          <li>Retype, stretch, recolor, outline or add effects to the logo.</li>
          <li>Use drop shadows, outlines, neon, glow, gradients, film-burn packs or emojis.</li>
          <li>Use AI-generated people, faces or stand-ins for Mike or his family.</li>
          <li>Use hospital imagery of any kind, flags, party logos or politician photos.</li>
          <li>Use stock cliches: handshakes, skylines, laptop and coffee, sunsets with quotes.</li>
          <li>Invent artifacts. If a real email, flyer or page doesn't exist, don't fake one.</li>
        </ul></article>
      </div>
    </div>
  </section>
</main>
''' + footer()
write("brand.html", brand)
