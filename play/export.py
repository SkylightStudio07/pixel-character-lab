"""Everything the web demo draws: play/atlas.png, play/world.png and play/data.js, made by the same tools as the clips.

  python play/export.py            (about 20 s)

Each drawing is stored in two layers, the body (lit by the moon) and its effects, together with the point where the character stands and how far
that point has moved since the start of the move. A game moves the character by that amount; hair and cloth are already in the picture.
"""
import json
import sys
from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; CHAR = ROOT / 'characters/umbrella-courier-small'
sys.argv = ['px_scene.py', str(CHAR)]; sys.path[:0] = [str(CHAR), str(ROOT / 'gen')]
import px_scene as S
from px_actor import CX, GROUND, SIZE
from px_moves import Clip, both, ease, paint
from px_rig import burst, down, hoop, mix, needle, rgb, rows_of, splash

M, parts, C = S.M_, S.parts, S.C
flip = lambda im: im.transpose(Image.FLIP_LEFT_RIGHT)


class Atlas:
    """Trimmed pictures on one sheet; the same picture is stored once."""

    def __init__(self): self.pics = []; self.seen = {}

    def put(self, im):
        """-> (number, left, top) of the trimmed picture, or None if it is empty."""
        box = im.getbbox()
        if not box: return None
        cut = im.crop(box); key = cut.size, cut.tobytes()
        if key not in self.seen: self.seen[key] = len(self.pics); self.pics.append(cut)
        return self.seen[key], box[0], box[1]

    def save(self, path, width=1024):
        at = {}; x = y = row = 0
        for i in sorted(range(len(self.pics)), key=lambda i: -self.pics[i].height):
            w, h = self.pics[i].size
            if x + w > width: x = 0; y += row + 1; row = 0
            at[i] = x, y; x += w + 1; row = max(row, h)
        sheet = Image.new('RGBA', (width, y + row)); [sheet.paste(self.pics[i], at[i]) for i in at]; sheet.save(path, optimize=True)
        return [[*at[i], *self.pics[i].size] for i in range(len(self.pics))]


A, World = Atlas(), Atlas(); ANIM, WORLD = {}, {}


class Take(Clip):
    """A Clip that keeps body, effects and position apart."""

    def __init__(self, start=None): super().__init__(parts, start or M.ready); self.takes = []

    def add(self, pose, ms, back=None, front=None, shake=0, kill=(), pin=None, **kw):
        body = self.actor.frame(pose, ms, **kw); q = self.actor.q; at = pin or (pose['x'], pose['air']); self.last = pose; self.raw = body
        self.takes.append(dict(body=body, flash=pose.get('flash'), back=back(q) if back else None, front=front(q) if front else None, ms=ms, at=at, feet=(pose['x'] - at[0], pose['air'] - at[1]))); return self


def keep(name, takes, **more):
    """Store drawings as an animation. dx: how far the character has moved since the first drawing, dy: how far the drawing is above (-) the point she stands on."""
    x0, a0 = takes[0]['at']; out = []
    if a0 < 30: a0 = 0                                                                      # moves on the ground may start with a hop; moves in the air were recorded high up
    for t in takes:
        x, air = t['at']; px, py = round(CX + x), round(GROUND - air); d = dict(ms=t['ms'], dx=round(x - x0, 1), dy=round(a0 - air, 1))
        light = (lambda im: im) if t['flash'] else lambda im: S.lit(im, **M.LIGHT)
        r, back, front = A.put(light(t['body'])), *(A.put(t[k]) if t[k] else None for k in ('back', 'front'))
        l = A.put(light(flip(t['body'])))                                                    # facing left: the moon still shines from the right
        d['r'] = [r[0], r[1] - px, r[2] - py]; d['l'] = [l[0], l[1] - (SIZE[0] - 1 - px), l[2] - py]
        for k, s in (('b', back), ('f', front)):
            if s: d[k] = [s[0], s[1] - px, s[2] - py]
        if any(t['feet']): d['feet'] = [round(v, 1) for v in t['feet']]
        out.append(d | {k: v[len(out)] for k, v in more.items() if isinstance(v, list)})
    ANIM[name] = out


def loop(name, step, n, ms, rounds=4, start=None, **kw):
    """step(f) -> pose, extra values. Several rounds settle the hair, the last one is kept."""
    c = Take(start or step(0)[0])
    for f in range(n * rounds): p, k = step(f); c.add(p, ms, **{**kw, **k})
    keep(name, c.takes[-n:]); return c


# --- on the ground -----------------------------------------------------------------------------------------
P = M.p; breeze = lambda w: dict(air=(-.018 - .016 * sin(w), -.006 * sin(w)))
idle = loop('idle', lambda f: (M.idle_pose(f), breeze(2 * pi * f / 16)), 16, 80)
loop('walk', M.walk_step, 8, 90)
wind = lambda f: dict(air=(-.20, -.035 + .02 * cos(pi * f / 2)))
run = loop('run', lambda f: (M.run_pose(f), wind(f)), 8, 60)

c = loop('idle', lambda f: (M.idle_pose(f), breeze(2 * pi * f / 16)), 16, 80); n = len(c.takes)
for f in range(3): c.add(mix(M.ready, M.run_pose(f), (.6, .9, 1)[f]), 50, **wind(f))
keep('start', c.takes[n:])

n = len(run.takes); still = lambda p: {**p, 'x': 0, 'air': 0}
run.add(still(M.SKID), 60, air=(.05, 0)); run.add({**still(M.SKID), 'lean': -7}, 60, air=(.05, 0)); run.to(M.ready, 3, 50); keep('stop', run.takes[n:])

c = Take()
for s in range(2): c.add(M.ready, 100)
n = len(c.takes); low = P(look='down', lean=22, near_leg=(40, 96, 0), far_leg=(66, 104, 0), far_arm=(30, 60), blade=60, near_arm=(-20, 10), head=(0, 1)); sit = {**M.SIT, 'x': -3}; half = {**sit, 'lean': 4, 'look': 'level', 'near_leg': (84, 50, -30), 'far_leg': (84, 40, -30), 'weapon': 'WEAPON', 'grip': None}
pin = dict(pin=(0, 0))
c.to(low, 2, 70, **pin); c.add({**half, 'blade': 150}, 80, air=(0, -.04), **pin); c.add({**sit, 'weapon': 'HALF', 'look': 'level', 'lean': -4}, 70, **pin); c.add(sit, 80, front=paint(M.pop(0)), **pin); c.add(sit, 60, front=paint(M.pop(1)), **pin); keep('sit', c.takes[n:])
for k in range(51):
    if k == 34: n = len(c.takes)
    w = 2 * pi * k / 17; c.add({**sit, 'lean': -9 + .9 * sin(w), 'blade': 184 + 1.2 * sin(w - .8), 'near_leg': (94, 6, -62 + (14 if k % 17 in (6, 8) else 0)), 'eye': 'shut' if k % 17 == 12 else 'open'}, 100, air=(-.02 - .02 * sin(w), 0), **pin)
keep('rest', c.takes[n:]); n = len(c.takes)
c.add({**sit, 'weapon': 'HALF', 'look': 'level'}, 60, **pin); c.add({**half, 'blade': 60, 'far_arm': (30, 60)}, 60, **pin); c.to({**low, 'x': 0}, 1, 60, **pin); c.to(M.ready, 2, 50, **pin); keep('rise_up', c.takes[n:])

# on the bench: thighs level, feet on the ground, the umbrella over her head
seat = P(look='up', lean=-6, near_leg=(86, 84, 0), far_leg=(80, 70, 0), far_arm=(36, 104), blade=184, grip=1, weapon='OPEN', near_arm=(-24, 6), x=-3); c = Take({**seat, 'weapon': 'HALF', 'look': 'level'})
c.add({**seat, 'weapon': 'WEAPON', 'grip': None, 'blade': 60, 'far_arm': (40, 50), 'lean': 8, 'look': 'down'}, 90, **pin); c.add({**seat, 'weapon': 'HALF', 'look': 'level'}, 70, **pin); c.add(seat, 80, front=paint(M.pop(0)), **pin); c.add(seat, 60, front=paint(M.pop(1)), **pin); keep('bench_sit', c.takes)
n = len(c.takes)
for k in range(51):
    if k == 34: n = len(c.takes)
    w = 2 * pi * k / 17; swing = 7 * sin(w * 2) if k % 17 < 9 else 0
    c.add({**seat, 'lean': -6 + .9 * sin(w), 'blade': 184 + 1.2 * sin(w - .8), 'near_leg': (86, 84 - swing, 0), 'eye': 'shut' if k % 17 == 12 else 'open'}, 100, air=(-.02 - .02 * sin(w), 0), **pin)
keep('bench', c.takes[n:])

# the letter goes into the box
c = Take(); reach = P(lean=8, far_leg=(30, 26, 0), near_leg=(-20, 6, 10), near_arm=(78, 6), head=(0, 0))
for s in range(2): c.add(M.ready, 100)
n = len(c.takes); c.to(reach, 3, 60, air=(-.03, 0)); c.add({**reach, 'near_arm': (84, 0), 'lean': 10}, 320); c.to(M.ready, 4, 60); keep('deliver', c.takes[n:])

# --- in the air (recorded 60 px up, so that no hair touches the ground) --------------------------------------
H = 60; up = P(look='up', lean=8, near_leg=(-26, 16, 60), far_leg=(50, 92, 20), near_arm=(-34, 10), far_arm=(60, 60), blade=112, air=H); fall = P(look='down', lean=10, near_leg=(-20, 40, 40), far_leg=(34, 50, 16), near_arm=(-92, 20), far_arm=(96, 20), blade=112, air=H)
c = Take({**M.ready, 'air': H})
for k in range(4): c.add(up, 50, air=(-.05, .10 - .03 * k))
keep('rise', c.takes); n = len(c.takes); c.add(mix(up, fall, .5), 60, air=(-.05, -.02)); keep('apex', c.takes[n:]); n = len(c.takes)
for k in range(8): c.add({**fall, 'near_arm': (-92 + 5 * (k % 2), 20)}, 60, air=(-.05, -.12 - .05 * min(k, 3)))
keep('fall', c.takes[n:])

c = Take({**fall, 'air': 6}); land = {**M.DIP, 'look': 'down', 'x': 0}
for k in range(3): c.add({**fall, 'air': 20 - 7 * k}, 50, air=(-.05, -.2))
n = len(c.takes); c.add(land, 60, air=(0, -.1)); c.add({**land, 'lean': 18}, 50); c.to(M.ready, 3, 50); keep('land', c.takes[n:])

c = Take(run.last | {'air': H})
for k in range(4): c.add({**M.FLAT, 'x': 0, 'air': H, 'flash': parts.ROLES['pale'] if k == 0 else None}, 40, air=(-.6, -.04), snap=1, back=M.streak(5, k))
c.add({**M.FLAT, 'x': 0, 'air': H, 'lean': 50, 'near_leg': (-40, 40, 50)}, 50, air=(-.2, -.02)); keep('dash', c.takes)

# umbrella as a parachute
g = {**M.HANG, 'air': H}; c = Take(up); c.add(up, 50, air=(0, .02)); c.takes = []
c.add({**g, 'weapon': 'HALF'}, 40, air=(-.02, -.04)); c.add(g, 60, air=(0, -.10), snap=1, front=paint(M.pop(0))); c.add(g, 60, air=(0, -.09), front=paint(M.pop(1))); keep('open', c.takes)
def sway(k):
    s, v = sin(2 * pi * k / 9), cos(2 * pi * k / 9)
    return {**g, 'look': 'level', 'lean': 3 - 7 * v, 'blade': 180 - 5 * v, 'near_leg': (-10 + 14 * v, 36 + 8 * s, 40), 'far_leg': (22 + 12 * v, 48 - 10 * s, 30), 'near_arm': (-34 + 12 * s, 20)}, dict(air=(-.03 - .05 * v, -.075), snap=5)
c = loop('glide', sway, 9, 90, start=g); n = len(c.takes); c.add({**g, 'weapon': 'HALF', 'look': 'level'}, 50, air=(-.02, -.08)); keep('close', c.takes[n:])
c = Take({**g, 'air': 10})
for k in range(3): c.add({**g, 'air': 9 - 3 * k}, 60, air=(-.03, -.07))
n = len(c.takes); L = {**g, 'air': 0, 'look': 'down', 'lean': 10, 'near_leg': (-14, 40, 0), 'far_leg': (38, 56, 0), 'far_arm': (122, 44)}
c.add(L, 70, air=(0, -.06)); c.add({**L, 'look': 'level', 'lean': 5, 'near_leg': (-10, 18, 0), 'far_leg': (22, 26, 0)}, 70); c.add({**L, 'look': 'level', 'lean': 2, 'near_leg': (-7, 4, 0), 'far_leg': (12, 8, 0), 'far_arm': (110, 50), 'weapon': 'HALF'}, 60); c.to(M.ready, 2, 50); keep('touch', c.takes[n:])

# umbrella as a pogo stick
drop = {**M.DROP, 'x': 0, 'air': H}; lines = lambda n, l: paint(lambda im, q: [needle(im, (q['hip'][0] - 9 + 7 * i, q['hip'][1] - 30 - 5 * (i % 2)), 180, l + 5 * (i % 3), 1, C['pale' if i % 2 else 'accent'], C['accent'], back=0) for i in range(n)])
c = Take(fall); c.add(fall, 60, air=(-.05, -.1)); c.takes = []; c.add(drop, 60, air=(-.03, -.02))
for k in range(4): c.add(drop, 50, snap=1, air=(0, -.3), back=lines(4, 10 + 4 * (k % 2)))
keep('drop', c.takes); n = len(c.takes); squash = {**drop, 'far_leg': (82, 128, 20), 'near_leg': (-10, 112, 50), 'lean': 16}
c.add(squash, 40, air=(0, -.1)); c.add(squash, 50, air=(0, -.1))
for k in range(4): c.add({**M.SPRING, 'x': 0, 'air': H}, 50, air=(-.04, .22 - .08 * k))
keep('bounce', c.takes[n:])

# --- the hook: drawings by angle, once swinging forward and once back ----------------------------------------
R = (0, 110); LEGS = [(47, (-54, 30, 50), (-30, 52, 40)), (14, (-40, 26, 44), (-20, 46, 40)), (-12, (-4, 14, 40), (18, 30, 36)), (-32, (28, 8, 30), (52, 20, 20)), (-47, (46, 14, 20), (70, 38, 10))]
def legs(a, table):
    for (a0, n0, f0), (a1, n1, f1) in zip(table, table[1:]):
        if a >= a1: k = max(0, min(1, (a0 - a) / (a0 - a1))); return mix(n0, n1, k), mix(f0, f1, k)
    return table[-1][1:]
BACK = [(47, (-30, 30, 40), (-6, 50, 30)), (12, (6, 8, 36), (26, 20, 30)), (-14, (20, 6, 30), (44, 16, 24)), (-47, (40, 20, 20), (64, 44, 10))]
def hang(way, start):
    """way 1: from 47 degrees behind the ring to 47 in front. The speed of a pendulum pushes hair and coat back."""
    c = start; n = len(c.takes); angles = [47 * cos(pi * k / 16) * way for k in range(17)]
    for k, a in enumerate(angles):
        v = sin(pi * k / 16) * way; near, far = legs(a, LEGS if way == 1 else BACK)
        c.add(M.hung(a, R, look='level' if a > -16 else 'up', near_leg=near, far_leg=far, near_arm=(-66 + 26 * (47 - a) / 94, 14)), 40, air=(-.30 * v, .03), pin=R)
    keep('swing_f' if way == 1 else 'swing_b', c.takes[n:], a=[round(a, 1) for a in angles]); return c
c = Take(M.hung(47, R)); [c.add(M.hung(47, R), 60, air=(-.05, 0), pin=R) for _ in range(3)]; c.takes = []
c = hang(1, c); hang(1, hang(-1, c)); hang(-1, c)
fly = P(look='up', lean=-14, near_leg=(20, 30, 40), far_leg=(56, 50, 20), near_arm=(-80, 0), far_arm=(110, 30), blade=150, air=H); c = Take({**fly, 'weapon': 'HOOK', 'grip': 1}); c.add({**fly, 'weapon': 'HOOK', 'grip': 1}, 50, air=(-.10, -.02)); c.add({**fly, 'lean': -8, 'blade': 172}, 60, air=(-.08, -.03)); keep('release', c.takes)

# --- umbrella as a shield ------------------------------------------------------------------------------------
shield = {**M.SHIELD, 'x': 0}; c = Take(); c.add(M.ready, 100); c.takes = []
c.add({**shield, 'weapon': 'HALF', 'lean': 11}, 40, snap=1); c.add({**shield, 'lean': 13}, 50, front=paint(M.pop(0)), air=(.08, 0)); keep('guard_up', c.takes)
loop('guard', lambda f: ({**shield, 'lean': 15 + sin(2 * pi * f / 8), 'blade': 90 + .8 * sin(2 * pi * f / 8)}, dict(air=(-.02, 0))), 8, 90, start=shield)
dome = lambda q: down(q['blade'], 23, q['blade_pts'][0]); hit = {**shield, 'lean': 4, 'far_arm': (62, 40), 'look': 'down'}
c = Take(shield); c.add(shield, 80); c.takes = []
for k, ms in enumerate((30, 80, 50, 40)): c.add({**hit, 'x': -(0, 2, 5, 6)[k], 'blade': (93, 92, 91, 90)[k]}, ms, snap=1 if k == 0 else 2, air=(.22, -.05) if k < 2 else (.08, 0), front=paint(M.knock(dome, k, 10, arc=(250, 470))))
push = {**shield, 'lean': 22, 'near_leg': (-52, 8, 34), 'far_leg': (56, 60, 0), 'far_arm': (80, 8), 'near_arm': (-70, 20), 'blade': 90}; n = len(c.takes)
def wave(k):
    return paint(lambda im, q: hoop(im, dome(q), 8 + 4 * k, 13 + 4 * k, C['pale' if k < 2 else 'accent' if k < 3 else 'deep'], max(1.2, 4 - k), 270, 450))
for k, ms in enumerate((30, 60, 40, 40, 60)): c.add({**push, 'x': min(k, 2)}, ms, snap=1 if k == 0 else 2, air=(-.25, -.04) if k < 2 else (-.05, 0), front=wave(k) if k < 4 else None)
keep('parry', c.takes)
c = Take(shield); c.add(shield, 80); c.takes = []; c.add({**shield, 'weapon': 'HALF', 'lean': 10, 'far_arm': (56, 40)}, 50); c.to(M.ready, 2, 50); keep('guard_down', c.takes)

# --- three hits: every drawing says whether the slash can hit ------------------------------------------------
c = Take(); c.add(M.ready, 100); c.takes = []; at = {}
class Quiet:                                        # the game makes its own dust, so that it stays on the ground
    def __enter__(self): self.f = M.puff; M.puff = lambda *a, **k: (lambda q: Image.new('RGBA', SIZE))
    def __exit__(self, *_): M.puff = self.f
with Quiet():
    for i, h in enumerate((M.hit1, M.hit2, M.hit3), 1):
        n = len(c.takes); h(c); part = c.takes[n:]; wind_up = len(part) - (7 if i == 3 else 6); keep(f'attack{i}', part, on=[1 if wind_up <= k < wind_up + 3 else 0 for k in range(len(part))])
        e = Take(c.last); e.add(c.last, 60); e.takes = []; e.to({**M.ready, 'x': c.last['x']}, 5, 50); keep(f'recover{i}', e.takes)
    c = Take(); c.add(M.ready, 100); c.takes = []; h = {**M.HURT, 'x': 0}
    c.add({**h, 'flash': parts.ROLES['pale']}, 50, snap=1, air=(.3, 0)); c.add(h, 80, air=(.2, 0)); c.add({**h, 'lean': -22}, 80); c.to(M.ready, 4, 50); keep('hurt', c.takes)

# --- small effects, drones, shots ----------------------------------------------------------------------------
def fx(name, draws, ms, centre=(CX, GROUND)):
    q = M.look.solve(P()); out = []
    for f in draws: s = A.put(f(q)); out.append(dict(ms=ms, f=[s[0], s[1] - centre[0], s[2] - centre[1]]) if s else dict(ms=ms))
    ANIM[name] = out
fx('puff', [M.puff(0, k, -1, 1.0) for k in range(5)], 60); fx('puff_s', [M.puff(0, k, -1, .6) for k in range(4)], 60)
Z = (CX, 80); fx('knock', [paint(M.knock(lambda q: Z, k, 9)) for k in range(5)], 45, Z); fx('knock_flat', [paint(M.knock(lambda q: Z, k, 9, .4)) for k in range(5)], 45, Z)
fx('glint', [paint(lambda im, q, k=k: (burst(im, Z, 6 - 2 * k, C['accent'], 3, 6), burst(im, Z, 4 - 2 * k, C['pale'], 1, 6))) for k in range(2)], 50, Z)
brass = rgb(parts.PALETTE['g']); fx('shot', [paint(M.bolt(0, GROUND - 80, 1, C['pale'], brass))], 60, Z); fx('shot_back', [paint(M.bolt(0, GROUND - 80, 1, C['pale'], C['accent'], 8))], 60, Z)
fx('splash', [paint(lambda im, q, k=k: splash(im, Z, k, (C['pale'], C['accent'], C['deep']), 2, 24, 34, 7)) for k in range(6)], 60, Z)
hot = S.drone_img(); d = ImageDraw.Draw(hot); d.rectangle([7, 7, 10, 10], fill=rgb('#ffe9a8')); d.rectangle([8, 8, 9, 9], fill=(255, 255, 255, 255))
for name, im in (('drone', S.drone_img()), ('drone_hot', hot), ('drone_hit', S.drone_img(True)), ('drone_a', S.halves(S.drone_img())[0]), ('drone_b', S.halves(S.drone_img())[1])): s = A.put(im); ANIM[name] = [dict(ms=100, f=[s[0], s[1] - 10, s[2] - 8])]

# --- the night pier ------------------------------------------------------------------------------------------
T = S.T
def world(name, im, ox=0, oy=0): s = World.put(im); WORLD[name] = [s[0], s[1] + ox, s[2] + oy]
def far_lamps(d, r, w):
    for x in range(150, w, 330):
        for g, a in ((17, 20), (9, 40)): d.ellipse([x - 10 - g, 42 - g, x - 10 + g, 42 + g], fill=T['lamp'][:3] + (a,))
        d.rectangle([x, 40, x + 1, S.FLOOR], fill=T['d']); d.rectangle([x - 12, 39, x + 1, 40], fill=T['d']); d.rectangle([x - 13, 41, x - 7, 42], fill=rgb('#b8a477'))
world('sky', S.sky()); world('cranes', S.strip(760, S.cranes)); world('boxes', S.strip(1500, S.boxes)); world('posts', S.strip(2400, far_lamps))
dock = S.strip(272 + 34, S.dock).crop((0, S.FLOOR, 272, S.H)); world('dock', dock)
lamp = Image.new('RGBA', SIZE); M.lamp(80)(lamp); s = World.put(lamp); WORLD['lamp'] = [s[0], s[1] - CX, s[2] - GROUND]
def crate(w, tone):
    """One container she can stand on: lighter than the ones behind, with the same bright top line as the floor."""
    face, rib, dark = tone; im = Image.new('RGBA', (w, 24)); d = ImageDraw.Draw(im); d.rectangle([0, 0, w, 23], fill=rgb(face)); d.rectangle([0, 0, w, 0], fill=T['dock1']); d.rectangle([0, 1, w, 1], fill=rgb(rib))
    for q in range(4, w - 3, 5): d.line([q, 4, q, 20], fill=rgb(rib))
    d.rectangle([0, 22, w, 23], fill=rgb(dark)); d.rectangle([0, 1, 1, 23], fill=rgb(dark)); d.rectangle([w - 2, 1, w - 1, 23], fill=rgb(dark))
    if w > 60: d.rectangle([10, 6, 37, 18], fill=rgb(face)); S.text(d, 13, 6, '04', rgb(dark), 2)
    return im
TONES = dict(blue=('#41528f', '#35447c', '#283463'), teal=('#2f6079', '#275268', '#1d3d52'), plum=('#5f4577', '#513a68', '#3c2b50'))
for w in (58, 72): [world(f'crate{w}_{n}', crate(w, t)) for n, t in TONES.items()]
def grid(text, pal):
    rows = rows_of(text); im = Image.new('RGBA', (max(map(len, rows)), len(rows))); [im.putpixel((i, j), rgb(pal[ch])) for j, r in enumerate(rows) for i, ch in enumerate(r) if ch in pal]; return im
world('mailbox', grid('''
...rrrrrrr...
..rRRRRRRRr..
.rrrrrrrrrrr.
.rrrrrrrrrdd.
.rrddddddrdd.
.rrrrrrrrrdd.
.rrwwwwwrrdd.
.rrwwrwwrrdd.
.rrwwwwwrrdd.
.rrrrrrrrrdd.
.rrrrrrrrrdd.
.rrrrrrrrrdd.
.rrrrrrrrrdd.
.rrrrrrrrrdd.
.rrrrrrrrrdd.
..ddddddddd..
...rrrrrdd...
...rrrrrdd...
..rrrrrrrdd..
..ddddddddd..''', dict(r='#c9505f', R='#ee8b86', d='#7d3050', w='#ffe9c4')))
world('bench', grid('''
nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn
NNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNN
..d............................d..
nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn
NNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNN
..d............................d..
..d............................d..
nnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnnn
NNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNNN
..dd..........................dd..
..dd..........................dd..
..dd..........................dd..
..dd..........................dd..
..dd..........................dd..
..dd..........................dd..
..dd..........................dd..''', dict(n='#a77c62', N='#6f4c50', d='#2b335f')))
GLYPH = dict(Z='11111 00001 00010 00100 01000 10000 11111', X='10001 10001 01010 00100 01010 10001 10001', C='01110 10001 10000 10000 10000 10001 01110',
             left='00000 00100 01000 11111 01000 00100 00000', right='00000 00100 00010 11111 00010 00100 00000', down='00000 00100 00100 10101 01110 00100 00000')
for name, g in GLYPH.items():
    im = Image.new('RGBA', (13, 14)); d = ImageDraw.Draw(im); d.rectangle([1, 0, 11, 13], fill=rgb('#8798d2')); d.rectangle([0, 1, 12, 12], fill=rgb('#8798d2')); d.rectangle([1, 1, 11, 10], fill=rgb('#eef3ff'))
    for j, r in enumerate(g.split()):
        for i, b in enumerate(r):
            if b == '1': im.putpixel((4 + i, 2 + j), rgb('#2a3768'))
    world('key_' + name, im)

SMALL = dict(S='111 100 111 001 111', H='101 101 111 101 101', I='111 010 010 010 111', F='111 100 110 100 100', T='111 010 010 010 010')
im = Image.new('RGBA', (27, 14)); d = ImageDraw.Draw(im); d.rectangle([1, 0, 25, 13], fill=rgb('#8798d2')); d.rectangle([0, 1, 26, 12], fill=rgb('#8798d2')); d.rectangle([1, 1, 25, 10], fill=rgb('#eef3ff'))
for n, ch in enumerate('SHIFT'):
    for j, r in enumerate(SMALL[ch].split()):
        for i, b in enumerate(r):
            if b == '1': im.putpixel((4 + 4 * n + i, 3 + j), rgb('#2a3768'))
world('key_shift', im, -7)

data = dict(sprites=A.save(HERE / 'atlas.png'), anim=ANIM, tiles=World.save(HERE / 'world.png', 2400), world=WORLD, colours={k: '#%02x%02x%02x' % T[k][:3] for k in ('sky0', 'sea', 'sky4', 'dock2', 'dock', 'dock1')} | {k: '#%02x%02x%02x' % C[k][:3] for k in C})
(HERE / 'data.js').write_text('// made by export.py, do not edit\nconst DATA = ' + json.dumps(data, separators=(',', ':')) + ';\n', encoding='utf8')
print(len(ANIM), 'animations', sum(map(len, ANIM.values())), 'drawings', len(A.pics), 'pictures;', *(f'{f} {(HERE / f).stat().st_size // 1024} KB' for f in ('atlas.png', 'world.png', 'data.js')))
