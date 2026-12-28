"""Pose -> sprite for any character described by a parts module. Angles are degrees: 0 hangs down,
+ swings forward (right), 90 points forward, 180 points up.

A parts module holds:
  PALETTE        letter -> #rrggbb
  FAR, FAR_LEG   palette swaps for the far arm and leg (the next darker colour)
  ROLES          pale, mid, accent, deep: palette letters the effects may use
  HEAD, TORSO, LEG, FOOT, ARM, WEAPON   grids (limbs run top to bottom, right columns are the front)
  HEAD_UP, HEAD_DOWN   the same head looking up and down, drawn by hand: a face this small must never be rotated or sheared
  HEAD_SHUT      optional closed-eye head;  CROWN / CROWN_AT optional halo, hat or antenna above the head; CROWN_OVER = True puts it in front of the hair (a bow, a clip)
  NECK           (column, row) of HEAD that sits on the neck
  HEAD_BACK, TORSO_BACK   optional back view for turns (pose view='back');  NECK_BACK its neck, if NECK is not in the middle
  OPEN           optional second weapon grid: a pose picks it with weapon='OPEN' (None = empty hand)
  PROPS          optional names of further weapon grids, picked the same way
  BONES          optional overrides of the bone lengths below
  ROPES          hair, scarf, cloth: dict(grid, on='head'|'torso', at, length, links, aim, layer, ...)
                 on head: at = (column, row) of HEAD. on torso: at = (px down from the neck, px to the front)
                 hair: give width and tone='<light><base><shade>' (and brush=dict(...) for Sheet.lock) instead of grid
                 layer: back, mid (between the legs), neck (over the body, under the head) or front
                 wave: (px, turns, start) bends a lock into waves when it is drawn; start 0..1 shifts them, so that locks differ
                 drape: for long hair, px in front of the spine it may reach (negative = behind); keeps it on the back.
                 Outer locks need about -8, half the torso plus half the lock, or a bent body hides them
                 turn: where the rope is pinned in the back view (default: mirrored)
  BANDS          optional straps and buckles one pixel wide, drawn as lines so that they never tear when the body turns:
                 dict(on='torso'|'back'|'leg', a, b, tone), a and b = (px down, px to the front) from the neck, or from the knee along the shin
  EDGE           optional: letter -> letter of a darker colour of the same hue. Every limb, hair layer and piece of cloth then gets a line of
                 its own, also where it crosses the body. HEAD grids carry their own line
  READY          pose values that differ from the default ready pose

Long weapons held in two hands use three more pose values:
  grip           px from the butt of the weapon to the far hand (None = BONES['grip']); change it from pose to pose to slide the hold
  near_grip      px along the weapon from the far hand to the near hand, negative towards the butt. The near arm bends to reach it
                 (near_arm is then ignored); a hold out of reach slides to the nearest point the hand can get to
  over           True draws the weapon in front of the body, with both hands closed over it
"""
from itertools import groupby
from math import acos, atan2, degrees, hypot, pi, sin, sqrt

from px_rig import Rope, Sheet, down, rows_of

SIZE, CX, GROUND = (340, 178), 146, 156
BONES = dict(thigh=9, shin=10, foot=6, upper=7, fore=7, torso=13, grip=3, sole=2, heel=0)      # heel: px the foot grid reaches behind the ankle
READY = dict(
    x=0, air=0, lean=5, head=(0, 0), look='level',      # look: up, level, down
    near_leg=(-16, 3, 0), far_leg=(20, 18, 0),    # thigh, knee bend, foot pitch (+ = toe down)
    near_arm=(-14, 16), far_arm=(42, 48), blade=122,   # shoulder, elbow; blade is an absolute angle
    hips=(-1.5, 2),                               # px of the near and far hip from the middle; wide apart = seen from the front
    shoulders=(-3.5, 3.5),                        # px of the near and far shoulder from the spine; closer together = seen more from the side
    crown=(0, 0), flash=None, eye='open', view='front', weapon='WEAPON', hide=False,
    grip=None, near_grip=None, over=False)
ROPE = dict(links=5, stiff=.10, drag=.84, kink=32, air=.8, gust=.03, sag=.05, remap=None, layer='back', wall=None, back=.012, drape=None, wave=None)


def wavy(p, wave):
    """The chain p pushed sideways into waves that grow towards the tip."""
    if not wave: return p
    px, turns, start = wave; n = len(p) - 1; out = p.copy()
    for i in range(1, n + 1):
        (ax, ay), (bx, by) = p[i - 1], p[min(n, i + 1)]; m = hypot(bx - ax, by - ay) or 1; d = px * (i / n) ** .7 * sin(2 * pi * (turns * i / n + start)); out[i] = p[i][0] + (by - ay) / m * d, p[i][1] - (bx - ax) / m * d
    return out


class Look:
    """Grids and measurements of one character."""

    def __init__(self, parts):
        self.p = parts; g = lambda n: rows_of(getattr(parts, n)) if hasattr(parts, n) else None
        self.g = {n: g(n) for n in ('HEAD HEAD_UP HEAD_DOWN HEAD_SHUT HEAD_BACK CROWN TORSO TORSO_BACK LEG FOOT ARM WEAPON OPEN'.split() + list(getattr(parts, 'PROPS', ())))}
        self.b = {**BONES, **getattr(parts, 'BONES', {})}; self.ready = {**READY, **getattr(parts, 'READY', {})}
        self.ropes = [{**ROPE, **r, 'rows': rows_of(getattr(parts, r['grid'])) if 'grid' in r else None} for r in parts.ROPES]
        self.roles = parts.ROLES; self.bands = getattr(parts, 'BANDS', []); self.edge = getattr(parts, 'EDGE', None)

    def leg(self, hip, a):
        th, kn, ft = a; k = down(th, self.b['thigh'], hip); an = down(th - kn, self.b['shin'], k)
        return k, an, down(90 - ft, self.b['foot'], an)

    def solve(self, pose):
        p = {**self.ready, **pose}; q = dict(p); b = self.b
        legs = [self.leg((0, 0), p['near_leg']), self.leg((2, 0), p['far_leg'])]
        low = max(max(an[1] + b['sole'], toe[1] + 1.5) for _, an, toe in legs)          # the lower foot stands on the ground
        hx, hy = CX + p['x'], GROUND - p['air'] - low
        q['hip'] = (hx, hy); q['pelvis'] = pel = (hx + .5, hy + 2); T = b['torso']
        q['neck'] = nk = down(180 - p['lean'], T, pel)
        ax = ((pel[0] - nk[0]) / T, (pel[1] - nk[1]) / T); fr = (ax[1], -ax[0])          # down the spine, chest side
        q['at'] = at = lambda s, f: (nk[0] + ax[0] * s + fr[0] * f, nk[1] + ax[1] * s + fr[1] * f)
        q['near'] = [(hx + p['hips'][0], hy)] + list(self.leg((hx + p['hips'][0], hy), p['near_leg']))
        q['far'] = [(hx + p['hips'][1], hy)] + list(self.leg((hx + p['hips'][1], hy), p['far_leg']))
        for n, s0 in (('near_arm', at(2.5, p['shoulders'][0])), ('far_arm', at(3, p['shoulders'][1]))):
            e = down(p[n][0], b['upper'], s0); q[n + '_pts'] = [s0, e, down(p[n][0] + p[n][1], b['fore'], e)]
        if p['near_grip'] is not None: q['near_arm_pts'] = self.grab(at(2.5, p['shoulders'][0]), q['far_arm_pts'][-1], p['blade'], p['near_grip'])
        back = down(p['blade'] + 180, b['grip'] if p['grip'] is None else p['grip'], q['far_arm_pts'][-1])
        q['blade_pts'] = [back, down(p['blade'], len(self.g[p['weapon'] or 'WEAPON']), back)]; q['tip'] = q['blade_pts'][1]
        nc, nr = getattr(self.p, 'NECK_BACK', self.p.NECK) if p['view'] == 'back' else self.p.NECK; q['head_at'] = (round(nk[0] - nc + p['head'][0]), round(nk[1] - nr + p['head'][1]))
        q['pins'] = [self.pin(q, r) for r in self.ropes]
        return q

    def grab(self, s, hand, angle, g):
        """Shoulder, elbow and hand of an arm whose hand holds the weapon g px from the far hand; the elbow points down and back."""
        a, c = self.b['upper'], self.b['fore']; R = a + c - .2; ux, uy = down(angle, 1); dx, dy = hand[0] - s[0], hand[1] - s[1]
        near = -(dx * ux + dy * uy); off = hypot(dx + ux * near, dy + uy * near); w = sqrt(max(0, R * R - off * off)); g = max(near - w, min(near + w, g))
        x, y = dx + ux * g, dy + uy * g; d = max(1., min(R, hypot(x, y))); way = degrees(atan2(x, y))
        bend = degrees(acos(max(-1, min(1, (a * a + d * d - c * c) / (2 * a * d))))); e = down(way - bend, a, s); return [s, e, down(way, d, s)]

    def pin(self, q, r):
        if r['on'] == 'torso': return q['at'](*r['at'])
        c, row = r['at'] if q['view'] == 'front' else r.get('turn', (len(self.g['HEAD'][0]) - 1 - r['at'][0], r['at'][1])); return q['head_at'][0] + c, q['head_at'][1] + row


class Actor:
    """A character with its ropes in motion. frame(pose, ms) advances them and returns the image."""

    def __init__(self, parts, pose=None):
        self.look = L = Look(parts); q = L.solve(pose or {}); self.t = 0; self.pins = q['pins']; self.spine = (q['neck'], q['pelvis']); self.turned = False
        self.ropes = [Rope(at, r['aim'], r['links'], r['length'] / r['links'], stiff=r['stiff'], drag=r['drag'], kink=r['kink']) for at, r in zip(self.pins, L.ropes)]
        for _ in range(150): self.tick(self.pins, (0, 0), 0)

    def tick(self, pins, air, gust):
        self.t += 1; t = self.t
        for i, (o, r, at) in enumerate(zip(self.ropes, self.look.ropes, pins)):
            k = r['air']; w = gust * r['gust']; free = self.turned and r['on'] == 'head'; aim = (-r['aim'][0], r['aim'][1]) if free else r['aim']
            o.step(at, aim, (air[0] * k - r['back'] + w * sin(t / 12 + i * .8), r['sag'] + air[1] * min(1, k * 1.25) + w * .5 * sin(t / 9 + i)),
                   floor=GROUND - 3, wall=None if free else r['wall'], spine=None if free or r['drape'] is None else self.back(r['drape']))

    def back(self, d):
        """The spine moved d px towards the chest, square to the body (so a bent back carries the hair above it)."""
        (nx, ny), (px, py) = self.spine; T = self.look.b['torso']; fx, fy = (py - ny) / T * d, (nx - px) / T * d
        return (nx + fx, ny + fy), (px + fx, py + fy)

    def frame(self, pose, ms, air=(0, 0), gust=0, snap=2):
        """air: push on hair and cloth (negative x = the character moves forward); snap: ticks the pins take to arrive."""
        q = self.look.solve(pose); self.turned = q['view'] == 'back'; old, new = self.pins, q['pins']; was, now = self.spine, (q['neck'], q['pelvis'])
        lerp = lambda A, B, u: [(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u) for a, b in zip(A, B)]
        for k in range(ms // 10):
            u = min(1, (k + 1) / snap); self.spine = lerp(was, now, u); self.tick(lerp(old, new, u), air, gust)
        self.pins = new; self.q = q; return self.draw(q)

    def shift(self, dx):
        """Move the whole actor sideways without disturbing its hair and cloth."""
        for o in self.ropes: o.p[:, 0] += dx; o.q[:, 0] += dx
        self.pins = [(x + dx, y) for x, y in self.pins]; self.spine = tuple((x + dx, y) for x, y in self.spine)

    def draw(self, q):
        L, P = self.look, self.look.p; g = L.g; s = Sheet(SIZE, P.PALETTE); hx, hy = q['head_at']; turned = q['view'] == 'back'
        if q['hide']: return s.image()
        def part(f):
            if not L.edge: f(s); return
            t = Sheet(SIZE, P.PALETTE); f(t); t.clean(); t.edge(L.edge); s.lay(t)
        def ropes(layer):
            for soft, run in groupby([(o, r) for o, r in zip(self.ropes, L.ropes) if r['layer'] == layer], lambda x: x[1]['rows'] is None):
                run = list(run)
                if soft: part(lambda s: [s.lock(wavy(o.p, r['wave']), r['width'], r['tone'], **r.get('brush', {})) for o, r in run])
                else: [part(lambda s, o=o, r=r: s.skin(r['rows'], o.p, remap=r['remap'])) for o, r in run]
        def bands(s, on, at, m=None):
            for d in L.bands:
                if d['on'] == on: s.line(at(*d['a']), at(*d['b']), (m or {}).get(d['tone'], d['tone']))
        def leg(s, pts, m):
            (ax, ay), (tx, ty) = pts[2:4]; k = L.b['heel'] / L.b['foot']
            s.skin(g['FOOT'], [(ax - (tx - ax) * k, ay - (ty - ay) * k), pts[3]], remap=m, bend=False); s.skin(g['LEG'], pts[:3], remap=m); (kx, ky), (x, y) = pts[1:3]; n = L.b['shin']; ux, uy = (x - kx) / n, (y - ky) / n
            bands(s, 'leg', lambda d, f: (kx + ux * d + uy * f, ky + uy * d - ux * f), m)
        def torso(s): s.skin(g['TORSO_BACK' if turned else 'TORSO'], [q['neck'], q['pelvis']], bend=False); bands(s, 'back' if turned else 'torso', q['at'])
        over = getattr(P, 'CROWN_OVER', False); cx, cy = (0, 0) if over else q['crown']          # what is tied to the hair does not float
        def crown(): s.stamp(g['CROWN'], hx + P.CROWN_AT[0] + cx, hy + P.CROWN_AT[1] + cy)
        if g['CROWN'] and (turned or not over): crown()
        if not turned: ropes('back')
        def weapon():
            if q['weapon']: part(lambda s: s.skin(g[q['weapon']], q['blade_pts'], bend=False))
        if not q['over']: weapon()
        part(lambda s: s.skin(g['ARM'], q['far_arm_pts'], remap=P.FAR))
        part(lambda s: leg(s, q['far'], P.FAR_LEG)); ropes('mid'); part(lambda s: leg(s, q['near'], None)); part(torso); ropes('neck')
        s.stamp(g['HEAD_BACK'] if turned else g['HEAD_SHUT'] if q['eye'] == 'shut' and g['HEAD_SHUT'] else g.get('HEAD_' + q['look'].upper()) or g['HEAD'], hx, hy)
        if g['CROWN'] and over and not turned: crown()
        if turned: part(lambda s: s.skin(g['ARM'], q['near_arm_pts'])); ropes('back'); ropes('front')         # seen from behind, the long hair hangs over everything
        else:
            ropes('front')
            if q['over']:                                                    # the pole crosses the body; the far hand closes over it
                weapon(); (ex, ey), (x, y) = q['far_arm_pts'][1:]; k = 4 / L.b['fore']; part(lambda s: s.skin(g['ARM'][-4:], [(x + (ex - x) * k, y + (ey - y) * k), (x, y)], remap=P.FAR, bend=False))
            part(lambda s: s.skin(g['ARM'], q['near_arm_pts']))
        s.clean(); s.a[GROUND:] = 0
        if q['flash']: s.a[s.a > 0] = s.keys.index(q['flash']) + 1
        return s.image()
