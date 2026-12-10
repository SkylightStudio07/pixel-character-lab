"""Lay a PixelFX effect sheet over a character's attack frames.
usage: python fx_compose.py <folder> <hit_frame> [--dx N] [--dy N] [--flip] [--fx melee/sword-slash] [--lead N]
The effect's first visible stroke (sheet frame `lead`, default 2 = t 0.07 s) is aligned with the character's hit frame; character
frames play at 12 fps, so each later character frame advances the effect by 30/12 = 2.5 sheet frames. The effect's pivot (the
stock actor's feet) is placed at the character's feet + (dx, dy). The hit frame is held for the effect's freeze time (hit-stop).
Writes <folder>/out/attack-fx/NN.png (canvas widened to 192x128), attack-fx.gif and attack-fx-strip.png."""
import argparse, json
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent; FXROOT = HERE.parents[2] / 'vendor/pixelfx/records'
a = argparse.ArgumentParser(); a.add_argument('folder'); a.add_argument('hit', type=int); a.add_argument('--dx', type=int, default=0); a.add_argument('--dy', type=int, default=0)
a.add_argument('--flip', action='store_true'); a.add_argument('--fx', default='melee/sword-slash'); a.add_argument('--lead', type=int, default=2); o = a.parse_args()
d = HERE / o.folder; name = o.fx.split('/')[-1]
sheet = Image.open(FXROOT / o.fx / f'{name}.png').convert('RGBA'); meta = json.load(open(FXROOT / o.fx / f'{name}.json'))['meta']['pixelfx']
fw, fh = meta['frameSize']; cols = meta['columns']; px, py = meta['pivot']; nfx = meta['frames']; freeze = meta['act']['hits'][0]['freeze']
fx_frame = lambda k: sheet.crop(((k % cols) * fw, (k // cols) * fh, (k % cols + 1) * fw, (k // cols + 1) * fh))
frames = [Image.open(f).convert('RGBA') for f in sorted((d / 'out/attack').glob('*.png'))]
W, H, OX = 192, 128, 32
feet = None
for f in frames[:1]:
    bb = f.getbbox(); feet = ((bb[0] + bb[2]) // 2, bb[3])
out = []; durs = []
for i, f in enumerate(frames):
    c = Image.new('RGBA', (W, H)); c.alpha_composite(f, (OX, 0))
    k = round(o.lead + (i - o.hit) * 2.5)
    if i >= o.hit and k < nfx:
        e = fx_frame(k)
        if o.flip: e = e.transpose(Image.FLIP_LEFT_RIGHT); ex = OX + feet[0] - (fw - px) + o.dx
        else: ex = OX + feet[0] - px + o.dx
        c.alpha_composite(e, (ex, feet[1] - py + o.dy)) if 0 <= ex and ex + fw <= W else c.paste(Image.alpha_composite(c.crop((ex, feet[1] - py + o.dy, ex + fw, feet[1] - py + o.dy + fh)), e), (ex, feet[1] - py + o.dy))
    out.append(c); durs.append(83 + (round(freeze * 1000) if i == o.hit else 0))
dd = d / 'out/attack-fx'; dd.mkdir(exist_ok=True)
for i, c in enumerate(out): c.save(dd / f'{i:02d}.png')
BG = (146, 160, 211); flat = []
for c in out:
    b = Image.new('RGB', c.size, BG); b.paste(c, (0, 0), c); flat.append(b)
big = [b.resize((W * 4, H * 4), Image.NEAREST) for b in flat]; big[0].save(d / 'out/attack-fx.gif', save_all=True, append_images=big[1:], duration=durs, loop=0)
s = Image.new('RGB', (len(flat) * (W * 2 + 4), H * 2 + 16), 'white'); dr = ImageDraw.Draw(s)
for i, b in enumerate(flat): s.paste(b.resize((W * 2, H * 2), Image.NEAREST), (i * (W * 2 + 4), 16)); dr.text((i * (W * 2 + 4) + 2, 2), f'{i}' + (' hit' if i == o.hit else ''), fill='black')
s.save(d / 'out/attack-fx-strip.png'); print('wrote', d / 'out/attack-fx.gif', 'feet', feet, 'frames', len(out))
