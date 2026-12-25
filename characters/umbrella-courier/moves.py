"""Five umbrella skills on top of the shared action set. Each one is a function skill(c): c is a Clip (or a scene) with add() and to().
Effects use the umbrella's own colours; water and rain are the theme."""
from math import atan2, cos, hypot, pi, sin

from PIL import Image, ImageDraw

from px_actor import CX, GROUND, SIZE
from px_moves import FAN, FAN_UP, Moves, both, ease
from px_rig import Sheet, burst, coil, down, hoop, mix, needle, rain, rows_of, shards, splash


def paint(*fs):
    """Effect from drawing functions f(image, solved pose); nothing is drawn below the ground."""
    def f(q):
        im = Image.new('RGBA', SIZE); [g(im, q) for g in fs if g]; im.paste((0, 0, 0, 0), (0, GROUND, *SIZE)); return im
    return f


def tint(im, colour, dx=0, dy=0):
    """The drawing as one flat colour, moved: an after-image."""
    a = im.getchannel('A').point(lambda v: colour[3] if v else 0); o = Image.new('RGBA', SIZE); s = Image.new('RGBA', SIZE, colour[:3] + (255,)); s.putalpha(a)
    o.paste(s, (round(dx), round(dy))); return o


class Courier(Moves):
    SKILLS = 'flurry whirl boomerang blink dive'.split()
    CLIPS = Moves.CLIPS + SKILLS
    REEL = 'flurry boomerang whirl blink dive'.split()                           # order in skills.gif

    def __init__(self, parts):
        super().__init__(parts); P = self.p; C = self.c; self.soft = lambda k, a: C[k][:3] + (a,); self.brown = tuple(int(parts.PALETTE['O'][i:i + 2], 16) for i in (1, 3, 5)) + (255,)
        self.COIL = P(lean=-6, near_leg=(-34, 20, 10), far_leg=(34, 40, 0), far_arm=(-62, 128), blade=86, near_arm=(40, 50), head=(-1, 1))
        self.STAB = P(lean=20, near_leg=(-46, 8, 26), far_leg=(50, 54, 0), far_arm=(84, 4), blade=88, near_arm=(-70, 24), head=(-1, 1))
        self.LANCE = P(lean=34, near_leg=(-58, 4, 38), far_leg=(66, 72, 0), far_arm=(86, 2), blade=89, near_arm=(-96, 10), head=(-1, 2))
        self.TURN = P(view='back', lean=0, near_leg=(-14, 18, 20), far_leg=(20, 34, 10), far_arm=(-88, 0), blade=-90, near_arm=(70, 10), head=(0, 1))
        self.FACE = P(lean=6, near_leg=(-20, 26, 30), far_leg=(26, 44, 10), far_arm=(86, 2), blade=90, near_arm=(-76, 12), head=(-1, 1))
        self.DRAW = P(look='down', lean=36, near_leg=(-40, 36, 24), far_leg=(58, 84, 0), far_arm=(-34, 6), blade=-78, near_arm=(-10, 40), head=(-1, 2))
        self.AFTER = P(lean=26, near_leg=(-54, 6, 34), far_leg=(58, 66, 0), far_arm=(60, 4), blade=70, near_arm=(-84, 14), head=(-1, 1))
        self.FLOAT = P(look='up', lean=4, near_leg=(-14, 44, 40), far_leg=(26, 60, 30), far_arm=(166, 6), blade=178, weapon='OPEN', near_arm=(-40, 20))
        self.DROP = P(look='down', lean=12, near_leg=(-34, 96, 50), far_leg=(64, 118, 20), far_arm=(40, -22), blade=2, near_arm=(56, -10), head=(-1, 2))
        self.PLANT = P(look='down', lean=24, near_leg=(-52, 60, 60), far_leg=(74, 104, 0), far_arm=(74, 14), blade=4, near_arm=(-70, 30), head=(-1, 2))
        self.PARASOL = P(lean=-3, near_leg=(-10, 6, 0), far_leg=(14, 10, 0), far_arm=(30, 128), blade=208, weapon='OPEN', near_arm=(-10, 20))

    # --- small drawings ----------------------------------------------------------------------------------
    def disc(self, at, turn, rx, ry):
        """The open umbrella seen from its top while it spins: eight bent panels, teal rim, brass spike."""
        C = self.c; brass = tuple(int(self.parts.PALETTE['g'][i:i + 2], 16) for i in (1, 3, 5)) + (255,)
        def f(im, q=None):
            for y in range(int(-ry) - 1, int(ry) + 2):
                for x in range(int(-rx) - 1, int(rx) + 2):
                    r = hypot(x / rx, y / ry); X, Y = round(at[0]) + x, round(at[1]) + y
                    if r > 1 or not (0 <= X < SIZE[0] and 0 <= Y < SIZE[1]): continue
                    k = int((atan2(y / ry, x / rx) / (2 * pi) + turn + r * .16) * 8) % 8
                    im.putpixel((X, Y), brass if r < .14 else C['deep' if y > 0 and r > .9 else 'accent'] if r > .84 else C['mid' if k % 2 else 'pale'])
        return f

    def ball(self, at, turn):
        """Her body curled up in a somersault: hair wrapped round the coat, no face."""
        P = self.parts.PALETTE
        def f(q):
            s = Sheet(SIZE, P); arc = lambda r, a, b, n=9: [(at[0] + r * cos(2 * pi * (turn + a + (b - a) * i / n)), at[1] + r * sin(2 * pi * (turn + a + (b - a) * i / n))) for i in range(n + 1)]
            s.skin(rows_of(self.parts.WEAPON), [down(-360 * turn, 3, at), down(-360 * turn, 27, at)], bend=False)
            spiral = lambda r0, r1, a, b, n=9: [(at[0] + (r0 + (r1 - r0) * i / n) * cos(2 * pi * (turn + a + (b - a) * i / n)), at[1] + (r0 + (r1 - r0) * i / n) * sin(2 * pi * (turn + a + (b - a) * i / n))) for i in range(n + 1)]
            for r0, r1, a, b, w, tone in ((8, 25, .30, -.18, 9, 'bbk'), (8, 23, .42, -.02, 9, 'Lbk'), (7, 20, .54, .16, 8, 'Lbk')): s.lock(spiral(r0, r1, a, b), w, tone, root=.9)
            s.lock(arc(5, .5, 1.05), 13, 'nnN', root=1, belly=.5, power=3); s.lock(arc(9, .72, 1.0), 6, 'WWw', root=.9, power=4); s.lock(arc(11, .98, 1.12), 6, 'NOO', root=1, power=5)
            s.lock(arc(6, .22, .5), 14, 'Lbk', root=1, belly=.4, power=3); s.lock(spiral(11, 19, .50, .60), 7, 'tTT', root=.7); s.lock(spiral(11, 18, .50, .40), 6, 'ttT', root=.7); s.clean(); return s.image()
        return f

    def ghosts(self, base, turns, colours):
        """After-images of the umbrella alone, held at other angles."""
        def f(im, q):
            for (arm, blade), c in zip(turns, colours):
                g = self.look.solve({**base, 'far_arm': (arm, 4), 'blade': blade}); s = Sheet(SIZE, self.parts.PALETTE); s.skin(rows_of(self.parts.WEAPON), g['blade_pts'], bend=False); im.alpha_composite(tint(s.image(), c))
        return f

    def ringed(self, at, rx, ry, a=0, wide=4., tilt=0, k='pale'):
        """One ring with its flat glow."""
        return lambda im, q=None: [hoop(im, at, rx + g, ry + g * .7, c, w, tilt=tilt) for g, w, c in ((3, wide + 6, self.soft('accent', 60)), (1, wide + 2, self.soft('accent', 130)), (0, wide, self.c[k]))]

    # --- 1 -----------------------------------------------------------------------------------------------
    def flurry(self, c):
        """Six quick thrusts, a held breath, one long lance."""
        C, S = self.c, self.soft; x = c.last['x']; tip = lambda q: q['tip']
        c.add({**self.COIL, 'x': x - 4}, 60); c.add({**self.COIL, 'x': x - 5, 'lean': -10}, 80, front=paint(lambda im, q: burst(im, q['tip'], 6, C['pale'], 2, 6)))
        H = [(96, 99), (74, 77), (108, 112), (84, 85), (64, 66), (100, 103)]
        for i, (arm, blade) in enumerate(H):
            p = {**self.STAB, 'x': x + 2 + 2 * i, 'far_arm': (arm, 4), 'blade': blade, 'lean': 18 + 3 * (i % 2)}; old = H[max(0, i - 2):i]
            stab = lambda im, q, b=blade: (needle(im, down(b, 10, q['tip']), b, 46, 7, C['pale'], C['accent'], back=.55), burst(im, down(b, 6, q['tip']), 8, C['pale'], i, 7))
            trail = lambda im, q, old=old: [needle(im, down(b, 26, q['far_arm_pts'][0]), b, 44, 3 - k, S('accent', 200), C['deep'], back=.1) for k, (a, b) in enumerate(reversed(old))]
            c.add(p, 40, air=(-.30, -.05), snap=1, back=paint(self.ghosts(p, old, [S('deep', 110), S('accent', 130)][-len(old):] if old else []), trail), front=paint(stab, lambda im, q, i=i: shards(im, q['tip'], .6, (C['pale'], C['accent']), i, 4, 7, 2)), kill=[(x + 58, 30)] if i == 1 else ())
            c.add({**p, 'far_arm': (arm - 30, 60), 'x': x + 3 + 2 * i}, 30, air=(-.05, 0), front=paint(lambda im, q, b=blade: needle(im, down(b, 34, q['far_arm_pts'][0]), b, 50, 1, C['accent'], C['accent'], back=0)))
        X = x + 12; far = {**self.COIL, 'x': X - 2, 'lean': -12, 'look': 'down'}
        c.add(far, 50, air=(.05, .02)); c.add({**far, 'x': X - 4}, 110, front=paint(lambda im, q: (burst(im, q['tip'], 9, C['accent'], 5, 6), burst(im, q['tip'], 6, C['pale'], 5, 6))))
        p = {**self.LANCE, 'x': X + 20}; ms = (30, 90, 50, 40, 50, 50)
        for k in range(6):
            def lance(im, q, k=k):
                b = q['blade']; o = down(b, 4, tip(q))
                if k < 3:
                    for g, a in ((10, 70), (5, 130)): needle(im, o, b, 104 - 8 * k, 14 + g - 6 * k, S('accent', a), S('accent', a), back=.42)
                w = (15, 13, 7, 3, 1, 0)[k]
                if w: needle(im, o, b, (112, 118, 122, 124, 120, 0)[k], w, C['pale'], C['accent' if k < 4 else 'deep'], back=.4 if k < 3 else .1)
                if k < 2: burst(im, o, 21 - 5 * k, C['accent'], 3); burst(im, o, 16 - 4 * k, C['pale'], 1)
                shards(im, o, k, (C['accent'], C['pale'], C['deep']), 4, 12, 9, 5)
            rings = lambda side: paint(lambda im, q, k=k: [hoop(im, (tip(q)[0] + d + 3 * k, tip(q)[1]), (4 + k) * s, (15 + 5 * k) * s, C['pale' if k < 2 else 'accent' if k < 4 else 'deep'], max(1.2, 4 - .7 * k), *side) for d, s in ((14, 1.25), (42, .95), (68, .65))] if 0 < k < 5 else None)
            c.add({**p, 'x': X + 20 + min(k, 2)}, ms[k], air=(-.42, -.10) if k < 2 else (-.12, -.03) if k == 2 else (0, 0), snap=1 if k == 0 else 2, shake=(1, 4, 2, 1, 0, 0)[k], kill=[(X + 78, 32), (X + 108, 34)] if k == 1 else (),
                  back=both(rings((270, 450)), self.puff(X - 6 - 2 * k, k - .5, -1, 1.5) if k else self.streak(6, 3, 50)), front=both(paint(lance), rings((90, 270))))
        return c

    # --- 2 -----------------------------------------------------------------------------------------------
    def whirl(self, c):
        """Three turns that climb into a funnel of rings, then a hard landing."""
        C, S = self.c, self.soft; x = c.last['x']; mid = lambda q: q['hip'][0]
        w = self.p(look='down', lean=30, near_leg=(-30, 48, 20), far_leg=(50, 84, 0), far_arm=(-80, 0), blade=-94, near_arm=(-30, 60), head=(-1, 2))
        c.add({**w, 'x': x, 'lean': 22}, 50); c.add({**w, 'x': x - 2}, 90, air=(.03, .02))
        spin = lambda f: (CX + x + 4 + f / 90, GROUND - 25 - f * .029, 30 + f * .036)          # f: degrees turned so far -> centre and radius; the ribbon climbs and widens
        def funnel(f, near, fade=0):
            def layer(im, back, w, col, grow=0, skip=0):
                lo, hi = max(0, f - back), f - skip
                if hi > lo: coil(im, lambda u: spin(lo + (hi - lo) * u), 180 - lo, 180 - hi, lambda u: w * min(1, u * 1.5 + .06) * (1 if skip else min(1, (1 - u) * 7)), col, near, grow=grow)
            def draw(im, q):
                layer(im, 620, 6, C['deep'], skip=60 + fade)
                if not fade: layer(im, 250, 14, S('accent', 70), 6); layer(im, 250, 14, S('accent', 130), 3)
                layer(im, 400, 11 if not fade else 6, C['accent'], skip=fade)
                if not fade: layer(im, 200, 9, C['pale'])
            return paint(draw)
        for i in range(6):
            air = (3, 9, 15, 20, 23, 24)[i]; near = i % 2 == 0; f = 180 * (i + 1)
            p = {**(self.FACE if near else self.TURN), 'x': x + 2 + 2 * i, 'air': air}; dust = both(self.puff(x, i * .8, 1, 1.2), self.puff(x, i * .8, -1, 1.2)) if i < 5 else None
            c.add(p, 40, air=(-.55, -.10) if near else (.55, -.10), snap=1, back=both(dust, funnel(f, False)), front=funnel(f, True), shake=i // 3, kill=[(x + 56, 26)] if i == 2 else [(x - 46, 52)] if i == 5 else ())
        c.add({**self.FACE, 'x': x + 13, 'air': 17, 'look': 'down', 'far_arm': (-60, 0), 'blade': -74, 'near_arm': (40, 30)}, 60, air=(-.05, -.14), back=funnel(1080, False, 200), front=funnel(1080, True, 200))
        p = {**self.SLAM, 'x': x + 18, 'lean': 40, 'near_leg': (-56, 20, 40), 'far_leg': (72, 98, 0), 'far_arm': (84, 2), 'blade': 88}
        def sweep(k, near):
            """One flat turn at knee height: thin where it began, fat in front of her, ending on the umbrella's tip."""
            def f(im, q):
                if k < 5: [hoop(im, (q['hip'][0], GROUND - 3), 40 + 17 * k + e, 6 + 2.4 * k + e * .4, col, w, *((0, 180) if near else (180, 360))) for e, w, col in ((3, 8 - k, S('accent', 100)), (0, max(1.2, 4 - k), C['pale' if k < 2 else 'accent' if k < 4 else 'deep']))]
                R = 64 + 2 * k; y = GROUND - 19 - k * .5; cx = q['tip'][0] + 9 - R; u0 = (0, 0, .34, .58, .76, 1)[k]
                def turn(W, col, grow=0, out=0, a=0.):
                    s = max(u0, a)
                    if s < 1: coil(im, lambda u: (cx, y, R + out), 360 - 360 * s, 0, lambda u: W * min(1, (s + (1 - s) * u) ** 1.2 * 1.25) * min(1, u * 5 + .05) * min(1, (1 - u) * (1 - s) * 7), col, near, squash=.27, grow=grow)
                if k < 3: turn(21, S('accent', 60), 9); turn(21, S('accent', 120), 4)
                if k < 5: turn((21, 21, 17, 9, 4)[k], C[('pale', 'accent', 'accent', 'accent', 'deep')[k]])
                if k in (1, 2): turn(7, C['pale'], a=.12); turn(2, C['pale'], out=8, a=.35)
                if near and k < 3:
                    o = down(q['blade'], 5, q['tip']); needle(im, o, q['blade'] + 4, (62, 70, 74)[k], (7, 5, 1)[k], C['pale'], C['accent'], back=.2)
                    if k < 2: burst(im, o, 21 - 5 * k, C['accent'], 5); burst(im, o, 16 - 4 * k, C['pale'], 2)
                if near: shards(im, q['tip'], k, (C['accent'], C['pale'], C['deep']), 6, 13, 10, 3)
            return paint(f)
        for k, ms in enumerate((30, 100, 50, 40, 50, 50)):
            c.add({**p, 'x': x + 18 + min(k, 2)}, ms, air=(-.35, -.30) if k < 2 else (-.10, -.12) if k == 2 else (0, 0), snap=1 if k == 0 else 2, shake=(1, 4, 3, 1, 0, 0)[k], kill=[(x + 74, 30), (x - 52, 30)] if k == 1 else (),
                  back=both(sweep(k, False), self.puff(x + 34 + 3 * k, k, 1, 1.5) if k else None, self.puff(x + 2 - 3 * k, k, -1, 1.5) if k else None), front=sweep(k, True))
        return c

    # --- 3 -----------------------------------------------------------------------------------------------
    def boomerang(self, c):
        """Opens the umbrella, throws it as a spinning saw, catches it and rests it on her shoulder."""
        C, S = self.c, self.soft; x = c.last['x']; Y = GROUND - 27
        o = self.p(lean=4, far_arm=(76, 10), blade=88, near_arm=(-40, 30), near_leg=(-26, 12, 4), far_leg=(30, 30, 0)); mouth = lambda q: down(q['blade'], 17, q['far_arm_pts'][-1])
        c.add({**o, 'x': x, 'far_arm': (50, 70), 'lean': -2}, 50)
        pop = lambda r, k, t: lambda im, q: [hoop(im, mouth(q), (r + e) * .36, r + e, col, t + e, ) for e, col in ((4, S('accent', 90)), (0, C[k]))]
        c.add({**o, 'x': x + 2, 'weapon': 'OPEN'}, 50, air=(-.3, -.06), snap=1, shake=1, front=paint(pop(21, 'pale', 3), lambda im, q: shards(im, mouth(q), .5, (C['pale'], C['accent']), 6, 10, 9)))
        c.add({**o, 'x': x + 2, 'weapon': 'OPEN'}, 60, air=(-.05, 0), front=paint(pop(28, 'accent', 1.5), lambda im, q: shards(im, mouth(q), 2, (C['pale'], C['accent']), 6, 10, 9)))
        w = self.p(x=x - 4, lean=-14, near_leg=(-8, 40, 0), far_leg=(36, 16, -6), far_arm=(206, -20), blade=232, weapon='OPEN', near_arm=(60, 20), head=(-1, 0))
        c.add(w, 60, air=(.04, 0)); c.add({**w, 'x': x - 5, 'lean': -17, 'blade': 238}, 80)
        t = {**self.LUNGE, 'weapon': None, 'far_arm': (92, 2), 'x': x + 12}; rest = {**t, 'lean': 18, 'near_leg': (-34, 6, 16), 'far_leg': (40, 40, 0), 'far_arm': (78, 14)}
        def saw(dx, k, big=1., ring=0, trail=0, back=False):
            at = (CX + x + dx, Y); rx, ry = 20 * big, 8.5 * big
            def low(im, q):
                for j in range(trail, 0, -1): self.disc((at[0] - (-1 if back else 1) * 11 * j, Y), k * .19 - .1 * j, rx * (1 - .08 * j), ry * (1 - .08 * j))(im); im.paste(tint(im, S('accent' if j < 2 else 'deep', 150 - 34 * j)))
                if ring:
                    for e, a in ((9, 60), (4, 120)): hoop(im, at, rx + e, ry + e * .8, S('accent', a), 5)
            def top(im, q):
                self.disc(at, k * .19, rx, ry)(im)
                for j in range(2): a = (k * 97 + j * 180) % 360; hoop(im, at, rx + 4 + 3 * j, ry + 4 + 2 * j, C['pale' if j else 'accent'], 3.4, a, a + 130)
                if ring:
                    for j in range(5): a = k * 1.7 + j * 1.26; b = (at[0] + (rx + 3) * cos(a), at[1] + (ry + 3) * sin(a)); needle(im, b, 90 - a * 57.3 - 70, 15 + 6 * (j % 2), 2, C['pale'], C['accent'], back=.1)
                    shards(im, at, k % 3, (C['pale'], C['accent'], C['deep']), k, 8, 10)
            return paint(low), paint(top)
        n = 0
        def step(pose, ms, dx, **k):
            nonlocal n; opts = {a: k.pop(a) for a in ('big', 'ring', 'trail', 'back') if a in k}; b, f = saw(dx, n, **opts); n += 1; more = k.pop('dust', None); c.add(pose, ms, back=both(b, more), front=f, **k)
        step(t, 30, 44, trail=2, air=(-.34, -.13), snap=1, shake=1, dust=both(self.streak(5, 2, 40)))
        for i, dx in enumerate((74, 100, 114)): step({**t, 'x': x + 13}, 40, dx, trail=2 if i < 2 else 1, air=(-.12, -.05) if i == 0 else (0, 0), dust=self.puff(x - 12 - 2 * i, i, -1, 1.2), kill=[(x + 76, 32)] if i == 1 else ())
        for i in range(7): step(mix(t, rest, ease(min(1, (i + 1) / 3))), 40, 120 + (0, 1, -1, 1, 0, -1, -3)[i], big=1.12 + .1 * (i % 2), ring=1, shake=(3, 1, 2, 1, 2, 1, 0)[i], kill=[(x + 114, 26)] if i == 0 else [(x + 138, 40)] if i == 3 else ())
        up = {**self.RISE, 'weapon': None, 'x': x + 9, 'lean': -4, 'far_arm': (112, 16), 'look': 'level'}
        for i, dx in enumerate((102, 72, 42)): step(mix(rest, up, ease((i + 1) / 3)), 40, dx, trail=2, back=True)
        g = {**self.PARASOL, 'x': x + 3, 'lean': -12, 'near_leg': (-30, 10, 10), 'far_leg': (30, 6, -10), 'far_arm': (100, 40), 'blade': 128}
        c.add(g, 60, air=(.28, -.04), snap=1, shake=1, back=self.puff(x - 10, 0, -1, 1.2), front=paint(pop(24, 'pale', 2)))
        e = {**self.PARASOL, 'x': x + 2, 'weapon': None, 'far_arm': (24, 122)}
        def parasol(k):
            def f(im, q):
                hand = q['far_arm_pts'][-1]; at = (q['neck'][0] - 10, q['neck'][1] - 9); d = ImageDraw.Draw(im); d.line([*map(round, hand), *map(round, at)], fill=self.brown, width=1); self.disc(at, k * .035, 21, 20)(im)
            return paint(f)
        for k in range(8): c.add({**e, 'lean': -3 + sin(k * .8), 'x': x + 2}, 50 if k == 0 else 80, air=(.02, 0) if k < 2 else (-.03, 0), back=parasol(k), front=paint(lambda im, q, k=k: burst(im, (q['neck'][0] + 13, q['neck'][1] - 19), (5, 7, 4)[k - 2], C['pale'], 0, 4)) if 2 <= k < 5 else None)
        c.add({**e, 'weapon': 'WEAPON', 'far_arm': (60, 60), 'blade': 120}, 50, front=paint(lambda im, q: shards(im, down(120, 14, q['far_arm_pts'][-1]), 1, (C['accent'], C['pale']), 3, 7, 7)))
        return c

    # --- 4 -----------------------------------------------------------------------------------------------
    def blink(self, c):
        """One line across the screen; the cuts arrive after she has already stopped."""
        C, S = self.c, self.soft; x = c.last['x']; a, b = x - 4, x + 116; Y = GROUND - 22; A, B = CX + a, CX + b
        c.add({**self.DRAW, 'x': a + 2, 'lean': 28}, 50); hold = {**self.DRAW, 'x': a}
        suck = lambda k: paint(lambda im, q: [needle(im, down(i * 52 + 20 * k, 34 - 9 * k, (q['hip'][0] - 6, q['hip'][1] - 4)), i * 52 + 20 * k, 13 - 3 * k, 1, C['accent'], C['accent'], back=0) for i in range(7)])
        for k in range(3): c.add({**hold, 'lean': 36 + k}, 60, air=(.02, .02), front=suck(k))
        c.add(hold, 60, front=paint(lambda im, q: (burst(im, q['far_arm_pts'][-1], 10, C['accent'], 4, 6), burst(im, q['far_arm_pts'][-1], 7, C['pale'], 4, 6))))
        line = lambda k: lambda im, q: [needle(im, ((A + B) / 2, Y), 90, (B - A) * .78, w, core, edge, back=1) for w, core, edge in (((13, S('accent', 70), S('accent', 70)), (9, S('accent', 140), S('accent', 140))) if k < 2 else ()) + (((7, 5, 3, 2, 1, 1)[k], C['pale'], C['accent']),)]
        c.add({**self.FLAT, 'x': a + 10, 'air': 3, 'flash': self.parts.ROLES['pale']}, 30, snap=1, air=(-.6, 0), back=self.streak(6, 1, 18)); past = tint(c.raw, S('accent', 150)); far = tint(c.raw, S('deep', 120))
        c.add({**self.FLAT, 'x': (a + b) / 2, 'hide': True}, 40, snap=1, air=(-.6, 0), shake=2, back=lambda q: both(lambda _: past, paint(line(0)))(q))
        p = {**self.AFTER, 'x': b - 6}
        c.add({**p, 'flash': self.parts.ROLES['pale']}, 40, snap=1, air=(-.5, -.1), back=both(lambda _: far, paint(line(1)), self.puff(b - 24, 0, -1, 1.5)))
        still = {**p, 'x': b, 'eye': 'shut'}
        for k, ms in enumerate((50, 60, 140)): c.add({**still, 'x': b - 3 + min(3, 2 * k)}, ms, air=(-.2, -.05) if k == 0 else (0, 0), back=both(paint(line(2 + k)), self.puff(b - 26 - 3 * k, 1 + k, -1, 1.5)))
        cuts = [(.50, 62, 0), (.30, 118, -6), (.70, 40, 4), (.42, 150, 8), (.60, 95, -4)]; spot = lambda u, dy: (A + (B - A) * u, Y - 6 + dy)
        def slashes(k):
            def f(im, q):
                for i, (u, ang, dy) in enumerate(cuts):
                    age = k - i
                    if not 0 <= age < 5: continue
                    at = spot(u, dy); w = (9, 6, 3, 1, 1)[age]
                    if age < 2: needle(im, at, ang, 62, w + 7, S('accent', 80), S('accent', 80), back=1)
                    needle(im, at, ang, 58 + 5 * age, w, C['pale'], C['accent' if age < 4 else 'deep'], back=1)
                    if age < 2: burst(im, at, 15 - 6 * age, C['accent'], i); burst(im, at, 11 - 5 * age, C['pale'], i + 2)
                    shards(im, at, age, (C['pale'], C['accent'], C['deep']), i, 6, 8)
            return paint(f)
        calm = {**still, 'lean': 10, 'near_leg': (-26, 4, 10), 'far_leg': (28, 22, 0), 'far_arm': (34, 20), 'blade': 48, 'near_arm': (-30, 20)}
        for k in range(5): c.add(mix(still, calm, ease((k + 1) / 5)), 40, front=None, back=slashes(k), shake=(2, 1, 2, 1, 3)[k], air=(.05, -.03), kill=[(a + (b - a) * cuts[k][0] - 10 * (k == 1) + 6, 34 + 5 * (k % 2))] if k < 3 else ())
        big = lambda k: paint(lambda im, q: [hoop(im, spot(.5, 0), 26 + 15 * k + e, 20 + 11 * k + e, col, t) for e, t, col in ((3, 8 - 2 * k, S('accent', 90)), (0, 4 - k, C['pale' if k == 0 else 'accent']))] if k < 3 else None,
                              lambda im, q: rain(im, A - 6, B - 14, GROUND - 84, GROUND, k, C['accent' if k < 4 else 'deep'], 3, 26 - 4 * k), lambda im, q: rain(im, A, B - 20, GROUND - 90, GROUND, k + .5, C['pale'], 8, 14 - 3 * k))
        for k in range(6): c.add(calm if k < 3 else {**calm, 'eye': 'open'}, (90, 50, 50, 50, 60, 60)[k], back=both(big(k), slashes(5 + k)), shake=(3, 2, 1, 0, 0, 0)[k], air=(.10, -.05) if k < 2 else (0, 0))
        return c

    # --- 5 -----------------------------------------------------------------------------------------------
    def dive(self, c):
        """Up, a slow float under the umbrella, a somersault, and straight down."""
        C, S = self.c, self.soft; x = c.last['x']
        c.add(self.p(x=x, look='up', lean=24, near_leg=(-12, 66, 0), far_leg=(58, 86, 0), near_arm=(-60, 20), far_arm=(-30, 10), blade=-60, head=(-1, 2)), 70)
        up = self.p(look='up', lean=2, near_leg=(-18, 10, 60), far_leg=(36, 74, 30), near_arm=(-20, 8), far_arm=(168, 4), blade=176)
        jet = lambda k: paint(lambda im, q: [needle(im, (q['hip'][0] - 8 + 6 * i, GROUND - 4 - 10 * (i % 2)), 180, 34 + 9 * (i % 3) - 8 * k, 2, C['pale' if i % 2 else 'accent'], C['accent'], back=.2) for i in range(4)] if k < 3 else None, lambda im, q: splash(im, (CX + x, GROUND), k + 1, (C['pale'], C['accent']), 2, 16, 18, 6) if k < 4 else None)
        for k, h in enumerate((18, 40, 54, 60)): c.add({**up, 'air': h, 'x': x + 2 * k + 2}, 40, air=(0, .16 - .03 * k), back=both(jet(k), self.puff(x, k, 1, 1.3), self.puff(x, k, -1, 1.3)))
        top = lambda q: down(q['blade'], 17, q['far_arm_pts'][-1]); f = {**self.FLOAT}
        for k, (h, ms) in enumerate(((62, 50), (62, 70), (61, 90), (59, 90), (56, 90))):
            sway = 6 * sin(k * 1.2)
            c.add({**f, 'air': h, 'x': x + 9 + 3 * k, 'blade': 178 + sway, 'look': 'up' if k < 2 else 'level', 'near_leg': (-14 - sway, 44, 40), 'far_leg': (26 - sway, 60, 30)}, ms, air=(-.03, -.10 if k < 2 else -.05), snap=3,
                  front=paint(lambda im, q, k=k: [hoop(im, top(q), 20 + 6 * k + e, 7 + 2 * k + e * .5, col, 3 - k + e * .5) for e, col in ((3, S('accent', 100)), (0, C['pale' if k == 0 else 'accent']))]) if k < 2 else None,
                  back=paint(lambda im, q, k=k: rain(im, q['hip'][0] - 34, q['hip'][0] + 36, 20, GROUND, k * .6, S('accent', 130), 5, 9)) if k > 1 else None)
        X = x + 24
        for k in range(4):
            at = (CX + X + k, GROUND - 74 - (0, 5, 6, 3)[k])
            c.add({**f, 'weapon': 'WEAPON', 'air': 58, 'x': X + k, 'look': 'down'}, 40, air=(0, -.05), body=self.ball(at, k * .29), back=paint(lambda im, q, at=at, k=k: [hoop(im, at, 27 + e, 25 + e, col, t, 100 * k - 30, 100 * k + 200) for e, t, col in ((3, 9, S('accent', 90)), (0, 5, C['accent' if k % 2 else 'pale']))]))
        d = {**self.DROP, 'x': X + 6}; wake = lambda k: paint(lambda im, q: [needle(im, (q['hip'][0] - 13 + 7 * i, q['hip'][1] - 26 - 6 * (i % 2)), 180, 40 + 14 * (i % 3), (3, 2)[i % 2], C['pale'], C['accent'], back=.1) for i in range(5)])
        c.add({**d, 'air': 58}, 60, air=(0, -.06), front=paint(lambda im, q: burst(im, q['tip'], 7, C['pale'], 1, 6)))
        c.add({**d, 'air': 40, 'flash': self.parts.ROLES['pale']}, 30, snap=1, air=(0, -.6), back=wake(0)); drop = tint(c.raw, S('accent', 140))
        p = {**self.PLANT, 'x': X + 6}; ms = (30, 110, 50, 50, 50, 60, 60)
        def hit(k, side):
            def f(im, q):
                at = (q['tip'][0], GROUND - 1)
                if side:
                    if k < 4:
                        for g, a in ((16, 60), (8, 120)): needle(im, at, 180, 150 - 14 * k, max(2, 20 + g - 7 * k), S('accent', a), S('accent', a), back=0)
                        needle(im, at, 180, 146, max(1, 19 - 6 * k), C['pale'], C['accent'], back=0)
                    if k: splash(im, at, k - 1, (C['pale'], C['accent']), 5, 52, 52, 8); splash(im, at, k - 1, (C['pale'], C['mid']), 9, 34, 30, 5)
                else:
                    if k < 2: burst(im, at, 26 - 6 * k, C['accent'], 2, 11); burst(im, at, 20 - 5 * k, C['pale'], 6, 11)
                    shards(im, at, k, (C['pale'], C['accent'], C['deep']), 7, 16, 11)
                if k < 6:
                    for e, t, col in ((4, 9 - k, S('accent', 100)), (0, max(1.2, 6 - k), C['pale' if k < 2 else 'accent' if k < 4 else 'deep'])): hoop(im, (at[0], GROUND - 4), 24 + 19 * k + e, 5 + 3 * k + e * .4, col, t, *((180, 360) if side else (0, 180)))
            return paint(f)
        for k in range(7):
            c.add(p, ms[k], snap=1 if k == 0 else 2, air=(0, -.5) if k < 2 else (0, -.14) if k == 2 else (0, 0), shake=(2, 5, 3, 2, 1, 0, 0)[k], kill=[(X + 50, 26), (X - 28, 30), (X + 84, 44)] if k == 1 else (),
                  back=both((lambda _: drop) if k == 0 else None, hit(k, 1), self.puff(X + 40 + 4 * k, k, 1, 1.6) if k else None, self.puff(X - 14 - 4 * k, k, -1, 1.6) if k else None), front=hit(k, 0))
        return c

    def solo(self, name):
        c = self.clip({**self.ready, 'x': self.HOME[name]}); c.add(c.last, 200); getattr(type(self), name)(self, c); e = {**self.ready, 'x': c.last['x']}; c.to(e, 5, 50); c.add(e, 260); return c.frames

    HOME = dict(flurry=-46, whirl=-10, boomerang=-62, blink=-60, dive=-24)

    def save(self, out, only=None, **k):
        for n in only or self.CLIPS:
            if n in self.SKILLS: setattr(self, n, (lambda n=n: self.solo(n)))          # as a clip: start, skill, back to ready
            super().save(out, [n], **k)
            if n in self.SKILLS: delattr(self, n)


MOVES = Courier                                                                 # px_scene.py looks for this name
