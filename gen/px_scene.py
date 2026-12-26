"""Demo film for any px_actor character: run, dash, three-hit combo against drones on a pier at dusk.

  px_scene.py <character folder>          -> <folder>/out/scene.gif, scene-sheet.png  (320x180, all drawn in code)
  px_scene.py <character folder> skills   -> skills.gif, skills-sheet.png: every skill of the folder's moves.py, one after another

A moves class may set, all optional: WIND1 (pose values of the wind-up of the first hit), SPOTS (where the three drones hang),
MOOD {colour name of T: '#rrggbb'} (another time of day; halo and halo1 add a stepped glow to moon and lamps), LIGHT dict(sun, shade, mood) for lit(), REEL (order of the skills), STAGE {skill: x} (start x on the canvas; the canvas ends 194 px in front of x = 0, so long skills need about -76),
travel(c, number, skill) (how the character gets to the next skill; default: at a run).
"""
import random
import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
import parts
from px_actor import CX, GROUND, SIZE, Actor
from px_moves import Moves, both, ease
from px_rig import mix, rgb, rows_of

try: from moves import MOVES                                      # the character's own skills, if it has any
except ModuleNotFoundError: MOVES = Moves
M_ = MOVES(parts); C = M_.c
W, H, FLOOR = 320, 180, 148
T = {k: rgb(v) for k, v in dict(sky0='#2f3a5e', sky1='#435279', sky2='#676f94', sky3='#9a8399', sky4='#cf9f8d', sun='#f2d6ab', far='#56628a', far2='#4b567d',
     c1='#46557d', c2='#3d4a70', c3='#52638c', rib='#364264', dock='#2a3250', dock1='#353f63', dock2='#1f2640', sea='#4a5880', lamp='#f6d58c', red='#e2604f',
     o='#e07a3c', O='#a94c2f', w='#dfe5ea', m='#8290a6', M='#4e5a75', d='#262d44').items()}
T.update({k: rgb(v) for k, v in getattr(M_, 'MOOD', {}).items()})
DRONE = rows_of('''
.........M..........
.........M..........
......mmmmmmm.......
....mmwwwwwwmmm.....
...mwwwwwwwwwmmM....
..mwwddddddwwwmmM...
..mwddooooddwwmmM...
.Mmwdoowwoodwwmmdd..
dMmwdoowooodwwmmddd.
dMmwddooooddwwmmdOd.
.MmwwddddddwwmmMddd.
..mmwwwwwwwwmmmM....
...mmmmmmmmmmmM.....
....MMmmmmmmMM......
......MMMMMM........
.......dOOd.........
........oo..........''')
FONT = {'0': '01110 10001 10011 10101 11001 10001 01110', '4': '00010 00110 01010 10010 11111 00010 00010', 'P': '11110 10001 10001 11110 10000 10000 10000',
        'I': '111 010 010 010 010 010 111', 'E': '11111 10000 10000 11110 10000 10000 11111', 'R': '11110 10001 10001 11110 10100 10010 10001', ' ': '00 00 00 00 00 00 00'}


def text(d, x, y, s, col, z=1):
    for ch in s:
        g = FONT[ch].split()
        for j, r in enumerate(g):
            for i, b in enumerate(r):
                if b == '1': d.rectangle([x + i * z, y + j * z, x + i * z + z - 1, y + j * z + z - 1], fill=col)
        x += (len(g[0]) + 1) * z


def strip(w, f):
    im = Image.new('RGBA', (w, H)); f(ImageDraw.Draw(im), random.Random(7), w); return im


def sky():
    im = Image.new('RGBA', (W, H), T['sky0']); d = ImageDraw.Draw(im)
    for y, k in ((34, 'sky1'), (62, 'sky2'), (88, 'sky3'), (108, 'sky4')): d.rectangle([0, y, W, H], fill=T[k])
    if 'halo' in T: [d.ellipse([206 - g, 58 - g, 266 + g, 118 + g], fill=T[k]) for g, k in ((18, 'halo'), (8, 'halo1'))]     # stepped glow round the moon
    d.ellipse([206, 58, 266, 118], fill=T['sun'])
    for y, x0, x1, k in ((66, 190, 250, 'sky2'), (70, 214, 284, 'sky2'), (92, 176, 238, 'sky3'), (96, 200, 292, 'sky3'), (30, 40, 120, 'sky1'), (27, 60, 98, 'sky1'), (58, 10, 90, 'sky2'), (55, 30, 66, 'sky2')):
        d.rectangle([x0, y, x1, y + 2], fill=T[k])
    d.rectangle([0, 122, W, H], fill=T['sea'])
    for i in range(26): x = 200 + (i * 37) % 74; y = 124 + (i * 5) % 22; d.line([x, y, x + 3 + i % 5, y], fill=T['sky4'])
    return im


def cranes(d, r, w):
    x = 10
    while x < w:
        h = r.randint(44, 62); c = T['far']; y = 126 - h
        for a in (0, 1, 18, 19): d.line([x + a, y, x + a, 126], fill=c)
        d.line([x, 104, x + 18, 116], fill=c); d.line([x + 18, 104, x, 116], fill=c)
        d.rectangle([x - 34, y, x + 30, y + 2], fill=c); d.line([x + 9, y - 14, x - 30, y], fill=c); d.line([x + 9, y - 14, x + 28, y], fill=c); d.line([x + 9, y - 14, x + 9, y], fill=c)
        d.rectangle([x + 4, y + 3, x + 12, y + 8], fill=c); d.line([x - 22, y, x - 22, y + 20], fill=c); d.rectangle([x - 26, y + 20, x - 18, y + 24], fill=c)
        d.point([x + 9, y - 15], fill=T['red']); x += r.randint(84, 116)
    x = 0
    while x < w: b = r.randint(14, 34); h = r.randint(6, 18); d.rectangle([x, 126 - h, x + b, 126], fill=T['far2']); x += b + r.randint(0, 8)
    d.rectangle([0, 124, w, 130], fill=T['far2'])


def boxes(d, r, w):
    x = 0; n = 0
    while x < w:
        L = r.choice((58, 72, 86)); hi = r.choice((1, 2, 2, 3))
        for k in range(hi):
            y = FLOOR - 24 * (k + 1); a = x + (r.randint(-4, 6) if k else 0); c = T[r.choice(('c1', 'c2', 'c3'))]
            d.rectangle([a, y, a + L, y + 23], fill=c); d.rectangle([a, y, a + L, y], fill=T['c3']); d.rectangle([a, y + 22, a + L, y + 23], fill=T['rib'])
            for q in range(a + 4, a + L - 2, 4): d.line([q, y + 3, q, y + 20], fill=T['rib'])
            if r.random() < .35: d.rectangle([a + 10, y + 5, a + 38, y + 18], fill=c); text(d, a + 13, y + 5, r.choice(('04', '40')), T['c3'], 2)
        x += L + r.choice((3, 3, 26, 40)); n += 1


def lamps(d, r, w):
    for x in range(60, w, 210):
        if 'halo' in T: [d.ellipse([x - 10 - r, 42 - r, x - 10 + r, 42 + r], fill=T['lamp'][:3] + (a,)) for r, a in ((17, 26), (9, 56))]
        d.rectangle([x, 40, x + 1, FLOOR], fill=T['d']); d.rectangle([x - 12, 39, x + 1, 40], fill=T['d']); d.rectangle([x - 14, 41, x - 6, 42], fill=T['lamp'])
        d.rectangle([x + 40, 86, x + 41, FLOOR], fill=T['d']); d.rectangle([x + 22, 70, x + 72, 86], fill=T['d']); d.rectangle([x + 23, 71, x + 71, 85], outline=C['deep']); text(d, x + 27, 75, 'PIER 04', C['deep' if 'halo' in T else 'accent'])


def dock(d, r, w):
    d.rectangle([0, FLOOR, w, H], fill=T['dock']); d.line([0, FLOOR, w, FLOOR], fill=T['c3']); d.line([0, FLOOR + 1, w, FLOOR + 1], fill=T['dock1'])
    for x in range(0, w, 34): d.line([x, FLOOR + 2, x - 8, FLOOR + 20], fill=T['dock2'])
    d.rectangle([0, FLOOR + 21, w, FLOOR + 22], fill=T['dock2'])
    for x in range(0, w, 16): d.polygon([(x, FLOOR + 23), (x + 7, FLOOR + 23), (x + 3, FLOOR + 27), (x - 4, FLOOR + 27)], fill=T['lamp'])
    d.rectangle([0, FLOOR + 28, w, H], fill=T['dock2'])


def drone_img(flash=False):
    im = Image.new('RGBA', (20, 17)); px = im.load()
    for j, r in enumerate(DRONE):
        for i, c in enumerate(r):
            if c != '.': px[i, j] = C['pale'] if flash else T[c]
    return im


def halves(im):
    a, b = Image.new('RGBA', im.size), Image.new('RGBA', im.size)
    for y in range(im.height):
        for x in range(im.width): (a if y < 13 - x * .55 else b).putpixel((x, y), im.getpixel((x, y)))
    return a, b


def lit(im, sun='#ffe0ae', shade='#5a4a78', mood=.13):
    """Put the character into the scene: a little of the evening colour everywhere, and a 1 px sunlit edge towards the sun (up and right)."""
    a = np.array(im).astype(float); on = a[:, :, 3] > 0; near = lambda y, x: np.roll(on, (-y, -x), (0, 1))        # is there a pixel at this offset?
    a[on, :3] = a[on, :3] * (1 - mood) + np.array(rgb(shade)[:3]) * mood
    edge = on & (~near(0, 1) | (~near(-1, 0) & ~near(-1, 1))) & near(0, -1) & near(0, -2) & near(0, -3) & near(1, 0) & near(2, 0)
    k = .22 + .5 * a[edge, :3].mean(1, keepdims=True) / 255                       # weaker on dark parts, or it reads as an outline
    a[edge, :3] = a[edge, :3] * (1 - k) + np.array(rgb(sun)[:3]) * k
    return Image.fromarray(a.round().astype(np.uint8), 'RGBA')


class Film:
    def __init__(self, spots):
        self.props = []; self.kills = []; self.body = Actor(parts, M_.run_pose(0)); self.last = M_.run_pose(0); self.x = 62.; self.cam = -36.; self.out = []; self.t = 0; self.shake = 0; self.raw = None; self.wave = 0
        self.sky = sky(); self.layers = [(strip(700, cranes), .15), (strip(1100, boxes), .45), (strip(1700, lamps), .8), (strip(1700, dock), 1.)]
        self.dr = [dict(x=x, y=y, st='fly', t=0, ph=i) for i, (x, y) in enumerate(spots)]
        self.im, self.hit = drone_img(), drone_img(True); self.cut = halves(self.im)

    def kill(self, *ids):
        for i in ids: self.dr[i].update(st='hit', t=0); self.kills.append(self.x)

    def add(self, pose, ms, dx=0, back=None, front=None, shake=0, stop=False, lead=62, body=None, **kw):
        self.x += dx; im = self.body.frame(pose, 0 if stop else ms, **kw); q = self.body.q; im = self.raw = body(q) if body else im; im = im if pose.get('flash') else lit(im, **getattr(M_, 'LIGHT', {})); self.last = pose; self.t += ms
        spr = Image.new('RGBA', SIZE)
        if back: spr.alpha_composite(back(q))
        spr.alpha_composite(im)
        if front: spr.alpha_composite(front(q))
        self.cam += (self.x - 160 + lead - self.cam) * min(1, ms / 170); self.shake = shake
        sx = (-1) ** len(self.out) * shake; cam = round(self.cam); f = self.sky.copy()
        for l, k in self.layers[:-1]: f.alpha_composite(l.crop((round(cam * k) + 60 + sx, 0, round(cam * k) + 60 + W + sx, H)))
        act = Image.new('RGBA', (W, H)); top = Image.new('RGBA', (W, H))
        for x, im in self.props:                                                        # things a skill hangs from or stands on
            a = round(x) - cam - CX + sx
            if -SIZE[0] < a < W: act.alpha_composite(im.crop((max(0, -a), GROUND - FLOOR - 1, *SIZE)), (max(0, a), 0))
        self.drones(act, top, cam - sx, ms)
        px = round(self.x) - cam - CX + sx; py = FLOOR - GROUND + 1; act.alpha_composite(spr.crop((max(0, -px), max(0, -py), *SIZE)), (max(0, px), max(0, py))); act.alpha_composite(top)
        f.alpha_composite(self.layers[-1][0].crop((cam + 60 + sx, 0, cam + 60 + W + sx, H)))
        ref = act.crop((0, FLOOR - 19, W, FLOOR + 1)).transpose(Image.FLIP_TOP_BOTTOM)          # wet floor: squeezed, faint, broken rows
        ref = act.crop((0, FLOOR - 57, W, FLOOR + 1)).transpose(Image.FLIP_TOP_BOTTOM).resize((W, 19), Image.NEAREST)
        a = ref.getchannel('A').point(lambda v: 80 if v else 0); m = Image.new('L', ref.size, 255); d = ImageDraw.Draw(m)
        for y in range(3, 19, 4): d.line([0, y, W, y], fill=90)
        ref.putalpha(ImageChops.multiply(a, m)); f.alpha_composite(ref, (0, FLOOR + 2)); f.alpha_composite(act)
        self.out.append((f.convert('RGB'), ms)); return self

    def drones(self, low, top, cam, ms):
        for o in self.dr:
            if o.get('wave', 0) > self.wave: continue                                  # its turn has not come yet
            act = low if o['st'] == 'fly' else top
            x, y = o['x'] - cam, o['y'] + 2.5 * sin(self.t / 260 + o['ph'] * 2)
            put = lambda im, a, b: act.alpha_composite(im, (round(a), round(b))) if 0 <= round(a) <= W - 20 and 0 <= round(b) <= H - 17 else None
            if o['st'] == 'fly':
                k = max(0, 1 - o.get('age', 9e9) / 450) ** 2; o['age'] = o.get('age', 9e9) + ms; put(self.im, x + 110 * k, y - 46 * k)
            elif o['st'] == 'hit': put(self.hit, x + 2, y); o['t'] += ms; o['st'] = 'cut' if o['t'] >= 70 else 'hit'; o['y'] = y if o['st'] == 'cut' else o['y']; o['t'] = 0 if o['st'] == 'cut' else o['t']
            elif o['st'] == 'cut':
                k = o['t'] / 100; g = 2.6 * k * k
                for im, vx, vy in ((self.cut[0], 2.2, -5), (self.cut[1], 6.4, -3)):
                    yy = o['y'] + vy * k + g
                    if yy < FLOOR - 10 and (k < 5 or int(k * 4) % 2): put(im, x + vx * k + 3, yy)
                d = ImageDraw.Draw(act); 
                if k < 2.6:
                    r = 5 + 9 * k ** .6; cx, cy = x + 11, o['y'] + 8
                    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=C['pale' if k < 1 else 'accent'], width=3 if k < 1 else 1)
                    for i in range(7): a = i * .9 + o['ph']; q = r * (1.1 + .4 * (i % 2)); d.line([cx + cos(a) * q, cy + sin(a) * q, cx + cos(a) * (q + 6 - 2 * k), cy + sin(a) * (q + 6 - 2 * k)], fill=C['pale'] if i % 2 else T['o'])
                o['t'] += ms


def film(spots=((900, 0),) * 3):
    F, M = Film(spots), M_; P, puff = M.p, M.puff; still = lambda p: {**p, 'x': 0}
    for f in range(26): p, k = M.run_step(f); F.add(p, 60, 8, **k)
    F.add(M.CROUCH, 60, 4, air=(-.2, -.03))
    for k in range(5): F.add({**M.FLAT, 'flash': parts.ROLES['pale'] if k == 0 else None}, 40, (30, 34, 32, 28, 24)[k], air=(-.6, -.04), snap=1, back=both(M.streak(6, k, 70), puff(-8, k * 1.1, big=1.1)))
    up = {**M.SKID, **getattr(M, 'WIND1', dict(far_arm=(168, 6), blade=202))}      # WIND1: a character's own wind-up of the first hit
    F.add(up, 50, 12, back=puff(14, 0, 1)); F.add({**up, 'lean': -9}, 50, 5, back=puff(14, 1.5, 1))

    def strike(i, pose, hit, dx, stop, tail, shake, dust, pull):
        fx = M.slash(**hit); F.kill(i); p = still(pose)
        F.add(p, 30, dx, air=pull, back=fx[0][0], front=fx[0][1], snap=1, shake=1)
        F.add(p, stop, 0, stop=True, back=fx[1][0], front=fx[1][1], shake=shake)                  # hit-stop: nothing moves but the screen
        for k, ms in enumerate(tail, 1):
            F.add(p, ms, 1 if k < 3 else 0, air=pull if k == 1 else (pull[0] * .35, pull[1] * .35) if k == 2 else (0, 0),
                  back=both(fx[k + 1][0], *[puff(x + (2 * k if x > 0 else -2 * k), k - .5, 1 if x > 0 else -1, 1.5 if len(dust) > 1 else 1.) for x in dust]),
                  front=fx[k + 1][1], shake=max(0, shake - k))
        return p
    strike(0, M.LUNGE, M.HIT1, 10, 80, (40, 40, 40, 40), 2, (-23,), (-.34, -.13))
    F.add({**still(M.LOW), 'lean': 35}, 40, 5); F.add(still(M.LOW), 50, 8)
    strike(1, M.RISE, M.HIT2, 12, 80, (40, 40, 50, 40), 2, (-22,), (-.30, -.02))
    u = still(M.LEAP); F.add({**mix(F.last, u, .5), 'air': 10}, 40, 3, air=(0, .06)); F.add({**u, 'air': 19}, 50, 4, air=(0, .03)); F.add({**u, 'air': 24}, 60, 3); F.add({**u, 'air': 25, 'blade': 218}, 80, 2, air=(-.02, -.05))
    s = strike(2, M.SLAM, M.HIT3, 12, 120, (60, 50, 50, 60), 4, (24, -16), (-.22, -.34)); F.add(s, 160)
    for k in range(1, 7): F.add(mix(s, M.ready, ease(k / 6)), 50, lead=30)
    for f in range(16): w = 2 * pi * f / 16; F.add(M.idle_pose(f), 80, lead=30, air=(-.018 - .016 * sin(w), -.006 * sin(w)))
    return F


class Act:
    """Runs a skill inside the film. Without a film it only notes where the skill will need drones."""

    def __init__(self, film=None): self.F = film; self.x = 62.; self.last = M_.run_pose(0); self.raw = Image.new('RGBA', SIZE); self.spots = []; self.props = []; self.n = 0; self.wave = 0

    def prop(self, draw, x):
        im = Image.new('RGBA', SIZE); draw(im); self.props.append((self.x + x, im))

    def add(self, pose, ms, back=None, front=None, kill=(), dx=0, **kw):
        self.x += dx; self.spots += [(self.x + a - 10, FLOOR - up - 8, self.wave) for a, up in kill]
        if self.F:
            for _ in kill: self.F.dr[self.n].update(st='hit', t=0); self.n += 1
            self.F.add(pose, ms, dx, back, front, lead=62 + pose['x'], **kw); self.raw = self.F.raw
        self.last = pose; return self

    def to(self, pose, n, ms, **kw):
        a = self.last
        for k in range(1, n + 1): self.add(mix(a, pose, ease(k / n)), ms, **kw)
        return self

    def settle(self, x=0):
        """Make the place where the skill ended the new origin (or put the character at pose value x without moving it in the film)."""
        dx = self.last['x'] - x; self.last = {**self.last, 'x': x}; self.x += dx
        if self.F: self.F.x += dx; self.F.body.shift(-dx)


def skills(c, order):
    M = M_
    for i, n in enumerate(order):
        c.wave = i
        if c.F: c.F.wave = i
        if hasattr(M, 'travel'): M.travel(c, i, n)
        else:
            for f in range(18 if i == 0 else 9): p, k = M.run_step(f); c.add(p, 60, dx=8, **k)
            c.add({**M.SKID, 'x': 0}, 50, dx=6, back=M.puff(14, 0, 1))
        h = getattr(M, 'STAGE', {}).get(n, 0)
        if h: c.settle(h)                                               # a skill that needs more canvas in front of her says so
        getattr(M, n)(c); c.to({**M.ready, 'x': c.last['x']}, 4, 50); c.add(c.last, 120); c.settle()
    for f in range(14): w = 2 * pi * f / 16; c.add(M.idle_pose(f), 80, air=(-.018 - .016 * sin(w), -.006 * sin(w)))
    return c


def film_skills(out, z=3):
    order = getattr(M_, 'REEL', M_.SKILLS); F = Film(()); dry = skills(Act(), order); spots = dry.spots; F.props = dry.props
    F.dr = [dict(x=x, y=y, st='fly', t=0, ph=i, wave=g, age=0) for i, (x, y, g) in enumerate(spots)]; skills(Act(F), order); fr = F.out
    big = [f.resize((W * z, H * z), Image.NEAREST) for f, _ in fr]; big[0].save(out / 'skills.gif', save_all=True, append_images=big[1:], duration=[m for _, m in fr], loop=0)
    s = Image.new('RGB', (W * 6, H * -(-len(fr) // 12))); [s.paste(fr[q][0], (i % 6 * W, i // 6 * H)) for i, q in enumerate(range(0, len(fr), 2))]; s.save(out / 'skills-sheet.png')
    print(len(fr), 'drawings', sum(m for _, m in fr) / 1000, 's')


if __name__ == '__main__':
    OUT = Path(sys.argv[1]) / 'out'; OUT.mkdir(exist_ok=True)
    if 'skills' in sys.argv[2:]: film_skills(OUT); sys.exit()
    reach = len(M_.parts.WEAPON.strip('\n').split('\n')) - M_.look.b['grip'] - 11                    # how far the weapon sticks out of the hand
    k = film().kills                                              # dry run: where the character stands at each hit
    at = getattr(M_, 'SPOTS', ((42 + reach, 46), (40 + reach, 64), (48 + reach, 34)))       # drones: px in front of the character, px above the ground
    fr = film(tuple((x + dx, FLOOR - up) for x, (dx, up) in zip(k, at))).out; z = 3; big = [f.resize((W * z, H * z), Image.NEAREST) for f, _ in fr]
    big[0].save(OUT / 'scene.gif', save_all=True, append_images=big[1:], duration=[m for _, m in fr], loop=0)
    pick = [4, 27, 29, 34, 36, 38, 43, 45, 47, 52, 55, 57]
    s = Image.new('RGB', (W * 3, H * 4)); [s.paste(fr[min(q, len(fr) - 1)][0], (i % 3 * W, i // 3 * H)) for i, q in enumerate(pick)]
    s.resize((W * 6, H * 8), 0).save(OUT / 'scene-sheet.png'); print(len(fr), 'drawings', sum(m for _, m in fr) / 1000, 's')
