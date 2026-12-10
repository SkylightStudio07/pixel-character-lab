"""usage: python smear_preview.py <folder> [light|heavy]
With a level, runs `smear.py <level>`, which must write out/attack-smear-<level>/NN.png; outputs get the same -<level> suffix.
Runs <folder>/smear.py (must write <folder>/out/attack-smear/NN.png, 160x128 RGBA, one per attack frame; empty frames may be
skipped), then composites: attack frame NN (128x128, placed 16 px right) with its smear in front. Writes
<folder>/out/attack-smear.gif (4x, 12 fps, the first smear frame held 0.14 s longer) and <folder>/out/attack-smear-strip.png.
Prints the colours the smear uses that are not in the standing sprite."""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent; d = HERE / sys.argv[1]; PAD = 16; BG = (146, 160, 211)
lv = sys.argv[2] if len(sys.argv) > 2 else ''; sx = f'-{lv}' if lv else ''
r = subprocess.run([sys.executable, str(d / 'smear.py')] + ([lv] if lv else []), cwd=d, capture_output=True, text=True)
if r.returncode: print(r.stdout, r.stderr); sys.exit(1)
base = {p[:3] for p in Image.open(d / 'out/standing.png').convert('RGBA').getdata() if p[3]}
frames = sorted((d / 'out/attack').glob('*.png')); out = []; extra = set(); first = None
for i, f in enumerate(frames):
    c = Image.new('RGBA', (160, 128)); c.alpha_composite(Image.open(f).convert('RGBA'), (PAD, 0))
    sp = d / f'out/attack-smear{sx}' / f.name
    if sp.exists():
        s = Image.open(sp).convert('RGBA'); c.alpha_composite(s); extra |= {p[:3] for p in s.getdata() if p[3]} - base
        if first is None and s.getbbox(): first = i
    b = Image.new('RGB', c.size, BG); b.paste(c, (0, 0), c); out.append(b)
durs = [83 + (140 if i == first else 0) for i in range(len(out))]
big = [o.resize((640, 512), Image.NEAREST) for o in out]; big[0].save(d / f'out/attack-smear{sx}.gif', save_all=True, append_images=big[1:], duration=durs, loop=0)
st = Image.new('RGB', (len(out) * 324, 272), 'white'); dr = ImageDraw.Draw(st)
for i, o in enumerate(out): st.paste(o.resize((320, 256), Image.NEAREST), (i * 324, 16)); dr.text((i * 324 + 2, 2), str(i), fill='black')
st.save(d / f'out/attack-smear{sx}-strip.png')
print('wrote', d / f'out/attack-smear{sx}.gif', '| smear colours not in the standing sprite:', sorted('#%02x%02x%02x' % c for c in extra))
