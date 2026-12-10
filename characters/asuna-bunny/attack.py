"""Shooting attack built on the studio layers. Unlike the idle loop this needs new drawing: the two arm layers and
gloves are swapped for an aiming pose, and a rifle and muzzle flash are added. Everything else is the idle rig (animate.py)."""
import sys
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[0] / 'asuna/claude'))
import animate as A, dot
dot.SIZE = A.N
P = dict(A.DOC['palette'], D='#3a3e4a', M='#737b8c', y='#ffab3d', Y='#ffe98a')
SOFT_SKIN = {P['s']: P['d'], P['d']: P['d']}


def poly(colour, path): return {p: P[colour] for p in dot.fill_mask(path)}


def glyph(x, y, rows):
    return {(x + i, y + j): P[ch] for j, row in enumerate(rows) for i, ch in enumerate(row) if ch != '.'}


def layer(name, px, ink=True, soft=None): return (dict(name=name, ink=P['k'] if ink else None, soft=soft), px)


GUN = ['......MMMM...............',
       'MMMMMMMMMMMMMMMMMM.......',
       'DDDDDDDDDDDDDDDDDDDDDDDDD',
       'DDDDDDDMDDDDDDDD.........',
       'DDD...DD..DD.............',
       '......DD..DD.............',
       '..........D..............']
FLASH = [['..y...', '.yYy..', 'yYwYyy', '.yYy..', '..y...'], ['Yy.', 'wYy', 'Yy.']]


def aim_layers(lift=0, flash=None):
    """lift: 0 = shouldered and level, 2 = still coming up from the hip."""
    gx, gy = 65, 60 + lift
    out = [layer('소총', glyph(gx, gy, GUN))]
    front = poly('s', [(73, 58), (76, 57.5), (80, 60.5 + lift), (80, 63 + lift), (77, 63 + lift), (74, 61)])                 # arm reaching to the handguard
    out += [layer('팔 (오) 조준', front), layer('장갑 (오) 조준', {**poly('w', [(78, 63 + lift), (82, 63 + lift), (82, 66 + lift), (78, 66 + lift)]), (81, 65 + lift): P['g']})]
    rear = poly('s', [(58, 58), (61, 59.5), (62, 64 + lift), (59, 65 + lift), (57.5, 62)])                                    # trigger arm folded across the body
    fore = poly('s', [(59, 63.5 + lift), (62, 62.6 + lift), (68, 63.8 + lift), (68, 66.6 + lift), (61, 66.6 + lift)])
    glove = poly('w', [(67, 63.6 + lift), (71, 63.6 + lift), (72, 65 + lift), (71, 67.4 + lift), (67, 67 + lift)])
    out += [layer('팔 (왼) 조준', {**rear, **fore}), layer('장갑 (왼) 조준', {**glove, (69, 66 + lift): P['g']})]
    if flash is not None:
        rows = FLASH[flash]; out.append(layer('총구 화염', glyph(gx + len(GUN[2]) + 1, gy + 2 - len(rows) // 2, rows), ink=False))
    return out


def shoulder_layers(flash=None):
    """Rifle at the shoulder, after the video reference (sprites/mannequin-attack): stock in the shoulder, rear elbow out behind,
    front arm stretched along the handguard."""
    gx, gy = 63, 55
    rear = {**poly('s', [(58, 58), (61, 58), (61, 61), (57, 63.5), (54.5, 62), (55, 60)]),                 # upper arm back to the elbow
            **poly('s', [(55, 60.5), (58, 60), (66, 60.2), (66, 62.6), (57, 63.4)])}                         # forearm in to the grip
    out = [layer('팔 (왼) 견착', rear), layer('소총', glyph(gx, gy, GUN)),
           layer('장갑 (왼) 견착', poly('w', [(65, 59.6), (69, 59.6), (70, 61), (69, 63), (65, 63)])),
           layer('팔 (오) 견착', poly('s', [(73, 58), (76, 57.6), (81, 58), (81, 60.4), (75, 61)])),
           layer('장갑 (오) 견착', {**poly('w', [(80, 57.4), (84, 57.4), (84, 61), (80, 61)]), (83, 60): P['g']})]
    if flash is not None:
        rows = FLASH[flash]; out.append(layer('총구 화염', glyph(gx + len(GUN[2]) + 1, gy + 2 - len(rows) // 2, rows), ink=False))
    return out


def braced_legs():
    """Feet apart, weight low: replaces the tights and shoes layers. The stance drops the upper body 2 px and leans it 1 px
    right, so the pelvis is drawn there: hips x 63..75 from y 70, crotch at (69.5, 77), right under the leotard's point.
    Both legs are mirror images about x = 69.5, so thighs are the same width and the legs leave the pelvis at the same height."""
    T = P['T']; left = [(62, 70), (69.5, 70), (69.5, 77), (64, 86), (60, 95), (56, 95), (58, 86), (60, 79), (60.5, 73)]
    right = [(139 - x, y) for x, y in left][::-1]
    legs = {p: (T if p[1] >= 86 else c) for p, c in {**poly('t', left), **poly('t', right)}.items()}
    shoes = {**poly('T', [(56, 95), (60, 95), (60, 100), (56, 100)]), **poly('w', [(53, 100), (60, 100), (60, 102), (53, 102)]),
             **poly('T', [(79, 95), (83, 95), (83, 100), (79, 100)]), **poly('w', [(79, 100), (87, 100), (87, 102), (79, 102)])}
    return legs, shoes


def frame(pose=None, lift=0, flash=None, recoil=0, lean=0, **kw):
    """pose: None = standing, 'aim' = rifle low at the hip, 'shoulder' = rifle up with braced legs.
    recoil / lean: upper body, head and gun shifted by that many px (head adds head_dx for a one-frame lag)."""
    head_dx = kw.pop('head_dx', 0) + lean; recoil += lean
    legs, shoes = braced_legs() if pose == 'shoulder' else (None, None)
    layers = []
    for L in A.DOC['layers']:
        px = A.pixels(L); n = L['name']; body, head = kw.get('body', 0), kw.get('head', 0)
        if n == '헤일로': px = A.remap(px, fx=lambda y: head_dx, fy=lambda y: head + kw.get('halo', 0))
        elif n == '토끼 귀': px = A.remap(px, fx=lambda y: head_dx + kw.get('ear', 0) * max(0, min(1, (38 - y) / 16)), fy=lambda y: head)
        elif n in A.LOCKS:
            side = -1 if '왼' in n else 1; e = lambda t: max(0.0, min(1.0, t)); sw = kw.get('sway', 0); push = kw.get('push', 0)   # push: both locks swing the same way
            px = A.remap(px, fx=lambda y: (side * sw + push) * A.math.sin(A.math.pi * e((y - 54) / 44)) + head_dx * (1 - e((y - 56) / 20)), fy=lambda y: head * (1 - e((y - 62) / 24)))
        elif n in A.HEAD: px = A.remap(px, fx=lambda y: head_dx, fy=lambda y: head)
        elif n in A.UPPER:
            if pose and (n.startswith('팔') or n.startswith('장갑')): continue
            px = A.remap(px, fx=lambda y: recoil, fy=lambda y: body)
        elif n == '타이츠' and legs: px = legs
        elif n == '발·힐' and shoes: px = shoes
        layers.append((L, px))
        if pose and n == '레오타드':
            extra = shoulder_layers(flash) if pose == 'shoulder' else aim_layers(lift, flash)
            for L2, p2 in extra: layers.append((L2, A.remap(p2, fx=lambda y: recoil, fy=lambda y: body)))
    return A.composite(layers)


S = dict(pose='shoulder', body=2, head=2, lean=1)                    # the firing stance: low, leaning into the rifle
ATTACK = [dict(),                                                    # stand
          dict(pose='aim', lift=2, body=1),                          # anticipation: dip, rifle coming up from the hip
          dict(S, push=1),                                           # step out and shoulder the rifle; hair trails
          dict(S, flash=0, recoil=-1, push=-1, ear=-1),              # shot 1
          dict(S, flash=1, recoil=-1, head_dx=-1, push=-1, ear=-2),
          dict(S, flash=0, recoil=-1, head_dx=-1, push=-2, ear=-1),  # shot 2
          dict(S, flash=1, head_dx=-1, push=-1, ear=-1),
          dict(S, push=1, ear=1),                                    # settle: hair and ears swing back through
          dict(pose='aim', lift=2, body=1, head=1)]                  # lower

POSE_MODULE = HERE / 'poses' / 'sol62.py'      # the firing stance in use: a joint-driven pose module (see poses/BRIEF2.md). None = the built-in one above.
if POSE_MODULE:
    import importlib.util, types, posekit
    _spec = importlib.util.spec_from_file_location(POSE_MODULE.stem, POSE_MODULE); _mod = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_mod)
    _kit = types.SimpleNamespace(poly=poly, glyph=glyph, layer=layer, P=P, GUN=GUN, FLASH=FLASH, **posekit.make(P, (S.get('lean', 0), S.get('body', 0))))
    shoulder_layers = lambda flash=None: _mod.shoulder_layers(_kit, flash)
    braced_legs = lambda: _mod.braced_legs(_kit)

if __name__ == '__main__':
    out = HERE / 'out'; frames = [frame(**f) for f in ATTACK]; N = A.N; BOX = (30, 10, 108, 106); BG = A.rgb(A.DOC['bg'])
    sheet = Image.new('RGBA', (N * len(frames), N)); [sheet.paste(f, (i * N, 0)) for i, f in enumerate(frames)]; sheet.save(out / 'attack-sheet.png')
    def flat(f, z):
        b = Image.new('RGB', f.size, BG); b.paste(f, (0, 0), f); c = b.crop(BOX); return c.resize((c.width * z, c.height * z), Image.NEAREST)
    big = [flat(f, 6) for f in frames]; big[0].save(out / 'attack.gif', save_all=True, append_images=big[1:], duration=[260, 110, 110, 70, 70, 70, 70, 120, 140], loop=0)
    w = big[0].width * 2 // 3; strip = Image.new('RGB', (w * 5 + 32, big[0].height * 2 // 3 * 2 + 8), 'white')
    for i, f in enumerate(frames): strip.paste(flat(f, 4), ((i % 5) * (w + 8), (i // 5) * (big[0].height * 2 // 3 + 8)))
    strip.save(out / 'attack-strip.png')
