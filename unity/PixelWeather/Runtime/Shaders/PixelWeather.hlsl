// Moves the dots of a sprite in the wind. For your own sprite shader:   #include "Packages/com.pixelcharacterlab.weather/Runtime/Shaders/PixelWeather.hlsl"
//   float2 uv = PixelWeatherMoved(i.uv, _MainTex_TexelSize);  if (uv.x < 0) discard;      then read _MainTex at uv
// WeatherSway and WeatherCoat set the values; without them the uv stays as it is. Needs a sprite with Mesh Type Full Rect and empty dots around it.
#ifndef PIXEL_WEATHER_INCLUDED
#define PIXEL_WEATHER_INCLUDED

float4 _WeatherCell;               // the sprite in its texture: left, bottom, width, height. Width 0: nothing moves
float4 _WeatherTilt;               // tangent of half the angle, sine, the point it hangs on (px from the left bottom corner)
float _WeatherFlip;                // -1: the sprite is mirrored
Texture2D<float> _WeatherRows;     // so many px a row goes to the right, from the bottom
float _WeatherCloth;               // 1: the rows count

float _WeatherCoat;                // painted snow: 1 + how far it has grown (0 to 255). 0: not painted snow
Texture2D<float4> _WeatherTiming;  // when the snow reaches a dot, painted dots above and below it

float PixelWeatherWhole(float v) { return floor(v + .5); }

int PixelWeatherReach(int2 p, int way, int most)
{
    int n = 0; [loop] for (int i = 1; i <= 10; i++) { if (i > most || (int)(_WeatherTiming.Load(int3(p.x, p.y + i * way, 0)).r * 255 + .5) > (int)_WeatherCoat - 1) break; n = i; }
    return n;
}

/// So many rows down is the paint for this dot: the upper and lower 5 rows of the painted snow keep to the edge while it grows. 999: no snow here yet.
int PixelWeatherGrown(int2 p)
{
    int4 at = (int4)(_WeatherTiming.Load(int3(p, 0)) * 255 + .5); if (at.a == 0 || at.r > (int)_WeatherCoat - 1) return 999;
    int u = PixelWeatherReach(p, 1, at.g), v = PixelWeatherReach(p, -1, at.b); uint n = u + v, all_ = at.g + at.b; if (u == at.g && v == at.b || u >= 5 && v >= 5) return 0;
    if (n >= 10) return u < v ? u - at.g : at.b - v; if (n == 0) return (int)(all_ / 3) - at.g; if (n == 1) return (int)(u == 0 ? all_ / 4 : 3 * all_ / 4) - at.g; return (int)((all_ * (uint)u + n / 2) / n) - at.g;
}

float2 PixelWeatherMoved(float2 uv, float4 texel)
{
    if (_WeatherCell.z < 1) return uv;
    float2 p = floor(uv * texel.zw) - _WeatherCell.xy;
    if (_WeatherCloth > .5) p.x -= _WeatherFlip * _WeatherRows.Load(int3(0, clamp((int)p.y, 0, (int)_WeatherCell.w - 1), 0));
    if (_WeatherTilt.y != 0)       // three shears of whole px: no dot is lost or doubled
    {
        float t = _WeatherFlip * _WeatherTilt.x, s = _WeatherFlip * _WeatherTilt.y;
        p.x += PixelWeatherWhole(t * (p.y - _WeatherTilt.w)); p.y -= PixelWeatherWhole(s * (p.x - _WeatherTilt.z)); p.x += PixelWeatherWhole(t * (p.y - _WeatherTilt.w));
    }
    if (any(p < 0) || any(p >= _WeatherCell.zw)) return -1; if (_WeatherCoat > .5) { int down = PixelWeatherGrown((int2)p); if (down == 999) return -1; p.y -= down; }
    return (p + _WeatherCell.xy + .5) * texel.xy;
}
#endif
