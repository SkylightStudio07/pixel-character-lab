"""Small raster kit for code-authored sprites.

A *part* is a group of filled paths, shade paths clipped to the part, 1px strokes
and typed glyphs. When a part closes it gets a 1px ink ring outside its own
silhouette, then drops onto the canvas. Paths: (x, y) is a straight vertex,
(x1, y1, x2, y2, x, y) is a cubic to (x, y). Pixels are sampled at their centres.
"""
from contextlib import contextmanager
from textwrap import dedent
from PIL import Image

SIZE = 64


def flatten(path, steps=14):
    pts = [tuple(path[0])]
    for seg in path[1:]:
        if len(seg) == 2: pts.append(tuple(seg)); continue
        (x0, y0), (x1, y1, x2, y2, x3, y3) = pts[-1], seg
        for k in range(1, steps + 1):
            t = k / steps; s = 1 - t
            pts.append((s**3 * x0 + 3 * s * s * t * x1 + 3 * s * t * t * x2 + t**3 * x3,
                        s**3 * y0 + 3 * s * s * t * y1 + 3 * s * t * t * y2 + t**3 * y3))
    return pts


def fill_mask(path):
    pts = flatten(path); edges = list(zip(pts, pts[1:] + pts[:1])); m = set()
    for y in range(SIZE):
        r = y + 0.5
        xs = sorted(x0 + (r - y0) * (x1 - x0) / (y1 - y0) for (x0, y0), (x1, y1) in edges if min(y0, y1) <= r < max(y0, y1))
        for a, b in zip(xs[::2], xs[1::2]):
            for x in range(SIZE):
                if a <= x + 0.5 < b: m.add((x, y))
    return m


def stroke_px(path):
    pts = flatten(path, 24); out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for k in range(n + 1):
            p = (int(x0 + (x1 - x0) * k / n), int(y0 + (y1 - y0) * k / n))
            if not out or out[-1] != p: out.append(p)
    # drop L-corners so lines stay 1px wide
    clean = []
    for i, p in enumerate(out):
        if 0 < i < len(out) - 1:
            a, b = out[i - 1], out[i + 1]
            if abs(a[0] - b[0]) == 1 and abs(a[1] - b[1]) == 1 and (p[0] == a[0] or p[1] == a[1]) and clean and clean[-1] == a: continue
        clean.append(p)
    return clean


class Sprite:
    def __init__(self, palette):
        self.pal = {k: tuple(bytes.fromhex(v[1:])) + (255,) for k, v in palette.items()}
        self.px = {}            # canvas
        self.cur = None; self.dy = 0

    @contextmanager
    def part(self, ink=None, soft=None, over=(), dy=0):
        """ink: ring colour around this part. Where the ring lands on a canvas pixel whose colour is in
        `over` (same material underneath), the softer colour `soft` is used instead, so parts of one
        material separate with a quiet line while the silhouette keeps the strong ink."""
        self.cur = {}; self.dy = dy
        yield self
        cur, self.cur = self.cur, None; self.dy = 0
        if ink:
            same = {self.pal[c] for c in over}
            smap = {self.pal[k]: self.pal[v] for k, v in soft.items()} if isinstance(soft, dict) else None   # soft per material underneath
            ring = {(x + dx, y + dy_) for (x, y) in cur for dx, dy_ in ((1, 0), (-1, 0), (0, 1), (0, -1))} - set(cur)
            for p in ring:
                if 0 <= p[0] < SIZE and 0 <= p[1] < SIZE:
                    if smap is not None: self.px[p] = smap.get(self.px.get(p), self.pal[ink])
                    else: self.px[p] = self.pal[soft] if soft and self.px.get(p) in same else self.pal[ink]
        self.px.update(cur)

    def _sh(self, path):
        return [tuple(v + (self.dy if i % 2 else 0) for i, v in enumerate(seg)) for seg in path]

    def fill(self, colour, path):
        for p in fill_mask(self._sh(path)): self.cur[p] = self.pal[colour]

    def shade(self, colour, path):
        for p in fill_mask(self._sh(path)):
            if p in self.cur: self.cur[p] = self.pal[colour]

    def line(self, colour, path, clip=True):
        for p in stroke_px(self._sh(path)):
            if not clip or p in self.cur: self.cur[p] = self.pal[colour]

    def glyph(self, x, y, keys, rows, clip=False):
        rows = [r.strip() for r in dedent(rows).strip('\n').splitlines()]
        for j, row in enumerate(rows):
            assert len(row) == len(rows[0]), (row, len(row))
            for i, ch in enumerate(row):
                if ch == '.': continue
                p = (x + i, y + j + self.dy)
                if clip and p not in self.cur: continue
                self.cur[p] = self.pal[keys[ch]]

    def erase(self, path):
        for p in fill_mask(self._sh(path)): self.cur.pop(p, None)

    def image(self):
        im = Image.new('RGBA', (SIZE, SIZE)); px = im.load()
        for (x, y), c in self.px.items():
            if 0 <= x < SIZE and 0 <= y < SIZE: px[x, y] = c
        return im


def zoom_pair(sprite_img, ref_img, path, scale=9, bg=(190, 226, 251, 255), crop=None):
    tiles = [sprite_img, ref_img]
    if crop: tiles = [t.crop(crop) for t in tiles]
    w, h = tiles[0].size
    sheet = Image.new('RGBA', (w * scale * 2 + w * 3, h * scale), bg)
    for i, t in enumerate(tiles):
        tile = Image.new('RGBA', (w, h), bg); tile.alpha_composite(t.convert('RGBA'))
        sheet.alpha_composite(tile.resize((w * scale, h * scale), Image.Resampling.NEAREST), (i * w * scale, 0))
        sheet.alpha_composite(tile, (w * scale * 2 + w, 8 + i * (h + 8)))
        sheet.alpha_composite(tile.resize((w * 2, h * 2), Image.Resampling.NEAREST), (w * scale * 2 + w // 2, 2 * h + 24 + i * (2 * h + 8)))
    sheet.convert('RGB').save(path)
