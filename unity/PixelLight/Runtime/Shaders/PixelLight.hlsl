// Light for your own shader:   #include "Packages/com.pixelcharacterlab.light/Runtime/Shaders/PixelLight.hlsl"
//   float2 p = PixelLightDot(worldPosition.xy);                     the middle of the game pixel, y up
//   colour += paintInWhiteLight * PixelLight(p, normal, takes);     normal: x right, y up, z to the camera; takes: 0 to 1
#ifndef PIXEL_LIGHT_INCLUDED
#define PIXEL_LIGHT_INCLUDED

float _PixelLightCount, _PixelLightSteps, _PixelLightPpu, _PixelLightDepth;
float4 _PixelLightAt[16];              // world px, y up; radius, strength
float4 _PixelLightColour[16];          // w: walls stop it
float4 _PixelLightArea;                // what is being drawn into: left, bottom, width, height in world px
float4 _PixelLightWallsArea;
Texture2D<float4> _PixelLightWalls;    // r: 1 stops light
Texture2D<float4> _PixelLightShadow;   // a row for each light, a column for each direction: the way to the first wall

float2 PixelLightDot(float2 world) { return floor(world * _PixelLightPpu + .001) + .5; }

/// Place in the small textures of this package (row 0 is the bottom on every graphics API).
float4 PixelLightClip(float2 px)
{
    float2 u = (px - _PixelLightArea.xy) / _PixelLightArea.zw * 2 - 1;
    #if UNITY_UV_STARTS_AT_TOP
    u.y = -u.y;
    #endif
    return float4(u, .5, 1);
}

bool PixelLightWall(float2 p)
{
    int2 c = (int2)floor(p - _PixelLightWallsArea.xy); if (c.x < 0 || c.y < 0 || c.x >= (int)_PixelLightWallsArea.z || c.y >= (int)_PixelLightWallsArea.w) return false;
    return _PixelLightWalls.Load(int3(c, 0)).r > .5;
}

float PixelLightWay(int light, int direction) { float2 t = round(_PixelLightShadow.Load(int3(direction & 1023, light, 0)).rg * 255); return (t.x * 256 + t.y) / 64; }

/// 0 in the shadow of a wall, 1 in the light, a few steps between. The face of a wall takes light down to a few px, so floors and walls are seen.
float PixelLightOpen(int light, float2 p)
{
    if (_PixelLightColour[light].w < .5) return 1;
    float2 to = _PixelLightAt[light].xy - p; float k = 1;
    if (PixelLightWall(p))
    {
        float2 s = float2(to.x < 0 ? -1 : 1, to.y < 0 ? -1 : 1); int n = (int)_PixelLightDepth, i = 1;
        [loop] for (; i <= n; i++)
        {
            float2 a = p + float2(0, s.y * i), b = p + float2(s.x * i, 0);
            if (abs(to.y) > i && !PixelLightWall(a)) { p = a; break; }
            if (abs(to.x) > i && !PixelLightWall(b)) { p = b; break; }
        }
        if (i > n) return 0; k = 1 - (i - 1) / (float)n; to = _PixelLightAt[light].xy - p;
    }
    float d = length(to), open = 0; int a0 = (int)floor(atan2(-to.y, -to.x) / 6.2831853 * 1024 + 1024);
    for (int j = -2; j <= 2; j++) open += d <= PixelLightWay(light, a0 + j) + 1 + d * .02 ? .2 : 0;        // neighbouring directions: the edge of a shadow gets softer further away
    return k * open;
}

/// The light of all lamps on one game pixel. The strength goes in steps, the colour of the lamp stays.
float3 PixelLight(float2 p, float3 n, float takes)
{
    float3 sum = 0;
    [loop] for (int i = 0; i < (int)_PixelLightCount; i++)
    {
        float4 l = _PixelLightAt[i]; float2 to = l.xy - p; float d = length(to), far = d / l.z; if (far >= 1) continue;
        float side = dot(n, normalize(float3(to, max(16, d * .55))));                                        // the lamp stands in front of the wall
        float v = pow(1 - far, 1.3) * l.w * max(0, side) * 1.35 * takes; if (v <= 0) continue;
        v *= PixelLightOpen(i, p);
        sum += (_PixelLightSteps > 0 ? floor(v * _PixelLightSteps + .5) / _PixelLightSteps : v) * _PixelLightColour[i].rgb;
    }
    return sum;
}

/// Light on a figure, to be added to its colour. body: how much the whole figure takes, rim: how much the outermost dots on the side of the lamp take.
/// t: its picture, q: the dot in it, right and up: which way to go in the picture to move right and up in the world (1 or -1, turned round if the figure is mirrored)
float3 PixelLightFigure(float2 p, Texture2D<float4> t, int2 q, int right, int up, float3 colour, float body, float rim)
{
    float3 sum = 0; if (body <= 0 && rim <= 0) return 0;
    [loop] for (int i = 0; i < (int)_PixelLightCount; i++)
    {
        float4 l = _PixelLightAt[i]; float2 to = l.xy - p; float d = length(to), far = d / l.z; if (far >= 1) continue;
        float v = min(1, pow(1 - far, 1.3) * l.w) * PixelLightOpen(i, p); if (_PixelLightSteps > 0) v = floor(v * _PixelLightSteps + .5) / _PixelLightSteps; if (v <= 0) continue;
        int2 n = (int2)round(to / max(d, 1)); bool edge = any(n != 0) && t.Load(int3(q + n * int2(right, up), 0)).a < .5;
        sum += v * _PixelLightColour[i].rgb * (colour * body + (edge ? rim * (.25 + .75 * colour) : 0));
    }
    return sum;
}

/// Direction in the picture "form": rg around 127.5, the rest looks at the camera.
float3 PixelLightForm(float2 rg) { float3 n = float3(round(rg * 255 - 127.5) / 127.5, 0); n.z = sqrt(max(.04, 1 - dot(n.xy, n.xy))); return normalize(n); }
#endif
