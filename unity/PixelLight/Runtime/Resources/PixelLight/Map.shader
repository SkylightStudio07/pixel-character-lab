// A map from the four pictures of the lab: finished colours, colours in white light, the way the surfaces look, and what stops light.
// PixelMap.cs makes the material; the pictures have one dot for each game pixel.
Shader "PixelLight/Map"
{
    Properties
    {
        [NoScaleOffset] _Lit ("lit: finished colours, with the lamps that never move", 2D) = "black" {}
        [NoScaleOffset] _Paint ("paint: colours in white light, a: shines by itself", 2D) = "black" {}
        [NoScaleOffset] _Form ("form: rg which way it looks, b takes light, a wet", 2D) = "gray" {}
        [NoScaleOffset] _Haze ("haze: r lit air, b stops light", 2D) = "black" {}
        _Gain ("brightness of the finished colours", Range(0, 1.5)) = 1
        _Air ("colour of lit air", Color) = (1, .66, .34, 1)
    }
    SubShader
    {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Cull Off ZWrite Off
        HLSLINCLUDE
        #pragma target 3.5
        #include "UnityCG.cginc"
        #include "Packages/com.pixelcharacterlab.light/Runtime/Shaders/PixelLight.hlsl"
        Texture2D<float4> _Lit, _Paint, _Form, _Haze; float _Gain, _Strength; float4 _Air, _Lit_TexelSize;
        struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float2 world : TEXCOORD1; };
        int3 dots(float2 uv) { return int3((int2)floor(uv * _Lit_TexelSize.zw), 0); }      // not GetDimensions: OpenGL gives a wrong size
        ENDHLSL
        Pass
        {
            Blend One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            v2f vert(appdata_base v) { v2f o; o.pos = UnityObjectToClipPos(v.vertex); o.uv = v.texcoord.xy; o.world = mul(unity_ObjectToWorld, v.vertex).xy; return o; }
            float4 frag(v2f i) : SV_Target
            {
                int3 q = dots(i.uv); float4 T = _Lit.Load(q), M = _Paint.Load(q), F = _Form.Load(q); float3 L = PixelLight(PixelLightDot(i.world), PixelLightForm(F.rg), F.b);
                return float4(lerp(T.rgb * _Gain + (M.rgb + F.a * .08) * L * T.a, T.rgb, M.a) + _Haze.Load(q).r * .255 * _Air.rgb * _Gain, T.a);
            }
            ENDHLSL
        }
        Pass    // for the glow only
        {
            Name "PixelGlow" Tags { "LightMode" = "PixelGlow" }
            Blend One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            v2f vert(appdata_base v) { v2f o; o.world = mul(unity_ObjectToWorld, v.vertex).xy; o.pos = PixelLightClip(o.world * _PixelLightPpu); o.uv = v.texcoord.xy; return o; }
            float4 frag(v2f i) : SV_Target { int3 q = dots(i.uv); float4 T = _Lit.Load(q); return float4(T.rgb * _Paint.Load(q).a * .8 * _Strength + _Haze.Load(q).r * .15 * _Air.rgb * _Gain * _Strength, T.a); }
            ENDHLSL
        }
    }
}
