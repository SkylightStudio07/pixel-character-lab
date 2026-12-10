"""Joint-driven drawing helpers for pose modules: the author picks joint positions, the kit draws limbs of fixed thickness.
Arms are given in STANDING coordinates (the rig moves them with the upper body). Legs are in final, on-screen coordinates
and always start from the pelvis the kit provides, so the lower body cannot drift away from the torso."""
import math

SHOULDER_L, SHOULDER_R = (59.5, 59.5), (74.5, 59.5)      # standing coordinates
GROUND = 102                                              # first row below the soles


def _capsule(pts, widths):
    """Pixels within a tapering thick polyline. widths: one diameter per point."""
    out = set()
    for (a, wa), (b, wb) in zip(zip(pts, widths), zip(pts[1:], widths[1:])):
        (x0, y0), (x1, y1) = a, b; L2 = (x1 - x0) ** 2 + (y1 - y0) ** 2 or 1e-9
        for y in range(int(min(y0, y1) - 6), int(max(y0, y1) + 7)):
            for x in range(int(min(x0, x1) - 6), int(max(x0, x1) + 7)):
                cx, cy = x + 0.5, y + 0.5; t = max(0, min(1, ((cx - x0) * (x1 - x0) + (cy - y0) * (y1 - y0)) / L2))
                if math.hypot(cx - (x0 + t * (x1 - x0)), cy - (y0 + t * (y1 - y0))) <= (wa + t * (wb - wa)) / 2: out.add((x, y))
    return out


def make(P, upper_shift=(1, 2)):
    """upper_shift: where the stance puts the upper body relative to standing; the pelvis follows it."""
    sx, sy = upper_shift
    HIP_L, HIP_R, CROTCH = (64.5 + sx, 71 + sy), (72.5 + sx, 71 + sy), (68.5 + sx, 75 + sy)

    def arm(shoulder, elbow, wrist):
        """Bare arm, 3.4 px thick at the shoulder to 2.6 at the wrist. Returns pixels."""
        return {p: P['s'] for p in _capsule([shoulder, elbow, wrist], [3.4, 3.0, 2.6])}

    def glove(wrist, toward):
        """White glove: a 4 px hand from the wrist in the direction of `toward` (a point)."""
        d = math.hypot(toward[0] - wrist[0], toward[1] - wrist[1]) or 1; tip = (wrist[0] + 2.5 * (toward[0] - wrist[0]) / d, wrist[1] + 2.5 * (toward[1] - wrist[1]) / d)
        px = {p: P['w'] for p in _capsule([wrist, tip], [3.6, 3.6])}
        low = max(px, key=lambda p: (p[1], p[0])); px[low] = P['g']; return px

    def pelvis():
        """Tights over the hips, under the leotard: joins the two legs. Always include it."""
        return {p: P['t'] for p in _capsule([HIP_L, HIP_R], [7, 7])}

    def leg(hip, knee, ankle):
        """Thigh 7 px at the hip to 5 at the knee, calf to 3.6 at the ankle; darker below the knee. hip must be HIP_L or HIP_R."""
        px = {p: P['t'] for p in _capsule([hip, knee], [7, 5])}
        px.update({p: P['T'] for p in _capsule([knee, ankle], [5, 3.6]) if p[1] >= knee[1] and p[1] < GROUND - 2})
        return {p: c for p, c in px.items() if p[1] < GROUND - 2}

    def shoe(ankle, toe=1):
        """White shoe on the ground under the ankle; toe = 1 points right, -1 left."""
        x = int(ankle[0]); xs = range(x - 2, x + 5) if toe > 0 else range(x - 4, x + 3)
        return {(i, y): P['w'] for i in xs for y in (GROUND - 2, GROUND - 1)}

    return dict(arm=arm, glove=glove, pelvis=pelvis, leg=leg, shoe=shoe, HIP_L=HIP_L, HIP_R=HIP_R, CROTCH=CROTCH,
                SHOULDER_L=SHOULDER_L, SHOULDER_R=SHOULDER_R, GROUND=GROUND)
