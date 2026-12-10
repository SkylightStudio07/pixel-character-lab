"""Snap slash for sol-v2 at 60 fps, built on gen/snap_attack.py.
Usage: snap_slash.py [--long]   (default: short recovery straight back to ready)
Writes out/snap-slash{,-long}/NN.png, .gif and -strip.png."""
import sys
from math import atan2, cos, hypot, radians, sin
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'gen'))
from anim import ATTACK
from build import BACK_LEG, FREE_ARM, FRONT_LEG, PALETTE, SWORD_ARM, draw, offset, place_part, reach
from snap_attack import Crescent, Recovery, render, save

SIZE = (256, 176)            # the crescent is bigger than the character
AT = (40, 40)                # where the 128x128 sprite sits
STRIKE = 12

# --- blade sweep: from the high guard to the cut, extended back over the head --------------------
REST_TIP, REST_HAND = (102, 97), SWORD_ARM[-1]
REACH = hypot(REST_TIP[0] - REST_HAND[0], REST_TIP[1] - REST_HAND[1])
REST_ANGLE = atan2(REST_TIP[1] - REST_HAND[1], REST_TIP[0] - REST_HAND[0])
GUARD, CUT = ATTACK[3], ATTACK[4]
HAND0, HAND1 = GUARD['sword_arm'][-1], CUT['sword_arm'][-1]
A0 = REST_ANGLE + radians(GUARD['sword_angle'])
TURN = radians(CUT['sword_angle'] - GUARD['sword_angle'])
T0, T1 = -1.25, 1.12


def point(t, r):
    k = min(1, max(0, t))
    hx, hy = HAND0[0] + k * (HAND1[0] - HAND0[0]), HAND0[1] + k * (HAND1[1] - HAND0[1])
    a = A0 + t * TURN
    return round(AT[0] + hx + r * cos(a)), round(AT[1] + hy + r * sin(a))


def u(t):
    return (t - T0) / (T1 - T0)


def outer(t):     # tip path, swollen in the middle, landing on the blade tip
    return REACH * (1.08 + .55 * max(0.0, sin(3.1416 * min(1.0, u(t)) ** .85)) ** .8)


def inner(t):     # thin tail, thick body, closes to a point at the head
    x = u(t)
    return outer(t) - REACH * .95 * min(x * 1.4, 1) ** 1.3 * min((1 - x) * 7, 1)


# --- pose resolve: every value draw() would otherwise derive ---------------------------------------
def resolve(p):
    body = p.get('body', (0, 0)); lean = p.get('lean', 0); ts = p.get('torso_scale', (1, 1))
    hips = p.get('hips', body)
    torso = place_part((67, 71), offset((67, 71), body), radians(lean), ts)
    nx, ny = torso(67, 56)
    tilt = p.get('head_tilt', 0)
    return dict(
        body=body, hips=hips, lean=lean, torso_scale=ts,
        head=p.get('head', (round(nx - 67), round(ny - 56))), head_tilt=tilt, head_scale=p.get('head_scale', (1, 1)),
        sword_angle=p.get('sword_angle', 0),
        sword_arm=p.get('sword_arm') or reach(SWORD_ARM, torso(*SWORD_ARM[0]), p.get('sword_hand', offset(SWORD_ARM[2], body))),
        free_arm=p.get('free_arm') or reach(FREE_ARM, torso(*FREE_ARM[0]), p.get('free_hand', offset(FREE_ARM[2], body))),
        back_leg=p.get('back_leg') or reach(BACK_LEG, offset(BACK_LEG[0], hips), p.get('back_ankle', BACK_LEG[2])),
        front_leg=p.get('front_leg') or reach(FRONT_LEG, offset(FRONT_LEG[0], hips), p.get('front_ankle', FRONT_LEG[2])),
        foot_angles=p.get('foot_angles', (0, 0)), leg_widths=p.get('leg_widths', (1, 1)),
        locks=p.get('locks', (((0, 0), (0, 0), (0, 0)), ((0, 0), (0, 0), (0, 0)))),
        ear_tilt=p.get('ear_tilt', tilt), ear_shift=p.get('ear_shift', 0), face_shift=p.get('face_shift', 0))


SHORT_KEYS = [(12, ATTACK[4]), (16, ATTACK[5]), (26, ATTACK[6]), (36, ATTACK[12]), (46, ATTACK[13])]
LONG_KEYS = [(12, ATTACK[4]), (16, ATTACK[5]), (25, ATTACK[6]), (33, ATTACK[7]), (43, ATTACK[9]),
             (50, ATTACK[10]), (57, ATTACK[11]), (64, ATTACK[12]), (72, ATTACK[13])]


def main():
    long = '--long' in sys.argv
    recovery = Recovery(LONG_KEYS if long else SHORT_KEYS, resolve, lagged=('locks',), lag=3)
    frames = render(draw, ATTACK[0], recovery, Crescent(point, T0, T1, outer, inner), strike=STRIKE,
                    size=SIZE, sprite_at=AT, accent=PALETTE['B'], white=PALETTE['w'])
    name = 'snap-slash-long' if long else 'snap-slash'
    save(frames, HERE / 'out', name, strike=STRIKE)
    print(name, len(frames), 'frames')


if __name__ == '__main__':
    main()
