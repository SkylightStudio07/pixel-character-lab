"""Hand-drawn grids. Limbs and cloth run top to bottom along the bone; right columns are the front."""
PALETTE = dict(
    L='#f2c6c6', b='#d8959f', k='#985879', K='#643c66',
    s='#fbdfd3', d='#dc9f98', D='#9a5a6c',
    n='#5a69a6', N='#384275', O='#1d1c38',
    W='#eceffa', w='#a5add4',
    t='#5adccb', T='#267d96', X='#1b2a4c',
    g='#e0a24e')
FAR = dict(n='N', N='O', W='w', s='d', d='D')
FAR_LEG = dict(W='w', w='n', N='O', n='N')
ROLES = dict(pale='W', mid='w', accent='t', deep='T')

HEAD = '''
.....bbbbbb......
...bbbbbbbbbb....
..bbbbbbbbbbbb...
.bbbbbbbbbbbbbb..
.bbbbbbbbbbbbbb..
.bbbbbbbbbbbbbb..
.kbbbbbbbbbbbbk..
.kbbbbbkbbbbkbk..
.kbbkbbkkbbbkkkb.
.kbkkdOOOdOOdkkb.
.kkbkOWXssWXsk...
..kbksWTssWTsk...
..kbkdssssssdk...
...kkkddddd......'''

HEAD_DOWN = '''
.....bbbbbb......
...bbbbbbbbbb....
..bbbbbbbbbbbb...
.bbbbbbbbbbbbbb..
.bbbbbbbbbbbbbb..
.bbbbbbbbbbbbbb..
.bbbbbbbbbbbbbb..
.kbbbbbbbbbbbbk..
.kbbbbbkbbbbkbkb.
.kbbkbbkkbbbkkkb.
.kbkkdOOOdOOdkk..
.kkbkOWXssWXsk...
..kbksWTssWTsk...
...kkkkddddkN....'''

HEAD_UP = '''
....bbbbbb.......
..bbbbbbbbbb.....
.bbbbbbbbbbbb....
.bbbbbbbbbbbbb...
.bbbbbbbbbbbbbb..
.kbbbbbkbbbbkbk..
.kbbkbbkkbbbkkkb.
.kbkkdOOOdOOdkkb.
.kkbkOWXssWXsk...
..kbksWTssWTsk...
..kbkssssssss....
..kbkdsssssss....
...kk.ddddss.....
......dDDd.......'''

HEAD_SHUT = '''
.....bbbbbb......
...bbbbbbbbbb....
..bbbbbbbbbbbb...
.bbbbbbbbbbbbbb..
.bbbbbbbbbbbbbb..
.bbbbbbbbbbbbbb..
.kbbbbbbbbbbbbk..
.kbbbbbkbbbbkbk..
.kbbkbbkkbbbkkkb.
.kbkkddddddddkkb.
.kkbkssssssssk...
..kbksXXXsXXsk...
..kbkdssssssdk...
...kkkddddd......'''

NECK = (9.0, 13.0)

TORSO = '''
..nnNWwN..
.nnnNWWnN.
.nnnNNtnN.
.nnnNNtnN.
..nnNNnN..
..OOOgOO..
..nnNnnN..
.nnnNnnNN.
.nnnNnnNN.'''

LEG = '''
.NNNNN.
.NNNNN.
.WWWWw.
.WWWWw.
.WWWw..
.WWWw..
.WWWw..
.WWWWw.
.WWWWw.
.WWWw..
.NNNNO.
.NNNNO.
..NNO..'''

FOOT = '''
ONNN
ONN.
ONN.
OO..'''

ARM = '''
.nnn..
.nnnN.
.nnnN.
.nnnN.
.nnnN.
.nnnNN
nnnnNN
WWWWww
..sd..
..sd..'''

WEAPON = '''
.gg..
.g...
.gg..
.OO..
.WWw.
WWWww
WWWww
WWWww
tttTT
WWWww
WWWw.
.WWw.
.WWw.
.Ww..
.Ww..
..g..
..g..'''

SKIRT = '''
..nnnNnnN..
.nnnNnnnNN.
.nnnNnnnNN.
nnnNnnnNnNN
tttttttTTTT
.NN.NN.NN..'''

BONES = dict(thigh=6, shin=7, foot=4, upper=5, fore=4, torso=9, grip=2, sole=2)
LOOP = dict(root=.3, belly=.72, power=2.6, shine=(.0, .9), lit=.05, dim=.25)
BACK = dict(on='head', gust=.03, kink=20, drag=.82, sag=.045, back=.018, stiff=.07, links=5, width=6)
ROPES = [
    dict(BACK, at=(7, 10), length=17, drape=0, tone='kkK', aim=(-.2, 1), air=.9),
    dict(BACK, at=(5, 10), length=23, drape=-2, tone='bkK', aim=(-.35, 1), air=1),
    dict(BACK, at=(3, 8), length=21, drape=-4, tone='bbk', aim=(-.5, 1), air=1.05),
    dict(BACK, at=(3, 6), length=24, drape=-5, tone='Lbk', aim=(-.7, 1), air=1.1),
    dict(grid='SKIRT', on='torso', at=(7, .5), length=6, links=2, aim=(-.1, 1), stiff=.35, drag=.78, kink=16, air=.45, back=.004, sag=.05, layer='mid', remap=dict(n='N', N='O', t='T')),
    dict(grid='SKIRT', on='torso', at=(7, -.5), length=6, links=2, aim=(-.15, 1), stiff=.35, drag=.78, kink=16, air=.5, back=.004, sag=.05, layer='front'),
    dict(on='head', at=(2, 5), length=8, links=3, width=3, tone='tTT', aim=(-.6, .9), stiff=.2, drag=.8, kink=22, air=.9, wall=0, layer='front'),
    dict(on='head', at=(3, 4), length=6, links=2, width=5, tone='tTT', aim=(-1, .1), stiff=.4, drag=.75, kink=14, air=.4, layer='front', brush=LOOP),
    dict(on='head', at=(3, 4), length=6, links=2, width=5, tone='ttT', aim=(-.35, -1), stiff=.4, drag=.75, kink=14, air=.4, layer='front', brush=LOOP),
    dict(on='head', at=(3, 9), length=12, links=3, width=4, tone='bbk', aim=(-.05, 1), stiff=.14, drag=.8, kink=18, air=.8, sag=.05, wall=2, layer='front')]
READY = dict(lean=2, near_leg=(-13, 3, 0), far_leg=(18, 14, 0), near_arm=(-12, 26), far_arm=(24, 40), blade=66, shoulders=(-2.5, 2.5))
