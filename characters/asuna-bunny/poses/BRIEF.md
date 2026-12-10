# Pose task: shoulder-fire stance

You are drawing ONE pose for an existing layered pixel-art character (128x128 canvas, the character is about 40x85 px).
The rig, palette and outlines already exist. You only supply the pixels for the parts that change shape in this pose.

## What to look at first
- `characters/asuna-bunny/poses/standing-ruler.png` — the character standing, 10x zoom, with x/y pixel rulers. Use it to read coordinates.
- `characters/asuna-bunny/poses/ref-shouldered.png` and `ref-firing.png` — the pose to copy, from a reference video of a stand-in
  figure (different hair and outfit; ignore those, copy only the stance: rifle held up at the shoulder, both hands on it,
  rear elbow out behind, legs apart and braced). The character faces the viewer's right.
- `characters/asuna-bunny/poses/template.py` — the file format, with the drawing helpers explained.

Do NOT read `characters/asuna-bunny/attack.py` or `characters/asuna-bunny/poses/fable.py`, and do not read other models' pose files:
this is an independent test.

## What to write
One file, at the path you were given, defining:

    shoulder_layers(kit, flash=None)  -> list of layers: the two arms, the two gloves, the rifle; plus the muzzle flash when flash is 0 or 1
    braced_legs(kit)                  -> (legs, shoes): two dicts {(x, y): colour} that replace the standing legs and shoes

In this pose the rig lowers the upper body and head by 2 px and leans them 1 px to the right on its own. Draw the arms and
rifle in STANDING coordinates (as on the ruler image); the rig applies that shift to them. Legs and shoes are not shifted:
feet stay on the ground line (the shoe soles end at y = 101).

Anchors, in standing coordinates: shoulders at about (59, 58) on the viewer's left and (74, 58) on the right; chin at y = 54;
the leotard covers x 62..73, y 60..73; hips/top of the legs at y = 68.

## Rules
- Use only the palette keys listed in template.py. No new colours.
- Arms are bare skin ('s'); hands wear white gloves ('w', with 'g' for a shade pixel). Tights are 't' with 'T' for the darker lower leg; shoes are white.
- Every layer made with `kit.layer(name, pixels)` gets a 1 px black outline automatically. Do not draw outlines yourself.
- Limbs must read as limbs: an upper arm, a forearm, a hand; not one blob. Both arms about the same length as the standing arms (roughly 12 px shoulder to wrist).
- Keep the face visible: the rifle should not cover the eye (the eye is at about x 69..73, y 47..50).

## How to check your work
Run, from `G:/111/pixel-character-lab`:

    .venv/Scripts/python.exe -X utf8 characters/asuna-bunny/pose_test.py <your file>

It writes `characters/asuna-bunny/out/pose-<your file name>.png` (standing | pose | pose firing, 7x). LOOK at that image
with the Read tool after every change and fix what looks wrong. Do at most 5 render-and-fix rounds, then stop.

## Report
Reply with: the path of your file, how many render rounds you did, and what you think is still wrong in the final image.
