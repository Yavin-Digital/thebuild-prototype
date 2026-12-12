# SCOPE: The Build (Mike Montes personal brand site)

Slug: `thebuild` · Review URL (after publish): https://thebuild.clientreview.co · Prototype: `/workspace/thebuild-prototype/`
Status: Phase 2 prototype, v1 (Dec 11, 2026). Mobile Bandit r1: GO after fix.diff (sha1 84b1f6e1), applied. Final cleanups applied Dec 11, 2026 evening CT.
Owner and approver: Mike Montes. The approved prototype is the build target. Do not add pages, sections, colors or type that are not here.

## Pages (4, all required)
| Page | File | Bands, in order |
|---|---|---|
| Home | index.html | 1 Hero (display line "A living is not a life.", lede, one primary CTA Watch the latest episode, text link Read my story, Mike photo) · 2 Latest episode (click-to-load YouTube player + 2 earlier episode cards) · 3 What The Build is (4 cards: Legacy, Faith, Family, Freedom) · 4 March 2020 statement (Cut Black) · 5 Meet Mike (photo, copy, 4-step timeline) · 6 Companies (6 owned cards) · 7 Watch and listen (YouTube, Spotify, TikTok cards) · 8 Close (stacked logo, subscribe) |
| Episodes | episodes.html | Page hero · Full episodes (3, newest first, chapters, Scripture refs, Watch/Listen) · Shorts (10, 9:16 thumbnails) · Watch and listen cards |
| My story | about.html | Page hero · Chapters 01 Learning the craft, 02 Going out on my own, 03 March 2020 (Cut Black), 04 Faith that shows up in the week, 05 Why The Build · Companies (#companies, 7 owned + PrintThru) · Partnerships (4) · Built and sold (EnsureWP) · Close (Cut Black) |
| Brand standards | brand.html + TheBuild-Brand-Standards.pdf | Cover · Download bar · 01 Logo · 02 Color · 03 Typography · 04 Buttons · 05 Voice and tone · 06 Usage rules |

Global: sticky frosted header (wordmark, Episodes, My story, Companies, Subscribe; menu button under 1024px), footer (stacked logo, Watch and listen links, site links, Pause motion).

## Companies (as approved for v1)
Owned (about.html): Yavin Digital (yavindigital.com), The Tribe Maker (thetribemaker.com), Niche Agency (nicheagency.co, Southlake TX, since 2011), Breakthrough to Impact (links to thetribemaker.com), Texas Threads (weartexasthreads.com), Doorstep Local (doorsteplocal.com), Fishbowl Radio Network (fbrn.us), PrintThru (details coming soon, no link).
Home shows 6 owned: all of the above except Breakthrough to Impact and PrintThru.
Partnerships (labeled Partner, "stake, not owned outright"): FreedomPlace, CapLife Invest, Apex Peptide IQ, DrinkFre (with macron). No links yet.
Built and sold: EnsureWP (co-founded 2017, sold January 2020), ensurewp.com.
Do not add any company, client or partner that is not listed above without Mike's yes.

## Channels
- YouTube: @TheBuildNow, channel ID UCTaQZ4t-Q5ZyZZKDb9vs4Bw. Subscribe link uses ?sub_confirmation=1.
- Spotify: show URL not available yet. All Spotify links open https://open.spotify.com/search/The%20Build%20Mike%20Montes/podcasts, with a visible "Show page coming soon" line on the Spotify card. Swap to the show URL when Mike sends it (constant SPOTIFY in tools/gen.py).
- TikTok: https://www.tiktok.com/@mikebmontes.

## In scope for development
- Static pages above, same IA, copy, order and assets. Episode data from the public YouTube feed (title, date, length, description, chapters); Shorts filtered from the main slot.
- Click-to-load YouTube embed (youtube-nocookie), no player loads before a tap.
- Motion as built: IntersectionObserver reveals (cubic-bezier(.2,.7,.2,1), 70ms stagger), headline letter assembly, rule draw-in, hover lift, Pause motion toggle saved in localStorage. All still under prefers-reduced-motion. CLS 0.
- Accessibility as verified: rem type (20px body), 0 overflow at 320px with 200% text, tap targets 44px or more, AA contrast, visible focus, skip link.

## Out of scope (v1)
Email signup, contact or speaking form, /watch archive by topic, /books, CMS, analytics (add GA4 only on Mike's yes), domain and DNS changes, a precinct or civic chapter, family names beyond "Tabbie" (already public in Episode 1), family photos.

## Pending from Mike (does not block review)
1. Spotify show URL. 2. New photo of Mike (current headshots are temporary placeholders). 3. PrintThru one-liner and link. 4. Partnership descriptions and links. 5. Final domain (site plan recommends mikemontes.co). 6. Channel display name "The Build Now" vs "The Build".
