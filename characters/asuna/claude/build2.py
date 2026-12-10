"""Asuna standing, second attempt (Claude). Curves for masses, strokes for strand lines, glyphs for eyes."""
import sys
from pathlib import Path
from PIL import Image
from dot import Sprite, zoom_pair

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PAL = {
    'hk': '#4f3f45', 'hd': '#75605a', 'hs': '#94796f', 'hb': '#b59f86', 'hl': '#cdb99c', 'hg': '#ecdcba',
    'sk': '#a8644f', 'ss': '#eaa588', 's': '#ffdcc4', 'sl': '#fff1de', 'bl': '#f79aa2', 'mo': '#b0505c',
    'dk': '#17131f', 'dd': '#27222f', 'db': '#3d3649', 'dl': '#5d5568',
    'w': '#fffaf0', 'wm': '#dcd3da', 'ws': '#a79fb4',
    'tk': '#1f5368', 't': '#2a93ad', 'tl': '#62d2dc',
    'ha': '#3cc4e2', 'hA': '#98ecf2',
    'la': '#1c1622', 'id': '#25466a', 'i': '#2b8fc0', 'il': '#7fe0e8',
}


HAIR = ('hb', 'hl', 'hg', 'hs', 'hd')


def lock(s, path, light=None, shadow=None, base='hb'):
    """One hair lock = one part: own ring (strong on the silhouette, quiet over other hair), own light and shadow."""
    with s.part(ink='hk', soft='hd', over=HAIR):
        s.fill(base, path)
        if shadow: s.shade('hs', shadow)
        if light: s.shade('hl', light)


def sh(path, dx, dy=0):
    """Shift a path."""
    return [tuple(v + (dx if i % 2 == 0 else dy) for i, v in enumerate(pt)) for pt in path]


def head(s):
    with s.part(ink='sk'):                                   # face: short and wide, cheeks at eye level
        s.fill('s', [(25, 22), (24.8, 26, 25.6, 29.4, 29, 31.4), (31.5, 32.9, 36, 32.9, 38.4, 31.2), (41.2, 29, 41.4, 26, 41, 22)])
        s.shade('ss', [(31, 22), (38, 22), (37, 25), (35, 23.6), (33, 25)])
    # hair in front of the face, part by part
    lock(s, [(21.5, 27), (19, 21, 21, 16, 27, 14.2), (33, 12.6, 41, 15, 43.5, 21), (44, 23, 44, 25, 43.5, 27),
             (40.5, 24.5), (36, 23.5), (32, 21), (28, 23.5), (23.5, 24.5)],                                   # cap
         light=[(22, 21.5), (23.5, 17.6, 27.5, 16, 31.5, 15.8), (35.5, 15.7, 38.5, 17, 40, 19.4), (36.5, 18, 33.5, 17.8, 31.5, 17.9), (27.5, 18.1, 25, 19.6, 23.2, 22.6)],
         shadow=[(39.5, 15), (44.5, 20.5), (44.5, 28), (41, 25), (41, 22), (38.5, 17.5)])
    lock(s, [(22.6, 22), (21, 27, 21.4, 32, 23.6, 36.6), (24.8, 33, 24.6, 29, 24.8, 25)],                       # far side lock
         shadow=[(23.4, 30), (24.8, 30), (24.4, 34), (23.6, 36.6)])
    lock(s, [(41.4, 22), (43.4, 27, 43, 32, 40.8, 37), (39.8, 33, 40.2, 29, 40.2, 25)],                         # near side lock
         shadow=[(41.6, 26), (43.4, 27), (43, 32), (40.8, 37), (41.4, 31)])
    lock(s, [(30.4, 19.4), (29, 23.5, 27, 25.5, 24.8, 27.8), (23.4, 25, 23.2, 22.5, 24, 20)],                 # fringe, outer far
         light=[(25, 20.6), (27, 20.4), (26, 23), (24.6, 24.4)])
    lock(s, sh([(36.4, 19.6), (38, 23, 39.4, 25.4, 41.2, 27.8), (41.8, 25, 41.8, 22.5, 41, 20)], 0.8),                   # fringe, outer near
         shadow=[(38.6, 22.5), (41.6, 23), (41.6, 26), (41.2, 27.8)])
    lock(s, sh([(32.2, 19), (31.2, 23, 30.6, 25, 29.6, 27.6), (28.4, 25, 27.4, 23, 26.8, 20)], 2),                     # fringe, inner far
         light=[(28, 20.4), (30.6, 20), (29.8, 23), (28.6, 23.4)])
    lock(s, sh([(32, 19), (33.4, 22, 34.6, 24, 35.8, 27), (36.6, 24.5, 37.2, 22.5, 37.2, 20)], 2.6),                     # fringe, inner near
         shadow=[(35, 22), (37.2, 21.5), (36.6, 24.5), (35.8, 27)])
    with s.part():                                           # eyes: thick dark lash, white on both sides of the iris
        s.glyph(25, 25, {'l': 'la', 'd': 'id', 'i': 'i', 'a': 'il', 'w': 'w', 'h': 'w', 'p': 'bl', 'm': 'mo'}, """
            ..lllll...llll..
            lllllll...lllll.
            .lwwdhd...wdhd..
            .lwwdid...wdid..
            ..wwiai...wiai..
            .pp....mm...pp..
        """)


def circle(cx, cy, r):
    k = 0.5523 * r
    return [(cx + r, cy), (cx + r, cy + k, cx + k, cy + r, cx, cy + r), (cx - k, cy + r, cx - r, cy + k, cx - r, cy),
            (cx - r, cy - k, cx - k, cy - r, cx, cy - r), (cx + k, cy - r, cx + r, cy - k, cx + r, cy)]


def halo(s):
    with s.part(dy=2):
        s.fill('ha', circle(42.5, 10, 8.6))
        s.erase(circle(42.5, 10, 6.4)); 
        s.fill('hA', circle(42.5, 10, 6.4)); s.erase(circle(42.5, 10, 5.2))
        s.fill('ha', circle(42.5, 10, 4.2)); s.erase(circle(42.5, 10, 2.6))
        s.fill('hA', circle(42.5, 10, 1.4))


def hair_back(s):
    lock(s, [(25, 26), (39, 26), (40.5, 36, 40.5, 41, 39.6, 45), (38.4, 47.6), (37, 45), (35, 48.4), (33, 45.4),
             (31, 48.4), (29, 45.4), (27.4, 47.6), (26, 45), (24, 41, 24, 36, 25, 26)], base='hd')              # centre mass behind the body
    lock(s, [(23, 28), (22, 35, 19.6, 39.5, 19, 44), (18.6, 46.6, 20, 48, 22.6, 48.8), (21.6, 45.5, 23.4, 41.5, 25, 37.5), (26, 34, 25.8, 31, 25.4, 28)],
         shadow=[(24, 32), (25.6, 31), (25, 37.5), (23.4, 41.5), (21.8, 46), (21, 44), (23, 38)], base='hs')    # inner far lock
    lock(s, [(41, 28), (42, 35, 44.4, 39.5, 45, 44), (45.4, 46.6, 44, 48, 41.4, 48.8), (42.4, 45.5, 40.6, 41.5, 39, 37.5), (38, 34, 38.2, 31, 38.6, 28)],
         base='hs')                                                                                             # inner near lock
    lock(s, [(22, 22), (24.5, 28, 22.5, 33, 19.5, 37), (16.5, 41, 15.5, 45, 19.5, 47.6),
             (15, 49.6, 11, 46, 12.5, 41), (14, 36.5, 18.5, 33.5, 18.5, 29), (18.2, 25.5, 19.5, 23, 22, 22)],
         light=[(18.6, 30.5), (18.3, 34, 14.6, 37, 13.6, 41), (13.4, 38.5, 17, 34.5, 17.6, 31.5)],
         shadow=[(22, 27), (22.5, 32.5, 19.5, 36, 17.5, 39.5), (15.5, 43, 15.5, 45.5, 19.5, 47.6), (16, 48.3, 14.2, 46.3, 15, 43), (16, 39.5, 20.5, 35.5, 21, 30)])   # outer far lock
    lock(s, [(41, 21), (46.5, 22.5, 45.5, 30, 47.5, 34.5), (50, 39.5, 52.5, 43.5, 47.5, 48.6),
             (50, 44.5, 46.5, 41.5, 44.6, 38.5), (42.6, 35.5, 41.4, 31, 41.6, 27)],
         light=[(45.6, 27), (46, 31, 47.4, 34, 49.4, 37.4), (47.4, 35.6, 45.6, 32, 45.2, 28.5)],
         shadow=[(41, 21), (43.4, 23), (43, 30, 44.8, 34.5, 46.6, 38), (48.4, 41, 49.4, 44, 47.5, 48.6), (50, 44.5, 46.5, 41.5, 44.6, 38.5), (42.6, 35.5, 41.4, 31, 41.6, 27)])  # outer near lock
    with s.part():
        for path in ([(19, 30), (14, 32, 10.5, 36, 12, 40.5)], [(46, 30), (52, 31, 54, 36, 52.4, 40.4)]):
            s.line('hd', path, clip=False)


def headdress(s):
    with s.part(ink='dk', dy=2):
        s.fill('w', [(22.5, 16.5), (23, 11.5, 28, 8.6, 32.5, 8.6), (37.5, 8.6, 42, 11.5, 42.5, 16.5),
                     (40.5, 16.5), (40, 13.6, 36.5, 12, 32.5, 12), (28.5, 12, 25, 13.6, 24.5, 16.5)])
        for x, y in ((26, 10), (29, 9), (35, 8), (38, 9), (41, 12)):          # notches between the frill's scallops
            s.erase([(x, y - 1), (x + 1, y - 1), (x + 1, y + 1), (x, y + 1)])
        for x, y in ((25, 13), (28, 11), (31, 10), (34, 10), (37, 10), (40, 13)):
            s.shade('wm', [(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)])
    with s.part(ink='tk', dy=2):
        s.fill('t', [(23.5, 18.4), (24, 14.6, 28.5, 12.6, 32.5, 12.6), (36.5, 12.6, 41, 14.6, 41.5, 18.4),
                     (40, 18.4), (39.6, 15.8, 36, 14.2, 32.5, 14.2), (29, 14.2, 25.4, 15.8, 25, 18.4)])
        s.shade('tl', [(27, 13.6), (32.5, 12.6), (36, 13), (36, 13.8), (32.5, 13.6), (27.5, 14.6)])
    with s.part(ink='dk', dy=2):                          # earpiece
        s.glyph(42, 24 - 2 + 3, {'w': 'w', 'm': 'wm', 't': 't'}, """
            ww
            wm
            tm
            wm
        """)
    with s.part(ink='tk', dy=2):                          # side ribbon tails
        s.fill('t', [(42.5, 15.5), (45.5, 15), (46.6, 18), (45, 19), (47.5, 24.5), (45.6, 25), (43.5, 20), (42.6, 18.5)])
        s.shade('tl', [(43.6, 16), (45, 15.8), (45.6, 17.5), (44.4, 18.2)])


def body(s):
    with s.part(ink='dk'):                                   # legs: thigh, sock band, white socks, shoes with a toe highlight
        s.glyph(27, 46, {'s': 's', 'o': 'ss', 'w': 'w', 'm': 'wm', 'n': 'ws', 'k': 'dd', 'l': 'dl', 't': 't'}, """
            .sso..sso..
            .ttt..ttt..
            .wwm..wwm..
            .wwn..wwn..
            .wwm..wwm..
            .kklk.kklk.
        """)
    with s.part(ink='dk'):                                   # skirt: pleated black, teal stripe, scalloped white frill
        s.fill('dd', [(27.4, 39.6), (37.6, 39.6), (39.5, 41.5, 40.8, 43.5, 41.4, 45.6), (40.4, 47.4), (38.4, 46.2), (36.4, 47.4), (34.4, 46.2), (32.4, 47.4),
                      (30.4, 46.2), (28.4, 47.4), (26.4, 46.2), (24.4, 47.4), (23.6, 45.6), (24.2, 43.5, 25.5, 41.5, 27.4, 39.6)])
        for a, b in ((27.2, 25.2), (29.2, 27.6), (37, 38.4), (39, 40.8)):          # pleats: a lit face beside each fold
            s.shade('db', [(a, 40), (a + 1, 40), (b + 1.2, 45), (b, 45)])
        for a, b in ((27.2, 25.2), (37, 38.4)):
            s.line('dl', [(a + 0.5, 40.5), (b + 0.5, 43.5)])
        s.shade('t', [(21, 44), (44, 44), (44, 45), (21, 45)])
        s.shade('tl', [(24, 44), (27, 44), (27, 45), (24, 45)])
        s.shade('w', [(21, 45), (44, 45), (44, 48), (21, 48)])
        s.glyph(24, 46, {'w': 'w', 'm': 'wm', 'n': 'ws'}, """
            mwwnmwwnmwwnmwwnmw
            nwwnnwwnnwwnnwwnnw
        """, clip=True)
    with s.part(ink='ws'):                                   # apron skirt: its own part, folds fanning from the waist
        s.fill('w', [(29.6, 39.8), (35.4, 39.8), (36.8, 42, 37, 43.5, 36.4, 44.6), (34, 45.4, 31, 45.4, 28.6, 44.6), (28, 43.5, 28.2, 42, 29.6, 39.8)])
        s.shade('wm', [(34.6, 40), (35.4, 40), (37, 43), (36.4, 44.8), (35.2, 44.8)])
        s.line('wm', [(31.5, 40.5), (30.5, 44.5)])
        s.line('ws', [(33.5, 41.5), (33.5, 43.5)])
    with s.part(ink='dk'):                                   # torso: black bodice, white bib with straps, dark waist
        s.fill('db', [(28, 33.6), (36.4, 33.6), (38.4, 36), (37.4, 40.2), (27.4, 40.2), (26.4, 36)])
        s.shade('dd', [(35, 34), (38.4, 36), (37.4, 40.2), (35.4, 40.2)])
        s.shade('w', [(30, 35.4), (35, 35.4), (35, 39), (30, 39)])
        s.shade('wm', [(34, 36), (35, 36), (35, 39), (34, 39)])
        s.line('w', [(29.5, 34.5), (30.5, 35.5)]); s.line('w', [(35.5, 34.5), (34.5, 35.5)])
        s.shade('dk', [(27, 39), (38, 39), (38, 40.2), (27, 40.2)])                # waist band
        s.shade('t', [(31, 39), (34, 39), (34, 40), (31, 40)])
        s.glyph(30, 33, {'t': 't', 'a': 'tl', 'k': 'tk'}, """
            tta.att
            .ttktt.
            ..t.t..
        """, clip=False)
    for sx in (1, -1):                                       # arms: puff sleeve, long glove with a cuff; same lengths both sides
        X = lambda x: 32.5 + sx * (x - 32.5)
        with s.part(ink='dk'):
            s.fill('w', [(X(37.8), 37), (X(40.2), 37), (X(40.2), 43.4), (X(37.8), 43)])
            s.shade('wm', [(X(39.2), 37), (X(40.2), 37), (X(40.2), 43.4), (X(39.2), 43.4)] if sx == 1 else [(X(37.8), 37), (X(38.8), 37), (X(38.8), 43.4), (X(37.8), 43.4)])
            s.shade('ws', [(X(37.8), 37), (X(40.2), 37), (X(40.2), 38), (X(37.8), 38)])
        with s.part(ink='dk'):
            s.fill('db', circle(X(38.6), 35.6, 2.1))
            s.shade('dl', [(X(37.2) if sx == 1 else X(39.8) - 0.2, 34), (X(38.4) if sx == 1 else X(38.8), 34), (X(38.4) if sx == 1 else X(38.8), 35), (X(37.2) if sx == 1 else X(39.8) - 0.2, 35)])
            s.shade('dd', [(X(36.5), 36.6), (X(40.7), 36.6), (X(40.7), 38), (X(36.5), 38)])


def far_arm(s):
    pass


def standing():
    s = Sprite(PAL)
    halo(s)
    hair_back(s)
    body(s)
    head(s)
    far_arm(s)
    headdress(s)
    return s.image()


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else 'wip'
    out = HERE / 'out2'; out.mkdir(exist_ok=True)
    img = standing(); img.save(out / f'standing-{tag}.png'); img.save(out / 'standing.png')
    ref = Image.open(ROOT / 'refs/ba-dot/collection-native.png').convert('RGBA').crop((346, 492, 410, 556))
    crop = tuple(map(int, sys.argv[2].split(','))) if len(sys.argv) > 2 else None
    zoom_pair(img, ref, out / f'zoom-{tag}.png', scale=int(sys.argv[3]) if len(sys.argv) > 3 else 9, crop=crop)
    print(img.getbbox(), len({p for p in img.getdata() if p[3]}))


if __name__ == '__main__':
    main()
