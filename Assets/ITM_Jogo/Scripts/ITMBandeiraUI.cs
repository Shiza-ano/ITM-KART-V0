using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // V2.1 BANDEIRA AXADREZADA A ONDULAR (menu principal, lado esquerdo, atrás do logo e dos botões).
    // Feita com tiras verticais (RawImage normais, por isso aparece sempre): cada tira mostra uma fatia do xadrez, sobe e
    // desce com uma onda que corre do "mastro" (esquerda) para a ponta, e escurece/clareia com a inclinação do pano.
    // As tiras das pontas e as de cima/baixo desvanecem para não haver corte duro no fundo.
    public class ITMBandeiraUI : MonoBehaviour
    {
        public int tiras = 44;
        public float casas = 11f;          // quadrados do xadrez na largura
        public float amplitude = 26f;      // px
        public float velocidade = 2.4f;
        public float alfa = 0.4f;
        RawImage[] fatias; RectTransform[] rts; float largura, altura;
        static Texture2D tex;

        static Texture2D Xadrez()
        {
            if (tex != null) return tex;
            tex = new Texture2D(2, 2, TextureFormat.RGBA32, false);
            var b = new Color(1f, 1f, 1f, 1f); var p = new Color(0.03f, 0.03f, 0.08f, 1f);
            tex.SetPixels(new[] { b, p, p, b });
            tex.filterMode = FilterMode.Point; tex.wrapMode = TextureWrapMode.Repeat; tex.Apply();
            return tex;
        }

        public static ITMBandeiraUI Criar(Transform pai, float x, float y, float largura, float altura, float graus, float alfa)
        {
            var raiz = ITMUI.Novo(pai, "BandeiraXadrez");
            ITMUI.PosC(raiz, x, y, largura, altura);
            raiz.localRotation = Quaternion.Euler(0f, 0f, graus);
            var b = raiz.gameObject.AddComponent<ITMBandeiraUI>();
            b.alfa = alfa; b.largura = largura; b.altura = altura;
            b.Montar();
            return b;
        }

        void Montar()
        {
            fatias = new RawImage[tiras]; rts = new RectTransform[tiras];
            float sw = largura / tiras;
            float casasAlt = casas * altura / Mathf.Max(1f, largura);
            for (int i = 0; i < tiras; i++)
            {
                var rt = ITMUI.Novo(transform, "Tira" + i);
                rt.anchorMin = rt.anchorMax = new Vector2(0.5f, 0.5f); rt.pivot = new Vector2(0.5f, 0.5f);
                rt.sizeDelta = new Vector2(sw + 1f, altura);
                var ri = rt.gameObject.AddComponent<RawImage>();
                ri.texture = Xadrez(); ri.raycastTarget = false;
                float u0 = i / (float)tiras, u1 = (i + 1) / (float)tiras;
                ri.uvRect = new Rect(u0 * casas * 0.5f, 0f, (u1 - u0) * casas * 0.5f, casasAlt * 0.5f);
                fatias[i] = ri; rts[i] = rt;
            }
            Atualizar();
        }

        void Update() { Atualizar(); }

        void Atualizar()
        {
            if (fatias == null) return;
            float t = Time.unscaledTime * velocidade;
            float sw = largura / tiras;
            for (int i = 0; i < tiras; i++)
            {
                float u = (i + 0.5f) / tiras;
                float fase = u * 7f - t;
                float onda = Mathf.Sin(fase) + 0.4f * Mathf.Sin(fase * 1.9f + 1.7f);
                float forca = Mathf.Lerp(0.2f, 1f, u);
                float incl = Mathf.Cos(fase) + 0.76f * Mathf.Cos(fase * 1.9f + 1.7f);
                float luz = Mathf.Clamp01(0.8f + 0.2f * incl);
                // borda da direita quase nítida, como na maquete
                float a = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((1f - u) * 7f));   // o mastro fica fora do ecrã; só a ponta desvanece (pouco)
                rts[i].anchoredPosition = new Vector2(-largura * 0.5f + (i + 0.5f) * sw, onda * amplitude * forca);
                rts[i].localRotation = Quaternion.Euler(0f, 0f, -incl * 2.5f * forca);
                fatias[i].color = new Color(luz, luz, luz, alfa * a);
            }
        }
    }
}
