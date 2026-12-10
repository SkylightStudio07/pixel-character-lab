"""Asuna (maid) standing idle sprite in INARI/SANABI style — Carbon.

64x64 binary-alpha RGBA, ~3.7 heads tall, right-facing 3/4 view (both eyes visible),
lineless flat 2-tone shading per material (3 tones for hair only), sole at y=60.
"""
import sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "claude"))
from dot import SIZE, Sprite  # noqa: E402

DARK_BG = (0x1A, 0x14, 0x20, 255)   # #1a1420
LIGHT_BG = (0xCF, 0xE6, 0xF7, 255)  # soft sky light background

# Strictly 2 flat tones per material (3 flat tones for hair only), no outlines.
PAL = {
    # Hair (3 tones: warm ash-blonde highlight, base, shadow)
    "hl": "#e6d3b8",
    "hb": "#bfa68a",
    "hs": "#876e67",
    # Skin (2 tones: warm peach-ivory + rosy shadow/blush)
    "s1": "#ffe3cc",
    "s2": "#e69e8e",
    # Black maid fabric & heels (2 tones, cleanly lifted above #1a1420)
    "k1": "#4f4763",
    "k2": "#2e283d",
    # White frills, apron, long gloves, thigh-highs, headdress (2 tones)
    "w1": "#fff9ef",
    "w2": "#c6bfd4",
    # Cyan/teal ribbons, skirt stripe, headband, choker (2 tones)
    "t1": "#4cd3ec",
    "t2": "#1f86a8",
    # Floating halo (2 tones)
    "h1": "#9af4ff",
    "h2": "#3bc4e4",
    # Eyes (dark lash/pupil, pure white sclera & catchlight, 2-tone blue iris)
    "el": "#1b1424",
    "ew": "#ffffff",
    "e1": "#39a9db",
    "e2": "#1d5b8c",
}


def lock(s, base, path, light=None, shadow=None):
    """One hair strand part = flat base + optional flat shadow/highlight planes."""
    with s.part():
        s.fill(base, path)
        if shadow:
            s.shade("hs", shadow)
        if light:
            s.shade("hl", light)


def halo(s):
    with s.part():
        s.glyph(24, 5, {"a": "h1", "b": "h2"}, """
            ...aaaaabb...
            .aa.......bb.
            a...ab..b...b
            .bb.......bb.
            ...bbbbbbb...
        """)


def hair_back(s):
    # Loose ankle-length hair cascading behind back, skirt, and calves (y -> 57, not twintails).
    # 1. Deep inner curtain behind neck/body/legs (tucked x<=32 at neck so chin/neck stay clean)
    lock(s, "hs", [
        (25.0, 18.0), (32.0, 18.0),
        (32.0, 23.0, 32.0, 26.5, 33.0, 30.0),
        (34.5, 36.0, 34.8, 43.0, 34.2, 49.0),
        (33.4, 54.8), (31.8, 50.5), (30.4, 56.2), (28.6, 51.2), (26.4, 55.2),
        (24.4, 46.0, 24.0, 32.0, 25.0, 18.0),
    ])
    # 2. Long lower-back lock tapering down to ankle level (y=57)
    lock(s, "hb", [
        (25.2, 19.0), (29.4, 19.0),
        (29.0, 30.0, 27.8, 42.0, 25.8, 52.5),
        (24.8, 55.2, 23.6, 57.0, 21.8, 57.6),
        (22.0, 53.5, 22.6, 47.0, 22.6, 40.0),
        (22.6, 31.5, 23.6, 24.0, 25.2, 19.0),
    ], shadow=[
        (26.8, 22.0), (29.6, 22.0),
        (28.6, 37.0, 26.8, 49.5, 23.2, 57.6),
        (24.4, 49.5, 25.6, 37.5, 26.8, 22.0),
    ])
    # 3. Main sweeping S-wave outer cascade reaching lower calf (y=54)
    lock(s, "hb", [
        (26.2, 15.5),
        (22.4, 19.5, 20.4, 27.0, 20.2, 35.0),
        (20.0, 42.5, 19.0, 48.8, 16.8, 54.4),
        (19.6, 53.4, 22.0, 49.2, 23.2, 43.2),
        (24.2, 36.5, 24.8, 27.5, 27.4, 19.0),
    ], light=[
        (25.4, 17.5),
        (22.4, 21.2, 20.6, 28.0, 20.4, 36.5),
        (22.0, 35.5, 22.4, 28.2, 24.4, 21.2),
    ], shadow=[
        (24.0, 26.0), (25.6, 26.0),
        (24.2, 37.0, 23.0, 47.0, 18.0, 54.2),
        (20.4, 47.2, 22.5, 37.8, 24.0, 26.0),
    ])
    # 4. Secondary outer fanned strand (y=47)
    lock(s, "hb", [
        (21.8, 28.0),
        (19.6, 34.0, 17.6, 40.5, 14.8, 46.6),
        (17.8, 46.0, 20.0, 42.2, 21.2, 37.2),
        (22.0, 33.8, 22.4, 30.5, 21.8, 28.0),
    ], light=[
        (21.2, 30.0),
        (19.5, 35.0, 17.8, 40.0, 15.6, 45.2),
        (17.2, 44.0, 19.2, 39.0, 21.2, 32.5),
    ])
    # Small half-tie cyan hair ribbon hugging back of headdress
    with s.part():
        s.glyph(23, 15, {"t": "t1", "d": "t2"}, """
            .tt
            td.
            .d.
            .t.
            d..
            d..
        """)


def far_arm(s):
    # Matched bone lengths with near_arm: upper=4.47px (35.4,28.5)->(35.8,32.95), fore=5.47px ->(39.3,37.15)
    with s.part():
        s.fill("k2", [(34.4, 27.5), (37.6, 28.0), (37.0, 32.2), (34.6, 32.2)])
    with s.part():
        s.fill("w2", [
            (34.9, 32.8), (36.4, 32.8),
            (38.0, 34.5, 39.4, 35.8, 40.0, 37.2),
            (39.2, 38.0),
            (37.8, 36.8, 36.2, 35.2, 34.9, 33.6),
        ])


def legs(s):
    # Far leg: shaded thigh, garter band, white thigh-high stocking, arched black heel (sole y=59)
    with s.part():
        s.fill("w2", [
            (34.0, 45.0), (38.0, 45.0),
            (37.4, 48.0, 37.2, 52.0, 36.8, 56.0),
            (35.0, 56.0),
            (34.6, 52.0, 34.0, 48.5, 34.0, 45.0),
        ])
        s.shade("s2", [(33, 45), (39, 45), (39, 48), (33, 48)])
        s.shade("k2", [(33, 48), (39, 48), (39, 49), (33, 49)])
        s.glyph(34, 56, {"k": "k1", "d": "k2", "w": "w2"}, """
            .dw..
            dww..
            dddkk
            d.ddk
        """)
    # Near leg: plump thigh, vertical garter strap + cyan gem, white thigh-high, black heel (sole y=60)
    with s.part():
        s.fill("w1", [
            (28.0, 45.0), (33.0, 45.0),
            (32.6, 48.5, 31.8, 52.5, 31.0, 57.0),
            (28.8, 57.0),
            (28.2, 53.0, 28.0, 49.0, 28.0, 45.0),
        ])
        s.shade("w2", [(28.0, 50.0), (29.3, 50.0), (29.8, 57.0), (28.0, 57.0)])
        s.shade("s1", [(27, 45), (34, 45), (34, 49), (27, 49)])
        s.shade("s2", [(27, 45), (34, 45), (34, 46), (27, 46)])
        s.shade("s2", [(28, 46), (29, 46), (29, 49), (28, 49)])
        s.glyph(28, 48, {"d": "k2", "k": "k1", "t": "t1"}, """
            ..d.
            dktd
        """)
        s.glyph(28, 57, {"k": "k1", "d": "k2", "w": "w1", "t": "t1"}, """
            .dw..
            dww..
            ddkkt
            d.dkk
        """)


def dress(s):
    # White bow at the small of the back
    with s.part():
        s.fill("w1", [(25.0, 34.0), (28.5, 34.5), (28.2, 37.0), (24.8, 36.4)])
        s.fill("w2", [(25.4, 36.4), (27.8, 36.8), (26.8, 40.2), (24.6, 39.6)])
    # Ruffled white petticoat frill under skirt
    with s.part():
        s.glyph(24, 44, {"w": "w1", "m": "w2"}, """
            mmmmmmwwmwwmwwmwww
            .mm..ww.www.ww.ww.
        """)
    # Short flared pleated skirt flaring from narrow waist over curvy hips + curved cyan stripe
    with s.part():
        s.fill("k1", [
            (29.2, 35.0), (35.6, 35.0),
            (38.2, 36.8, 40.6, 39.8, 42.0, 43.2),
            (40.5, 44.0), (25.5, 44.0),
            (24.0, 43.2),
            (24.8, 39.8, 26.5, 36.8, 29.2, 35.0),
        ])
        s.shade("k2", [(24.0, 35.0), (28.2, 35.0), (26.8, 44.0), (24.0, 44.0)])
        s.shade("k2", [(30.4, 36.0), (31.8, 36.0), (30.6, 44.0), (28.8, 44.0)])
        s.shade("k2", [(35.0, 36.0), (36.4, 36.0), (38.8, 44.0), (37.0, 44.0)])
        s.glyph(24, 41, {"t": "t1", "d": "t2"}, """
            ddd............ttt
            ...dddddttttttt...
        """, clip=True)
    # Compact frilled front waist apron (leaves black pleated skirt & cyan stripe visible)
    with s.part():
        s.fill("w1", [
            (31.8, 35.0), (35.6, 35.0),
            (37.4, 36.5, 38.8, 38.0, 39.2, 39.8),
            (31.2, 39.8),
            (31.2, 38.0, 31.4, 36.5, 31.8, 35.0),
        ])
        s.shade("w2", [(31.0, 35.0), (32.8, 35.0), (32.4, 40.0), (31.0, 40.0)])
        s.glyph(31, 39, {"w": "w1", "m": "w2"}, """
            mwwmwwmw
            .ww.ww.w
        """)
    # Cropped black bodice + pinched wasp waist (x=30..35) + glamorous bust (x->39) + large cyan bow
    with s.part():
        s.fill("k1", [
            (28.4, 27.0), (36.0, 27.0),
            (36.0, 33.5), (35.8, 35.6), (29.4, 35.6),
            (29.8, 34.0, 29.4, 32.0, 28.4, 27.0),
        ])
        s.shade("k2", [(28.0, 29.0), (31.0, 29.0), (31.0, 36.0), (28.0, 36.0)])
        s.shade("k2", [(34.8, 33.5), (36.2, 33.5), (36.2, 35.2), (34.8, 35.2)])
        s.glyph(31, 27, {
            "w": "w1", "m": "w2", "s": "s1",
            "t": "t1", "d": "t2", "k": "k1", "x": "k2",
        }, """
            mttdtw...
            mttdttx..
            kkdstss..
            kkdwwwww.
            kkwwwwwww
            kkkmmwww.
            xkxxxx...
        """)


def near_arm(s):
    # Matched bone lengths with far_arm: upper=4.47px (28.5,28.5)->(26.5,32.5), fore=5.46px ->(28.7,37.5)
    with s.part():
        s.fill("w1", [
            (25.8, 32.0), (28.0, 32.0),
            (28.4, 34.0, 29.2, 35.8, 29.8, 38.2),
            (28.0, 38.4),
            (27.0, 36.2, 26.0, 34.2, 25.8, 32.0),
        ])
        s.shade("w2", [(25.5, 33.0), (27.1, 33.0), (28.7, 38.5), (25.5, 38.5)])
        s.shade("s1", [(25.5, 32.0), (28.5, 32.0), (28.5, 33.0), (25.5, 33.0)])
        s.shade("s2", [(25.5, 32.0), (26.8, 32.0), (26.8, 33.0), (25.5, 33.0)])
    with s.part():
        s.fill("k1", [
            (27.2, 27.2), (29.8, 27.2),
            (29.8, 29.2, 29.0, 30.8, 28.4, 32.0),
            (25.8, 32.0),
            (25.8, 30.2, 26.4, 28.6, 27.2, 27.2),
        ])
        s.shade("k2", [(25.5, 31.0), (29.0, 31.0), (29.0, 32.0), (25.5, 32.0)])
        s.shade("w2", [(26.2, 30.0), (28.6, 30.0), (28.6, 31.0), (26.2, 31.0)])


def head(s):
    # Slender neck + cyan choker + 3/4 face + 3x3 near eye & 2x3 far eye
    with s.part():
        s.glyph(31, 25, {"s": "s2", "x": "k2", "d": "t2", "t": "t1"}, """
            sss
            xdt
        """)
        s.fill("s1", [
            (29.2, 17.0), (37.2, 17.0),
            (37.8, 19.2, 37.8, 21.4, 37.5, 22.8),
            (36.6, 23.8, 35.8, 24.8, 35.2, 25.0),
            (32.0, 25.0),
            (30.4, 24.2, 29.2, 22.8, 29.2, 17.0),
        ])
        s.shade("s2", [(30, 17), (37, 17), (37, 18), (34.5, 18), (34, 19), (30, 19)])
        s.shade("s2", [(31.5, 24.0), (33.0, 24.0), (33.0, 25.2), (31.5, 25.2)])
        s.glyph(30, 19, {
            "L": "el", "W": "ew", "1": "e1", "2": "e2", "p": "s2",
        }, """
            LLL..LL
            WLW..LW
            W21..21
            p.....p
            ....p..
        """)
    # Crown hair cap + small far-temple wisp (leaves forehead open above far eye)
    lock(s, "hb", [
        (26.0, 19.0),
        (25.6, 15.2, 28.2, 13.0, 32.2, 13.0),
        (35.6, 13.0, 37.8, 14.8, 38.2, 18.4),
        (36.8, 18.2), (36.4, 17.0), (34.2, 17.0),
        (32.5, 17.5), (29.0, 18.0), (26.0, 19.0),
    ], light=[
        (27.8, 16.8),
        (28.6, 14.5, 30.8, 13.8, 33.6, 14.0),
        (33.2, 15.6, 30.4, 15.6, 28.4, 17.2),
    ], shadow=[
        (36.6, 14.0), (38.4, 14.0), (38.4, 18.8), (36.8, 18.8),
    ])
    # Long diagonal sweeping front bang grazing/hooding the near eye
    lock(s, "hb", [
        (34.6, 14.6),
        (34.2, 16.8, 33.8, 18.2, 33.2, 18.9),
        (30.0, 18.9),
        (29.8, 21.2),
        (28.6, 21.2),
        (28.4, 18.2, 30.2, 15.2, 34.6, 14.6),
    ], light=[
        (33.6, 15.0), (31.8, 17.2), (30.0, 17.2), (31.4, 15.0),
    ], shadow=[
        (28.6, 20.0), (30.0, 20.0), (30.0, 21.4), (28.6, 21.4),
    ])
    # Cheek-framing near side lock
    lock(s, "hb", [
        (27.0, 16.0), (29.2, 16.0),
        (29.2, 20.5, 29.0, 25.0, 28.6, 29.4),
        (27.4, 29.0),
        (26.8, 25.0, 26.8, 20.5, 27.0, 16.0),
    ], light=[
        (27.0, 17.0), (28.2, 17.0), (28.0, 22.0), (27.0, 22.0),
    ], shadow=[
        (28.2, 21.0), (29.4, 21.0), (29.0, 29.5), (28.0, 29.5),
    ])
    # Ruffled maid headdress, cyan headband, and C&C earpiece
    with s.part():
        s.glyph(26, 11, {"w": "w1", "m": "w2", "t": "t1", "d": "t2"}, """
            ...ww.www...
            .wwwmwwmwww.
            mwttttttdmwm
            mtt......dtm
        """)
        s.glyph(26, 19, {"w": "w1", "m": "w2", "t": "t1"}, """
            ww
            tm
            m.
        """)


def standing():
    s = Sprite(PAL)
    halo(s)
    hair_back(s)
    far_arm(s)
    legs(s)
    dress(s)
    near_arm(s)
    head(s)
    return s.image()


def make_review(sprite, scale=8):
    zoom = SIZE * scale
    col_w = zoom + SIZE + 24
    sheet = Image.new("RGBA", (col_w * 2, zoom), DARK_BG)
    for idx, bg in enumerate((DARK_BG, LIGHT_BG)):
        ox = idx * col_w
        sheet.paste(Image.new("RGBA", (col_w, zoom), bg), (ox, 0))
        tile = Image.new("RGBA", (SIZE, SIZE), bg)
        tile.alpha_composite(sprite)
        sheet.paste(tile.resize((zoom, zoom), Image.Resampling.NEAREST), (ox, 0))
        sheet.paste(tile, (ox + zoom + 12, 24))
    return sheet.convert("RGB")


def main():
    out = HERE / "out"
    out.mkdir(parents=True, exist_ok=True)
    img = standing()
    img.save(out / "standing.png")
    make_review(img).save(out / "review.png")


if __name__ == "__main__":
    main()
