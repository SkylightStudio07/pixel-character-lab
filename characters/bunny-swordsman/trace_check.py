"""usage: python trace_check.py <folder>
Compares <folder>/out/attack/NN.png (your rig frames, 128x128) with the video underlays listed in <folder>/underlay/SELECT.txt
(attack frame k should match underlay SELECT[k]; underlays are 160x128 with the sprite shifted 16 px right).
Prints per-frame silhouette IoU and writes <folder>/out/trace-check.png: for each frame, underlay | yours | onion
(underlay faded, your black outline pixels on top in red)."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent; d = HERE / sys.argv[1]; PAD = 16; BG = (146, 160, 211)
sel = [int(x) for x in (d / 'underlay/SELECT.txt').read_text().split()]
rows = []; ious = []
for k, u in enumerate(sel):
    und = Image.open(d / f'underlay/{u:02d}.png').convert('RGBA')
    fp = d / f'out/attack/{k:02d}.png'
    mine = Image.new('RGBA', und.size)
    if fp.exists(): mine.paste(Image.open(fp).convert('RGBA'), (PAD, 0))
    a = {i for i, p in enumerate(und.getdata()) if p[3]}; b = {i for i, p in enumerate(mine.getdata()) if p[3]}
    ious.append(round(len(a & b) / max(1, len(a | b)), 2))
    def flat(im):
        f = Image.new('RGB', im.size, BG); f.paste(im, (0, 0), im); return f
    onion = flat(und); onion = Image.blend(onion, Image.new('RGB', onion.size, (255, 255, 255)), 0.55); op = onion.load()
    for i, p in enumerate(mine.getdata()):
        if p[3] and p[:3] == (0, 0, 0): op[i % und.width, i // und.width] = (220, 30, 30)
    rows.append([flat(und), flat(mine), onion])
Z = 3; w, h = 160 * Z, 128 * Z
s = Image.new('RGB', (3 * (w + 4), len(rows) * (h + 16)), 'white'); dr = ImageDraw.Draw(s)
for r, row in enumerate(rows):
    dr.text((2, r * (h + 16) + 2), f'attack {r:02d} <- underlay {sel[r]:02d}   IoU {ious[r]}', fill='black')
    for c, im in enumerate(row): s.paste(im.resize((w, h), Image.NEAREST), (c * (w + 4), r * (h + 16) + 14))
s.save(d / 'out/trace-check.png'); print('IoU per frame:', ious, '| mean', round(sum(ious) / len(ious), 2))
