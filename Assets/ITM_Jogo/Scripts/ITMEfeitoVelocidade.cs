using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // v0.9j FASE DE TESTE · EFEITO DE VELOCIDADE (como no Angry Birds Go), nos mapas de ponto A a ponto B:
    // riscas brancas a fugir para as bordas do ecrã, que aparecem a partir de ~65 % da velocidade máxima e ficam
    // mais fortes perto do máximo e com turbo. A textura é desenhada aqui (sem ficheiros).
    public class ITMEfeitoVelocidade : MonoBehaviour
    {
        RawImage img;
        float alfa;
        static Texture2D tex;

        public static void Criar()
        {
            if (FindObjectOfType<ITMEfeitoVelocidade>() != null) return;
            var go = new GameObject("ITM Efeito Velocidade");
            var cv = go.AddComponent<Canvas>(); cv.renderMode = RenderMode.ScreenSpaceOverlay; cv.sortingOrder = 5;
            var e = go.AddComponent<ITMEfeitoVelocidade>();
            var ri = new GameObject("Riscas").AddComponent<RawImage>();
            ri.transform.SetParent(go.transform, false);
            var rt = ri.rectTransform; rt.anchorMin = Vector2.zero; rt.anchorMax = Vector2.one; rt.offsetMin = rt.offsetMax = Vector2.zero;
            ri.raycastTarget = false; ri.texture = Textura(); ri.color = new Color(1, 1, 1, 0);
            e.img = ri;
        }

        static Texture2D Textura()
        {
            if (tex != null) return tex;
            const int N = 256;   // pequena: gera-se num instante
            tex = new Texture2D(N, N, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, name = "ITM_RiscasVelocidade" };
            var px = new Color32[N * N];
            var rng = new System.Random(7);
            int riscas = 70;
            var ang = new float[riscas]; var larg = new float[riscas]; var ini = new float[riscas];
            for (int k = 0; k < riscas; k++) { ang[k] = (float)(rng.NextDouble() * Mathf.PI * 2); larg[k] = 0.004f + (float)rng.NextDouble() * 0.01f; ini[k] = 0.55f + (float)rng.NextDouble() * 0.3f; }
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N; x++)
                {
                    float dx = (x - N / 2f) / (N / 2f), dy = (y - N / 2f) / (N / 2f);
                    float r = Mathf.Sqrt(dx * dx + dy * dy), a = Mathf.Atan2(dy, dx);
                    float v = 0f;
                    for (int k = 0; k < riscas; k++)
                    {
                        float d = Mathf.Abs(Mathf.DeltaAngle(a * Mathf.Rad2Deg, ang[k] * Mathf.Rad2Deg)) * Mathf.Deg2Rad;
                        if (d < larg[k] && r > ini[k]) v = Mathf.Max(v, (1f - d / larg[k]) * Mathf.Clamp01((r - ini[k]) / 0.25f));
                    }
                    px[y * N + x] = new Color32(255, 255, 255, (byte)(v * 200));
                }
            tex.SetPixels32(px); tex.Apply();
            return tex;
        }

        void Update()
        {
            var pista = ITMPista.Atual;
            var k = pista != null ? pista.KartJogador : null;
            float alvo = 0f;
            if (k != null && k.Rigidbody != null && ITMPista.TempoCorrida > 0f && !pista.JogadorTerminou)
            {
                float f = k.Rigidbody.velocity.magnitude / Mathf.Max(1f, k.baseStats.TopSpeed);
                alvo = Mathf.Clamp01((f - 0.65f) / 0.35f) * 0.75f + (k.GetMaxSpeed() > k.baseStats.TopSpeed + 1.5f ? 0.25f : 0f);
            }
            alfa = Mathf.Lerp(alfa, alvo, Time.deltaTime * 6f);
            img.color = new Color(1, 1, 1, alfa);
            // tremido leve e riscas a "rodar" um pouco, para parecerem a passar
            float t = Time.time * 40f;
            img.rectTransform.localScale = Vector3.one * (1.05f + Mathf.PerlinNoise(t * 0.05f, 0f) * 0.08f);
            img.rectTransform.localEulerAngles = new Vector3(0, 0, (Mathf.PerlinNoise(0f, t * 0.03f) - 0.5f) * 6f);
        }
    }
}
