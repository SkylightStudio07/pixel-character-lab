# Umbrella Courier

Original character. She replaces knife-girl as the long-hair example of the pixel-action skill.

## MUST KEEP
- Very long ash-rose hair down to the thighs: five separate back locks with different lengths, two locks framing the face.
- Teal bow at the back of the head. Narrow deep-teal eyes.
- Short navy raincoat top with a white collar, navy skirt with a teal hem.
- White tights, dark ankle boots.
- Closed white umbrella used like a sword, tied with a teal band, brass handle.

## Colour (14)
hair 3 (light, base, shade), skin 3, navy 3, white 2, teal 2, brass 1. Effects: white, teal, dark teal.

## Shape
- Pale hair / dark coat / pale legs / dark boots: values alternate from top to bottom.
- The hair is the biggest moving shape. Tips are single points, never a comb.
- Three head drawings (level, up, down) plus closed eyes. No mouth. Small face: 4 rows, pupils 1 px wide.
- The face is turned the way she moves: round cheek at the back, near eye whole, far eye a sliver at the front edge without any white.
  Lash of 3 px that drops 1 px at the back, never a straight bar. The fringe is swept forward in two dark steps.

## Skills (moves.py)

Theme: the umbrella and rain. Every skill has one drawing nobody else in the set has, and a quiet beat before the loud one.

| Clip | Idea | Its own drawing | Quiet beat | Loud beat |
|---|---|---|---|---|
| `flurry` | six thrusts at changing heights, then one long lance | after-images of the umbrella fanned out | coil before the last thrust | lance of light through three rings |
| `whirl` | three turns rising off the ground, then one flat turn at knee height | back view, one ribbon climbing round the body | low wind-up, umbrella behind her | the flat turn with a landing ring |
| `boomerang` | opens the umbrella, throws it as a saw, catches it | open umbrella, spinning disc | she rests it on her shoulder at the end, a full disc behind her head | the disc shreds in place |
| `blink` | draws, vanishes, stands on the other side; the cuts come late | empty screen with one line | she stands still with the line behind her | five crossing cuts, then rain |
| `dive` | leaps, floats under the umbrella, folds into a ball, drops | parasol glide, curled ball | the glide | pillar of light, water crown |

New parts: `HEAD_BACK`, `TORSO_BACK`, `OPEN` (open umbrella from the side), the disc and the curled ball are drawn in code.
