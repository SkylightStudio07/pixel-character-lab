"""Knife Girl (style B, strong 3/4-to-side combat idle facing right) and exact-silhouette grey mannequin, 128x128 RGBA."""
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from pathlib import Path
import sys

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parents[1] / "asuna" / "claude"))
import dot

dot.SIZE = 128

# 24-colour Style-B character palette (<= 28 colours)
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
    'S': '#c4cdd6',  # brushed steel (blade bevel, buckle, tie clip, pommel)
    'M': '#798492',  # gunmetal (blade spine, crossguard, pommel shadow)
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

# Articulated strong 3/4-to-side combat idle anchors (facing viewer's right, grounded at y=103)
BODY_PIVOT = (63, 74)
HEAD_PIVOT = (66, 48)
NEAR_ARM = ((59, 60), (54, 68), (66, 65))   # near shoulder -> elbow back-down -> wrist at chest (reverse-grip knife)
FAR_ARM = ((70, 58), (76, 63), (81, 58))    # far shoulder (behind torso) -> elbow -> open forward guard hand
LEFT_LEG = ((59, 75), (54, 85), (48, 95))   # near/back leg extended back-left: hip, knee, ankle
RIGHT_LEG = ((66, 75), (77, 84), (73, 95))  # far/front leg lunging forward-right: hip, bent knee, ankle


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
    """Solve a two-bone limb with fixed bone lengths and rest-pose bend direction."""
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


def ellipse_path(cx, cy, rx, ry, tilt_deg=0.0, steps=32):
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
    """Thin pale grey-beige perspective ring hovering cleanly above the leaning crown."""
    cx, cy, tilt = 64.5, 29.8, -3.0
    with head_sp.part(ink='k'):
        head_sp.fill('o', ellipse_path(cx, cy, 11.4, 3.4, tilt))
        # Solid lower-right shaded arc kept well clear of thin left/right ends
        head_sp.shade('O', [
            (60.0, 31.3), (71.5, 30.8), (71.5, 34.0), (60.0, 34.0),
        ])
        # Wide open hollow interior (3 px clear sky inside the ring)
        head_sp.erase(ellipse_path(cx, cy, 8.0, 1.5, tilt))


def back_hair(head_sp, hair_sp):
    """Graceful anime ash-blonde hair streaming BACK in sweeping pointed locks behind her shoulders.

    Upper streaming locks belong directly to head_sp (rigidly coupled to head_map); lower trailing
    locks follow head_map plus optional pose['hair'] sway.
    """
    hair_blend = {'H': 'H', 'h': 'h', 'm': 'm'}

    # 1. Lower streaming back-hair locks curving back-left behind her leaning torso & elbow
    with hair_sp.part(ink='k'):
        hair_sp.fill('h', [
            (54.5, 47.0), (66.0, 47.0), (72.5, 51.0),
            # Subtle far-side hair edge behind far neck/shoulder
            (72.0, 56.0), (69.5, 60.0), (63.0, 64.0),
            # Lower-inner sweeping pointed lock trailing behind lower back
            (54.0, 69.0), (47.5, 74.5), (42.5, 76.5), (44.5, 70.5), (48.0, 66.5),
            # Main long wind-swept outer lock curving gracefully back-left
            (41.0, 69.5), (35.0, 70.2), (38.5, 63.5), (44.5, 58.5),
            (49.5, 52.5), (53.0, 48.5),
        ])
        # Broad lit upper sweep along main trailing lock (kept >=2px thick, clear of tips)
        hair_sp.shade('H', [
            (44.5, 59.0), (51.0, 59.0), (45.5, 65.0), (39.5, 67.2), (40.5, 63.2),
        ])
        # Deep shadow behind torso/back and along lower undersides of trailing locks
        hair_sp.shade('m', [
            (52.0, 50.5), (72.5, 50.5), (72.0, 57.0), (67.5, 61.0), (60.0, 65.0),
            (54.0, 69.0), (47.5, 74.5), (42.5, 76.5), (44.5, 70.5), (48.0, 66.5),
            (41.0, 69.5), (38.0, 69.2), (43.5, 65.2), (49.5, 60.5),
        ])

    # 2. Upper-back layered anime locks with concave skull transition so the crown stays round and sleek
    with head_sp.part(ink='k', soft=hair_blend):
        head_sp.fill('h', [
            (56.0, 42.5), (61.0, 43.0), (60.0, 57.0), (53.0, 60.5),
            # Mid-back flowing pointed lock flaring cleanly behind shoulder
            (44.0, 61.5), (37.0, 61.5), (42.0, 55.5), (48.0, 53.0),
            # Upper-back slender lock curving smoothly out from behind the rounded crown
            (41.5, 52.2), (45.0, 48.0), (49.5, 45.8), (53.5, 44.5), (55.2, 43.0),
        ])
        # Broad contiguous anime sheen bands along upper curves (>= 2px thick, clear of tips)
        head_sp.shade('H', [
            (50.0, 45.8), (58.0, 45.2), (54.5, 49.0), (46.5, 50.5), (47.5, 47.5),
        ])
        head_sp.shade('H', [
            (47.5, 54.5), (55.5, 54.5), (50.5, 58.2), (42.5, 59.0), (44.5, 56.0),
        ])
        # Clean underside shadows separating the layered locks
        head_sp.shade('m', [
            (46.0, 50.5), (57.5, 49.2), (57.5, 53.2), (48.0, 53.2),
        ])
        head_sp.shade('m', [
            (42.5, 59.0), (58.0, 56.8), (58.0, 60.5), (44.5, 61.0),
        ])


def front_leg_and_boot(sp, right, mannequin=False):
    """Front (far/viewer's right) deeply bent leg stepping forward into low combat crouch, grounded at y=103."""
    with sp.part(ink='k'):
        right.fill('C', [
            (62, 73), (70, 73),
            # Strong forward-angled thigh to sharply bent front knee (77, 84)
            (75.5, 77.5), (79.5, 83.0), (79.5, 86.0),
            # Compact shin angling slightly back-down to front boot cuff
            (76.5, 92.5), (70.5, 92.5),
            # Rear calf & deep inner knee crease
            (72.5, 85.5), (67.0, 81.0), (62.0, 76.5),
        ])
        # Broad clean lit top/front thigh & knee plane (minimizing thin diagonal edges)
        right.shade('c', [
            (66.5, 73.5), (71.5, 73.5), (79.0, 82.5), (79.0, 86.5),
            (76.5, 91.0), (73.5, 91.0), (74.5, 84.0), (69.0, 77.5),
        ])
        # Solid inner/under-thigh & rear calf shadow (>= 2px wide to prevent thin slivers)
        right.shade('D', [
            (62.0, 73.5), (68.5, 76.0), (74.5, 84.5), (73.5, 92.5),
            (70.0, 92.5), (71.0, 85.5), (65.5, 80.5), (62.0, 76.5),
        ])
        if not mannequin:
            # Localized knee crease & bloused cuff shadow above boot
            right.shade('D', [(73.5, 84.0), (78.5, 83.0), (78.5, 85.2), (73.5, 86.2)])
            right.shade('D', [(70.5, 90.5), (77.0, 90.5), (77.0, 92.5), (70.5, 92.5)])

    # Compact front combat boot grounded flat on y=103 (bottom ink y=103)
    with sp.part(ink='k', soft='D', over=('C', 'c', 'D')):
        right.fill('B', [
            (70.5, 92.0), (76.5, 92.0), (76.0, 97.0),
            (78.5, 98.5), (79.2, 100.5), (79.2, 103.0),
            (69.5, 103.0), (69.5, 98.0), (70.5, 95.0),
        ])
        # Lit front shaft & chunky toe cap (clean horizontal edge meeting sole at y=101)
        right.shade('b', [
            (72.0, 92.5), (76.5, 92.5), (76.0, 97.5), (79.2, 99.0), (79.2, 101.0), (72.5, 101.0),
        ])
        # Chunky dark sole & rear heel shadow
        right.shade('L', [(69.0, 101.0), (79.8, 101.0), (79.8, 103.5), (69.0, 103.5)])
        right.shade('L', [(69.5, 92.5), (72.5, 92.5), (72.5, 101.0), (69.5, 101.0)])
        if not mannequin:
            # Clean cuff rim + stepped front lace bars
            right.shade('L', [(70.5, 93.8), (76.5, 93.8), (76.5, 95.5), (70.5, 95.5)])
            right.shade('b', [(73.5, 95.8), (76.5, 95.8), (76.5, 97.5), (73.5, 97.5)])
            right.shade('L', [(73.5, 97.5), (78.0, 97.5), (78.0, 99.2), (73.5, 99.2)])


def back_leg_and_boot(sp, left, mannequin=False):
    """Back (near/viewer's left) leg extended wide back-left in ready stance, grounded at y=103."""
    with sp.part(ink='k'):
        left.fill('C', [
            (56.0, 73.0), (65.0, 73.0), (64.0, 78.0),
            # Front thigh to athletic forward-angled back knee (54, 85)
            (59.5, 84.5), (56.5, 88.5), (53.5, 92.5),
            # Back shin & rear thigh contour
            (47.5, 92.5), (49.5, 86.5), (51.5, 82.0), (54.0, 77.0),
        ])
        # Broad continuous lit upper-left thigh & shin plane
        left.shade('c', [
            (54.0, 73.8), (59.5, 73.8), (56.0, 84.5), (51.5, 91.5),
            (48.0, 91.5), (50.5, 83.5), (53.5, 76.5),
        ])
        # Solid inner/front-right shadow plane (>= 2px wide to prevent thin crotch slivers)
        left.shade('D', [
            (60.0, 73.5), (65.0, 73.5), (60.0, 84.5), (54.5, 92.5),
            (51.5, 92.5), (55.5, 84.5), (59.0, 76.5),
        ])
        if not mannequin:
            # Signature outer-thigh olive cargo pocket on near leg
            left.shade('c', [(53.0, 77.0), (58.0, 77.0), (57.5, 79.5), (52.5, 79.5)])
            left.shade('C', [(53.0, 79.5), (57.5, 79.5), (57.0, 82.2), (52.5, 82.2)])
            left.shade('D', [(52.5, 81.8), (57.5, 81.8), (57.0, 83.5), (52.0, 83.5)])
            # Subtle knee crease & bloused cuff shadow above boot
            left.shade('D', [(52.0, 85.2), (57.5, 84.2), (57.0, 86.2), (51.5, 87.2)])
            left.shade('D', [(47.5, 90.5), (54.0, 90.5), (54.0, 92.5), (47.5, 92.5)])

    # Compact back combat boot planted flat on y=103, toe pointing forward-right
    with sp.part(ink='k', soft='D', over=('C', 'c', 'D')):
        left.fill('B', [
            (47.5, 92.0), (53.5, 92.0), (52.5, 97.0),
            (55.0, 98.5), (55.8, 100.5), (55.8, 103.0),
            (45.5, 103.0), (45.5, 98.0), (46.8, 95.0),
        ])
        # Lit upper shaft & chunky toe cap (clean horizontal edge meeting sole at y=101)
        left.shade('b', [
            (47.5, 92.5), (53.0, 92.5), (52.5, 97.5), (55.8, 99.0), (55.8, 101.0), (48.0, 101.0),
        ])
        # Chunky dark sole & rear heel shadow
        left.shade('L', [(45.0, 101.0), (56.2, 101.0), (56.2, 103.5), (45.0, 103.5)])
        left.shade('L', [(45.5, 94.0), (48.8, 94.0), (48.8, 101.0), (45.5, 101.0)])
        if not mannequin:
            # Clean cuff crease + stepped front laces
            left.shade('L', [(47.5, 93.8), (53.5, 93.8), (53.5, 95.5), (47.5, 95.5)])
            left.shade('b', [(50.2, 95.8), (53.5, 95.8), (53.5, 97.5), (50.2, 97.5)])
            left.shade('L', [(50.2, 97.5), (54.8, 97.5), (54.8, 99.2), (50.2, 99.2)])


def far_arm(sp, upper, lower, hand, mannequin=False):
    """Bare far arm raised in front of chest with a sleek open martial-arts guard hand."""
    with sp.part(ink='k'):
        # Far upper arm tucked partly behind torso (shoulder 70,58 -> elbow 76,63)
        upper.fill('s', [
            (69.0, 57.0), (72.0, 56.5), (77.5, 61.5), (77.5, 64.5), (74.5, 64.5), (69.0, 60.5),
        ])
        upper.shade('d', [
            (69.0, 59.0), (74.0, 61.0), (77.5, 63.5), (76.0, 65.0), (72.0, 63.0), (69.0, 60.5),
        ])
        # Bare forearm angling up-forward in front of chest (elbow 76,63 -> wrist 81,58)
        lower.fill('s', [
            (74.5, 62.0), (77.5, 64.5), (82.2, 60.0), (81.5, 57.2), (79.0, 57.2), (74.5, 61.5),
        ])
        lower.shade('d', [
            (75.5, 63.0), (78.0, 64.5), (82.5, 60.0), (81.8, 58.5), (77.5, 62.5),
        ])
        # Sleek open guard hand (compact gloved wrist/palm + smooth open forward fingers & inner thumb)
        glove_base = 's' if mannequin else 'B'
        hand.fill(glove_base, [
            (79.5, 59.0), (80.0, 56.2),
            (81.5, 53.8), (86.2, 53.8), (86.8, 55.8),
            (85.0, 58.0), (82.5, 59.8),
        ])
        if mannequin:
            hand.shade('d', [(80.8, 57.8), (86.5, 56.2), (85.2, 59.2), (80.8, 60.0)])
        else:
            # Fingerless tactical glove over wrist & palm heel
            hand.shade('b', [(79.5, 56.0), (83.2, 56.0), (83.0, 57.8), (79.5, 57.8)])
            hand.shade('L', [(79.8, 57.8), (84.2, 57.8), (83.8, 60.2), (79.8, 60.2)])
            # Clean open pale palm/fingers extending forward past fingerless glove
            hand.shade('s', [(81.2, 53.5), (87.0, 53.5), (87.0, 57.2), (83.0, 57.2), (82.5, 56.0), (81.2, 56.0)])
            hand.shade('d', [(83.2, 56.8), (86.5, 56.8), (85.5, 58.4), (83.2, 58.4)])


def torso_and_vest(sp, mannequin=False):
    """Compact forward-leaning 3/4 neck, high-neck sleeveless tactical vest, tie + clip, pocket & belt."""
    # Neck angled forward with the crouch
    with sp.part(ink='k'):
        sp.fill('s', [(63.0, 53.0), (68.0, 53.0), (68.5, 58.0), (63.5, 58.0)])
        sp.shade('d', [(65.5, 53.0), (69.0, 53.0), (69.0, 58.0), (65.5, 58.0)])

    # Compact leaning high-neck sleeveless tactical vest + waist belt
    with sp.part(ink='k'):
        sp.fill('u', [
            (62.5, 56.0), (69.0, 56.0), (70.0, 58.0), (72.5, 60.5),
            (73.5, 64.5), (72.0, 68.5), (70.0, 72.0), (70.0, 75.0),
            (57.0, 75.0), (57.0, 71.0), (58.0, 65.0), (59.0, 60.0), (61.5, 58.0),
        ])
        # Broad upper-left lit chest plane
        sp.shade('v', [
            (59.0, 58.0), (66.5, 57.5), (66.5, 66.0), (62.0, 70.0), (58.0, 69.0), (58.5, 62.0),
        ])
        # Deep far-right chest/waist shadow
        sp.shade('V', [
            (70.0, 58.0), (73.5, 60.5), (73.5, 68.5), (70.5, 75.0), (67.5, 75.0), (69.0, 66.0),
        ])

        if not mannequin:
            # Fitted high collar (lit left, dark right)
            sp.shade('V', [(62.0, 56.0), (70.0, 56.0), (70.0, 58.8), (62.0, 58.8)])
            sp.shade('v', [(62.0, 56.0), (66.0, 56.0), (66.0, 58.8), (62.0, 58.8)])
            # Crisp chest pocket on near chest (clear above crossing forearm)
            sp.shade('v', [(61.5, 60.0), (65.5, 60.0), (65.5, 62.0), (61.5, 62.0)])
            sp.shade('V', [(61.5, 62.0), (65.5, 62.0), (65.5, 63.5), (61.5, 63.5)])
            sp.shade('u', [(61.5, 63.5), (65.5, 63.5), (65.5, 65.5), (61.5, 65.5)])
            # Center-right black tie following forward torso lean + crisp 3x2 brushed-steel tie clip
            sp.shade('V', [(67.0, 58.5), (70.0, 58.5), (71.0, 67.0), (67.5, 67.0)])
            sp.shade('S', [(67.5, 60.0), (70.5, 60.0), (70.5, 62.0), (67.5, 62.0)])
            # Compact lower tactical pouches above belt (clean >=2px blocks)
            sp.shade('V', [(57.0, 68.5), (72.0, 68.5), (71.0, 72.5), (57.0, 72.5)])
            sp.shade('v', [(58.0, 69.2), (62.0, 69.2), (62.0, 71.2), (58.0, 71.2)])
            sp.shade('v', [(64.0, 69.2), (68.5, 69.2), (68.5, 71.2), (64.0, 71.2)])
            # Tactical leather belt across leaning waist (y=72..75)
            sp.shade('B', [(56.5, 72.0), (71.0, 72.0), (71.0, 75.2), (56.5, 75.2)])
            sp.shade('b', [(56.5, 72.0), (64.5, 72.0), (64.5, 73.8), (56.5, 73.8)])
            sp.shade('L', [(56.5, 73.8), (71.0, 73.8), (71.0, 75.5), (56.5, 75.5)])
            # Brushed-steel belt buckle on 3/4 front centerline
            sp.shade('S', [(65.5, 72.0), (68.5, 72.0), (68.5, 74.0), (65.5, 74.0)])
            sp.shade('M', [(66.5, 73.2), (68.5, 73.2), (68.5, 74.8), (66.5, 74.8)])


def combat_knife(sp):
    """Reverse-grip tactical combat knife at chest height (66, 65), blade slashing forward/down."""
    # Two-tone clip-point blade extending forward-down from pinky side of fist to sharp tip (85, 72)
    with sp.part(ink='k'):
        sp.fill('S', [
            (69.0, 64.6), (79.0, 68.0), (85.0, 72.0), (77.0, 71.8), (67.8, 67.8),
        ])
        # Solid gunmetal spine along upper-back edge (kept >=2px clean before tip)
        sp.shade('M', [
            (68.8, 64.3), (79.0, 67.8), (82.0, 70.0), (77.5, 69.5), (68.5, 66.5),
        ])
        # Clean bright white cutting-edge bevel along lower-front belly to tip
        sp.shade('w', [
            (68.8, 67.0), (77.5, 70.0), (85.0, 72.0), (76.8, 72.0), (67.8, 68.2),
        ])

    # Reverse-grip handle (clear protruding pommel behind thumb) + sturdy gunmetal crossguard
    with sp.part(ink='k'):
        sp.fill('B', [
            (60.0, 62.6), (61.8, 60.8), (69.0, 64.5), (67.6, 66.8),
        ])
        sp.shade('b', [(61.2, 61.8), (62.2, 61.0), (68.5, 64.2), (67.6, 65.2)])
        # Clean brushed-steel pommel cap protruding visibly behind thumb side of fist
        sp.shade('S', [(59.8, 60.8), (62.8, 60.8), (62.8, 63.2), (59.8, 63.2)])
        # Sturdy gunmetal crossguard on front/pinky side of fist
        sp.fill('M', [
            (68.2, 63.3), (70.4, 64.3), (68.4, 68.6), (66.2, 67.6),
        ])
        sp.shade('S', [(68.2, 63.3), (70.4, 64.3), (69.6, 66.0), (67.4, 65.0)])


def near_arm(sp, upper, lower, hand, mannequin=False):
    """Bare near arm with iconic black upper-arm band, bent across chest to grip reverse knife."""
    with sp.part(ink='k'):
        # Bare upper arm (shoulder 59,60 -> elbow 54,68 back-down)
        upper.fill('s', [
            (57.0, 58.8), (60.8, 58.8), (61.5, 61.8), (59.0, 66.2),
            (56.5, 69.5), (53.0, 68.5), (53.8, 64.0), (55.5, 60.2),
        ])
        upper.shade('d', [
            (58.5, 60.0), (61.5, 61.0), (59.2, 66.5), (56.5, 69.5), (54.5, 69.0), (57.2, 64.5),
        ])
        if not mannequin:
            # Crisp black upper-arm band positioned cleanly on mid-upper bicep
            upper.shade('V', [(54.0, 61.5), (61.5, 62.8), (60.8, 65.2), (53.2, 64.0)])
            upper.shade('u', [(54.0, 61.5), (58.0, 62.2), (57.4, 64.0), (53.5, 63.3)])

        # Bare forearm crossing forward-right at chest height (elbow 54,68 -> wrist 66,65)
        lower.fill('s', [
            (53.5, 67.0), (56.2, 66.0), (65.5, 63.5), (66.2, 66.6), (56.2, 70.0), (53.0, 69.0),
        ])
        lower.shade('d', [
            (54.0, 68.2), (65.5, 65.5), (66.2, 66.8), (56.2, 70.2), (53.2, 69.2),
        ])

        # Compact gloved hand gripping reverse-grip knife handle at (66, 65)
        glove_base = 's' if mannequin else 'B'
        hand.fill(glove_base, [
            (64.0, 63.2), (67.2, 62.6), (68.8, 64.4), (68.0, 67.4), (65.0, 67.6), (63.6, 65.6),
        ])
        if mannequin:
            hand.shade('d', [(64.2, 65.5), (68.8, 65.2), (68.0, 67.8), (64.2, 67.8)])
        else:
            hand.shade('b', [(64.0, 63.0), (67.6, 62.6), (67.8, 65.2), (64.2, 65.4)])
            hand.shade('L', [(64.2, 65.6), (68.8, 65.4), (68.0, 67.8), (64.2, 67.8)])


def head(sp, blink=False, mannequin=False):
    """Style-B strong 3/4-to-side anime head (19px tall, y=37..55), green eye + eyepatch/strap & pointed locks."""
    hair_blend = {'H': 'H', 'h': 'h', 'm': 'm'}
    hair_soft = {'H': 'H', 'h': 'h', 'm': 'm', 's': 'm', 'd': 'm', 'p': 'm', 'V': 'V', 'u': 'u'}

    # 1. Full rounded anime crown (y=37..47, x=55..78) blended seamlessly into upper back hair
    with sp.part(ink='k', soft=hair_blend):
        sp.fill('h', [
            (55.0, 47.0), (55.0, 42.5), (58.0, 38.5), (63.0, 37.0), (70.0, 37.0),
            (74.5, 39.0), (77.5, 43.0), (78.0, 47.0), (76.0, 48.0), (57.0, 48.0),
        ])
        # Distinct 2px curved anime sheen arc across y=38.8..40.8
        sp.shade('H', [
            (58.5, 41.2), (61.5, 39.0), (66.0, 38.7), (70.5, 39.0), (74.0, 40.6),
            (74.0, 42.2), (70.5, 40.7), (66.0, 40.5), (61.5, 41.0), (58.5, 42.8),
        ])
        # Shadowed far-right crown slope
        sp.shade('m', [
            (73.5, 40.0), (77.5, 42.5), (78.0, 48.0), (74.5, 48.0), (74.5, 44.5), (72.5, 42.5),
        ])

    # 2. Compact strong 3/4-to-side anime face glyph (x=65..76, y=43..55, zero orphan pixels)
    with sp.part():
        if mannequin:
            face_rows = (
                '..ddddddddd.',
                '..dddsssddd.',
                '.ssssssssss.',
                '.ssssssssssk',
                '.ssggsssggsk',
                '.ssggsssggsk',
                '.ssssssssssk',
                '.sssssssssdk',
                '.sssssssssdk',
                '.ddsssssssk.',
                '..ddsssssk..',
                '...dddssk...',
                '....kkkk....',
            )
        else:
            if blink:
                eye_rows = (
                    '..sssssVVdd.',
                    '.sssssssVVVk',
                    '.sssssssVVVk',
                    '.kksssssVuVk',
                    '.skkkkssVuVk',
                    '.ssssssssVVk',
                )
            else:
                eye_rows = (
                    '.kkssssVVdd.',  # y=45: focused upturned outer lash wing + diagonal strap
                    '.skkkkssVVVk',  # y=46: bold upper lash bar + nose bridge + eyepatch top
                    '.skwweesVVVk',  # y=47: 2px highlight ww + 2px dark upper iris ee + eyepatch
                    '.swgeegsVuVk',  # y=48: sclera w + emerald iris/pupil geeg + 2px eyepatch bevel u
                    '.swgGGgsVuVk',  # y=49: sclera w + bright light-green lower glow gGGg + bevel u
                    '.ssuuussVVdk',  # y=50: thin lower lash line uuu + curved eyepatch bottom + cheek shadow
                )
            face_rows = (
                '..dddVVdddd.',      # y=43: forehead shadow under bangs + diagonal strap
                '..ddddVVddd.',      # y=44: shadow band under bangs + strap
                *eye_rows,           # y=45..50: compact focused Style-B green eye + eyepatch
                '.ssppsssssdk',      # y=51: subtle 2px blush under eye + 2px far-cheek shadow
                '.ddsssssssk.',      # y=52: clean 3/4 cheek/jawline (meets front hair cleanly)
                '..ddsssssk..',      # y=53: smooth rounded jaw taper (zero orphan pixels)
                '...dddssk...',      # y=54: small pointed anime chin
                '....kkkk....',      # y=55: crisp 1px chin separation above neck
            )
        sp.glyph(65, 43, ID, '\n'.join(face_rows))

    # 3. Side-swept bangs with sharp pointed tips sweeping over patched eye
    with sp.part(ink='k', soft=hair_soft):
        sp.fill('h', [
            (57.0, 45.0), (58.5, 42.0), (65.0, 41.2), (72.0, 41.4), (76.5, 43.5), (78.0, 47.5),
            # Pointed side-swept lock arcing across upper eyepatch
            (76.2, 48.5), (73.8, 47.0), (71.5, 45.2), (69.5, 44.0),
            # Clean arch over visible green eye
            (68.0, 43.2), (64.8, 43.4),
            # Pointed temple lock framing outer left edge of eye
            (63.2, 46.0), (61.2, 45.2), (58.0, 46.2),
        ])
        # Underside shadow on sweeping bangs over eyepatch & temple
        sp.shade('m', [
            (70.5, 43.0), (77.5, 44.0), (78.0, 48.5), (73.5, 47.5), (70.5, 45.2),
        ])
        sp.shade('m', [
            (58.0, 44.2), (64.0, 44.2), (63.2, 46.2), (58.0, 46.5),
        ])

    # 3b. 4-connected diagonal eyepatch strap emerging below crown sheen across bangs into eyepatch
    if not mannequin:
        with sp.part():
            sp.glyph(68, 41, ID, '''
                VV....
                .VV...
                ..VV..
                ...VV.
                ....VV''')

    # 4. Sleek tapered near front hair lock framing cheek & clearing chest pocket / knife pommel
    with sp.part(ink='k', soft=hair_soft):
        sp.fill('h', [
            (60.0, 45.0), (64.2, 46.0), (65.0, 52.0), (64.8, 56.0),
            # Sleek pointed tip stopping cleanly above chest pocket & knife pommel
            (63.2, 58.8), (62.0, 55.2), (61.5, 51.8),
            # Shorter windswept cheek lock flaring neatly back-left
            (58.5, 54.5), (58.2, 51.0), (59.2, 47.5),
        ])
        sp.shade('H', [(60.0, 46.5), (62.8, 46.5), (62.8, 53.5), (60.5, 52.5), (59.2, 50.0)])
        sp.shade('m', [(62.4, 53.0), (65.0, 53.0), (64.8, 56.5), (63.2, 58.8), (62.0, 55.2)])

    # 5. Compact far front hair lock tucked behind far temple/cheek (clearing raised guard forearm)
    with sp.part(ink='k', soft=hair_soft):
        sp.fill('h', [
            (76.0, 45.0), (78.0, 47.0), (78.0, 52.0), (76.8, 55.0),
            (75.5, 56.2), (75.2, 53.0), (76.0, 49.0),
        ])
        sp.shade('m', [(75.8, 48.0), (77.8, 48.5), (77.5, 54.2), (75.5, 56.2), (75.2, 53.0)])


def draw(pose: dict, mannequin: bool = False) -> Image.Image:
    """Draw the strong 3/4-to-side combat idle sprite or exact-silhouette grey mannequin."""
    sp = dot.Sprite(MANNEQUIN_PAL if mannequin else PAL)

    dx, dy, tilt = pose.get('body', (0, 0, 0))
    body_map = rotation(BODY_PIVOT, offset(BODY_PIVOT, (dx, dy)), radians(tilt))

    neck_x, neck_y = body_map(65, 56)
    head_dx, head_dy = offset((round(neck_x) - 65, round(neck_y) - 56), pose.get('head', (0, 0)))
    head_tilt = pose.get('head_tilt', 0)
    head_map = rotation(HEAD_PIVOT, offset(HEAD_PIVOT, (head_dx, head_dy)), radians(head_tilt))

    # Top of back hair belongs directly to head_map; lower streaming locks add optional hair sway
    sway_x, sway_y = pose.get('hair', (0, 0))

    def back_hair_map(x, y):
        hx, hy = head_map(x, y)
        weight = max(0.0, (y - 52) / 24.0) ** 1.2
        return hx + sway_x * weight, hy + sway_y * weight

    hip_offset = pose.get('hips', (0, 0))
    left_joints = pose.get('left_leg') or pose.get('back_leg') or bend(
        LEFT_LEG, offset(body_map(*LEFT_LEG[0]), hip_offset),
        pose.get('left_ankle', LEFT_LEG[2]),
    )
    right_joints = pose.get('right_leg') or pose.get('front_leg') or bend(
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

    head_sp = MappedSprite(sp, head_map)

    # Layer order (back to front for strong 3/4-to-side depth)
    if not mannequin:
        halo(head_sp)
    back_hair(head_sp, MappedSprite(sp, back_hair_map))

    # Front/far leg drawn first, back/near leg overlaps hip cleanly; both boots grounded on y=103
    front_leg_and_boot(
        sp,
        MappedSprite(sp, leg_map(RIGHT_LEG, right_joints, pose.get('right_foot', 0), 'right_leg' in pose or 'front_leg' in pose)),
        mannequin=mannequin,
    )
    back_leg_and_boot(
        sp,
        MappedSprite(sp, leg_map(LEFT_LEG, left_joints, pose.get('left_foot', 0), 'left_leg' in pose or 'back_leg' in pose)),
        mannequin=mannequin,
    )

    # Far guard arm behind torso, reaching forward-up in front of chest
    far_maps = arm_maps(sp, FAR_ARM, far_joints, fit='far_arm' in pose)
    far_arm(sp, *far_maps, mannequin=mannequin)

    torso_and_vest(MappedSprite(sp, body_map), mannequin=mannequin)

    # Reverse-grip combat knife drawn before near hand so gloved fingers wrap over handle
    knife_map = rotation(NEAR_ARM[2], near_joints[2], knife_angle)
    combat_knife(MappedSprite(sp, knife_map))

    near_maps = arm_maps(sp, NEAR_ARM, near_joints, knife_angle, fit='near_arm' in pose)
    near_arm(sp, *near_maps, mannequin=mannequin)

    head(head_sp, blink=pose.get('blink', False), mannequin=mannequin)

    return sp.image()


if __name__ == '__main__':
    output = HERE / 'out'
    output.mkdir(exist_ok=True)
    draw({}, mannequin=False).save(output / 'standing.png')
    draw({}, mannequin=True).save(output / 'mannequin.png')
