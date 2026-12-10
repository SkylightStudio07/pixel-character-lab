"""Render the blade's swept path as light, normal, or heavy slash overlays."""

import argparse
import sys
from math import atan2, cos, hypot, pi, radians, sin

from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
from anim import ATTACK, HERE
from build import BLADE_TIP, NEAR_ARM, PAL


SIZE = (160, 128)
PAD = 16
GUARD, CUT, IMPACT, SETTLE = 4, 5, 6, 8
GRIP = NEAR_ARM[-1]
DX, DY = (tip - grip for tip, grip in zip(BLADE_TIP, GRIP))
REACH = hypot(DX, DY)
REST_ANGLE = atan2(DY, DX)

WHITE, PALE, ICE, BLUE, DEEP = (PAL[c] for c in ('w', 'H', 'i', 'B', 'b'))
DUST, DUST_LIGHT = PAL['h'], PAL['i']


def sweep(end):
    """Interpolate the rig's moving fist and rotation between attack poses."""
    before, after = ATTACK[end - 1:end + 1]
    x, y = before['sword_arm'][-1]
    end_x, end_y = after['sword_arm'][-1]
    angle = REST_ANGLE + radians(before['sword'])
    # The signed angles turn 195 degrees through the legs between 05 and 06.
    turn = radians(after['sword'] - before['sword'])

    def point(t, reach=REACH):
        a = angle + turn * t
        if end == IMPACT:
            # Underlay 14 foreshortens the middle of the sweep across the legs.
            reach -= 8 * sin(pi * t) ** 2
        return (PAD + x + (end_x - x) * t + reach * cos(a),
                y + (end_y - y) * t + reach * sin(a))

    return point


def pixel(point):
    return round(point[0]), round(point[1])


def rim(t, strength):
    return REACH + strength * 2.5 * sin(pi * t)


def band(draw, path, start, end, outside, width, colour):
    steps = max(2, round(96 * (end - start)))
    ts = [start + (end - start) * i / steps for i in range(steps + 1)]
    outer = [pixel(path(t, outside(t))) for t in ts]
    inner = [pixel(path(t, outside(t) - width(t))) for t in reversed(ts)]
    draw.polygon(outer + inner, fill=colour)


def paint_cut(draw, path, strength, *, front=False):
    growth, taper = (13, 30) if front else (8, 40)

    def edge(t):
        return rim(t, strength)

    def depth(t):
        return strength * min(growth * t, 2 + taper * (1 - t))

    if strength < 1:
        band(draw, path, 0, 1, edge, depth, ICE)
        band(draw, path, .52, 1, edge, lambda t: .8, PALE)
    else:
        band(draw, path, 0, 1, edge, depth, DEEP)
        band(draw, path, .1, 1, edge, lambda t: depth(t) * .78, BLUE)
        band(draw, path, .26, 1, edge, lambda t: depth(t) * .56, ICE)
        band(draw, path, .58, 1, edge, lambda t: depth(t) * .29, PALE)
    band(draw, path, .88, 1, edge, lambda t: .4 * strength, WHITE)


def residue(draw, path, strength, age):
    def edge(t):
        return rim(t, strength)

    if age == 1:
        if strength < 1:
            portions = ((.58, .62), (.88, 1))
        else:
            portions = ((.34, .38), (.56, .62), (.84, 1))
        for start, end in portions:
            band(draw, path, start, end, edge, lambda t: strength * (t - start) * 6, BLUE)
    elif age == 2 and strength >= 1:
        for start, end in ((.50, .53), (.62, .68), (.79, .86), (.94, 1)):
            band(draw, path, start, end, edge, lambda t: .8 * strength, BLUE)
    else:
        times = (.68, .80, .93) if age == 2 else (.76, .91)
        draw.point([pixel(path(t, edge(t))) for t in times], fill=BLUE)


def tip_trail(draw, path, strength, frame):
    start = {GUARD: .15, IMPACT + 1: .14, SETTLE: .56}[frame] + .16 * (1 - strength)
    colour = ICE if frame == GUARD else BLUE
    band(draw, path, start, 1, lambda t: REACH, lambda t: strength * (t - start), colour)
    if frame != GUARD:
        band(draw, path, .8, 1, lambda t: REACH, lambda t: .45, ICE)


def join_blade_tip(draw, path, colour):
    # The rotated needle can rasterize short of its geometric endpoint.
    draw.line((pixel(path(1, REACH - 2)), pixel(path(1))), fill=colour)


def glint(draw, tip):
    x, y = pixel(tip)
    draw.line((x - 2, y, x + 2, y), fill=PALE)
    draw.line((x, y - 3, x, y + 3), fill=PALE)
    draw.point((x, y), fill=WHITE)


def heavy_trails(draw, path, strength):
    def echo(t):
        return rim(t, strength) + 5

    band(draw, path, .30, .65, echo, lambda t: 1.4 * sin(pi * (t - .30) / .35), PALE)
    for t, offset in ((.72, 7), (.83, 5)):
        reach = rim(t, strength) + offset
        draw.line((pixel(path(t - .025, reach)), pixel(path(t + .025, reach))), fill=PALE)


def burst(draw, center, age):
    x, y = pixel(center)
    if age == 0:
        for dx, dy in ((-6, 1), (-3, -4), (2, -5), (5, 0), (3, 5), (-1, 4)):
            draw.line((x, y, x + dx, y + dy), fill=PALE)
        draw.polygon(((x - 2, y), (x, y - 2), (x + 2, y - 1),
                      (x + 1, y + 2), (x - 1, y + 2)), fill=WHITE)
    elif age == 1:
        draw.line((x - 2, y, x + 2, y), fill=PALE)
        draw.line((x, y - 2, x, y + 1), fill=PALE)
        draw.point((x, y), fill=WHITE)
    elif age == 2:
        draw.point((x, y), fill=PALE)


# Birth, lifetime, and velocity in pixels per frame, relative to the strike.
SPARKS = (
    (0, 3, 4.1, 1.1), (0, 2, 2.0, -4.5), (0, 4, -.2, 4.0),
    (1, 3, -3.7, 2.6), (1, 3, 4.1, -1.8), (1, 2, -1.7, -3.9),
    (2, 2, 2.2, 3.0), (2, 2, -3.3, -.6),
)


def sparks(draw, tip, age):
    for birth, life, vx, vy in SPARKS:
        elapsed = age - birth
        if 0 <= elapsed < life:
            x, y = tip
            step = elapsed + 2.1
            x, y = pixel((x + vx * step, y + vy * step + .38 * elapsed ** 2))
            if elapsed == 0:
                draw.rectangle((x, y, x + 1, y + 1), fill=WHITE if birth == 0 else PALE)
            else:
                draw.point((x, y), fill=PALE if elapsed == 1 else BLUE)


def dust(draw, age):
    ankle_x, ankle_y = ATTACK[IMPACT]['right_leg'][-1]
    x, y = pixel((PAD + ankle_x, ankle_y + 4))
    if age == 0:
        draw.ellipse((x - 8, y - 2, x - 4, y), fill=DUST)
        draw.ellipse((x + 6, y - 2, x + 10, y), fill=DUST)
        draw.ellipse((x + 8, y - 3, x + 10, y - 1), fill=DUST_LIGHT)
    elif age == 1:
        draw.line((x - 10, y - 2, x - 8, y - 2), fill=DUST)
        draw.line((x + 10, y - 3, x + 12, y - 3), fill=DUST)
    elif age == 2:
        draw.point(((x - 12, y - 3), (x + 14, y - 4)), fill=DUST)


def frames(level):
    strength = {'light': .52, 'normal': 1, 'heavy': 1.55}[level]
    heavy = level == 'heavy'
    upper, lower = sweep(CUT), sweep(IMPACT)
    impact = lower(1)

    for frame in range(GUARD, SETTLE + 1 + heavy):
        image = Image.new('RGBA', SIZE)
        draw = ImageDraw.Draw(image)
        age = frame - IMPACT
        if heavy and age >= 0:
            dust(draw, age)

        if frame == GUARD:
            path = sweep(frame)
            tip_trail(draw, path, strength, frame)
            join_blade_tip(draw, path, PALE)
            if heavy:
                glint(draw, path(1))
        elif frame == CUT:
            paint_cut(draw, upper, strength)
            join_blade_tip(draw, upper, WHITE)
        elif frame == IMPACT:
            residue(draw, upper, strength, 1)
            paint_cut(draw, lower, strength, front=True)
            join_blade_tip(draw, lower, WHITE)
            if heavy:
                heavy_trails(draw, lower, strength)
        else:
            if level != 'light':
                residue(draw, lower, strength, age + 1)
            if frame <= SETTLE:
                path = sweep(frame)
                tip_trail(draw, path, strength, frame)
                join_blade_tip(draw, path, ICE)

        if heavy and age >= 0:
            sparks(draw, impact, age)
            burst(draw, impact, age)

        # Keep the glyph clear even where the trailing ribbon crosses the body.
        head_x, head_y = ATTACK[frame]['head_offset']
        face_x, face_y = pixel((PAD + head_x + 62, head_y + 46))
        draw.rectangle((face_x - 2, face_y - 2, face_x + 13, face_y + 12), fill=(0, 0, 0, 0))
        yield frame, image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('level', nargs='?', choices=('light', 'normal', 'heavy'), default='normal')
    level = parser.parse_args().level
    suffix = '' if level == 'normal' else f'-{level}'
    output = HERE / 'out' / f'attack-smear{suffix}'
    output.mkdir(parents=True, exist_ok=True)
    for frame, image in frames(level):
        image.save(output / f'{frame:02}.png')


if __name__ == '__main__':
    main()
