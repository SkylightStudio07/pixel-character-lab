# Task: the bunny witch as a sword fighter (pixel art, drawn with code)

Redraw an existing pixel-art character with a new outfit and weapon, in the SAME style, at the SAME size.

## Look at these first
- `refs/style-b/bunny-witch.png` (and `bunny-witch-native.png`, the same image at its real 128x128 size): the character and the style.
- `refs/README.md`, section "style-b": measured rules of this style (1 px black outline on 100% of the silhouette, inner black lines only
  between parts, 1-2 tones per material, face 9x9 with 12x4 lashes and 6x2 pupils, proportions).
- `characters/bunny-witch/curves.py`: this exact character already redrawn with the drawing kit, part by part. Start from it.
- `characters/asuna/claude/dot.py`: the drawing kit (`Sprite`, `part(ink=..., soft=..., over=...)`, `fill`, `shade`, `line`, `glyph`).
  Set `dot.SIZE = 128` before making a Sprite.
Do not read anything under `characters/bunny-swordsman/` except this brief, `preview.py` and your own folder.

## What to change
Keep: who she is. Same face and eye glyph, same white-blue hair and its long back locks, same bunny ears, same body, same palette family,
same height (feet on the same ground line, about 84 px tall), same 3/4 view facing the viewer's right.
Change:
- No witch hat: the ears stand on her head (a headband or small hair ornament is fine). The hair top must still read as hair locks.
- No staff and no bell sleeves: a sword fighter's outfit. Your design, for example a short fitted jacket or light breastplate,
  gauntlets or gloves, a belt with a scabbard, short skirt or tassets over the tights, boots.
- A sword: held in one hand, in a ready idle (blade lowered or resting on the shoulder). It must read as a sword at 1x: blade, guard, grip.
- Arms must read as limbs (upper arm, forearm, hand), both about the same length.

## Rules
- Write `characters/bunny-swordsman/<your folder>/build.py`. Running it must write `<your folder>/out/standing.png` (128x128, transparent background).
- Draw with the kit in `dot.py` (copy helpers from curves.py as you like). Shapes and small glyphs only; do not load or copy pixels from any image.
- At most 24 colours. Black outlines come from the kit's part rings, as in curves.py.

## Check your work
From `G:/111/pixel-character-lab`:

    .venv/Scripts/python.exe -X utf8 characters/bunny-swordsman/preview.py <your folder>

(If that interpreter does not run in your sandbox, use any Python 3 with Pillow.) It writes `<your folder>/out/preview.png`:
the reference and yours side by side at 6x. LOOK at it after every change. Do at least 3 and at most 6 render-and-fix rounds.
Each round, ask: does it still look like the same girl? Does every part read at 1x? Is the sword clearly a sword?

## Report
Your file path, the number of render rounds, and what you think is still wrong.
