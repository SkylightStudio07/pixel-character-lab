# Knife Girl — Style-B Character Design (`gemini`)

## 1. Visual Analysis from Reference (`refs/knife-girl/ref.jpg`)

The reference shows an upper-body 3/4 portrait of a sleek, composed tactical student/operative with a halo. Adapting her to a 3/4 view facing the viewer's **right** (mirroring the reference's left-facing 3/4 staging so the unobstructed near eye, near shoulder/armband, and torso pockets face the camera cleanly, with upper-left lighting):

- **Hair**: Pale ash-blonde / warm muted taupe-grey, medium-long and layered.
  - Rounded shaggy crown with side-swept bangs draping diagonally across the forehead toward the far (right) eye.
  - Two long, clean face-framing side strands hanging straight down past the collarbones over the front of the black vest — creating strong light-on-dark contrast.
  - Layered back hair reaching past the shoulders to mid-back/waist with pointed feathery tips flipping subtly outward.
- **Face**: Very pale porcelain skin, calm expression, compact small mouth.
  - **Near eye (viewer's left)**: Clearly visible emerald-green eye with dark upper lash/eyeliner and bright green lower iris highlight.
  - **Far eye (viewer's right)**: Covered by a black eyepatch with a diagonal black strap crossing the upper forehead beneath/beside the sweeping bangs.
- **Halo**: Pale muted grey-beige tilted ring hovering just above and behind the crown (shifted slightly left/back), featuring a central oval emblem and notched inner cutouts.
- **Upper Body Outfit**:
  - Dark cool-charcoal/slate-black sleeveless high-neck tactical vest/shirt with a fitted collar.
  - Black tie running down the center front with a small horizontal pale-metallic tie clip.
  - Two buttoned-flap chest pockets on the front of the vest.
  - Bare pale shoulders and bare arms, with a crisp black strap/band encircling the near upper arm.

## 2. Lower Body, Hands & Weapon Design (Unseen Parts)

Designed in the same restrained black/charcoal tactical style, keeping forms simple and readable at 1x (128x128):

- **Waist / Belt**: Dark leather tactical belt with a compact brushed-steel buckle centered at the waist, separating the darker slate vest from the trousers. A slim dark knife sheath sits flush along the back-left hip/belt so it reads as tactical gear without cluttering the silhouette.
- **Trousers**: Fitted dark gunmetal/olive-charcoal cargo trousers (a slight value step lighter than the vest so torso and hips separate cleanly at 1x) with subtle thigh/knee shading planes, tapered cleanly into the boots.
- **Hands**: Bare forearms leading into compact dark charcoal fingerless tactical gloves (leaving pale fingertips/hand shape readable against the background).
- **Footwear**: Mid-calf dark combat boots with chunky soles and muted grey toe/sole highlights, planted firmly on the same ground line as the style-B reference (`y = 102..103`).
- **Weapon (Combat Knife)**:
  - Held in her near hand (viewer's left) in a low ready stance, angled down-left into clean background space so the silhouette reads 100% clearly at 1x.
  - Total length ~17–18 px: dark tactical grip (~5 px) with pommel, compact gunmetal guard (~5 px wide), and a short tactical clip-point/tanto blade (~11–12 px long, 3–4 px wide) with a bright white/silver cutting bevel and darker gunmetal spine.

## 3. Colour Palette (22 Colours — Limit: 28)

Flat 2–3 tone areas per material (at least 2 px wide, no dithering, no single-pixel crumbs). Light comes from the **upper left**.

| Part / Material | Key | Hex | Role |
|---|---|---|---|
| **Ink** | `k` | `#000000` | 1 px external silhouette ring & inter-part seams |
| **Ash-Blonde Hair** | `H` | `#e5dfd4` | Lit crown & upper-left strands |
| | `h` | `#cdc3b3` | Base ash-blonde midtone |
| | `m` | `#a29688` | Shadowed inner/back locks & underside |
| **Halo** | `o` | `#beb7a8` | Pale grey-beige lit ring & central oval |
| | `O` | `#8e877a` | Shaded halo back arc |
| **Pale Skin** | `s` | `#f9efea` | Porcelain skin base (face, bare arms) |
| | `d` | `#dfcac0` | Skin shadow (jaw, neck, arm undersides) |
| | `p` | `#e49d9b` | Subtle mouth / soft cheek accent |
| **Visible Green Eye** | `w` | `#ffffff` | Eye sclera (shared with knife specular edge) |
| | `g` | `#4ca65a` | Emerald iris base |
| | `G` | `#88db8c` | Bright green lower-iris highlight |
| **Tactical Vest** | `v` | `#4a5363` | Lit slate-charcoal chest & pocket flap |
| | `u` | `#2f3643` | Base dark slate vest & high collar |
| | `V` | `#1c212a` | Deep vest shadow, tie, eyepatch, arm band |
| **Cargo Trousers** | `c` | `#5c616a` | Lit thigh & knee planes |
| | `C` | `#40444d` | Base gunmetal-charcoal trousers |
| | `D` | `#282b32` | Deep leg shadow |
| **Leather & Boots** | `b` | `#504c4b` | Lit boot toe, belt, glove highlight |
| | `B` | `#2d2b2d` | Base combat boots, gloves, belt, knife grip |
| **Brushed Steel** | `S` | `#bcc4ce` | Blade bevel, belt buckle, tie clip |
| | `M` | `#77818f` | Blade spine, knife guard, boot hardware |

## 4. Proportions, Grounding & Articulation

- **Canvas**: 128x128 RGBA (`dot.SIZE = 128`).
- **Height & Proportions**: ~4.4–4.5 heads.
  - Head (hair crown to chin): `y = 28..45` (~17–18 px).
  - Halo: `y = 19..27` hovering slightly behind/above the crown.
  - Neck & high collar: `y = 45..50`.
  - Torso & vest (shoulders to belt): `y = 49..67`.
  - Hips & cargo trousers (hips to boot cuff): `y = 66..90` (knee around `y = 82`).
  - Combat boots: `y = 88..102` (bottom 1 px ink on `y = 102..103`, matching `bunny-witch-native.png`).
  - Total sprite height: ~84 px (`y = 19..103`).
- **Limbs**: Both arms clearly read as upper arm + forearm + hand of matching length (~10–11 px upper arm, ~9–10 px forearm). Near arm holds the combat knife low-left; far arm is held forward-right in a balanced tactical guard.
- **Pose Rig**: Built from articulated part functions driven by pose parameters (`body`, `head`, `head_tilt`, `hair`, `near_arm` / `knife_hand`, `far_arm` / `free_hand`, `left_leg` / `left_ankle`, `right_leg` / `right_ankle`, `knife_angle`, `blink`). Back hair roots are attached to `head_map` so they track head movement cleanly.
- **Mannequin**: Uses the exact same `draw(pose, mannequin=True)` pipeline, rig coordinates, body/limb/boot/knife geometry, rendered in neutral greys (light-mid grey skin/body, plain grey short hair cap, two dark eye dots only, darker grey vest and trousers, plain grey knife, no halo/eyepatch/outfit details) so silhouettes match 1:1.

## 5. MUST KEEP Checklist (1x Readability)

1. **One visible green eye + black eyepatch & strap** — unmistakable contrast between the bright green near eye and the dark far eyepatch with its diagonal forehead strap.
2. **Side-swept bangs over one eye** — ash-blonde bangs sweeping across the brow toward the eyepatch, plus the two pale shoulder-length front strands framing the black vest.
3. **Ash-blonde layered hair against the black sleeveless vest** — high-contrast silhouette with feathery layered back tips.
4. **Pale grey-beige halo** — crisp tilted ring with central oval hovering above/behind the head.
5. **Bare shoulders/arms + black upper-arm band** — distinct bare skin limbs with the dark strap clearly visible on the near upper arm.
6. **Sleeveless tactical vest cues** — high collar, black tie with pale horizontal tie clip, subtle chest pocket read.
7. **Clear combat knife** — short 11–12 px steel blade with guard and dark grip in a clean low-ready silhouette.
8. **Exact mannequin parity** — identical body, limb, boot, and knife silhouette in neutral grey.
