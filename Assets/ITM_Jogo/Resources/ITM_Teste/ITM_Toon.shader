// ITM Kart · ESTILO NOVO (teste v0.8): sombreado "toon" (2 tons com corte suave, como desenho animado), brilho em mancha,
// luz de borda, sombras recebidas do sol, cor por vértice (sujidade nas reentrâncias) e CONTORNO PRETO (casca invertida).
// Só é usado pelos modelos de teste (comando de admin CTRL+SHIFT+ALT+G). URP 14.
Shader "ITM/Toon"
{
    Properties
    {
        _BaseColor ("Cor", Color) = (1, 1, 1, 1)
        _Color ("Cor (compatibilidade)", Color) = (1, 1, 1, 1)
        _BaseMap ("Textura", 2D) = "white" {}
        _Sombra ("Cor da sombra", Color) = (0.58, 0.6, 0.78, 1)
        _Corte ("Corte luz/sombra", Range(-1, 1)) = 0.0
        _Suave ("Suavidade do corte", Range(0.001, 0.5)) = 0.05
        _Brilho ("Brilho (mancha)", Range(0, 1)) = 0.25
        _Borda ("Luz de borda", Range(0, 1)) = 0.35
        _Emissao ("Emissão", Color) = (0, 0, 0, 0)
        _Reflexo ("Reflexo (metal, ouro, cromado)", Range(0, 1)) = 0
        _ContornoCor ("Cor do contorno", Color) = (0.07, 0.05, 0.06, 1)
        _Contorno ("Espessura do contorno (m)", Range(0, 0.1)) = 0.012
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" }

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
            float4 _BaseColor;
            float4 _Color;
            float4 _BaseMap_ST;
            float4 _Sombra;
            float _Corte;
            float _Suave;
            float _Brilho;
            float _Borda;
            float4 _Emissao;
            float _Reflexo;
            float4 _ContornoCor;
            float _Contorno;
        CBUFFER_END
        ENDHLSL

        Pass
        {
            Name "ForwardToon"
            Tags { "LightMode" = "UniversalForward" }
            Cull Back
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fog
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            TEXTURE2D(_BaseMap);
            SAMPLER(sampler_BaseMap);

            struct Atributos
            {
                float4 posicao : POSITION;
                float3 normal : NORMAL;
                float2 uv : TEXCOORD0;
                float4 cor : COLOR;
            };
            struct Interp
            {
                float4 posCS : SV_POSITION;
                float3 posWS : TEXCOORD0;
                float3 normalWS : TEXCOORD1;
                float2 uv : TEXCOORD2;
                float4 cor : TEXCOORD3;
                float nevoeiro : TEXCOORD4;
            };

            Interp vert(Atributos i)
            {
                Interp o;
                VertexPositionInputs p = GetVertexPositionInputs(i.posicao.xyz);
                o.posCS = p.positionCS;
                o.posWS = p.positionWS;
                o.normalWS = TransformObjectToWorldNormal(i.normal);
                o.uv = TRANSFORM_TEX(i.uv, _BaseMap);
                o.cor = i.cor;
                o.nevoeiro = ComputeFogFactor(p.positionCS.z);
                return o;
            }

            half4 frag(Interp i) : SV_Target
            {
                float3 n = normalize(i.normalWS);
                float3 v = normalize(GetWorldSpaceViewDir(i.posWS));
                float4 coordSombra = TransformWorldToShadowCoord(i.posWS);
                Light sol = GetMainLight(coordSombra);
                half4 tex = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv);
                half3 albedo = tex.rgb * _BaseColor.rgb * i.cor.rgb;

                float nl = dot(n, sol.direction);
                float sombra = smoothstep(0.35, 0.65, sol.shadowAttenuation);
                float luz = smoothstep(_Corte - _Suave, _Corte + _Suave, nl) * sombra;

                // cor do sol normalizada (os mapas usam intensidades de 2 a 2,5: sem isto ficava tudo "queimado")
                float forca = max(max(sol.color.r, sol.color.g), sol.color.b);
                half3 corSol = sol.color / max(forca, 0.001) * min(forca, 1.15);
                half3 ambiente = SampleSH(n);

                half3 cor = lerp(albedo * _Sombra.rgb * (0.55 + 0.45 * saturate(ambiente)), albedo * corSol, luz);
                cor += albedo * ambiente * 0.18;

                float3 h = normalize(sol.direction + v);
                float mancha = smoothstep(0.955, 0.975, dot(n, h)) * _Brilho * luz;
                float borda = smoothstep(0.62, 0.78, 1.0 - saturate(dot(n, v))) * _Borda * (0.35 + 0.65 * luz);
                cor += mancha + borda * corSol * 0.6;
            #if defined(_ADDITIONAL_LIGHTS)
                // luzes extra (candeeiros da garagem): também em 2 tons
                uint nLuzes = GetAdditionalLightsCount();
                for (uint li = 0u; li < nLuzes; li++)
                {
                    Light lx = GetAdditionalLight(li, i.posWS);
                    float dx = smoothstep(0.0, 0.12, dot(n, lx.direction));
                    cor += albedo * lx.color * min(lx.distanceAttenuation, 1.5) * dx * 0.7;
                }
            #endif
                // v0.8f: reflexo de metal sem texturas: o "céu" claro em cima, o chão escuro em baixo e uma faixa de
                // brilho (como uma janela) — o ouro e o cromado passam a brilhar em vez de ficarem cor de mostarda/cinzentos
                if (_Reflexo > 0.001)
                {
                    float3 r = reflect(-v, n);
                    half3 ceu = lerp(half3(0.16, 0.13, 0.12), half3(1.05, 1.0, 0.92), smoothstep(-0.2, 0.3, r.y));
                    float faixa = smoothstep(0.5, 0.56, r.y) * smoothstep(0.82, 0.74, r.y);
                    half3 refl = albedo * ceu * 1.35 + faixa * 0.9 * lerp(half3(1, 1, 1), albedo, 0.35);
                    cor = lerp(cor, refl * (0.55 + 0.45 * luz) + mancha * 1.5, _Reflexo);
                }
                cor += _Emissao.rgb;
                cor = MixFog(cor, i.nevoeiro);
                return half4(cor, 1);
            }
            ENDHLSL
        }

        // contorno: a malha "inchada" pela normal, só com as faces de trás, a preto
        Pass
        {
            Name "Contorno"
            Tags { "LightMode" = "SRPDefaultUnlit" }
            Cull Front
            ZWrite On
            HLSLPROGRAM
            #pragma vertex vertC
            #pragma fragment fragC
            #pragma multi_compile_fog

            struct AtributosC
            {
                float4 posicao : POSITION;
                float3 normal : NORMAL;
            };
            struct InterpC
            {
                float4 posCS : SV_POSITION;
                float nevoeiro : TEXCOORD0;
            };

            InterpC vertC(AtributosC i)
            {
                InterpC o;
                float3 pw = TransformObjectToWorld(i.posicao.xyz);
                float3 nw = normalize(TransformObjectToWorldNormal(i.normal));
                float dist = distance(pw, GetCameraPositionWS());
                pw += nw * _Contorno * clamp(dist * 0.12, 0.8, 4.0);   // mais grosso ao longe para não desaparecer
                o.posCS = TransformWorldToHClip(pw);
                o.nevoeiro = ComputeFogFactor(o.posCS.z);
                return o;
            }

            half4 fragC(InterpC i) : SV_Target
            {
                return half4(MixFog(_ContornoCor.rgb, i.nevoeiro), 1);
            }
            ENDHLSL
        }

        UsePass "Universal Render Pipeline/Lit/SHADOWCASTER"
        UsePass "Universal Render Pipeline/Lit/DEPTHONLY"
    }
    FallBack "Universal Render Pipeline/Lit"
}
