def _line(kit, key, pts, w=2):
    out = {}
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0)) * 2
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            y = y0 + (y1 - y0) * i / n
            for dx in range(w):
                for dy in range(w):
                    out[(int(x) + dx, int(y) + dy)] = kit.P[key]
    return out


def shoulder_layers(kit, flash=None):
    gun = kit.glyph(62, 60, kit.GUN)
    rear_arm = _line(kit, 's', [(58, 59), (55, 65), (60, 66), (63, 64)], 2)
    rear_glove = kit.poly('w', [(62, 63), (66, 63), (66, 67), (62, 67)])
    front_arm = _line(kit, 's', [(73, 59), (76, 65), (78, 63)], 2)
    front_glove = kit.poly('w', [(77, 60), (81, 60), (81, 64), (77, 64)])
    out = [
        kit.layer('rear arm', rear_arm),
        kit.layer('rifle', gun),
        kit.layer('rear glove', rear_glove),
        kit.layer('front arm', front_arm),
        kit.layer('front glove', front_glove),
    ]
    if flash is not None:
        out.append(kit.layer('flash', kit.glyph(88, 60, kit.FLASH[flash]), ink=False))
    return out


def braced_legs(kit):
    legs = {**kit.poly('t', [(62, 68), (67, 68), (62, 86), (60, 99), (56, 99), (57, 86)]),
            **kit.poly('t', [(69, 68), (74, 68), (78, 86), (81, 99), (77, 99), (74, 86)])}
    lo = {**kit.poly('T', [(57, 88), (61, 88), (60, 99), (56, 99)]),
          **kit.poly('T', [(76, 88), (80, 88), (81, 99), (77, 99)])}
    shoes = {**kit.poly('w', [(53, 99), (61, 99), (61, 102), (53, 102)]),
             **kit.poly('w', [(76, 99), (84, 99), (84, 102), (76, 102)])}
    return {**legs, **lo}, shoes
