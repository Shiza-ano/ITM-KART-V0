// 23/12: superfícies de cor lisa do cenário (casas, muros, telhados, móveis). A cor vem da paleta do mapa e o MATERIAL vem daqui: grão do reboco,
// (24/12: também para as TEXTURAS: relevo tirado da própria imagem, zonas mais lisas e mais ásperas e luz de borda; _Relevo = 0 nas paletas)
// manchas do tempo, escorridos nas paredes, pó nas partes viradas para cima e um relevo fino, tudo em metros do mundo (sem UV e sem mais malhas).
Shader "ITM/Parede"
{
    Properties
    {
        _BaseMap ("Paleta", 2D) = "white" {}
        _BaseColor ("Cor", Color) = (1, 1, 1, 1)
        _Detalhe ("Detalhe: R manchas, G grão, B escorridos, A relevo", 2D) = "gray" {}
        _Forca ("Força", Range(0, 2)) = 1
        _Smoothness ("Liso", Range(0, 1)) = 0.2
        _Metallic ("Metal", Range(0, 1)) = 0
        _Relevo ("Relevo da textura", Range(0, 3)) = 0
        _Rugoso ("Variação do liso", Range(0, 1)) = 0.4
        _Borda ("Luz de borda", Range(0, 1)) = 0.22
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" }
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST; float4 _BaseColor; float4 _Detalhe_ST; float _Forca; float _Smoothness; float _Metallic; float4 _BaseMap_TexelSize; float _Relevo; float _Rugoso; float _Borda;
        CBUFFER_END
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
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap); TEXTURE2D(_Detalhe); SAMPLER(sampler_Detalhe);
            struct A { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; float2 uv : TEXCOORD2; float fog : TEXCOORD3; };
            V vert(A i)
            {
                V o; UNITY_SETUP_INSTANCE_ID(i);
                VertexPositionInputs p = GetVertexPositionInputs(i.p.xyz);
                o.cs = p.positionCS; o.ws = p.positionWS; o.n = TransformObjectToWorldNormal(i.n); o.uv = TRANSFORM_TEX(i.uv, _BaseMap); o.fog = ComputeFogFactor(p.positionCS.z); return o;
            }
            half4 frag(V i) : SV_Target
            {
                half3 tex = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).rgb, cor = tex * _BaseColor.rgb; half lt = dot(tex, half3(0.3, 0.59, 0.11));
                float3 n = normalize(i.n), an = abs(n); float dist = distance(i.ws, _WorldSpaceCameraPos);
                // o plano que mais olha para nós (sem misturar três: chega e é barato)
                float2 uv = an.y > 0.6 ? i.ws.xz : an.x > an.z ? i.ws.zy : i.ws.xy;
                half4 a = SAMPLE_TEXTURE2D(_Detalhe, sampler_Detalhe, uv * 0.36), b = SAMPLE_TEXTURE2D(_Detalhe, sampler_Detalhe, uv.yx * 0.083 + 0.37);
                half esc = SAMPLE_TEXTURE2D(_Detalhe, sampler_Detalhe, float2(uv.x * 0.21, uv.y * 0.045)).b;
                half parede = saturate(1 - an.y * 1.6), lum = dot(cor, half3(0.3, 0.59, 0.11)), f = _Forca * lerp(1, 0.45, smoothstep(0.35, 0.02, lum));   // no escuro nota-se menos
                half k = 1 + ((a.r - 0.5) * 0.16 + (a.g - 0.5) * 0.14 + (b.r - 0.5) * 0.36) * f;
                k *= 1 - parede * esc * 0.26 * f;
                cor *= k; cor = lerp(cor, half3(0.42, 0.39, 0.34) * (0.7 + lum), saturate(n.y) * b.g * 0.16 * f);           // pó em cima
                cor = lerp(cor, cor * half3(0.80, 0.74, 0.66), parede * smoothstep(0.62, 0.9, b.r) * 0.55 * f);              // manchas quentes
                // relevo da textura (a claridade serve de altura): 2 leituras a mais, só até 34 m
                half pt = _Relevo * saturate(1 - dist / 34.0);
                if (pt > 0.01)
                {
                    float2 t = _BaseMap_TexelSize.xy * 1.6;
                    float hx = dot(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv + float2(t.x, 0)).rgb, float3(0.3, 0.59, 0.11)) - lt, hy = dot(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv + float2(0, t.y)).rgb, float3(0.3, 0.59, 0.11)) - lt;
                    float3 p1 = ddx(i.ws), p2 = ddy(i.ws); float2 u1 = ddx(i.uv), u2 = ddy(i.uv); float3 q2 = cross(p2, n), q1 = cross(n, p1);
                    float3 T = q2 * u1.x + q1 * u2.x, B = q2 * u1.y + q1 * u2.y; float m2 = max(dot(T, T), dot(B, B));
                    if (m2 > 1e-14) n = normalize(n - (T * hx + B * hy) * rsqrt(m2) * pt * 2.4);
                }
                // relevo fino a partir da altura (derivadas do ecrã), só ao perto
                half pr = saturate(1 - dist / 38.0) * f;
                if (pr > 0.01)
                {
                    float h = a.a * 0.020 * pr; float3 dx = ddx(i.ws), dy = ddy(i.ws); float3 r1 = cross(dy, n), r2 = cross(n, dx); float det = dot(dx, r1);
                    float3 g = sign(det) * (ddx(h) * r1 + ddy(h) * r2); n = normalize(abs(det) * n - g * 0.85);
                }
                InputData d = (InputData)0;
                d.positionWS = i.ws; d.normalWS = n; d.viewDirectionWS = GetWorldSpaceNormalizeViewDir(i.ws);
                d.shadowCoord = TransformWorldToShadowCoord(i.ws); d.fogCoord = i.fog; d.bakedGI = SampleSH(n); d.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); d.shadowMask = half4(1, 1, 1, 1);
                SurfaceData s = (SurfaceData)0;
                s.albedo = saturate(cor); s.metallic = _Metallic; s.smoothness = saturate(_Smoothness + (0.5 - b.r) * 0.22 + (_Relevo > 0 ? (lt - 0.45) * _Rugoso : 0)); s.occlusion = 1 - (1 - a.a) * 0.22 * pr; s.alpha = 1;
                half4 r = UniversalFragmentPBR(d, s); 
                half bd = pow(1 - saturate(dot(n, d.viewDirectionWS)), 4) * _Borda; r.rgb += bd * (cor * 0.6 + 0.12) * SampleSH(float3(0, 1, 0));   // luz de borda: o céu a bater de raspão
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
            struct A { float4 p : POSITION; float3 n : NORMAL; };
            float4 vert(A i) : SV_POSITION
            {
                float3 w = TransformObjectToWorld(i.p.xyz); float3 n = TransformObjectToWorldNormal(i.n);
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
                return c;
            }
            half4 frag() : SV_Target { return 0; }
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
            struct A { float4 p : POSITION; };
            float4 vert(A i) : SV_POSITION { return TransformObjectToHClip(i.p.xyz); }
            half frag(float4 c : SV_POSITION) : SV_Target { return c.z; }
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
            struct A { float4 p : POSITION; float3 n : NORMAL; };
            struct V { float4 cs : SV_POSITION; float3 n : TEXCOORD0; };
            V vert(A i) { V o; o.cs = TransformObjectToHClip(i.p.xyz); o.n = TransformObjectToWorldNormal(i.n); return o; }
            half4 frag(V i) : SV_Target { return half4(normalize(i.n), 0); }
            ENDHLSL
        }
    }
}
