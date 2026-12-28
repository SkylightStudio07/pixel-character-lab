---
name: snap-attack
description: Make a fast, snappy action-game melee attack for a rigged pixel character in this repo: a one-frame cut, a flat crescent smear that erodes away, and eased 60 fps recovery. Use when a character needs an attack that "hits instantly" instead of a slow traced swing, or when asked to make an attack feel faster / more like an action game.
---

# Snap attack

Use this technique when the desired attack lands in one frame. For a local study, start with the supplied
clip or rig and keep its character design, weapon and scale. Compare the original and test at the same
speed. Save the test under `refs/study/<subject>/` in a separate folder. The frame counts below are starting
points for a 60 fps rig. Use the clip's actual frame durations when assessing impact and recovery.

For a new character use the `pixel-action` skill, which includes this attack style. The implementation
below uses the older parametric rigs.

An attack reads as fast when the swing is never shown. The frame after the ready pose is already the
follow-through, and the blade's whole path is drawn at once as one flat crescent. Everything after
that is aftermath: the smear wears away while the body settles back. Implemented in
[gen/snap_attack.py](../../../gen/snap_attack.py); the reference use is
`characters/bunny-swordsman/sol-v2/snap_slash.py`, on the author's computer only.

## Rules

1. **No swing in-betweens.** Ready pose for a dozen frames, then cut straight to the follow-through.
   Only big special moves get an anticipation (about 15 frames of crouch / turn).
2. **One flat crescent on the first frame.** It covers the full blade path, outer edge on the tip
   path (exaggerated in the middle, landing on the blade tip), thin tail, thick body, pointed head.
   One colour, no outline, no gradient. It can be 1.5 to 3 times the character's height.
3. **Flash.** Frames 0 and 2 use the character's accent colour, the rest white. At 60 fps this is a
   1/60 s flicker, not a visible colour change.
4. **Erosion is the animation.** Over about 13 frames the tail disappears first and the inner edge
   moves outward; the crescent thins to a 1 px rim, then breaks into sparse dashes, then nothing.
   About 22 frames in total.
5. **Recovery moves every frame.** Ease between a few recovery keys at 60 fps, never hold a pose.
   Hair and other trailing parts lag the body by about 3 frames.
6. **Short recovery by default.** Go from the follow-through almost straight back to ready
   (about 35 frames). Long, busy recoveries undo the snap.

## Doing it for a character

The character needs a parametric rig: `build.draw(pose)` and attack poses in `anim.py`.

1. Copy `snap_slash.py` next to the character's `build.py` / `anim.py`.
2. **Sweep.** Pick the two poses that bracket the cut (guard and cut). `point(t, r)` returns the canvas
   point at radius `r` from the hand at sweep parameter `t` (0 = guard, 1 = cut). Extend `T0` below 0
   so the crescent starts behind the body, and `T1` a little past 1.
3. **Radii.** `outer(t)` should end near the blade length at the head; `inner(t)` closes to it there.
   Check the first strike frame: the crescent's head must meet the blade tip.
4. **resolve(pose).** Return every value the character's `draw()` would otherwise derive from
   defaults (head position from the torso, arm and leg joints from `reach`, zero hair locks ...).
   Two resolved poses must have the same keys so they can be blended.
5. **Keys.** `(frame, pose)` pairs starting at the strike frame: cut, follow-through, one settle pose,
   ready. Put trailing parts (hair locks) in `lagged`.
6. **Canvas.** Make it wide enough for the crescent (sol-v2 uses 256x176 with the sprite at 40,40).
7. Run it and check, on a dark and a light background:
   - the strike frame: crescent head on the blade tip, nothing clipped at the canvas edge;
   - 3x zoom of the eased recovery frames: no detached hands, blades or hair;
   - the last recovery frame against the plain ready pose: no visible pop.

## Output

`out/<name>/NN.png` (RGBA, 60 fps order), `out/<name>.gif` (50 fps preview at true speed; GIF cannot store 60 fps) and
`out/<name>-strip.png` (every third frame, labelled by frames after the strike).
