using System.Collections;
using System.Collections.Generic;
using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // Gere a corrida na pista ITM:
    //  - sabe por onde passa a pista (linha central, já na ordem da corrida);
    //  - calcula a posição do jogador (1.º, 2.º...);
    //  - R = voltar à pista; os bots perdidos/presos voltam sozinhos;
    //  - mostra as moedas apanhadas e mensagens ("TURBO!").
    public class ITMPista : MonoBehaviour
    {
        [Tooltip("Linha central da pista, a começar na linha de partida")]
        public Vector3[] pontos;
        public float[] larguras;   // meia-largura da estrada em cada ponto (para saber quando se saiu da pista)
        [Tooltip("Distância ao centro a partir da qual um bot é considerado fora da pista")]
        public float foraDaPista = 15f;
        public int voltas = 3;
        [Tooltip("Corrida de ponto A a ponto B: amostra onde fica a meta (>0). Com isto a corrida tem 1 volta e acaba aqui.")]
        public int fimIdx = -1;

        public static ITMPista Atual { get; private set; }
        public static int Moedas { get; private set; }

        class Corredor
        {
            public ArcadeKart kart;
            public bool bot;
            public bool remoto;             // V2.2 ONLINE: kart de um amigo (quem o conduz é o PC dele)
            public int idx, voltas;
            public float presoT, foraT, contramaoT, viradoT, muroT, caiuT;
            public int idxContramao = -1;   // v0.9o: onde começou a contramão (volta-se para lá, não se ganha nada)
            public bool parado;             // v0.9o: 2 jogadores — quem já acabou fica parado à espera
            public float tempoFim = -1f, inicioVolta;
            public float melhorProg = -1e9f, semProgT;
            public readonly List<float> temposVolta = new List<float>();
            public float Progresso(int n) { return voltas * n + idx; }
        }

        readonly List<Corredor> corredores = new List<Corredor>();
        Corredor jogador, jogador2;   // jogador2 só no multijogador local (ecrã dividido)
        float fimPrimeiro = -1f;
        Text tPosicao, tMoedas, tMensagem, tAjuda, tAvisoPista;
        Image faixaAviso;
        const float TempoAviso = 3f;
        float mensagemT, ajudaT = 7f;
        bool guiada;

        float inicio = -1f;
        // segundos desde o "PARTIR!" (0 antes de a corrida começar)
        public static float TempoCorrida { get { return Atual != null && Atual.inicio >= 0f ? Time.time - Atual.inicio : 0f; } }
        public bool Comecou { get { return inicio >= 0f; } }

        void Awake()
        {
            Atual = this;
            // V2.1 MODO HISTÓRIA: a pista 1 de cada bioma é só o troço de cima do A-B (a meta passa para ~1,5 km);
            // o apanha-fruta também se joga nos circuitos (1 volta, a fruta espalhada por ela)
            if (ITMHistoria.Ativo && fimIdx > 0 && ITMHistoria.PistaAtual.troco && ITMHistoria.PistaAtual.cena == gameObject.scene.name)
                fimIdx = ITMHistoria.FimTroco(fimIdx);
            if (ITMModo.Fruta && fimIdx <= 0) voltas = 1;
            if (ITMOnline.EmCorrida && fimIdx <= 0) voltas = Mathf.Clamp(ITMOnline.RegrasCorrida.voltas, 1, 5);   // V2.2: voltas escolhidas na sala
            KartGame.AI.KartAgent.DefinirPista(pontos, larguras, fimIdx <= 0);   // V2: os bots seguem a linha da pista
            KartGame.AI.KartAgent.Habilidade = ITMHistoria.Ativo ? ITMHistoria.HabilidadeBots : ITMTacasAB.EmBoss ? 1f : new[] { 0.35f, 0.6f, 0.82f, 1f }[Mathf.Clamp(ITMDificuldade.Atual, 0, 3)];
            // V2.1s: bots com cabeça — elástico pela dificuldade (Fácil 0,6 · Normal 1 · Difícil 1,25 · Insano 1,5; história 1,15)
            KartGame.AI.KartAgent.ForcaElastico = ITMHistoria.Ativo ? 1.3f : new[] { 0.7f, 1.1f, 1.35f, 1.6f }[Mathf.Clamp(ITMDificuldade.Atual, 0, 3)];   // V2.1s: um pouco mais forte
            KartGame.AI.KartAgent.Jogador = () => Atual != null ? Atual.KartJogador : null;
            KartGame.AI.KartAgent.EBoss = k => ITMHistoria.EmDesbloqueio && PilotoDe(k) == ITMTacasAB.Ativa.piloto;
            Moedas = 0;
            ITMEventos.Reset();
            ITMMundoEspectro.Talvez();   // v0.9p gigantes, relâmpagos e brasas no Mundo do Espectro
        }

        // chamado pela contagem (ITMIntroCorrida) no "PARTIR!"
        public void Comecar()
        {
            inicio = Time.time;
            if (fimIdx > 0) { ITMEfeitoVelocidade.Criar(); ITMBarraProgresso.Criar(); }   // v0.9j: riscas de velocidade nos mapas de ponto A a B
            if (KartJogador != null) ITMSomPiso.Ligar(KartJogador, ITMGaragemTeste.Raridade(ITMGaragemTeste.KartAtual()));   // v0.9o
            if (ITMTacasAB.EmBoss) { ITMCartaoBoss.Mostrar(false); ITMBossCorrida.Criar(this); }
            ITMLegendaTeclas.Criar();   // v0.9p teclas nas 1.as corridas (v0.9q: o minimapa extra saiu — o HUD já tinha um)
            foreach (var c in corredores) if (c.kart != null) ITMAnimPiloto.De(c.kart);   // v0.9o: caras com expressão em todos
            foreach (var c in corredores) { c.inicioVolta = 0f; if (c.kart != null) { c.kart.SetCanMove(true); ITMDano.De(c.kart); } }
            foreach (var tm in FindObjectsByType<TimeManager>(FindObjectsSortMode.InstanceID)) tm.StartRace();
        }

        IEnumerator Start()
        {
            if (ITMModo.Fruta) ITMFruta.Criar(this);   // v0.9n: apanha-fruta (V2.1: também nos circuitos)
            if (!ITMHistoria.Ativo) ITMAtaque.Criar(this);   // só faz alguma coisa no teste do Editor
            if (ITMHistoria.Ativo) ITMHistoriaCorrida.Criar(this);   // V2.1: meta do troço, cronómetro, caçada, ambiente do boss
            foreach (var k in FindObjectsByType<ArcadeKart>(FindObjectsSortMode.InstanceID))
            {
                var c = new Corredor { kart = k, bot = TemComponente(k.gameObject, "KartAgent"), remoto = k.GetComponent<ITMRemoto>() != null };
                c.idx = MaisProximo(k.transform.position, -1, out _);
                // quem começa atrás da linha conta como volta -1 até a cruzar
                if (c.idx > pontos.Length / 2) c.voltas = -1;
                corredores.Add(c);
                bool j2 = k.GetComponent<ITMJogador2>() != null;
                if (j2) jogador2 = c;
                else if (!c.bot && !c.remoto && jogador == null) jogador = c;
                var it = k.gameObject.GetComponent<ITMItens>();
                if (it == null) it = k.gameObject.AddComponent<ITMItens>();
                it.kart = k; it.bot = c.bot || c.remoto; it.remoto = c.remoto; it.jogadorN = j2 ? 2 : 1;
                if (!c.remoto) ITMConducao.Aplicar(k, c.bot);   // o kart de um amigo não é conduzido aqui
            }
            CriarHud();
            ITMPublico.Montar(this);   // REMAKE: público animado junto à meta
            if (fimIdx > 0) ITMBarreirasAB.Criar(this, pontos, larguras, fimIdx);   // 21/12: pneus + parede invisível antes da partida e depois da meta
            ITMDesempenho.Ligar(gameObject);
            var humanos = new List<ArcadeKart>();
            if (jogador != null) humanos.Add(jogador.kart);
            if (jogador2 != null) humanos.Add(jogador2.kart);
            ITMBermaBots.Criar(pontos, larguras, humanos);
            AfastarCamara();
            if (jogador != null && Camera.main != null) ITMCamaraColisao.Ligar(Camera.main, jogador.kart);
            if (ITMOnline.EmCorrida)
            {
                // V2.2 ONLINE: fim e resultados da sala (sem pódio nem prémios do jogo normal)
                gameObject.AddComponent<ITMOnlineCorrida>().pista = this;
                gameObject.AddComponent<ITMOnlineFim>().pista = this;
            }
            else gameObject.AddComponent<ITMFimCorrida>().pista = this;
            gameObject.AddComponent<ITMPausa>().pista = this;
            if (jogador2 != null) gameObject.AddComponent<ITMMultijogador>().pista = this;
            else if (ITMMultijogador.Ativo) Debug.LogWarning("ITM: modo 2 jogadores ligado, mas o kart do jogador 2 não apareceu");
            // a contagem e o fim da corrida passam a ser nossos (cartões + 3-2-1 + pódio):
            // desliga o fim e a contagem do Karting (já correu o Start dele)
            yield return null;
            foreach (var g in FindObjectsByType<GameFlowManager>(FindObjectsSortMode.InstanceID))
            {
                g.StopAllCoroutines();
                if (g.raceCountdownTrigger != null)
                {
                    g.raceCountdownTrigger.Stop();
                    if (g.raceCountdownTrigger.gameObject.name.Contains("Countdown")) g.raceCountdownTrigger.gameObject.SetActive(false);
                }
                g.enabled = false;
            }
            foreach (var c in corredores) if (c.kart != null) c.kart.SetCanMove(false);
            gameObject.AddComponent<ITMIntroCorrida>().pista = this;
        }

        // Câmara mais afastada e mais alta (as pistas ITM são maiores), como no SuperTuxKart.
        public static Vector3 OffsetCamara = new Vector3(0f, 3.8f, -8.8f);

        static void AfastarCamara()
        {
            // v0.9h fase de teste: com os karts da garagem (maiores) a câmara fica mais atrás e mais baixa, como no AB Go
            bool teste = ITMGaragemTeste.AtivoNaCorrida;
            bool ab = Atual != null && Atual.fimIdx > 0;
            // v0.9k: nos mapas A-B a câmara fica baixa e PERTO do kart (como no AB Go: dá mais sensação de velocidade)
            OffsetCamara = teste && ab ? new Vector3(0f, 1.9f, -5.6f) :   // v0.9o: ainda mais baixa e perto (como no vídeo do AB Go)
                           teste ? new Vector3(0f, 2.9f, -10.6f) : new Vector3(0f, 3.8f, -8.8f);
            const System.Reflection.BindingFlags F = System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.NonPublic;
            foreach (var mb in FindObjectsByType<MonoBehaviour>(FindObjectsSortMode.InstanceID))
            {
                if (mb == null || mb.GetType().Name != "CinemachineVirtualCamera") continue;
                // lente um pouco mais aberta
                var fl = mb.GetType().GetField("m_Lens", F);
                if (fl != null)
                {
                    object lente = fl.GetValue(mb);
                    var fov = lente.GetType().GetField("FieldOfView");
                    if (fov != null) fov.SetValue(lente, ab ? 70f : 64f);   // v0.9o: lente mais aberta nas descidas
                    // v0.6.4: não desenha o que o nevoeiro já esconde (nos mapas com nevoeiro perto, como o Submerso,
                    // a câmara desenhava tudo até 1,5 km)
                    var longe = lente.GetType().GetField("FarClipPlane");
                    if (longe != null) longe.SetValue(lente, ITMDesempenho.Distancia(1500f));
                    fl.SetValue(mb, lente);
                }
                // distância da câmara ao kart (componente Transposer, escondido dentro da câmara)
                foreach (var c in mb.GetComponentsInChildren<MonoBehaviour>(true))
                {
                    if (c == null || c.GetType().Name != "CinemachineTransposer") continue;
                    var fo = c.GetType().GetField("m_FollowOffset", F);
                    if (fo != null) fo.SetValue(c, OffsetCamara);
                }
            }
        }

        // ------------------------------------------------------------ posição / fim
        public int TotalCorredores { get { return corredores.Count; } }
        // fim: com 2 jogadores, quando os dois acabam (ou 25 s depois do primeiro)
        public bool JogadorTerminou
        {
            get
            {
                bool a = jogador != null && jogador.voltas >= voltas;
                if (jogador2 == null) return a;
                bool b = jogador2.voltas >= voltas;
                if ((a || b) && fimPrimeiro < 0f) fimPrimeiro = Time.time;
                return (a && b) || (fimPrimeiro >= 0f && Time.time - fimPrimeiro > 25f);
            }
        }
        // v0.9p: metros percorridos (amostras de 2 m, voltas incluídas) — para a distância ao boss
        public float MetrosDe(ArcadeKart k)
        {
            int n = pontos != null ? pontos.Length : 1;
            foreach (var c in corredores) if (c.kart == k)
                {
                    // V2.1s (tester: "quando o boss chega ao fim o contador soma 7 km"): nas A-B, ao cruzar a meta a volta
                    // passa a 1 e somava a pista inteira outra vez -> fica preso na meta
                    if (fimIdx > 0) return (c.voltas >= 1 ? fimIdx : Mathf.Min(c.idx, fimIdx)) * 2f;
                    return c.Progresso(n) * 2f;
                }
            return 0f;
        }
        // 0 na partida, 1 na meta: ponto A a B ou voltas
        public float Avanco(ArcadeKart k) { return Mathf.Clamp01(MetrosDe(k) / Mathf.Max(1f, (fimIdx > 0 ? fimIdx : (pontos != null ? pontos.Length : 1) * Mathf.Max(1, voltas)) * 2f)); }
        // v0.9q: o ESPECTRO (boss) teletransporta-se para perto de "alvo": metrosAtras < 0 = à frente; lateral em metros
        public bool Teletransportar(ArcadeKart k, ArcadeKart alvo, float metrosAtras, float lateral)
        {
            if (pontos == null || pontos.Length < 4 || k == null || alvo == null) return false;
            Corredor ck = null, ca = null;
            foreach (var c in corredores) { if (c.kart == k) ck = c; if (c.kart == alvo) ca = c; }
            if (ck == null || ca == null) return false;
            int n = pontos.Length;
            int i = ca.idx - Mathf.RoundToInt(metrosAtras / 2f);
            if (fimIdx > 0) i = Mathf.Clamp(i, 1, Mathf.Max(1, fimIdx - 3)); else i = (i % n + n) % n;
            int j = fimIdx > 0 ? Mathf.Min(i + 2, n - 1) : (i + 2) % n;
            Vector3 fr = pontos[j] - pontos[i]; fr.y = 0f; if (fr.sqrMagnitude < 1e-4f) fr = alvo.transform.forward; fr.Normalize();
            Vector3 dir = Vector3.Cross(Vector3.up, fr);
            float w = larguras != null && i < larguras.Length ? larguras[i] : 5f;
            Vector3 pos = pontos[i] + dir * Mathf.Clamp(lateral, -w + 1.5f, w - 1.5f) + Vector3.up * 0.6f;
            var rb = k.GetComponent<Rigidbody>(); var rba = alvo.GetComponent<Rigidbody>();
            k.transform.SetPositionAndRotation(pos, Quaternion.LookRotation(fr, Vector3.up));
            if (rb != null)
            {
                rb.position = pos; rb.rotation = k.transform.rotation;
                float v = rba != null ? rba.linearVelocity.magnitude : 25f;
                rb.linearVelocity = fr * Mathf.Max(v, 20f); rb.angularVelocity = Vector3.zero;
            }
            if (ck.voltas == ca.voltas || fimIdx > 0) { ck.idx = i; ck.melhorProg = ck.Progresso(n); }
            ck.presoT = ck.foraT = ck.contramaoT = ck.viradoT = 0f;
            return true;
        }

        public bool Terminou(ArcadeKart k)
        {
            foreach (var c in corredores) if (c.kart == k) return c.voltas >= voltas;
            return false;
        }
        public ArcadeKart KartJogador2 { get { return jogador2 != null ? jogador2.kart : null; } }
        public int Volta(ArcadeKart k)
        {
            foreach (var c in corredores) if (c.kart == k) return Mathf.Clamp(c.voltas + 1, 1, voltas);
            return 1;
        }
        public int Posicao(ArcadeKart k)
        {
            Corredor e = null;
            foreach (var c in corredores) if (c.kart == k) e = c;
            if (e == null) return 1;
            int n = pontos.Length, pos = 1;
            float pj = e.Progresso(n);
            foreach (var c in corredores) if (c != e && c.kart != null && c.Progresso(n) > pj) pos++;
            return pos;
        }
        // v0.9l: progresso de cada corredor num mapa de ponto A a B (0 = partida, 1 = meta), para a barra no topo
        public void Progressos(List<KeyValuePair<ArcadeKart, float>> l)
        {
            l.Clear();
            foreach (var c in corredores)
            {
                if (c.kart == null) continue;
                float f = c.voltas >= voltas ? 1f : c.voltas < 0 ? 0f : Mathf.Clamp01(c.idx / (float)Mathf.Max(1, fimIdx));
                l.Add(new KeyValuePair<ArcadeKart, float>(c.kart, f));
            }
        }

        public ArcadeKart KartJogador { get { return jogador != null ? jogador.kart : null; } }
        public Canvas Hud { get; private set; }

        public int PosicaoJogador()
        {
            if (jogador == null) return 1;
            int n = pontos.Length, pos = 1;
            float pj = jogador.Progresso(n);
            foreach (var c in corredores) if (c != jogador && c.kart != null && c.Progresso(n) > pj) pos++;
            return pos;
        }

        // Karts ordenados do 1.º ao último
        // v0.6.4: calculada uma vez por frame (o HUD, os itens e os obstáculos pediam-na várias vezes por frame)
        List<ArcadeKart> classifCache; int classifFrame = -1;
        public List<ArcadeKart> Classificacao()
        {
            if (classifFrame == Time.frameCount && classifCache != null) return classifCache;
            classifFrame = Time.frameCount;
            classifCache = ClassificacaoNova();
            return classifCache;
        }

        List<ArcadeKart> ClassificacaoNova()
        {
            int n = pontos.Length;
            var l = new List<Corredor>();
            foreach (var c in corredores) if (c.kart != null) l.Add(c);
            l.Sort((a, b) => b.Progresso(n).CompareTo(a.Progresso(n)));
            var r = new List<ArcadeKart>();
            foreach (var c in l) r.Add(c.kart);
            return r;
        }

        // Que personagem ITM conduz este kart (pelo nome "Piloto ITM: ..."); -1 se ainda não há.
        // V2.1s: muda em cada corrida (as personalidades dos bots não se repetem sempre iguais)
        public static int TempoInicioSemente = System.Environment.TickCount;
        public static int PilotoDe(ArcadeKart k)
        {
            if (k == null) return -1;
            foreach (var t in k.GetComponentsInChildren<Transform>(true))
            {
                if (!t.name.StartsWith("Piloto ITM: ")) continue;
                string n = t.name.Substring("Piloto ITM: ".Length);
                for (int i = 0; i < ITMPersonagens.ITMElenco.Nomes.Length; i++) if (ITMPersonagens.ITMElenco.Nomes[i] == n) return i;
            }
            return -1;
        }

        public int NumPontos { get { return pontos != null ? pontos.Length : 0; } }
        public Vector3 PontoDaPista(int i) { return pontos[((i % pontos.Length) + pontos.Length) % pontos.Length]; }

        static bool TemComponente(GameObject g, string tipo)
        {
            foreach (var c in g.GetComponents<MonoBehaviour>()) if (c != null && c.GetType().Name == tipo) return true;
            return false;
        }

        // Ponto da linha central mais perto. Se "perto" >= 0, procura só à volta desse índice.
        public int MaisProximo(Vector3 p, int perto, out float dist)
        {
            int n = pontos.Length, melhor = 0;
            float md = float.MaxValue;
            int a = 0, b = n;
            if (perto >= 0) { a = perto - 25; b = perto + 25; }
            for (int j = a; j < b; j++)
            {
                int i = ((j % n) + n) % n;
                float dx = pontos[i].x - p.x, dz = pontos[i].z - p.z, dy = pontos[i].y - p.y;
                float d = dx * dx + dz * dz + (Mathf.Abs(dy) > 3f ? dy * dy * 4f : 0f);
                if (d < md) { md = d; melhor = i; }
            }
            dist = Mathf.Sqrt(md);
            return melhor;
        }

        // V2: no Unity 6 os textos TextMeshPro do Karting voltaram a aparecer ("Current: 0:01:40" e "Laps 0/1").
        // Durante os primeiros 20 s da corrida apaga-os (o HUD do ITM já mostra o tempo e as voltas).
        float limparHudT;
        void LimparHudKarting()
        {
            if (Time.time < limparHudT) return;   // V2.1: a corrida toda (aos 26 s o "Current:" voltava a aparecer)
            limparHudT = Time.time + (Time.timeSinceLevelLoad < 20f ? 1f : 3f);
            // 21/12: o painel "COMPLETA AS 3 VOLTAS! 0/3" do Karting (riscado e meio tapado) repetia o "VOLTA 1/3": sai
            foreach (var ob in FindObjectsByType<ObjectiveHUDManger>(FindObjectsSortMode.None))
                if (ob.objectivePanel != null)
                {
                    var cg = ob.objectivePanel.GetComponent<CanvasGroup>(); if (cg == null) cg = ob.objectivePanel.gameObject.AddComponent<CanvasGroup>();
                    cg.alpha = 0f; cg.blocksRaycasts = false;
                }
            foreach (var tx in FindObjectsByType<TMPro.TMP_Text>(FindObjectsSortMode.None))
            {
                if (tx == null) continue;
                string s = tx.text;
                if (string.IsNullOrEmpty(s)) continue;
                if (s.StartsWith("Current") || s.StartsWith("Best") || s.StartsWith("Laps") || s.StartsWith("Lap ")) tx.gameObject.SetActive(false);
            }
        }

        void Update()
        {
            LimparHudKarting();
            if (pontos == null || pontos.Length < 2) return;
            // 21/12 ADMIN: CTRL+SHIFT+ALT+F acaba a corrida já, com o jogador em 1.º (para testar os mapas depressa)
            if (Comecou && jogador != null && jogador.voltas < voltas && !ITMOnline.EmCorrida && ITMAdmin.Combo() && Input.GetKeyDown(KeyCode.F))
            {
                while (jogador.temposVolta.Count < voltas) { jogador.temposVolta.Add(Mathf.Max(1f, TempoCorrida - jogador.inicioVolta)); jogador.inicioVolta = TempoCorrida; }
                jogador.voltas = voltas; jogador.tempoFim = TempoCorrida;
                if (jogador2 != null && jogador2.voltas < voltas) { jogador2.voltas = voltas; jogador2.tempoFim = TempoCorrida + 1f; }
                ITMAvisos.Mostrar("ADMIN: CORRIDA ACABADA", "CTRL+SHIFT+ALT+F", ITMUI.Amarelo);
            }
            int n = pontos.Length;
            // as verificações (preso, contramão, fora da pista) só contam depois do PARTIR!
            float t = Comecou ? Time.time - inicio + 4f : 0f;
            // v0.9p: antes do PARTIR! os karts ficam quietos na grelha (nas descidas escorregavam até ao kart da frente)
            if (!Comecou)
                foreach (var c0 in corredores)
                {
                    var rb0 = c0.kart != null ? c0.kart.Rigidbody : null;
                    if (rb0 == null || rb0.isKinematic) continue;
                    rb0.linearVelocity = new Vector3(0f, Mathf.Min(0f, rb0.linearVelocity.y), 0f);
                    rb0.angularVelocity = Vector3.zero;
                }
            foreach (var c in corredores)
            {
                if (c.kart == null) continue;
                Vector3 pos = c.kart.transform.position;
                float dist;
                int novo = MaisProximo(pos, c.idx, out dist);
                if (dist > 30f) novo = MaisProximo(pos, -1, out dist);
                if (c.idx > n * 3 / 4 && novo < n / 4)
                {
                    c.voltas++;
                    if (c.voltas >= 1 && Comecou && c.temposVolta.Count < c.voltas)
                    {
                        c.temposVolta.Add(TempoCorrida - c.inicioVolta);
                        c.inicioVolta = TempoCorrida;
                    }
                    if (c.voltas >= voltas && c.tempoFim < 0f && Comecou) c.tempoFim = TempoCorrida;
                }
                else if (c.idx < n / 4 && novo > n * 3 / 4) c.voltas--;
                // ponto A -> ponto B: chegar à meta (fimIdx) acaba a corrida
                if (fimIdx > 0 && c.voltas == 0 && c.idx < fimIdx && novo >= fimIdx && novo < fimIdx + 60)
                {
                    c.voltas = voltas;
                    if (Comecou) { c.temposVolta.Add(TempoCorrida - c.inicioVolta); if (c.tempoFim < 0f) c.tempoFim = TempoCorrida; }
                }
                c.idx = novo;
                if (c.remoto) continue;   // V2.2: o resto (contramão, fora da pista, resgates) é tratado no PC do amigo

                // contramão ou kart virado: conta uns segundos e volta a pôr o kart na pista
                if (t > 6f)
                {
                    Vector3 dirPista = pontos[(novo + 4) % n] - pontos[novo]; dirPista.y = 0f;
                    Vector3 frente = c.kart.transform.forward; frente.y = 0f;
                    Vector3 vel3 = c.kart.Rigidbody != null ? c.kart.Rigidbody.linearVelocity : Vector3.zero; vel3.y = 0f;
                    float velF = vel3.magnitude;
                    // v0.9o: conta o SENTIDO EM QUE O KART ANDA (dar ré muito tempo também é contramão), não para onde aponta
                    bool contramao = velF > 3f && Vector3.Dot(vel3 / velF, dirPista.normalized) < -0.35f;
                    // v0.9p: atirado para trás por uma pancada/pião (virado para a frente e sem dar ré) não é contramão
                    if (contramao)
                    {
                        var itc = c.kart.GetComponent<ITMItens>();
                        bool atordoado = (itc != null && itc.giroT > 0f) || ITMDano.GolpeRecente(c.kart);
                        bool deFrente = Vector3.Dot(frente.normalized, dirPista.normalized) > 0.2f;
                        if (atordoado || (deFrente && !c.kart.Input.Brake)) { contramao = false; c.contramaoT = 0f; }
                    }
                    bool virado = c.kart.transform.up.y < 0.35f;
                    if (ITMAtalho.Isento(c.kart)) { contramao = false; virado = false; }
                    c.contramaoT = contramao ? c.contramaoT + Time.deltaTime : 0f;
                    if (contramao && c.idxContramao < 0) c.idxContramao = novo;
                    if (!contramao) c.idxContramao = -1;
                    // com turbo ou modo lenda andava-se MUITO para trás antes do tempo acabar: agora volta logo aos 20 m
                    bool longe = contramao && c.idxContramao >= 0 && Vector3.Distance(pontos[c.idxContramao], pos) > 20f;
                    c.viradoT = virado ? c.viradoT + Time.deltaTime : 0f;
                    // v0.6.4: kart virado -> endireita-se ALI MESMO ao fim de 0,6 s (antes esperava-se uns segundos
                    // e voltava para trás na pista: era irritante). Só volta para trás se continuar virado.
                    if (virado && c.viradoT > 0.6f && c.viradoT - Time.deltaTime <= 0.6f)
                    {
                        var cd = c.kart.GetComponent<ITMConducao>();
                        if (cd != null) { cd.Endireitar(true); if (c == jogador) Mensagem("A ENDIREITAR!"); }
                    }
                    float limite = c.bot ? 2.5f : TempoAviso;
                    if (c.contramaoT > limite || c.viradoT > limite || longe)
                    {
                        if (c.idxContramao >= 0) c.idx = c.idxContramao;   // volta ao sítio onde virou para trás
                        Resgatar(c); c.contramaoT = c.viradoT = 0f; c.idxContramao = -1;
                    }
                }

                if (c.bot && Comecou) AjudarBot(c, novo, dist);
                if (c.bot && t > 7f && !ITMPoderesFX.Isento(c.kart))   // v0.9o: a voar/mergulhar (poderes) não conta
                {
                    float vel = c.kart.Rigidbody != null ? c.kart.Rigidbody.linearVelocity.magnitude : 1f;
                    c.presoT = vel < 1.5f ? c.presoT + Time.deltaTime : 0f;
                    // fora da pista: conta a partir da berma (antes só a 15 m do centro: nos mapas sem muros,
                    // como as Nuvens, os bots já iam a cair quando começava a contar)
                    float largB = larguras != null && larguras.Length == pontos.Length ? larguras[novo] : foraDaPista - 3f;
                    c.foraT = dist > largB + 3f ? c.foraT + Time.deltaTime : 0f;
                    // preso numa parede (ainda se mexe um pouco, mas não avança na pista)
                    float prog = c.Progresso(n);
                    if (prog > c.melhorProg + 2f) { c.melhorProg = prog; c.semProgT = 0f; }
                    else c.semProgT += Time.deltaTime;
                    // caiu? compara com a altura da pista ali (os mapas novos têm partes abaixo de 0)
                    if (pos.y < pontos[novo].y - 3.5f || c.presoT > 3.5f || c.foraT > 1.2f || c.semProgT > 5f)
                    {
                        Resgatar(c);
                        c.semProgT = 0f; c.melhorProg = c.Progresso(n) - 3f;
                    }
                }
                else if (!c.bot && t > 4f && (ITMAtalho.Isento(c.kart) || ITMPoderesFX.Isento(c.kart)))
                {
                    // num atalho (ou a voar para ele): não conta como fora da pista
                    c.foraT = c.muroT = c.caiuT = 0f; c.semProgT = 0f;
                }
                else if (!c.bot && t > 4f)
                {
                    // jogador: caiu, ou saiu da pista (passou o muro) há uns segundos -> volta ao último sítio da pista
                    float larg = larguras != null && larguras.Length == pontos.Length ? larguras[novo] : foraDaPista;
                    // v0.9o: fora da estrada, ao lado da berma, também conta (antes só a 4,5 m e dava para fugir aos
                    // obstáculos pela berma); nos mapas A-B (sem muros) ainda mais cedo
                    c.foraT = dist > larg + (fimIdx > 0 ? 2.5f : 3.5f) ? c.foraT + Time.deltaTime : 0f;
                    // do lado de fora do muro (ex.: um salto sem querer numa subida) e sem avançar -> também volta
                    c.muroT = dist > larg + 1.3f ? c.muroT + Time.deltaTime : 0f;
                    float prog = c.Progresso(n);
                    if (prog > c.melhorProg + 2f) { c.melhorProg = prog; c.semProgT = 0f; }
                    else c.semProgT += Time.deltaTime;
                    bool caiu = pos.y < pontos[novo].y - 5f && dist > 3f;
                    c.caiuT = caiu ? c.caiuT + Time.deltaTime : 0f;
                    if (c.caiuT > 0.6f || pos.y < pontos[novo].y - 12f || c.foraT > (fimIdx > 0 ? 1.0f : 1.3f) || (c.muroT > 2f && c.semProgT > 2f))
                    {
                        Resgatar(c);
                        c.semProgT = c.muroT = c.caiuT = 0f; c.melhorProg = c.Progresso(n) - 3f;
                        ITMEventos.De(c == jogador2 ? 2 : 1).foraPista++;
                        if (c == jogador2) ITMMultijogador.Mensagem2("FORA DA PISTA!");
                        else Mensagem("FORA DA PISTA!");
                    }
                }
            }

            // v0.9o 2 JOGADORES: quem chega primeiro fica parado na meta à espera do outro (antes continuava a andar)
            if (jogador2 != null)
                foreach (var cj in new[] { jogador, jogador2 })
                {
                    if (cj == null || cj.kart == null || cj.voltas < voltas) continue;
                    if (!cj.parado) { cj.parado = true; ITMMultijogador.Mensagem2(cj == jogador2 ? "CHEGASTE! À ESPERA DO JOGADOR 1..." : ""); if (cj == jogador) Mensagem("CHEGASTE! À ESPERA DO JOGADOR 2..."); }
                    cj.kart.SetCanMove(false);
                    var rbp = cj.kart.Rigidbody;
                    if (rbp != null) rbp.linearVelocity = Vector3.Lerp(rbp.linearVelocity, new Vector3(0f, rbp.linearVelocity.y, 0f), Time.deltaTime * 3f);
                }

            if (Comecou) EstatisticasPosicao(jogador, 1);
            if (Comecou) EstatisticasPosicao(jogador2, 2);

            if (jogador != null && Input.GetKeyDown(KeyCode.R)) Resgatar(jogador);
            if (jogador2 != null && Input.GetKeyDown(KeyCode.Backspace)) Resgatar(jogador2);

            // aviso no ecrã para o jogador
            if (tAvisoPista != null && jogador != null)
            {
                float tv = Mathf.Max(jogador.contramaoT, jogador.viradoT);
                if (tv > 0.4f)
                {
                    string o = jogador.viradoT >= jogador.contramaoT ? "KART VIRADO!" : "CONTRAMÃO!";
                    tAvisoPista.text = o + "\n<size=40><color=#FFFFFF>A voltar à pista em " + Mathf.CeilToInt(TempoAviso - tv) + "...</color></size>";
                    faixaAviso.gameObject.SetActive(true);
                    faixaAviso.rectTransform.localScale = Vector3.one * (1f + 0.04f * Mathf.Sin(Time.time * 10f));
                }
                else { tAvisoPista.text = ""; if (faixaAviso.gameObject.activeSelf) faixaAviso.gameObject.SetActive(false); }
            }

            AtualizarHud();
        }

        // Os bots não caem tanto da pista (importante nos mapas sem muros, como a Cidade das Nuvens):
        // quando se aproximam da borda, são empurrados de volta para o meio e perdem a velocidade para fora.
        void AjudarBot(Corredor c, int idx, float dist)
        {
            var rb = c.kart.Rigidbody;
            if (rb == null || larguras == null || larguras.Length != pontos.Length) return;
            float limite = larguras[idx] * 0.55f;
            if (dist <= limite) return;
            Vector3 centro = pontos[idx] - c.kart.transform.position; centro.y = 0f;
            if (centro.sqrMagnitude < 0.01f) return;
            centro.Normalize();
            var v = rb.linearVelocity;
            float paraFora = -Vector3.Dot(v, centro);
            // v0.6.4: perto da borda (mapas sem muro, como as Nuvens, os bots ainda caíam muito) corta logo
            // TODA a velocidade para fora e, se já passou a berma, volta a pô-lo dentro da estrada
            bool borda = dist > larguras[idx] * 0.8f;
            if (paraFora > 0f) v += centro * paraFora * (borda ? 1f : Mathf.Clamp01(Time.deltaTime * 8f));
            v += centro * Mathf.Min(dist - limite, 4f) * (borda ? 12f : 6f) * Time.deltaTime;
            rb.linearVelocity = v;
            if (dist > larguras[idx] + 0.3f && Mathf.Abs(c.kart.transform.position.y - pontos[idx].y) < 2.5f)
            {
                Vector3 dentro = c.kart.transform.position + centro * (dist - larguras[idx] * 0.85f);
                rb.position = new Vector3(dentro.x, rb.position.y, dentro.z);
            }
        }

        void EstatisticasPosicao(Corredor c, int j)
        {
            if (c == null || c.kart == null || c.voltas >= voltas || corredores.Count < 2) return;
            var st = ITMEventos.De(j);
            int p = Posicao(c.kart);
            if (p >= corredores.Count) { st.tempoEmUltimo += Time.deltaTime; st.foiUltimo = true; }
            // a 10% da meta guarda a posição (para a conquista FOTO-FINISH)
            float prog = (c.voltas * (float)pontos.Length + c.idx) / (voltas * (float)pontos.Length);
            if (prog > 0.9f && st.posicaoAntesDoFim == 99) st.posicaoAntesDoFim = p;
        }

        public float TempoFinal(ArcadeKart k)
        {
            foreach (var c in corredores) if (c.kart == k) return c.tempoFim;
            return -1f;
        }

        public List<float> TemposVolta(ArcadeKart k)
        {
            foreach (var c in corredores) if (c.kart == k) return c.temposVolta;
            return new List<float>();
        }

        // Põe o kart de volta no centro da pista, virado para a frente.
        // v0.9o: o kart partido volta ao último "checkpoint" — uns metros atrás na estrada, no meio da pista e virado
        // para a frente (e não no sítio onde rebentou, muitas vezes encostado ao obstáculo ou fora da estrada)
        public static void ResgatarKart(ArcadeKart k, float metrosAtras = 20f)
        {
            if (Atual == null || k == null) return;
            foreach (var c in Atual.corredores) if (c.kart == k) { Atual.Resgatar(c, metrosAtras); return; }
        }

        // 22/12: há alguma coisa (troncos, bidões, bolas...) à frente nesta faixa? Muros, chão e karts não contam.
        static readonly RaycastHit[] batidas = new RaycastHit[16];
        public static bool FaixaLivre(Vector3 p, Vector3 dir, float dist)
        {
            if (dir.sqrMagnitude < 1e-4f) return true;
            int q = Physics.BoxCastNonAlloc(p + Vector3.up * 1.15f, new Vector3(1.05f, 0.4f, 0.3f), dir.normalized, batidas, Quaternion.LookRotation(dir.normalized, Vector3.up), dist, ~(1 << 2), QueryTriggerInteraction.Ignore);
            for (int i = 0; i < q; i++)
            {
                var c = batidas[i].collider; if (c == null || c is TerrainCollider || c.GetComponentInParent<ArcadeKart>() != null) continue;
                if (batidas[i].normal.y > 0.75f) continue;   // rampas e lombas
                return false;
            }
            return true;
        }
        // desvio lateral (m) mais perto de "atual" em que os próximos "dist" metros da pista estão livres; 999 = nenhum
        public float FaixaMaisPerto(int i, float atual, float dist)
        {
            Vector3 p = PontoDaPista(i), dir = PontoDaPista(i + Mathf.Max(2, Mathf.RoundToInt(dist * 0.5f))) - p, r = Vector3.Cross(Vector3.up, dir); r.y = 0f; r.Normalize();
            float w = Mathf.Max(1f, (larguras != null && larguras.Length > 0 ? larguras[((i % larguras.Length) + larguras.Length) % larguras.Length] : 6f) - 1.6f), melhor = 999f;
            for (int k = -3; k <= 3; k++)
            {
                float l = w * k / 3f; if (melhor < 900f && Mathf.Abs(l - atual) >= Mathf.Abs(melhor - atual)) continue;
                if (FaixaLivre(p + r * l, dir, dist)) melhor = l;
            }
            return melhor;
        }

        void Resgatar(Corredor c) { Resgatar(c, 0f); }

        void Resgatar(Corredor c, float metrosAtras)
        {
            int n = pontos.Length;
            // V2.1: num A-B, perto da partida o "c.idx - 2" dava a volta para o FIM da pista; agora fica no 0
            int i = fimIdx > 0 ? Mathf.Clamp(c.idx - 2, 0, n - 1) : ((c.idx - 2) % n + n) % n;
            // recua pela estrada até somar os metros pedidos (nos A-B nunca para trás da partida)
            float d = 0f;
            while (d < metrosAtras)
            {
                int j = (i - 1 + n) % n;
                if (fimIdx > 0 && j > i) break;
                d += Vector3.Distance(pontos[i], pontos[j]);
                i = j;
            }
            Vector3 p = pontos[i];
            Vector3 dir3 = pontos[(i + 3) % n] - p;
            Vector3 dir = dir3; dir.y = 0;
            if (dir.sqrMagnitude < 0.001f) { dir = Vector3.forward; dir3 = dir; }
            // 22/12: se a faixa do meio tiver troncos/bidões à frente, volta numa faixa livre (antes ficava preso no mesmo monte)
            float livre = FaixaMaisPerto(i, 0f, 16f);
            if (livre < 900f) { var dd = Vector3.Cross(Vector3.up, dir).normalized; p += dd * livre; }
            var rb = c.kart.Rigidbody;
            if (rb != null) { rb.linearVelocity = Vector3.zero; rb.angularVelocity = Vector3.zero; }
            c.kart.transform.SetPositionAndRotation(p + Vector3.up * 0.8f, Quaternion.LookRotation(dir3.normalized, Vector3.up));
            if (rb != null) { rb.position = c.kart.transform.position; rb.rotation = c.kart.transform.rotation; }
            c.presoT = c.foraT = 0f;
            var cond = c.kart.GetComponent<ITMConducao>();
            if (cond != null) cond.CancelarMiniTurbo();
            if (c.bot) AcertarAgente(c.kart, p, dir);
            else EncaixarCamaras();
        }

        // V2.1: depois de pôr o kart de volta na pista a câmara do Cinemachine ficava para trás (amortecimento) e a correção
        // das paredes encostava-a a 1,6 m do kart -> no vídeo do Rio A-B via-se o kart/piloto GIGANTE a encher o ecrã.
        // Assim a câmara salta logo para trás do kart.
        static void EncaixarCamaras()
        {
            foreach (var mb in FindObjectsByType<MonoBehaviour>(FindObjectsSortMode.None))
            {
                if (mb == null || !mb.GetType().Name.StartsWith("CinemachineVirtualCamera")) continue;
                var pr = mb.GetType().GetProperty("PreviousStateIsValid");
                if (pr != null && pr.CanWrite) pr.SetValue(mb, false);
            }
        }

        // O bot (ML-Agents) guarda qual é o próximo checkpoint; depois de o pormos na pista
        // acertamos esse número para ele não dar meia-volta à procura de um checkpoint que ficou para trás.
        public static void AcertarAgente(ArcadeKart k, Vector3 pos, Vector3 dir)
        {
            foreach (var mb in k.GetComponents<MonoBehaviour>())
            {
                if (mb == null || mb.GetType().Name != "KartAgent") continue;
                var t = mb.GetType();
                var fCols = t.GetField("Colliders");
                var fIdx = t.GetField("m_CheckpointIndex", System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic);
                var cols = fCols != null ? fCols.GetValue(mb) as Collider[] : null;
                if (cols == null || cols.Length == 0 || fIdx == null) return;
                int melhor = 0; float md = float.MaxValue;
                for (int i = 0; i < cols.Length; i++)
                {
                    if (cols[i] == null) continue;
                    float d = (cols[i].transform.position - pos).sqrMagnitude;
                    if (d < md) { md = d; melhor = i; }
                }
                bool aFrente = Vector3.Dot(cols[melhor].transform.position - pos, dir) > 0f;
                int idx = aFrente ? melhor - 1 : melhor;
                if (idx < 0) idx += cols.Length;
                fIdx.SetValue(mb, idx);
                return;
            }
        }

        // ------------------------------------------------------------ moedas e mensagens
        public static void ApanhouMoeda(ArcadeKart k, int quantas)
        {
            if (Atual == null || k == null) return;
            // cada moeda desta corrida dá um pouco de velocidade (a todos, bots incluídos)
            var cond = k.GetComponent<ITMConducao>();
            if (cond != null) for (int i = 0; i < quantas; i++) cond.ApanhouMoeda();
            int j = ITMEventos.Jogador(k);
            if (j == 0) return;
            if (j == 1) Moedas += quantas;
            ITMEventos.De(j).moedas += quantas;
            ITMLoja.Ganhar(quantas); // fica guardada na carteira para comprar pilotos e karts
            if (j == 1) ITMSons.MoedaApanhada();   // V2.1r: "pop" subtil (testers: sem som era estranho)
        }

        public static bool EJogador(ArcadeKart k)
        {
            return Atual != null && Atual.jogador != null && Atual.jogador.kart == k;
        }

        public static void Mensagem(string t)
        {
            if (Atual == null || Atual.tMensagem == null) return;
            Atual.tMensagem.text = t;
            Atual.mensagemT = 1.6f;
        }

        // ------------------------------------------------------------ HUD
        void CriarHud()
        {
            Canvas cv;
            var palco = ITMUI.NovoCanvas("HUD ITM", 5, out cv);
            Hud = cv;
            // HUD agarrado aos cantos do ecrã (não ao palco)
            var raiz = (RectTransform)cv.transform;

            var caixa = ITMUI.Img(raiz, "CaixaPosicao", "Sprites/painel", new Color(0.118f, 0.133f, 0.250f, 0.8f));
            var cr = caixa.rectTransform;
            cr.anchorMin = cr.anchorMax = new Vector2(1, 0); cr.pivot = new Vector2(1, 0);
            cr.sizeDelta = new Vector2(260, 170); cr.anchoredPosition = new Vector2(-30, 270);
            var mold = ITMUI.Img(caixa.transform, "Moldura", "Sprites/moldura", ITMUI.Laranja);
            ITMUI.Encher(mold.rectTransform);

            tPosicao = ITMUI.Txt(caixa.transform, "Posicao", "1.º", 78, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.Local(tPosicao.rectTransform, 0, 30, 280, 100);
            ITMUI.Contorno(tPosicao, ITMUI.AzulEscuro, 3);

            var moeda = ITMUI.Img(caixa.transform, "IconeMoeda", "Sprites/circulo", ITMUI.Amarelo);
            ITMUI.Local(moeda.rectTransform, -70, -48, 40, 40);
            ITMUI.Contorno(moeda, ITMUI.Hex("B07A10"), 3);
            tMoedas = ITMUI.Txt(caixa.transform, "Moedas", "x 0", 40, Color.white, TextAnchor.MiddleLeft);
            ITMUI.Local(tMoedas.rectTransform, 40, -48, 160, 50);

            tMensagem = ITMUI.Txt(palco, "Mensagem", "", 84, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(tMensagem.rectTransform, 960, fimIdx > 0 ? 372 : 300, 1400, 120);
            ITMUI.Contorno(tMensagem, ITMUI.AzulEscuro, 5);

            // 22/12: aviso de CONTRAMÃO só com texto (sem fundo), grande, vermelho com contorno escuro grosso
            faixaAviso = ITMUI.Img(palco, "FaixaAviso", null, new Color(0f, 0f, 0f, 0f));
            ITMUI.PosC(faixaAviso.rectTransform, 960, 430, 1100, 190);
            faixaAviso.gameObject.SetActive(false);
            tAvisoPista = ITMUI.Txt(faixaAviso.transform, "AvisoPista", "", 92, ITMUI.Hex("ff4a4a"), TextAnchor.MiddleCenter);
            tAvisoPista.font = ITMUI.FonteTitulo;
            ITMUI.Local(tAvisoPista.rectTransform, 0, 0, 1060, 180);
            ITMUI.Contorno(tAvisoPista, ITMUI.AzulEscuro, 8); ITMUI.Sombra(tAvisoPista, Color.black, 5);

            tAjuda = ITMUI.Txt(raiz, "Ajuda", "R = voltar à pista", 26, Color.white, TextAnchor.LowerLeft);
            var ar = tAjuda.rectTransform;
            ar.anchorMin = ar.anchorMax = new Vector2(0, 0); ar.pivot = new Vector2(0, 0);
            ar.sizeDelta = new Vector2(600, 40); ar.anchoredPosition = new Vector2(30, 330);
            ITMUI.Sombra(tAjuda, Color.black, 2);
            tAjuda.text = jogador2 != null ? "WASD · SHIFT = derrapar · ESPAÇO = saltar · E = item · R = voltar"
                                           : "SHIFT = derrapar (mini-turbo)   ·   ESPAÇO = saltar   ·   E = usar item   ·   R = voltar à pista";
            ajudaT = 10f;
            // v0.9o 1.ª CORRIDA GUIADA: nas 3 primeiras corridas de sempre, as dicas aparecem uma de cada vez, grandes e ao
            // centro, durante o primeiro minuto (aprende-se a jogar a jogar, em vez de ler o tutorial)
            guiada = jogador2 == null && ITMProgresso.Contador("corridas") < 5;   // v0.9p: 5 corridas guiadas (eram 3)
            if (guiada)
            {
                ar.anchorMin = ar.anchorMax = new Vector2(0.5f, 0); ar.pivot = new Vector2(0.5f, 0);
                ar.sizeDelta = new Vector2(1400, 60); ar.anchoredPosition = new Vector2(0, 250);
                tAjuda.alignment = TextAnchor.MiddleCenter; tAjuda.fontSize = 36;
                ITMUI.Contorno(tAjuda, ITMUI.AzulEscuro, 3f);
            }

            // V2.1s: avisar que a condução assistida está ligada e onde se desliga
            if (jogador2 == null && ITMAssistencia.Ligada)
                ITMAvisos.Mostrar("CONDUÇÃO ASSISTIDA LIGADA", "o kart acelera sozinho e não sai da estrada · desliga em OPÇÕES (no menu ou na pausa)", ITMUI.Amarelo);
            var hud = gameObject.AddComponent<ITMHud>();
            hud.pista = this;
            hud.Montar(cv);
        }

        void AtualizarHud()
        {
            if (tPosicao == null) return;
            int n = pontos.Length;
            if (jogador != null && jogador.kart != null)
            {
                int pos = PosicaoJogador();
                tPosicao.text = pos + ".º<size=40> / " + corredores.Count + "</size>";
            }
            tMoedas.text = "x " + Moedas;

            if (mensagemT > 0f)
            {
                mensagemT -= Time.deltaTime;
                float a = Mathf.Clamp01(mensagemT * 3f);
                tMensagem.color = new Color(ITMUI.Amarelo.r, ITMUI.Amarelo.g, ITMUI.Amarelo.b, a);
                tMensagem.rectTransform.localScale = Vector3.one * (1f + Mathf.Max(0f, mensagemT - 1.3f) * 1.5f);
            }
            else tMensagem.text = "";

            if (guiada && tAjuda != null)
            {
                float t = TempoCorrida;
                string[] dicas =
                {
                    "W ou ↑ = acelerar   ·   A / D = virar   ·   S = travar",
                    "Numa curva, SEGURA o SHIFT para derrapar · larga para o MINI-TURBO (azul → laranja → roxo)",
                    "ESPAÇO = saltar · nas rampas e lombas faz TRUQUES para ganhar turbo",
                    "Quando a caixa do poder estiver cheia, carrega no E para o usar",
                    "Saíste da estrada ou ficaste preso? Carrega no R",
                    "Apanha as moedas: servem para a garagem (e a 1.ª vitória do dia dá +300)",
                };
                int k = Mathf.Clamp(Mathf.FloorToInt(t / 10f), 0, dicas.Length);
                tAjuda.text = k < dicas.Length ? dicas[k] : "";
                float u = Mathf.Repeat(t, 10f);
                tAjuda.color = new Color(1, 1, 1, k < dicas.Length ? Mathf.Clamp01(Mathf.Min(u * 3f, (10f - u) * 3f)) : 0f);
            }
            else if (ajudaT > 0f)
            {
                ajudaT -= Time.deltaTime;
                tAjuda.color = new Color(1, 1, 1, Mathf.Clamp01(ajudaT));
            }
        }

        void OnDestroy() { if (Atual == this) { Atual = null; KartGame.AI.KartAgent.DefinirPista(null, null, true); } }

        void OnDrawGizmos()
        {
            if (pontos == null) return;
            Gizmos.color = Color.yellow;
            for (int i = 0; i < pontos.Length; i++) Gizmos.DrawLine(pontos[i] + Vector3.up, pontos[(i + 1) % pontos.Length] + Vector3.up);
        }
    }

    // 21/12: nas A-B não se pode fugir para trás da grelha nem continuar depois da meta pela estrada fora:
    // uma fila de pneus (visível) com uma parede invisível de 6 m de altura, 8 m atrás do último kart da grelha
    // e 30 m depois da meta.
    public static class ITMBarreirasAB
    {
        public static void Criar(ITMPista p, Vector3[] pontos, float[] larguras, int fimIdx)
        {
            if (pontos == null || pontos.Length < 4) return;
            Vector3 d0 = pontos[1] - pontos[0]; d0.y = 0; d0.Normalize();
            float atras = 0f;
            foreach (var k in Object.FindObjectsByType<KartGame.KartSystems.ArcadeKart>(FindObjectsSortMode.None))
                atras = Mathf.Min(atras, Vector3.Dot(k.transform.position - pontos[0], d0));
            float w0 = larguras != null && larguras.Length > 0 ? larguras[0] : 12f;
            Muro(pontos[0] + d0 * (atras - 8f), d0, w0 * 2.2f + 6f);
            int f = Mathf.Clamp(fimIdx, 1, pontos.Length - 1);
            Vector3 d1 = pontos[f] - pontos[f - 1]; d1.y = 0; d1.Normalize();
            float w1 = larguras != null && larguras.Length > f ? larguras[f] : 12f;
            Muro(pontos[f] + d1 * 30f, -d1, w1 * 2.2f + 6f);
        }

        static void Muro(Vector3 c, Vector3 frente, float largura)
        {
            RaycastHit hit;
            if (Physics.Raycast(c + Vector3.up * 20f, Vector3.down, out hit, 60f, ~0, QueryTriggerInteraction.Ignore)) c.y = hit.point.y;
            var g = new GameObject("ITM_BarreiraAB");
            g.transform.position = c; g.transform.rotation = Quaternion.LookRotation(frente, Vector3.up);
            var col = g.AddComponent<BoxCollider>(); col.size = new Vector3(largura, 6f, 1.2f); col.center = new Vector3(0, 3f, 0);
            int n = Mathf.CeilToInt(largura / 0.9f);
            for (int i = 0; i < n; i++)
                for (int a = 0; a < 3; a++)
                {
                    var pn = ITMPowerups.Peca(PrimitiveType.Cylinder, g.transform, new Vector3(-largura / 2f + 0.45f + i * 0.9f, 0.18f + a * 0.34f, 0), new Vector3(0.85f, 0.17f, 0.85f),
                                             (i + a) % 2 == 0 ? new Color(0.08f, 0.08f, 0.09f) : new Color(0.85f, 0.1f, 0.12f), false);
                    Object.Destroy(pn.GetComponent<Collider>());
                }
        }
    }
}
