"""Dot the reference as it is. Lines and fills are sampled separately:
  line  = a cell is ink when enough of its source pixels are dark (the line art survives the shrink)
  fill  = otherwise the cell takes the most common palette colour among its non-dark pixels (flat areas stay flat)
Usage: python trace.py <height> [line_share] [colours]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
H = int(sys.argv[1]) if len(sys.argv) > 1 else 128
SHARE = float(sys.argv[2]) if len(sys.argv) > 2 else 0.22
NCOL = int(sys.argv[3]) if len(sys.argv) > 3 else 20
src = Image.open(ROOT / 'refs/coat-girl/reference.png').convert('RGB')
W = round(src.width * H / src.height)
tmp = src.copy()
for seed in ((2, 2), (src.width - 3, 2), (2, src.height // 2), (src.width - 3, src.height // 2)):
    ImageDraw.floodfill(tmp, seed, (255, 0, 255), thresh=28)
a = np.asarray(src).astype(np.int32); bg = (np.asarray(tmp) == (255, 0, 255)).all(axis=2)
lum = (a * (0.3, 0.59, 0.11)).sum(axis=2)
sat = a.max(axis=2) - a.min(axis=2)
dark = (lum < 46) & ~bg                                      # true black: line cores and black fills
greyish = (((lum < 135) & (sat < 45)) | (lum < 46)) & ~bg    # black plus the neutral greys of anti-aliased line edges and the coat
# palette from the non-dark, non-background pixels only, so skin and hair get their own entries
light_px = a[~dark & ~bg].astype(np.uint8)
pimg = Image.fromarray(light_px.reshape(-1, 1, 3), 'RGB').quantize(colors=NCOL, method=Image.Quantize.MEDIANCUT, kmeans=6, dither=Image.Dither.NONE)
pal = np.array(pimg.getpalette()[:NCOL * 3]).reshape(-1, 3)
idx = np.zeros(a.shape[:2], np.int32); idx[~dark & ~bg] = np.asarray(pimg).reshape(-1)
INK = np.array([18, 16, 24])
out = np.zeros((H, W, 4), np.uint8)
ys = (np.arange(H + 1) * src.height / H).astype(int); xs = (np.arange(W + 1) * src.width / W).astype(int)
for y in range(H):
    for x in range(W):
        sl = (slice(ys[y], max(ys[y] + 1, ys[y + 1])), slice(xs[x], max(xs[x] + 1, xs[x + 1])))
        n = bg[sl].size
        if bg[sl].sum() > n * 0.5: continue
        keep = ~dark[sl] & ~bg[sl]
        n_light = (~greyish[sl] & ~bg[sl]).sum(); n_grey = greyish[sl].sum(); n_black = dark[sl].sum()
        if n_light >= n * 0.25:                               # a light area: a line crossing it wins the cell once it covers enough
            ink = n_grey >= n * SHARE
            pick = ~greyish[sl] & ~bg[sl]
        else:                                                 # a dark area (coat, trousers): only true black counts as line; the grey fill keeps its colour
            ink = n_black >= n * 0.45 or not keep.any()
            pick = keep
        if ink: out[y, x] = (*INK, 255)
        else: out[y, x] = (*pal[np.bincount(idx[sl][pick], minlength=NCOL).argmax()], 255)
# despeckle: a pixel none of whose 4 neighbours shares its colour takes the commonest neighbour colour (ink is left alone)
for _ in range(2):
    src_o = out.copy()
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            c = tuple(src_o[y, x])
            if not c[3] or c[:3] == tuple(INK): continue
            nb = [tuple(src_o[y + dy, x + dx]) for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0))]
            if c not in nb:
                cand = [n for n in nb if n[3] and n[:3] != tuple(INK)]
                if cand: out[y, x] = max(set(cand), key=cand.count)
if H == 160 and '--raw' not in sys.argv:
    # the face is authored by hand on top of the traced layout: positions come from the trace, shapes from reading the reference
    from PIL import ImageDraw as _D
    m = Image.new('L', (W, H), 0)
    _D.Draw(m).polygon([(44, 25), (53, 25), (54, 23), (64, 23), (65, 30), (62, 36), (58, 40), (53, 40), (47, 35), (44, 30)], fill=255)
    m = np.asarray(m) > 0
    inside = out[m][:, :3]
    cols, counts = np.unique(inside, axis=0, return_counts=True)
    skin = cols[[i for i in np.argsort(-counts) if cols[i][0] > 200 and cols[i][0] > cols[i][2]][0]]
    for y, x in zip(*np.nonzero(m)):
        c = out[y, x, :3]
        if tuple(c) == tuple(INK) or abs(int(c[0]) - int(c[2])) < 14 or int(c[2]) > int(c[0]) + 40: out[y, x, :3] = skin      # stray ink, greys, blue specks
    K = {'k': tuple(INK), 'd': (29, 58, 120), 'b': (75, 143, 232), 'a': (150, 200, 250), 'w': (255, 255, 255), 'p': (247, 176, 172), 'm': (150, 82, 80), 'o': (238, 190, 172)}
    def glyph(x0, y0, rows):
        for j, row in enumerate(rows.split()):
            for i, ch in enumerate(row):
                if ch != '.': out[y0 + j, x0 + i] = (*K[ch], 255)
    # half-lidded eyes: thick lid sagging onto the iris, lash flick at the outer corner, lower lid only hinted
    glyph(44, 25, 'k.kkkkk.  .kkkkkkk  kkwdbbk.  ..waab..  ...oo...'.replace('  ', ' '))
    glyph(55, 23, '.kkkkk.k  kkkkkkk.  .kbbdwkk  ..baaw..  ...oo...'.replace('  ', ' '))
    glyph(45, 31, 'pp'); glyph(61, 30, 'pp')
    glyph(54, 33, 'm.m.m  .m.m.'.replace('  ', ' '))                                      # the :3 mouth
    glyph(55, 30, 'o')
img = Image.fromarray(out, 'RGBA')
tag = f'{H}-{int(SHARE * 100)}-{NCOL}'
img.save(HERE / f'trace/trace-{tag}.png')
S = max(1, 768 // H); bgc = (176, 176, 180, 255)
tile = Image.new('RGBA', (W, H), bgc); tile.alpha_composite(img)
ref = src.convert('RGBA').resize((round(src.width * H * S / src.height), H * S))
pv = Image.new('RGBA', (W * S + ref.width + W + 20, H * S), bgc)
pv.paste(tile.resize((W * S, H * S), Image.Resampling.NEAREST), (0, 0)); pv.paste(ref, (W * S, 0)); pv.paste(tile, (W * S + ref.width + 10, 10))
pv.save(HERE / f'trace/preview-{tag}.png')
fy0, fy1, fx0, fx1 = int(H * 0.10), int(H * 0.30), int(W * 0.28), int(W * 0.72)
tile.crop((fx0, fy0, fx1, fy1)).resize(((fx1 - fx0) * 16, (fy1 - fy0) * 16), Image.Resampling.NEAREST).save(HERE / f'trace/face-{tag}.png')
print(W, H, len({tuple(p) for p in out.reshape(-1, 4) if p[3]}))
