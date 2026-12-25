---
name: pixel-action
description: Make an anime pixel character for a side-view action game with a full move set (idle, run, dash, jump, hurt, three attacks, combo) from hand-placed text grids, with no image generator. Use for a new pixel character, new moves for one, or fixing the look or feel of one made this way. Also for 도트 캐릭터, 스프라이트, 공격 모션, 달리기 모션.
---

# Pixel action character

You draw about ten small grids by hand. The tools bend them along bones, let hair and cloth trail by physics, and
render every move. Look at each result and correct it; the tools do not judge quality.

| File | Job |
|---|---|
| `gen/px_rig.py` | grids along curves, ropes, smear shape, GIF / PNG / sheet export |
| `gen/px_actor.py` | a parts module + a pose -> one sprite (its docstring lists what a parts module holds) |
| `gen/px_moves.py` | the shared moves and effects |
| `gen/px_scene.py` | demo film: run, dash, combo against drones |
| `gen/px_measure.py` | measure sprites and compare with a reference range |

Worked examples: `characters/umbrella-courier` (long hair, bow, skirt, umbrella) and `characters/lamp-ronin` (short
spiky hair, scarf, coat, long sword). They share no drawing and no motion code.

## Steps

1. **Design sheet first.** Write `DESIGN.md` before any pixel: MUST KEEP features, colour groups, what is invented,
   which parts move most. Study the reference picture part by part; zoom in on the face and check which way the
   head and the body face.
2. **Reference numbers.** Use native-size sprites of ONE style. `px_measure.py range` makes the target range;
   never mix outlined and outline-free sprites. `gen/range_small_action.json` is the outline-free action range.
   Video frames and scaled screenshots give mood only.
3. **Draw the grids** in `parts.py`: copy the nearest example and redraw every grid. Keep the head at 17 to 18 rows and
   the leg at 19 rows unless you also change `BONES`.
4. **Render and look** at the standing pose at 6x or more on a mid-tone background: `build.py idle`. Fix the face first.
5. **All moves:** `build.py`, then read every `out/*-sheet.png`. Then `gen/px_scene.py <folder>`.
6. **Compare:** `px_measure.py check` on `out/idle/00.png`. Use it to find causes (too much light, too few
   mid-tones), not as a score to chase. The range came from one game.
7. **Show the user the GIFs** and ask for the parts they dislike. Add what you learn to "Corrections" below.

## Look

- No outline. Parts separate by value: far arm and leg use the next darker colour (`FAR`, `FAR_LEG`).
- 12 to 16 colours. About a third light, a third mid, a third dark, one accent colour at 4 to 9 %.
- Face: a dark lash 3 to 4 px wide right under the fringe, below it an iris 2 rows tall with white behind it. No mouth.
  A bright iris needs a dark pixel beside it, or it sinks into the skin.
- **Never rotate or shear the head.** At this size the eyes slide off the face. Draw `HEAD`, `HEAD_UP` and `HEAD_DOWN` by hand:
  the fringe and eyes move 2 rows, and the chin grows or shrinks. Poses choose one with `look`.
- Straps, cuffs, belts and clips of 1 to 2 px keep big flat areas alive.
- Effects use only the character's own `ROLES` colours.

## Hair

Hair decides whether the character looks like anime. Give it as much time as the face and body together.

- **Silhouette first.** 4 to 6 large locks of clearly different lengths, each ending in one point, all flowing from the
  crown. Never an even row of 1 px teeth, and never a round helmet.
- **Two layers.** The skull cap and fringe are drawn by hand in `HEAD`. Everything that leaves the head is a lock on a
  rope (`width` + `tone` in `ROPES`), so its shape changes in every move. Short hair needs this too: 3 or 4 stiff tufts
  9 to 12 px long (`stiff` about .3).
- **Three tones of one hue**, all clearly apart from the background: light, base, shade. Front and back hair use the same
  three, or the back hair looks like a separate object. The innermost back lock uses shade only.
- **Large tone areas, few lines.** Shade is the whole side of a lock away from the light. Single flecks inside the hair
  read as noise. A plain area is better than a detailed one.
- **Shine** is 3 or 4 short slanted chunks on the upper third, each following its own lock. One continuous arch looks like
  a headband.
- **Fringe:** one nearly plain block that covers the forehead down to the lashes, with 1 to 3 dark wedges inside it. No skin
  between the clumps: a bare gap in the middle looks like a cap, and single skin pixels look like extra eyes. A lock in front
  of the ear goes on the `front` layer.
- A bow or hair tie in the accent colour at the root of the back hair gives the head a second shape.

## Motion

- Hair, scarf or cloth carries the big shape changes; the face stays calm. Give every character at least one long rope.
- **Attack:** 1 to 3 wind-up drawings with the blade visible above or behind the body, then straight to the end
  pose with the whole blade path in one drawing. Never draw the swing itself.
- **Slash size:** the ring round the body is at least 2.1 x body height across, 2.5 x for a finisher, and sweeps most of a full
  circle (`HIT1` to `HIT3` in `px_moves.py`: `reach` is the radius). It curls in and ends exactly on the blade tip.
- **Slash layers**, back to front: two flat see-through copies as glow, the crescent, a pale rim, a thin echo line outside, then
  a star, two long needles of light and thrown shards on the blade tip. Size without the layers still looks weak.
- **Slash drawings:** all white for 30 ms, full colour with everything on, tail bitten, thin, dark sliver, crumbs. It wears away from the
  start of the swing, so what is left stays by the blade.
- The body holds the end pose while the smear wears away, then 3 to 6 drawings back to ready.
- Times: wind-up 40 to 50 ms, white flash 30 ms, wearing 40 to 60 ms each. In a scene hold the second slash drawing 80 to 120 ms
  as hit-stop.
- **Run:** 8 drawings of 60 ms, body leaning about 27 degrees, arms trailing. **Dash:** body almost flat, first
  drawing one flat pale silhouette.
- **In a scene** light the sprite (`lit` in `px_scene.py`): mix in a little of the scene's shadow colour and add a 1 px edge on the side of
  the sun, weaker on dark parts. Without it the character looks pasted on. Exported clips stay unlit so the game can light them.
- Going up pulls cloth down, falling lifts it. Use `air`, not hand-drawn cloth.

## Corrections

- Cloth balls up or folds forward: lower `drag`, lower `kink`, set `wall`. For long ropes start at drag .80, kink 20.
- The smear melts into pale hair: fill it with the accent colour and keep only the rim pale.
- A side lock looks like a beard in the dash: raise the lock's `air` so it blows back.
- A rear leg floats in a deep crouch: only the lower foot is placed on the ground. Reduce the rear thigh angle
  until that foot reaches it too.
- A blade or cloth goes through the floor: change the wind-up angle. Rows below the ground are cut off as a last resort.
- A low swing with a long weapon leaves a flat strip on the ground: cut the smear at the ground row, never clamp its
  points to it (`smear(floor=...)` does this).
- Long hair falls through the body or between the legs when the character bends: set `drape` (about -1 for the inner lock
  to -8 for the outer ones) so it rests on the back.
- Hanging hair looks like leaf veins: the light runs along the hair. Light it from the front, `light=(.85, -.5)`; for tufts
  that point backwards use `(.5, -.85)`.
- Cloth and sleeves look dirty: remove inner fold pixels. Use one shade column on the side away from the light and a
  coloured hem.
- A scarf looks like fur: keep its grid edges straight for at least 4 rows at a time.
- A needle of light crosses the face or body: lower its `back`.
- A wind-up blade is hidden by the head: point it at about 200 degrees (up and slightly back).
- GIF delays: multiples of 10 ms and at least 20 ms, or browsers play them slowly. `save_clip` refuses others.

## Limits

- Side view facing right only. No turns, spins or back views: those need new head and torso grids.
- One weapon in the far hand. Two-handed grips and guns need a change in `px_actor.py`.
- Reference sprites from games stay in `refs/` (not in the repo). Keep only numbers and general rules.
