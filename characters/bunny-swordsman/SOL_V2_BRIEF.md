# Task: redraw the swordsman's standing sprite from a richer underlay, cleanly

`characters/bunny-swordsman/sol/` holds your code-drawn swordsman (build.py, out/standing.png): clean, but flat.
`characters/bunny-swordsman/sol-v2/underlay.png` (128x128) is the same sprite after an image-model render pass: the pose and
silhouette are the same, and it has better ideas (hair strands and darker inner hair, jacket folds and shading, a darker trouser
side, sleeve cuffs, boots with soles, a ribbon at the hair, a shaded blade). But it is NOT clean: speckle, 1-2 px colour crumbs,
blurred hands and sword guard, a pinkish tint on boots and blade, no clear material colours.

Take the ideas, not the pixels. Write `characters/bunny-swordsman/sol-v2/build.py` (start from a copy of sol/build.py; you may
change the parts and palette) that writes `sol-v2/out/standing.png`, 128x128.

## Rules (style B, as now)
- Black 1px outline around each part; inner lines only where parts meet. Same silhouette and pose as now (IoU with the underlay
  0.95 or more).
- Each material gets 2-3 tones (base, shade, maybe light). Shading is flat areas with clear shapes, at least 2 px wide; no single
  pixel crumbs, no dithering. Total colours 28 or fewer.
- Keep the face, eyes and ears as in sol/build.py (they are good). Keep the sword's gold guard and steel blade colours readable.
- Take from the underlay where it looks better: hair strand shapes and the darker inner hair, jacket fold shading and the lapel,
  cuff and belt details, trouser shading, boot soles, the hair ribbon. Ignore its noise, pink tints and blur.
- The part structure must stay usable for animation (same part functions and pose parameters as sol/build.py, so anim.py could
  switch to it later). Do not change anything in sol/.

## Check (from G:/111/pixel-character-lab; any Python 3 with Pillow if the venv does not run)

    .venv/Scripts/python.exe -X utf8 gen/clean_check.py characters/bunny-swordsman/sol-v2/out/standing.png characters/bunny-swordsman/sol-v2/underlay.png characters/bunny-swordsman/sol-v2/out/check.png

It prints IoU, colour count and orphans (pixels whose 4 neighbours are all other colours). The old sprite has 119 orphans (mostly
eye and outline corners), the underlay 674. Aim for 150 or fewer. LOOK at check.png every round (underlay | yours | orphans in
red): does yours read richer than sol/out/standing.png but as clean? 3 to 6 rounds. Edit only files in sol-v2/.

## Report
Rounds, final IoU / colours / orphans, what you took from the underlay, what still looks wrong.
