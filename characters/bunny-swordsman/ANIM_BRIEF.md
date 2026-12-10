# Task: animate a pixel-art sword fighter (idle loop + slash attack)

The character is drawn by code in `characters/bunny-swordsman/<folder>/build.py` with the kit `characters/asuna/claude/dot.py`
(read both first). The still is `<folder>/out/standing.png`. `build_still.py` / `standing_still.png` are untouched backups.
Style rules: `characters/bunny-swordsman/BRIEF.md` and `refs/README.md` section "style-b". Do not read other folders under
`characters/bunny-swordsman/` than yours.

## Step 1: fix the back hair (the user said it looks bad)
The long back locks (behind the body) read as flat pale strips. Give them form like the reference `refs/style-b/bunny-witch.png`:
a base tone plus one lighter plane along the lit side, a fuller shape that narrows toward the end, and tips that curl inward.
Keep the black line that separates the front hair from the back hair. Re-render standing.png and look at it.

## Step 2: make the drawing posable
Change build.py so one function draws any frame, for example `draw(pose: dict) -> Image`, with `draw({})` giving exactly the
fixed standing sprite. Pose parameters move parts, for example: body bob (px), head bob (px), back-hair sway (tip offset, root fixed),
shoulder/elbow/wrist positions or angles for each arm, sword angle and hand position, hip/knee/ankle for each leg, blink.
The sword is one rigid shape (same blade length and guard every frame), rotated or redrawn from parameters around the hand.
Limbs are redrawn from joints with the same thickness every frame. The face and eye glyph are identical in every frame except a blink.

## Step 3: write anim.py
It writes `out/idle/00.png ...` and `out/attack/00.png ...` (128x128, transparent), by calling draw(pose) for each frame.
- idle: 6 to 8 frames, a seamless loop. Breathing (1 px body bob, head 1 frame later), back hair sways a little, sword hand
  shifts slightly, one blink. Feet do not move.
- attack: 8 to 12 frames, one shot: ready -> wind-up (sword drawn back, weight back) -> fast slash in a wide arc with a step
  forward -> follow-through -> recover to ready. Optional: a short white/pale-blue arc smear on 1-2 frames of the swing
  (palette colours only).
Pose reference for the attack: `sprites/swordsman-<folder>-attack/keyframes.png` (key frames from a video of this character,
numbered). Copy the body mechanics only (weight shift, arm path, step). Do NOT copy pixels or colours from it; the video
changes the palette and details.

## Check
From `G:/111/pixel-character-lab`: `.venv/Scripts/python.exe -X utf8 characters/bunny-swordsman/anim_preview.py <folder>`
(any Python 3 with Pillow if that does not run). It writes `<folder>/out/anim-strip.png` (all frames, 3x) and idle.gif /
attack.gif. LOOK at anim-strip.png after each change. 3 to 6 rounds. Check each round: same girl in every frame? Does the
sword keep its length? Do limbs stay attached and the same length? Does the slash read as a slash? No colours outside the
standing sprite's palette (the script prints this).

## Report
Files written, number of rounds, and what still looks wrong.
