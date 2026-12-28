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
        [NoScaleOffset] _TexKart ("Texturas dos karts LENDA", 2DArray) = "" {}
        _TexOn ("Usar texturas", Float) = 0
    }
    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" }
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Color.hlsl"
        CBUFFER_START(UnityPerMaterial)
            float4 _BaseColor; float4 _VerEscuro; float4 _VerClaro; float4 _VerCabelo;
            float _Brilho; float _VerMistura; float _VerGama; float _VerMetal; float _VerPele; float _TexOn;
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
            TEXTURE2D_ARRAY(_TexKart); SAMPLER(sampler_TexKart);
            // <<< TEXTURA (28/12): o alfa da cor de cada vértice diz o material (255 - 8 x tipo). Projeção pelos 3 lados, sem UV.
            // Este bloco é testado fora do Unity por Ferramentas/remake/lendas_57/ver58.py
            float4 ItmTri(float3 p, float3 dx, float3 dy, float3 w, float cam, float esc, out float3 dn)
            {
                float4 a = SAMPLE_TEXTURE2D_ARRAY_GRAD(_TexKart, sampler_TexKart, p.yz * esc, cam, dx.yz * esc, dy.yz * esc);
                float4 b = SAMPLE_TEXTURE2D_ARRAY_GRAD(_TexKart, sampler_TexKart, p.xz * esc, cam, dx.xz * esc, dy.xz * esc);
                float4 c = SAMPLE_TEXTURE2D_ARRAY_GRAD(_TexKart, sampler_TexKart, p.xy * esc, cam, dx.xy * esc, dy.xy * esc);
                dn = w.x * float3(0.0, a.y * 2.0 - 1.0, a.z * 2.0 - 1.0) + w.y * float3(b.y * 2.0 - 1.0, 0.0, b.z * 2.0 - 1.0) + w.z * float3(c.y * 2.0 - 1.0, c.z * 2.0 - 1.0, 0.0);
                return a * w.x + b * w.y + c * w.z;
            }
            float ItmPiso(float an, float ax)
            {
                float z = abs(frac(ax / 4.8) * 4.8 - 2.4);
                return smoothstep(-0.75, -0.45, sin(an * 34.0 + z * 1.5));
            }
            // p, n: posição e normal do objeto · uvx: nos pneus é o raio / 64
            void ItmTextura(float tipo, float3 p, float3 dx, float3 dy, float uvx, inout float3 cor, inout float metal, inout float liso, inout float3 n)
            {
                float3 w = pow(abs(n), float3(4.0, 4.0, 4.0)); w /= (w.x + w.y + w.z + 1e-4);
                float3 dn, x3; float4 r = ItmTri(p, dx, dy, w, 8.0, 0.011, x3); float4 t; float k;
                if (tipo < 2.5)   // 1 pintura · 2 pintura com a retícula do JDM
                {
                    if (tipo > 1.5)
                    {
                        float3 q = p * 0.36; float d = length(q - floor(q + 0.5)); float tm = smoothstep(16.0, -92.0, p.z);
                        cor = lerp(cor, float3(0.195, 0.004, 0.0116), smoothstep(tm * 0.95 + 0.03, tm * 0.95 - 0.05, d) * step(0.004, tm));
                    }
                    t = ItmTri(p, dx, dy, w, 0.0, 0.011, dn); float ris = smoothstep(0.56, 0.68, t.x);
                    cor *= 0.93 + 0.14 * r.x; cor = lerp(cor, float3(1.0, 1.0, 1.0), ris * 0.09); k = smoothstep(26.0, 2.0, p.y) * smoothstep(0.35, 0.80, r.x) * 0.42;
                    cor = lerp(cor, float3(0.26, 0.19, 0.11), k); liso = lerp(liso - ris * 0.22, 0.25, k); metal *= 1.0 - k; n += dn * 0.05;
                }
                else if (tipo < 3.5) { t = ItmTri(p, dx, dy, w, 1.0, 0.012, dn); cor *= pow(max(t.x * 2.0, 0.05), 1.35) * (0.86 + 0.34 * r.x); liso = 0.62 - 0.35 * t.w; metal = 0.0; n += dn * 0.7; }                 // madeira
                else if (tipo < 4.5) { ItmTri(p, dx, dy, w, 8.0, 0.03, dn); k = smoothstep(0.55, 0.85, r.y) * 0.42; cor = lerp(cor, float3(0.042, 0.018, 0.003), k); liso = 0.80 - 0.35 * k - 0.12 * r.w; metal = 0.95 - 0.5 * k; n += (r.y - 0.5) * 0.10; }   // latão e ouro velho
                else if (tipo < 5.5) { cor *= 0.86 + 0.28 * r.z; k = smoothstep(0.6, 0.85, r.y) * 0.4; cor *= 1.0 - k * 0.6; liso -= 0.10 * r.z + 0.25 * k; }                                     // cromo, aço, jantes
                else if (tipo < 6.5) { t = ItmTri(p, dx, dy, w, 5.0, 0.06, dn); cor = lerp(float3(0.0015, 0.0018, 0.0024), float3(0.122, 0.144, 0.188), t.x); liso = 0.78; metal = 0.3; n += dn * 0.18; }      // fibra de carbono
                else if (tipo < 7.5) { t = ItmTri(p, dx, dy, w, 2.0, 0.035, dn); cor *= pow(max(t.x * 2.0, 0.05), 0.8) * (0.84 + 0.32 * r.x); liso = 0.62 - 0.3 * t.w; metal = 0.0; n += dn * 0.6; }            // cabedal
                else if (tipo < 8.5) { t = ItmTri(p, dx, dy, w, 3.0, 0.05, dn); cor *= pow(max(t.x * 2.0, 0.05), 1.4) * (0.88 + 0.24 * r.x); liso = 0.12; metal = 0.0; n += dn * 0.7; }                         // pano do banco
                else if (tipo < 9.5) { t = ItmTri(p, dx, dy, w, 4.0, 0.03, dn); cor *= pow(max(t.x * 2.0, 0.05), 1.2) * (0.72 + 0.56 * r.x); liso = 0.10; metal = 0.0; n += dn * 0.5; }                         // veludo
                else if (tipo < 10.5)   // pneu: piso em blocos, parede com aros
                {
                    float ra = length(p.yz) / max(uvx * 64.0, 1.0); float an = atan2(p.y, p.z); float pis = smoothstep(0.93, 0.965, ra); float b = ItmPiso(an, p.x);
                    float3 tg = normalize(float3(0.0, p.z, -p.y)); n += (tg * (ItmPiso(an + 0.03, p.x) - ItmPiso(an - 0.03, p.x)) * -0.55 + float3(1.0, 0.0, 0.0) * (ItmPiso(an, p.x + 0.35) - ItmPiso(an, p.x - 0.35)) * -0.45) * pis;
                    float aro = smoothstep(-0.2, 0.5, sin(ra * 95.0)) * smoothstep(0.90, 0.86, ra); cor = lerp(float3(0.0086, 0.0086, 0.0103), float3(0.109, 0.090, 0.069), saturate(max(smoothstep(0.42, 0.68, r.y) * 0.32, pis * (1.0 - b) * 0.5)));
                    cor *= lerp(1.0 + aro * 0.7, 0.45 + 0.55 * b, pis); liso = 0.18; metal = 0.0;
                }
                else if (tipo < 11.5) { cor *= 0.85 + 0.3 * r.y; liso = min(liso, 0.45) - 0.12 * r.w; }                                                                                                    // plástico
                else if (tipo < 12.5) { cor *= lerp(float3(1.0, 1.0, 1.0), float3(0.50, 0.33, 0.17), smoothstep(0.42, 0.72, r.z) * 0.75); liso = 0.36; metal = 0.0; n += (r.z - 0.5) * 0.35; }              // osso
                else if (tipo < 13.5) { cor *= 0.45 + 1.1 * r.z; liso = 0.12; metal = 0.0; n += (r.z - 0.5) * 0.6; }                                                                                         // palha e corda
                else if (tipo < 14.5) { t = ItmTri(p, dx, dy, w, 7.0, 0.02, dn); k = smoothstep(0.60, 0.80, r.y) * 0.8; cor = lerp(cor * 1.2, float3(0.24, 0.085, 0.03) * t.x * 2.0, k); liso = lerp(0.5, 0.15, k); metal *= 1.0 - k; n += dn * k * 0.5; }   // ferro com ferrugem
                else if (tipo > 15.5 && tipo < 16.5)   // chapa por pintar: riscos, manchas e ferrugem nas juntas
                {
                    t = ItmTri(p, dx, dy, w, 0.0, 0.016, dn); cor *= 0.72 + 0.5 * t.x; n += dn * 0.25; k = smoothstep(0.56, 0.74, r.y * 0.75 + r.x * 0.25) * 0.85; float3 f3; float4 fe = ItmTri(p, dx, dy, w, 7.0, 0.025, f3);
                    cor = lerp(cor, float3(0.27, 0.095, 0.032) * fe.x * 2.0, k); liso = lerp(0.52 - 0.25 * t.w, 0.12, k); metal = 0.75 * (1.0 - k); n += f3 * k * 0.6;
                }
                else if (tipo > 16.5 && tipo < 17.5) { k = sin((p.x + p.z * 0.15) * 3.4); cor *= (0.90 + 0.10 * k) * (0.80 + 0.40 * r.w) * (0.86 + 0.28 * r.x); cor = lerp(cor, cor * 0.55, smoothstep(0.62, 0.78, r.y)); liso = 0.07; metal = 0.0; n += float3(cos((p.x + p.z * 0.15) * 3.4) * 0.10, 0.0, 0.0) + (r.w - 0.5) * 0.12; }   // cartão canelado
                else if (tipo > 17.5 && tipo < 18.5)   // pintura gasta: desbotada, riscada e lascada até ao metal
                {
                    t = ItmTri(p, dx, dy, w, 0.0, 0.014, dn); float ris = smoothstep(0.54, 0.64, t.x); cor = lerp(cor, dot(cor, float3(0.3, 0.59, 0.11)) + float3(0.02, 0.02, 0.02), 0.14 * r.x * 2.0); cor *= 0.84 + 0.3 * r.x;
                    k = smoothstep(0.655, 0.69, r.y * 0.7 + r.w * 0.3); float bd = smoothstep(0.625, 0.66, r.y * 0.7 + r.w * 0.3) - k; cor = lerp(cor, float3(0.42, 0.40, 0.37), saturate(bd * 0.6 + ris * 0.28)); cor = lerp(cor, float3(0.20, 0.13, 0.09), k);
                    float po = smoothstep(34.0, 2.0, p.y) * smoothstep(0.32, 0.72, r.x) * 0.55; cor = lerp(cor, float3(0.26, 0.19, 0.11), po); liso = lerp(min(liso, 0.5) - ris * 0.2, 0.18, max(k, po)); metal = 0.4 * k; n += dn * 0.12;
                }
                else if (tipo > 18.5 && tipo < 19.5) { k = smoothstep(0.46, 0.76, r.y); cor = lerp(cor * (0.88 + 0.3 * r.x), cor * float3(0.42, 0.26, 0.14), k * 0.75); liso = 0.24; metal = 0.0; n += (r.w - 0.5) * 0.25 + (r.y - 0.5) * 0.25; }   // pão, tortilha e carne: tostado
                else if (tipo > 19.5 && tipo < 20.5) { cor *= 0.88 + 0.24 * r.z; cor = lerp(cor, float3(0.10, 0.035, 0.008), smoothstep(0.70, 0.78, r.y) * 0.75); liso = 0.52 - 0.15 * r.w; metal = 0.0; n += (r.z - 0.5) * 0.10; }          // casca de fruta
                else if (tipo > 20.5 && tipo < 21.5) { t = ItmTri(p, dx, dy, w, 7.0, 0.018, dn); cor *= (0.35 + 1.3 * t.x) * (0.7 + 0.6 * r.y); liso = 0.16; metal = 0.0; n += dn * 0.9 + (r.w - 0.5) * 0.3; }                                       // pedra
                else if (tipo > 22.5) { t = ItmTri(p, dx, dy, w, 9.0, 0.022, dn); cor *= (0.35 + 1.25 * t.x) * (0.88 + 0.24 * r.x); liso = 0.68 - 0.3 * t.w; metal = 0.0; n += dn * 0.75; }   // escamas
                else if (tipo > 21.5) { cor *= 0.86 + 0.2 * r.x; cor += smoothstep(0.80, 0.90, r.w) * 0.35; liso = 0.30; metal = 0.0; n += (r.w - 0.5) * 0.5; }                                                                                     // neve e sal
                else { t = ItmTri(p, dx, dy, w, 6.0, 0.05, dn); cor *= pow(max(t.x * 2.0, 0.05), 1.6); liso = 0.08; metal = 0.0; n += dn * 0.9; }                                                                    // pelo
                n = normalize(n); liso = clamp(liso, 0.05, 0.95);
            }
            // >>> TEXTURA
            struct A { float4 p : POSITION; float3 n : NORMAL; float4 c : COLOR; float4 uv : TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct V { float4 cs : SV_POSITION; float3 ws : TEXCOORD0; float3 n : TEXCOORD1; float4 c : TEXCOORD2; float4 m : TEXCOORD3; float fog : TEXCOORD4; float3 po : TEXCOORD5; float3 no : TEXCOORD6; };
            V vert(A i)
            {
                V o; UNITY_SETUP_INSTANCE_ID(i);
                VertexPositionInputs p = GetVertexPositionInputs(i.p.xyz);
                o.cs = p.positionCS; o.ws = p.positionWS; o.n = TransformObjectToWorldNormal(i.n); o.c = i.c; o.m = i.uv; o.fog = ComputeFogFactor(p.positionCS.z); o.po = i.p.xyz; o.no = i.n; return o;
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
                half3 nw = normalize(i.n); float3 pdx = ddx(i.po), pdy = ddy(i.po); float tipo = round((1 - i.c.a) * 31.875);
                if (_TexOn > 0.5 && tipo > 0.5 && luz < 0.5)
                {
                    float3 c2 = cor, n2 = normalize(i.no); float m2 = metal, l2 = liso;
                    ItmTextura(tipo, i.po, pdx, pdy, i.m.x, c2, m2, l2, n2); cor = c2; metal = m2; liso = l2; nw = normalize(TransformObjectToWorldNormal(n2));
                }
                InputData d = (InputData)0;
                d.positionWS = i.ws; d.normalWS = nw; d.viewDirectionWS = GetWorldSpaceNormalizeViewDir(i.ws);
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
