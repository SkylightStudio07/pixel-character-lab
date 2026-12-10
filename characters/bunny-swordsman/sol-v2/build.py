"""Draw the bunny swordsman from a pose with the style-B part kit."""

from contextlib import contextmanager
from math import atan2, cos, floor, hypot, radians, sin, sqrt
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parents[1] / 'asuna' / 'claude'))
import dot

dot.SIZE = 128

PALETTE = {
    'k': '#000000', 'w': '#ffffff', 'h': '#8098c4', 'H': '#eaf4ff',
    'i': '#bbcfec', 'p': '#ff857d', 's': '#ffd4c6', 'd': '#e6ad99',
    'l': '#4f6781', 'B': '#97cdff', 'b': '#6293e2', 'g': '#cecece',
    't': '#76646a', 'T': '#493e48', 'a': '#6b8db6', 'n': '#465d82',
    'm': '#e4b96e', 'M': '#9e713e', 'v': '#e4eef5', 'V': '#7691aa',
    'r': '#35476e', 'R': '#728bb8', 'j': '#a5bfdd', 'f': '#273647',
}
GLYPH = {key: key for key in PALETTE}

BACK_LEG = ((64, 71), (64.5, 83), (61.5, 95))
FRONT_LEG = ((72, 71), (74.5, 83), (72.5, 96))
SWORD_ARM = ((73, 60), (79, 66), (86, 69))
FREE_ARM = ((60, 60), (55, 66), (56, 76))


class PoseSprite(dot.Sprite):
    transform = None

    @contextmanager
    def moved(self, transform):
        previous = self.transform
        self.transform = transform
        try:
            yield
        finally:
            self.transform = previous

    def _sh(self, path):
        path = super()._sh(path)
        if self.transform is None:
            return path
        return [tuple(c for point in zip(segment[::2], segment[1::2])
                      for c in self.transform(*point)) for segment in path]

    def glyph(self, x, y, keys, rows, clip=False):
        if self.transform is not None:
            x, y = map(round, self.transform(x, y))
        super().glyph(x, y, keys, rows, clip)

    def tilted_glyph(self, x, y, keys, rows):
        """Resample a glyph in local space so it stays solid when it tilts."""
        rows = [row.strip() for row in rows.strip().splitlines()]
        ox, oy = self.transform(x, y)
        ax, ay = self.transform(x + 1, y)
        bx, by = self.transform(x, y + 1)
        ax, ay, bx, by = ax - ox, ay - oy, bx - ox, by - oy
        determinant = ax * by - bx * ay
        w, h = len(rows[0]), len(rows)
        corners = [self.transform(x + dx, y + dy) for dx, dy in ((0, 0), (w, 0), (w, h), (0, h))]
        xs, ys = zip(*corners)
        for py in range(floor(min(ys)), floor(max(ys)) + 1):
            for px in range(floor(min(xs)), floor(max(xs)) + 1):
                dx, dy = px + .5 - ox, py + .5 - oy
                col = floor((dx * by - dy * bx) / determinant)
                row = floor((dy * ax - dx * ay) / determinant)
                if 0 <= col < w and 0 <= row < h and rows[row][col] != '.':
                    self.cur[px, py] = self.pal[keys[rows[row][col]]]


def offset(point, delta):
    return point[0] + delta[0], point[1] + delta[1]


def place_part(origin, target, angle=0, scale=(1, 1)):
    c, s = cos(angle), sin(angle)

    def transform(x, y):
        x, y = (x - origin[0]) * scale[0], (y - origin[1]) * scale[1]
        return target[0] + c * x - s * y, target[1] + s * x + c * y

    return transform


def aim_bone(rest, posed, fit=False, width=1):
    def angle(start, end):
        return atan2(end[1] - start[1], end[0] - start[0])

    rest_angle = angle(*rest)
    if not fit:
        return place_part(rest[0], posed[0], angle(*posed) - rest_angle)
    def length(start, end):
        return hypot(end[0] - start[0], end[1] - start[1])

    length_ratio = length(*posed) / length(*rest)
    local = place_part(rest[0], (0, 0), -rest_angle)
    place = place_part((0, 0), posed[0], angle(*posed), (length_ratio, width))
    return lambda x, y: place(*local(x, y))


def reach(rest, root, target):
    """Solve two fixed-length bones on the same bend side as the standing pose."""
    start, bend, end = rest
    if root == start and target == end:
        return rest

    upper = hypot(bend[0] - start[0], bend[1] - start[1])
    lower = hypot(end[0] - bend[0], end[1] - bend[1])
    dx, dy = target[0] - root[0], target[1] - root[1]
    distance = hypot(dx, dy)
    ux, uy = (dx / distance, dy / distance) if distance else (1, 0)
    span = min(upper + lower, max(abs(upper - lower), distance))
    along = (upper**2 - lower**2 + span**2) / (2 * span)
    across = sqrt(max(0, upper**2 - along**2))
    cross = (end[0] - start[0]) * (bend[1] - start[1]) - (end[1] - start[1]) * (bend[0] - start[0])
    if cross < 0:
        across = -across
    return (root, (root[0] + ux * along - uy * across, root[1] + uy * along + ux * across),
            (root[0] + ux * span, root[1] + uy * span))


def leg_curve(rest, posed, fit, width):
    thigh = aim_bone(rest[:2], posed[:2], fit, width)
    shin = aim_bone(rest[1:], posed[1:], fit, width)
    knee_y = rest[1][1]

    def transform(x, y):
        # Mesh the two outlines across the knee without adding an ink seam.
        if y < knee_y - 2:
            return thigh(x, y)
        if y > knee_y + 2:
            return shin(x, y)
        blend = (y - knee_y + 2) / 4
        tx, ty = thigh(x, y)
        sx, sy = shin(x, y)
        return tx + blend * (sx - tx), ty + blend * (sy - ty)

    return transform


def lock_curve(head_transform, sway, lift):
    def transform(x, y):
        amount = min(1, max(0, (y - 45) / 47)) ** 1.6
        hx, hy = head_transform(x, y)
        return hx + sway * amount, hy + lift * amount

    return transform


def posed_lock(head_transform, head_delta, guides):
    """Keep the root under the crown and blend into the traced tail swing."""
    top, middle, tip = guides

    def transform(x, y):
        if y <= 50:
            return head_transform(x, y)
        t = (y - 45) / 46
        a, b, c = (1 - t) * (1 - 2 * t), 4 * t * (1 - t), t * (2 * t - 1)
        tx = x + head_delta[0] + a * top[0] + b * middle[0] + c * tip[0]
        ty = y + head_delta[1] + a * top[1] + b * middle[1] + c * tip[1]
        if y >= 66:
            return tx, ty
        hx, hy = head_transform(x, y)
        blend = (y - 50) / 16
        blend = blend * blend * (3 - 2 * blend)
        return hx + blend * (tx - hx), hy + blend * (ty - hy)

    return transform


def hair_back(sp, head_transform, head_delta, sway, lift, locks=None):
    if locks is None:
        left, right = (lock_curve(head_transform, swing, lift) for swing in sway)
    else:
        left, right = (posed_lock(head_transform, head_delta, guides) for guides in locks)
    with sp.moved(right), sp.part(ink='k'):
        sp.fill('i', [(71, 42), (77, 42), (80, 46, 80, 51, 83, 57),
                      (87, 64, 90, 70, 90, 77), (90, 84, 86, 91, 81, 93),
                      (78, 94, 74, 92, 74, 89), (74, 87, 76, 85, 78, 85),
                      (77, 87, 77, 90, 79, 89), (82, 88, 83, 82, 83, 77),
                      (83, 69, 78, 62, 77, 56), (76, 51, 73, 47, 71, 42)])
        sp.shade('h', [(71, 42), (76, 43), (79, 47, 78, 53, 82, 59),
                       (85, 64, 87, 70, 87, 77), (88, 84, 84, 88, 80, 91),
                       (77, 93, 75, 92, 74, 90), (74, 85), (78, 84), (82, 82),
                       (83, 72, 81, 66, 76, 61), (72, 51), (71, 42)])
        sp.shade('H', [(81, 55), (84, 59, 87, 63, 88, 67), (86, 66),
                       (84, 63, 81, 60, 81, 55)])
    with sp.moved(left), sp.part(ink='k'):
        sp.fill('i', [(54, 45), (59, 49), (56, 53, 55, 59, 55, 64),
                      (54, 69, 53, 76, 54, 82), (54, 86, 55, 88, 57, 89),
                      (58, 89, 58, 87, 57, 85), (60, 86, 61, 90, 58, 92),
                      (55, 94, 50, 91, 48, 87), (45, 81, 46, 69, 47, 64),
                      (48, 56, 49, 49, 54, 45)])
        sp.shade('h', [(54, 46), (60, 48), (57, 62), (55, 77), (55, 83),
                       (55, 87, 57, 90, 61, 88), (61, 94), (56, 94),
                       (51, 90, 50, 84, 50, 78), (50, 70, 53, 57, 54, 46)])
        sp.shade('H', [(51, 53), (54, 52), (51, 58, 51, 66, 49, 71),
                       (49, 66, 48, 61, 51, 53)])
        sp.shade('H', [(46, 75), (49, 77), (49, 81), (50, 85), (48, 85), (46, 82)])


def legs(sp, back, front, fit=False, foot_angles=(0, 0), widths=(1, 1)):
    with sp.moved(leg_curve(BACK_LEG, back, fit, widths[0])), sp.part(ink='k'):
        sp.fill('t', [(63, 68), (65, 68), (66, 70), (68, 73), (68, 77),
                      (67, 77), (67, 80), (66, 80), (66, 83), (65, 83),
                      (65, 87), (64, 87), (64, 90), (63, 90), (63, 93),
                      (62, 93), (62, 94), (59, 94), (59, 93), (60, 93),
                      (60, 85), (61, 85), (61, 73), (62, 73), (62, 69)])
        sp.shade('T', [(61, 72), (64, 74), (63, 79), (64, 81), (63, 86),
                       (62, 89), (62, 95), (58, 95), (60, 83)])
    with sp.moved(leg_curve(FRONT_LEG, front, fit, widths[1])), sp.part(ink='k'):
        sp.fill('t', [(71, 69), (73, 69), (74, 70), (74, 72), (75, 72),
                      (75, 75), (76, 75), (76, 80), (75, 80), (75, 83),
                      (74, 83), (74, 95), (71, 95), (71, 92), (70, 92),
                      (70, 86), (71, 86), (71, 81), (70, 80), (70, 78),
                      (69, 78), (69, 74), (70, 73), (71, 72)])
        sp.shade('T', [(72, 70), (76, 72), (77, 81), (75, 85), (75, 96),
                       (72, 96), (72, 88), (73, 83), (72, 81), (73, 76)])
    with sp.moved(place_part(BACK_LEG[2], back[2], radians(foot_angles[0]))), sp.part(ink='k'):
        shoe = sp.tilted_glyph if foot_angles[0] else sp.glyph
        shoe(57, 94, GLYPH, '''
            .HHHH
            .HHHH
            ..Hi.
            ..Hi.
            .Hii.
            .HHi.
            .HHH.
            HHHii
            fffff''')
    with sp.moved(place_part(FRONT_LEG[2], front[2], radians(foot_angles[1]))), sp.part(ink='k'):
        shoe = sp.tilted_glyph if foot_angles[1] else sp.glyph
        shoe(71, 95, GLYPH, '''
            HHHH..
            HHHH..
            .ii...
            .ii...
            iHH...
            iHHH..
            iHHHHH
            ffffff''')


def sword(sp):
    with sp.part(ink='k'):
        sp.fill('V', [(88, 76), (92, 74), (99, 89), (102, 97), (96, 92)])
        sp.shade('v', [(88, 76), (90, 75), (100, 93), (99, 94), (96, 92)])
    with sp.part(ink='k'):
        sp.fill('T', [(82, 64), (84, 63), (92, 75), (89, 76)])
        sp.shade('M', [(86, 69), (87, 68), (92, 75), (90, 76)])
        sp.fill('m', [(82, 63), (84, 62), (85, 64), (83, 65), (82, 65)])
    with sp.part(ink='k'):
        sp.fill('m', [(85, 78), (85, 76), (87, 76), (92, 73), (93, 71),
                      (95, 71), (95, 73), (93, 75), (87, 79), (85, 80)])
        sp.shade('M', [(85, 78), (88, 77), (91, 75), (92, 75), (91, 78),
                       (87, 81), (85, 81)])


def far_arm(sp, joints, fit=False):
    upper = aim_bone(SWORD_ARM[:2], joints[:2], fit)
    lower = aim_bone(SWORD_ARM[1:], joints[1:], fit)
    with sp.moved(upper), sp.part(ink='k'):
        sp.fill('a', [(71, 58), (74, 58), (80, 64), (78, 68), (75, 66), (72, 63)])
        sp.shade('n', [(71, 60), (74, 61), (76, 64), (79, 65), (78, 69), (74, 67)])
    with sp.moved(lower), sp.part(ink='k'):
        sp.fill('a', [(79, 63), (85, 67), (83, 71), (77, 68), (77, 66)])
        sp.shade('n', [(77, 65), (79, 66), (82, 67), (85, 69), (83, 72), (77, 69)])
        # The turned cuff crosses the forearm at the wrist.
        sp.shade('i', [(80, 64), (86, 67), (84, 72), (78, 70)])
        sp.shade('H', [(80, 64), (86, 67), (84, 69), (79, 67)])
    if fit:  # The gripping fist is drawn in the sword's local space.
        return
    with sp.moved(lower), sp.part(ink='k'):
        sp.fill('t', [(84, 66), (86, 66), (88, 68), (88, 70), (86, 72),
                      (84, 72), (82, 70), (83, 68)])
        sp.shade('T', [(82, 68), (85, 70), (88, 69), (88, 72), (83, 73)])


def sword_fist(sp):
    with sp.part(ink='k'):
        sp.fill('t', [(82.5, 66), (84, 64.5), (86, 65), (88.5, 67.5), (90, 71.5),
                      (89, 74), (86, 74), (84, 72.5), (82, 69.5)])
        sp.shade('T', [(82, 68), (85, 70), (88, 72), (90, 72), (90, 75), (83, 75)])


def jacket(sp):
    with sp.part(ink='k'):
        sp.fill('a', [(61, 69), (66, 68), (68, 72), (66, 76), (63, 79),
                      (60, 78), (58, 76), (59, 72)])
        sp.shade('n', [(64, 70), (68, 69), (68, 77), (63, 80), (58, 78),
                       (58, 75), (62, 76), (64, 74)])
        sp.shade('j', [(61, 72), (63, 72), (62, 75), (60, 75)])
    with sp.part(ink='k'):
        sp.fill('a', [(68, 68), (73, 67), (75, 70), (75, 76), (73, 79),
                      (70, 78), (69, 75)])
        sp.shade('n', [(72, 69), (75, 69), (76, 77), (73, 80), (69, 78),
                       (69, 75), (72, 76), (73, 74)])
        sp.shade('j', [(69, 70), (71, 70), (72, 74), (70, 74)])
    with sp.part(ink='k'):
        sp.fill('w', [(63, 55), (69, 55), (73, 58), (74, 61), (72, 64),
                      (72, 67), (73, 68), (65, 71), (61, 69), (62, 65),
                      (58, 61), (60, 58)])
        sp.shade('H', [(70, 58), (73, 60), (74, 64), (71, 68), (65, 70),
                       (64, 68), (65, 66), (68, 64), (70, 62)])
        sp.shade('i', [(69, 64), (73, 63), (73, 67), (69, 70), (66, 69),
                       (66, 67), (68, 67), (68, 65)])
        # Frame the blouse with open lapels and a turned collar.
        sp.shade('a', [(60, 55), (63, 55), (62, 57), (61, 60), (61, 62),
                       (60, 63), (58, 64), (57, 59)])
        sp.shade('n', [(69, 55), (74, 56), (75, 61), (73, 65), (74, 69),
                       (69, 70), (70, 65), (71, 62), (70, 60), (68, 58)])
        sp.shade('n', [(62, 55), (70, 55), (71, 57), (68, 57), (67, 58),
                       (65, 58), (64, 57), (61, 57)])
        sp.shade('a', [(70, 57), (72, 57), (74, 59), (74, 62), (72, 61)])
    with sp.part(ink='k'):
        sp.fill('T', [(60, 68), (65, 69), (73, 66), (74, 68), (66, 72), (60, 71)])
        sp.shade('t', [(60, 68), (64, 69), (64, 71), (60, 71)])
        sp.shade('M', [(65, 69), (69, 67), (72, 68), (70, 71), (66, 72)])
        sp.shade('m', [(65, 69), (69, 67), (70, 68), (68, 70), (65, 71)])


def near_arm(sp, joints, fit=False):
    upper = aim_bone(FREE_ARM[:2], joints[:2], fit)
    lower = aim_bone(FREE_ARM[1:], joints[1:], fit)
    with sp.moved(upper), sp.part(ink='k'):
        sp.fill('a', [(59, 58), (63, 60), (61, 64), (57, 68), (53, 66), (55, 62)])
        sp.shade('j', [(59, 58), (62, 59), (61, 61), (58, 62), (55, 64), (56, 61)])
        sp.shade('n', [(61, 63), (62, 63), (57, 69), (53, 67), (53, 65), (57, 65)])
    with sp.moved(lower), sp.part(ink='k'):
        sp.fill('a', [(54, 65), (57, 66), (58, 71), (58, 74), (54, 75), (53, 72), (53, 67)])
        sp.shade('n', [(56, 65), (58, 66), (59, 75), (55, 75), (56, 71)])
        sp.shade('i', [(52, 70), (55, 70), (59, 69), (59, 74), (53, 75)])
        sp.shade('H', [(52, 70), (56, 70), (56, 73), (53, 74)])
    hand = aim_bone(FREE_ARM[:0:-1], joints[:0:-1]) if fit else lower
    with sp.moved(hand), sp.part(ink='k'):
        sp.fill('t', [(54, 73), (57, 73), (59, 75), (59, 77), (57, 79), (54, 79),
                      (53, 77), (53, 75)])
        sp.shade('T', [(58, 74), (60, 74), (60, 80), (53, 80), (53, 77), (57, 77)])


def head(sp, blink, ears=None, tilt_face=False, face_shift=0):
    with sp.moved(ears or sp.transform), sp.part(ink='k', dy=2):
        sp.fill('w', [(63, 21), (64, 21), (64, 41), (60, 41), (60, 30), (61, 30), (61, 24)])
        sp.shade('p', [(62, 27), (63, 27), (63, 39), (61, 39), (61, 28), (62, 28)])
        sp.fill('w', [(68, 21), (69, 21), (71, 24), (71, 30), (72, 30), (72, 41), (68, 41)])
        sp.shade('p', [(69, 27), (70, 27), (70, 28), (71, 28), (71, 39), (69, 39)])
        sp.shade('b', [(59, 37), (61, 37), (62, 39), (60, 40)])
        sp.shade('b', [(70, 37), (72, 36), (72, 40), (69, 40)])
    with sp.part(ink='k'):
        sp.fill('H', [(51, 44), (54, 43), (56, 41), (61, 39), (63, 39),
                      (66, 40), (69, 39), (72, 39), (75, 41), (78, 43),
                      (77, 43), (77, 46), (79, 49), (76, 49), (76, 52),
                      (77, 56), (75, 56), (73, 54), (72, 55), (64, 55),
                      (62, 57), (61, 60), (60, 57), (58, 56), (58, 52),
                      (56, 52), (56, 50), (52, 51), (53, 48), (50, 48),
                      (48, 47)])
        sp.shade('i', [(48, 43), (55, 43), (59, 44, 61, 41, 66, 41),
                       (65, 42, 62, 42, 60, 47), (59, 50, 58, 52, 55, 53),
                       (52, 52), (48, 47)])
        sp.shade('i', [(69, 39), (76, 38, 79, 43, 80, 50), (76, 53),
                       (75, 48, 73, 45, 69, 43), (68, 45, 66, 46, 65, 46),
                       (67, 44, 66, 41, 69, 39)])
        sp.shade('h', [(57, 48), (60, 46), (59, 51, 59, 55, 62, 59),
                       (61, 61), (57, 57), (57, 49)])
        sp.shade('h', [(75, 48), (77, 49), (78, 57), (75, 57), (73, 54), (75, 48)])
    with sp.part(ink='k'):
        # The two loose ends fan out where the ribbon lies over the rear lock.
        sp.fill('n', [(52, 47), (55, 48), (54, 50), (52, 52), (51, 55),
                      (50, 53), (49, 54), (49, 51)])
        sp.fill('r', [(54, 47), (56, 48), (56.5, 50), (58, 53.5), (56.5, 53),
                      (55.5, 55.5), (54.5, 53), (54, 51)])
        sp.shade('R', [(51, 49), (53, 49), (53, 51), (49, 53), (49, 51)])
    with sp.part(ink='k'):
        sp.fill('r', [(48, 45), (50, 43), (52, 44), (54, 46), (56, 44),
                      (58, 44), (59, 46), (57, 48), (55, 48), (54, 50),
                      (52, 48), (50, 49), (48, 48)])
        sp.shade('R', [(48, 45), (50, 43), (52, 44), (52, 46), (48, 47)])
        sp.shade('n', [(55, 44), (59, 44), (59, 47), (57, 48), (54, 47), (54, 45)])
        sp.shade('R', [(53, 46), (55, 46), (56, 47), (55, 49), (53, 50)])
    face = '''
            .....s..s...
            l..sss..ss.l
            .lllss.ssll.
            lllllsssllll
            .lgbbsssbgl.
            .swBBsssBw..
            .ssssssddd..
            .sssspppdd..
            ...ssppdd...
            ............'''
    if blink:
        face = '''
            .....s..s...
            ...sss..ss..
            .sssss.ssss.
            .ss.ssssss..
            ll..lssslll.
            .lllssssss..
            .ssssssddd..
            .sssspppdd..
            ...ssppdd...
            ............'''
    with sp.part():
        glyph = sp.tilted_glyph if tilt_face else sp.glyph
        glyph(62 + face_shift, 46, GLYPH, face)


def slash_trail(sp):
    with sp.part():
        sp.fill('i', [(87, 27), (104, 29, 122, 42, 123, 58),
                      (124, 65, 121, 69, 113, 72), (117, 66, 118, 60, 116, 54),
                      (112, 42, 99, 33, 87, 27)])
        sp.shade('v', [(90, 28), (106, 30, 122, 44, 123, 58),
                       (124, 64, 121, 68, 117, 70), (121, 62, 119, 54, 115, 47),
                       (108, 37, 99, 32, 90, 28)])


def draw(pose):
    """Offsets use pixels, angles use degrees, and hand and ankle targets use canvas coordinates."""
    body = pose.get('body', (0, 0))
    hips = pose.get('hips', body)
    pivot = (67, 71)
    torso = place_part(pivot, offset(pivot, body), radians(pose.get('lean', 0)), pose.get('torso_scale', (1, 1)))
    neck_x, neck_y = torso(67, 56)
    head_delta = pose.get('head', (round(neck_x - 67), round(neck_y - 56)))
    head_origin = (66, 49)
    face_angle = pose.get('head_tilt', 0)
    head_scale = pose.get('head_scale', (1, 1))
    head_transform = place_part(head_origin, offset(head_origin, head_delta), radians(face_angle), head_scale)
    swipe = pose.get('sword_angle', 0)
    sword_joints = pose.get('sword_arm') or reach(
        SWORD_ARM, torso(*SWORD_ARM[0]), pose.get('sword_hand', offset(SWORD_ARM[2], body)))
    free_joints = pose.get('free_arm') or reach(
        FREE_ARM, torso(*FREE_ARM[0]), pose.get('free_hand', offset(FREE_ARM[2], body)))
    back = pose.get('back_leg') or reach(BACK_LEG, offset(BACK_LEG[0], hips), pose.get('back_ankle', BACK_LEG[2]))
    front = pose.get('front_leg') or reach(FRONT_LEG, offset(FRONT_LEG[0], hips), pose.get('front_ankle', FRONT_LEG[2]))
    traced_grip = 'sword_arm' in pose
    grip = place_part(SWORD_ARM[2], sword_joints[2], radians(swipe))

    sp = PoseSprite(PALETTE)
    if pose.get('trail'):
        slash_trail(sp)
    hair_back(sp, head_transform, head_delta, pose.get('sway', (0, 0)),
              pose.get('hair_lift', 0), pose.get('locks'))
    fit_legs = 'back_leg' in pose or 'front_leg' in pose
    legs(sp, back, front, fit_legs, pose.get('foot_angles', (0, 0)), pose.get('leg_widths', (1, 1)))
    if not traced_grip:
        with sp.moved(grip):
            sword(sp)
    far_arm(sp, sword_joints, traced_grip)
    with sp.moved(torso):
        jacket(sp)
    near_arm(sp, free_joints, 'free_arm' in pose)
    if traced_grip:
        with sp.moved(grip):
            sword(sp)
            sword_fist(sp)

    ear_base = (66, 40)
    ear_angle = pose.get('ear_tilt', face_angle)
    ear_target = offset(head_transform(*ear_base), (pose.get('ear_shift', 0), 0))
    ears = place_part(ear_base, ear_target, radians(ear_angle), head_scale)
    with sp.moved(head_transform):
        head(sp, pose.get('blink', False), ears, face_angle != 0 or head_scale != (1, 1),
             pose.get('face_shift', 0))
    return sp.image()


if __name__ == '__main__':
    out = HERE / 'out'
    out.mkdir(exist_ok=True)
    draw({}).save(out / 'standing.png')
