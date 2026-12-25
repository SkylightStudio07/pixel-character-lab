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
3. **Draw the grids** in `parts.py`: copy the nearest example and redraw every grid. Keep the head at 16 to 17 rows and
   the leg at 19 rows unless you also change `BONES`.
4. **Render and look** at the standing pose at 6x or more on a mid-tone background: `build.py idle`. Fix the face first.
5. **All moves:** `build.py`, then read every `out/*-sheet.png`. Then `gen/px_scene.py <folder>`.
6. **Compare:** `px_measure.py check` on `out/idle/00.png`. Use it to find causes (too much light, too few
   mid-tones), not as a score to chase. The range came from one game.
7. **Show the user the GIFs** and ask for the parts they dislike. Add what you learn to "Corrections" below.

## Look

- No outline. Parts separate by value: far arm and leg use the next darker colour (`FAR`, `FAR_LEG`).
- 12 to 16 colours. About a third light, a third mid, a third dark, one accent colour at 4 to 9 %.
- **Small face.** 8 to 10 px wide and 4 rows: lash row, two eye rows, one chin row, then a shadow row on the collar. Big faces
  with big eyes look like a cheap mascot. No mouth, no blush, no nose.
- **Eyes:** a near-black lash touching the fringe, 4 px on the near eye and 3 on the far one. Below it a pupil **1 px wide**, 2 rows,
  with 1 px of white on its outer side. The pupil must be dark: near-black above, a deep shade of the eye colour below. Bright irises
  2 to 3 px wide were the main fault of the first version. If the eye colour is as light as the skin (amber), make both rows black.
- A quieter option is no eyes at all: a 2-row band of skin shadow under the fringe, then one row of lit skin.
- A pale collar right under the chin makes the face look long. Put a row of skin shadow between them and keep the collar small.
- **Never rotate or shear the head.** At this size the eyes slide off the face. Draw `HEAD`, `HEAD_UP` and `HEAD_DOWN` by hand:
  the fringe and eyes move 1 to 2 rows and the chin grows or shrinks; looking down leaves one eye row. Poses choose one with `look`.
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
- **Shine:** one short slanted stroke of about 7 px on the cap, plus the lit edges of the locks. Two matching strokes look like a
  sticker, one continuous arch like a headband.
- **Fringe:** one nearly plain block that covers the forehead down to the lashes, with one dark wedge (1 px, then 3 px
  wide) between the eyes, or two for spiky hair. No skin between the clumps: a bare gap in the middle looks like a cap, and single skin pixels look like extra eyes. A lock in front
  of the ear goes on the `front` layer; do not light it with the pale hair tone, or it looks like skin.
- **Cap:** at most 17 px wide. Let a loose strand or a dark edge pixel stick out at the front, or the cap turns into a helmet.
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
- **Run:** 8 drawings of 60 ms, body leaning about 25 degrees, head tucked into the shoulders, arms trailing. **Dash:** body almost flat, first
  drawing one flat pale silhouette.
- **In a scene** light the sprite (`lit` in `px_scene.py`): mix in a little of the scene's shadow colour and add a 1 px edge on the side of
  the sun, weaker on dark parts. Without it the character looks pasted on. Exported clips stay unlit so the game can light them.
- Going up pulls cloth down, falling lifts it. Use `air`, not hand-drawn cloth.

## Skills (big moves)

Write them in the character folder as `moves.py`: a subclass of `Moves` with one method per skill and `MOVES = <class>` at the end.
`characters/umbrella-courier/moves.py` is the example. `px_scene.py <folder> skills` films all of them against drones.

- **One idea each.** List them in `DESIGN.md` first: the idea, the drawing no other move has, the quiet beat, the loud beat. Take the
  ideas from the character's own object and theme, not from a list of generic attacks.
- **Quiet, then loud.** Hold still 80 to 200 ms right before the biggest drawing, then put everything into one or two drawings and
  hold the second for 90 to 110 ms. The contrast makes it strong, not the number of particles.
- **Turning round** needs a back view (`HEAD_BACK`, `TORSO_BACK`, `view='back'`). Alternate front and back drawings of 40 ms and blow the hair to
  the other side each time.
- **Somersault:** never rotate the sprite. Draw a curled ball of hair, coat and legs without a face, with 2 or 3 locks and the bow
  sticking out; a closed circle looks like a planet.
- **Spin trail:** one unbroken ribbon round the body (`coil`), drawn once behind and once in front of it. Separate front and back bands
  with different tilts look like a fish, thin full rings like a flying saucer. Keep the near side below the waist.
- **Vanish:** flat silhouette, then a drawing without the body (`hide`) and one line, then a silhouette on the other side. Let the cuts
  arrive after the character has stopped, one new cut per drawing.
- **Water and debris:** 5 to 8 jets of clearly different height that bend outwards. Many thin parallel spikes look like grass.
- Colours stay within `ROLES`, also for ghosts and glow (`tint`, see-through accent).

## Corrections

- Cloth balls up or folds forward: lower `drag`, lower `kink`, set `wall`. For long ropes start at drag .80, kink 20.
- The smear melts into pale hair: fill it with the accent colour and keep only the rim pale.
- A side lock looks like a beard in the dash: raise the lock's `air` so it blows back.
- The runner cranes the neck like a turtle: the head sits upright on a leaning spine, so the chin ends up in front of the chest.
  In every forward-leaning pose move `head` back 1 to 2 px and down 1 to 2 px until no neck shows and the chin overlaps the collar.
  Never push the head forward to add speed; use lean, hair and cloth for that.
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

- Side view facing right only. A back view needs its own `HEAD_BACK` and `TORSO_BACK` grids (see Skills); there is no true front view.
- One weapon in the far hand. Two-handed grips and guns need a change in `px_actor.py`.
- Reference sprites from games stay in `refs/` (not in the repo). Keep only numbers and general rules.
