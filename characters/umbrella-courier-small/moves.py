"""The shared action set, sized for a body of 35 px, and six quiet moves for a game about walking through the night:
walk (cane), guard (umbrella as a shield), pogo (bouncing on heads), glide (umbrella as a parachute), swing (from a street lamp), rest (sitting under it)."""
from math import atan2, cos, degrees, hypot, pi, sin

from PIL import Image, ImageDraw

from px_actor import CX, GROUND, SIZE
from px_moves import FAN, FAN_LOW, FAN_UP, Moves, both, paint
from px_rig import burst, down, hoop, needle, rgb, shards

WALK = [  # thigh, knee, foot pitch of one leg through a whole step; the other leg is 4 drawings behind
    (24, 2, -14), (15, 8, 0), (3, 3, 0), (-10, 2, 6), (-20, 12, 26), (-12, 46, 34), (10, 54, 6), (25, 26, -12)]


class Small(Moves):
    CLIPS = Moves.CLIPS[:1] + ['walk'] + Moves.CLIPS[1:]
    SKILLS = 'guard pogo glide swing rest'.split()
    REEL = 'guard pogo swing rest'.split()                                       # swing ends in a glide
    HOME = dict(guard=-40, pogo=-50, glide=-50, swing=-96)
    LIGHT = dict(sun='#dbe6ff', shade='#33407e', mood=.12)                       # moonlight on her in the film
    MOOD = dict(sun='#ccd6f3', halo='#31427c', halo1='#4a5e9e', sky0='#141a3e', sky1='#1c2752', sky2='#273668', sky3='#34467c', sky4='#4a5f96', far='#2c3a6c', far2='#24305e',
                c1='#212c58', c2='#1c264f', c3='#2b3868', rib='#182045', dock='#232d58', dock1='#8798d2', dock2='#161c3c', sea='#25325f')
    HIT1 = dict(start=312, fan=FAN, reach=40, seed=1, spark=17)
    HIT2 = dict(start=-200, fan=FAN_UP, reach=41, seed=2, spark=17, gone=.44)
    HIT3 = dict(start=384, fan=FAN_LOW[:5], reach=48, thick=.34, seed=5, spark=22)  # no spark flies back over her face

    def __init__(self, parts):
        super().__init__(parts); P = self.p
        self.RAISE = P(self.RAISE, far_arm=(140, 26), blade=204); self.LEAP = P(self.LEAP, far_arm=(142, 28), blade=208, air=12)
        self.FLAT = P(self.FLAT, head=(1, 3), air=4); self.CROUCH = P(self.CROUCH, lean=24, near_arm=(-34, 40), far_arm=(20, 66), blade=100, head=(0, 1))      # sleeve below the chin
        self.FLAT = P(self.FLAT, far_arm=(98, 6), blade=94); self.DIP = P(self.DIP, near_arm=(-34, 40), far_arm=(20, 66), blade=100, head=(0, 1))      # the umbrella always points ahead: beside the legs it looks like a foot
        self.HANG = P(look='up', lean=3, near_leg=(-10, 40, 40), far_leg=(24, 56, 30), far_arm=(126, 42), blade=180, grip=4, weapon='OPEN', near_arm=(-30, 20))
        self.SHIELD = P(lean=16, near_leg=(-40, 16, 20), far_leg=(50, 66, 0), far_arm=(86, 16), blade=90, grip=9, weapon='SHIELD', near_arm=(-30, 40), head=(0, 1))
        self.DROP = P(look='down', lean=5, near_leg=(-30, 90, 50), far_leg=(60, 112, 20), far_arm=(34, -10), blade=2, near_arm=(-60, -10), head=(-1, 1))
        self.SPRING = P(look='up', lean=-10, near_leg=(-40, 20, 50), far_leg=(30, 16, 40), far_arm=(80, 24), blade=76, near_arm=(-120, -10))
        self.SIT = P(look='up', lean=-9, near_leg=(94, 6, -62), far_leg=(96, 6, -62), far_arm=(36, 112), blade=184, grip=1, weapon='OPEN', near_arm=(-34, 8))

    SPECK = 1.5

    def puff(self, x, age, side=-1, big=1.):
        """Small and dim: white dust on a night floor reads as litter."""
        f = super().puff(x * .7, age, side, big * .85); full = self.c; dim = {**full, 'pale': full['mid'], 'mid': rgb(self.parts.PALETTE['v'])}
        def g(q):
            self.c = dim
            try: return f(q)
            finally: self.c = full
        return g

    def sparks(self, *a, **k):
        f = super().sparks(*a, **k)
        def g(q): im = f(q); im.paste((0, 0, 0, 0), (0, GROUND, *SIZE)); return im
        return g

    def run_pose(self, f, lean=14):
        """Light and upright; the near arm swings against the near leg. The umbrella points ahead: trailing behind, its white looks like a third leg."""
        w = 2 * pi * f / 8
        return {**super().run_pose(f, lean), 'head': (0, 1), 'shoulders': (-1.5, 1.5), 'near_arm': (-14 - 30 * cos(w), 58), 'far_arm': (20 + 14 * cos(w), 66), 'blade': 104 - 5 * cos(w), 'grip': 6}

    # --- walk --------------------------------------------------------------------------------------------
    def cane(self, pose, dx):
        """Set the far arm and the umbrella so that its tip stands on the ground dx px in front of the hips."""
        L = len(self.look.g['WEAPON']) - self.look.b['grip']; best = None
        for bend in range(10, 121, 5):
            q = self.look.solve({**pose, 'far_arm': (pose['far_arm'][0], bend)}); hx, hy = q['far_arm_pts'][-1]; x, y = q['hip'][0] + dx - hx, GROUND - .5 - hy; miss = abs(hypot(x, y) - L)
            if best is None or miss < best[0]: best = miss, bend, degrees(atan2(x, y))
        return {**pose, 'far_arm': (pose['far_arm'][0], best[1]), 'blade': best[2]}

    def walk_pose(self, f):
        """Eight drawings. The umbrella taps the ground once per stride, together with the near foot."""
        f %= 8; w = 2 * pi * f / 8; p = self.p(lean=2, near_leg=WALK[f], far_leg=WALK[(f + 4) % 8], head=(0, 0), shoulders=(-2, 2), near_arm=(-6 - 18 * cos(w), 24), far_arm=(40 + 6 * cos(w), 60))
        return self.cane(p, 17 - 2.7 * f) if f < 4 else {**p, 'far_arm': ((44, 56), (50, 54), (54, 50), (52, 48))[f - 4], 'blade': (14, 30, 38, 32)[f - 4]}      # nearer to the feet it looks like a third leg

    def walk_step(self, f): return self.walk_pose(f), dict(air=(-.032, -.01 + .02 * cos(pi * f / 2)))

    def walk(self):
        c = self.clip(self.walk_pose(0))
        for f in range(40): p, k = self.walk_step(f); c.add(p, 90, **k)
        c.frames = c.frames[-8:]; return c.frames

    # --- effects -----------------------------------------------------------------------------------------
    def pop(self, k, r=16):
        """The umbrella snaps open: drops fly off its rim. No ring: at this size a ring round a dome is a flying saucer."""
        C = self.c
        def f(im, q):
            o = down(q['blade'], 15, q['blade_pts'][0]); d = ImageDraw.Draw(im)
            for i, a in enumerate((-98, -66, -34, 0, 32, 68, 100)):
                s = r + 5 * k + 2 * (i % 2); l = 3 - k; x, y = down(q['blade'] + a, s, o); u, v = down(q['blade'] + a, s + l, o); d.line([round(x), round(y), round(u), round(v)], fill=C['pale' if (i + k) % 2 else 'accent'])
        return f if k < 3 else None

    def bolt(self, x, up, way, core, edge, long=0):
        """A shot: a flat bar with a bright core and two bits of tail. way: 1 flies right, -1 left."""
        def f(im, q):
            d = ImageDraw.Draw(im); X, y = round(CX + x), round(GROUND - up); bar = lambda a, b, r, c: d.rectangle([min(X - way * a, X - way * b), y - r, max(X - way * a, X - way * b), y + r], fill=c)
            bar(1, 8 + long, 1, edge); bar(0, 11 + long, 0, core); bar(14 + long, 18 + long, 0, edge); bar(21 + long, 22 + long, 0, edge)
        return f

    def knock(self, at, k, r=9, flat=1., arc=(0, 360)):
        """A blow: star, shock ring (flat < 1: lying; arc: only a part of it), a few shards."""
        C = self.c
        def f(im, q):
            o = at(q)
            if k < 2: burst(im, o, r + 3 - 3 * k, C['accent'], 3); burst(im, o, r - 1 - 3 * k, C['pale'], 1)
            if 0 < k < 4: hoop(im, o, (r + 6 * k) * min(1, 1 / flat), (r + 6 * k) * flat, C['pale' if k == 1 else 'accent' if k == 2 else 'deep'], max(1.2, 3.6 - k), *arc)
            shards(im, o, k, (C['accent'], C['pale'], C['deep']), 4, 6, 5)
        return f

    # --- guard -------------------------------------------------------------------------------------------
    def guard(self, c):
        """A shot comes in, the umbrella opens in its way, holds, and throws it back."""
        x = c.last['x']; C = self.c; brass = rgb(self.parts.PALETTE['g']); dome = lambda q: down(q['blade'], 23, q['blade_pts'][0]); s = {**self.SHIELD, 'x': x}; far, up = x + 96, GROUND - dome(self.look.solve(s))[1]
        shot = lambda d: paint(self.bolt(d, up, -1, C['pale'], brass))
        wait = self.p(x=x, lean=10, near_leg=(-24, 20, 10), far_leg=(34, 40, 0), far_arm=(40, 60), blade=96, near_arm=(-20, 40), head=(0, 1))
        c.add({**wait, 'lean': 5}, 60, front=shot(far - 6)); c.add(wait, 50, front=shot(far - 22))
        c.add({**s, 'weapon': 'HALF', 'lean': 11}, 40, snap=1, front=shot(far - 36)); c.add({**s, 'lean': 13}, 60, front=paint(self.pop(0)), air=(.08, 0))
        hit = {**s, 'lean': 4, 'far_arm': (62, 40), 'look': 'down'}
        for k, ms in enumerate((30, 90, 50, 50)):
            c.add({**hit, 'x': x - (2, 3, 6, 8)[k], 'blade': (93, 92, 91, 90)[k]}, ms, snap=1 if k == 0 else 2, air=(.22, -.05) if k < 2 else (.08, 0), front=paint(self.knock(dome, k, 10, arc=(250, 470))), back=self.puff(x - 14 - 2 * k, k - .5, -1, 1.3) if k else None, shake=(1, 2, 1, 0)[k])
        c.add({**s, 'x': x - 9, 'lean': 8, 'far_arm': (48, 66)}, 130)                                        # the quiet beat
        push = {**s, 'x': x - 1, 'lean': 22, 'near_leg': (-52, 8, 34), 'far_leg': (56, 60, 0), 'far_arm': (80, 8), 'near_arm': (-70, 20), 'blade': 90}
        for k, ms in enumerate((30, 60, 40, 40, 60)):
            fly = x + (66, 92, 108, 0, 0)[k]
            def back(im, q, k=k, fly=fly):
                if k < 3: self.bolt(fly, up, 1, C['pale'], C['accent'], (2, 14, 6)[k])(im, q)
                if k < 4: hoop(im, dome(q), 8 + 4 * k, 13 + 4 * k, C['pale' if k < 2 else 'accent' if k < 3 else 'deep'], max(1.2, 4 - k), 270, 450)
            c.add({**push, 'x': x - 1 + min(k, 2)}, ms, snap=1 if k == 0 else 2, air=(-.25, -.04) if k < 2 else (-.05, 0), front=paint(back), back=self.puff(x - 12, k, -1, 1.3) if k < 4 else None, shake=(0, 2, 1, 0, 0)[k], kill=[(far, up)] if k == 1 else ())
        c.add({**push, 'x': x + 1, 'weapon': 'HALF', 'lean': 14, 'far_arm': (56, 40)}, 60); return c

    # --- pogo --------------------------------------------------------------------------------------------
    def over(self, pose, x, up):
        """The pose placed so that the tip of the umbrella is at x and `up` px above the ground."""
        q = self.look.solve({**pose, 'x': 0, 'air': 0}); return {**pose, 'x': x - (q['tip'][0] - CX), 'air': up - (GROUND - q['tip'][1])}

    def pogo(self, c):
        """Up, down on one head, off it on to the next, and away."""
        x = c.last['x']; tip = lambda q: q['tip']; a, b = (x + 34, 30), (x + 74, 40); C = self.c
        lines = lambda n, l: paint(lambda im, q: [needle(im, (q['hip'][0] - 9 + 7 * i, q['hip'][1] - 30 - 5 * (i % 2)), 180, l + 5 * (i % 3), 1, C['pale' if i % 2 else 'accent'], C['accent'], back=0) for i in range(n)])
        c.add({**self.DIP, 'x': x}, 70); rise = self.p(look='up', lean=10, near_leg=(-26, 16, 60), far_leg=(50, 92, 20), near_arm=(-34, 10), far_arm=(80, 40), blade=100); first = self.over(self.DROP, *a)
        for k, (dx, h) in enumerate(((7, 18), (15, 33), (22, 42))): c.add({**rise, 'x': x + dx, 'air': h}, 40, air=(-.08, .10 - .03 * k), back=self.puff(x - 4, k))
        c.add({**self.DROP, 'x': first['x'] - 3, 'air': first['air'] + 20}, 80, air=(-.03, -.02))
        for i, (at, land) in enumerate(((a, first), (b, self.over(self.DROP, *b)))):
            c.add({**land, 'air': land['air'] + 9}, 30, snap=1, air=(0, -.3), back=lines(4, 12)); squash = {**land, 'far_leg': (82, 128, 20), 'near_leg': (-10, 112, 50), 'lean': 16}
            c.add({**land, 'flash': None}, 30, snap=1, air=(0, -.3), back=lines(4, 16), front=paint(self.knock(tip, 0, 9, .4)), shake=1)
            c.add(squash | {'air': land['air'] - 3}, 90, air=(0, -.1), front=paint(self.knock(tip, 1, 9, .4)), shake=2, kill=[(at[0], at[1] - 6)])
            goal = b[0] - 18 if i == 0 else b[0] + 14; X = land['x']; top = land['air'] + (22 if i == 0 else 18)
            for k, u in enumerate((.35, .65, .88)): c.add({**self.SPRING, 'x': X + (goal - X) * u * .8, 'air': land['air'] + (top - land['air']) * (1 - (1 - u) ** 2)}, 40, air=(-.04, .22 - .08 * k), front=paint(lambda im, q, k=k, at=at: self.knock(lambda _: (CX + at[0], GROUND - at[1]), k + 2, 9, .4)(im, q)) if k < 2 else None)
            if i == 0: n = self.over(self.DROP, *b); c.add({**self.DROP, 'x': n['x'] - 3, 'air': max(top, n['air'] + 14)}, 90, air=(-.02, -.03))
        fall = self.p(look='down', lean=10, near_leg=(-20, 40, 40), far_leg=(34, 50, 16), near_arm=(-92, 20), far_arm=(96, 20), blade=112); X = c.last['x']; h = c.last['air']
        for k, u in enumerate((.92, .68, .34)): c.add({**fall, 'x': X + 3 + 3 * k, 'air': h * u}, 50, air=(-.05, -.12 - .05 * k))
        land = {**self.DIP, 'look': 'down', 'x': X + 11}; c.add(land, 70, air=(0, -.1), back=both(self.puff(X + 18, 0, 1), self.puff(X + 4, 0, -1))); c.add({**land, 'lean': 18}, 50, back=both(self.puff(X + 18, 1.6, 1), self.puff(X + 4, 1.6, -1))); return c

    # --- glide -------------------------------------------------------------------------------------------
    def glide(self, c):
        """A jump, the umbrella opens, and she sinks slowly from side to side."""
        x = c.last['x']; c.add({**self.DIP, 'x': x}, 80)
        rise = self.p(look='up', lean=6, near_leg=(-26, 16, 60), far_leg=(50, 92, 20), near_arm=(-34, 10), far_arm=(140, 20), blade=172)
        for k, h in enumerate((14, 28, 38, 43)): c.add({**rise, 'x': x + 4 * k + 3, 'air': h}, 40, air=(-.06, .10 - .03 * k), back=self.puff(x - 4, k))
        g = self.HANG; X = x + 17; c.add({**g, 'weapon': 'HALF', 'x': X, 'air': 45}, 50, air=(-.02, -.04)); c.add({**g, 'x': X + 1, 'air': 46}, 60, air=(0, -.10), snap=1, front=paint(self.pop(0))); n = 18
        self.sink(c, X, 46, n, pop=1); return c

    def sink(self, c, X, h, n, pop=1):
        """Hanging from the open umbrella: down from h px in n drawings, from side to side, then the landing."""
        g = self.HANG
        for k in range(n):
            u = (k + 1) / n; s = sin(2 * pi * k / 9); v = cos(2 * pi * k / 9)
            p = {**g, 'look': 'up' if k < 4 else 'level' if k < 13 else 'down', 'x': X + 2 + 2.6 * k + 3 * s, 'air': h - (h - 8) * u ** 1.15, 'lean': 3 - 7 * v, 'blade': 180 - 5 * v, 'near_leg': (-10 + 14 * v, 36 + 8 * s, 40), 'far_leg': (22 + 12 * v, 48 - 10 * s, 30), 'near_arm': (-34 + 12 * s, 20)}
            c.add(p, 90, air=(-.03 - .05 * v, -.075), snap=5, front=paint(self.pop(k + pop)) if k < 2 else None)
        L = {**g, 'look': 'down', 'x': X + 4.2 + 2.6 * n, 'air': 0, 'lean': 10, 'near_leg': (-14, 40, 0), 'far_leg': (38, 56, 0), 'far_arm': (122, 44)}
        c.add(L, 80, air=(0, -.06), back=both(self.puff(X + 10.2 + 2.6 * n, 0, 1, .8), self.puff(X - 1.8 + 2.6 * n, 0, -1, .8))); c.add({**L, 'look': 'level', 'lean': 5, 'near_leg': (-10, 18, 0), 'far_leg': (22, 26, 0)}, 90, back=both(self.puff(X + 10.2 + 2.6 * n, 1.6, 1, .8), self.puff(X - 1.8 + 2.6 * n, 1.6, -1, .8)))
        c.add({**L, 'look': 'level', 'lean': 2, 'near_leg': (-7, 4, 0), 'far_leg': (12, 8, 0), 'far_arm': (110, 50), 'weapon': 'HALF'}, 70)

    # --- swing -------------------------------------------------------------------------------------------
    def lamp(self, up):
        """A street lamp she can hang from: a post, an arm to the right, a brass ring at x = 0, `up` px above the ground."""
        c = {k: rgb(v) for k, v in self.parts.PALETTE.items()}
        def f(im):
            d = ImageDraw.Draw(im); y = GROUND - up - 7; box = lambda x0, y0, x1, y1, k: d.rectangle([CX + x0, y0, CX + x1, y1], fill=c[k])
            for r, a in ((17, 26), (9, 56)): h = Image.new('RGBA', SIZE); ImageDraw.Draw(h).ellipse([CX + 15 - r, y + 3 - r, CX + 15 + r, y + 3 + r], fill=c['g'][:3] + (a,)); im.alpha_composite(h)
            box(-15, y + 3, -13, GROUND - 1, 'M'); box(-13, y + 3, -13, GROUND - 1, 'v'); box(-17, GROUND - 6, -11, GROUND - 1, 'M'); box(-11, GROUND - 6, -11, GROUND - 1, 'v'); box(-18, GROUND - 2, -10, GROUND - 1, 'M')
            box(-14, y + 1, 20, y + 2, 'M'); box(-13, y, 19, y, 'v'); box(-15, y + 1, -13, y + 3, 'M'); box(-12, y + 3, -10, y + 4, 'M'); box(-10, y + 3, -8, y + 3, 'M')
            box(10, y + 3, 20, y + 3, 'M'); box(11, y + 4, 19, y + 5, 'g'); box(13, y + 4, 17, y + 4, 'W')
            box(0, y + 3, 0, y + 4, 'M'); [box(*q, 'g') for q in ((-1, y + 5, 1, y + 5), (-2, y + 6, -2, y + 8), (2, y + 6, 2, y + 8), (-1, y + 9, 1, y + 9))]
        return f

    def hung(self, a, R, **k):
        """Hanging from the ring R by the handle, a degrees behind it (negative: in front). The pose is moved until the hook sits in the ring."""
        p = self.p(weapon='HOOK', grip=1, lean=a * .8, far_arm=(174 - a, 8), blade=180 - a, head=(-1, 1) if a > 15 else (0, 0), **k); q = self.look.solve({**p, 'x': 0, 'air': 0})
        return {**p, 'x': R[0] - (q['tip'][0] - CX), 'air': R[1] - 1 - (GROUND - q['tip'][1])}

    def swing(self, c):
        """A leap, the handle catches a street lamp, she swings through under it, lets go and sails on under the open umbrella."""
        x = c.last['x']; C = self.c; R = (x + 58, 80); c.prop(self.lamp(R[1]), R[0]); O = (CX + R[0], GROUND - R[1])
        def trail(a0, a1):
            """Three thin arcs behind her feet and coat. A filled one looks like a surfboard."""
            def f(im, q):
                d = ImageDraw.Draw(im)
                for r, u0, u1, k in ((48, 0, .8, 'accent'), (43, .3, .9, 'pale'), (37, .1, .6, 'deep')):
                    p = [down(-(a0 + (a1 - a0) * (u0 + (u1 - u0) * i / 12)), r, O) for i in range(13)]; d.line([(round(X), round(Y)) for X, Y in p], fill=C[k])
            return paint(f)
        rise = self.p(look='up', weapon='HOOK', grip=1, lean=14, near_leg=(-34, 16, 60), far_leg=(44, 88, 20), near_arm=(-40, 14), far_arm=(118, 34), blade=140); catch = self.hung(44, R, look='up', near_leg=(-40, 30, 50), far_leg=(-8, 62, 40), near_arm=(-70, 10))
        c.add({**self.DIP, 'x': x}, 60)
        for k, u in enumerate((.35, .68, .92)): c.add({**rise, 'x': x + (catch['x'] - x) * u, 'air': catch['air'] * (1 - (1 - u) ** 2), 'blade': (120, 134, 142)[k]}, 40, air=(-.14, .10 - .03 * k), back=self.puff(x - 4, k))
        glint = lambda k: paint(lambda im, q: (burst(im, O, 6 - 2 * k, C['accent'], 3, 6), burst(im, O, 4 - 2 * k, C['pale'], 1, 6)))
        c.add(catch, 40, snap=1, air=(-.10, .02), front=glint(0)); c.add(self.hung(47, R, look='level', near_leg=(-52, 34, 50), far_leg=(-22, 60, 40), near_arm=(-76, 10)), 80, air=(-.02, -.02), front=glint(1))      # the quiet beat
        A = (34, 12, -12, -32, -42); L = (((-54, 30, 50), (-30, 52, 40)), ((-40, 26, 44), (-20, 46, 40)), ((-4, 14, 40), (18, 30, 36)), ((28, 8, 30), (52, 20, 20)), ((44, 12, 20), (68, 34, 10)))
        for k, a in enumerate(A):
            old = ((44,) + A)[max(0, k - 1)]
            c.add(self.hung(a, R, look='level' if k < 3 else 'up', near_leg=L[k][0], far_leg=L[k][1], near_arm=(-66 + 6 * k, 14)), (50, 40, 40, 50, 60)[k], air=((-.10, 0), (-.30, .02), (-.34, .04), (-.20, .10), (-.05, .06))[k], back=trail(old + 6, a + 4) if 0 < k < 4 else None)
        top = self.hung(-45, R, look='up', near_leg=(48, 18, 20), far_leg=(74, 44, 10), near_arm=(-34, 14)); c.add(top, 80, air=(.02, .01))
        X, h = top['x'], top['air']; fly = self.p(look='up', lean=-14, near_leg=(20, 30, 40), far_leg=(56, 50, 20), near_arm=(-80, 0), far_arm=(110, 30), blade=150)
        c.add({**fly, 'weapon': 'HOOK', 'grip': 1, 'x': X + 7, 'air': h + 7}, 40, air=(-.10, -.02), front=glint(0)); c.add({**fly, 'lean': -8, 'blade': 172, 'x': X + 13, 'air': h + 11}, 50, air=(-.08, -.03))
        c.add({**self.HANG, 'weapon': 'HALF', 'x': X + 17, 'air': h + 12}, 50, air=(-.04, -.05)); c.add({**self.HANG, 'x': X + 19, 'air': h + 12}, 60, air=(-.02, -.10), snap=1, front=paint(self.pop(0)))
        self.sink(c, X + 19, h + 12, 14); return c

    # --- rest --------------------------------------------------------------------------------------------
    def motes(self, t):
        """Three small lights that drift up beside her and blink."""
        C = self.c
        def f(im, q):
            for i, (dx, h, s) in enumerate(((36, 20, .55), (-32, 30, .4), (47, 38, .7))):
                u = (t * s / 14 + i * .37) % 1
                if .12 < u < .9: im.putpixel((round(q['hip'][0] + dx + 3 * sin(t * .3 + i * 2)), round(GROUND - h - 18 * u)), C['accent' if .3 < u < .7 else 'deep'])
        return paint(f)

    def rest(self, c, n=34):
        """She sits down, opens the umbrella over her head and looks at the moon."""
        x = c.last['x']; low = self.p(x=x, look='down', lean=22, near_leg=(40, 96, 0), far_leg=(66, 104, 0), far_arm=(30, 60), blade=60, near_arm=(-20, 10), head=(0, 1)); s = {**self.SIT, 'x': x - 3}
        c.to(low, 2, 80); c.add({**s, 'lean': 4, 'look': 'level', 'near_leg': (84, 50, -30), 'far_leg': (84, 40, -30), 'weapon': 'WEAPON', 'grip': None, 'blade': 150}, 90, air=(0, -.04)); c.add({**s, 'weapon': 'HALF', 'look': 'level', 'lean': -4}, 80); c.add(s, 80, front=paint(self.pop(0)))
        for k in range(n):
            w = 2 * pi * k / 17; c.add({**s, 'lean': -9 + .9 * sin(w), 'blade': 184 + 1.2 * sin(w - .8), 'near_leg': (94, 6, -62 + (14 if k % 17 in (6, 8) else 0)), 'eye': 'shut' if k % 17 == 12 else 'open'}, 100, air=(-.02 - .02 * sin(w), 0), front=self.motes(k))
        c.add({**s, 'weapon': 'HALF', 'look': 'level'}, 80); c.add({**s, 'lean': 4, 'look': 'level', 'near_leg': (84, 50, -30), 'far_leg': (84, 40, -30), 'weapon': 'WEAPON', 'grip': None, 'blade': 60, 'far_arm': (30, 60)}, 80); c.to({**low, 'x': x}, 1, 80); return c

    # --- film --------------------------------------------------------------------------------------------
    def travel(self, c, i, name):
        """How she gets to the next skill: on foot, but at a run to the ones that need a jump."""
        if name in ('guard', 'rest'):
            for f in range(20 if i == 0 else 16): p, k = self.walk_step(f); c.add(p, 90, dx=2.7, **k)
            c.to({**self.ready, 'x': 0}, 2, 70)
        else:
            for f in range(12): p, k = self.run_step(f); c.add(p, 60, dx=6.5, **k)
            if name != 'swing': c.add({**self.SKID, 'x': 0}, 60, dx=4, back=self.puff(14, 0, 1))           # into the swing she runs without stopping


MOVES = Small
