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
        // V2.1j: pontos à AB Go (100 por fruta, 300 a dourada) com MULTIPLICADOR pelo combo: x2 aos 10, x3 aos 20, x4 aos 30, x5 aos 40
        int pontos; float pontosMostrados;
        int Multi { get { return Mathf.Clamp(1 + combo / 10, 1, 5); } }
        public static int Pontos;
        // pedaços de fruta e sumo a voar quando se apanha
        class Pedaco { public Transform t; public Vector3 v; public float vida; }
        readonly List<Pedaco> pedacos = new List<Pedaco>();
        Image salpico; float salpicoT;
        RectTransform barra, barraCheia; Text tPontos;
        static Color CorFruta(Peca p)
        {
            if (p.ouro) return new Color(1f, 0.85f, 0.25f);
            var r = p.t != null ? p.t.GetComponentInChildren<Renderer>() : null;
            return r != null && r.sharedMaterial != null && r.sharedMaterial.HasProperty("_BaseColor") ? r.sharedMaterial.GetColor("_BaseColor") : new Color(1f, 0.3f, 0.3f);
        }
        void Sumo(Peca p)
        {
            var c = CorFruta(p);
            // polpa por dentro (melancia = vermelho, o resto = a cor da fruta)
            var polpa = c.g > 0.45f && c.r < 0.3f ? new Color(1f, 0.3f, 0.35f) : Color.Lerp(c, Color.white, 0.25f);
            for (int k = 0; k < 7; k++)
            {
                var g = GameObject.CreatePrimitive(k % 2 == 0 ? PrimitiveType.Cube : PrimitiveType.Sphere);
                Destroy(g.GetComponent<Collider>());
                g.transform.SetParent(transform, false);
                g.transform.position = p.base_ + Random.insideUnitSphere * 0.4f;
                g.transform.localScale = Vector3.one * Random.Range(0.25f, 0.5f);
                g.transform.rotation = Random.rotation;
                var rr = g.GetComponent<Renderer>(); rr.sharedMaterial = Mat(k < 4 ? polpa : c); rr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                var v = Random.insideUnitSphere * 7f; v.y = Mathf.Abs(v.y) + 5f;
                pedacos.Add(new Pedaco { t = g.transform, v = v, vida = 0.7f });
            }
            if (salpico != null) { salpico.color = new Color(polpa.r, polpa.g, polpa.b, 0.38f); salpicoT = 0.35f; salpico.rectTransform.anchoredPosition = new Vector2(Random.Range(-500f, 500f), Random.Range(-200f, 160f)); salpico.rectTransform.localRotation = Quaternion.Euler(0, 0, Random.Range(0f, 360f)); }
        }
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
                t.localScale = Vector3.one * 1.3f;
                pecas.Add(new Peca { t = t, base_ = pos, fase = Random.value * 6f });
                Destroy(m.gameObject);
            }
            // V2.1j TRILHOS DE FRUTA à Angry Birds Go: em vez de grupos de 6 a cada 72 m, "cobras" de fruta quase seguidas
            // (uma a cada 4 m, 18 a 34 frutas por trilho) que ondulam devagar de um lado para o outro da estrada — ensinam a
            // trajetória e dão aquele ritmo de apanhar sem parar. Nas curvas fortes o trilho encosta ao meio. Entre trilhos
            // há uma folga de ~50 m. A última fruta de cada trilho é DOURADA. Trilho apanhado inteiro = TRILHO PERFEITO.
            var P = pista.pontos; var Wd = pista.larguras;
            int fim = pista.fimIdx > 0 ? Mathf.Min(pista.fimIdx, P.Length - 2) : P.Length - 2;   // num circuito, uma volta
            int n = 0, i0 = 40;
            while (i0 < fim - 30)
            {
                int comp = 18 + (n * 7) % 17;                       // 18..34 frutas
                float fase = n * 1.9f, amp = n % 3 == 0 ? 0.12f : 0.3f;
                int tipo = n % 4;
                for (int k = 0; k < comp; k++)
                {
                    int jj = i0 + k * 2;
                    if (jj >= fim - 4) break;
                    Vector3 fj = P[Mathf.Min(jj + 1, P.Length - 1)] - P[jj]; fj.y = 0; fj.Normalize();
                    Vector3 fj2 = P[Mathf.Min(jj + 8, P.Length - 1)] - P[Mathf.Min(jj + 7, P.Length - 1)]; fj2.y = 0; fj2.Normalize();
                    float curva = Mathf.Clamp01(Vector3.Angle(fj, fj2) / 25f);   // 0 = reta, 1 = curva forte
                    Vector3 dj = new Vector3(fj.z, 0, -fj.x);
                    float w = Wd != null && jj < Wd.Length ? Wd[jj] : 10f;
                    float lat = Mathf.Sin(fase + k * 0.22f) * amp * (1f - curva * 0.8f) * w;
                    var pos = P[jj] + dj * lat + Vector3.up * 1.5f;
                    if (Perto(pos, 2.5f)) continue;
                    bool ouro = k == comp - 1;
                    var t = NovaFruta(ouro ? 9 : (k % 6 == 5 ? (tipo + 1) % 4 : tipo), pos);
                    t.localScale = Vector3.one * (ouro ? 1.5f : 1.45f);   // fruta GRANDE (como no AB Go)
                    pecas.Add(new Peca { t = t, base_ = pos, fase = k * 0.35f, fila = n, ouro = ouro, valor = ouro ? 3 : 1 });
                    filaFalta[n] = (filaFalta.ContainsKey(n) ? filaFalta[n] : 0) + 1;
                }
                i0 += comp * 2 + 25; n++;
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
            var c = ITMUI.Img(palco, "Caixa", "Sprites/pilula", new Color(0.071f, 0.078f, 0.165f, 0.8f));
            caixa = c.rectTransform; ITMUI.PosC(caixa, 1700, 170, 330, 80);
            var ic = ITMUI.Img(caixa, "Melancia", "Sprites/circulo", ITMUI.Hex("2e8b3a")); ITMUI.Local(ic.rectTransform, -120, 0, 62, 62);
            var pol = ITMUI.Img(ic.transform, "Polpa", "Sprites/circulo", ITMUI.Hex("ff4a5a")); ITMUI.Local(pol.rectTransform, 0, 0, 48, 48);
            tCombo = ITMUI.Txt(palco, "Combo", "", 54, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(tCombo.rectTransform, 1700, 260, 520, 70); ITMUI.Contorno(tCombo, ITMUI.AzulEscuro, 4f);
            tCont = ITMUI.Txt(caixa, "N", "", 44, Color.white, TextAnchor.MiddleLeft);
            ITMUI.Local(tCont.rectTransform, 40, 0, 220, 60); ITMUI.Contorno(tCont, ITMUI.AzulEscuro, 3f);
            for (int k = 0; k < 3; k++)
            {
                var e = ITMUI.Img(caixa, "Estrela" + k, "Sprites/circulo", ITMUI.Hex("3B4175"));
                ITMUI.Local(e.rectTransform, -50 + k * 50, -58, 34, 34);
                ITMUI.Contorno(e, ITMUI.AzulEscuro, 2f);
                estrelas.Add(e);
            }
            // V2.1j: barra de progresso no topo (como no AB Go) com as marcas das 3 estrelas e os PONTOS à direita
            var bf = ITMUI.Img(palco, "Barra", "Sprites/pilula", new Color(0.071f, 0.078f, 0.165f, 0.85f)); barra = bf.rectTransform;
            ITMUI.PosC(barra, 960, 46, 900, 34); ITMUI.Contorno(bf, ITMUI.AzulEscuro, 3f);
            var bc = ITMUI.Img(barra, "Cheia", "Sprites/pilula", ITMUI.Hex("ff4a5a")); barraCheia = bc.rectTransform;
            barraCheia.anchorMin = new Vector2(0, 0); barraCheia.anchorMax = new Vector2(0, 1); barraCheia.pivot = new Vector2(0, 0.5f);
            barraCheia.anchoredPosition = new Vector2(4, 0); barraCheia.sizeDelta = new Vector2(0, -8);
            foreach (float f in new[] { 0.22f, 0.4f, 0.6f })
            {
                var m = ITMUI.Txt(barra, "Marca", "★", 40, ITMUI.Amarelo, TextAnchor.MiddleCenter); ITMUI.Local(m.rectTransform, -450 + 900 * f, 0, 50, 50); ITMUI.Contorno(m, ITMUI.AzulEscuro, 3f);
            }
            tPontos = ITMUI.Txt(palco, "Pontos", "0", 52, Color.white, TextAnchor.MiddleRight);
            ITMUI.PosC(tPontos.rectTransform, 1700, 100, 400, 64); ITMUI.Contorno(tPontos, ITMUI.AzulEscuro, 4f);
            // salpico de sumo no ecrã (aparece e some)
            salpico = ITMUI.Img(palco, "Salpico", "Sprites/circulo", new Color(1, 0.3f, 0.3f, 0)); ITMUI.PosC(salpico.rectTransform, 960, 540, 420, 300); salpico.raycastTarget = false;
            Atualizar();
        }

        void Apanhar(Peca p, ArcadeKart k, float t)
        {
            combo = t - ultimaT <= 2.2f ? combo + 1 : 1;   // V2.1j: trilhos seguidos — até 2,2 s entre frutas
            ultimaT = t;
            melhorCombo = Mathf.Max(melhorCombo, combo); MelhorCombo = melhorCombo;
            int ganho = p.valor;
            Apanhadas += ganho;
            pontos += (p.ouro ? 300 : 100) * Multi;
            Sumo(p);
            pulo = 1f;
            // velocidade: cada fruta dá o empurrão de uma moeda; a dourada dá 3 (turbo curto)
            var cond = k != null ? k.GetComponent<ITMConducao>() : null;
            if (cond != null) for (int i = 0; i < ganho; i++) cond.ApanhouMoeda();
            string msg = combo >= 5 ? "x" + Multi + "  COMBO " + combo + "!" : "";
            if (p.ouro) msg = "FRUTA DOURADA! +3";
            if (p.fila >= 0 && filaFalta.ContainsKey(p.fila))
            {
                filaFalta[p.fila]--;
                if (filaFalta[p.fila] == 0) { Apanhadas += 3; Total += 3; msg = "TRILHO PERFEITO! +3"; pontos += 500 * Multi; }   // o bónus não baixa a percentagem de ninguém
            }
            if (msg.Length > 0 && tCombo != null) { tCombo.text = msg; comboMostrar = 1.4f; }
            if (ITMPista.EJogador(k)) ITMSons.Fruta(combo);   // V2.1r: cada fruta faz um "bloop" que sobe com o combo
            if (combo % 5 == 0 || p.ouro) ITMSons.Caixa();   // e um brilho nos marcos (5, 10, 15...) e na dourada
            Atualizar();
        }

        void Atualizar()
        {
            if (tCont == null) return;
            int e = Estrelas(Apanhadas, Total);
            tCont.text = Apanhadas + " / " + Total;
            if (barraCheia != null && Total > 0) barraCheia.sizeDelta = new Vector2(Mathf.Clamp01(Apanhadas / (float)Total) * 892f, -8);
            for (int k = 0; k < estrelas.Count; k++) estrelas[k].color = k < e ? ITMUI.Amarelo : ITMUI.Hex("3B4175");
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
                float d2 = (p.base_ - kp).sqrMagnitude;
                bool ver = d2 < 160f * 160f;                          // V2.1j: só se desenham as frutas a menos de 160 m (desempenho)
                if (p.t.gameObject.activeSelf != ver) p.t.gameObject.SetActive(ver);
                if (d2 > 2500f) continue;   // só anima as que estão perto (50 m)
                p.t.position = p.base_ + Vector3.up * (Mathf.Sin(t * 3f + p.fase) * 0.25f);
                p.t.rotation = Quaternion.Euler(0, t * 90f + p.fase * 40f, 0);
                if (d2 < 4.5f * 4.5f)   // V2.1j: íman de 4,5 m (fruta maior)
                {
                    p.apanhada = true; p.morte = t;
                    Apanhar(p, k, t);
                }
            }
            if (tCombo != null)
            {
                comboMostrar -= Time.deltaTime;
                tCombo.color = new Color(tCombo.color.r, tCombo.color.g, tCombo.color.b, Mathf.Clamp01(comboMostrar * 2f));
                if (t - ultimaT > 2.2f) combo = 0;
            }
            for (int i = pedacos.Count - 1; i >= 0; i--)
            {
                var q = pedacos[i];
                q.vida -= Time.deltaTime;
                if (q.vida <= 0f || q.t == null) { if (q.t != null) Destroy(q.t.gameObject); pedacos.RemoveAt(i); continue; }
                q.v += Vector3.down * 18f * Time.deltaTime;
                q.t.position += q.v * Time.deltaTime;
                q.t.Rotate(400f * Time.deltaTime, 300f * Time.deltaTime, 0);
                q.t.localScale *= 1f - Time.deltaTime * 1.2f;
            }
            if (salpico != null && salpicoT > 0f)
            {
                salpicoT -= Time.deltaTime;
                var sc = salpico.color; sc.a = Mathf.Clamp01(salpicoT / 0.35f) * 0.38f; salpico.color = sc;
                salpico.rectTransform.localScale = Vector3.one * (1.25f - salpicoT);
            }
            Pontos = pontos;
            if (tPontos != null)
            {
                pontosMostrados = Mathf.MoveTowards(pontosMostrados, pontos, Mathf.Max(400f, (pontos - pontosMostrados) * 6f) * Time.deltaTime);
                tPontos.text = Mathf.RoundToInt(pontosMostrados).ToString("#,0").Replace(",", " ") + (Multi > 1 ? "  <color=#FFD23F>x" + Multi + "</color>" : "");
            }
            if (caixa != null)
            {
                pulo = Mathf.MoveTowards(pulo, 0f, Time.deltaTime * 4f);
                caixa.localScale = Vector3.one * (1f + pulo * 0.15f);
            }
        }
    }
}
