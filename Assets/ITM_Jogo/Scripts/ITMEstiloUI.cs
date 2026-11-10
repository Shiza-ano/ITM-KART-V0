using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // v0.9o: peças do ESTILO NOVO da interface (as mesmas do ecrã dos mapas, da janela das taças e do menu):
    // fundo azul-noite com o xadrez de corrida a deslizar, faixa da cor do ecrã, títulos amarelos com contorno.
    public static class ITMEstiloUI
    {
        static Texture2D texXadrez;
        public static Texture2D Xadrez()
        {
            if (texXadrez != null) return texXadrez;
            texXadrez = new Texture2D(2, 2, TextureFormat.RGBA32, false);
            var a = new Color(0.10f, 0.13f, 0.40f, 1f); var b = new Color(0.07f, 0.09f, 0.31f, 1f);
            texXadrez.SetPixels(new[] { a, b, b, a });
            texXadrez.filterMode = FilterMode.Point; texXadrez.wrapMode = TextureWrapMode.Repeat; texXadrez.Apply();
            return texXadrez;
        }

        // fundo do ecrã inteiro (bloqueia os cliques de trás); cor = faixa diagonal de destaque
        public static RectTransform Fundo(Transform canvas, Color cor)
        {
            var f = ITMUI.Novo(canvas, "FundoNovo"); ITMUI.Encher(f); f.SetAsFirstSibling();
            var im = f.gameObject.AddComponent<Image>(); im.color = ITMUI.Hex("0d1140"); im.raycastTarget = true;
            var xr = ITMUI.Novo(f, "Xadrez"); xr.anchorMin = xr.anchorMax = new Vector2(0.5f, 0.5f); xr.sizeDelta = new Vector2(3200, 3200);
            xr.localRotation = Quaternion.Euler(0, 0, 14f);
            var raw = xr.gameObject.AddComponent<RawImage>(); raw.texture = Xadrez(); raw.raycastTarget = false;
            raw.uvRect = new Rect(0, 0, 3200f / 120f, 3200f / 120f);
            xr.gameObject.AddComponent<ITMXadrezMexe>();
            var faixa = ITMUI.Img(f, "Faixa", null, new Color(cor.r, cor.g, cor.b, 0.85f));
            ITMUI.Local(faixa.rectTransform, 0, 470, 3000, 120); faixa.rectTransform.localRotation = Quaternion.Euler(0, 0, -2f);
            return f;
        }

        public static Text Titulo(Transform pai, string s, float cx, float cy, int tam = 60)
        {
            var t = ITMUI.Txt(pai, "Titulo", s, tam, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(t.rectTransform, cx, cy, 1400, tam + 30); ITMUI.Contorno(t, ITMUI.AzulEscuro, 4f);
            return t;
        }

        // painel de conteúdo: azul-noite translúcido com a borda fina da cor do ecrã
        public static Image Painel(Transform pai, float x0, float y0, float x1, float y1, Color borda)
        {
            var p = ITMUI.Img(pai, "Painel", "Sprites/painel", new Color(0.04f, 0.06f, 0.22f, 0.9f));
            ITMUI.Pos(p.rectTransform, x0, y0, x1, y1);
            ITMUI.Contorno(p, borda, 4f);
            return p;
        }
    }

    public class ITMXadrezMexe : MonoBehaviour
    {
        RawImage r;
        void Start() { r = GetComponent<RawImage>(); }
        void Update()
        {
            if (r == null) return;
            var u = r.uvRect; u.x = Mathf.Repeat(Time.unscaledTime * 0.3f, 2f); u.y = Mathf.Repeat(Time.unscaledTime * 0.15f, 2f); r.uvRect = u;
        }
    }
}
