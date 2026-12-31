"""Pictures for the README: docs/lineup.gif (the characters at the same scale), docs/how.png (grids -> bones -> sprite) and
docs/film-*.gif (the demo films at exactly twice their real size, so that they stay sharp on the page)."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent
sys.path[:0] = [str(ROOT / 'gen'), str(ROOT / 'characters/umbrella-courier-small')]
import parts
from moves import MOVES
from px_actor import Actor
from px_rig import rgb, rows_of

BG, FLOOR, LINE, INK, DESK = '#1c2752', '#25325f', '#8798d2', '#c9d3f2', '#161d40'


def lineup(size=(160, 66), ground=57, zoom=8):
    """Both couriers from their PNG drawings; the captain from docs/captain/idle.gif, four times its real size on one flat colour. All idles have 16 drawings of 80 ms."""
    out = []; captain = Image.open(HERE / 'captain/idle.gif')
    for k in range(16):
        o = Image.new('RGBA', size, BG); d = ImageDraw.Draw(o); d.rectangle([0, ground, *size], fill=FLOOR); d.line([0, ground, size[0], ground], fill=LINE)
        for name, x in (('umbrella-courier', 38), ('umbrella-courier-small', 86)): im = Image.open(ROOT / f'characters/{name}/out/idle/{k:02}.png').convert('RGBA').crop((146 - 36, 156 - ground, 146 + 36, 156)); o.alpha_composite(im, (x - 36, 0))
        captain.seek(k); im = captain.convert('RGB').resize((captain.width // 4, captain.height // 4), Image.NEAREST).convert('RGBA'); back = im.getpixel((0, 0)); im.putdata([(0, 0, 0, 0) if q == back else q for q in im.getdata()])
        o.alpha_composite(im, (110, ground - im.getbbox()[3]))
        out.append(o.convert('RGB').resize((size[0] * zoom, size[1] * zoom), Image.NEAREST))
    out[0].save(HERE / 'lineup.gif', save_all=True, append_images=out[1:], duration=80, loop=0, disposal=1)


def how(z=7, panel=(66, 54)):
    """The grids as they are typed, the pose with its bones and hair ropes, and the drawing that comes out."""
    m = MOVES(parts); a = Actor(parts); body = None
    for f in range(25): pose, k = m.run_step(f); body = a.frame(pose, 60, air=k['air'])
    q = a.q; box = (106, 156 - 46, 106 + panel[0], 156 + panel[1] - 46); pal = {c: rgb(v) for c, v in parts.PALETTE.items()}
    left = 86; W, H = left + 2 * panel[0], panel[1]; o = Image.new('RGBA', (W * z, H * z), BG); d = ImageDraw.Draw(o)
    d.rectangle([left * z, 46 * z, W * z, H * z], fill=FLOOR); d.line([left * z, 46 * z, W * z, 46 * z], fill=LINE, width=z); d.rectangle([0, 0, left * z, H * z], fill=DESK)
    def grid(name, x, y):
        for j, row in enumerate(rows_of(getattr(parts, name))):
            for i, c in enumerate(row):
                if c in pal: d.rectangle([(x + i) * z, (y + j) * z, (x + i + 1) * z - 2, (y + j + 1) * z - 2], fill=pal[c])
        d.text((x * z, (y - 2) * z - 5), name, fill=INK, font_size=12)
    for name, x, y in (('HEAD', 4, 6), ('BOW', 5, 28), ('TORSO', 26, 6), ('SKIRT', 25, 28), ('ARM', 41, 6), ('LEG', 52, 6), ('FOOT', 41, 28), ('WEAPON', 64, 6), ('OPEN', 53, 28)): grid(name, x, y)
    crop = body.crop(box).resize((panel[0] * z, panel[1] * z), Image.NEAREST); dim = crop.copy(); dim.putalpha(crop.getchannel('A').point(lambda v: v * 70 // 255))
    o.alpha_composite(dim, (left * z, 0)); o.alpha_composite(crop, ((left + panel[0]) * z, 0)); d = ImageDraw.Draw(o)
    at = lambda p: ((p[0] - box[0] + left + .5) * z, (p[1] - box[1] + .5) * z)
    def chain(pts, colour, r=5):
        pts = [at(p) for p in pts]; d.line(pts, fill=colour, width=4)
        for x, y in pts: d.ellipse([x - r, y - r, x + r, y + r], fill=colour)
    for r in a.ropes: chain(r.p, pal['b'], 4)
    chain(q['far'], pal['v']); chain(q['far_arm_pts'], pal['v']); chain(q['blade_pts'], pal['g']); chain([q['neck'], q['pelvis']], pal['W']); chain(q['near'], pal['W']); chain(q['near_arm_pts'], pal['W'])
    o.convert('RGB').save(HERE / 'how.png'); print(o.size)


def films(names=(('umbrella-courier-small', 'skills'), ('umbrella-courier-small', 'scene'), ('umbrella-courier', 'skills'), ('umbrella-courier', 'scene'))):
    for name, film in names:
        g = Image.open(ROOT / f'characters/{name}/out/{film}.gif'); out, ms = [], []
        for k in range(g.n_frames): g.seek(k); out.append(g.convert('RGB').resize((320, 180), Image.NEAREST).resize((640, 360), Image.NEAREST)); ms.append(g.info['duration'])
        out[0].save(HERE / f'film-{name}-{film}.gif', save_all=True, append_images=out[1:], duration=ms, loop=0, disposal=1)


if __name__ == '__main__': lineup(); how(); films()
