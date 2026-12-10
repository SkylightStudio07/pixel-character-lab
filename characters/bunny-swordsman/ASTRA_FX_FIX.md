# Task: fix the Astra slash effect so it stays with the blade

Folder: `characters/bunny-swordsman/astra/` (your smear.py, anim.py, out/attack/NN.png). The attack motion is good; keep it.
The user says the effect is the problem. Look at `astra/out/attack-smear-heavy-strip.png` frames 03-07:
- Frame 05 draws a big C-shaped crescent at the upper left, around/behind the head. It reads as a halo, not a cut.
- In frame 06 the blade is suddenly on the right side, pointing right, but the effect stays at the upper left, so the trail and the
  blade are disconnected. The swing really goes top -> left (05) -> down through the front -> right (06). Look at the video
  underlays 13 and 14 in `astra/underlay/` (the video's smear goes on around the bottom).

## Fix (all three levels)
- The trail must cover the blade's whole path from 04 to 06: from the raised position, over the left, and down around the front of
  the body to where the blade is in 06. On 05 draw the part swept 04->05; on 06 draw the part swept 05->06 (the lower front arc,
  in front of the legs/body) while the 05 part thins out. The leading end of the trail always touches the blade tip of that frame.
- The upper-left part must not form a closed C around the head; keep it a crescent that opens toward where the blade went next.
- Heavy: sparks and the impact burst must be readable at 1x: sparks 2x2 or 3-pixel plus shapes for their first frame, the burst at
  least 9 px; put the burst where the blade stops (06), not at the start.
- Light / normal / heavy keep their difference in strength. Still no new colours beyond what you use now, solid pixels, face clear.

Check with the same three commands as before:

    .venv/Scripts/python.exe -X utf8 characters/bunny-swordsman/smear_preview.py astra [light|heavy]

LOOK at the strips each round: does the trail connect to the blade on every frame from 04 to 08? 3 to 5 rounds.
Do not change build.py, anim.py or the attack frames. Report what changed and what still looks wrong.
