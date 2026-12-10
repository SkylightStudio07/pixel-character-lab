"""Asuna, style B (refs/style-b/bunny-witch.png): 128x128, ~5 heads, 1px black outline per part, flat fills with one shade each."""
import sys
from pathlib import Path
from PIL import Image
import dot
dot.SIZE = 128
from dot import Sprite
from build2 import PAL as BASE, circle

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PAL = dict(BASE, k='#000000')
HAIR = ('hb', 'hl', 'hs', 'hd')
WHITE = ('w', 'wm', 'ws')
M = lambda path: [tuple(128 - v if i % 2 == 0 else v for i, v in enumerate(pt)) for pt in path]     # mirror about x=64


def ellipse(cx, cy, rx, ry):
    return [tuple(cx + (v - cx) if i % 2 == 0 else cy + (v - cy) * ry / rx for i, v in enumerate(pt)) for pt in circle(cx, cy, rx)]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def lock(s, path, shadow=None, light=None, base='hb'):
    with s.part(ink='k', soft='hd', over=HAIR):
        s.fill(base, path)
        if shadow: s.shade('hs' if base == 'hb' else 'hd', shadow)
        if light: s.shade('hl', light)


def halo(s):
    with s.part(ink='tk'):
        s.fill('ha', ellipse(70, 23, 10.4, 3.8)); s.erase(ellipse(70, 23, 7.6, 1.9))
        s.shade('hA', rect(60, 19, 70, 22))


def hair_back(s):
    lock(s, [(57, 48), (71, 48), (73, 70, 73, 86, 71, 98), (68, 91), (66, 100), (64, 92), (62, 100), (60, 91), (57, 98), (55, 86, 55, 70, 57, 48)], base='hs')
    L = [(56, 38), (50, 42, 47, 52, 47, 64), (47, 76, 45, 88, 39, 97), (46, 99.6, 52, 94, 54, 84), (56, 74, 56, 60, 58, 48)]
    Ls = [(56, 50), (55, 62, 54.6, 76, 52.6, 85), (50.6, 92.6, 46, 97.6, 39, 97), (46, 99.6, 52, 94, 54, 84), (56, 74, 56, 60, 58, 48)]
    Ll = [(53.6, 43), (50.4, 48, 48.8, 55, 48.8, 63), (50, 55, 51.4, 49, 54.4, 44.4)]
    lock(s, L, Ls, Ll); lock(s, M(L), M(Ls))
    lock(s, [(49, 70), (46, 78, 42, 84, 37, 86.4), (43, 89, 48.6, 85, 51, 78)], light=[(48.6, 73), (46.4, 79, 43.4, 83.4, 40, 85.6), (44.6, 83.6, 47.4, 79.6, 49.4, 74.6)])
    lock(s, M([(49, 72), (46, 80, 42.6, 85, 38.6, 87.4), (44, 89.4, 48.6, 86, 51, 79)]))


def legs(s):
    lean = lambda p: [tuple(v - max(0.0, pt[i + 1] - 78) / 26 * 3.0 if i % 2 == 0 else v for i, v in enumerate(pt)) for pt in p]   # feet apart: an A stance
    for mir in (False, True):
        T = (lambda p: M(lean(p))) if mir else (lambda p: lean(p))
        with s.part(ink='k'):                                # thigh, garter, thigh-high
            s.fill('w', T([(57.6, 77), (63.6, 77), (63.4, 86, 63, 94, 62.6, 100), (59.6, 100), (59, 94, 57.6, 86, 57.6, 77)]))
            s.shade('s', T(rect(56, 77, 65, 82.4))); s.shade('ss', T(rect(56, 77, 65, 79)))
            s.shade('k', T(rect(56, 82.4, 65, 83.4))); s.shade('tl', T(rect(60, 82.4, 61, 83.4)))
            s.shade('wm', T([(57.6, 83.4), (59.4, 83.4), (60.6, 100), (59.6, 100)]))
            s.shade('wm', T(rect(59.4, 90, 63.4, 91)))
        with s.part(ink='k'):                                # heel
            s.fill('dd', T([(59, 99.6), (63, 99.6), (64.6, 102.4), (64.6, 104), (58, 104), (58, 101.4)]))
            s.shade('dl', T(rect(60, 100.4, 62.4, 101.4)))


def dress(s):
    with s.part(ink='k'):                                    # short pleated skirt
        s.fill('dd', [(60, 66), (68, 66), (73, 69, 76, 73, 77, 77), (74, 78.8), (71, 77.4), (68, 79), (64, 77.4), (60, 79), (57, 77.4), (54, 78.8), (51, 77), (52, 73, 55, 69, 60, 66)])
        for a, b in ((60, 53.4), (62, 57.4), (66, 69.4), (68.4, 73.6)):
            s.shade('db', [(a, 67), (a + 1.6, 67), (b + 2.6, 74), (b, 74)])
        s.shade('t', rect(50, 74, 78, 75.4)); s.shade('tl', rect(60, 74, 68, 75.4))
        s.shade('w', rect(50, 76, 78, 80))
        for x in (54, 58, 62, 66, 70, 74):
            s.shade('tk', rect(x, 74, x + 1, 75.4)); s.shade('ws', rect(x, 76, x + 1, 80))
    with s.part(ink='k'):                                    # small frilled apron
        s.fill('w', [(61, 66.6), (67, 66.6), (69.8, 71.6), (68.8, 73.4), (59.2, 73.4), (58.2, 71.6)])
        s.shade('wm', rect(58, 72.2, 70, 73.4))
        for x in (60, 63, 66): s.shade('ws', rect(x, 72.2, x + 1, 73.4))
        s.shade('wm', [(63.6, 67), (64.4, 67), (64.4, 71), (63.6, 71)])
    with s.part(ink='k'):                                    # jacket: bust, pinched waist
        s.fill('db', [(57, 53.6), (71, 53.6), (72.6, 57, 72.4, 61, 69.6, 63.6), (68.4, 65, 68.2, 66, 68.2, 67.4), (59.8, 67.4), (59.8, 66, 59.6, 65, 58.4, 63.6), (55.6, 61, 55.4, 57, 57, 53.6)])
        s.shade('s', rect(61.6, 53.6, 66.4, 56.4))
        s.shade('w', [(58.4, 56.4), (69.6, 56.4), (70.8, 59, 70, 62, 68, 63), (60, 63), (58, 62, 57.2, 59, 58.4, 56.4)])
        s.shade('wm', [(57.6, 60.4), (70.4, 60.4), (68, 63), (60, 63)])
        s.shade('ws', rect(63.6, 57.4, 64.4, 61)); s.shade('ws', [(60, 62), (68, 62), (68, 63), (60, 63)])
        s.shade('dk', [(59, 63), (69, 63), (68.4, 64.6), (59.6, 64.6)])                         # shadow under the bust
        s.shade('dk', rect(59, 66.4, 69, 67.4))
        s.glyph(61, 54, {'t': 't', 'a': 'tl', 'k': 'tk'}, """
            tat.tat
            .ttktt.
            ..t.t..
        """, clip=False)
    for mir in (False, True):                                # arms: puff sleeve, skin, long glove; same lengths
        T = (lambda p: M(p)) if mir else (lambda p: p)
        with s.part(ink='k'):
            s.fill('w', T([(52.8, 63.4), (56, 63.4), (55.4, 72), (55.2, 75.4), (52.2, 75.4), (51.6, 72)]))
            s.shade('ws', T(rect(51, 63.4, 57, 64.6))); s.shade('wm', T([(52.8, 64.6), (53.8, 64.6), (53.2, 75.4), (52.2, 75.4)]))
        with s.part(ink='k'):
            s.fill('db', T([(53.6, 54.6), (57.4, 54.6), (56.4, 62), (53, 62)]))
            s.fill('db', T(circle(55.6, 56, 2.9)))
            s.shade('dl', T(rect(54, 53.6, 56.4, 54.8))); s.shade('dd', T(rect(52, 59, 58, 62)))
            s.fill('s', T(rect(53.2, 62, 56.2, 63.4)))


def head(s):
    with s.part(ink='k'):                                    # neck + choker
        s.fill('ss', rect(62, 49, 66, 54)); s.shade('t', rect(62, 52, 66, 53))
    with s.part(ink='sk'):
        s.fill('s', [(57.6, 40), (70.4, 40), (71, 44, 70.6, 47.6, 68, 50), (66, 51.6, 62, 51.6, 60, 50), (57.4, 47.6, 57, 44, 57.6, 40)])
        s.shade('ss', rect(57, 40, 71, 42))
        s.glyph(58, 43, {'l': 'la', 'd': 'id', 'i': 'i', 'a': 'il', 'w': 'w', 'h': 'w', 'p': 'bl', 'm': 'mo'}, """
            .lll....lll.
            llll....llll
            .wdh....wdh.
            .wia....wia.
            pp........pp
            ......m.....
        """)
    lock(s, [(55, 46), (54, 38, 58, 32.6, 64, 32.4), (70, 32.2, 74, 38, 73, 46), (71.6, 44), (70.4, 41.4), (69, 43.8), (67, 40.6), (64.6, 44.6), (62.4, 40.8), (60, 44.8),
             (58.6, 41.6), (57, 45), (56.4, 49)],
         light=[(57, 38.6), (58.6, 35.4, 61.4, 34, 64, 34), (66.6, 34, 69, 35, 70.6, 37.6), (68, 36.4, 66, 36.2, 64, 36.4), (61.4, 36.6, 59, 37.6, 57.4, 40)])
    Lk = [(55.4, 43), (57.8, 43), (58.4, 50, 58, 56, 56.6, 61), (55, 56, 54.6, 50, 55.4, 43)]
    lock(s, Lk, light=rect(55.8, 44, 56.8, 52)); lock(s, M(Lk))
    with s.part(ink='k'):                                    # headdress frill
        s.fill('w', [(56, 37), (57.4, 32.4, 61, 29.6, 64, 29.6), (67, 29.6, 70.6, 32.4, 72, 37), (70, 36.4), (68.6, 33.8, 66, 32.8, 64, 32.8), (62, 32.8, 59.4, 33.8, 58, 36.4)])
        for x in (58.6, 61.6, 66.4, 69.4): s.shade('wm', rect(x, 31, x + 1, 33))
    with s.part(ink='tk'):
        s.fill('t', [(57.4, 38), (58.6, 35.4, 61.4, 33.8, 64, 33.8), (66.6, 33.8, 69.4, 35.4, 70.6, 38), (69.4, 37.6), (68.4, 35.8, 66, 35, 64, 35), (62, 35, 59.6, 35.8, 58.6, 37.6)])
    with s.part(ink='k'):                                    # side ribbon
        s.fill('t', [(72, 34), (76, 32), (78, 35), (75, 36.6), (78.4, 46), (76, 47), (73, 38.4)])
        s.shade('tl', [(73.4, 34), (75.6, 33), (76.6, 34.6), (74.6, 35.6)])


def standing():
    s = Sprite(PAL)
    halo(s); hair_back(s); legs(s); dress(s); head(s)
    return s.image()


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else 'wip'
    out = HERE / 'out_b'; out.mkdir(exist_ok=True)
    img = standing(); img.save(out / f'standing-{tag}.png'); img.save(out / 'standing.png')
    ref = Image.open(ROOT / 'refs/style-b/bunny-witch-native.png').convert('RGBA')
    S = 5; pv = Image.new('RGBA', (128 * S * 2 + 280, 128 * S), (138, 159, 211, 255))
    tile = Image.new('RGBA', (128, 128), (138, 159, 211, 255)); tile.alpha_composite(img)
    pv.paste(tile.resize((128 * S, 128 * S), Image.Resampling.NEAREST), (0, 0)); pv.paste(ref.resize((128 * S, 128 * S), Image.Resampling.NEAREST), (128 * S, 0))
    pv.paste(tile, (128 * S * 2 + 8, 20)); pv.paste(ref, (128 * S * 2 + 144, 20))
    dark = Image.new('RGBA', (128, 128), (26, 20, 32, 255)); dark.alpha_composite(img); pv.paste(dark, (128 * S * 2 + 8, 170))
    pv.save(out / f'preview-{tag}.png')
    print(img.getbbox(), len({p for p in img.getdata() if p[3]}))


if __name__ == '__main__':
    main()
