<h1 align="center">Pixel Character Lab</h1>

<p align="center">
  <b>English</b> · <a href="README.ko.md">한국어</a>
</p>

<p align="center">
  <img src="docs/film-umbrella-courier-small-skills.gif" width="640" alt="The small Umbrella Courier strolls, blocks a shot, bounces on drones, swings from a street lamp and rests">
</p>

**Unity packages** and **characters** for 2D pixel art games, and the **tools** that make the characters. The code and the original art are under the [MIT license](#license), so you can use them in commercial games too.

| What is here | What it does |
|---|---|
| **[Pixel Light](#pixel-light)** | Unity package: moving lights, shadows of walls, glow |
| **[Pixel Weather](#pixel-weather)** | Unity package: rain, reflections on wet ground, snow with footprints, wind, mist |
| **[Pixel Palette](#pixel-palette)** | Unity package: colour variants of enemies, a flash on a hit, freezing from the feet up |
| **[Pixel UI](#pixel-ui)** | Unity package: title, combat screen, dialogue, pause, settings, result, leaderboard |
| **[Scenery and effects](#scenery-and-effects)** | A moonlit night sea, rain on the pier, lightning: backgrounds that code draws live in the browser |
| **[Characters](#characters)** | Two anime pixel characters with a full move set, and portraits for dialogue scenes |
| **[Browser games](#browser-games)** | Two short games to try the characters in |
| **[Make a character](#make-a-character)** | A Claude Code skill that makes a new character from a sentence, and the Python tools behind it |

## Unity packages

Install only the ones you need. All four work in the Built-in pipeline and in URP 2D, without renderer settings or a Renderer Feature. Each comes with a sample scene to open and play. They can share one scene, and Light, Weather and Palette also have functions for your own shaders.

To install one, paste its address into **Install package from git URL** in the Package Manager. Tested with Unity 6000.3 on Windows; not yet run on mobile or on the web.

### Pixel Light

<p align="center">
  <img src="docs/shots/light-door.png" width="400" alt="The captain walks through a door with a lantern: it lights the workshop wall in steps, and the door frame throws a shadow into the storeroom">
  <img src="docs/shots/light-slash.png" width="400" alt="A red slash lights the bricks of the dark storeroom, and a shelf blocks that light">
</p>

- **Light in steps:** lanterns, muzzle flashes and slashes light every surface by the way it faces, in 8 steps. Up to 16 lights on the screen.
- **Shadows:** walls, floors and closed doors block light. Open the door and the light gets out.
- **Glow:** only things that shine by themselves glow, and the glow is cut into flat rings.
- **Light on characters:** the body and the 1 px edge towards the light can brighten. Off by default.

To light a map brick by brick, you prepare four pictures of it: the finished colours, the colours without light, the directions of the surfaces, and what blocks light. For a map without them, place the blocking shapes yourself and add the light in its shader. The Color Space must be Gamma.

```text
https://github.com/SkylightStudio07/pixel-character-lab.git?path=/unity/PixelLight
```

[Film and how to use it](unity/PixelLight/README.md)

### Pixel Weather

<p align="center">
  <img src="docs/shots/weather-rain.webp" width="400" alt="Film of a street on a rainy night: the wet ground reflects the courier, a vending machine and the lights of a shop, and a gust bends the flag">
  <img src="docs/shots/weather-snow.webp" width="400" alt="Film of snow covering the same street, brighter in rings under the lamp, with a trail of footprints behind the courier">
</p>

- **Rain:** streaks, splashes, ripples and puddles. The wet ground reflects the scene and the lamps.
- **Snow:** it settles on the ground and on top of things, and steps leave footprints. Snow and icicles you drew yourself can grow in.
- **Wind:** a gust crosses the screen, moves flags, signs and leaves, and slants the rain. Fallen leaves also fly from feet and blades.
- **More effects:** clothes that darken in the rain, drips from the eaves, mist in the distance, and returned light that carries the colour of one thing onto the next.
- **For your game code:** change the weather slowly or start a gust with one call, and ask whether it rains at a spot or how strong the wind is.
- **Where it works:** scenes seen from above at an angle, and scenes seen from the side, though without reflections and footprints. You can also give weather to just one moving layer of a backdrop.

The Color Space must be Gamma. The weather rules are ported from [Wet Pixels](https://github.com/DeadInternetStudios/wet-pixels) (Godot, MIT).

```text
https://github.com/SkylightStudio07/pixel-character-lab.git?path=/unity/PixelWeather
```

[Film and how to use it](unity/PixelWeather/README.md)

### Pixel Palette

<p align="center">
  <img src="docs/shots/palette-gang.png" width="400" alt="Four smugglers from one sprite sheet, each in other colours. Above, one of them is hit and flashes white; below, they freeze one after another from the feet up">
  <img src="unity/PixelPalette/Documentation~/rows.png" width="400" alt="A table of six rows, and the colours the smuggler gets from each">
</p>

- **Colour variants:** add a small table picture to one set of drawings. Each row of the table is one outfit.
- **Flash on a hit:** switch to a white row and back. You don't draw white frames.
- **Spreading change:** the new colours spread up, down, left or right. With a grey picture of your own they start at its darkest parts.
- **Making the table:** select the sprites and use a menu command; it collects every colour they use.
- **Colours the player picks:** a table made in code while the game runs works too.

It works on SpriteRenderer, Tilemap and meshes, not on a UI Image, in Gamma and in Linear colour space. The colour lookup is ported from Wet Pixels.

```text
https://github.com/SkylightStudio07/pixel-character-lab.git?path=/unity/PixelPalette
```

[Film and how to use it](unity/PixelPalette/README.md)

### Pixel UI

<p align="center">
  <img src="docs/shots/ui-hud.png" width="400" alt="Combat screen: health stamps and the moon gauge at the top left, the boss's health at the bottom, three big moves at the bottom right">
  <img src="docs/shots/ui-talk.png" width="400" alt="Dialogue window: the Harbour Captain speaks and the Umbrella Courier listens with a worried face">
  <img src="docs/shots/ui-title.png" width="400" alt="Title screen">
  <img src="docs/shots/ui-result.png" width="400" alt="A receipt with the result, stamped as the best time">
</p>

The combat screen and the dialogue window have three looks each. The player switches them in the settings during the game.

<p align="center">
  <img src="docs/shots/ui-looks.png" width="800" alt="Health and boss health as a single tag, as hanging tags and without a background; in the last row the dialogue window as a parcel tag, with ship lamps and as a rain ledge">
</p>

- **Seven screens:** title, combat screen, dialogue window, pause, settings, result and leaderboard.
- **Settings:** one asset decides what the player may choose. The choices are saved.
- **Combat screen:** health, gauge, big moves, boss health, time and key hints.
- **Dialogue window:** portraits blink and move their lips as they talk. There are eight moods, answers to choose from, and room for characters of your own.
- **Input and sound:** your game reads the keys and passes them on. There are no sound files, but events tell you the sixteen moments to play a sound.
- **Language and font:** the settings come in English and Korean. The font is [Galmuri](https://github.com/quiple/galmuri), and you can use another.
- **Just the parts:** frames and icons are separate sprites, so you can take what you need and build other screens.

Made for 640 × 360. No mouse or touch.

```text
https://github.com/SkylightStudio07/pixel-character-lab.git?path=/unity/PixelUI
```

[Film and how to use it](unity/PixelUI/README.md)

## Scenery and effects

<p align="center">
  <img src="docs/shots/scene-night-sea.webp" width="640" alt="Film of the night sea: a city and a bridge under a large moon, moonlight moving on the waves, a searchlight sweeping the sky and a red lamp blinking at the end of the pier">
</p>
<p align="center">
  <img src="docs/shots/scene-rain-pier.webp" width="400" alt="Film of rain on the pier: a lit guard hut and a sign that says Pier 4, and lightning that brightens the sky">
  <img src="docs/shots/scene-ship.webp" width="400" alt="Film of a cargo ship in the rain: lights in the bridge and the portholes, and a street lamp shining on the containers">
</p>

The background of the Harbour Captain's [browser game](#browser-games). The pictures were painted in code, and the game adds rain and light to them live. No image generator was used for the background.

- **Night sea:** the moonlight moves with the waves, and the water under the pier reflects the scene above it.
- **Rain:** streaks fall in three layers, near and far, and drops splash on the ground and on roofs. It stays dry inside the warehouse.
- **Lightning and lamps:** a flash brightens the sky and the pier together. Street lamps and windows glow into the dark around them.
- **Depth:** when the camera moves, the sky, the city, the cranes and the containers pass at different speeds.

The films leave out the characters and the text, and the movement of the searchlight and the red lamp was set for the film. It is drawn with WebGL2 and no outside library; the code is in [gl.js](play/captain/gl.js) and [fx.js](play/captain/fx.js). In Unity, [Pixel Weather](#pixel-weather) does rain, snow and reflections, and [Pixel Light](#pixel-light) does light and shadows.

## Characters

<p align="center">
  <img src="docs/lineup.gif" width="640" alt="From left to right: the Umbrella Courier, the small Umbrella Courier and the Harbour Captain, at the same scale">
</p>

| Character | Height | Made for | Clips |
|---|---|---|---|
| **[Umbrella Courier](docs/characters.md#umbrella-courier)** | 48 px | fast action close to the camera | 14 |
| **[Umbrella Courier, small](docs/characters.md#umbrella-courier-small)** | 35 px | a calm game with dark, wide scenes | 15 |
| **[Harbour Captain](docs/characters.md#harbour-captain)** | 46 px | an action stage, fighting from one end to the other | 23 |

**[See every move as a GIF](docs/characters.md)**

A person gave the direction, and a language model (Claude) typed them as text grids. No image generator was used for these sprites.

- **Basic moves:** all three have idle, run, jump, dash, a combo and hurt.
- **Moves of their own:** the courier has five skills made of umbrella and rain. The small courier glides, blocks, bounces off enemies and swings from street lamps. The captain has a hook, a parry and eight big moves.
- **Files:** the 612 drawings of the two couriers are in [characters/](characters/) as transparent PNG files at their real size, with the duration of each. The captain's drawings are packed into her game.

### Dialogue portraits

<p align="center">
  <img src="docs/dialogue.gif" width="640" alt="A dialogue scene on the rainy pier: large pixel portraits of the Harbour Captain and the Umbrella Courier talk in turn in a window shaped like a parcel tag">
</p>

Both characters also have a large portrait, about 200 px tall. Eyes, eyebrows and mouth are separate parts, so she changes her expression, blinks, breathes and moves her lips while she talks. [Pixel UI](#pixel-ui) has them ready to use in Unity, with eight moods.

Unlike the sprites, the portraits began as pictures from an image generator, NovelAI Diffusion V5. A script turned them into pixels. Then the eyes and mouths were drawn again as text grids, and the strands of hair and the folds of the clothes in code.

### Fan art: Azusa

<p align="center">
  <img src="docs/azusa.gif" width="312" alt="Pixel art of Azusa from Blue Archive in her event outfit: she raises her rifle, fires and lowers it">
</p>

Azusa from Blue Archive, in her event outfit. The layout of the face and the proportions follow a sprite that someone else made of another character from the same game, and a picture from an image generator served as the sketch for the pose. This picture is [not under the MIT license](#license).

## Browser games

<p align="center">
  <a href="https://skylightstudio07.github.io/pixel-character-lab/play/courier.html"><img src="docs/play.gif" width="400" alt="The courier's stage: bouncing over drones, returning a shot, swinging from a street lamp"></a>
  <a href="https://skylightstudio07.github.io/pixel-character-lab/play/captain/"><img src="docs/play-captain.webp" width="400" alt="The captain's stage: cutting down a drone on the containers, swinging from a crane hook, fighting the Diver"></a>
</p>

**[Play in the browser](https://skylightstudio07.github.io/pixel-character-lab/play/)**

- **Umbrella Courier:** a short stage. Deliver the letter to the mailbox at the end of the pier.
- **Harbour Captain:** fight your way through the smugglers on a rainy pier, up to the boss, the Diver. A good run takes about 40 seconds.
- **Both:** they run on a computer or a phone, with keyboard, gamepad or touch buttons, and have a leaderboard for the fastest clear. To play offline, download the repository and open `play/index.html`.

<details>
<summary>Keys</summary>

| Key | Umbrella Courier | Harbour Captain |
|---|---|---|
| ← → | move; hold V to walk | move |
| Z | jump; hold it in midair to open the umbrella or to hook a street lamp | jump |
| X | attack; in midair, bounce off a drone | strike; press again for up to four hits |
| C | block with the umbrella and send shots back | parry right before a hit; hold to block |
| Shift | dash | dash; press X during it to slash through |
| V | | hook: pull a distant enemy in, or swing from a ring |
| B | | big move, once the moon gauge is full: anchor drop standing still, cross slash while moving, behind the cape while blocking |
| ↓ | sit, deliver the letter | |
| M | sound on or off | sound on or off |
| P | | pause |
| R | restart | restart |

WASD and J, K, L work as well.

</details>

## Make a character

Open this repository in [Claude Code](https://claude.com/claude-code) and ask for one:

> Make a new pixel character: a lighthouse keeper with a harpoon.

Following the [pixel-action skill](.claude/skills/pixel-action/SKILL.md), the model writes a design sheet, draws the pixels, renders and checks every move, and shows you the GIFs. It types about fifteen small text grids, one letter for one pixel, and the tools put them on bones and move them.

<p align="center">
  <img src="docs/how.png" width="763" alt="Left: the grids. Middle: bones and hair ropes. Right: the finished drawing.">
</p>

- **The face stays the same.** Every move uses the same grids, so face, colours and proportions never drift.
- **Hair and cloth follow by physics.** They trail in a run, lift in a fall and settle when she stops.
- **Shared moves come with it.** From the grids you get idle, run, jump, dash, hurt and three attacks. Skills of her own are added on top.
- **Every drawing has its own duration.** A flash lasts 30 ms, the pause before a big hit 80 to 200 ms.
- **Tools for looking:** make a demo film, enlarge drawings side by side, measure sizes and colours, ask another model for a review.
- **Motion studies:** put a sprite sheet or an animation you have into `refs/study/` and ask for a comparison of foot contacts or timing.

Characters are seen from the side, facing right, with one weapon. Guns need changes to the code. Whether a drawing is good, a person has to judge.

### Run it yourself

You need Python (tested with 3.12), numpy and Pillow.

```bash
git clone https://github.com/SkylightStudio07/pixel-character-lab.git
cd pixel-character-lab
pip install -r requirements.txt

python characters/umbrella-courier-small/build.py walk swing      # chosen clips; without names: all
python gen/px_scene.py characters/umbrella-courier-small skills   # the film at the top of this page
```

The results are in `characters/<name>/out/`: `walk.gif`, enlarged four times; `walk/00.png` and so on, transparent drawings for a game; and `walk/clip.json` with the duration of each drawing.

To make a character by hand, copy the nearest folder in `characters/` and redraw the grids in `parts.py`. Big moves go into `moves.py`. The two styles are described on the [character page](docs/characters.md#two-styles).

## What is where

| Path | Content |
|---|---|
| `unity/` | the four Unity packages |
| `characters/` | for each character the grids (`parts.py`), her own skills (`moves.py`), the design sheet (`DESIGN.md`) and the finished drawings (`out/`). All but the two couriers are test characters |
| `gen/` | the character tools (`px_*.py`) and early experiments |
| `.claude/skills/` | the instructions the model works from: `pixel-action` for a whole character, `snap-attack` for a slash that lands at once |
| `play/` | the browser games. `export.py` packs the courier's drawings into one picture and a list of times and positions, which another engine can read as well |
| `docs/` | the pictures of this page, the [list of moves](docs/characters.md), notes on the [first experiment](docs/first-experiment.md) |
| `refs/` | a folder for studies that you make yourself. Git ignores it, so reference art stays on your computer |

## License

[MIT](LICENSE), for the code and the original art, including the Umbrella Courier and the Harbour Captain. You may use, change and sell them as long as you keep the copyright notice.

The sounds in `play/` were generated with Stable Audio 3 Medium and are not under MIT. You may use them, but not to train a generative AI model: that is a condition of the [Stability AI Community License](https://stability.ai/community-license-agreement).

The Galmuri font files in `unity/PixelUI/` are by Lee Minseo and under the [SIL Open Font License 1.1](unity/PixelUI/Runtime/Resources/PixelUI/Galmuri-LICENSE.txt), not MIT.

The weather rules in `unity/PixelWeather/` and the colour lookup in `unity/PixelPalette/` are ported from Wet Pixels, Copyright (c) 2026 Dead Internet Studios, also [MIT](unity/PixelWeather/LICENSE.md).

Azusa (`docs/azusa.gif`) is unofficial fan art of a Blue Archive character and is not under MIT. The rights to Blue Archive and its characters belong to NEXON Games and the other rights holders.

Early commits contain studies based on other people's characters and pictures. Those studies and third-party reference materials are outside the scope of this project's MIT license.
