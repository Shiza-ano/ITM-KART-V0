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
        int saltosVistos;
        float choqueT;

        static readonly List<ITMConducao> todos = new List<ITMConducao>();
        static PhysicsMaterial semAtrito;

        // ------------------------------------------------------------ perfis dos carros
        // v0.6.4: a velocidade máxima é a da DIFICULDADE (cilindrada) para todos; cada kart muda o ESTILO:
        //  vel        fator da velocidade máxima (quase todos 1; o JDM é o "canhão de vidro": 0,92 mas mini-turbo rapidíssimo)
        //  viragem    força da direção · aderencia  agarra mais/menos na estrada
        //  miniTurbo  rapidez a carregar o mini-turbo (1 = ULTRA em ~1,5 s a virar bem para dentro; 0,75 = ~2 s)
        //  drift      ângulo do drift (viragem extra a derrapar) · resposta  correção da direção a derrapar (baixo = "flutua")
        public struct Perfil
        {
            public float vel, viragem, aderencia, miniTurbo, drift, resposta;
            public Perfil(float v, float vir, float g, float mt, float dr, float resp)
            { vel = v; viragem = vir; aderencia = g; miniTurbo = mt; drift = dr; resposta = resp; }
            public float kmh { get { return ITMDificuldade.KmhClasse * vel; } }
        }

        public static Perfil PerfilDe(string chave)
        {
            string n = (chave ?? "").ToLowerInvariant();
            // v0.7: 12 karts, cada um com um papel (a aceleração vem da raridade: Comum 1/7 ... Celestial 7/7)
            //                                              vel   viragem ader. mini  drift resp.
            if (n.Contains("esp:pesadelo")) return new Perfil(1.04f, 4.0f, 0.97f, 1.0f, 2.6f, 22f);   // CELESTIAL: o melhor em quase tudo
            if (n.Contains("esp:furia")) return new Perfil(1.02f, 3.9f, 0.97f, 0.90f, 2.5f, 21f);     // lendário completo, sem defeitos
            if (n.Contains("esp:foguete")) return new Perfil(1.05f, 3.3f, 0.93f, 0.76f, 2.2f, 14f);   // o mais rápido em reta, mas vira mal e flutua
            if (n.Contains("esp:tanque")) return new Perfil(1.04f, 3.1f, 1f, 0.68f, 2.0f, 25f);       // pesado: rápido e estável, vira pouco
            if (n.Contains("hover")) return new Perfil(1.02f, 3.8f, 0.88f, 0.90f, 3.0f, 12f);         // voa por cima do chão: drift enorme e solto
            if (n.Contains("esp:jdm09")) return new Perfil(0.92f, 3.9f, 0.9f, 1.3f, 2.8f, 24f);       // CANHÃO DE VIDRO: -8 % vel., ULTRA em ~1,2 s
            if (n.Contains("esp:hotdog")) return new Perfil(1.01f, 3.7f, 0.89f, 0.96f, 2.7f, 16f);    // escorregadio: carrega mini-turbo depressa a deslizar
            if (n.Contains("esp:chuveiro")) return new Perfil(1.02f, 3.6f, 0.95f, 0.82f, 2.6f, 18f);  // mais rápido do que o Tacho, drift aberto
            if (n.Contains("itm:0")) return new Perfil(1f, 3.95f, 0.97f, 0.86f, 2.5f, 21f);           // Kart ITM afinado (coroa)
            if (n.Contains("esp:tacho")) return new Perfil(0.98f, 4.2f, 0.99f, 0.86f, 2.3f, 23f);     // leve e ágil, um pouco mais lento
            if (n.Contains("4x4")) return new Perfil(1f, 3.4f, 1f, 0.72f, 2.1f, 24f);                 // todo-o-terreno: agarra muito, drift fechado
            if (n.Contains("itm:")) return new Perfil(1f, 3.8f, 0.96f, 0.80f, 2.4f, 20f);             // Kart ITM (comum, equilibrado)
            // (karts que já não estão à venda: valores antigos)
            if (n.Contains("esp:fusca")) return new Perfil(1f, 4.1f, 0.97f, 0.85f, 2.5f, 22f);
            if (n.Contains("esp:bolha")) return new Perfil(1f, 4f, 0.93f, 0.82f, 2.6f, 15f);
            if (n.Contains("roadster")) return new Perfil(1f, 3.9f, 0.96f, 0.82f, 2.6f, 20f);
            if (n.Contains("muscle")) return new Perfil(1.02f, 3.4f, 0.92f, 0.72f, 2.2f, 16f);
            if (n.Contains("hotrod")) return new Perfil(1.01f, 3.5f, 0.93f, 0.75f, 2.3f, 17f);
            if (n.Contains("tiny")) return new Perfil(0.98f, 4.1f, 0.97f, 0.88f, 2.7f, 22f);
            return new Perfil(1f, 3.7f, 0.96f, 0.78f, 2.4f, 20f);                               // kart clássico
        }

        // texto curto para a escolha do kart (ex.: "mini-turbo RÁPIDO · drift ABERTO · flutua")
        public static string TextoEstilo(string chave)
        {
            var p = PerfilDe(chave);
            string mt = p.miniTurbo >= 0.95f ? "<color=#FFD23F>RAPIDÍSSIMO</color>" : p.miniTurbo >= 0.84f ? "rápido" : p.miniTurbo >= 0.76f ? "normal" : "lento";
            string dr = p.drift >= 2.6f ? "aberto" : p.drift <= 2.2f ? "fechado" : "médio";
            string rs = p.resposta <= 15f ? " · flutua" : p.resposta >= 23f ? " · preciso" : "";
            string vl = p.vel < 0.97f ? " · <color=#E63946>" + Mathf.RoundToInt((p.vel - 1f) * 100f) + "% vel.</color>" : p.vel > 1.005f ? " · +" + Mathf.RoundToInt((p.vel - 1f) * 100f) + "% vel." : "";
            return "mini-turbo " + mt + " · drift " + dr + rs + vl;
        }

        public const float VelocidadeGeral = 1f;         // (v0.6.4: a velocidade agora vem da dificuldade, ITMDificuldade.Cilindrada)
        public const string ChaveBot = "itm:1";           // os bots correm em karts ITM (Comum)
        // v0.6.4b: o Unity multiplica a aceleração por (curva x 5) quando o kart está parado. Com a curva a 0,8 chegava-se
        // ao máximo em ~2 s com QUALQUER kart; com 0,3 ficou lento demais (~7 s, e depois de levar com algo era uma eternidade).
        // Agora curva 0,5 (2,5x no arranque): tempo até 95 % do máximo ~ Comum 3,5 s · Raro 3,2 s · Épico 2,9 s · Celestial 2,3 s;
        // depois de um pião (sai a ~50 %) volta ao máximo em ~1,5 s.
        static readonly float[] AcelRaridade = { 4.8f, 5.2f, 5.6f, 6.1f, 6.6f, 7.0f, 7.4f };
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
            ArcadeKart.ModeloRemake = PlayerPrefs.GetInt("ITM_CondAntiga", 0) == 0;   // REMAKE: condução nova (ADMIN D troca)
            if (k == null) return;
            bool j2 = k.GetComponent<ITMJogador2>() != null;
            // v0.6.4: velocidade = cilindrada da dificuldade (igual para todos, jogadores e bots) x fator do kart
            var p = bot ? PerfilDe(ChaveBot) : PerfilDe(j2 ? PerfilJogador2 : PerfilJogador);
            if (bot) p.viragem = ITMDificuldade.ViragemBots;
            int jog = bot ? 0 : (j2 ? 2 : 1);
            float kmh = p.kmh * (bot ? ITMDificuldade.FatorBots : 1f) - (bot ? 0f : ITMModo.PenalizacaoHandicap(jog));
            // pintura dourada: +10 km/h (igual para todos os karts)
            if (!bot && ITMVariantes.VarianteKart(jog) == 1) kmh += ITMVariantes.BonusDourado;
            // v0.9i FASE DE TESTE: com os karts da garagem, todos (jogador e bots) a 120 km/h no máximo
            bool teste120 = ITMGaragemTeste.AtivoNaCorrida;
            // v0.9n: cada kart da garagem tem a sua velocidade (raridade + gomos de velocidade): mín. 110 km/h nos mapas
            // A-B e 90 nos de 3 voltas. Os bots andam perto da velocidade do jogador (conforme a dificuldade); o BOSS da taça
            // anda quase ao máximo de um kart LENDA da raridade pedida.
            bool ab = ITMPista.Atual != null && ITMPista.Atual.fimIdx > 0;
            int kartG = ITMGaragemTeste.KartDe(j2 ? 2 : 1);           // v0.9o: o jogador 2 tem o seu kart e os seus gomos
            int[] gomos = ITMGaragemTeste.GomosEscolhidos(j2 ? 2 : 1);
            float kmhJog = ITMHistoria.Ativo ? ITMGaragemTeste.Kmh(kartG, gomos[0], ab) : ITMGaragemTeste.KmhLivre(ab);   // 23/12: na corrida livre todos os karts têm a mesma velocidade máxima
            if (!bot && ITMGaragemTeste.DouradoComBonus(j2 ? 2 : 1)) kmhJog += ITMVariantes.BonusDourado;   // V2: dourado comprado com gemas
            // V2.1o: os bots normais nunca passam 2 % acima do teu kart nem o máximo do melhor kart do jogo (Coroa LENDA:
            // 141 km/h nos A-B, 121 nos de 3 voltas). Antes, no INSANO, iam a 1,01 × ritmo (até +9 %) e pareciam ter um kart melhor que o Coroa.
            float botNormal = ITMHistoria.Ativo ? ITMHistoria.KmhBots(ab) : Mathf.Min(kmhJog * ITMDificuldade.FatorBots, kmhJog * 1.02f, Mathf.Max(kmhJog, ITMGaragemTeste.KmhTopo(ab)));   // V2.1r: na história, velocidade fixa do bioma
            if (teste120) kmh = bot ? (ITMHistoria.EmDesbloqueio ? ITMHistoria.KmhRival(kmhJog, ab) : ITMTacasAB.EmBoss ? ITMTacasAB.KmhBoss() : Mathf.Max(ab ? 110f : 90f, botNormal)) : kmhJog;
            // V2.1s (bots "em comboio": todos à mesma velocidade, na mesma linha, colados uns aos outros): cada bot tem a SUA
            // personalidade — velocidade de 0,95 a 1,05 × e aceleração de 0,92 a 1,08 × (fixas na corrida). Assim espalham-se,
            // lutam entre eles e os da frente são mesmo difíceis de apanhar. O rival/boss do desbloqueio fica como está.
            float pers = 1f, persAcel = 1f;
            if (bot && !(ITMHistoria.EmDesbloqueio && !ITMHistoria.BossComEscolta))
            {
                var rnd = new System.Random(k.GetInstanceID() * 7919 + ITMPista.TempoInicioSemente);
                pers = 0.95f + (float)rnd.NextDouble() * 0.10f;
                persAcel = 0.92f + (float)rnd.NextDouble() * 0.16f;
                if (ITMHistoria.EmDesbloqueio && ITMPista.PilotoDe(k) == ITMTacasAB.Ativa.piloto) pers = persAcel = 1f;   // o boss com escolta continua o mesmo
                kmh *= pers;
            }
            var s = k.baseStats;
            s.TopSpeed = kmh / 3.6f;
            // aceleração mais natural (antes chegava à velocidade máxima em ~2 s): depende só da RARIDADE do kart —
            // quanto mais raro, mais depressa acelera (Comum ~5,5 s até ao máximo, Celestial ~3 s)
            s.Acceleration = bot ? AcelPorRaridade(ChaveBot) * ITMDificuldade.FatorAcelBots * persAcel : AcelPorRaridade(j2 ? PerfilJogador2 : PerfilJogador);
            s.AccelerationCurve = 0.5f;
            // v0.9j fase de teste: aceleração forte para chegar MESMO aos 120 (só com a aceleração da raridade ficava nos 90 e tal)
            if (teste120)
            {
                s.Acceleration = bot ? (ITMTacasAB.EmBoss ? 15f : ITMGaragemTeste.Acel(kartG, gomos[1]) * ITMDificuldade.FatorAcelBots * persAcel) : ITMGaragemTeste.Acel(kartG, gomos[1]);
                s.AccelerationCurve = 1f;
                if (!bot) p.viragem = ITMGaragemTeste.Viragem(kartG, gomos[2]);
                else if (ITMTacasAB.EmBoss) p.viragem = 5.4f;   // v0.9q: o boss já não perde tempo nas curvas
            }
            // V2.2 ONLINE: o meu kart com as regras da sala (velocidade igual para todos, ou o meu kart / o kart LENDA)
            float forcaOnline = -1f;
            if (!bot && ITMOnline.EmCorrida)
            {
                float okmh, oacel, ovir, oforca;
                ITMOnline.StatsLocais(ab, out okmh, out oacel, out ovir, out oforca);
                kmh = okmh; s.TopSpeed = okmh / 3.6f; s.Acceleration = oacel; s.AccelerationCurve = 1f; p.viragem = ovir; forcaOnline = oforca;
            }
            s.Steer = p.viragem;
            ITMCondicoes.Resolver(UnityEngine.SceneManagement.SceneManager.GetActiveScene().name);
            s.Grip = p.aderencia * ITMCondicoes.FatorAderencia;   // REMAKE: chuva 80 %, neve 65 %
            s.Braking = Mathf.Max(s.Braking, 20f);
            s.ReverseSpeed = 12f;
            s.ReverseAcceleration = Mathf.Max(s.ReverseAcceleration, 5f);
            s.CoastingDrag = 3f;
            k.baseStats = s;
            if (teste120 && !bot) Debug.Log("ITM teste: velocidade máxima do jogador " + Mathf.RoundToInt(s.TopSpeed * 3.6f) + " km/h, aceleração " + s.Acceleration);
            k.DriftSoBotao = true;
            ITMAderencia.Por(k, bot);   // v0.9q: cola nas curvas inclinadas, menos deslize de lado, rodas a rodar
            SemMotor(k.gameObject);     // v0.9s: sem som de motor nas corridas (os sons tratam-se depois com as músicas)
            k.SuavizarViragem = !bot;
            // drift mais controlado (virava demais para o tamanho das pistas) e que começa logo
            // (v0.6.4: ângulo e resposta do drift dependem do kart)
            // v0.9o: drift MENOS APERTADO (com as pistas grandes de agora fechava demais a curva): a viragem extra ao
            // derrapar passa a ~40 % (2,4 → 0,9) e a correção é mais suave — o drift faz curvas largas e longas
            k.DriftAdditionalSteer = p.drift * 0.38f;
            k.DriftControl = p.resposta * 0.85f;   // v0.9p: drift mais preciso (fãs de karts: fugia a alta velocidade)
            k.DriftGrip = 0.66f * ITMCondicoes.FatorAderencia;
            k.MinSpeedPercentToFinishDrift = 0.3f;
            // v0.6.6: carroçaria sem atrito. Encostado a um muro (ex.: corredor do Setor D), o atrito da caixa do kart
            // contra a parede impedia-o de rodar: "acabei o drift e não conseguia virar outra vez, preso na trajetória".
            if (semAtrito == null)
                semAtrito = new PhysicsMaterial("ITM_SemAtrito") { dynamicFriction = 0f, staticFriction = 0f, bounciness = 0f,
                                                                  frictionCombine = PhysicsMaterialCombine.Minimum, bounceCombine = PhysicsMaterialCombine.Minimum };
            foreach (var col in k.GetComponentsInChildren<Collider>(true))
                if (!(col is WheelCollider) && !col.isTrigger) col.sharedMaterial = semAtrito;
            AjustarCasco(k);
            var c = k.GetComponent<ITMConducao>();
            if (c == null) c = k.gameObject.AddComponent<ITMConducao>();
            c.kart = k; c.bot = bot; c.jogadorN = jog;
            c.baseTop = s.TopSpeed;
            c.taxaMiniTurbo = bot ? 0.8f : p.miniTurbo;
            c.pesoFeito = false;    // o peso da personagem aplica-se quando ela estiver sentada (ver AplicarPeso)
            c.forcaKart = teste120 && !bot ? ITMGaragemTeste.Forca(kartG, gomos[3]) : 1f;
            if (forcaOnline > 0f) c.forcaKart = forcaOnline;
            // REMAKE: traço de condução do kart LENDA (ITMLendaRK); fora do online, para as regras da sala serem iguais
            if (!bot && teste120 && !ITMOnline.EmCorrida && ITMGaragemTeste.NivelDe(j2 ? 2 : 1) >= 5)
                ITMLendaRK.Aplicar(k, c, ITMGaragemTeste.IdKart(kartG));
        }

        // V2.1 CURVAS INCLINADAS (feedback: "és lançado ou travado nas curvas inclinadas"): o casco do kart é uma cápsula
        // de 2 m deitada com só ~13 cm de folga ao chão. Numa curva inclinada 20° (Rio A-B) o lado de cima da estrada
        // fica 16 cm acima do fundo da cápsula, e nas mudanças de inclinação a ponta da frente (1 m à frente) bate na
        // estrada: o PhysX empurra o kart para fora (lançado) ou trava-o. Agora a cápsula sobe e encolhe um pouco:
        // folga de ~30 cm e pontas mais perto das rodas. Quem segura o kart no chão são as rodas (WheelColliders).
        static readonly HashSet<int> cascosFeitos = new HashSet<int>();
        static void AjustarCasco(ArcadeKart k)
        {
            foreach (var cap in k.GetComponentsInChildren<CapsuleCollider>(true))
            {
                if (cap == null || cap.isTrigger || !cascosFeitos.Add(cap.GetInstanceID())) continue;
                float r0 = cap.radius;
                cap.radius = r0 * 0.85f;
                cap.height = Mathf.Max(cap.radius * 2f + 0.1f, cap.height * 0.88f);
                cap.center += Vector3.up * (r0 * 0.22f);   // folga ~30 cm (com 40 cm passava por cima do muro baixo de tijolo)
            }
        }

        void OnEnable() { if (!todos.Contains(this)) todos.Add(this); }
        void OnDisable() { todos.Remove(this); }

        // ------------------------------------------------------------ teclas
        static bool DoisJog { get { return ITMMultijogador.Ativo; } }

        // DRIFT e SALTO em teclas separadas (antes era tudo no ESPAÇO: saltava sempre antes de derrapar)
        //  J1: SHIFT esquerdo = drift · ESPAÇO = salto / truque     J2: SHIFT direito = drift · CTRL direito = salto
        // REMAKE: a tecla principal de cada ação vem das OPÇÕES > COMANDOS (ITMTeclas); os comandos e as teclas de reserva ficam
        public static bool BotaoDrift(int jogador = 1)
        {
            // V2: com 2 jogadores, cada um usa o seu comando (RB/LB = drift)
            if (jogador == 2) return ITMTeclas.Tem(2, ITMTeclas.Acao.Drift) || Input.GetKey(KeyCode.Joystick2Button5) || Input.GetKey(KeyCode.Joystick2Button4);
            if (DoisJog) return ITMTeclas.Tem(1, ITMTeclas.Acao.Drift) || Input.GetKey(KeyCode.Joystick1Button5) || Input.GetKey(KeyCode.Joystick1Button4);
            bool b = ITMTeclas.Tem(1, ITMTeclas.Acao.Drift) || Input.GetKey(KeyCode.JoystickButton5) || Input.GetKey(KeyCode.JoystickButton4);
            if (!DoisJog) b = b || ITMTeclas.Tem(2, ITMTeclas.Acao.Drift);
            return b;
        }

        public static bool BotaoSalto(int jogador = 1)
        {
            if (jogador == 2) return ITMTeclas.Carregou(2, ITMTeclas.Acao.Salto) || Input.GetKeyDown(KeyCode.Keypad0) || Input.GetKeyDown(KeyCode.Joystick2Button3);
            if (DoisJog) return ITMTeclas.Carregou(1, ITMTeclas.Acao.Salto) || Input.GetKeyDown(KeyCode.Joystick1Button3);   // V2: Y = salto no comando
            bool b = ITMTeclas.Carregou(1, ITMTeclas.Acao.Salto) || Input.GetKeyDown(KeyCode.JoystickButton0);
            if (!DoisJog) b = b || ITMTeclas.Carregou(2, ITMTeclas.Acao.Salto);
            return b;
        }

        public static bool BotaoItem(int jogador = 1)
        {
            if (jogador == 2) return ITMTeclas.Carregou(2, ITMTeclas.Acao.Item) || Input.GetKeyDown(KeyCode.KeypadEnter) || Input.GetKeyDown(KeyCode.Joystick2Button1);
            if (DoisJog) return ITMTeclas.Carregou(1, ITMTeclas.Acao.Item) || Input.GetKeyDown(KeyCode.Q) || Input.GetKeyDown(KeyCode.Joystick1Button1);   // V2: B = item
            bool b = ITMTeclas.Carregou(1, ITMTeclas.Acao.Item) || Input.GetKeyDown(KeyCode.Q) || Input.GetKeyDown(KeyCode.JoystickButton1);
            if (!DoisJog) b = b || ITMTeclas.Carregou(2, ITMTeclas.Acao.Item) || Input.GetKeyDown(KeyCode.KeypadEnter);
            return b;
        }

        // REMAKE: o botão do item continua carregado (para SEGURAR o item atrás do kart) e "trás" (para o lançar para trás)
        public static bool ItemPremido(int jogador = 1)
        {
            if (jogador == 2) return ITMTeclas.Tem(2, ITMTeclas.Acao.Item) || Input.GetKey(KeyCode.KeypadEnter) || Input.GetKey(KeyCode.Joystick2Button1);
            if (DoisJog) return ITMTeclas.Tem(1, ITMTeclas.Acao.Item) || Input.GetKey(KeyCode.Q) || Input.GetKey(KeyCode.Joystick1Button1);
            return ITMTeclas.Tem(1, ITMTeclas.Acao.Item) || Input.GetKey(KeyCode.Q) || Input.GetKey(KeyCode.JoystickButton1) || ITMTeclas.Tem(2, ITMTeclas.Acao.Item) || Input.GetKey(KeyCode.KeypadEnter);
        }
        public static bool TrasPremido(int jogador = 1)
        {
            if (jogador == 2) return ITMTeclas.Tem(2, ITMTeclas.Acao.Travar);
            return ITMTeclas.Tem(1, ITMTeclas.Acao.Travar) || (!DoisJog && ITMTeclas.Tem(2, ITMTeclas.Acao.Travar)) || Input.GetAxisRaw("Vertical") < -0.6f;
        }

        public static bool BotaoAcelerar(int jogador)
        {
            if (jogador == 2) return ITMTeclas.Tem(2, ITMTeclas.Acao.Acelerar) || Input.GetKey(KeyCode.Joystick2Button0);
            if (DoisJog) return ITMTeclas.Tem(1, ITMTeclas.Acao.Acelerar) || Input.GetKey(KeyCode.Joystick1Button0);
            return ITMTeclas.Tem(1, ITMTeclas.Acao.Acelerar) || ITMTeclas.Tem(2, ITMTeclas.Acao.Acelerar) || Input.GetAxisRaw("Vertical") > 0.5f;
        }

        public static string TeclaItem(int jogador) { return ITMTeclas.NomeDe(jogador, ITMTeclas.Acao.Item); }
        public static string TeclaDrift(int jogador) { return ITMTeclas.NomeDe(jogador, ITMTeclas.Acao.Drift); }
        public static string TeclaSalto(int jogador) { return jogador == 2 ? "CTRL DIR." : "ESPAÇO"; }

        // ------------------------------------------------------------ estado
        public float baseTop;
        public float taxaMiniTurbo = 0.78f;   // rapidez a carregar o mini-turbo (stat do kart)
        public bool pesoFeito;
        public float massa = 1f;   // peso da personagem nos choques (leve 0,7 · médio 1 · pesado 1,4)
        public float forcaKart = 1f;   // v0.9n: coluna FORÇA da garagem (empurra mais e é menos empurrado)

        // A personagem só se senta no kart depois de o perfil do kart ser aplicado: quando aparecer, soma o peso dela.
        void AplicarPeso()
        {
            if (pesoFeito || kart == null) return;
            int id = ITMPista.PilotoDe(kart);
            if (id < 0) { if (Time.timeSinceLevelLoad > 15f) pesoFeito = true; return; }
            pesoFeito = true;
            int p = (int)ITMClasses.PesoDe(id);
            var s = kart.baseStats;
            if (!ITMGaragemTeste.AtivoNaCorrida) s.TopSpeed *= ITMClasses.PesoVelocidade[p];   // fase de teste: 120 para todos
            s.Acceleration *= ITMClasses.PesoAceleracao[p];
            s.Steer *= ITMClasses.PesoViragem[p];
            kart.baseStats = s;
            baseTop = s.TopSpeed;
            massa = ITMClasses.PesoMassa[p] * forcaKart;
        }
        ITMItens itens;
        float pausaMiniTurbo;
        bool precisaSoltar; float contraT;
        public float voarAte = -1f;          // atalho: o ITMAtalho está a levar o kart pelo ar (não o puxar para o chão)
        public int moedasCorrida;          // 0..10 (velocidade extra)
        float carga;                        // carga do mini-turbo
        int nivelMostrado, direcaoDrift;
        bool estavaADerrapar;
        float saltoT = -10f, arT, vacuoT, vacuoEspera, boostT, boostDur = 1f, semMoverAte = -1f, fovExtra;
        bool saltoProprio, truque, noAr;
        KartGame.AI.KartAgent agente;
        Color cor = new Color(1f, 0.62f, 0.11f);
        bool corFeita;
        static Material matParticulas;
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
            if (!corFeita)
            {
                // v0.9o: cada kart da garagem tem a SUA cor de rasto; os outros (fantasma, karts antigos) adivinham pela pintura
                var gid = kart.GetComponentInParent<ITMKartGaragemId>();
                if (gid == null) gid = kart.GetComponentInChildren<ITMKartGaragemId>(true);
                Color cr;
                if (gid != null && ITMGaragemTeste.CorRasto(gid.id, out cr)) cor = cr;
                else cor = ITMCorKart.Dominante(kart.gameObject);
                corFeita = true;
            }
            Vector3 e = new Vector3(-0.55f, 0.15f, -0.85f), d = new Vector3(0.55f, 0.15f, -0.85f);
            if (kart.RearLeftWheel != null) e = transform.InverseTransformPoint(kart.RearLeftWheel.transform.position) + Vector3.down * 0.15f;
            if (kart.RearRightWheel != null) d = transform.InverseTransformPoint(kart.RearRightWheel.transform.position) + Vector3.down * 0.15f;
            faiscasE = Particulas("FaiscasDrift", e, 0.35f, out mainE, out emE);
            faiscasD = Particulas("FaiscasDrift", d, 0.35f, out mainD, out emD);
            chama = Particulas("ChamaTurbo", new Vector3(0f, 0.35f, Mathf.Min(e.z, d.z) - 0.25f), 0.5f, out mainC, out emC);
            mainC.startSpeed = new ParticleSystem.MinMaxCurve(2f, 4f);
            var sh = chama.shape; sh.angle = 8f;
            chama.transform.localRotation = Quaternion.LookRotation(Vector3.back);
            rastoE = Rasto("RastoE", e); rastoD = Rasto("RastoD", d);
        }

        // v0.9o RASTO DE LUZ atrás das rodas de trás, na cor do kart (no turbo e na derrapagem já carregada)
        TrailRenderer rastoE, rastoD;
        TrailRenderer Rasto(string nome, Vector3 local)
        {
            var go = new GameObject(nome);
            go.layer = 2;
            go.transform.SetParent(transform, false);
            go.transform.localPosition = local + Vector3.up * 0.12f;
            var tr = go.AddComponent<TrailRenderer>();
            tr.time = 0.38f; tr.minVertexDistance = 0.15f;
            tr.startWidth = 0.2f; tr.endWidth = 0f;
            var g = new Gradient();
            g.SetKeys(new[] { new GradientColorKey(Color.Lerp(cor, Color.white, 0.35f), 0f), new GradientColorKey(cor, 1f) },
                      new[] { new GradientAlphaKey(0.9f, 0f), new GradientAlphaKey(0f, 1f) });
            tr.colorGradient = g;
            if (matParticulas != null) tr.sharedMaterial = matParticulas;
            tr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            tr.emitting = false;
            return tr;
        }

        static Material matFaisca;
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
            // um só material para as partículas de todos os karts (antes criava 3 por kart)
            if (matParticulas == null) { var shd = Shader.Find("Sprites/Default"); if (shd != null) matParticulas = new Material(shd); }
            if (matFaisca == null && matParticulas != null) matFaisca = new Material(matParticulas) { mainTexture = ITMTransparencia.TexFumo() };   // 21/12: eram quadrados
            if (matFaisca != null) r.sharedMaterial = matFaisca;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            ps.Play();
            return ps;
        }

        // cores das faíscas por nível (0 = a carregar). v0.6.4: cores FIXAS e bem diferentes (azul > laranja > roxo),
        // como no Mario Kart — antes eram tons da cor do kart e quase não se notava a mudança de nível
        public static readonly Color[] CoresMiniTurbo = { new Color(1f, 1f, 1f, 0.7f), new Color(0.25f, 0.7f, 1f), new Color(1f, 0.55f, 0.08f), new Color(0.85f, 0.3f, 1f) };
        Color CorNivel(int n)
        {
            if (n <= 0) return CoresMiniTurbo[0];
            if (n < 3) return CoresMiniTurbo[n];
            return Color.Lerp(CoresMiniTurbo[3], Color.white, Mathf.PingPong(Time.time * 6f, 0.45f));
        }

        // para o HUD: nível já carregado (0-3) e quanto falta para o próximo (0..1)
        public bool EmBoost { get { return boostT > 0f; } }   // V2.2: para os amigos verem a chama do turbo
        public int NivelMiniTurbo { get { return kart != null && kart.IsDrifting ? Nivel(carga) : 0; } }
        public float ProgressoMiniTurbo
        {
            get
            {
                if (kart == null || !kart.IsDrifting) return 0f;
                float c = carga;
                if (c >= 2.2f) return 1f;
                if (c >= 1.3f) return (c - 1.3f) / 0.9f;
                if (c >= 0.6f) return (c - 0.6f) / 0.7f;
                return c / 0.6f;
            }
        }

        int Nivel(float c) { return c >= 1.9f ? 3 : c >= 1.1f ? 2 : c >= 0.5f ? 1 : 0; }   // v0.9o: carrega ~15 % mais depressa (era 0,6 / 1,3 / 2,2)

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
                ITMMoeda.Turbo(kart, 7f, 1.2f, "arranque");
                Msg("ARRANQUE PERFEITO!");
            }
            else if (resultado == -1)
            {
                semMoverAte = Time.time + 1.5f;
                kart.SetCanMove(false);
                Msg("MOTOR EXPLODIU!");
                ITMSons.MiniExplosao();
            }
            else if (resultado == 2) ITMMoeda.Turbo(kart, 5f, 0.8f, "arranque"); // bots: arranque bom
        }

        // moedas desta corrida = velocidade extra
        // (as moedas já não mudam a velocidade: a velocidade dos carros é fixa, como o grupo pediu)
        public void ApanhouMoeda() { moedasCorrida++; }
        public void PerderMoedas(int n) { }

        // v0.6.6: ao voltar à pista (FORA DA PISTA / R) o mini-turbo que estava a carregar perde-se e é preciso largar o drift
        public void CancelarMiniTurbo()
        {
            carga = 0f; nivelMostrado = 0; estavaADerrapar = false;
            precisaSoltar = !bot;
        }

        // ------------------------------------------------------------ ciclo
        void Update()
        {
            if (kart == null) return;
            if (!pesoFeito && Time.frameCount % 10 == 0) AplicarPeso();
            if (faiscasE == null && Time.timeSinceLevelLoad > 0.6f) CriarEfeitos();
            // REMAKE: salto carregado (condução nova): aviso ao aterrar e faíscas brancas enquanto carrega
            if (kart.SaltosCarregados != saltosVistos) { saltosVistos = kart.SaltosCarregados; if (!bot) { if (Stats != null) Stats.saltosCarregados++; Msg("SALTO CARREGADO!"); ITMSons.Poder(ITMItens.Item.Turbo, true); } }
            bool corre = ITMPista.TempoCorrida > 0f && !ITMPausa.Pausado;

            if (semMoverAte > 0f && Time.time > semMoverAte)
            {
                semMoverAte = -1f;
                var it = kart.GetComponent<ITMItens>();
                if ((it == null || it.giroT <= 0f) && !ITMDano.Partido(kart)) kart.SetCanMove(true);
            }

            bool chao = kart.GroundPercent > 0.4f && Time.time >= voarAte;   // no voo de um atalho conta como no ar (dá truque)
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
            else
            {
                // V2.1s: os bots derrapam a sério (o KartAgent decide quando) e fazem truques em quase todos os saltos
                if (agente == null) agente = kart.GetComponent<KartGame.AI.KartAgent>();
                kart.DriftButton = agente != null && agente.QuerDrift && !ITMPausa.Pausado;
                if (!chao && !saltoProprio && arT > 0.22f && !truque && Random.value < Time.deltaTime * 7f) Truque();
            }

            // no ar / aterrar
            if (!chao) { arT += Time.deltaTime; noAr = true; }
            else if (noAr)
            {
                noAr = false;
                if (truque)
                {
                    // v0.6.4: aterra direito (antes o turbo do truque com o kart torto atirava-o ao ar / virava-o)
                    Endireitar(false);
                    ITMMoeda.Turbo(kart, 5f, 0.8f, "truque");
                    Msg("TRUQUE!");
                    if (Stats != null) Stats.truques++;
                }
                truque = false; saltoProprio = false; arT = 0f;
            }

            // atordoado (pião, bola de picos, motor afogado): não carrega mini-turbo nenhum
            // (antes, segurando uma direção durante o pião, saía um mini-turbo ao recuperar)
            if (itens == null) itens = kart.GetComponent<ITMItens>();
            bool atordoado = (itens != null && itens.giroT > 0f) || semMoverAte > 0f;
            if (atordoado) { carga = 0f; estavaADerrapar = false; nivelMostrado = 0; precisaSoltar = !bot; }
            // v0.6.4: depois de um pião / esmagador, segurar o drift + uma direção já não dá mini-turbo nenhum:
            // é preciso LARGAR o drift e começar outro
            if (precisaSoltar && !kart.DriftButton) precisaSoltar = false;

            // mini-turbo: carrega enquanto derrapa
            // (anti-"snaking": só carrega bem a virar MESMO para dentro da curva, quase nada a direito,
            //  e há uma pausa de 0,9 s depois de cada mini-turbo antes de voltar a carregar)
            if (kart.IsDrifting && !atordoado)
            {
                if (!estavaADerrapar) { direcaoDrift = kart.Input.TurnInput >= 0f ? 1 : -1; carga = 0f; nivelMostrado = 0; }
                float vir = kart.Input.TurnInput * direcaoDrift;
                // V2.1r (testers: drift logo a seguir para o lado contrário não carregava): se o drift continua mas viras
                // com força para o OUTRO lado durante 0,2 s, conta como um drift novo nesse sentido
                if (vir < -0.6f) { contraT += Time.deltaTime; if (contraT > 0.2f) { direcaoDrift = -direcaoDrift; carga = 0f; nivelMostrado = 0; contraT = 0f; vir = -vir; } }
                else contraT = 0f;
                float rapidez = vir > 0.6f ? 1.45f : vir > 0.25f ? 1f : vir > -0.25f ? 0.35f : 0.15f;
                var rbd = kart.Rigidbody;
                if (rbd != null && rbd.linearVelocity.magnitude < baseTop * 0.45f) rapidez *= 0.3f;   // devagar quase não carrega
                if (Time.time < pausaMiniTurbo || precisaSoltar) rapidez = 0f;
                carga += Time.deltaTime * rapidez * taxaMiniTurbo;
                int n = Nivel(carga);
                if (n > nivelMostrado && n > 0 && !bot) { nivelMostrado = n; ITMSons.MiniTurboNivel(n); }   // V2.1r: um som por nível (mais agudo)
            }
            else if (estavaADerrapar)
            {
                int nivel = Nivel(carga);
                if (nivel > 0)
                {
                    float[] forca = { 0f, 3f, 5f, 7.5f };   // V2.1s: eram 4/6,5/10 (testers: turbos a mais nas 3 voltas)     // v0.9o: o ULTRA vale mais (premeia quem domina o drift)
                    float[] tempo = { 0f, 0.6f, 1f, 1.6f };
                    ITMMoeda.Turbo(kart, forca[nivel], tempo[nivel], "drift");
                    pausaMiniTurbo = Time.time + 0.25f;   // V2.1r: era 0,6 s (o drift seguinte não carregava)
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
            if (kart == null || saltoProprio || truque || Time.time < voarAte) return;
            var rb = kart.Rigidbody;
            if (rb == null || kart.GroundPercent > 0.1f) return;
            if (rb.linearVelocity.y > 0.5f) rb.AddForce(Vector3.down * 28f, ForceMode.Acceleration);   // v0.9o: mais colado nas lombas (era 22)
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
            if (rb != null && rb.linearVelocity.magnitude > 2f) rb.linearVelocity += Vector3.up * 4.6f;   // v0.9p: salto um pouco maior (era 3)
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
            if (rb == null || rb.linearVelocity.magnitude < 14f) { vacuoT = 0f; return; }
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
                ITMMoeda.Turbo(kart, 4.5f, 1f, "vacuo");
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
                // v0.9o: faíscas na cor do KART misturadas com a cor do nível (continua a ver-se a carga)
                var c = n == 0 ? new Color(cor.r, cor.g, cor.b, 0.75f) : cor;
                var c2 = n == 0 ? Color.white : CorNivel(n);
                mainE.startColor = new ParticleSystem.MinMaxGradient(c, c2);
                mainD.startColor = new ParticleSystem.MinMaxGradient(c, c2);
                float t = n == 3 ? 0.7f : n == 2 ? 0.55f : n == 1 ? 0.42f : 0.28f;
                mainE.startSize = new ParticleSystem.MinMaxCurve(t * 0.4f, t);
                mainD.startSize = new ParticleSystem.MinMaxCurve(t * 0.4f, t);
            }
            bool turbo = boostT > 0f;
            bool luz = turbo || (derrapa && n >= 1);
            if (rastoE != null) { rastoE.emitting = luz; rastoD.emitting = luz; }
            emC.rateOverTime = turbo ? 90f : 0f;
            if (turbo)
            {
                float k = Mathf.Clamp01(boostT / boostDur);
                mainC.startColor = new ParticleSystem.MinMaxGradient(Color.Lerp(cor, Color.white, 0.55f), cor);
                mainC.startSize = new ParticleSystem.MinMaxCurve(0.25f, 0.45f + 0.35f * k);
            }
        }

        // v0.6.4: o kart virava com facilidade a fazer "snaking" (drifts curtos seguidos). Agora há um estabilizador:
        // quando inclina mais de ~20 graus puxa-o de volta para direito (no chão com mais força do que no ar).
        void Estabilizar()
        {
            var rb = kart.Rigidbody;
            if (truqueAnim >= 0f || Time.time < voarAte) return;
            Vector3 up = kart.transform.up;
            if (up.y > 0.94f) return;
            Vector3 eixo = Vector3.Cross(up, Vector3.up);
            bool chao = kart.GroundPercent > 0f;
            rb.AddTorque(eixo * (chao ? 30f : 14f), ForceMode.Acceleration);
            // trava a rotação que o está a virar (só no eixo de capotar, não na direção)
            Vector3 w = rb.angularVelocity;
            Vector3 frente = kart.transform.forward;
            float rolar = Vector3.Dot(w, frente);
            if (Mathf.Abs(rolar) > 0.5f) rb.angularVelocity = w - frente * rolar * (chao ? 0.6f : 0.1f);   // V2.1r: 0,25 -> 0,6 no chão
            // V2.1r (testers: nas rampas inclinadas/curvas A-B o drift batia num "degrau" invisível e o kart capotava):
            // se já está deitado de lado (mais de ~55°) e ainda toca no chão, põe-se direito logo ali
            if (chao && up.y < 0.57f) Endireitar(false);
        }

        // põe o kart direito ali mesmo (sem o levar para trás na pista)
        public void Endireitar(bool levantar)
        {
            var rb = kart.Rigidbody;
            if (rb == null) return;
            Vector3 f = kart.transform.forward; f.y = 0f;
            if (f.sqrMagnitude < 0.01f) f = Vector3.ProjectOnPlane(kart.transform.up, Vector3.up);
            if (f.sqrMagnitude < 0.01f) f = Vector3.forward;
            var q = Quaternion.LookRotation(f.normalized, Vector3.up);
            if (Vector3.Angle(kart.transform.up, Vector3.up) < 8f && !levantar) return;
            rb.angularVelocity = Vector3.zero;
            if (levantar) { rb.position += Vector3.up * 0.9f; rb.linearVelocity = new Vector3(rb.linearVelocity.x, 0f, rb.linearVelocity.z) * 0.5f; }
            rb.rotation = q;
            kart.transform.rotation = q;
        }

        void FixedUpdate()
        {
            if (kart == null || kart.Rigidbody == null) return;
            ColarAoChao();
            Estabilizar();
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
                float va = Vector3.Dot(ra.linearVelocity, n), vb = Vector3.Dot(rb.linearVelocity, n);
                float rel = va - vb;
                if (rel > 0f)
                {
                    float imp = rel * 0.9f + 2.5f;
                    ra.linearVelocity -= n * imp * 1.2f * qa;
                    rb.linearVelocity += n * imp * 1.2f * qb;
                    if (choqueT <= 0f && (!bot || !o.bot))
                    {
                        choqueT = 0.4f; o.choqueT = 0.4f;
                        ITMSons.Toque();   // V2.1r: choque entre karts = som de colisão (era o som de "errado")
                    }
                }
                // nunca empurra para cima (era isto que os fazia passar por cima)
                if (ra.linearVelocity.y > 2f && Time.time - saltoT > 0.5f) ra.linearVelocity = new Vector3(ra.linearVelocity.x, 2f, ra.linearVelocity.z);
                if (rb.linearVelocity.y > 2f && Time.time - o.saltoT > 0.5f) rb.linearVelocity = new Vector3(rb.linearVelocity.x, 2f, rb.linearVelocity.z);
            }
        }

        void OnDestroy() { if (jogadorN > 0 && jogadorN < FovExtra.Length) FovExtra[jogadorN] = 0f; }

        // v0.9s: cala o som do MOTOR (arranque, ralenti, a andar, marcha-atrás) do ArcadeEngineAudio/EngineAudio do Karting;
        // o chiar do drift fica. Por reflexão: os scripts de áudio do Karting estão noutra assembly.
        public static void SemMotor(GameObject kart)
        {
            if (kart == null) return;
            foreach (var mb in kart.GetComponentsInChildren<MonoBehaviour>(true))
            {
                if (mb == null) continue;
                string n = mb.GetType().Name;
                if (n == "ArcadeEngineAudio")
                {
                    foreach (var campo in new[] { "StartSound", "IdleSound", "RunningSound", "ReverseSound" })
                    {
                        var f = mb.GetType().GetField(campo);
                        var a = f != null ? f.GetValue(mb) as AudioSource : null;
                        if (a != null) a.mute = true;
                    }
                }
                else if (n.StartsWith("EngineAudio"))
                {
                    mb.enabled = false;
                    foreach (var a in mb.GetComponentsInChildren<AudioSource>(true)) a.mute = true;
                }
            }
        }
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
                    if (m == null || (!m.HasProperty("_BaseColor") && !m.HasProperty("_Color"))) continue;   // contornos: sem cor
                    Color c = m.HasProperty("_BaseColor") ? m.GetColor("_BaseColor") : m.GetColor("_Color");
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
        static float ultimoExtra = -1f;

        public static void Aplicar(float extra)
        {
            if (vcam == null)
            {
                // procura UMA vez por cena (antes procurava em todos os scripts de 2 em 2 s quando não havia
                // câmara do Cinemachine: dava um pico de lag regular)
                int cena = UnityEngine.SceneManagement.SceneManager.GetActiveScene().handle;
                if (cenaProcurada == cena) return;
                cenaProcurada = cena;
                ultimoExtra = -1f;
                procurado = Time.time;
                foreach (var mb in Object.FindObjectsByType<MonoBehaviour>(FindObjectsSortMode.InstanceID))
                    if (mb != null && mb.GetType().Name == "CinemachineVirtualCamera") { vcam = mb; break; }
                if (vcam == null) return;
                campoLente = vcam.GetType().GetField("m_Lens", F);
                if (campoLente == null) return;
                campoFov = campoLente.FieldType.GetField("FieldOfView");
            }
            if (campoLente == null || campoFov == null) return;
            // v0.6.4: só escreve quando muda (antes copiava a lente por reflexão todos os frames = lixo para o GC)
            if (Mathf.Abs(extra - ultimoExtra) < 0.02f) return;
            ultimoExtra = extra;
            object lente = campoLente.GetValue(vcam);
            campoFov.SetValue(lente, FovBase + extra);
            campoLente.SetValue(vcam, lente);
        }
    }
}
