"""Reference vs redrawn copy, plus a view with each part in its own colour and the ink layer alone."""
from pathlib import Path
from PIL import Image
import build
HERE = Path(__file__).resolve().parent
ref = Image.open(HERE.parents[1] / 'refs/style-b/bunny-witch-native.png').convert('RGB'); bg = ref.getpixel((0, 0))
mine = build.draw()
bad = sum(1 for y in range(104) for x in range(128)
          if ((ref.getpixel((x, y)) != bg) != (mine.getpixel((x, y))[3] > 0)) or (mine.getpixel((x, y))[3] and mine.getpixel((x, y))[:3] != ref.getpixel((x, y))))
print('pixels differing from the reference:', bad)
TINT = ['#e6194b', '#3cb44b', '#4363d8', '#f58231', '#911eb4', '#42d4f4', '#f032e6', '#bfef45', '#fabed4', '#469990', '#dcbeff', '#9a6324', '#800000', '#808000', '#000075']
BOX = (30, 14, 96, 108); Z = 6


def flat(img): b = Image.new('RGB', img.size, bg); b.paste(img, (0, 0), img); return b


def layer(only=None, tint=False):
    img = Image.new('RGBA', (128, 128)); p = img.load()
    for n, (name, x0, y0, grid) in enumerate(build.PARTS):
        if only and name not in only: continue
        for j, row in enumerate(grid.strip('\n').splitlines()):
            for i, ch in enumerate(row):
                if ch == '.': continue
                h = TINT[n % len(TINT)] if tint and name != 'ink' else build.PAL[ch]
                p[x0 + i, y0 + j] = tuple(int(h[k:k + 2], 16) for k in (1, 3, 5)) + (255,)
    return img


views = [ref, flat(mine), flat(layer(tint=True)), flat(layer(only={'ink'})), flat(layer(only={n for n, *_ in build.PARTS} - {'ink'}))]
sheet = Image.new('RGB', ((BOX[2] - BOX[0]) * Z * len(views) + 8 * (len(views) - 1), (BOX[3] - BOX[1]) * Z), 'white')
for n, v in enumerate(views):
    c = v.crop(BOX); sheet.paste(c.resize((c.width * Z, c.height * Z), Image.NEAREST), (n * ((BOX[2] - BOX[0]) * Z + 8), 0))
sheet.save(HERE / 'out/preview.png')
