"""Asuna standing, INARI-style in-game sprite (Claude): ~4 heads, side 3/4 facing right, no ink outline, value planes + rim light."""
import sys
from pathlib import Path
from PIL import Image
from dot import Sprite, zoom_pair
from build2 import PAL, circle

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FOOT = 60


def ellipse(cx, cy, rx, ry):
    return [tuple(cx + (v - cx) if i % 2 == 0 else cy + (v - cy) * ry / rx for i, v in enumerate(pt)) for pt in circle(cx, cy, rx)]


def halo(s):
    with s.part():
        s.fill('ha', ellipse(31, 10.5, 7.6, 2.8)); s.erase(ellipse(31, 10.5, 6, 1.5))
        s.shade('hA', [(24, 8), (31, 8), (31, 10), (24, 10)])


SWAY = 0.0          # px the hair tips move sideways in this frame; roots stay put


def warp(path):
    """Bend a lock: nothing at the root (y<=26), the full SWAY at the tip, eased by 3t^2-2t^3. Silhouette and shade planes use the same warp."""
    if not path or not SWAY: return path
    def w(y):
        k = min(1.0, max(0.0, (y - 26) / 34)); return SWAY * (3 * k * k - 2 * k * k * k)
    return [tuple(v + w(pt[i + 1]) if i % 2 == 0 else v for i, v in enumerate(pt)) for pt in path]


def lock(s, path, light=None, shadow=None, base='hb'):
    """One lock = one part: a flat base plane, one lit plane, one shadow plane. No ink."""
    path, light, shadow = warp(path), warp(light), warp(shadow)
    with s.part():
        s.fill(base, path)
        if shadow: s.shade('hs' if base == 'hb' else 'hd', shadow)
        if light: s.shade('hl' if base == 'hb' else 'hb', light)


def hair_back(s):
    # Asuna: loose, very long hair that fans out past the knees; a thin side tail tied with a teal ribbon on the far side.
    lock(s, [(37, 24), (40.4, 26, 41.6, 32, 41.4, 38), (41.2, 45, 42.6, 51, 44.6, 55), (41.6, 54, 39.4, 49, 38.6, 43), (38, 36, 37.6, 30, 37, 24)], base='hs')
    lock(s, [(25, 22), (38, 22), (38.6, 32, 38, 44, 36.4, 58), (34.8, 54), (33, 61), (31, 55.4), (29, 60.4), (27.4, 53), (25.4, 57), (24.4, 44, 24.2, 30, 25, 22)], base='hs',
         shadow=[(27, 30), (37, 30), (36.4, 58), (34.8, 54), (33, 61), (31, 55.4), (29, 60.4), (27.4, 53)])
    lock(s, [(25, 46), (24, 53, 22.6, 58, 20.6, 61.4), (24, 60, 25.8, 54, 26.6, 47)], base='hs')
    lock(s, [(24.6, 20), (21.4, 25, 20, 32, 20.6, 39), (21, 45, 20.4, 52, 16.6, 57), (21.6, 57, 24.6, 52, 25.4, 46), (26.4, 39, 26, 31, 27.4, 24)],
         light=[(23.4, 23), (21.6, 28, 21, 33.5, 21.6, 38.6), (22.2, 33.5, 22.8, 28, 24.4, 23.6)],
         shadow=[(26.4, 26), (25.4, 32, 25.6, 38, 24.8, 44), (24, 50, 21.4, 55, 18.4, 57), (21.8, 54.6, 23.2, 49, 23.6, 44), (24.2, 38, 24.4, 31, 26.4, 26)])
    lock(s, [(22.6, 36), (19.6, 41, 17.6, 44, 14.6, 45.6), (18.6, 46.6, 21.6, 44.6, 23.4, 40.6)],
         light=[(22, 37.6), (20.4, 40.6, 18.6, 43, 16.6, 44.6), (19.4, 43.6, 21, 41.4, 22.4, 38.4)])
    with s.part():                                           # ribbon of the side tail
        s.fill('t', [(38.4, 16.4), (40.6, 15.2), (41.6, 17), (40.2, 18), (42, 24), (40.6, 24.6), (39, 19.6)])
        s.shade('tl', [(39.4, 16.2), (40.6, 15.6), (41, 16.6), (40, 17.2)])


def legs(s):
    with s.part():                                           # far leg
        s.fill('wm', [(33.4, 40), (37.8, 40), (37.8, 46, 37.6, 52, 37.2, 57), (34.8, 57), (34.4, 51, 33.4, 46, 33.4, 40)])
        s.shade('ss', [(33, 40), (38, 40), (38, 44), (33, 44)])
        s.shade('sk', [(33, 40), (38, 40), (38, 41.4), (33, 41.4)])
        s.shade('dd', [(33, 43), (38, 43), (38, 44), (33, 44)])
        s.shade('wm', [(33, 44), (38, 44), (38, 45), (33, 45)])
        s.shade('ws', [(33.4, 45), (34.8, 45), (35.6, 57), (34.8, 57)])
        s.shade('ws', [(34.4, 50), (37.8, 50), (37.8, 51), (34.4, 51)])
        s.fill('dd', [(34.6, 56.4), (37.4, 56.4), (40, 58), (40, 59), (34.6, 59)])
    with s.part():                                           # near leg: thigh under the skirt's shadow, garter, thigh-high with a knee crease, heel
        s.fill('w', [(28, 40), (33, 40), (32.8, 46, 32.4, 52, 31.6, 57.6), (29, 57.6), (28.8, 52, 28, 46, 28, 40)])
        s.shade('s', [(27, 40), (34, 40), (34, 44), (27, 44)])
        s.shade('ss', [(27, 40), (34, 40), (34, 41.6), (27, 41.6)])
        s.shade('ss', [(27, 41.6), (29, 41.6), (29, 44), (27, 44)])
        s.shade('dk', [(27, 43), (34, 43), (34, 44), (27, 44)])
        s.shade('tl', [(30, 43), (31, 43), (31, 44), (30, 44)])
        s.shade('w', [(27, 44), (34, 44), (34, 45), (27, 45)])
        s.shade('wm', [(28, 45), (29.6, 45), (30, 57.6), (29, 57.6)])
        s.shade('wm', [(29.6, 50), (32.6, 50), (32.6, 51), (29.6, 51)])
        s.shade('ws', [(28, 45), (33, 45), (33, 46), (28, 46)])
        s.fill('dk', [(28.8, 57.2), (31.8, 57.2), (34.4, 59), (34.4, 60), (28.8, 60)])
        s.shade('dl', [(30.4, 57.6), (32, 57.6), (33.4, 58.6), (30.4, 58.6)])


def dress(s):
    with s.part():                                           # far arm: black sleeve, white glove, hand at the hip; same segment lengths as the near arm
        s.fill('dd', [(37, 30), (39.6, 30.6), (40, 35), (38, 35)])
        s.fill('wm', [(38, 35.6), (40, 35.6), (40, 40), (39.4, 41.4), (38.2, 41.4), (37.8, 40)])
        s.shade('ws', [(38, 35.6), (40, 35.6), (40, 36.6), (38, 36.6)])
    with s.part():                                           # short pleated skirt flaring from a narrow waist over wide hips
        s.fill('db', [(29.4, 36.6), (36, 36.6), (39, 38.5, 41, 41.5, 41.6, 44), (40, 45.4), (38, 44.2), (36, 45.6), (34, 44.2), (32, 45.6), (30, 44.2), (28, 45.6), (26, 44.2),
                      (24.4, 44), (25, 41.5, 26.6, 38.5, 29.4, 36.6)])
        for a, b in ((29.6, 25.4), (31.2, 28.4), (32.8, 31.6), (37.2, 38.8), (38.6, 40.8)):
            s.shade('dd', [(a, 37.4), (a + 0.9, 37.4), (b + 1.5, 42), (b, 42)])
        s.shade('dl', [(30.6, 38), (31.2, 38), (29.6, 42), (28.8, 42)])
        s.shade('dl', [(36.4, 38), (37, 38), (38.4, 42), (37.6, 42)])
        s.shade('dk', [(29, 36.6), (36.4, 36.6), (36.8, 38), (28.4, 38)])               # waistband shadow
        s.shade('t', [(23, 42), (43, 42), (43, 43), (23, 43)])
        s.shade('tl', [(33, 42), (40, 42), (40, 43), (33, 43)])
        s.shade('w', [(23, 43), (43, 43), (43, 47), (23, 47)])
        s.shade('wm', [(23, 43), (31, 43), (31, 47), (23, 47)])
        for x in (26, 30, 34, 38):                                                       # pleat valleys run through the stripe and the frill
            s.shade('tk', [(x, 42), (x + 1, 42), (x + 1, 43), (x, 43)]); s.shade('ws', [(x, 43), (x + 1, 43), (x + 1, 47), (x, 47)])
    with s.part():                                           # small frilled apron on the front hip
        s.fill('w', [(33.4, 37.8), (36.2, 37.8), (39, 40.8), (38.4, 42), (34, 42), (33, 40.4)])
        s.shade('wm', [(33.4, 37.8), (34.2, 37.8), (34, 40.6), (33, 40.4)])
        s.shade('wm', [(33, 41), (39, 41), (38.4, 42), (33.4, 42)])
        s.shade('ws', [(34, 41), (35, 41), (35, 42), (34, 42)]); s.shade('ws', [(37, 41), (38, 41), (38, 42), (37, 42)])
    with s.part():                                           # jacket: bust pushes the front silhouette out, waist pinches in
        s.fill('db', [(28.4, 29.4), (35.6, 29.4), (38.8, 31, 39.2, 34, 37.2, 35.6), (36.2, 36.2, 35.8, 37, 35.8, 37.6), (29.6, 37.6), (29.4, 36, 28, 34, 28.4, 29.4)])
        s.shade('dd', [(28, 29.4), (30.6, 29.4), (30.8, 37.6), (28, 37.6)])
        s.shade('s', [(33, 29.6), (36.6, 29.6), (37.4, 31.6), (33, 31.6)])               # open chest
        s.shade('w', [(33.6, 31.6), (39.4, 31.6), (39.4, 34.6), (37.6, 35.4), (33.6, 35.4)])   # white frilled top over the bust
        s.shade('wm', [(33.6, 33.4), (39.4, 33.4), (39.4, 34.6), (37.6, 35.4), (33.6, 35.4)])   # lower half turns away from the light
        s.shade('ws', [(33.6, 34.4), (38.6, 34.4), (37.6, 35.4), (33.6, 35.4)])                 # under-bust edge
        s.shade('dk', [(31, 35.4), (38, 35.4), (36.6, 36.6), (31, 36.6)])                       # shadow the bust casts on the waist
        s.shade('dk', [(28, 33.4), (31, 33.4), (31, 35), (28, 35)])                             # shadow under the sleeve
        s.shade('dd', [(29, 36.6), (36.4, 36.6), (36.4, 37.6), (29, 37.6)])
        s.glyph(33, 30, {'t': 't', 'a': 'tl', 'k': 'tk'}, """
            tatt
            tttk
            .t..
        """, clip=False)


def near_arm(s):
    with s.part():                                           # upper arm in the black sleeve, a strip of skin, glove with a cuff, rounded hand
        s.fill('db', [(26.4, 31), (29.2, 31), (29, 35), (26.4, 35)])
        s.shade('dd', [(26.4, 33), (27.4, 33), (27.4, 35), (26.4, 35)])
        s.fill('s', [(26.6, 35), (28.8, 35), (28.8, 36), (26.6, 36)])
        s.fill('w', [(26.6, 36), (28.8, 36), (29, 39.6), (29.4, 40.4), (28.8, 41.6), (27, 41.6), (26.4, 40.4)])
        s.shade('ws', [(26.4, 36), (29, 36), (29, 37), (26.4, 37)])
        s.shade('wm', [(26.4, 37), (27.4, 37), (27.4, 41.6), (26.4, 41.6)])
    with s.part():                                           # puff at the shoulder
        s.fill('db', circle(27.8, 31.2, 2.3))
        s.shade('dl', [(26.6, 29.2), (29, 29.2), (29, 30.4), (26.6, 30.4)])


def head(s):
    with s.part():                                           # neck + face: 3/4, both eyes visible, far eye narrower
        s.fill('ss', [(31, 27), (34.4, 27), (34.4, 30), (31, 30)])
        s.shade('t', [(31, 28.6), (34.4, 28.6), (34.4, 29.6), (31, 29.6)])     # choker
        s.fill('s', [(28.6, 20), (38, 20), (38.6, 22.5, 38.6, 25, 37.4, 26.8), (36, 28.6, 33, 29, 30.6, 28), (28.8, 27, 28.4, 24.5, 28.6, 20)])
        s.shade('ss', [(28.6, 20), (38.4, 20), (38.4, 21.6), (34, 21.2), (28.6, 22)])
        s.glyph(29, 22, {'l': 'la', 'd': 'id', 'i': 'i', 'h': 'w', 'w': 'w', 'p': 'bl', 'm': 'mo'}, """
            .lll...ll
            .wdh...dh
            .wdi...di
            pp.....pp
            ......m..
        """)
    lock(s, [(24.6, 24), (24, 19, 27, 15.2, 31.4, 15), (35.8, 14.8, 39, 17.6, 39.4, 21.4), (38.4, 20.4), (37.6, 22.6), (36.4, 20.4), (35, 22.4), (33.4, 20.2), (31.6, 23),
             (30, 20.6), (28.6, 23.6), (27.8, 26, 28, 28, 28.4, 30), (26.4, 28.6, 25, 26.5, 24.6, 24)],
         light=[(26.6, 19.6), (27.8, 17.2, 30, 16.2, 32.4, 16.2), (34.6, 16.2, 36.4, 17, 37.6, 18.6), (35.4, 17.8, 33.4, 17.8, 31.4, 18.2), (29.4, 18.6, 27.8, 19.6, 26.8, 21.4)],
         shadow=[(24.6, 24), (26.4, 23), (27.4, 25), (28.4, 30), (26.4, 28.6, 25, 26.5, 24.6, 24)])                                  # cap + fringe teeth
    lock(s, [(27.4, 23), (29.2, 23), (29.6, 27, 29.4, 30.5, 28.4, 34.4), (27.4, 31, 27, 27, 27.4, 23)], light=[(27.6, 24), (28.4, 24), (28.4, 29), (27.6, 29)])   # side lock by the cheek
    with s.part():                                           # headdress: white frill, teal band, earpiece
        s.fill('w', [(26.4, 18), (28, 14.6, 31, 13.4, 34.4, 13.8), (36.2, 14, 37.6, 15, 38.4, 16.4), (36.8, 16.4), (35.4, 15.4, 32.4, 15.2, 30, 16.4), (28.8, 17.2, 28, 18.2, 27.6, 19.2)])
        s.shade('wm', [(26.4, 18), (28, 15.4), (29, 16), (27.6, 19.2)])
        s.erase([(31, 13), (32, 13), (32, 14), (31, 14)]); s.erase([(34, 13), (35, 13), (35, 14.2), (34, 14.2)])
    with s.part():
        s.fill('t', [(27.6, 19.4), (28.4, 17.6, 31.4, 15.8, 34.6, 16), (36, 16.2, 37, 16.8, 37.6, 17.6), (35, 16.9, 32, 17, 30, 18), (29.2, 18.6, 28.8, 19.4, 28.6, 20.2)])
        s.glyph(26, 23, {'w': 'w', 'm': 'wm', 't': 't'}, """
            ww
            tm
        """)


def rim(img, light=(255, 246, 222), k=0.55, dark_k=0.3):
    """Back light from the upper left: pixels whose left or upper neighbour is empty take a lighter tone."""
    src = img.load(); out = img.copy(); dst = out.load()
    for y in range(64):
        for x in range(64):
            r, g, b, a = src[x, y]
            if not a: continue
            edge = (x == 0 or not src[x - 1, y][3]) or (y == 0 or not src[x, y - 1][3] and (x == 0 or not src[x - 1, y - 1][3]))
            if edge:
                kk = dark_k if r + g + b < 200 else k
                dst[x, y] = tuple(round(c + (l - c) * kk) for c, l in zip((r, g, b), light)) + (255,)
    return out


def layer(*fns):
    s = Sprite(PAL)
    for f in fns: f(s)
    return s.image()


def up(img, n):
    out = Image.new('RGBA', (64, 64)); out.alpha_composite(img.crop((0, n, 64, 64)), (0, 0)); return out


def pose(head_dy=0, body_dy=0, hair_dy=0, sway=0.0, halo_dy=0):
    """3.5 heads: head, upper body, back hair and halo are separate layers over fixed legs. dy > 0 moves a layer down."""
    global SWAY
    SWAY = sway
    out = up(layer(halo), 6 - halo_dy)
    out.alpha_composite(up(layer(hair_back), 6 - hair_dy))
    out.alpha_composite(layer(legs))
    out.alpha_composite(up(layer(dress, near_arm), 5 - body_dy))
    SWAY = 0.0
    out.alpha_composite(up(layer(head), 6 - head_dy))
    return rim(out)


def standing():
    return pose()


# idle, 4 frames: breathe (upper body and head sink 1px), back hair follows one frame late and its tips drift, halo floats the other way
IDLE = [dict(), dict(body_dy=1, sway=-0.6), dict(body_dy=1, head_dy=1, hair_dy=1, sway=-1.2, halo_dy=-1), dict(head_dy=1, hair_dy=1, sway=-0.6, halo_dy=-1)]


def idle(out):
    frames = [pose(**k) for k in IDLE]
    sheet = Image.new('RGBA', (64 * len(frames), 64))
    for i, f in enumerate(frames): sheet.alpha_composite(f, (64 * i, 0))
    sheet.save(out / 'idle-sheet.png')
    S = 6; big = []
    for f in frames:
        tile = Image.new('RGBA', (64, 64), (26, 20, 32, 255)); tile.alpha_composite(f)
        big.append(tile.resize((64 * S, 64 * S), Image.Resampling.NEAREST).convert('P', palette=Image.Palette.ADAPTIVE))
    big[0].save(out / 'idle.gif', save_all=True, append_images=big[1:], duration=220, loop=0)
    strip = Image.new('RGBA', (64 * S * len(frames), 64 * S), (26, 20, 32, 255))
    for i, f in enumerate(frames): strip.alpha_composite(f.resize((64 * S, 64 * S), Image.Resampling.NEAREST), (64 * S * i, 0))
    strip.save(out / 'idle-strip.png')
    # pixels that change between consecutive frames (loop included): the jitter check
    for i in range(len(frames)):
        a, b = frames[i].load(), frames[(i + 1) % len(frames)].load()
        print(f'frame {i}->{(i + 1) % len(frames)}: {sum(a[x, y] != b[x, y] for x in range(64) for y in range(64))} px change')


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else 'wip'
    out = HERE / 'out3'; out.mkdir(exist_ok=True)
    img = standing(); img.save(out / f'standing-{tag}.png'); img.save(out / 'standing.png')
    idle(out)
    f = Image.open(ROOT / 'refs/inari/trailer/f015.jpg').convert('RGBA').crop((1152 - 96, 600 - 150, 1152 + 96, 600 + 42)).resize((64, 64), Image.Resampling.NEAREST)
    zoom_pair(img, f, out / f'zoom-{tag}.png', scale=9)
    S = 8; pv = Image.new('RGBA', (64 * S * 2 + 160, 64 * S))
    for k, bg in enumerate(((26, 20, 32, 255), (190, 224, 250, 255))):
        tile = Image.new('RGBA', (64, 64), bg); tile.alpha_composite(img)
        pv.paste(tile.resize((64 * S, 64 * S), Image.Resampling.NEAREST), (k * 64 * S, 0))
        pv.paste(Image.new('RGBA', (80, 64 * S), bg), (64 * S * 2 + k * 80, 0)); pv.alpha_composite(img, (64 * S * 2 + k * 80 + 8, 20))
        pv.alpha_composite(img.resize((128, 128), Image.Resampling.NEAREST), (64 * S * 2 + k * 80 - 24, 150)) if False else None
    pv.save(out / f'preview-{tag}.png')
    print(img.getbbox(), len({p for p in img.getdata() if p[3]}))


if __name__ == '__main__':
    main()
