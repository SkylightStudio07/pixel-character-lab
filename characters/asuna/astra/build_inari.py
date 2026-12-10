"""Draw Asuna's right-facing three-quarter idle on the native pixel grid."""

from pathlib import Path
from textwrap import dedent

from PIL import Image, ImageDraw, ImageFont

from build import SIZE, path_mask


OUT = Path(__file__).resolve().parent / "out_inari"
DARK = "#1a1420"
LIGHT = "#cbd5df"
P = {
    "hair_deep": "#765863",
    "hair_shadow": "#a08473",
    "hair": "#ccb28e",
    "skin_shadow": "#e7a59a",
    "skin": "#ffddc5",
    "ink": "#2d2336",
    "dress_shadow": "#3e374f",
    "dress": "#665c79",
    "linen_shadow": "#b9adbf",
    "linen": "#fff1e5",
    "eye_glint": "#ffffff",
    "blue": "#287e96",
    "blue_light": "#66c9d3",
}


class Sprite:
    def __init__(self):
        self.image = Image.new("RGBA", (SIZE, SIZE))

    def part(self, color, path, *planes):
        """Clip the flat color planes to the piece they describe."""
        layer = Image.new("RGBA", self.image.size, P[color])
        for shade, plane in planes:
            layer.paste(P[shade], (0, 0, SIZE, SIZE), path_mask(plane))
        layer.putalpha(path_mask(path))
        self.image.alpha_composite(layer)

    def glyph(self, x, y, colors, pattern):
        pen = ImageDraw.Draw(self.image)
        for dy, row in enumerate(dedent(pattern).strip().splitlines()):
            for dx, key in enumerate(row):
                if key != ".":
                    pen.point((x + dx, y + dy), fill=P[colors[key]])


def halo(c):
    c.glyph(19, 9, {"b": "blue", "l": "blue_light"}, """
        .....llllb...
        ..lll.....b..
        .lb....bbb...
        ..bbbbb......
    """)


def back_hair(c):
    # The inner locks descend from a common nape, with uneven lengths at the feet.
    c.part("hair_deep", [(24, 20), (34, 15), (40, 21),
                         (38, 34, 33, 48, 29, 57.5),
                         (31, 49, 28, 42, 25, 37), (23, 30)],
           ("hair_shadow", [(27, 22), (35, 22), (34, 38),
                            (33, 46, 32, 53, 29, 57.5),
                            (31, 48, 30, 43, 27, 38)]))
    c.part("hair_shadow", [(35, 20), (39, 22),
                           (39, 32, 45.5, 38, 44.5, 47),
                           (45, 52, 43, 56, 40.5, 58),
                           (42.8, 52, 41, 46, 38.5, 41), (34, 30)],
           ("hair_deep", [(35, 26), (39, 32),
                          (43.5, 43, 44.5, 52, 40.5, 58),
                          (42.5, 52, 40, 46, 37, 41)]))

    # Near-side locks fan out behind the arm. The tips leave gaps between strands.
    c.part("hair_shadow", [(27, 22), (31, 24),
                           (30, 35, 22, 44, 22, 51),
                           (22, 54, 20, 57, 17.5, 58.5),
                           (20, 55, 19, 51, 20.5, 47),
                           (24, 36, 25, 27, 27, 22)],
           ("hair_deep", [(29, 25), (32, 27), (26, 42),
                          (22, 47, 24, 55, 17.5, 58.5),
                          (21, 54, 20, 50, 21.5, 45)]))
    c.part("hair", [(24, 21), (28.5, 20),
                    (28, 33, 19, 38, 16.5, 48),
                    (15.5, 51, 16, 54, 14.5, 55.5),
                    (13, 53, 13.5, 48, 15, 44),
                    (18, 35, 23, 31, 24, 21)],
           ("hair_shadow", [(25.5, 24), (29, 25),
                            (26, 38, 16, 43, 16, 53), (14.5, 55.5),
                            (15.5, 50, 14, 48, 18, 41), (23, 31)]))

    # These loose far locks emerge under the ribbon and fall past the skirt.
    c.part("hair_shadow", [(37, 18), (40.5, 19),
                           (42, 31, 51, 36, 51, 45),
                           (51, 51, 48.5, 55, 45, 57),
                           (47.5, 53, 48, 47, 46.5, 43),
                           (45, 36, 38, 31, 37, 18)],
           ("hair_deep", [(39, 23), (42, 32), (50, 42),
                          (47.5, 46), (49, 52, 46, 56, 45, 57),
                          (48, 50, 47, 44, 45, 40)]))
    c.part("hair", [(37, 16), (40, 16.5),
                    (42, 27, 46, 32, 50, 37),
                    (56, 44, 54, 50, 50, 53),
                    (51, 48, 49, 43, 46.3, 39),
                    (41, 33, 38, 26, 37, 16)],
           ("hair_shadow", [(38, 23), (42, 31), (52.7, 44),
                            (54, 49, 52, 51, 50, 53),
                            (52, 48, 49, 43, 45, 38), (40, 31)]))


def legs(c):
    c.part("skin_shadow", [(33, 43), (39, 43), (38.5, 47), (37.5, 51), (33, 51)])
    c.part("linen_shadow", [(33.5, 49), (38, 48.5), (37.5, 54), (37, 58), (34, 58)])
    c.part("dress_shadow", [(33.5, 49), (38, 48.5), (38, 49.5), (33.5, 50)])
    c.glyph(37, 46, {"d": "dress_shadow", "t": "blue"}, """
        .d
        d.
        t.
    """)
    c.part("ink", [(34, 56), (37, 56), (38, 57.5), (40, 58.3), (40.5, 59.7),
                   (37.7, 60.1), (35.7, 58.7), (35.2, 60), (34, 60), (34, 58)],
           ("dress", [(34, 56.5), (37, 56.5), (38, 58), (40, 58.5),
                      (39.5, 59), (37.5, 59), (35.5, 57.7)]))

    c.part("skin", [(26, 44), (34, 44), (33.5, 48), (31, 52), (27, 51)],
           ("skin_shadow", [(30.5, 44), (34, 44), (33.5, 48.5), (31, 51), (31, 48)]))
    c.part("linen", [(27, 49.5), (33, 49), (32, 52), (30.8, 56), (31, 59),
                     (27, 59), (27, 56), (28, 52)],
           ("linen_shadow", [(31, 49), (33, 49), (32, 52), (30.8, 56),
                             (31, 59), (29, 59), (29, 56), (30, 53)]))
    c.part("dress_shadow", [(27, 49.5), (33, 49), (32.7, 50), (27, 50.5)])
    c.glyph(29, 47, {"d": "dress_shadow", "t": "blue_light"}, """
        d.
        .t
        .d
    """)
    c.part("ink", [(27, 57), (30.4, 57), (31.3, 58.5), (33.2, 59.2), (33.7, 60.8),
                   (30.6, 61.2), (28.7, 59.7), (28.1, 61), (26.7, 61)],
           ("dress", [(27, 57.5), (30.4, 57.5), (31.5, 59), (33.2, 59.5),
                      (32.5, 60.3), (30.8, 60), (28.5, 58.8), (27, 58.8)]))


def arm(c, shoulder_x, near):
    # Mirror the same shoulder, elbow and wrist positions for both arms.
    direction = 1 if near else -1

    def place(path):
        return [tuple(value + 28 if i % 2 else shoulder_x + direction * value
                      for i, value in enumerate(segment)) for segment in path]

    sleeve = "dress" if near else "dress_shadow"
    glove = "linen" if near else "linen_shadow"
    c.part(sleeve, place([(-1, -1), (1, -1, 2, 0, 1.5, 2),
                          (1, 4), (-.6, 7), (-3.5, 6.5), (-3.7, 4.5),
                          (-3.5, 2, -2, 0, -1, -1)]),
           ("dress_shadow", place([(1, 1), (2, 3), (1, 7), (-4, 7), (-3.5, 5.5), (-1, 5)])))
    c.part(glove, place([(-3.4, 6), (-.8, 6), (-.4, 9), (.8, 11.5), (1.3, 13),
                         (.2, 14), (-1, 13), (-1.5, 11.5), (-3.6, 8.5)]),
           ("linen_shadow", place([(-1.5, 6.7), (0, 7), (1.5, 11), (2, 14),
                                   (0, 14), (-1.3, 10)])))


def dress(c):
    # The petticoat is a single band under the larger skirt folds.
    c.part("linen_shadow", [(24, 41), (38, 39), (43, 43), (44, 45),
                            (38, 48), (29, 48), (21.5, 46)],
           ("linen", [(30, 44), (43, 42), (44, 45), (38, 48), (32, 48), (32, 46)]))
    c.part("dress_shadow", [(28.5, 35), (33, 34.5), (35.5, 35.5),
                            (37, 38.5, 41.5, 39, 44, 44.5),
                            (37.5, 48, 27, 47.5, 21.5, 44.5),
                            (23, 40, 26.5, 38.5, 28.5, 35)],
           ("dress", [(29, 35), (31.5, 35), (30, 39, 27.5, 43, 27, 46),
                      (21.5, 44.5), (23, 40, 27, 38, 29, 35)]),
           ("dress", [(34.5, 35), (35.5, 35.5), (37, 39, 41.5, 39, 44, 44.5),
                      (37.5, 47), (36.5, 41)]))
    c.glyph(25, 45, {"b": "blue"}, """
        bbb.........bbb
        ..bbbbbbbbbbb..
    """)

    # Follow the bust into the waist before the skirt flares over the hips.
    c.part("dress", [(28, 27), (32, 27), (36, 27), (38, 28.5),
                     (39, 29.5, 41.5, 30.5, 41.5, 32.5),
                     (40.5, 34.5, 37, 35, 36.8, 36), (36.8, 37),
                     (28, 37), (28.5, 34.5), (26.5, 31)],
           ("dress_shadow", [(28, 28), (32, 28), (33, 31), (31.5, 34),
                             (36, 34.5), (36, 37), (28, 37), (27, 31.5)]))
    c.part("skin", [(32, 28), (36, 28), (39, 30), (39.5, 32),
                    (35, 33), (31.5, 32), (31, 30)],
           ("skin_shadow", [(32, 28), (36, 28), (38.5, 30),
                            (36, 30), (34, 30.5), (31.5, 32), (31, 30)]))
    c.part("linen", [(30.5, 30.5), (32, 32), (35, 32.3), (38, 32.2), (40.5, 31),
                     (41, 32.8), (39, 34.3), (35.5, 35), (32, 34), (30.5, 32.5)],
           ("linen_shadow", [(30, 30), (32, 31), (33, 32.5), (35, 34),
                             (39.5, 33.5), (38, 35), (34, 35), (31, 33.5)]))

    # One large lit apron panel turns into shade on its left fold.
    c.part("linen", [(31.5, 36), (35.5, 36), (37, 38.5, 40, 40, 41.5, 42),
                     (39, 44.5, 34, 45.5, 29, 44), (30.5, 41, 31.5, 38, 31.5, 36)],
           ("linen_shadow", [(31.5, 36), (34, 36), (33, 39, 32.5, 41, 32.5, 42),
                             (35, 43, 38.5, 43, 41.5, 42), (39, 46), (29, 45), (29, 42)]))

    c.glyph(33, 29, {"b": "blue", "t": "blue_light"}, """
        t..t
        ttbb
        .bb.
        ..b.
    """)


def neck(c):
    c.part("skin", [(32, 24), (37, 24), (36.8, 26.5), (37.3, 28.5),
                    (35.5, 29.6), (31.8, 28.5), (32.6, 26.5)],
           ("skin_shadow", [(32, 24), (37, 24), (37, 25.5), (34.2, 26.3),
                            (33.5, 28.8), (31.8, 28.5), (32.6, 26.5)]))
    c.glyph(32, 26, {"b": "blue", "t": "blue_light"}, """
        ....b
        bttbb
    """)


def head(c):
    # A slender tied side lock sits high on the far temple.
    c.part("hair_shadow", [(36, 13), (40, 13), (42.5, 17), (42, 20),
                           (43, 25), (41, 23), (40.3, 19), (38, 16)],
           ("hair", [(37.5, 13), (40, 13.4), (42, 16.7), (41.4, 21),
                     (42.3, 23.8), (40.8, 22), (40, 17.5)]))
    c.part("blue", [(39.5, 14.5), (41.5, 14.5), (44.4, 17.5), (42, 17.8),
                    (44, 20), (45.3, 24), (43.5, 22.5), (42, 19.4), (40, 17)],
           ("blue_light", [(39.5, 14.5), (41.4, 14.5), (43.4, 17), (42, 16.9), (40, 16)]))

    c.glyph(30, 17, {"p": "skin", "s": "skin_shadow"}, """
        ...pppp...
        .pppppppp.
        pppppppppp
        pppppppppp
        pppppppppp
        pppppppppp
        .pppppppp.
        .pppppspp.
        ..spppss..
    """)
    eye = {"l": "ink", "w": "linen", "b": "blue", "h": "eye_glint"}
    c.glyph(32, 20, eye, """
        lll
        wlh
        wbb
    """)
    c.glyph(37, 20, eye, """
        ll
        lh
        wb
    """)

    c.part("hair", [(23, 22), (22, 18, 26, 13, 31, 12.5),
                    (36, 12, 39, 13.5, 40.5, 17.5), (40, 19.3),
                    (38, 18.3), (35, 17), (31.5, 18.6), (28, 20),
                    (26, 24), (23.8, 24.5)],
           ("hair_shadow", [(34, 12.4), (38.5, 13), (41, 16), (41, 20),
                            (38, 18.5), (36.5, 15.5), (34, 15)]))

    # The diagonal fringe overlays the outside of the nearer eye.
    c.part("hair_shadow", [(29, 16.5), (35.5, 14.8), (37.2, 15.5),
                           (36.4, 18.5, 34.5, 20.2, 32.1, 22.5),
                           (32.3, 21), (30.5, 21.5), (29, 20)],
           ("hair", [(30, 16), (36.8, 15.3), (35.7, 17.7, 33.5, 20, 32.4, 21.8),
                     (32.7, 19.7), (30.7, 21), (29.5, 19)]))
    c.part("hair_shadow", [(37.5, 15.2), (39.8, 16.8), (41, 20),
                           (40, 24.7), (39.2, 23.2), (39.2, 20.5), (38.4, 18)],
           ("hair", [(38.4, 16.2), (39.8, 17.8), (40.6, 20.3), (39.9, 23.6),
                     (39.7, 20.8), (39.2, 18.5)]))

    # The cheek lock and the thin strand in front of the sleeve overlap at the temple.
    c.part("hair_shadow", [(25, 19), (27.6, 18), (27, 24.5, 27.6, 27.5, 27.5, 30.5),
                           (27.4, 34, 25.5, 36, 24.5, 38), (25, 33), (25, 28), (24, 24)],
           ("hair", [(25, 21), (26.6, 22), (26.5, 27, 27.6, 31.5, 25, 35.5), (25, 29)]))
    c.part("hair", [(28.5, 15.3), (30.8, 16.5), (29.3, 19.3, 28.6, 23, 29.5, 25),
                    (29.6, 26.8), (31, 29), (28, 27.6),
                    (25.2, 25.4, 24.5, 21.3, 25.5, 18), (27, 16)],
           ("hair_shadow", [(29.5, 16), (31, 16.7), (29.4, 20.5, 28.4, 23.3, 29.5, 25.5),
                            (31, 29), (28.7, 27.3), (27, 24.7), (27.5, 20.5)]))
    c.part("hair_shadow", [(30, 16), (32.8, 15.5), (32, 18.5),
                           (30.3, 20.8), (30.2, 22.4), (29, 21), (29, 18)],
           ("hair", [(29.5, 16), (32.3, 15.5), (31.5, 17.7), (30, 20.6), (29, 21), (29, 18)]))

    c.glyph(24, 12, {"w": "linen", "s": "linen_shadow", "b": "blue"}, """
        ......wwww....
        ...wwwwwwwws..
        ..wwwsssswwss.
        .wwwbb...bbws.
        .ssb........s.
    """)
    c.glyph(27, 21, {"s": "linen_shadow", "b": "blue"}, """
        .s
        sb
        .b
    """)


def standing():
    c = Sprite()
    halo(c)
    back_hair(c)
    legs(c)
    arm(c, 39.5, near=False)
    dress(c)
    arm(c, 28, near=True)
    neck(c)
    head(c)
    return c.image


def review(sprite):
    scale = 8
    zoom = SIZE * scale
    width = zoom + SIZE + 32
    sheet = Image.new("RGB", (width * 2, zoom + 52))
    pen = ImageDraw.Draw(sheet)
    heading = ImageFont.load_default(size=16)
    label = ImageFont.load_default(size=13)

    for index, (background, ink) in enumerate(((DARK, LIGHT), (LIGHT, DARK))):
        x = index * width
        pen.rectangle((x, 0, x + width - 1, sheet.height - 1), fill=background)
        panel = Image.new("RGBA", sprite.size, background)
        panel.alpha_composite(sprite)
        sheet.paste(panel.resize((zoom, zoom), Image.Resampling.NEAREST), (x, 40))
        sheet.paste(panel, (x + zoom + 12, 70))
        pen.text((x + 18, 14), f"{background}  /  8x", font=heading, fill=ink)
        pen.text((x + zoom + 44, 57), "1x", font=label, fill=ink, anchor="mm")
    return sheet


def main():
    OUT.mkdir(exist_ok=True)
    sprite = standing()
    sprite.save(OUT / "standing.png")
    review(sprite).save(OUT / "review.png")


if __name__ == "__main__":
    main()
