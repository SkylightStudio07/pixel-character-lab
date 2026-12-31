# Pixel Weather

[한국어](README.ko.md)

![A courier walks along a quay in the rain, the wet ground mirrors her, the lamps and the shop; then snow covers the street and keeps her footprints](Documentation~/street.webp)

A Unity package that puts weather on pixel art scenes, dot for dot on the grid of the game:

- **Rain and wet ground:** slanted rain, splashes, rings, and reflections. Lamps draw long bands of light on the ground.
- **Snow:** falls, covers the ground and the upper edges of things, and lights up in steps under lamps. Feet leave prints. Snow you have painted yourself can grow in too.
- **Wind:** gusts travel over the scene. Banners stream, signs swing, leaves fly up, and the rain slants.
- **Cloth, drips, mist:** clothes get dark when it rains on them and dry slowly, eaves drip, mist lies over the distance.
- **Returned light:** a red awning tints the wall beside it. Off at first.

The picture is the same in the Built-in pipeline and in URP 2D. You do not need a Renderer Feature or any change to the renderer settings. It works for the scene of a game, for a layer in its background, or for a still picture.

The rules of the weather are ported from [Wet Pixels](https://github.com/DeadInternetStudios/wet-pixels) by Dead Internet Studios (Godot, MIT). Its lamp light and time of day are not included. For lamp light there is [Pixel Light](../PixelLight/README.md); both can run in one scene.

## Install

1. Copy this folder to `Packages/com.pixelcharacterlab.weather` in your project. **Do not rename it or put it into `Assets`:** the shaders are read from this path. Instead of copying, you can give `https://github.com/SkylightStudio07/pixel-character-lab.git?path=/unity/PixelWeather` to Install package from git URL in the Package Manager.
2. Set Project Settings > Player > **Color Space to Gamma**.
3. Import the pictures with Point filtering, no compression, no mip maps, Mesh Type Full Rect, and pivots on whole pixels.

The camera must be orthographic and not rotated. Sizes and heights are in game pixels, positions in Unity units.

## Try the sample

In the Package Manager, select Pixel Weather, open the **Samples** tab and import **Street**. Open `Street.unity` and press Play. The picture above is this scene.

Everything is set in the Inspector, so you can see which kind of thing has which values. `StreetShow.cs` shows the calls: change the weather, a gust, footsteps, a blade. For whole pixels, set the Game view to 640×360 or a multiple of it.

## Use

1. Add **Pixel Sky** to an empty object.
2. Add a **Weather Face** to every picture of the scene and choose its kind.
3. Move the sliders under `Now` in Pixel Sky. The result shows without Play.

| Kind | For | What to set |
|---|---|---|
| `Backdrop` | Sky, distant city | Nothing |
| `Ground` | Floor seen from above | `Puddles`: 0 is wet all over, 1 only in puddles |
| `Standing` | Walls, crates, figures | `Foot`: px from the pivot up to the line where it stands. 0 if the pivot is at the feet |
| `Roof` | Awnings, flat roofs | `Height`: px of its front edge above the ground. It stays dry below |

**Everything that stands on the ground needs a Weather Face, figures too.** What has none is painted over by the reflections. When you select an object, a cyan line shows where it touches the ground.

From the game:

```csharp
using PixelWeather; using UnityEngine;

public class WeatherExample : MonoBehaviour
{
    void Start()
    {
        var sky = PixelSky.For(Camera.main);                                                      // one in a scene; second argument: Pixels Per Unit, if it is not 16
        sky.Change(new Weather { rain = .85f, wet = 1, wind = .1f, mist = .1f }, 9);              // over 9 seconds
        sky.Gust(fromX: -10, speed: 260, gain: .9f);                                              // from world x -10 to the right
    }

    public void FootDown(Vector2 sole) => PixelSky.Step(sole, facing: 1);                         // when a foot comes down
    public void Cut(Vector2 from, Vector2 to) => PixelSky.Sweep(from, 1, to, 1);                  // the way of the blade since the last picture: places on the ground, 1 px above it
}
```

`rain` and `snow` are what falls. `wet` and `cover` are what lies on the ground: raise them slowly while it rains or snows. `PixelSky.Rain(position)` tells you if it rains there (0 under a roof), `PixelSky.Wind(x)` how strong the wind is.

## The other components

| Component | What it does |
|---|---|
| `WeatherLamp` | A lamp as the weather sees it: a band on wet ground, light on snow and drops. **It does not light the picture itself** |
| `WeatherGround` | Beside a `Ground` or `Roof`: footprints, and water that is pushed aside and flows back |
| `WeatherSway` | Moves a sprite in the wind. `Shift` for tufts of leaves, `Cloth` for banners, `Tilt` for signs |
| `WeatherLeaf` | A loose leaf: falls, floats, flies up under feet, blades and gusts |
| `WeatherDrip` | Drops from an eave |
| `WeatherCoat` | Snow or icicles you have painted at their thickest, on a sprite of their own. They grow in with `cover` |

- **Material:** `Cloth`, `Tilt` and `WeatherCoat` need a material with the shader `PixelWeather/Sprite`, and empty pixels around the picture to move into.
- **Clothes that get wet:** enter up to 4 colours of the cloth in `Weather Face > Cloth`.
- **Parts of a picture:** `Weather Face > Mask` is a picture laid out like the texture. Red takes water, green is cloth, blue keeps snow. Leave green at 0 for everything that is not cloth.
- **Water in a picture** should not keep snow: `Snow` 0.
- **Returned light:** `Pixel Sky > Bounce`. 1 is natural.
- **Background layers:** `Pixel Sky > Origin` ties the weather to a layer that moves by itself.
- **Order:** `Pixel Sky > Order` is above the game and below the texts. The default is 890, below the glow of Pixel Light.

### Scenes from the side

Turn on `Stops Rain` on the walls, floors and figures. Then rain and snow end at their outline and splash there, and snow lies on every upper edge. Such a scene has no ground seen from above, so it has no reflections and footprints.

## In your own shader

If a sprite with your own shader is to move in the wind:

```hlsl
#include "Packages/com.pixelcharacterlab.weather/Runtime/Shaders/PixelWeather.hlsl"

float2 uv = PixelWeatherMoved(i.uv, _MainTex_TexelSize); if (uv.x < 0) discard;      // then read _MainTex at uv
```

## What it cannot do

- It works for one camera at a time.
- At most 32 Weather Faces and 8 lamps count near the screen. If there are more, the smallest faces are left out. A Tilemap is one face.
- Sprites, meshes and Tilemaps can be faces, particles and LineRenderers cannot.
- Pixels are there or not: below half alpha they do not count.
- Unity's 2D lights in URP do not show in the reflections.
- Only one `WeatherGround` keeps moving on the screen, the one that takes up most of it. It holds 131,072 px, for example 800×160.
- The ground is taken as seen from above at the usual 2:1 slant. Heights and reflections do not fit steeper views.

## Differences from Wet Pixels

- Things in the reflection show the finished picture of the scene. Wet Pixels lights them once more by itself.
- You choose the colour of the sky. In Wet Pixels it follows the time of day.
- Reflections break up in dashes of 4 px instead of single dots, the rings of drops are brighter, and snow has 3 steps at its edge and 8 under lamps. `Pixel Sky > Steps` changes the steps.
- Puddles, `origin` and the Tilemap support are new.
- Left out: its editor and painting tools, saving and replaying, and shadows of the sun.

## What was checked

With Unity 6000.3.13f1 on Windows, RTX 5060 Ti, in built games at 640×360:

- **Against the original:** rain, snow, rings, reflections, contact shade, open sky and returned light were computed at 4,096 points by the shader of Wet Pixels in a browser and by this package, with the values above set alike. The largest difference was 0.000001. The growing snow was the same dot for dot at 8 stages.
- **Pipelines:** 960 pictures of the sample were identical in the Built-in pipeline and in URP 2D. In a scene whose camera had HDR switched on, colours differed by 1 of 255 at most. `Sprite-Lit-Default` works too.
- **Graphics APIs:** eight pictures each with Direct3D 11 and 12, OpenGL and Vulkan. With OpenGL and Direct3D 12 at most 3 dots differed. In Vulkan single drops and flakes fall in other places, and the fine noise in the reflections differs a little. For browsers, Android and iOS the shaders compile without errors, but were not run there.
- **Kinds of renderer:** the same floor as a sprite, a mesh and a Tilemap gave the same picture, and so did the whole scene moved together with `origin`.
- **Water:** 33 steps and 11 sweeps through a floor full of puddles changed the amount of water by less than 0.0001 of 100,395.
- **Cost:** the weather adds 0.3 ms to a picture while nothing falls, 0.4 ms in rain or snow, and 1.3 ms with returned light. 0.2 ms of that is on the processor.

Not checked: mobile devices, web builds, other graphics cards, and use with Pixel Perfect Camera or Cinemachine.

## Licence

MIT. The part ported from Wet Pixels is Copyright (c) 2026 Dead Internet Studios, also MIT. If you pass this package on, keep both notices in [LICENSE.md](LICENSE.md).
