// A sprite that takes light: a little on the whole figure, more on the dots at its edge that look towards the lamp.
// Atlases need at least one empty dot between the pictures. Without lamps it looks like Sprites/Default.
Shader "PixelLight/Sprite"
{
    Properties
    {
        [PerRendererData] _MainTex ("picture", 2D) = "white" {}
        _Color ("colour", Color) = (1, 1, 1, 1)
        _LightBody ("light on the whole figure", Range(0, 1)) = .1
        _LightRim ("light on its edge", Range(0, 1)) = .5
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
            #include "Packages/com.pixelcharacterlab.light/Runtime/Shaders/PixelLight.hlsl"
            Texture2D<float4> _MainTex; SamplerState sampler_MainTex; float4 _MainTex_TexelSize, _Color; float _LightBody, _LightRim;
            struct appdata { float4 vertex : POSITION; float4 color : COLOR; float2 uv : TEXCOORD0; };
            struct v2f { float4 pos : SV_POSITION; float4 color : COLOR; float2 uv : TEXCOORD0; float2 world : TEXCOORD1; };
            v2f vert(appdata v) { v2f o; o.pos = UnityObjectToClipPos(v.vertex); o.color = v.color * _Color; o.uv = v.uv; o.world = mul(unity_ObjectToWorld, v.vertex).xy; return o; }
            float4 frag(v2f i) : SV_Target
            {
                float4 q = _MainTex.Sample(sampler_MainTex, i.uv) * i.color;
                q.rgb += PixelLightFigure(PixelLightDot(i.world), _MainTex, (int2)floor(i.uv * _MainTex_TexelSize.zw), ddx(i.uv.x) * ddx(i.world.x) < 0 ? -1 : 1, ddy(i.uv.y) * ddy(i.world.y) < 0 ? -1 : 1, q.rgb, _LightBody, _LightRim);
                return float4(q.rgb * q.a, q.a);
            }
            ENDHLSL
        }
    }
}
