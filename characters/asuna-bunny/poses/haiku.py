"""Shoulder-fire stance: rifle at the shoulder, both hands on it, legs braced apart."""
import math


def _limb(kit, key, a, b, w):
    """Pixels whose centres lie within w/2 of the segment a-b (a thick line)."""
    (x0, y0), (x1, y1) = a, b
    dx, dy = x1 - x0, y1 - y0
    l2 = dx * dx + dy * dy or 1e-9
    r2 = (w / 2) ** 2
    out = {}
    for x in range(int(min(x0, x1) - w) - 1, int(max(x0, x1) + w) + 2):
        for y in range(int(min(y0, y1) - w) - 1, int(max(y0, y1) + w) + 2):
            cx, cy = x + 0.5, y + 0.5
            t = max(0.0, min(1.0, ((cx - x0) * dx + (cy - y0) * dy) / l2))
            qx, qy = x0 + t * dx, y0 + t * dy
            if (cx - qx) ** 2 + (cy - qy) ** 2 <= r2:
                out[(x, y)] = kit.P[key]
    return out


def _arm(kit, shoulder, elbow, wrist):
    upper = _limb(kit, 's', shoulder, elbow, 2.8)
    fore = _limb(kit, 's', elbow, wrist, 2.4)
    # darker skin on the underside of the forearm (shade pixels, sparse)
    for (x, y) in list(fore):
        if y == int(round(wrist[1])) + 1 and fore[(x, y)] == kit.P['s']:
            fore[(x, y)] = kit.P['d']
    return {**upper, **fore}


def shoulder_layers(kit, flash=None):
    # Rear arm: shoulder (viewer's left) swings out behind the elbow, hand on the pistol grip.
    # Elbows sit low over the leotard so the arms stay clear of the side hair.
    rear_arm = _arm(kit, (60, 60), (61, 69), (63, 64))
    # Front arm: elbow down under the rifle, hand on the magazine / foregrip.
    front_arm = _arm(kit, (73, 60), (71, 69), (69, 64))

    rear_glove = kit.glyph(62, 62, ["www", "wwg", "gg."])
    front_glove = kit.glyph(67, 61, ["www", "wwg", "gg."])

    out = [
        kit.layer('rear arm', rear_arm),
        kit.layer('front arm', front_arm),
        kit.layer('rifle', kit.glyph(58, 58, kit.GUN)),
        kit.layer('rear glove', rear_glove),
        kit.layer('front glove', front_glove),
    ]
    if flash is not None:
        out.append(kit.layer('flash', kit.glyph(83, 58, kit.FLASH[flash]), ink=False))
    return out


def braced_legs(kit):
    # Legs apart and bent slightly at the knee; thigh 't', lower leg 'T'.
    legs = {}
    legs.update(_limb(kit, 't', (63, 69), (58, 84), 5.0))
    legs.update(_limb(kit, 'T', (58, 84), (55, 96), 4.4))
    legs.update(_limb(kit, 't', (71, 69), (77, 84), 5.0))
    legs.update(_limb(kit, 'T', (77, 84), (81, 96), 4.4))
    shoes = {**kit.poly('w', [(51, 99), (59, 99), (59, 102), (51, 102)]),
             **kit.poly('w', [(77, 99), (85, 99), (85, 102), (77, 102)])}
    return legs, shoes
