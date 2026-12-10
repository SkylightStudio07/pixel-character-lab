"""Shoulder-fire pose: Fable's version (the one attack.py ships with)."""


def shoulder_layers(kit, flash=None):
    poly, glyph, layer, P = kit.poly, kit.glyph, kit.layer, kit.P
    gx, gy = 63, 55
    rear = {**poly('s', [(58, 58), (61, 58), (61, 61), (57, 63.5), (54.5, 62), (55, 60)]),
            **poly('s', [(55, 60.5), (58, 60), (66, 60.2), (66, 62.6), (57, 63.4)])}
    out = [layer('팔 (왼) 견착', rear), layer('소총', glyph(gx, gy, kit.GUN)),
           layer('장갑 (왼) 견착', poly('w', [(65, 59.6), (69, 59.6), (70, 61), (69, 63), (65, 63)])),
           layer('팔 (오) 견착', poly('s', [(73, 58), (76, 57.6), (81, 58), (81, 60.4), (75, 61)])),
           layer('장갑 (오) 견착', {**poly('w', [(80, 57.4), (84, 57.4), (84, 61), (80, 61)]), (83, 60): P['g']})]
    if flash is not None:
        rows = kit.FLASH[flash]; out.append(layer('총구 화염', glyph(gx + len(kit.GUN[2]) + 1, gy + 2 - len(rows) // 2, rows), ink=False))
    return out


def braced_legs(kit):
    poly, P = kit.poly, kit.P
    legs = {**poly('t', [(62, 68), (66, 69), (68, 73), (67, 78), (64, 86), (61, 95), (57, 95), (59, 86), (60, 78), (60.5, 72)]),
            **poly('t', [(70, 69), (74, 69), (75.5, 73), (77, 79), (79, 86), (81, 95), (77, 95), (75, 86), (72, 79), (69, 74)])}
    legs = {p: (P['T'] if p[1] >= 85 else c) for p, c in legs.items()}
    shoes = {**poly('T', [(57, 95), (61, 95), (61, 100), (57, 100)]), **poly('w', [(54, 100), (61, 100), (61, 102), (54, 102)]),
             **poly('T', [(77, 95), (81, 95), (81, 100), (77, 100)]), **poly('w', [(77, 100), (85, 100), (85, 102), (77, 102)])}
    return legs, shoes
