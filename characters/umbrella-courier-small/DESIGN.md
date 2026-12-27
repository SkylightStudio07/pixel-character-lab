# Umbrella Courier, small night style

The same girl as `characters/umbrella-courier`, drawn in house style 2, "small night" (see the pixel-action skill). Only the build changes; the
MUST KEEP list, the colours' meaning and the umbrella are hers. Nothing is taken from another character.

## What makes it this style
- 35 px from sole to crown, two and a half heads. Soft and round, not sharp.
- Head 15 rows. Face 8 px wide and 4 rows. Lash 3 px near with a 1 px drop at the back and 2 px far, pupils 1 px wide and 2 rows,
  1 px of white behind each pupil, so both look ahead. The skin pixel in front of the far pupil is shaded.
- Fringe: one dark wedge, a few strands one step darker, and a broken shine line across the crown. No dots or dither: at 35 px they read as dirt.
  A thin parting line behind; in front a lock that hangs over the far shoulder to the chest. So the hair frames the face on both sides, not only behind.
- Back hair hangs. Standing still it falls down the back; only speed and falling lift it. Four locks, dark plum outside to pink next to the body, each
  as wide in the middle as at the root and closing late, ending at different heights with the night visible between the tips. Locks that taper from
  the root to one common tip make a triangle. The outer side of a lock is one step lighter, so the strand moves with the lock.
- It never swings through between the legs (`drape` in `parts.py`).
- Bow: two loops seen from the side, tails short and wide, hanging with the hair. Thin tails looked like scratches in the hair.
- Coat in upright columns of value: light near sleeve with a lighter shoulder, mid blue front, one dark line for the opening, small white collar, short teal tie, one brass clasp.
- Legs 3 px wide: white tights, a 2 px brass strap, blue boots light enough to stand out from the night.
- Shades lean to violet and blue. No outline.
- Made for a dark, moonlit scene: a cool 1 px light on the upper front edge is added by the scene, not drawn into the sprite.

## MUST KEEP (from the big version)
- Long ash-rose hair, teal bow at the back of the head, teal in the eyes.
- Navy raincoat with a white collar, skirt with a teal hem, white tights, dark boots. Here coat and boots are a step lighter, because the night behind them is navy too.
- Closed white umbrella with a teal band and a brass handle.

## Poses of her own
- Standing: upright, the umbrella held like a cane.
- Running, crouching, dashing: the umbrella points ahead. Trailing behind the white legs it looked like a third leg.

## Quiet moves
Six moves for a game about walking through the night. Each has one drawing no other move has.

| Move | Idea | Its own drawing |
|---|---|---|
| walk | a stroll with the umbrella as a cane; the tip stays on one spot of the ground for four drawings | the cane swung ahead |
| guard | a shot comes in, the umbrella opens in its way, holds for a breath, and throws it back | the dome seen from the side, she leans into it |
| pogo | down on one head, off it on to the next | knees up, umbrella straight down |
| glide | a jump, the umbrella opens, she sinks from side to side | hanging from the open umbrella |
| swing | the handle catches a ring under a street lamp, she swings through under it, lets go and opens the umbrella | arm, umbrella and body in one line below the lamp |
| rest | she sits down under the umbrella, blinks, wiggles a foot; fireflies | sitting, the hair lying on the ground |

The open umbrella: 27 px wide, a dome with a lit right half, ribs one step darker than the panel, scalloped teal rim, brass shaft. `OPEN` is held up, `SHIELD` is the
same dome mirrored so that its top is lit when it points ahead, `HALF` is shown for one drawing while it opens or closes. `HOOK` is the closed umbrella
turned round, tip in the hand, with the handle drawn as a hook. The lamp belongs to the move (`lamp`), not to the background: that one scrolls at another speed.

## Left out at this size
- The five big skills of style 1 and the back view.
