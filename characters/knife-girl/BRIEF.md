# Task: a new style-B pixel character with a combat knife (drawn with code), plus a matching grey mannequin

The attached image (also at `refs/knife-girl/ref.jpg`) is an upper-body illustration of the character. Turn her into a full-body
128x128 game sprite in style B. The illustration only shows the head and torso; you design the rest so it fits.

## Look at these first
- `refs/style-b/bunny-witch-native.png` (128x128) and `refs/README.md` section "style-b": the measured rules of style B (1 px black
  outline around every part, inner black lines only between parts, 1-3 tones per material as flat areas, face size and eye glyph,
  proportions about 4.5 heads, about 84 px tall).
- `characters/bunny-swordsman/astra/build.py` and `astra-v2/build.py`: a finished character in this style that you drew earlier
  (structure, part functions, how the hair locks, the outfit and the weapon are built). Reuse its approach.
- `characters/asuna/claude/dot.py`: the drawing kit. Set `dot.SIZE = 128` before making a Sprite.

## Step 1: `characters/knife-girl/astra/DESIGN.md` before any code
- From the illustration: hair (ash-blonde, long, layered, side-swept bangs that cover one eye; strands to the shoulders and below),
  the eye that shows (green), the black eyepatch with its strap, the halo (a pale grey-beige ring shape behind/above the head), pale
  skin, the black sleeveless high-neck tactical vest with chest pockets, flaps and a black tie, the black band on the upper arm, bare
  shoulders and arms. Give each part a 2-3 tone colour ramp (hex) taken from the illustration.
- Your design for what is not shown, in the same spirit (black/charcoal tactical): e.g. dark cargo trousers or shorts with tights,
  a belt with a knife sheath, fingerless gloves, combat boots. Keep it simple enough to read at 1x.
- The weapon: a combat knife (short blade about 10-12 px, dark grip, small guard), held in one hand in a low ready stance.
- Form: about 4.5 heads, 84 px tall, feet on the same ground line as the bunny witch, 3/4 view facing the viewer's right, light from
  the upper left. MUST KEEP list: the points that make her recognisable at 1x (one visible green eye + eyepatch, the bangs over one
  eye, ash-blonde hair against the black vest, the halo, the arm band).

## Step 2: `characters/knife-girl/astra/build.py`
Writes `out/standing.png` (the character) and `out/mannequin.png`:
- standing: style B as above; at most 28 colours; shading is flat areas at least 2 px wide, no single-pixel crumbs, no dithering.
  Arms must read as limbs (upper arm, forearm, hand), both about the same length. Build it from part functions with pose parameters
  (shoulder/elbow/wrist, hip/knee/ankle, head offset, knife angle) so it can be animated later; keep the top of the back hair attached
  to the head part so it moves with it.
- mannequin: the SAME body, pose, proportions and knife, drawn as a plain grey figure: grey body, a plain grey short hair cap, no face
  details beyond two dark eye dots, no halo, no eyepatch, no outfit details except a darker grey for the vest and trousers. It will be
  used as a neutral stand-in for motion reference, so the silhouette and limbs must match the character exactly.
Draw with the kit only (shapes and small glyphs); do not load or copy pixels from any image.

## Check
From `G:/111/pixel-character-lab` (any Python 3 with Pillow if the venv does not run):

    .venv/Scripts/python.exe -X utf8 characters/knife-girl/preview.py astra

It writes `characters/knife-girl/astra/out/preview.png` (style reference | character | mannequin at 6x, plus 1x). LOOK at it every
round. Ask: is she recognisable as the illustration's character at 1x? Does every part read? Is the knife clearly a knife?
Does the mannequin have exactly the same silhouette? 3 to 6 rounds. Edit only files in `characters/knife-girl/astra/`.

## Report
Rounds, the MUST KEEP list, colours, what still looks wrong.
