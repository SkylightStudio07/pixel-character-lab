// The weather, laid over the picture: picture * a + rgb. PixelWeather makes the material itself.
Shader "Hidden/PixelWeather/Overlay"
{
    SubShader
    {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Cull Off ZWrite Off ZTest Always Blend One SrcAlpha, Zero One
        Pass
        {
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            Texture2D<float4> _Weather; float4 _Place; float _Ppu;      // _Place: left bottom corner and size in world px
            struct v2f { float4 pos : SV_POSITION; float2 px : TEXCOORD0; };
            v2f vert(float4 v : POSITION) { v2f o; o.px = v.xy * _Place.zw; o.pos = mul(UNITY_MATRIX_VP, float4((_Place.xy + o.px) / _Ppu, v.z, 1)); return o; }
            float4 frag(v2f i) : SV_Target { return _Weather.Load(int3((int2)floor(i.px + .001), 0)); }
            ENDHLSL
        }
    }
}
