"""usage: python characters/knife-girl/preview.py <folder>
Runs <folder>/build.py, which must write <folder>/out/standing.png and <folder>/out/mannequin.png (128x128 RGBA each).
Writes <folder>/out/preview.png: style-b reference (bunny witch) | your character | your mannequin, 6x, plus both at 1x.
Prints colour count and bbox of each."""
import subprocess, sys
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[1]; d = HERE / sys.argv[1]
r = subprocess.run([sys.executable, str(d / 'build.py')], cwd=d, capture_output=True, text=True)
if r.returncode: print(r.stdout, r.stderr); sys.exit(1)
ref = Image.open(ROOT / 'refs/style-b/bunny-witch-native.png').convert('RGB'); bg = ref.getpixel((0, 0))
ims = [ref]
for name in ('standing', 'mannequin'):
    me = Image.open(d / f'out/{name}.png').convert('RGBA'); flat = Image.new('RGB', me.size, bg); flat.paste(me, (0, 0), me); ims.append(flat)
    px = [p[:3] for p in me.getdata() if p[3]]; bb = me.getbbox()
    print(name, '| colours', len(set(px)), '| bbox', bb, f'{bb[2] - bb[0]}x{bb[3] - bb[1]}' if bb else '')
BOX = (14, 8, 114, 108); Z = 6; w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]
s = Image.new('RGB', (3 * (w * Z + 8) + 2 * (w + 8), h * Z), 'white')
for i, im in enumerate(ims): s.paste(im.crop(BOX).resize((w * Z, h * Z), Image.NEAREST), (i * (w * Z + 8), 0))
for i, im in enumerate(ims[1:]): s.paste(im.crop(BOX), (3 * (w * Z + 8) + i * (w + 8), 8))
s.save(d / 'out/preview.png'); print('wrote', d / 'out/preview.png')
