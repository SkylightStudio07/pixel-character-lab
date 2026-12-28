"""Pixel rig: hand-drawn text grids laid along curves, plus rope physics for hair and cloth.

  stamp(...)   copy a grid as it is (faces, props that never turn), with an optional whole-pixel row shear
  skin(...)    lay a grid along a polyline: grid rows run along the line, columns run across it.
               Each output pixel takes the colour most of its 25 samples land on, so there is no blending
               and no colour outside the palette.
  lock(...)    one tapered lock of hair along a line, lit from one side, with a dark cut beside it
  Rope         verlet chain pinned at one end; gives hair and cloth their delay, overshoot and whip
  save_clip    frames with their own durations -> GIF, numbered PNGs, one sheet and a JSON

Column direction: for a line going straight down, higher columns are to the right (the front of a
character facing right). For a line going right, higher columns are up.
"""
import json
from math import atan2, cos, degrees, hypot, pi, radians, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

SUB = 5
OFF = (np.arange(SUB) + .5) / SUB


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def rows_of(text):
    r = text.strip('\n').split('\n'); w = max(map(len, r))
    return [x.ljust(w, '.') for x in r]


def down(angle, length, start=(0, 0)):
    """Point `length` away from start; angle 0 is straight down, positive swings forward (right)."""
    a = radians(angle)
    return start[0] + length * sin(a), start[1] + length * cos(a)


def curve(pts, n=5):
    """Round the inner joints a little so a bent limb has a knee, not a crack."""
    if len(pts) < 3: return [tuple(p) for p in pts]
    out = [tuple(pts[0])]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        la, lc = hypot(b[0] - a[0], b[1] - a[1]), hypot(c[0] - b[0], c[1] - b[1]); r = min(la, lc) * .35
        p = (b[0] + (a[0] - b[0]) * r / max(la, 1e-6), b[1] + (a[1] - b[1]) * r / max(la, 1e-6))
        q = (b[0] + (c[0] - b[0]) * r / max(lc, 1e-6), b[1] + (c[1] - b[1]) * r / max(lc, 1e-6))
        for k in range(n + 1):
            t = k / n
            out.append(tuple((1 - t) ** 2 * p[i] + 2 * t * (1 - t) * b[i] + t * t * q[i] for i in (0, 1)))
    return out + [tuple(pts[-1])]


class Sheet:
    """RGBA canvas with a palette. `remap` swaps palette letters (far limbs use darker ones)."""

    def __init__(self, size, palette):
        self.w, self.h = size; self.keys = list(palette)
        self.lut = np.array([(0, 0, 0, 0)] + [rgb(palette[k]) for k in self.keys], np.uint8)
        self.a = np.zeros((self.h, self.w), np.int16)

    def codes(self, rows, remap=None):
        m = {k: i + 1 for i, k in enumerate(self.keys)}; remap = remap or {}
        return np.array([[0 if c == '.' else m[remap.get(c, c)] for c in r] for r in rows], np.int16)

    def stamp(self, rows, x, y, shear=0., remap=None, pivot=None):
        """shear: columns moved per row above the pivot row (default: the bottom row)."""
        g = self.codes(rows, remap); pivot = len(g) - 1 if pivot is None else pivot
        for j, r in enumerate(g):
            yy = round(y) + j; dx = round(x) + round((pivot - j) * shear)
            if 0 <= yy < self.h:
                for i, c in enumerate(r):
                    if c and 0 <= dx + i < self.w: self.a[yy, dx + i] = c

    def line(self, a, b, tone):
        """An unbroken line one pixel wide, only over what is already drawn: straps, belts and laces that a turned grid would tear."""
        n = max(1, int(np.ceil(max(abs(b[0] - a[0]), abs(b[1] - a[1]))))); k = self.keys.index(tone) + 1
        for i in range(n + 1):
            x, y = int(np.floor(a[0] + (b[0] - a[0]) * i / n)), int(np.floor(a[1] + (b[1] - a[1]) * i / n))
            if 0 <= x < self.w and 0 <= y < self.h and self.a[y, x]: self.a[y, x] = k

    def skin(self, rows, pts, remap=None, bend=True, flip=False, stretch=True):
        g = self.codes(rows, remap); L, W = g.shape
        if flip: g = g[:, ::-1]
        p = np.array(curve(pts) if bend else pts, float); a, b = p[:-1], p[1:]
        seg = b - a; ln = np.maximum(np.hypot(seg[:, 0], seg[:, 1]), 1e-6); cum = np.concatenate([[0], np.cumsum(ln)])
        k = L / cum[-1] if stretch else 1.
        m = W / 2 + 1; x0, y0 = np.floor(p.min(0) - m).astype(int); x1, y1 = np.ceil(p.max(0) + m).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, self.w), min(y1, self.h)
        if x1 <= x0 or y1 <= y0: return
        gx = (np.arange(x0, x1)[:, None] + OFF).ravel(); gy = (np.arange(y0, y1)[:, None] + OFF).ravel()
        X, Y = np.meshgrid(gx, gy); best = np.full(X.shape, 1e9); S = np.full(X.shape, -1.); D = np.zeros(X.shape)
        for i in range(len(ln)):
            ux, uy = seg[i] / ln[i]; rx, ry = X - a[i, 0], Y - a[i, 1]; t = rx * ux + ry * uy
            lo = -1e9 if i == 0 else 0; hi = 1e9 if i == len(ln) - 1 else ln[i]
            tc = np.clip(t, lo, hi); ex, ey = rx - tc * ux, ry - tc * uy; d = ex * ex + ey * ey
            w = d < best; best = np.where(w, d, best); S = np.where(w, cum[i] + tc, S)
            side = rx * uy - ry * ux
            D = np.where(w, np.sqrt(d) * np.sign(side), D)
        r, c = np.floor(S * k).astype(int), np.floor(D + W / 2).astype(int)
        ok = (r >= 0) & (r < L) & (c >= 0) & (c < W); v = np.where(ok, g[np.clip(r, 0, L - 1), np.clip(c, 0, W - 1)], 0)
        H, Q = y1 - y0, x1 - x0; v = v.reshape(H, SUB, Q, SUB).transpose(0, 2, 1, 3).reshape(H, Q, SUB * SUB)
        n = len(self.keys) + 1; cnt = np.stack([(v == q).sum(2) for q in range(n)], 2)
        solid = cnt[:, :, 0] * 2 <= SUB * SUB; pick = cnt[:, :, 1:].argmax(2) + 1
        box = self.a[y0:y1, x0:x1]; box[solid] = pick[solid]

    def lock(self, pts, width, tone, root=.6, belly=.32, power=1.15, light=(.85, -.5), lit=.3, dim=.16, shine=(.06, .42), cut=True):
        """One lock of hair along `pts`: fat near the root, one sharp tip, lit from `light`.

        tone   three palette letters: light, base, shade
        root   width at the root as a share of `width`; belly = where it is widest (0..1); power > 1 sharpens the tip
        lit    how far towards the light a pixel must sit to turn light (1 = never); only inside the `shine` stretch
        dim    the same for shade
        cut    darken the hair just below and behind this lock, so locks that overlap stay readable"""
        L, B, D = (self.keys.index(k) + 1 for k in tone); p = np.array(pts, float)
        for _ in range(2):                                                        # round the chain
            q = np.empty((2 * len(p) - 2, 2)); q[::2] = p[:-1] * .75 + p[1:] * .25; q[1::2] = p[:-1] * .25 + p[1:] * .75
            p = np.vstack([p[:1], q, p[-1:]])
        a, seg = p[:-1], np.diff(p, axis=0); ln = np.maximum(np.hypot(*seg.T), 1e-6); cum = np.concatenate([[0], np.cumsum(ln)]); T = cum[-1]
        prof = lambda u: np.where(u < belly, root + (1 - root) * np.sin(np.clip(u / belly, 0, 1) * pi / 2), np.clip((1 - u) / (1 - belly), 0, 1) ** (1 / power))
        m = width / 2 + 2; x0, y0 = np.maximum(np.floor(p.min(0) - m).astype(int), 0); x1, y1 = np.ceil(p.max(0) + m).astype(int)
        x1, y1 = min(x1, self.w), min(y1, self.h)
        if x1 <= x0 or y1 <= y0: return
        gx = (np.arange(x0, x1)[:, None] + OFF).ravel(); gy = (np.arange(y0, y1)[:, None] + OFF).ravel(); X, Y = np.meshgrid(gx, gy)
        best = np.full(X.shape, 1e9); U = np.zeros(X.shape); NX = np.zeros(X.shape); NY = np.zeros(X.shape)
        for i in range(len(ln)):
            ux, uy = seg[i] / ln[i]; rx, ry = X - a[i, 0], Y - a[i, 1]; tc = np.clip(rx * ux + ry * uy, 0, ln[i]); ex, ey = rx - tc * ux, ry - tc * uy
            d = ex * ex + ey * ey; w = d < best; best = np.where(w, d, best); U = np.where(w, (cum[i] + tc) / T, U); NX = np.where(w, ex, NX); NY = np.where(w, ey, NY)
        h = np.maximum(width / 2 * prof(U), .01); H, Q = y1 - y0, x1 - x0
        cell = lambda v: v.reshape(H, SUB, Q, SUB).mean((1, 3))
        body = cell((best <= h * h).astype(float)) >= .5
        for u in np.linspace(0, .98, int(T * 3)):                                 # the thin tip stays one unbroken pixel wide
            k = min(np.searchsorted(cum, u * T, 'right') - 1, len(ln) - 1); x, y = a[k] + seg[k] / ln[k] * (u * T - cum[k])
            i, j = int(y) - y0, int(x) - x0
            if 0 <= i < H and 0 <= j < Q and not body[max(i - 1, 0):i + 2, max(j - 1, 0):j + 2].sum() > 3: body[i, j] = True
        g = hypot(*light); side = cell((NX * light[0] + NY * light[1]) / g / h); along = cell(U); box = self.a[y0:y1, x0:x1]
        if cut:
            ring = (cell(np.sqrt(best) - h) <= 1.05) & ~body & (side < 0)         # an unbroken line, only on the side away from the light
            box[ring & ((box == L) | (box == B))] = D
        col = np.where(side < -dim, D, B); col = np.where((side > lit) & (along > shine[0]) & (along < shine[1]), L, col)
        thin = cell(h) < .8; col = np.where(thin, np.where(along > .9, D if tone[1] == tone[0] else B, col), col); box[body] = col[body]

    def edge(self, tones):
        """A line one pixel wide round everything drawn so far. tones: letter -> letter of the line beside it (a darker colour of the same hue)."""
        P = np.pad(self.a, 1); n = np.stack([P[1:-1, :-2], P[1:-1, 2:], P[2:, 1:-1], P[:-2, 1:-1]]); m = np.zeros(len(self.keys) + 1, np.int16)
        for i, k in enumerate(self.keys): m[i + 1] = self.keys.index(tones.get(k, k)) + 1
        near = n[(n > 0).argmax(0), np.arange(self.h)[:, None], np.arange(self.w)]; self.a = np.where(self.a > 0, self.a, m[near])

    def lay(self, other): self.a = np.where(other.a > 0, other.a, self.a)

    def clean(self):
        """Drop pixels with no neighbour, and give a pixel that matches nothing around it its neighbours' colour."""
        P = np.pad(self.a, 1); n = np.stack([P[:-2, 1:-1], P[2:, 1:-1], P[1:-1, :-2], P[1:-1, 2:]])
        self.a[(self.a > 0) & ((n > 0).sum(0) == 0)] = 0

    def image(self):
        return Image.fromarray(self.lut[self.a], 'RGBA')


class Rope:
    """Chain of `n` links. step(...) moves it 1 tick (10 ms).

    aim    (x, y) direction the root wants to leave in; stiff is how hard links near the root hold to it
    wind   (x, y) push in px per tick^2, already including gravity. Moving bodies: push it backwards with this
    kink   most degrees one link may turn from the one before: cloth curves instead of folding into a ball
    speed  most px a link may travel per tick, so a snap pose change whips the tip without exploding
    """

    def __init__(self, pin, aim, n, link, stiff=.12, drag=.86, falloff=1.6, kink=32, speed=2.2):
        self.link, self.stiff, self.drag, self.falloff, self.kink, self.speed = link, stiff, drag, falloff, radians(kink), speed
        m = hypot(*aim) or 1
        self.p = np.array([(pin[0] + aim[0] / m * link * i, pin[1] + aim[1] / m * link * i) for i in range(n + 1)], float)
        self.q = self.p.copy()

    def step(self, pin, aim, wind, floor=None, wall=None, spine=None):
        """floor: lowest y allowed. wall: how far in front of the pin the chain may go (keeps a cape behind).
        spine: (neck, pelvis) line the chain may not cross, so long hair lies on a bent back instead of falling through it."""
        n = len(self.p) - 1; carry = np.array(pin) - self.p[0]             # most of the root's jump is passed on
        v = (self.p - self.q) * self.drag; f = np.minimum(1, self.speed / np.maximum(np.hypot(v[:, 0], v[:, 1]), 1e-6))
        v *= f[:, None]; self.p = self.p + carry * np.linspace(1, .35, n + 1)[:, None]; self.q = self.p.copy()
        self.p = self.p + v + np.array(wind); self.p[0] = pin; m = hypot(*aim) or 1
        d = np.array(aim) / m * self.link
        for i in range(1, n + 1):
            self.p[i] += (self.p[i - 1] + d - self.p[i]) * self.stiff * (1 - (i - 1) / n) ** self.falloff
        prev = atan2(aim[1], aim[0])
        for i in range(1, n + 1):
            if floor is not None: self.p[i, 1] = min(self.p[i, 1], floor)
            if wall is not None: self.p[i, 0] = min(self.p[i, 0], pin[0] + wall)
            if spine is not None and self.p[i, 1] > spine[0][1]:
                (nx, ny), (px, py) = spine; k = min(1, (self.p[i, 1] - ny) / max(py - ny, 1)); self.p[i, 0] = min(self.p[i, 0], nx + (px - nx) * k)
            e = self.p[i] - self.p[i - 1]; a = atan2(e[1], e[0]); lim = self.kink * (2.6 if i == 1 else 1)
            t = (a - prev + pi) % (2 * pi) - pi; a = prev + max(-lim, min(lim, t)); prev = a
            self.p[i] = self.p[i - 1] + (cos(a) * self.link, sin(a) * self.link)


def save_clip(frames, out, name, box=None, bg=(58, 62, 84), zoom=5, loop=True, sheet_zoom=3, cols=None):
    """frames: [(RGBA image, ms)]; ms must be a multiple of 10 and at least 20 (browsers slow shorter delays)."""
    out = Path(out); out.mkdir(parents=True, exist_ok=True); d = out / name; d.mkdir(exist_ok=True)
    for old in d.glob('*.png'): old.unlink()
    assert all(ms % 10 == 0 and ms >= 20 for _, ms in frames)
    box = box or (0, 0) + frames[0][0].size; w, h = box[2] - box[0], box[3] - box[1]; flat = []
    for k, (im, _) in enumerate(frames):
        im.save(d / f'{k:02}.png'); b = Image.new('RGBA', (w, h), bg + (255,)); b.alpha_composite(im.crop(box)); flat.append(b.convert('RGB'))
    big = [f.resize((w * zoom, h * zoom), Image.NEAREST) for f in flat]
    big[0].save(out / f'{name}.gif', save_all=True, append_images=big[1:], duration=[ms for _, ms in frames], disposal=1, **(dict(loop=0) if loop else {}))
    cols = cols or min(len(flat), 6); s = Image.new('RGB', (w * cols, h * -(-len(flat) // cols)), bg)
    for k, f in enumerate(flat): s.paste(f, (k % cols * w, k // cols * h))
    s = s.resize((s.width * sheet_zoom, s.height * sheet_zoom), Image.NEAREST); dr = ImageDraw.Draw(s)
    for k, (_, ms) in enumerate(frames): dr.text((k % cols * w * sheet_zoom + 3, k // cols * h * sheet_zoom + 2), f'{k} {ms}ms', fill='white')
    s.save(out / f'{name}-sheet.png')
    (d / 'clip.json').write_text(json.dumps(dict(durations_ms=[ms for _, ms in frames], size=frames[0][0].size)))


def mix(a, b, k):
    """Blend two poses (numbers and nested tuples); other values switch halfway."""
    if isinstance(a, dict): return {q: mix(a.get(q, b.get(q)), b.get(q, a.get(q)), k) for q in {**a, **b}}
    if isinstance(a, tuple) and isinstance(b, tuple): return tuple(mix(x, y, k) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool): return a + (b - a) * k
    return a if k < .5 else b


def smear(size, centre, tip, start, colour, reach, tail=0., thin=1., thick=.3, grow=0, squash=.94, floor=None, dashes=0):
    """The whole blade path as one flat crescent: a wide ring round the body that curls in and ends exactly on `tip`.

    start   angle where the swing began (same convention as down()); the end angle comes from the tip
    reach   radius of the ring in px (about 1.1 x body height; more for a finisher)
    tail    0..1 share already worn away, counted from the start of the swing
    thin    1 = full thickness, 0 = only the outer rim;  thick = thickness as a share of reach
    grow    px added on every side: draw a see-through copy under the smear for a flat glow
    dashes  >0 leaves only broken bits of the rim"""
    im = Image.new('RGBA', size); dr = ImageDraw.Draw(im); cx, cy = centre
    end = degrees(atan2(tip[0] - cx, (tip[1] - cy) / squash)); R = hypot(tip[0] - cx, (tip[1] - cy) / squash)
    if start - end > 360: end += 360
    n = 140; rim, hem = [], []
    for i in range(n + 1):
        t = i / n
        if t < tail: continue
        k = max(0., (t - .6) / .4); g = grow * min(1, (t - tail) * 9, (1 - t) * 14 + .3); r = reach + (R - reach) * k * k * (3 - 2 * k) + g
        w = reach * thick * min(1, t / .68) ** 1.3 * min(1, (1 - t) / .26) ** .75 * thin * min(1, (t - tail) * 6 + .04) + 2 * g
        for lst, q in ((rim, r), (hem, max(r - w, 0))):
            x, y = down(start + (end - start) * t, q); lst.append((round(cx + x), round(cy + y * squash)))
    if len(rim) < 2: return im
    if dashes:
        for i in range(0, len(rim) - dashes, dashes * 3): dr.line(rim[i:i + dashes], fill=colour)
    else: dr.polygon(rim + hem[::-1], fill=colour)
    if floor is not None: im.paste((0, 0, 0, 0), (0, floor + 1, *size))      # cut at the ground; squeezing the points there draws a flat strip
    return im


def needle(im, at, angle, length, width, core, edge, back=.3):
    """A long thin diamond of light through `at` (angle as in down()). back: share of the length on the near side, short enough to miss the body."""
    d = ImageDraw.Draw(im); x, y = at; ux, uy = down(angle, 1); nx, ny = -uy, ux
    for w, l, c in ((width, length, edge), (width - 2, length * .82, core)):
        if w < 1: d.line([round(x - ux * l * back), round(y - uy * l * back), round(x + ux * l), round(y + uy * l)], fill=c); continue
        d.polygon([(round(x + a * ux + b * nx), round(y + a * uy + b * ny)) for a, b in ((-l * back, 0), (0, w / 2), (l, 0), (0, -w / 2))], fill=c)


def burst(im, at, radius, colour, seed=1, spikes=9):
    """A ragged flat star at the point of impact."""
    d = ImageDraw.Draw(im); pts = []
    for i in range(spikes * 2):
        h = ((i * 37 + seed * 53) % 17) / 17; r = radius * ((.62 + .38 * h) if i % 2 == 0 else (.26 + .14 * h)); x, y = down(360 * i / (spikes * 2) + seed * 11, r)
        pts.append((round(at[0] + x), round(at[1] + y)))
    d.polygon(pts, fill=colour)


def shards(im, at, age, colours, seed=1, n=9, speed=9., aim=0.):
    """Small triangles thrown from `at`; they fall and shrink with age (0, 1, 2...). aim: px per step added sideways."""
    d = ImageDraw.Draw(im)
    for i in range(n):
        h = (i * 61 + seed * 29) % 23 / 23; g = (i * 41 + seed * 17) % 19 / 19; dx, dy = down(100 + 160 * h, speed * (.5 + g)); k = (age + 1) ** .8
        x = at[0] + dx * k + aim * age; y = at[1] + dy * k + 1.5 * age * age; r = (3.6 - .62 * age) * (.6 + .5 * g)
        if r > .7: d.polygon([(round(x + q[0]), round(y + q[1])) for q in (down(h * 360 + age * 50 + z, r) for z in (0, 130, 215))], fill=colours[i % len(colours)])


def hoop(im, at, rx, ry, colour, thick=5., a0=0., a1=360., tilt=0.):
    """A flat band along an ellipse: rings around the body, shock rings, rings pierced by a thrust. Angles: 0 right, 90 near side, 180 left, 270 far side.
    A part of the ring is fat in the middle and pointed at both ends; a whole ring has an even width."""
    whole = abs(a1 - a0) >= 360; c, s = cos(radians(tilt)), sin(radians(tilt)); n = 72; out, inn = [], []
    for i in range(n + 1):
        u = i / n; a = radians(a0 + (a1 - a0) * u); w = thick if whole else thick * sin(pi * u) ** .7; k = min(rx, ry) / max(rx, ry)
        wx, wy = (w, w * max(k, .45)) if rx >= ry else (w * max(k, .45), w)
        for lst, X, Y in ((out, rx, ry), (inn, max(rx - wx, 0), max(ry - wy, 0))):
            x, y = X * cos(a), Y * sin(a); lst.append((round(at[0] + x * c - y * s), round(at[1] + x * s + y * c)))
    ImageDraw.Draw(im).polygon(out + inn[::-1], fill=colour)


def coil(im, path, a0, a1, width, colour, near=None, squash=.28, grow=0., n=150):
    """A ribbon swept round the body, for spins: path(u) -> (centre x, centre y, radius), width(u) -> px, u from 0 (oldest) to 1 (at the blade).
    One unbroken ribbon; near=True draws only the part in front of the body and near=False the part behind it, so call it twice.
    grow widens it for a glow, mostly outwards, so the glow does not cover the body."""
    d = ImageDraw.Draw(im); prev = None
    for i in range(n + 1):
        u = i / n; a = radians(a0 + (a1 - a0) * u); cx, cy, r = path(u); w = width(u); g = grow * min(1, u * 8, (1 - u) * 10 + .35)
        q = ((round(cx + (r + g) * cos(a)), round(cy + (r * squash + g * .7) * sin(a))), (round(cx + max(0, r - w - g * .3) * cos(a)), round(cy + (r * squash - w * .5 - g * .2) * sin(a))))
        if prev and w > 0 and (near is None or (sin(a) >= 0) == near): d.polygon([*prev, q[1], q[0]], fill=colour)
        prev = q


def splash(im, at, age, colours, seed=1, width=30, height=34, n=7):
    """A crown of water thrown up from the ground: a few fat jets of uneven height that bend outwards, with drops above. age 0..5; colours: core, body."""
    d = ImageDraw.Draw(im); up = (.7, 1., 1.05, .8, .45, .15)[min(int(age), 5)]
    def jet(x, s, H, w, c):
        L, R = [], []
        for i in range(9):
            u = i / 8; cx = x + s * H * .62 * u ** 1.8; cy = at[1] - H * (1 - (1 - u) ** 1.35); r = w * (1 - u) ** .8
            L.append((round(cx - r), round(cy))); R.append((round(cx + r), round(cy)))
        d.polygon(L + R[::-1], fill=c); return cx, cy
    for i in range(n):
        h = ((i * 47 + seed * 31) % 23) / 23; s = (i + .7 * h) / (n - .3) * 2 - 1; x = at[0] + s * width * (.55 + .13 * age); H = height * up * (.35 + .75 * h) * (1.15 - .45 * abs(s)); w = max(.8, (3.9 - .6 * age) * (.65 + .6 * h))
        tip = jet(x, s, H, w, colours[1])
        if age < 3 and w > 1.6: jet(x, s, H * .62, w * .45, colours[0])
        for j in range(2):
            q = (tip[0] + s * (4 + 3 * j) * age, tip[1] - (4 + 6 * h + 5 * j) + 1.6 * age * age)
            if q[1] < at[1] and age < 5: r = 1 if (i + seed + j) % 3 else 2; d.rectangle([round(q[0]), round(q[1]), round(q[0]) + r - 1, round(q[1]) + r], fill=colours[(i + j) % 2])


def rain(im, x0, x1, top, bottom, age, colour, seed=1, n=18):
    """Thin falling lines between x0 and x1."""
    d = ImageDraw.Draw(im)
    for i in range(n):
        h = ((i * 67 + seed * 19) % 31) / 31; g = ((i * 43 + seed * 7) % 29) / 29; x = x0 + (x1 - x0) * g; l = 7 + 15 * h; y = top + (bottom - top) * ((h * 1.7 + age * .23) % 1)
        d.line([round(x), round(y), round(x), round(min(bottom, y + l))], fill=colour)
