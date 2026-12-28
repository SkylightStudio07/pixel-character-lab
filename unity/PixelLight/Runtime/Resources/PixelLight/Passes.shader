// The small textures behind PixelLights: walls, shadows, glow. Not for materials.
Shader "Hidden/PixelLight/Passes"
{
    HLSLINCLUDE
    #pragma target 3.5
    #include "UnityCG.cginc"
    #include "Packages/com.pixelcharacterlab.light/Runtime/Shaders/PixelLight.hlsl"
    float4 _Origin, _Right, _Up, _Cut, _Channel, _Tint, _PixelLightWay; float _Strength, _Low; Texture2D<float4> _Picture; Texture2D _PixelLightSource; SamplerState sampler_LinearClamp;
    float2 dot1() { float w, h; _PixelLightSource.GetDimensions(w, h); return 1 / float2(w, h); }
    struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float2 px : TEXCOORD1; };
    v2f box(uint id : SV_VertexID)                     // six corners: left bottom, left top, right top, left bottom, right top, right bottom
    {
        v2f o; o.uv = float2(id == 2 || id > 3, id == 1 || id == 2 || id == 4); o.px = _Origin.xy + _Right.xy * o.uv.x + _Up.xy * o.uv.y; o.pos = PixelLightClip(o.px); return o;
    }
    v2f full(uint id : SV_VertexID)                    // uv: 0,0 is the first dot of the first row
    {
        v2f o; o.uv = float2(id == 1 ? 2 : 0, id == 2 ? 2 : 0); o.px = 0; float2 c = o.uv * 2 - 1;
        #if UNITY_UV_STARTS_AT_TOP
        c.y = -c.y;
        #endif
        o.pos = float4(c, .5, 1); return o;
    }
    ENDHLSL
    SubShader
    {
        Cull Off ZWrite Off ZTest Always

        Pass    // 0: a picture that stops light
        {
            HLSLPROGRAM
            #pragma vertex box
            #pragma fragment frag
            float4 frag(v2f i) : SV_Target { uint w, h; _Picture.GetDimensions(w, h); if (dot(_Picture.Load(int3((int2)floor(i.uv * float2(w, h)), 0)), _Channel) < .5) discard; return 1; }
            ENDHLSL
        }
        Pass    // 1: a box that stops light
        {
            HLSLPROGRAM
            #pragma vertex box
            #pragma fragment frag
            float4 frag(v2f i) : SV_Target { return 1; }
            ENDHLSL
        }
        Pass    // 2: from every light in 1024 directions, pixel by pixel, to the first wall
        {
            HLSLPROGRAM
            #pragma vertex full
            #pragma fragment frag
            float4 frag(v2f i) : SV_Target
            {
                int light = (int)floor(i.uv.y * 16); float a = (floor(i.uv.x * 1024) + .5) / 1024 * 6.2831853, t = 0, way = 1023; if (light >= (int)_PixelLightCount) return 1;
                float2 from = _PixelLightAt[light].xy, dir = float2(cos(a), sin(a)), one = 1 / max(abs(dir), 1e-5), c = floor(from), s = float2(dir.x < 0 ? -1 : 1, dir.y < 0 ? -1 : 1);
                float2 next = float2(dir.x < 0 ? from.x - c.x : c.x + 1 - from.x, dir.y < 0 ? from.y - c.y : c.y + 1 - from.y) * one; bool inside = true;       // a lamp may stick up to 8 px into a wall
                [loop] for (int k = 0; k < 1500 && t < _PixelLightAt[light].z; k++)
                {
                    bool wall = PixelLightWall(c + .5); if (!wall) inside = false; else if (!inside) { way = t; break; } else if (t > 8) { way = 0; break; }
                    if (next.x < next.y) { t = next.x; next.x += one.x; c.x += s.x; } else { t = next.y; next.y += one.y; c.y += s.y; }
                }
                float v = floor(min(way, 1023) * 64); return float4(floor(v / 256) / 255, (v - floor(v / 256) * 256) / 255, 0, 1);
            }
            ENDHLSL
        }
        Pass    // 3: what shines, 4 x 4 px to one
        {
            HLSLPROGRAM
            #pragma vertex full
            #pragma fragment frag
            float4 frag(v2f i) : SV_Target { float2 one = dot1(); float4 s = 0; for (int k = 0; k < 4; k++) s += _PixelLightSource.SampleLevel(sampler_LinearClamp, i.uv + (float2(k & 1, k >> 1) * 2 - 1) * one, 0); return s / 4; }
            ENDHLSL
        }
        Pass    // 4: blur along one axis
        {
            HLSLPROGRAM
            #pragma vertex full
            #pragma fragment frag
            float4 frag(v2f i) : SV_Target
            {
                float2 d = _PixelLightWay.xy * dot1(); static const float w[4] = { 3, 3, 2, 1 }; float4 s = _PixelLightSource.SampleLevel(sampler_LinearClamp, i.uv, 0) * 3;
                for (int k = 1; k < 4; k++) s += w[k] * (_PixelLightSource.SampleLevel(sampler_LinearClamp, i.uv + d * k, 0) + _PixelLightSource.SampleLevel(sampler_LinearClamp, i.uv - d * k, 0)); return s / 15;
            }
            ENDHLSL
        }
        Pass    // 5: a sprite in the glow
        {
            Blend One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma vertex box
            #pragma fragment frag
            float4 frag(v2f i) : SV_Target { if (i.px.y < _Low) discard; float4 q = _Picture.Load(int3((int2)floor(_Cut.xy + clamp(i.uv, 0, .9999) * _Cut.zw), 0)); float a = q.a * _Tint.a; return float4(q.rgb * _Tint.rgb * a, a); }
            ENDHLSL
        }
        Pass    // 6: a mesh with colours in its vertices
        {
            Blend One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            struct v2c { float4 pos : SV_POSITION; float4 colour : COLOR; float y : TEXCOORD0; };
            v2c vert(float4 vertex : POSITION, float4 colour : COLOR) { v2c o; float2 p = mul(unity_ObjectToWorld, float4(vertex.xyz, 1)).xy * _PixelLightPpu; o.pos = PixelLightClip(p); o.colour = colour; o.y = p.y; return o; }
            float4 frag(v2c i) : SV_Target { if (i.y < _Low) discard; return float4(i.colour.rgb * i.colour.a * _Strength, i.colour.a); }
            ENDHLSL
        }
    }
}
