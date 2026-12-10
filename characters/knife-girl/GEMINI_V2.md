# Task: redo the knife-girl sprite: 3/4 view, richer and clean, using the render-pass underlay for ideas

Your folder is `characters/knife-girl/gemini/` (your DESIGN.md and build.py from before). You cannot run commands in this setup:
after each of your turns the harness runs your build.py and the checks for you and sends you the results in the next message.
So in every turn: look at the images it names (open them), then edit build.py (and DESIGN.md). Do not try to run anything.

What the user saw in your first version: recognisable (halo, hair, eyepatch, green eye, vest, arm band, knife), but almost frontal
instead of a 3/4 view facing right, flat shading (vest and trousers nearly one colour), the halo reads as a flat disc, and the
mannequin has no hair mass so its silhouette differs.

`characters/knife-girl/gemini/underlay.png` is your sprite after an image-model render pass: it has good ideas (vest pouches and
MOLLE straps so it reads as a tactical vest, cargo trouser folds and pockets, laced boots, hair strands and waves, knife shading),
but it is noisy, its face is blurred, and its hair drifts toward orange. Take the ideas, not the pixels.

## Do
1. Update DESIGN.md: MUST KEEP (ash-blonde hair, side-swept bangs over one eye, black eyepatch with strap, one green eye, pale grey
   ring halo, black high-neck sleeveless vest with tie, arm band, bare arms, knife), TAKE FROM THE UNDERLAY (which ideas, where),
   the light (upper left) and the 3/4 view.
2. Rewrite build.py:
   - 3/4 view facing the viewer's right: the face turned right, the far shoulder and far arm partly behind the torso, the near leg in
     front, feet on the same ground line, about 84 px tall.
   - Style B: 1 px black outline around every part, inner lines only where parts meet; 2-3 tones per material as flat areas at least
     2 px wide; no single-pixel crumbs, no dithering; 28 colours or fewer.
   - Halo: a thin ring (2-3 px band, pale grey-beige with a darker inner edge), seen in perspective as an ellipse above/behind the head.
   - Face: readable at 1x: the green eye with a dark pupil and a highlight, the eyepatch with its strap over the other eye.
   - Keep part functions with pose parameters so it can be animated; the top of the back hair belongs to the head part.
   - Mannequin: the same body, pose and knife in greys, WITH the same hair mass (grey) and no face details beyond eye dots, no halo.
     Its silhouette must match the character's.

## Checks the harness runs after each turn (you only read their results)
- `characters/knife-girl/gemini/out/preview.png`: style reference | your character | your mannequin at 6x, plus 1x.
- `characters/knife-girl/gemini/out/check.png`: underlay | your character | orphan pixels in red; plus printed IoU / colours / orphans.
Aim: orphans 150 or fewer, 28 colours or fewer.
