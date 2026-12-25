"""Hand-drawn grids. Limbs and cloth run top to bottom along the bone; right columns are the front."""
PALETTE = dict(
    L='#fbdcd0', b='#dd9f9f', k='#9c5872',
    s='#fdeadf', d='#e6ae9b', D='#a8645f',
    n='#4a5480', N='#2d3252', O='#1b1d30',
    W='#f3f1ec', w='#aeb3c8',
    t='#4bd6c6', T='#1f8089',
    g='#c8984a')
FAR = dict(n='N', N='O', W='w', s='d', d='D')
FAR_LEG = dict(W='w', w='n', N='O', n='N')
ROLES = dict(pale='W', mid='w', accent='t', deep='T')

HEAD = '''
........bbbbbb......
......bbbbbbbbbb....
....bbbbbbbbbbbbb...
...bbbbbbbbbbbbbbb..
..bbbbbbLLLbbbbbbb..
..bbbbbLLLbbbbLLbbb.
.bbbbbLLLbbbbbbLLbb.
.bbbbbLbbbbbbbbbLbb.
.bbbbbbbbbbkbbbbbbb.
.bbbbbbbbbbkbbbbbbb.
.kbbbbkbbbkkbbbbkbb.
.kbbbkkkbbkkkbbkkbk.
.kbbbkOOOObbkOOOOkk.
.kkbbksWTtkbssWTtk..
..kbbksWttskssWtts..
..kbbksWttssssWtt...
...kbkddssssssss....
...kk...dDddds......'''
HEAD_DOWN = '''
........bbbbbb......
......bbbbbbbbbb....
....bbbbbbbbbbbbb...
...bbbbbbbbbbbbbbb..
..bbbbbbbbbbbbbbbb..
..bbbbbbLLLbbbbbbbb.
.bbbbbbLLLbbbbLLbbb.
.bbbbbLLLbbbbbbLLbb.
.bbbbbbbbbbbbbbbbbb.
.bbbbbbbbbbkbbbbbbb.
.kbbbbbbbbbkbbbbbbb.
.kbbbbkbbbkkbbbbkbb.
.kbbbkkkbbkkkbbkkbk.
.kkbbkkkkbbbkkkkkkk.
..kbbksOOOkbkOOOk...
..kkbkdsTttkssTtt...
...kbk.dssssssss....
...kk....dDddd......'''
HEAD_UP = '''
.......bbbbbb.......
.....bbbbbbbbbb.....
...bbbbbbbLLLbbbb...
..bbbbbbbLLLbbLLbb..
.bbbbbbbLLLbbbbLLbb.
.bbbbbbbLbbbbbbbLbb.
.bbbbbbbbbbkbbbbbbb.
.bbbbbbbbbbkbbbbbbb.
.kbbbbkbbbkkbbbbkbk.
.kbbbkkkbbkkkbbkkkk.
.kbbbkOOOObbkOOOOk..
.kkbbksWTtkbssWTts..
..kbbksWttskssWtts..
..kbbksWttssssWtts..
..kkbkdsssssssssss..
...kbkddsssssssss...
...kk..ddddsssss....
..........DDds......'''
_H = HEAD.strip('\n').split('\n')
HEAD_SHUT = '\n'.join(_H[:12] + ['.kbbbkdddkbbkdddkkk.', '.kkbbkssssksssssk...', '..kbbkOOOOsssOOOs...', '..kbbksssssssssss...'] + _H[16:])
NECK = (9.0, 17.0)

TORSO = '''
...WWWWW....
..WWwWWWW...
.nnWWwWWnN..
.nnnNWWnnN..
.nnnNNtnnN..
.nnnnNtnnN..
..nnnNNnN...
..nnnNNnN...
..NnnNNNN...
..OOOOgOO...
.nnnNnnNN...
.nnnNnnNNN..
nnnnNnnnNN..'''

LEG = '''
.WWWWWw..
.WWWWWw..
.WWWWWw..
.WWWWww..
.WWWWw...
..WWWw...
..WWWw...
..WWWw...
..WWww...
.WWWWw...
.WWWWw...
.WWWWw...
..WWWw...
.NNNNNO..
.nNNNNO..
..NNNO...
..NNNO...
..NNNO...
..NNNO...'''

FOOT = '''
ONNN
ONNN
ONN.
ONN.
ONN.
OO..'''

ARM = '''
..nnn..
.nnnnN.
.nnnnN.
.nnnnN.
.nnnnN.
.nnnnN.
.nnnnN.
.nnnnN.
.nnnnNN
nnnnnNN
WWWWWww
..ssd..
..sss..
...sd..'''

WEAPON = '''
.gg..
.g...
.g...
.gg..
.gg..
.OO..
.WWw.
WWWw.
WWWww
WWWww
WWWww
WWWww
tttTT
tttTT
WWWww
WWWw.
WWWw.
.WWw.
.WWw.
.WWw.
.Ww..
.Ww..
..g..
..g..'''

SKIRT = '''
...nnnNnnN...
..nnnnNnnnN..
..nnnNnnnNN..
.nnnnNnnnnNN.
.nnnNnnnnNnN.
nnnnNnnnnNnNN
nnnNnnnnNnnNN
ttttttttttTTT
.NN.NNN.NN.N.'''

LOOP = dict(root=.3, belly=.72, power=2.6, shine=(.0, .9), lit=.05, dim=.25)
BACK = dict(on='head', gust=.03, kink=18, drag=.82, sag=.045, back=.018)
ROPES = [
    dict(BACK, at=(9, 12), length=27, drape=-1, links=6, width=8, tone='bkk', aim=(-.25, 1), stiff=.07, air=.9),
    dict(BACK, at=(6, 12), length=34, drape=-4, links=7, width=8, tone='bbk', aim=(-.35, 1), stiff=.07, air=1),
    dict(BACK, at=(4, 9), length=31, drape=-6, links=7, width=8, tone='Lbk', aim=(-.5, 1), stiff=.07, air=1.05),
    dict(BACK, at=(3, 7), length=37, drape=-8, links=8, width=8, tone='Lbk', aim=(-.7, 1), stiff=.07, air=1.1),
    dict(BACK, at=(3, 6), length=23, drape=-8, links=5, width=6, tone='Lbk', aim=(-.95, .9), stiff=.09, air=1.1),
    dict(grid='SKIRT', on='torso', at=(10, .5), length=9, links=2, aim=(-.1, 1), stiff=.35, drag=.78, kink=16, air=.45, back=.004, sag=.05, layer='mid', remap=dict(n='N', N='O', t='T')),
    dict(grid='SKIRT', on='torso', at=(10, -.5), length=9, links=2, aim=(-.15, 1), stiff=.35, drag=.78, kink=16, air=.5, back=.004, sag=.05, layer='front'),
    dict(on='head', at=(3, 6), length=11, links=3, width=3, tone='tTT', aim=(-.6, .9), stiff=.2, drag=.8, kink=22, air=.9, wall=0, layer='front'),
    dict(on='head', at=(4, 5), length=8, links=2, width=6, tone='tTT', aim=(-1, .1), stiff=.4, drag=.75, kink=14, air=.4, layer='front', brush=LOOP),
    dict(on='head', at=(4, 5), length=8, links=2, width=6, tone='ttT', aim=(-.35, -1), stiff=.4, drag=.75, kink=14, air=.4, layer='front', brush=LOOP),
    dict(on='head', at=(4, 10), length=17, links=4, width=5, tone='Lbk', aim=(-.05, 1), stiff=.14, drag=.8, kink=18, air=.8, sag=.05, wall=2, layer='front')]
READY = dict(lean=5, near_leg=(-15, 3, 0), far_leg=(20, 16, 0), near_arm=(-12, 26), far_arm=(24, 40), blade=66)
