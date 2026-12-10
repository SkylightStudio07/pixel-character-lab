"""Knife girl at INARI scale (see DESIGN.md). Writes out/idle.png (64x64) and out/compare.png next to the INARI study."""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent; OUT = HERE / 'out'; OUT.mkdir(exist_ok=True)
ROOT = HERE.parents[2]
C = dict(H='#efe6da', h='#cfc2ae', m='#9a8d7a', o='#bdb6a8', s='#f6e6de', d='#d8bcb0', g='#4fa060',
         v='#4a5466', V='#2b323f', k='#161a22', c='#6f7a73', C='#4b5550', B='#2a282b', S='#d6dde4', M='#7d8896')
S = 64
im = Image.new('RGBA', (S, S)); dr = ImageDraw.Draw(im)
def P(col, pts): dr.polygon(pts, fill=C[col])
def L(col, pts, w=1): dr.line(pts, fill=C[col], width=w)
def px(col, *pts):
    for p in pts: dr.point(p, fill=C[col])

# halo: tilted thin ring behind the head
dr.ellipse((19, 4, 33, 9), outline=C['o']); px('m', (31, 8), (30, 9))
# back hair: long mass streaming back-right, sharp tips (the big light shape)
P('h', [(22, 10), (29, 9), (35, 13), (40, 19), (44, 26), (46, 33), (42, 30), (42, 37), (39, 32), (37, 39), (35, 33),
        (33, 38), (31, 31), (29, 34), (27, 24)])
P('m', [(32, 20), (38, 24), (43, 29), (42, 30), (42, 37), (39, 32), (37, 39), (35, 33), (33, 38), (31, 31), (30, 25)])
P('H', [(27, 11), (32, 12), (37, 16), (33, 16), (29, 15)])               # sheen streak along the flow
# back leg: thigh back-right, bent knee, shin, boot
P('C', [(26, 39), (32, 39), (37, 46), (39, 53), (35, 53), (33, 47), (27, 44)])
P('c', [(27, 39), (31, 39), (34, 43), (30, 43)])
P('B', [(35, 52), (40, 52), (40, 58), (31, 58), (31, 56)])
# back arm: pale, tucked behind the torso, dark band
P('d', [(28, 26), (32, 27), (34, 33), (32, 36), (30, 33)])
L('k', [(30, 29), (33, 29)])
P('B', [(30, 34), (33, 34), (33, 37), (30, 37)])
# torso: dark vest leaning forward
P('V', [(19, 26), (27, 25), (31, 28), (32, 36), (31, 40), (22, 40), (20, 34)])
P('v', [(19, 26), (24, 26), (23, 31), (20, 33)])
P('k', [(26, 27), (31, 28), (32, 36), (31, 40), (28, 40), (28, 33)])
L('k', [(23, 26), (22, 32)]); px('S', (22, 30))                         # tie + clip
P('v', [(23, 34), (27, 34), (27, 37), (23, 37)]); L('k', [(23, 37), (27, 37)])  # pouch
L('B', [(21, 40), (31, 40)], 2); px('M', (24, 40))                       # belt + buckle
# front leg: thigh forward-left, knee, shin, boot with toe left
P('C', [(21, 41), (28, 41), (24, 46), (20, 49), (20, 53), (15, 53), (15, 47)])
P('c', [(21, 41), (25, 41), (19, 47), (16, 47)])
P('B', [(14, 52), (21, 52), (21, 58), (10, 58), (10, 56)])
L('M', [(12, 56), (19, 56)])
# collar + neck
P('k', [(20, 24), (24, 23), (25, 26), (20, 26)])
# head: face toward the left, crown at y=9, chin at y=23
P('s', [(14, 15), (21, 13), (23, 18), (22, 22), (18, 24), (15, 22), (14, 19)])
P('d', [(19, 21), (22, 20), (22, 22), (18, 24)])
# hair front mass + bangs over the forehead, lock down the cheek
P('H', [(13, 14), (15, 9), (17, 11), (20, 7), (22, 9), (26, 8), (29, 13), (28, 20), (26, 23), (24, 18), (22, 16),
        (19, 17), (17, 16), (14, 18)])
P('h', [(24, 11), (28, 13), (28, 20), (26, 23), (24, 18)])
P('H', [(14, 16), (16, 15), (17, 20), (15, 21)])                         # bang tip over the patched eye
P('h', [(22, 15), (24, 16), (24, 24), (22, 26), (21, 20)])               # lock behind the cheek
# eyepatch (forward eye, mostly under the bangs) + strap over the hair, one green eye behind it
px('k', (15, 19), (16, 19), (16, 20))
L('k', [(17, 18), (21, 14)]); L('k', [(21, 14), (25, 11)])
px('k', (19, 18), (20, 18)); px('g', (19, 19), (20, 19)); px('d', (15, 22))
# front arm: bare upper arm forward-down, band, gloved fist up front, reverse-grip blade pointing down
P('s', [(19, 26), (23, 27), (21, 31), (18, 33), (17, 30)])
P('d', [(20, 30), (22, 29), (19, 33), (18, 33)])
L('k', [(18, 29), (21, 30)])
P('s', [(17, 31), (19, 33), (15, 34), (13, 33)])
P('B', [(11, 30), (14, 30), (15, 33), (12, 34)])
P('S', [(12, 34), (14, 34), (16, 41), (15, 42)]); L('M', [(12, 34), (14, 41)])
px('M', (12, 29), (13, 29))                                               # pommel

im.save(OUT / 'idle.png')
print('colours', len({p for p in im.getdata() if p[3]}))
inari = Image.open(ROOT / 'refs/inari/study/idle.png')
side = Image.new('RGB', (S * 16 + 8, S * 8), '#3a2c22')
for i, sp in enumerate((inari, im)):
    bg = Image.new('RGB', (S, S), '#3a2c22'); bg.paste(sp, (0, 0), sp)
    side.paste(bg.resize((S * 8, S * 8), Image.NEAREST), (i * (S * 8 + 8), 0))
side.save(OUT / 'compare.png')
