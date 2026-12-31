// Shows a colour of the picture as another one, by a table. For your own sprite shader:   #include "Packages/com.pixelcharacterlab.palette/Runtime/Shaders/PixelPalette.hlsl"
//   q.rgb = PixelPalette(q.rgb, i.uv, _MainTex_TexelSize);      right after reading the picture, before tint, light or alpha touch it
// PaletteSwap sets the values; without it the colours stay as they are.
// Ported from Wet Pixels (palette.gdshader): Copyright (c) 2026 Dead Internet Studios, MIT License, see LICENSE.md.
#ifndef PIXEL_PALETTE_INCLUDED
#define PIXEL_PALETTE_INCLUDED

Texture2D<float4> _PaletteKeys;      // the table, its columns sorted by the first row
Texture2D<float4> _PaletteArrival;   // grey: how late the change reaches a dot
float4 _PaletteRows;                 // the row it comes from, the row it goes to, how far the change has come, how long one dot takes. Last 0: no table
float _PaletteColours;               // how many columns the table has. Not asked of the texture: OpenGL gives a wrong answer
float4 _PaletteCell;                 // where the figure begins in its texture and how large it is, px
float4 _PaletteWay;                  // xy: where the change goes to, z: added to it. w 1: by _PaletteArrival

int3 PixelPaletteBytes(float3 c)
{
#ifndef UNITY_COLORSPACE_GAMMA
    c = max(c, 0); c = c <= .0031308 ? c * 12.92 : 1.055 * pow(c, 1 / 2.4) - .055;
#endif
    return (int3)floor(saturate(c) * 255 + .5);
}

float3 PixelPaletteColour(int3 bytes)
{
    float3 c = bytes / 255.;
#ifndef UNITY_COLORSPACE_GAMMA
    c = c <= .04045 ? c / 12.92 : pow((c + .055) / 1.055, 2.4);
#endif
    return c;
}

int3 PixelPaletteKey(int x, int row) { return (int3)floor(_PaletteKeys.Load(int3(x, row, 0)).rgb * 255 + .5); }
int PixelPaletteCode(int3 c) { return c.r * 65536 + c.g * 256 + c.b; }

float3 PixelPalette(float3 rgb, float2 uv, float4 texel)
{
    int span = (int)_PaletteRows.w, late = 0; if (span < 1) return rgb; int from = (int)_PaletteRows.x, to = (int)_PaletteRows.y;
    if (_PaletteWay.w > .5 || any(_PaletteWay.xy != 0))
    {
        float2 p = clamp(floor(uv * texel.zw) - _PaletteCell.xy, 0, _PaletteCell.zw - 1);
        late = _PaletteWay.w > .5 ? PixelPaletteBytes(_PaletteArrival.Load(int3(p, 0)).rgb).r : (int)floor(saturate(dot((p + .5) / _PaletteCell.zw, _PaletteWay.xy) + _PaletteWay.z) * 255);
    }
    int there = clamp((int)_PaletteRows.z - late, 0, span); if (there == 0) to = from; if (there == span) from = to; if (from == 0 && to == 0) return rgb;
    int wanted = PixelPaletteCode(PixelPaletteBytes(rgb)); int lo = 0, hi = (int)_PaletteColours - 1;
    [loop] for (int i = 0; i < 12 && lo < hi; i++) { int x = (int)((uint)(lo + hi) / 2); if (PixelPaletteCode(PixelPaletteKey(x, 0)) < wanted) lo = x + 1; else hi = x; }
    if (PixelPaletteCode(PixelPaletteKey(lo, 0)) != wanted) return rgb;      // not in the table
    int w = from == to ? 0 : (int)((uint)(256 * there + (uint)span / 2) / (uint)span); return PixelPaletteColour((int3)((uint3)(PixelPaletteKey(lo, from) * (256 - w) + PixelPaletteKey(lo, to) * w + 128) / 256));
}
#endif
