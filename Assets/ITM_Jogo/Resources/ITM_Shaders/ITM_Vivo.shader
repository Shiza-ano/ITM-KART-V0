// 22/12: personagens e karts 5.6 — PBR do URP com a cor em cada vértice. UV0 = (liso, metal, luz própria, é cabelo).
// _Ver*: versões prateada, dourada, possuída e de equipa (pinta pela luminosidade da cor, sem perder o relevo).
Shader "ITM/Vivo"
{
    Properties
    {
        _BaseColor ("Cor", Color) = (1, 1, 1, 1)
        _Brilho ("Luz própria", Float) = 1.6
        _VerMistura ("Versão", Range(0, 1)) = 0
        _VerEscuro ("Versão: escuro", Color) = (0, 0, 0, 1)
        _VerClaro ("Versão: claro", Color) = (1, 1, 1, 1)
        _VerGama ("Versão: gama", Float) = 1
        _VerMetal ("Versão: metal", Range(0, 1)) = 0
        _VerPele ("Versão: guarda a pele", Float) = 0
        _VerCabelo ("Versão: cabelo (a = usar)", Color) = (1, 1, 0, 0)
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" }
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Color.hlsl"
        CBUFFER_START(UnityPerMaterial)
            float4 _BaseColor; float4 _VerEscuro; float4 _VerClaro; float4 _VerCabelo;
            float _Brilho; float _VerMistura; float _VerGama; float _VerMetal; float _VerPele;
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
            #pragma multi_compile _ FOG_LINEAR
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            struct A { float4 p : POSITION; float3 n : NORMAL; float4 c : COLOR; float4 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; float4 c : TEXCOORD2; float4 m : TEXCOORD3; float fog : TEXCOORD4; };
            V vert(A i)
            {
                V o; UNITY_SETUP_INSTANCE_ID(i);
                VertexPositionInputs p = GetVertexPositionInputs(i.p.xyz);
                o.cs = p.positionCS; o.ws = p.positionWS; o.n = TransformObjectToWorldNormal(i.n); o.c = i.c; o.m = i.uv; o.fog = ComputeFogFactor(p.positionCS.z); return o;
            }
            half4 frag(V i) : SV_Target
            {
                half3 srgb = i.c.rgb; half3 cor = SRGBToLinear(srgb) * _BaseColor.rgb; half metal = i.m.y, liso = i.m.x, luz = i.m.z;
                if (metal > 1.5) { metal = 0; luz = 1; }   // karts: UV0 só tem (liso, metal) e metal = 2 quer dizer luz própria
                if (_VerMistura > 0.001)
                {
                    half lum = dot(srgb, half3(0.3, 0.59, 0.11));
                    half pele = step(srgb.b, srgb.g) * step(srgb.g, srgb.r) * smoothstep(0.12, 0.2, srgb.r - srgb.b) * step(0.3, srgb.r) * step(srgb.r - srgb.b, srgb.r * 0.72) * _VerPele;
                    half usa = _VerMistura * smoothstep(0.05, 0.1, lum) * (1 - pele);
                    half3 nova = lerp(_VerEscuro.rgb, _VerClaro.rgb, pow(max(lum, 0.001), _VerGama));
                    nova = lerp(nova, _VerCabelo.rgb * (0.7 + 0.5 * lum), _VerCabelo.a * step(0.5, i.m.w)); usa = max(usa, _VerCabelo.a * step(0.5, i.m.w));
                    cor = lerp(cor, nova, usa); metal = lerp(metal, _VerMetal, usa); liso = lerp(liso, 0.62, usa);
                }
                InputData d = (InputData)0;
                d.positionWS = i.ws; d.normalWS = normalize(i.n); d.viewDirectionWS = GetWorldSpaceNormalizeViewDir(i.ws);
                d.shadowCoord = TransformWorldToShadowCoord(i.ws); d.fogCoord = i.fog; d.bakedGI = SampleSH(d.normalWS); d.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.cs); d.shadowMask = half4(1, 1, 1, 1);
                SurfaceData s = (SurfaceData)0;
                s.albedo = cor; s.metallic = metal; s.smoothness = liso; s.occlusion = 1; s.alpha = 1; s.emission = cor * luz * _Brilho;
                half4 r = UniversalFragmentPBR(d, s);
                // 24/12: PELE — a luz entra e sai avermelhada na passagem para a sombra; e luz de borda do céu em tudo
                Light sol = GetMainLight(d.shadowCoord); float nl = dot(d.normalWS, sol.direction); half nv = saturate(dot(d.normalWS, d.viewDirectionWS));
                half pl = step(srgb.b, srgb.g) * step(srgb.g, srgb.r) * smoothstep(0.10, 0.2, srgb.r - srgb.b) * smoothstep(0.62, 0.45, (srgb.r - srgb.b) / max(srgb.r, 0.01)) * (1 - metal);
                half passa = saturate(nl * 0.5 + 0.5); passa = passa * passa - saturate(nl); r.rgb += cor * sol.color * saturate(passa) * half3(0.55, 0.17, 0.09) * pl * (0.4 + 0.6 * sol.shadowAttenuation);
                r.rgb += pow(1 - nv, 4) * (cor * 0.5 + 0.10) * SampleSH(float3(0, 1, 0)) * 0.45;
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
