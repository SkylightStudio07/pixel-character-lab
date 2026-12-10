# Task: give the knife girl an INARI-style combat idle (pose and proportions), keep style B

Look at `refs/inari/idle-ref.png` (an in-game idle of the target game, INARI; a fox-eared swordswoman). The user says this is the
feel they want for the idle. Your current sprite stands straight, frontal, arms out like a T, so it reads stiff and not anime.

## What makes the reference read as an anime action sprite (copy these, not the character)
- Side / strong 3/4 view facing right; the body is turned, not frontal.
- A low, wide, ready stance: knees bent, feet apart front-back, weight forward, torso slightly leaning.
- The weapon held across the body in both hands or close to it, ready to strike; it makes a strong diagonal/horizontal line.
- Compact proportions: big head and hair, short body (about 3.5-4 heads), small hands and feet.
- A big hair silhouette with spiky locks flowing BACK (away from the facing direction), plus secondary shapes (tail, scarf) trailing.
- Few strong colour blocks (white hair, red/black outfit) and a tiny face (dark eye, no mouth needed). Readability comes from the
  silhouette and pose, not detail.

## Do (build.py and a short DESIGN.md update; keep everything that identifies her)
- Keep: ash-blonde hair, side-swept bangs over the patched eye, eyepatch and strap, one green eye (your current eye glyph is fine,
  it may shrink to fit), the halo ring, black sleeveless high-neck vest with tie, arm band, olive cargo trousers, black boots, knife.
- Pose: facing right in a strong 3/4-to-side view, low combat crouch (front knee bent forward, back leg extended), torso leaning
  forward a little. Knife in REVERSE grip in the front (near) hand, held at chest height with the blade pointing forward/down; the
  back hand open and raised in front of the chest as a guard. Long hair streams back behind her shoulders in pointed locks.
- Proportions: head 18-20 px, total height about 70-78 px in the crouch (it is lower than standing), compact torso, short legs.
- Style B as before: 1 px black outline per part, 2-3 tone flat areas, no crumbs, 28 colours or fewer. Feet on the ground line (y≈103).
- Keep part functions with pose parameters (shoulder/elbow/wrist, hip/knee/ankle, head offset/tilt, knife angle) so it can be
  animated; the top of the back hair belongs to the head part.
- Mannequin: same body, pose, hair mass and knife in greys.
You cannot run commands; the harness renders after each turn and sends you the results.
