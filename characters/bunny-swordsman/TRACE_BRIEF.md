# Task: redo the slash attack by tracing the video underlays

Your earlier attack (in `characters/bunny-swordsman/sol/anim.py`, frames in `characters/bunny-swordsman/sol/out/attack/`) did not follow the reference: the sword sat on top of
the fist instead of in it, it spun around the hand instead of the arm swinging it, and the body stayed square while only the arm moved.

The reference video has now been snapped back onto the sprite's own pixel grid and palette: `characters/bunny-swordsman/sol/underlay/NN.png`
(160x128, the sprite is shifted 16 px right on that canvas). `characters/bunny-swordsman/sol/underlay/SELECT.txt` lists which underlay each attack
frame must match: attack frame k <- underlay SELECT[k] (14 frames: ready, wind-up, raise, slash, follow-through, hold, recover, ready).
Look at `characters/bunny-swordsman/sol/underlay-strip.png` and the listed underlays before you start.

## What to do
Rewrite the attack part of `characters/bunny-swordsman/sol/anim.py` so that attack frame k is drawn with your rig (`draw(pose)` in build.py) in the pose of
underlay SELECT[k]: same head position and tilt, same torso lean and twist, same arm positions, same sword angle and length, same leg
stance and feet positions. Match the pose, not the pixels: your frames stay clean (outlines, face glyph, palette, parts as in
standing.png). Extend the rig if a pose needs it (for example a torso lean, a turned head offset, a two-handed grip).
- The sword grip must be INSIDE the fist: the glove covers the grip, only the guard and pommel show either side.
  The arm moves the sword; the blade keeps its length.
- Do not copy the video's smear or blur. The slash effect is added separately afterwards.
- Frame 13 must equal the standing sprite (so it chains into idle). Keep the idle animation as it is.
- Keep writing `characters/bunny-swordsman/sol/out/attack/NN.png` (128x128), exactly 14 frames, 00..13.

## Check
From `G:/111/pixel-character-lab`, run both (any Python 3 with Pillow if the venv does not run):

    .venv/Scripts/python.exe -X utf8 characters/bunny-swordsman/anim_preview.py sol
    .venv/Scripts/python.exe -X utf8 characters/bunny-swordsman/trace_check.py sol

trace_check prints the silhouette IoU per frame and writes `characters/bunny-swordsman/sol/out/trace-check.png` (underlay | yours | onion skin with your
outline in red over the faded underlay). LOOK at trace-check.png every round and fix the frames whose outline does not sit on the
underlay's body. Aim for IoU 0.75 or more on every frame; the pose matters more than the number. 3 to 6 rounds.
Edit only files in your folder.

## Report
Rounds used, final IoU per frame, and what still looks wrong.
