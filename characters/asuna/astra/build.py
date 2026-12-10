"""Asuna standing study. Paths define volumes, glyphs define small details."""

import argparse
from dataclasses import dataclass
from math import ceil, cos, floor, radians, sin
from pathlib import Path
from textwrap import dedent

from PIL import Image, ImageChops, ImageDraw


HERE = Path(__file__).resolve().parent
SIZE = 64
UPPER_ARM_LENGTH = 3.6
FOREARM_LENGTH = 3.4
HAND_LENGTH = 1.8
PALETTE = {
    "hair_ink": "#392b34",
    "hair_deep": "#574348",
    "hair_shadow": "#7c645c",
    "hair_body": "#ac9077",
    "hair_light": "#d5bf9f",
    "hair_glint": "#f1dfbd",
    "skin_ink": "#a55c53",
    "skin_shadow": "#eb9d7f",
    "skin": "#ffe0c8",
    "blush": "#ef9c9b",
    "mouth": "#9c4b54",
    "dress_ink": "#161320",
    "dress_shadow": "#322b41",
    "dress_body": "#504761",
    "dress_light": "#82738d",
    "white_shadow": "#9292a8",
    "white_mid": "#dad8e4",
    "white": "#fff9f2",
    "blue_ink": "#164252",
    "blue": "#157d98",
    "blue_light": "#65def0",
    "halo": "#37c1de",
    "halo_light": "#91e9ef",
    "lash": "#0d0a16",
    "pupil": "#101b31",
    "catchlight": "#ffffff",
    "sclera": "#fffafa",
    "iris_deep": "#183950",
    "iris": "#217c9d",
    "iris_light": "#4abacd",
}


class Canvas:
    def __init__(self):
        self.image = Image.new("RGBA", (SIZE, SIZE))

    def shape(self, color, path, *shades):
        """Paint a closed silhouette and clip its painted shade shapes to it."""
        mask = path_mask(path)
        self.image.alpha_composite(paint_shape(color, mask, shades))

    def capsule(self, color, start, end, radius):
        """Fill a rounded segment at pixel centers."""
        x0, y0 = start
        x1, y1 = end
        dx, dy = x1 - x0, y1 - y0
        length_squared = dx * dx + dy * dy or 1
        radius_squared = radius * radius
        left = max(0, floor(min(x0, x1) - radius))
        top = max(0, floor(min(y0, y1) - radius))
        right = min(SIZE, ceil(max(x0, x1) + radius))
        bottom = min(SIZE, ceil(max(y0, y1) + radius))
        pixel = rgb(color) + (255,)
        for y in range(top, bottom):
            for x in range(left, right):
                px, py = x + 0.5 - x0, y + 0.5 - y0
                t = max(0, min(1, (px * dx + py * dy) / length_squared))
                if (px - dx * t)**2 + (py - dy * t)**2 <= radius_squared:
                    self.image.putpixel((x, y), pixel)

    def glyph(self, x, y, colors, pattern):
        """Place individual pixels where a path would be harder to tune."""
        for dy, row in enumerate(dedent(pattern).strip().splitlines()):
            for dx, key in enumerate(row):
                if key != ".":
                    self.image.putpixel((x + dx, y + dy), rgb(colors[key]) + (255,))


def rgb(color):
    return tuple(bytes.fromhex(PALETTE[color][1:]))


def paint_shape(color, mask, shades):
    part = Image.new("RGBA", mask.size, PALETTE[color])
    for shade, outline in shades:
        part.paste(PALETTE[shade], (0, 0, SIZE, SIZE), path_mask(outline))
    part.putalpha(mask)
    return part


def path_mask(path):
    """Scan-convert a closed path at pixel centers. Pairs are straight edges.

    A group of six coordinates is a cubic (two handles, then the endpoint).
    """
    points = [path[0]]
    for segment in path[1:]:
        if len(segment) == 2:
            points.append(segment)
            continue
        start = points[-1]
        first, second, end = segment[:2], segment[2:4], segment[4:]
        for step in range(1, 17):
            t = step / 16
            s = 1 - t
            points.append(tuple(
                s**3 * a + 3 * s**2 * t * b + 3 * s * t**2 * c + t**3 * d
                for a, b, c, d in zip(start, first, second, end)
            ))
    edges = tuple(zip(points, points[1:] + points[:1]))
    mask = Image.new("L", (SIZE, SIZE))
    pen = ImageDraw.Draw(mask)
    for y in range(SIZE):
        row = y + 0.5
        crossings = sorted(
            x0 + (row - y0) * (x1 - x0) / (y1 - y0)
            for (x0, y0), (x1, y1) in edges
            if min(y0, y1) <= row < max(y0, y1)
        )
        for left, right in zip(crossings[::2], crossings[1::2]):
            span = [x for x in range(SIZE) if left <= x + 0.5 < right]
            if span:
                pen.line((span[0], y, span[-1], y), fill=255)
    return mask


@dataclass(frozen=True)
class Lock:
    name: str
    root_y: float
    tip_y: float
    color: str
    path: tuple[tuple[float, ...], ...]
    shades: tuple[tuple[str, tuple[tuple[float, ...], ...]], ...] = ()
    # Light direction and the stretch of edge that can cast onto a lower lock.
    contact: tuple[int, int, float, float] | None = None

    def bend(self, x, y, tip):
        t = max(0, min(1, (y - self.root_y) / (self.tip_y - self.root_y)))
        weight = t * t * (3 - 2 * t)
        return x + weight * tip[0], y + weight * tip[1]

    def move(self, path, tip):
        moved = []
        for segment in path:
            points = zip(segment[::2], segment[1::2])
            moved.append(tuple(v for x, y in points for v in self.bend(x, y, tip)))
        return tuple(moved)


CARDINAL = ((0, -1), (1, 0), (0, 1), (-1, 0))


def hair_layer(locks, tips, style):
    layer = Image.new("RGBA", (SIZE, SIZE))
    for lock in locks:
        tip = tips.get(lock.name, (0, 0))
        mask = path_mask(lock.move(lock.path, tip))
        if style == "rings":
            apply_ring(layer, mask)
        elif style == "volume" and lock.contact:
            cast_contact(layer, mask, lock, tip)
        if style == "ids":
            strand = Image.new("RGBA", layer.size, PART_COLORS[lock.name])
            strand.putalpha(mask)
        else:
            shades = [(tone, lock.move(path, tip)) for tone, path in lock.shades]
            strand = paint_shape(lock.color, mask, shades)
        layer.alpha_composite(strand)
    if style == "volume":
        shade_hair_edge(layer)
    return layer


def cast_contact(layer, mask, lock, tip):
    """Cast on visible hair beneath this lock, over the selected bit of edge."""
    dx, dy, start, end = lock.contact
    shifted = Image.new("L", mask.size)
    shifted.paste(mask, (dx, dy))
    overlap = ImageChops.multiply(
        ImageChops.subtract(shifted, mask), layer.getchannel("A")
    )
    bounds = overlap.getbbox()
    if bounds is None:
        return
    start, end = (lock.bend(0, y, tip)[1] + dy for y in (start, end))
    lit = {rgb("hair_body"), rgb("hair_light"), rgb("hair_glint")}
    pixels = layer.load()
    for y in range(bounds[1], bounds[3]):
        if start <= y + 0.5 < end:
            for x in range(bounds[0], bounds[2]):
                if overlap.getpixel((x, y)):
                    tone = "hair_shadow" if pixels[x, y][:3] in lit else "hair_deep"
                    pixels[x, y] = rgb(tone) + (255,)


def apply_ring(layer, mask):
    """Comparison: the same filled locks with a soft ring over other hair."""
    ring = Image.new("L", mask.size)
    for dx, dy in CARDINAL:
        shifted = Image.new("L", mask.size)
        shifted.paste(mask, (dx, dy))
        ring = ImageChops.lighter(ring, shifted)
    ring = ImageChops.subtract(ring, mask)
    covered = ImageChops.multiply(ring, layer.getchannel("A"))
    layer.paste(PALETTE["hair_ink"], (0, 0, SIZE, SIZE), ImageChops.subtract(ring, covered))
    layer.paste(PALETTE["hair_deep"], (0, 0, SIZE, SIZE), covered)


def shade_hair_edge(layer):
    """Use the assembled boundary and keep the original footprint of the tips."""
    mask = layer.getchannel("A")
    pixels = layer.load()
    left, top, right, bottom = mask.getbbox()
    for y in range(top, bottom):
        for x in range(left, right):
            if not mask.getpixel((x, y)):
                continue
            exposed = [
                not (0 <= x + dx < SIZE and 0 <= y + dy < SIZE)
                or not mask.getpixel((x + dx, y + dy))
                for dx, dy in CARDINAL
            ]
            north, east, south, west = exposed
            if south or east:
                tone = "hair_deep" if (north and south) or (east and west) else "hair_ink"
                pixels[x, y] = rgb(tone) + (255,)
            elif (north or west) and pixels[x, y][:3] == rgb("hair_deep"):
                pixels[x, y] = rgb("hair_ink") + (255,)


def halo(c):
    c.glyph(31, 3, {"a": "halo", "b": "halo_light"}, """
        ....aaaaaaa.......
        ..aabbbbbbaa......
        .abbb.....bbaa....
        ab..aaaaa...bba...
        a..aabbbbaa..baa..
        ..ab......ba..ba..
        .ab..aaa...ba..ba.
        .a..abbba...ba.ba.
        .a..ab..ba..ba..aa
        .a..ab..ba...a..ba
        .ba..abba..bba....
        ..ba......bba..ba.
        ...baaaaabba...ba.
        ....bbbb.....bba..
        ..........bbbaa...
        ......aaaaaa......
    """)


BACK_LOCKS = (
    Lock("nape", 17, 43, "hair_deep", (
        (25, 16), (35, 12, 44, 15, 44, 25), (41, 34, 43, 39, 42, 43),
        (37, 44, 27, 44, 22, 43), (19, 42, 23, 36, 22, 32),
        (20, 25, 19, 20, 25, 16),
    )),
    Lock("back_far_inner", 25, 48, "hair_shadow", (
        (25, 25), (28, 30, 25, 36, 24, 40), (23, 44, 22, 46, 25, 47.6),
        (20, 48, 18.8, 45.9, 19, 42.8), (18, 39, 23, 35, 23, 31),
        (22, 28, 24, 26, 25, 25),
    ), (("hair_deep", (
        (26, 28), (26, 36, 22, 41, 22, 44), (22, 46, 23, 47, 25, 48),
        (20, 48), (19, 43, 20, 41, 24, 34),
    )), ("hair_body", (
        (23, 36), (21.5, 39, 20.9, 42, 21.2, 44.1),
        (20.1, 45.1), (18.8, 40, 21.3, 38, 23, 36),
    )))),
    Lock("back_near_outer", 19, 49, "hair_shadow", (
        (39, 19), (46, 19, 43.6, 29, 46.8, 34.4),
        (51.5, 40, 52.2, 46.4, 45.2, 49.0),
        (49.1, 45.3, 47.5, 41.6, 44.9, 39.0),
        (41.6, 35.7, 42.3, 29.5, 40.5, 26.1),
    ), (("hair_body", (
        (42.5, 24), (45.2, 31, 44.6, 33, 48.2, 37),
        (50.1, 40, 51, 44, 48, 46.5), (49.7, 42, 46, 40, 44.6, 37.1),
        (42.4, 34.8, 42.6, 28.5, 42.5, 24),
    )), ("hair_deep", (
        (41.7, 27.5), (43.9, 31.7, 43.4, 35, 46.7, 38.5),
        (48, 40.3, 48.8, 42.3, 48.2, 44), (45, 41), (40.2, 33),
    )))),
    Lock("back_far_outer", 22, 47, "hair_body", (
        (24.5, 22), (26, 30.4, 22.8, 35.3, 19.5, 39.1),
        (16.5, 42.5, 16.4, 45.1, 20, 46.8), (16, 47.5, 12.7, 45.8, 13.6, 42.2),
        (14.2, 37.5, 20.4, 33.8, 20, 28.8), (19, 26, 21, 23, 24.5, 22),
    ), (("hair_shadow", (
        (23.8, 24), (25.5, 32.2, 20.4, 37.2, 18.1, 40.4),
        (16.4, 43.2, 16.2, 45, 20, 47), (15.2, 46.5, 14.9, 44, 15.7, 42),
        (17.1, 38.7, 22.0, 34.6, 22.2, 30.1),
    )), ("hair_light", (
        (19.0, 35.1), (18.0, 37.3, 15.6, 39.3, 14.7, 41.9),
        (14.4, 39, 16.8, 36.6, 19.0, 35.1),
    ))), (1, 1, 34, 42)),
    Lock("back_near_inner", 24, 47, "hair_body", (
        (39.5, 24), (45.1, 27.5, 41.2, 34.4, 45.3, 38.4),
        (49.5, 43.6, 44.9, 47.4, 39.0, 48.1),
        (42.9, 44.9, 42.9, 42.4, 41, 40), (36.5, 34.5, 40.9, 29.9, 39.5, 24),
    ), (("hair_shadow", (
        (40.1, 28), (40.9, 33, 40.8, 35.1, 43.3, 38.5),
        (46, 42.1, 44.8, 44.8, 40, 47.6), (43.2, 42.7, 40.1, 41.6, 38.5, 39.6),
        (36.6, 33.2), (39.1, 27.5),
    )), ("hair_light", (
        (42.5, 34), (42.8, 36.3, 44.2, 37.4, 45.3, 39.4),
        (45.8, 40.6), (43.4, 39.5, 41.8, 36.5, 42.5, 34),
    ))), (1, 1, 32.5, 42.5)),
)


FRONT_LOCKS = (
    Lock("crown", 12, 24, "hair_body", (
        (19.5, 23), (18.9, 17.1, 22.3, 13.4, 27.8, 12.3),
        (34, 10.5, 42, 13.5, 43.2, 20.9),
        (43.8, 22.3, 42.7, 25.5, 41.2, 26.5),
        (37, 22.3, 35.1, 22, 31.4, 22.3), (26, 22, 24.2, 24, 21.8, 26),
    ), (("hair_light", (
        (20.2, 20.6), (23, 16.3, 29.9, 12.9, 34.9, 14.4),
        (33.8, 16.2), (26.5, 15.4, 22.7, 18.3, 20.2, 20.6),
    )),)),
    Lock("temple_near", 16, 33, "hair_shadow", (
        (37.7, 16), (42.3, 16, 43.7, 20.6, 42.9, 25.3),
        (42.6, 29, 40.7, 31.8, 37.9, 33.5), (39.7, 29.6, 38.5, 26.6, 38, 22),
    ), (("hair_body", (
        (38.5, 17.9), (42.5, 19.2, 42.9, 24.4, 41.5, 27.2),
        (40.1, 27.8), (41.5, 21.5, 39.4, 20.3, 38.5, 17.9),
    )),)),
    Lock("temple_far", 16, 34, "hair_body", (
        (25.5, 15.2), (20.8, 15.2, 17.8, 21.2, 18.8, 27),
        (19.3, 31.5, 22.9, 34.5, 25.5, 33.2), (21.6, 31.6, 21.2, 29.1, 21.7, 26.4),
        (23.4, 22.9, 26.9, 19.5, 25.5, 15.2),
    ), (("hair_shadow", (
        (21.1, 20.8), (19.2, 25.8, 19.7, 31.2, 25.5, 33.2),
        (22.8, 33.9), (17.8, 31.4, 17.9, 25.8, 20.9, 20.8),
    )), ("hair_light", (
        (22.4, 18.6), (22.1, 21.5, 19.9, 22.2, 19.3, 25.3),
        (19.1, 22.7, 20.3, 20.2, 22.4, 18.6),
    )))),
    Lock("fringe_far", 15, 27, "hair_shadow", (
        (29.8, 14.8), (26.5, 16.4, 22.2, 18.6, 21.7, 23),
        (21.4, 24.7, 21.7, 25.3, 22.2, 26.2), (23.5, 24.0, 26.7, 23.2, 28.6, 20.7),
        (29.8, 19.1, 29.8, 16.9, 29.8, 14.8),
    ), (("hair_body", (
        (29.2, 15.3), (25.2, 17.1, 22.7, 18.9, 22.5, 24.3),
        (24.7, 22.3, 27.8, 20.1, 29.2, 15.3),
    )), ("hair_light", (
        (26.5, 16.5), (25, 18.6, 23.6, 18.9, 23, 20.8),
        (22.5, 19.7), (23.4, 17.6, 25, 17.5, 26.5, 16.5),
    ))), (1, 1, 19, 22)),
    Lock("fringe_near", 15, 25, "hair_body", (
        (34.1, 14.6), (38.3, 14.8, 40.9, 18.4, 40.7, 21.6),
        (40.4, 23.8, 39.4, 24.4, 39.6, 25.8), (37.1, 24.1, 36.8, 22.9, 36.0, 21.5),
        (34.8, 19.8, 33.4, 18.2, 34.1, 14.6),
    ), (("hair_shadow", (
        (37.6, 16.2), (40.9, 18.3, 41.1, 23.1, 39.6, 25.8),
        (38.0, 24.3), (39.6, 20.7, 39.2, 18.8, 37.6, 16.2),
    )), ("hair_light", (
        (35.5, 15.8), (38.3, 16.2, 38.8, 18.3, 39.1, 19.7),
        (37.5, 19.0), (36.3, 17.5, 35.8, 17.0, 35.5, 15.8),
    ))), (1, 1, 19, 24)),
    Lock("fringe_middle", 14, 28, "hair_body", (
        (34.9, 14.2), (35.5, 18.3, 32.5, 21.1, 31.2, 23.8),
        (30.5, 25.2, 30.7, 27.1, 30, 28.1), (29.1, 25.9, 28.7, 24.1, 28.9, 22.5),
        (29.2, 18.5, 31.9, 14.7, 34.9, 14.2),
    ), (("hair_shadow", (
        (35.0, 15.2), (35.6, 18.2, 32.4, 21.9, 31.2, 24),
        (30.6, 25.7, 30.5, 27, 30, 28.1), (29.2, 25.7),
        (29.5, 22.5, 32.6, 19.6, 35, 15.2),
    )), ("hair_light", (
        (33.9, 14.7), (33.6, 17.7, 31.5, 19.5, 29.7, 20.5),
        (30.7, 17.2, 32.2, 15.2, 33.9, 14.7),
    ))), (-1, 1, 19.5, 25.5)),
    Lock("fringe_sweep", 15, 26, "hair_body", (
        (32.6, 14.3), (33.8, 17.3, 30.2, 20.4, 28.1, 22.0),
        (26.4, 23.3, 25.8, 25.1, 24.3, 25.9),
        (24.0, 22.2, 24.8, 19.9, 26.6, 17.4), (28.1, 15.1, 30.1, 14.5, 32.6, 14.3),
    ), (("hair_shadow", (
        (33.2, 15.5), (33.2, 18.4, 29.7, 21.1, 27.4, 22.8),
        (26.5, 23.9, 25.6, 25.0, 24.3, 26), (24.3, 24.0),
        (25.2, 22.5, 29.2, 21.2, 33.2, 15.5),
    )), ("hair_light", (
        (30.9, 15.2), (30.3, 17.9, 27.1, 18.9, 25.2, 21.1),
        (25.6, 18.5, 27.7, 16.0, 30.9, 15.2),
    )), ("hair_glint", (
        (29.2, 16.2), (28.6, 17.5, 27.1, 18.1, 26.4, 18.9),
        (26.6, 17.9, 27.5, 16.7, 29.2, 16.2),
    ))), (1, 1, 17.5, 24)),
)


PART_COLORS = {
    "nape": "#51536c",
    "back_far_inner": "#a878ad",
    "back_near_outer": "#619fba",
    "back_far_outer": "#eb996b",
    "back_near_inner": "#74baa4",
    "crown": "#8e729e",
    "temple_near": "#76a9af",
    "temple_far": "#b180ab",
    "fringe_far": "#62b4c8",
    "fringe_near": "#de92aa",
    "fringe_middle": "#e6c376",
    "fringe_sweep": "#d9896b",
}


def advance(point, angle, length):
    angle = radians(angle)
    return point[0] + length * cos(angle), point[1] + length * sin(angle)


def arm_joints(shoulder, upper_angle, forearm_angle):
    elbow = advance(shoulder, upper_angle, UPPER_ARM_LENGTH)
    wrist = advance(elbow, forearm_angle, FOREARM_LENGTH)
    return shoulder, elbow, wrist


def arm(c, shoulder, upper_angle, forearm_angle, far=False):
    shoulder, elbow, wrist = arm_joints(shoulder, upper_angle, forearm_angle)
    fingers = advance(wrist, forearm_angle, HAND_LENGTH)
    cuff = advance(wrist, forearm_angle, -0.9)
    palm = advance(wrist, forearm_angle, 0.15)
    c.capsule("dress_ink", elbow, wrist, 1.45)
    c.capsule("skin_shadow", elbow, wrist, 0.69)
    c.capsule("dress_ink", shoulder, elbow, 1.95)
    c.capsule("dress_shadow" if far else "dress_body", shoulder, elbow, 1.23)
    sleeve_top = advance(shoulder, upper_angle - 90, 0.48)
    sleeve_end = advance(sleeve_top, upper_angle, UPPER_ARM_LENGTH * 0.72)
    c.capsule("dress_body" if far else "dress_light", sleeve_top, sleeve_end, 0.59)
    c.capsule("dress_ink", cuff, fingers, 1.76)
    c.capsule("white_mid", cuff, fingers, 0.92)
    c.capsule("white", palm, fingers, 0.85)


def outfit(c):
    # Left-facing toes, with the rear foot one row higher.
    c.glyph(26, 42, {
        "x": "dress_ink", "d": "dress_light", "m": "white_mid", "w": "white",
        "s": "skin", "o": "skin_ink",
    }, """
        ...oxxx.xxxx...
        ..xssso.xssox..
        ..xssx..xssx...
        ..xwmx...xwx...
        ..xwmx...xwmx..
        ..xwwx...xwmx..
        ..xwmx..xwwmx..
        .xxddx..xdddx..
        .xdddx..xxxx...
        ..xxx..........
    """)
    c.shape("dress_ink", (
        (28, 35), (32, 34), (38, 36), (38, 40), (40, 43), (38, 46),
        (32, 46), (25, 45), (25, 43), (27, 40),
    ), ("dress_shadow", (
        (29, 36), (36, 36), (37, 40), (39, 43), (37, 45), (30, 45), (26, 44),
    )), ("dress_body", (
        (28, 38), (31, 39), (29, 43), (27, 43),
    )), ("dress_body", (
        (35, 38), (36, 38), (38, 44), (36, 44),
    )))
    c.glyph(25, 42, {
        "b": "blue", "a": "blue_light", "x": "dress_ink",
        "m": "white_mid", "w": "white",
    }, """
        ............bb.
        .bbb....bbaabb.
        .wmwbaaabwwmwx.
        ..xxxwmwmmwxx..
        .....xxxxxx....
    """)
    c.shape("dress_ink", (
        (24, 34), (25, 32), (28, 31), (34, 31), (37, 32), (39, 35),
        (38, 37), (36, 37), (36, 40), (31, 41), (27, 39), (26, 36),
    ), ("dress_body", (
        (25, 34), (28, 32), (33, 32), (37, 33), (38, 35), (36, 36),
        (35, 39), (31, 40), (28, 38), (27, 35),
    )))
    c.shape("white_shadow", (
        (27, 35), (31, 34), (34, 36), (32.5, 39), (34, 42), (32.7, 44),
        (28, 44), (25.8, 42), (28, 39),
    ), ("white", (
        (28, 35), (32, 35), (33, 36), (31.5, 39), (33, 42), (32, 43),
        (28, 43), (26.8, 42), (29, 39),
    )), ("white_mid", (
        (28, 38), (31, 38), (33, 37), (32, 39), (29, 40), (28, 42), (26, 42),
    )))
    # Both bones have the same lengths in the raised and lowered arms.
    arm(c, (26.0, 33.5), 173, -146, far=True)
    arm(c, (36.5, 33.5), 62, 120)
    c.glyph(27, 32, {
        "b": "blue_ink", "t": "blue", "a": "blue_light",
        "s": "skin", "o": "skin_shadow", "w": "white",
    }, """
        ..ooo...
        .wsssw..
        .ttaatt.
        .btatb..
        ...ttb..
        ..bt....
    """)


def face(c):
    c.shape("skin_ink", (
        (22, 22), (25, 17, 35, 17, 39, 22), (40.2, 25.4, 39, 28.1, 37.2, 29.4),
        (35.3, 30.9, 32.9, 32.4, 30.7, 32.7), (28.3, 33, 26.4, 32.5, 24.5, 31),
        (22.2, 29.1, 21.5, 27, 22, 22),
    ), ("skin", (
        (22.8, 22), (28, 17, 36, 19, 38.5, 23), (39.3, 25.6, 38.1, 28, 36.6, 29),
        (34.8, 30.3, 32.7, 31.7, 30.5, 31.9), (28.4, 32.3, 26.5, 31.7, 25.1, 30.4),
        (23.2, 28.8, 22.1, 26.3, 22.8, 22),
    )), ("skin_shadow", (
        (21, 23), (25, 19, 34, 19, 38, 20), (40, 23), (39, 25),
        (36, 23.4), (34.9, 21), (31.2, 24.5), (29.7, 26.7), (28.5, 24.7),
        (25, 25.6), (21, 27),
    )), ("skin_shadow", (
        (38, 25), (39.6, 24.5), (38.6, 28.5), (34.4, 31), (31.2, 32.3),
        (33.4, 30.1), (36.6, 28.7),
    )))
    eye = {
        "l": "lash", "p": "pupil", "h": "catchlight", "w": "sclera",
        "d": "iris_deep", "i": "iris", "a": "iris_light",
    }
    # Both irises sit on the left, with a continuous sclera on the right.
    c.glyph(22, 25, eye, """
        ..llll.
        .llllll
        .lphdww
        ..dpdww
        ..iaiw.
    """)
    c.glyph(31, 24, eye, """
        ..llll..
        .lllllll
        .lphdwww
        ..dpdww.
        ..iaiww.
    """)
    c.glyph(25, 29, {"p": "blush", "m": "mouth", "s": "skin_shadow"}, """
        ..........p
        p.ms.......
    """)


def headdress(c):
    c.glyph(36, 15, {
        "d": "blue_ink", "t": "blue", "a": "blue_light",
    }, """
        ....dd......
        ...dattd....
        ....ddatd...
        .....dtdd...
        .....dat....
        ......dat...
        ......dta...
        .......dta..
        .......dta..
        ........dt..
    """)
    c.glyph(36, 21, {
        "x": "dress_ink", "d": "blue_ink", "t": "blue", "a": "blue_light",
        "m": "white_mid", "w": "white",
    }, """
        ....x.
        ...xmx
        ...xwwx
        ...xwtx
        ...watx
        ..xwatx
        ..xatd.
        ..xdd..
    """)
    c.glyph(20, 10, {
        "x": "dress_shadow", "d": "blue_ink", "t": "blue",
        "m": "white_mid", "s": "white_shadow", "w": "white",
    }, """
        ........xxx.........
        ....xx.xwwwx.xx.....
        ...xwwxwwmwxwwwx....
        ..xwwmwwmmtwmmwwx...
        .xwmmwtttddddtmwwx..
        .xmmttdd.....ddtwmx.
        xwmtd..........dtmx.
        xstd............dx..
        .xd.................
    """)


def standing(tips=None, hair_style="volume"):
    canvas = Canvas()
    tips = {} if tips is None else tips
    halo(canvas)
    canvas.image.alpha_composite(hair_layer(BACK_LOCKS, tips, hair_style))
    outfit(canvas)
    face(canvas)
    canvas.image.alpha_composite(hair_layer(FRONT_LOCKS, tips, hair_style))
    headdress(canvas)
    return canvas.image


def review(sprite, path):
    """Compare identical hair shapes with two treatments, then show part ownership."""
    background = (190, 226, 251, 255)
    tiles = [
        ("Astra R3 / contact shadows", sprite),
        ("Same locks / soft rings", standing(hair_style="rings")),
        ("Hair part IDs", standing(hair_style="ids")),
    ]
    scale = 8
    column = SIZE * scale
    sheet = Image.new("RGB", (column * len(tiles), column + 146), background[:3])
    pen = ImageDraw.Draw(sheet)
    for index, (label, tile) in enumerate(tiles):
        x = index * column
        panel = Image.new("RGBA", (SIZE, SIZE), background)
        panel.alpha_composite(tile)
        sheet.paste(panel.resize((column, column), Image.Resampling.NEAREST), (x, 18))
        sheet.paste(panel.resize((SIZE * 2, SIZE * 2), Image.Resampling.NEAREST), (x + 122, column + 14))
        sheet.paste(panel, (x + 271, column + 41))
        pen.text((x + column // 2, 12), label, fill=(40, 35, 51), anchor="mm")
    sheet.save(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draft", help="Keep a numbered review in the drafts directory")
    args = parser.parse_args()
    out = HERE / ("drafts" if args.draft else "out")
    out.mkdir(exist_ok=True)
    tag = f"-{args.draft}" if args.draft else ""
    sprite = standing()
    sprite.save(out / f"standing{tag}.png")
    review(sprite, out / f"review{tag}.png")


if __name__ == "__main__":
    main()
