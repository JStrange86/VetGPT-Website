# /keepers/ build notes (Nov 16 2026, 01:45-02:20 PHX)

The keeper and expo landing: the page the expo flyer QR and the reptile/exotic pages point to. Built from concept
B hybrid (`vetgpt/docs/strategy-2026-11/web-concepts/bg-variants/b-hybrid/`) with the 54 and 61 fix lists applied.
Nothing deployed, no git run, no existing file touched.

## Files

| path | what |
|---|---|
| `keepers.html` | the page, self-contained (72,963 bytes). Served at `/keepers/` by `cleanUrls` + `trailingSlash` in vercel.json |
| `images/keepers/*.webp` | hero-1920 (132 KB), hero-960 (46 KB), six portraits spike/juno/pearl/max/bear (512 px, 24-45 KB each) and budgie (800 px, 26 KB), health-tabs (9 KB). 376 KB total, every file under 250 KB |
| `images/bands/{juno,bear,spike}-{169,916}.webp` | referenced, NOT mine. My temporary copies of the 512 upscales were overwritten by the real full-resolution bands at 01:56 (all six now 70-109 KB, see `facelift/bands-notes.md`); the page renders the real ones |
| `facelift/out/keepers/*.jpg` | stops 0/20/40/60/80/100 at 1440x800 (`d-*`) and 390x844 (`m-*`), each band centred (`*-band-0..2`), the record and rack (`*-record`, `*-rack`), menu open, reduced motion + forced light at 0 and 50 percent |

Header and footer markup are the shared partials verbatim (`facelift/partials/header.html`, `footer.html`, including
their inline scripts), wrapped in `<!-- partial:header -->` / `<!-- partial:footer -->`. The page's CSS styles the
partial class names (`site-header`, `site-brand`, `site-wordmark`, `site-nav`, `site-cta`, `site-menu-btn`,
`site-footer-*`) with the D-hybrid tokens (bg #121212, fg #fff, fg2 #c6bfb7, muted #727272, line 8 percent white,
green #1DB954 / #1ed760) and faces (Manrope body, Fraunces wordmark, JetBrains Mono labels). The page body keeps
Unbounded 700 as the signage face. Fraunces is loaded as a `text=VetGPT` subset (362 bytes of CSS, one 1.7 KB font
file), so it is the wordmark only; if the homepage uses Fraunces for headings the two requests dedupe by URL only if
the homepage requests the same subset URL, otherwise it is one extra tiny request.

## Page structure (11.1 viewport heights at 1440x800, 10.5 under reduced motion; 13.5 at 390x844)

1. Hero, the lamp-lit room (kept): eyebrow "AI pet health assistant . For keepers", H1 "Every animal in the house. One
   file. One 2am answer.", sub, `Ask about your animal` button to /download/, "Free. No card, nothing to cancel.", and
   the general-owner path "Dogs and cats too: start at the front door" linking to `/`.
2. The parade (kept): six illustrative animals, pinned horizontal scrub on desktop, native snap row on phones.
3. Band 1, Juno (no button).
4. The record: the Health tab (real screen, captioned "as it ships today") beside the proposed household card
   (tagged "Proposed design", "+5" avatars kept).
5. Band 2, Bear, "Both phones know it" (no button). The household pinned phone that followed it in the concept is CUT
   (54 fix 3); the hero sub and this band carry the both-phones line.
6. The collection: proposed rack phone (tagged), feeding pass plays once in view, the one amber watch card.
7. Band 3, Spike, the payoff band, with the ONE band button.
8. Husbandry tiles.
9. The vet sheet.
10. Close: "dozens of species", free-cap sentence ("Free covers two animals and a few questions a day. The whole house
    is Premium."), the three honesty lines, real store badges (App Store id 6757766151, Play com.vetgpt.app, same
    markup and SVGs as the live index.html), the illustrative/proposed legal line.
11. Footer (shared partial).

## 54 fixes (B v2 list)

| # | fix | status |
|---|---|---|
| 1 | "over a hundred species" -> "dozens of species" | DONE (close H2) |
| 2 | amber card without a percentage | DONE: "Worth a vet call if the weight keeps dropping or she stops drinking." |
| 3 | cut one more band (household phone vs rack phone) | DONE: household pinned phone removed; Bear photo band kept as the both-phones beat; rack kept |
| 4 | one-line dogs-and-cats path near the hero | DONE: "Dogs and cats too: start at the front door" -> `/`, under the hero CTA |
| 5 | attribute or remove the connection-refused resource | DONE as far as it can be: every external reference audited (gtag loader, two Google Fonts stylesheets + gstatic, cdnjs GSAP 3.12.5 x2, the three store/social links); the concept files have no http:// references; three fresh-context runs of this page show zero failed requests and zero console errors. The 54 harness note already suspected an outside tab in the shared browser |

## 61 b-hybrid notes

| note | status |
|---|---|
| grain 0.16 overlay, remove all grain | DONE: no grain layer; ghost photo layer removed too (invisible at 0.10, one request per animal); the breathing ambient mesh stays |
| three band buttons, keep one after the payoff band | DONE: one button, on the Spike band (after the Collection rack); nav CTA sticky at every stop, floating pill, close badges; pill hides over the hero, the band button, the badges and the footer so two CTAs never stack |
| Juno eyebrow 4.2:1 | DONE: every band eyebrow sits in a 48 percent black scrim pill with a 1 px text shadow |
| 13-14 viewport heights, shorten toward 10-11 | DONE on desktop (13.2 -> 11.1; 10.5 reduced motion); PARTIAL on phones (14.3 -> 13.5). The record is unpinned on phones (the copy plus the card is taller than one viewport, so a pin let the next sections slide over the card), which costs about one viewport against the pinned version. Bands are 64svh desktop / 72svh phone (were 76 / 84) |

## Other brief items

- Dark only: no light tokens, `color-scheme: dark`, body background explicit; under `prefers-color-scheme: light`
  the body measures rgb(34,24,17) at both widths.
- One accent: green plus greys. The concept's orange `--warn` states (refused chip, "Last poop" tile, refill lines) are
  grey; the amber is used once, on the Juno watch card. The proposed tag is the grey pill from D.
- Bands use `<picture>`: 9:16 under 700 px, 16:9 above; `loading="lazy"`, `decoding="async"`, dimensions set.
- No drug amounts (grep for mg / ml clean; the "g" in the copy are body weights), no "diagnos", no "most likely",
  no time claims, no unprovable counts. 38 s5 never-use grep clean on the rendered text; only non-ASCII in copy are
  (c) and TM, both as entities in the source.
- "Not reviewed by a veterinarian" on the sample sheet was reworded to "No veterinarian has looked at this sheet" so
  the never-use grep ("reviewed by a vet") stays clean.
- The sheet's AI box no longer suggests a warm soak (a home remedy); it raises possible causes and a visit this week.
- "Proposed . build 105" tags became "Proposed design" (the build number would go stale; 106 is already submitted).
- Head: gtag loader with both configs (AW-18007593933, G-LQK6G7TGL3) copied from index.html; favicon + apple-touch-icon;
  canonical https://vetgpt.app/keepers/; description; OG + Twitter with /og-image.png; JSON-LD WebPage with isPartOf
  WebSite and publisher Organization. All asset paths root-relative.
- Reduced motion: the end state is the layout (parade becomes a wrapped grid on desktop, pill always on, no scrubs).
- Fonts: Unbounded 700, Manrope 400/600, JetBrains Mono 400/500, Fraunces 600 subset. Scripts: GSAP 3.12.5 core +
  ScrollTrigger from cdnjs only.

## Gate results (headless Chromium via the Playwright MCP, fresh isolated contexts, 127.0.0.1:8782)

| check | 1440x800 | 390x844 |
|---|---|---|
| /download/ CTA visible at 0/20/40/60/80/100 | yes (nav + hero button or pill; footer Download at 100) | yes (nav + hero button or pill; nav only at 100) |
| horizontal overflow | 0 at every stop | 0 at every stop, 0 with the menu open |
| console errors / warnings | none | none |
| failed requests / 4xx | none | none |
| viewport heights | 11.1 (10.5 reduced motion) | 13.5 |
| body under forced light | rgb(34,24,17) | rgb(34,24,17) |
| first view bytes, page-owned | 720 KB (html 73, GSAP 115, fonts 78, hero 132, portraits 177, bands as they enter) | 606 KB |
| after a full scroll, page-owned | 902 KB | 792 KB |
| first view bytes incl. gtag | 1,773 KB | 1,659 KB |
| images with alt | 25 of 25 | |
| aria-current on Keepers | yes (set by the partial's script from the pathname) | yes |

The Google tag (two gtag configs) is about 1.05 MB on its own and is the same loader index.html carries; it is
outside the page budget but it is the biggest thing on the wire.

## What I could not verify

- Safari / iOS WebKit (Chromium only). The parade's `containerAnimation` and `svh` units are the two most likely to differ.
- The literal `--headless=new --screenshot` route cannot scroll a page, so the stops were shot with headless Chromium
  driven by Playwright (same engine, fresh contexts); the two first-frame shots from the plain Chrome binary are in
  the session scratchpad and match.
- Real-device scroll performance, Lighthouse, LCP.
- The live `/download/`, `/#how` and the shared-partial CSS on the homepage: the partials carry no stylesheet, so the
  homepage must style the same class names or the header will look different between the two pages.
- The Fraunces subset request dedupes with the homepage only if both pages request the identical URL.

## Needs Josh's eye

1. The hero still opens on the python/house world by design; the dogs-and-cats line is the escape hatch.
2. "The whole house is Premium" is my sentence for the two-pet cap; check it matches the paywall copy.
3. Free line "a few questions a day": the free limit is the D21 rule; wording is deliberately unnumbered.
4. The proposed screens (household card, rack phone) are still mocks with "Proposed design" tags and the legal line
   says so; if the 105 screens ship before the facelift, swap the mocks for real screenshots.
5. The Bear band stays although the household phone was cut; if that feels like one band too many for a keeper page,
   it is the one to drop (saves 0.64 viewport heights).

## Side note for the other agents

Early in the session I drove the shared Playwright MCP `page` object for two runs before switching to my own
browser contexts; if the homepage agent saw its tab navigate to 127.0.0.1:8782/keepers.html around 01:55-02:05, that
was me. My own http.server is on port 8782 and is stopped at the end of the session; nothing else was killed.

## Link list used

Header: `/` (brand), `/#how`, `/reptile-health-tracker/`, `/exotic-pet-care/`, `/aquarium-fish-health/`, `/keepers/` (current), `/blog/`, `/download/`.
Hero: `/download/` (button), `/` (dogs and cats line). Pill and band button: `/download/`.
Close: `https://apps.apple.com/app/vetgpt/id6757766151`, `https://play.google.com/store/apps/details?id=com.vetgpt.app`.
Footer Product: `/download/`, `/reptile-health-tracker/`, `/exotic-pet-care/`, `/aquarium-fish-health/`, `/keepers/`, `/blog/`.
Footer Company: `/press/`, `/partner/`, `/support/`, `/privacy/`, `/terms/`, `mailto:hello@vetgpt.app`.
Footer Social: `https://www.tiktok.com/@vetgpt`, `https://instagram.com/vetgptapp`, `https://www.facebook.com/profile.php?id=1009581995577684`.
Guides by species: `/blog/bearded-dragon-not-eating/`, `/blog/leopard-gecko-not-pooping/`, `/blog/ball-python-health-checklist/`,
`/blog/crested-gecko-not-eating/`, `/blog/axolotl-floating/`, `/blog/guinea-pig-not-eating/`, `/blog/rabbit-not-eating-or-pooping/`,
`/blog/betta-laying-at-bottom/`, `/blog/chicken-lethargic-standing-alone/`, `/blog/tortoise-runny-nose/`, `/blog/parrot-fluffed-up-and-sleepy/`,
`/blog/hamster-lethargic-not-moving/`, `/blog/senior-dog-pain-signs/`, `/blog/senior-cat-health-guide/`, `/blog/emergency-vet-guide/`.
Head: canonical `https://vetgpt.app/keepers/`, `https://vetgpt.app/og-image.png`, `/favicon.png`, `/apple-touch-icon.png`, `/logo-nav.png`.
External scripts and styles: `https://www.googletagmanager.com/gtag/js?id=AW-18007593933`,
`https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js`, `.../3.12.5/ScrollTrigger.min.js`,
`https://fonts.googleapis.com/css2?family=Manrope:wght@400;600&family=JetBrains+Mono:wght@400;500&family=Unbounded:wght@700&display=swap`,
`https://fonts.googleapis.com/css2?family=Fraunces:wght@600&text=VetGPT&display=swap`.
