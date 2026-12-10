# Task: astra-v2: richer, clean standing sprite for the Astra design, then its animation and effects

Same process that worked for `sol-v2/` (read `sol-v2/DESIGN.md` and SOL_V2_BRIEF.md / SOL_V2_FIX.md to see it), now for the Astra
design in `characters/bunny-swordsman/astra/` (build.py, anim.py with the traced 14-frame attack, smear.py with 3 levels).
`characters/bunny-swordsman/astra-v2/underlay.png` is the Astra still after an image-model render pass: same pose and silhouette,
better ideas (jacket folds and lapels, sleeve shading, hair strands and inner hair shadow, trouser shading, boot detail, shaded blade),
but noisy, blurred face, pinkish boots and guard. Take the ideas, not the pixels.

## Step 1: `astra-v2/DESIGN.md` first
Every costume part top to bottom with material, 2-3 tone colour ramp (hex), shape and size, overlaps; the form (proportion, light
direction, shadow side); MUST KEEP (what makes this Astra design recognisable: compare astra/out/standing.png: e.g. the white
blouse/collar against the blue jacket, the gold guard, the blue hair ornament, the boots' look, the light-dark contrast); TAKE FROM
THE UNDERLAY (which ideas, where).

## Step 2: `astra-v2/build.py` (start from a copy of astra/build.py) -> `astra-v2/out/standing.png`
Style B: black 1px outline per part, inner lines only where parts meet; 2-3 tones per material, shading areas at least 2 px, no
crumbs, no dithering; 28 colours or fewer; face, eyes and ears as in astra; same part structure and pose parameters as astra/build.py.

    .venv/Scripts/python.exe -X utf8 gen/clean_check.py characters/bunny-swordsman/astra-v2/out/standing.png characters/bunny-swordsman/astra-v2/underlay.png characters/bunny-swordsman/astra-v2/out/check.png

Aim: IoU 0.95+, orphans 150 or fewer (prints the underlay's count too). It must read as the same character as astra, richer, with at
least the original's contrast.

## Step 3: animation and effects
Copy astra/anim.py and astra/smear.py into astra-v2/ so they draw with the new build (imports are by module name from the folder).
Then check:

    .venv/Scripts/python.exe -X utf8 characters/bunny-swordsman/anim_preview.py astra-v2
    .venv/Scripts/python.exe -X utf8 characters/bunny-swordsman/smear_preview.py astra-v2 [light|heavy]

LOOK at 4x crops of every attack and idle frame, especially the HEAD: in sol-v2 an attack-only crown layer and twin-tail roots that
did not follow the head made a pointed flap stick out of the back of the head (see HEAD_FIX.md). Make sure the top of the back hair
and the tail roots move with the head in astra-v2; only the long tails may lag. Frame 13 must equal standing; effects must still meet
the blade. Edit only files in astra-v2/. Do not change astra/.

## Report
MUST KEEP list, what you took from the underlay, IoU / colours / orphans, head check result, what still looks wrong.
