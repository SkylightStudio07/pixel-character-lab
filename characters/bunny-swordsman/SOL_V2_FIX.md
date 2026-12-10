# Task: analyse the design first, then fix sol-v2

Your sol-v2 sprite (`characters/bunny-swordsman/sol-v2/`) is clean (106 orphans, 25 colours) and the user likes the direction.
But it lost design points: the white blouse is almost gone (the jacket now covers the chest, so the whole figure is dark and dull),
the boots turned teal, the ribbon reads as a clip, and the sword-side cuff merges with the glove.

## Step 1: write `sol-v2/DESIGN.md` before touching the code
Look at `sol/out/standing.png` (the original design), `sol-v2/underlay.png` (the render-pass ideas) and your current
`sol-v2/out/standing.png`. Write a short design sheet:
- Every costume part, top to bottom (ears, hair, ribbon, face, blouse, jacket, cuffs, gloves, belt, trousers, boots, sword), with its
  material, its colour ramp (hex, 2-3 tones), its shape and size in pixels, and what overlaps what.
- The form: head/body proportion, where the light comes from, which side is in shadow.
- MUST KEEP: the points that make this character recognisable (for example the white blouse showing at the chest as a big light
  area, white boots, the light hair against the blue jacket, gold guard). Say which tones carry the contrast.
- TAKE FROM THE UNDERLAY: which of its ideas you keep and where.
- Then compare your current sprite against the sheet and list what breaks it.

## Step 2: fix build.py to match the sheet
Same rules as SOL_V2_BRIEF.md (style B outlines, 2-3 tones per material, no crumbs, 28 colours or fewer, face/eyes/ears as in sol,
same part structure and pose parameters). Check with:

    .venv/Scripts/python.exe -X utf8 gen/clean_check.py characters/bunny-swordsman/sol-v2/out/standing.png characters/bunny-swordsman/sol-v2/underlay.png characters/bunny-swordsman/sol-v2/out/check.png

Also compare against sol/out/standing.png by eye: the new one should read as the same character, richer, with at least the
original's light-dark contrast. 3 to 5 rounds. Edit only files in sol-v2/.

## Report
The MUST KEEP list, what you changed, final IoU / colours / orphans, what still looks wrong.
