"""Draw light, normal, or heavy slash effects on the padded attack canvas."""

import argparse
import sys
from math import atan2, cos, hypot, pi, radians, sin, sqrt
from pathlib import Path

from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
from anim import ATTACK
from build import PALETTE, SWORD_ARM


SIZE = (160, 128)
PAD = 16
CUT = 4
OUT = Path(__file__).resolve().parent / 'out' / 'attack-smear'

# The blade polygon in build.sword ends at this point in the rest pose.
REST_TIP = (102, 97)
REST_HAND = SWORD_ARM[-1]
DX, DY = (tip - hand for tip, hand in zip(REST_TIP, REST_HAND))
REACH = hypot(DX, DY)
REST_ANGLE = atan2(DY, DX)

WHITE = PALETTE['w']
PALE = PALETTE['H']
ICE = PALETTE['i']
BLUE = PALETTE['B']
DARK = PALETTE['b']
DUST = PALETTE['V']
DUST_LIGHT = PALETTE['h']


def blade_sweep(end=CUT, *, blade_edge=True):
    """Interpolate the grip and rotation between consecutive rig poses."""
    guard, cut = ATTACK[end - 1:end + 1]
    x, y = guard['sword_arm'][-1]
    end_x, end_y = cut['sword_arm'][-1]
    angle = REST_ANGLE + radians(guard['sword_angle'])
    turn = radians(cut['sword_angle'] - guard['sword_angle'])

    def point(t, reach, advance=0, *, snap=True):
        a = angle + t * turn
        # At contact, run along the blade's upper edge and leave its lower edge visible.
        if end == CUT and blade_edge:
            advance -= t ** 4
        xy = (
            PAD + x + t * (end_x - x) + reach * cos(a) - advance * sin(a),
            y + t * (end_y - y) + reach * sin(a) + advance * cos(a),
        )
        return tuple(map(round, xy)) if snap else xy

    return point


def outer(t):
    return REACH + 8 * sin(t * .85 * pi) + 3 * t ** 6


def inner(t):
    return REACH - (REACH - 8) * t ** 2.7


def rounded_rim(t):
    # Curve the outer corner into the leading edge over the last few pixels.
    end = max(0, (t - .90) / .10)
    return outer(t) - 4.2 * (1 - sqrt(max(0, 1 - end * end)))


def ribbon(draw, point, start, end, outside, inside, colour):
    ts = [start + (end - start) * i / 48 for i in range(49)]
    rim = [point(t, outside(t)) for t in ts]
    hem = [point(t, inside(t)) for t in reversed(ts)]
    draw.polygon(rim + hem, fill=colour)


def draw_cut(draw, point):
    ribbon(draw, point, 0, 1, rounded_rim, inner, DARK)
    ribbon(draw, point, .045, 1, rounded_rim, lambda t: inner(t) + 1.4 * (1 - t ** 3), BLUE)
    ribbon(draw, point, .23, 1, rounded_rim, lambda t: outer(t) - 16 * (t - .23) ** 1.3, PALE)
    ribbon(draw, point, .945, 1, rounded_rim, lambda t: inner(t) + 1.2, PALE)
    draw.line((point(1, inner(1)), point(1, rounded_rim(1))), fill=WHITE)


def draw_follow_through(draw, point):
    def width(t):
        return min(4.2 * t, 58 * (.98 - t))

    ribbon(draw, point, .14, .98, outer, lambda t: outer(t) - width(t), BLUE)
    ribbon(draw, point, .42, .98, outer,
           lambda t: outer(t) - min(2.8 * (t - .42), .7 * width(t)), PALE)
    draw.point(point(.10, outer(.10)), fill=DARK)
    draw.line((point(.74, outer(.74) + 3), point(.74, outer(.74) + 4)), fill=WHITE)
    draw.point(point(.86, outer(.86) + 6), fill=WHITE)
    draw.line((point(.99, outer(.99) + 3, 2), point(.99, outer(.99) + 4, 3)), fill=WHITE)


def draw_breakup(draw, point):
    for t in (.15, .25, .41, .52, .67):
        draw.point(point(t, outer(t)), fill=BLUE)
    for start, end in ((.56, .59), (.73, .76), (.87, .91)):
        ribbon(draw, point, start, end, outer, lambda t: outer(t) - .7, BLUE)
    draw.point(point(.77, outer(.77) + 7, 2), fill=WHITE)
    draw.point(point(1, outer(1) + 8, 5), fill=WHITE)


def draw_last_specks(draw, point):
    for t in (.58, .76, .9):
        draw.point(point(t, outer(t)), fill=BLUE)


def light_rim(t):
    return REACH + 4 * sin(.85 * pi * t) + 1.5 * t ** 6


def draw_light_cut(draw, point):
    def hem(t):
        return light_rim(t) - 3.3 * t ** .65

    ribbon(draw, point, 0, 1, light_rim, hem, ICE)
    ribbon(draw, point, .42, 1, light_rim, light_rim, PALE)
    ribbon(draw, point, .74, 1, light_rim, light_rim, WHITE)
    draw.line((point(1, hem(1)), point(1, light_rim(1))), fill=WHITE)


def draw_light_residue(draw, point):
    for start, end in ((.27, .30), (.46, .50), (.65, .71), (.82, .87), (.95, .97)):
        ribbon(draw, point, start, end, light_rim, light_rim, BLUE)
    draw.point(point(.89, light_rim(.89) + 3), fill=PALE)


def heavy_rim(t):
    return rounded_rim(t) + 9.5 * t ** 1.15 + 9 * (1 - t) ** 4


def heavy_hem(t):
    return inner(t) - 5 * t ** 2 + 6 * (1 - t) ** 6


def raise_rim(t):
    return REACH + 9 * t ** 1.45


def draw_heavy_cut(draw, point, raise_blade, tangent):
    # The raise turns back before the cut. Its outer edge joins the crescent
    # above the guard tip, where the two swept paths are separated by a few pixels.
    ribbon(draw, raise_blade, 0, 1, raise_rim, lambda t: REACH + 6 * t ** 1.45, BLUE)
    ribbon(draw, raise_blade, .25, 1, raise_rim, lambda t: raise_rim(t) - .9, PALE)

    ribbon(draw, point, 0, 1, heavy_rim, heavy_hem, DARK)
    ribbon(draw, point, 0, 1, heavy_rim,
           lambda t: heavy_hem(t) + 4.5 * t ** 1.8 + .7 * (1 - t) ** 5, BLUE)
    ribbon(draw, point, 0, 1, heavy_rim,
           lambda t: heavy_rim(t) - 20 * t ** 1.55 - 1.2 * (1 - t) ** 3, PALE)
    ribbon(draw, point, .38, .97, heavy_rim, lambda t: heavy_rim(t) - .8, WHITE)
    draw.line((point(1, heavy_hem(1) + 1.8), point(1, heavy_rim(1))), fill=WHITE, width=2)

    def echo(t):
        return heavy_rim(t) + 5

    ribbon(draw, point, .40, .90, echo,
           lambda t: echo(t) - 1.4 * sin(pi * (t - .40) / .50), PALE)

    for t, gap, length in ((.82, 9, 5), (.93, 5, 6), (.97, 2, 5)):
        start = point(t, heavy_rim(t) + gap, 4)
        draw.line((start, shifted(start, tangent, length - 1)), fill=PALE)


def draw_heavy_residue(draw, point, raise_blade, age):
    if age == 1:
        for start, end, width in ((.13, .24, 1.2), (.39, .58, 2.2), (.65, .96, 5.1)):
            ribbon(draw, point, start, end, heavy_rim,
                   lambda t: heavy_rim(t) - min(width, (t - start) * 33, (end - t) * 45),
                   BLUE)
        ribbon(draw, point, .72, .94, heavy_rim, lambda t: heavy_rim(t) - 1.1, PALE)
        draw.point(raise_blade(.64, raise_rim(.64)), fill=BLUE)
    elif age == 2:
        for start, end in ((.31, .33), (.47, .51), (.63, .65), (.74, .78), (.84, .88), (.92, .96)):
            ribbon(draw, point, start, end, heavy_rim, lambda t: heavy_rim(t) - .6, BLUE)
    else:
        for t in ((.48, .68, .81, .93) if age == 3 else (.77, .90)):
            draw.point(point(t, heavy_rim(t)), fill=BLUE)


def shifted(origin, direction, distance):
    x, y = origin
    dx, dy = direction
    return round(x + dx * distance), round(y + dy * distance)


def draw_glint(draw, tip):
    x, y = tip
    draw.line((x - 2, y, x + 2, y), fill=PALE)
    draw.line((x, y - 3, x, y + 3), fill=PALE)
    draw.point(tip, fill=WHITE)


def draw_burst(draw, center, age):
    x, y = center
    if age == 0:
        for dx, dy in ((-4, 1), (-2, 4), (2, 5), (6, 2), (4, -3)):
            draw.line((x, y, x + dx, y + dy), fill=PALE)
        draw.polygon(((x - 2, y), (x, y - 1), (x + 3, y), (x + 1, y + 2), (x, y + 2)),
                     fill=WHITE)
    elif age == 1:
        draw.line((x - 1, y, x + 2, y), fill=PALE)
        draw.line((x, y - 1, x, y + 2), fill=PALE)
        draw.point(center, fill=WHITE)
    elif age == 2:
        draw.point(center, fill=PALE)


# Source, birth frame, lifetime, and horizontal/vertical velocity in pixels per frame.
SPARKS = (
    ('burst', 0, 3, 3.8, 1.0),
    ('burst', 0, 2, 1.4, 3.8),
    ('burst', 0, 4, 3.6, -1.4),
    ('tip', 0, 2, -1.0, 4.1),
    ('burst', 1, 3, 2.7, 2.8),
    ('tip', 1, 3, -.9, 2.5),
    ('tip', 1, 2, 4.3, -2.5),
    ('burst', 2, 3, 2.7, -.2),
)


def draw_sparks(draw, tip, burst, age):
    for source, birth, lifetime, dx, dy in SPARKS:
        elapsed = age - birth
        if not 0 <= elapsed < lifetime:
            continue
        x, y = burst if source == 'burst' else tip
        step = elapsed + 1.6
        x, y = round(x + step * dx), round(y + step * dy + .5 * elapsed ** 2)
        if elapsed == 0:
            end = (x + 1, y) if abs(dx) > abs(dy) else (x, y + 1)
            draw.line(((x, y), end), fill=PALE)
        else:
            draw.point((x, y), fill=BLUE if elapsed > 1 else PALE)


def draw_dust(draw, age):
    x, y = ATTACK[CUT]['front_leg'][-1]
    x, y = round(x + PAD), round(y + 6)
    if age == 0:
        draw.ellipse((x - 6, y - 2, x - 2, y), fill=DUST)
        draw.ellipse((x - 9, y - 1, x - 6, y + 1), fill=DUST_LIGHT)
        draw.ellipse((x + 5, y - 1, x + 8, y + 1), fill=DUST)
    elif age == 1:
        draw.line((x - 10, y - 2, x - 7, y - 2), fill=DUST)
        draw.line((x + 7, y - 2, x + 9, y - 2), fill=DUST)
        draw.point((x - 12, y), fill=DUST_LIGHT)
    elif age == 2:
        draw.point(((x - 13, y - 2), (x - 9, y - 3), (x + 11, y - 3)), fill=DUST)


def heavy_frames(point):
    raise_blade = blade_sweep(CUT - 1)
    blade = blade_sweep(blade_edge=False)
    start = blade(.94, REACH, snap=False)
    tip = blade(1, REACH, snap=False)
    dx, dy = (b - a for a, b in zip(start, tip))
    length = hypot(dx, dy)
    tangent = dx / length, dy / length
    burst = shifted(tip, tangent, 4)

    glint = Image.new('RGBA', SIZE)
    draw_glint(ImageDraw.Draw(glint), raise_blade(1, REACH))
    yield CUT - 1, glint

    for age in range(5):
        image = Image.new('RGBA', SIZE)
        draw = ImageDraw.Draw(image)
        if age == 0:
            draw_heavy_cut(draw, point, raise_blade, tangent)
        else:
            draw_heavy_residue(draw, point, raise_blade, age)
        draw_sparks(draw, tip, burst, age)
        draw_burst(draw, burst, age)
        draw_dust(draw, age)
        yield CUT + age, image


def painted_frames(point, painters):
    for frame, paint in enumerate(painters, CUT):
        image = Image.new('RGBA', SIZE)
        paint(ImageDraw.Draw(image), point)
        yield frame, image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('level', nargs='?', default='normal', choices=('light', 'normal', 'heavy'))
    level = parser.parse_args().level
    point = blade_sweep()
    out = OUT if level == 'normal' else OUT.with_name(f'{OUT.name}-{level}')
    if level == 'heavy':
        frames = heavy_frames(point)
    elif level == 'light':
        frames = painted_frames(point, (draw_light_cut, draw_light_residue))
    else:
        frames = painted_frames(point, (draw_cut, draw_follow_through, draw_breakup, draw_last_specks))
    out.mkdir(parents=True, exist_ok=True)
    for frame, image in frames:
        image.save(out / f'{frame:02}.png')


if __name__ == '__main__':
    main()
