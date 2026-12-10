"""usage: python gen/clean_check.py <yours.png> <underlay.png> <out.png>
Prints silhouette IoU with the underlay, colour count, and 'orphans' (opaque pixels whose 4 neighbours all have other colours,
the speckle a clean sprite should not have). Writes <out.png>: underlay | yours | orphans in red, 4x, on blue-grey."""
import sys
from PIL import Image
a, u, out = Image.open(sys.argv[1]).convert('RGBA'), Image.open(sys.argv[2]).convert('RGBA'), sys.argv[3]
ap, up = a.load(), u.load(); W, H = a.size
A = {(x, y) for x in range(W) for y in range(H) if ap[x, y][3]}; U = {(x, y) for x in range(W) for y in range(H) if up[x, y][3]}
orph = [(x, y) for x, y in A if all(not (0 <= x + dx < W and 0 <= y + dy < H) or ap[x + dx, y + dy] != ap[x, y]
                                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
print(f'IoU {len(A & U) / len(A | U):.2f} | colours {len({ap[p] for p in A})} | orphans {len(orph)} (underlay: '
      f'{sum(1 for x, y in U if all(not (0 <= x + dx < W and 0 <= y + dy < H) or up[x + dx, y + dy] != up[x, y] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))))})')
BG = (146, 160, 211); s = Image.new('RGB', (W * 3 * 4 + 16, H * 4), 'white')
for i, im in enumerate((u, a)):
    b = Image.new('RGB', (W, H), BG); b.paste(im, (0, 0), im); s.paste(b.resize((W * 4, H * 4), Image.NEAREST), (i * (W * 4 + 8), 0))
b = Image.new('RGB', (W, H), BG); b.paste(a, (0, 0), a); bp = b.load()
for p in orph: bp[p] = (255, 0, 0)
s.paste(b.resize((W * 4, H * 4), Image.NEAREST), (2 * (W * 4 + 8), 0)); s.save(out)
