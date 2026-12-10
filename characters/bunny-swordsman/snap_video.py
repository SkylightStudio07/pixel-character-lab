"""Turn the MiniMax reference video frames back into pixel-grid underlays at the sprite's own scale.
usage: python snap_video.py <folder>       (reads sprites/swordsman-<folder>-attack/f12/*.png, 12 fps frames of attack.mp4)
The input image put the still sprite at 7x with its bbox at a known place, so cell (gx, gy) of the video maps to sprite pixel
(bbox.x0 + gx, bbox.y0 + gy). Each cell takes the majority colour of its inner samples, snapped to the still sprite's palette;
cells close to the flat grey background are empty. Writes characters/bunny-swordsman/<folder>/underlay/NN.png on a 160x128
canvas (sprite x + 16), plus underlay-strip.png, and prints how well frame 00 matches the still sprite."""
import sys
from collections import Counter
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
m = sys.argv[1]; Z = 7; PAD = 16; W, H = 160, 128
still = Image.open(HERE / m / 'out/standing_still.png').convert('RGBA'); bb = still.getbbox()
pal = [c for c, _ in Counter(p[:3] for p in still.getdata() if p[3]).most_common()]
def near(c): return min(pal, key=lambda p: 2 * (p[0] - c[0]) ** 2 + 4 * (p[1] - c[1]) ** 2 + (p[2] - c[2]) ** 2)
BGC = (216, 216, 216)
def fg_bbox(path):
    im = Image.open(path).convert('RGB'); px = im.load(); xs = []; ys = []
    for y in range(0, im.height, 1):
        for x in range(0, im.width, 1):
            if sum(abs(a - b) for a, b in zip(px[x, y], BGC)) > 60: xs.append(x); ys.append(y)
    return min(xs), min(ys), max(xs) + 1, max(ys) + 1
# the video pipeline pads and rescales the input, so measure the mapping: the first video frame shows the still pose
vb = fg_bbox(sorted((ROOT / f'sprites/swordsman-{m}-attack/f12').glob('*.png'))[0])
Z = ((vb[2] - vb[0]) / (bb[2] - bb[0]) + (vb[3] - vb[1]) / (bb[3] - bb[1])) / 2; ox, oy = vb[0], vb[1]
print(f'video scale {Z:.2f} px per sprite pixel, origin {ox},{oy}')
src = sorted((ROOT / f'sprites/swordsman-{m}-attack/f12').glob('*.png')); out_dir = HERE / m / 'underlay'; out_dir.mkdir(exist_ok=True)
frames = []
for n, f in enumerate(src):
    im = Image.open(f).convert('RGB'); px = im.load(); g = Image.new('RGBA', (W, H)); gp = g.load()
    for sy in range(H):
        for sx in range(-PAD, W - PAD):
            X0, Y0 = ox + (sx - bb[0]) * Z, oy + (sy - bb[1]) * Z
            if X0 < 0 or Y0 < 0 or X0 + Z > 768 or Y0 + Z > 768: continue
            samples = [px[int(X0 + dx * Z), int(Y0 + dy * Z)] for dx in (0.3, 0.5, 0.7) for dy in (0.3, 0.5, 0.7)]
            fg = [s for s in samples if sum(abs(a - b) for a, b in zip(s, BGC)) > 36]
            if len(fg) >= 5: gp[sx + PAD, sy] = Counter(near(s) for s in fg).most_common(1)[0][0] + (255,)
    g.save(out_dir / f'{n:02d}.png'); frames.append(g)
ref = Image.new('RGBA', (W, H)); ref.paste(still, (PAD, 0))
a = {i for i, p in enumerate(ref.getdata()) if p[3]}; b = {i for i, p in enumerate(frames[0].getdata()) if p[3]}
same = sum(1 for i in a & b if ref.getdata()[i] == frames[0].getdata()[i])
print(f'{len(frames)} frames | frame 00 vs still: silhouette IoU {len(a & b) / len(a | b):.2f}, same colour on {same}/{len(a)} still pixels')
BG = (146, 160, 211); s = Image.new('RGB', (len(frames) * (W * 2 + 4), H * 2), 'white')
for i, g in enumerate(frames):
    bgi = Image.new('RGB', g.size, BG); bgi.paste(g, (0, 0), g); s.paste(bgi.resize((W * 2, H * 2), Image.NEAREST), (i * (W * 2 + 4), 0))
s.save(HERE / m / 'underlay-strip.png')
