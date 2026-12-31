// Sprites/Default with the colours of a PaletteSwap. Without one it looks like Sprites/Default.
Shader "PixelPalette/Sprite"
{
    Properties
    {
        [PerRendererData] _MainTex ("picture", 2D) = "white" {}
        _Color ("colour", Color) = (1, 1, 1, 1)
    }
    SubShader
    {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" "CanUseSpriteAtlas" = "True" }
        Cull Off ZWrite Off Blend One OneMinusSrcAlpha
        Pass
        {
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            #include "Packages/com.pixelcharacterlab.palette/Runtime/Shaders/PixelPalette.hlsl"
            Texture2D<float4> _MainTex; SamplerState sampler_MainTex; float4 _MainTex_TexelSize, _Color;
            struct appdata { float4 vertex : POSITION; float4 color : COLOR; float2 uv : TEXCOORD0; };
            struct v2f { float4 pos : SV_POSITION; float4 color : COLOR; float2 uv : TEXCOORD0; };
            v2f vert(appdata v) { v2f o; o.pos = UnityObjectToClipPos(v.vertex); o.color = v.color * _Color; o.uv = v.uv; return o; }
            float4 frag(v2f i) : SV_Target
            {
                float4 q = _MainTex.Sample(sampler_MainTex, i.uv); q.rgb = PixelPalette(q.rgb, i.uv, _MainTex_TexelSize); q *= i.color; return float4(q.rgb * q.a, q.a);
            }
            ENDHLSL
        }
    }
}
