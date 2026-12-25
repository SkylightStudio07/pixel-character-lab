"""Gate Lancer: her own poses for the shared moves, a straight thrust, a full wheel, a falling bar, and one signature move.

The pole is held in two hands and the hold slides along it (grip, near_grip, over: see px_actor.py). Light breaks up into the
stripes of the barrier. Effects use only ROLES colours."""
from math import atan2, cos, degrees, hypot, pi, radians, sin

import numpy as np
from PIL import Image, ImageDraw

from px_actor import CX, GROUND, SIZE
from px_moves import FAN, FAN_LOW, FAN_UP, RUN, Moves, both, ease, paint
from px_rig import burst, down, hoop, mix, needle, shards, smear, splash

NEAR_LAMP, FAR_LAMP = 7, 2                                              # their places in ROPES


def striped(im, at, step, keep, twist=.05, phase=0.):
    """Cut a crescent into the stripes of the bar: only slanted pieces of it stay. step: degrees from one stripe to the next."""
    a = np.array(im); y, x = np.mgrid[0:SIZE[1], 0:SIZE[0]]; dx, dy = x - at[0], y - at[1]
    a[((np.degrees(np.arctan2(dx, dy)) + np.hypot(dx, dy) * twist * 20) / step + phase) % 1 > keep] = 0; return Image.fromarray(a, 'RGBA')


class Keeper(Moves):
    SKILLS = ['express']
    HOME = STAGE = dict(express=-76)                                    # where a skill starts on the canvas, as a clip and in the film
    SPOTS = ((82, 32), (74, 64), (80, 54))

    def __init__(self, parts):
        super().__init__(parts); C = self.c; self.soft = lambda k, a: C[k][:3] + (a,); self.ready = self.plant(self.ready, up=28); P = self.p; two = dict(over=True)
        self.COIL = P(**two, lean=-10, near_leg=(-24, 34, 4), far_leg=(34, 34, 0), far_arm=(68, 10), blade=90, grip=44, near_grip=-24, head=(-1, 1))
        self.LUNGE = P(**two, x=9, lean=36, near_leg=(-60, 4, 38), far_leg=(68, 74, 0), far_arm=(80, 4), blade=90, grip=13, near_grip=-9, head=(-1, 2))
        self.LOW = P(**two, lean=36, near_leg=(-34, 36, 20), far_leg=(54, 82, 0), far_arm=(-34, 6), blade=-86, grip=26, near_grip=6, head=(-1, 2))
        self.RISE = P(**two, look='up', x=16, lean=-10, near_leg=(-32, 8, 26), far_leg=(16, 8, 0), far_arm=(140, 14), blade=160, grip=20, near_grip=-13)
        self.LEAP = P(look='down', air=17, lean=-12, near_leg=(-22, 78, 50), far_leg=(62, 92, 20), far_arm=(168, 12), blade=226, grip=22, near_arm=(30, 30), head=(-1, 0))
        self.SLAM = P(**two, look='down', x=30, lean=46, near_leg=(-46, 26, 42), far_leg=(70, 94, 0), far_arm=(56, 6), blade=80, grip=16, near_grip=-11, head=(0, 3))
        self.FLAT = P(**two, look='up', lean=72, near_leg=(-66, 14, 50), far_leg=(20, 96, 40), far_arm=(82, 2), blade=90, grip=30, near_grip=-14, head=(0, 4), air=5)
        self.CROUCH = P(**two, lean=36, near_leg=(-34, 40, 30), far_leg=(52, 82, 0), far_arm=(50, 14), blade=88, grip=40, near_grip=-21, head=(-1, 2))
        self.SKID = P(**two, lean=-14, near_leg=(-8, 62, 20), far_leg=(52, 16, -8), far_arm=(62, 20), blade=206, grip=28, near_arm=(-44, 60), head=(0, 1))
        self.HURT = P(x=-6, lean=-26, near_leg=(-34, 10, 10), far_leg=(26, 4, -14), near_arm=(50, 40), far_arm=(76, 30), blade=140, grip=24, head=(-2, 1), eye='shut')
        self.WIND1 = {k: self.COIL[k] for k in ('far_arm', 'blade', 'grip', 'near_grip')}                        # px_scene.py: how she draws back out of the skid

    def plant(self, pose, at=17., up=None, tilt=180.):
        """The pose with the pole standing on the ground `at` px in front of her; the far hand closes on it `up` px above the ground."""
        p = {**self.look.ready, **pose}; q = self.look.solve(p); s = q['at'](3, 3.5); y = GROUND - (up or GROUND - s[1] - 3); foot = (CX + p['x'] + at, GROUND)
        hand = (foot[0] + (foot[1] - y) * sin(radians(tilt)), y); a, e, h = self.look.grab(s, hand, tilt, 0); u = degrees(atan2(e[0] - a[0], e[1] - a[1]))
        return {**p, 'far_arm': (u, degrees(atan2(h[0] - e[0], h[1] - e[1])) - u), 'blade': tilt, 'grip': hypot(foot[0] - h[0], foot[1] - h[1])}

    # --- effects ------------------------------------------------------------------------------------------
    def lance(self, im, q, lo, hi, wide, colour, bars=0., phase=0., grow=0.):
        """The spear drawn again as one huge blade of light: a thin shaft from lo, then a leaf with its shoulders just behind the real blade and
        its point at hi (px from the tip). bars > 0 leaves only that share of it, cut into chevrons that point the way of the thrust."""
        (x, y), a = q['tip'], q['blade']; ux, uy = down(a, 1); nx, ny = -uy, ux; sh = max(lo, -24); w = wide / 2
        out = lambda s, v: (round(x + s * ux + v * nx), round(y + s * uy + v * ny)); L = hi - sh
        prof = [(lo - grow, 0), (lo + (sh - lo) * .6, w * .2 + grow * .6), (sh - 1, w * .3 + grow)] + [(sh + L * u - grow * (1 - u), w * v + grow) for u, v in ((0, .42), (.05, .74), (.12, .96), (.2, 1), (.3, .92), (.46, .68), (.64, .42), (.82, .19))] + [(hi + grow * 2.5, 0)]
        o = Image.new('RGBA', SIZE); ImageDraw.Draw(o).polygon([out(s, v) for s, v in prof] + [out(s, -v) for s, v in prof[::-1]], fill=colour)
        if bars:
            A = np.array(o); Y, X = np.mgrid[0:SIZE[1], 0:SIZE[0]]; s = (X - x) * ux + (Y - y) * uy; n = np.abs((X - x) * nx + (Y - y) * ny)
            A[((s + n * 1.2) / 17 + phase) % 1 > bars] = 0; o = Image.fromarray(A, 'RGBA')
        im.alpha_composite(o)

    def thrust(self, seed=1, long=66, wide=30):
        """Six drawings of a thrust, in the same form as slash(): the blade of light passes behind her, the flare sits on the point."""
        C, S = self.c, self.soft; L = self.lance; tail = -112
        def bow(k):                                                     # air pushed aside: two thick crescents that open away from the point
            def f(im, q):
                for d, s in ((26, 1.), (50, .62)):
                    t = (5.5 - 1.3 * k) * s
                    if t > .9: hoop(im, down(q['blade'], d + 7 * k, q['tip']), (8 + 2 * k) * s, (22 + 2 * k) * s, C['pale' if k < 3 else 'accent'], t, -86, 86)
            return f
        def flare(k):
            def f(im, q):
                o = down(q['blade'], 2, q['tip'])
                if k < 2:
                    needle(im, o, q['blade'] + 90, (44, 36)[k], (7, 4)[k], C['pale'], C['accent'], back=1)
                    if k: needle(im, o, q['blade'] + 47, 28, 3, C['pale'], C['accent'], back=1); burst(im, o, 15, C['accent'], seed + 3)
                    burst(im, o, (17, 11)[k], C['pale'], seed)
                if k: shards(im, o, k, (C['accent'], C['pale'], C['deep']), seed, 11, 9, 5)
            return f
        def lines(k):                                                   # thin lines beside the lance
            def f(im, q):
                x, y = q['tip']
                for n, lo, hi in ((-17, -74, 6), (12, -96, -18), (-11, -108, -50)):
                    lo += 26 * k; hi += 12 * k
                    if lo < hi: ImageDraw.Draw(im).line([round(x + lo), round(y + n), round(x + hi), round(y + n)], fill=C['pale' if n < -12 or n > 0 else 'accent'])
            return f
        return [(paint(*[lambda im, q, g=g, a=a: L(im, q, tail, long, wide, S('accent', a), grow=g) for g, a in ((7, 60), (3, 130))], lambda im, q: burst(im, down(q['blade'], 2, q['tip']), 27, C['accent'], seed + 3, 11), lambda im, q: L(im, q, tail, long, wide, C['pale'])), paint(flare(0))),
                (paint(*[lambda im, q, g=g, a=a: L(im, q, tail, long + 2, wide, S('accent', a), grow=g) for g, a in ((8, 60), (4, 130))], lambda im, q: L(im, q, tail, long + 2, wide, C['accent']), lambda im, q: L(im, q, tail + 16, long - 8, wide * .46, C['pale']), lines(0)), paint(bow(0), flare(1))),
                (paint(lambda im, q: L(im, q, tail + 30, long + 4, wide, S('accent', 90), grow=3), lambda im, q: L(im, q, tail + 30, long + 4, wide * .9, C['accent'], .76), lambda im, q: L(im, q, tail + 52, long - 4, 6, C['pale']), lines(1)), paint(bow(1), flare(2))),
                (paint(lambda im, q: L(im, q, tail + 60, long + 5, wide * .66, C['accent'], .6, .25), lines(2)), paint(bow(2), flare(3))),
                (paint(lambda im, q: L(im, q, tail + 84, long + 6, wide * .42, C['deep'], .46, .5)), paint(flare(4))),
                (paint(lambda im, q: L(im, q, tail + 100, long + 6, 7, C['accent'], .3, .7)), None)]

    def slash(self, start=0, reach=60, thick=.3, fan=FAN, seed=1, spark=24, flare=1., kind='swing'):
        """kind 'thrust' is a lance. A swing is the shared crescent, breaking into the stripes of the bar as it
        wears away; kind 'gate' adds the bar of light that lies on the ground after the last hit."""
        if kind == 'thrust': return self.thrust(seed)
        C, S = self.c, self.soft; fx = [list(p) for p in super().slash(start, reach, thick, fan, seed, spark, flare)]; at = lambda q: q['far_arm_pts'][0]
        arc = lambda colour, **k: lambda q: smear(SIZE, at(q), q['tip'], start, colour, reach, thick=thick, floor=GROUND - 1, **k)
        cut = lambda colour, keep, ph, **k: lambda q: striped(arc(colour, **k)(q), at(q), 17, keep, phase=ph)
        if kind == 'swing': fx[2][0] = both(arc(S('accent', 70), tail=.40, thin=.85, grow=3), arc(C['accent'], tail=.39, thin=.85), arc(C['pale'], tail=.46, thin=.2))      # the half behind her is gone at once, or a lone fin stays there
        fx[2][0] = both(fx[2][0], cut(C['deep'], .16, 0, tail=.3 if kind != 'swing' else .39, thin=.8))
        fx[3][0] = cut(C['accent'], .66, 0, tail=.42, thin=.62); fx[4][0] = cut(C['deep'], .5, .1, tail=.6, thin=.42); fx[5][0] = cut(C['accent'], .28, .2, tail=.66, thin=.2)
        if kind == 'gate':
            def ground(k):
                def f(im, q):
                    x = q['tip'][0] - 4; d = ImageDraw.Draw(im); lo, hi = x - (66, 70, 60, 44, 20, 0)[k], x + (60, 66, 70, 72, 70, 66)[k]; h = (7, 7, 6, 4, 2, 1)[k]      # the closed gate: a striped bar of light on the ground
                    if k < 3: d.polygon([(lo - 8, GROUND), (lo + 6, GROUND - h - 4), (hi - 12, GROUND - h - 4), (hi + 14, GROUND)], fill=S('accent', (120, 120, 70)[k]))
                    for i in range(18):
                        a, b = lo + 14 * i, lo + 14 * i + (14, 14, 14, 9, 7, 4)[k]
                        if b <= hi: d.polygon([(round(v), round(w)) for v, w in ((a, GROUND), (a + h, GROUND - h), (b + h, GROUND - h), (b, GROUND))], fill=C['pale' if k == 0 or (k < 4 and i % 2 == 0) else 'accent' if k < 4 or k == 5 else 'deep'])
                    if 0 < k < 3: splash(im, (x + 8, GROUND), k, (C['pale'], C['accent']), 4, 26, 40, 4)
                return f
            def bar(k):                                                 # the shock runs on along the ground, one ring
                return lambda im, q: hoop(im, (q['tip'][0] - 6, GROUND - 2), 20 + 11 * k, 4 + 1.6 * k, C['pale' if k < 2 else 'accent' if k < 4 else 'deep'], max(1.2, 4 - .8 * k), 0, 180)
            for k in range(6): fx[k][0] = both(fx[k][0], paint(ground(k))); fx[k][1] = both(fx[k][1], paint(bar(k)) if 0 < k < 5 else None)
        return [tuple(p) for p in fx]

    # --- the shared moves, her way ----------------------------------------------------------------------------
    def idle_pose(self, f, n=16):
        w = 2 * pi * f / n; r = self.look.ready; up = .5 + .5 * sin(w); a, b = r['far_leg'], r['near_leg']
        return self.plant(self.p(lean=r['lean'] + .7 * sin(w), far_leg=(a[0] + 1.5 * sin(w), a[1] + 5 * up, a[2]), near_leg=(b[0] - 1.5 * up, b[1] + 4 * up, b[2]),
                                 near_arm=(r['near_arm'][0] + 2 * sin(w - .6), r['near_arm'][1]), eye='shut' if f % n == 11 else 'open'), up=28)

    def idle(self, n=16):
        c = self.clip()
        for f in range(n * 3): w = 2 * pi * f / n; c.add(self.idle_pose(f, n), 80, air=(-.020 - .030 * sin(w), -.014 * sin(w + .8)))
        c.frames = c.frames[-n:]; return c.frames                                             # the first loops only settle the hair

    def run_pose(self, f, lean=25):
        a, b = RUN[f % 8], RUN[(f + 4) % 8]; w = 2 * pi * f / 8
        return self.p(lean=lean + 2 * cos(2 * w), near_leg=a, far_leg=b, air=(0, 0, 0, 2)[f % 4], head=(-2, 1), near_arm=(-52 + 16 * cos(w), 26),
                      far_arm=(-34 - 8 * cos(w), 10), blade=-80 - 4 * cos(w), grip=24)

    def run_step(self, f):
        p, k = super().run_step(f); w = pi * f / 2; return p, {**k, 'air': (-.16 - .05 * sin(w), -.03 + .12 * cos(w + .6))}        # the push swings with every step, so a wave runs down the tails

    def hurt(self):
        c = self.clip(); c.add(self.ready, 150); h = self.HURT; hit = lambda q: q['at'](5, 4)
        c.add({**h, 'flash': self.parts.ROLES['pale']}, 40, front=self.sparks(0, FAN, at=hit), snap=1, air=(.5, -.2)); c.add({**h, 'x': -10}, 60, front=self.sparks(1.5, FAN, at=hit), air=(.4, -.16))      # thrown back: the hair stays in front
        c.add({**h, 'x': -13, 'lean': -22}, 80, back=self.puff(-14, 1), air=(.1, -.04)); c.to(self.ready, 4, 60); c.add(self.ready, 150); return c.frames

    def dash(self):
        c = self.clip(); c.add(self.ready, 120); c.add({**self.CROUCH, 'x': -4}, 60, air=(-.3, -.1))
        c.actor.frame({**self.FLAT, 'x': 6}, 140, air=(-.6, -.07))         # not a drawing: lays the tails back, or the pale silhouette grows a trunk
        for k in range(4):
            c.add({**self.FLAT, 'x': (6, 8, 9, 9)[k], 'flash': self.parts.ROLES['pale'] if k == 0 else None}, 40, air=(-.6, -.08), snap=1, back=both(self.streak(5, k), self.puff(-8, k * 1.2, big=1.1)))
        c.add({**self.SKID, 'x': 9}, 50, back=self.puff(30, 0, 1)); c.add({**self.SKID, 'lean': -8, 'x': 10}, 60, back=self.puff(30, 1.5, 1))
        c.to(self.ready, 4, 50); c.add(self.ready, 150); return c.frames

    def jump(self):
        """She pushes off the planted pole, turns it over her knees at the top and lands behind it."""
        P = self.p; c = self.clip(); c.add(self.ready, 150); stand = lambda p, **k: self.plant(p, **k)
        low = P(lean=16, near_leg=(-20, 72, 0), far_leg=(56, 92, 0), near_arm=(20, 50), head=(-1, 2)); c.add(stand(low, at=16, up=30), 60)
        up = P(look='up', lean=10, near_leg=(-34, 16, 60), far_leg=(44, 92, 20), near_arm=(-30, 14)); fl = P(look='down', lean=12, near_leg=(-20, 40, 40), far_leg=(34, 50, 16), near_arm=(-92, 20), far_arm=(96, 14), blade=164, grip=30)
        c.add(stand({**up, 'air': 11}, at=14, up=38), 50, air=(-.02, .12), back=both(self.puff(-4, 0), self.puff(14, 0, 1, .7)))
        c.add(stand({**up, 'air': 21}, at=9, up=44, tilt=172), 50, air=(-.04, .10), back=both(self.puff(-4, 1), self.puff(14, 1, 1, .7)))
        c.add({**up, 'air': 27, 'far_arm': (60, 30), 'blade': 148, 'grip': 40}, 50, air=(-.05, .05), back=self.puff(-4, 2)); top = P(look='level', air=30, lean=16, near_leg=(-6, 84, 40), far_leg=(54, 96, 20), far_arm=(66, 20), blade=112, grip=34, near_grip=-15, over=True)
        c.add(top, 60, air=(-.05, 0), back=self.puff(-4, 3)); c.add({**top, 'air': 30, 'blade': 122}, 60, air=(-.05, -.04))
        for k, h in enumerate((26, 18, 8)): c.add({**fl, 'air': h}, 50, air=(-.04, -.14 - .05 * k))
        land = stand({**low, 'look': 'down', 'lean': 24, 'near_arm': (-70, 30)}, at=17, up=28)
        c.add(land, 60, air=(0, -.12), back=both(self.puff(8, 0, 1), self.puff(-8, 0, -1))); c.add(stand({**land, 'lean': 18}, at=17, up=29), 60, back=both(self.puff(8, 1.6, 1), self.puff(-8, 1.6, -1)))
        c.to(self.ready, 3, 50); c.add(self.ready, 150); return c.frames

    HIT1 = dict(kind='thrust', start=0, reach=60, fan=FAN, seed=1)
    HIT2 = dict(start=-196, reach=78, thick=.27, fan=FAN_UP, seed=2, spark=28, flare=.55)
    HIT3 = dict(kind='gate', start=386, reach=88, thick=.3, fan=FAN_LOW, seed=5, spark=36)

    def glint(self, r, seed=2, k='pale'): return paint(lambda im, q: burst(im, down(q['blade'], -8, q['tip']), r, self.c[k], seed, 4))

    def hit1(self, c):
        x = c.last['x'] - 5; c.add({**mix(c.last, self.COIL, .6), 'x': x + 2, 'blade': 118, 'grip': 38, 'near_grip': -20, 'over': True}, 40); c.add({**self.COIL, 'x': x}, 50)
        c.add({**self.COIL, 'x': x - 2, 'lean': -14, 'grip': 47}, 70, front=self.glint(7)); self.strike(c, {**self.LUNGE, 'x': x + 20}, times=(30, 70, 40, 40, 50, 50), pull=(-.42, -.10), **self.HIT1)

    def hit2(self, c):
        x = c.last['x']; c.add({**self.LOW, 'x': x, 'lean': 26, 'far_arm': (-20, 6)}, 40)
        c.add({**self.LOW, 'x': x}, 50); c.add({**self.LOW, 'x': x - 1, 'lean': 41}, 60, front=self.glint(7, 3)); self.strike(c, {**self.RISE, 'x': x + 7}, times=(30, 70, 40, 40, 50, 50), pull=(-.30, .06), after=(-.10, .02), **self.HIT2)

    def hit3(self, c):
        x = c.last['x']; u = {**self.LEAP, 'x': x + 5}
        c.add({**mix(c.last, u, .5), 'air': 9, 'over': False, 'near_grip': None}, 40, air=(0, .08)); c.add({**u, 'air': 16}, 50, air=(0, .04)); c.add({**u, 'air': 18, 'blade': 236, 'lean': -16}, 80, air=(-.02, -.05), front=self.glint(7, 3))
        self.strike(c, {**self.SLAM, 'x': x + 16}, times=(30, 90, 50, 50, 50, 60), pull=(-.18, -.40), after=(-.06, -.14), dust=(30, -16), **self.HIT3); c.add(c.last, 110)


    # --- signature: the night express ----------------------------------------------------------------------------
    def lamps(self, near, far):
        """The two hair lamps as a crossing signal: 1 lit, 0 dark, None as drawn."""
        C, S = self.c, self.soft
        def f(im, q):
            for on, i in ((far, FAR_LAMP), (near, NEAR_LAMP)):
                x, y = q['pins'][i]; x, y = round(x), round(y) + 3; disc = lambda r, col: ImageDraw.Draw(im).ellipse([x - r, y - r, x + r - 1, y + r - 1], fill=col)
                if on == 0: disc(2, C['deep'])
                if on: g = Image.new('RGBA', SIZE); ImageDraw.Draw(g).ellipse([x - 6, y - 6, x + 5, y + 5], fill=S('accent', 120)); im.alpha_composite(g); disc(3, C['accent']); disc(2, C['pale'])
        return paint(f)

    def bell(self, i, age):
        """The sound of the bell: two rings spreading behind her from one lamp."""
        C, S = self.c, self.soft
        def f(im, q):
            x, y = q['pins'][i]; at = (round(x), round(y) + 3)
            for r, w, k in ((13 + 9 * age, 4 - 1.6 * age, C['pale']), (22 + 11 * age, 2.4 - age, C['accent'])): hoop(im, at, r + 2, r + 2, S('accent', 70), w + 4); hoop(im, at, r, r, k, max(1.2, w))
        return paint(f)

    def rails(self, x0, x1, lit=1.):
        """Two rails of light on the ground, with a bright pulse running along them."""
        def f(im, q):
            d = ImageDraw.Draw(im); a, b = CX + x0, CX + x0 + (x1 - x0) * min(1, lit)
            d.line([a, GROUND - 1, b, GROUND - 1], fill=self.c['accent']); d.line([a, GROUND - 3, b, GROUND - 3], fill=self.soft('accent', 110))
            if lit <= 1: d.line([b - 26, GROUND - 1, b, GROUND - 1], fill=self.c['pale']); d.line([b - 12, GROUND - 3, b, GROUND - 3], fill=self.c['pale'])
        return paint(f)

    def train(self, k):
        """The express, drawn in one go behind her: her point is its nose. k: 0 all white, 1 everything on, then the carriage wears away from
        the back into flat slats; the lit windows stay in the air and go out one after another."""
        C, S = self.c, self.soft
        def f(im, q):
            tx, ty = q['tip'][0] + 20, q['tip'][1]; back = 13; roof, floor = GROUND - 60, GROUND - 5; far = tx - back
            def shell(col, g=0., lo=back):
                nose = ((0, 0), (5, .09), (14, .19), (28, .31), (42, .46), (55, .64), (68, .80), (84, .93), (104, 1)); belly = ((0, 0), (5, .35), (13, .7), (24, 1))       # (px back from the point, share of the height)
                pts = [(tx + g * 2.5, ty)] + [(tx - x + g * .6, ty + (roof - ty) * h - g) for x, h in nose[1:]] + [(lo, roof - g), (lo, floor + g)] + [(tx - x + g * .6, ty + (floor - ty) * h + g) for x, h in belly[:0:-1]]
                o = Image.new('RGBA', SIZE); ImageDraw.Draw(o).polygon([(round(x), round(y)) for x, y in pts], fill=col); a = np.array(o)
                for y in range(SIZE[1]): a[y, :back + ((y // 3) * 29 + (y // 3) ** 2 * 7) % 34] = 0          # the rear end is torn into streaks
                return Image.fromarray(a, 'RGBA')
            def slats(o, keep, bite, seed=0):                          # rows of different length, eaten from the back
                a = np.array(o)
                for y in range(int(roof) - 12, GROUND):
                    r = y // 3; h = ((r * 7 + seed * 5) % 11) / 11
                    if h > keep: a[y] = 0
                    else: a[y, :max(0, int(back + far * bite * (.45 + .8 * h)))] = 0
                return Image.fromarray(a, 'RGBA')
            wins = [tx - 146 - 19 * i for i in range(20) if tx - 146 - 19 * i > back + 24]
            def windows(col, keep=1., tall=11, edge=None):
                d = ImageDraw.Draw(im)
                for i, x in enumerate(wins):
                    if ((i * 5 + 2) % 9) / 9 < keep: d.rectangle([round(x), roof + 12, round(x) + 12, roof + 12 + tall], fill=col, outline=edge)
            if k == 0: [im.alpha_composite(shell(c, g)) for g, c in ((8, S('accent', 70)), (4, S('accent', 150)), (0, C['pale']))]
            elif k == 1:
                [im.alpha_composite(shell(c, g)) for g, c in ((9, S('accent', 70)), (4, S('accent', 140)), (0, C['pale']))]; o = shell(C['accent']); a = np.array(o); a[:int(roof) + 3] = 0; a[int(floor) - 13:int(floor) - 10] = 0; Y, X = np.mgrid[0:SIZE[1], 0:SIZE[0]]
                skirt = (a[:, :, 3] > 0) & (Y >= floor - 10); a[skirt & ((X + Y) // 8 % 2 == 0)] = C['deep']; im.alpha_composite(Image.fromarray(a, 'RGBA'))
                d = ImageDraw.Draw(im); d.polygon([(round(tx + x), round(ty + y)) for x, y in ((-34, -10), (-46, -15), (-58, -23), (-69, -27), (-66, -18), (-52, -10))], fill=C['deep']); d.line([(tx - 50, ty - 15), (tx - 62, ty - 22)], fill=C['pale']); windows(C['pale'], edge=C['deep'])
                for i, y in enumerate((roof - 7, roof + 8, floor - 18)): d.line([back + 4 + 22 * i, y, back + 80 + 30 * i, y], fill=C['pale'])
            elif k < 5:
                k < 4 and im.alpha_composite(slats(shell(S('accent', 80), 5), 1, (.2, .5)[k - 2], 1)); im.alpha_composite(slats(shell(C['accent' if k < 4 else 'deep']), (.86, .5, .26)[k - 2], (.32, .66, .95)[k - 2])); k == 2 and im.alpha_composite(slats(shell(C['pale']), .2, .5, 3))
                windows(C['pale'], (1, 1, .8)[k - 2], (11, 11, 10)[k - 2])
            elif k < 9: windows(C['pale' if k < 7 else 'accent'], (.62, .45, .3, .14)[k - 5], (8, 6, 4, 2)[k - 5])
        return paint(f)

    def express(self, c):
        """The lamps ring, the bar comes down, everything stops - and the night express goes through with her as its nose."""
        C, S = self.c, self.soft; x = c.last['x']; X = x + 140; end = X + 96; still = self.plant(self.p(x=x), up=28); shut = {**still, 'eye': 'shut'}
        c.add(still, 60); c.add(shut, 80, air=(-.01, 0))
        for i in range(4):
            on = i % 2 == 0; lit = self.lamps(int(on), int(not on)); src = NEAR_LAMP if on else FAR_LAMP
            for age, run in ((0, .22), (1, .30)): c.add(shut, 60, air=(-.01, 0), back=both(self.bell(src, age), self.rails(x + 14, end, run + .21 * i)), front=lit)
        gate = self.p(x=x, over=True, lean=9, near_leg=(-30, 18, 8), far_leg=(38, 40, 0), far_arm=(76, 8), blade=90, grip=22, near_grip=-15, head=(-1, 1)); rail = self.rails(x - 60, end, 2)
        swing = lambda q: smear(SIZE, q['far_arm_pts'][-1], q['tip'], 186, C['accent'], 48, thick=.12, floor=GROUND - 1)
        c.add(gate, 50, snap=1, air=(0, -.06), back=both(rail, swing), front=self.lamps(1, 1)); c.add({**gate, 'lean': 10}, 150, back=rail, front=self.lamps(1, 1))                          # everything stops
        light = paint(lambda im, q: burst(im, (10, GROUND - 28), 9, C['pale'], 1, 5))
        beam = lambda w: paint(lambda im, q: [im.alpha_composite(self.wedge((8, GROUND - 28), CX + end, 2 + g, 12 * w + g * 2, S('pale', a))) for g, a in ((5, 50), (0, 90))])
        c.add({**gate, 'lean': 13, 'grip': 30}, 50, air=(.22, -.05), back=both(rail, beam(.8), light), front=self.lamps(1, 1)); c.add({**gate, 'lean': 15, 'grip': 34, 'look': 'down'}, 60, air=(.34, -.10), back=both(rail, beam(1.8), light), front=self.lamps(1, 1))   # wind and headlight from behind
        p = {**self.LUNGE, 'x': X, 'lean': 40}; ms = (30, 120, 50, 50, 50)
        def nose(k):
            def f(im, q):
                o = down(90, 6, q['tip'])
                if k < 2: needle(im, o, 180, (62, 50)[k], (9, 5)[k], C['pale'], C['accent'], back=.4); burst(im, o, (24, 19)[k], C['accent'], 4, 11); burst(im, o, (19, 14)[k], C['pale'], 2, 11)
                if 0 < k < 4:
                    for d, s in ((14, 1.), (27, .6)): hoop(im, (o[0] + d - 6 + 3 * k, o[1]), 8 * s, 24 * s, C['pale' if k < 3 else 'accent'], (5 - k) * s + .6, -86, 86)
                if k: shards(im, o, k, (C['accent'], C['pale'], C['deep']), 3, 14, 11, 1)
            return paint(f)
        for k in range(5):
            c.add({**p, 'x': X + min(k, 2)}, ms[k], air=(-.55, -.14) if k < 2 else (-.16, -.05) if k == 2 else (0, 0), snap=1 if k == 0 else 2, shake=(2, 5, 4, 2, 1)[k], kill=[(x + 62, 30), (x + 112, 42), (X + 74, 26)] if k == 1 else (),
                  back=both(rail, self.train(k), self.puff(X - 24 - 4 * k, k, -1, 1.6) if k else None), front=nose(k))
        X += 2; up = self.plant(self.p(x=X, lean=-3, near_leg=(-18, 4, 0), far_leg=(20, 12, 0)), up=28)
        for k in range(4):                                            # the bar goes up again; the wind of the train arrives late
            c.add(mix(p | {'x': X}, up, ease((k + 1) / 3)) if k < 2 else up, (50, 50, 60, 70)[k], air=((.05, 0), (.30, -.10), (.36, -.12), (.26, -.04))[k], back=both(self.rails(X - 150 + 40 * k, end, 2), self.train(5 + k)))
        for k in range(3): c.add({**up, 'eye': 'shut'}, 70, air=(.12 - .05 * k, 0), front=self.lamps(1, 1) if k == 0 else None)
        return c

    def wedge(self, at, x1, h0, h1, colour):
        """A flat beam of light that opens to the right."""
        o = Image.new('RGBA', SIZE); ImageDraw.Draw(o).polygon([(at[0], round(at[1] - h0)), (x1, round(at[1] - h1)), (x1, round(at[1] + h1)), (at[0], round(at[1] + h0))], fill=colour); return o


MOVES = Keeper
