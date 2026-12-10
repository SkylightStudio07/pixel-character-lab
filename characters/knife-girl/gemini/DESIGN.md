# Knife Girl — Style-B Character Design (`gemini`, v4 — INARI-Style Combat Idle)

## 1. Combat Idle Pose & Compact Anime Proportions

Rebuilt from the stiff frontal standing pose into a low, dynamic **INARI-style combat idle** while preserving Style B and every identifying trait from `refs/knife-girl/ref.jpg`:

- **Compact anime proportions (~3.7 heads in crouch)**: Big rounded head (`19 px` tall, hair crown `y = 35` to chin `y = 53`), compact forward-leaning torso (`y = 54..73`), short crouched legs (`y = 71..102`), compact hands and boots. Total crouched height is **70 px** crown-to-ground (`y = 34..103`, **~79 px** including the floating halo), grounded on `y = 102` (bottom 1 px ink at `y = 103`).
- **Strong 3/4-to-side view facing right**:
  - **Low wide combat crouch**: Front leg steps forward-right with knee bent sharply (`hip (66,73) -> knee (75,83) -> ankle (73,95)`), back leg extends back-left (`hip (59,73) -> knee (55,84) -> ankle (49,95)`), leaving crisp negative space between legs and boots (`x = 46..56` vs `x = 69..80`).
  - **Forward torso lean**: Compact dark sleeveless high-neck vest leans forward toward the right, keeping strong flat colour-block readability (ash-blonde hair, black vest, olive trousers, pale skin, gleaming steel blade).
  - **Reverse-grip knife at chest height**: Near arm bends back-down at the elbow (`(54,66)`) showing the iconic black upper-arm band, then crosses forward-up to chest height (`(65,64)`). The combat knife is held in **reverse grip** (pommel behind the thumb side, crossguard at the pinky side) with the clip-point steel blade slashing forward-down (`(68,65) -> (84,71)`) into open air for a strong diagonal weapon line.
  - **Open forward guard hand**: Far arm tucks behind the torso and angles forward-up (`(70,56) -> (76,61) -> (82,55)`), raising an open gloved guard hand with pale fingertips in front of her chest cleanly above the knife tip.
  - **Big spiky streaming back hair**: Long ash-blonde locks stream dramatically back-left behind her head and shoulders (`x = 33.5..56`) in four cascading pointed anime locks, balancing the forward crouch and weapon line.

## 2. Preserved Identity Traits (`refs/knife-girl/ref.jpg`)

- **Ash-blonde hair** (`#efe6da` sheen / `#d6cab8` base / `#a89b88` shadow) with curved crown sheen arc, side-swept pointed bangs over the patched eye, sleek front cheek locks, and spiky streaming back locks.
- **Black eyepatch & diagonal strap** (`#171b24` / `#2b323f`) matching the eye height, with a continuous 4-connected strap crossing the bangs into the eyepatch.
- **Focused Style-B emerald green eye** (`5x5` compact combat glyph turned right) with bold upper lash wing, white glint/sclera, 3-tone emerald iris (`e`/`g`/`G`), subtle cheek blush (`p`), and clean mouthless serious 3/4 face.
- **Pale grey-beige perspective halo ring** (`#cbc4b5` / `#8c8679`) tilted gently behind-above the leaning crown (`y = 25..31`).
- **Black sleeveless high-neck tactical vest** with collar, chest pocket, center-right black tie + brushed-steel tie clip, compact pouches, and leather belt + steel buckle.
- **Bare arms + black upper-arm band**, **olive-slate cargo trousers** (`#7a857e` / `#535e58` / `#343c38`) with outer thigh cargo pocket, **chunky laced combat boots**, and **two-tone bevelled steel combat knife**.

## 3. Style B & Colour Palette (24 Colours — Limit: 28)

- **1 px black outline per part** (`#000000`), soft taupe borders where hair touches skin, upper-left lighting with clean 2–3 tone flat areas (`>= 2 px`, zero dithering, zero crumbs).
- **24 colours total**: `k` ink, `H/h/m` ash-blonde hair, `o/O` halo, `s/d/p` porcelain skin & blush, `w/e/g/G` emerald eye & blade glint, `v/u/V` tactical vest/eyepatch/strap/arm band, `c/C/D` olive cargo trousers, `b/B/L` boots/belt/gloves/grip, `S/M` brushed steel & gunmetal.

## 4. Articulation & Mannequin Parity

- **Animatable pose rig**: Part functions accept pose parameters (`body`, `head`, `head_tilt`, `hair`, `hips`, `left_leg`/`back_leg`/`left_ankle`/`left_foot`, `right_leg`/`front_leg`/`right_ankle`/`right_foot`, `near_arm`/`knife_hand`, `far_arm`/`free_hand`, `knife_angle`, `blink`). Upper spiky back-hair locks draw directly through `head_sp` (`head_map`) so they belong rigidly to the head, while lower streaming locks add optional `hair` sway.
- **Exact-silhouette grey mannequin**: `draw(pose, mannequin=True)` renders the identical crouched body, limbs, boots, reverse-grip knife, and full streaming hair mass in neutral greys.
