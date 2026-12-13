# PROJECT GUIDE: The Build (Mike Montes)

One life. Every part of it. Mike Montes's personal brand site: The Build channel and podcast, the companies he owns, and his story. Audience: men 40 and older who own or run something.

## Files
| Path | What it is |
|---|---|
| index.html, episodes.html, about.html, brand.html | The four pages. Generated; do not hand-edit. |
| tools/gen.py | Page generator: shared header/footer, icons, episode and company data. Edit here, then run `python3 tools/gen.py`. The output must stay byte-identical to the committed HTML. |
| _work/videos.json | YouTube data used by gen.py (TubeAlfred read of @TheBuildNow, Dec 11, 2026). |
| assets/css/site.css | The one token system and all styles. |
| assets/js/site.js | Motion, mobile menu, click-to-load YouTube, Pause motion. |
| assets/brand/ | Official logo files from the brand kit (SVG outlined paths + PNG). Use as supplied. |
| assets/fonts/ | Figtree (Regular, Medium, SemiBold, ExtraBold), Barlow Condensed ExtraBold, Caveat Medium as woff2, with OFL licenses. |
| assets/img/ | WebP images with explicit width/height: episode thumbnails (640/1280), Shorts (360/540), Mike photos, brand textures, OG image. |
| TheBuild-Brand-Standards.pdf | Letter PDF of brand.html. Rebuild with `python3 tools/pdf.py` whenever brand.html or site.css changes. |
| tools/verify.py, tools/shoot.py | Playwright checks and screenshots (local server on :8642). |

Publish rule: `gh-pages` gets only the four HTML pages, assets/, TheBuild-Brand-Standards.pdf, CNAME and .nojekyll. PROJECT_GUIDE.md and SCOPE.md stay on `main`. `_work/`, `shots/`, `tools/` and README.md are excluded from `gh-pages`.

## Brand system (source: /workspace/mike-youtube/brand-kit)
Colors by role:
| Token | Hex | Role |
|---|---|---|
| --paper | #F2EEE5 | Primary background |
| --paper-shade | #E6E0D3 | Alternating bands, secondary panels |
| --charcoal | #484848 | Headlines, body (7.9:1 on Paper) |
| --rust | #AD512C | Accent only: rule, buttons, highlights (Paper on Rust 4.55:1) |
| --rust-deep | #8F4123 | Rust button hover, small rust text |
| --line | #C5C1B6 | Blueprint Line: borders, dividers |
| --ink | #A7A193 | Manuscript Ink: labels on Cut Black |
| --margin | #666259 | Small caps labels, Scripture refs |
| --black | #0D0D0D | Cut Black: statement bands and footer only |
Ratio about 80% Paper, 15% Charcoal, 5% Rust.

Type: display statements Barlow Condensed ExtraBold caps; headlines Figtree ExtraBold; body Figtree Regular 1.25rem / 1.6; labels Figtree SemiBold caps tracked .18em; Caveat Medium for one margin note at most. All sizes in rem (clamp with a rem floor).

Brand rules that override general house style: no drop shadows, glow, outlines or decorative gradients; no emojis; no AI people or Mike stand-ins; no hospital imagery, flags, party logos or politician photos; Scripture is ESV, exact, with reference, never in Rust. Depth comes from the kit's paper, blueprint grid and manuscript textures (rendered with brand-kit/_src/tex.py), 1px frames, the offset photo frame, overlap and the Cut Black band.

## Layout
Mobile first: 390px base, breakpoints 640px and 1024px. Wrap 88% / 84% / 82%, max 77.5rem. 12-column grid; column gaps are px (12 to 32px) so they never outgrow a 320px screen at 200% text. Classes: `.lg-N` spans, `.lg-start-N` starts (both use `grid-column: auto / span N` so a start never collapses the span). Bands are full-bleed, no radius, padding clamp(4rem ... 9rem).

## Content rules
- Copy is Mike's own published words (Episode 1 script, episode descriptions) or plain facts from his confirmed profile. Do not invent numbers, testimonials, quotes or episodes. No subscriber or view counts.
- Company one-liners come from each company's own site.
- Lowercase domains in "Visit" links, with `<wbr>` before each dot (generated in co_card).
- Never use the word for an online seminar; say "live session" or "class".

## QA status
- Mobile Bandit r1 (Dec 11, 2026): GO after fix.diff (sha1 84b1f6e1), applied. 6 Medium and 9 Low fixed. L16 (do not publish _work/, tools/, shots/) is handled by the publish rule above. L17 (proto notes) and L18 (font family count) fixed in the final cleanup.
- Playwright (1440, 390, 320, 320 at 200% text, all 4 pages): 0 console errors, 0 broken images, 0 horizontal overflow, CLS 0.

## How to update
- New episode: refresh _work/videos.json from the YouTube feed, add the episode to EPISODES in gen.py, add 640/1280 WebP thumbnails, run gen.py.
- Spotify show URL: in place (SPOTIFY in gen.py = https://open.spotify.com/show/3psBSqFS4TueMi8qtp0SCg). To change it, edit SPOTIFY and run gen.py.
- New photo of Mike: replace assets/img/mike-outdoor-* (4:5, 540 and 810 wide) and/or mike-studio-* (480 and 800 wide), keeping the file names and sizes.
