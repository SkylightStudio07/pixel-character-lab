"""Hand-drawn grids. Limbs and cloth run top to bottom along the bone; right columns are the front."""
PALETTE = dict(
    L='#ffffff', b='#d9d3ec', k='#9079b4',
    s='#fde8dc', d='#e2a592', D='#99585a',
    n='#503e5b', N='#362943', O='#1c1524',
    W='#f5f1ee', w='#b9b0c4',
    r='#ec4149', R='#96223f',
    g='#d8a04c')
FAR = dict(n='N', N='O', W='w', s='d', d='D')
FAR_LEG = dict(W='w', w='n', s='d', d='D', n='N', N='O', r='R')
ROLES = dict(pale='W', mid='w', accent='r', deep='R')

HEAD = '''
......bbbbbbb.......
....bbbbbbbbbbbb....
...bbbbbbbbbbLbbb...
..bbbbbbbbbLLbbbbb..
..bbbbbbbLLLbbbbbb..
.bbbbbbbbbbbbbbbbb..
.bbbbbbbbbbbbbbbbbb.
.kbbbbbbbbbbbbbbbbk.
.kbbbbbbbbkbbbbbbbk.
.kkbbbkbbbkbbbbbkbk.
..kbbbkbbkkkbbbkkbk.
..kkbkkOOOOssOOOkbb.
...kbkdWOsssssOWk.b.
...kbkdWRsssssRWk.b.
....kkkdsssssskk.k..
....k..kdddd........'''
HEAD_DOWN = '''
......bbbbbbb.......
....bbbbbbbbbbbb....
...bbbbbbbbbbbbbb...
..bbbbbbbbbbLbbbbb..
..bbbbbbbbLLbbbbbb..
.bbbbbbbLLLbbbbbbb..
.bbbbbbbbbbbbbbbbbb.
.bbbbbbbbbbbbbbbbbb.
.kbbbbbbbbbbbbbbbbk.
.kbbbbbbbbkbbbbbbbk.
.kkbbbkbbbkbbbbbkbk.
..kbbbkbbkkkbbbkkbk.
..kkbkkOOOOksOOOkbb.
...kbkkWRdsssRWkk.b.
....kkk.dsssdk...b..
....k....ddd.....k..'''
HEAD_UP = '''
.....bbbbbbb........
...bbbbbbbbbbbb.....
..bbbbbbbbbbLbbb....
.bbbbbbbbbLLbbbbb...
.bbbbbbbLLLbbbbbb...
.bbbbbbbbbbbbbbbbb..
.bbbbbbbbbbbbbbbbb..
.kkbbbkbbbkbbbbbkbk.
..kbbbkbbkkkbbbkkbk.
..kkbkkOOOOssOOOkbb.
...kbkdWOsssssOWk.b.
...kbkdWRsssssRWk.b.
...kbkddssssssss....
....kkkdsssssss.....
....k..kdddsss......
........dDDd........'''
HEAD_SHUT = '''
......bbbbbbb.......
....bbbbbbbbbbbb....
...bbbbbbbbbbLbbb...
..bbbbbbbbbLLbbbbb..
..bbbbbbbLLLbbbbbb..
.bbbbbbbbbbbbbbbbb..
.bbbbbbbbbbbbbbbbbb.
.kbbbbbbbbbbbbbbbbk.
.kbbbbbbbbkbbbbbbbk.
.kkbbbkbbbkbbbbbkbk.
..kbbbkbbkkkbbbkkbk.
..kkbkkdddkssdddkbb.
...kbkdsssssssssk.b.
...kbkOOOOsssOOOk.b.
....kkkdsssssskk.k..
....k..kdddd........'''
NECK = (9.5, 15.0)

TORSO = '''
...NNrrNN...
..nnnRrNnn..
.nnnnNrNnn..
.nnnnWRNnn..
.nnnnWwNnn..
.nnnnWwNnN..
.nnnnWwNnN..
..nnnWwNN...
..nnnWwNN...
..WWWWggWw..
.nnnnOOONN..
.nnnOOOOON..
.nnOOOOOOO..'''

LEG = '''
.OOOOOO..
.OOOOOO..
.sssssd..
.sssssd..
.ssssdd..
.ssssd...
.rrrrR...
.NNNNO...
.NNNNO...
..NNNO...
.NNNNO...
.NNNNO...
.NNNNO...
.WWWWWw..
.WWWWWw..
..WWWw...
..WWWw...
..WWWw...
..WWWw...'''

FOOT = '''
rWWW
rWWW
rWWw
rWWw
rWWw
rWw.'''

ARM = '''
..nnn..
.nnnnN.
.nnnnN.
.nnnnN.
.nnnnN.
.nnnnN.
.nnnnN.
.nnnnN.
.nnnnN.
.nnnnN.
.WWWWw.
..WWw..
..WWWw.
..WWw..'''

WEAPON = '\n'.join(['...OO...'] * 3 + (['...Ww...'] * 4 + ['...rR...'] * 4) * 5 + ['...Ww...'] * 4 + '''...OO...
W..rr..w
WWrrrrww
.WrrRRw.
..OrRO..
...WW...
..WWww..
.WWWwww.
.WWWwww.
.WWWwww.
..WWww..
..WWww..
..WWww..
..WWww..
...Ww...
...Ww...
...Ww...
...W....
...W....'''.split('\n'))

LAMP = '''
.OOO..
OrrRO.
rWrrR.
rrrrR.
OrrRO.
.OOO..'''

TAIL = '''
nnnnnnN.
nnnnnnN.
nnnnnnN.
nnnnnnN.
nnnnnNN.
nnnnnNN.
nnnnnN..
nnnnnN..
nnnnNN..
nnnnN...
nnnnN...
.nnnN...
.nnN....
.nnN....
..nN....
..nN....
..N.....'''

TWIN = dict(on='head', gust=.03, kink=24, drag=.82, sag=.06, back=.002)
LIT = dict(belly=.45, light=(-.2, -1), lit=.42, dim=.2, shine=(.1, .5))              # lit along the top, so a hanging tail is pale outside and dark inside
FARLIT = dict(LIT, light=(.7, -.75))
LAMPS = dict(grid='LAMP', on='head', length=6, links=1, aim=(0, 1), stiff=1, air=0, gust=0, back=0, sag=0)
TAILS = dict(grid='TAIL', on='torso', stiff=.16, drag=.82, kink=22, sag=.05)
ROPES = [
    # far side: behind the face
    dict(TWIN, at=(18, 4), length=30, links=7, width=7, tone='kkk', aim=(.7, .4), kink=46, stiff=.012, air=.8, brush=dict(FARLIT, root=.5)),
    dict(TWIN, at=(18, 3), length=36, links=8, width=8, tone='bbk', aim=(1, -.12), kink=46, stiff=.018, air=1, brush=dict(FARLIT, root=.5)),
    dict(LAMPS, at=(19, 1)),
    dict(TAILS, at=(9, -3), length=15, links=4, aim=(-.5, 1), air=.42, back=.006, wall=1, remap=dict(n='R', N='R')),
    # near side: in front of the cap
    dict(TAILS, at=(9, -4.5), length=18, links=4, aim=(-.6, 1), air=.85, back=.012, wall=1, layer='front'),
    dict(TWIN, at=(3, 4), length=30, links=7, width=7, tone='kkk', aim=(-.5, .5), stiff=.012, air=.72, wall=1, layer='front', brush=dict(LIT, root=.5)),
    dict(TWIN, at=(2, 3), length=40, links=9, width=9, tone='Lbk', aim=(-1, 0), stiff=.016, air=1.05, wall=1, layer='front', brush=dict(LIT, root=.5)),
    dict(LAMPS, at=(2, 1), layer='front')]
BONES = dict(grip=22)
READY = dict(lean=2, near_leg=(-13, 2, 0), far_leg=(14, 10, 0), near_arm=(-48, 92), far_arm=(68, 28), blade=180, grip=26)
