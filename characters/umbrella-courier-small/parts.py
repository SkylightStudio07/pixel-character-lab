"""Hand-drawn grids. Limbs and cloth run top to bottom along the bone; right columns are the front."""
PALETTE = dict(
    L='#f3bfc4', b='#de8c9d', k='#a6547d', K='#6a3465',
    s='#ffe4d6', d='#dfa093', D='#a35f74',
    n='#788fd3', N='#4860a6', M='#3a4e8f', O='#2a3768',
    W='#eef3ff', w='#b4c1e2', v='#7484b0',
    t='#5cd6c4', T='#267e8c', X='#1a2246', E='#261a3c',
    g='#e6b255', G='#a87646')
FAR = dict(n='N', N='M', O='M', W='w', w='v', s='d')
FAR_LEG = dict(W='w', w='v', N='M', n='N')
ROLES = dict(pale='W', mid='w', accent='t', deep='T')

HEAD = '''
.....bbbbbb......
...bbbbbbbbbb....
..bbbbbbbbbbbb...
.bbbbbbbbbbbbbb..
.bbkbbbbbbbbbbb..
.bbkbbbbbbbbbbbb.
.bbkbbbbbbbbbbbb.
.kbkbbbbkbbbbbkb.
.kbkbbbkkkbbbkkb.
.kbkkdEEEddEEkkb.
.kkbkEWXssWXdkkb.
..kbksWTssWTdkb..
..kbkdssssssdkb..
...kkk.ddd..kb...
.................'''

HEAD_DOWN = '''
.....bbbbbb......
...bbbbbbbbbb....
..bbbbbbbbbbbb...
.bbbbbbbbbbbbbb..
.bbbbbbbbbbbbbb..
.bbbbbbbbbbbbbbb.
.bbbbbbbbbbbbbbb.
.bbbbbbbbbbbbbbb.
.kbbbbbbkbbbbbkb.
.kbbbbbkkkbbbkkb.
.kbkkdEEEddEEkkb.
.kkbkEWXssWXdkkb.
..kbksWTssWTdkb..
...kkkddddddkb...
.............k...'''

HEAD_UP = '''
....bbbbbb.......
..bbbbbbbbbb.....
.bbbbbbbbbbbb....
.bbbbbbbbbbbbb...
.bbbbbbbbbbbbbb..
.kbbbbbbkbbbbkb..
.kbbbbbkkkbbbkkb.
.kbkkdEEEddEEkkb.
.kkbkEWXssWXdkkb.
..kbksWTssWTdkb..
..kbksssssssskb..
..kbkdsssssss.k..
...kk.dddddd.....
......dDDd.......
.................'''

HEAD_SHUT = '''
.....bbbbbb......
...bbbbbbbbbb....
..bbbbbbbbbbbb...
.bbbbbbbbbbbbbb..
.bbkbbbbbbbbbbb..
.bbkbbbbbbbbbbbb.
.bbkbbbbbbbbbbbb.
.kbkbbbbkbbbbbkb.
.kbkbbbkkkbbbkkb.
.kbkkddddddddkkb.
.kkbksssssssskkb.
..kbksEEEssEEkb..
..kbkdssssssdkb..
...kkk.ddd..kb...
.............k...'''

NECK = (9.0, 13.0)

TORSO = '''
..nnWWNNN.
.nnnNWwNN.
.nnnNNtNN.
.nnnNNTNN.
.nnnNNONN.
.nnnNNgNN.
..nnNNONN.
.nnnNNONNN
.nnnNNONNN'''

LEG = '''
.nNNNO.
.nNNNO.
..WWw..
..WWw..
..WWw..
..WWw..
..WWw..
..WWw..
..Www..
...gG..
..NNn..
..NNn..
..NNn..'''

FOOT = '''
MnN.
MnNN
MNN.
MM..'''

ARM = '''
.nnn..
.nnnO.
.nnnO.
.nnnO.
.nnNO.
.nnNO.
.WWw..
.ssd..
.ssd..'''

WEAPON = '''
.gg..
..g..
..g..
..g..
.WWw.
WWWw.
WWWw.
WWWw.
tttT.
.WWw.
.WWw.
.WWw.
.WWw.
.Ww..
.Ww..
..g..
..g..'''

# the umbrella open: OPEN held up, SHIELD held forward (the lit half changes sides), HALF while it opens. First row = handle, last row = tip
PROPS = 'SHIELD', 'HALF', 'HOOK'
OPEN = '''
.............gg............
.............g.............
.............g.............
.............g.............
.............g.............
.............g.............
.............g.............
.............g.............
.............g.............
.............g.............
.............g.............
tt.....ttt...g...TTT.....TT
ttttttttttttttTTTTTTTTTTTTT
WWtttttWWWttttTTTwwwTTTTTwv
.WWWWwWWWWWWWwwwwwvwwwwwwv.
.WWWWwWWWWWWWwwwwwvwwwwwwv.
..WWWWwWWWWWWWwwwwvwwwwwv..
..WWWWwWWWWWWWwwwwvwwwwwv..
...WWWWwWWWWWWwwwvwwwwwv...
....WWWWwWWWWWWwwvwwwwv....
.....WWWWwWWWWWwvwwwww.....
.......WWWWWWWWvwwww.......
..........WWWWWww..........
.............g.............
.............g.............'''

SHIELD = '''
............gg.............
.............g.............
.............g.............
.............g.............
.............g.............
.............g.............
.............g.............
.............g.............
.............g.............
.............g.............
.............g.............
TT.....TTT...g...ttt.....tt
TTTTTTTTTTTTTtttttttttttttt
vwTTTTTwwwTTTttttWWWtttttWW
.vwwwwwwvwwwwwWWWWWWWwWWWW.
.vwwwwwwvwwwwwWWWWWWWwWWWW.
..vwwwwwvwwwwWWWWWWWwWWWW..
..vwwwwwvwwwwWWWWWWWwWWWW..
...vwwwwwvwwwWWWWWWwWWWW...
....vwwwwvwwWWWWWWwWWWW....
.....wwwwwvwWWWWWwWWWW.....
.......wwwwvWWWWWWWW.......
..........wwWWWWW..........
.............g.............
.............g.............'''

HALF = '''
.......gg......
.......g.......
.......g.......
.......g.......
.......g.......
.......g.......
.......g.......
.......g.......
.......g.......
.......g.......
..tt.tt.TT.TT..
...tttttTTTT...
...WWWWWwwwv...
...WWWWWwwwv...
....WWWWwwv....
....WWWWwwv....
....WWWWwwv....
.....WWWww.....
.....WWWww.....
......WWw......
.......g.......
.......g.......'''

# the closed umbrella turned round: tip in the hand, handle up, to hang from things
HOOK = '''
..g...
..g...
.Ww...
.Ww...
.WWw..
.WWw..
.WWw..
tttT..
WWWw..
WWWw..
.WWw..
..g...
..g...
..g...
..g..g
..g..g
...gg.'''

SKIRT = '''
..nnnNONN..
.nnnnNONNN.
.nnnnNONNN.
.nnnnNONNNN
.TTttTTTTTT'''

BOW = '''
.tt.tt.
tttTttT
tttTttT
ttTTTtT
.T.T.T.'''

BONES = dict(thigh=6, shin=7, foot=4, upper=5, fore=4, torso=9, grip=2, sole=2)
LOOP = dict(root=.3, belly=.72, power=2.6, shine=(.0, .9), lit=.05, dim=.25)
BACK = dict(on='head', gust=.03, kink=20, drag=.82, sag=.045, back=.018, stiff=.07, links=5, width=6)
ROPES = [
    dict(BACK, at=(3, 7), length=23, drape=-5, width=7, tone='KKK', aim=(-.65, 1), air=1.1),
    dict(BACK, at=(4, 8), length=23, drape=-3, width=8, tone='kkk', aim=(-.45, 1), air=1.05),
    dict(BACK, at=(6, 9), length=15, drape=-1, width=7, tone='bbb', aim=(-.25, 1), air=1),
    dict(grid='SKIRT', on='torso', at=(7, .5), length=5, links=2, aim=(.02, 1), stiff=.35, drag=.78, kink=16, air=.45, back=.004, sag=.05, layer='mid', remap=dict(n='N', t='T')),
    dict(grid='SKIRT', on='torso', at=(7, -.5), length=5, links=2, aim=(0, 1), stiff=.35, drag=.78, kink=16, air=.5, back=.004, sag=.05, layer='front'),
    dict(on='head', at=(1, 5), length=7, links=2, width=4, tone='tTT', aim=(-.8, 1), stiff=.12, drag=.82, kink=22, air=1, wall=0, layer='front'),
    dict(on='head', at=(1.5, 5), length=5, links=2, width=3, tone='ttT', aim=(-.3, 1), stiff=.12, drag=.82, kink=22, air=.9, wall=1, layer='front'),
    dict(grid='BOW', on='head', at=(1.5, 1), length=5, links=1, aim=(.12, 1), stiff=1, drag=.5, kink=5, air=0, sag=0, back=0, layer='front'),
    dict(on='head', at=(3, 9), length=12, links=3, width=4, tone='bbk', aim=(-.05, 1), stiff=.14, drag=.8, kink=18, air=.8, sag=.05, wall=2, layer='front')]
READY = dict(lean=1, near_leg=(-7, 2, 0), far_leg=(10, 5, 0), near_arm=(-18, 40), far_arm=(40, 42), blade=4, shoulders=(-3, 2.5))
