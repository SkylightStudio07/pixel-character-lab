"""Knife Girl (style B) and exact-silhouette grey mannequin, 128x128 RGBA."""
from math import atan2, cos, hypot, radians, sin, sqrt
from pathlib import Path
import sys

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parents[1] / "asuna" / "claude"))
import dot

dot.SIZE = 128

# 22-colour character palette (all ramps grounded in refs/knife-girl/ref.jpg)
PAL = {
    'k': '#000000',  # 1px outline ink
    'H': '#e5dfd4',  # hair highlight (lit ash-blonde)
    'h': '#cdc3b3',  # hair base (ash-blonde)
    'm': '#a29688',  # hair shadow (cool taupe)
    'o': '#beb7a8',  # halo lit grey-beige
    'O': '#8e877a',  # halo shadow grey-beige
    's': '#f9efea',  # pale porcelain skin
    'd': '#dfcac0',  # skin shadow
    'p': '#e49d9b',  # lip / subtle blush
    'w': '#ffffff',  # eye sclera / blade specular
    'g': '#4ca65a',  # green eye iris base
    'G': '#88db8c',  # green eye iris highlight
    'v': '#4a5363',  # vest lit slate-charcoal
    'u': '#2f3643',  # vest base slate-black
    'V': '#1c212a',  # vest deep shadow, tie, eyepatch, arm band
    'c': '#5c616a',  # cargo trousers lit
    'C': '#40444d',  # cargo trousers base
    'D': '#282b32',  # cargo trousers shadow
    'b': '#504c4b',  # leather / boots / gloves lit
    'B': '#2d2b2d',  # leather / boots / gloves / grip base
    'S': '#bcc4ce',  # brushed steel (blade bevel, buckle, tie clip)
    'M': '#77818f',  # gunmetal (blade spine, guard)
}

# Plain neutral grey palette for the motion-reference mannequin
MANNEQUIN_PAL = {
    'k': '#000000',  # 1px outline ink
    'H': '#9e9e9e',  # short hair cap lit
    'h': '#848484',  # short hair cap base
    'm': '#6b6b6b',  # short hair cap shadow
    'o': '#9e9e9e',
    'O': '#6b6b6b',
    's': '#c8c8c8',  # neutral grey body / skin
    'd': '#a3a3a3',  # neutral grey body shadow
    'p': '#c8c8c8',
    'w': '#d8d8d8',  # blade specular
    'g': '#3a3a3a',  # dark eye dots
    'G': '#3a3a3a',
    'v': '#6e6e6e',  # darker grey vest lit
    'u': '#555555',  # darker grey vest base
    'V': '#3d3d3d',  # darker grey vest shadow
    'c': '#787878',  # darker grey trousers lit
    'C': '#5e5e5e',  # darker grey trousers base
    'D': '#464646',  # darker grey trousers shadow
    'b': '#626262',  # boot / hand lit
    'B': '#484848',  # boot / hand / grip base
    'S': '#b4b4b4',  # knife blade bevel
    'M': '#7a7a7a',  # knife blade spine / guard
}

ID = {key: key for key in PAL}

# Articulated rig anchors in the standing ready pose (128x128 canvas)
BODY_PIVOT = (65, 66)
HEAD_PIVOT = (65, 39)
NEAR_ARM = ((58, 52), (53, 61), (48, 69))   # shoulder, elbow, wrist (knife hand)
FAR_ARM = ((71, 52), (76, 61), (84, 65))    # shoulder, elbow, wrist (guard hand)
LEFT_LEG = ((62, 69), (61, 82), (59, 95))   # hip, knee, ankle (rear/near leg)
RIGHT_LEG = ((69, 69), (71, 82), (73, 95))  # hip, knee, ankle (lead/far leg)


class MappedSprite:
    """Draw kit paths through a 2D coordinate transform."""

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

    def erase(self, path):
        self.sprite.erase(self.path(path))

    def line(self, colour, path, clip=True):
        self.sprite.line(colour, self.path(path), clip=clip)

    def glyph(self, x, y, keys, rows, clip=False):
        x, y = self.point(x, y)
        self.sprite.glyph(round(x), round(y), keys, rows, clip=clip)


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
    """Solve a two-bone limb with fixed bone lengths and standing bend direction."""
    a, b, c = rest
    if start == a and target == c:
        return rest
    upper = hypot(b[0] - a[0], b[1] - a[1])
    lower = hypot(c[0] - b[0], c[1] - b[1])
    dx, dy = target[0] - start[0], target[1] - start[1]
    distance = hypot(dx, dy)
    ux, uy = (dx / distance, dy / distance) if distance else (0, 1)
    reach = max(abs(upper - lower) + 0.01, min(distance, upper + lower - 0.01))
    along = (upper * upper - lower * lower + reach * reach) / (2 * reach)
    side = (c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])
    across = sqrt(max(0, upper * upper - along * along)) * (1 if side > 0 else -1)
    joint = offset(start, (ux * along - uy * across, uy * along + ux * across))
    return start, joint, offset(start, (ux * reach, uy * reach))


def mix_points(a, b, weight):
    weight = max(0.0, min(1.0, weight))
    return a[0] + (b[0] - a[0]) * weight, a[1] + (b[1] - a[1]) * weight


def leg_map(rest, joints, foot_angle=0, fit=False):
    hip, knee, ankle = rest
    upper = segment_map(hip, knee, *joints[:2], fit)
    lower = segment_map(knee, ankle, *joints[1:], fit)
    foot = rotation(ankle, joints[2], radians(foot_angle))

    def point(x, y):
        if y < knee[1] + 2:
            return mix_points(upper(x, y), lower(x, y), (y - knee[1] + 2) / 4)
        return mix_points(lower(x, y), foot(x, y), (y - ankle[1] + 3) / 3)

    return point


def arm_maps(sp, rest, joints, hand_angle=None, fit=False):
    shoulder, elbow, wrist = rest
    upper = segment_map(shoulder, elbow, *joints[:2], fit)
    lower = segment_map(elbow, wrist, *joints[1:], fit)
    hand = lower if hand_angle is None else rotation(wrist, joints[2], hand_angle)
    return MappedSprite(sp, upper), MappedSprite(sp, lower), MappedSprite(sp, hand)


def halo(head_sp):
    """Pale grey-beige tilted halo ring with central oval emblem above/behind the crown."""
    with head_sp.part(ink='k'):
        # Tilted outer ring behind/above crown (y=19..28, x=49..71)
        head_sp.fill('o', [
            (50, 26), (50, 22, 56, 19, 63, 19),
            (69, 19, 73, 21, 72, 24),
            (71, 27, 65, 29, 57, 29),
            (52, 29, 50, 28, 50, 26),
        ])
        head_sp.shade('O', [
            (61, 24), (73, 22), (73, 28), (58, 30), (50, 28), (54, 26),
        ])
        # Cut two clean openings to leave a thin outer ring + central oval emblem
        head_sp.erase([
            (52.5, 25.5), (53, 23, 56, 21.5, 58.5, 21.5),
            (58, 24.5), (56, 26.5, 53.5, 26.8, 52.5, 25.5),
        ])
        head_sp.erase([
            (64.5, 21.3), (68, 21.2, 69.8, 22.3, 69.5, 24.0),
            (68.8, 25.6, 66.2, 26.4, 64.2, 25.8), (64.8, 23.5),
        ])


def back_hair(hair_sp):
    """Layered ash-blonde back hair with feathery flipped tips; roots follow head_map."""
    with hair_sp.part(ink='k'):
        hair_sp.fill('h', [
            (54, 34), (66, 33), (73, 38),
            (75, 46), (76, 52), (74, 57), (76, 60), (72, 61), (70, 56),
            (68, 57), (60, 59),
            (56, 63), (52, 68), (47, 67), (50, 62),
            (46, 60), (50, 55), (47, 52), (51, 46), (52, 39),
        ])
        # Lit upper-left outer edge of back hair
        hair_sp.shade('H', [
            (52, 36), (56, 35), (54, 46), (51, 53), (47, 52), (50, 45),
        ])
        # Shadowed inner/lower back hair behind neck and shoulders
        hair_sp.shade('m', [
            (55, 46), (74, 45), (76, 61), (70, 62), (65, 58),
            (57, 63), (52, 68), (48, 67), (52, 58),
        ])


def legs_and_boots(sp, left, right, mannequin=False):
    """Cargo trousers and mid-calf combat boots (identical silhouette on mannequin)."""
    # Trousers
    with sp.part(ink='k'):
        # Left (near/rear) leg
        left.fill('C', [
            (59, 66), (65, 66), (66, 73), (65, 81), (64, 88), (62, 91),
            (58, 91), (57, 83), (57, 74), (58, 69),
        ])
        left.shade('c', [
            (58, 69), (62, 69), (62, 81), (60, 88), (57, 88), (57, 76),
        ])
        left.shade('D', [
            (63, 72), (66, 72), (65, 84), (64, 91), (60, 91), (62, 82),
        ])
        # Right (far/lead) leg
        right.fill('C', [
            (65, 66), (71, 67), (73, 74), (74, 82), (75, 91),
            (70, 91), (68, 82), (66, 74),
        ])
        right.shade('c', [
            (66, 70), (70, 71), (72, 82), (72, 89), (69, 89), (67, 79),
        ])
        right.shade('D', [
            (71, 71), (74, 74), (76, 91), (72, 91), (72, 82),
        ])

    # Mid-calf combat boots (feet planted at y=102, bottom ink at y=102..103)
    with sp.part(ink='k', soft='D', over=('C', 'c', 'D')):
        # Left boot
        left.fill('B', [
            (57, 89), (63, 89), (63, 96), (64, 99), (64, 102),
            (56, 102), (56, 99), (57, 95),
        ])
        left.shade('b', [
            (57, 90), (61, 90), (60, 98), (58, 100), (56, 100), (56, 95),
        ])
        left.shade('V', [
            (55, 100), (65, 100), (65, 103), (55, 103),
        ])
        if not mannequin:
            # Subtle steel boot buckle/collar glint
            left.shade('M', [(57, 91), (62, 91), (62, 93), (57, 93)])

        # Right boot (pointing forward-right)
        right.fill('B', [
            (69, 89), (75, 89), (75, 95), (77, 98), (79, 99), (79, 102),
            (70, 102), (70, 96),
        ])
        right.shade('b', [
            (69, 90), (73, 90), (74, 97), (78, 99), (78, 100), (71, 100),
        ])
        right.shade('V', [
            (69, 100), (80, 100), (80, 103), (69, 103),
        ])
        if not mannequin:
            right.shade('M', [(70, 91), (75, 91), (75, 93), (70, 93)])


def far_arm(sp, upper, lower, hand, mannequin=False):
    """Bare far shoulder/upper arm/forearm and fingerless tactical glove."""
    with sp.part(ink='k'):
        # Bare upper arm (shoulder 71,52 -> elbow 76,61)
        upper.fill('s', [
            (69, 51), (72, 50), (75, 54), (78, 60), (76, 63), (73, 60), (70, 56),
        ])
        upper.shade('d', [
            (70, 55), (74, 57), (78, 60), (76, 64), (72, 61), (69, 56),
        ])
        # Bare forearm (elbow 76,61 -> wrist 84,65)
        lower.fill('s', [
            (74, 60), (77, 59), (82, 62), (85, 64), (84, 67), (78, 65), (74, 63),
        ])
        lower.shade('d', [
            (74, 62), (80, 64), (85, 65), (84, 68), (77, 66), (74, 63),
        ])
        # Fingerless glove / guard hand (same outer silhouette on mannequin)
        glove_base = 's' if mannequin else 'B'
        glove_lit = 's' if mannequin else 'b'
        hand.fill(glove_base, [
            (82, 64), (85, 62), (87, 62), (87, 64),
            (89, 64), (89, 66), (87, 68), (84, 68), (82, 67),
        ])
        if mannequin:
            hand.shade('d', [(82, 66), (89, 66), (88, 69), (83, 68)])
        else:
            hand.shade(glove_lit, [(82, 63), (87, 62), (87, 65), (83, 65)])
            # Pale fingertips showing past fingerless glove
            hand.shade('s', [(87, 63), (90, 63), (90, 67), (87, 67)])


def torso_and_vest(sp, mannequin=False):
    """Neck, high-neck sleeveless tactical vest, tie + clip, pockets, belt."""
    # Neck
    with sp.part(ink='k'):
        sp.fill('s', [(63, 44), (68, 44), (68, 50), (63, 50)])
        sp.shade('d', [(65, 44), (69, 44), (69, 50), (65, 50)])

    # High-neck sleeveless vest + waist/belt (identical silhouette on mannequin)
    with sp.part(ink='k'):
        sp.fill('u', [
            (62, 47), (68, 47), (69, 50), (72, 51),
            (72, 54), (73, 57), (72, 61), (71, 65), (71, 68),
            (60, 68), (60, 64), (59, 59), (59, 53), (61, 50),
        ])
        # Upper-left lit chest plane
        sp.shade('v', [
            (60, 49), (66, 49), (66, 59), (63, 63), (59, 62), (59, 53),
        ])
        # Deep right/lower shadow
        sp.shade('V', [
            (69, 50), (73, 51), (74, 62), (72, 68), (67, 68), (68, 60),
        ])

        if not mannequin:
            # High collar band
            sp.shade('V', [(62, 47), (69, 47), (69, 50), (62, 50)])
            sp.shade('v', [(62, 47), (65, 47), (65, 50), (62, 50)])
            # Chest pocket flap on near (left) chest
            sp.shade('v', [(60, 54), (65, 54), (65, 57), (60, 57)])
            sp.shade('V', [(60, 57), (65, 57), (65, 61), (60, 61)])
            sp.shade('u', [(61, 58), (64, 58), (64, 60), (61, 60)])
            # Center black tie down the front
            sp.shade('V', [(66, 50), (69, 50), (69, 64), (66, 64)])
            # Pale silver/champagne horizontal tie clip (iconic ref.jpg cue)
            sp.shade('S', [(66, 55), (69, 55), (69, 57), (66, 57)])
            # Tactical belt across waist (y=64..67)
            sp.shade('B', [(59, 64), (72, 64), (72, 68), (59, 68)])
            sp.shade('b', [(59, 64), (65, 64), (65, 66), (59, 66)])
            # Brushed steel belt buckle
            sp.shade('S', [(66, 64), (69, 64), (69, 67), (66, 67)])
            sp.shade('M', [(67, 65), (69, 65), (69, 67), (67, 67)])
            # Flush hip knife sheath detail on far-left waist/hip edge
            sp.shade('V', [(59, 65), (62, 65), (62, 68), (59, 68)])


def head(sp, blink=False, mannequin=False):
    """Head, hair, and face (character with green eye + eyepatch + bangs, or grey mannequin)."""
    if mannequin:
        # Plain grey head + short hair cap + two dark eye dots only
        with sp.part(ink='k'):
            # Skull + jaw (same proportions as character)
            sp.fill('s', [
                (58, 35), (61, 30), (66, 29), (71, 31), (73, 36),
                (73, 41), (71, 45), (67, 46), (62, 45), (59, 42),
            ])
            sp.shade('d', [
                (69, 36), (74, 36), (74, 46), (64, 47), (68, 44),
            ])
            # Plain grey short hair cap
            sp.fill('h', [
                (57, 36), (59, 30), (64, 28), (70, 29), (73, 33),
                (74, 37), (72, 37), (69, 35), (64, 35), (61, 38), (59, 42), (57, 41),
            ])
            sp.shade('H', [
                (58, 34), (61, 29), (67, 29), (66, 33), (61, 35),
            ])
            sp.shade('m', [
                (69, 30), (74, 33), (74, 38), (70, 36),
            ])
        with sp.part():
            sp.glyph(61, 38, ID, """
                ............
                ..gg....gg..
                ..gg....gg..
                ............
            """)
        return

    # --- Character Head ---
    # 1. Main crown, side-swept bangs, and jaw/face base
    with sp.part(ink='k'):
        # Skull / crown hair mass (y=28..45)
        sp.fill('h', [
            (55, 39), (56, 33), (60, 29), (66, 28), (71, 30),
            (74, 34), (75, 40), (74, 45), (72, 46),
            (61, 46), (58, 45), (55, 43),
        ])
        # Upper-left crown highlight (broad flat 2-3px band)
        sp.shade('H', [
            (56, 36), (58, 31), (63, 28), (69, 29), (68, 33), (62, 35), (57, 38),
        ])
        # Shadow on lower-right side of hair
        sp.shade('m', [
            (70, 31), (75, 34), (76, 44), (71, 45), (71, 37),
        ])

    # 2. Face glyph: pale skin, vivid green near eye, black eyepatch + diagonal forehead strap
    with sp.part():
        if blink:
            eye_rows = (
                '.kkkkssVVVV.',
                '..sssksVVVk.',
                '..sssssVVk..',
            )
        else:
            eye_rows = (
                '.kkkkssVVVV.',
                '.kwggssVVVk.',
                '..wGGssVVk..',
            )
        face_rows = (
            '....ssVss...',   # y=37: forehead + diagonal eyepatch strap
            '...ssssVs...',   # y=38: forehead + strap continuing to eyepatch
            *eye_rows,        # y=39..41: green near eye + black far eyepatch
            '..ssssssdd..',   # y=42: pale cheeks + subtle far shadow
            '..ssssppdd..',   # y=43: calm small mouth
            '...dssssd...',   # y=44: jawline
            '...kddddk...',   # y=45: crisp chin separation
        )
        sp.glyph(61, 37, ID, '\n'.join(face_rows))

    # 3. Side-swept bangs & two iconic ash-blonde shoulder-length front strands over the black vest
    with sp.part(ink='k', soft='m', over=('H', 'h', 'm')):
        # Sweeping bang draping from upper-left across brow toward the eyepatch side
        sp.fill('h', [
            (57, 34), (62, 32), (67, 33), (71, 35), (74, 39),
            (72, 39), (68, 36), (63, 37), (59, 39), (56, 39),
        ])
        sp.shade('H', [
            (58, 34), (63, 32), (68, 33), (66, 35), (60, 36),
        ])
        sp.shade('m', [
            (69, 34), (74, 38), (74, 40), (70, 38),
        ])

    # Near front hair strand hanging straight down over the front-left of the black vest
    with sp.part(ink='k', soft='m', over=('H', 'h', 'm')):
        sp.fill('h', [
            (56, 39), (60, 39), (61, 46), (61, 54), (60, 59),
            (58, 56), (57, 49), (56, 44),
        ])
        sp.shade('H', [(56, 39), (59, 39), (59, 53), (57, 50)])
        sp.shade('m', [(59, 47), (62, 47), (61, 59), (59, 57)])

    # Far front hair strand hanging down beside the far cheek onto the dark vest
    with sp.part(ink='k', soft='m', over=('H', 'h', 'm')):
        sp.fill('h', [
            (72, 39), (75, 40), (75, 49), (74, 56), (72, 54), (72, 46),
        ])
        sp.shade('m', [(73, 41), (76, 41), (75, 56), (73, 55)])


def combat_knife(sp):
    """Short tactical combat knife (~12px blade, small guard, dark grip) at near hand (48, 69)."""
    # Blade: clip-point / tanto extending down-left from guard (44,72) to sharp tip (35,80)
    with sp.part(ink='k'):
        sp.fill('S', [
            (44, 71), (46, 73), (40, 79), (35, 81), (37, 77), (42, 72),
        ])
        # Darker gunmetal spine along upper-back edge
        sp.shade('M', [
            (42, 71), (45, 71), (39, 77), (35, 80), (36, 77),
        ])
        # Bright specular cutting edge along the lower-front bevel
        sp.shade('w', [
            (45, 72), (47, 73), (40, 79), (35, 81), (38, 78),
        ])
    # Grip + pommel + compact guard
    with sp.part(ink='k'):
        # Dark tactical grip running through hand (48,69)
        sp.fill('B', [
            (45, 71), (50, 66), (52, 68), (47, 73),
        ])
        sp.shade('b', [(46, 70), (50, 66), (51, 67), (47, 71)])
        # Small crossguard perpendicular to blade
        sp.fill('M', [
            (42, 69), (44, 69), (48, 73), (48, 75), (46, 75), (42, 71),
        ])
        sp.shade('S', [(42, 69), (45, 70), (44, 72), (42, 71)])


def near_arm(sp, upper, lower, hand, mannequin=False):
    """Bare near shoulder/upper arm (with black arm band), bare forearm, gloved knife hand."""
    with sp.part(ink='k'):
        # Bare upper arm (shoulder 58,52 -> elbow 53,61)
        upper.fill('s', [
            (58, 50), (61, 51), (60, 56), (56, 62), (53, 62), (52, 59), (55, 53),
        ])
        upper.shade('d', [
            (58, 53), (61, 53), (59, 59), (55, 63), (53, 62), (56, 58),
        ])
        if not mannequin:
            # Iconic black upper-arm band (2-3px wide crisp dark strap across bare arm)
            upper.shade('V', [(53, 55), (60, 56), (59, 59), (52, 58)])
        # Bare forearm (elbow 53,61 -> wrist 48,69)
        lower.fill('s', [
            (53, 59), (56, 61), (53, 66), (50, 70), (47, 68), (50, 63),
        ])
        lower.shade('d', [
            (54, 62), (56, 62), (53, 67), (50, 70), (48, 69), (51, 65),
        ])
        # Gloved hand gripping the knife handle at (48, 69)
        glove_base = 's' if mannequin else 'B'
        glove_lit = 's' if mannequin else 'b'
        hand.fill(glove_base, [
            (46, 67), (49, 66), (51, 68), (50, 71), (47, 72), (45, 70),
        ])
        if mannequin:
            hand.shade('d', [(47, 69), (51, 68), (50, 72), (46, 72)])
        else:
            hand.shade(glove_lit, [(46, 67), (49, 66), (50, 69), (47, 69)])
            # Subtle pale fingertip wrap on grip
            hand.shade('s', [(46, 69), (48, 69), (48, 71), (46, 71)])


def draw(pose: dict, mannequin: bool = False) -> Image.Image:
    """Draw the standing sprite or matching grey mannequin using the same rig & pose."""
    sp = dot.Sprite(MANNEQUIN_PAL if mannequin else PAL)

    dx, dy, tilt = pose.get('body', (0, 0, 0))
    body_map = rotation(BODY_PIVOT, offset(BODY_PIVOT, (dx, dy)), radians(tilt))

    neck_x, neck_y = body_map(65, 47)
    head_dx, head_dy = offset((round(neck_x) - 65, round(neck_y) - 47), pose.get('head', (0, 0)))
    head_tilt = pose.get('head_tilt', 0)
    head_map = rotation(HEAD_PIVOT, offset(HEAD_PIVOT, (head_dx, head_dy)), radians(head_tilt))

    # Back hair roots follow head_map; lower tips add optional sway
    sway_x, sway_y = pose.get('hair', (0, 0))

    def back_hair_map(x, y):
        hx, hy = head_map(x, y)
        weight = max(0.0, (y - 44) / 26.0) ** 1.2
        return hx + sway_x * weight, hy + sway_y * weight

    hip_offset = pose.get('hips', (0, 0))
    left_joints = pose.get('left_leg') or bend(
        LEFT_LEG, offset(body_map(*LEFT_LEG[0]), hip_offset),
        pose.get('left_ankle', LEFT_LEG[2]),
    )
    right_joints = pose.get('right_leg') or bend(
        RIGHT_LEG, offset(body_map(*RIGHT_LEG[0]), hip_offset),
        pose.get('right_ankle', RIGHT_LEG[2]),
    )
    near_joints = pose.get('near_arm') or bend(
        NEAR_ARM, body_map(*NEAR_ARM[0]),
        pose.get('knife_hand', body_map(*NEAR_ARM[2])),
    )
    far_joints = pose.get('far_arm') or bend(
        FAR_ARM, body_map(*FAR_ARM[0]),
        pose.get('free_hand', body_map(*FAR_ARM[2])),
    )
    knife_angle = radians(pose.get('knife_angle', 0))

    # Layer order (back to front)
    if not mannequin:
        halo(MappedSprite(sp, head_map))
        back_hair(MappedSprite(sp, back_hair_map))

    legs_and_boots(
        sp,
        MappedSprite(sp, leg_map(LEFT_LEG, left_joints, pose.get('left_foot', 0), 'left_leg' in pose)),
        MappedSprite(sp, leg_map(RIGHT_LEG, right_joints, pose.get('right_foot', 0), 'right_leg' in pose)),
        mannequin=mannequin,
    )

    far_maps = arm_maps(sp, FAR_ARM, far_joints, fit='far_arm' in pose)
    far_arm(sp, *far_maps, mannequin=mannequin)

    torso_and_vest(MappedSprite(sp, body_map), mannequin=mannequin)
    head(MappedSprite(sp, head_map), blink=pose.get('blink', False), mannequin=mannequin)

    knife_map = rotation(NEAR_ARM[2], near_joints[2], knife_angle)
    combat_knife(MappedSprite(sp, knife_map))

    near_maps = arm_maps(sp, NEAR_ARM, near_joints, knife_angle, fit='near_arm' in pose)
    near_arm(sp, *near_maps, mannequin=mannequin)

    return sp.image()


if __name__ == '__main__':
    output = HERE / 'out'
    output.mkdir(exist_ok=True)
    draw({}, mannequin=False).save(output / 'standing.png')
    draw({}, mannequin=True).save(output / 'mannequin.png')
