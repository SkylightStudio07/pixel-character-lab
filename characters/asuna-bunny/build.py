"""Asuna (Bunny Girl) on the style-B base: the bunny-witch study (../bunny-witch/curves.py) with the same
ears, face glyph, torso/leg shapes and ring-outline rules; outfit and hair replaced.
Reference: refs/asuna-bunny/sprite.png."""
import math, sys
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[0] / 'asuna/claude'))
import dot
dot.SIZE = 128
PAL = {'k': '#000000', 'w': '#ffffff', 'g': '#c9d3e0', 'p': '#ff9a9a',
       'h': '#cdbda8', 'H': '#e9dfcf', 'J': '#a69584',            # hair: base, light, back
       's': '#ffd9cb', 'd': '#e8ad99', 'm': '#ff857d',            # skin, skin shade, mouth
       'a': '#3aa7d8', 'A': '#8fdcf2', 'q': '#2478ad',            # leotard / ribbon: base, light, dark
       't': '#4d464c', 'T': '#353036', 'u': '#6a6166',            # tights: base, dark, sheen
       'l': '#3d3842', 'e': '#6e5a48', 'n': '#2f4f8f', 'b': '#5f8fd0', 'B': '#a8d4f5', 'c': '#5fdcf2'}
ID = {k: k for k in PAL}
# layer names for the studio export, in draw order (back to front)
NAMES = ['헤일로', '뒷머리', '옆머리 (왼)', '옆머리 (오)', '어깨·가슴 피부', '타이츠', '발·힐', '레오타드', '팔 (왼)', '장갑 (왼)', '팔 (오)', '장갑 (오)', '칼라·나비넥타이',
         '얼굴', '정수리', '앞머리 짧은 가닥', '앞머리 가운데 가닥', '앞머리 긴 가닥', '옆머리 가닥 (눈 옆)', '리본', '눈썹', '토끼 귀', '머리띠']
SPLIT = {'얼굴': {'눈': ['l', 'n', 'b', 'B', 'w'], '볼터치': ['d'], '입': ['m']}}
EAR = [(63, 21), (64, 21), (64, 40), (60, 40), (60, 30), (61, 30), (61, 23.5)]
EAR_IN = [(62, 27), (63, 27), (63, 38), (61, 38), (61, 28), (62, 28)]
mirror = lambda path, axis=132: [(axis - x, y) for x, y in path][::-1]
lean = lambda path, k=0.16: [(x - (40 - y) * k, y) for x, y in path]      # ears tip outwards


def dots(sp, colour, pts):
    for p in pts: sp.cur[p] = sp.pal[colour]


def ring(cx, cy, rx, ry, a0=0, a1=360, n=40):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def draw():
    sp = dot.Sprite(PAL)
    with sp.part():                                          # halo: broken concentric rings, no ink
        for rx, ry, arcs in ((16, 6, ((20, 150), (172, 262), (284, 344))), (11, 4, ((200, 330), (0, 60), (95, 170))), (6, 2.2, ((150, 400),))):
            for a0, a1 in arcs: sp.line('c', ring(66, 22, rx, ry, a0, a1), clip=False)
    with sp.part(ink='k'):                                   # back hair: skull and a narrow fall behind the torso
        sp.fill('J', [(56, 46), (57, 41), (59, 38.8), (62, 37.6), (66, 37), (70, 37.6), (73, 38.8), (76, 41), (77, 46), (77.5, 60), (78, 72), (76, 80), (74, 76), (72, 82), (70, 77),
                      (68, 83), (66, 77), (64, 82), (62, 76), (60, 80), (56, 72), (55.5, 60)])
    with sp.part(ink='k'):                                   # long side locks: down to the floor, then lying along it
        sp.fill('h', [(56, 46), (60, 46), (60, 56), (57.5, 62), (55.5, 74), (54.5, 86), (54, 95), (52, 100), (46, 101.6), (40, 101.6), (37.5, 100.2), (42, 99.4), (46, 98.4),
                      (48.5, 95), (50, 88), (51, 76), (52.5, 64), (55, 54)])
        sp.shade('H', [(55.5, 56), (57, 56), (54, 76), (52.5, 90), (51.5, 90), (52.5, 74)])
        sp.shade('J', [(40, 100.6), (52, 100.6), (52, 102), (40, 102)])
        sp.fill('h', [(56, 76), (58, 78), (58.5, 88), (57.5, 96), (55, 101.6), (52.5, 101.6), (55, 95), (56, 86)])
        sp.fill('h', [(47, 94.5), (44.5, 97), (41.5, 96.6), (43.5, 98.6), (47, 98)])
    with sp.part(ink='k'):
        sp.fill('h', [(72, 46), (76, 46), (77.5, 54), (79.5, 64), (81, 76), (82, 88), (83.5, 95), (86, 98.4), (89, 99.4), (93, 100.4), (91, 101.6), (86, 101.6), (80, 100),
                      (78, 95), (77.5, 86), (76.5, 74), (74.5, 62), (72, 56)])
        sp.shade('H', [(77, 60), (78.5, 62), (80.5, 78), (81.5, 90), (80.5, 90), (79, 76)])
        sp.shade('J', [(80, 100.6), (92, 100.6), (92, 102), (80, 102)])
        sp.fill('h', [(76, 78), (74, 80), (73.5, 88), (74.5, 96), (77, 101.6), (79.5, 101.6), (77, 95), (76, 86)])
        sp.fill('h', [(85, 94.5), (87.5, 96.5), (90, 96), (88.5, 98.4), (85, 97.6)])
    with sp.part(ink='k'):                                   # bare shoulders and chest
        sp.fill('s', [(65, 54), (69, 54), (69, 56), (72, 56.5), (74, 57.5), (75, 59), (75, 63), (61, 63), (58, 60), (58.5, 58), (60, 57), (64, 56.2)])
        dots(sp, 'd', [(67, 59), (67, 60), (67, 61), (68, 61)])
    with sp.part(ink='k'):                                   # tights: two flat tones, no sheen
        sp.fill('t', [(63, 68), (65, 68), (66, 70), (67, 72), (68, 73), (68, 77), (67, 77), (67, 80), (66, 80), (66, 83), (65, 83), (65, 87), (64, 87), (64, 90), (63, 90), (63, 93),
                      (62, 93), (62, 94), (59, 94), (59, 93), (60, 93), (60, 85), (61, 85), (61, 73), (62, 73), (62, 69), (63, 69)])
        sp.shade('T', [(60, 84), (62, 83), (62, 84), (66, 84), (66, 95), (58, 95)])
        sp.fill('t', [(71, 69), (73, 69), (74, 70), (74, 72), (75, 72), (75, 75), (76, 75), (76, 80), (75, 80), (75, 83), (74, 83), (74, 95), (71, 95), (71, 92), (70, 92), (70, 86),
                      (71, 86), (71, 81), (70, 80), (70, 78), (69, 78), (69, 74), (70, 73), (71, 72)])
        sp.shade('T', [(71, 84), (72, 84), (72, 85), (76, 85), (76, 96), (69, 96), (69, 85), (71, 85)])
    with sp.part(ink='k', soft='T', over=('T',)):            # ankles and white heels
        sp.glyph(57, 94, ID, """
            ..TT.
            ..TT.
            ..TT.
            ..TT.
            .TTT.
            .TTT.
            .TTT.
            wwTww
            wwwww""")
        sp.glyph(71, 95, ID, """
            .TT...
            .TT...
            .TT...
            .TT...
            .TT...
            .TTT..
            w.wwww
            w.wwww""")
    with sp.part(ink='k', soft='d', over=('s', 'd')):        # strapless leotard: flat teal, shadow only under the bust and at the hip
        sp.fill('a', [(62, 61), (63, 60.3), (66, 60.3), (67.5, 62), (69, 60.3), (72, 60.3), (73.5, 61), (74, 63), (72.5, 64.6), (71, 65.2), (71, 66.2), (73, 67), (73, 69), (72, 71),
                      (70, 74), (68, 74), (66, 70), (65, 68), (64, 67.5), (65, 66.2), (65, 65.2), (63.5, 64.6), (62, 63)])
        dots(sp, 'q', [(63, 64), (64, 64), (65, 64), (66, 64), (67, 63), (67, 64), (68, 63), (69, 64), (70, 64), (71, 64), (72, 64), (65, 65), (66, 65), (69, 65), (70, 65),
                       (68, 72), (69, 72), (68, 73), (69, 73)])
    with sp.part(ink='k'):                                   # arm hanging (viewer's left), glove
        sp.fill('s', [(58, 58), (61, 59.5), (59.5, 66), (59, 70), (56, 70), (56, 66)])
    with sp.part(ink='k'):
        sp.fill('w', [(56, 69), (59, 69), (59, 73), (60, 75), (59, 77), (56, 77), (55, 75)])
        dots(sp, 'g', [(58, 75), (57, 76), (58, 76)])
    with sp.part(ink='k'):                                   # arm with the hand on the hip
        sp.fill('s', [(73, 58), (75, 57.5), (78, 61), (80, 65), (79, 67), (76.5, 66.5), (75.5, 63), (73.5, 61)])
    with sp.part(ink='k'):
        sp.fill('w', [(77, 65), (80, 66), (79.5, 69), (76, 72), (73, 72), (73, 69.5), (76, 68)])
        dots(sp, 'g', [(75, 71), (74, 71)])
    with sp.part(ink='k', soft='d', over=('s', 'd')):        # collar and bow tie, one part
        sp.glyph(63, 55, ID, """
            ..wwwww..
            .wwaqaww.
            ..aa.aa..""")
    with sp.part():                                          # face: the base glyph, far eye hidden by the fringe
        sp.fill('s', [(63, 44), (75, 44), (75, 52), (72, 55), (67, 55), (63, 52)])
        sp.glyph(62, 46, ID, """
            ............
            .......llll.
            .......lnnwl
            ........bBw.
            ........BB..
            ........dd..
            ............
            ......mm....""")
    SOFT = {'s': 'd', 'd': 'd', 'm': 'd', 'H': 'h', 'h': 'J', 'J': 'J', 'l': 'l', 'n': 'n', 'w': 'g'}   # lock edges: skin shade on the face, a quiet hair tone on hair
    with sp.part(ink='k', soft=SOFT):                        # crown above the headband
        sp.fill('h', [(57, 44), (57.5, 41), (59, 38.8), (62, 37.6), (66, 37), (70, 37.6), (73, 38.8), (75.5, 41), (76, 44)])
    with sp.part(ink='k', soft=SOFT):                        # fringe = three locks from a parting above the visible eye
        sp.fill('H', [(70.5, 41), (76, 42.5), (75.6, 43.8), (73, 43.4), (71.5, 42.8)])                       # short bang outside the parting
    with sp.part(ink='k', soft=SOFT):
        sp.fill('H', [(66.5, 41), (71.5, 41), (71, 43.5), (70, 46), (68.4, 48.6), (68, 46), (67.5, 44)])     # bang between the eyes
    with sp.part(ink='k', soft=SOFT):                        # long sweep over the far eye, down past the chin
        sp.fill('H', [(57, 43), (60, 41.6), (65, 41), (69, 41.2), (68.4, 45), (66.8, 49), (65, 52), (63, 54.5), (62, 57.5), (61, 60.5), (60, 60.5), (57.5, 56), (56, 50)])
        sp.shade('h', [(57, 46), (58.5, 46), (59.5, 54), (60.5, 59), (59.5, 59), (57.5, 54)])
        sp.line('h', [(64, 42), (62.5, 47), (62, 52)])
    with sp.part(ink='k', soft=SOFT):                        # side lock by the visible eye
        sp.fill('H', [(75, 43), (77, 43), (77.6, 50), (77, 57), (76, 61), (75, 61), (75.6, 55), (75.2, 49)])
    with sp.part(ink='k'):                                   # ribbon
        sp.glyph(77, 42, ID, """
            aa..
            aqaa
            .aaa
            .a.a
            .q.a
            ...q""")
    with sp.part():                                          # eyebrow over the hair, dark enough to read
        dots(sp, 'e', [(70, 45), (71, 45), (72, 45)])
    with sp.part(ink='k'):                                   # ears
        up = lambda path: [(x, y - 1) for x, y in path]
        sp.fill('w', up(lean(EAR))); sp.shade('p', up(lean(EAR_IN))); sp.fill('w', mirror(up(lean(EAR)))); sp.shade('p', mirror(up(lean(EAR_IN))))
    with sp.part():                                          # headband
        sp.line('w', [(56.5, 43.5), (59, 39.8, 73, 39.8, 76.5, 43.5)], clip=False)
    return sp.image()


if __name__ == '__main__':
    img = draw(); img.save(HERE / 'out/standing.png')
    bg = (146, 160, 211); BOX = (30, 14, 96, 108); Z = 6
    sys.path.insert(0, str(HERE.parents[0] / 'bunny-witch')); import curves
    tiles = []
    for im in (curves.draw(), img):
        f = Image.new('RGB', im.size, bg); f.paste(im, (0, 0), im); c = f.crop(BOX); tiles.append(c.resize((c.width * Z, c.height * Z), Image.NEAREST)); tiles.append(c)
    sheet = Image.new('RGB', (tiles[0].width * 2 + tiles[1].width + 24, tiles[0].height), 'white')
    sheet.paste(tiles[0], (0, 0)); sheet.paste(tiles[2], (tiles[0].width + 8, 0)); sheet.paste(tiles[3], (tiles[0].width * 2 + 16, 8))
    sheet.save(HERE / 'out/preview.png')
