"""The shared action set, sized for a body of 35 px."""
from math import cos, pi

from px_actor import GROUND, SIZE
from px_moves import FAN, FAN_LOW, FAN_UP, Moves
from px_rig import rgb


class Small(Moves):
    LIGHT = dict(sun='#dbe6ff', shade='#33407e', mood=.12)                       # moonlight on her in the film
    MOOD = dict(sun='#e6ebff', halo='#31427c', halo1='#4a5e9e', sky0='#141a3e', sky1='#1c2752', sky2='#273668', sky3='#34467c', sky4='#4a5f96', far='#2c3a6c', far2='#24305e',
                c1='#212c58', c2='#1c264f', c3='#2b3868', rib='#182045', dock='#232d58', dock1='#8798d2', dock2='#161c3c', sea='#25325f')
    HIT1 = dict(start=312, fan=FAN, reach=40, seed=1, spark=17)
    HIT2 = dict(start=-200, fan=FAN_UP, reach=41, seed=2, spark=17, gone=.44)
    HIT3 = dict(start=384, fan=FAN_LOW[:5], reach=48, thick=.34, seed=5, spark=22)  # no spark flies back over her face

    def __init__(self, parts):
        super().__init__(parts); P = self.p
        self.RAISE = P(self.RAISE, far_arm=(140, 26), blade=204); self.LEAP = P(self.LEAP, far_arm=(142, 28), blade=208, air=12)
        self.FLAT = P(self.FLAT, head=(1, 3), air=4); self.CROUCH = P(self.CROUCH, lean=24, near_arm=(-34, 40), head=(0, 1))      # sleeve below the chin

    SPECK = 1.5

    def puff(self, x, age, side=-1, big=1.):
        """Small and dim: white dust on a night floor reads as litter."""
        f = super().puff(x * .7, age, side, big * .85); full = self.c; dim = {**full, 'pale': full['mid'], 'mid': rgb(self.parts.PALETTE['v'])}
        def g(q):
            self.c = dim
            try: return f(q)
            finally: self.c = full
        return g

    def sparks(self, *a, **k):
        f = super().sparks(*a, **k)
        def g(q): im = f(q); im.paste((0, 0, 0, 0), (0, GROUND, *SIZE)); return im
        return g

    def run_pose(self, f, lean=14):
        """Light and upright; the near arm swings against the near leg. The umbrella points ahead: trailing behind, its white looks like a third leg."""
        w = 2 * pi * f / 8
        return {**super().run_pose(f, lean), 'head': (0, 1), 'shoulders': (-1.5, 1.5), 'near_arm': (-14 - 30 * cos(w), 58), 'far_arm': (20 + 14 * cos(w), 66), 'blade': 104 - 5 * cos(w), 'grip': 6}


MOVES = Small
