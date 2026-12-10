"""Coat girl (refs/coat-girl/reference.png) in style B: 128x128, ~5 heads, black 1px outline per part, flat fills.
Priorities from the user: the eyes, the half-lidded eye shape, the shoulders (coat draped over them)."""
import sys
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'characters/asuna/claude'))
import dot
dot.SIZE = 128
from dot import Sprite

PAL = {
    'k': '#000000',
    'B': '#b9d3ee', 'Bs': '#8fb0dd', 'Bl': '#e6f1fc', 'I': '#2f5fe0', 'Id': '#1f3fa8',      # hair, inner colour
    's': '#ffe1cf', 'ss': '#f2b9a0', 'sk': '#b9705c', 'bl': '#f7a3a6', 'mo': '#8c3d45',
    'w': '#ffffff', 'wm': '#d9dbe6', 'ws': '#a9adc0',
    'c': '#2b2833', 'cd': '#16131c', 'cl': '#55516a',                                        # coat
    'p': '#15121b', 'pl': '#3a3648',                                                         # glossy trousers
    'la': '#0d0b12', 'id': '#1d3a78', 'b': '#3f7fe0', 'a': '#8fc4f7',
}
M = lambda path: [tuple(128 - v if i % 2 == 0 else v for i, v in enumerate(pt)) for pt in path]
rect = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def both(fn):
    fn(lambda p: p); fn(M)


def coat_back(s):
    def side(T):
        with s.part(ink='k'):                                # empty sleeve hanging outside the body
            s.fill('c', T([(42, 55), (46, 50), (47, 62), (46.6, 82), (46.4, 94), (40, 94), (39.6, 74), (40.4, 62)]))
            s.shade('cd', T([(44.6, 56), (47, 54), (46.6, 82), (46.4, 94), (44.6, 94)]))
            s.shade('cl', T(rect(39, 90, 47, 91)))
            s.line('cl', T([(41.5, 62.5), (41.5, 88.5)]))
        with s.part(ink='k'):                                # front panel falling from the shoulder to below the knee
            s.fill('c', T([(46, 50), (56, 47.6), (55.4, 60), (53, 76), (52.4, 104), (45, 104), (44.4, 76), (44.6, 58)]))
            s.shade('cd', T([(50.4, 60), (55.4, 60), (53, 76), (52.4, 104), (50, 104)]))
            s.line('cl', T([(47.5, 62.5), (46.5, 102.5)]))
    both(side)


def legs(s):
    def leg(T):
        with s.part(ink='k'):                                # high-waist trousers: narrow waist, full hip, long leg
            s.fill('p', T([(57.4, 70), (64, 70), (64, 86), (63.4, 98, 62.8, 108, 62.4, 116), (57.6, 116), (56.8, 106, 53.8, 96, 53, 85), (52.8, 79, 55, 74, 57.4, 70)]))
            s.shade('w', T([(55, 80), (56.2, 80), (57.6, 96), (56.8, 96)]))                  # gloss streaks
            s.shade('w', T([(58, 100), (58.8, 100), (59.2, 111), (58.6, 111)]))
            s.shade('pl', T([(61, 74), (62, 74), (61.6, 104), (60.8, 104)]))
            s.shade('wm', T(rect(60, 71.4, 61, 72.4)))
        with s.part(ink='k'):
            s.fill('p', T([(57, 115.4), (62.6, 115.4), (63, 118.4), (54.6, 118.4), (54.6, 116.8)]))
            s.shade('pl', T(rect(56, 116.2, 59, 117.2)))
    both(leg)


def torso(s):
    with s.part(ink='k'):                                    # arms crossed under the bust
        s.fill('s', [(52, 65), (76, 65), (77.4, 68), (76, 71), (52, 71), (50.6, 68)])
        s.shade('ss', rect(50, 69.6, 78, 71))
        s.line('sk', [(61.5, 66.5), (66.5, 70.5)])
    with s.part(ink='k'):                                    # sleeveless white top, harness strap, centre seam
        s.fill('w', [(52.6, 49), (75.4, 49), (78, 54, 79, 60, 76.6, 64), (74.6, 67.4, 70, 68.4, 64, 68.4), (58, 68.4, 53.4, 67.4, 51.4, 64), (49, 60, 50, 54, 52.6, 49)])
        s.shade('s', [(50, 49), (57, 49), (54, 55), (50, 58)]); s.shade('s', M([(50, 49), (57, 49), (54, 55), (50, 58)]))     # bare shoulders
        s.shade('wm', [(50.6, 61.6), (77.4, 61.6), (76.6, 64), (74.6, 67.4, 70, 68.4, 64, 68.4), (58, 68.4, 53.4, 67.4, 51.4, 64)])
        s.shade('ws', [(53, 66), (75, 66), (72, 68.4), (56, 68.4)])
        s.line('ws', [(64.5, 54.5), (64.5, 67.5)])
        s.line('ws', [(56.5, 63.5), (60.5, 65.5)]); s.line('ws', [(71.5, 63.5), (67.5, 65.5)])
        s.shade('k', rect(52, 52, 76, 53.4)); s.shade('wm', rect(63, 52, 66, 53.4))


def collar(s):
    def side(T):
        with s.part(ink='k'):                                # squared coat shoulder + wide lapel resting on it
            s.fill('c', T([(43.4, 53.4), (47, 49.6), (54, 47.2), (55.8, 49.4), (54.2, 57.4), (51, 54.4), (47.6, 56)]))
            s.shade('cl', T([(47.2, 49.8), (54, 47.6), (54.4, 48.8), (47.4, 51)]))                                           # light along the shoulder line
            s.shade('cd', T([(51, 54.4), (54.2, 57.4), (55, 53.6), (53, 51.6)]))
    both(side)


def head(s):
    HAIR = [(54.4, 37), (54.4, 29.6, 58.4, 23.4, 64, 23.4), (69.6, 23.4, 73.6, 29.6, 73.6, 37)]
    with s.part(ink='k'):                                    # bob, back layer; the inner colour shows only as slivers beside the neck
        s.fill('B', HAIR + [(74, 41, 73.6, 44, 72, 46.4), (70.6, 44), (69.6, 46), (58.4, 46), (57.4, 44), (56, 46.4), (54.4, 44, 54, 41, 54.4, 37)])
        s.shade('I', rect(56.4, 41, 71.6, 47)); s.shade('Id', rect(58.6, 41, 69.4, 47))
    with s.part(ink='k'):                                    # turtleneck over the nape
        s.fill('w', rect(60.4, 42.4, 67.6, 50.4))
        s.shade('wm', rect(60, 46.4, 68, 47.4)); s.shade('wm', rect(60.4, 42.4, 61.6, 50.4)); s.shade('ws', rect(60, 42.4, 68, 43.4))
    with s.part(ink='k'):                                    # face: wide at the eyes, narrow chin
        s.fill('s', [(57, 29), (71, 29), (71.4, 35, 70.8, 39, 68.4, 41.6), (66.6, 43.8, 61.4, 43.8, 59.6, 41.6), (57.2, 39, 56.6, 35, 57, 29)])
        s.shade('ss', rect(56, 29, 72, 33))
    with s.part(ink='k', soft='Bs', over=('s', 'ss')):       # fringe ends above the eyes; one tuft falls between them; side locks frame the cheeks
        s.fill('B', HAIR + [(74, 40, 73.6, 42.6, 72.6, 45), (71.6, 41), (71.2, 36), (70.4, 32.6), (69, 34), (67.6, 31.8), (66.2, 33.6), (65.2, 31.6), (64, 36.4), (62.8, 31.6), (61.8, 33.6),
                            (60.4, 31.8), (59, 34), (57.6, 32.6), (56.8, 36), (56.4, 41), (55.4, 45), (54.4, 42.6, 54, 40, 54.4, 37)])
        s.shade('Bl', [(57, 29), (58.6, 26.2, 61, 25, 64, 25), (67, 25, 69.4, 26.2, 71, 29), (68.6, 27.6, 66.4, 27.2, 64, 27.2), (61.6, 27.2, 59.4, 27.6, 57, 29)])
        SL = [(54.4, 37), (56, 36), (56.4, 41), (55.4, 45), (54.4, 42.6, 54, 40, 54.4, 37)]
        s.shade('Bs', SL); s.shade('Bs', M(SL))
        for x0, x1 in ((61.5, 60.8), (66.5, 67.2), (58.5, 57.6), (69.5, 70.4)):
            s.line('Bs', [(x0, 27.5), (x1, 31.5)])
    with s.part():                                           # eyes go on last so nothing covers them
        # half-lidded: a heavy lid two rows thick that droops at the outer corner, the iris cut off by it, both pupils on the same side
        s.glyph(58, 35, {'l': 'la', 'd': 'id', 'b': 'b', 'a': 'a', 'w': 'w', 'p': 'bl', 'm': 'mo'}, """
            .llll...llll.
            lllll...lllll
            lwdbw...wdbwl
            ..aa.....aa..
            pp.........pp
            ......m......
            .....m.m.....
        """)


def standing():
    s = Sprite(PAL)
    coat_back(s); legs(s); torso(s); collar(s); head(s)
    return s.image()


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else 'wip'
    out = HERE / 'out'; out.mkdir(exist_ok=True)
    img = standing(); img.save(out / f'standing-{tag}.png'); img.save(out / 'standing.png')
    S = 6; bg = (176, 176, 180, 255)
    ref = Image.open(ROOT / 'refs/coat-girl/reference.png').convert('RGBA'); ref = ref.resize((round(ref.width * 128 * S / ref.height), 128 * S))
    pv = Image.new('RGBA', (128 * S + ref.width + 150, 128 * S), bg)
    tile = Image.new('RGBA', (128, 128), bg); tile.alpha_composite(img)
    pv.paste(tile.resize((128 * S, 128 * S), Image.Resampling.NEAREST), (0, 0)); pv.paste(ref, (128 * S, 0)); pv.paste(tile, (128 * S + ref.width + 10, 20))
    pv.save(out / f'preview-{tag}.png')
    tile.crop((40, 16, 88, 60)).resize((48 * 14, 44 * 14), Image.Resampling.NEAREST).save(out / f'face-{tag}.png')
    print(img.getbbox(), len({p for p in img.getdata() if p[3]}))


if __name__ == '__main__':
    main()
