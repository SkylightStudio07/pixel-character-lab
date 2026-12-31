<h1 align="center">Pixel Character Lab</h1>

<p align="center">
  <b>English</b> · <a href="README.ko.md">한국어</a>
</p>

<p align="center">
  <img src="docs/film-umbrella-courier-small-skills.gif" width="640" alt="The small Umbrella Courier strolls, blocks a shot, bounces on drones, swings from a street lamp and rests">
</p>

Anime pixel characters with a full action-game move set. A person gives the direction; a language model (Claude) types each character as small text grids and writes the code that moves her. So far there are the Umbrella Courier, drawn in two styles, and the Harbour Captain, and you can [play both in the browser](#play-it).

No image generator was used for the sprites of these two. Every pixel comes from a letter in a grid or from a few lines of drawing code, so face, colours and proportions stay the same in every drawing. Only the large [dialogue portraits](#dialogue-portraits) started from generated pictures.

<p align="center">
  <img src="docs/lineup.gif" width="696" alt="The Umbrella Courier in both styles, side by side at the same scale">
</p>

| Version | Height | Made for | Clips |
|---|---|---|---|
| **[Umbrella Courier, small](#umbrella-courier-small)** | 35 px | a calm game with dark, wide scenes | 15 |
| **[Umbrella Courier](#umbrella-courier)** | 48 px | fast action close to the camera | 14 |
| **[Harbour Captain](#harbour-captain)** | 46 px | an action stage, fighting from one end to the other | 23 |

The courier has 29 clips and 612 drawings, not counting the films, all in this repository as transparent PNG files at their real size. The captain's drawings are packed into her game. There is also a piece of fan art, [Azusa](#fan-art-azusa).

## Play it

**[Play in the browser](https://skylightstudio07.github.io/pixel-character-lab/play/)**, on a computer or a phone. The page lets you pick one of two games, and each has a leaderboard for the fastest clear. To play offline, download the repository and open `play/index.html`.

### The courier's stage

A short stage: deliver the letter to the mailbox at the end of the pier.

<p align="center">
  <a href="https://skylightstudio07.github.io/pixel-character-lab/play/courier.html"><img src="docs/play.gif" width="640" alt="The playable stage: bouncing over drones, returning a shot, swinging from two street lamps"></a>
</p>

| Key | |
|---|---|
| ← → | move; hold V to walk |
| Z | jump; hold it in midair to open the umbrella or to hook a street lamp |
| X | attack; in midair, bounce off a drone |
| C | block with the umbrella and send shots back |
| Shift | dash |
| ↓ | sit, deliver the letter |
| M, R | sound on or off, restart |

### The captain's stage

Fight your way through the smugglers on a rainy pier, up to the boss, the Diver. A good run takes about 40 seconds.

<p align="center">
  <a href="https://skylightstudio07.github.io/pixel-character-lab/play/captain/"><img src="docs/play-captain.webp" width="640" alt="The Harbour Captain cuts down a drone on the containers, swings from a crane hook, blocks bullets in the warehouse and fights the Diver"></a>
</p>

| Key | |
|---|---|
| ← → | move |
| Z | jump |
| X | strike; press again for up to four hits |
| C | parry right before a hit; hold to block |
| Shift | dash; press X during it to slash through |
| V | hook: pull a distant enemy in, or swing from a ring |
| B | big move, once the moon gauge is full: anchor drop standing still, cross slash while moving, behind the cape while blocking |
| P, R | pause, restart |

Both games also work with WASD and J, K, L, a gamepad and touch buttons.

The games play the same drawings as the clips below. For the courier, `play/export.py` packs them into one picture and a list with the time, the position and the movement of every drawing, which another engine can read as well.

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

## Harbour Captain

She guards the harbour at night. The style is that of the small courier, with a taller body and longer legs. One pole with a hook does everything: it cuts, parries, pulls and swings.

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="docs/captain/combo.gif" width="544" alt="Harbour Captain, four strikes"><br><b>four strikes</b><br>level and upright cuts take turns; the third one goes all the way round her</td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="docs/captain/cast.gif" width="382" alt="Harbour Captain, hook"><br><b>hook</b><br>pulls a distant enemy in</td>
    <td align="center" valign="bottom"><img src="docs/captain/parry.gif" width="166" alt="Harbour Captain, parry"><br><b>parry</b><br>sends a bullet back to whoever fired it</td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="docs/captain/dash.gif" width="312" alt="Harbour Captain, dash"><br><b>dash</b></td>
    <td align="center" valign="bottom"><img src="docs/captain/mill.gif" width="174" alt="Harbour Captain, block"><br><b>block</b><br>the spinning pole stops bullets</td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="docs/captain/moon.gif" width="468" alt="Harbour Captain, final blow"><br><b>final blow</b><br>ends the boss fight</td>
    <td align="center" valign="bottom"><img src="docs/captain/salute.gif" width="114" alt="Harbour Captain, salute"><br><b>salute</b></td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="docs/captain/idle.gif" width="98" alt="Harbour Captain, idle"><br><b>idle</b></td>
    <td align="center" valign="bottom"><img src="docs/captain/walk.gif" width="114" alt="Harbour Captain, walk"><br><b>walk</b></td>
    <td align="center" valign="bottom"><img src="docs/captain/run.gif" width="114" alt="Harbour Captain, run"><br><b>run</b></td>
    <td align="center" valign="bottom"><img src="docs/captain/jump.gif" width="134" alt="Harbour Captain, jump"><br><b>jump</b></td>
    <td align="center" valign="bottom"><img src="docs/captain/hurt.gif" width="130" alt="Harbour Captain, hurt"><br><b>hurt</b></td>
  </tr>
</table>

### Eight big moves

<p align="center">
  <img src="docs/captain-moves.webp" width="720" alt="The Harbour Captain uses her eight big moves one after another against smugglers on the pier at night">
</p>

Each is built around one picture that no other move has. Three of them can be used in the game: the cross slash, the anchor drop and behind the cape.

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="docs/captain/cross.gif" width="393" alt="Harbour Captain, cross slash"><br><b>cross slash</b><br>two cuts hang in the air as an X, then the X flies off</td>
    <td align="center" valign="bottom"><img src="docs/captain/anchor.gif" width="304" alt="Harbour Captain, anchor drop"><br><b>anchor drop</b><br>the pole goes up and comes down as an anchor</td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="docs/captain/veil.gif" width="369" alt="Harbour Captain, behind the cape"><br><b>behind the cape</b><br>only her cape is left, until the thrust comes through it</td>
    <td align="center" valign="bottom"><img src="docs/captain/toss.gif" width="301" alt="Harbour Captain, toss"><br><b>toss</b><br>hooks an enemy and slams them down behind her</td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="docs/captain/furrow.gif" width="376" alt="Harbour Captain, furrow"><br><b>furrow</b><br>the hook drags along the ground and tears it open</td>
    <td align="center" valign="bottom"><img src="docs/captain/beacon.gif" width="324" alt="Harbour Captain, lighthouse"><br><b>lighthouse</b><br>she plants the pole and kicks her way round it</td>
  </tr>
</table>

<table align="center">
  <tr>
    <td align="center" valign="bottom"><img src="docs/captain/wheel.gif" width="357" alt="Harbour Captain, wheel"><br><b>wheel</b><br>she rolls forward as one spinning blade</td>
    <td align="center" valign="bottom"><img src="docs/captain/orbit.gif" width="366" alt="Harbour Captain, long line"><br><b>long line</b><br>the hook circles her on a rope, wider with every turn</td>
  </tr>
</table>

The game splits her moves into 50 smaller clips. With the smugglers, the drones, the Diver and the effects that makes 714 drawings, and the 4160 px stage and its lighting are drawn in code as well.

## Dialogue portraits

<p align="center">
  <img src="docs/dialogue.gif" width="720" alt="A dialogue scene on the rainy pier: large pixel portraits of the Harbour Captain and the Umbrella Courier talk in turn in a window shaped like a parcel tag, with their small sprites standing between them">
</p>

Both characters also have a large portrait for dialogue scenes, about 200 pixels tall and in about 40 colours. Eyes, eyebrows and mouth are separate parts. Each character has nine faces so far, and she blinks, breathes and moves her lips while she talks. The small figures in the middle are the sprites from the games. The dialogue window is a parcel tag that points at the speaker. When the other one speaks, a new tag pushes the old one off the screen. It is drawn in code, and the letters are the [Galmuri](https://github.com/quiple/galmuri) pixel font. This is a sample scene: the games themselves have no dialogue yet.

The portraits were made in another way than the sprites. NovelAI Diffusion V5 drew a flat picture of each character, based on the design of her sprite, and a script turned it into pixels with a small set of colours. The model then drew the eyes and mouths as text grids, and added the strands of hair, the folds of the clothes, the badge on the cap and the hook in code.

## Fan art: Azusa

<p align="center">
  <img src="docs/azusa.gif" width="416" alt="Pixel art of Azusa from Blue Archive in her event outfit: she raises her rifle, fires and lowers it">
</p>

Azusa from Blue Archive, in her event outfit, on a 128 × 64 canvas. Firing the rifle takes 10 drawings. The style differs from the two characters above: she has an outline and a mouth, and stands half turned.

She was made differently too. The layout of the face and the proportions follow a sprite that someone else made of another character from the same game, and a picture from an image generator served as the sketch for the pose. The pixels on top were placed one by one. The character belongs to its rights holders, and this picture is [not under the MIT license](#license).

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

## Local sprite and motion studies

To study an existing character, put the reference sheet, clips and any drawing code in `refs/study/<subject>/`.
For example, ask Claude Code to compare the foot contacts and upper-body motion in a run cycle, adjust the
timing and show both versions at the same scale and speed. The [pixel-action skill](.claude/skills/pixel-action/SKILL.md)
uses the supplied sheet as the guide for the face, proportions, colours and outlines.

Keep each trial in a separate subfolder. Git ignores `refs/`, so the reference art and study results stay local.
The public gallery features the Umbrella Courier and the Harbour Captain, plus one picture that came out of such a study, Azusa. Measurements, timing notes and techniques can go in the project notes.

## Two Umbrella Courier styles

| | Clear eyes | Small night |
|---|---|---|
| Example | Umbrella Courier | Umbrella Courier, small |
| Good for | action close to the camera, big effects | calm or exploring games, wide views, dark scenes |
| Height | 48 px, about 2.7 heads | 35 px, 2.5 heads |
| Face | 10 px wide, turned the way she moves | 8 px wide, nearly frontal |
| Hair | light, base and shade, with a short shine | three broad flat bands |

Neither has an outline, a mouth or a nose. The Harbour Captain is drawn in small night too, only taller: 46 px with the cap, about 3 heads. The full rules are in the skill.

## Shared engine limits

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
| `unity/PixelLight/` | a [Unity package](unity/PixelLight/README.md) for pixel art maps: light in steps, shadows of walls, glow in rings |
| `unity/PixelWeather/` | a [Unity package](unity/PixelWeather/README.md) with weather for pixel art scenes: rain, wet ground with reflections, snow with footprints, wind, mist. Ported from [Wet Pixels](https://github.com/DeadInternetStudios/wet-pixels) |
| `unity/PixelPalette/` | a [Unity package](unity/PixelPalette/README.md) that changes the colours of sprites with one table picture: enemy variants, a flash on a hit, freezing from the feet up. Also ported from Wet Pixels |
| `unity/PixelUI/` | a [Unity package](unity/PixelUI/README.md) with the whole UI made of parcel tags: title, combat screen, dialogue window with moving portraits, pause, settings, result and leaderboard. The combat screen and the dialogue window have three looks each, and you decide which ones the player may choose |
| `docs/` | pictures for this page and notes on the first experiment |

The other folders in `characters/` hold test characters.

## License

[MIT](LICENSE), for the code and the original art, including the Umbrella Courier and the Harbour Captain. You may use, change and sell them as long as you keep the copyright notice.

The sounds in `play/` were generated with Stable Audio 3 Medium and are not under MIT. You may use them, but not to train a generative AI model: that is a condition of the [Stability AI Community License](https://stability.ai/community-license-agreement).

The Galmuri font files in `unity/PixelUI/` are by Lee Minseo and under the [SIL Open Font License 1.1](unity/PixelUI/Runtime/Resources/PixelUI/Galmuri-LICENSE.txt), not MIT.

The weather rules in `unity/PixelWeather/` and the colour lookup in `unity/PixelPalette/` are ported from Wet Pixels, Copyright (c) 2026 Dead Internet Studios, also [MIT](unity/PixelWeather/LICENSE.md).

Azusa (`docs/azusa.gif`) is unofficial fan art of a Blue Archive character and is not under MIT. The rights to Blue Archive and its characters belong to NEXON Games and the other rights holders.

Early commits contain studies based on other people's characters and pictures. Those studies and third-party reference materials are outside the scope of this project's MIT license.
