using System.Collections.Generic;
using System.Reflection;
using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // Condução ITM (feedback dos testes + versão "mais viva"):
    //  - todos os carros andam no mínimo 100 km/h; mudam o estilo (aceleração, viragem, aderência);
    //  - SHIFT: segurar a virar = DRIFT (logo, sem salto), que carrega um MINI-TURBO em 3 níveis; ESPAÇO = SALTINHO
    //    (as faíscas têm a cor do teu carro: clara > forte > ULTRA com brilho). Virar para dentro carrega mais depressa;
    //  - TRUQUE: carregar no ESPAÇO no ar (depois de um salto da pista) dá um turbo ao aterrar;
    //  - VÁCUO: colado atrás de outro kart uns segundos = turbo;
    //  - ARRANQUE: acelerar logo que as luzes F1 apagam = arranque perfeito; com luzes acesas = motor afogado;
    //  - choques entre karts: os dois são empurrados para os lados, mesmo em andamento.
    public class ITMConducao : MonoBehaviour
    {
        public static string PerfilJogador = "";      // chave|prefab do kart escolhido no menu
        public static string PerfilJogador2 = "";     // o mesmo para o jogador 2 (ecrã dividido)
        public int jogadorN = 1;                      // 0 = bot

        public ArcadeKart kart;
        public bool bot;
        float choqueT;

        static readonly List<ITMConducao> todos = new List<ITMConducao>();

        // ------------------------------------------------------------ perfis dos carros
        public struct Perfil
        {
            public float kmh, acel, viragem, aderencia;
            public Perfil(float k, float a, float v, float g) { kmh = k; acel = a; viragem = v; aderencia = g; }
        }

        public static Perfil PerfilDe(string chave)
        {
            string n = (chave ?? "").ToLowerInvariant();
            // carros especiais ITM
            if (n.Contains("esp:furia")) return new Perfil(120f, 13f, 3.6f, 0.95f);
            if (n.Contains("esp:tacho")) return new Perfil(100f, 11.5f, 3.9f, 0.99f);
            if (n.Contains("esp:foguete")) return new Perfil(125f, 14f, 3.4f, 0.94f);
            if (n.Contains("esp:jdm09")) return new Perfil(115f, 12.5f, 3.8f, 0.9f);
            if (n.Contains("esp:hotdog")) return new Perfil(108f, 12f, 3.8f, 0.96f);
            if (n.Contains("esp:fusca")) return new Perfil(104f, 14f, 4.1f, 0.97f);
            if (n.Contains("esp:bolha")) return new Perfil(110f, 15f, 4f, 0.93f);
            if (n.Contains("esp:chuveiro")) return new Perfil(102f, 12f, 3.9f, 0.97f);
            if (n.Contains("esp:tanque")) return new Perfil(100f, 10f, 3.3f, 1f);
            if (n.Contains("esp:pesadelo")) return new Perfil(118f, 13.5f, 3.7f, 0.95f);
            if (n.Contains("itm:0")) return new Perfil(113f, 13f, 3.85f, 0.96f);  // o pretão com coroa (um pouco mais rápido)
            if (n.Contains("itm:")) return new Perfil(108f, 12.5f, 3.8f, 0.96f);   // karts ITM (cores)
            // karts que vieram com o Karting
            if (n.Contains("4x4")) return new Perfil(102f, 10f, 3.3f, 0.99f);
            if (n.Contains("roadster")) return new Perfil(112f, 13f, 3.9f, 0.96f);
            if (n.Contains("muscle")) return new Perfil(116f, 12f, 3.4f, 0.92f);
            if (n.Contains("hotrod")) return new Perfil(114f, 11.5f, 3.5f, 0.93f);
            if (n.Contains("tiny")) return new Perfil(104f, 15f, 4.1f, 0.97f);
            if (n.Contains("hover")) return new Perfil(118f, 13.5f, 3.7f, 0.9f);
            return new Perfil(105f, 12f, 3.7f, 0.96f);                               // kart clássico
        }

        public const float VelocidadeGeral = 1.1f;       // +10 % de velocidade máxima para todos (pedido do grupo)
        public const string ChaveBot = "itm:1";           // os bots correm em karts ITM (Comum)
        static readonly float[] AcelRaridade = { 5.5f, 6.2f, 6.9f, 7.6f, 8.3f, 9.0f, 9.8f };
        public static float AcelPorRaridade(string chave)
        {
            string c = chave ?? "";
            int bar = c.IndexOf('|');
            if (bar >= 0) c = c.Substring(0, bar);     // vem como "chave|prefab"
            int r = (int)ITMClasses.RaridadeKart(c);
            return AcelRaridade[Mathf.Clamp(r, 0, AcelRaridade.Length - 1)];
        }

        public static void Aplicar(ArcadeKart k, bool bot)
        {
            if (k == null) return;
            bool j2 = k.GetComponent<ITMJogador2>() != null;
            // v0.6.1: velocidades num sistema GERAL — todos (jogadores e bots) usam o perfil do kart;
            // a dificuldade só ajusta os bots em percentagem (ITMDificuldade.FatorBots). E tudo um pouco mais rápido.
            var p = bot ? PerfilDe(ChaveBot) : PerfilDe(j2 ? PerfilJogador2 : PerfilJogador);
            if (bot) { p.kmh *= ITMDificuldade.FatorBots; p.viragem = ITMDificuldade.ViragemBots; }
            int jog = bot ? 0 : (j2 ? 2 : 1);
            float kmh = p.kmh * VelocidadeGeral - (bot ? 0f : ITMModo.PenalizacaoHandicap(jog));
            // pintura dourada: +10 km/h (igual para todos os karts)
            if (!bot && ITMVariantes.VarianteKart(jog) == 1) kmh += ITMVariantes.BonusDourado;
            var s = k.baseStats;
            s.TopSpeed = kmh / 3.6f;
            // aceleração mais natural (antes chegava à velocidade máxima em ~2 s): depende só da RARIDADE do kart —
            // quanto mais raro, mais depressa acelera (Comum ~5,5 s até ao máximo, Celestial ~3 s)
            s.Acceleration = bot ? AcelPorRaridade(ChaveBot) * ITMDificuldade.FatorAcelBots : AcelPorRaridade(j2 ? PerfilJogador2 : PerfilJogador);
            s.AccelerationCurve = 0.8f;
            s.Steer = p.viragem;
            s.Grip = p.aderencia;
            s.Braking = Mathf.Max(s.Braking, 20f);
            s.ReverseSpeed = 12f;
            s.ReverseAcceleration = Mathf.Max(s.ReverseAcceleration, 5f);
            s.CoastingDrag = 3f;
            k.baseStats = s;
            k.DriftSoBotao = true;
            k.SuavizarViragem = !bot;
            // drift mais controlado (virava demais para o tamanho das pistas) e que começa logo
            k.DriftAdditionalSteer = 2.4f;
            // corrige a direção com mais força durante o drift (mais responsivo), sem chegar a dar a volta ao kart
            k.DriftControl = 20f;
            k.DriftGrip = 0.55f;
            k.MinSpeedPercentToFinishDrift = 0.3f;
            var c = k.GetComponent<ITMConducao>();
            if (c == null) c = k.gameObject.AddComponent<ITMConducao>();
            c.kart = k; c.bot = bot; c.jogadorN = jog;
            c.baseTop = s.TopSpeed;
            c.pesoFeito = false;    // o peso da personagem aplica-se quando ela estiver sentada (ver AplicarPeso)
        }

        void OnEnable() { if (!todos.Contains(this)) todos.Add(this); }
        void OnDisable() { todos.Remove(this); }

        // ------------------------------------------------------------ teclas
        static bool DoisJog { get { return ITMMultijogador.Ativo; } }

        // DRIFT e SALTO em teclas separadas (antes era tudo no ESPAÇO: saltava sempre antes de derrapar)
        //  J1: SHIFT esquerdo = drift · ESPAÇO = salto / truque     J2: SHIFT direito = drift · CTRL direito = salto
        public static bool BotaoDrift(int jogador = 1)
        {
            if (jogador == 2) return Input.GetKey(KeyCode.RightShift);
            bool b = Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.JoystickButton5) || Input.GetKey(KeyCode.JoystickButton4);
            if (!DoisJog) b = b || Input.GetKey(KeyCode.RightShift);
            return b;
        }

        public static bool BotaoSalto(int jogador = 1)
        {
            if (jogador == 2) return Input.GetKeyDown(KeyCode.RightControl) || Input.GetKeyDown(KeyCode.Keypad0);
            bool b = Input.GetKeyDown(KeyCode.Space) || Input.GetKeyDown(KeyCode.JoystickButton0);
            if (!DoisJog) b = b || Input.GetKeyDown(KeyCode.RightControl);
            return b;
        }

        public static bool BotaoItem(int jogador = 1)
        {
            if (jogador == 2) return Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.KeypadEnter);
            bool b = Input.GetKeyDown(KeyCode.E) || Input.GetKeyDown(KeyCode.Q) || Input.GetKeyDown(KeyCode.JoystickButton1);
            if (!DoisJog) b = b || Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.KeypadEnter);
            return b;
        }

        public static bool BotaoAcelerar(int jogador)
        {
            if (jogador == 2) return Input.GetKey(KeyCode.UpArrow);
            if (DoisJog) return Input.GetKey(KeyCode.W);
            return Input.GetKey(KeyCode.W) || Input.GetKey(KeyCode.UpArrow) || Input.GetAxisRaw("Vertical") > 0.5f;
        }

        public static string TeclaItem(int jogador) { return jogador == 2 ? "ENTER" : "E"; }
        public static string TeclaDrift(int jogador) { return jogador == 2 ? "SHIFT DIR." : "SHIFT"; }
        public static string TeclaSalto(int jogador) { return jogador == 2 ? "CTRL DIR." : "ESPAÇO"; }

        // ------------------------------------------------------------ estado
        public float baseTop;
        public bool pesoFeito;
        public float massa = 1f;   // peso da personagem nos choques (leve 0,7 · médio 1 · pesado 1,4)

        // A personagem só se senta no kart depois de o perfil do kart ser aplicado: quando aparecer, soma o peso dela.
        void AplicarPeso()
        {
            if (pesoFeito || kart == null) return;
            int id = ITMPista.PilotoDe(kart);
            if (id < 0) { if (Time.timeSinceLevelLoad > 15f) pesoFeito = true; return; }
            pesoFeito = true;
            int p = (int)ITMClasses.PesoDe(id);
            var s = kart.baseStats;
            s.TopSpeed *= ITMClasses.PesoVelocidade[p];
            s.Acceleration *= ITMClasses.PesoAceleracao[p];
            s.Steer *= ITMClasses.PesoViragem[p];
            kart.baseStats = s;
            baseTop = s.TopSpeed;
            massa = ITMClasses.PesoMassa[p];
        }
        ITMItens itens;
        float pausaMiniTurbo;
        public int moedasCorrida;          // 0..10 (velocidade extra)
        float carga;                        // carga do mini-turbo
        int nivelMostrado, direcaoDrift;
        bool estavaADerrapar;
        float saltoT = -10f, arT, vacuoT, vacuoEspera, boostT, boostDur = 1f, semMoverAte = -1f, fovExtra;
        bool saltoProprio, truque, noAr;
        Color cor = new Color(1f, 0.62f, 0.11f);
        bool corFeita;
        ParticleSystem faiscasE, faiscasD, chama;
        ParticleSystem.MainModule mainE, mainD, mainC;
        ParticleSystem.EmissionModule emE, emD, emC;
        readonly List<Transform> visuais = new List<Transform>();
        readonly List<Quaternion> rotVisuais = new List<Quaternion>();
        float truqueAnim = -1f;

        public Color Cor { get { return cor; } }
        public static float[] FovExtra = new float[3];

        ITMStatsCorrida Stats { get { return jogadorN > 0 ? ITMEventos.De(jogadorN) : null; } }

        void Msg(string t)
        {
            if (bot || jogadorN == 0) return;
            if (jogadorN == 2) ITMMultijogador.Mensagem2(t);
            else ITMPista.Mensagem(t);
        }

        void CriarEfeitos()
        {
            if (!corFeita) { cor = ITMCorKart.Dominante(kart.gameObject); corFeita = true; }
            Vector3 e = new Vector3(-0.55f, 0.15f, -0.85f), d = new Vector3(0.55f, 0.15f, -0.85f);
            if (kart.RearLeftWheel != null) e = transform.InverseTransformPoint(kart.RearLeftWheel.transform.position) + Vector3.down * 0.15f;
            if (kart.RearRightWheel != null) d = transform.InverseTransformPoint(kart.RearRightWheel.transform.position) + Vector3.down * 0.15f;
            faiscasE = Particulas("FaiscasDrift", e, 0.35f, out mainE, out emE);
            faiscasD = Particulas("FaiscasDrift", d, 0.35f, out mainD, out emD);
            chama = Particulas("ChamaTurbo", new Vector3(0f, 0.35f, Mathf.Min(e.z, d.z) - 0.25f), 0.5f, out mainC, out emC);
            mainC.startSpeed = new ParticleSystem.MinMaxCurve(2f, 4f);
            var sh = chama.shape; sh.angle = 8f;
            chama.transform.localRotation = Quaternion.LookRotation(Vector3.back);
        }

        ParticleSystem Particulas(string nome, Vector3 local, float tam, out ParticleSystem.MainModule main, out ParticleSystem.EmissionModule em)
        {
            var go = new GameObject(nome);
            go.layer = 2;
            go.transform.SetParent(transform, false);
            go.transform.localPosition = local;
            go.transform.localRotation = Quaternion.LookRotation(Vector3.back + Vector3.up * 0.6f);
            var ps = go.AddComponent<ParticleSystem>();
            ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            main = ps.main;
            main.loop = true;
            main.duration = 1f;
            main.startLifetime = new ParticleSystem.MinMaxCurve(0.18f, 0.35f);
            main.startSpeed = new ParticleSystem.MinMaxCurve(3f, 7f);
            main.startSize = new ParticleSystem.MinMaxCurve(tam * 0.4f, tam);
            main.gravityModifier = 0.6f;
            main.simulationSpace = ParticleSystemSimulationSpace.World;
            main.maxParticles = 200;
            var shape = ps.shape;
            shape.shapeType = ParticleSystemShapeType.Cone;
            shape.angle = 30f;
            shape.radius = 0.08f;
            var col = ps.colorOverLifetime;
            col.enabled = true;
            var g = new Gradient();
            g.SetKeys(new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) },
                      new[] { new GradientAlphaKey(1f, 0f), new GradientAlphaKey(0f, 1f) });
            col.color = new ParticleSystem.MinMaxGradient(g);
            var sz = ps.sizeOverLifetime;
            sz.enabled = true;
            sz.size = new ParticleSystem.MinMaxCurve(1f, AnimationCurve.Linear(0f, 1f, 1f, 0.1f));
            em = ps.emission;
            em.rateOverTime = 0f;
            var r = go.GetComponent<ParticleSystemRenderer>();
            var shd = Shader.Find("Sprites/Default");
            if (shd != null) r.sharedMaterial = new Material(shd);
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            ps.Play();
            return ps;
        }

        // cores das faíscas por nível (0 = a carregar)
        Color CorNivel(int n)
        {
            if (n <= 0) return new Color(1f, 1f, 1f, 0.7f);
            if (n == 1) return Color.Lerp(cor, Color.white, 0.5f);
            if (n == 2) return cor;
            float h, s, v;
            Color.RGBToHSV(cor, out h, out s, out v);
            return Color.HSVToRGB(Mathf.Repeat(h + 0.5f * Mathf.PingPong(Time.time * 3f, 0.2f), 1f), 1f, 1f);
        }

        int Nivel(float c) { return c >= 2.2f ? 3 : c >= 1.3f ? 2 : c >= 0.6f ? 1 : 0; }

        // ------------------------------------------------------------ turbos (chamado pelo ITMMoeda.Turbo)
        public void TurboVisual(float forca, float tempo)
        {
            boostT = Mathf.Max(boostT, tempo);
            boostDur = Mathf.Max(0.2f, boostT);
            if (jogadorN > 0) FovExtra[jogadorN] = Mathf.Max(FovExtra[jogadorN], Mathf.Clamp(forca, 4f, 12f));
        }

        // arranque (chamado pela contagem no início)
        public void Arranque(int resultado)
        {
            var st = Stats;
            if (st != null) st.arranque = resultado;
            if (resultado == 1)
            {
                ITMMoeda.Turbo(kart, 9f, 1.4f, "arranque");
                Msg("ARRANQUE PERFEITO!");
            }
            else if (resultado == -1)
            {
                semMoverAte = Time.time + 1.1f;
                kart.SetCanMove(false);
                Msg("MOTOR AFOGADO!");
                ITMSons.Erro();
            }
            else if (resultado == 2) ITMMoeda.Turbo(kart, 5f, 0.8f, "arranque"); // bots: arranque bom
        }

        // moedas desta corrida = velocidade extra
        // (as moedas já não mudam a velocidade: a velocidade dos carros é fixa, como o grupo pediu)
        public void ApanhouMoeda() { moedasCorrida++; }
        public void PerderMoedas(int n) { }

        // ------------------------------------------------------------ ciclo
        void Update()
        {
            if (kart == null) return;
            if (!pesoFeito && Time.frameCount % 10 == 0) AplicarPeso();
            if (faiscasE == null && Time.timeSinceLevelLoad > 0.6f) CriarEfeitos();
            bool corre = ITMPista.TempoCorrida > 0f && !ITMPausa.Pausado;

            if (semMoverAte > 0f && Time.time > semMoverAte)
            {
                semMoverAte = -1f;
                var it = kart.GetComponent<ITMItens>();
                if (it == null || it.giroT <= 0f) kart.SetCanMove(true);
            }

            bool chao = kart.GroundPercent > 0.4f;
            if (!bot)
            {
                kart.DriftButton = BotaoDrift(jogadorN) && !ITMPausa.Pausado;
                if (corre)
                {
                    if (kart.Input.Brake && Stats != null) Stats.travou = true;
                    if (BotaoSalto(jogadorN))
                    {
                        if (chao && Time.time - saltoT > 0.3f) Saltar();
                        else if (!chao && !saltoProprio && arT > 0.1f && !truque) Truque();
                    }
                }
            }
            else if (!chao && !saltoProprio && arT > 0.35f && !truque && Random.value < Time.deltaTime * 2f) Truque();

            // no ar / aterrar
            if (!chao) { arT += Time.deltaTime; noAr = true; }
            else if (noAr)
            {
                noAr = false;
                if (truque)
                {
                    ITMMoeda.Turbo(kart, 6f, 0.9f, "truque");
                    Msg("TRUQUE!");
                    if (Stats != null) Stats.truques++;
                }
                truque = false; saltoProprio = false; arT = 0f;
            }

            // atordoado (pião, bola de picos, motor afogado): não carrega mini-turbo nenhum
            // (antes, segurando uma direção durante o pião, saía um mini-turbo ao recuperar)
            if (itens == null) itens = kart.GetComponent<ITMItens>();
            bool atordoado = (itens != null && itens.giroT > 0f) || semMoverAte > 0f;
            if (atordoado) { carga = 0f; estavaADerrapar = false; nivelMostrado = 0; }

            // mini-turbo: carrega enquanto derrapa
            // (anti-"snaking": só carrega bem a virar MESMO para dentro da curva, quase nada a direito,
            //  e há uma pausa de 0,9 s depois de cada mini-turbo antes de voltar a carregar)
            if (kart.IsDrifting && !atordoado)
            {
                if (!estavaADerrapar) { direcaoDrift = kart.Input.TurnInput >= 0f ? 1 : -1; carga = 0f; nivelMostrado = 0; }
                float vir = kart.Input.TurnInput * direcaoDrift;
                float rapidez = vir > 0.6f ? 1.45f : vir > 0.25f ? 1f : vir > -0.25f ? 0.35f : 0.15f;
                var rbd = kart.Rigidbody;
                if (rbd != null && rbd.velocity.magnitude < baseTop * 0.45f) rapidez *= 0.3f;   // devagar quase não carrega
                if (Time.time < pausaMiniTurbo) rapidez = 0f;
                carga += Time.deltaTime * rapidez;
                int n = Nivel(carga);
                if (n > nivelMostrado && n > 0 && !bot) { nivelMostrado = n; ITMSons.Passar(); }
            }
            else if (estavaADerrapar)
            {
                int nivel = Nivel(carga);
                if (nivel > 0)
                {
                    float[] forca = { 0f, 4f, 6.5f, 9f };
                    float[] tempo = { 0f, 0.6f, 1f, 1.5f };
                    ITMMoeda.Turbo(kart, forca[nivel], tempo[nivel], "drift");
                    pausaMiniTurbo = Time.time + 0.9f;
                    if (nivel == 3) Animar(ITMAnimPiloto.Tipo.Festejar, 0.9f);
                    Msg(nivel == 3 ? "ULTRA MINI-TURBO!" : nivel == 2 ? "SUPER MINI-TURBO!" : "MINI-TURBO!");
                    var st = Stats;
                    if (st != null) { if (nivel == 3) st.ultraTurbos++; else if (nivel == 2) st.superTurbos++; else st.miniTurbos++; }
                }
                carga = 0f;
            }
            estavaADerrapar = kart.IsDrifting;

            if (corre) Vacuo();
            Efeitos();
            AnimarTruque();
            if (boostT > 0f) boostT -= Time.deltaTime;
            if (jogadorN > 0)
            {
                FovExtra[jogadorN] = Mathf.MoveTowards(FovExtra[jogadorN], boostT > 0f ? FovExtra[jogadorN] : 0f, Time.deltaTime * 14f);
                if (jogadorN == 1 && !DoisJog) ITMCamaraFX.Aplicar(FovExtra[1]);
            }
        }

        // nas lombas a alta velocidade o kart "voava" (ex.: rampa da Pizzaria a 150 km/h): quando sai do chão
        // sem ser por um salto nosso e ainda está a subir, puxa-o para baixo com mais força
        void ColarAoChao()
        {
            if (kart == null || saltoProprio || truque) return;
            var rb = kart.Rigidbody;
            if (rb == null || kart.GroundPercent > 0.1f) return;
            if (rb.velocity.y > 0.5f) rb.AddForce(Vector3.down * 22f, ForceMode.Acceleration);
            else if (arT > 0.25f) rb.AddForce(Vector3.down * 8f, ForceMode.Acceleration);
        }

        ITMAnimPiloto animPiloto;
        void Animar(ITMAnimPiloto.Tipo t, float dur)
        {
            if (animPiloto == null) animPiloto = ITMAnimPiloto.De(kart);
            if (animPiloto != null) animPiloto.Tocar(t, dur);
        }

        void Saltar()
        {
            saltoT = Time.time;
            saltoProprio = true;
            var rb = kart.Rigidbody;
            // saltinho para cima (no mundo), não "para a frente" nas subidas: assim já não se voa para fora da pista
            if (rb != null && rb.velocity.magnitude > 2f) rb.velocity += Vector3.up * 3f;
            if (Stats != null) Stats.saltos++;
            Animar(ITMAnimPiloto.Tipo.Salto, 0.6f);
        }

        void Truque()
        {
            truque = true;
            truqueAnim = 0f;
            Animar(ITMAnimPiloto.Tipo.Salto, 0.7f);
            visuais.Clear(); rotVisuais.Clear();
            foreach (Transform f in kart.transform)
            {
                if (f.GetComponentInChildren<Collider>(true) != null || f.GetComponentInChildren<Camera>(true) != null) continue;
                if (f.GetComponent<ParticleSystem>() != null) continue;
                visuais.Add(f); rotVisuais.Add(f.localRotation);
            }
            if (!bot) ITMSons.Passar();
        }

        void AnimarTruque()
        {
            if (truqueAnim < 0f) return;
            truqueAnim += Time.deltaTime / 0.45f;
            float k = Mathf.Clamp01(truqueAnim);
            var q = Quaternion.Euler(0f, 0f, Mathf.SmoothStep(0f, 360f, k) * (direcaoDrift >= 0 ? 1f : -1f));
            for (int i = 0; i < visuais.Count; i++) if (visuais[i] != null) visuais[i].localRotation = q * rotVisuais[i];
            if (k >= 1f)
            {
                for (int i = 0; i < visuais.Count; i++) if (visuais[i] != null) visuais[i].localRotation = rotVisuais[i];
                truqueAnim = -1f;
            }
        }

        void Vacuo()
        {
            if (vacuoEspera > 0f) { vacuoEspera -= Time.deltaTime; return; }
            var rb = kart.Rigidbody;
            if (rb == null || rb.velocity.magnitude < 14f) { vacuoT = 0f; return; }
            Vector3 f = transform.forward; f.y = 0f; f.Normalize();
            bool atras = false;
            foreach (var o in todos)
            {
                if (o == this || o == null || o.kart == null) continue;
                Vector3 d = o.kart.transform.position - transform.position;
                if (Mathf.Abs(d.y) > 2f) continue;
                d.y = 0f;
                float dist = d.magnitude;
                if (dist < 2.5f || dist > 16f) continue;
                Vector3 fo = o.kart.transform.forward; fo.y = 0f;
                if (Vector3.Dot(f, d / dist) > 0.95f && Vector3.Dot(f, fo.normalized) > 0.8f) { atras = true; break; }
            }
            vacuoT = atras ? vacuoT + Time.deltaTime : Mathf.Max(0f, vacuoT - Time.deltaTime * 2f);
            if (vacuoT > 1.3f)
            {
                vacuoT = 0f;
                vacuoEspera = 2f;
                ITMMoeda.Turbo(kart, 6f, 1.1f, "vacuo");
                Msg("VÁCUO!");
                if (Stats != null) Stats.vacuos++;
            }
        }

        void Efeitos()
        {
            if (faiscasE == null) return;
            bool derrapa = kart.IsDrifting && kart.GroundPercent > 0f;
            int n = Nivel(carga);
            float taxa = derrapa ? (n == 0 ? 25f : n == 1 ? 45f : n == 2 ? 70f : 110f) : 0f;
            emE.rateOverTime = taxa; emD.rateOverTime = taxa;
            if (derrapa)
            {
                var c = CorNivel(n);
                var c2 = n == 3 ? Color.white : Color.Lerp(c, Color.white, 0.3f);
                mainE.startColor = new ParticleSystem.MinMaxGradient(c, c2);
                mainD.startColor = new ParticleSystem.MinMaxGradient(c, c2);
                float t = n == 3 ? 0.55f : n == 2 ? 0.42f : 0.32f;
                mainE.startSize = new ParticleSystem.MinMaxCurve(t * 0.4f, t);
                mainD.startSize = new ParticleSystem.MinMaxCurve(t * 0.4f, t);
            }
            bool turbo = boostT > 0f;
            emC.rateOverTime = turbo ? 90f : 0f;
            if (turbo)
            {
                float k = Mathf.Clamp01(boostT / boostDur);
                mainC.startColor = new ParticleSystem.MinMaxGradient(Color.Lerp(cor, Color.white, 0.55f), cor);
                mainC.startSize = new ParticleSystem.MinMaxCurve(0.25f, 0.45f + 0.35f * k);
            }
        }

        void FixedUpdate()
        {
            if (kart == null || kart.Rigidbody == null) return;
            ColarAoChao();
            choqueT -= Time.fixedDeltaTime;
            // choques entre karts (só um dos dois trata cada par)
            foreach (var o in todos)
            {
                if (o == this || o == null || o.kart == null || o.GetInstanceID() < GetInstanceID()) continue;
                Vector3 d = o.kart.transform.position - kart.transform.position;
                if (Mathf.Abs(d.y) > 1.6f) continue;
                d.y = 0f;
                float dist = d.magnitude;
                if (dist > 1.9f || dist < 0.01f) continue;
                Vector3 n = d / dist;
                var ra = kart.Rigidbody; var rb = o.kart.Rigidbody;
                if (rb == null) continue;
                // separa-os (nunca passam um por cima do outro) e troca parte da velocidade na direção do choque
                float entra = 1.9f - dist;
                // o mais leve é o que mais se mexe (peso das personagens)
                float soma = Mathf.Max(0.1f, massa + o.massa), qa = o.massa / soma, qb = massa / soma;
                ra.position -= n * entra * qa;
                rb.position += n * entra * qb;
                float va = Vector3.Dot(ra.velocity, n), vb = Vector3.Dot(rb.velocity, n);
                float rel = va - vb;
                if (rel > 0f)
                {
                    float imp = rel * 0.9f + 2.5f;
                    ra.velocity -= n * imp * 1.2f * qa;
                    rb.velocity += n * imp * 1.2f * qb;
                    if (choqueT <= 0f && (!bot || !o.bot))
                    {
                        choqueT = 0.4f; o.choqueT = 0.4f;
                        ITMSons.Erro();
                    }
                }
                // nunca empurra para cima (era isto que os fazia passar por cima)
                if (ra.velocity.y > 2f && Time.time - saltoT > 0.5f) ra.velocity = new Vector3(ra.velocity.x, 2f, ra.velocity.z);
                if (rb.velocity.y > 2f && Time.time - o.saltoT > 0.5f) rb.velocity = new Vector3(rb.velocity.x, 2f, rb.velocity.z);
            }
        }

        void OnDestroy() { if (jogadorN > 0 && jogadorN < FovExtra.Length) FovExtra[jogadorN] = 0f; }
    }

    // Cor mais forte do kart (para as faíscas do drift e a chama do turbo).
    public static class ITMCorKart
    {
        public static Color Dominante(GameObject kart)
        {
            var peso = new float[12];
            var soma = new Color[12];
            foreach (var r in kart.GetComponentsInChildren<Renderer>(true))
            {
                if (r == null || r is ParticleSystemRenderer || r is TrailRenderer || r is LineRenderer) continue;
                bool piloto = false;
                for (var p = r.transform; p != null; p = p.parent) if (p.name.StartsWith("Piloto ITM: ")) { piloto = true; break; }
                if (piloto) continue;
                float tam = r.bounds.size.sqrMagnitude;
                foreach (var m in r.sharedMaterials)
                {
                    if (m == null) continue;
                    Color c = m.HasProperty("_BaseColor") ? m.GetColor("_BaseColor") : m.color;
                    float h, s, v;
                    Color.RGBToHSV(c, out h, out s, out v);
                    if (s < 0.28f || v < 0.22f) continue;
                    int b = Mathf.Clamp(Mathf.FloorToInt(h * 12f), 0, 11);
                    float w = tam * (0.4f + s);
                    peso[b] += w;
                    soma[b] += c * w;
                }
            }
            int melhor = -1; float mp = 0f;
            for (int i = 0; i < 12; i++) if (peso[i] > mp) { mp = peso[i]; melhor = i; }
            if (melhor < 0) return new Color(0.75f, 0.9f, 1f); // kart sem cor (branco/preto): faíscas cor de gelo
            Color m2 = soma[melhor] / peso[melhor];
            float hh, ss, vv;
            Color.RGBToHSV(m2, out hh, out ss, out vv);
            return Color.HSVToRGB(hh, Mathf.Max(ss, 0.75f), 1f);
        }
    }

    // Lente da câmara do Cinemachine um pouco mais aberta durante os turbos (só com 1 jogador).
    public static class ITMCamaraFX
    {
        const BindingFlags F = BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic;
        static MonoBehaviour vcam;
        static FieldInfo campoLente, campoFov;
        static float procurado = -1f;
        static int cenaProcurada = int.MinValue;
        public const float FovBase = 64f;

        public static void Aplicar(float extra)
        {
            if (vcam == null)
            {
                // procura UMA vez por cena (antes procurava em todos os scripts de 2 em 2 s quando não havia
                // câmara do Cinemachine: dava um pico de lag regular)
                int cena = UnityEngine.SceneManagement.SceneManager.GetActiveScene().handle;
                if (cenaProcurada == cena) return;
                cenaProcurada = cena;
                procurado = Time.time;
                foreach (var mb in Object.FindObjectsOfType<MonoBehaviour>())
                    if (mb != null && mb.GetType().Name == "CinemachineVirtualCamera") { vcam = mb; break; }
                if (vcam == null) return;
                campoLente = vcam.GetType().GetField("m_Lens", F);
                if (campoLente == null) return;
                campoFov = campoLente.FieldType.GetField("FieldOfView");
            }
            if (campoLente == null || campoFov == null) return;
            object lente = campoLente.GetValue(vcam);
            campoFov.SetValue(lente, FovBase + extra);
            campoLente.SetValue(vcam, lente);
        }
    }
}
