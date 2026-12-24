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
            if (FindFirstObjectByType<ITMRecordesEcra>() != null) return;
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Recordes", 60, out cv);
            cv.gameObject.AddComponent<ITMRecordesEcra>();
            var esc = ITMUI.Img(palco, "Fundo", null, new Color(0.03f, 0.04f, 0.15f, 0.94f)); ITMUI.Encher(esc.rectTransform);
            var t = ITMUI.Txt(palco, "T", "RANKING DO CONTRA-RELÓGIO  <size=26>(carrega num mapa para ver o top 10)</size>", 56, ITMUI.Amarelo, TextAnchor.MiddleCenter);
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
                var n = ITMUI.Txt(linha.transform, "N", m.nome, 24, m.ab ? ITMUI.LaranjaClaro : Color.white, TextAnchor.MiddleLeft);
                ITMUI.Local(n.rectTransform, -200, 0, 440, 44);
                string tempos = "";
                for (int k = 0; k < 3; k++)
                    tempos += k < recs.Count ? (k > 0 ? "   " : "") + "<color=#" + (k == 0 ? "FFD23F" : k == 1 ? "D6DCE6" : "D08A4A") + ">" + (k + 1) + ".º</color> " + Formato(recs[k].tempo) + " " + Curto(recs[k].nome) : "";
                var tt = ITMUI.Txt(linha.transform, "R", recs.Count == 0 ? "<color=#8890B0>sem tempos ainda</color>" : tempos, 20, Color.white, TextAnchor.MiddleRight);
                ITMUI.Local(tt.rectTransform, 210, 0, 440, 44);
                linha.raycastTarget = true;
                var bl = linha.gameObject.AddComponent<Button>(); bl.transition = Selectable.Transition.None;
                var mm = m; bl.onClick.AddListener(() => { ITMSons.Clique(); Top10(mm); });
            }
            var b = ITMUI.Botao(palco, "Fechar", "Sprites/hexagono", ITMUI.Laranja, "FECHAR", 34, ITMUI.AzulEscuro, () => Destroy(cv.gameObject));
            ITMUI.PosC((RectTransform)b.transform, 960, 1030, 300, 70);
        }

        // V2.1l: o TOP 10 de um mapa (nome, tempo e personagem)
        static void Top10(ITMMapas.Mapa m)
        {
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Top10", 70, out cv);
            var esc = ITMUI.Img(palco, "Fundo", null, new Color(0.02f, 0.03f, 0.12f, 0.9f)); ITMUI.Encher(esc.rectTransform); esc.raycastTarget = true;
            var p = ITMUI.Img(palco, "P", "Sprites/painel", ITMUI.Hex("232842")); ITMUI.PosC(p.rectTransform, 960, 540, 900, 900); ITMUI.Contorno(p, ITMUI.Amarelo, 6f);
            var t = ITMUI.Txt(p.transform, "T", "TOP 10 · " + m.nome, 44, ITMUI.Amarelo, TextAnchor.MiddleCenter); ITMUI.Local(t.rectTransform, 0, 390, 820, 60); ITMUI.Contorno(t, ITMUI.AzulEscuro, 3f); ITMUI.UmaLinha(t, 44, 20);
            var recs = ITMContraRelogio.Recordes(m.cena);
            for (int k = 0; k < 10; k++)
            {
                float y = 300 - k * 64;
                var l = ITMUI.Img(p.transform, "L" + k, "Sprites/pilula", new Color(1, 1, 1, k % 2 == 0 ? 0.08f : 0.03f)); ITMUI.Local(l.rectTransform, 0, y, 800, 56);
                string cor = k == 0 ? "FFD23F" : k == 1 ? "D6DCE6" : k == 2 ? "D08A4A" : "FFFFFF";
                var a = ITMUI.Txt(l.transform, "P", "<color=#" + cor + ">" + (k + 1) + ".º</color>", 30, Color.white, TextAnchor.MiddleLeft); ITMUI.Local(a.rectTransform, -330, 0, 100, 50);
                if (k >= recs.Count) { var v = ITMUI.Txt(l.transform, "V", "<color=#8890B0>—</color>", 26, Color.white, TextAnchor.MiddleLeft); ITMUI.Local(v.rectTransform, -150, 0, 300, 50); continue; }
                var r = recs[k];
                int pid = Mathf.Clamp(r.piloto, 0, ITMPersonagens.ITMElenco.Total - 1);
                var cara = ITMUI.Img(l.transform, "C", "Caras/" + pid.ToString("00") + "_" + ITMPersonagens.ITMElenco.Ficheiros[pid], Color.white); cara.preserveAspect = true; ITMUI.Local(cara.rectTransform, -230, 0, 50, 50);
                var nm = ITMUI.Txt(l.transform, "N", (string.IsNullOrEmpty(r.nome) ? "?" : r.nome) + "  <size=20><color=#9AA4C8>" + ITMPersonagens.ITMElenco.Nomes[pid] + "</color></size>", 26, Color.white, TextAnchor.MiddleLeft);
                ITMUI.Local(nm.rectTransform, 20, 0, 400, 50); ITMUI.UmaLinha(nm, 26, 12);
                var tm = ITMUI.Txt(l.transform, "T", Formato(r.tempo), 30, ITMUI.Hex(cor), TextAnchor.MiddleRight); ITMUI.Local(tm.rectTransform, 300, 0, 180, 50);
            }
            var b = ITMUI.Botao(p.transform, "Fechar", "Sprites/hexagono", ITMUI.Laranja, "FECHAR", 34, ITMUI.AzulEscuro, () => Object.Destroy(cv.gameObject));
            ITMUI.Local((RectTransform)b.transform, 0, -385, 300, 70);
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
            var fundo = ITMUI.Img(palco, "Fundo", "Sprites/painel", new Color(0.071f, 0.078f, 0.165f, 0.55f));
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
                    var im = ITMUI.Img(caixa, eu ? "Eu" : "Bot", "Sprites/circulo", eu ? ITMUI.Amarelo : ITMUI.Vermelho);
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
        // V2.1l: além da linha com as teclas, nas 1.as 10 corridas aparecem AVISOS NA HORA CERTA (quem quase não joga
        // confundia o E com o SHIFT): "E = USAR O ITEM" enquanto tens um item na mão e "MANTÉM SHIFT = DRIFT" quando viras
        // com força sem derrapar (no máximo 4 vezes por corrida).
        float t; Text txt, dica; Image caixa;
        float dicaT, viraT; int dicasDrift; string dicaAtual = "";
        public static void Criar()
        {
            if (ITMProgresso.Contador("corridas") >= 10 || ITMMultijogador.Ativo) return;
            new GameObject("ITM Legenda Teclas").AddComponent<ITMLegendaTeclas>();
        }

        void Start()
        {
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Legenda", 19, out cv);
            transform.SetParent(cv.transform, false);
            txt = ITMUI.Txt(palco, "T", ITMConducao.TeclaItem(1) + " = ITEM     SHIFT = DRIFT     " + ITMConducao.TeclaSalto(1) + " = SALTO", 26, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(txt.rectTransform, 960, 1040, 1200, 40); ITMUI.Contorno(txt, ITMUI.AzulEscuro, 3f);
            caixa = ITMUI.Img(palco, "Dica", "Sprites/pilula", new Color(0.071f, 0.078f, 0.165f, 0.88f)); ITMUI.PosC(caixa.rectTransform, 960, 888, 640, 76);   // V2.1s: por baixo das dicas grandes (ficavam por cima)
            ITMUI.Contorno(caixa, ITMUI.Amarelo, 4f);
            dica = ITMUI.Txt(caixa.transform, "T", "", 38, Color.white, TextAnchor.MiddleCenter); ITMUI.Encher(dica.rectTransform); ITMUI.Contorno(dica, ITMUI.AzulEscuro, 3f);
            caixa.gameObject.SetActive(false);
        }

        void Mostrar(string s) { dicaAtual = s; dica.text = s; caixa.gameObject.SetActive(true); }

        void Update()
        {
            t += Time.deltaTime;
            if (txt != null) txt.color = new Color(1, 1, 1, Mathf.Clamp01((30f - t) / 3f));
            var p = ITMPista.Atual; var k = p != null ? p.KartJogador : null;
            if (k == null || caixa == null || !p.Comecou) return;
            var it = k.GetComponent<ITMItens>();
            bool temItem = it != null && it.item != ITMItens.Item.Nada;
            // drift: a virar a fundo, depressa e sem SHIFT durante 0,7 s
            float vel = k.Rigidbody != null ? k.Rigidbody.linearVelocity.magnitude : 0f;
            if (Mathf.Abs(Input.GetAxis("Horizontal")) > 0.85f && vel > 14f && !Input.GetKey(KeyCode.LeftShift)) viraT += Time.deltaTime; else viraT = 0f;
            if (viraT > 0.7f && dicasDrift < 4 && dicaT <= 0f) { dicasDrift++; dicaT = 2.4f; viraT = -3f; }
            if (dicaT > 0f) { dicaT -= Time.deltaTime; if (dicaAtual != "MANTÉM <color=#FFD23F>SHIFT</color> PARA FAZER DRIFT") Mostrar("MANTÉM <color=#FFD23F>SHIFT</color> PARA FAZER DRIFT"); }
            else if (temItem) { string s = "CARREGA <color=#FFD23F>" + ITMConducao.TeclaItem(1) + "</color> PARA USAR O ITEM"; if (dicaAtual != s) Mostrar(s); }
            else if (caixa.gameObject.activeSelf) { caixa.gameObject.SetActive(false); dicaAtual = ""; }
            if (caixa.gameObject.activeSelf) caixa.rectTransform.localScale = Vector3.one * (1f + Mathf.Sin(Time.time * 6f) * 0.03f);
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
            ITMReflexo.Ligar();   // V2: reflexos do mapa nos karts
            if (FindFirstObjectByType<ITMLuz>() != null) return;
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
            // v0.9u ILUMINAÇÃO DO JOGO TODO: cada mapa é classificado pela luz que tem (noite / fim de tarde / dia) e leva
            // um "grading" próprio — tonemapping neutro (as luzes fortes e o néon já não "queimam" para branco), balanço de
            // brancos (dia neutro, tarde quente, noite fria), sombras levemente levantadas (os cantos escuros e as caras das
            // personagens à sombra já se veem), contraste e saturação mais suaves que antes e bloom só nas luzes a sério.
            Light sol = null;
            foreach (var l in FindObjectsByType<Light>(FindObjectsSortMode.InstanceID)) if (l.type == LightType.Directional) { sol = l; break; }
            float lumFog = RenderSettings.fog ? (RenderSettings.fogColor.r + RenderSettings.fogColor.g + RenderSettings.fogColor.b) / 3f : 0.6f;
            float altSol = sol != null ? Vector3.Angle(sol.transform.forward, Vector3.down) : 40f;   // 0 = sol a pique
            bool noite = lumFog < 0.2f || (sol != null && sol.intensity < 0.7f);
            bool tarde = !noite && (altSol > 62f || (sol != null && sol.color.r > sol.color.b * 1.35f));
            if (noite && sol != null && sol.intensity < 0.85f) sol.intensity = 0.85f;   // luar
            var bl = perfil.Add<UnityEngine.Rendering.Universal.Bloom>(true);
            if (bl != null) { bl.threshold.Override(noite ? 0.85f : 1.1f); bl.intensity.Override(noite ? 0.8f : 0.35f); bl.scatter.Override(0.6f); }
            var tm = perfil.Add<UnityEngine.Rendering.Universal.Tonemapping>(true);
            if (tm != null) tm.mode.Override(UnityEngine.Rendering.Universal.TonemappingMode.ACES);   // 24/12: curva de cinema (era Neutral); a exposição sobe e o contraste desce para compensar
            var ca = perfil.Add<UnityEngine.Rendering.Universal.ColorAdjustments>(true);
            if (ca != null) { ca.contrast.Override(noite ? 2f : 4f); ca.saturation.Override(noite ? 14f : 16f); ca.postExposure.Override(noite ? 1.05f : tarde ? 0.52f : 0.58f); }
            var wb = perfil.Add<UnityEngine.Rendering.Universal.WhiteBalance>(true);
            if (wb != null) { wb.temperature.Override(noite ? -10f : tarde ? 12f : 3f); wb.tint.Override(noite ? 4f : 0f); }
            var lgg = perfil.Add<UnityEngine.Rendering.Universal.LiftGammaGain>(true);
            if (lgg != null)
            {
                lgg.lift.Override(noite ? new Vector4(0.95f, 0.97f, 1.05f, 0.006f) : new Vector4(1f, 1f, 1f, 0f)   /* 23/12: com 0,03 os pretos ficavam cinzentos, como um véu por cima de tudo */);
                lgg.gamma.Override(new Vector4(1f, 1f, 1f, noite ? 0.05f : 0.02f));
                lgg.gain.Override(tarde ? new Vector4(1.03f, 1f, 0.96f, 0f) : new Vector4(1f, 1f, 1f, 0f));
            }
            var vg = perfil.Add<UnityEngine.Rendering.Universal.Vignette>(true);
            if (vg != null) { vg.intensity.Override(noite ? 0.24f : 0.16f); vg.smoothness.Override(0.55f); vg.color.Override(Color.black); }
            vol.sharedProfile = perfil;
            // sol: sombras suaves com força certa (antes umas sombras eram pretas de mais e escondiam o cenário)
            if (sol != null)
            {
                if (sol.shadows == LightShadows.None || sol.shadows == LightShadows.Hard) sol.shadows = LightShadows.Soft;
                sol.shadowStrength = noite ? 0.6f : 0.78f;
                sol.shadowNormalBias = Mathf.Max(sol.shadowNormalBias, 0.4f);
            }
            // luz ambiente: nunca demasiado escura (os mapas de noite ficavam com o cenário "apagado")
            if (RenderSettings.ambientMode == UnityEngine.Rendering.AmbientMode.Flat)
            {
                var a = RenderSettings.ambientLight; float lum = a.r * 0.3f + a.g * 0.59f + a.b * 0.11f;
                float min = noite ? 0.42f : tarde ? 0.46f : 0.4f;   // 21/12: 0,22 -> 0,36 (no Rio A-B não se viam as casas)
                if (lum < min && lum > 0.001f) RenderSettings.ambientLight = a * (min / lum);
                // 23/12: luz ambiente por 3 cores (céu, horizonte e chão). Com uma cor só as sombras ficavam todas iguais e o cenário parecia de
                // brincar; assim o que está virado para cima apanha azul do céu, o que está virado para baixo fica mais escuro e quente.
                a = RenderSettings.ambientLight; var fg = RenderSettings.fogColor; bool dia = !noite && !tarde;
                RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Trilight;
                RenderSettings.ambientSkyColor = Color.Lerp(a * 1.12f, new Color(a.r * 0.86f, a.g * 1.02f, a.b * 1.3f), dia ? 0.75f : 0.45f);
                RenderSettings.ambientEquatorColor = Color.Lerp(a * 0.86f, fg * (a.maxColorComponent / Mathf.Max(0.05f, fg.maxColorComponent)) * 0.86f, 0.35f);
                RenderSettings.ambientGroundColor = new Color(a.r * 0.58f, a.g * 0.52f, a.b * 0.46f);
                if (sol != null && !noite) sol.intensity *= 1.1f;
            }
            ITMNevoa.DoMapa(noite, tarde); ITMEspelho.Ligar();   // 24/12
        }

        void LateUpdate()
        {
            procura -= Time.deltaTime;
            if (procura <= 0f)
            {
                procura = 2f;
                foreach (var k in FindObjectsByType<KartGame.KartSystems.ArcadeKart>(FindObjectsSortMode.InstanceID))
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

    // v0.9p MUNDO DO ESPECTRO: o fim do mundo. Ao longe, um ESPECTRO (Imponente) e um MAGMA gigantes a observar a corrida
    // (os modelos das personagens a 45x: respiram e seguem o teu kart com a cabeça), relâmpagos de vez em quando e brasas
    // a subir. Barato: 2 modelos sem sombras nem colisões, 1 sistema de partículas e a luz do sol a piscar.
    public class ITMMundoEspectro : MonoBehaviour
    {
        public const string Cena = "ITM_Espectro", CenaEscritorio = "ITM_Batalha", CenaMecha = "ITM_Mecha", CenaAB = "ITM_EspectroAB";   // v0.9q: Dino vs Magma e Base Mecha
        bool escritorio;
        class Gigante { public Transform t, cabeca; public Quaternion cab0; public float fase; public Vector3 esc; }
        readonly List<Gigante> gigantes = new List<Gigante>();
        Light sol; float solBase, proxRaio, raioT; Color ambBase;

        // v0.9q CORRIDA DO BOSS ESPECTRO: o mapa escurece (céu e nevoeiro roxos, sol fraco), relâmpagos e brasas à tua volta
        Transform seguir; bool modoBoss; Color fogAntes, ambAntes2; float fogIni, fogFim; Transform brasas;
        public static void Atmosfera(Transform boss, Transform jogador)
        {
            var m = new GameObject("Atmosfera do Espectro").AddComponent<ITMMundoEspectro>();
            m.modoBoss = true; m.seguir = jogador;
        }

        public static void Talvez()
        {
            string n = UnityEngine.SceneManagement.SceneManager.GetActiveScene().name;
            if (n != Cena && n != CenaEscritorio && n != CenaMecha && n != CenaAB) return;
            if (n == CenaAB && ITMTacasAB.EmBoss) return;   // na corrida do boss quem trata da atmosfera é o ITMBossCorrida
            if (FindFirstObjectByType<ITMMundoEspectro>() != null) return;
            new GameObject("Mundo do Espectro").AddComponent<ITMMundoEspectro>();
        }

        void Start()
        {
            if (modoBoss)
            {
                foreach (var l in FindObjectsByType<Light>(FindObjectsSortMode.InstanceID)) if (l.type == LightType.Directional) { sol = l; break; }
                fogAntes = RenderSettings.fogColor; fogIni = RenderSettings.fogStartDistance; fogFim = RenderSettings.fogEndDistance; ambAntes2 = RenderSettings.ambientLight;
                RenderSettings.fog = true; RenderSettings.fogMode = FogMode.Linear;
                RenderSettings.fogColor = new Color(0.16f, 0.05f, 0.22f); RenderSettings.fogStartDistance = 35f; RenderSettings.fogEndDistance = 240f;
                RenderSettings.ambientLight = new Color(0.32f, 0.22f, 0.42f);
                if (sol != null) { sol.intensity *= 0.45f; sol.color = new Color(0.75f, 0.55f, 1f); solBase = sol.intensity; }
                var cam = Camera.main; if (cam != null && cam.clearFlags == CameraClearFlags.SolidColor) cam.backgroundColor = RenderSettings.fogColor;
                ambBase = RenderSettings.ambientLight;
                proxRaio = Time.time + 3f;
                Brasas();
                return;
            }
            string cena = UnityEngine.SceneManagement.SceneManager.GetActiveScene().name;
            escritorio = cena == CenaEscritorio || cena == CenaMecha;
            if (cena == CenaMecha)
            {
                // BASE MECHA: o Mecha Paulo e o Mecha Dino à volta da mesa holográfica, a olhar para os HOLOGRAMAS do Magma e
                // do Espectro (mais pequenos, a rodar devagar) — estão a planear a queda deles
                // v0.9r: a base passou a ser o INTERIOR (sala de planeamento): mesa no centro e os dois com 35 m de altura,
                // bem visíveis de todo o salão e do passadiço (que passa à altura do peito deles)
                var mesa = new Vector3(0f, 0f, 8f);
                var h1 = Por(13, ITMVariantes.Normal, mesa + new Vector3(-6f, 0f, -5f), 4.5f, mesa, 30f);
                var h2 = Por(21, ITMVariantes.Sombra, mesa + new Vector3(6f, 0f, 5f), 4.5f, mesa, 30f);
                Holograma(h1, new Color(1f, 0.5f, 0.15f)); Holograma(h2, new Color(0.75f, 0.35f, 1f));
            }
            else if (escritorio)
            {
                // 22/12: os gigantes de cada mapa estão no próprio mapa (ITMGigante). Aqui punham-se outros iguais e viam-se dois Dinos e dois Magmas.
            }
            if (escritorio)
            {
                foreach (var l in FindObjectsByType<Light>(FindObjectsSortMode.InstanceID)) if (l.type == LightType.Directional) { sol = l; break; }
                if (sol != null) solBase = sol.intensity;
                ambBase = RenderSettings.ambientLight;
                proxRaio = float.MaxValue;
                return;
            }
            if (cena == CenaAB) StartCoroutine(GiganteAB());   // QUEDA DO ESPECTRO: o Espectro gigante à espera junto à cratera
            else
            {
                // v0.9r REINO DO ESPECTRO (já não é mapa do Magma): a SOMBRA do Espectro a norte e o REFLEXO dele a sul
            }
            foreach (var l in FindObjectsByType<Light>(FindObjectsSortMode.InstanceID)) if (l.type == LightType.Directional) { sol = l; break; }
            if (sol != null) solBase = sol.intensity;
            ambBase = RenderSettings.ambientLight;
            proxRaio = Time.time + Random.Range(4f, 8f);
            Brasas();
        }

        Gigante Por(int id, int v, Vector3 pos, float escala, Vector3 olhaPara, float alturaRaio)
        {
            var go = ITMPersonagens.ITMElenco.Criar(id);
            if (go == null) return null;
            foreach (var c in go.GetComponentsInChildren<Collider>(true)) Destroy(c);
            foreach (var mb in go.GetComponentsInChildren<MonoBehaviour>(true)) if (!(mb is ITMMundoEspectro)) mb.enabled = false;
            try { ITMVariantes.Aplicar(go, v, id); } catch { }
            foreach (var r in go.GetComponentsInChildren<Renderer>(true)) { r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false; }
            // assenta no chão (o terreno sobe nas bordas do mapa)
            RaycastHit h;
            if (Physics.Raycast(pos + Vector3.up * alturaRaio, Vector3.down, out h, alturaRaio * 2f, ~(1 << 2), QueryTriggerInteraction.Ignore)) pos.y = h.point.y - escala * 0.09f;
            go.transform.position = pos;
            var alvo = new Vector3(olhaPara.x, pos.y, olhaPara.z);
            go.transform.rotation = Quaternion.LookRotation(alvo - pos);
            go.transform.localScale = Vector3.one * escala;
            var g = new Gigante { t = go.transform, fase = Random.Range(0f, 6f), esc = go.transform.localScale };
            foreach (var tr in go.GetComponentsInChildren<Transform>(true))
                if (tr.name.ToLowerInvariant().Contains("cabeca") || tr.name.ToLowerInvariant().Contains("head")) { g.cabeca = tr; g.cab0 = tr.localRotation; break; }
            gigantes.Add(g);
            return g;
        }

        System.Collections.IEnumerator GiganteAB()
        {
            ITMPista pista = null;
            for (int k = 0; k < 120; k++) { pista = ITMPista.Atual; if (pista != null && pista.pontos != null && pista.pontos.Length > 20) break; yield return null; }
            if (pista == null || pista.pontos == null || pista.fimIdx <= 130) yield break;
            int f = Mathf.Min(pista.fimIdx, pista.pontos.Length - 3);
            Vector3 fr = pista.pontos[f] - pista.pontos[f - 6]; fr.y = 0; fr.Normalize();
            Vector3 dir = Vector3.Cross(Vector3.up, fr);
            Por(21, ITMVariantes.Sombra, pista.pontos[f] - dir * 95f + fr * 40f, 55f, pista.pontos[f - 120], 600f);
            while (pista.KartJogador == null) yield return null;
            seguir = pista.KartJogador.transform;
            if (brasas != null) { var sh = brasas.GetComponent<ParticleSystem>().shape; sh.scale = new Vector3(90f, 90f, 2f); }
        }

        // holograma: a personagem fica toda numa cor a brilhar (sobe um pouco, roda devagar e "falha" de vez em quando)
        readonly List<Transform> hologramas = new List<Transform>();
        void Holograma(Gigante g, Color cor)
        {
            if (g == null || g.t == null) return;
            foreach (var r in g.t.GetComponentsInChildren<Renderer>(true))
            {
                if (r is ParticleSystemRenderer) { r.enabled = false; continue; }
                var ms = r.materials;
                foreach (var m in ms)
                {
                    if (m == null) continue;
                    ITMPersonagens.ITMKit.DegradeParaCor(m);   // REMAKE: degradês
                    Color c = m.HasProperty("_BaseColor") ? m.GetColor("_BaseColor") : (m.HasProperty("_Color") ? m.GetColor("_Color") : Color.white);
                    float l = Mathf.Clamp01(c.r * 0.3f + c.g * 0.59f + c.b * 0.11f);
                    var n = Color.Lerp(cor * 0.25f, cor, 0.35f + l * 0.65f); n.a = 1f;
                    if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", n);
                    if (m.HasProperty("_Color")) m.SetColor("_Color", n);
                    if (m.HasProperty("_EmissionColor")) { m.EnableKeyword("_EMISSION"); m.SetColor("_EmissionColor", cor * (0.6f + l)); }
                }
                r.materials = ms;
            }
            g.t.position += Vector3.up * 0.8f;   // a flutuar um pouco acima da mesa
            g.cabeca = null;                      // os hologramas não seguem o jogador
            hologramas.Add(g.t);
        }

        void Brasas()
        {
            var go = new GameObject("Brasas"); go.layer = 2; brasas = go.transform;
            go.transform.position = new Vector3(0f, -4f, 0f);
            go.transform.rotation = Quaternion.LookRotation(Vector3.up);
            var ps = go.AddComponent<ParticleSystem>();
            ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            var main = ps.main;
            main.loop = true; main.duration = 4f;
            main.startLifetime = new ParticleSystem.MinMaxCurve(5f, 9f);
            main.startSpeed = new ParticleSystem.MinMaxCurve(1.5f, 4f);
            main.startSize = new ParticleSystem.MinMaxCurve(0.15f, 0.45f);
            main.startColor = new ParticleSystem.MinMaxGradient(new Color(1f, 0.45f, 0.1f), new Color(1f, 0.8f, 0.3f));
            main.gravityModifier = -0.02f;
            main.simulationSpace = ParticleSystemSimulationSpace.World;
            main.maxParticles = 350;
            var em = ps.emission; em.rateOverTime = 45f;
            var shape = ps.shape; shape.shapeType = ParticleSystemShapeType.Box; shape.scale = (modoBoss || seguir != null) ? new Vector3(90f, 90f, 2f) : new Vector3(340f, 340f, 2f);
            var r = go.GetComponent<ParticleSystemRenderer>();
            var shd = Shader.Find("Sprites/Default"); if (shd != null && r != null) r.sharedMaterial = new Material(shd) { mainTexture = ITMTransparencia.TexFumo() };
            if (r != null) r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            ps.Play();
        }

        void Update()
        {
            if (seguir != null && brasas != null) brasas.position = seguir.position + Vector3.down * 3f;
            for (int i = 0; i < hologramas.Count; i++)
            {
                var h = hologramas[i]; if (h == null) continue;
                h.Rotate(0f, Time.deltaTime * 25f, 0f, Space.World);
                bool falha = Mathf.PerlinNoise(Time.time * 3f, i * 7f) > 0.82f;
                h.gameObject.SetActive(!falha || Time.frameCount % 3 != 0);
            }
            // o alvo dos olhares: o kart do jogador
            Vector3 alvo = Vector3.zero;
            var pista = ITMPista.Atual;
            if (pista != null && pista.KartJogador != null) alvo = pista.KartJogador.transform.position;
            foreach (var g in gigantes)
            {
                if (g.t == null) continue;
                float s = Mathf.Sin(Time.time * 0.6f + g.fase);
                g.t.localScale = new Vector3(g.esc.x * (1f + s * 0.012f), g.esc.y * (1f + s * 0.02f), g.esc.z * (1f + s * 0.012f));   // a respirar
                if (g.cabeca != null)
                {
                    // vira a cabeça (no máximo 35°) para o kart, devagar
                    Vector3 d = alvo - g.cabeca.position; d.y *= 0.4f;
                    if (d.sqrMagnitude < 1f) continue;
                    var mundo = Quaternion.LookRotation(d.normalized, Vector3.up);
                    var pai = g.cabeca.parent != null ? g.cabeca.parent.rotation : Quaternion.identity;
                    var desejada = Quaternion.Inverse(pai) * mundo;
                    var base0 = g.cab0;
                    // limita o ângulo em relação à pose original
                    float ang = Quaternion.Angle(base0, desejada);
                    if (ang > 35f) desejada = Quaternion.Slerp(base0, desejada, 35f / ang);
                    g.cabeca.localRotation = Quaternion.Slerp(g.cabeca.localRotation, desejada, Time.deltaTime * 1.2f);
                }
            }
            // RELÂMPAGOS: dois clarões rápidos, de 6 a 14 s
            if (Time.time >= proxRaio) { raioT = 0.55f; proxRaio = Time.time + Random.Range(6f, 14f); }
            if (raioT > 0f)
            {
                raioT -= Time.deltaTime;
                float k = (raioT > 0.4f || (raioT > 0.12f && raioT < 0.25f)) ? 1f : 0f;
                if (sol != null) sol.intensity = solBase + k * 2.6f;
                RenderSettings.ambientLight = Color.Lerp(ambBase, new Color(0.75f, 0.6f, 1f), k * 0.6f);
                if (raioT <= 0f) { if (sol != null) sol.intensity = solBase; RenderSettings.ambientLight = ambBase; }
            }
        }

        void OnDestroy()
        {
            if (sol != null) sol.intensity = solBase; RenderSettings.ambientLight = ambBase;
            if (modoBoss) { RenderSettings.fogColor = fogAntes; RenderSettings.fogStartDistance = fogIni; RenderSettings.fogEndDistance = fogFim; RenderSettings.ambientLight = ambAntes2; }
        }
    }
}
