// 24/12: NÉVOA COM VOLUME por cima da imagem (FullScreenPassRendererFeature "ITM Nevoa"). Rasteira, com fumos a passar, e no ULTRA com
// raios de sol: 10 passos ao longo do raio, cada um pergunta ao mapa de sombras se está ao sol. ITMLuz põe _ITMNevoaCor e _ITMNevoaRaios.
Shader "ITM/Nevoa"
{
    SubShader
    {
        Tags { "RenderPipeline" = "UniversalPipeline" }
        ZWrite Off ZTest Always Cull Off Blend One OneMinusSrcAlpha
        Pass
        {
            Name "Nevoa"
            HLSLPROGRAM
            #pragma vertex Vert
            #pragma fragment frag
            #pragma multi_compile_fragment _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DeclareDepthTexture.hlsl"
            #include "Packages/com.unity.render-pipelines.core/Runtime/Utilities/Blit.hlsl"
            float4 _ITMNevoaCor;     // rgb, densidade por metro
            float4 _ITMNevoaRaios;   // força dos raios, n.º de passos (0 = sem raios), altura da camada, máximo que tapa
            TEXTURE2D(_ITMNevoaRuido); SAMPLER(sampler_ITMNevoaRuido);
            float Ruido(float2 p) { float t = _Time.y; return SAMPLE_TEXTURE2D_LOD(_ITMNevoaRuido, sampler_ITMNevoaRuido, p * 0.011 + float2(t * 0.006, t * 0.0035), 2).r * 0.6 + SAMPLE_TEXTURE2D_LOD(_ITMNevoaRuido, sampler_ITMNevoaRuido, p * 0.029 - float2(t * 0.011, t * 0.004), 2).r * 0.4; }
            half4 frag(Varyings i) : SV_Target
            {
                float2 uv = i.texcoord; float bruto = SampleSceneDepth(uv);
            #if !UNITY_REVERSED_Z
                bruto = lerp(UNITY_NEAR_CLIP_VALUE, 1, bruto);
            #endif
                float3 alvo = ComputeWorldSpacePosition(uv, bruto, UNITY_MATRIX_I_VP), cam = _WorldSpaceCameraPos, r = alvo - cam; float dist = length(r); r /= max(dist, 0.001); dist = min(dist, 220);
                float H = max(_ITMNevoaRaios.z, 0.5), y0 = 3.0;                      // a camada anda com a câmara, 3 m abaixo dela
                float k = r.y / H; float opt = _ITMNevoaCor.a * exp(-y0 / H) * (abs(k) < 1e-4 ? dist : (1 - exp(-dist * k)) / k);
                float meio = min(dist * 0.6, 60); opt *= 0.35 + 1.3 * Ruido((cam + r * meio).xz);
                float f = saturate(1 - exp(-opt)) * smoothstep(6, 30, dist); f = min(f, _ITMNevoaRaios.w);
                half3 c = _ITMNevoaCor.rgb * f;
                int n = (int)_ITMNevoaRaios.y;
            #if defined(_MAIN_LIGHT_SHADOWS) || defined(_MAIN_LIGHT_SHADOWS_CASCADE)
                if (n > 0)
                {
                    Light sol = GetMainLight(); float g = 0.62, ct = dot(r, sol.direction), fase = (1 - g * g) / pow(max(1 + g * g - 2 * g * ct, 0.05), 1.5) * 0.25;
                    float L = min(dist, 55), jit = InterleavedGradientNoise(i.positionCS.xy, 0), s = 0;
                    for (int q = 0; q < n; q++) { float3 p = cam + r * L * (q + jit) / n; s += MainLightRealtimeShadow(TransformWorldToShadowCoord(p)); }
                    c += sol.color * (s / n) * fase * _ITMNevoaRaios.x * (L / 55);
                }
            #endif
                return half4(c, f);
            }
            ENDHLSL
        }
    }
}
