---
name: pixel-action
description: Create a pixel character from text grids or study an existing sprite sheet, rig or animation. Use for pose and timing analysis, frame comparisons, motion tests, new moves and corrections. Also for 도트 캐릭터, 스프라이트, 무브셋 연구, 공격 모션, 달리기 모션.
---

# Pixel action character

## Local studies

Start with the subject, source files and question the user gives you. A study can use a teammate's sprite sheet,
an existing animation, a game reference or a rig outside the shared engine. Read the available files and inspect
the frames at native size and enlarged. Follow the supplied sheet for proportions, face, palette, outlines,
viewpoint and silhouette. Record the features to preserve and the changes to test.

For an existing clip, check the frame order, durations, foot contacts, torso lean and the motion of the head,
hair, clothing and weapon. Use the study's own renderer when available. Compare the baseline and the test at
the same scale and playback speed, then play each at its intended speed. Report the frame numbers and timings
that explain the difference. Use the full character workflow below for a new build.

Keep local inputs and results under `refs/study/<subject>/`. Save each trial in a new subfolder so the baseline
is available for comparison. Get the user's agreement before switching subjects. If a step is blocked, explain
which part and continue the requested work that the available material supports.

## Shared engine

For a new character, draw about ten small grids by hand. The tools bend them along bones, let hair and cloth
trail by physics, and render every move. Look at each result and correct it.

| File | Job |
|---|---|
| `gen/px_rig.py` | grids along curves, ropes, smear shape, GIF / PNG / sheet export |
| `gen/px_actor.py` | a parts module + a pose -> one sprite (its docstring lists what a parts module holds) |
| `gen/px_moves.py` | the shared moves and effects |
| `gen/px_scene.py` | demo film: run, dash, combo against drones |
| `gen/px_look.py` | enlarge chosen drawings, several characters side by side |
| `gen/px_measure.py` | measure sprites and compare with a reference range |
| `gen/px_review.py` | send pictures and one fixed question to another model, read-only |

Worked examples: `characters/umbrella-courier` (style 1: long hair, bow, skirt, umbrella, five skills) and
`characters/umbrella-courier-small` (style 2: the same girl, small). `characters/lamp-ronin` (short spiky hair, scarf, coat, long sword) and
`characters/gate-lancer` (twin tails, tail coat, spear in two hands, own attack effects) still have an older, narrower eye: use them for
hair, clothes and weapons, not for the face.

## Two house styles

These are the two Umbrella Courier styles. Use the selected style consistently for a character or scene.
For a study, use the user's reference or requested style. Style 1 is the default for a new character with no other direction.

| | 1 "clear eyes" | 2 "small night" |
|---|---|---|
| For | action close to the camera, big effects | calm or exploring games, wide views, dark scenes |
| Height without bow, build | 48 px, about 2.7 heads, slim | 35 px, 2.5 heads, soft |
| Head grid | 18 rows, cap 17 to 18 px wide | 15 rows, cap 15 px wide |
| Face | 10 px wide, 6 rows, turned the way she moves | 8 px wide, 4 rows, nearly frontal |
| Lash | 4 px near, 2 px far, very dark shade of the eye colour, 1 px drop at the back | 3 px near with a 1 px drop at the back, 2 px far, near-black |
| Iris | 2 px wide, 4 rows: dark, dark, mid, light from top to bottom, white behind it | 1 px wide, 2 rows: near-black, then the eye colour; 1 px of white behind each pupil |
| Fringe | swept in two dark steps, one short shine | plain block, no shine, one dark wedge; a parting line behind and a shaded lock in front frame the face |
| Hair | light, base, shade | three broad flat bands: base next to the body, shade, darkest violet outside |
| Shades | same hue, darker | shifted to violet and blue |
| Clothes | see Look | upright columns of value: light near sleeve, mid front, one dark line for the opening; legs 3 px wide with a 2 px strap at the boot |
| Bones | the defaults | thigh 6, shin 7, foot 4, upper 5, fore 4, torso 9 |
| Slash radius | 57, 62, 70 | 40, 41, 48 |
| Film | dusk (default) | night: `MOOD` and `LIGHT` in `moves.py`, with `halo` and `halo1` for stepped rings round moon and lamps; the cool 1 px light edge comes from the scene |

Shared by both: no outline, no mouth, no blush, no nose, 13 to 16 colours, hair as locks on ropes, the whole Motion section.

Run from the repository root with any Python that has numpy and Pillow (here `.venv/Scripts/python.exe`). Clips are independent, so
start several builds at once.

```bash
python characters/<name>/build.py idle              # chosen clips; without names: all
python gen/px_look.py look.png -z 6 characters/<name>/idle:0 characters/umbrella-courier/idle:0
python gen/px_look.py look.png -z 3 characters/<name>/attack1:2-7
python gen/px_scene.py characters/<name>            # out/scene.gif;  add "skills" for out/skills.gif
python gen/px_measure.py check gen/range_small_action.json characters/<name>/out/idle/00.png
```

## Steps for a new character in the shared engine

1. **Design sheet first.** Write `DESIGN.md` before any pixel: MUST KEEP features, colour groups, what is invented,
   which parts move most. Study the reference picture part by part; zoom in on the face and check which way the
   head and the body face. For an original character without a picture, write that everything is invented and add a table of how
   it differs from the existing characters: hair, outline, grip, hits.
2. **Reference numbers.** Use native-size sprites of one style per measurement set. `px_measure.py range` makes
   the target range. Measure outlined and outline-free sprites separately. Use `gen/range_small_action.json`
   for the outline-free action style when no closer sample is available. Use video for timing and pose analysis.
3. **Draw the grids** in `parts.py`: start from the nearest example. Set head rows and `BONES` from the chosen
   design; leg rows = thigh + shin, torso rows = torso, arm rows = upper + fore. `WEAPON`: first row is the butt,
   last row the tip. `FOOT`: left column is the sole, last row the toe. Compare 4 or 5 hair palettes in one picture first.
4. **Render and look** at the standing pose at 6x with `px_look.py`, next to an existing character. Fix the face first. Then the first outside review (see Review).
5. **All moves:** `build.py`, then look at every clip with `px_look.py -z 3`; attack sheets are too wide to judge whole. Then the film,
   then the second outside review.
6. **Compare:** `px_measure.py check` on `out/idle/00.png`. Use it to find causes (too much light, too few
   mid-tones), not as a score to chase. The range came from one game, and the courier herself is flagged as too light. A long
   weapon distorts height, area and edges.
7. **Show the user the GIFs** and ask for the parts they dislike. Add what you learn to "Corrections" below,
   or report it if you may not edit this file.

## Review

For a new character or a changed style, an outside review can help. Use local comparisons for private studies
unless the user has approved sending the relevant images to the reviewer.

```bash
python gen/px_review.py characters/<name> --keep "plain fringe; teal band on the umbrella"
python gen/px_review.py characters/<name> --ref style.png --done "tie moved down, hair in three bands"
python gen/px_review.py characters/<name> --clips walk glide --film skills.gif          # new moves
```

- Two rounds: after the standing pose and after all moves. A third one only if the overall score is below 8. Then stop and ask the user.
- `--keep` names what is on purpose (MUST KEEP features and style rules), or the reviewer asks to remove it.
- **Check every claim against the pixels** before changing anything; the rulers in `stand.png` are canvas coordinates. A reviewer often sees a real fault and
  names the wrong cause: it called correct pupils reversed, and the fault was a pale skin pixel beside them.
- Check what a player would notice at normal size against the agreed reference or design sheet.
- Scores are a hint. They rise when the reviewer hears what was fixed, so each round starts a new conversation. The user decides.
- It sees drawings, not playback. Ask the user about the feel of a move.
- The pictures leave the computer. Pass `--ref` only with a picture the user allowed for this. No program installed: skip the step and say so.

## Look

These examples describe the two house styles. For a study, judge the drawing against the chosen reference.

- No outline. Parts separate by value: far arm and leg use the next darker colour (`FAR`, `FAR_LEG`).
- About a third light, a third mid, a third dark, one accent colour at 4 to 9 %.
- **Face size** follows the style table. One step bigger (12 px wide, 7 rows) already reads as a frontal mascot on the slim body of style 1.
- **Eyes:** the lash touches the fringe. The top of the iris is always dark and only the lowest row or two may be bright; an iris that is bright
  all over was the main fault of the first version. In style 1 keep the bright pixels of the far eye 1 px away from the front edge
  of the face, or they look like a tear. If the eye colour is as light as the skin (amber), make every row dark.
- **Both eyes look ahead:** the white lies behind the pupil in the near eye and in the far eye. White on the outer side of both turns the pupils
  towards each other; at this size she then looks past the enemy. Keep 1 px of skin between the far pupil and the dark hair in front of it,
  and in style 2 shade that pixel: lit skin there reads as the white of the eye and turns the far eye inwards.
- **Original character design.** These numbers were counted from faces drawn in the style of known games, so following them to the letter gives a face
  that looks borrowed: straight lash bar over both eyes, nearly frontal white face, plain blunt fringe. Keep the sizes, change the build: turn the face
  the way she moves, give the lash its own shape (a 1 px drop at the back in the
  courier), let the lash take the eye colour instead of black, and sweep or part the fringe. Draw 4 or 5 faces side by side and compare them with the references before choosing.
- A quieter option is no eyes at all: a 2-row band of skin shadow under the fringe, then one row of lit skin.
- A pale collar right under the chin makes the face look long. Put a row of skin shadow between them and keep the collar small.
- **Never rotate or shear the head.** At this size the eyes slide off the face. Draw `HEAD`, `HEAD_UP` and `HEAD_DOWN` by hand:
  the fringe and eyes move 1 to 2 rows and the chin grows or shrinks; looking down hides the lowest eye row. Poses choose one with `look`.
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
  wide) between the eyes, or two for spiky hair. The lash row may show 2 or 3 px of skin between the eyes; the fringe rows above it
  show none: a bare gap in the middle looks like a cap, and single skin pixels look like extra eyes. A lock in front
  of the ear goes on the `front` layer; do not light it with the pale hair tone, or it looks like skin.
- **Cap:** never wider than the style table says. Let a loose strand or a dark edge pixel stick out at the front, or the cap turns into a helmet.
- **Twin tails:** pin one rope on each side of the head. The far one aims sideways with `kink` about 46, so wind can fold it behind the head;
  the near one gets `wall=1`, so wind from behind does not blow it over the face. A round tie is a rope with a grid, 1 link, `stiff` 1.
- A bow or hair tie in the accent colour at the root of the back hair gives the head a second shape.

## Motion

The following recipes describe the shared engine's default moves. For a study, take the timing and poses from
the clip and test the requested change. Use the cut and crescent recipe for a snap attack.

- Hair, scarf or cloth carries the big shape changes; the face stays calm. Give every character at least one long rope.
- **Attack:** 1 to 3 wind-up drawings with the blade visible above or behind the body, then straight to the end
  pose with the whole blade path in one drawing. Never draw the swing itself.
- **Slash size:** the ring round the body is at least 2.1 x body height across, 2.5 x for a finisher, and sweeps most of a full
  circle (`HIT1` to `HIT3` in `px_moves.py`: `reach` is the radius). It curls in and ends exactly on the blade tip.
- **Slash layers**, back to front: two flat see-through copies as glow, the crescent, a pale rim, a thin echo line outside, then
  a star, two long needles of light and thrown shards on the blade tip. Size without the layers still looks weak.
- **Slash drawings:** all white for 30 ms, full colour with everything on, tail bitten, thin, dark sliver, crumbs. It wears away from the
  start of the swing, so what is left stays by the blade.
- **Thrust:** no ring. One long blade of light through the line of the weapon, at least 2.5 x body height long and widest just behind the real tip,
  with two short shock arcs in front. It wears away from the back. Not an arrow, and no square rear end (`thrust` in the lancer's `moves.py`).
- **Low rising swing:** start it at about -190 or beyond for a full wheel. A start near -96 leaves a lone fin behind the body. Set
  `gone` to about .44 so the part behind her is away by the third drawing (`HIT2` of the courier).
- In the white drawing put the accent star behind the pale shape, or it looks like coloured cracks.
- The body holds the end pose while the smear wears away, then 3 to 6 drawings back to ready.
- Times: wind-up 40 to 50 ms, white flash 30 ms, wearing 40 to 60 ms each. In a scene hold the second slash drawing 80 to 120 ms
  as hit-stop.
- **Run:** 8 drawings of 60 ms, body leaning about 25 degrees, head tucked into the shoulders, arms trailing. **Dash:** body almost flat, first
  drawing one flat pale silhouette. If the hair in it still hangs, call `c.actor.frame(...)` once before it to lay the hair back.
- **In a scene** light the sprite (`lit` in `px_scene.py`): mix in a little of the scene's shadow colour and add a 1 px edge on the side of
  the sun, weaker on dark parts. Without it the character looks pasted on. Exported clips stay unlit so the game can light them.
- Going up pulls cloth down, falling lifts it. Use `air`, not hand-drawn cloth.
- **Changing size:** scale `HIT1` to `HIT3`, `spark` and `puff` with the body, clip `sparks` at the ground, and check the crouch: with short arms the
  sleeve covers the face (`moves.py` of the small courier).
- **What the demo film uses:** the poses `LUNGE`, `RISE`, `SLAM`, `FLAT`, `CROUCH`, `SKID` and `self.slash(**HIT1)` to `HIT3`, but never `hit1` to
  `hit3`. So a character's own attack effects belong in an override of `slash`. Optional class values: `WIND1` (wind-up of the first hit) and
  `SPOTS` (where the drones hang).

## Skills (big moves)

Write them in the character folder as `moves.py`: a subclass of `Moves` with one method per skill and `MOVES = <class>` at the end.
`characters/umbrella-courier/moves.py` is the loud example, `characters/umbrella-courier-small/moves.py` the quiet one (walk, guard, pogo, glide, swing, rest). `px_scene.py <folder> skills` films all of them against drones.

- Class values: `SKILLS` (names, exported as clips too), `HOME` (start x of each clip), `REEL` (order in the film), `STAGE` (start x in the film for
  a move that needs more room in front), method `travel` (how she gets to the next skill in the film, for example on foot). The canvas is 340 x 178 with x = 0 at column 146 and the ground at row 156: 194 px in front.
- A skill is `def name(self, c)`. Start from `c.last['x']`; add drawings with `c.add(pose, ms, back=, front=, body=, air=, snap=)` and blends with
  `c.to(pose, n, ms)`. `kill=[(px from x = 0, px above the ground)]` and `shake=` matter only in the film. `paint(...)` turns drawing functions into an effect.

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
  On dry ground use a flat shape on the floor and shards, with `splash` for 2 drawings at most.
- Colours stay within `ROLES`, also for ghosts and glow (`tint`, see-through accent).

## Corrections

- Cloth balls up or folds forward: lower `drag`, lower `kink`, set `wall`. For long ropes start at drag .80, kink 20.
- The smear melts into pale hair: fill it with the accent colour and keep only the rim pale.
- A side lock looks like a beard in the dash: raise the lock's `air` so it blows back.
- She looks like a turtle even while standing: check `READY` first. The middle of the skull (without hair and bow) sits within 1 px of the hips,
  `lean` is 3 at most, and the collar is under the chin, not behind it. Move the head with `NECK` (a larger column sets it back), then look at every
  clip again: a head set back shows the collar beside a lowered chin (shade it in `HEAD_DOWN`) and slips behind the arm in the dash.
- Broad shoulders in the run: an arm thrown straight back is the same colour as the coat, so it adds to the torso. Coat and sleeves together should be
  9 to 12 px wide under the chin, clearly less than the head. Bring the shoulders together with the pose value `shoulders=(-1.5, 2)`, bend the
  elbow about 60 degrees and swing the near arm against the near leg. Do not sink the head to hide the neck: that widens the shoulders too.
- White dots behind the hips: the hidden top of a pale leg. Draw its first 3 rows in the coat colour.
- The runner cranes the neck like a turtle: the head sits upright on a leaning spine, so the chin ends up in front of the chest.
  In every forward-leaning pose move `head` back 1 to 2 px and down 1 to 2 px until no neck shows and the chin overlaps the collar.
  If it still looks craned, straighten the back too (18 instead of 25 degrees in the courier's run). Never push the head forward to add speed; use lean, hair and cloth for that.
- A rear leg floats in a deep crouch: only the lower foot is placed on the ground. Reduce the rear thigh angle
  until that foot reaches it too.
- A blade or cloth goes through the floor: change the wind-up angle. Rows below the ground are cut off as a last resort.
- A low swing with a long weapon leaves a flat strip on the ground: cut the smear at the ground row, never clamp its
  points to it (`smear(floor=...)` does this).
- Long hair falls through the body or between the legs when the character bends: set `drape` (about -1 for the inner lock
  to -8 for the outer ones) so it rests on the back.
- Hanging hair looks like leaf veins: the light runs along the hair. Light it from the front, `light=(.85, -.5)`; for tufts
  that point backwards use `(.5, -.85)`; for twin tails `(-.2, -1)` near and `(.7, -.75)` far, or their outer sides turn dark.
- Long tails stick out while standing still: lower `stiff` to .012 to .02. Do not raise `sag`.
- Two raised hands on a pole cover the face: let go with the near hand, or keep both hands below the chin.
- Cloth and sleeves look dirty: remove inner fold pixels. Use one shade column on the side away from the light and a
  coloured hem.
- A scarf looks like fur: keep its grid edges straight for at least 4 rows at a time.
- A needle of light crosses the face or body: lower its `back`.
- Coloured dots on the face during a low hit: sparks fly backwards from the blade tip. Leave the last directions out, `fan=FAN_LOW[:5]`.
- A wind-up blade is hidden by the head: point it at about 200 degrees (up and slightly back). The hand itself slips behind a bigger head:
  bend the elbow, `far_arm=(146, 22)` instead of `(168, 6)`, so the grip stays in front of the fringe.
- GIF delays: multiples of 10 ms and at least 20 ms, or browsers play them slowly. `save_clip` refuses others.

## Corrections for small sprites on a dark scene

Found with an outside reviewer in three rounds; each one was visible at normal size.

- The coat sinks into the night: make its mid tone clearly lighter than the background and keep the darkest tone for openings and the far sleeve. Then calm
  the scene, not the character: darker, flatter boxes (`c1`, `c2`, `rib` in `MOOD`) and dim signs.
- Back hair looks like a zebra: one flat tone per rope (`tone='kkk'`), three ropes, dark outside. Stripes inside a lock are only for the big style.
- Ribbon tails over the hair look like scratches: at least 3 px wide, 5 to 7 px long, along the outer edge. The bow is a grid on a stiff rope with 1 link.
- The tie under the chin looks like drool: first a white collar, then the tie, short and half in shade.
- Cuff, hand, hem and tights melt into one pale patch: end the sleeve 1 px earlier and make the hem under the hand dark.
- A pale weapon trailing behind pale legs looks like a third leg: point it ahead in the run (`run_pose`).
- The weapon floats beside the hand: a dark shaft disappears on a dark scene. Give the shaft the metal colour.
- An open umbrella, shield or other big prop is a second weapon grid (`OPEN`, more names in `PROPS`) plus a half-open one for one drawing. Turning it by more than
  about 5 degrees from upright or level makes its edge ragged at this size: keep the sway inside that, or draw a tilted grid.
- A ring round an opening umbrella looks like a flying saucer: let a few short drops fly off the rim instead. Shock rings in front of the body: draw only the
  half that faces the enemy.
- Hanging and swinging: solve the pose first, then move the whole body so that the hook sits in the ring (`hung` in the small courier's `moves.py`; `over` does the same for the
  tip of the weapon). Arm and weapon in one straight line, legs late behind the swing, at most 45 degrees in front. Trail: thin arcs; a filled one is a surfboard.
- A thing the character hangs from, sits on or stands on: `c.prop(draw, x)` at the start of the move. It stands in the clip and in the film; the film's own lamps scroll at another speed.
- Sitting with stretched legs: give both legs nearly the same angles, or the boots turn into noise.
- Walking cane: hold the tip on one spot of the ground while the body passes (`cane` in the small courier's `moves.py`) and lift it before it reaches the feet.
- Dust looks like litter: use the shaded tones instead of white (`puff`) and leave out the smallest blobs (`SPECK`).

## Into a game

`play/` is a small stage that uses the drawings; `play/export.py` is the example to copy for another character.

- Export the body and its effects as separate pictures. The game flips effects, places them in the world and lets them finish after the character has moved on.
- Light the body once for each direction she can face. A mirrored picture puts the moon on the wrong side.
- Store for each drawing its time, its anchor at the feet, and how far the character moves (`dx`, `dy`). Take the movement out of the picture, or she slides back when the clip ends.
- Anchor a hanging move at the hand, not at the feet, and store it by angle. The game then swings her with its own physics and picks the drawing for the angle.
- Cut a long clip where the player can change their mind: crouch, rise, top, fall and land are separate. So are opening, holding and closing the umbrella.
- A drawing that looks right in a film can be too slow under a key. Leave out the wind-up of a jump and let any later key cut off a recovery.

## Shared engine limits and repository scope

- Side view facing right only. A back view needs its own `HEAD_BACK` and `TORSO_BACK` grids (see Skills); there is no true front view.
- One weapon, in the far hand or in both. Two hands: pose values `grip`, `near_grip` and `over` (see `px_actor.py`); a pole standing on the ground:
  `plant` in the lancer's `moves.py`. Guns need a change in `px_actor.py`.
- Keep game references, supplied artwork and local study outputs in `refs/`, which Git ignores. For the public
  repository, document the measurements, timing and general techniques learned from the study. The public
  character work and README gallery show the Umbrella Courier and the Harbour Captain.
