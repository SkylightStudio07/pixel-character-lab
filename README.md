<h1 align="center">Pixel Character Lab</h1>

<p align="center">
  <b>English</b> · <a href="README.ko.md">한국어</a>
</p>

<p align="center">
  <img src="docs/film-umbrella-courier-small-skills.gif" width="640" alt="The small Umbrella Courier strolls, blocks a shot, bounces on drones, swings from a street lamp and rests">
</p>

The Umbrella Courier is an anime pixel character with a full action-game move set, drawn in two styles. A person gives the direction; a language model (Claude) types the character as small text grids and writes the code that moves her.

No image generator is involved. Every pixel comes from a letter in a grid or from a few lines of drawing code, so face, colours and proportions stay the same in every drawing.

<p align="center">
  <img src="docs/lineup.gif" width="696" alt="The Umbrella Courier in both styles, side by side at the same scale">
</p>

| Version | Height | Made for | Clips |
|---|---|---|---|
| **[Umbrella Courier, small](#umbrella-courier-small)** | 35 px | a calm game with dark, wide scenes | 15 |
| **[Umbrella Courier](#umbrella-courier)** | 48 px | fast action close to the camera | 14 |

That is 29 clips and 612 drawings, not counting the films. All of them are in this repository as transparent PNG files at their real size.

## Play it

A short stage for the small courier: carry the letter to the box at the end of the pier. **[Play in the browser](https://skylightstudio07.github.io/pixel-character-lab/play/)**, on a computer or a phone. The page asks which game you want; the other one, Harbour Captain, is a longer stage with a boss at the end. To play offline, download the repository and open `play/index.html`.

<p align="center">
  <a href="https://skylightstudio07.github.io/pixel-character-lab/play/courier.html"><img src="docs/play.gif" width="640" alt="The playable stage: bouncing over drones, returning a shot, swinging from two street lamps"></a>
</p>

| Key | |
|---|---|
| ← → | run, with V walk |
| Z | jump; hold it in the air to open the umbrella or to hook a street lamp |
| X | strike; in the air, bounce on a drone |
| C | guard, and send shots back |
| Shift | dash |
| ↓ | sit down, post the letter |
| M, R | sound on or off, restart |

WASD with J, K, L, a gamepad and touch buttons work too.

The page plays the same drawings as the clips below. `play/export.py` packs them into one picture and a list with the time, the position and the movement of every drawing, which another engine can read as well.

## Umbrella Courier, small

The same girl redrawn for a quieter game about walking through the night. Her umbrella is a cane, a shield, a pogo stick, a parachute, a hook and a roof.

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/walk.gif" width="96" alt="Umbrella Courier, small, walk"><br><b>walk</b><br>the umbrella is a cane</td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/rest.gif" width="188" alt="Umbrella Courier, small, rest"><br><b>rest</b><br>sitting under it, with fireflies</td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/glide.gif" width="240" alt="Umbrella Courier, small, glide"><br><b>glide</b><br>sinking under the open umbrella</td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/guard.gif" width="288" alt="Umbrella Courier, small, guard"><br><b>guard</b><br>the umbrella throws a shot back</td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/pogo.gif" width="286" alt="Umbrella Courier, small, pogo"><br><b>pogo</b><br>bouncing from one enemy to the next</td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/swing.gif" width="376" alt="Umbrella Courier, small, swing"><br><b>swing</b><br>hook the lamp, swing through, let go, open the umbrella</td>
  </tr>
</table>

She has the full action set too. The film below puts it together.

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/idle.gif" width="82" alt="Umbrella Courier, small, idle"><br><b>idle</b></td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/run.gif" width="108" alt="Umbrella Courier, small, run"><br><b>run</b></td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/jump.gif" width="122" alt="Umbrella Courier, small, jump"><br><b>jump</b></td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/hurt.gif" width="114" alt="Umbrella Courier, small, hurt"><br><b>hurt</b></td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/dash.gif" width="286" alt="Umbrella Courier, small, dash"><br><b>dash</b></td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/attack1.gif" width="270" alt="Umbrella Courier, small, attack 1"><br><b>attack 1</b></td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/attack2.gif" width="258" alt="Umbrella Courier, small, attack 2"><br><b>attack 2</b></td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/attack3.gif" width="272" alt="Umbrella Courier, small, attack 3"><br><b>attack 3</b></td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier-small/out/combo.gif" width="302" alt="Umbrella Courier, small, combo"><br><b>combo</b></td>
  </tr>
</table>

<p align="center">
  <img src="docs/film-umbrella-courier-small-scene.gif" width="640" alt="Demo film: run, dash and a three-hit combo against drones">
</p>

## Umbrella Courier

The first one: closer to the camera, longer hair, bigger effects. Her five skills all come from the umbrella and the rain.

<p align="center">
  <img src="docs/film-umbrella-courier-skills.gif" width="640" alt="The big Umbrella Courier shows her five skills against drones">
</p>

<table>
  <tr>
    <td width="260"><b>flurry</b><br>Six fast thrusts, then one long lance of light.</td>
    <td><img src="characters/umbrella-courier/out/flurry.gif" width="534" alt="Umbrella Courier, flurry"></td>
  </tr>
  <tr>
    <td width="260"><b>whirl</b><br>Three turns rising off the ground, then a flat one at knee height.</td>
    <td><img src="characters/umbrella-courier/out/whirl.gif" width="486" alt="Umbrella Courier, whirl"></td>
  </tr>
  <tr>
    <td width="260"><b>boomerang</b><br>She opens the umbrella, throws it like a saw and catches it.</td>
    <td><img src="characters/umbrella-courier/out/boomerang.gif" width="482" alt="Umbrella Courier, boomerang"></td>
  </tr>
  <tr>
    <td width="260"><b>blink</b><br>She vanishes and stands on the other side. The cuts arrive late.</td>
    <td><img src="characters/umbrella-courier/out/blink.gif" width="440" alt="Umbrella Courier, blink"></td>
  </tr>
  <tr>
    <td width="260"><b>dive</b><br>A leap, a short glide, then she drops as a ball and the water jumps up.</td>
    <td><img src="characters/umbrella-courier/out/dive.gif" width="510" alt="Umbrella Courier, dive"></td>
  </tr>
</table>

And the full action set:

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier/out/idle.gif" width="146" alt="Umbrella Courier, idle"><br><b>idle</b></td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier/out/run.gif" width="132" alt="Umbrella Courier, run"><br><b>run</b></td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier/out/jump.gif" width="178" alt="Umbrella Courier, jump"><br><b>jump</b></td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier/out/hurt.gif" width="164" alt="Umbrella Courier, hurt"><br><b>hurt</b></td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier/out/dash.gif" width="296" alt="Umbrella Courier, dash"><br><b>dash</b></td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier/out/attack1.gif" width="346" alt="Umbrella Courier, attack 1"><br><b>attack 1</b></td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier/out/attack2.gif" width="312" alt="Umbrella Courier, attack 2"><br><b>attack 2</b></td>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier/out/attack3.gif" width="332" alt="Umbrella Courier, attack 3"><br><b>attack 3</b></td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="characters/umbrella-courier/out/combo.gif" width="364" alt="Umbrella Courier, combo"><br><b>combo</b></td>
  </tr>
</table>

<p align="center">
  <img src="docs/film-umbrella-courier-scene.gif" width="640" alt="Demo film: run, dash and a three-hit combo against drones">
</p>

## How it works

Each version is 13 or 15 small text grids. One letter is one pixel, and each letter stands for one colour: 15 in the big version, 20 in the small one. This is the head of the small courier, exactly as it is typed:

```text
.....bbbbbb......
...bbbbbbbbbb....
..bbbbbbbbbbbb...
.bbbbbbbbbbbbbb..
.bbkbbbbbbbbbbb..
.bbkbbbbbbbbbbbb.
.bbkbbbbbbbbbbbb.
.kbkbbbbkbbbbbkb.
.kbkbbbkkkbbbkkb.
.kbkkdEEEddEEkkb.
.kkbkEWXssWXdkkb.
..kbksWTssWTdkb..
..kbkdssssssdkb..
...kkk.ddd..kb...
```

The tools bend the grids along bones and hang the hair and cloth on ropes:

<p align="center">
  <img src="docs/how.png" width="763" alt="Left: the grids. Middle: bones and hair ropes. Right: the finished drawing.">
</p>

- **The head is never rotated.** At this size the eyes would slide off the face, so looking up, level and down are three separate drawings.
- **Hair and cloth follow by physics.** Nobody draws them for each frame. They trail in a run, lift in a fall and settle when she stops.
- **An attack does not show the swing.** After a short wind-up, one drawing shows the whole path of the blade, and then the slash wears away.
- **Every drawing has its own duration.** A flash lasts 30 ms, the pause before a big hit 80 to 200 ms.
- **Looking is part of the work.** After each change the model looks at the enlarged result and corrects it. For a new character or style, a second model reviews it as well.

## Try it

You need Python (tested with 3.12), numpy and Pillow.

```bash
git clone https://github.com/SkylightStudio07/pixel-character-lab.git
cd pixel-character-lab
pip install -r requirements.txt

python characters/umbrella-courier-small/build.py walk swing      # chosen clips; without names: all
python gen/px_scene.py characters/umbrella-courier-small skills   # the film at the top of this page
```

The results are in `characters/<name>/out/`:

- `walk.gif`: enlarged four times, for looking at
- `walk/00.png`, `01.png`, ...: transparent drawings at real size, for a game
- `walk/clip.json`: the duration of each drawing in milliseconds

All PNG files of a character share one 340 × 178 canvas with the ground at row 156. The character stands at column 146; a few big moves start further left to have room in front.

## Make your own character

Open this repository in [Claude Code](https://claude.com/claude-code) and ask for one:

> Make a new pixel character: a lighthouse keeper with a harpoon.

The [pixel-action skill](.claude/skills/pixel-action/SKILL.md) takes over from there. The model writes a design sheet first, then draws the grids, renders all moves, looks at them and shows you the GIFs.

You can also do it by hand: copy the nearest folder in `characters/` and redraw the grids in `parts.py`. Big moves go into `moves.py`.

## Two styles

| | Clear eyes | Small night |
|---|---|---|
| Example | Umbrella Courier | Umbrella Courier, small |
| Good for | action close to the camera, big effects | calm or exploring games, wide views, dark scenes |
| Height | 48 px, about 2.7 heads | 35 px, 2.5 heads |
| Face | 10 px wide, turned the way she moves | 8 px wide, nearly frontal |
| Hair | light, base and shade, with a short shine | three broad flat bands |

Neither has an outline, a mouth or a nose. The full rules are in the skill.

## Limits

- Side view only, facing right.
- One weapon, held in one hand or two. Guns need changes to the code.
- The tools render and measure, but they do not judge quality. Someone has to look.

## What is where

| Path | Content |
|---|---|
| `characters/<name>/parts.py` | palette, grids, bones and ropes of a character |
| `characters/<name>/moves.py` | the character's own skills, if any |
| `characters/<name>/DESIGN.md` | design sheet, written before the first pixel |
| `characters/<name>/out/` | GIFs, contact sheets and the PNG drawings |
| `gen/px_*.py` | the tools: grids on bones, shared moves, demo film, measuring, review |
| `.claude/skills/pixel-action/` | the instructions the model works from, with every correction so far |
| `play/` | the page to pick a game, the courier stage with its sounds and the scripts that pack both, and Harbour Captain in `play/captain/` |
| `docs/` | pictures for this page and notes on the first experiment |

The other folders in `characters/` hold test characters.

## License

[MIT](LICENSE), for the code and the original art, including both versions of the Umbrella Courier. You may use, change and sell them as long as you keep the copyright notice.

The sounds in `play/` were generated with Stable Audio 3 Medium and are not under MIT. You may use them, but not to train a generative AI model: that is a condition of the [Stability AI Community License](https://stability.ai/community-license-agreement).

Early commits also contain studies based on other people's characters and pictures. The license does not cover those.
