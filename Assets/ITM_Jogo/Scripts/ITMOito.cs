using System.Collections.Generic;
using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // v0.9p "PARA O 8" (pedidos da simulação dos 100): ranking dos recordes do contra-relógio, minimapa nas corridas de
    // voltas e a legenda das teclas nas primeiras corridas.

    // RECORDES: os 3 melhores tempos de cada mapa (os teus e os dos fantasmas de amigos), num ecrã só
    public class ITMRecordesEcra : MonoBehaviour
    {
        public static void Abrir()
        {
            if (FindObjectOfType<ITMRecordesEcra>() != null) return;
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Recordes", 60, out cv);
            cv.gameObject.AddComponent<ITMRecordesEcra>();
            var esc = ITMUI.Img(palco, "Fundo", null, new Color(0.03f, 0.04f, 0.15f, 0.94f)); ITMUI.Encher(esc.rectTransform);
            var t = ITMUI.Txt(palco, "T", "RECORDES DO CONTRA-RELÓGIO", 56, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(t.rectTransform, 960, 70, 1600, 80); ITMUI.Contorno(t, ITMUI.AzulEscuro, 4f);
            var lista = new List<ITMMapas.Mapa>();
            foreach (var m in ITMMapas.Lista) if (!m.emBreve && !string.IsNullOrEmpty(m.cena)) lista.Add(m);
            int porColuna = Mathf.CeilToInt(lista.Count / 2f);
            for (int i = 0; i < lista.Count; i++)
            {
                var m = lista[i];
                float x = i < porColuna ? 500 : 1420, y = 160 + (i % porColuna) * (860f / Mathf.Max(1, porColuna));
                var recs = ITMContraRelogio.Recordes(m.cena);
                var linha = ITMUI.Img(palco, "L" + i, "Sprites/pilula", new Color(1, 1, 1, i % 2 == 0 ? 0.07f : 0.03f));
                ITMUI.PosC(linha.rectTransform, x, y + 20, 880, 52);
                var n = ITMUI.Txt(linha.transform, "N", m.nome, 24, m.ab ? ITMUI.Hex("7FE7FF") : Color.white, TextAnchor.MiddleLeft);
                ITMUI.Local(n.rectTransform, -200, 0, 440, 44);
                string tempos = "";
                for (int k = 0; k < 3; k++)
                    tempos += k < recs.Count ? (k > 0 ? "   " : "") + "<color=#" + (k == 0 ? "FFD23F" : k == 1 ? "D6DCE6" : "D08A4A") + ">" + (k + 1) + ".º</color> " + Formato(recs[k].tempo) + " " + Curto(recs[k].nome) : "";
                var tt = ITMUI.Txt(linha.transform, "R", recs.Count == 0 ? "<color=#8890B0>sem tempos ainda</color>" : tempos, 20, Color.white, TextAnchor.MiddleRight);
                ITMUI.Local(tt.rectTransform, 210, 0, 440, 44);
            }
            var b = ITMUI.Botao(palco, "Fechar", "Sprites/hexagono", ITMUI.Laranja, "FECHAR", 34, ITMUI.AzulEscuro, () => Destroy(cv.gameObject));
            ITMUI.PosC((RectTransform)b.transform, 960, 1030, 300, 70);
        }

        static string Curto(string s) { s = string.IsNullOrEmpty(s) ? "-" : s; return s.Length > 9 ? s.Substring(0, 9) : s; }
        public static string Formato(float s) { int m = (int)(s / 60f); return m + ":" + (s - m * 60f).ToString("00.00"); }

        void Update() { if (Input.GetKeyDown(KeyCode.Escape)) Destroy(gameObject); }
    }

    // MINIMAPA (só nas corridas de voltas, um jogador): o traçado em pontinhos e um ponto por kart
    public class ITMMinimapa : MonoBehaviour
    {
        ITMPista pista; RectTransform caixa;
        readonly Dictionary<ArcadeKart, RectTransform> pontos = new Dictionary<ArcadeKart, RectTransform>();
        Vector2 mn, mx; float esc;
        const float Tam = 250f;

        public static void Criar(ITMPista p)
        {
            if (p == null || p.pontos == null || p.pontos.Length < 20 || p.fimIdx > 0 || p.KartJogador2 != null) return;
            var g = new GameObject("ITM Minimapa"); g.AddComponent<ITMMinimapa>().pista = p;
        }

        void Start()
        {
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Minimapa", 20, out cv);
            transform.SetParent(cv.transform, false);
            var fundo = ITMUI.Img(palco, "Fundo", "Sprites/painel", new Color(0.05f, 0.07f, 0.25f, 0.55f));
            caixa = ITMUI.PosC(fundo.rectTransform, 170, 880, Tam + 30, Tam + 30);
            var P = pista.pontos;
            mn = new Vector2(float.MaxValue, float.MaxValue); mx = -mn;
            foreach (var v in P) { mn = Vector2.Min(mn, new Vector2(v.x, v.z)); mx = Vector2.Max(mx, new Vector2(v.x, v.z)); }
            esc = Tam / Mathf.Max(1f, Mathf.Max(mx.x - mn.x, mx.y - mn.y));
            int passo = Mathf.Max(1, P.Length / 140);
            for (int i = 0; i < P.Length; i += passo)
            {
                var d = ITMUI.Img(caixa, "T", "Sprites/circulo", new Color(1, 1, 1, 0.75f));
                ITMUI.Local(d.rectTransform, Pos(P[i]).x, Pos(P[i]).y, 6, 6); d.raycastTarget = false;
            }
            var meta = ITMUI.Img(caixa, "Meta", null, Color.white); ITMUI.Local(meta.rectTransform, Pos(P[0]).x, Pos(P[0]).y, 12, 4);
        }

        Vector2 Pos(Vector3 v)
        {
            var c = (mn + mx) * 0.5f;
            return new Vector2((v.x - c.x) * esc, (v.z - c.y) * esc);
        }

        void Update()
        {
            if (pista == null || caixa == null) return;
            if (pista.JogadorTerminou) { caixa.gameObject.SetActive(false); return; }
            foreach (var k in pista.Classificacao())
            {
                if (k == null) continue;
                RectTransform r;
                if (!pontos.TryGetValue(k, out r))
                {
                    bool eu = k == pista.KartJogador;
                    var im = ITMUI.Img(caixa, eu ? "Eu" : "Bot", "Sprites/circulo", eu ? ITMUI.Amarelo : ITMUI.Hex("FF5A5A"));
                    ITMUI.Contorno(im, ITMUI.AzulEscuro, 2f);
                    r = im.rectTransform; r.sizeDelta = eu ? new Vector2(18, 18) : new Vector2(12, 12);
                    pontos[k] = r;
                    if (eu) r.SetAsLastSibling();
                }
                r.anchoredPosition = Pos(k.transform.position);
            }
        }
    }

    // LEGENDA DAS TECLAS nas primeiras 10 corridas (quem quase não joga confundia o E com o SHIFT)
    public class ITMLegendaTeclas : MonoBehaviour
    {
        float t; Text txt;
        public static void Criar()
        {
            if (ITMProgresso.Contador("corridas") >= 10) return;
            new GameObject("ITM Legenda Teclas").AddComponent<ITMLegendaTeclas>();
        }

        void Start()
        {
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Legenda", 19, out cv);
            transform.SetParent(cv.transform, false);
            txt = ITMUI.Txt(palco, "T", ITMConducao.TeclaItem(1) + " = PODER     SHIFT = DRIFT     " + ITMConducao.TeclaSalto(1) + " = SALTO", 26, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(txt.rectTransform, 960, 1040, 1200, 40); ITMUI.Contorno(txt, ITMUI.AzulEscuro, 3f);
        }

        void Update()
        {
            t += Time.deltaTime;
            if (txt != null) txt.color = new Color(1, 1, 1, Mathf.Clamp01((30f - t) / 3f));
            if (t > 30f) Destroy(transform.root.gameObject);
        }
    }
}

namespace ITMJogo
{
    // v0.9p LUZ E ACABAMENTO NAS CORRIDAS (leve, para não dar lag): pós-processamento global (brilho nas luzes, um pouco
    // mais de contraste e cor, vinheta suave) e uma SOMBRA DE CONTACTO por baixo de cada kart (um disco escuro que segue o
    // chão: os karts deixam de parecer a flutuar). Custa 1 raio por kart por frame.
    public class ITMLuz : MonoBehaviour
    {
        class Sombra { public KartGame.KartSystems.ArcadeKart k; public Transform t; public Renderer r; }
        readonly List<Sombra> sombras = new List<Sombra>();
        float procura;
        static readonly RaycastHit[] hits = new RaycastHit[4];

        public static void Ligar()
        {
            if (FindObjectOfType<ITMLuz>() != null) return;
            new GameObject("ITM Luz").AddComponent<ITMLuz>();
        }

        void Start()
        {
            var cam = Camera.main;
            if (cam != null)
            {
                var dados = UnityEngine.Rendering.Universal.CameraExtensions.GetUniversalAdditionalCameraData(cam);
                if (dados != null) dados.renderPostProcessing = true;
            }
            var vol = gameObject.AddComponent<UnityEngine.Rendering.Volume>();
            vol.isGlobal = true; vol.priority = 10f; vol.weight = 1f;
            var perfil = ScriptableObject.CreateInstance<UnityEngine.Rendering.VolumeProfile>();
            bool noite = RenderSettings.fog && (RenderSettings.fogColor.r + RenderSettings.fogColor.g + RenderSettings.fogColor.b) < 0.6f;
            var bl = perfil.Add<UnityEngine.Rendering.Universal.Bloom>(true);
            if (bl != null) { bl.threshold.Override(noite ? 0.8f : 1.05f); bl.intensity.Override(noite ? 0.9f : 0.45f); bl.scatter.Override(0.65f); }
            var ca = perfil.Add<UnityEngine.Rendering.Universal.ColorAdjustments>(true);
            if (ca != null) { ca.contrast.Override(12f); ca.saturation.Override(10f); ca.postExposure.Override(noite ? 0.15f : 0.05f); }
            var vg = perfil.Add<UnityEngine.Rendering.Universal.Vignette>(true);
            if (vg != null) { vg.intensity.Override(0.2f); vg.smoothness.Override(0.5f); vg.color.Override(Color.black); }
            vol.sharedProfile = perfil;
        }

        void LateUpdate()
        {
            procura -= Time.deltaTime;
            if (procura <= 0f)
            {
                procura = 2f;
                foreach (var k in FindObjectsOfType<KartGame.KartSystems.ArcadeKart>())
                {
                    bool tem = false; foreach (var s in sombras) if (s.k == k) { tem = true; break; }
                    if (tem) continue;
                    var g = ITMPowerups.Peca(PrimitiveType.Cylinder, null, k.transform.position, new Vector3(1.9f, 0.005f, 2.7f), new Color(0f, 0f, 0f, 0.38f), true);
                    g.name = "SombraKart";
                    sombras.Add(new Sombra { k = k, t = g.transform, r = g.GetComponent<Renderer>() });
                }
            }
            for (int i = sombras.Count - 1; i >= 0; i--)
            {
                var s = sombras[i];
                if (s.k == null || s.t == null) { if (s.t != null) Destroy(s.t.gameObject); sombras.RemoveAt(i); continue; }
                bool visivel = s.k.gameObject.activeInHierarchy;
                Vector3 o = s.k.transform.position + Vector3.up * 0.8f;
                int n = visivel ? Physics.RaycastNonAlloc(o, Vector3.down, hits, 6f, ~(1 << 2), QueryTriggerInteraction.Ignore) : 0;
                float melhor = 99f; RaycastHit h = default(RaycastHit);
                for (int j = 0; j < n; j++)
                {
                    if (hits[j].collider == null || hits[j].collider.GetComponentInParent<KartGame.KartSystems.ArcadeKart>() != null) continue;
                    if (hits[j].distance < melhor) { melhor = hits[j].distance; h = hits[j]; }
                }
                if (melhor > 50f) { s.r.enabled = false; continue; }
                s.r.enabled = true;
                float alt = Mathf.Max(0f, melhor - 0.8f);
                s.t.position = h.point + h.normal * 0.035f;
                s.t.rotation = Quaternion.LookRotation(Vector3.ProjectOnPlane(s.k.transform.forward, h.normal), h.normal);
                float esc = 1f + alt * 0.25f;
                s.t.localScale = new Vector3(1.9f * esc, 0.005f, 2.7f * esc);
                ITMPowerups.CorTransp(s.r, new Color(0f, 0f, 0f, 0.38f * Mathf.Clamp01(1f - alt / 4f)));
            }
        }

        void OnDestroy() { foreach (var s in sombras) if (s.t != null) Destroy(s.t.gameObject); }
    }
}
