"""Knife Girl (style B, 3/4 view facing right) and exact-silhouette grey mannequin, 128x128 RGBA."""
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from pathlib import Path
import sys

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parents[1] / "asuna" / "claude"))
import dot

dot.SIZE = 128

# 25-colour Style-B character palette (<= 28 colours)
PAL = {
    'k': '#000000',  # 1px outline ink, inter-part seams & upper eye lash
    'H': '#efe6da',  # ash-blonde hair sheen / highlight
    'h': '#d6cab8',  # ash-blonde hair base
    'm': '#a89b88',  # ash-blonde hair shadow (cool taupe) & bangs under-shadow
    'o': '#cbc4b5',  # halo lit pale grey-beige
    'O': '#8c8679',  # halo darker inner edge & shaded arc
    's': '#faefe9',  # pale porcelain skin
    'd': '#dfc7bc',  # skin shadow & forehead shadow under bangs
    'p': '#f2a2a4',  # soft anime cheek blush under eye
    'r': '#cf7e82',  # petite anime mouth
    'w': '#ffffff',  # eye specular highlight/sclera & knife bevel specular
    'e': '#2f6b3f',  # dark emerald upper iris & pupil
    'g': '#3f8a52',  # mid emerald eye iris
    'G': '#7fc08a',  # bright light-green lower-iris glow
    'v': '#4d5768',  # tactical vest lit slate
    'u': '#2b323f',  # tactical vest base, thin lower eye line & eyepatch bevel
    'V': '#171b24',  # vest deep shadow, tie, pouch seams, eyepatch, strap, arm band
    'c': '#7a857e',  # olive-slate cargo trousers lit
    'C': '#535e58',  # olive-slate cargo trousers base
    'D': '#343c38',  # olive-slate cargo trousers shadow
    'b': '#595556',  # leather boots/belt/gloves lit & lace bars
    'B': '#312f32',  # leather boots/belt/gloves/grip base
    'L': '#1d1b1e',  # chunky boot soles & deep leather shadow
    'S': '#c4cdd6',  # brushed steel (blade bevel, buckle, tie clip) & shaded upper sclera
    'M': '#798492',  # gunmetal (blade spine, crossguard, boot hardware)
}

# Neutral grey palette for exact-silhouette mannequin (same hair mass, body, pose, knife)
MANNEQUIN_PAL = {
    'k': '#000000',
    'H': '#b4b4b4',  # grey hair sheen
    'h': '#8c8c8c',  # grey hair mass base
    'm': '#6c6c6c',  # grey hair mass shadow
    'o': '#a8a8a8',
    'O': '#6e6e6e',
    's': '#cccccc',  # neutral grey skin / body
    'd': '#a4a4a4',  # neutral grey skin shadow
    'p': '#cccccc',
    'r': '#cccccc',
    'w': '#dcdcdc',  # blade bevel highlight
    'e': '#383838',  # simple dark eye dots
    'g': '#383838',
    'G': '#383838',
    'v': '#707070',  # grey vest lit
    'u': '#555555',  # grey vest base
    'V': '#3d3d3d',  # grey vest shadow
    'c': '#848484',  # grey trousers lit
    'C': '#666666',  # grey trousers base
    'D': '#4c4c4c',  # grey trousers shadow
    'b': '#646464',  # grey boots / gloves lit
    'B': '#494949',  # grey boots / gloves / grip base
    'L': '#323232',  # grey boot sole
    'S': '#b6b6b6',  # grey knife bevel
    'M': '#7c7c7c',  # grey knife spine / guard
}

ID = {key: key for key in PAL}

# Articulated 3/4 rig anchors (facing viewer's right, feet grounded at y=102..103)
BODY_PIVOT = (64, 66)
HEAD_PIVOT = (64, 36)
NEAR_ARM = ((57, 52), (53, 61), (48, 69))   # near shoulder, elbow, wrist (knife hand)
FAR_ARM = ((68, 52), (73, 60), (79, 64))    # far shoulder (tucked behind torso), elbow, wrist
LEFT_LEG = ((60, 69), (59, 82), (58, 95))   # near leg (in front): hip, knee, ankle
RIGHT_LEG = ((67, 69), (70, 82), (72, 95))  # far leg (behind): hip, knee, ankle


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


def ellipse_path(cx, cy, rx, ry, tilt_deg=0.0, steps=28):
    """Smooth tilted ellipse polygon for clean perspective halo arcs."""
    rad = radians(tilt_deg)
    ct, st = cos(rad), sin(rad)
    pts = []
    for i in range(steps):
        ang = 2.0 * pi * i / steps
        ex, ey = rx * cos(ang), ry * sin(ang)
        pts.append((cx + ex * ct - ey * st, cy + ex * st + ey * ct))
    return pts


def halo(head_sp):
    """Thin pale grey-beige perspective ring (2-3px band, darker inner edge) above the bigger crown."""
    cx, cy, tilt = 62.5, 19.2, -5.0
    with head_sp.part(ink='k'):
        # Outer lit ring band
        head_sp.fill('o', ellipse_path(cx, cy, 12.8, 4.1, tilt))
        # Clean lower-right & underside shaded arc (kept clear of thin left/right ends)
        head_sp.shade('O', [
            (56, 21.4), (64, 20.8), (73, 19.5), (76, 19.5), (76, 25), (56, 25),
        ])
        # Wide open hollow interior (3+ px clear sky inside the ring)
        head_sp.erase(ellipse_path(cx, cy, 9.5, 2.1, tilt))


def back_hair(hair_sp):
    """Layered anime ash-blonde back hair with pointed lock ends (same silhouette on mannequin in grey).

    Upper roots (y <= 45) are rigidly bound to head_map; lower lock tips sway with pose['hair'].
    """
    hair_blend = {'H': 'H', 'h': 'h', 'm': 'm'}
    # 1. Lower back cascade + far-side pointed lock behind shoulder
    with hair_sp.part(ink='k'):
        hair_sp.fill('h', [
            (52, 33), (64, 31), (74, 35),
            # Far-side layered pointed lock peeking behind far shoulder
            (76, 44), (76.5, 50), (74.5, 55), (72, 51),
            (69, 56), (60, 60),
            # Lower-inner pointed lock behind hip/back
            (58, 65), (55, 69), (53, 64),
            # Lower-outer sweeping pointed lock behind elbow
            (50, 67), (46, 68), (47.5, 62), (49, 57),
            (48, 45), (50, 38),
        ])
        # Lit outer plane of lower back lock (kept 1px clear of sharp tip to avoid 1px specks)
        hair_sp.shade('H', [
            (49, 56), (53, 56), (51, 63), (48, 65.5), (48, 61),
        ])
        # Deep shadow behind torso/neck and between lower pointed tips
        hair_sp.shade('m', [
            (54, 44), (76, 42), (76.5, 55), (71, 56), (62, 60),
            (58, 65), (55, 69), (52, 64), (50, 67), (48.5, 66.5),
            (51.5, 61), (53, 52),
        ])

    # 2. Upper-back shaggy layered locks with pointed flipped ends (behind left ear & shoulder)
    with hair_sp.part(ink='k', soft=hair_blend):
        hair_sp.fill('h', [
            (51, 35), (55, 36), (55, 55),
            # Mid-back pointed flipped tip
            (50, 58), (44.5, 59.5), (47, 54), (49, 51),
            # Upper-back pointed flipped tip
            (44.5, 49.5), (47, 43), (49, 38),
        ])
        # Bright anime sheen along upper-left curves of each lock (contiguous >= 2px)
        hair_sp.shade('H', [
            (49.5, 38.5), (54, 38.5), (52, 46), (47, 47.5), (48, 43),
        ])
        hair_sp.shade('H', [
            (48.5, 53), (53, 53), (50.5, 56.5), (47, 57.5), (48, 54.5),
        ])
        # Dark underside shadows separating the layered locks
        hair_sp.shade('m', [
            (47, 48), (54, 47), (54, 51.5), (49, 51.5),
        ])
        hair_sp.shade('m', [
            (47.5, 57.5), (55, 55.5), (55, 58.5), (48.5, 59),
        ])


def far_leg_and_boot(sp, right, mannequin=False):
    """Far (viewer's right) olive-slate cargo trouser leg and laced combat boot, drawn behind near leg."""
    # Far cargo trouser leg (vertical 3D planes, not horizontal stripes)
    with sp.part(ink='k'):
        right.fill('C', [
            (63, 66), (71, 67), (73, 74), (74, 82), (74, 90),
            (69, 90), (67, 82), (65, 74),
        ])
        # Clean vertical lit front-left thigh & shin plane
        right.shade('c', [
            (67, 69), (71, 70), (72, 81), (72, 88), (69, 88), (67, 79),
        ])
        # Deep inner/rear thigh & calf shadow
        right.shade('D', [
            (63, 67), (67, 68), (68, 79), (69, 90), (66, 90), (64, 77),
        ])
        right.shade('D', [
            (72, 72), (75, 74), (75, 90), (72, 90), (72, 82),
        ])
        if not mannequin:
            # Localized side pocket shadow & single knee fold crease
            right.shade('D', [(70, 76), (74, 76), (74, 78), (70, 78)])
            right.shade('D', [(69, 82), (74, 81), (74, 83), (69, 84)])

    # Far combat boot (foreshortened 1px slimmer than near boot, grounded at y=102..103)
    with sp.part(ink='k', soft='D', over=('C', 'c', 'D')):
        right.fill('B', [
            (69, 89), (74, 89), (75, 95), (76, 97), (78, 99), (78, 102),
            (69, 102), (69, 96),
        ])
        # Lit front shaft & solid 2px toe cap
        right.shade('b', [
            (71, 90), (75, 90), (75, 97), (78, 98), (78, 100), (72, 100),
        ])
        # Chunky dark sole & rear heel shadow
        right.shade('L', [(68, 100), (79, 100), (79, 103), (68, 103)])
        right.shade('L', [(69, 90), (72, 90), (72, 100), (69, 100)])
        if not mannequin:
            # Clean cuff rim + dark laced front tongue with stepped bars
            right.shade('L', [(70, 92), (75, 92), (75, 94), (70, 94)])
            right.shade('b', [(73, 94), (76, 94), (76, 96), (73, 96)])
            right.shade('L', [(73, 96), (77, 96), (77, 98), (73, 98)])


def near_leg_and_boot(sp, left, mannequin=False):
    """Near (viewer's left) olive-slate cargo trouser leg and laced combat boot, in front of far leg."""
    # Near cargo trouser leg (vertical 3D shading planes + localized side cargo pocket)
    with sp.part(ink='k'):
        left.fill('C', [
            (58, 66), (66, 66), (66, 73), (64, 81), (63, 88), (62, 90),
            (57, 90), (56, 83), (56, 74), (57, 68),
        ])
        # Continuous lit upper-left thigh, knee & shin plane
        left.shade('c', [
            (56, 68), (61, 68), (61, 82), (60, 88), (56, 88), (56, 74),
        ])
        # Rear/inner leg shadow
        left.shade('D', [
            (62, 70), (66, 70), (65, 83), (63, 90), (60, 90), (61, 81),
        ])
        if not mannequin:
            # Localized outer-thigh cargo pocket (clean flap + underside crease, no full-width stripes)
            left.shade('c', [(56, 73), (61, 73), (61, 76), (56, 76)])
            left.shade('C', [(57, 76), (61, 76), (61, 80), (57, 80)])
            left.shade('D', [(57, 79), (61, 79), (61, 81), (57, 81)])
            # Subtle rear knee fold & bloused cuff crease above boot
            left.shade('D', [(59, 83), (64, 82), (64, 84), (59, 85)])
            left.shade('D', [(56, 88), (63, 88), (63, 90), (56, 90)])

    # Near combat boot (angled 3/4 right, grounded on same y=102..103 line)
    with sp.part(ink='k', soft='D', over=('C', 'c', 'D')):
        left.fill('B', [
            (56, 89), (62, 89), (62, 95), (64, 97), (66, 99), (66, 102),
            (55, 102), (55, 97), (56, 94),
        ])
        # Lit upper-left shaft & solid 2px chunky toe cap
        left.shade('b', [
            (56, 90), (61, 90), (61, 97), (66, 98), (66, 100), (57, 100), (56, 97),
        ])
        # Chunky dark sole & lower heel shadow
        left.shade('L', [(54, 100), (67, 100), (67, 103), (54, 103)])
        left.shade('L', [(55, 95), (58, 95), (58, 100), (55, 100)])
        if not mannequin:
            # Clean cuff crease + vertical dark tongue with 2px stepped front laces
            left.shade('L', [(56, 92), (62, 92), (62, 94), (56, 94)])
            left.shade('L', [(60, 93), (63, 93), (63, 98), (60, 98)])
            left.shade('b', [(60, 94), (63, 94), (63, 96), (60, 96)])
            left.shade('b', [(61, 97), (65, 97), (65, 99), (61, 99)])


def far_arm(sp, upper, lower, hand, mannequin=False):
    """Bare far arm tucked partly behind the torso, bent forward-right into a tactical guard."""
    with sp.part(ink='k'):
        # Bare upper arm (shoulder 68,52 tucked behind vest -> elbow 73,60)
        upper.fill('s', [
            (67, 51), (70, 50), (73, 54), (75, 60), (73, 62), (70, 59), (67, 55),
        ])
        upper.shade('d', [
            (67, 53), (72, 55), (75, 60), (73, 63), (69, 60), (67, 55),
        ])
        # Bare forearm (elbow 73,60 -> wrist 79,64)
        lower.fill('s', [
            (72, 59), (75, 58), (79, 61), (81, 63), (80, 66), (75, 65), (72, 62),
        ])
        lower.shade('d', [
            (72, 61), (77, 63), (81, 64), (80, 67), (74, 66), (72, 62),
        ])
        # Fingerless tactical glove / curled guard hand
        glove_base = 's' if mannequin else 'B'
        glove_lit = 's' if mannequin else 'b'
        hand.fill(glove_base, [
            (78, 63), (80, 61), (83, 62), (84, 63), (84, 66), (81, 67), (78, 66),
        ])
        if mannequin:
            hand.shade('d', [(78, 65), (84, 65), (84, 68), (79, 67)])
        else:
            hand.shade(glove_lit, [(78, 62), (83, 62), (83, 64), (79, 64)])
            hand.shade('L', [(78, 65), (84, 65), (84, 68), (79, 67)])
            # Clean 2px pale curled fingertips emerging past fingerless glove
            hand.shade('s', [(82, 63), (85, 63), (85, 66), (82, 66)])


def torso_and_vest(sp, mannequin=False):
    """3/4 turned neck, high-neck sleeveless tactical vest, tie + clip, pockets, MOLLE pouches, belt."""
    # Neck
    with sp.part(ink='k'):
        sp.fill('s', [(62, 44), (67, 44), (67, 49), (62, 49)])
        sp.shade('d', [(64, 44), (68, 44), (68, 49), (64, 49)])

    # High-neck sleeveless tactical vest + waist belt (identical silhouette on mannequin)
    with sp.part(ink='k'):
        sp.fill('u', [
            (61, 47), (68, 47), (69, 50), (71, 51),
            (72, 56), (71, 61), (71, 65), (71, 68),
            (58, 68), (58, 64), (58, 59), (57, 53), (60, 50),
        ])
        # Broad upper-left lit chest plane
        sp.shade('v', [
            (58, 49), (65, 49), (65, 59), (62, 63), (58, 62), (57, 53),
        ])
        # Deep right/far-chest shadow
        sp.shade('V', [
            (69, 50), (72, 51), (73, 61), (72, 68), (68, 68), (68, 59),
        ])

        if not mannequin:
            # Fitted high collar (lit left, dark right)
            sp.shade('V', [(61, 47), (69, 47), (69, 50), (61, 50)])
            sp.shade('v', [(61, 47), (65, 47), (65, 50), (61, 50)])
            # Crisp chest pocket on broad near chest beside front hair strand & tie (ref.jpg)
            sp.shade('v', [(61, 52), (65, 52), (65, 54), (61, 54)])
            sp.shade('V', [(61, 54), (65, 54), (65, 56), (61, 56)])
            sp.shade('u', [(61, 56), (65, 56), (65, 59), (61, 59)])
            # Center-right black tie (shifted right for 3/4 view) + brushed-steel tie clip
            sp.shade('V', [(66, 50), (69, 50), (69, 60), (66, 60)])
            sp.shade('S', [(66, 54), (69, 54), (69, 56), (66, 56)])
            # Lower tactical vest rig: MOLLE pouches across abdomen (underlay idea)
            sp.shade('V', [(57, 59), (72, 59), (72, 65), (57, 65)])
            # Near pouch (x=58..62)
            sp.shade('v', [(58, 60), (62, 60), (62, 62), (58, 62)])
            sp.shade('u', [(58, 62), (62, 62), (62, 64), (58, 64)])
            # Center-front pouch (x=64..68)
            sp.shade('v', [(64, 60), (68, 60), (68, 62), (64, 62)])
            sp.shade('u', [(64, 62), (68, 62), (68, 64), (64, 64)])
            # Foreshortened far pouch (x=69..71)
            sp.shade('u', [(69, 60), (71, 60), (71, 63), (69, 63)])
            # Tactical leather belt across waist (y=65..68)
            sp.shade('B', [(57, 65), (72, 65), (72, 68), (57, 68)])
            sp.shade('b', [(57, 65), (65, 65), (65, 67), (57, 67)])
            sp.shade('L', [(57, 67), (72, 67), (72, 69), (57, 69)])
            # Brushed-steel belt buckle aligned on 3/4 centerline
            sp.shade('S', [(66, 65), (69, 65), (69, 67), (66, 67)])
            sp.shade('M', [(67, 66), (69, 66), (69, 68), (67, 68)])


def head(sp, blink=False, mannequin=False):
    """Style-B anime 3/4 head (19px tall), full green eye glyph + eyepatch/strap, sheen & pointed locks.

    Mannequin renders the exact same bigger head and hair mass in neutral greys with simple 3/4 eye dots.
    """
    hair_soft = {'H': 'H', 'h': 'h', 'm': 'm', 's': 'm', 'd': 'm', 'V': 'V', 'u': 'u'}

    # 1. Fuller rounded anime crown (y=27..44, x=52..76) with distinct curved bright sheen band
    with sp.part(ink='k'):
        sp.fill('h', [
            (52, 41), (52, 34), (55, 29), (60, 27), (67, 27), (72, 29),
            (75, 33), (76, 39), (75, 44), (72, 44),
            (60, 44), (55, 44), (52, 42),
        ])
        # Distinct 2px curved anime sheen arc across y=29..31, framed by midtone h above (y=27..28) & below
        sp.shade('H', [
            (55.5, 31.5), (58, 29.2), (62.5, 28.9), (67.5, 29.1), (71.5, 30.8),
            (71.5, 32.3), (67.5, 30.8), (62.5, 30.7), (58, 31.2), (55.5, 33.2),
        ])
        # Shadowed far-right crown slope & back-left under-shadow
        sp.shade('m', [
            (71.5, 30), (75, 32.5), (76, 44), (72, 44), (72, 35), (70.5, 32.5),
        ])
        sp.shade('m', [
            (52, 39), (56, 39), (57, 44), (52, 44),
        ])

    # 2. Style-B 3/4 anime face glyph (12px wide face x=61..72, low eyes y=35..40, tapered chin y=45)
    with sp.part():
        if mannequin:
            face_rows = (
                '..ddddddddddd.',
                '..dddsssssddd.',
                '.ssssssssssss.',
                '.ssssssssssssk',
                '.ssggsssssggsk',
                '.ssggsssssggsk',
                '.ssssssssssssk',
                '.ssssssssssssk',
                '.ssssssssssdk.',
                '..dssssssssdk.',
                '..ddsssssddk..',
                '...dddsssdk...',
                '....kkkkkk....',
            )
        else:
            if blink:
                eye_rows = (
                    '..ssssssVVddd.',
                    '.ssssssssVVVVk',
                    '.ssssssssVVVVk',
                    '.kkssssssVuuVk',
                    '.skkkkkssVVVVk',
                    '.sssssssssVVsk',
                )
            else:
                eye_rows = (
                    '.kksssssVVddd.',  # y=35: 2px upturned outer lash wing + forehead + strap
                    '.skkkkkssVVVVk',  # y=36: curved upper lash bar + nose bridge + eyepatch top
                    '.skwweessVVVVk',  # y=37: outer lash wrap k, 2px white highlight ww, dark top ee + eyepatch
                    '.swgeegssVuuVk',  # y=38: sclera w, mid green g, dark pupil ee, mid g + eyepatch bevel uu
                    '.swgGGgssVVVVk',  # y=39: sclera w, bright light-green lower glow GG + eyepatch
                    '.ssuuussssVVsk',  # y=40: thin lower lash line uuu + curved eyepatch bottom
                )
            face_rows = (
                '..ddddVVddddd.',    # y=33: forehead shadow under bangs + diagonal strap
                '..dddddVVdddd.',    # y=34: shadow band under bangs + strap
                *eye_rows,           # y=35..40: full 6x6 style-B green eye + matching eyepatch
                '.ssppssssssdk.',    # y=41: 2px soft blush directly under iris + tapered far cheek
                '..dssssrrssdk.',    # y=42: petite 2px anime mouth + soft jaw shadow
                '..ddsssssddk..',    # y=43: smooth rounded 3/4 cheek taper
                '...dddsssdk...',    # y=44: delicate small rounded anime chin
                '....kkkkkk....',    # y=45: crisp 1px chin separation above neck/collar
            )
        sp.glyph(60, 33, ID, '\n'.join(face_rows))

    # 3. Side-swept bangs with clean pointed tips (below crown sheen so sheen arc pops crisply)
    with sp.part(ink='k', soft=hair_soft):
        sp.fill('h', [
            (54, 35), (55.5, 32.2), (62, 31.2), (69, 31.4), (74, 33.5), (76, 38),
            # Pointed side-swept lock arcing cleanly across upper eyepatch
            (74, 39.0), (71.5, 37.6), (69.5, 35.8), (67.2, 34.8),
            # Clean arch over visible green eye (continuous forehead shadow band underneath, no 1px speck)
            (65.5, 33.4), (61.2, 33.4),
            # Pointed temple lock framing outer left edge of eye
            (59.8, 36.2), (58.0, 35.4), (55, 36.5),
        ])
        # Shadow along underside of bangs & sweeping lock over eyepatch (leaving crown sheen distinct)
        sp.shade('m', [
            (68, 33.2), (75, 34.2), (76, 39), (71, 38), (68, 35.5),
        ])
        sp.shade('m', [
            (55, 34.5), (60.5, 34.5), (60, 36.5), (55, 37),
        ])

    # 3b. Sleek 4-connected diagonal eyepatch strap emerging below crown sheen across bangs to eyepatch
    if not mannequin:
        with sp.part():
            sp.glyph(64, 31, ID, '''
                VV...
                .VV..
                ..VV.
                ...VV
                ....V''')

    # 4. Sleek tapered near front hair lock with sharp pointed end draping onto front of vest
    with sp.part(ink='k', soft=hair_soft):
        sp.fill('h', [
            (55.5, 35), (59, 36), (59.5, 44), (60.5, 52), (60.5, 57),
            # Sleek pointed end draping onto chest
            (59.2, 61.5), (57.8, 56), (57, 48),
            # Shorter layered cheek lock flaring neatly outward
            (54.8, 48.0), (54.2, 44), (55, 39),
        ])
        sp.shade('H', [(55.5, 37), (58, 37), (58, 50), (56.5, 46.5), (55, 43.5)])
        sp.shade('m', [(58, 48), (60.5, 48), (60.5, 58), (59.2, 61.5), (57.8, 56)])

    # 5. Sleek far front hair lock framing far temple/cheek with pointed tip over far shoulder
    with sp.part(ink='k', soft=hair_soft):
        sp.fill('h', [
            (73.5, 35), (76, 37), (76.2, 46), (75, 53),
            (73.5, 57.5), (72.8, 52), (73.5, 44),
        ])
        sp.shade('m', [(73.5, 39), (75.2, 40), (75.2, 52), (73.5, 57.5), (72.8, 52)])


def combat_knife(sp):
    """Two-tone bevelled tactical combat knife at near hand (48, 69)."""
    # Balanced steel clip-point blade: brushed steel body (S), gunmetal spine (M), crisp bevel glint (w)
    with sp.part(ink='k'):
        sp.fill('S', [
            (44, 71), (46, 73), (40, 80), (34, 81), (36, 76), (42, 71),
        ])
        # Gunmetal spine along upper-left back of blade
        sp.shade('M', [
            (41, 70), (44, 71), (38, 77), (34, 80), (36, 75),
        ])
        # Tight bright cutting-edge bevel along lower-right belly to tip
        sp.shade('w', [
            (45, 73), (47, 74), (40, 80), (35, 81), (39, 78),
        ])
    # Grip + pommel + sturdy gunmetal crossguard
    with sp.part(ink='k'):
        sp.fill('B', [
            (45, 71), (50, 66), (52, 68), (47, 73),
        ])
        sp.shade('b', [(46, 70), (50, 66), (51, 67), (47, 71)])
        sp.fill('M', [
            (42, 69), (44, 69), (48, 73), (48, 75), (46, 75), (42, 71),
        ])
        sp.shade('S', [(42, 69), (45, 70), (44, 72), (42, 71)])


def near_arm(sp, upper, lower, hand, mannequin=False):
    """Bare near arm with iconic black upper-arm band, bare forearm, and gloved knife hand."""
    with sp.part(ink='k'):
        # Bare upper arm (rounded near shoulder clearing front hair strand -> elbow 53,61)
        upper.fill('s', [
            (54, 50), (57, 50), (58, 53), (57, 57), (55, 62), (52, 62), (51, 58), (52, 53),
        ])
        upper.shade('d', [
            (55, 52), (58, 52), (57, 59), (54, 63), (52, 62), (54, 57),
        ])
        if not mannequin:
            # Crisp 3px black upper-arm band
            upper.shade('V', [(51, 55), (58, 56), (57, 59), (51, 58)])
            upper.shade('u', [(51, 55), (55, 56), (54, 58), (51, 57)])
        # Bare forearm (elbow 53,61 -> wrist 48,69)
        lower.fill('s', [
            (52, 59), (56, 61), (53, 66), (50, 70), (47, 68), (50, 63),
        ])
        lower.shade('d', [
            (53, 61), (56, 61), (53, 67), (50, 70), (48, 69), (51, 64),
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
            hand.shade('L', [(47, 70), (51, 69), (50, 72), (46, 72)])
            hand.shade('s', [(46, 69), (48, 69), (48, 71), (46, 71)])


def draw(pose: dict, mannequin: bool = False) -> Image.Image:
    """Draw the 3/4 standing sprite or exact-silhouette grey mannequin using the same rig & pose."""
    sp = dot.Sprite(MANNEQUIN_PAL if mannequin else PAL)

    dx, dy, tilt = pose.get('body', (0, 0, 0))
    body_map = rotation(BODY_PIVOT, offset(BODY_PIVOT, (dx, dy)), radians(tilt))

    neck_x, neck_y = body_map(64, 47)
    head_dx, head_dy = offset((round(neck_x) - 64, round(neck_y) - 47), pose.get('head', (0, 0)))
    head_tilt = pose.get('head_tilt', 0)
    head_map = rotation(HEAD_PIVOT, offset(HEAD_PIVOT, (head_dx, head_dy)), radians(head_tilt))

    # Top of back hair belongs rigidly to head_map (weight=0 for y <= 45); lower waves add optional sway
    sway_x, sway_y = pose.get('hair', (0, 0))

    def back_hair_map(x, y):
        hx, hy = head_map(x, y)
        weight = max(0.0, (y - 45) / 24.0) ** 1.2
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

    # Layer order (back to front for true 3/4 depth)
    if not mannequin:
        halo(MappedSprite(sp, head_map))
    back_hair(MappedSprite(sp, back_hair_map))

    # Far leg behind near leg, both grounded on y=102..103
    far_leg_and_boot(
        sp,
        MappedSprite(sp, leg_map(RIGHT_LEG, right_joints, pose.get('right_foot', 0), 'right_leg' in pose)),
        mannequin=mannequin,
    )
    near_leg_and_boot(
        sp,
        MappedSprite(sp, leg_map(LEFT_LEG, left_joints, pose.get('left_foot', 0), 'left_leg' in pose)),
        mannequin=mannequin,
    )

    # Far arm partly behind torso
    far_maps = arm_maps(sp, FAR_ARM, far_joints, fit='far_arm' in pose)
    far_arm(sp, *far_maps, mannequin=mannequin)

    torso_and_vest(MappedSprite(sp, body_map), mannequin=mannequin)

    knife_map = rotation(NEAR_ARM[2], near_joints[2], knife_angle)
    combat_knife(MappedSprite(sp, knife_map))

    near_maps = arm_maps(sp, NEAR_ARM, near_joints, knife_angle, fit='near_arm' in pose)
    near_arm(sp, *near_maps, mannequin=mannequin)

    head(MappedSprite(sp, head_map), blink=pose.get('blink', False), mannequin=mannequin)

    return sp.image()


if __name__ == '__main__':
    output = HERE / 'out'
    output.mkdir(exist_ok=True)
    draw({}, mannequin=False).save(output / 'standing.png')
    draw({}, mannequin=True).save(output / 'mannequin.png')
