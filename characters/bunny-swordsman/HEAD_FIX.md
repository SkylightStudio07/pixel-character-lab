# Task: fix the shape that grows on the back of the head during the attack

Folder: `characters/bunny-swordsman/sol-v2/` (build.py, anim.py, smear.py). The user sees "something on the back of the head"
in the attack. Look at attack frames 04-09 next to 00 (and `sol-v2/out/attack/`, 4x zoom): when the body leans and the head moves
right/down, a flat pointed flap of pale hair with a black outline sticks out to the LEFT of the head at ear height, like a cap brim
or a horn. In the standing pose there is nothing there. It is the top of the back hair (or the crown/fringe base, whichever part
it is) staying behind or being stretched while the head moves, so it pokes out behind the skull. The same thing happens in sol/.

## Fix
- Find which part makes the flap (draw the frames with that part hidden or tinted to be sure) and why it does not follow the head.
- Make the top of the back hair move with the head (same offset/tilt as the skull), so the back of the head stays a round hair mass in
  every frame; only the long twin tails may lag and swing. No pointed flap, no gap between skull and back hair.
- Keep everything else: the pose of each frame, the face, the ribbon, idle frames, frame 13 = standing, palette.
- Then re-run the previews and the three effect levels (the effects import anim.py; they must still line up with the blade).

    .venv/Scripts/python.exe -X utf8 characters/bunny-swordsman/anim_preview.py sol-v2
    .venv/Scripts/python.exe -X utf8 characters/bunny-swordsman/smear_preview.py sol-v2 [light|heavy]

LOOK at 4x crops of the head in every attack and idle frame. 2 to 4 rounds. Edit only files in sol-v2/.
Report: which part caused it, what you changed, any frame that still looks off.
