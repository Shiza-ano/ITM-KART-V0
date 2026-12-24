// 24/12: FOLHAS — recortadas, com vento e com a luz a passar por elas (quando o sol está por trás ficam claras, como as verdadeiras).
Shader "ITM/Folha"
{
    Properties
    {
        _BaseMap ("Folhas (alfa = recorte)", 2D) = "white" {}
        _BaseColor ("Cor", Color) = (1, 1, 1, 1)
        _Cutoff ("Recorte", Range(0, 1)) = 0.45
        _Vento ("Vento (m)", Range(0, 0.5)) = 0.09
        _Passa ("Luz que atravessa", Range(0, 2)) = 0.8
        _Smoothness ("Liso", Range(0, 1)) = 0.18
        _Cull ("Cull", Float) = 0
        _AlphaClip ("Recortar", Float) = 1
    }
    SubShader
    {
        Tags { "RenderType" = "TransparentCutout" "RenderPipeline" = "UniversalPipeline" "Queue" = "AlphaTest" }
        Cull Off
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST; float4 _BaseColor; float _Cutoff; float _Vento; float _Passa; float _Smoothness;
        CBUFFER_END
        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
        float3 Vento(float3 w)
        {
            float t = _Time.y; float g = sin(t * 0.7 + w.x * 0.06 + w.z * 0.05) * 0.5 + 0.5;   // rajadas largas
            return w + float3(sin(t * 1.9 + w.x * 0.8 + w.y * 0.5), sin(t * 2.7 + w.z * 1.3) * 0.35, cos(t * 1.6 + w.z * 0.9 + w.y * 0.4)) * _Vento * (0.35 + 0.65 * g);
        }
        ENDHLSL
        Pass
        {
            Name "Forward"
            Tags { "LightMode" = "UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #pragma multi_compile _ _ADDITIONAL_LIGHTS _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile _ FOG_LINEAR
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            struct A { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; };
            struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; float2 uv : TEXCOORD2; float fog : TEXCOORD3; };
            V vert(A i) { V o; o.ws = Vento(TransformObjectToWorld(i.p.xyz)); o.cs = TransformWorldToHClip(o.ws); o.n = TransformObjectToWorldNormal(i.n); o.uv = TRANSFORM_TEX(i.uv, _BaseMap); o.fog = ComputeFogFactor(o.cs.z); return o; }
            half4 frag(V i, bool frente : SV_IsFrontFace) : SV_Target
            {
                half4 t = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv); clip(t.a - _Cutoff);
                float3 n = normalize(i.n) * (frente ? 1 : -1); n = normalize(n + float3(0, 0.55, 0));   // a copa apanha a luz como um volume
                half var = frac(sin(dot(floor(i.ws * 0.55), float3(12.9, 78.2, 37.7))) * 43758.5); half3 cor = t.rgb * _BaseColor.rgb * (0.86 + 0.26 * var);
                InputData d = (InputData)0;
                d.positionWS = i.ws; d.normalWS = n; d.viewDirectionWS = GetWorldSpaceNormalizeViewDir(i.ws);
                d.shadowCoord = TransformWorldToShadowCoord(i.ws); d.fogCoord = i.fog; d.bakedGI = SampleSH(n); d.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); d.shadowMask = half4(1, 1, 1, 1);
                SurfaceData s = (SurfaceData)0; s.albedo = cor; s.smoothness = _Smoothness; s.occlusion = 1; s.alpha = 1;
                half4 r = UniversalFragmentPBR(d, s); Light sol = GetMainLight(d.shadowCoord);
                float tr = pow(saturate(dot(-d.viewDirectionWS, sol.direction)), 3) + 0.25 * saturate(-dot(n, sol.direction));
                r.rgb += cor * half3(1.05, 1.15, 0.45) * sol.color * tr * _Passa * (0.35 + 0.65 * sol.shadowAttenuation);
                r.rgb = MixFog(r.rgb, i.fog); return half4(r.rgb, 1);
            }
            ENDHLSL
        }
        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode" = "ShadowCaster" }
            ZWrite On ZTest LEqual ColorMask 0
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            float3 _LightDirection; float3 _LightPosition;
            struct A { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; }; struct V { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; };
            V vert(A i)
            {
                float3 w = Vento(TransformObjectToWorld(i.p.xyz)); float3 n = TransformObjectToWorldNormal(i.n);
            #if _CASTING_PUNCTUAL_LIGHT_SHADOW
                float3 l = normalize(_LightPosition - w);
            #else
                float3 l = _LightDirection;
            #endif
                float4 c = TransformWorldToHClip(ApplyShadowBias(w, n, l));
            #if UNITY_REVERSED_Z
                c.z = min(c.z, UNITY_NEAR_CLIP_VALUE);
            #else
                c.z = max(c.z, UNITY_NEAR_CLIP_VALUE);
            #endif
                V o; o.cs = c; o.uv = TRANSFORM_TEX(i.uv, _BaseMap); return o;
            }
            half4 frag(V i) : SV_Target { clip(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).a - _Cutoff); return 0; }
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode" = "DepthOnly" }
            ZWrite On ColorMask R
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            struct A { float4 p : POSITION; float2 uv : TEXCOORD0; }; struct V { float4 cs : SV_POSITION; float2 uv : TEXCOORD0; };
            V vert(A i) { V o; o.cs = TransformWorldToHClip(Vento(TransformObjectToWorld(i.p.xyz))); o.uv = TRANSFORM_TEX(i.uv, _BaseMap); return o; }
            half frag(V i) : SV_Target { clip(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).a - _Cutoff); return i.cs.z; }
            ENDHLSL
        }
        Pass
        {
            Name "DepthNormals"
            Tags { "LightMode" = "DepthNormals" }
            ZWrite On
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            struct A { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; };
            struct V { float4 cs : SV_POSITION; float3 n : TEXCOORD0; float2 uv : TEXCOORD1; };
            V vert(A i) { V o; o.cs = TransformWorldToHClip(Vento(TransformObjectToWorld(i.p.xyz))); o.n = TransformObjectToWorldNormal(i.n); o.uv = TRANSFORM_TEX(i.uv, _BaseMap); return o; }
            half4 frag(V i) : SV_Target { clip(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).a - _Cutoff); return half4(normalize(i.n), 0); }
            ENDHLSL
        }
    }
}
