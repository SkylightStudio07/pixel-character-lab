# Pixel UI

[한국어](README.ko.md)

![In the middle of a fight the settings are opened, the combat screen and the dialogue window are changed, and the fight goes on](Documentation~/settings.gif)

A Unity package with the UI of a 2D pixel art game, made of parcel tags, stamps and twine: a **combat screen**, a **dialogue window** and the **settings**. There are three looks of the first two. You decide in one asset which of them the player may choose from, and the player changes them in the settings, in the middle of the game.

| | Looks |
|---|---|
| Combat screen | **Tag**: one tag stuck to the corner, the boss's health is torn off a long tag · **Hanging**: small tags swing on a string · **Bare**: no paper behind |
| Dialogue window | **ParcelTag** · **ShipLamps** · **RainLedge** |
| Person | **Captain**: crimson, moon · **Courier**: teal, umbrella |

It is made for a game of 640×360 dots. Everything can be read without colour: what is lost or not ready has another shape, not only a darker colour.

## Install

Give `https://github.com/SkylightStudio07/pixel-character-lab.git?path=/unity/PixelUI` to **Install package from git URL** in the Package Manager, or copy this folder to `Packages/com.pixelcharacterlab.ui` in your project.

To try it, open the **Samples** tab of the package, import **Pier**, open `Pier.unity` and press Play. X cut, C take a blow, V heal, B big move, T talk, Esc settings, Tab the other person.

## Decide what the player may choose

1. Create > Pixel UI > **Style**. Leave the name `PixelUIStyle` and put it into a folder called `Resources`.
2. Set it in the Inspector:

| Field | Meaning |
|---|---|
| `hud`, `dialogue`, `textSpeed` | What is set at first |
| `huds`, `dialogues`, `textSpeeds` | What the player may choose from. **With fewer than two, the line is not in the settings** |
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
        ui.Dialogue.Say(PixelPerson.Captain, "Harbour Captain", "A delivery at this hour?"); while (ui.Dialogue.Busy) yield return null;
        ui.Dialogue.Ask("Show the parcel", "Go home"); while (ui.Dialogue.Busy) yield return null;
        Debug.Log(ui.Dialogue.Picked); ui.Dialogue.Close();
    }

    public void Pause() { Time.timeScale = 0; ui.Settings.Open(); }
}
```

**You read the keys** and pass them on, so any input system will do:

| When | Call |
|---|---|
| In a conversation | `Dialogue.Next()`, `Dialogue.Move(-1 or 1)` |
| In the settings | `Settings.Move(across, down)`, `Settings.Press()`, `Settings.Close()` |

- **A settings screen of your own:** set `PixelChoices.Hud`, `PixelChoices.Dialogue` and so on. It takes effect at once. `PixelChoices.Offered` and `PixelSettings.Label` give you the values and their names.
- **Your camera's shake:** ask `PixelChoices.Shake` too.
- **Big moves:** `Hud.Moves = new[] { new PixelMove("cross", "↔B") }`. Signs: `cross`, `veil`, `anchor`, `throw`, `whirl`, `dive`. Keys: letters, digits and ↔ ← → ↑ ↓.
- **Portraits:** `Dialogue.Spoke`, `Dialogue.Speaker` and `Dialogue.Typing` say who talks and whether the mouth moves. The package draws no portraits.
- **A game that renders into a small picture first:** give its camera to `drawnBy`.
- **The parts alone:** every part is a sprite in `Runtime/Resources/PixelUI/parts.png`, with its borders set for a sliced Image.

## What it cannot do

- Always three stamps, two moons and at most three big moves.
- No mouse or touch.
- Below 640×360 screen pixels it does not fit.
- `Hint` texts and boss names do not wrap.
- In Linear colour space the see-through parts (the dark behind the settings, the rain ledge) look a little different. Gamma is what they were drawn for.

## What was checked

With Unity 6000.3.13f1 on Windows:

- **Against the drawings:** 720 pictures of a recorded fight, 216 of dialogue and 12 of the settings. The settings were identical. In a picture of the fight at most 123 of 230,400 dots differed, where a letter lies over a falling scrap, and in one of dialogue at most 80 of 129,600, while an underline grows. The numbers are the same in the Built-in pipeline and in URP 2D.
- **In a built Windows game:** changing the looks while the game is paused, a screen of 1706×720, and that the choices are still there after a restart.
- **Cost:** below 1 ms on the processor for a picture that changes. The combat screen changes at most 25 times a second.

Not checked: mobile, web, consoles, and versions of Unity other than this one.

## Licence

Code and pictures: MIT. The font **Galmuri** by Lee Minseo is under the SIL Open Font License 1.1. Its licence is in `Runtime/Resources/PixelUI/Galmuri-LICENSE.txt` and must go with the font.
