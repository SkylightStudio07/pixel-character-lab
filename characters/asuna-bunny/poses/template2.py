"""Pose module template, joint-driven. Copy this, keep the two function names. You only choose joint positions.

Helpers on kit (all return pixel dicts {(x, y): colour}; merge with {**a, **b}):
  kit.arm(shoulder, elbow, wrist)   bare arm through three joints. Use kit.SHOULDER_L (59.5, 59.5) or kit.SHOULDER_R (74.5, 59.5).
  kit.glove(wrist, toward)          white hand, 4 px long, from the wrist toward the point `toward`.
  kit.pelvis()                      tights over the hips. Always include it in the legs.
  kit.leg(hip, knee, ankle)         a leg. hip must be kit.HIP_L or kit.HIP_R. The ankle's y should be 98; the kit ends the leg at the shoe.
  kit.shoe(ankle, toe=1)            white shoe on the ground under the ankle; toe=1 points right, -1 left.
  kit.glyph(x, y, kit.GUN)          the ready-made rifle, pointing right: 25 px long, 7 px tall. Its top-left corner goes to (x, y);
                                    the barrel is the row y + 2, the grip is at x + 6..x + 7 (rows y + 4..y + 5), the stock end is at x.
  kit.glyph(x, y, kit.FLASH[flash]) muzzle flash; put it just right of the muzzle (x of rifle + 26), about 2 px above the barrel row.
  kit.layer(name, pixels, ink=True) one layer, outlined automatically. Use ink=False for the flash only.

Arms and rifle: STANDING coordinates (as on standing-ruler.png). The rig then lowers them 2 px and moves them 1 px right.
Legs and shoes: final on-screen coordinates. kit.HIP_L, kit.HIP_R and kit.CROTCH are already where the pelvis is in this stance.
Layer order: later layers cover earlier ones.
"""


def shoulder_layers(kit, flash=None):
    gun_x, gun_y = 62, 58                                                    # placeholder numbers: choose your own
    rear_elbow, rear_wrist = (57, 63), (66, 62)                              # viewer's left arm: the trigger hand
    front_elbow, front_wrist = (78, 63), (80, 61)                            # viewer's right arm: holds the handguard
    out = [
        kit.layer('rear arm', kit.arm(kit.SHOULDER_L, rear_elbow, rear_wrist)),
        kit.layer('rifle', kit.glyph(gun_x, gun_y, kit.GUN)),
        kit.layer('rear glove', kit.glove(rear_wrist, (gun_x + 7, gun_y + 4))),
        kit.layer('front arm', kit.arm(kit.SHOULDER_R, front_elbow, front_wrist)),
        kit.layer('front glove', kit.glove(front_wrist, (front_wrist[0] + 3, front_wrist[1]))),
    ]
    if flash is not None:
        out.append(kit.layer('flash', kit.glyph(gun_x + 26, gun_y, kit.FLASH[flash]), ink=False))
    return out


def braced_legs(kit):
    l_knee, l_ankle = (62, 86), (60, 98)                                     # placeholder numbers: choose your own
    r_knee, r_ankle = (76, 86), (78, 98)
    legs = {**kit.pelvis(), **kit.leg(kit.HIP_L, l_knee, l_ankle), **kit.leg(kit.HIP_R, r_knee, r_ankle)}
    shoes = {**kit.shoe(l_ankle, toe=1), **kit.shoe(r_ankle, toe=1)}
    return legs, shoes
