using System.Collections.Generic;
using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // v0.9n APANHA-FRUTA (mapas A-B, sozinho): ao longo da descida há grupos de fruta (melancias, laranjas, maçãs e
    // cachos de uvas) em filas, ziguezagues e arcos. Passar por cima apanha-a (salta, faz "ding" e soma). No fim, as
    // estrelas: 1 = 35 %, 2 = 55 %, 3 = 75 % da fruta. A melhor marca de cada mapa fica guardada.
    public class ITMFruta : MonoBehaviour
    {
        public static ITMFruta Atual;
        public static int Apanhadas, Total;

        // V2 APANHA-FRUTA MELHORADO: cada fruta dá um empurrãozinho de velocidade (como as moedas), COMBO por apanhar
        // seguidas (até 1,6 s entre frutas), FRUTA DOURADA rara (vale 3 e dá um turbo curto), FILA PERFEITA (+3 se
        // apanhares as 6 de uma fila) e um "ding" que sobe de tom com o combo.
        class Peca { public Transform t; public Vector3 base_; public float fase; public bool apanhada; public float morte; public int fila = -1; public bool ouro; public int valor = 1; }
        int combo, melhorCombo; float ultimaT = -9f;
        readonly Dictionary<int, int> filaFalta = new Dictionary<int, int>();
        Text tCombo; float comboMostrar;
        public static int MelhorCombo;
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
            return f >= 0.6f ? 3 : f >= 0.4f ? 2 : f >= 0.22f ? 1 : 0;   // v0.9o: estrelas a 22 / 40 / 60 % (eram 35/55/75: quase impossível)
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
            if (p == null || p.pontos == null) return;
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
                case 9:   // V2: fruta DOURADA (estrela de ouro a brilhar)
                    forma(PrimitiveType.Sphere, Vector3.zero, Vector3.one * 1.25f, new Color(1f, 0.82f, 0.2f));
                    forma(PrimitiveType.Sphere, Vector3.zero, Vector3.one * 1.7f, new Color(1f, 0.95f, 0.55f)).GetComponent<Renderer>().sharedMaterial = ITMEstiloNovo.Toon(new Color(1f, 0.9f, 0.4f), null, 1.2f, 0f, 0f);
                    for (int k = 0; k < 4; k++) forma(PrimitiveType.Cube, Vector3.zero, new Vector3(0.18f, 2.2f, 0.18f), new Color(1f, 0.95f, 0.6f)).localRotation = Quaternion.Euler(0, 0, k * 45f);
                    break;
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
            // v0.9o: no apanha-fruta não há moedas — cada moeda da pista passa a ser uma fruta
            foreach (var m in FindObjectsByType<ITMMoeda>(FindObjectsSortMode.InstanceID))
            {
                var pos = m.transform.position;
                var t = NovaFruta(Random.Range(0, 4), pos);
                pecas.Add(new Peca { t = t, base_ = pos, fase = Random.value * 6f });
                Destroy(m.gameObject);
            }
            // e filas DIREITAS bem distribuídas: 6 frutas de 4 em 4 m, a cada ~70 m, a alternar entre o meio,
            // a esquerda e a direita da estrada (a fila muda de faixa devagar, nunca aos saltos)
            var P = pista.pontos; var Wd = pista.larguras;
            int fim = pista.fimIdx > 0 ? Mathf.Min(pista.fimIdx, P.Length - 2) : P.Length - 2;   // V2.1: num circuito, uma volta
            float[] faixas = { 0f, -0.25f, 0f, 0.25f };   // v0.9o: filas mais perto do meio (antes iam quase à berma)
            int n = 0;
            for (int i = 60; i < fim - 30; i += 36, n++)
            {
                float lat0 = faixas[n % faixas.Length], lat1 = faixas[(n + 1) % faixas.Length];
                int tipo = n % 4;
                for (int k = 0; k < 6; k++)
                {
                    int j = Mathf.Min(fim - 1, i + k * 2);
                    Vector3 fj = P[Mathf.Min(j + 1, P.Length - 1)] - P[j]; fj.y = 0; fj.Normalize();
                    Vector3 dj = new Vector3(fj.z, 0, -fj.x);
                    float w = Wd != null && j < Wd.Length ? Wd[j] : 10f;
                    // nas curvas fortes a fila fica no meio (assim apanha-se sem sair da trajetória)
                    float lat = Mathf.Lerp(lat0, lat1, k / 5f * 0.5f) * w;
                    var pos = P[j] + dj * lat + Vector3.up * 1.3f;
                    if (Perto(pos, 3f)) continue;   // já há uma fruta (de uma moeda) aqui
                    bool ouro = k == 5 && n % 3 == 2;   // a última fruta de 1 fila em cada 3 é dourada
                    var t = NovaFruta(ouro ? 9 : tipo, pos);
                    pecas.Add(new Peca { t = t, base_ = pos, fase = k * 0.6f, fila = n, ouro = ouro, valor = ouro ? 3 : 1 });
                    filaFalta[n] = (filaFalta.ContainsKey(n) ? filaFalta[n] : 0) + 1;
                }
            }
            Total = 0; foreach (var q in pecas) Total += q.valor;
            combo = melhorCombo = 0; MelhorCombo = 0;
        }

        bool Perto(Vector3 p, float d)
        {
            foreach (var q in pecas) if ((q.base_ - p).sqrMagnitude < d * d) return true;
            return false;
        }

        void MontarHUD()
        {
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Fruta", 30, out cv);
            var c = ITMUI.Img(palco, "Caixa", "Sprites/pilula", new Color(0.07f, 0.09f, 0.29f, 0.8f));
            caixa = c.rectTransform; ITMUI.PosC(caixa, 1700, 170, 330, 80);
            var ic = ITMUI.Img(caixa, "Melancia", "Sprites/circulo", ITMUI.Hex("2e8b3a")); ITMUI.Local(ic.rectTransform, -120, 0, 62, 62);
            var pol = ITMUI.Img(ic.transform, "Polpa", "Sprites/circulo", ITMUI.Hex("ff4a5a")); ITMUI.Local(pol.rectTransform, 0, 0, 48, 48);
            tCombo = ITMUI.Txt(palco, "Combo", "", 54, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(tCombo.rectTransform, 1700, 260, 520, 70); ITMUI.Contorno(tCombo, ITMUI.AzulEscuro, 4f);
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

        void Apanhar(Peca p, ArcadeKart k, float t)
        {
            combo = t - ultimaT <= 1.6f ? combo + 1 : 1;
            ultimaT = t;
            melhorCombo = Mathf.Max(melhorCombo, combo); MelhorCombo = melhorCombo;
            int ganho = p.valor;
            Apanhadas += ganho;
            pulo = 1f;
            // velocidade: cada fruta dá o empurrão de uma moeda; a dourada dá 3 (turbo curto)
            var cond = k != null ? k.GetComponent<ITMConducao>() : null;
            if (cond != null) for (int i = 0; i < ganho; i++) cond.ApanhouMoeda();
            string msg = combo >= 3 ? "COMBO x" + combo + "!" : "";
            if (p.ouro) msg = "FRUTA DOURADA! +3";
            if (p.fila >= 0 && filaFalta.ContainsKey(p.fila))
            {
                filaFalta[p.fila]--;
                if (filaFalta[p.fila] == 0) { Apanhadas += 3; Total += 3; msg = "FILA PERFEITA! +3"; }   // o bónus não baixa a percentagem de ninguém
            }
            if (msg.Length > 0 && tCombo != null) { tCombo.text = msg; comboMostrar = 1.4f; }
            if (combo % 5 == 0 || p.ouro) ITMSons.Caixa();   // som só nos marcos (5, 10, 15...) e na dourada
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
                if ((p.base_ - kp).sqrMagnitude < 4f * 4f)   // v0.9o: íman de 4 m
                {
                    p.apanhada = true; p.morte = t;
                    Apanhar(p, k, t);
                }
            }
            if (tCombo != null)
            {
                comboMostrar -= Time.deltaTime;
                tCombo.color = new Color(tCombo.color.r, tCombo.color.g, tCombo.color.b, Mathf.Clamp01(comboMostrar * 2f));
                if (t - ultimaT > 1.6f) combo = 0;
            }
            if (caixa != null)
            {
                pulo = Mathf.MoveTowards(pulo, 0f, Time.deltaTime * 4f);
                caixa.localScale = Vector3.one * (1f + pulo * 0.15f);
            }
        }
    }
}
