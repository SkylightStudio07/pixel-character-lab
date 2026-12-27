"""Hand-drawn grids. Limbs and cloth run top to bottom along the bone; right columns are the front."""
PALETTE = dict(
    L='#f3bfc4', b='#de8c9d', c='#c26c8b', k='#a6547d', K='#6a3465',
    s='#ffe4d6', d='#dfa093', D='#a35f74',
    q='#9fb4ea', n='#788fd3', N='#4860a6', M='#3a4e8f', O='#2a3768',
    W='#eef3ff', w='#b4c1e2', v='#7484b0',
    t='#5cd6c4', T='#267e8c', X='#1a2246', E='#261a3c',
    g='#e6b255', G='#a87646')
FAR = dict(q='N', n='N', N='M', O='M', W='w', w='v', s='d')
FAR_LEG = dict(W='w', w='v', N='M', n='N')
ROLES = dict(pale='W', mid='w', accent='t', deep='T')

HEAD = '''
.....bbbbbb......
...bcbbbbbbbb....
..bbbcbbbbbbbb...
.bbbbcLLLbbLLbb..
.bbkbLbbbbbbbbb..
.bbkbbbbbcbbbbLc.
.bbkbcbbbcbbbbcc.
.kbkbcbbkbbbbbkb.
.kbkccbkkkbbbkkb.
.kbkkdEEEddEEkkb.
.kkbkEWXssWXdkkb.
..kbksWTssWTdkb..
..kbkdssssssdkb..
...kkk.ddd..kb...
.................'''

HEAD_DOWN = '''
.....bbbbbb......
...bbbbbbbbbb....
..bbcbbbbbbbbb...
.bbbbcbbbbbbbbb..
.bbbbcLLLbbLLbb..
.bbbbLbbbbbbbbbb.
.bbbbbbbbcbbbbLc.
.bbbbcbbbcbbbbcc.
.kbbbcbbkbbbbbkb.
.kbbccbkkkbbbkkb.
.kbkkdEEEddEEkkb.
.kkbkEWXssWXdkkb.
..kbksWTssWTdkb..
...kkkddddddkb...
.............k...'''

HEAD_UP = '''
....bbbbbb.......
..bbcbbbbbbb.....
.bbbcLLLbbLLb....
.bbbLbbbbbbbbb...
.bbbbbbbcbbbbLc..
.kbbcbbbkbbbbkc..
.kbbcbbkkkbbbkkb.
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
...bcbbbbbbbb....
..bbbcbbbbbbbb...
.bbbbcLLLbbLLbb..
.bbkbLbbbbbbbbb..
.bbkbbbbbcbbbbLc.
.bbkbcbbbcbbbbcc.
.kbkbcbbkbbbbbkb.
.kbkccbkkkbbbkkb.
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
.qqn..
.qnnO.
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
WWwv.
WWwv.
WWWv.
tttT.
.WWv.
.Wwv.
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
.nnnnNOMNN.
.nnnnNOMNN.
.nnnnNOMNNN
.TTttTTTTTT'''

BOW = '''
.tt.tt.
tttTttT
tttTttT
ttTTTtT
.T.T.T.'''

BONES = dict(thigh=6, shin=7, foot=4, upper=5, fore=4, torso=9, grip=2, sole=2)
# Hair is heavy: standing still it hangs down the back, only wind and speed lift it. A lock keeps its width to the middle and closes late, and the
# locks end at different heights: one common tip makes a triangle. LIT paints the outer side of a lock one step lighter, so the strand moves with it.
TIP = dict(root=.8, belly=.55, power=1.35, shine=(2, 3), lit=2, dim=2, cut=False)
LIT = dict(TIP, light=(-.95, -.3), lit=.1)
BACK = dict(on='head', gust=.02, kink=17, drag=.83, sag=.08, back=.003, stiff=.036, links=6, air=.72)      # air / sag sets the slant in wind; less of both lets a fall lift the hair
ROPES = [      # drape: how far behind the spine a lock has to stay, so that it never swings through between the legs
    dict(BACK, at=(1.6, 8), length=17, drape=-7.4, width=4, tone='KKK', aim=(-.45, 1), brush=TIP),
    dict(BACK, at=(3.6, 7), length=24, drape=-7, width=5, tone='ckk', aim=(-.35, 1), brush=dict(LIT, shine=(.2, .8))),
    dict(BACK, at=(6, 9), length=18.5, drape=-4.6, width=4.4, tone='ckk', aim=(-.1, 1), brush=dict(LIT, shine=(.25, .85))),
    dict(BACK, at=(6, 9), length=12.5, drape=-2.6, width=4, tone='bbb', aim=(-.1, 1), brush=TIP),
    dict(grid='SKIRT', on='torso', at=(7, .5), length=5, links=2, aim=(.02, 1), stiff=.35, drag=.78, kink=16, air=.45, back=.004, sag=.05, layer='mid', remap=dict(n='N', t='T')),
    dict(grid='SKIRT', on='torso', at=(7, -.5), length=5, links=2, aim=(0, 1), stiff=.35, drag=.78, kink=16, air=.5, back=.004, sag=.05, layer='front'),
    dict(on='head', at=(1, 5), length=7, links=2, width=4, tone='tTT', aim=(-.4, 1), stiff=.12, drag=.82, kink=22, air=1, sag=.09, back=.004, wall=0, layer='front'),
    dict(on='head', at=(1.5, 5), length=5, links=2, width=3, tone='ttT', aim=(-.1, 1), stiff=.12, drag=.82, kink=22, air=.9, sag=.09, back=.004, wall=1, layer='front'),
    dict(grid='BOW', on='head', at=(1.5, 1), length=5, links=1, aim=(.12, 1), stiff=1, drag=.5, kink=5, air=0, sag=0, back=0, layer='front'),
    dict(on='head', at=(3, 9), length=12, links=3, width=4, tone='bbk', aim=(-.05, 1), stiff=.14, drag=.8, kink=18, air=.8, sag=.09, wall=2, layer='front'),
    dict(BACK, at=(14.6, 11), length=8, links=3, width=2.4, tone='bbk', aim=(.05, 1), stiff=.14, air=.8, sag=.09, back=0, wall=1.5, layer='front', brush=dict(TIP, dim=.2))]      # over the far shoulder
READY = dict(lean=1, near_leg=(-7, 2, 0), far_leg=(10, 5, 0), near_arm=(-18, 40), far_arm=(40, 42), blade=4, shoulders=(-3, 2.5))
