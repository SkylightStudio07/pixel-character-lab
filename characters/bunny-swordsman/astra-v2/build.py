"""Astra V2 duelist, drawn in 128px coordinates with the ring-outline kit."""
from math import atan2, cos, hypot, radians, sin, sqrt
from pathlib import Path
import sys

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parents[1] / "asuna" / "claude"))
import dot

dot.SIZE = 128
PAL = {
    'k': '#000000', 'w': '#ffffff', 'H': '#eaf4ff', 'i': '#c4d7ed',
    'h': '#a9bcdc', 'l': '#4f6781', 'b': '#6293e2', 'B': '#97cdff',
    't': '#79595a', 'T': '#533638', 'p': '#ff857d', 's': '#ffd4c6',
    'g': '#cecece', 'd': '#e6ad99', 'a': '#e9bc82', 'v': '#385387',
    'j': '#4b70b2',  # Jacket midtone
    'm': '#849bc1',  # Inner hair and steel bevel
    'r': '#987171',  # Lit brown cloth and leather
    'A': '#a97640', 'G': '#ffe0a3',  # Shaded and lit brass
}
ID = {key: key for key in PAL}
BODY_PIVOT = (68, 72)
# Shoulder / elbow / glove and hip / knee / ankle in the standing drawing.
NEAR_ARM = ((61, 59), (57, 67), (51.5, 66.5))
FAR_ARM = ((73, 60), (77, 66), (85, 64))
LEFT_LEG = ((64, 73), (64, 84), (60.5, 98.5))
RIGHT_LEG = ((72, 74), (73, 84), (73, 99))
BLADE_TIP = (27, 96)


class MappedSprite:
    """Draw the same kit paths in another coordinate frame."""

    def __init__(self, sprite, point):
        self.sprite = sprite
        self.point = point
        self.part = sprite.part

    def path(self, path):
        return [tuple(value for x, y in zip(segment[::2], segment[1::2])
                      for value in self.point(x, y)) for segment in path]

    def fill(self, colour, path):
        self.sprite.fill(colour, self.path(path))

    def shade(self, colour, path):
        self.sprite.shade(colour, self.path(path))

    def glyph(self, x, y, keys, rows):
        x, y = self.point(x, y)
        self.sprite.glyph(round(x), round(y), keys, rows)


def offset(point, delta):
    return point[0] + delta[0], point[1] + delta[1]


def rotation(origin, destination, angle):
    if not angle:
        dx, dy = destination[0] - origin[0], destination[1] - origin[1]
        return lambda x, y: (x + dx, y + dy)
    c, s = cos(angle), sin(angle)

    def point(x, y):
        x, y = x - origin[0], y - origin[1]
        return destination[0] + c * x - s * y, destination[1] + s * x + c * y

    return point


def segment_map(a, b, start, end, fit=False):
    rest_angle = atan2(b[1] - a[1], b[0] - a[0])
    pose_angle = atan2(end[1] - start[1], end[0] - start[0])
    turn = rotation(a, start, pose_angle - rest_angle)
    if not fit:
        return turn
    length_ratio = hypot(end[0] - start[0], end[1] - start[1]) / hypot(b[0] - a[0], b[1] - a[1])
    ux, uy = cos(pose_angle), sin(pose_angle)

    def point(x, y):
        px, py = turn(x, y)
        along = ((px - start[0]) * ux + (py - start[1]) * uy) * (length_ratio - 1)
        return px + ux * along, py + uy * along

    return point


def bend(rest, start, target):
    """Solve a two-bone limb with fixed lengths and its standing bend direction."""
    a, b, c = rest
    if start == a and target == c:
        return rest
    upper, lower = hypot(b[0] - a[0], b[1] - a[1]), hypot(c[0] - b[0], c[1] - b[1])
    dx, dy = target[0] - start[0], target[1] - start[1]
    distance = hypot(dx, dy)
    ux, uy = (dx / distance, dy / distance) if distance else (0, 1)
    reach = max(abs(upper - lower) + .01, min(distance, upper + lower - .01))
    along = (upper * upper - lower * lower + reach * reach) / (2 * reach)
    side = (c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])
    across = sqrt(max(0, upper * upper - along * along)) * (1 if side > 0 else -1)
    joint = offset(start, (ux * along - uy * across, uy * along + ux * across))
    return start, joint, offset(start, (ux * reach, uy * reach))


def mix_points(a, b, weight):
    weight = max(0, min(1, weight))
    return a[0] + (b[0] - a[0]) * weight, a[1] + (b[1] - a[1]) * weight


def leg_map(rest, joints, foot_angle, fit=False, width=1):
    hip, knee, ankle = rest
    upper = segment_map(hip, knee, *joints[:2], fit)
    lower = segment_map(knee, ankle, *joints[1:], fit)
    foot = rotation(ankle, joints[2], radians(foot_angle))

    def point(x, y):
        if width != 1:
            a, b = (hip, knee) if y < knee[1] else (knee, ankle)
            center, _ = mix_points(a, b, (y - a[1]) / (b[1] - a[1]))
            taper = max(0, min(1, (ankle[1] - y) / 5))
            x += (x - center) * (width - 1) * taper
        if y < knee[1] + 2:
            return mix_points(upper(x, y), lower(x, y), (y - knee[1] + 2) / 4)
        return mix_points(lower(x, y), foot(x, y), (y - ankle[1] + 3) / 3)

    return point


def back_hair(right, left):
    with right.part(ink='k'):
        right.fill('h', [(72, 42), (77, 43), (80, 48, 81, 53, 85, 59),
                      (89, 65, 91, 73, 88, 81), (86, 87, 83, 92, 79, 92),
                      (75, 92, 74, 89, 76, 85), (78, 85), (77, 88, 79, 89, 80, 87),
                      (84, 81, 82, 73, 81, 68), (79, 61, 75, 54, 72, 48)])
        right.shade('i', [(75, 42), (82, 49, 83, 57, 87, 62),
                          (92, 71, 91, 79, 88, 85), (86, 90, 81, 94, 77, 93),
                          (81, 89, 88, 78, 85, 69), (83, 59, 77, 52, 75, 42)])
        right.shade('m', [(72, 43), (76, 50, 79, 57, 82, 64),
                          (86, 73, 85, 78, 83, 82), (81, 86, 78, 88, 77, 91),
                          (74, 91), (78, 78), (76, 63), (70, 48)])
    with left.part(ink='k'):
        left.fill('h', [(52, 47), (57, 47), (57, 52, 54, 59, 54, 64),
                      (53, 72, 52, 82, 55, 87), (57, 90, 59, 87, 58, 84),
                      (60, 85), (62, 89, 59, 93, 55, 93), (50, 93, 47, 87, 47, 82),
                      (46, 75, 45, 67, 47, 60), (48, 55, 51, 52, 52, 47)])
        left.shade('i', [(51, 48), (54, 49), (52, 56, 50, 63, 50, 68),
                         (49, 77, 48, 85, 53, 90), (55, 92, 57, 92, 59, 92),
                         (54, 95), (45, 94), (44, 64)])
        left.shade('m', [(55, 52), (59, 54), (56, 69), (55, 83),
                         (61, 82), (63, 92), (58, 92),
                         (55, 89, 51, 84, 51, 79), (51, 66, 53, 64, 55, 52)])

def legs_and_boots(sp, left, right):
    with sp.part(ink='k'):
        left.fill('t', [(63, 68), (65, 68), (66, 70), (67, 72), (68, 73), (68, 77), (67, 77), (67, 80), (66, 80), (66, 83), (65, 83), (65, 87), (64, 87), (64, 90), (63, 90), (63, 93),
                      (62, 93), (62, 94), (59, 94), (59, 93), (60, 93), (60, 85), (61, 85), (61, 73), (62, 73), (62, 69), (63, 69)])
        left.shade('r', [(61, 73), (67, 73), (67, 78), (65, 82), (63, 84), (60, 84)])
        left.shade('T', [(66, 77), (69, 76), (69, 94), (61, 95),
                         (61, 90), (63, 85), (63, 83), (65, 80)])
        right.fill('t', [(71, 69), (73, 69), (74, 70), (74, 72), (75, 72), (75, 75), (76, 75), (76, 80), (75, 80), (75, 83), (74, 83), (74, 95), (71, 95), (71, 92), (70, 92), (70, 86),
                      (71, 86), (71, 81), (70, 80), (70, 78), (69, 78), (69, 74), (70, 73), (71, 72)])
        right.shade('r', [(69, 74), (72, 74), (74, 77), (74, 82), (70, 84), (69, 81)])
        right.shade('T', [(75, 76), (77, 76), (77, 96), (72, 96),
                          (72, 88), (71, 84), (73, 81)])
    with sp.part(ink='k', soft='T', over=('t', 'T')):
        left.fill('T', [(59,88),(65,88),(63,94),(61,99),(62,101),(62,103),
                      (57,103),(57,100),(59,97)])
        right.fill('T', [(70,89),(75,89),(74,97),(75,100),(77,101),(77,103),
                      (71,103),(71,100)])
        left.shade('t', [(59,89),(63,89),(62,94),(60,98),(59,101),(57,101)])
        right.shade('t', [(70,89),(73,89),(73,101),(71,101)])
        left.shade('i', [(56,100),(63,100),(63,102),(56,102)])
        right.shade('i', [(72,100),(78,100),(78,102),(72,102)])
        left.shade('H', [(56,100),(60,100),(60,102),(56,102)])
        right.shade('H', [(72,100),(75,100),(76,102),(72,102)])
    with sp.part(ink='k', soft='T', over=('t', 'T')):
        left.fill('w', [(59,92),(64,93),(63,95),(58,94)])
        right.fill('i', [(70,93),(75,92),(75,94),(71,95)])
        left.shade('i', [(62,92),(65,92),(64,96),(62,96)])
        right.shade('H', [(70,92),(73,92),(73,95),(70,95)])


def far_arm(sp, upper, lower, glove):
    with sp.part(ink='k'):
        upper.fill('j', [(71,58),(74,58),(77,63),(78,66),(75,68),(73,64)])
        upper.shade('b', [(72,58),(75,58),(77,62),(75,63),(73,61)])
        upper.shade('v', [(72,62),(74,63),(76,65),(79,64),(79,68),(74,69)])
        lower.fill('s', [(75,65),(78,64),(80,65),(84,63),(85,66),(79,69),(76,69)])
        lower.shade('d', [(75,67),(79,67),(85,64),(86,68),(78,70)])
        glove.fill('T', [(81,64),(83,63),(84,61),(85,61),(85,63),
                      (88,62),(89,63),(87,65),(85,66),(83,67)])
        glove.shade('t', [(81,63),(86,60),(90,61),(90,64),(85,65),(82,66)])
        glove.shade('r', [(83,61),(86,61),(86,64),(83,64)])


def uniform(sp):
    with sp.part(ink='k'):
        sp.fill('d', [(65,53),(71,53),(70,58),(68,59),(65,56)])
    # Flared jacket skirts split over the original tights.
    with sp.part(ink='k'):
        sp.fill('v', [(63,66),(72,66),(74,69),(77,76),(72,77),
                      (70,75),(68,77),(61,78),(58,76)])
        sp.shade('j', [(63,67),(70,67),(68,73),(65,77),(58,77)])
        sp.shade('b', [(62,69),(66,69),(65,72),(61,76),(58,76)])
        sp.shade('j', [(71,70),(74,71),(77,76),(73,77),(72,74)])
        sp.shade('i', [(58,74),(62,76),(67,75),(65,77),(60,78),(58,77)])
        sp.shade('h', [(71,75),(76,74),(78,75),(78,77),(72,77)])
    with sp.part(ink='k', soft='v', over=('v','j','b')):
        sp.fill('b', [(62,57),(65,55),(71,55),(74,58),(74,62),(72,65),
                      (72,68),(69,70),(63,69),(62,65),(60,63)])
        sp.shade('j', [(60,60),(63,59),(66,63),(70,62),(74,58),(75,62),
                       (72,66),(72,69),(61,70)])
        sp.shade('v', [(60,61),(62,61),(65,64),(64,67),(61,68)])
        sp.shade('v', [(74,59),(75,61),(74,65),(69,67),(70,64),(72,62)])
        sp.fill('w', [(64,56),(67,56),(69,57),(71,55),(73,57),
                      (73,60),(70,61),(67,64),(65,63),(66,60)])
        sp.shade('H', [(63,57),(65,56),(67,57),(68,59),(67,61),(65,61)])
        sp.shade('i', [(65,62),(68,62),(71,60),(74,59),(74,62),(67,65),(65,65)])
        sp.fill('T', [(62,66),(72,65),(73,67),(64,69),(62,68)])
        sp.shade('t', [(62,66),(72,65),(72,66),(64,68),(62,68)])
        sp.glyph(67,66,ID,'GGa\nAAa')


def head(sp, blink=False, ears=None):
    # Separate ear rings leave a narrow gap between the upright ears.
    left_ear, right_ear = ears or (sp, sp)
    with left_ear.part(ink='k', dy=2):
        left_ear.fill('w', [(63,21),(64,21),(64,40),(59,40),(60,29),(61,24)])
        left_ear.shade('p', [(62,27),(63,27),(63,39),(61,39)])
    with right_ear.part(ink='k', dy=2):
        right_ear.fill('w', [(68,21),(69,21),(72,27),(73,38),(69,40),(68,33)])
        right_ear.shade('p', [(69,26),(70,27),(72,37),(70,39)])
    # Ink separates the front locks from the long back locks. The face glyph
    # overlays the fringe below, preserving its soft edge against the skin.
    with sp.part(ink='k'):
        sp.fill('H', [(53,44),(55,41),(58,39),(60,39),(62,37),(65,38),
                      (68,36),(69,37),(73,38),(75,39),(77,42),(78,47),(77,50),
                      (78,54),(76,53),(76,57),(74,55),(73,59),(72,55),
                      (64,55),(62,57),(62,60),(60,58),(59,54),(57,55),
                      (57,50),(54,53),(55,48),(52,50)])
        sp.shade('i', [(51,45),(55,41),(61,39),(58,43),(56,45),(54,49),(51,51)])
        sp.shade('h', [(73,39),(77,41),(79,49),(78,57),(75,57),(75,48),(74,45)])
        sp.shade('i', [(55,49),(61,45),(67,40),(66,44),(63,47),
                       (60,49),(59,53),(58,55),(56,54)])
        sp.shade('i', [(66,47),(69,43),(73,39),(73,43),(71,46),(69,48),(66,49)])
        sp.shade('h', [(59,54),(61,52),(62,53),(63,60),(59,59)])
    # A blue ribbon at one ear echoes the witch's hair ornaments.
    with sp.part(ink='k', soft='l', over=('H','i','w')):
        sp.glyph(57,38,ID,"""
            .Bb....
            .BBb.Bb
            ..bbbBb
            ...bB..
        """)
    with sp.part():
        eyes = ('lllllsssllll', '.lgbbsssbgl.', '.swBBsssBw..')
        if blink:
            eyes = ('.l..lsssll..', '..llssssssl.', '.ssssssssss.')
        face = ('.....s..s...', 'l..sss..ss.l', '.lllss.ssll.', *eyes,
                '.ssssssddd..', '.sssspppdd..', '.k.ssppddk..', '.k.....kkk..')
        sp.glyph(62, 46, ID, '\n'.join(face))


def sword(sp):
    # One bright cutting edge runs from the ricasso to the needle tip.
    with sp.part(ink='k'):
        sp.fill('m', [(45,71),(49,74),(47,77),(33,91),BLADE_TIP,(30,89)])
        sp.shade('i', [(43,74),(48,74),(47,77),(42,81),(41,79)])
        sp.shade('w', [(48,73),(50,73),(47,78),(26,97),(29,91),(36,85)])
    with sp.part(ink='k'):
        sp.fill('v', [(45,72),(54,62),(56,64),(48,74)])
        sp.shade('B', [(45,70),(46,69),(50,71),(49,72)])
        sp.fill('a', [(53,62),(55,61),(57,63),(56,65),(54,65)])
        sp.shade('A', [(54,64),(56,62),(58,63),(57,65),(54,66)])
        sp.fill('a', [(42,68),(44,68),(45,70),(49,73),(52,73),
                      (51,75),(49,75),(44,72),(42,71)])
        sp.shade('A', [(42,71),(45,71),(49,74),(52,74),(52,76),(48,76),(42,72)])
        sp.shade('G', [(42,68),(44,68),(45,70),(42,70)])


def near_arm(sp, upper, lower, glove):
    with sp.part(ink='k'):
        upper.fill('j', [(61,57),(64,58),(64,61),(60,66),(58,68),
                      (55,67),(56,64),(59,60)])
        upper.shade('b', [(60,58),(63,58),(63,61),(59,65),(56,65),(57,62)])
        upper.shade('v', [(61,62),(65,59),(64,64),(58,69),(56,68),(58,65)])
        lower.fill('s', [(57,63),(60,65),(58,69),(55,70),(51,68),(52,65),(55,66)])
        lower.shade('d', [(52,67),(59,68),(57,71),(51,69)])
        glove.fill('T', [(49,64),(52,64),(54,65),(55,66),(53,69),
                      (51,69),(49,68),(48,67)])
        glove.shade('t', [(48,64),(52,64),(54,66),(52,68),(49,67)])
        glove.shade('r', [(49,64),(52,64),(53,66),(49,66)])
    with upper.part(ink='k', soft='v', over=('b','j','v')):
        upper.fill('w', [(59,58),(62,56),(64,57),(64,60),(62,61),(57,62)])
        upper.shade('H', [(57,60),(61,59),(64,57),(64,60),(61,62),(57,62)])
        upper.shade('i', [(57,62),(61,60),(64,59),(65,60),(62,62),(56,63)])


def arm_maps(sp, rest, joints, glove_angle=None, fit=False):
    shoulder, elbow, hand = rest
    upper = segment_map(shoulder, elbow, *joints[:2], fit)
    lower = segment_map(elbow, hand, *joints[1:], fit)
    glove = lower if glove_angle is None else rotation(hand, joints[2], glove_angle)
    return (MappedSprite(sp, upper), MappedSprite(sp, lower), MappedSprite(sp, glove))


RIGHT_LOCK = ((75, 44), (84, 67), (80, 91))
LEFT_LOCK = ((53, 48), (49, 69), (55, 92))


def lock_map(rest, posed):
    """Bend the painted lock along three traced anchors."""
    def point(x, y):
        index = int(y >= rest[1][1])
        a, b = rest[index:index + 2]
        c, d = posed[index:index + 2]
        t = max(0, min(1, (y - a[1]) / (b[1] - a[1])))
        old_x, old_y = mix_points(a, b, t)
        new_x, new_y = mix_points(c, d, t)
        return x + new_x - old_x, y + new_y - old_y

    return point


def swept_lock_map(anchors):
    """Carry the left lock's width around the bends of a fast hair swing."""
    frames = (48, 61, 76, 90)
    padded = (anchors[0], *anchors, anchors[-1])
    segments = [anchors[0]]
    for previous, start, end, following in zip(padded, padded[1:], padded[2:], padded[3:]):
        control_a = tuple(s + (e - p) / 6 for p, s, e in zip(previous, start, end))
        control_b = tuple(e - (f - s) / 6 for s, e, f in zip(start, end, following))
        segments.append((*control_a, *control_b, *end))
    curve = dot.flatten(segments, steps=12)

    def point(x, y):
        section = int(y >= frames[1]) + int(y >= frames[2])
        start, end = frames[section:section + 2]
        along = max(0, min(36, 12 * (section + (y - start) / (end - start))))
        i = min(35, int(along))
        px, py = mix_points(curve[i], curve[i + 1], along - i)
        a, b = LEFT_LOCK[:2] if y < LEFT_LOCK[1][1] else LEFT_LOCK[1:]
        center, _ = mix_points(a, b, (y - a[1]) / (b[1] - a[1]))
        ax, ay = curve[max(0, i - 1)]
        bx, by = curve[min(36, i + 2)]
        dx, dy = bx - ax, by - ay
        length = hypot(dx, dy)
        cross = x - center
        tip = min(0, y - frames[0]) + max(0, y - frames[-1])
        return px + (dy * cross + dx * tip) / length, py + (-dx * cross + dy * tip) / length

    return point


def attached_lock(head_map, tail_map, root_end, blend_end):
    """Carry the root with the skull and ease the lower lock into its traced swing."""
    def point(x, y):
        if y <= root_end:
            return head_map(x, y)
        if y >= blend_end:
            return tail_map(x, y)
        weight = (y - root_end) / (blend_end - root_end)
        weight = weight * weight * (3 - 2 * weight)
        return mix_points(head_map(x, y), tail_map(x, y), weight)

    return point


def draw(pose: dict) -> Image.Image:
    """Draw the ready sprite by default. Hand and ankle targets use canvas coordinates."""
    sp = dot.Sprite(PAL)
    dx, dy, tilt = pose.get('body', (0, 0, 0))
    torso_turn = rotation(BODY_PIVOT, offset(BODY_PIVOT, (dx, dy)), radians(tilt))
    width = pose.get('torso_width', 1)

    def body(x, y):
        return torso_turn(BODY_PIVOT[0] + (x - BODY_PIVOT[0]) * width, y)

    neck_x, neck_y = body(68, 54)
    head_dx, head_dy = offset((round(neck_x) - 68, round(neck_y) - 54),
                              pose.get('head', (0, 0)))
    head_dx, head_dy = pose.get('head_offset', (head_dx, head_dy))
    head_pivot = (66, 47)
    head_tilt = pose.get('head_tilt', 0)
    head_map = rotation(head_pivot, offset(head_pivot, (head_dx, head_dy)), radians(head_tilt))
    ear_pivot = (66, 38)
    ear_angle = radians(head_tilt + pose.get('ear_tilt', 0))
    ear_base = head_map(*ear_pivot)
    ears = (
        MappedSprite(sp, rotation(ear_pivot, ear_base, ear_angle)),
        MappedSprite(sp, rotation(ear_pivot, offset(ear_base, (pose.get('ear_spread', 0), 0)), ear_angle)),
    )
    sway_x, sway_y = pose.get('hair', (0, 0))

    def hair_map(sway_scale):
        def point(x, y):
            weight = sway_scale * max(0, (y - 52) / 40) ** 1.2
            head_x, head_y = head_map(x, y)
            return head_x + sway_x * weight, head_y + sway_y * weight

        return point

    hip_offset = pose.get('hips', (0, 0))
    left = pose.get('left_leg') or bend(LEFT_LEG, offset(body(*LEFT_LEG[0]), hip_offset),
                                       pose.get('left_ankle', LEFT_LEG[2]))
    right = pose.get('right_leg') or bend(RIGHT_LEG, offset(body(*RIGHT_LEG[0]), hip_offset),
                                         pose.get('right_ankle', RIGHT_LEG[2]))
    near = pose.get('sword_arm') or bend(NEAR_ARM, body(*NEAR_ARM[0]),
                                        pose.get('sword_hand', body(*NEAR_ARM[2])))
    far = pose.get('free_arm') or bend(FAR_ARM, body(*FAR_ARM[0]),
                                      pose.get('free_hand', body(*FAR_ARM[2])))
    angle = radians(pose.get('sword', 0) % 360)

    lock_right, lock_left = hair_map(.78), hair_map(1)
    if locks := pose.get('hair_locks'):
        right_anchors, left_anchors = locks
        lock_right = attached_lock(head_map, lock_map(RIGHT_LOCK, right_anchors), 50, 67)
        left_sweeps = len(left_anchors) == 4
        left_tail = swept_lock_map(left_anchors) if left_sweeps else lock_map(LEFT_LOCK, left_anchors)
        lock_left = attached_lock(head_map, left_tail, 52, 65 if left_sweeps else 69)
    back_hair(MappedSprite(sp, lock_right), MappedSprite(sp, lock_left))
    left_width, right_width = pose.get('leg_widths', (1, 1))
    legs_and_boots(
        sp,
        MappedSprite(sp, leg_map(LEFT_LEG, left, pose.get('left_foot', 0), 'left_leg' in pose, left_width)),
        MappedSprite(sp, leg_map(RIGHT_LEG, right, pose.get('right_foot', 0), 'right_leg' in pose, right_width)),
    )
    free_maps = arm_maps(sp, FAR_ARM, far, fit='free_arm' in pose)
    if not pose.get('free_in_front'):
        far_arm(sp, *free_maps)
    uniform(MappedSprite(sp, body))
    head(MappedSprite(sp, head_map), pose.get('blink', False), ears)
    if pose.get('free_in_front'):
        far_arm(sp, *free_maps)
    sword(MappedSprite(sp, rotation(NEAR_ARM[2], near[2], angle)))
    near_arm(sp, *arm_maps(sp, NEAR_ARM, near, angle, 'sword_arm' in pose))
    return sp.image()


if __name__ == '__main__':
    output = HERE / 'out'
    output.mkdir(exist_ok=True)
    draw({}).save(output / 'standing.png')
