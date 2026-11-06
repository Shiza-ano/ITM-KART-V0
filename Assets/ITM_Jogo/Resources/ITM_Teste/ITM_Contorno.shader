// ITM Kart · ESTILO NOVO (teste v0.8): SÓ o contorno preto (casca invertida), para pôr por cima de modelos antigos
// (ex.: o Paulo original na garagem de teste) sem lhes mudar o material. Usa normais suavizadas guardadas na malha
// da casca (ITMEstiloNovo.Contornar) para o contorno não abrir nos cantos dos cubos.
Shader "ITM/Contorno"
{
    Properties
    {
        _ContornoCor ("Cor do contorno", Color) = (0.07, 0.05, 0.06, 1)
        _Contorno ("Espessura do contorno (m)", Range(0, 0.1)) = 0.008
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" }
        Pass
        {
            Name "Contorno"
            Tags { "LightMode" = "SRPDefaultUnlit" }
            Cull Front
            ZWrite On
            HLSLPROGRAM
            #pragma vertex vertC
            #pragma fragment fragC
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial)
                float4 _ContornoCor;
                float _Contorno;
            CBUFFER_END
            struct AtributosC { float4 posicao : POSITION; float3 normal : NORMAL; };
            struct InterpC { float4 posCS : SV_POSITION; };
            InterpC vertC(AtributosC i)
            {
                InterpC o;
                float3 pw = TransformObjectToWorld(i.posicao.xyz);
                float3 nw = normalize(TransformObjectToWorldNormal(i.normal));
                float dist = distance(pw, GetCameraPositionWS());
                pw += nw * _Contorno * clamp(dist * 0.12, 0.8, 4.0);
                o.posCS = TransformWorldToHClip(pw);
                return o;
            }
            half4 fragC(InterpC i) : SV_Target { return half4(_ContornoCor.rgb, 1); }
            ENDHLSL
        }
    }
}
