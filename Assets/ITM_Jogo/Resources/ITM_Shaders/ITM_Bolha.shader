// Bolha de sabão: quase invisível de frente, só o contorno irisado (efeito de Fresnel) e um reflexo.
// Shader sem iluminação: funciona no URP (passo "SRPDefaultUnlit") e no pipeline normal.
Shader "ITM/Bolha"
{
    Properties
    {
        _Color ("Cor", Color) = (1, 1, 1, 1)
        _Forca ("Força do contorno", Range(1, 8)) = 3
        _Iris ("Arco-íris", Range(0, 1)) = 0.6
    }
    SubShader
    {
        Tags { "Queue" = "Transparent" "RenderType" = "Transparent" "IgnoreProjector" = "True" }
        Blend SrcAlpha OneMinusSrcAlpha
        ZWrite Off
        Cull Off
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"

            fixed4 _Color;
            float _Forca;
            float _Iris;

            struct v2f
            {
                float4 pos : SV_POSITION;
                float3 n : TEXCOORD0;
                float3 v : TEXCOORD1;
            };

            v2f vert (appdata_base i)
            {
                v2f o;
                o.pos = UnityObjectToClipPos(i.vertex);
                o.n = UnityObjectToWorldNormal(i.normal);
                float3 wp = mul(unity_ObjectToWorld, i.vertex).xyz;
                o.v = _WorldSpaceCameraPos - wp;
                return o;
            }

            fixed4 frag (v2f i) : SV_Target
            {
                float3 n = normalize(i.n);
                float3 v = normalize(i.v);
                float f = pow(1.0 - saturate(abs(dot(n, v))), _Forca);
                float3 iris = 0.5 + 0.5 * cos(6.2831 * (f * 1.5 + float3(0.0, 0.33, 0.67) + _Time.y * 0.08));
                float3 c = lerp(_Color.rgb, iris, _Iris);
                float3 l = normalize(float3(0.4, 0.8, 0.3));
                float s = pow(saturate(dot(n, normalize(l + v))), 80.0);
                return fixed4(c + s, saturate(f * 1.2 + s) * _Color.a);
            }
            ENDCG
        }
    }
}
