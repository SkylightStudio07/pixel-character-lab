"""Asuna (Blue Archive) dot study in the Rabi-Ribi sprite format.

Fan study for method research. 64x64 cell, feet on y=51, centre x=32, no black,
coloured outlines, 2-3 tones per material. Pixels are authored here by hand
(grids and spans); no image model, no automatic conversion of the illustration.
"""
from pathlib import Path
import math, sys, textwrap
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REFS = HERE.parent.parent / 'refs'
C = 64
PAL = {
    'H': '#dcc9a8', 'h': '#f1e6cc', 'j': '#b99f85', 'J': '#8f7468',   # hair: base, light, shadow, deep
    's': '#fcece1', 'S': '#f0bcae', 'o': '#c68b6b',                   # skin: base, shadow, outline
    'w': '#ffffff', 'W': '#dcdcee', 'v': '#a9a8cb',                   # white cloth: base, shade, outline
    'k': '#4b4666', 'K': '#6c6690', 'd': '#322d49',                   # dark cloth: base, light, deep
    't': '#35b4d6', 'T': '#93e6f4', 'c': '#2379a3',                   # teal: base, light, dark
    'n': '#2b3f7a', 'e': '#2f7fd0', 'E': '#7fdcf5',                   # eye: lash, iris top, iris bottom
    'm': '#b3523f',                                                   # mouth
    'a': '#58d6f6', 'A': '#c4f6ff',                                   # halo
}
RGBA = {k: tuple(bytes.fromhex(v[1:])) + (255,) for k, v in PAL.items()}


def grid(img, x, y, rows):
    rows = textwrap.dedent(rows).strip('\n').splitlines()
    px = img.load()
    for j, row in enumerate(rows):
        row = row.strip(); assert len(row) == len(rows[0].strip()), (row, len(row))
        for i, ch in enumerate(row):
            if ch != '.':
                px[x + i, y + j] = RGBA[ch]


def layer():
    return Image.new('RGBA', (C, C))


def hair_back():
    im = layer(); px = im.load()
    spans = {}
    for y in range(22, 28): spans[y] = [(19, 45)]
    for y in range(28, 34): spans[y] = [(18, 46)]
    for y in range(34, 39): spans[y] = [(17, 47)]
    for y in range(39, 45): spans[y] = [(16, 48)]
    spans[45] = [(16, 30), (33, 48)]; spans[46] = [(17, 29), (34, 48)]
    spans[47] = [(17, 22), (24, 28), (35, 41), (43, 47)]
    spans[48] = [(18, 21), (24, 27), (36, 40), (44, 47)]
    spans[49] = [(19, 20), (25, 27), (37, 40), (45, 46)]
    spans[50] = [(19, 19), (26, 26), (38, 39), (46, 46)]; spans[51] = [(39, 39)]
    for y, row in spans.items():
        for x0, x1 in row:
            for x in range(x0, x1 + 1):
                ch = 'H'
                if x == x0 or x >= x1 - 1: ch = 'j'
                elif x == x0 + 1 and y < 45 and y % 5 != 0: ch = 'h'
                elif y > 36 and x in (21, 43): ch = 'j'
                elif 34 <= y <= 46 and 25 <= x <= 39: ch = 'j'      # cast shadow behind the body
                px[x, y] = RGBA[ch]
        if y >= 47:                                                # strand tips end dark
            for x0, x1 in row: px[x1, y] = RGBA['J'] if y >= 49 else RGBA['j']
    return im


def halo():
    im = layer()
    grid(im, 34, 1, '''
        ....aaaaaaa...
        ..aa........a.
        .a...AAAAA...a
        .a..A.....A..a
        .a...AAA.A...a
        ..a........aa.
        ...aaaaaaa....
    ''')
    return im


def build():
    L = {}
    L['halo'] = halo()
    L['hair_back'] = hair_back()
    b = L['body'] = layer()
    grid(b, 24, 33, '''
        .......sSs.......
        ....kkwtTtwkk....
        ..kKkkwtttwkkKk..
        ..kKkdwwtwwdkKk..
        ..osSkwwtwwksSo..
        ..vwwkwwwwwkwwv..
        ..vwW.kwwwk.wWv..
        ..vwWkkwwwkkwWv..
        ...vvkkwwwwkkvv..
        ...kkkkwwwwkkkd..
        ..ktttkwwwwktttd.
        ..vWwWwwwwwWwWwv.
        .....oSs.sSo.....
        .....vwW.wWv.....
        .....vwW.wWv.....
        .....vwW.wWv.....
        .....vwW.wWv.....
        .....vwW.wWv.....
        .....dkk.kkkd....
    ''')
    b = L['head'] = layer()
    grid(b, 20, 12, '''
        .........HHHHHHH.........
        ......HHHHHHHHHHHHH......
        ....HHHHhhhhhhHHHHHHH....
        ...HHHhhhhhhhhhhHHHHHj...
        ..HHHhhhHHHHHHHhhHHHHHj..
        .HHHHHHHHHHHHHHHHHHHHHjj.
        .HHHHHHHHHHHHHHHHHHHHHjj.
        HHHHHHHHHHHHHHHHHHHHHHHjj
        HHHHHHHHHHHHHHHHHHHHHHHjj
        HHHHHHHjHHHHHHjHHHHHHHHjj
        HHHHHHjHHHHHHHjHHHHHjHHjj
        HHHHHjjHHHjHHHjHHHHjjHHjj
        HHHHHjsjHHjHHHjssjHjHHHjj
        HHHHjossjjsjHjssssjoHHHjj
        HHHHjossssssjssssssoHHHjj
        HHHHjosssssssssssssoHHHjj
        HHHHjosssssssssssssoHHHjj
        HHHHjosssssssssssssoHHHjj
        HHHHjoSSsssssssssSSoHHjj.
        .HHHHjoSsssssssssSojHHjj.
        .HHHHHjoosssssssoojHHjj..
        ..HHHHHj.ooooooo.jHHHj...
    ''')
    b = L['face'] = layer()
    grid(b, 26, 26, '''
        ..nnn....nnn.
        .wnee...wnee.
        ..eEE....eEE.
        ..EEE....EEE.
        .............
        .....mmm.....
    ''')
    b = L['headdress'] = layer()
    grid(b, 23, 10, '''
        ...vwwv.vwwwv.vwwv.
        .vwwwwwwwwwwwwwwwv.
        vwwWwwwWwwwWwwwWwwv
        vwWvwwWvwwWvwwWvwwv
        .ctttttttttttttttc.
    ''')
    b = L['ribbon'] = layer()
    grid(b, 44, 16, '''
        tt..
        tTt.
        .tt.
        .tc.
        ..t.
        ..tt
        ...c
    ''')
    return L


ORDER = ['halo', 'hair_back', 'body', 'head', 'face', 'headdress', 'ribbon']


def compose(L):
    out = layer()
    for name in ORDER: out.alpha_composite(L[name])
    return out


def main():
    rev = sys.argv[1] if len(sys.argv) > 1 else 'wip'
    out = HERE / 'out'; out.mkdir(exist_ok=True)
    sprite = compose(build())
    sprite.save(out / f'standing-{rev}.png')
    colours = {p for p in sprite.getdata() if p[3]}
    print('bbox', sprite.getbbox(), 'colours', len(colours))
    # review sheet: ours and the Rabi-Ribi standing frame, same scale, light and dark ground
    erina = Image.open(REFS / 'rabi-ribi' / 'sheets' / 'erina.png').convert('RGBA').crop((0, 0, C, C))
    S = 8
    sheet = Image.new('RGBA', (C * S * 2 + C * 4, C * S * 2), '#46596c')
    for row, bg in enumerate(('#46596c', '#e9e2d3')):
        for col, im in enumerate((sprite, erina)):
            tile = Image.new('RGBA', (C, C), bg); tile.alpha_composite(im)
            sheet.alpha_composite(tile.resize((C * S, C * S), Image.Resampling.NEAREST), (col * C * S, row * C * S))
        for k, im in enumerate((sprite, erina)):   # 1.5x-of-native feel: show at 2x and 1x
            tile = Image.new('RGBA', (C, C), bg); tile.alpha_composite(im)
            sheet.alpha_composite(tile.resize((C * 2, C * 2), Image.Resampling.NEAREST), (C * S * 2 + k * C * 2, row * C * S))
            sheet.alpha_composite(tile, (C * S * 2 + k * C * 2 + 32, row * C * S + C * 2 + 16))
    sheet.convert('RGB').save(out / f'review-{rev}.png')


if __name__ == '__main__':
    main()
