"""Enlarge chosen drawings side by side, to judge them by eye.

  px_look.py <out.png> [-z 5] <item> ...
  item:  <folder>/<clip>:<drawings>     characters/umbrella-courier/idle:0     .../attack1:2-6     .../run:0,3
         <folder>/scene.gif:<drawings>  a film (also skills.gif), at the film's own size
Clips share one crop, so several characters stand on the same ground line at the same scale.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

BG = (70, 84, 122, 255)


def numbers(s):
    for part in s.split(','): a, _, b = part.partition('-'); yield from range(int(a), int(b or a) + 1)


def load(item):
    where, _, ks = item.rpartition(':'); folder, _, clip = where.replace('\\', '/').rpartition('/'); out = Path(folder) / 'out'
    for k in numbers(ks):
        if clip.endswith('.gif'): im = Image.open(out / clip); im.seek(k)
        else: im = Image.open(out / clip / f'{k:02d}.png')
        yield f'{Path(folder).name} {clip}:{k}', im.convert('RGBA')


if __name__ == '__main__':
    dst, *a = sys.argv[1:]; z = 5
    if a[0] == '-z': z = int(a[1]); a = a[2:]
    got = [d for item in a for d in load(item)]; film = any('.gif' in n for n, _ in got)
    if film: box = (0, 0, *got[0][1].size); z = max(1, z // 5)
    else: b = [im.getbbox() for _, im in got]; box = (max(0, min(q[0] for q in b) - 4), max(0, min(q[1] for q in b) - 6), max(q[2] for q in b) + 4, max(q[3] for q in b) + 3)
    w, h = (box[2] - box[0]) * z, (box[3] - box[1]) * z; cols = max(1, min(len(got), 2000 // w)); o = Image.new('RGBA', (cols * w, -(-len(got) // cols) * h), BG)
    for i, (n, im) in enumerate(got):
        at = (i % cols * w, i // cols * h); o.alpha_composite(im.crop(box).resize((w, h), Image.NEAREST), at); ImageDraw.Draw(o).text((at[0] + 4, at[1] + 2), n, fill='white')
    o.convert('RGB').save(dst); print(dst, o.size)
