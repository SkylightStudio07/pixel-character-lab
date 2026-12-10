# Knife Girl — Style-B Character Design (`gemini`, v2 — 3/4 View)

## 1. MUST KEEP (Grounded in `refs/knife-girl/ref.jpg`)

Every core identity trait from the reference portrait must read unmistakably at 1x (`128x128`):

- **Ash-blonde layered hair**: Cool-warm pale ash-blonde / muted taupe (`#eae3d6` / `#cfc4b3` / `#9c8f80`) — never drifting orange. Rounded shaggy crown, two long shoulder-length front strands framing the face over the black vest, and layered feathery back hair cascading behind the shoulders.
- **Side-swept bangs over one eye**: Bangs sweep diagonally across the upper forehead toward the far side, parting cleanly so both the visible eye and the forehead eyepatch strap read clearly.
- **Black eyepatch with diagonal strap**: Dark eyepatch over the far (viewer's right) eye, anchored by a crisp diagonal black strap crossing the upper forehead beneath the bangs.
- **One visible emerald-green eye**: Near (viewer's left) eye clearly readable at 1x with dark upper lash, dark pupil, bright white highlight/sclera, and rich emerald-green iris + lower-iris glow.
- **Pale grey-beige ring halo**: Thin elliptical ring (`2–3 px` band, `#cbc4b5` lit rim with darker `#8c8679` inner edge) seen in perspective with a clear hollow sky center, hovering above and slightly behind the crown.
- **Black high-neck sleeveless tactical vest with tie**: Dark slate-black fitted high collar, center-right black tie with pale brushed-steel horizontal tie clip, and chest pocket on the broad near chest.
- **Bare arms + black upper-arm band**: Pale porcelain bare shoulders and arms with a crisp dark strap encircling the near upper arm.
- **Combat knife**: Compact tactical clip-point knife held low-left in the near gloved hand, angled cleanly into open background space.

## 2. TAKE FROM THE UNDERLAY (`characters/knife-girl/gemini/underlay.png`)

Taking the structural design ideas (not the noisy pixels, blurred face, or orange-shifted hair):

- **Tactical vest pouches & MOLLE straps** (lower torso, `y = 59..64`): Distinct flat-shaded magazine/utility pouches with lit top flaps and dark vertical crevices above the belt so the torso reads as a true tactical vest rather than a flat slab.
- **Olive-slate cargo trousers with pockets & folds** (`y = 66..90`): Muted olive-grey tactical fabric (`#7a857e` / `#535e58` / `#343c38`) clearly separated in value and hue from both the black vest and dark boots, with structured thigh cargo pockets, knee fold shadows, and bloused cuffs.
- **Laced combat boots** (`y = 89..102`): Dark tactical leather boots with chunky dark soles, lit toe caps, and clean 2-px stepped lace/strap bars along the front shaft.
- **Sculpted wavy back hair** (`y = 33..68`): Layered S-curve waves and feathery flipped tips shaded in clean flat highlight/shadow bands.
- **Two-tone bevelled knife shading**: Brushed-steel main bevel (`#c4cdd6`), darker gunmetal spine/crossguard (`#798492`), and bright white cutting edge (`#ffffff`).

## 3. Lighting & 3/4 View Staging

- **Light source**: **Upper left**. Every material uses 2–3 flat tones (areas at least `2 px` wide, zero dithering, zero single-pixel crumbs) with highlights on upper-left planes and shadows on lower-right/underside planes.
- **3/4 view facing viewer's right**:
  - **Head & face turned right**: Skull/hair volume sits heavily on the viewer's left while the face midline (nose bridge, mouth, chin) shifts right of center; the near green eye sits prominently mid-right while the far black eyepatch hugs the foreshortened right contour.
  - **Torso turned right**: Tie, tie clip, and belt buckle sit right of torso center (`x = 66..68`), giving a broad near chest pocket on the left and a foreshortened far chest contour on the right.
  - **Far shoulder & far arm partly behind torso**: Drawn behind the torso layer with the shoulder tucked behind the right chest edge and forearm bent forward-right in a compact tactical guard.
  - **Near leg in front**: Far leg is drawn first; near leg is drawn in front overlapping the far hip/thigh seam. Both combat boots angle toward the viewer's right and stand on the exact same ground line (`y = 102`, bottom 1 px ink at `y = 103`).
- **Height**: ~85 px tall (`y = 18..103` including halo and boot ink).

## 4. Colour Palette (23 Colours — Limit: 28)

| Material | Key | Hex | Role |
|---|---|---|---|
| **Ink** | `k` | `#000000` | 1 px external silhouette ring, inter-part seams, eye lash & pupil |
| **Ash-Blonde Hair** | `H` | `#eae3d6` | Lit crown, upper-left wave crests & bangs highlight |
| | `h` | `#cfc4b3` | Base ash-blonde midtone |
| | `m` | `#9c8f80` | Cool taupe hair shadow & soft hair seam |
| **Halo Ring** | `o` | `#cbc4b5` | Pale grey-beige lit outer ring |
| | `O` | `#8c8679` | Darker grey-beige inner edge & shaded arc |
| **Porcelain Skin** | `s` | `#faefe9` | Lit pale skin (face, bare arms, fingertips) |
| | `d` | `#dfc7bc` | Skin shadow (jaw, neck, arm undersides) |
| | `p` | `#e39b99` | Subtle mouth accent |
| **Green Eye** | `w` | `#ffffff` | Eye sclera / specular highlight (shared with blade bevel edge) |
| | `g` | `#3b9b53` | Emerald iris base |
| | `G` | `#83de8a` | Bright emerald lower-iris glow |
| **Tactical Vest** | `v` | `#4d5768` | Lit slate-black upper chest, collar & pouch flaps |
| | `u` | `#2b323f` | Base dark slate-black vest & pouches |
| | `V` | `#171b24` | Deep vest shadow, tie, pouch seams, eyepatch, arm band |
| **Cargo Trousers** | `c` | `#7a857e` | Lit olive-slate thigh, pocket flap & shin |
| | `C` | `#535e58` | Base muted olive-slate cargo fabric |
| | `D` | `#343c38` | Deep trouser shadow, knee crease & pocket underside |
| **Boots, Belt & Gloves** | `b` | `#595556` | Lit boot toe, laces, belt top, glove highlight |
| | `B` | `#312f32` | Base combat boots, belt, fingerless gloves, knife grip |
| | `L` | `#1d1b1e` | Chunky boot soles & deep leather shadow |
| **Brushed Steel** | `S` | `#c4cdd6` | Blade main bevel, tie clip, belt buckle |
| | `M` | `#798492` | Blade spine, crossguard, boot hardware |

## 5. Articulation & Mannequin Parity

- **Pose rig**: Part functions accept pose parameters (`body`, `head`, `head_tilt`, `hair`, `hips`, `near_arm` / `knife_hand`, `far_arm` / `free_hand`, `left_leg` / `left_ankle` / `left_foot`, `right_leg` / `right_ankle` / `right_foot`, `knife_angle`, `blink`). The upper portion of the back hair (`y <= 45`) is rigidly coupled to `head_map` so it tracks head motion without detaching, while lower wave tips accept optional `hair` sway.
- **Exact-silhouette grey mannequin**: Uses the identical `draw(pose, mannequin=True)` pipeline, pose rig, body, limbs, boots, knife, **and full hair mass** (back hair + crown + bangs + front strands) in neutral greys, omitting only the halo, outfit surface details, and face details beyond two 3/4 eye dots so its silhouette matches the character 1:1.
