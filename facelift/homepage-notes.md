# Homepage facelift: index-new.html (built Nov 16 2026, overnight)

Branch `facelift-2026-11`. Nothing deployed. `index.html` untouched. Source concept: `docs/strategy-2026-11/web-concepts/bg-variants/d-hybrid` (D skeleton + ambient tint + photo bands), with the B hybrid band copy pattern and the H ledger printed sheet grafted in, and the 61 section 3 and 54 "D" fix lists applied.

## Files written

- `/index-new.html`: the complete page, CSS and JS inline, 121,131 B (about 54 KB gzip). Tab and close-band pet avatars are inlined as 128 px WebP data URIs (about 36 KB of the 121).
- `/images/bands/max-169.webp, max-916.webp, pearl-169.webp, pearl-916.webp`: placed as temporary 512-upscale copies from the f-hybrid concept at 01:50; the band agent overwrote all six Max/Spike/Pearl files by 02:05 (sizes 70 to 97 KB each). The page references only the six filenames the spec gave, via `<picture>` (916 under 700 px, 169 at 700 px and up).
- `/facelift/homepage-notes.md`: this file.
- `/facelift/out/home/`: screenshots, jpg q70. `home-1440-000..100.jpg`, `home-390-000..100.jpg` (0, 20, 40, 60, 80, 100 percent), `home-1440-reduced-motion.jpg`, `home-390-reduced-motion.jpg`, `home-390-menu-open.jpg`.

## What the page is

1. Sticky story stage (id `how`, the "How it works" anchor): hero copy on the left (eyebrow "AI pet health assistant", the 38 headline, the sub-line, scroll hint), the phone on the right. Scroll scrubs one night: Max in full (type, verdict with the go-now line, save sheet, 7:00 lock-screen check-in, record row); then the Max band slides over the stage; Spike cut to one exchange (question with his husbandry numbers in it, verdict, record); Spike band; Pearl cut to one exchange (question, verdict quoting the two sheets, record with the Oct 3 and Nov 2 rows already there). Tabs above the phone replay any animal. Story length: 2.1 + 0.9 + 0.85 + 0.9 + 0.85 viewport heights of scroll, plus the stage itself.
2. Pearl band as a normal flow section after the story, 100svh, carrying the ONE band button.
3. "Hand it to your vet": the printed visit summary as a paper sheet, for Pearl: animal / kept as / weight; reason for visit; signs as checkbox squares; timeline with a source tag on each line (clinic PDF, owner); medication and diet on file with "Amounts are not printed here; the prescription is yours."; a boxed "What the owner was told (AI, not reviewed)"; three questions for the vet; footer "Prepared in VetGPT by the owner. Not reviewed by a veterinarian. General guidance from an AI, not an examination; your vet decides." The sheet carries a small "Illustrative layout" pin (see Josh's eye, item 3).
4. Honesty viewport: "Not a vet. Never a dose. Never replaces yours." plus the examination line.
5. "People who kept the record": the four live testimonials, exact quotes, same photos (`/jessica-avatar.png`, `/brody-avatar.jpg`, `/wola-avatar.jpg`, `/pumpkin-avatar.jpg`), quiet two-column cards, lead line "Their words and their animals, shown with their permission. The pets elsewhere on this page are illustrative and belong to no one."
6. Close: household line, the three pet avatars, the two store badges (concept SVG badges, real URLs: App Store id6757766151, Play com.vetgpt.app), "Free to start. The record is always yours, no card."
7. Footer partial, then the floating pill ("Ask about your pet", appears after 0.8 viewport of scroll).

Ambient: fixed background with three slow radial blobs tinted per animal (dog warm, dragon amber, cat cool, "house" neutral after the story). No grain, no ghost photograph layer. Body background is the warm ink, never flat #121212.

Plumbing carried from the live index.html exactly: gtag loader with both configs (AW-18007593933 and G-LQK6G7TGL3), the whole JSON-LD graph, canonical, favicon + apple-touch-icon, impact-site-verification, google-site-verification, og:image/og:url/og:type, twitter card. Rewritten: title, meta description, og:title/og:description, twitter title/description. Dropped: the hero-poster preload (no video on the new page), the Outfit/DM Sans font loads.

Fonts: Google Fonts only, `Fraunces:opsz,wght@72..144,500..600` (subset from the concept's opsz 9..144) + Manrope 400/600/700 + JetBrains Mono 400/500. Scripts: GSAP 3.12.5 core + ScrollTrigger from cdnjs (the pinned, sequenced timeline needs it); everything else is plain CSS. Reduced motion and no-JS render the finished composition (record state) with a static 7:00 check-in card above the phone and the five transcript steps clickable.

## 61 section 3 fixes (ordered)

1. Band exit stop (headline clipped under nav, band button under nav button): DONE. The two overlay bands fade their copy out from 70 to 78 percent of their segment, before the sticky releases; the Pearl flow band fades its copy and button over the first 40 percent of its exit. Verified with a 4-percent-step scan at 1440x800 and 390x844: no band eyebrow, headline or button with effective opacity over 0.3 ever sits in the nav bar's band.
2. Re-crop bands from full-res originals: DONE by the band agent (files landed in `images/bands/`); page uses `<picture>` with the 9:16 crop under 700 px. The bottom scrim is kept (58 percent height desktop, 64 percent phone).
3. Honesty line for the photographs: DONE, with the fact override: the six animals are Higgsfield-generated, so the line is "illustrative, not anyone's pets" (band alt text, people band lead, footer). No "founder's own animals" anywhere.
4. CTA discipline: DONE. /download/ buttons: nav "Get the app" (sticky, both widths), the pill, the Pearl band button (the one band button, after the payoff run), the close badges (store URLs), plus the mobile-only hero button that 54 fix 2 requires. Footer "Download" is a text link in the Product group. Nothing else.
5. Band order and copy: DONE. Max first ("Max . golden retriever . 70 lb" / "Dogs, cats, dragons, snakes, birds. One file."), Spike second, right-aligned ("Spike . bearded dragon . basking 102 F" / "It asked what his basking surface reads before it guessed."), Pearl third ("Pearl . cat . 14 years" / "It quoted her October lab sheet back at 2:48 AM."). Statement size: clamp(26px, 3.4vw, 48px). No python on the front door.
6. Length: PARTLY DONE. Bands are 100svh (not 150) and there are three; total is 12.1 viewport heights at 1440x800 (concept was 14.1; target 11) and 14.2 at 390x844. The difference to 11 is the two grafts the spec asked for (printed sheet about 1.2 vh, people band about 1 vh). Cheapest further cuts if Josh wants 11: drop the Spike overlay band (saves 0.9) or move the people band to a subpage (saves about 1).
7. Phone 85 percent stop (python band half-dark): DONE by removal; the Pearl phone crop has the copy in the scrim and the 9:16 source; no dark-only stop appeared in the 4-percent scan.
8. Band eyebrow contrast: DONE. Eyebrow sits in a 52 percent dark pill on top of the bottom scrim, 13 px mono white with a 1 px shadow. Computed worst case (pure white photo under both layers) is about 5.5:1; measured frames are darker than that.
9. 54 D fixes carried: see the next list.
10. Gates re-run: DONE for six stops at both widths plus the 4-percent scan (CTA visible at every stop, no horizontal overflow at 390, no clipping), reduced motion at both widths, console clean (two transient request failures were the band agent overwriting max-916/pearl-916 mid-request; they load now), bytes below. NOT DONE: forced light, because the page is dark-only (54 fix 1); no light theme shipped.

## 54 "D (take forward as the skeleton)" fixes

1. Default to dark, light only on toggle: DONE as dark-only. No toggle on the page, no OS-driven light mode. The light token set was dropped rather than shipped untested.
2. Primary button under the hero copy at 390: DONE ("Get the app free", visible in the 390 stop-0 frame with the nav CTA; the pill arrives after the first viewport).
3. Cut the session (Max full, Spike and Pearl one exchange each, household beat up): DONE. Spike's pre-exchange is folded into his question; Pearl is one question and one verdict; the household line is the first band, right after Max's night.
4. Keep the 7:00 check-back under reduced motion: DONE. Static notification card ("How's Max this morning? Better / Same / Worse") above the phone, the record's "Today 7:00 Check-in: Better" row in the finished composition, and the "Then it checks back" step clickable.
5. Fill the desktop field, subset Fraunces, remove the dead Sign in: DONE. Transcript type up (step titles 24 to 34 px, body 17 px), wrap 1280, phone 70svh; Fraunces subset by axis range (CSS 14.7 KB); no sign-in link exists in the mock (the opener line "You get a real answer before you sign in" is copy, not a link).

## Other spec items

- "proposed, build 105" tags: removed from the verdict header, save sheet, check-in push and record (shipped in 105/106). The free-answer meter from the concept ("4 of 5") was removed rather than shipped with an unverified number.
- Header and footer are wrapped in `<!-- partial:header -->` / `<!-- partial:footer -->` comments; tokens live in `<style id="site-tokens">` at the top of head. The header menu needs 6 lines of JS (first script block at the bottom); without JS the menu button is hidden and the footer carries every link.
- All internal links root-relative with trailing slash; every `<img>` has alt; no non-ASCII characters in the file (TM and copyright are entities); never-use grep clean in page copy (the only hits are `env(safe-area...)` in CSS and "unlimited pets" inside the JSON-LD that was carried over exactly as instructed).

## Nav and footer links used

Header: `/` (logo + wordmark "VetGPT" with TM sup), `/#how` How it works, `/reptile-health-tracker/` Reptiles, `/exotic-pet-care/` Exotics, `/aquarium-fish-health/` Aquarium, `/keepers/` Keepers, `/blog/` Blog, CTA `/download/` "Get the app".

Footer Product: `/download/` Download, `/reptile-health-tracker/` Reptiles, `/exotic-pet-care/` Exotics, `/aquarium-fish-health/` Aquarium, `/keepers/` Keepers, `/blog/` Blog.
Footer Company: `/press/` Press, `/partner/` Partner, `/support/` Support, `/privacy/` Privacy, `/terms/` Terms, `mailto:hello@vetgpt.app`.
Footer Social: `https://www.tiktok.com/@vetgpt`, `https://instagram.com/vetgptapp`, `https://www.facebook.com/profile.php?id=1009581995577684`.
Guides by species (from the live footer): `/blog/bearded-dragon-not-eating/`, `/blog/leopard-gecko-not-pooping/`, `/blog/ball-python-health-checklist/`, `/blog/crested-gecko-not-eating/`, `/blog/axolotl-floating/`, `/blog/guinea-pig-not-eating/`, `/blog/rabbit-not-eating-or-pooping/`, `/blog/betta-laying-at-bottom/`, `/blog/chicken-lethargic-standing-alone/`, `/blog/tortoise-runny-nose/`, `/blog/parrot-fluffed-up-and-sleepy/`, `/blog/hamster-lethargic-not-moving/`, `/blog/senior-dog-pain-signs/`, `/blog/senior-cat-health-guide/`, `/blog/emergency-vet-guide/`.
Footer text: brand, "Not a vet. Never a dose. Never replaces yours.", "General guidance from an AI, not an examination. Not a veterinary service. When something looks urgent, the answer says go now, to your vet or an emergency clinic.", the illustrative-animals line, "(c) 2026 VetGPT(TM). All rights reserved.", "VetGPT is an AI pet health assistant, not a veterinary service."

## Byte weight

- Page: 121,131 B (about 54 KB gzip), including about 36 KB of inlined avatar data URIs.
- Bands (band agent's files): max-169 89.7 KB, max-916 96.9 KB, spike-169 74.5 KB, spike-916 70.5 KB, pearl-169 83.8 KB, pearl-916 79.4 KB.
- Other images on the page: logo-nav.png 15.8 KB, jessica-avatar.png 75.8 KB (the one worth re-encoding to WebP), brody 9.4 KB, wola 11.8 KB, pumpkin 10.4 KB.
- External: GSAP core 72.2 KB + ScrollTrigger 43.4 KB (about 45 KB gzip together), fonts CSS 14.7 KB plus the three font files.
- Phone first view (page + max-916 + logo + GSAP + fonts CSS, before font files): about 365 KB raw; with the three variable font files it will sit near the 61 target of 500 KB. The other five bands are lazy.

## Not verified

- Real devices and Safari (Playwright Chromium only). `color-mix()`, `@property` colour transitions, `svh`, `text-wrap: balance` and `@starting-style` are used; all degrade to a static but correct page where unsupported.
- The 4.5:1 eyebrow figure is computed from the layers, not sampled from the delivered photos.
- Light mode and forced-colors: not designed, not tested.
- The `/keepers/` page the header and footer link to does not exist in the repo yet (another agent).
- Live font files were not downloaded in this environment's byte count (only the CSS).

## For Josh's eye

1. Length is 12.1 viewport heights desktop against the 11 target; see fix 6 for the two cuts that get there.
2. JSON-LD was carried over byte for byte: it still says "64+ species", "Founding Member Premium - unlimited pets" and $2.99. Worth its own pass; "unlimited" is on the never-use list even if this is structured data, not copy.
3. The printed visit summary is marked "Illustrative layout" because the app's export today is the Health Report PDF (`src/services/healthSummaryPdf.js`), not this checkbox sheet. Pearl's record also says "One page for her vet". If the one-page sheet is not coming, those two lines need softening.
4. Verdict header copy "Most likely a simple stomach upset. Not an emergency right now, and here is what would change that." is the concept's line, slightly softened; it is close to the "possible causes" boundary in 38 section 5. Say the word and it becomes "This reads like a stomach upset, not an emergency right now, and here is what would change that."
5. The people band lead says "Family and friends used it first ... shown with their permission." Confirm you are happy stating that publicly.
6. og-image.png is still the old creative; the new description text will sit next to the old picture in link previews.
7. Illustrative dates on the sheet ("Nov 15", "Printed Mon 16 Nov 2026") will age; they can be made relative ("Monday", "Printed yesterday") if you prefer.
8. The old hero videos (`hero-loop.mp4`, `hero-loop-mobile.mp4`, `hero-poster.jpg`) are no longer referenced by the new page.
