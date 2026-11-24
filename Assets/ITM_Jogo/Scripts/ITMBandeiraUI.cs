using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // V2.1 BANDEIRA AXADREZADA A ONDULAR (menu principal, lado esquerdo, atrás dos botões).
    // Malha da UI com 48x14 quadrados: cada vértice sobe/desce com duas ondas (como pano ao vento) e a cor escurece nas
    // "dobras" (sombreado pela inclinação da onda). As bordas desvanecem para não haver um corte duro no fundo.
    public class ITMBandeiraUI : MaskableGraphic
    {
        public int colunas = 48, linhas = 14;
        public float casas = 12f;           // quadrados do xadrez na largura
        public float amplitude = 22f;       // px
        public float velocidade = 2.2f;
        public Color corA = new Color(1f, 1f, 1f, 0.30f), corB = new Color(0.02f, 0.02f, 0.06f, 0.30f);
        static Texture2D tex;

        public override Texture mainTexture
        {
            get
            {
                if (tex == null)
                {
                    tex = new Texture2D(2, 2, TextureFormat.RGBA32, false);
                    tex.SetPixels(new[] { Color.white, Color.black, Color.black, Color.white });
                    tex.filterMode = FilterMode.Point; tex.wrapMode = TextureWrapMode.Repeat; tex.Apply();
                }
                return tex;
            }
        }

        void Update() { SetVerticesDirty(); }

        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear();
            Rect r = rectTransform.rect;
            float t = Application.isPlaying ? Time.unscaledTime * velocidade : 0f;
            float casasAlt = casas * (r.height / Mathf.Max(1f, r.width));
            for (int y = 0; y <= linhas; y++)
            for (int x = 0; x <= colunas; x++)
            {
                float u = x / (float)colunas, v = y / (float)linhas;
                // onda que corre da esquerda (o "mastro") para a direita, mais forte longe do mastro
                float fase = u * 7f - t + v * 1.3f;
                float onda = Mathf.Sin(fase) + 0.45f * Mathf.Sin(fase * 1.9f + 1.7f);
                float forca = Mathf.Lerp(0.25f, 1f, u);
                float dy = onda * amplitude * forca;
                float dx = Mathf.Cos(fase) * amplitude * 0.35f * forca;
                // sombreado: a derivada da onda dá a inclinação do pano
                float incl = Mathf.Cos(fase) + 0.85f * Mathf.Cos(fase * 1.9f + 1.7f);
                float luz = Mathf.Clamp01(0.78f + 0.22f * incl);
                // desvanece nas bordas (mais à direita e em cima/baixo)
                float a = Mathf.SmoothStep(0f, 1f, Mathf.Min(u * 6f, 1f)) * Mathf.SmoothStep(0f, 1f, Mathf.Min((1f - u) * 2.2f, 1f))
                        * Mathf.SmoothStep(0f, 1f, Mathf.Min(v * 5f, 1f)) * Mathf.SmoothStep(0f, 1f, Mathf.Min((1f - v) * 5f, 1f));
                Color c = color; c.r *= luz; c.g *= luz; c.b *= luz; c.a *= a;
                var vert = UIVertex.simpleVert;
                vert.position = new Vector3(r.xMin + u * r.width + dx, r.yMin + v * r.height + dy, 0f);
                vert.uv0 = new Vector2(u * casas * 0.5f, v * casasAlt * 0.5f);
                vert.color = c;
                vh.AddVert(vert);
            }
            int w = colunas + 1;
            for (int y = 0; y < linhas; y++)
            for (int x = 0; x < colunas; x++)
            {
                int i0 = y * w + x;
                vh.AddTriangle(i0, i0 + w, i0 + w + 1);
                vh.AddTriangle(i0, i0 + w + 1, i0 + 1);
            }
        }

        // cria a bandeira no "pai" (centro em x,y no ecrã de 1920x1080), rodada "graus"
        public static ITMBandeiraUI Criar(Transform pai, float x, float y, float largura, float altura, float graus, float alfa)
        {
            var go = new GameObject("BandeiraXadrez", typeof(RectTransform));
            go.transform.SetParent(pai, false);
            var b = go.AddComponent<ITMBandeiraUI>();
            b.raycastTarget = false;
            b.color = new Color(1f, 1f, 1f, alfa);
            ITMUI.PosC((RectTransform)go.transform, x, y, largura, altura);
            go.transform.localRotation = Quaternion.Euler(0f, 0f, graus);
            return b;
        }
    }
}
