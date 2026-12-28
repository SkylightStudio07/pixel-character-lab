// The glow, laid over the picture. PixelLights makes the material itself.
Shader "Hidden/PixelLight/Glow"
{
    SubShader
    {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Cull Off ZWrite Off ZTest Always Blend One One
        Pass
        {
            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            Texture2D _Shine; SamplerState sampler_LinearClamp; float4 _ShineArea; float _Strength, _Rings, _PixelLightPpu;
            struct v2f { float4 pos : SV_POSITION; float2 px : TEXCOORD0; };
            v2f vert(float4 v : POSITION) { v2f o; o.px = _ShineArea.xy + v.xy * _ShineArea.zw; o.pos = mul(UNITY_MATRIX_VP, float4(o.px / _PixelLightPpu, v.z, 1)); return o; }
            float4 frag(v2f i) : SV_Target
            {
                float3 g = _Shine.SampleLevel(sampler_LinearClamp, (floor(i.px + .001) + .5 - _ShineArea.xy) / _ShineArea.zw, 0).rgb * _Strength;
                if (_Rings > 0)      // flat rings of one hue: every dot takes the middle of its ring; the rings of the faint outer part are narrower in strength, so they come out about equally wide
                {
                    float m = max(g.r, max(g.g, g.b)), ring = floor(sqrt(saturate(m)) * _Rings), k = min((ring + .5) / _Rings, 1); g *= ring < 1 ? 0 : k * k / m;
                }
                return float4(g, 0);
            }
            ENDHLSL
        }
    }
}
