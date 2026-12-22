using UnityEngine;
using UnityEngine.Rendering;

namespace ITMJogo
{
    // 21/12 (noite): materiais do URP feitos por código só ficam mesmo transparentes se se ligarem TAMBÉM os modos de mistura
    // e se desligar o ZWrite. Só com "_Surface = 1" saíam opacos: gotas de chuva em barras azuis, fumo em bolas brancas.
    public class ITMVirado : MonoBehaviour
    {
        void LateUpdate() { var c = Camera.main; if (c != null) transform.rotation = c.transform.rotation; }
    }

    public static class ITMTransparencia
    {
        public static Material Por(Material m, bool luz = false)
        {
            if (m.HasProperty("_Surface")) m.SetFloat("_Surface", 1f);
            if (m.HasProperty("_Blend")) m.SetFloat("_Blend", luz ? 2f : 0f);
            m.SetOverrideTag("RenderType", "Transparent");
            m.SetInt("_SrcBlend", (int)BlendMode.SrcAlpha);
            m.SetInt("_DstBlend", (int)(luz ? BlendMode.One : BlendMode.OneMinusSrcAlpha));
            m.SetInt("_ZWrite", 0);
            m.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
            m.DisableKeyword("_ALPHATEST_ON");
            m.renderQueue = (int)RenderQueue.Transparent;
            return m;
        }

        // mancha macia (fumo) ou poça de recorte irregular
        static Texture2D fumo, poca;
        public static Texture2D TexFumo()
        {
            if (fumo != null) return fumo;
            const int n = 64; fumo = new Texture2D(n, n, TextureFormat.RGBA32, true) { wrapMode = TextureWrapMode.Clamp, name = "ITM_FumoTex" };
            for (int y = 0; y < n; y++) for (int x = 0; x < n; x++)
            {
                float u = (x + 0.5f) / n * 2f - 1f, v = (y + 0.5f) / n * 2f - 1f, d = Mathf.Sqrt(u * u + v * v);
                float a = Mathf.Clamp01(1f - d); a = a * a * (3f - 2f * a) * (0.7f + 0.3f * Mathf.PerlinNoise(x * 0.12f, y * 0.12f));
                fumo.SetPixel(x, y, new Color(1f, 1f, 1f, a));
            }
            fumo.Apply(true); return fumo;
        }
        static Texture2D alvo;
        public static Texture2D TexAlvo()
        {
            if (alvo != null) return alvo;
            const int n = 256; alvo = new Texture2D(n, n, TextureFormat.RGBA32, true) { wrapMode = TextureWrapMode.Clamp, name = "ITM_AlvoTex", anisoLevel = 4 };
            for (int y = 0; y < n; y++) for (int x = 0; x < n; x++)
            {
                float u = (x + 0.5f) / n * 2f - 1f, v = (y + 0.5f) / n * 2f - 1f, d = Mathf.Sqrt(u * u + v * v);
                float anel = Mathf.Clamp01((0.98f - d) / 0.02f) * Mathf.Clamp01((d - 0.86f) / 0.02f), dentro = d < 0.8f ? (Mathf.Repeat((u + v) * 4f, 1f) < 0.5f ? 0.42f : 0.16f) : 0f;
                alvo.SetPixel(x, y, new Color(1f, 1f, 1f, Mathf.Max(anel, dentro)));
            }
            alvo.Apply(true); return alvo;
        }

        public static Texture2D TexPoca()
        {
            if (poca != null) return poca;
            const int n = 128; poca = new Texture2D(n, n, TextureFormat.RGBA32, true) { wrapMode = TextureWrapMode.Clamp, name = "ITM_PocaTex" };
            for (int y = 0; y < n; y++) for (int x = 0; x < n; x++)
            {
                float u = (x + 0.5f) / n * 2f - 1f, v = (y + 0.5f) / n * 2f - 1f, ang = Mathf.Atan2(v, u);
                float r = 0.72f + 0.12f * Mathf.Sin(ang * 2f + 0.7f) + 0.08f * Mathf.Sin(ang * 3f + 2f) + 0.05f * Mathf.Sin(ang * 5f);
                float a = Mathf.Clamp01((r - Mathf.Sqrt(u * u + v * v)) / 0.08f);
                poca.SetPixel(x, y, new Color(1f, 1f, 1f, a));
            }
            poca.Apply(true); return poca;
        }
    }
}
