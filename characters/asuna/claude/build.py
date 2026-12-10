"""Asuna (Blue Archive) dot study, v4+: chibi dot conventions measured from refs/ba-dot.

Method: every part is a flat FILL grid typed by hand; its outline is not typed but
generated as a 1px ring in that part's own dark tone, then parts are stacked back to
front. No image model, no conversion of the illustration.
"""
from pathlib import Path
import math, sys, textwrap
from PIL import Image

HERE = Path(__file__).resolve().parent
REFS = HERE.parent.parent.parent / 'refs'
C = 64
PAL = {
    'H': '#c9b596', 'h': '#ecdfc4', 'j': '#9c836f', 'J': '#4d3a36',   # hair: base, light, shadow, line
    's': '#ffe9dc', 'S': '#f6bfa8', 'o': '#b9785c', 'b': '#ff9fae',   # skin: base, shadow, line, blush
    'w': '#ffffff', 'W': '#d7d9ee', 'v': '#8f8fb8',                   # white cloth
    'k': '#3b3654', 'K': '#5d5880', 'x': '#231d30',                   # dark cloth, ink
    't': '#2fb3d9', 'T': '#8ee6f5', 'c': '#1c6f99',                   # teal
    'n': '#24408a', 'e': '#3f9be0', 'E': '#9eeaff',                   # eye
    'm': '#c2523f',
    'a': '#4fd2f7', 'A': '#a9f0ff',                                   # halo
}
RGBA = {k: tuple(bytes.fromhex(v[1:])) + (255,) for k, v in PAL.items()}


def layer():
    return Image.new('RGBA', (C, C))


def grid(img, x, y, rows):
    rows = [r.strip() for r in textwrap.dedent(rows).strip('\n').splitlines()]
    px = img.load()
    for j, row in enumerate(rows):
        assert len(row) == len(rows[0]), (j, row, len(row), len(rows[0]))
        for i, ch in enumerate(row):
            if ch != '.': px[x + i, y + j] = RGBA[ch]
    return img


def outlined(img, key):
    """Add a 1px ring in colour `key` around the layer's own pixels."""
    src = img.load(); out = img.copy(); dst = out.load()
    for y in range(C):
        for x in range(C):
            if src[x, y][3]: continue
            if any(0 <= x + dx < C and 0 <= y + dy < C and src[x + dx, y + dy][3]
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                dst[x, y] = RGBA[key]
    return out


def spans(img, table, shade):
    px = img.load()
    for y, row in table.items():
        for x0, x1 in row:
            for x in range(x0, x1 + 1): px[x, y] = RGBA[shade(x, y, x0, x1)]
    return img


def halo():
    im = layer(); px = im.load(); cx, cy = 42.0, 10.0
    for y in range(C):
        for x in range(C):
            d = math.hypot(x - cx, y - cy); ang = math.degrees(math.atan2(y - cy, x - cx)) % 360
            if 6.6 <= d <= 8.4 and not (200 <= ang <= 235 or 20 <= ang <= 40): px[x, y] = RGBA['a']
            elif 3.4 <= d <= 4.9 and not (80 <= ang <= 130 or 280 <= ang <= 310): px[x, y] = RGBA['A']
            elif d <= 1.2: px[x, y] = RGBA['a']
    return im


def hair_back():
    t = {}
    for y in range(22, 27): t[y] = [(21, 43)]
    for y in range(27, 33): t[y] = [(20, 44)]
    for y in range(33, 38): t[y] = [(19, 45)]
    for y in range(38, 43): t[y] = [(18, 46)]
    t[43] = [(17, 47)]; t[44] = [(16, 30), (34, 48)]; t[45] = [(15, 28), (36, 49)]
    t[46] = [(14, 20), (23, 27), (37, 41), (44, 50)]; t[47] = [(13, 18), (24, 26), (38, 40), (46, 51)]
    t[48] = [(13, 15), (25, 25), (39, 39), (49, 51)]

    def shade(x, y, x0, x1):
        if 34 <= y <= 45 and 25 <= x <= 39: return 'j'          # shadow behind the body
        if x >= x1 - 1 and y < 46: return 'j'
        if y >= 36 and x in (22, 41): return 'J'                # strand lines
        if y >= 40 and x in (20, 21, 42, 43, 44): return 'j'
        if 30 <= y <= 42 and x == x0 + 1: return 'h'
        return 'H'
    return outlined(spans(layer(), t, shade), 'J')


def build():
    L = {}
    L['halo'] = halo()
    L['hair_back'] = hair_back()
    L['body'] = outlined(grid(layer(), 24, 34, """
        .....kkwtwkk.....
        ...kKkwwtwwkk....
        ...kKkwwtwwk.....
        ...sskwwwwwk.....
        ...wwkwwwwwk.....
        ...wW.kwwwk......
        ...wWkkwwwkk.....
        ...kkkkwwwkkkk...
        ..kkkkkwwwkkkkk..
        ..tttttwwwttttt..
        ..wWwWwwwwwWwWw..
        .....sss.sss.....
        .....www.www.....
        .....wwW.wwW.....
        .....wwW..wwW....
        .....wwW..wwW....
        .....kkk..kkkk...
    """), 'x')
    L['arm_up'] = outlined(grid(layer(), 36, 29, """
        ....ww.
        ...wwww
        ...wwwW
        ..wwW..
        .wwW...
        kKW....
        kk.....
    """), 'x')
    L['skin'] = outlined(grid(layer(), 25, 24, """
        sssssssssssssss
        sssssssssssssss
        sssssssssssssss
        sssssssssssssss
        sssssssssssssss
        sssssssssssssss
        SsssssssssssssS
        .SSsssssssssSS.
        ...SSsssssSS...
    """), 'o')
    L['hair_front'] = outlined(grid(layer(), 20, 15, """
        .......HHHHHHHHHHH.......
        .....HHHHHHHHHHHHHHj.....
        ....HHhhhhhhhHHHHHHHj....
        ...HHhhhhhhhhhhHHHHHjj...
        ..HHHhhHHHHHHhhhHHHHjjj..
        .HHHHHHHHHJHHHHHHHHHHjjj.
        .HHHHHHHJHHHHHHHJHHHHHjj.
        .HHHHjHHJHHHHjHHJHHHjHjj.
        .HHHHjHJHHHHHjHHHJHHjHjj.
        .HHHHj.HHHHH.jHHH.HHjHjj.
        .HHHH...HHH...HH...HHHjj.
        .HHHH....H.....H....HHjj.
        .HHHH...............HHHj.
        .HHHH...............HHHj.
        .HHHj...............HHjj.
        .HHHj...............jHHj.
        ..HHj...............jHj..
        ..HH.................Hj..
    """), 'J')
    L['face'] = grid(layer(), 25, 26, """
        .xxxxx...xxxxx.
        .xnnnw...wnnnx.
        .xneEw...wneEx.
        ..eEE.....eEE..
        bb...........bb
        .......mm......
    """)
    L['headdress'] = outlined(grid(layer(), 24, 11, """
        ..ww...www...ww..
        .wwwwwwwwwwwwwww.
        wwWwwwWwwwWwwwWww
        ttttttttttttttttt
    """), 'x')
    L['ribbon'] = outlined(grid(layer(), 43, 16, """
        tt.
        tTt
        .tt
        .tT
        ..t
    """), 'c')
    return L


ORDER = ['halo', 'hair_back', 'body', 'arm_up', 'skin', 'hair_front', 'face', 'headdress', 'ribbon']


def compose(L):
    out = layer()
    for name in ORDER: out.alpha_composite(L[name])
    return out


def review(sprite, path):
    """Ours beside same-size references, 8x, on the reference sheet's own background."""
    bg = (190, 226, 251, 255)
    col = Image.open(REFS / 'ba-dot' / 'collection-native.png').convert('RGBA')
    refs = [col.crop((346, 487, 410, 551)), col.crop((278, 428, 342, 492))]      # two neighbours from the sheet
    erina = Image.open(REFS / 'rabi-ribi' / 'sheets' / 'erina.png').convert('RGBA').crop((0, 0, C, C))
    tiles = [sprite, *refs, erina]; S = 6
    sheet = Image.new('RGBA', (C * S * len(tiles), C * S + C * 2), bg)
    for i, im in enumerate(tiles):
        t = Image.new('RGBA', (C, C), bg); t.alpha_composite(im)
        sheet.alpha_composite(t.resize((C * S, C * S), Image.Resampling.NEAREST), (i * C * S, 0))
        sheet.alpha_composite(t.resize((C * 2, C * 2), Image.Resampling.NEAREST), (i * C * S + C * 2, C * S))
    sheet.convert('RGB').save(path)


def main():
    rev = sys.argv[1] if len(sys.argv) > 1 else 'wip'
    out = HERE / 'out'; out.mkdir(exist_ok=True)
    sprite = compose(build())
    sprite.save(out / f'standing-{rev}.png')
    print('bbox', sprite.getbbox(), 'colours', len({p for p in sprite.getdata() if p[3]}))
    review(sprite, out / f'review-{rev}.png')


if __name__ == '__main__':
    main()
