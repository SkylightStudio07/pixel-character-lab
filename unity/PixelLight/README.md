# Pixel Light

[한국어](README.ko.md)

![A guard walks through a dark store with a lantern, opens the shutter to a lit workshop, runs back and cuts](Documentation~/room.webp)

A Unity package that puts moving light on pixel art maps. It does three things:

- **Light in steps:** the light of a lantern, a gun or a slash falls on each surface according to the way it faces, and its brightness is cut into 8 steps.
- **Shadows:** walls, floors and closed doors stop the light. The face of a wall or floor is lit only 10 px deep.
- **Glow:** only things that shine by themselves glow. White clothes and bright walls do not. The glow is cut into flat rings instead of fading smoothly.

The picture is the same in the Built-in pipeline and in URP 2D. You do not need a Renderer Feature or any change to the renderer settings. Unity's own 2D lights are separate: neither affects the other.

## Install

1. Copy this folder to `Packages/com.pixelcharacterlab.light` in your project. **Do not rename it or put it into `Assets`:** the shaders are read from this path. Instead of copying, you can give `https://github.com/SkylightStudio07/pixel-character-lab.git?path=/unity/PixelLight` to Install package from git URL in the Package Manager.
2. Set Project Settings > Player > **Color Space to Gamma**.
3. Import the map pictures with Point filtering, no compression, no mip maps, and sRGB left on.

The camera must be orthographic and not rotated. All radii and sizes are in game pixels, positions in Unity units.

## Try the sample

In the Package Manager, select Pixel Light, open the **Samples** tab and import **Room**. Open `Room.unity` and press Play. The picture above is this scene.

It has a room of four pictures, a lamp, a stove, a lantern that is carried, a shutter that stops the light, and a slash that lights the walls. `RoomShow.cs` shows how all of them are driven. For whole pixels, set the Game view to 640×360 or a multiple of it.

## Use

```csharp
using PixelLight; using UnityEngine;

public class LightExample : MonoBehaviour
{
    public Camera cam; public Texture2D lit, paint, form, haze; public Transform hand; public SpriteRenderer body, slash;

    void Start()
    {
        PixelLights.For(cam);                                                       // one in a scene; second argument: Pixels Per Unit, if it is not 16

        var map = new GameObject("map").AddComponent<PixelMap>();                   // its position is the top left corner
        map.lit = lit; map.paint = paint; map.form = form; map.haze = haze; map.Build();

        var lamp = hand.gameObject.AddComponent<PixelLamp>(); lamp.radius = 230; lamp.strength = 1.3f;    // a lantern in the hand

        body.gameObject.AddComponent<PixelGlow>().strength = 0;                     // does not glow, and covers the glow behind it
        slash.gameObject.AddComponent<PixelGlow>().strength = .85f;                 // glows
    }

    void Update() { if (slash.enabled) PixelLights.Flash(slash.transform.position, 150, 1.1f, Color.white); }    // a light for this picture only
}
```

You can also add the components in the Inspector (Add Component > Pixel Light).

| Component | What it does |
|---|---|
| `PixelLights` | One in a scene. Steps of the light, shadows, and the strength, rings and order of the glow. Give it an object of its own |
| `PixelLamp` | A light that stands or is carried |
| `PixelMap` | Draws a piece of map from the four pictures below, and registers its walls and its glow |
| `PixelBlock` | Stops light. Without a picture it is a box. Put it on a **door**, and set `enabled = false` when the door opens |
| `PixelGlow` | Takes part in the glow. With strength 0 it does not shine and only covers what is behind it |

- **Too many lights:** if more than 16 touch the screen, the smallest are left out.
- **Call `Flash` in `Update` or `LateUpdate`**, once for every picture. From `FixedUpdate` it flickers or counts twice.
- **Rings of the glow:** `PixelLights.glowSteps`. The default is 8; 0 makes the glow smooth.
- **Order of the glow:** put `PixelLights.glowOrder` above the game and below the texts. The default is 900.
- **Opaque things in front** need a `PixelGlow` with strength 0. Without it the glow behind them shows on top of them.
- **If your shader uses the colour of a SpriteRenderer for something else**, turn `PixelGlow.useColour` off.
- **Fixed lamps are already painted into `lit`.** A `PixelLamp` in the same place would light it twice.

## The four pictures of a map

One pixel is one game pixel. All four must have the same size. Leave r of `haze` at 0 if you do not need it.

| Picture | Content |
|---|---|
| `lit` | The finished colour, with the fixed lights painted in. Premultiplied alpha |
| `paint` | rgb: the colour under white light. Alpha 1: it shines by itself |
| `form` | r: faces right, g: faces up (0.5 is towards the camera), b: how much light it takes, alpha: how wet it is |
| `haze` | r: lit air under a lamp, b: 1 stops light |

The sample has a complete set in `Room/Pictures`. The maps of the browser games in this repository do not.

For a map drawn in another way, give its solid shape to a `PixelBlock` and add the light in your shader with the functions below.

## Light on characters

This is off at first. To turn it on, give the character a material with the shader `PixelLight/Sprite`. `_LightBody` is how much the whole body brightens, `_LightRim` how much the 1 px edge towards the light does. The defaults are 0.1 and 0.5. Above 0.3 for the body, the shading of white clothes is lost.

Make the material an asset and assign it, so that the shader is included in a build.

## In your own shader

```hlsl
#include "Packages/com.pixelcharacterlab.light/Runtime/Shaders/PixelLight.hlsl"

float2 p = PixelLightDot(worldPosition.xy);
colour.rgb += paint.rgb * PixelLight(p, PixelLightForm(form.rg), form.b);
```

If you draw a mesh yourself and want it in the glow, add a pass named `PixelGlow` to its shader. The second pass of `Runtime/Resources/PixelLight/Map.shader` is an example. Without that pass the vertex colours are used.

## What it cannot do

- It works for one camera at a time.
- Particles, Tilemaps and LineRenderers cannot glow, only sprites and meshes.
- Sprites packed Tight in a Sprite Atlas are left out of the glow.
- The glow is worked out on cells of 4 px. While a shining thing moves, the edges of its rings can change a little. They do not when only the camera moves.
- There is no light bounced off walls (indirect light).
- A light more than 8 px inside a wall looks switched off.

## What was checked

With Unity 6000.3.13f1 on Windows, Direct3D 11, RTX 5060 Ti:

- **Pipelines:** 373 test pictures were identical in the Built-in pipeline and in URP 2D.
- **Shadows:** compared with a separate ray for every pixel, at six places of a lantern, 30,000 to 50,000 pixels each. At most 21 were wrong, all right beside the edge of a shadow. No light reached deeper than 11 px into a wall.
- **Rings of the glow:** in 2,500 pictures of a walk through a map, less than 0.001 % of the pixels in a picture jumped visibly (by more than 4 of 255) because of the rings, and 0.24 % in the worst one.
- **Builds:** a small Windows game in both pipelines showed the same picture as the editor. Switching `PixelLights` off and on, and a `Flash` that is gone one picture later, were checked too.
- **Sample:** built as a Windows game in both pipelines. 400 pictures in a row were identical.
- **Graphics APIs:** 54 pictures of the sample, compared with Direct3D 11. OpenGL differs by at most 131 pixels a picture, Vulkan by about 1 px along the edges of the light steps. Up to 1.2.0 the map was black on OpenGL; 1.2.1 fixes that.
- **Cost:** at 640×360, 16 lights with shadows and glow add 0.1 to 0.2 ms to a picture.

Not checked: mobile, web builds, other graphics cards, the Play button of the editor, and use with Pixel Perfect Camera or Cinemachine.
