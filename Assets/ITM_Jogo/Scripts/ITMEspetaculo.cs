using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // v0.9p ESPETÁCULO DA META (como no Angry Birds Go): ao cortar a meta saem FONTES DE FOGO DE ARTIFÍCIO dos dois lados
    // da estrada e rebentam fogos no céu (mais com melhor lugar). Feito com peças simples (sem sistemas de partículas).
    public class ITMFogosMeta : MonoBehaviour
    {
        class Faisca { public Transform t; public Vector3 v; public float vida, max, tam; }
        readonly List<Faisca> faiscas = new List<Faisca>();
        readonly List<Vector3> fontes = new List<Vector3>();
        static readonly Color[] Cores = { new Color(1f, 0.82f, 0.25f), new Color(1f, 0.5f, 0.15f), new Color(1f, 1f, 0.85f), new Color(1f, 0.3f, 0.35f), new Color(0.45f, 0.85f, 1f) };
        float t, dur = 4f, proxFonte, proxCeu;
        int fogosCeu;
        Vector3 frente, direita, origem;

        public static void Lancar(Transform kart, int lugar)
        {
            if (kart == null) return;
            var g = new GameObject("ITM Fogos da Meta");
            var f = g.AddComponent<ITMFogosMeta>();
            f.origem = kart.position;
            f.frente = Vector3.ProjectOnPlane(kart.forward, Vector3.up).normalized;
            f.direita = Vector3.Cross(Vector3.up, f.frente);
            f.fogosCeu = lugar <= 1 ? 7 : lugar <= 3 ? 4 : 1;
            for (int k = 0; k < 4; k++)
                foreach (float ld in new[] { -1f, 1f })
                    f.fontes.Add(f.origem + f.frente * (6f + k * 9f) + f.direita * ld * 10f);
        }

        void Faz(Vector3 p, Vector3 v, Color c, float vida, float tam)
        {
            var g = ITMPowerups.Peca(PrimitiveType.Cube, null, p, Vector3.one * tam, c, true);
            g.transform.rotation = Random.rotation;
            faiscas.Add(new Faisca { t = g.transform, v = v, vida = vida, max = vida, tam = tam });
        }

        void Update()
        {
            float dt = Time.deltaTime;
            t += dt;
            if (t < dur)
            {
                proxFonte -= dt;
                if (proxFonte <= 0f)
                {
                    proxFonte = 0.05f;
                    foreach (var p in fontes)
                        Faz(p, new Vector3(Random.Range(-1.5f, 1.5f), Random.Range(11f, 16f), Random.Range(-1.5f, 1.5f)), Cores[Random.Range(0, 3)], Random.Range(0.9f, 1.3f), 0.22f);
                }
                proxCeu -= dt;
                if (fogosCeu > 0 && proxCeu <= 0f)
                {
                    proxCeu = 0.45f; fogosCeu--;
                    var c = origem + frente * Random.Range(25f, 45f) + direita * Random.Range(-18f, 18f) + Vector3.up * Random.Range(20f, 30f);
                    var cor = Cores[Random.Range(0, Cores.Length)];
                    for (int i = 0; i < 28; i++) Faz(c, Random.onUnitSphere * Random.Range(9f, 13f), Color.Lerp(cor, Color.white, Random.value * 0.4f), Random.Range(1f, 1.5f), 0.35f);
                    ITMSons.Moeda();
                }
            }
            for (int i = faiscas.Count - 1; i >= 0; i--)
            {
                var f = faiscas[i];
                f.vida -= dt;
                if (f.vida <= 0f || f.t == null) { if (f.t != null) Destroy(f.t.gameObject); faiscas.RemoveAt(i); continue; }
                f.v += Vector3.down * 9f * dt; f.v *= 1f - 0.8f * dt;
                f.t.position += f.v * dt;
                f.t.localScale = Vector3.one * f.tam * Mathf.Clamp01(f.vida / f.max * 1.5f);
            }
            if (t > dur && faiscas.Count == 0) Destroy(gameObject);
        }

        void OnDestroy() { foreach (var f in faiscas) if (f.t != null) Destroy(f.t.gameObject); }
    }

    // v0.9p PRESENTE no fim de cada corrida (como no Angry Birds Go): uma caixa "TOCA PARA ABRIR!" que treme, rebenta e dá
    // moedas (mais com melhor lugar; às vezes sai DOURADO, que dá o triplo). G no teclado também abre.
    public class ITMPresente : MonoBehaviour
    {
        public static void Por(RectTransform palco, int lugar, float x, float y)
        {
            var b = ITMUI.Botao(palco, "Presente", null, new Color(0, 0, 0, 0), "", 0, Color.white, null);
            ITMUI.PosC((RectTransform)b.transform, x, y, 240, 260);
            var p = b.gameObject.AddComponent<ITMPresente>();
            p.lugar = lugar;
            b.onClick.AddListener(p.Abrir);
        }

        int lugar; bool aberto, dourado; float t;
        RectTransform caixa; Text balao;

        void Start()
        {
            dourado = Random.value < 0.08f;
            var rt = (RectTransform)transform;
            caixa = ITMUI.Novo(rt, "Caixa"); ITMUI.Local(caixa, 0, 20, 10, 10);
            Color c1 = dourado ? ITMUI.Hex("FFC93C") : ITMUI.Hex("E63946"), c2 = dourado ? ITMUI.Hex("FFF1B0") : ITMUI.Hex("3CC43A");
            var corpo = ITMUI.Img(caixa, "Corpo", null, c1); ITMUI.Local(corpo.rectTransform, 0, -20, 150, 120); ITMUI.Contorno(corpo, ITMUI.AzulEscuro, 4f);
            var tampa = ITMUI.Img(caixa, "Tampa", null, Color.Lerp(c1, Color.white, 0.15f)); ITMUI.Local(tampa.rectTransform, 0, 50, 172, 40); ITMUI.Contorno(tampa, ITMUI.AzulEscuro, 4f);
            var fv = ITMUI.Img(caixa, "FitaV", null, c2); ITMUI.Local(fv.rectTransform, 0, 0, 30, 160);
            var fh = ITMUI.Img(caixa, "FitaH", null, c2); ITMUI.Local(fh.rectTransform, 0, -20, 150, 26);
            foreach (float ld in new[] { -1f, 1f }) { var l = ITMUI.Img(caixa, "Laco", "Sprites/circulo", c2); ITMUI.Local(l.rectTransform, ld * 26, 84, 50, 36); ITMUI.Contorno(l, ITMUI.AzulEscuro, 3f); }
            balao = ITMUI.Txt(rt, "Balao", dourado ? "PRESENTE DOURADO!\nTOCA PARA ABRIR!" : "TOCA PARA ABRIR!", 26, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.Local(balao.rectTransform, 0, -110, 320, 70); ITMUI.Contorno(balao, ITMUI.AzulEscuro, 3f);
            rt.localScale = Vector3.zero;
        }

        public void Abrir() { if (!aberto) { aberto = true; t = 0f; ITMSons.Compra(); } }

        void Update()
        {
            t += Time.unscaledDeltaTime;
            var rt = (RectTransform)transform;
            if (!aberto)
            {
                rt.localScale = Vector3.one * Mathf.Min(1f, t / 0.35f) * (1f + 0.04f * Mathf.Sin(t * 5f));
                float treme = Mathf.Repeat(t, 2f) < 0.3f ? Mathf.Sin(t * 60f) * 8f : 0f;   // de 2 em 2 s dá um abanão a chamar
                caixa.localRotation = Quaternion.Euler(0, 0, treme);
                if (Input.GetKeyDown(KeyCode.G)) Abrir();
                return;
            }
            if (caixa != null)
            {
                if (t < 0.6f) { caixa.localRotation = Quaternion.Euler(0, 0, Mathf.Sin(t * 70f) * 14f * t / 0.6f); caixa.localScale = Vector3.one * (1f + t * 0.4f); return; }
                Destroy(caixa.gameObject); caixa = null;
                int n = lugar <= 1 ? Random.Range(40, 91) : lugar <= 3 ? Random.Range(25, 61) : Random.Range(10, 31);
                if (dourado) n *= 3;
                ITMLoja.Ganhar(n);
                ITMSons.Fanfarra();
                balao.text = "+" + n + " MOEDAS!"; balao.fontSize = 46;
                ITMUI.Local(balao.rectTransform, 0, 20, 360, 90);
                for (int i = 0; i < 14; i++)
                {
                    var m = ITMUI.Img(rt, "Moeda", "Sprites/circulo", ITMUI.Amarelo); ITMUI.Local(m.rectTransform, 0, 20, 34, 34);
                    m.gameObject.AddComponent<ITMVoarUI>().vel = new Vector2(Random.Range(-420f, 420f), Random.Range(300f, 700f));
                }
            }
            balao.rectTransform.localScale = Vector3.one * (1f + 0.25f * Mathf.Max(0f, 1f - (t - 0.6f) * 3f));
        }
    }

    // pecinha de UI que salta e cai (moedas do presente)
    public class ITMVoarUI : MonoBehaviour
    {
        public Vector2 vel; float vida = 1.2f;
        void Update()
        {
            float dt = Time.unscaledDeltaTime;
            vel += Vector2.down * 1500f * dt;
            var r = (RectTransform)transform; r.anchoredPosition += vel * dt;
            vida -= dt; if (vida <= 0f) Destroy(gameObject);
        }
    }

    // v0.9p ANÚNCIO DO PODER (como no Angry Birds Go): ao usar o poder, o ícone do piloto entra em grande com o nome do
    // poder, sai uma onda de choque à volta do kart e a câmara dá um abanão
    public class ITMPoderAnuncio : MonoBehaviour
    {
        RectTransform grupo; Transform onda; Renderer ondaR; Color cor; float t;

        public static void Mostrar(string icone, string nome, Transform kart, Color cor)
        {
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Poder", 40, out cv);
            var a = cv.gameObject.AddComponent<ITMPoderAnuncio>();
            a.cor = cor;
            a.grupo = ITMUI.PosC(ITMUI.Novo(palco, "Grupo"), 560, 330, 10, 10);
            var fita = ITMUI.Img(a.grupo, "Fita", "Sprites/pilula", new Color(0.07f, 0.09f, 0.29f, 0.85f));
            ITMUI.Local(fita.rectTransform, 190, 0, 560, 110);
            var ic = ITMUI.Img(a.grupo, "Icone", icone, Color.white); ic.preserveAspect = true;
            if (ic.sprite == null) ic.enabled = false;
            ITMUI.Local(ic.rectTransform, -60, 0, 200, 200);
            var tx = ITMUI.Txt(a.grupo, "Nome", nome + "!", 54, ITMUI.Amarelo, TextAnchor.MiddleLeft);
            ITMUI.Local(tx.rectTransform, 250, 0, 520, 100); ITMUI.Contorno(tx, ITMUI.AzulEscuro, 4f);
            tx.resizeTextForBestFit = true; tx.resizeTextMinSize = 26; tx.resizeTextMaxSize = 54;
            if (kart != null)
            {
                var g = ITMPowerups.Peca(PrimitiveType.Cylinder, null, kart.position + Vector3.up * 0.3f, new Vector3(1f, 0.02f, 1f), new Color(cor.r, cor.g, cor.b, 0.6f), true);
                a.onda = g.transform; a.ondaR = g.GetComponent<Renderer>();
            }
            ITMCamaraColisao.Abanar(0.3f);
        }

        void Update()
        {
            t += Time.deltaTime;
            float u = Mathf.Clamp01(t / 0.25f);
            float e = 1f + 2.2f * Mathf.Pow(u - 1f, 3f) + 1.2f * Mathf.Pow(u - 1f, 2f);
            float sai = Mathf.Clamp01((t - 1.0f) / 0.25f);
            grupo.localScale = Vector3.one * e * (1f - sai);
            grupo.localRotation = Quaternion.Euler(0, 0, Mathf.Lerp(-8f, 0f, u));
            if (onda != null)
            {
                float k = Mathf.Clamp01(t / 0.55f);
                onda.localScale = new Vector3(2f + 22f * k, 0.02f, 2f + 22f * k);
                ITMPowerups.CorTransp(ondaR, new Color(cor.r, cor.g, cor.b, 0.6f * (1f - k)));
                if (k >= 1f) { Destroy(onda.gameObject); onda = null; }
            }
            if (t > 1.3f) { if (onda != null) Destroy(onda.gameObject); Destroy(gameObject); }
        }
    }
}
