# Pixel UI

[한국어](README.ko.md)

![In the middle of a fight the settings are opened, the combat screen and the dialogue window are changed, and the fight goes on](Documentation~/settings.gif)

A Unity package with the UI of a 2D pixel art game, made of parcel tags, stamps and twine: the **title**, a **combat screen**, a **dialogue window** with moving **portraits**, the **pause**, the **settings**, the **result** and a **leaderboard**. The combat screen and the dialogue window have three looks each. You decide in one asset which of them the player may choose from, and the player changes them in the settings, in the middle of the game.

| | Looks |
|---|---|
| Combat screen | **Tag**: one tag stuck to the corner, the boss's health is torn off a long tag · **Hanging**: small tags swing on a string · **Bare**: no paper behind |
| Dialogue window | **ParcelTag** · **ShipLamps** · **RainLedge** |
| Person | **Captain**: crimson, moon · **Courier**: teal, umbrella |

It is made for a game of 640×360 dots. Everything can be read without colour: what is lost or not ready has another shape, not only a darker colour.

## Install

Give `https://github.com/SkylightStudio07/pixel-character-lab.git?path=/unity/PixelUI` to **Install package from git URL** in the Package Manager, or copy this folder to `Packages/com.pixelcharacterlab.ui` in your project.

To try it, open the **Samples** tab of the package, import **Pier**, open `Pier.unity` and press Play. Arrows and Z choose, Esc goes back. In the fight: X cut, C take a blow, V heal, B big move, T talk, Tab the other person, Esc pause.

## Decide what the player may choose

1. Create > Pixel UI > **Style**. Leave the name `PixelUIStyle` and put it into a folder called `Resources`.
2. Set it in the Inspector:

| Field | Meaning |
|---|---|
| `hud`, `dialogue`, `textSpeed` | What is set at first |
| `huds`, `dialogues`, `textSpeeds` | What the player may choose from. **With fewer than two, the line is not in the settings** |
| `portraits` | People stand beside the dialogue window |
| `captain`, `courier` | Portraits of your own in their places. Empty: those of this package |
| `clock`, `hints`, `shake` | `AskOn` / `AskOff`: the player decides, on or off at first. `AlwaysOn` / `AlwaysOff`: you decide |
| `language` | Words of the settings, Korean or English |
| `body`, `bold`, `small` | Other fonts than Galmuri |
| `saveAs` | The choices are kept in PlayerPrefs under this name. Empty: they are forgotten |

Without such an asset, the one in the package is used: everything is offered, with the tag and the parcel tag at first. If you copied the package, you can also change that one, `Runtime/Resources/PixelUI/Style.asset`.

If a choice is taken out later, players who had chosen it get the default.

## Use

Add **Pixel UI > Pixel Screen** to an empty object. Tell it what is so; it draws the change by itself.

```csharp
using System.Collections; using PixelUI; using UnityEngine;

public class UIExample : MonoBehaviour
{
    public PixelScreen ui;

    void Start() { ui.Hud.Person = PixelPerson.Captain; ui.Settings.Closed += () => Time.timeScale = 1; }

    public void Fight()
    {
        ui.Hud.Health = 2;                              // 0 to 3: a stamp is torn off
        ui.Hud.Gauge += 1;                              // 0 to 12: two moons, six steps each
        ui.Hud.Use(0);                                  // the first big move begins
        ui.Hud.ShowBoss("Deep-Sea Diver", 30); ui.Hud.BossHealth -= 5;
        ui.Hud.Seconds = Time.timeSinceLevelLoad;
        ui.Hud.ShowHint("Z", "Jump", ui.Dots(Camera.main, transform.position));
    }

    public IEnumerator Talk()
    {
        ui.Dialogue.Say(PixelPerson.Captain, "Harbour Captain", "A delivery at this hour?", PixelFace.Annoyed); while (ui.Dialogue.Busy) yield return null;
        ui.Dialogue.Ask("Show the parcel", "Go home"); while (ui.Dialogue.Busy) yield return null;
        Debug.Log(ui.Dialogue.Picked); ui.Dialogue.Close();
    }

    public void Pause() { Time.timeScale = 0; ui.Settings.Open(); }
}
```

**You read the keys** and pass them on, so any input system will do:

| When | Call |
|---|---|
| Arrows | `ui.Move(across, down)`, each -1, 0 or 1 |
| Yes | `ui.Press()` |
| Back | `ui.Back()`. False if nothing was open that it could close: then open the pause |
| Whose keys are they? | `ui.Busy`: something of the UI is open, the figure should stand still |
| While `ui.Board.Writing` | First `ui.Board.Type(Input.inputString)` and `ui.Board.Composing = Input.compositionString`, then `ui.Press()` on Enter only. With the Input System: `Keyboard.onTextInput` and `onIMECompositionChange`, as in the sample |

They go to whatever lies on top. In the pause, Back picks the first line.

- **A settings screen of your own:** set `PixelChoices.Hud`, `PixelChoices.Dialogue` and so on. It takes effect at once. `PixelChoices.Offered` and `PixelSettings.Label` give you the values and their names.
- **Your camera's shake:** ask `PixelChoices.Shake` too.
- **Big moves:** `Hud.Moves = new[] { new PixelMove("cross", "↔B") }`. Signs: `cross`, `veil`, `anchor`, `throw`, `whirl`, `dive`. Keys: letters, digits and ↔ ← → ↑ ↓.
- **Sounds:** the package plays none. `ui.Heard += sound => …` tells you the moment for each: a line chosen, a letter written, a stamp torn off, the seal coming down (`PixelSound` lists all sixteen).
- **A game that renders into a small picture first:** give its camera to `drawnBy`.
- **The parts alone:** every part is a sprite in `Runtime/Resources/PixelUI/parts.png`, with its borders set for a sliced Image.

## Portraits

![The captain looks annoyed, the courier worried. The player shows the parcel, both are startled, and then both smile](Documentation~/portraits.gif)

Whoever talks comes in from the side. The mouth moves while letters appear and rests between words, the eyes blink, the hair sways, and the listener stands in the shade. You only say how somebody feels:

```csharp
IEnumerator Surprise()
{
    var talk = ui.Dialogue;
    talk.Say(PixelPerson.Captain, "Harbour Captain", "Wait, this one is for me!", PixelFace.Startled);
    talk.Look(PixelPerson.Courier, PixelFace.Startled);        // the listener, at the same moment
    while (talk.Busy) yield return null;
    talk.Leave(PixelPerson.Courier);                           // goes out; Close() ends it for both
}
```

- **Feelings:** `Calm`, `Smile`, `Glad`, `Sly`, `Worried`, `Annoyed`, `Startled`, `Quiet` (eyes closed). Without one, `Say` means `Calm`. The face stays after the line.
- **Somebody else:** Create > Pixel UI > **Portrait**. Cut the picture into sprites and drag them all to `parts`. `body` is enough to begin with. The other names are `eyes_open`, `eyes_half`, `eyes_closed`, `mouth_shut`, `mouth_talk`, `brows_calm`, `blush`, `behind` (does not breathe) and `lock0_0` to `lock0_4` (one lock of hair, from left to right). In `looks` you say which eyes, brows and mouths make a feeling.
- **Where the parts go:** the pivot of every sprite is the upper left corner of the whole portrait, so it usually lies outside the sprite. `Runtime/Portraits` shows how. Drawing all parts at full size and in the same place works too: then every pivot is simply Top Left.
- **Putting it in:** into `captain` or `courier` of the style, or during the game with `Dialogue.Portrait(PixelPerson.Courier, portrait)`. The left place is the captain's, the right one the courier's.

## Title, pause, result, leaderboard

![From the title into the fight, a pause, the receipt with its stamp, and the name written into the leaderboard](Documentation~/menus.gif)

```csharp
void Start()
{
    ui.Menu.OpenTitle("Harbour Captain", "Night watch at Pier 4", new[] { "Start", "Leaderboard" });
    ui.Menu.Chose += line => { if (!ui.Menu.IsTitle) return; if (line == 0) ui.Menu.Close(); else ShowBoard(); };
    ui.Result.Chose += line => ui.Result.Close();
    ui.Board.Wrote += name => Debug.Log(name);          // keep it
}

void Pause() { Time.timeScale = 0; ui.Menu.OpenPause("Paused", "Go on", "Settings", "Title"); }

void Finish()
{
    ui.Result.Open(new PixelRun { heading = "Job done", seconds = 37.48, health = 2, seal = "BEST",
        names = new[] { "Foes beaten", "Blows taken" }, numbers = new[] { "14", "1" } }, "Again", "Title");
}

void ShowBoard()
{
    ui.Board.Open("Leaderboard", "All", "Mine");                  // the last two are tabs
    ui.Board.Show(new[] { new PixelRecord("moonhop", 33.87), new PixelRecord("", 37.48) }, 1);
    ui.Board.Write();                                   // the player writes into the second line
}
```

- **They stay open** until you close them. So the settings or the leaderboard can lie on top of the title or the pause and give it back.
- **`Menu.Chose` serves both** the title and the pause; `Menu.IsTitle` tells which.
- **Name of the game:** the two characters of this package have drawn titles. Any other name is written in the large font, or give a picture of your own, at most about 340×40 dots, as the last argument of `OpenTitle`.
- **A lost run:** `lost = true` tears the receipt and makes the stamp square. `Result.Sealed` is the moment the stamp comes down, for a sound.
- **Records:** the package does not store or send any. When the player turns to another tab, `Board.Turned` asks you for its records; until you call `Show` the board says that it is loading. A record far down is shown together with those around it.

## What it cannot do

- Always three stamps, two moons and at most three big moves.
- Two portraits at most, one on each side. The side decides the colour of the window too.
- No mouse or touch.
- A receipt has at most six lines, and the leaderboard shows eight at once.
- Below 640×360 screen pixels it does not fit.
- Hints, boss names and lines of a menu do not wrap.
- In Linear colour space the see-through parts (the dark behind the settings, the rain ledge) look a little different. Gamma is what they were drawn for.

## What was checked

With Unity 6000.3.13f1 on Windows:

- **Against the drawings:** 720 pictures of a recorded fight, 216 of dialogue, 480 of the portraits, 12 of the settings and 14 of the menus. The portraits and the settings were identical, and so were the menus, apart from an arrow that Unity adds under a long leaderboard. In a picture of the fight at most 123 of 230,400 dots differed, where a letter lies over a falling scrap, and in one of dialogue at most 80 of 129,600, while an underline grows. The numbers are the same in the Built-in pipeline and in URP 2D.
- **In a built Windows game:** changing the looks while the game is paused, a screen of 1706×720, and that the choices are still there after a restart. The sample was played from the title to the leaderboard with simulated keys of the Input System 1.19.0, a Korean name included.
- **Cost:** about 1 ms on the processor for a picture that changes. The combat screen changes at most 25 times a second.

Not checked: a real Korean keyboard, with either input system (the letters were simulated), mobile, web, consoles, and versions of Unity other than this one.

## Licence

Code and pictures: MIT. The image generator NovelAI drew the originals of the two portraits; a script turned them into pixels, and eyes, brows, mouths, hair strands and badges were drawn in code. The font **Galmuri** by Lee Minseo is under the SIL Open Font License 1.1. Its licence is in `Runtime/Resources/PixelUI/Galmuri-LICENSE.txt` and must go with the font.
