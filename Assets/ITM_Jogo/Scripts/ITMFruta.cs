using System.Collections.Generic;
using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // v0.9n APANHA-FRUTA (mapas A-B, sozinho): ao longo da descida há grupos de fruta (melancias, laranjas, maçãs e
    // cachos de uvas) em filas, ziguezagues e arcos. Passar por cima apanha-a (salta, faz "ding" e soma). No fim, as
    // estrelas: 1 = 40 %, 2 = 60 %, 3 = 80 % da fruta. A melhor marca de cada mapa fica guardada.
    public class ITMFruta : MonoBehaviour
    {
        public static ITMFruta Atual;
        public static int Apanhadas, Total;

        class Peca { public Transform t; public Vector3 base_; public float fase; public bool apanhada; public float morte; }
        readonly List<Peca> pecas = new List<Peca>();
        ITMPista pista;
        Text tCont;
        RectTransform caixa;
        readonly List<Image> estrelas = new List<Image>();
        float pulo;

        public static int Estrelas(int n, int total)
        {
            if (total <= 0) return 0;
            float f = n / (float)total;
            return f >= 0.8f ? 3 : f >= 0.6f ? 2 : f >= 0.4f ? 1 : 0;
        }
        public static int Melhor(string cena) { return PlayerPrefs.GetInt("ITM_Fruta_" + cena, 0); }
        public static bool Guardar(string cena, int n)
        {
            if (n <= Melhor(cena)) return false;
            PlayerPrefs.SetInt("ITM_Fruta_" + cena, n); PlayerPrefs.Save();
            return true;
        }

        public static void Criar(ITMPista p)
        {
            if (p == null || p.fimIdx <= 0 || p.pontos == null) return;
            var go = new GameObject("ITM_Fruta");
            var f = go.AddComponent<ITMFruta>();
            f.pista = p;
            Atual = f;
            Apanhadas = 0;
            f.Espalhar();
            f.MontarHUD();
        }

        static readonly Dictionary<Color, Material> mats = new Dictionary<Color, Material>();
        static Material Mat(Color c, float liso = 0.5f)
        {
            Material m;
            if (mats.TryGetValue(c, out m) && m != null) return m;
            m = ITMEstiloNovo.Toon(c, null, 0.05f, 0.012f, liso);
            mats[c] = m;
            return m;
        }

        Transform NovaFruta(int tipo, Vector3 pos)
        {
            var raiz = new GameObject("Fruta").transform;
            raiz.SetParent(transform, false);
            raiz.position = pos;
            System.Func<PrimitiveType, Vector3, Vector3, Color, Transform> forma = (pt, lp, esc, cor) =>
            {
                var g = GameObject.CreatePrimitive(pt);
                Destroy(g.GetComponent<Collider>());
                g.transform.SetParent(raiz, false); g.transform.localPosition = lp; g.transform.localScale = esc;
                g.GetComponent<Renderer>().sharedMaterial = Mat(cor);
                g.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                return g.transform;
            };
            switch (tipo)
            {
                case 0:   // melancia (verde com riscas)
                    forma(PrimitiveType.Sphere, Vector3.zero, new Vector3(1.5f, 1.25f, 1.25f), new Color(0.18f, 0.55f, 0.2f));
                    for (int k = -1; k <= 1; k++) forma(PrimitiveType.Sphere, new Vector3(k * 0.42f, 0, 0), new Vector3(0.18f, 1.27f, 1.27f), new Color(0.1f, 0.33f, 0.12f));
                    break;
                case 1:   // laranja
                    forma(PrimitiveType.Sphere, Vector3.zero, Vector3.one * 1.05f, new Color(1f, 0.55f, 0.08f));
                    forma(PrimitiveType.Sphere, new Vector3(0, 0.52f, 0), new Vector3(0.3f, 0.12f, 0.2f), new Color(0.3f, 0.65f, 0.2f));
                    break;
                case 2:   // maçã
                    forma(PrimitiveType.Sphere, Vector3.zero, new Vector3(1.05f, 0.95f, 1.05f), new Color(0.9f, 0.12f, 0.15f));
                    forma(PrimitiveType.Cylinder, new Vector3(0, 0.55f, 0), new Vector3(0.07f, 0.16f, 0.07f), new Color(0.35f, 0.22f, 0.1f));
                    forma(PrimitiveType.Sphere, new Vector3(0.16f, 0.62f, 0), new Vector3(0.3f, 0.08f, 0.16f), new Color(0.35f, 0.75f, 0.25f));
                    break;
                default:  // cacho de uvas
                    for (int k = 0; k < 7; k++)
                    {
                        float a = k * 2.4f, r = k == 0 ? 0f : 0.32f;
                        forma(PrimitiveType.Sphere, new Vector3(Mathf.Cos(a) * r, 0.25f - k * 0.08f, Mathf.Sin(a) * r), Vector3.one * 0.42f, new Color(0.5f, 0.2f, 0.65f));
                    }
                    forma(PrimitiveType.Cylinder, new Vector3(0, 0.55f, 0), new Vector3(0.06f, 0.14f, 0.06f), new Color(0.35f, 0.22f, 0.1f));
                    break;
            }
            return raiz;
        }

        void Espalhar()
        {
            var P = pista.pontos; var Wd = pista.larguras;
            int fim = Mathf.Min(pista.fimIdx, P.Length - 2);
            var rng = new System.Random(1234 + fim);
            int padrao = 0;
            for (int i = 50; i < fim - 20; i += 34)
            {
                Vector3 f = (P[i + 1] - P[i]); f.y = 0; f.Normalize();
                Vector3 d = new Vector3(f.z, 0, -f.x);
                float w = (Wd != null && i < Wd.Length ? Wd[i] : 10f) * 0.75f;
                int tipo = rng.Next(4);
                padrao = (padrao + 1 + rng.Next(2)) % 4;
                for (int k = 0; k < 5; k++)
                {
                    int j = Mathf.Min(fim - 1, i + k * 2);
                    Vector3 fj = P[Mathf.Min(j + 1, P.Length - 1)] - P[j]; fj.y = 0; fj.Normalize();
                    Vector3 dj = new Vector3(fj.z, 0, -fj.x);
                    float lat;
                    switch (padrao)
                    {
                        case 0: lat = 0f; break;                                         // fila no meio
                        case 1: lat = Mathf.Sin(k * 1.3f) * w; break;                     // ziguezague
                        case 2: lat = (k - 2) * w * 0.45f; break;                        // diagonal
                        default: lat = (rng.Next(2) == 0 ? -1f : 1f) * w * 0.7f; break;  // de lado (arriscado)
                    }
                    var pos = P[j] + dj * lat + Vector3.up * 1.4f;
                    var t = NovaFruta(tipo, pos);
                    pecas.Add(new Peca { t = t, base_ = pos, fase = (float)rng.NextDouble() * 6f });
                }
            }
            Total = pecas.Count;
        }

        void MontarHUD()
        {
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Fruta", 30, out cv);
            var c = ITMUI.Img(palco, "Caixa", "Sprites/pilula", new Color(0.07f, 0.09f, 0.29f, 0.8f));
            caixa = c.rectTransform; ITMUI.PosC(caixa, 1700, 170, 330, 80);
            var ic = ITMUI.Img(caixa, "Melancia", "Sprites/circulo", ITMUI.Hex("2e8b3a")); ITMUI.Local(ic.rectTransform, -120, 0, 62, 62);
            var pol = ITMUI.Img(ic.transform, "Polpa", "Sprites/circulo", ITMUI.Hex("ff4a5a")); ITMUI.Local(pol.rectTransform, 0, 0, 48, 48);
            tCont = ITMUI.Txt(caixa, "N", "", 44, Color.white, TextAnchor.MiddleLeft);
            ITMUI.Local(tCont.rectTransform, 40, 0, 220, 60); ITMUI.Contorno(tCont, ITMUI.AzulEscuro, 3f);
            for (int k = 0; k < 3; k++)
            {
                var e = ITMUI.Img(caixa, "Estrela" + k, "Sprites/circulo", ITMUI.Hex("3a3d64"));
                ITMUI.Local(e.rectTransform, -50 + k * 50, -58, 34, 34);
                ITMUI.Contorno(e, ITMUI.AzulEscuro, 2f);
                estrelas.Add(e);
            }
            Atualizar();
        }

        void Atualizar()
        {
            if (tCont == null) return;
            int e = Estrelas(Apanhadas, Total);
            tCont.text = Apanhadas + " / " + Total;
            for (int k = 0; k < estrelas.Count; k++) estrelas[k].color = k < e ? ITMUI.Amarelo : ITMUI.Hex("3a3d64");
        }

        void Update()
        {
            var k = pista != null ? pista.KartJogador : null;
            Vector3 kp = k != null ? k.transform.position : Vector3.one * 1e6f;
            float t = Time.time;
            for (int i = 0; i < pecas.Count; i++)
            {
                var p = pecas[i];
                if (p.t == null) continue;
                if (p.apanhada)
                {
                    // salta, cresce e desaparece
                    float u = (t - p.morte) / 0.35f;
                    if (u >= 1f) { Destroy(p.t.gameObject); p.t = null; continue; }
                    p.t.position = p.base_ + Vector3.up * (u * 4f);
                    p.t.localScale = Vector3.one * (1f + u * 0.8f) * (1f - u);
                    continue;
                }
                if ((p.base_ - kp).sqrMagnitude > 2500f) continue;   // só anima as que estão perto (50 m)
                p.t.position = p.base_ + Vector3.up * (Mathf.Sin(t * 3f + p.fase) * 0.25f);
                p.t.rotation = Quaternion.Euler(0, t * 90f + p.fase * 40f, 0);
                if ((p.base_ - kp).sqrMagnitude < 2.6f * 2.6f)
                {
                    p.apanhada = true; p.morte = t;
                    Apanhadas++;
                    ITMSons.Moeda();
                    pulo = 1f;
                    Atualizar();
                }
            }
            if (caixa != null)
            {
                pulo = Mathf.MoveTowards(pulo, 0f, Time.deltaTime * 4f);
                caixa.localScale = Vector3.one * (1f + pulo * 0.15f);
            }
        }
    }
}
