"""python discussion/compare_inari.py <tag> -> discussion/compare-inari-<tag>.png (claude, astra, neon on dark and light)."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
R = Path(__file__).resolve().parents[1]
items = [('claude', 'characters/asuna/claude/out3/standing.png'), ('astra', 'characters/asuna/astra/out_inari/standing.png'), ('neon', 'characters/asuna/neon/out/standing.png'), ('carbon', 'characters/asuna/carbon/out/standing.png')]
S = 6; out = Image.new('RGBA', (len(items) * 64 * S, 64 * S * 2 + 80), (26, 20, 32, 255)); d = ImageDraw.Draw(out)
for i, (n, p) in enumerate(items):
    im = Image.open(R / p).convert('RGBA')
    for k, bg in enumerate(((26, 20, 32, 255), (190, 224, 250, 255))):
        t = Image.new('RGBA', (64, 64), bg); t.alpha_composite(im); out.paste(t.resize((64 * S, 64 * S), Image.Resampling.NEAREST), (i * 64 * S, k * 64 * S))
    out.alpha_composite(im, (i * 64 * S + 40, 64 * S * 2 + 8)); d.text((i * 64 * S + 6, 4), n, fill=(255, 255, 255, 255))
p = R / f'discussion/compare-inari-{sys.argv[1]}.png'; out.save(p); print(p)
