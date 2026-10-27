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
    //  2. contagem 3 - 2 - 1 - PARTIR! (acelera na zona VERDE da barra para um ARRANQUE PERFEITO;
    //     se acelerares logo no 3, o motor afoga).
    // No contra-relógio aparecem o recorde, as medalhas e o fantasma.
    public class ITMIntroCorrida : MonoBehaviour
    {
        public ITMPista pista;
        RectTransform palco;
        Image escuro;
        readonly float[] carregouEm = { -1f, -1f, -1f };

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
                grav = pista.KartJogador.gameObject.AddComponent<ITMGravador>();
                grav.kart = pista.KartJogador;
                grav.gravacao.kart = PlayerPrefs.GetString(ITMKarts.Chave, ITMLoja.KartGratis);
                int id = PlayerPrefs.GetInt("ITM_Piloto", 0);
                grav.gravacao.piloto = id;
                grav.gravacao.variante = ITMVariantes.Escolhida(id);
            }

            Canvas cv;
            palco = ITMUI.NovoCanvas("UI Intro", 40, out cv);
            escuro = ITMUI.Img(cv.transform, "Escurecer", null, new Color(0.04f, 0.03f, 0.16f, 0.78f));
            ITMUI.Encher(escuro.rectTransform);
            escuro.rectTransform.SetAsFirstSibling();

            var cartoes = MontarCartoes();
            // entrar
            float t = 0f;
            while (t < 4.8f)
            {
                t += Time.deltaTime;
                foreach (var c in cartoes) c.Animar(t);
                if (t > 1f && (Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.Escape) || Input.GetKeyDown(KeyCode.KeypadEnter))) break;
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

            // ------------------------------------------------ 3 - 2 - 1 - PARTIR!
            var num = ITMUI.Txt(palco, "Contagem", "", 260, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(num.rectTransform, 960, 430, 1400, 360);
            ITMUI.Contorno(num, ITMUI.AzulEscuro, 10);
            var dica = ITMUI.Txt(palco, "Dica", "acelera quando o cursor estiver na zona VERDE", 32, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(dica.rectTransform, 960, 650, 1400, 50);
            ITMUI.Contorno(dica, ITMUI.AzulEscuro, 3);
            // barra do arranque: o cursor anda de 0 a 3 s; a zona verde é a janela do ARRANQUE PERFEITO
            const float BarraL = 720f;
            var barra = ITMUI.Img(dica.transform.parent, "BarraArranque", "Sprites/painel", new Color(0.08f, 0.08f, 0.2f, 0.85f));
            ITMUI.PosC(barra.rectTransform, 960, 712, BarraL + 16, 44);
            var afogar = ITMUI.Img(barra.transform, "Afogar", null, new Color(0.9f, 0.2f, 0.25f, 0.85f));
            ITMUI.Local(afogar.rectTransform, -BarraL * 0.5f + BarraL * (JanelaAfogar / 3f) * 0.5f, 0, BarraL * (JanelaAfogar / 3f), 26);
            var verde = ITMUI.Img(barra.transform, "Perfeito", null, new Color(0.2f, 0.95f, 0.35f, 0.95f));
            ITMUI.Local(verde.rectTransform, -BarraL * 0.5f + BarraL * ((JanelaIni + JanelaFim) / 6f), 0, BarraL * ((JanelaFim - JanelaIni) / 3f), 30);
            var cursor = ITMUI.Img(barra.transform, "Cursor", null, Color.white);
            ITMUI.Local(cursor.rectTransform, -BarraL * 0.5f, 0, 8, 46);
            var marcas = new Image[3];
            var resultado = ITMUI.Txt(barra.transform, "Resultado", "", 30, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(resultado.rectTransform, 0, -46, 900, 40);
            ITMUI.Contorno(resultado, ITMUI.AzulEscuro, 3);
            float t0 = Time.time;
            int mostrado = -1;
            while (Time.time - t0 < 3f)
            {
                float tt = Time.time - t0;
                int n = 3 - Mathf.FloorToInt(tt);
                if (n != mostrado) { mostrado = n; num.text = n.ToString(); ITMSons.Contagem(false); }
                float frac = tt - Mathf.Floor(tt);
                num.rectTransform.localScale = Vector3.one * (1.5f - 0.5f * Mathf.Clamp01(frac * 4f));
                num.color = new Color(ITMUI.Amarelo.r, ITMUI.Amarelo.g, ITMUI.Amarelo.b, 1f - Mathf.Clamp01((frac - 0.75f) * 4f));
                cursor.rectTransform.anchoredPosition = new Vector2(-BarraL * 0.5f + BarraL * Mathf.Clamp01(tt / 3f), 0f);
                for (int j = 1; j <= 2; j++)
                {
                    if (j == 2 && pista.KartJogador2 == null) continue;
                    bool a = ITMConducao.BotaoAcelerar(j);
                    if (a && carregouEm[j] < 0f)
                    {
                        carregouEm[j] = tt;
                        int r = Resultado(tt);
                        Color cm = r == 1 ? new Color(0.2f, 1f, 0.4f) : r == -1 ? new Color(1f, 0.25f, 0.3f) : ITMUI.Amarelo;
                        if (marcas[j] == null) marcas[j] = ITMUI.Img(barra.transform, "Marca" + j, null, cm);
                        marcas[j].color = cm;
                        ITMUI.Local(marcas[j].rectTransform, -BarraL * 0.5f + BarraL * Mathf.Clamp01(tt / 3f), j == 1 ? 26 : -26, 14, 14);
                        string q = r == 1 ? "PERFEITO!" : r == -1 ? "CEDO DEMAIS: MOTOR AFOGADO" : tt < JanelaIni ? "um pouco cedo" : "um pouco tarde";
                        string quem = pista.KartJogador2 != null ? "J" + j + ": " : "";
                        resultado.text = quem + q;
                        resultado.color = cm;
                    }
                    else if (!a && carregouEm[j] >= 0f)
                    {
                        // largou: pode tentar outra vez (só conta a última vez que carregou)
                        carregouEm[j] = -1f;
                        if (marcas[j] != null) marcas[j].color = new Color(1f, 1f, 1f, 0.3f);
                    }
                }
                yield return null;
            }
            Destroy(barra.gameObject);

            // PARTIR!
            pista.Comecar();
            if (!ITMProgresso.Flag("dica_v04"))
            {
                ITMProgresso.Marcar("dica_v04");
                ITMAvisos.Mostrar("NOVO: SHIFT = DERRAPAR · ESPAÇO = SALTAR", "Segura o SHIFT a virar e larga para o MINI-TURBO · o item é no E", ITMUI.Hex("7FE7FF"));
            }
            Arranques();
            if (grav != null) grav.Comecar();
            if (ITMModo.ContraRelogio && pista.KartJogador != null)
            {
                var it = pista.KartJogador.GetComponent<ITMItens>();
                if (it != null) it.Receber(ITMItens.Item.TriploTurbo);
            }
            num.text = "PARTIR!";
            num.color = ITMUI.Amarelo;
            Destroy(dica.gameObject);
            ITMSons.Contagem(true);
            float g = 0f;
            while (g < 0.8f)
            {
                g += Time.deltaTime;
                num.rectTransform.localScale = Vector3.one * (1f + g * 0.6f);
                num.color = new Color(ITMUI.Amarelo.r, ITMUI.Amarelo.g, ITMUI.Amarelo.b, 1f - g / 0.8f);
                yield return null;
            }
            Destroy(cv.gameObject);
        }

        // janela do arranque (segundos desde o "3"): antes de 1,0 afoga; 1,9-2,25 é perfeito (antes era 1,6-2,65: fácil demais)
        const float JanelaAfogar = 1f, JanelaIni = 1.9f, JanelaFim = 2.25f;
        static int Resultado(float p)
        {
            if (p < JanelaAfogar) return -1;
            if (p >= JanelaIni && p <= JanelaFim) return 1;
            return 0;
        }

        void Arranques()
        {
            int dif = ITMDificuldade.Atual;
            foreach (var k in FindObjectsOfType<ArcadeKart>())
            {
                var c = k.GetComponent<ITMConducao>();
                if (c == null) continue;
                int j = ITMEventos.Jogador(k);
                if (j > 0)
                {
                    float p = carregouEm[j];
                    c.Arranque(p < 0f ? 0 : Resultado(p));
                }
                else if (Random.value < 0.15f + dif * 0.15f) c.Arranque(2);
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
            if (ITMModo.EmTaca) modo = ITMTacas.Lista[ITMModo.Taca].nome + " · CORRIDA " + (ITMModo.CorridaTaca + 1) + "/4";
            if (ITMModo.Atual == ITMModo.Modo.Serie && ITMModo.SerieAtiva) modo = "SÉRIE · CORRIDA " + (ITMModo.SerieCorrida + 1) + " · " + ITMModo.SerieVitorias[1] + " - " + ITMModo.SerieVitorias[2];
            if (!ITMModo.ContraRelogio) modo += " · " + ITMDificuldade.Nomes[ITMDificuldade.Atual];
            var topo = ITMUI.Txt(palco, "Modo", modo, 40, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(topo.rectTransform, 960, 60, 1800, 60);
            ITMUI.Contorno(topo, ITMUI.AzulEscuro, 3);
            var tMapa = ITMUI.Txt(palco, "Mapa", mapa.nome, 64, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(tMapa.rectTransform, 960, 125, 1800, 80);
            ITMUI.Contorno(tMapa, ITMUI.AzulEscuro, 4);
            l.Add(new Cartao { r = topo.rectTransform, fim = topo.rectTransform.anchoredPosition, ini = topo.rectTransform.anchoredPosition + new Vector2(0, 200), atraso = 0f });
            l.Add(new Cartao { r = tMapa.rectTransform, fim = tMapa.rectTransform.anchoredPosition, ini = tMapa.rectTransform.anchoredPosition + new Vector2(0, 260), atraso = 0.05f });

            int id1 = Mathf.Clamp(PlayerPrefs.GetInt("ITM_Piloto", 0), 0, ITMElenco.Total - 1);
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

        Cartao CartaoJogador(int jogador, int id, float cx, float cy, float esc, float de)
        {
            var g = ITMUI.Novo(palco, "Cartao J" + jogador);
            ITMUI.PosC(g, cx, cy, 10, 10);
            int v = ITMVariantes.Escolhida(id);
            float w = 380 * esc, h = w * 512f / 420f;
            var brilho = ITMUI.Img(g, "Brilho", "Sprites/circulo", v == ITMVariantes.Ouro ? new Color(1f, 0.8f, 0.2f, 0.35f) : new Color(1f, 1f, 1f, 0.12f));
            ITMUI.Local(brilho.rectTransform, 0, 30, w * 1.6f, w * 1.6f);
            var carta = ITMUI.Img(g, "Carta", ITMVariantes.Carta(id, v), Color.white);
            if (carta.sprite == null) carta.sprite = ITMUI.Spr(ITMVariantes.Carta(id, 0));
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
            foreach (var k in pista.Classificacao())
            {
                if (ITMEventos.Jogador(k) > 0) continue;
                ids.Add(ITMPista.PilotoDe(k));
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
                var carta = ITMUI.Img(g, "Bot", id >= 0 ? "Cartas/" + id.ToString("00") + "_" + ITMElenco.Ficheiros[id] : null, id >= 0 ? Color.white : ITMUI.Azul);
                ITMUI.Local(carta.rectTransform, x, y + 14, w, h);
                ITMUI.Sombra(carta, new Color(0, 0, 0, 0.5f), 5);
                var nome = ITMUI.Txt(g, "Nome", id >= 0 ? ITMElenco.Nomes[id].ToUpperInvariant() : "BOT", colunas == 1 ? 18 : 22, Color.white, TextAnchor.MiddleCenter);
                ITMUI.Local(nome.rectTransform, x, y + 14 - h * 0.5f - 18, w + 18, 30);
                nome.resizeTextForBestFit = true; nome.resizeTextMinSize = 10; nome.resizeTextMaxSize = colunas == 1 ? 18 : 22;
                ITMUI.Contorno(nome, ITMUI.AzulEscuro, 2);
            }
            return new Cartao { r = g, fim = g.anchoredPosition, ini = g.anchoredPosition + new Vector2(colunas == 1 ? 0 : 900, colunas == 1 ? -500 : 0), atraso = 0.25f };
        }

        Cartao PainelContraRelogio(string cena)
        {
            var p = ITMUI.Img(palco, "ContraRelogio", "Sprites/painel", new Color(0.07f, 0.09f, 0.29f, 0.9f));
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
