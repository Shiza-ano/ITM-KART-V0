using System.Collections;
using System.Collections.Generic;
using ITMPersonagens;
using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // Início da corrida ao estilo Brawl Stars:
    //  1. cartões dos pilotos (o teu com o teu nome, a personagem e o título; "VS"; os adversários);
    //  2. arranque com luzes: 5 vermelhas com um ritmo ao calhas e depois VERDE; acelerar logo no verde = turbo,
    //     antes do verde = o motor explode.
    // No contra-relógio aparecem o recorde, as medalhas e o fantasma.
    public class ITMIntroCorrida : MonoBehaviour
    {
        public ITMPista pista;
        RectTransform palco;
        Image escuro;

        IEnumerator Start()
        {
            // espera que os pilotos se sentem nos karts (2-3 frames)
            for (int i = 0; i < 6; i++) yield return null;

            // contra-relógio: fantasma do recorde e gravação da tua volta
            ITMGravador grav = null;
            if (ITMModo.ContraRelogio && pista.KartJogador != null)
            {
                string cena = UnityEngine.SceneManagement.SceneManager.GetActiveScene().name;
                ITMFantasma.Criar(ITMContraRelogio.CarregarFantasma(cena));
                string amigo;   // v0.9o: fantasma partilhado de um amigo (Documentos/ITM Kart/Fantasmas)
                var ga = ITMContraRelogio.CarregarAmigo(cena, ITMProgresso.Nome(1), out amigo);
                if (ga != null) { ITMFantasma.Criar(ga, true); ITMAvisos.Mostrar("FANTASMA DE " + amigo, "o fantasma cor de laranja fez " + ITMProgresso.Tempo(ga.tempo), ITMUI.Hex("FF8A1F")); }
                grav = pista.KartJogador.gameObject.AddComponent<ITMGravador>();
                grav.kart = pista.KartJogador;
                grav.gravacao.kart = ITMGaragemTeste.ChaveFantasma();   // v0.9o: kart da garagem (id, nível, dourado)
                int id = PlayerPrefs.GetInt("ITM_Piloto", 0);
                grav.gravacao.piloto = id;
                grav.gravacao.variante = ITMVariantes.Escolhida(id);
            }

            Canvas cv;
            palco = ITMUI.NovoCanvas("UI Intro", 40, out cv);
            escuro = ITMUI.Img(cv.transform, "Escurecer", null, new Color(0.04f, 0.03f, 0.16f, 0.78f));
            ITMUI.Encher(escuro.rectTransform);
            escuro.rectTransform.SetAsFirstSibling();

            // V2.2 ONLINE: espera que todos tenham a corrida carregada; o anfitrião marca a hora da partida (igual para todos)
            if (ITMOnline.EmCorrida)
            {
                var espera = ITMUI.Txt(palco, "Espera", "À ESPERA DOS OUTROS JOGADORES...", 48, ITMUI.Amarelo, TextAnchor.MiddleCenter);
                ITMUI.PosC(espera.rectTransform, 960, 540, 1600, 80); ITMUI.Contorno(espera, ITMUI.AzulEscuro, 4);
                float limite = Time.realtimeSinceStartup + 45f;
                while (ITMOnline.EmCorrida && (ITMOnline.T0 < 0 || ITMOnlineRede.Tempo < ITMOnline.T0) && Time.realtimeSinceStartup < limite) yield return null;
                Destroy(espera.gameObject);
            }
            var cartoes = MontarCartoes();
            // entrar
            float t = 0f;
            // v0.9u: nas A-B fica como sempre foi (4,8 s); nas 3 voltas um pouco mais curto (4 s)
            bool ab = ITMMapas.EAB(UnityEngine.SceneManagement.SceneManager.GetActiveScene().name);
            float durCartoes = ab ? 4.8f : 4.0f;
            while (t < durCartoes)
            {
                t += Time.deltaTime;
                foreach (var c in cartoes) c.Animar(t);
                if (t > 1f && !ITMOnline.EmCorrida && (Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.Escape) || Input.GetKeyDown(KeyCode.KeypadEnter))) { ITMMusica.SaltarIntro(); break; }
                yield return null;
            }
            // sair
            float s = 0f;
            while (s < 0.35f)
            {
                s += Time.deltaTime;
                float k = s / 0.35f;
                foreach (var c in cartoes) c.Sair(k);
                escuro.color = new Color(0.04f, 0.03f, 0.16f, Mathf.Lerp(0.78f, 0f, k));
                yield return null;
            }
            foreach (var c in cartoes) if (c.r != null) Destroy(c.r.gameObject);

            // ------------------------------------------------ ARRANQUE COM LUZES (v0.6.5, esquema do tester)
            // As 5 luzes acendem a VERMELHO uma a uma e depois ficam todas VERDES = PARTIR!
            // Cada passo dura "t" segundos, sorteado em cada corrida (0,5 a 1,1 s): não dá para decorar o ritmo.
            //  - acelerar ANTES do verde  = o motor EXPLODE (fica parado 1,5 s depois da partida);
            //  - acelerar logo no verde    = TURBO DE ARRANQUE (janela depende de t: t 0,5 s -> 70 ms · t 1,1 s -> 118 ms);
            //  - acelerar tarde            = arranque normal.
            float passo = ab ? Random.Range(0.5f, 1.1f) : Random.Range(0.45f, 0.85f);
            if (ITMOnline.EmCorrida) passo = ab ? Mathf.Lerp(0.5f, 1.1f, ITMOnline.Passo01) : Mathf.Lerp(0.45f, 0.85f, ITMOnline.Passo01);   // V2.2: o mesmo ritmo em todos os PCs   // v0.9u: A-B como sempre (0,5-1,1 s por luz); 3 voltas 0,45-0,85 s (nem lento nem rápido demais)
            janela = Mathf.Clamp(0.08f * passo + 0.03f, 0.06f, 0.12f);   // v0.6.6: era 0,28-0,49 s (largo demais); agora 70-118 ms
            var num = ITMUI.Txt(palco, "Contagem", "", 200, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(num.rectTransform, 960, 470, 1400, 300);
            ITMUI.Contorno(num, ITMUI.AzulEscuro, 10);
            var dica = ITMUI.Txt(palco, "Dica", "larga o acelerador · acelera quando ficar VERDE (antes = o motor explode)", 32, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(dica.rectTransform, 960, 640, 1400, 50);
            ITMUI.Contorno(dica, ITMUI.AzulEscuro, 3);
            var painelLuzes = ITMUI.Img(palco, "Luzes", "Sprites/painel", new Color(0.05f, 0.05f, 0.08f, 0.95f));
            ITMUI.PosC(painelLuzes.rectTransform, 960, 250, 860, 210);
            painelLuzes.pixelsPerUnitMultiplier = 2f;
            var luzes = new Image[5];
            var apagada = new Color(0.08f, 0.08f, 0.09f, 1f);
            var vermelho = new Color(1f, 0.12f, 0.1f, 1f);
            var verde = new Color(0.15f, 0.85f, 0.3f, 1f);
            for (int i = 0; i < 5; i++)
            {
                var caixa = ITMUI.Img(painelLuzes.transform, "Caixa" + i, "Sprites/painel", new Color(0.18f, 0.18f, 0.2f, 1f));
                ITMUI.Local(caixa.rectTransform, -320 + i * 160, 0, 120, 180);
                caixa.pixelsPerUnitMultiplier = 3f;
                luzes[i] = ITMUI.Img(caixa.transform, "Luz", "Sprites/circulo", apagada);
                ITMUI.Local(luzes[i].rectTransform, 0, -40, 84, 84);
            }
            var resultado = ITMUI.Txt(palco, "Resultado", "", 40, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(resultado.rectTransform, 960, 380, 1400, 60);
            ITMUI.Contorno(resultado, ITMUI.AzulEscuro, 3);
            bool dois = pista.KartJogador2 != null;
            var res = new int[] { -9, -9, -9 };          // -9 = ainda não decidido
            var queimou = new bool[3];
            // meio segundo para largarem o acelerador antes da primeira luz (não conta)
            yield return new WaitForSeconds(ab ? 0.5f : 0.4f);
            float t0 = Time.time;
            int acesas = 0;
            while (true)
            {
                float tt = Time.time - t0;
                int deve = Mathf.Min(5, 1 + Mathf.FloorToInt(tt / passo));
                if (deve > acesas)
                {
                    acesas = deve;
                    for (int i = 0; i < 5; i++) luzes[i].color = i < acesas ? vermelho : apagada;
                    ITMSons.Contagem(false);
                }
                if (tt >= passo * 5f) break;          // 5 vermelhas e mais um passo -> VERDE
                for (int j = 1; j <= 2; j++)
                {
                    if (j == 2 && !dois) continue;
                    if (!queimou[j] && ITMConducao.BotaoAcelerar(j))
                    {
                        queimou[j] = true; res[j] = -1;
                        resultado.text = (dois ? "J" + j + ": " : "") + "CEDO DEMAIS! O MOTOR EXPLODIU!";
                        resultado.color = new Color(1f, 0.3f, 0.3f);
                        ITMSons.MiniExplosao();
                        var k = j == 2 ? pista.KartJogador2 : pista.KartJogador;
                        if (k != null)
                        {
                            var ex = ITMPowerups.Peca(PrimitiveType.Sphere, null, k.transform.position + Vector3.up * 0.8f, Vector3.one, new Color(1f, 0.6f, 0.1f, 0.8f), true);
                            ex.AddComponent<ITMExplosao>().raio = 2.2f;
                        }
                    }
                }
                yield return null;
            }

            // VERDE = PARTIR!
            foreach (var l in luzes) l.color = verde;
            float tGo = Time.time;
            pista.Comecar();
            if (!ITMProgresso.Flag("dica_v065"))
            {
                ITMProgresso.Marcar("dica_v065");
                ITMAvisos.Mostrar("ARRANQUE COM LUZES", "As luzes acendem a vermelho com um ritmo diferente em cada corrida. Acelera quando ficarem VERDES: antes, o motor explode", ITMUI.Hex("7FE7FF"));
            }
            ArranqueBots();
            for (int j = 1; j <= 2; j++) if (res[j] == -1) AplicarArranque(j, -1);
            StartCoroutine(Reacao(tGo, res, dois, resultado, painelLuzes.gameObject));
            if (grav != null) grav.Comecar();
            if (ITMModo.ContraRelogio && pista.KartJogador != null)
            {
                var it = pista.KartJogador.GetComponent<ITMItens>();
                if (it != null) it.Receber(ITMItens.Item.TriploTurbo);
            }
            num.text = "VAI!";
            num.color = verde;
            Destroy(dica.gameObject);
            ITMSons.Contagem(true);
            float g = 0f;
            while (g < 0.8f)
            {
                g += Time.deltaTime;
                num.rectTransform.localScale = Vector3.one * (1f + g * 0.6f);
                num.color = new Color(verde.r, verde.g, verde.b, 1f - g / 0.8f);
                yield return null;
            }
            Destroy(cv.gameObject);
        }

        // tempo de reação depois de as luzes apagarem
        float janela = 0.3f;            // tempo para o turbo de arranque (depende do ritmo das luzes)
        const float Tarde = 0.8f;

        IEnumerator Reacao(float tGo, int[] res, bool dois, Text resultado, GameObject painel)
        {
            while (Time.time - tGo < Tarde)
            {
                for (int j = 1; j <= 2; j++)
                {
                    if ((j == 2 && !dois) || res[j] != -9) continue;
                    if (ITMConducao.BotaoAcelerar(j))
                    {
                        float rt = Time.time - tGo;
                        res[j] = rt <= janela ? 1 : 0;
                        AplicarArranque(j, res[j]);
                        if (resultado != null)
                        {
                            resultado.text = (dois ? "J" + j + ": " : "") + (res[j] == 1 ? "PERFEITO! " : "reação: ") + Mathf.RoundToInt(rt * 1000f) + " ms";
                            resultado.color = res[j] == 1 ? new Color(0.3f, 1f, 0.45f) : ITMUI.Amarelo;
                        }
                    }
                }
                yield return null;
            }
            for (int j = 1; j <= 2; j++) if (res[j] == -9) { res[j] = 0; AplicarArranque(j, 0); }
            yield return new WaitForSeconds(0.8f);
            if (painel != null) Destroy(painel);
            if (resultado != null) Destroy(resultado.gameObject);
        }

        void AplicarArranque(int j, int r)
        {
            var k = j == 2 ? pista.KartJogador2 : pista.KartJogador;
            if (k == null) return;
            var c = k.GetComponent<ITMConducao>();
            if (c != null) c.Arranque(r);
        }

        void ArranqueBots()
        {
            int dif = ITMDificuldade.Atual;
            foreach (var k in FindObjectsByType<ArcadeKart>(FindObjectsSortMode.InstanceID))
            {
                if (ITMEventos.Jogador(k) > 0) continue;
                var c = k.GetComponent<ITMConducao>();
                if (c != null && Random.value < 0.15f + dif * 0.15f) c.Arranque(2);
            }
        }

        // ------------------------------------------------------------ cartões
        class Cartao
        {
            public RectTransform r;
            public Vector2 fim, ini;
            public float atraso;
            public void Animar(float t)
            {
                if (r == null) return;
                float k = Mathf.Clamp01((t - atraso) / 0.4f);
                float e = 1f - Mathf.Pow(1f - k, 3f);
                r.anchoredPosition = Vector2.LerpUnclamped(ini, fim, e);
                r.localScale = Vector3.one * (k < 1f ? Mathf.Lerp(0.8f, 1f, e) : 1f + 0.015f * Mathf.Sin(t * 3f + atraso * 10f));
            }
            public void Sair(float k)
            {
                if (r == null) return;
                r.anchoredPosition = Vector2.Lerp(fim, fim + (fim - new Vector2(960, -540)).normalized * 900f, k * k);
            }
        }

        List<Cartao> MontarCartoes()
        {
            var l = new List<Cartao>();
            bool dois = pista.KartJogador2 != null;
            string cena = UnityEngine.SceneManagement.SceneManager.GetActiveScene().name;
            var mapa = ITMMapas.Lista[ITMMapas.Indice(cena)];

            // faixa do topo: modo e mapa
            string modo = ITMModo.Nomes[(int)ITMModo.Atual];
            
            if (ITMModo.Atual == ITMModo.Modo.Serie && ITMModo.SerieAtiva) modo = "SÉRIE · CORRIDA " + (ITMModo.SerieCorrida + 1) + " · " + ITMModo.SerieVitorias[1] + " - " + ITMModo.SerieVitorias[2];
            if (ITMOnline.EmCorrida) modo = "ONLINE · " + ITMOnline.Jogadores.Count + " JOGADORES · " + (ITMOnline.RegrasCorrida.tudoLiberado ? "TUDO LIBERADO" : "O MEU JOGO") + (ITMOnline.RegrasCorrida.igualar ? " · VELOCIDADE IGUAL" : " · O TEU KART: " + KmhOnline() + " km/h");
            else if (!ITMModo.ContraRelogio) modo += " · " + ITMDificuldade.Nomes[ITMDificuldade.Atual];   // V2.1o: sem o "150 km/h" (os karts andam à velocidade do kart da garagem)
            var topo = ITMUI.Txt(palco, "Modo", modo, 40, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(topo.rectTransform, 960, 60, 1800, 60);
            ITMUI.Contorno(topo, ITMUI.AzulEscuro, 3);
            var tMapa = ITMUI.Txt(palco, "Mapa", mapa.nome, 64, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(tMapa.rectTransform, 960, 125, 1800, 80);
            ITMUI.Contorno(tMapa, ITMUI.AzulEscuro, 4);
            l.Add(new Cartao { r = topo.rectTransform, fim = topo.rectTransform.anchoredPosition, ini = topo.rectTransform.anchoredPosition + new Vector2(0, 200), atraso = 0f });
            l.Add(new Cartao { r = tMapa.rectTransform, fim = tMapa.rectTransform.anchoredPosition, ini = tMapa.rectTransform.anchoredPosition + new Vector2(0, 260), atraso = 0.05f });

            int id1 = Mathf.Clamp(ITMOnline.PilotoLocal(PlayerPrefs.GetInt("ITM_Piloto", 0)), 0, ITMElenco.Total - 1);
            if (!dois)
            {
                l.Add(CartaoJogador(1, id1, 430, 560, 1f, -900f));
                if (ITMModo.ContraRelogio) l.Add(PainelContraRelogio(cena));
                else
                {
                    var vs = VS(1000, 560);
                    l.Add(vs);
                    l.Add(Adversarios(1520, 560, 2));
                }
            }
            else
            {
                int id2 = Mathf.Clamp(PlayerPrefs.GetInt(ITMMultijogador.ChavePiloto2, 0), 0, ITMElenco.Total - 1);
                l.Add(CartaoJogador(1, id1, 420, 520, 0.95f, -900f));
                l.Add(CartaoJogador(2, id2, 1500, 520, 0.95f, 900f));
                l.Add(VS(960, 470));
                l.Add(Adversarios(960, 930, 1));
            }
            return l;
        }

        static string TituloDe(int jogador, int id)
        {
            string t = ITMProgresso.TextoTitulo(ITMProgresso.Titulo(jogador));
            if (string.IsNullOrEmpty(t) && ITMMaestria.Nivel(id) >= 2) t = ITMMaestria.Titulo(id);
            return t;
        }
        // V2.2b: a velocidade de ponta real do meu kart nesta corrida (para se ver que os karts têm stats diferentes)
        static int KmhOnline()
        {
            float k, a, v, f;
            ITMOnline.StatsLocais(ITMPista.Atual != null && ITMPista.Atual.fimIdx > 0, out k, out a, out v, out f);
            return Mathf.RoundToInt(k);
        }


        Cartao CartaoJogador(int jogador, int id, float cx, float cy, float esc, float de)
        {
            var g = ITMUI.Novo(palco, "Cartao J" + jogador);
            ITMUI.PosC(g, cx, cy, 10, 10);
            int v = ITMOnline.EmCorrida && jogador == 1 ? ITMOnline.VarianteLocal(0) : ITMVariantes.Escolhida(id);
            float w = 380 * esc, h = w * 512f / 420f;
            var brilho = ITMUI.Img(g, "Brilho", "Sprites/circulo", v == ITMVariantes.Ouro ? new Color(1f, 0.8f, 0.2f, 0.35f) : new Color(1f, 1f, 1f, 0.12f));
            ITMUI.Local(brilho.rectTransform, 0, 30, w * 1.6f, w * 1.6f);
            var carta = ITMUI.Img(g, "Carta", ITMVariantes.Carta(id, v), Color.white);
            if (carta.sprite == null) carta.sprite = ITMUI.Spr(ITMVariantes.Carta(id, 0));
            if (v == ITMVariantes.Ouro) ITMBrilhoCarta.Por(carta);   // v0.9p
            ITMUI.Local(carta.rectTransform, 0, 40, w, h);
            ITMUI.Sombra(carta, new Color(0, 0, 0, 0.6f), 8);
            var faixa = ITMUI.Img(g, "Faixa", "Sprites/painel", jogador == 2 ? ITMUI.AzulTurbo : ITMUI.Laranja);
            ITMUI.Local(faixa.rectTransform, 0, 40 - h * 0.5f - 46, w + 60, 96);
            faixa.pixelsPerUnitMultiplier = 2f;
            var nome = ITMUI.Txt(faixa.transform, "Nome", ITMProgresso.Nome(jogador), 44, jogador == 2 ? Color.white : ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            ITMUI.Local(nome.rectTransform, 0, 14, w + 40, 54);
            string tit = TituloDe(jogador, id);
            var tTit = ITMUI.Txt(faixa.transform, "Titulo", tit.Length > 0 ? "« " + tit + " »" : ITMElenco.Nomes[id].ToUpperInvariant(), 24, jogador == 2 ? ITMUI.Amarelo : ITMUI.Azul, TextAnchor.MiddleCenter);
            ITMUI.Local(tTit.rectTransform, 0, -24, w + 40, 34);
            tTit.resizeTextForBestFit = true; tTit.resizeTextMinSize = 12; tTit.resizeTextMaxSize = 24;
            nome.resizeTextForBestFit = true; nome.resizeTextMinSize = 16; nome.resizeTextMaxSize = 44;
            if (ITMProgresso.Brilhante(ITMProgresso.Titulo(jogador))) tTit.gameObject.AddComponent<ITMArcoIris>();
            var corFama = ITMProgresso.CorTitulo(ITMProgresso.Titulo(jogador));
            if (corFama.HasValue) { tTit.color = corFama.Value; ITMUI.Contorno(tTit, ITMUI.AzulEscuro, 2); }
            if (v != ITMVariantes.Normal)
            {
                var sv = ITMUI.Txt(g, "Variante", ITMVariantes.Nome(id, v), 26, v == ITMVariantes.Ouro ? ITMUI.Amarelo : Color.white, TextAnchor.MiddleCenter);
                ITMUI.Local(sv.rectTransform, 0, 40 + h * 0.5f + 22, w, 36);
                ITMUI.Contorno(sv, ITMUI.AzulEscuro, 2);
            }
            var c = new Cartao { r = g, fim = g.anchoredPosition, ini = g.anchoredPosition + new Vector2(de, 0), atraso = 0.1f };
            return c;
        }

        Cartao VS(float cx, float cy)
        {
            var t = ITMUI.Txt(palco, "VS", "VS", 150, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(t.rectTransform, cx, cy, 300, 200);
            ITMUI.Contorno(t, ITMUI.Vermelho, 6);
            ITMUI.Sombra(t, ITMUI.AzulEscuro, 8);
            return new Cartao { r = t.rectTransform, fim = t.rectTransform.anchoredPosition, ini = t.rectTransform.anchoredPosition + new Vector2(0, -400), atraso = 0.35f };
        }

        // cartas pequenas dos bots (2 colunas à direita, ou uma fila em baixo com 2 jogadores)
        Cartao Adversarios(float cx, float cy, int colunas)
        {
            var g = ITMUI.Novo(palco, "Adversarios");
            ITMUI.PosC(g, cx, cy, 10, 10);
            var ids = new List<int>();
            var nomes = new List<string>(); var cartas = new List<string>();   // V2.2 ONLINE: os amigos aparecem com o nome deles e a versão escolhida
            foreach (var k in pista.Classificacao())
            {
                if (ITMEventos.Jogador(k) > 0) continue;
                int pid = ITMPista.PilotoDe(k);
                var rem = k.GetComponent<ITMRemoto>();
                ids.Add(rem != null ? rem.piloto : pid);
                nomes.Add(rem != null ? rem.nome : null);
                cartas.Add(rem != null ? ITMVariantes.Carta(Mathf.Clamp(rem.piloto, 0, ITMElenco.Total - 1), rem.variante) : null);
            }
            int n = ids.Count;
            float w = colunas == 1 ? 120f : 190f, h = w * 512f / 420f;
            int cols = colunas == 1 ? Mathf.Max(1, n) : 2;
            int linhas = Mathf.CeilToInt(n / (float)cols);
            for (int i = 0; i < n; i++)
            {
                int c = i % cols, r = i / cols;
                float x = (c - (cols - 1) * 0.5f) * (w + 24f);
                float y = ((linhas - 1) * 0.5f - r) * (h + 60f);
                int id = ids[i];
                var carta = ITMUI.Img(g, "Bot", cartas[i] ?? (id >= 0 ? "Cartas/" + id.ToString("00") + "_" + ITMElenco.Ficheiros[id] : null), id >= 0 ? Color.white : ITMUI.Azul);
                ITMUI.Local(carta.rectTransform, x, y + 14, w, h);
                ITMUI.Sombra(carta, new Color(0, 0, 0, 0.5f), 5);
                var nome = ITMUI.Txt(g, "Nome", nomes[i] ?? (id >= 0 ? ITMElenco.Nomes[id].ToUpperInvariant() : "BOT"), colunas == 1 ? 18 : 22, Color.white, TextAnchor.MiddleCenter);
                ITMUI.Local(nome.rectTransform, x, y + 14 - h * 0.5f - 18, w + 18, 30);
                nome.resizeTextForBestFit = true; nome.resizeTextMinSize = 10; nome.resizeTextMaxSize = colunas == 1 ? 18 : 22;
                ITMUI.Contorno(nome, ITMUI.AzulEscuro, 2);
            }
            return new Cartao { r = g, fim = g.anchoredPosition, ini = g.anchoredPosition + new Vector2(colunas == 1 ? 0 : 900, colunas == 1 ? -500 : 0), atraso = 0.25f };
        }

        Cartao PainelContraRelogio(string cena)
        {
            var p = ITMUI.Img(palco, "ContraRelogio", "Sprites/painel", new Color(0.071f, 0.078f, 0.165f, 0.9f));
            ITMUI.PosC(p.rectTransform, 1330, 560, 820, 640);
            p.pixelsPerUnitMultiplier = 1.5f;
            var mold = ITMUI.Img(p.transform, "Moldura", "Sprites/moldura", ITMUI.Hex("7FE7FF"));
            ITMUI.Encher(mold.rectTransform);
            var tt = ITMUI.Txt(p.transform, "T", "CONTRA-RELÓGIO", 54, ITMUI.Hex("7FE7FF"), TextAnchor.MiddleCenter);
            ITMUI.Local(tt.rectTransform, 0, 250, 760, 70);
            ITMUI.Contorno(tt, ITMUI.AzulEscuro, 3);
            var recs = ITMContraRelogio.Recordes(cena);
            string s = recs.Count > 0 ? "RECORDE: <color=#FFD23F>" + ITMProgresso.Tempo(recs[0].tempo) + "</color> (" + recs[0].nome + ")\n<size=26>o fantasma do recorde corre contigo</size>\n\n"
                                      : "Ainda não há recorde neste mapa.\n<size=26>a tua volta fica gravada como fantasma</size>\n\n";
            for (int m = 4; m >= 1; m--)
                s += "<color=#" + ITMContraRelogio.CoresMedalha[m] + ">" + ITMContraRelogio.NomesMedalha[m] + "</color>  " + ITMProgresso.Tempo(ITMContraRelogio.TempoMedalha(pista, m)) + "\n";
            s += "\n<size=26>tens 3 TURBOS (E) · SHIFT = mini-turbos</size>";
            var corpo = ITMUI.Txt(p.transform, "Corpo", s, 34, Color.white, TextAnchor.UpperCenter);
            ITMUI.Local(corpo.rectTransform, 0, -40, 760, 460);
            corpo.lineSpacing = 1.05f;
            return new Cartao { r = p.rectTransform, fim = p.rectTransform.anchoredPosition, ini = p.rectTransform.anchoredPosition + new Vector2(900, 0), atraso = 0.25f };
        }
    }
}
