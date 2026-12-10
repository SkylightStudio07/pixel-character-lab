"""usage: python characters/bunny-swordsman/preview.py <sol|astra>
Runs <dir>/build.py (which must write <dir>/out/standing.png, 128x128 RGBA) and writes <dir>/out/preview.png:
reference bunny-witch | your sprite, both at 6x, plus your sprite at 1x. Prints colour count and size."""
import subprocess, sys
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]
d = HERE / sys.argv[1]
r = subprocess.run([sys.executable, str(d / 'build.py')], cwd=d, capture_output=True, text=True)
if r.returncode: print(r.stdout, r.stderr); sys.exit(1)
ref = Image.open(ROOT / 'refs/style-b/bunny-witch-native.png').convert('RGB'); bg = ref.getpixel((0, 0))
me = Image.open(d / 'out/standing.png').convert('RGBA'); flat = Image.new('RGB', me.size, bg); flat.paste(me, (0, 0), me)
BOX = (24, 10, 104, 108); Z = 6; w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]
s = Image.new('RGB', (2 * w * Z + 8 + w + 8, h * Z), 'white')
for i, im in enumerate((ref, flat)): s.paste(im.crop(BOX).resize((w * Z, h * Z), Image.NEAREST), (i * (w * Z + 8), 0))
s.paste(flat.crop(BOX), (2 * (w * Z + 8), 8)); s.save(d / 'out/preview.png')
px = [p[:3] for p in me.getdata() if p[3]]; bb = me.getbbox()
print('wrote', d / 'out/preview.png', '| colours', len(set(px)), '| bbox', bb, f'{bb[2] - bb[0]}x{bb[3] - bb[1]}' if bb else '')
