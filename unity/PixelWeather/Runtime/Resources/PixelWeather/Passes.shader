// The pictures behind PixelWeather. Not for materials.
Shader "Hidden/PixelWeather/Passes"
{
    HLSLINCLUDE
    #pragma target 3.5
    #include "UnityCG.cginc"
    #include "Weather.hlsl"
    struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; };
    v2f full(uint id : SV_VertexID)                    // uv: 0,0 is the first dot of the first row, on every graphics API
    {
        v2f o; o.uv = float2(id == 1 ? 2 : 0, id == 2 ? 2 : 0); float2 c = o.uv * 2 - 1;
        #if UNITY_UV_STARTS_AT_TOP
        c.y = -c.y;
        #endif
        o.pos = float4(c, .5, 1); return o;
    }
    ENDHLSL
    SubShader
    {
        Cull Off ZWrite Off ZTest Always

        Pass    // 0: the paint without light, and how it takes the weather
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.pixelcharacterlab.weather/Runtime/Shaders/PixelWeather.hlsl"
            Texture2D<float4> _MainTex, _WeatherPaint, _WeatherMask; SamplerState sampler_PointClamp; float4 _MainTex_TexelSize, _WeatherClothes[4]; float _WeatherUse, _WeatherMasked, _WeatherColours;
            struct appdata { float4 vertex : POSITION; float4 color : COLOR; float2 uv : TEXCOORD0; };
            struct paint { float4 pos : SV_POSITION; float4 color : COLOR; float2 uv : TEXCOORD0; };
            paint vert(appdata v) { paint o; o.pos = UnityObjectToClipPos(v.vertex); o.color = v.color; o.uv = v.uv; return o; }
            void frag(paint i, out float4 colour : SV_Target0, out float4 how : SV_Target1)
            {
                float2 uv = _WeatherUse > 1.5 ? i.uv : PixelWeatherMoved(i.uv, _MainTex_TexelSize); if (uv.x < 0) discard;
                float4 q = _WeatherUse > 1.5 ? _WeatherPaint.SampleLevel(sampler_PointClamp, uv, 0) : _MainTex.SampleLevel(sampler_PointClamp, uv, 0), m = _WeatherMasked > .5 ? _WeatherMask.SampleLevel(sampler_PointClamp, uv, 0) : float4(1, 0, 1, 1);
                [loop] for (int k = 0; k < (int)_WeatherColours; k++) if (all(abs(q.rgb - _WeatherClothes[k].rgb) < 1.5 / 255)) m.g = 1;
                colour = float4(_WeatherUse > .5 && _WeatherUse < 1.5 ? q.rgb * i.color.rgb : q.rgb, 1); how = float4(m.rgb, 1);
            }
            ENDHLSL
        }
        Pass    // 1: for every line of rain the row of the first silhouette it hits
        {
            HLSLPROGRAM
            #pragma vertex full
            #pragma fragment frag
            float4 frag(v2f i) : SV_Target
            {
                float pad = floor(.48 * _Around.w) + 2, x0 = _Around.x - pad + floor(i.pos.x) + .5, wind = _Air.x * .48;
                [loop] for (int y = 0; y < (int)_Around.w; y++)
                {
                    float2 p = float2(x0 + wind * (y + .5), _Around.y + y + .5);
                    [loop] for (int j = 0; j < (int)_Many.x; j++) { if ((int)_Face3[j].z < 2) continue; float2 at = p - float2(_Face0[j].x, _Face0[j].y - _Face0[j].z - _Face1[j].y); if (within(j, at) && covered(j, at)) return y; }
                }
                return 1e6;
            }
            ENDHLSL
        }
        Pass    // 2: patches. Row 0: the light they give off, and how full they are; row 1: their paint
        {
            HLSLPROGRAM
            #pragma vertex full
            #pragma fragment frag
            float4 frag(v2f i) : SV_Target
            {
                int k = (int)i.pos.x; bool paint = i.uv.y > .5; if (k >= (int)_Many.z) return 0; float4 at = _Patches.Load(int3(k, 2, 0)), sum = 0;
                [loop] for (int n = 0; n < 64; n++) { int3 uv = int3((int2)floor(at.xy + (float2(n & 7, n >> 3) + .5) / 8 * at.zw), 0); float4 q = _Lit.Load(uv); if (q.a < .5) continue; sum += float4(sq3(paint ? _Paint.Load(uv).rgb : q.rgb), 1); }
                return sum.a < 1 ? 0 : float4(sum.rgb / sum.a * (paint ? 1 : .84), sum.a / 64);
            }
            ENDHLSL
        }
        Pass    // 3: patches once more: what they get from the others
        {
            HLSLPROGRAM
            #pragma vertex full
            #pragma fragment frag
            float4 frag(v2f i) : SV_Target
            {
                int k = (int)i.pos.x; if (k >= (int)_Many.z) return 0; float4 g = _Patches.Load(int3(k, 0, 0)), a = _Patches.Load(int3(k, 1, 0)), own = _Strip.Load(int3(k, 0, 0)); if (i.uv.y > .5) return own; bool flat_ = a.z == GROUND || a.z == ROOF;
                float3 p = float3(g.x, g.y / C, g.z / S) + (flat_ ? float3(0, 0, -g.w / S) : float3(0, g.w / C, 0)); return float4(own.rgb + indirect((int)a.y, p, flat_ ? UP : FRONT, false) * _Strip.Load(int3(k, 1, 0)).rgb * .84, own.a);
            }
            ENDHLSL
        }
        Pass    // 4: the weather. The picture is multiplied by a, then rgb is added
        {
            HLSLPROGRAM
            #pragma vertex full
            #pragma fragment frag
            float luma(int j, float2 at) { at = clamp(at, .5, _Face1[j].xy - .5); return dot(_Paint.Load(spot(j, at)).rgb, float3(.299, .587, .114)); }
            float full1(int j, float2 at) { return within(j, at) && _Mask.Load(spot(j, at)).g > .5 ? 1 : 0; }
            float4 frag(v2f i) : SV_Target
            {
                float2 p = float2(_Out.x + floor(i.pos.x) + .5, _Out.y + _Out.w - floor(i.uv.y * _Out.w) - .5), at = 0; int id = -1, j;
                [loop] for (j = (int)_Many.x - 1; j >= 0; j--) { at = p - float2(_Face0[j].x, _Face0[j].y - _Face0[j].z - _Face1[j].y); if (within(j, at) && covered(j, at)) { id = j; break; } }
                bool known = id >= 0, flat_ = false; float3 shown = .25, light, q = float3(p.x, (_Air.z - p.y) / C, _Air.z / S), n = FRONT; float veil = 1;
                if (known) { shown = _Lit.Load(spot(id, at)).rgb; q = inSpace(id, at); flat_ = level(id); veil = _Face3[id].w; if (flat_) n = UP; }
                light = shown * shown; float3 before = light;
                if (known)
                {
                    int3 uv = spot(id, at); float4 how = _Mask.Load(uv), f2 = _Face2[id]; float2 noise = p + float2(0, flat_ ? _Face0[id].z : 0) - _Face3[id].xy, bend = 0; float seam = 0;
                    if (flat_ && f2.z > 0)       // the light and dark of the painting taken for high and low
                    {
                        float a = luma(id, at + float2(-1, -1)), b = luma(id, at + float2(0, -1)), c = luma(id, at + float2(1, -1)), d = luma(id, at + float2(-1, 0)), e = luma(id, at + float2(1, 0)), f = luma(id, at + float2(-1, 1)), g = luma(id, at + float2(0, 1)), h = luma(id, at + 1);
                        bend = clamp(f2.z * .73 * float2(a + 2 * d + f - c - 2 * e - h, a + 2 * b + c - f - 2 * g - h), -.7, .7); seam = min(.5, abs(bend.x) * .5); bend *= smoothstep(.04, .16, length(bend)); n = normalize(float3(bend.x, sqrt(max(.03, 1 - dot(bend, bend))), bend.y));
                    }
                    float3 loose = q + float3(9 * mound(noise * float2(.13, .09)) - 4.5, 0, (7 * mound(noise * float2(.09, .2) + 9) - 3.5) / S); float open = flat_ ? exposed(id, loose, 0) : 1, amount = _Now.w * f2.w * how.b, snow = open > 0 ? deposit(id, at, noise, seam, amount) : 0, pool = how.r * f2.x * _Now.z * open; if (flat_) pool *= puddle(noise, _Now.z, f2.y);
                    if (snow > 0 && !flat_ && (_More.y > .5 ? p.y > ceiling(p.x - _Air.x * .48 * (p.y - _Around.y), _Around.y, _Air.x * .48) + 3.5 : exposed(id, q, 0) < .5)) snow = 0;
                    float4 track = 0; float2 slope = 0;
                    if (id == (int)_More.z && open > 0)
                    {
                        track = tracks(q, pool * (1 - _Now.w), snow, slope); n = normalize(n + float3(slope.x, 0, slope.y));
                        snow = saturate(snow * (1 - .86 * track.z) + .28 * track.w * _Now.w); pool = saturate(pool + track.x * _Now.z * (1 - _Now.w) * how.r);
                    }
                    bool cloth = _Face4[id].w > .5 && how.g > .5; float film = cloth ? 0 : pool * (1 - snow), shade = openSky(id, q), dry = 1 - film * (flat_ ? .36 : .11); float3 ring = 0, mirror = 0, shine = 0, paint = sq3(_Paint.Load(uv).rgb);
                    float3 energy = _Sky.rgb * (.85 + .22 * n.y) * shade; light *= shade;
                    if (snow > .001 || film > .001 || cloth) energy += lampLight(id, q, n);
                    if (cloth)
                    {
                        float l = full1(id, at + float2(-1, 0)), r = full1(id, at + float2(1, 0)), u = full1(id, at + float2(0, -1)), b = full1(id, at + float2(0, 1)), crest = 1 - u, rise = saturate((b - u) * .7);
                        float outside = saturate(.62 * (1 - at.y / _Face1[id].y) + .3 * crest + .36 * rise), depth = lerp(_Face4[id].y, _Face4[id].x, outside), ridge = min(1, .07 + .1 * abs(l - r) + .32 * crest + .82 * rise) * (.3 * depth + .7 * _Face4[id].z);
                        light *= 1 - depth * LOSS; shine = energy * ridge * (.12 + .3 * crest);
                    }
                    if (flat_ && film > .001) { ring = ripples(q, film); ring.xy += .19 * slope * film; mirror = wetMirror(id, q, n, film, ring.xy); }
                    if (_How.x > 0) light += paint * indirect(id, q, n, _Face0[id].w == STANDING) * _How.x;
                    light = lerp(light, SNOW * energy, snow) * dry + shine + mirror;
                    if (flat_)
                    {
                        light += energy * film * (.012 + track.y * .46); light *= 1 + _Now.w * (track.w * .2 - track.z * .22); light += ring.z * (energy + float3(.1, .14, .2) * _Sky.rgb);
                        if (_How.y > 0) light *= lerp(1, contact(id, q), _How.y);
                    }
                }
                float row = q.z * S, haze = _Air.y * veil * (_More.y > .5 ? 1 : 1 - .86 * saturate((row - _Air.z) / max(10, (_Air.w - _Air.z) * .6)));
                light = lerp(light, _Sky.rgb * float3(.38, .54, .78), haze * .52) + storm(p, row) + splash(p) * _Sky.rgb * float3(.5, .62, .75);
                [loop] for (j = 0; j < (int)_More.x; j++) if (_Drops[j].z >= row && floor(p.x) == _Drops[j].x && floor(p.y) <= _Drops[j].y && floor(p.y) > _Drops[j].y - 2) light += (_Sky.rgb + lampLight(-1, q, FRONT)) * float3(.5, .62, .75);
                float peak = max(light.r, max(light.g, light.b)), was = max(before.r, max(before.g, before.b)); if (peak > .76 && peak > was) light *= max(was, .76 + .24 * (1 - exp(-4.16 * (peak - .76)))) / peak;
                float3 want = sqrt(max(0, light)), part = want / max(shown, 1. / 512); float keep = saturate(min(part.r, min(part.g, part.b))); if (all(abs(want - shown) < .0005)) return float4(0, 0, 0, 1);
                keep = floor(keep * 255) / 255; return float4(want - shown * keep, keep);
            }
            ENDHLSL
        }
    }
}
