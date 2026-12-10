# Pose task: shoulder-fire stance (joint-driven)

You are posing an existing layered pixel-art character (128x128 canvas, the character is about 40x85 px).
The rig, palette, outlines and limb thickness already exist. You only choose JOINT POSITIONS (shoulder-elbow-wrist,
hip-knee-ankle) and where the rifle sits. Do not draw pixels by hand.

## What to look at first
- `characters/asuna-bunny/poses/standing-ruler.png` — the character standing, 10x zoom, with x/y pixel rulers. Use it to read coordinates.
- `characters/asuna-bunny/poses/ref-shouldered.png` and `ref-firing.png` — the pose to copy, from a reference video of a stand-in
  figure (different hair and outfit; ignore those, copy only the stance). The character faces the viewer's right.
- `characters/asuna-bunny/poses/template2.py` — the file format and every helper you may use.

Do NOT read `characters/asuna-bunny/attack.py`, `posekit.py`, or any other file in `poses/` besides the three above:
this is an independent test.

## The pose, in words
- Rifle up at the shoulder: its stock end sits against the viewer's-left shoulder, the barrel points right and is level,
  at about chin-to-collar height (barrel row around y 57..59). It must not cover the eye (x 69..73, y 47..50) or the mouth (y 53).
- Rear arm (viewer's left, trigger hand): elbow out BEHIND the body (to the left of the shoulder, x about 54..56),
  forearm coming back in to the rifle's grip.
- Front arm (viewer's right): reaches forward along the rifle to hold it under the handguard, about 8..10 px ahead of the grip.
- Each arm: upper arm and forearm each about 6 px long. An elbow must be visible as a bend.
- Legs: feet clearly apart (ankles about 20 px apart), knees slightly bent outward, both feet flat on the ground.
  The front (viewer's right) foot points right.

## Rules
- Use only the helpers in template2.py. No hand-placed pixels, no new colours, no outlines of your own.
- Legs must start at kit.HIP_L / kit.HIP_R and include kit.pelvis().

## How to check your work
Run, from `G:/111/pixel-character-lab`:

    .venv/Scripts/python.exe -X utf8 characters/asuna-bunny/pose_test.py <your file>

It writes `characters/asuna-bunny/out/pose-<your file name>.png` (standing | pose | pose firing, 7x). LOOK at that image
after every change and move the joints that look wrong. Do AT LEAST 3 and at most 5 render-and-fix rounds.

After each render, answer this checklist from the image before deciding what to move. Any "no" means another round:
1. Does the rifle stick out clearly to the RIGHT of the body, by at least 10 px of barrel past the front glove?
2. Is the front glove clearly AHEAD of (to the right of) the rear glove, by 8 px or more, and not resting on the torso?
3. Is the rear elbow visible to the LEFT of the body outline, as a bend?
4. Are both gloves ON the rifle (touching it), and is the stock end near the viewer's-left shoulder, not sticking out behind the body?
5. Are the eye and mouth uncovered?
6. Are the feet apart with both shoes on the ground, knees bent slightly outward?

## Report
Reply with: the path of your file, how many render rounds you did, and what you think is still wrong in the final image.
