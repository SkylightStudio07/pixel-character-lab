# Task: draw the slash effect yourself, as part of the swing

The 14-frame slash attack in `characters/bunny-swordsman/sol/` (build.py, anim.py, out/attack/NN.png) is good. An effect from a
library was laid on top of it, but it does not follow the blade, so it looks pasted on. Draw the effect yourself so it comes
from the blade's real path.

## What to draw
Write `characters/bunny-swordsman/sol/smear.py`. It writes `out/attack-smear/NN.png` for the attack frames that have an effect:
160x128, transparent, on the same canvas as the underlays (attack frame pixel (x, y) is at (x + 16, y)). Reuse your rig's numbers
(hand position, sword angle and length per frame) from anim.py instead of guessing; import from it.
- On the cut (frame 04, maybe also 03 if the blade already moves fast there): a crescent that fills the area the blade swept since
  the previous frame, from the hilt side to beyond the tip, bending with the arc. The leading edge (where the blade is now) is a
  1-2 px bright white line; the body is pale blue; the trailing edge thins to a darker blue. It is widest at the tip end and tapers
  toward the hand.
- After the cut (frames 05-06, maybe 07): the crescent stays where it was and breaks up: thinner, then dotted, then a few specks,
  with 2-4 small white sparks thrown off past the tip.
- It sits in front of the body but must not cover the face. No blur, no soft alpha: solid pixels only, pixel-art clean, no black
  outline around the effect.
- Colours: only white and blues. Prefer the sprite's own blues and white; at most 3 new colours.
Quality reference (look, do not copy): `G:/111/vendor/pixelfx/records/melee/sword-slash/contact.png` and underlay 10 in
`characters/bunny-swordsman/sol/underlay/` (the video's smear: its shape and size are useful, its blur is not).
Do not change build.py, anim.py or the attack frames.

## Check
From `G:/111/pixel-character-lab` (any Python 3 with Pillow if the venv does not run):

    .venv/Scripts/python.exe -X utf8 characters/bunny-swordsman/smear_preview.py sol

It composites your effect over the attack and writes `sol/out/attack-smear-strip.png` and `attack-smear.gif`. LOOK at the strip every
round. Ask: does the crescent start exactly at the blade and follow its swing? Does it read as one fast cut at 1x? Does it fade
cleanly? 3 to 5 rounds. Edit only files in that folder.

## Report
Rounds used, which frames have an effect, new colours used, what still looks wrong.
