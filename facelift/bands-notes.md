# Photo bands, full resolution (Nov 16 2026, 01:45-02:00 PHX)

Replaces the 512 px upscales from `docs/strategy-2026-11/web-concepts/_bg-assets/` (vetgpt repo). Same six
generated pets (not real pets, no consent question), now generated natively at 5504 x 3072 / 3072 x 5504 and
downsampled, so they are crisp at 1440 px desktop width.

## Spend

| | credits |
|---|---|
| Balance before (`higgsfield account status`, first call) | **1315.37** |
| Balance after the identity test (max 16:9) | 1312.37 |
| Balance after all twelve | **1279.37** |
| **Spent** | **36.00** (12 x 3 cr; cap was 120) |

Model: `nano_banana_2_1` (Nano Banana 2.1), `--image <upload id of the 512 portrait>`, `--aspect_ratio 16:9|9:16`,
`--resolution 4k`, `--thinking_level high`. One attempt per image; every first attempt passed, so no second
attempts were bought. GPT Image 2 was not needed: the identity test on max matched the portrait closely
(white muzzle, eyebrow greying, eye colour, coat tone), so the rest ran on the same model.

CLI gotchas confirmed tonight: inline `--image <local path>` fails with S3 `SignatureDoesNotMatch`; run
`higgsfield upload create <file> --json` first and pass the id. In zsh, `$VAR:h` / `$VAR:f...` inside an ffmpeg
filter string are parsed as history modifiers; brace every variable (`${TH}`).

## Files

Output 1920 x 1080 (16:9) and 1080 x 1920 (9:16), WebP via `cwebp -q 80 -m 6` (rosie-916 at q72 to clear the
180 KB cap). Limits: 16:9 under 260 KB, 9:16 under 180 KB. All pass. Uncropped originals (q95 JPEG of the full
generated frame, 1.1-2.0 MB each, 16 MB total) are in `facelift/out/bands-src/<name>-<ar>-src.jpg` for recropping.

Crop column = window taken from the full generated frame (w x h + x + y) before the Lanczos downscale; the
crop only shifts the eyes into the upper third, never changes the content. Eye row = where the eyes land in
the final file, as a fraction of height.

| file | KB | crop from source | eye row | quiet side for type | verdict |
|---|---|---|---|---|---|
| max-169.webp | 90 | 4642x2610+862+460 | 0.34 | **LEFT** (plain warm wall, two thirds of the frame) | same senior golden, white muzzle, lamp light, sofa arm; the 2 AM calm shot |
| max-916.webp | 97 | 2630x4678+221+825 | 0.37 | **BOTTOM** (sofa cushion, lower 40 %); left edge has the dog's body, lamp top right | same dog, head on the cushion, awake and relaxed |
| spike-169.webp | 74 | 5460x3072+44+0 | 0.28 | **LEFT** (dark slate wall, two thirds) | same beardie, basking light from upper right, on driftwood; the darkest band, type needs no scrim |
| spike-916.webp | 70 | 3072x5460+0+0 | 0.33 | **LEFT and BOTTOM** (slate wall) | same beardie, face-on, branch runs lower right |
| pearl-169.webp | 84 | 4368x2456+1136+614 | 0.30 | **LEFT** (pale wall, over half the frame) | same grey tabby, green eyes, window at right; a LIGHT image, white type needs the scrim or use ink text |
| pearl-916.webp | 79 | 3072x5460+0+0 | 0.30 | **BOTTOM** (wall under the sill, lower 40 %) and left | same cat on the sill, soft daylight |
| juno-169.webp | 109 | 4258x2396+1246+675 | 0.32 | **LEFT** (grey blanket, soft sofa back) | same ball python, head resting on coils, lamp light |
| juno-916.webp | 81 | 2662x4732+205+770 | 0.31 | **BOTTOM** (blanket, lower half) | same python, coils span the width; eyes small but in the upper third |
| bear-169.webp | 99 | 5460x3072+44+0 | 0.27 | **LEFT** (porch boards and siding, out of focus; busier than the others, use the scrim) | same senior yellow Lab, white face, golden-hour porch |
| bear-916.webp | 107 | 3072x5460+0+0 | 0.19 | **BOTTOM** (boards, lower 45 %) | same dog, low camera, paws forward; eyes a little high but inside the third |
| rosie-169.webp | 173 | 5460x3072+44+0 | 0.27 | **LEFT** (bokeh foliage and lawn) | same black Lab, amber eyes, NO collar this time (portrait had one); heaviest file because of the grass |
| rosie-916.webp | 146 | 2786x4952+143+550 | 0.31 | **BOTTOM** (lawn, lower third) | same dog, centred, overcast daylight |

Checks done on every output with the Read tool: same individual as `mocks/pets/<name>.jpg`, no text, no
logos, no watermark, no humans, no collar or tag, no medical items, no duotone or tint, no grain, no vignette
or baked-in darkening (the CSS bottom-up scrim still applies). Nothing failed.

Side rule for the builder: on every 16:9 band the animal sits right and the type goes LEFT. On every 9:16 band
the type goes at the BOTTOM under the scrim; the animal's head is in the upper third.

Note on `images/bands/`: when this run started the folder was empty; while the twelve were generating another
agent dropped twelve placeholder webps there (all under 110 KB, 01:47-01:50). They were overwritten by these
files, per the brief. No other file was written in `images/bands/`.

## Prompt

Per animal, one body sentence set plus a shared composition block. The 16:9 block:

> Photoreal photograph, landscape 16:9. [ANIMAL BLOCK] Composition: the animal occupies the RIGHT third of the
> frame; the LEFT two thirds are quiet negative space with nothing in it. The eyes sit in the upper third of the
> frame. True real colour, natural shadows, shallow depth of field, 50mm lens, calm, intimate, documentary feel,
> not a glamour shot. No grain, no colour tint, no vignette, do not darken the image. No humans, no text, no
> letters, no logos, no watermark, no collar, no tag, no medical items.

The 9:16 block swaps the composition sentence for: "vertical portrait, the animal fills the upper half with its
eyes in the upper third of the frame, slightly to the right; the lower part of the frame and the left edge are
quiet negative space with nothing in it."

Animal blocks:

- **max**: The exact same senior golden retriever as in the reference image: same face, same deep golden-red
  coat, same white muzzle and pale greying eyebrows, same dark brown eyes, same gentle expression. He is lying
  calmly on a sofa in a real living room at night, head resting, awake and relaxed, looking softly off camera.
  Light: one warm table lamp just out of frame, soft warm tungsten light. Negative space is a plain softly lit
  wall and the dim room falling into soft shadow.
- **spike**: The exact same central bearded dragon as in the reference image: same sandy-tan spiny scales, same
  pale beard, same amber eyes, same calm face. It is resting on a smooth driftwood branch inside its enclosure,
  head up, still and content. Light: warm basking light from above on one side, the rest of the enclosure soft
  and dim. Negative space is the plain dark slate back wall of the enclosure, out of focus, nothing on it.
- **pearl**: The exact same grey tabby domestic shorthair cat as in the reference image: same silver-grey coat
  with dark mackerel stripes, same pale green eyes, same pink nose, same calm serious face. She is sitting on a
  windowsill in soft overcast daylight, looking at the camera, relaxed. Light: soft natural window light from
  the side. Negative space is a plain pale painted wall beside the window, out of focus, nothing on it.
- **juno**: The exact same ball python as in the reference image: same normal morph, tan and chocolate brown
  saddles with pale outlines, same small head with dark eyes. It is loosely coiled on a soft grey wool blanket
  on a sofa, head resting on top of its coils, calm and still. Light: soft warm lamp light from one side in a
  quiet room at night. Negative space is the plain grey blanket and the soft shadowed sofa back, nothing on it.
- **bear**: The exact same senior yellow Labrador as in the reference image: same pale golden-cream coat, same
  white greying muzzle and face, same soft brown eyes, same gentle tired expression. He is lying on the worn
  wooden boards of a covered porch in soft late-afternoon daylight, head up, calm. Light: soft warm golden-hour
  light from the side, real colour. Negative space is the plain weathered porch wall and boards, out of focus,
  nothing on it.
- **rosie**: The exact same black Labrador as in the reference image: same glossy jet-black coat, same
  amber-brown eyes, same broad face and soft ears. She is lying on short grass in a garden in soft overcast
  daylight, head up, calm, looking at the camera, wearing nothing around her neck. Light: soft diffuse daylight,
  real colour, the black coat shows its sheen. Negative space is out-of-focus soft green garden foliage,
  nothing else in it.

## Job ids (all `nano_banana_2_1`, 3 cr each, created 2026-11-16 UTC)

| file | job id | created |
|---|---|---|
| max-169 | d1d1d1ec-e70d-4efa-a037-a4e88a1a4d80 | 08:47:16 (identity test) |
| max-916 | 910f82a7-a8a6-408a-9ebb-62abe17b38ef | 08:49:59 |
| spike-169 | 620c132b-1dd2-47c6-ba9d-0285d51588f0 | 08:50:00 |
| spike-916 | b85c0bfc-7f70-412a-89c7-dfb80f2df6eb | 08:50:01 |
| pearl-169 | 80c3a38f-8a57-4534-9bf4-f5666f77d734 | 08:50:02 |
| pearl-916 | 94adc76b-8d12-4b16-b3ed-00d20564e99c | 08:50:03 |
| juno-169 | 903ce275-5281-40a9-97b0-aa106aba9892 | 08:50:04 |
| juno-916 | 69fdcd73-67b5-4e83-9269-d5748bb4ed9d | 08:50:05 |
| bear-169 | 45b5d1c6-0e72-417f-bb12-cb1326c3d5b8 | 08:50:06 |
| bear-916 | e4b9f13a-f6a1-4c9c-9773-0134ed5016e8 | 08:50:07 |
| rosie-169 | 9b5f7257-2406-4a71-9ee9-7e2fedba150a | 08:50:08 |
| rosie-916 | e0908373-597f-4c07-96f7-766124acd001 | 08:50:10 |

Reference upload ids (reusable for further shots of the same six): max 8df9b70b-af56-4cb5-9505-2a3da3d7278b,
spike 7b92b3e7-2c12-4df7-ac92-d873014ae990, pearl db0a157e-a394-4bc5-9a4f-46ace6ad8694,
juno e9cffd1c-087d-4dcb-b66b-5741517aedc9, bear c49539a9-253b-4e1d-8d14-dfed856296c4,
rosie def4ab04-c7bb-4fdc-b271-e3c86815acaa.
