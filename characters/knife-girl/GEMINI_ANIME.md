# Task: make the knife girl read as an ANIME sprite (head, face, hair)

The user says your current sprite does not look anime. Keep the outfit, knife, halo and pose; change the head, face and hair.
You cannot run commands; the harness renders after each turn and sends you the results (same as before).

## Why it does not read as anime
- The head is too small: about 14 px tall, so the body is ~6 heads. Style B is about 4.5 heads: head (hair top to chin) 18-20 px.
- The eye is a 2-3 px green dot. Style-B eyes are a glyph about 5-6 px wide x 5-6 px tall: a dark upper lash bar wider than the eye
  with a small outer flick, a big iris in 2-3 tones (dark top, mid, light bottom), a 1-2 px white highlight, a thin lower line.
- The face is long and narrow. Anime: wide forehead under the bangs, eyes low on the face (about the middle of the head height),
  small 1-2 px mouth, 1-2 px blush under the eye, small rounded chin, no nose or a 1 px nose.
- The hair is a flat mass. Anime: a bright sheen band (a light arc of 1-2 px across the crown), locks with pointed tips, dark
  shadow under the bangs and between locks.

## Templates (read these; copy their approach and proportions, not their colours)
- `characters/bunny-swordsman/sol-v2/build.py`: `head()` and its face glyph, `hair_*` parts (crown + separate locks, sheen, shadows).
- `refs/style-b/bunny-witch-native.png` and `refs/README.md` section "style-b" (face 9x9 with 12x4 lashes and 6x2 pupils).
- `characters/knife-girl/gemini/out/preview.png` shows the bunny witch next to yours at 6x: compare the head size and the eyes.

## Do (in build.py; update DESIGN.md briefly)
1. Head 18-20 px tall (hair top to chin), face about 11-12 px wide, body unchanged so she becomes ~4.5 heads (she may grow to
   about 88 px tall, or shorten the legs slightly; feet stay on the ground line).
2. Her one visible eye as a full style-B eye glyph in green (#2f6b3f / #3f8a52 / #7fc08a, highlight white), turned to the right;
   the eyepatch covers the other eye at the same size, with its strap crossing the hair.
3. Bangs: side-swept, covering the patched eye, pointed tips, a dark band under them on the forehead; a sheen arc on the crown;
   long layered locks with pointed ends falling over the shoulders and back. Keep ash-blonde (#efe6da / #d6cab8 / #a89b88).
4. Blush and a small mouth. Halo stays a thin ring above the bigger head.
5. Mannequin: same bigger head and hair mass in greys.
Style B rules as before (1 px black outlines per part, 2-3 tone flat areas, no crumbs, 28 colours or fewer).
