using System.Collections.Generic;
using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // REMAKE (18/12/2026): REPETIÇÃO DA CORRIDA.
    // Grava 20 vezes por segundo a posição e a rotação de todos os karts (desde a luz verde até 4 s depois de o jogador
    // acabar; máx. 8 min ≈ 9600 fotogramas por kart) e no fim deixa ver a corrida outra vez com câmaras de TV:
    //   AUTO (troca sozinha de 5 em 5 s) · PERSEGUIÇÃO · TV (câmara fixa à beira da pista) · HELICÓPTERO · RODA (rente ao chão)
    // Controlos (tudo também clicável): ←/→ muda de kart · C câmara · ESPAÇO pausa · 1/2/3 velocidade 0,5×/1×/2× · R recua 10 s · ESC sai.
    // Só os karts são repetidos (os itens, as moedas e os efeitos não ficam gravados).
    public class ITMReplay : MonoBehaviour
    {
        public static ITMReplay Atual;
        const float Passo = 0.05f;
        const int Max = 9600;

        ITMPista pista;
        ArcadeKart[] karts;
        List<Vector3>[] pos; List<Quaternion>[] rot;
        float prox; bool gravar = true; float pararEm = -1f;

        public bool TemGravacao { get { return pos != null && pos.Length > 0 && pos[0].Count > 40; } }

        public static void Iniciar(ITMPista p)
        {
            if (Atual != null || p == null) return;
            var g = new GameObject("ITM_Replay");
            Atual = g.AddComponent<ITMReplay>(); Atual.pista = p;
        }

        public void PararDaquiA(float s) { if (pararEm < 0f) pararEm = Time.time + s; }

        void Update()
        {
            if (rep) { Reproduzir(); return; }
            if (!gravar || pista == null || !pista.Comecou) return;
            if (karts == null)
            {
                karts = FindObjectsByType<ArcadeKart>(FindObjectsSortMode.InstanceID);
                pos = new List<Vector3>[karts.Length]; rot = new List<Quaternion>[karts.Length];
                for (int i = 0; i < karts.Length; i++) { pos[i] = new List<Vector3>(2400); rot[i] = new List<Quaternion>(2400); }
            }
            if (pararEm > 0f && Time.time > pararEm) { gravar = false; return; }
            if (Time.time < prox) return;
            prox = Time.time + Passo;
            if (pos[0].Count >= Max) { gravar = false; return; }
            for (int i = 0; i < karts.Length; i++)
            {
                var t = karts[i] != null ? karts[i].transform : null;
                pos[i].Add(t != null ? t.position : (pos[i].Count > 0 ? pos[i][pos[i].Count - 1] : Vector3.zero));
                rot[i].Add(t != null ? t.rotation : Quaternion.identity);
            }
        }

        // ------------------------------------------------------------------------------------------- repetição
        bool rep; float tRep, vel = 1f; bool pausa; int alvo, modo = 0; float tModo, trocaAuto;
        Camera cam; Vector3 tvPos; int tvPonto = -1;
        System.Action aoSair; Canvas ui; Text tInfo, tCam, tVel;
        readonly List<Renderer> escondidos = new List<Renderer>();
        readonly List<Behaviour> desligados = new List<Behaviour>();
        readonly List<Rigidbody> corpos = new List<Rigidbody>();
        static readonly string[] NomesModo = { "AUTO", "PERSEGUIÇÃO", "TV", "HELICÓPTERO", "RODA" };

        float Duracao { get { return (pos[0].Count - 1) * Passo; } }

        public void Ver(System.Action sair)
        {
            if (!TemGravacao) return;
            aoSair = sair; rep = true; gravar = false; tRep = 0f; vel = 1f; pausa = false; modo = 0; trocaAuto = 0f;
            alvo = System.Array.IndexOf(karts, pista.KartJogador); if (alvo < 0) alvo = 0;
            foreach (var k in karts)
            {
                if (k == null) continue;
                foreach (var r in k.GetComponentsInChildren<Renderer>(true)) if (!r.enabled) { r.enabled = true; escondidos.Add(r); }
                foreach (var b in k.GetComponentsInChildren<Behaviour>())
                {
                    if (!b.enabled) continue;
                    if (b is ArcadeKart || b is BaseInput || b is KartGame.AI.KartAgent || b is ITMConducao || b is ITMItens) { b.enabled = false; desligados.Add(b); }
                }
                var rb = k.GetComponent<Rigidbody>(); if (rb != null && !rb.isKinematic) { rb.isKinematic = true; corpos.Add(rb); }
            }
            var cg = new GameObject("CamaraRepeticao"); cam = cg.AddComponent<Camera>();
            cam.depth = 60; cam.fieldOfView = 55f; cam.nearClipPlane = 0.2f; cam.farClipPlane = 2000f;
            var m = Camera.main; if (m != null) { cam.clearFlags = m.clearFlags; cam.backgroundColor = m.backgroundColor; }
            MontarUI();
        }

        void MontarUI()
        {
            var palco = ITMUI.NovoCanvas("UI Repeticao", 80, out ui);
            var faixa = ITMUI.Img(palco, "Topo", null, new Color(0.07f, 0.08f, 0.16f, 0.85f)); ITMUI.Pos(faixa.rectTransform, 0, 0, 1920, 96);
            var rec = ITMUI.Img(palco, "Rec", "Sprites/circulo", ITMUI.Vermelho); ITMUI.PosC(rec.rectTransform, 60, 48, 30, 30);
            rec.gameObject.AddComponent<ITMPiscarUI>();
            var t = ITMUI.Txt(palco, "Titulo", "REPETIÇÃO", 44, ITMUI.Branco, TextAnchor.MiddleLeft); t.font = ITMUI.FonteTitulo; ITMUI.Pos(t.rectTransform, 90, 0, 600, 96);
            tInfo = ITMUI.Txt(palco, "Info", "", 30, ITMUI.Amarelo, TextAnchor.MiddleRight); ITMUI.Pos(tInfo.rectTransform, 700, 0, 1880, 96);
            var baixo = ITMUI.Img(palco, "Baixo", null, new Color(0.07f, 0.08f, 0.16f, 0.85f)); ITMUI.Pos(baixo.rectTransform, 0, 970, 1920, 1080);
            System.Action<string, float, float, System.Action> B = (s, x, w, a) =>
            {
                var b = ITMUI.Botao(palco, s, "Sprites/pilula", ITMUI.Azul, s, 26, ITMUI.Branco, () => { ITMSons.Clique(); a(); });
                ITMUI.PosC((RectTransform)b.transform, x, 1025, w, 70);
            };
            B("◀ KART", 150, 200, () => MudarKart(-1));
            B("KART ▶", 370, 200, () => MudarKart(1));
            B("−10 s", 590, 180, () => tRep = Mathf.Max(0f, tRep - 10f));
            B("PAUSA", 790, 180, () => pausa = !pausa);
            B("VELOC.", 990, 180, () => vel = vel >= 2f ? 0.5f : vel * 2f);
            B("CÂMARA", 1200, 200, () => { modo = (modo + 1) % NomesModo.Length; tvPonto = -1; });
            var sair = ITMUI.Botao(palco, "Sair", "Sprites/hexagono", ITMUI.Laranja, "SAIR", 32, ITMUI.AzulEscuro, Sair);
            ITMUI.PosC((RectTransform)sair.transform, 1780, 1025, 220, 74);
            tCam = ITMUI.Txt(palco, "Cam", "", 24, ITMUI.AzulCeu, TextAnchor.MiddleCenter); ITMUI.PosC(tCam.rectTransform, 1480, 1010, 300, 34);
            tVel = ITMUI.Txt(palco, "Vel", "", 24, ITMUI.AzulCeu, TextAnchor.MiddleCenter); ITMUI.PosC(tVel.rectTransform, 1480, 1045, 300, 34);
        }

        void MudarKart(int d) { alvo = (alvo + d + karts.Length) % karts.Length; tvPonto = -1; }

        void Sair()
        {
            rep = false;
            foreach (var r in escondidos) if (r != null) r.enabled = false;
            escondidos.Clear();
            if (cam != null) Destroy(cam.gameObject);
            if (ui != null) Destroy(ui.gameObject);
            if (aoSair != null) aoSair();
        }

        void Reproduzir()
        {
            if (Input.GetKeyDown(KeyCode.Escape)) { Sair(); return; }
            if (Input.GetKeyDown(KeyCode.LeftArrow)) MudarKart(-1);
            if (Input.GetKeyDown(KeyCode.RightArrow)) MudarKart(1);
            if (Input.GetKeyDown(KeyCode.Space)) pausa = !pausa;
            if (Input.GetKeyDown(KeyCode.C)) { modo = (modo + 1) % NomesModo.Length; tvPonto = -1; }
            if (Input.GetKeyDown(KeyCode.Alpha1)) vel = 0.5f;
            if (Input.GetKeyDown(KeyCode.Alpha2)) vel = 1f;
            if (Input.GetKeyDown(KeyCode.Alpha3)) vel = 2f;
            if (Input.GetKeyDown(KeyCode.R)) tRep = Mathf.Max(0f, tRep - 10f);

            if (!pausa) tRep += Time.unscaledDeltaTime * vel;
            if (tRep >= Duracao) { tRep = Duracao; pausa = true; }
            float f = tRep / Passo; int a = Mathf.Clamp(Mathf.FloorToInt(f), 0, pos[0].Count - 1), b = Mathf.Min(a + 1, pos[0].Count - 1); float u = f - a;
            for (int i = 0; i < karts.Length; i++)
            {
                if (karts[i] == null || pos[i].Count <= b) continue;
                karts[i].transform.SetPositionAndRotation(Vector3.Lerp(pos[i][a], pos[i][b], u), Quaternion.Slerp(rot[i][a], rot[i][b], u));
            }
            Camara(a);

            var k = karts[alvo];
            int id = ITMPista.PilotoDe(k);
            string nome = k == pista.KartJogador ? ITMProgresso.Nome(1) : k == pista.KartJogador2 ? ITMProgresso.Nome(2) : id >= 0 ? ITMPersonagens.ITMElenco.Nomes[id].ToUpperInvariant() : "BOT";
            tInfo.text = nome + "   ·   " + ITMProgresso.Tempo(tRep) + " / " + ITMProgresso.Tempo(Duracao);
            tCam.text = "CÂMARA: " + NomesModo[modo] + (modo == 0 ? " (" + NomesModo[1 + (int)(trocaAuto) % 4] + ")" : "");
            tVel.text = pausa ? "EM PAUSA" : "VELOCIDADE " + (vel == 0.5f ? "0,5×" : vel == 1f ? "1×" : "2×");
        }

        void Camara(int fr)
        {
            var k = karts[alvo]; if (k == null) return;
            Transform t = k.transform;
            int m = modo;
            if (m == 0)
            {
                tModo += Time.unscaledDeltaTime * (pausa ? 0f : 1f);
                if (tModo > 5f) { tModo = 0f; trocaAuto += 1f; tvPonto = -1; }
                m = 1 + (int)trocaAuto % 4;
            }
            Vector3 f = t.forward; f.y = 0; if (f.sqrMagnitude < 0.01f) f = Vector3.forward; f.Normalize();
            Vector3 p, olhar = t.position + Vector3.up * 0.8f; float fov = 55f;
            switch (m)
            {
                case 1: p = t.position - f * 6.5f + Vector3.up * 2.4f; break;
                case 2:
                {
                    if (tvPonto < 0 || (tvPos - t.position).magnitude > 45f) EscolherTV(t.position, f);
                    p = tvPos; fov = Mathf.Clamp(900f / Mathf.Max(5f, (tvPos - t.position).magnitude), 14f, 50f);
                    break;
                }
                case 3: p = t.position - f * 18f + Vector3.up * 22f; fov = 45f; break;
                default: p = t.position + t.right * 1.3f + Vector3.up * 0.45f - f * 0.6f; olhar = t.position + f * 12f + Vector3.up * 0.3f; fov = 62f; break;
            }
            float s = 1f - Mathf.Exp(-Time.unscaledDeltaTime * (m == 2 ? 30f : 8f));
            cam.transform.position = m == 2 || m == 4 ? p : Vector3.Lerp(cam.transform.position, p, s);
            cam.transform.rotation = Quaternion.LookRotation(olhar - cam.transform.position, Vector3.up);
            cam.fieldOfView = Mathf.Lerp(cam.fieldOfView, fov, s);
        }

        // câmara de TV: um ponto da pista ~35 m à frente do kart, 9 m para o lado e 3,5 m acima
        void EscolherTV(Vector3 kp, Vector3 f)
        {
            int n = pista.NumPontos; if (n == 0) { tvPos = kp + Vector3.up * 5f; tvPonto = 0; return; }
            int melhor = 0; float d = float.MaxValue;
            for (int i = 0; i < n; i++) { float dd = (pista.PontoDaPista(i) - kp).sqrMagnitude; if (dd < d) { d = dd; melhor = i; } }
            Vector3 a = pista.PontoDaPista(melhor), b = pista.PontoDaPista(melhor + 1);
            int passo = Mathf.Max(1, Mathf.RoundToInt(35f / Mathf.Max(0.5f, (b - a).magnitude)));
            if (Vector3.Dot(b - a, f) < 0) passo = -passo;
            tvPonto = melhor + passo;
            Vector3 c = pista.PontoDaPista(tvPonto), dir = pista.PontoDaPista(tvPonto + 1) - c; dir.y = 0;
            Vector3 lado = Vector3.Cross(Vector3.up, dir.sqrMagnitude > 0.01f ? dir.normalized : Vector3.forward);
            tvPos = c + lado * (tvPonto % 2 == 0 ? 9f : -9f) + Vector3.up * 3.5f;
        }

        void OnDestroy() { if (Atual == this) Atual = null; }
    }

    public class ITMPiscarUI : MonoBehaviour
    {
        Graphic g;
        void Awake() { g = GetComponent<Graphic>(); }
        void Update() { if (g != null) { var c = g.color; c.a = Mathf.Repeat(Time.unscaledTime, 1f) < 0.6f ? 1f : 0.15f; g.color = c; } }
    }
}
