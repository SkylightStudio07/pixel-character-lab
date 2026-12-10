"""Side-by-side of every participant's current standing sprite and the reference. Usage: compare.py <tag>"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parent.parent; C = 64; S = 7; bg = (190, 226, 251, 255)
col = Image.open(ROOT / 'refs/ba-dot/collection-native.png').convert('RGBA')
items = [('claude', Image.open(ROOT / 'characters/asuna/claude/out2/standing.png'))]
for n in ('astra', 'neon'):
    p = ROOT / f'characters/asuna/{n}/out/standing.png'
    if p.exists(): items.append((n, Image.open(p)))
items.append(('reference', col.crop((346, 487, 410, 551))))
sheet = Image.new('RGBA', (C * S * len(items), C * S + C * 2 + 16), bg); d = ImageDraw.Draw(sheet)
for i, (name, im) in enumerate(items):
    t = Image.new('RGBA', (C, C), bg); t.alpha_composite(im.convert('RGBA'))
    sheet.alpha_composite(t.resize((C * S, C * S), Image.Resampling.NEAREST), (i * C * S, 16))
    sheet.alpha_composite(t.resize((C * 2, C * 2), Image.Resampling.NEAREST), (i * C * S + C, C * S + 16))
    sheet.alpha_composite(t, (i * C * S + C * 4, C * S + 48))
    d.text((i * C * S + 6, 2), name, fill=(20, 40, 70))
out = ROOT / 'discussion' / f'compare-{sys.argv[1]}.png'; sheet.convert('RGB').save(out); print(out)
