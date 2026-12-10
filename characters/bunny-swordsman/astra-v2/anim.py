"""Render the duelist's ready loop and single slash as numbered PNGs."""
import sys

from PIL import Image

sys.dont_write_bytecode = True
from build import HERE, draw


IDLE = (
    {},
    {'hair': (1, 0), 'sword_hand': (51.5, 67), 'sword': 1},
    {'body': (0, 1, 0), 'hips': (0, -.85), 'head': (0, -1), 'hair': (2, 0),
     'sword_hand': (52, 67.5), 'sword': 2},
    {'body': (0, 1, 0), 'hips': (0, -.85), 'hair': (2, 0),
     'sword_hand': (52, 67.5), 'sword': 2},
    {'body': (0, 1, 0), 'hips': (0, -.85), 'hair': (1, 0),
     'sword_hand': (52, 67.5), 'sword': 1, 'blink': True},
    {'head': (0, 1), 'sword_hand': (52, 67), 'sword': 1},
    {'hair': (-1, 0), 'sword_hand': (51, 66.5)},
    {'hair': (-1, 0)},
)

LUNGE = dict(
    body=(-1, 6, 8), torso_width=.94, head_offset=(6, 7), head_tilt=4, ear_tilt=10, ear_spread=1,
    left_leg=((65.5, 79), (62, 89), (57.5, 101.5)),
    right_leg=((73, 79), (79, 87), (74, 99)),
    left_foot=4, leg_widths=(1.39, 1.4),
    sword_arm=((68, 65), (74, 69), (82, 70.5)), sword=-177,
    free_arm=((74, 64), (75, 72), (79, 72)), free_in_front=True,
)
TUCKED_LOCK = ((72, 48), (56, 70), (61, 82))

# SELECT.txt order. Explicit joints are in sprite space, after removing
# the underlay's 16 px of left padding.
ATTACK = (
    {},  # 00: Ready
    dict(body=(0, 1, -3), head_offset=(0, 0), head_tilt=2, sword=20,
         sword_arm=((60, 59), (56, 66), (51, 69)),
         free_arm=((73, 59), (76, 65), (79, 73)),
         left_leg=((64, 73), (62, 87), (59, 99)),
         right_leg=((72, 74), (73, 87), (74, 99)),
         hair_locks=(((75, 44), (84, 67), (82, 91)), ((54, 48), (49, 70), (55, 92)))),  # 07
    dict(body=(-1, 1, -5), torso_width=.92, head_offset=(-1, 1), head_tilt=1, sword=53,
         sword_arm=((65, 59), (61, 67), (49, 71)),
         free_arm=((67, 61), (57, 65), (52, 69)), free_in_front=True, leg_widths=(1.1, 1.2),
         left_leg=((62, 74), (59, 86), (58.5, 99)),
         right_leg=((70, 73), (73, 86), (74, 99)),
         hair_locks=(((74, 44), (86, 66), (81, 89)), ((54, 48), (49, 70), (53, 88)))),  # 08
    dict(body=(-3, 3, -3), torso_width=.87, head_offset=(-2, 3), head_tilt=5, ear_tilt=7,
         sword_arm=((61, 62), (53, 62), (48, 55.5)), sword=145,
         free_arm=((66, 62), (56, 63), (49, 58)), free_in_front=True,
         left_leg=((61, 76), (57, 87), (57.5, 99)),
         right_leg=((70, 75), (70.5, 87), (74.5, 99)), leg_widths=(1.16, 1.14),
         hair_locks=(((72, 46), (84, 61), (86, 88)), ((55, 50), (63, 72), (68, 83)))),  # 10
    dict(body=(-3, 5, -4), torso_width=.93, head_offset=(-1, 7), head_tilt=5, ear_tilt=2,
         sword_arm=((59, 61), (54, 61), (50.5, 53)), sword=161,
         free_arm=((66, 63), (57, 59), (50.5, 55.5)), free_in_front=True,
         left_leg=((60, 78), (58.5, 88), (57.5, 100)),
         right_leg=((68, 78), (75, 89), (73.5, 99)), leg_widths=(1.25, 1.26),
         hair_locks=(((73, 49), (88, 70), (98, 84)), ((57, 51), (67, 71), (77, 88)))),  # 12
    # 13: The leading crescent hides the sword and elbow during the turn.
    dict(body=(0, 7, 5), torso_width=1, head_offset=(6, 9), head_tilt=-1, ear_tilt=-8, ear_spread=2,
         sword_arm=((66, 66), (58, 72), (57, 65)), sword=70,
         free_arm=((75, 65), (82, 72), (91, 70)),
         left_leg=((65, 79), (61, 90), (57.5, 101.5)),
         right_leg=((74, 79), (79, 88), (74, 99)), leg_widths=(1.31, 1.39),
         hair_locks=(((76, 50), (77, 64), (87, 76)), ((61, 49), (53, 61), (58, 76)))),
    dict(LUNGE, body=(-2, 7, 6), head_offset=(6, 9), head_tilt=-1, ear_tilt=-12, ear_spread=2,
         sword_arm=((68, 67), (76, 71), (85, 73.5)), sword=-125,
         free_arm=((73, 67), (78, 74), (82.5, 75)),
         hair_locks=(((72, 48), (58, 65), (58, 78)),
                     ((61, 47), (51, 55), (38, 60), (40, 78)))),  # 14
    dict(LUNGE, head_offset=(6, 7), head_tilt=-1, ear_tilt=-9, ear_spread=2,
         sword_arm=((68, 65), (75, 70), (84, 70)), sword=-157,
         hair_locks=(((72, 48), (54, 68), (56, 80)), ((62, 47), (51, 57), (34, 62), (31, 75)))),  # 15
    dict(LUNGE, hair_locks=(TUCKED_LOCK, ((62, 45), (56, 55), (51, 76), (37, 79)))),  # 17
    dict(LUNGE, hair_locks=(TUCKED_LOCK, ((62, 45), (55, 54), (45, 71), (40, 88)))),  # 22
    dict(LUNGE, head_offset=(6.5, 7), body=(-1.5, 6, 10), head_tilt=5, ear_tilt=16,
         sword_arm=((68, 66), (72, 73), (77.5, 78.5)), sword=-132,
         free_arm=((73, 63), (76, 70), (79, 73)),
         hair_locks=(((72, 48), (63, 68), (65, 83)), ((60, 46), (43, 66), (44, 87)))),  # 28
    dict(body=(-1.5, 6, 6), torso_width=.94, head_offset=(5.5, 6), head_tilt=7, ear_tilt=4, ear_spread=1,
         sword_arm=((64, 63), (63.5, 72), (66, 79.5)), sword=-75,
         free_arm=((73, 63), (72, 70), (78.5, 72)), free_in_front=True, leg_widths=(1.22, 1.25),
         left_leg=((63, 79), (60, 89), (57, 100)),
         right_leg=((72, 79), (77, 88), (74, 99)),
         hair_locks=(((75, 48), (65, 68), (61, 81)), ((59, 47), (44, 67), (49, 87)))),  # 29
    dict(body=(0, 1, 2), head_offset=(0, 1), head_tilt=2, ear_tilt=6,
         sword_arm=((61, 60), (56, 66), (50.5, 67.5)), sword=1,
         free_arm=((73, 61), (78, 69), (84, 66)),
         left_leg=((64, 74), (62, 85), (59, 99)),
         right_leg=((72, 74), (73, 87), (73, 99)),
         hair_locks=(((75, 43), (81, 65), (77, 89)), ((54, 47), (42, 70), (49, 86)))),  # 31
    {},  # 36: Standing, ready for idle
)
ATTACK_MS = (150, 90, 95, 100, 85, 50, 55, 65, 105, 135, 85, 85, 100, 170)


def main():
    (HERE / 'out').mkdir(exist_ok=True)
    draw({}).save(HERE / 'out' / 'standing.png')
    for name, poses in (('idle', IDLE), ('attack', ATTACK)):
        output = HERE / 'out' / name
        output.mkdir(parents=True, exist_ok=True)
        for frame, pose in enumerate(poses):
            draw(pose).save(output / f'{frame:02}.png')


def write_attack_gif():
    """Replace the shared preview's looping GIF with a timed one-shot."""
    frames = []
    for frame in range(len(ATTACK)):
        with Image.open(HERE / 'out' / 'attack' / f'{frame:02}.png') as sprite:
            background = Image.new('RGB', sprite.size, (146, 160, 211))
            background.paste(sprite, (0, 0), sprite)
        frames.append(background.resize((640, 640), Image.Resampling.NEAREST))
    frames[0].save(HERE / 'out' / 'attack.gif', save_all=True,
                   append_images=frames[1:], duration=ATTACK_MS)


if __name__ == '__main__':
    if sys.argv[1:] == ['--attack-gif']:
        write_attack_gif()
    else:
        main()
