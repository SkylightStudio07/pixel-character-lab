# Pixel Palette

[한국어](README.ko.md)

![Four smugglers in different colours run in and stop, are hit one after the other with a white flash, freeze from the feet up, thaw and run off](Documentation~/gang.webp)

A Unity package that changes the colours of pixel art with one small table picture. The four above are the same sprite sheet.

- **Colour variants:** enemy uniforms, team colours, player two.
- **A flash on a hit:** go to a white row and come back a tenth of a second later. No white pictures to draw.
- **A change that spreads:** freeze from the feet up, thaw from the head down, or follow an order you painted.

The colours are the same in the Built-in pipeline and in URP, in Gamma and in Linear. No renderer settings, no Renderer Feature.

The colour lookup is ported from [Wet Pixels](https://github.com/DeadInternetStudios/wet-pixels) by Dead Internet Studios (Godot, MIT).

## Install

1. Copy this folder to `Packages/com.pixelcharacterlab.palette` in your project. **Keep the folder name and do not put it in `Assets`:** the shaders are included by this path. Or give `https://github.com/SkylightStudio07/pixel-character-lab.git?path=/unity/PixelPalette` to Install package from git URL in the Package Manager.
2. Import your pictures with **Filter Mode Point and Compression None**. Compression shifts colours a little, and then they no longer match the table.

To see the scene above, import **Gang** from the **Samples** tab of the Package Manager, open `Gang.unity` and press Play. Set the Game view to a multiple of 320×180.

## The table

![The six rows of the table with the smuggler in the colours of each. Empty dots are marked with a point](Documentation~/rows.png)

The table is a small PNG. Every dot is one colour.

- **The top row (0)** has the colours used in the picture.
- **Each row below** is another set. A colour of the top row becomes the colour in the same column.
- **A transparent dot** leaves the colour as it is. In the picture above these are the points.

To make one:

1. Select all pictures of the character in the Project window and choose **Assets > Pixel Palette > Make Table**. It puts `name_table.png` beside them, with every colour in the top row and the same colours again in row 1.
2. Paint row 1 in your pixel editor. For more sets, make the canvas higher at the bottom.

If the pictures get new colours later, select them and choose it again: only the missing colours are added on the right, and what you painted stays. For a table you drew yourself, **Use as Table** sets the import settings.

## Use

Add **Pixel Palette > Palette Swap** to a sprite, put the table in `Table` and the number of the row in `Row`. You see it without pressing Play. A sprite with one of Unity's own sprite materials gets the right material by itself.

```csharp
using System.Collections; using PixelPalette; using UnityEngine;

public class PaletteExample : MonoBehaviour
{
    public PaletteSwap body; public int coat = 2;               // the colours of this enemy

    void Start() => body.Turn(coat);

    public IEnumerator Hit()
    {
        body.way = PaletteSwap.Way.Everywhere;
        body.Turn(5); yield return new WaitForSeconds(.08f);    // white at once
        body.Turn(coat, .16f);                                  // back in .16 seconds
    }

    public void Freeze() { body.way = PaletteSwap.Way.Up; body.Turn(4, .6f); }      // from the feet up, in .6 seconds
}
```

| Value | What it does |
|---|---|
| `Row` | the row to show. 0 is the picture as drawn |
| `From`, `Arrived` | the row it is coming from, and how far it has come. `Turn` moves them for you; you can also animate them |
| `Way` | `Everywhere`: all dots together. `Up` `Down` `Right` `Left`: spreads that way. `Picture`: dark dots of `Arrival` first |
| `Softness` | 1: every dot changes at once, so only colours of the table appear. Higher: dots fade, with colours in between. `Everywhere` always fades |
| `Arrival` | the grey picture for `Picture`, as large as one drawing of the character |

- While a change spreads, its edge stays at the same height of the body even when the drawing changes. It is measured from the pivot of the sprite.
- `Right` and `Left` are meant as in the picture, so they turn with Flip X.
- A `Texture2D` made in code works as a table too, for a screen where the player picks colours. It takes effect with `Apply()`.
- `Turn` follows game time and stands still while `Time.timeScale` is 0.

## In your own shader

```hlsl
#include "Packages/com.pixelcharacterlab.palette/Runtime/Shaders/PixelPalette.hlsl"

float4 q = _MainTex.Sample(sampler_MainTex, uv);
q.rgb = PixelPalette(q.rgb, uv, _MainTex_TexelSize);      // right after reading the picture, before any tint or light
```

The material of this package takes no light. For a figure lit by [Pixel Light](../PixelLight/README.md), copy the shader `PixelLight/Sprite` and put these two lines in. Shaders for the 2D lights of URP were not tried.

## What it does not do

- It does not work on UI Images, only on SpriteRenderers, Tilemaps and meshes.
- Changes spread only on SpriteRenderers. Sprites from a tightly packed Sprite Atlas change all at once instead.
- Colours have to match exactly. Pictures imported as Bilinear mix colours at the edges, and those do not match.
- Sprites with a table are not batched: each one is a draw call.
- With [Pixel Weather](../PixelWeather/README.md), reflections show the new colours, but how much returned light (`bounce`) the sprite takes is still worked out from the original ones. Give `Cloth` the original colours too.

## Different from Wet Pixels

- It goes straight from one row to the other. The original passes through rows 2 and 3 on the way from 1 to 4.
- Transparent dots, directions such as `Up`, the edge that stays on the body and the Linear colour space are new.

## What was checked

With Unity 6000.3.13f1 on Windows and an RTX 5060 Ti:

- **Against the original:** 64 pictures with a table of 300 colours and six rows, compared with pictures made by the Python code of Wet Pixels. All 200,000 opaque dots are the same, in each combination of Built-in or URP and Gamma or Linear.
- **Graphics APIs:** 110 pictures of the sample are identical on Direct3D 11, Direct3D 12, Vulkan and OpenGL, and in Built-in and URP.
- **Also:** Sprite Atlas, Tilemap, Flip X, tint and alpha, tables made in code, and the edge staying in place between drawings of different sizes.
- **Cost:** a table of 4,096 colours over a full 640×360 screen takes less than .02 ms. Updating 1,000 sprites takes 2 to 5 ms of processor time in the editor.

Not checked: running on phones or in a browser (the shader compiles for them), other graphics cards.

## Licence

[MIT](LICENSE.md), with the notice of Wet Pixels in the same file. The pictures of the sample were drawn in this repository.
