# Task: give the slash effect three levels: light, normal, heavy

Folder: `characters/bunny-swordsman/<FOLDER>/` (build.py, anim.py, out/attack/NN.png, and smear.py if it exists).
The current effect (`smear.py` with no argument, writing `out/attack-smear/`) is a clean crescent that follows the blade, but the
user finds it plain. Keep it as the NORMAL level and add two more, so a game can pick per attack.

`smear.py` takes an optional argument: none = normal (out/attack-smear/), `light` (out/attack-smear-light/), `heavy`
(out/attack-smear-heavy/). Same canvas for all: 160x128 RGBA, attack frame pixel (x, y) is at (x + 16, y). All three come from the
same blade path (your rig's hand position, sword angle and length per frame, imported from anim.py), so they line up exactly.

## Normal (keep, one fix)
As it is now. Round off the squared corner at the outer tip of the crescent.

## Light: a quick jab or a combo hit
- Only the cut frame has a crescent, about half the normal thickness (2-4 px at the tip), leading edge white, body pale blue.
- Next frame: a broken thin line or dots where it was. The frame after: nothing.
- 0-2 sparks. No new colours.

## Heavy: a finisher. It must feel strong at 1x.
Build it from these layers, each drawn from the blade path:
1. Glint before the cut: on the top of the raise (the frame before the cut), a small 4-point star (5-7 px, white centre, pale blue
   arms) on the blade tip for one frame.
2. Main crescent: about 1.5x the normal thickness at the tip, and longer: it starts earlier on the arc (include the part swept
   in the frame before the cut too, if the blade already moves there). White leading edge 2 px, pale blue body, a darker blue
   trailing band.
3. Echo arc: a second thin arc (1-2 px, pale blue) a few pixels outside the main crescent, shorter than it, that appears on the cut
   frame and is gone one frame later. It reads as a double trail.
4. Impact burst at the end of the arc (where the swing stops): on the cut frame or the next, a burst 9-13 px wide: a bright core
   and 4-6 short rays of uneven length. It shrinks to a cross, then to a dot over the next 2 frames.
5. Sparks: 6-10, thrown from the burst and the blade tip. Each moves outward over 2-4 frames along its own direction, falls a little,
   and shrinks from 2x1 or 1x2 to 1 px before vanishing. Do not draw them all on the same frame.
6. Speed lines: 2-3 short straight lines (1 px, pale blue, 4-8 px long) parallel to the swing at the tip end, on the cut frame only.
7. Dust: a small puff at the front foot on the cut frame (2-3 lumps of a grey-blue that already exists in the sprite), drifting out
   and breaking up over 2 frames. Keep it small.
8. Fade: the crescent stays where it was and breaks up over 3-4 frames: thinner, dotted, specks.
- Up to 2 new colours in total for heavy (for example a near-white cyan for cores). Solid pixels only, no blur, no soft alpha, no
  black outline around effects. Effects may cover the arms and body but never the face.
- Heavy must look like more energy, not more clutter: the cut frame is the loudest; everything after it must be quieter than it.

Quality reference (look, do not copy): `G:/111/vendor/pixelfx/records/melee/sword-slash/contact.png` and other records in
`G:/111/vendor/pixelfx/records/` (impact, spark and dust entries if there are any).
Do not change build.py, anim.py or the attack frames.

## Check
From `G:/111/pixel-character-lab` (any Python 3 with Pillow if the venv does not run):

    .venv/Scripts/python.exe -X utf8 characters/bunny-swordsman/smear_preview.py <FOLDER>
    .venv/Scripts/python.exe -X utf8 characters/bunny-swordsman/smear_preview.py <FOLDER> light
    .venv/Scripts/python.exe -X utf8 characters/bunny-swordsman/smear_preview.py <FOLDER> heavy

Each writes `<FOLDER>/out/attack-smear[-level]-strip.png` and `.gif`. LOOK at the strips every round. Ask: are the three clearly
different in strength? Does every layer start from the blade path? Does heavy read as one big hit, not noise? 3 to 6 rounds.
Edit only files in that folder.

## Report
Rounds used, which frames each level uses, new colours per level, what still looks wrong.
