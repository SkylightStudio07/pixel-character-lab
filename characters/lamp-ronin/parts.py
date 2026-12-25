"""Hand-drawn grids. Limbs, scarf and cloth run top to bottom along the bone; right columns are the front."""
PALETTE = dict(
    K='#1e2440', h='#33406a', q='#6479b4',
    s='#f7dcc6', d='#d89f80', D='#9c6350',
    C='#efe6d3', c='#b9a98f', x='#7d7064',
    p='#5a6484', P='#343c58',
    y='#f0b83e', Y='#b9762a',
    r='#8e3440', S='#e6edf2')
FAR = dict(C='c', c='x', s='d', d='D')
FAR_LEG = dict(p='P', P='K', s='d', d='D', Y='D', r='D')
ROLES = dict(pale='C', mid='c', accent='y', deep='Y')

HEAD = '''
.......hhhhhh.......
....hhhhhhhhhhh.....
...hhhhhhqqqhhhh....
..hhhhhqqqhhhhhhh...
..hhhhhqhhhhhhhhh...
.hhhhhhhhhhhhhhhhh..
.hhhhhhhhhhhhhhhhh..
.hhhhhhhhhhhhhhhhh..
.KhhhhhhhhhhhhhhhhK.
.KhhhhhhKhhhhhKhhhK.
.KKhhhhKKhhhhKKhhK..
..KhhhKKKKhhKKKhhK..
..KKhKKKKKKdsKKKhK..
..KKhKdCKsssssKCK...
..dKKKdCKsssssKCK...
....dKKdsssssssK....
......KKdddds.......'''
HEAD_DOWN = '''
.......hhhhhh.......
....hhhhhhhhhhh.....
...hhhhhhhhhhhhh....
..hhhhhhqqqhhhhhh...
..hhhhqqqhhhhhhhh...
.hhhhhqhhhhhhhhhhh..
.hhhhhhhhhhhhhhhhh..
.hhhhhhhhhhhhhhhhh..
.hhhhhhhhhhhhhhhhh..
.KhhhhhhhhhhhhhhhhK.
.KhhhhhhKhhhhhKhhhK.
.KKhhhhKKhhhhKKhhK..
..KhhhKKKKhhKKKKhK..
..KKhKKKKKKKKKKKK...
..dKKKKdCKdssKCKK...
....dKKKdsssssK.....
.........dddd.......'''
HEAD_UP = '''
......hhhhhh........
...hhhhhhhhhhh......
..hhhhhhhqqqhhh.....
.hhhhhhqqqhhhhhh....
.hhhhhhqhhhhhhhhh...
.hhhhhhhhhhhhhhhh...
.hhhhhhhhhhhhhhhhh..
.KhhhhhhKhhhhhKhhh..
.KKhhhhKKhhhhKKhhK..
..KhhhKKKKhhKKKhhK..
..KKhKKKKKKdsKKKK...
..KKhKdCKsssssKCK...
..KKhKdCKsssssKCs...
..dKKKdsssssssss....
....KKddssssssss....
....dKdddsssss......
.......dDDDd........'''
HEAD_SHUT = '''
.......hhhhhh.......
....hhhhhhhhhhh.....
...hhhhhhqqqhhhh....
..hhhhhqqqhhhhhhh...
..hhhhhqhhhhhhhhh...
.hhhhhhhhhhhhhhhhh..
.hhhhhhhhhhhhhhhhh..
.hhhhhhhhhhhhhhhhh..
.KhhhhhhhhhhhhhhhhK.
.KhhhhhhKhhhhhKhhhK.
.KKhhhhKKhhhhKKhhK..
..KhhhKKKKhhKKKhhK..
..KKhKKKdKKdsKdKhK..
..KKhKdssssssssK....
..dKKKKKKKsssKKK....
....dKKdsssssssK....
......KKdddds.......'''
NECK = (8.5, 16.0)

TORSO = '''
...yyyyyy...
..yyyyyyYY..
..YyyyyYYYc.
.CCCYYKKCCc.
.CCCCKKCCCc.
.CCCCKKCCcc.
.CCCCCKCCc..
..CCCCKCCc..
..CCCCKCcc..
..rrrrrrrr..
..rrrrrrrr..
.CCCCxCCCc..
.CCCCxCCcc..'''

LEG = '''
.pppppPP.
.pppppPP.
pppppppP.
ppppppPP.
pppPpppP.
pppPpppP.
pppPppPP.
.pppPppP.
.pppPppP.
.ppppppP.
.ppPpppP.
.ppPppPP.
..pppPP..
..rrrrr..
...ssd...
...ssd...
...ssd...
...ssd...
...ssd...'''

FOOT = '''
Yssd
Yss.
Yrs.
Yss.
Yss.
YY..'''

ARM = '''
..CCc..
.CCCCc.
.CCCCc.
.CCCCc.
CCCCCc.
CCCCCcc
CCCCCcc
CCCCCcc
CCCCCcc
CCCCCcc
rrrrrrr
..ssd..
..sss..
...sd..'''

WEAPON = '''
.rr.
.rK.
.rr.
.Kr.
.rr.
yyyy
.SS.
.SSc
.SSc
.SSc
.SSc
.SSc
.SSc
.SSc
.SSc
.SSc
.SSc
.SSc
.SSc
.SS.
.SS.
.SS.
..S.
..S.'''

SCARF = '''
.yyyY.
.yyyY.
.yyyY.
.yyyY.
yyyyY.
yyyyY.
yyyyY.
yyyyY.
yyyyYY
yyyyYY
yyyyYY
yyyyYY
yyyyYY
yyyyYY
yyyyYY
yyyyYY
.yyyYY
.yyyYY
.yyyYY
.yyyYY
.yyyyY
.yyyyY
.yyyyY
.CCCC.
.yyyY.
.CCCC.
.yyyY.
.y.yY.'''

COAT = '''
CCCCCCCc
CCCCCCCc
CCCCCCCc
CCCCCCcc
CCCCCCcc
CCCCCCcc
CCCCCcc.
CCCCCcc.
CCCCCcc.
.CCCCcc.
.CCCcc..
.CCrrr..
..rrr...'''

HAIR = dict(on='head', tone='qhK', links=4, gust=.02, brush=dict(light=(.5, -.85)))
ROPES = [
    dict(HAIR, at=(4, 12), length=10, width=6, aim=(-.75, .8), stiff=.30, drag=.80, kink=22, air=.7, sag=.03),
    dict(HAIR, at=(3, 8), length=12, width=7, aim=(-1, .35), stiff=.30, drag=.80, kink=22, air=.7, sag=.03),
    dict(HAIR, at=(5, 4), length=11, width=7, aim=(-1, -.25), stiff=.32, drag=.80, kink=20, air=.6, sag=.03),
    dict(HAIR, at=(10, 3), length=10, width=6, aim=(-.75, -1), stiff=.34, drag=.80, kink=20, air=.5, sag=.03),
    dict(grid='SCARF', on='torso', at=(1.5, -2), length=34, links=9, aim=(-1, .15), stiff=.05, drag=.80, kink=20, air=1, gust=.04, back=.05, sag=.040, wall=0, remap=dict(y='Y', C='c')),
    dict(grid='COAT', on='torso', at=(10, 1), length=11, links=3, aim=(-.35, 1), stiff=.16, drag=.82, kink=24, air=.8, back=.010, sag=.045, wall=3, remap=dict(C='c', c='x')),
    dict(grid='SCARF', on='torso', at=(1, -3), length=40, links=10, aim=(-1, .3), stiff=.05, drag=.80, kink=20, air=1, gust=.04, back=.045, sag=.046, wall=0),
    dict(grid='COAT', on='torso', at=(10, -3), length=12, links=4, aim=(-.45, 1), stiff=.16, drag=.82, kink=24, air=.8, back=.010, sag=.045, wall=2, layer='front')]
READY = dict(lean=8, near_leg=(-22, 8, 0), far_leg=(28, 26, 0), near_arm=(-10, 34), far_arm=(18, 40), blade=62)
