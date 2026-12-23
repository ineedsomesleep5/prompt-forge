// Camera-facing strips for LightningStrike. URP, WebGL 2 and WebGPU. No textures, no compute.
Shader "Forge/Bolt"
{
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "Queue"="Transparent+50" "RenderType"="Transparent" "IgnoreProjector"="True" }
        Pass
        {
            Name "Bolt"
            Tags { "LightMode"="UniversalForward" }
            // Max, not Add: overlapping joints don't turn into bright beads.
            Blend One One
            BlendOp Max
            ZWrite Off
            Cull Off
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment Frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                float4 _BoltColor;
                float4 _BoltState;   // channel, branches, how far down it has reached
            CBUFFER_END

            struct Input { float3 self : POSITION; float4 corner : TEXCOORD0; float3 other : TEXCOORD1; };
            struct Varying { float4 position : SV_POSITION; float4 data : TEXCOORD0; };

            #define HALO 7.0

            Varying Vert(Input v)
            {
                Varying o;
                float3 here = TransformObjectToWorld(v.self);
                float3 there = TransformObjectToWorld(v.other);
                float forward = v.corner.y < 0 ? -1.0 : 1.0;
                float3 along = normalize((there - here) * forward);
                float3 toEye = GetWorldSpaceViewDir(here);
                float3 across = cross(along, toEye);
                across /= max(length(across), 1e-5);
                // Never thinner than about a pixel. Dim it by the same share, or far bolts look too heavy.
                float depth = max(-TransformWorldToView(here).z, 0.01);
                float pixel = depth * 2.0 / (UNITY_MATRIX_P._m11 * _ScreenParams.y);
                pixel = abs(pixel);
                float radius = abs(v.corner.y);
                float wide = max(radius, pixel * 0.7);
                here += across * (v.corner.x * wide * HALO) - along * (forward * wide * 0.5);
                o.position = TransformWorldToHClip(here);
                float level = v.corner.z > 0 ? _BoltState.x : _BoltState.y;
                o.data = float4(v.corner.x * HALO, level * abs(v.corner.z) * lerp(0.35, 1.0, saturate(radius / wide)), v.corner.w, 0);
                return o;
            }

            half4 Frag(Varying i) : SV_Target
            {
                clip(_BoltState.z - i.data.z);
                float d = abs(i.data.x);
                float core = exp(-d * d * 1.6);
                float edge = saturate(1.0 - d / HALO);
                float halo = 0.055 * edge * edge;
                float3 hot = lerp(_BoltColor.rgb, max(_BoltColor.r, max(_BoltColor.g, _BoltColor.b)).xxx, 0.6);
                return half4((hot * core + _BoltColor.rgb * halo) * i.data.y, 1);
            }
            ENDHLSL
        }
    }
}
