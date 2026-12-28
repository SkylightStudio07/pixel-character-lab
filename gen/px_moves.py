"""Shared action set for px_actor characters: idle, run, dash, jump, hurt, attack1-3, combo.

  Moves(parts).save(out)       writes every clip (GIF at true speed, PNG frames, sheet, clip.json)

Every clip is a short list of drawings with its own times; hair and cloth are simulated in between.
Effects use only the character's own ROLES colours. Override a method to change one move.
"""
from math import cos, pi, sin

from PIL import Image, ImageDraw

from px_actor import CX, GROUND, SIZE, Actor
from px_rig import burst, down, mix, needle, rgb, save_clip, shards, smear

BG = (92, 104, 138)
RUN = [  # thigh, knee, foot pitch of one leg through a whole stride; the other leg is 4 drawings behind
    (44, 12, -14), (34, 42, 0), (6, 30, 0), (-30, 14, 34), (-36, 62, 60), (-2, 104, 50), (40, 96, 10), (54, 52, -10)]
FAN = [.2 + i * .9 for i in range(7)]                                 # spark directions: all round, up, over the ground
FAN_UP = [-a for a in FAN]
FAN_LOW = [-.15, -.6, -1.05, -1.55, -2.1, -2.6, -3.0]


def ease(k):
    return 1 - (1 - k) ** 2.2


def both(*fs):
    def f(q):
        im = Image.new('RGBA', SIZE); [im.alpha_composite(g(q)) for g in fs if g]; return im
    return f


def paint(*fs):
    """Effect from drawing functions f(image, solved pose); nothing is drawn below the ground."""
    def f(q):
        im = Image.new('RGBA', SIZE); [g(im, q) for g in fs if g]; im.paste((0, 0, 0, 0), (0, GROUND, *SIZE)); return im
    return f


class Clip:
    def __init__(self, parts, start): self.actor = Actor(parts, start); self.frames = []; self.last = start; self.raw = None; self.scenery = []

    def prop(self, draw, x):
        """A thing that stands in the scene for the whole move: draw(image) paints it as if x were 0. It is put behind every drawing."""
        im = Image.new('RGBA', SIZE); draw(im); o = Image.new('RGBA', SIZE); o.paste(im, (round(x), 0)); self.scenery.append(o)

    def staged(self):
        def under(im): o = Image.new('RGBA', SIZE); [o.alpha_composite(s) for s in self.scenery]; o.alpha_composite(im); return o
        return [(under(im), ms) for im, ms in self.frames] if self.scenery else self.frames

    def add(self, pose, ms, back=None, front=None, body=None, shake=0, kill=(), **kw):
        """back, front: effects behind and over the body. body: drawing that replaces the actor for this step. shake and kill matter only in a scene."""
        im = self.actor.frame(pose, ms, **kw); q = self.actor.q; im = self.raw = body(q) if body else im; out = Image.new('RGBA', SIZE)
        if back: out.alpha_composite(back(q))
        out.alpha_composite(im)
        if front: out.alpha_composite(front(q))
        self.frames.append((out, ms)); self.last = pose; return self

    def to(self, pose, n, ms, **kw):
        a = self.last
        for k in range(1, n + 1): self.add(mix(a, pose, ease(k / n)), ms, **kw)
        return self


class Moves:
    CLIPS = 'idle run dash jump hurt attack1 attack2 attack3 combo'.split()
    SKILLS = []                                                                  # names of a character's big moves: methods skill(c), c is a Clip or a scene
    HOME = {}                                                                    # skill -> start x on the canvas (0 = centre line)

    def __init__(self, parts):
        from px_actor import Look
        self.parts = parts; self.look = Look(parts); self.ready = self.look.ready; self.c = {k: rgb(parts.PALETTE[v]) for k, v in parts.ROLES.items()}; P = self.p
        self.LUNGE = P(x=9, lean=30, near_leg=(-52, 4, 34), far_leg=(60, 62, 0), far_arm=(74, 4), blade=74, near_arm=(-78, 20), head=(-1, 1), crown=(-4, 1))
        self.RISE = P(look='up', x=16, lean=-9, near_leg=(-30, 8, 26), far_leg=(14, 6, 0), far_arm=(146, 8), blade=150, near_arm=(-46, 26), crown=(1, 3))
        self.SLAM = P(look='down', x=30, lean=44, near_leg=(-38, 26, 42), far_leg=(66, 88, 0), far_arm=(52, 6), blade=62, near_arm=(-108, 14), head=(0, 3), crown=(-6, -1))
        self.FLAT = P(look='up', lean=74, near_leg=(-66, 14, 50), far_leg=(20, 96, 40), near_arm=(-84, 12), far_arm=(-78, 8), blade=-86, head=(0, 4), crown=(-7, 3), air=5)
        self.CROUCH = P(lean=38, near_leg=(-34, 40, 30), far_leg=(52, 82, 0), near_arm=(-60, 30), far_arm=(-30, 20), blade=-66, head=(-1, 2))
        self.DIP = P(lean=22, near_leg=(-12, 62, 0), far_leg=(56, 82, 0), near_arm=(-60, 20), far_arm=(-40, 10), blade=-66, head=(-1, 2))      # before a jump
        self.RAISE = P(x=-3, lean=-10, near_leg=(-10, 34, 0), far_leg=(30, 20, 0), far_arm=(168, 6), blade=202, near_arm=(34, 40), head=(-1, 0))
        self.LOW = P(lean=40, near_leg=(-34, 40, 20), far_leg=(56, 88, 0), far_arm=(-40, -10), blade=-70, near_arm=(-20, 60), head=(-1, 2))
        self.LEAP = P(look='down', air=17, lean=-14, near_leg=(-22, 78, 50), far_leg=(62, 92, 20), far_arm=(172, 8), blade=206, near_arm=(60, 40), head=(-1, 0), crown=(1, 3))
        self.HURT = P(x=-6, lean=-26, near_leg=(-34, 10, 10), far_leg=(26, 4, -14), near_arm=(50, 40), far_arm=(66, 30), blade=70, head=(-2, 1), crown=(5, 2), eye='shut')
        self.SKID = P(lean=-12, near_leg=(-8, 62, 20), far_leg=(52, 16, -8), near_arm=(-40, 60), far_arm=(20, 40), blade=60, head=(0, 1))

    def p(self, base=None, **k): return {**(base or self.ready), **k}
    def clip(self, start=None): return Clip(self.parts, start or self.ready)

    # --- effects ---------------------------------------------------------------------------------------
    SPECK = .6                             # dust blobs with a smaller radius are left out

    def puff(self, x, age, side=-1, big=1.):
        """Dust: a few flat blobs that shrink and rise. x is measured from the canvas centre line."""
        def f(q):
            im = Image.new('RGBA', SIZE); d = ImageDraw.Draw(im)
            for i, (dx, r) in enumerate(((0, 3.4), (5, 2.6), (9, 1.8), (13, 1.1))):
                r = r * big * (1 - age / 5); cx = CX + x + side * (dx * big + age * 2.2 * (1 + i * .3)); cy = GROUND - r - age * (.4 + .3 * i)
                if r > self.SPECK: d.ellipse([round(cx - r), round(cy - r * .8), round(cx + r), round(min(GROUND - 1, cy + r * .8))], fill=self.c['mid' if i % 2 else 'pale'])
            return im
        return f

    def sparks(self, age, angles, r0=4, r1=20, at=None):
        def f(q):
            im = Image.new('RGBA', SIZE); d = ImageDraw.Draw(im); x, y = at(q) if at else q['tip']
            for i, a in enumerate(angles):
                u, v = cos(a), sin(a); s = r0 + (r1 - r0) * (age / 3) ** .6 * (.7 + .3 * (i % 3)); l = (8 - 2.4 * age) * (.6 + .4 * (i % 2))
                if l > 0: d.line([round(x + u * s), round(y + v * s), round(x + u * (s + l)), round(y + v * (s + l))], fill=self.c['accent' if i % 2 else 'pale'])
            return im
        return f

    def streak(self, n, seed, reach=60):
        def f(q):
            im = Image.new('RGBA', SIZE); d = ImageDraw.Draw(im); hx, hy = q['hip']
            for i in range(n):
                y = hy - 16 + (i * 7 + seed * 5) % 26; l = 14 + (i * 13 + seed * 11) % 26; x = hx - 14 - (i * 17 + seed * 23) % reach
                d.line([round(x - l), round(y), round(x), round(y)], fill=self.c[('pale', 'accent', 'mid')[i % 3]])
            return im
        return f

    def slash(self, start, reach, thick=.3, fan=FAN, seed=1, spark=24, flare=1., gone=0.):
        """Six drawings of one strike as (behind, in front) pairs: white flash, full colour with a pale rim, then the path wears
        away from the start of the swing. Flat see-through copies make the glow; needles, a star and shards sit on the blade tip.
        flare scales the needles: below 1 for a long weapon that ends high, or they leave the canvas.
        gone: share of the path that has vanished by the third drawing; a full wheel upwards needs about .42, or a lone fin stays behind the body."""
        C = self.c; soft = lambda k, a: C[k][:3] + (a,)
        def cut(colour, **k): return lambda q: smear(SIZE, q['far_arm_pts'][0], q['tip'], start, colour, floor=GROUND - 1, **{'reach': reach, 'thick': thick, **k})
        def glow(a, wide, **k): return [cut(soft('accent', a // 2), grow=wide * 2, **k), cut(soft('accent', a), grow=wide, **k)]
        def hit(age, star, long, wide):
            def f(q):
                im = Image.new('RGBA', SIZE); (hx, hy), (x, y) = q['blade_pts']; a = q['blade']; at = down(a, 7, (x, y))
                if star: burst(im, at, star, C['accent'], seed + 3); burst(im, at, star * .8, C['pale'], seed)
                if long:
                    long_ = reach * long * flare
                    needle(im, at, a + 6, long_ * 1.25, wide, C['pale'], C['accent']); needle(im, at, a - 38, long_ * .62, wide - 1, C['pale'], C['accent'], back=.8)
                if age: shards(im, at, age, (C['accent'], C['deep'], C['pale']), seed, aim=2.5)
                im.paste((0, 0, 0, 0), (0, GROUND, *SIZE)); return im
            return f
        s = lambda k: self.sparks(k, fan, r1=spark); echo = lambda t: cut(C['pale'], reach=reach + 7, thick=.02, tail=t)
        return [(both(*glow(110, 4), cut(C['pale'])), both(hit(0, reach * .36, .78, 6), s(0))),
                (both(*glow(110, 5), cut(C['accent']), cut(C['pale'], tail=.1, thick=thick * .26), echo(.3)), both(hit(1, reach * .3, .95, 5), s(1.2))),
                (both(*glow(70, 3, tail=max(.3, gone), thin=.85), cut(C['accent'], tail=max(.26, gone), thin=.85), cut(C['pale'], tail=max(.42, gone), thick=thick * .2), echo(.6)), both(hit(2, 0, 1.0, 1), s(2.4))),
                (cut(C['accent'], tail=max(.48, gone), thin=.55), hit(3, 0, 0, 0)), (cut(C['deep'], tail=.68, thin=.32), hit(4, 0, 0, 0)), (cut(C['accent'], tail=.72, thin=0, dashes=3), None)]

    # --- moves -----------------------------------------------------------------------------------------
    def idle_pose(self, f, n=16):
        w = 2 * pi * f / n; r = self.ready; up = .5 + .5 * sin(w); a, b, h = r['far_leg'], r['near_leg'], r['far_arm']
        return self.p(lean=r['lean'] + .8 * sin(w), far_leg=(a[0] + 1.5 * sin(w), a[1] + 5 * up, a[2]), near_leg=(b[0] - 1.5 * up, b[1] + 4 * up, b[2]),
                      near_arm=(r['near_arm'][0] + 2 * sin(w - .6), r['near_arm'][1]), far_arm=(h[0] + 2 * sin(w - .8), h[1]), blade=r['blade'] + 3 * sin(w - 1.2),
                      crown=(0, round(.9 * sin(w - 1.6))), eye='shut' if f % n == 11 else 'open')

    def idle(self, n=16):
        c = self.clip()
        for f in range(n * 3): w = 2 * pi * f / n; c.add(self.idle_pose(f, n), 80, air=(-.018 - .016 * sin(w), -.006 * sin(w)))
        c.frames = c.frames[-n:]; return c.frames                      # the first loops only settle the cloth

    def run_pose(self, f, lean=25):
        a, b = RUN[f % 8], RUN[(f + 4) % 8]; w = 2 * pi * f / 8
        return self.p(lean=lean + 2 * cos(2 * w), near_leg=a, far_leg=b, air=(0, 0, 0, 2)[f % 4], head=(-2, 1), near_arm=(-52 + 16 * cos(w), 26),
                      far_arm=(-40 - 10 * cos(w), 14), blade=-72 - 8 * cos(w), crown=(-3, 1 if f % 4 == 1 else 0))

    def run_step(self, f): return self.run_pose(f), dict(air=(-.20, -.035 + .02 * cos(pi * f / 2)), back=self.puff(-10, 1 + f % 4, big=.55) if f % 4 < 2 else None)

    def run(self):
        c = self.clip(self.run_pose(0))
        for f in range(48): p, k = self.run_step(f); c.add(p, 60, **k)
        c.frames = c.frames[-8:]; return c.frames

    def dash(self):
        c = self.clip(); c.add(self.ready, 120); c.add({**self.CROUCH, 'x': -4}, 60)
        for k in range(4):
            c.add({**self.FLAT, 'x': (6, 8, 9, 9)[k], 'flash': self.parts.ROLES['pale'] if k == 0 else None}, 40, air=(-.6, -.04), snap=1, back=both(self.streak(5, k), self.puff(-8, k * 1.2, big=1.1)))
        c.add({**self.SKID, 'x': 9}, 50, back=self.puff(24, 0, 1)); c.add({**self.SKID, 'lean': -8, 'x': 10}, 60, back=self.puff(24, 1.5, 1))
        c.to(self.ready, 4, 50); c.add(self.ready, 150); return c.frames

    HOP = 1.                               # height of the jump against a 48 px body

    def jump(self):
        P, H = self.p, self.HOP; c = self.clip(); c.add(self.ready, 150)
        c.add(self.DIP, 60)
        up = P(look='up', lean=8, near_leg=(-26, 16, 60), far_leg=(50, 92, 20), near_arm=(-34, 10), far_arm=(60, 60), blade=130, crown=(-1, 3))
        fl = P(look='down', lean=14, near_leg=(-20, 40, 40), far_leg=(34, 50, 16), near_arm=(-92, 20), far_arm=(96, 20), blade=120, crown=(0, -2))
        for k, h in enumerate((10, 19, 25, 28)): c.add({**up, 'air': h * H}, 50, air=(-.05, .10 - .03 * k), back=self.puff(-4, k))
        c.add({**mix(up, fl, .5), 'air': 29 * H}, 60, air=(-.05, -.02))
        for k, h in enumerate((28, 24, 17, 7)): c.add({**fl, 'air': h * H}, 50, air=(-.05, -.12 - .05 * k))
        land = P(look='down', lean=26, near_leg=(-20, 66, 10), far_leg=(60, 88, 0), near_arm=(-80, 20), far_arm=(40, 50), blade=104, head=(-1, 2), crown=(0, -3))
        c.add(land, 60, air=(0, -.1), back=both(self.puff(8, 0, 1), self.puff(-8, 0, -1)))
        c.add({**land, 'lean': 22, 'crown': (0, 0)}, 50, back=both(self.puff(8, 1.6, 1), self.puff(-8, 1.6, -1))); c.to(self.ready, 3, 50); c.add(self.ready, 150); return c.frames

    def hurt(self):
        c = self.clip(); c.add(self.ready, 150); h = self.HURT; hit = lambda q: q['at'](5, 4)
        c.add({**h, 'flash': self.parts.ROLES['pale']}, 40, front=self.sparks(0, FAN, at=hit), snap=1); c.add({**h, 'x': -10}, 60, front=self.sparks(1.5, FAN, at=hit))
        c.add({**h, 'x': -13, 'lean': -22}, 70, back=self.puff(-14, 1)); c.to(self.ready, 4, 60); c.add(self.ready, 150); return c.frames

    # Each strike: wind-up drawings, then strike(...) = end pose with the whole path, held while the path wears away.
    def strike(self, c, pose, start, fan, reach, times=(30, 50, 40, 40, 50, 50), pull=(-.34, -.13), after=(-.12, -.05), dust=(-23,), **slash_opts):
        fx = self.slash(start, reach, fan=fan, **slash_opts); X = pose['x']
        for k, ms in enumerate(times):
            d = [self.puff(X + (2 * k if x > 0 else -2 * k) + x, k - .5, 1 if x > 0 else -1, 1.45 if len(dust) > 1 else 1.) for x in dust] if k else []
            c.add({**pose, 'x': X + min(k, 2)}, ms, air=pull if k < 2 else after if k == 2 else (0, 0), snap=1 if k == 0 else 2, back=both(fx[k][0], *d), front=fx[k][1])

    # start angle and reach of each hit; px_scene.py uses the same ones
    HIT1 = dict(start=312, fan=FAN, reach=57, seed=1)
    HIT2 = dict(start=-96, fan=FAN_UP, reach=59, seed=2)
    HIT3 = dict(start=384, fan=FAN_LOW, reach=70, thick=.34, seed=5, spark=32)

    def hit1(self, c):
        c.to({**self.RAISE, 'x': c.last['x'] - 3}, 2, 50); self.strike(c, {**self.LUNGE, 'x': c.last['x'] + 12}, **self.HIT1)

    def hit2(self, c):
        x = c.last['x']; c.add({**self.LOW, 'x': x, 'lean': 35}, 40); c.add({**self.LOW, 'x': x}, 50)
        self.strike(c, {**self.RISE, 'x': x + 5}, pull=(-.30, -.02), after=(-.10, 0), **self.HIT2)

    def hit3(self, c):
        x = c.last['x']; u = {**self.LEAP, 'x': x + 5}
        c.add({**mix(c.last, u, .5), 'air': 9}, 40, air=(0, .06)); c.add({**u, 'air': 15}, 50, air=(0, .03)); c.add({**u, 'blade': 218}, 70, air=(-.02, -.05))
        self.strike(c, {**self.SLAM, 'x': x + 14}, times=(30, 70, 50, 50, 50, 60), pull=(-.22, -.34), after=(-.08, -.12), dust=(26, -16), **self.HIT3); c.add(c.last, 90)

    def attack(self, *hits, back=4, hold=200):
        c = self.clip(); c.add(self.ready, 200)
        for h in hits: h(c)
        c.to(self.ready, back, 50); c.add(self.ready, hold); return c.frames

    def attack1(self): return self.attack(self.hit1)
    def attack2(self): return self.attack(self.hit2)
    def attack3(self): return self.attack(self.hit3)
    def combo(self): return self.attack(self.hit1, self.hit2, self.hit3, back=6, hold=300)

    def solo(self, name):
        """A big move as a clip of its own: ready, the move, back to ready."""
        c = self.clip({**self.ready, 'x': self.HOME.get(name, 0)}); c.add(c.last, 200); getattr(self, name)(c); e = {**self.ready, 'x': c.last['x']}; c.to(e, 5, 50); c.add(e, 260); return c.staged()

    def save(self, out, only=None, bg=BG, zoom=4):
        for n in only or self.CLIPS + self.SKILLS:
            fr = self.solo(n) if n in self.SKILLS else getattr(self, n)(); bs = [im.getbbox() for im, _ in fr]
            box = (max(0, min(b[0] for b in bs) - 4), max(0, min(b[1] for b in bs) - 4), min(SIZE[0], max(b[2] for b in bs) + 4), GROUND + 4)
            bad = [f'{i:02d} {e}' for i, b in enumerate(bs) for e, hit in (('left', b[0] <= 0), ('right', b[2] >= SIZE[0]), ('top', b[1] <= 0)) if hit]
            assert not bad, f'{n} touches the canvas edge: drawing ' + ', '.join(bad)
            save_clip(fr, out, n, box, bg, zoom, cols=4 if n == 'run' else 6)
