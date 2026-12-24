using System.Collections.Generic;
using UnityEngine;

namespace ITMJogo
{
    // 22/12: põe em jogo um modelo do KIT 5.6 (Resources/ITM_Teste/<nome>.bytes). Materiais pelo nome da submalha:
    // c_RRGGBB cor · e_RRGGBB luz · m_RRGGBB metal · v_RRGGBB vidro · a_RRGGBB anime · t_<textura> / ta_<textura com recorte>
    public static class ITMKitModelo
    {
        static readonly Dictionary<string, Material> mats = new Dictionary<string, Material>();

        public static Material Mat(string n)
        {
            Material m; if (mats.TryGetValue(n, out m) && m != null) return m;
            string r = n.Length > 2 ? n.Substring(2) : ""; Color c = new Color(0.8f, 0.8f, 0.8f);
            if (n.StartsWith("t_") || n.StartsWith("ta_") || n.StartsWith("f_"))
            {
                int k = r.IndexOf('@'); if (k >= 0) { ColorUtility.TryParseHtmlString("#" + r.Substring(k + 1), out c); r = r.Substring(0, k); } else c = Color.white;
                var t = Resources.Load<Texture2D>("ITM_Teste/kr_" + (n.StartsWith("f_") ? r : n));
                if (t != null) t.wrapMode = TextureWrapMode.Repeat;
                if (n.StartsWith("ta_"))
                {
                    // 23/12: folhas RECORTADAS (antes o Toon ignorava a transparência e cada raminho era um quadrado verde)
                    m = new Material(Resources.Load<Shader>("ITM_Shaders/ITM_Folha") ?? Shader.Find("Universal Render Pipeline/Lit")) { name = "KR_" + n }; m.SetTexture("_BaseMap", t); m.mainTexture = t; m.SetColor("_BaseColor", c); m.SetFloat("_Smoothness", 0.1f); m.SetFloat("_Metallic", 0f);
                    m.SetFloat("_AlphaClip", 1f); m.SetFloat("_Cutoff", 0.5f); m.EnableKeyword("_ALPHATEST_ON"); m.SetOverrideTag("RenderType", "TransparentCutout"); m.renderQueue = 2450; m.SetFloat("_Cull", 0f);
                }
                else m = ITMEstiloNovo.Toon(c, t, 0f, 0f, 0.15f);
            }
            else
            {
                if (r.Length >= 6) ColorUtility.TryParseHtmlString("#" + r.Substring(0, 6), out c);
                char p = n.Length > 0 ? n[0] : 'c';
                m = p == 'e' ? ITMEstiloNovo.Toon(c, null, 1.5f, 0f, 0f) : p == 'm' ? ITMEstiloNovo.Toon(c, null, 0f, 0f, 0.7f, 0f, 0.35f)
                  : p == 'v' ? ITMEstiloNovo.Toon(c, null, 0f, 0f, 0.9f, 0f, 0.5f) : p == 'a' ? ITMEstiloNovo.Toon(c, null, 0f, 0.02f, 0.12f) : ITMEstiloNovo.Toon(c, null, 0f, 0f, 0.2f);
            }
            mats[n] = m; return m;
        }

        public static Transform Criar(string nome, Transform pai, bool sombra = true)
        {
            var d = ITMEstiloNovo.Malha(nome); if (d == null || d.malha == null) return null;
            var g = new GameObject(nome); g.transform.SetParent(pai, false);
            g.AddComponent<MeshFilter>().sharedMesh = d.malha; var r = g.AddComponent<MeshRenderer>();
            var ms = new Material[d.materiais.Length]; for (int i = 0; i < ms.Length; i++) ms[i] = Mat(d.materiais[i]);
            r.sharedMaterials = ms; if (!sombra) r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            return g.transform;
        }
    }
}
