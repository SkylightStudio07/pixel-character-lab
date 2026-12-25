"""Snap attack toolkit: a one-frame cut, a flat crescent smear that erodes away, and eased 60 fps recovery.

Rules (see .claude/skills/snap-attack/SKILL.md):
- No swing in-betweens. The frame after the ready pose is already the follow-through.
- The whole blade path is one flat crescent drawn on that first frame: one colour, no outline, no gradient.
- Frames 0 and 2 use the accent colour, the others white (a 1/60 s flash).
- The crescent erodes from its tail and from the inside, thins to a 1 px rim, breaks into dashes, vanishes.
- The body eases back through recovery keys, every frame, with hair a few frames behind.

A character supplies: point(t, r) for the blade sweep, outer(t)/inner(t) radii, the t range, a
resolve(pose) that spells out every value its draw() would derive, and its keys.
"""
from math import hypot

from PIL import Image, ImageDraw

FPS = 60
FLASH_FRAMES = (0, 2)
ERODE_START, ERODE_END = 4, 17      # crescent frames
DASH_END = 22                       # dashes until this age


def lerp(a, b, k):
    if isinstance(a, (tuple, list)):
        return tuple(lerp(x, y, k) for x, y in zip(a, b))
    if isinstance(a, bool):
        return a if k < .5 else b
    return a + (b - a) * k


def smooth(k):
    return k * k * (3 - 2 * k)


class Crescent:
    def __init__(self, point, t0, t1, outer, inner, samples=140):
        self.point, self.t0, self.t1, self.outer, self.inner, self.n = point, t0, t1, outer, inner, samples

    def u(self, t):
        return (t - self.t0) / (self.t1 - self.t0)

    def draw(self, dr, age, colour):
        erode = max(0, (age - ERODE_START) / (ERODE_END - ERODE_START))
        rim, hem = [], []
        for i in range(self.n + 1):
            t = self.t0 + (self.t1 - self.t0) * i / self.n
            x = self.u(t)
            if x < erode * 1.1 - .1:                         # the tail goes first
                continue
            o, a = self.outer(t), self.inner(t)
            keep = max(0.0, 1 - erode * (1.25 - .3 * x))     # the inner edge moves out
            rim.append(self.point(t, o)); hem.append(self.point(t, o - (o - a) * keep))
        if len(rim) < 2:
            return
        if all(hypot(p[0] - q[0], p[1] - q[1]) < 1.5 for p, q in zip(rim, hem)):
            dr.line(rim, fill=colour)
        else:
            dr.polygon(rim + hem[::-1], fill=colour)

    def dashes(self, dr, age, colour, n=60):
        k = age - ERODE_END
        step = (self.t1 - self.t0) / n
        for i in range(n):
            if (i + k) % (3 + k) or i < n * (.35 + .1 * k):
                continue
            t = self.t0 + step * i
            dr.line((self.point(t, self.outer(t)), self.point(t + step * .6, self.outer(t))), fill=colour)

    def frame(self, size, age, accent, white):
        im = Image.new('RGBA', size)
        dr = ImageDraw.Draw(im)
        if 0 <= age < ERODE_END:
            self.draw(dr, age, accent if age in FLASH_FRAMES else white)
        elif ERODE_END <= age <= DASH_END:
            self.dashes(dr, age, white)
        return im


class Recovery:
    """Eased blend between resolved keys; `lagged` keys (hair) trail the body by `lag` frames."""

    def __init__(self, keys, resolve, lagged=(), lag=3):
        self.keys = [(f, resolve(p)) for f, p in keys]
        self.lagged, self.lag = lagged, lag

    def _at(self, f):
        f = min(max(f, self.keys[0][0]), self.keys[-1][0])
        for (f0, a), (f1, b) in zip(self.keys, self.keys[1:]):
            if f0 <= f <= f1:
                k = smooth((f - f0) / (f1 - f0))
                return {key: lerp(a[key], b[key], k) for key in a}
        return dict(self.keys[-1][1])

    def __call__(self, f):
        p = self._at(f)
        for key in self.lagged:
            p[key] = self._at(f - self.lag)[key]
        return p

    @property
    def end(self):
        return self.keys[-1][0] + self.lag


def render(draw, ready, recovery, crescent, *, strike=12, tail=4, size, sprite_at, accent, white):
    """Return RGBA frames: `strike` ready frames, then the cut with the crescent, then recovery."""
    frames = []
    for f in range(recovery.end + tail + 1):
        pose = ready if f < strike or f > recovery.end else recovery(f)
        im = Image.new('RGBA', size)
        im.alpha_composite(draw(pose), sprite_at)
        im.alpha_composite(crescent.frame(size, f - strike, accent, white))
        frames.append(im)
    return frames


def save_gif(images, path):
    """Write 60 fps RGB frames as a GIF at the right speed.

    GIF delays are whole 1/100 s and most browsers slow a 10 ms delay down to 100 ms, so 60 fps cannot
    be stored. Dropping every sixth frame and showing the rest for 20 ms keeps the real duration."""
    keep = [im for i, im in enumerate(images) if i % 6 != 5]
    keep[0].save(path, save_all=True, append_images=keep[1:], duration=20, loop=0)


def save(frames, out_dir, name, bg=(146, 160, 211, 255), zoom=3, strike=12):
    out_dir.mkdir(parents=True, exist_ok=True)
    d = out_dir / name; d.mkdir(exist_ok=True)
    W, H = frames[0].size
    gif = []
    for i, im in enumerate(frames):
        im.save(d / f'{i:02}.png')
        b = Image.new('RGBA', (W, H), bg); b.alpha_composite(im)
        gif.append(b.convert('RGB').resize((W * zoom, H * zoom), Image.NEAREST))
    save_gif(gif, out_dir / f'{name}.gif')
    pick = list(range(strike - 1, len(frames), 3))
    sheet = Image.new('RGBA', (W * 5, H * ((len(pick) + 4) // 5)), bg)
    for k, f in enumerate(pick):
        b = Image.new('RGBA', (W, H), bg); b.alpha_composite(frames[f])
        ImageDraw.Draw(b).text((3, 2), str(f - strike), fill='black')
        sheet.paste(b, ((k % 5) * W, (k // 5) * H))
    sheet.save(out_dir / f'{name}-strip.png')
