"""Style-B reference redrawn from shape parts (polygons/curves + a few small glyphs) with the ring-outline kit.
Unlike build.py (a pixel-for-pixel copy), nothing here is read from the reference image: ink comes only from
the 1px ring each part gets. score() reports how close that gets to the reference."""
import sys
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[0] / 'asuna/claude')); sys.path.insert(0, str(HERE))
import dot
from build import PAL
dot.SIZE = 128
ID = {k: k for k in PAL}


def dots(sp, colour, pts):
    for p in pts: sp.cur[p] = sp.pal[colour]


def mirror(path, axis=132):
    return [tuple(axis - v if i % 2 == 0 else v for i, v in enumerate(seg)) for seg in path][::-1] if all(len(s) == 2 for s in path) else None


EAR = [(63, 21), (64, 21), (64, 39), (60, 39), (60, 30), (61, 30), (61, 23.5)]
EAR_IN = [(62, 27), (63, 27), (63, 39), (61, 39), (61, 28), (62, 28)]


def draw():
    sp = dot.Sprite(PAL)
    with sp.part(ink='k'):                                   # hat's blue fold
        sp.fill('b', [(81, 33), (84, 33), (85, 34), (86, 36), (86, 39), (85, 41), (83, 43), (82, 44), (80, 45), (78, 45), (77, 43), (74, 40), (75, 38), (77, 36), (79, 34)])
    with sp.part(ink='k'):                                   # back lock, right
        sp.fill('h', [(72, 42), (75, 42), (78, 45), (79, 48), (80, 51), (82, 56), (84, 60), (86, 65), (87, 69), (87, 77), (86, 81), (85, 84), (83, 88), (82, 90), (80, 91),
                      (77, 91), (76, 90), (75, 89), (75, 88), (78, 88), (78, 87), (79, 85), (79, 83), (80, 82), (80, 77), (82, 75), (79, 66), (78, 63), (77, 59), (76, 56), (75, 53), (72, 48)])
        dots(sp, 'h', [(76, 85), (75, 86), (75, 87), (76, 87)])
    with sp.part(ink='k', soft='h', over=('h',)):            # fringe and side locks
        sp.fill('H', [(57, 48), (60, 46), (66, 44.5), (71, 43), (73, 43), (74, 44), (75, 48), (75, 51), (74, 51), (74, 58), (73, 58), (73, 56), (63, 56), (62, 57), (62, 60), (61, 60),
                      (61, 58), (60, 57), (60, 52), (59, 52), (58, 50), (57, 50)])
    with sp.part(ink='k', soft='i', over=('H', 'h', 'b')):   # hat brim
        sp.fill('w', [(45, 40), (46, 39), (47, 38), (48, 37), (50, 36), (53, 36), (55, 37), (59, 38), (73, 38), (73, 36), (75, 35), (77, 34), (80, 33), (80.5, 33), (74.5, 40),
                      (71, 41), (70.5, 43), (56.5, 48), (54, 48), (45, 42)])
    with sp.part(ink='k'):                                   # ears, hat point, bent tip
        sp.fill('w', EAR); sp.shade('p', EAR_IN)
        sp.fill('w', mirror(EAR)); sp.shade('p', mirror(EAR_IN))
        sp.fill('w', [(65, 24), (66, 24), (67, 25.5), (67, 41), (65, 41)])
        sp.fill('w', [(50, 25), (52, 25), (54, 27), (55, 27), (55, 25), (56, 24), (59, 22), (61, 22), (60, 24), (60, 26), (58, 26), (56, 29), (53, 29)])
    with sp.part(ink='k'):                                   # back lock, left
        sp.fill('h', [(52, 48), (54, 48), (57, 49), (57, 50), (56, 51), (56, 54), (55, 54), (55, 57), (54, 58), (54, 60), (53, 61), (53, 82), (54, 83), (55, 85), (56, 87), (57, 88),
                      (59, 88), (59, 89), (58, 90), (57, 91), (54, 91), (52, 90), (51, 89), (50, 88), (49, 86), (49, 73), (48, 72), (48, 58), (49, 57), (50, 56), (51, 54), (51, 49)])
        dots(sp, 'h', [(57, 85), (57, 86), (57, 87), (58, 87)])
    with sp.part(ink='k'):                                   # brown top and near upper arm
        sp.fill('t', [(63, 56), (71, 56), (72, 57), (73, 59), (73, 60), (72, 60), (72, 61), (65, 61), (63, 63), (61, 65), (58, 65), (58, 60), (59, 59), (62, 57)])
    with sp.part(ink='k'):                                   # tights
        sp.fill('t', [(63, 68), (65, 68), (66, 70), (67, 72), (68, 73), (68, 77), (67, 77), (67, 80), (66, 80), (66, 83), (65, 83), (65, 87), (64, 87), (64, 90), (63, 90), (63, 93),
                      (62, 93), (62, 94), (59, 94), (59, 93), (60, 93), (60, 85), (61, 85), (61, 73), (62, 73), (62, 69), (63, 69)])
        sp.shade('T', [(60, 84), (62, 83), (62, 84), (66, 84), (66, 95), (58, 95)])
        sp.fill('t', [(71, 69), (73, 69), (74, 70), (74, 72), (75, 72), (75, 75), (76, 75), (76, 80), (75, 80), (75, 83), (74, 83), (74, 95), (71, 95), (71, 92), (70, 92), (70, 86),
                      (71, 86), (71, 81), (70, 80), (70, 78), (69, 78), (69, 74), (70, 73), (71, 72)])
        sp.shade('T', [(71, 84), (72, 84), (72, 85), (76, 85), (76, 96), (69, 96), (69, 85), (71, 85)])
    with sp.part(ink='k', soft='T', over=('T',)):            # boots
        sp.glyph(57, 94, ID, '''
            .wwww
            .wwww
            ..TT.
            ..TT.
            .TTT.
            .TTT.
            .TTT.
            wTTTw
            wwwww''')
        sp.glyph(71, 95, ID, '''
            wwww..
            wwww..
            .TT...
            .TT...
            wTT...
            wwTT..
            w.wwww
            w.wwww''')
    with sp.part(ink='k', soft='t', over=('t',)):            # white suit
        sp.fill('w', [(64, 59), (66, 59), (67, 61), (69, 61), (70, 59), (71, 59), (72, 60), (72, 63), (71, 64), (71, 66), (73, 67), (73, 69), (72, 71), (70, 74), (68, 74), (66, 70),
                      (65, 68), (64, 67.5), (65, 66), (65, 64), (64, 63), (64, 61), (63, 61), (63, 60)])
        sp.shade('i', [(67, 62), (69, 62), (69, 63), (71, 63), (71, 64), (69, 64), (69, 63), (67, 63), (67, 64), (64, 64), (64, 63), (67, 63)])
        sp.shade('i', [(67, 72), (71, 72), (70, 74), (68, 74)]); sp.shade('i', [(69, 66), (70, 66), (70, 68), (69, 68)])
        sp.fill('w', [(64, 54), (65, 54), (65, 55), (69, 55), (69, 56), (68, 56), (68, 57), (66, 57), (66, 56), (64, 56)])   # collar
    with sp.part(ink='k'):                                   # far arm
        dots(sp, 't', [(73, 61), (73, 62), (72, 63), (73, 63), (72, 64), (73, 64), (73, 65)])
    with sp.part(ink='k'):                                   # sleeve lining
        sp.fill('g', [(62, 62), (63, 62), (64, 64), (64, 67), (62, 68), (59, 68), (59, 65), (60, 64), (61, 63)])
        dots(sp, 'g', [(58, 68)])
    with sp.part(ink='k'):                                   # far hand
        sp.fill('t', [(80, 70), (82, 70), (83, 71), (86, 72), (87, 73), (87, 74), (81, 74), (81, 75), (80, 75), (80, 73), (79, 73), (79, 71)])
    with sp.part(ink='k', soft='t', over=('t',)):            # bell sleeves
        sp.fill('w', [(58, 60), (58, 67.5), (56, 71), (54, 75), (54, 78), (53, 78), (52, 71), (51, 67), (50, 66.5), (50, 62), (55, 62), (55, 61), (57, 61), (57, 60)])
    with sp.part(ink='k', soft='t', over=('t',)):
        sp.fill('w', [(74, 63), (75, 63), (81, 69), (81, 70), (79, 70.5), (79, 74), (78, 74), (78, 78), (77, 78), (77, 73), (76, 73), (76, 70), (75, 70), (75, 68), (74, 68)])
    with sp.part():                                          # face: fixed glyph
        sp.glyph(62, 46, ID, '''
            .....s..s...
            l..sss..ss.l
            .lllss.ssll.
            lllllsssllll
            .lgbbsssbgl.
            .swBBsssBw..
            .ssssssddd..
            .sssspppdd..
            .k.ssppddk..
            .k.....kkk..''')
        sp.glyph(58, 37, ID, '''
            ..B....
            .kbB...
            kbkbBBk
            kbbkkk.
            .kk....''')
        sp.glyph(67, 37, ID, '''
            ....B..
            ...Bbk.
            kBBbkbk
            .kkkbbk
            ....kk.''')
        dots(sp, 'k', [(74, y) for y in range(53, 59)])
    with sp.part(ink='k'):                                   # staff
        sp.line('S', [(46.5, 58.5), (46.5, 72.5), (47.5, 73.5), (47.5, 86.5), (48.5, 87.5), (48.5, 96.5)], clip=False)
        dots(sp, 'S', [(45, 57), (45, 58)])
        dots(sp, 'c', [(49, 94), (50, 95), (50, 96), (48, 97), (50, 97), (48, 98), (49, 98), (48, 99), (48, 100)])
        sp.glyph(37, 45, ID, '''
            ........c........
            ........c........
            .......c.c.......
            .....cc...cc.....
            ....cC..c..Cc....
            ....c.CcccC.c....
            ...c..ccccc..c...
            .cc..cccCccc..cc.
            ...c..ccccc..c...
            ....c.CcccC.c....
            ....cC..c..Cc....
            .....cc.c.cc.....''')
    with sp.part(ink='k'):                                   # glove on the staff
        sp.fill('t', [(45, 60), (48, 60), (49, 61), (50, 62), (50, 64), (49, 65), (45, 65), (44, 64), (44, 61)])
        dots(sp, 'T', [(46, 62), (46, 63), (47, 63), (46, 64), (47, 64)])
    return sp.image()


def score(img):
    ref = Image.open(HERE.parents[1] / 'refs/style-b/bunny-witch-native.png').convert('RGB'); bg = ref.getpixel((0, 0))
    union = same = ink_r = ink_m = ink_both = sil_r = sil_both = 0
    diff = Image.new('RGB', (128, 128), 'white')
    for y in range(104):
        for x in range(128):
            r = ref.getpixel((x, y)); m = img.getpixel((x, y)); ron, mon = r != bg, m[3] > 0
            if not (ron or mon): continue
            union += 1; ok = ron and mon and m[:3] == r; same += ok
            rk, mk = ron and r == (0, 0, 0), mon and m[:3] == (0, 0, 0)
            ink_r += rk; ink_m += mk; ink_both += rk and mk; sil_r += ron; sil_both += ron and mon
            diff.putpixel((x, y), (225, 225, 225) if ok else (230, 40, 40) if ron and mon else (40, 90, 230) if ron else (240, 160, 0))
    print(f'same colour {same}/{union} = {same / union:.1%} | silhouette overlap {sil_both}/{sil_r} | ink: ref {ink_r}, mine {ink_m}, shared {ink_both}')
    return ref, diff


if __name__ == '__main__':
    out = HERE / 'out'; out.mkdir(exist_ok=True)
    img = draw(); img.save(out / 'curves.png'); ref, diff = score(img)
    bgc = ref.getpixel((0, 0)); flat = Image.new('RGB', img.size, bgc); flat.paste(img, (0, 0), img)
    BOX = (30, 14, 96, 108); Z = 6; views = [ref, flat, diff]
    w = (BOX[2] - BOX[0]) * Z
    sheet = Image.new('RGB', (w * 3 + 16, (BOX[3] - BOX[1]) * Z), 'white')
    for n, v in enumerate(views):
        c = v.crop(BOX); sheet.paste(c.resize((c.width * Z, c.height * Z), Image.NEAREST), (n * (w + 8), 0))
    sheet.save(out / 'curves-preview.png')
