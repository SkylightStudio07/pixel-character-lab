"""Render the idle loop and the one-shot forward slash as numbered PNGs."""

import argparse
import sys
from pathlib import Path

from PIL import Image

sys.dont_write_bytecode = True
from build import draw


IDLE = [
    {},
    dict(sway=(0.6, 0.4), sword_angle=-2),
    dict(body=(0, -1), hips=(0, -0.25), head=(0, 0), sway=(1, 0.8),
         sword_hand=(86, 68), sword_angle=-3),
    dict(body=(0, -1), hips=(0, -0.25), sway=(0.9, 1), sword_hand=(86, 68), sword_angle=-2),
    dict(body=(0, -1), hips=(0, -0.25), sway=(0.2, 0.5), sword_hand=(86.5, 68)),
    dict(head=(0, -1), sway=(-0.6, -0.3), sword_hand=(86.5, 69), sword_angle=2),
    dict(sway=(-1, -0.8), sword_angle=1, blink=True),
    dict(sway=(-0.5, -0.6)),
]


LUNGE = dict(
    body=(5, 7), lean=16, torso_scale=(1, .95),
    head=(10, 10), head_tilt=2, ear_tilt=17, ear_shift=1, face_shift=1, swept_head=True,
    sword_arm=((72, 67), (78, 74), (90, 75)), sword_angle=-78,
    free_arm=((76, 68), (84, 71), (89, 74)),
    back_leg=((67.5, 78), (64.5, 89), (54.5, 96)),
    front_leg=((75, 78), (84.5, 86), (83.5, 96)),
    foot_angles=(8, 0), leg_widths=(1.28, 1.32),
)
LUNGE_FAR_LOCK = ((0, 0), (-25, 0), (-15, -8))

# One pose per entry in underlay/SELECT.txt. Joints are shoulder/elbow/fist
# or hip/knee/ankle, in 128x128 sprite coordinates.
ATTACK = [
    {},  # 06: Ready
    dict(sword_arm=((73, 60), (80, 64), (87.5, 66.5)), sword_angle=-12,
         free_arm=((60, 60), (55, 67), (55.5, 73)),
         back_leg=((64, 71), (64.5, 83), (61.5, 95)),
         front_leg=((72, 71), (76, 83), (72.5, 96))),  # 07: Wind-up
    dict(body=(0, 1), lean=3, head=(1, 1), head_tilt=2, sword_angle=-120,
         sword_arm=((74, 60), (81, 60), (87.5, 55)), free_arm=((60, 60), (56, 62), (54.5, 67)),
         back_leg=((64, 72), (64, 84), (61.5, 95)), front_leg=((72, 72), (79, 82), (75, 92)),
         foot_angles=(0, 39), locks=(((-1, -1), (-4, 0), (-3, -4)), ((0, 0), (-2, -1), (-1, -1)))),  # 08: Raise
    dict(body=(3.5, 4), lean=6, head=(5, 4), head_tilt=2, ear_tilt=1, ear_shift=1, sword_angle=-165,
         sword_arm=((77, 62), (85, 60), (88, 54.5)), free_arm=((67, 61), (76, 61), (85, 58)),
         back_leg=((66, 75), (65.5, 85), (60.5, 95)), front_leg=((75, 75), (85.5, 81.5), (79.5, 93)),
         foot_angles=(7, 21), leg_widths=(1.15, 1.28),
         locks=(((-1, -3), (-10, -4), (-8, -6)), ((0, 0), (-15, -2), (1, -7)))),  # 09: High guard
    dict(LUNGE, body=(3.5, 8.5), lean=12, torso_scale=(1.08, .95),
         head=(11.5, 10), head_tilt=0, ear_tilt=0, sword_angle=-81,
         sword_arm=((72, 66), (78, 75), (90.5, 74.5)), free_arm=((77.5, 69), (85.5, 70.5), (89.5, 74)),
         back_leg=((68, 79.5), (66.5, 90.5), (56, 96)), front_leg=((76.5, 76.5), (87.5, 89), (83.5, 96)),
         foot_angles=(11, 0), leg_widths=(1.11, 1.31),
         locks=(((-3.5, -9.5), (-19, -5), (-17.5, -13)), ((0, 0), (-26.5, 1.5), (-14, -11.5)))),  # 10: Slash
    dict(LUNGE, locks=(((-4, -8), (-19, -5), (-20, -13)), LUNGE_FAR_LOCK)),  # 11: Follow-through
    dict(LUNGE, body=(2.5, 6.5), lean=9, torso_scale=(1.08, .87),
         head=(8.5, 10), ear_tilt=19, ear_shift=2.5,
         sword_arm=((72, 67), (78, 74), (91, 75)), free_arm=((76, 67.5), (84, 71), (90, 74)),
         back_leg=((66, 78), (66, 91), (56.5, 96)), front_leg=((77.5, 79), (87.5, 89), (83.5, 96)),
         leg_widths=(1.16, 1.2),
         locks=(((.5, -4), (-14, -5), (-27.5, -15)), ((4, -.5), (-26, -1), (-19.5, -8)))),  # 12: Hair snaps back
    dict(LUNGE, locks=(((-1, -6), (-11, 0), (-7, -6)), ((0, 0), (-25, 0), (-12, -5)))),  # 16: Hold
    dict(LUNGE, head_tilt=3, ear_tilt=18,
         locks=(((-2, -5), (-10, 0), (-8, -6)), ((0, 0), (-24, 0), (-12, -6)))),  # 24: Hold
    dict(LUNGE, body=(5, 5), lean=13, head=(10, 8), head_tilt=2,
         sword_arm=((72, 66), (78, 73), (90, 72.5)), sword_angle=-96,
         free_arm=((75, 67), (82, 70), (87, 74)),
         back_leg=((67.5, 78), (65.5, 90), (55.5, 96)), front_leg=((75, 78), (85.5, 87), (83.5, 96)),
         locks=(((-2, -7), (-14, 0), (-10, -8)), ((0, 0), (-20, -1), (-15, -10)))),  # 26: Lift out
    dict(body=(3, 4), lean=11, torso_scale=(.95, .96), head=(6, 6), head_tilt=2, ear_tilt=15,
         ear_shift=1, face_shift=1, swept_head=True,
         sword_arm=((75, 62), (83, 65), (88, 62)), sword_angle=-126,
         free_arm=((66, 62), (68, 69), (76, 74)),
         back_leg=((66, 76), (63, 88), (57.5, 96)), front_leg=((74, 76), (82, 85), (80, 96)),
         foot_angles=(8, 0), leg_widths=(1.21, 1.23), locks=(((-1, -6), (-13, -1), (-12, -8)),
                                    ((0, 0), (-14, -1), (-15, -6)))),  # 27: Recover
    dict(body=(2, 2), lean=5, head=(3, 3), head_tilt=2, ear_tilt=14,
         sword_arm=((74, 61), (83, 60), (88, 53)), sword_angle=-161,
         free_arm=((63, 62), (61, 67), (65, 72)),
         back_leg=((65, 73), (65, 84), (61.5, 95)), front_leg=((73, 73), (75, 83), (75.5, 96)),
         leg_widths=(1.15, 1.15), locks=(((-1, -3), (-2, -3), (-18, -4)),
                                        ((0, 0), (-15, -3), (-14, -7)))),  # 28: High recovery
    dict(body=(0, 1), head=(1, 1), head_tilt=2, sword_angle=-59,
         sword_arm=((73, 60), (80, 65), (86, 65.5)), free_arm=((60, 61), (55, 67), (56, 75)),
         back_leg=((64, 72), (64, 83), (61.5, 95)), front_leg=((72, 72), (75, 84), (72.5, 96)),
         locks=(((0, 0), (0, 1), (-10, -5)), ((0, 0), (-1, -1), (-3, -3)))),  # 29: Lower to ready
    {},  # 31: Standing, ready to re-enter idle
]

IDLE_MS = (300, 190, 160, 160, 220, 180, 80, 190)
ATTACK_MS = (100, 85, 75, 100, 40, 50, 65, 140, 100, 80, 75, 75, 75, 160)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--timed-gifs', action='store_true', help='also export GIFs with playback timing')
    args = parser.parse_args()
    out = Path(__file__).resolve().parent / 'out'
    for name, poses, durations in (('idle', IDLE, IDLE_MS), ('attack', ATTACK, ATTACK_MS)):
        directory = out / name
        directory.mkdir(parents=True, exist_ok=True)
        preview_frames = []
        for index, pose in enumerate(poses):
            frame = draw(pose)
            frame.save(directory / f'{index:02}.png')
            if args.timed_gifs:
                backdrop = Image.new('RGB', frame.size, (146, 160, 211))
                backdrop.paste(frame, mask=frame.getchannel('A'))
                preview_frames.append(backdrop.resize((640, 640), Image.Resampling.NEAREST))
        if args.timed_gifs:
            playback = {'loop': 0} if name == 'idle' else {}
            preview_frames[0].save(out / f'{name}.gif', save_all=True, append_images=preview_frames[1:],
                                   duration=durations, **playback)


if __name__ == '__main__':
    main()
