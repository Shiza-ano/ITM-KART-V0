using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // v0.9o: peças do ESTILO NOVO da interface (as mesmas do ecrã dos mapas, da janela das taças e do menu):
    // fundo azul-noite com o xadrez de corrida a deslizar, faixa da cor do ecrã, títulos amarelos com contorno.
    public static class ITMEstiloUI
    {
        // REMAKE: em vez do xadrez, FAIXAS na diagonal (asfalto com riscas de estrada) a deslizar
        static Texture2D texXadrez;
        public static Texture2D Xadrez()
        {
            if (texXadrez != null) return texXadrez;
            const int n = 32;
            texXadrez = new Texture2D(n, n, TextureFormat.RGBA32, false);
            var a = new Color(0.047f, 0.098f, 0.231f, 1f); var b = new Color(0.075f, 0.15f, 0.34f, 1f);   // 21/12: azul
            var px = new Color[n * n];
            for (int y = 0; y < n; y++) for (int x = 0; x < n; x++) px[y * n + x] = ((x + y) % n) < n / 4 ? b : a;
            texXadrez.SetPixels(px);
            texXadrez.filterMode = FilterMode.Bilinear; texXadrez.wrapMode = TextureWrapMode.Repeat; texXadrez.Apply();
            return texXadrez;
        }

        // fundo do ecrã inteiro (bloqueia os cliques de trás); cor = faixa diagonal de destaque
        public static RectTransform Fundo(Transform canvas, Color cor)
        {
            var f = ITMUI.Novo(canvas, "FundoNovo"); ITMUI.Encher(f); f.SetAsFirstSibling();
            var im = f.gameObject.AddComponent<Image>(); im.color = ITMUI.Hex("0A1638"); im.raycastTarget = true;
            var xr = ITMUI.Novo(f, "Xadrez"); xr.anchorMin = xr.anchorMax = new Vector2(0.5f, 0.5f); xr.sizeDelta = new Vector2(3200, 3200);
            xr.localRotation = Quaternion.Euler(0, 0, 14f);
            var raw = xr.gameObject.AddComponent<RawImage>(); raw.texture = Xadrez(); raw.raycastTarget = false;
            raw.uvRect = new Rect(0, 0, 3200f / 160f, 3200f / 160f);
            xr.gameObject.AddComponent<ITMXadrezMexe>();
            // faixa da cor do ecrã inclinada (a "estrada") com uma risca branca tracejada e uma 2.ª faixa fina coral
            var faixa = ITMUI.Img(f, "Faixa", null, new Color(cor.r, cor.g, cor.b, 0.9f));
            ITMUI.Local(faixa.rectTransform, 0, 455, 3200, 150); faixa.rectTransform.localRotation = Quaternion.Euler(0, 0, -6f);
            var fina = ITMUI.Img(f, "FaixaFina", null, new Color(1f, 0.54f, 0.17f, 0.85f));
            ITMUI.Local(fina.rectTransform, 0, -470, 3200, 26); fina.rectTransform.localRotation = Quaternion.Euler(0, 0, -6f);
            return f;
        }

        public static Text Titulo(Transform pai, string s, float cx, float cy, int tam = 60)
        {
            var t = ITMUI.Txt(pai, "Titulo", s, Mathf.Max(tam, ITMUI.TamanhoTitulo), ITMUI.Branco, TextAnchor.MiddleCenter);
            ITMUI.PosC(t.rectTransform, cx, cy, 1500, tam + 30); ITMUI.Sombra(t, ITMUI.AzulEscuro, 5f);
            return t;
        }

        // painel de conteúdo: azul-noite translúcido com a borda fina da cor do ecrã
        public static Image Painel(Transform pai, float x0, float y0, float x1, float y1, Color borda)
        {
            var p = ITMUI.Img(pai, "Painel", "Sprites/painel", new Color(ITMUI.Painel.r, ITMUI.Painel.g, ITMUI.Painel.b, 0.94f));
            ITMUI.Pos(p.rectTransform, x0, y0, x1, y1);
            ITMUI.Contorno(p, borda, 3f);
            var aresta = ITMUI.Img(p.transform, "Aresta", null, borda);   // REMAKE: aresta grossa da cor do ecrã à esquerda
            aresta.rectTransform.anchorMin = new Vector2(0, 0.08f); aresta.rectTransform.anchorMax = new Vector2(0, 0.92f);
            aresta.rectTransform.sizeDelta = new Vector2(8, 0); aresta.rectTransform.anchoredPosition = new Vector2(4, 0);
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
