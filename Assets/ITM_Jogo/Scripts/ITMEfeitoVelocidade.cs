using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // v0.9k FASE DE TESTE · EFEITO DE VELOCIDADE (como no Angry Birds Go), nos mapas de ponto A a ponto B.
    // Em vez de uma imagem fixa: dezenas de riscas finas e suaves que NASCEM perto do centro da visão e disparam
    // para as bordas, a alongar e a desvanecer (como partículas). Quanto mais depressa, mais riscas, mais rápidas e
    // mais compridas; com turbo ainda mais. Tudo desenhado em código (uma risca de 128x8 com as pontas suaves).
    public class ITMEfeitoVelocidade : MonoBehaviour
    {
        class Risca { public RectTransform rt; public RawImage img; public float ang, r, vida, dur, larg; public bool viva; }
        readonly List<Risca> riscas = new List<Risca>();
        RectTransform raiz;
        float intensidade, acumulado;
        static Texture2D tex;

        public static void Criar()
        {
            if (FindFirstObjectByType<ITMEfeitoVelocidade>() != null) return;
            var go = new GameObject("ITM Efeito Velocidade");
            var cv = go.AddComponent<Canvas>(); cv.renderMode = RenderMode.ScreenSpaceOverlay; cv.sortingOrder = 5;
            var e = go.AddComponent<ITMEfeitoVelocidade>();
            e.raiz = (RectTransform)go.transform;
            for (int i = 0; i < 70; i++)
            {
                var ri = new GameObject("Risca").AddComponent<RawImage>();
                ri.transform.SetParent(go.transform, false);
                ri.raycastTarget = false; ri.texture = Textura(); ri.color = new Color(1, 1, 1, 0);
                ri.rectTransform.pivot = new Vector2(0f, 0.5f);
                e.riscas.Add(new Risca { rt = ri.rectTransform, img = ri });
            }
        }

        // risca branca: transparente no início, forte ao meio, a esbater na ponta; macia em cima e em baixo
        static Texture2D Textura()
        {
            if (tex != null) return tex;
            const int W = 128, H = 8;
            tex = new Texture2D(W, H, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear, name = "ITM_Risca" };
            var px = new Color32[W * H];
            for (int y = 0; y < H; y++)
                for (int x = 0; x < W; x++)
                {
                    float u = x / (W - 1f), v = Mathf.Abs(y - (H - 1) / 2f) / (H / 2f);
                    float a = Mathf.SmoothStep(0f, 1f, u / 0.35f) * Mathf.SmoothStep(0f, 1f, (1f - u) / 0.15f) * (1f - v * v);
                    px[y * W + x] = new Color32(255, 255, 255, (byte)(a * 255));
                }
            tex.SetPixels32(px); tex.Apply();
            return tex;
        }

        void Update()
        {
            var pista = ITMPista.Atual;
            var k = pista != null ? pista.KartJogador : null;
            float alvo = 0f;
            if (k != null && k.Rigidbody != null && ITMPista.TempoCorrida > 0f && !pista.JogadorTerminou && !ITMPausa.Pausado)
            {
                float f = k.Rigidbody.linearVelocity.magnitude / Mathf.Max(1f, k.baseStats.TopSpeed);
                alvo = Mathf.Clamp01((f - 0.55f) / 0.4f) + (k.GetMaxSpeed() > k.baseStats.TopSpeed + 1.5f ? 0.6f : 0f);
            }
            float dt = Time.deltaTime;
            intensidade = Mathf.Lerp(intensidade, alvo, dt * 5f);
            Vector2 tam = raiz.rect.size; float meia = tam.magnitude * 0.5f;

            // nascem riscas novas (até ~90 por segundo no máximo)
            acumulado += intensidade * 90f * dt;
            while (acumulado >= 1f)
            {
                acumulado -= 1f;
                foreach (var r in riscas)
                {
                    if (r.viva) continue;
                    r.viva = true; r.vida = 0f; r.dur = Random.Range(0.18f, 0.32f);
                    r.ang = Random.Range(0f, 360f);
                    r.r = meia * Random.Range(0.28f, 0.5f);
                    r.larg = Random.Range(2f, 5f) * (tam.y / 1080f);
                    break;
                }
            }
            foreach (var r in riscas)
            {
                if (!r.viva) continue;
                r.vida += dt;
                float t = r.vida / r.dur;
                if (t >= 1f) { r.viva = false; r.img.color = new Color(1, 1, 1, 0); continue; }
                r.r += meia * (1.4f + intensidade) * dt;                       // dispara para fora
                float comp = meia * (0.12f + 0.25f * t) * (0.6f + 0.5f * intensidade);
                float a = Mathf.Sin(t * Mathf.PI) * Mathf.Clamp01(intensidade) * 0.55f;
                var dir = new Vector2(Mathf.Cos(r.ang * Mathf.Deg2Rad), Mathf.Sin(r.ang * Mathf.Deg2Rad));
                r.rt.anchoredPosition = dir * r.r;
                r.rt.sizeDelta = new Vector2(comp, r.larg);
                r.rt.localEulerAngles = new Vector3(0, 0, r.ang);
                r.img.color = new Color(1, 1, 1, a);
            }
        }
    }
}
