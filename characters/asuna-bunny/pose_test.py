"""Render a pose module on the Asuna rig.   usage: python characters/asuna-bunny/pose_test.py characters/asuna-bunny/poses/<name>.py
The module defines two functions (kit gives poly, glyph, layer and the palette P):
    shoulder_layers(kit, flash=None) -> list of kit.layer(...)   arms, gloves, rifle (and the muzzle flash when flash is 0 or 1)
    braced_legs(kit) -> (legs_pixels, shoes_pixels)              dicts {(x, y): '#rrggbb'}
Writes out/pose-<name>.png: standing | pose | pose firing, at 7x, plus a 1x strip."""
import importlib.util, sys, types
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import attack as t

path = Path(sys.argv[1]).resolve(); spec = importlib.util.spec_from_file_location(path.stem, path); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
import posekit
kit = types.SimpleNamespace(poly=t.poly, glyph=t.glyph, layer=t.layer, P=t.P, GUN=t.GUN, FLASH=t.FLASH, **posekit.make(t.P, (t.S.get('lean', 0), t.S.get('body', 0))))
t.shoulder_layers = lambda flash=None: mod.shoulder_layers(kit, flash)
t.braced_legs = lambda: mod.braced_legs(kit)
frames = [t.frame(), t.frame(**t.S), t.frame(**dict(t.S, flash=0, recoil=-1))]
BOX = (34, 10, 106, 106); Z = 7; bg = t.A.rgb(t.A.DOC['bg']); w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]
sheet = Image.new('RGB', (3 * (w * Z + 8) + w, h * Z), 'white')
for i, f in enumerate(frames):
    b = Image.new('RGB', f.size, bg); b.paste(f, (0, 0), f); c = b.crop(BOX)
    sheet.paste(c.resize((w * Z, h * Z), Image.NEAREST), (i * (w * Z + 8), 0)); sheet.paste(c, (3 * (w * Z + 8), i * (h + 4)))
out = HERE / 'out' / f'pose-{path.stem}.png'; sheet.save(out)
cols = {p[:3] for f in frames for p in f.getdata() if p[3]}; base = {t.A.rgb(v) for v in t.P.values()}
print('wrote', out, '| colours used', len(cols), '| colours outside the palette', len(cols - base))
