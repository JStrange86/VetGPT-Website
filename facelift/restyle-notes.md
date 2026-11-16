# Site-wide restyle: notes for the integrator (Nov 16 2026)

Scope: every inner page gets the shared header, footer, type and colors of the new homepage.
Nothing in the repo was modified in place tonight except these NEW files:

- `site.css` (14 KB) - the one shared stylesheet (tokens, type, header, footer, `.prose`, `.cta-box`, buttons)
- `facelift/partials/header.html`, `facelift/partials/footer.html` - canonical chrome markup
- `facelift/tools/restyle.py` - the transform (stdlib only; beautifulsoup4 is not installed and is not needed)
- `facelift/tools/check.py` - link and sanity checker
- `facelift/out/site/**` - the DRY-RUN output, mirroring the repo layout (87 pages)
- `facelift/out/restyle-report.md` - the per-page table as generated
- `facelift/out/shots/*.jpg` - renders of 8 representative pages at 1440x900 and 390x844 (plus menu-open and two full-length)

No git command was run. Nothing was deployed.

## How to apply

From the repo root, after the homepage and keepers pages have landed (so `/keepers/` resolves):

    python3 facelift/tools/restyle.py --apply
    python3 facelift/tools/check.py . --repo . --baseline . --quiet

`--apply` rewrites the 87 pages in place from their current content (not from `facelift/out`).
The transform is idempotent: a second `--apply` finds the `<!-- partial:header -->`,
`<!-- partial:footer -->` and `<!-- facelift:head -->` markers and refreshes those regions only,
so partial edits can be re-rolled later with one command. Add `--keep-old-fonts` if you want
to leave the old Outfit / DM Sans `<link>`s in place (they are removed by default; see below).

Before the first `--apply` on the real tree, consider re-running the dry run and diffing one
page of each template against `facelift/out/site` to confirm nothing moved under you:

    python3 facelift/tools/restyle.py --only support.html --only blog/index.html
    diff support.html facelift/out/site/support.html

`site.css` must ship at the site root (`/site.css`); root-relative like every other asset.

## What the transform does to each page

1. `<head>`: inserts, immediately AFTER the page's own `</style>`, a marked block with two
   preconnects, ONE Google Fonts link (Fraunces opsz 9..72 wght 500;700, Manrope 400-700,
   JetBrains Mono 500, display=swap), `<link rel="stylesheet" href="/site.css">`, and a small
   `<style id="facelift-override">` with the per-template padding fixes (the old fixed navs were
   compensated with 120-140px of top padding; the new header is sticky and in-flow). Because
   site.css loads after the page CSS, its `:root` tokens override the page's own token names
   (`--bg`, `--text`, `--green`, `--font-display`, `--bg-primary`, `--text-primary`, ...), which
   is what recolors the body of every page to the warm ground and Fraunces/Manrope without
   editing inline CSS.
2. Removes the page's old Google Fonts `<link>`s (Outfit / DM Sans / old JetBrains loads) so
   each page loads one font sheet instead of two. Nothing else in `<head>` is touched: gtag,
   JSON-LD, canonical, OG/Twitter, favicon, meta description are byte-identical (verified by
   script over all 87 pages: the only head differences are the font links and the new block).
3. Replaces the chrome header (`<header class="nav">`, `<header class="page-header">`, or the
   species template's top-level `<nav class="nav">`) with the header partial, and removes the
   orphan `<div class="mobile-menu" id="mobileMenu">` that followed it on 76 pages. Pages with no
   chrome header (download, creators) get the partial inserted right after `<body>`.
4. Replaces the last `<footer>` with the footer partial (inserted before `</body>` when absent).
5. Adds class `prose` to the one clear article container: `.article-body` on the 72 blog posts,
   `main.container` on privacy/terms/support/delete-account/delete-data, `article.article` on
   axolotl-water-parameters and ball-python-feeding-chart. It does not create a new `<main>`
   (those pages already have one; nesting would be invalid) and it never forces it on landing
   layouts (species pages, press, partner, blog index, download, creators = `n/a`).
6. Body scripts are preserved byte-for-byte with ONE deliberate exception: the five legacy
   mobile-menu lines (`const nav = ...`, `nav.classList.toggle('scrolled'...)`,
   `menuBtn/menuClose/#mobileMenu` listeners) are removed when present, because their targets go
   away with the old header and the first of them throws, which on blog/index.html would have
   killed the category filter and featured rotator that follow in the same script. Exact-line
   match only; everything else in every script is untouched (verified by script). The
   download.html attribution script is untouched, and the chrome contains no store links, so
   its `a[href*="apps.apple.com"]` / `a[href*="play.google.com"]` selectors still hit only the
   two page buttons.

## Result table

87 pages transformed, 87 clean, 0 warnings, 7 skipped. Legend: Y = replaced, Y+ = inserted
(page had none), n/a = landing/utility layout, prose not applicable.

Skipped (untouched, by design):

| page | reason |
|---|---|
| index.html | homepage, rebuilt tonight by the homepage agent |
| index-new.html | homepage draft (homepage agent) |
| keepers.html | keepers landing, built tonight by the keepers agent |
| reviewers.html | App Review utility, robots-disallowed; keeps its own plain layout |
| share.html | app utility: renders shared reports fetched from the Supabase share function |
| confirmation.html | auth utility: email-confirm redirect that opens the app |
| tiktok-demo.html | internal TikTok publisher tool, noindex; not a site page (my addition to the skip list) |

Summary by template:

| template | pages | header | footer | prose | override applied |
|---|---|---|---|---|---|
| blog posts (`blog/*.html` except index) | 72 | Y | Y | Y (.article-body) | `.article-wrap{padding-top:40px}` |
| blog index | 1 | Y | Y | n/a | `.blog-hero{padding-top:64px}` |
| species landings (reptile, exotic, aquarium) | 3 | Y (was `<nav class="nav">`) | Y | n/a | `.hero{padding-top:4.5rem}` |
| root articles (axolotl-water-parameters, ball-python-feeding-chart) | 2 | Y | Y | Y (article.article) | `.hero{padding-top:4.5rem}` |
| legal/support (privacy, terms, support) | 3 | Y | Y | Y (main.container) | `main.container{padding-top:3.5rem}` |
| Play deletion pages (delete-account, delete-data) | 2 | Y | Y | Y (main.container) | none needed (their header was static) |
| press, partner | 2 | Y | Y | n/a | `.page-wrap{padding-top:56px}` |
| download | 1 | Y+ | Y+ | n/a | `body{display:block;padding:0}.wrap{margin:64px auto 80px}` |
| creators | 1 | Y+ | Y+ | n/a | `.page{padding-top:32px}` |

The full 87-row table is appended at the end of this file (copied from `facelift/out/restyle-report.md`).

## Pages where detection failed

None. Every page was matched by one of the three header patterns and the footer pattern.

## Things the integrator should do by hand (not done tonight)

- **creators.html**: has no `<h1>` (check.py's only error; pre-existing). Its one-pager layout
  is tight at 390px with the new display face on "Annual plans earn you 6.6x more"
  (`facelift/out/shots/creators-390.jpg`). Fine for a page sent as a link to creators; worth a
  glance. It also still says "Download Free" nowhere, but its copy uses "Founder's Pricing";
  no copy was changed.
- **Species pages keep their own per-species accent** (amber/red gradient on reptiles, cyan on
  aquarium, purple on exotics) and their amber download buttons. The chrome is one-accent
  green; converting the page bodies to one accent is a per-page pass, not a chrome pass. If you
  want the cheap version, alias `--accent-amber`, `--accent-cyan`, `--accent-purple` in
  `site.css :root` and re-render; I did not, because the gradient text would turn green-to-red.
- **Copy**: check.py (with `--baseline .`) shows pre-existing never-use words on 38 pages
  (mostly "diagnose/diagnosis" in blog articles, plus "unlimited", "24/7", "instant",
  "accurate", one "AI vet", one model name) and 2 pre-existing em dashes in download.html's
  script comments. None were introduced tonight; none were removed (not a copy pass).
- **/keepers/ does not exist yet**: the header and footer link to it. check.py was run with
  `--expect /keepers/`. Apply after keepers.html lands, or every page carries a dead link.
- **Homepage anchor**: the header's "How it works" points at `/#how`. The homepage agent must
  give its how-it-works section `id="how"`, or change the partial and re-run.
- **Footer brand line** ("An AI pet health assistant for every animal in the house. Ask
  anything. Keep everything. Hand it to your vet.") is taken from 38/50; if the homepage agent's
  footer differs, make the partial match and re-run so the chrome is identical everywhere.
- **sitemap.xml / robots.txt / vercel.json / .well-known**: untouched. The audit's open items
  (blog canonicals, orphan posts, press.html's stale App Store id) are still open.

## What I could not verify

- Rendering in Safari/iOS (Chrome headless only). `color-mix()` in the header background has a
  `@supports` fallback; `text-wrap:balance` degrades silently.
- Real font rendering under Vercel (fonts came from Google over the network during the local
  renders, so what you see in the shots is the real Fraunces/Manrope/JetBrains Mono).
- The live `/download/` redirect flow with UTM parameters: I only confirmed the script and the
  two store anchors are byte-identical and that the chrome adds no store links.
- `?noredirect=1` QA path and the share/confirmation utilities: untouched and unrendered.

## Rendering notes

Desktop Chrome enforces a minimum window width of about 500px, so a plain
`--window-size=390,844` screenshot lies (the layout is wider than the capture). The 390px shots
were made through a same-origin iframe harness (390x844 iframe inside a 600px window, then
cropped), which gives a true 390px viewport; the harness also clicks the menu button for the
menu-open shot. Playwright MCP was tried first and found to share a browser with another agent
running tonight; it was abandoned after a handful of navigations (see the report to the caller).

Shots: `facelift/out/shots/` - `blog-index`, `blog-senior-dog-pain-signs`, `support`, `press`,
`download`, `privacy`, `reptile-health-tracker`, `creators` at `-1440` and `-390`, plus
`blog-index-390-menu-open`, `support-1440-full`, `blog-senior-dog-pain-signs-1440-full`,
`download-1440-full`.

## Design decisions worth knowing

- Chrome classes are namespaced (`site-header`, `site-nav`, `site-cta`, `site-footer`, `site-brand`)
  so none of the pages' old `.nav` / `.footer` rules apply to the new markup; the override blocks
  only need to fix top padding. `.mobile-menu{display:none!important}` is in site.css as a belt
  for any page where an old menu survives.
- Legacy token aliases live in `site.css :root` (`--bg`, `--bg-elevated`, `--bg-primary`,
  `--text-secondary`, `--border`, `--font-display`, ...). Removing them would revert the page
  bodies to the old palette; they are the mechanism, not cruft.
- `[class] h1, [class] h2, [class] h3` in site.css exists because the species and legal templates
  hardcode `font-family:'Outfit'` on selectors like `.hero h1` (specificity 0,1,1); the rule ties
  that specificity and loads later, so Fraunces wins there too.
- The mobile menu panel sits outside the sticky header's box; Chrome clips an overflowing child's
  background under a `backdrop-filter` ancestor (text still paints), so while `.open` the header
  goes solid and unblurred. Keep that if you restyle the header.
- Wordmark keeps the live two-tone (white "Vet", green "GPT") and the TM as `&trade;`; copyright
  as `&copy;`; the partials and site.css are pure ASCII. Footer year is set by a 1-line script,
  with 2026 as the static fallback.

## Full per-page table
| page | header | footer | prose | warnings / notes |
|---|---|---|---|---|
| aquarium-fish-health.html | Y | Y | n/a | species hero top pad 8rem->4.5rem; 9 old font <link>s removed; header replaced <nav class="nav">; footer replaced <footer class="footer"> |
| axolotl-water-parameters.html | Y | Y | Y | species hero top pad 8rem->4.5rem; 9 old font <link>s removed; header replaced <nav class="nav">; footer replaced <footer class="footer">; prose on article.article |
| ball-python-feeding-chart.html | Y | Y | Y | species hero top pad 8rem->4.5rem; 9 old font <link>s removed; header replaced <nav class="nav">; footer replaced <footer class="footer">; prose on article.article |
| blog/2am-pet-health-panic.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 10 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/ai-pet-health-care.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 10 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/axolotl-floating.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/ball-python-health-checklist.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/bearded-dragon-health-checklist.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 10 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/bearded-dragon-not-eating.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/betta-fish-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/betta-laying-at-bottom.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/boa-constrictor-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/budgie-parakeet-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/budgie-sitting-at-bottom-of-cage.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/canine-cognitive-dysfunction.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/capuchin-monkey-care-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/capybara-care-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/cat-health-tracking.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 10 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/chameleon-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/chicken-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/chicken-lethargic-standing-alone.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/chinchilla-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/coati-care-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/cockatiel-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/conure-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/corn-snake-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/cow-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/crested-gecko-not-eating.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/duck-limping.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/emergency-vet-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 10 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/exotic-pet-health-tracker.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/ferret-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/goat-not-chewing-cud.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/goldfish-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/goose-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/guinea-pig-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/guinea-pig-not-eating.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/hamster-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/hamster-lethargic-not-moving.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/horse-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/horse-pawing-and-looking-at-belly.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/how-to-track-dog-medications.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/iguana-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/iguana-turning-dark.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/index.html | Y | Y | n/a | blog-hero top pad 140->64; 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; 6 legacy menu line(s) removed from body script |
| blog/kitten-first-year-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/leopard-gecko-health-checklist.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/leopard-gecko-not-pooping.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/marmoset-care-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/mini-pig-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/parrot-fluffed-up-and-sleepy.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/parrot-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/pet-health-history.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/pet-health-records.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/pet-medication-tracking.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 10 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/pony-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/preparing-for-vet-visit.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 10 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/puppy-first-year-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/rabbit-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/rabbit-not-eating-or-pooping.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/rat-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/rat-sneezing-a-lot.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/senior-cat-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/senior-dog-pain-signs.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 10 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/skunk-care-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/sloth-care-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/snake-soaking-in-water-bowl.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/spider-monkey-care-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/sugar-glider-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/sulcata-tortoise-care-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/tarantula-care-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/tarantula-death-curl.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/tortoise-runny-nose.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/turtle-not-basking.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/turtle-tortoise-health-guide.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| blog/venomous-snake-keeper-safety.html | Y | Y | Y | article-wrap top pad 120->40 (nav no longer fixed); 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; prose on .article-body; 5 legacy menu line(s) removed from body script (empty script dropped) |
| creators.html | Y+ | Y+ | n/a | creators one-pager top pad; 7 old font <link>s removed; no chrome header existed; partial inserted after <body>; no footer existed; partial inserted before </body> |
| delete-account.html | Y | Y | Y | 9 old font <link>s removed; header replaced <header class="page-header">; footer replaced <footer class="footer">; prose on main.container |
| delete-data.html | Y | Y | Y | 9 old font <link>s removed; header replaced <header class="page-header">; footer replaced <footer class="footer">; prose on main.container |
| download.html | Y+ | Y+ | n/a | download: body no longer a centered flex column; 7 old font <link>s removed; no chrome header existed; partial inserted after <body>; no footer existed; partial inserted before </body> |
| exotic-pet-care.html | Y | Y | n/a | species hero top pad 8rem->4.5rem; 9 old font <link>s removed; header replaced <nav class="nav">; footer replaced <footer class="footer"> |
| partner.html | Y | Y | n/a | page-wrap top pad 120->56; 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; 5 legacy menu line(s) removed from body script |
| press.html | Y | Y | n/a | page-wrap top pad 120->56; 9 old font <link>s removed; header replaced <header class="nav">; orphan #mobileMenu removed; footer replaced <footer class="footer">; 5 legacy menu line(s) removed from body script (empty script dropped) |
| privacy.html | Y | Y | Y | legal container top pad 7rem->3.5rem (header no longer fixed); 9 old font <link>s removed; header replaced <header class="page-header">; footer replaced <footer class="footer">; prose on main.container |
| reptile-health-tracker.html | Y | Y | n/a | species hero top pad 8rem->4.5rem; 9 old font <link>s removed; header replaced <nav class="nav">; footer replaced <footer class="footer"> |
| support.html | Y | Y | Y | legal container top pad 7rem->3.5rem (header no longer fixed); 9 old font <link>s removed; header replaced <header class="page-header">; footer replaced <footer class="footer">; prose on main.container |
| terms.html | Y | Y | Y | legal container top pad 7rem->3.5rem (header no longer fixed); 9 old font <link>s removed; header replaced <header class="page-header">; footer replaced <footer class="footer">; prose on main.container |

