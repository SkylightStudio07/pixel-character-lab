"""usage: python characters/bunny-swordsman/anim_preview.py <sol|astra>
Runs <dir>/anim.py, which must write PNG frames to <dir>/out/idle/NN.png and <dir>/out/attack/NN.png (128x128, transparent).
Writes <dir>/out/anim-strip.png (every frame at 3x, idle row then attack row, numbered) and <dir>/out/idle.gif, attack.gif (5x),
and prints per-frame colour counts, how many colours are not in the standing sprite, and pixels changed between frames."""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent; d = HERE / sys.argv[1]
r = subprocess.run([sys.executable, str(d / 'anim.py')], cwd=d, capture_output=True, text=True)
if r.returncode: print(r.stdout, r.stderr); sys.exit(1)
BG = (146, 160, 211); base = {p[:3] for p in Image.open(d / 'out/standing.png').convert('RGBA').getdata() if p[3]}
rows = {}
for name in ('idle', 'attack'):
    fs = sorted((d / 'out' / name).glob('*.png')); rows[name] = [Image.open(f).convert('RGBA') for f in fs]
    if not fs: print('no frames in', d / 'out' / name); continue
    extra = set(); changed = []
    for i, f in enumerate(rows[name]):
        extra |= {p[:3] for p in f.getdata() if p[3]} - base
        if i: changed.append(sum(a != b for a, b in zip(rows[name][i - 1].getdata(), f.getdata())))
    print(f'{name}: {len(fs)} frames | colours not in the standing sprite: {len(extra)} | px changed per step: {changed}')
    flat = []
    for f in rows[name]:
        b = Image.new('RGB', f.size, BG); b.paste(f, (0, 0), f); flat.append(b.resize((640, 640), Image.NEAREST))
    flat[0].save(d / 'out' / f'{name}.gif', save_all=True, append_images=flat[1:], duration=120, loop=0)
n = max(len(v) for v in rows.values()) or 1
s = Image.new('RGB', (n * 384, 2 * 404), 'white'); dr = ImageDraw.Draw(s)
for j, name in enumerate(('idle', 'attack')):
    for i, f in enumerate(rows[name]):
        b = Image.new('RGB', f.size, BG); b.paste(f, (0, 0), f); s.paste(b.resize((384, 384), Image.NEAREST), (i * 384, j * 404 + 20)); dr.text((i * 384 + 4, j * 404 + 4), f'{name} {i}', fill='black')
s.save(d / 'out/anim-strip.png'); print('wrote', d / 'out/anim-strip.png')
