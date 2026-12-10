"""Idle loop built from the studio layers (edited.studio.json is the source of truth, not build.py).
Nothing is redrawn: every frame is the same layers, moved or row-shifted, then composited with the same ring-outline rule."""
import json, math
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
DOC = json.loads((HERE / 'edited.studio.json').read_text(encoding='utf-8'))
N = DOC['size']; rgb = lambda h: tuple(bytes.fromhex(h[1:]))
HEAD = {'뒷머리', '얼굴', '눈', '볼터치', '입', '정수리', '앞머리 짧은 가닥', '앞머리 가운데 가닥', '앞머리 긴 가닥', '옆머리 가닥 (눈 옆)', '리본', '눈썹', '토끼 귀', '머리띠'}
UPPER = {'어깨·가슴 피부', '레오타드', '팔 (왼)', '장갑 (왼)', '팔 (오)', '장갑 (오)', '칼라·나비넥타이'}
LOCKS = {'옆머리 (왼)', '옆머리 (오)'}


def pixels(L):
    return {(int(k.split(',')[0]) + L.get('dx', 0), int(k.split(',')[1]) + L.get('dy', 0)): c for k, c in L['px'].items()}


def remap(px, fx=lambda y: 0, fy=lambda y: 0):
    """Inverse mapping, so stretched rows repeat instead of leaving holes: dest (x, y) takes source (x - fx(y), y - fy(y))."""
    if not px: return {}
    xs = [p[0] for p in px]; ys = [p[1] for p in px]; out = {}
    for y in range(min(ys) - 3, max(ys) + 4):
        sx, sy = round(fx(y)), round(fy(y))
        for x in range(min(xs) - 3, max(xs) + 4):
            c = px.get((x - sx, y - sy))
            if c: out[(x, y)] = c
    return out


def composite(layers):
    out = {}
    for L, px in layers:
        if L.get('hidden'): continue
        if L['ink']:
            ring = {(x + a, y + b) for (x, y) in px for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))} - set(px)
            soft = L.get('soft') or {}
            for p in ring:
                if 0 <= p[0] < N and 0 <= p[1] < N: out[p] = soft.get(out.get(p), L['ink'])
        out.update(px)
    im = Image.new('RGBA', (N, N)); p = im.load()
    for (x, y), c in out.items():
        if 0 <= x < N and 0 <= y < N: p[x, y] = rgb(c) + (255,)
    return im


def frame(body=0, head=0, sway=0, halo=0, ear=0, blink=False):
    ease = lambda t: max(0.0, min(1.0, t))
    layers = []
    for L in DOC['layers']:
        px = pixels(L); n = L['name']
        if n == '헤일로': px = remap(px, fy=lambda y: head + halo)
        elif n == '토끼 귀': px = remap(px, fx=lambda y: ear * ease((38 - y) / 16), fy=lambda y: head)       # tips lean, roots stay on the band
        elif n in LOCKS:                                                                                     # root follows the head, the ends stay on the floor
            side = -1 if '왼' in n else 1
            px = remap(px, fx=lambda y: side * sway * math.sin(math.pi * ease((y - 54) / 44)), fy=lambda y: head * (1 - ease((y - 62) / 24)))
        elif n == '눈' and blink:
            ys = [p[1] for p in px]; xs = [p[0] for p in px]; lash = DOC['palette']['l']
            px = {(x, max(ys) - 1): lash for x in range(min(xs), max(xs) + 1)}
        elif n in HEAD: px = remap(px, fy=lambda y: head)
        elif n in UPPER: px = remap(px, fy=lambda y: body)
        layers.append((L, px))
    return composite(layers)


#          breathe in ......... out ........   second breath, with the blink and an ear flick
IDLE = [dict(), dict(body=1), dict(body=1, head=1, sway=1, halo=-1), dict(body=1, head=1, sway=1, halo=-1), dict(head=1, sway=1, halo=-1), dict(sway=0),
        dict(), dict(body=1), dict(body=1, head=1, sway=1, halo=-1, ear=1), dict(body=1, head=1, sway=1, halo=-1, blink=True), dict(head=1, sway=1, halo=-1), dict(ear=-1)]

if __name__ == '__main__':
    out = HERE / 'out'; frames = [frame(**f) for f in IDLE]; BOX = (32, 10, 100, 106); BG = rgb(DOC['bg'])
    frames[0].save(out / 'edited.png')
    sheet = Image.new('RGBA', (N * len(frames), N)); [sheet.paste(f, (i * N, 0)) for i, f in enumerate(frames)]; sheet.save(out / 'idle-sheet.png')
    def flat(f, z):
        b = Image.new('RGB', f.size, BG); b.paste(f, (0, 0), f); c = b.crop(BOX); return c.resize((c.width * z, c.height * z), Image.NEAREST)
    big = [flat(f, 6) for f in frames]; big[0].save(out / 'idle.gif', save_all=True, append_images=big[1:], duration=150, loop=0)
    strip = Image.new('RGB', (sum(b.width // 2 for b in big), big[0].height // 2), 'white')
    for i, f in enumerate(frames): strip.paste(flat(f, 3), (i * big[0].width // 2, 0))
    strip.save(out / 'idle-strip.png')
    import itertools
    for i, (a, b) in enumerate(zip(frames, frames[1:] + frames[:1])):
        print(i, '->', (i + 1) % len(frames), 'changed px', sum(1 for p, q in zip(a.getdata(), b.getdata()) if p != q))
