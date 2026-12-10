"""Pose module template. Copy this, keep the two function names and signatures.

kit.poly(key, path)      -> {(x, y): colour}  filled polygon. path = list of (x, y) vertices (floats allowed); a pixel is
                            filled when its centre (x + 0.5, y + 0.5) is inside. So [(60, 58), (63, 58), (63, 62), (60, 62)]
                            fills x 60..62, y 58..61.
kit.glyph(x, y, rows)    -> {(x, y): colour}  typed pixels. rows = list of equal-length strings; each character is a palette
                            key, '.' is empty. The top-left character lands on (x, y).
kit.layer(name, pixels, ink=True) -> one layer. ink=True adds the automatic 1 px black outline; use ink=False for the flash.
kit.P                    -> palette: key -> '#rrggbb'. To set single pixels: {(x, y): kit.P['g']}.
Merge pixel dicts with {**a, **b} (later ones win).

Palette keys you may use:
  s skin   d skin shade   w white   g light grey (white's shade)   t tights   T tights dark
  D rifle dark   M rifle mid grey   y flash orange   Y flash yellow
kit.GUN is a ready-made rifle, pointing right, 25 px long and 7 px tall, as glyph rows; kit.FLASH[0] and kit.FLASH[1] are
a big and a small muzzle flash as glyph rows. You may use them or draw your own.

Layers are drawn in list order: later layers cover earlier ones (and their outlines cut into what is underneath).
They are all drawn in front of the torso and behind the head and fringe.
"""


def shoulder_layers(kit, flash=None):
    out = [
        kit.layer('rear arm', kit.poly('s', [(58, 58), (61, 58), (61, 64), (58, 64)])),      # placeholder: replace
        kit.layer('rifle', kit.glyph(64, 60, kit.GUN)),
        kit.layer('rear glove', kit.poly('w', [(58, 64), (61, 64), (61, 67), (58, 67)])),
        kit.layer('front arm', kit.poly('s', [(73, 58), (76, 58), (76, 64), (73, 64)])),
        kit.layer('front glove', kit.poly('w', [(73, 64), (76, 64), (76, 67), (73, 67)])),
    ]
    if flash is not None:
        out.append(kit.layer('flash', kit.glyph(90, 60, kit.FLASH[flash]), ink=False))
    return out


def braced_legs(kit):
    legs = {**kit.poly('t', [(61, 68), (67, 68), (67, 94), (61, 94)]), **kit.poly('t', [(70, 68), (75, 68), (75, 94), (70, 94)])}   # placeholder: replace
    shoes = {**kit.poly('w', [(59, 99), (67, 99), (67, 102), (59, 102)]), **kit.poly('w', [(70, 99), (78, 99), (78, 102), (70, 102)])}
    return legs, shoes
