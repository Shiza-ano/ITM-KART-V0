using System.Collections;
using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace ITMJogo
{
    // Ecrã de escolha (desenho do Canva), em três passos:
    //  1. PILOTO: cartas das personagens (5x3 por página) e, à esquerda, a personagem em 3D a rodar.
    //     A seta na carta escolhida troca a VERSÃO (normal, prateada, dourada).
    //  2. KART:   grelha com os karts; a seta no kart escolhido troca para a PINTURA DOURADA.
    //  3. PARTIDA: modo de jogo (corrida livre, taça, contra-relógio, série), dificuldade e mapa
    //     (ou taça); botão MAPA AO CALHAS.
    // Pilotos, versões prateadas e karts compram-se com moedas (ITMLoja).
    public class ITMSelecaoPersonagem : MonoBehaviour
    {
        public const string Cena = "ITM_SelecaoPersonagem";
        // vindo do fim da corrida ("OUTRO MAPA"): abre logo no passo PARTIDA
        public static bool ComecarNaPartida;
        [Tooltip("Mapa escolhido por defeito")]
        public string pista = "ITM_Favela";

        // grelha das personagens (cartões ao alto): 15 por página (5 x 3), com setas para mudar de página
        const int ColsP = 5, PorPaginaP = 15, LinhasP = 3;
        const float GrelhaX0 = 669, GrelhaY0 = 38, GrelhaW = 1141, GrelhaH = 796;
        const float CartaGapX = 24f;
        static float CartaW { get { return (GrelhaW - (ColsP - 1) * CartaGapX) / ColsP; } }
        static float CartaH { get { return CartaW * 512f / 420f; } }
        static float CartaGapY { get { return Mathf.Min(24f, (GrelhaH - LinhasP * CartaH) / (LinhasP - 1)); } }
        static float CartaX0 { get { return GrelhaX0; } }
        static float CartaY0 { get { return GrelhaY0 + (GrelhaH - LinhasP * CartaH - (LinhasP - 1) * CartaGapY) * 0.5f; } }
        // grelha dos karts e dos mapas (retângulos do desenho original)
        const int PorPagina = 12, Cols = 3;
        static readonly float[] ColX = { 669, 1068, 1467 };
        static readonly float[] RowY = { 38, 246, 455, 663 };
        const float TileW = 343, TileH = 171;

        public static readonly string[] Descricoes =
        {
            "O original. Bom em tudo e sempre com estilo.",
            "Faixa preta nas curvas. Não larga a pista.",
            "Versão robô: blindado, pesado e barulhento.",
            "Algo correu mal na oficina da escola...",
            "Brilha no escuro. Lenda da 6.ª noite.",
            "A mascote do ITM agarrada ao volante.",
            "O Dino com upgrade de metal.",
            "Orgulho, cor e muita velocidade.",
            "Membro fiel da Team Dino.",
            "Da Team Magma. Quente nas retas.",
            "Estiloso dentro e fora da pista.",
            "Cabelo ao vento, barba feita e pé no acelerador.",
            "Casaco de cabedal e zero medo das curvas.",
            "Um kaiju de lava. Ninguém o ultrapassa.",
            "Literalmente um PNG. Ainda tem o fundo transparente.",
            "A diretora de curso do ITM. Ninguém lhe escapa nas curvas.",
            "Especialidade do Porto: molho picante e travagem a fundo.",
            "Veste um saco do lixo. As moscas seguem-no para todo o lado.",
            "Buzzcut loiro e pé pesado no acelerador.",
            "O Santos depois de um ano de ginásio. Só pensa em proteína.",
            "Calmo, simpático e sempre um passo à frente nas curvas.",
            "Ninguém sabe de onde veio. Só se vê a aura roxa a passar.",
            "Direto do Rio, de chinelo e fio de ouro.",
            "Boné em cima da cabeça, fato de treino e muita lábia.",
            "O João depois de um banho a sério. Tão limpo que ganhou asas e auréola.",
            "Sorriso enigmático, olhar de quem já sabe a tua próxima curva.",
            "Dragão azul lendário. Deixa um rasto de aura azul por onde passa.",
            "Gavião preto e branco, de olho afiado e aura de bancada.",
            "Panadinha por fora, frango com catupiry por dentro.",
            "A versão feminina do Paulo. Mesmo estilo, mais caracóis.",
        };

        public static bool Bloqueado(int id) { return !ITMLoja.PilotoDesbloqueado(id); }

        enum Passo { Piloto, Kart, Mapa }
        Passo passo = Passo.Piloto;

        int total, piloto, kart, mapa, paginaK, paginaM, paginaP, taca;
        int[] varSel;                 // versão mostrada em cada carta (normal / prateada / dourada)
        int varKart;                  // 0 normal, 1 pintura dourada
        Button btVariante, btVarKart, btAleatorio;
        Text tVariante, tVarKart, tModoJog;
        readonly List<Image> imgsCartas = new List<Image>();
        readonly List<Button> botoesModo = new List<Button>();
        readonly List<ITMModo.Modo> modosBotoes = new List<ITMModo.Modo>();
        RectTransform grelhaT, painelSerie;
        readonly List<Image> moldurasT = new List<Image>();
        Text tMelhorDe, tHandicap;
        int melhorDe = 3;
        // multijogador local: quem está a escolher (1 ou 2) e as escolhas do jogador 1
        int jog = 1, piloto1, kart1;
        Text tPremio, tDif;
        RectTransform painelDif;
        readonly List<Button> botoesDif = new List<Button>();
        bool DoisJogadores { get { return ITMMultijogador.Ativo; } }
        readonly List<RectTransform> paginasP = new List<RectTransform>();
        int PaginasP { get { return Mathf.Max(1, (total + PorPaginaP - 1) / PorPaginaP); } }
        readonly List<RectTransform> paginasM = new List<RectTransform>();
        List<ITMKarts.Opcao> karts;

        RectTransform palco, grelhaP, grelhaK, grelhaM, vista;
        Text nome, descricao, textoPagina, aviso, passos, tCarteira;
        Image fotoMapa, molduraFoto;
        float avisoT;
        Button principal, setaEsq, setaDir;

        readonly List<Image> moldurasP = new List<Image>();
        readonly List<GameObject> bloqP = new List<GameObject>();
        readonly List<Image> selosK = new List<Image>();
        readonly List<Text> textosSeloK = new List<Text>(), precosK = new List<Text>();
        readonly List<Button> tilesK = new List<Button>();
        readonly List<RawImage> fotosK = new List<RawImage>();
        readonly List<Image> moldurasK = new List<Image>();
        readonly List<Image> marcasITM = new List<Image>();
        readonly List<GameObject> bloqK = new List<GameObject>();
        readonly List<Image> moldurasM = new List<Image>();

        // estúdio 3D
        Transform estudio, suporte, estudioMini;
        Camera camEstudio, camMini;
        RenderTexture rt;
        readonly List<RenderTexture> miniaturas = new List<RenderTexture>();
        float rodar, arrasto;
        int geracao;
        bool miniaturasFeitas;

        void Start()
        {
            Time.timeScale = 1f;
            ITMDesbloqueios.Verificar();
            total = ITMElenco.Total;
            karts = ITMKarts.Opcoes;
            piloto = Mathf.Clamp(PlayerPrefs.GetInt("ITM_Piloto", 0), 0, total - 1);
            if (Bloqueado(piloto)) piloto = ITMLoja.PilotoGratis;
            kart = karts.Count > 0 ? ITMKarts.IndiceEscolhido() : 0;
            if (karts.Count > 0 && !ITMLoja.KartDesbloqueado(karts[kart].chave)) kart = IndiceKart(ITMLoja.KartGratis);
            paginaK = kart / PorPagina;
            mapa = ITMMapas.Indice(PlayerPrefs.GetString("ITM_Mapa", pista));
            taca = Mathf.Clamp(PlayerPrefs.GetInt("ITM_TacaEscolhida", 0), 0, ITMTacas.Lista.Length - 1);
            varSel = new int[total];
            for (int i = 0; i < total; i++) varSel[i] = ITMVariantes.Escolhida(i);
            varKart = ITMVariantes.VarianteKart(1);
            ITMModo.Terminar(); // uma taça ou série que estivesse a meio acaba aqui

            CriarEstudio();
            CriarUI();
            bool partida = ComecarNaPartida;
            ComecarNaPartida = false;
            // v0.9o: 2 jogadores também usa a garagem (uma vez para cada jogador) e depois o ecrã novo dos mapas
            if (DoisJogadores) { MudarPasso(Passo.Mapa); if (partida) AbrirMapas(); else AbrirGaragem(); return; }
            // v0.9g FASE DE TESTE: no singleplayer, a garagem escolhe o piloto e o kart; depois seguem os mapas
            MudarPasso(Passo.Mapa);
            if (AbrirTacaAoEntrar >= 0) { int t = AbrirTacaAoEntrar; AbrirTacaAoEntrar = -1; AbrirTaca(t); }
            else if (!partida) AbrirGaragem(); else AbrirMapas();
        }

        // v0.9m: garagem -> ecrã novo de mapas (ITMEscolhaMapa) -> corrida. "Voltar" nos mapas reabre a garagem.
        void AbrirGaragem()
        {
            ITMGaragemTeste.Abrir(p =>
            {
                piloto = Mathf.Clamp(p, 0, total - 1);
                if (karts.Count > 0) kart = IndiceKart(ITMLoja.KartGratis);
                GuardarEscolhas();
                if (DoisJogadores) AbrirGaragem2(); else AbrirMapas();
            });
        }

        // v0.9o: garagem do jogador 2 (voltar = garagem do jogador 1)
        void AbrirGaragem2()
        {
            ITMGaragemTeste.AbrirJogador2(p2 =>
            {
                PlayerPrefs.SetInt(ITMMultijogador.ChavePiloto2, Mathf.Clamp(p2, 0, total - 1));
                PlayerPrefs.SetString(ITMMultijogador.ChaveKart2, ITMLoja.KartGratis);   // chassis do kart (o modelo vem da garagem)
                PlayerPrefs.Save();
                AbrirMapas();
            }, AbrirGaragem);
        }

        void AbrirMapas()
        {
            MudarPasso(Passo.Mapa);
            ITMEscolhaMapa.Abrir(mapa, i =>
            {
                int m = ITMEscolhaMapa.ModoEscolhido;
                if (m == 4) { AbrirTaca(ITMTacasAB.IndiceDe(ITMMapas.Lista[i].cena)); return; }
                ITMTacasAB.EventoAtivo = -1;
                ITMModo.Atual = m == 2 ? ITMModo.Modo.ContraRelogio : m == 3 ? ITMModo.Modo.Fruta : ITMModo.Modo.Corrida;
                EscolherMapa(i, false);
                Iniciar();
            }, DoisJogadores ? (System.Action)AbrirGaragem2 : AbrirGaragem);
        }

        // v0.9n TAÇAS: janela com os 5 eventos da taça (um de cada modo + o boss); voltar = ecrã dos mapas
        public static int AbrirTacaAoEntrar = -1;
        void AbrirTaca(int t)
        {
            MudarPasso(Passo.Mapa);
            ITMJanelaTaca.Abrir(Mathf.Max(0, t), (cena, modo) =>
            {
                ITMModo.Atual = modo;
                EscolherMapa(ITMMapas.Indice(cena), false);
                Iniciar();
            }, AbrirMapas);
        }

        int IndiceKart(string chave)
        {
            for (int i = 0; i < karts.Count; i++) if (karts[i].chave == chave) return i;
            return 0;
        }

        // ------------------------------------------------------------ interface
        void CriarUI()
        {
            Canvas cv;
            palco = ITMUI.NovoCanvas("UI Selecao", 0, out cv);
            ITMUI.Fundo(cv.transform, "Fundos/fundo_selecao", Color.white);

            var pn = ITMUI.Img(palco, "PainelNome", "Sprites/painel", ITMUI.Laranja);
            ITMUI.Pos(pn.rectTransform, 75, 38, 578, 138);
            pn.pixelsPerUnitMultiplier = 1.4f;
            SombraPainel(pn);
            nome = ITMUI.Txt(pn.transform, "Nome", "", 50, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            ITMUI.Encher(nome.rectTransform);
            nome.rectTransform.offsetMin = new Vector2(20, 6); nome.rectTransform.offsetMax = new Vector2(-20, -6);
            nome.resizeTextForBestFit = true; nome.resizeTextMinSize = 16; nome.resizeTextMaxSize = 50;

            var pg = ITMUI.Img(palco, "PainelPreview", "Sprites/painel", ITMUI.Laranja);
            ITMUI.Pos(pg.rectTransform, 75, 180, 578, 835);
            pg.pixelsPerUnitMultiplier = 1.2f;
            SombraPainel(pg);
            // a personagem / o kart em 3D aparece diretamente sobre o painel (sem fundo)
            vista = ITMUI.Novo(palco, "Vista3D");
            ITMUI.Pos(vista, 85, 188, 568, 698);
            var raw = vista.gameObject.AddComponent<RawImage>();
            raw.texture = rt;
            raw.raycastTarget = true;
            vista.gameObject.AddComponent<ITMArrastar>().aoArrastar = d => { arrasto += d; };

            // foto grande do mapa (só no passo 3)
            molduraFoto = ITMUI.Img(palco, "MolduraFoto", "Sprites/painel", ITMUI.AzulEscuro);
            ITMUI.Pos(molduraFoto.rectTransform, 95, 262, 558, 482);
            molduraFoto.pixelsPerUnitMultiplier = 2.5f;
            fotoMapa = ITMUI.Img(molduraFoto.transform, "Foto", null, Color.white);
            ITMUI.Encher(fotoMapa.rectTransform);
            fotoMapa.rectTransform.offsetMin = new Vector2(6, 6); fotoMapa.rectTransform.offsetMax = new Vector2(-6, -6);

            // dificuldade dos bots (só no passo 3): mais difícil = bots mais rápidos e prémio maior
            painelDif = ITMUI.Novo(palco, "Dificuldade");
            ITMUI.Encher(painelDif);
            tDif = ITMUI.Txt(painelDif, "Titulo", "DIFICULDADE (VELOCIDADE)", 26, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            ITMUI.Pos(tDif.rectTransform, 95, 496, 558, 530);
            for (int d = 0; d < ITMDificuldade.Nomes.Length; d++)
            {
                int dd = d;
                float x0 = 95 + d * 117f;
                var bd = ITMUI.Botao(painelDif, "Dif" + d, "Sprites/pilula", ITMUI.Azul, ITMDificuldade.Nomes[d], 22, Color.white, () => EscolherDificuldade(dd));
                ITMUI.Pos((RectTransform)bd.transform, x0, 538, x0 + 112, 590);
                bd.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 52f;
                var nv = bd.navigation; nv.mode = Navigation.Mode.None; bd.navigation = nv;
                botoesDif.Add(bd);
            }
            tPremio = ITMUI.Txt(painelDif, "Premio", "", 22, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            ITMUI.Pos(tPremio.rectTransform, 95, 600, 558, 640);

            // modo de jogo (só no passo 3)
            var modos = new List<ITMModo.Modo> { ITMModo.Modo.Corrida, ITMModo.Modo.Taca, DoisJogadores ? ITMModo.Modo.Serie : ITMModo.Modo.ContraRelogio };
            string[] rotulos = { "CORRIDA", "TAÇA", DoisJogadores ? "SÉRIE" : "CONTRA-RELÓGIO" };
            // larguras à medida do texto (o CONTRA-RELÓGIO não cabia e partia em duas linhas)
            float[] xs = DoisJogadores ? new[] { 95f, 251f, 407f, 558f } : new[] { 95f, 228f, 342f, 558f };
            for (int m = 0; m < modos.Count; m++)
            {
                var mm = modos[m];
                float x0 = xs[m], x1 = xs[m + 1] - 6f;
                var bm = ITMUI.Botao(painelDif, "Modo" + m, "Sprites/pilula", ITMUI.Azul, rotulos[m], 24, Color.white, () => EscolherModo(mm));
                ITMUI.Pos((RectTransform)bm.transform, x0, 196, x1, 246);
                var tbm = ITMUI.TextoDe(bm);
                tbm.rectTransform.offsetMin = new Vector2(8, 4); tbm.rectTransform.offsetMax = new Vector2(-8, -4);
                ITMUI.UmaLinha(tbm, 24, 14);
                bm.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 50f;
                var nm = bm.navigation; nm.mode = Navigation.Mode.None; bm.navigation = nm;
                botoesModo.Add(bm); modosBotoes.Add(mm);
            }

            // opções da série (2 jogadores): melhor de 3/5 e handicap
            painelSerie = ITMUI.Novo(painelDif, "OpcoesSerie");
            ITMUI.Encher(painelSerie);
            var bMd = ITMUI.Botao(painelSerie, "MelhorDe", "Sprites/pilula", ITMUI.AzulEscuro, "", 22, ITMUI.Amarelo, () => { melhorDe = melhorDe == 3 ? 5 : 3; AtualizarSerie(); });
            ITMUI.Pos((RectTransform)bMd.transform, 95, 648, 320, 694);
            tMelhorDe = ITMUI.TextoDe(bMd);
            var bHc = ITMUI.Botao(painelSerie, "Handicap", "Sprites/pilula", ITMUI.AzulEscuro, "", 22, ITMUI.Amarelo, () => { ITMModo.Handicap = !ITMModo.Handicap; AtualizarSerie(); });
            ITMUI.Pos((RectTransform)bHc.transform, 333, 648, 558, 694);
            tHandicap = ITMUI.TextoDe(bHc);
            foreach (var bs in new[] { bMd, bHc }) { bs.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 46f; var ns = bs.navigation; ns.mode = Navigation.Mode.None; bs.navigation = ns; }
            AtualizarSerie();

            descricao = ITMUI.Txt(palco, "Descricao", "", 30, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            ITMUI.Pos(descricao.rectTransform, 100, 700, 553, 822);
            painelDif.SetAsLastSibling();
            descricao.lineSpacing = 1f;

            // --- grelha das personagens
            grelhaP = ITMUI.Novo(palco, "GrelhaPilotos");
            ITMUI.Encher(grelhaP);
            for (int npp = 0; npp < PaginasP; npp++)
            {
                var paginaPilotos = ITMUI.Novo(grelhaP, "Pagina" + npp);
                ITMUI.Encher(paginaPilotos);
                paginasP.Add(paginaPilotos);
            }
            // as cartas aparecem por classe e raridade (ITMClasses.Ordem); as listas continuam indexadas pelo id
            var cartasP = new Button[total];
            for (int o = 0; o < total; o++)
            {
                int id = ITMClasses.Ordem[o];
                int k = id, slot = o % PorPaginaP;
                float x = CartaX0 + (slot % ColsP) * (CartaW + CartaGapX), y = CartaY0 + (slot / ColsP) * (CartaH + CartaGapY);
                var b = ITMUI.Botao(paginasP[o / PorPaginaP], "Carta" + id, null, Color.white, null, 0, Color.white, () => CarregouPiloto(k));
                cartasP[id] = b;
                ITMUI.Pos((RectTransform)b.transform, x, y, x + CartaW, y + CartaH);
                var sombra = b.GetComponent<Shadow>();
                if (sombra != null) { sombra.effectColor = new Color(0, 0, 0.15f, 0.55f); sombra.effectDistance = new Vector2(5, -7); }
                // (a raridade e o nome já vêm desenhados nas cartas novas)
            }
            for (int id = 0; id < total; id++)
            {
                var im = cartasP[id].GetComponent<Image>();
                imgsCartas.Add(im);
                PintarCarta(id);
            }
            for (int id = 0; id < total; id++)
            {
                var bqp = Bloqueio(cartasP[id].transform, ITMLoja.PrecoDoPiloto(id), 84);
                if (ITMDesbloqueios.Especial(id))
                {
                    // não se compra: ganha-se a jogar (a descrição diz como)
                    var et = bqp.transform.Find("Preco");
                    et.GetComponent<Image>().color = ITMUI.Hex("9B4DFF");
                    et.Find("Moeda").gameObject.SetActive(false);
                    var vt = et.Find("Valor").GetComponent<Text>();
                    vt.text = "ESPECIAL"; vt.color = Color.white;
                    vt.rectTransform.anchoredPosition = Vector2.zero; vt.rectTransform.sizeDelta = new Vector2(140, 44);
                    ITMUI.UmaLinha(vt, 26, 12);
                }
                bloqP.Add(bqp);
                moldurasP.Add(Moldura(cartasP[id].transform));
            }

            // --- grelha dos karts
            grelhaK = ITMUI.Novo(palco, "GrelhaKarts");
            ITMUI.Encher(grelhaK);
            for (int i = 0; i < PorPagina; i++)
            {
                int k = i;
                var b = Tile(grelhaK, "Kart" + i, i, () => CarregouKart(k));
                var foto = ITMUI.Novo(b.transform, "Foto");
                ITMUI.Encher(foto);
                foto.offsetMin = new Vector2(6, 6); foto.offsetMax = new Vector2(-6, -6);
                var raw2 = foto.gameObject.AddComponent<RawImage>();
                raw2.raycastTarget = false;
                var marca = ITMUI.Img(b.transform, "ITM", "Sprites/pilula", ITMUI.Azul);
                var mr = marca.rectTransform;
                mr.anchorMin = mr.anchorMax = new Vector2(0, 1); mr.pivot = new Vector2(0, 1);
                mr.sizeDelta = new Vector2(70, 34); mr.anchoredPosition = new Vector2(10, -10);
                marca.pixelsPerUnitMultiplier = 128f / 34f;
                var mt = ITMUI.Txt(marca.transform, "T", "ITM", 22, ITMUI.Amarelo, TextAnchor.MiddleCenter);
                ITMUI.Encher(mt.rectTransform);
                var seloK = ITMUI.Img(b.transform, "Raridade", "Sprites/pilula", Color.white);
                var sr = seloK.rectTransform;
                sr.anchorMin = sr.anchorMax = new Vector2(1, 1); sr.pivot = new Vector2(1, 1);
                sr.sizeDelta = new Vector2(140, 32); sr.anchoredPosition = new Vector2(-8, -8);
                seloK.pixelsPerUnitMultiplier = 128f / 32f; seloK.raycastTarget = false;
                var st = ITMUI.Txt(seloK.transform, "T", "", 19, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
                ITMUI.Encher(st.rectTransform); st.raycastTarget = false;
                selosK.Add(seloK); textosSeloK.Add(st);
                var bq = Bloqueio(b.transform, 0, 64);
                bloqK.Add(bq);
                precosK.Add(bq.transform.Find("Preco/Valor").GetComponent<Text>());
                tilesK.Add(b); fotosK.Add(raw2); marcasITM.Add(marca); moldurasK.Add(Moldura(b.transform));
            }

            // --- grelha dos mapas
            grelhaM = ITMUI.Novo(palco, "GrelhaMapas");
            ITMUI.Encher(grelhaM);
            for (int np = 0; np < PaginasM; np++)
            {
                var paginaMapas = ITMUI.Novo(grelhaM, "Pagina" + np);
                ITMUI.Encher(paginaMapas);
                paginasM.Add(paginaMapas);
            }
            for (int i = 0; i < ITMMapas.Lista.Length; i++)
            {
                int k = i;
                var m = ITMMapas.Lista[i];
                var b = Tile(paginasM[i / PorPagina], "Mapa" + i, i % PorPagina, () => CarregouMapa(k));
                var foto = ITMUI.Img(b.transform, "Foto", string.IsNullOrEmpty(m.foto) ? null : m.foto, string.IsNullOrEmpty(m.foto) ? ITMUI.Azul : Color.white);
                ITMUI.Encher(foto.rectTransform);
                foto.rectTransform.offsetMin = new Vector2(6, 6); foto.rectTransform.offsetMax = new Vector2(-6, -6);
                var barra = ITMUI.Img(b.transform, "Barra", null, new Color(0.07f, 0.09f, 0.29f, 0.85f));
                var br = barra.rectTransform;
                br.anchorMin = new Vector2(0, 0); br.anchorMax = new Vector2(1, 0); br.pivot = new Vector2(0.5f, 0);
                br.sizeDelta = new Vector2(-12, 42); br.anchoredPosition = new Vector2(0, 6);
                var tn = ITMUI.Txt(barra.transform, "Nome", m.nome, 28, Color.white, TextAnchor.MiddleCenter);
                ITMUI.Encher(tn.rectTransform);
                if (m.emBreve)
                {
                    var cad = ITMUI.Img(b.transform, "Cadeado", "Sprites/icone_cadeado", ITMUI.Branco);
                    ITMUI.Local(cad.rectTransform, 0, 26, 56, 56); cad.preserveAspect = true;
                    var eb = ITMUI.Txt(b.transform, "EmBreve", "EM BREVE", 30, ITMUI.Amarelo, TextAnchor.MiddleCenter);
                    ITMUI.Local(eb.rectTransform, 0, -18, 300, 40);
                    ITMUI.Contorno(eb, ITMUI.AzulEscuro, 2);
                }
                moldurasM.Add(Moldura(b.transform));
            }

            // --- grelha das taças (modo TAÇA)
            grelhaT = ITMUI.Novo(palco, "GrelhaTacas");
            ITMUI.Encher(grelhaT);
            for (int i = 0; i < ITMTacas.Lista.Length; i++)
            {
                int k = i;
                var tc = ITMTacas.Lista[i];
                var b = Tile(grelhaT, "Taca" + i, i, () => CarregouTaca(k));
                var fundo = ITMUI.Img(b.transform, "Cor", "Sprites/painel", ITMUI.Hex(tc.cor));
                ITMUI.Encher(fundo.rectTransform);
                fundo.rectTransform.offsetMin = new Vector2(6, 6); fundo.rectTransform.offsetMax = new Vector2(-6, -6);
                fundo.pixelsPerUnitMultiplier = 2.5f;
                var tn = ITMUI.Txt(b.transform, "Nome", tc.nome, 32, Color.white, TextAnchor.UpperCenter);
                ITMUI.Encher(tn.rectTransform); tn.rectTransform.offsetMin = new Vector2(10, 10); tn.rectTransform.offsetMax = new Vector2(-10, -12);
                ITMUI.Contorno(tn, ITMUI.AzulEscuro, 3);
                string ms = "";
                foreach (var c in tc.mapas) ms += (ms.Length > 0 ? " · " : "") + ITMMapas.Lista[ITMMapas.Indice(c)].nome;
                var tm = ITMUI.Txt(b.transform, "Mapas", "", 17, Color.white, TextAnchor.MiddleCenter);
                ITMUI.Local(tm.rectTransform, 0, 4, 320, 52);
                ITMUI.Caber(tm, ms, 17, 11);
                ITMUI.Contorno(tm, ITMUI.AzulEscuro, 1);
                ITMUI.UmaLinha(tn, 32, 16);
                tn.rectTransform.offsetMin = new Vector2(10, 120);
                // troféus por dificuldade (F N D I)
                for (int d = 0; d < 4; d++)
                {
                    int tr = ITMTacas.Trofeu(i, d);
                    var bola = ITMUI.Img(b.transform, "Trofeu" + d, "Sprites/circulo", ITMUI.Hex(ITMTacas.CoresTrofeu[tr]));
                    ITMUI.Local(bola.rectTransform, -75 + d * 50, -52, 40, 40);
                    ITMUI.Contorno(bola, ITMUI.AzulEscuro, 2);
                    var tl = ITMUI.Txt(bola.transform, "L", ITMDificuldade.Nomes[d].Substring(0, 1), 22, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
                    ITMUI.Encher(tl.rectTransform);
                }
                if (!ITMTacas.Aberta(i))
                {
                    // tapa o que está por baixo (antes via-se o texto dos mapas por trás do aviso)
                    var esc = ITMUI.Img(b.transform, "Bloqueada", null, new Color(0.07f, 0.08f, 0.24f, 0.93f));
                    ITMUI.Encher(esc.rectTransform);
                    var tnb = ITMUI.Txt(esc.transform, "Nome", tc.nome, 28, new Color(1f, 1f, 1f, 0.75f), TextAnchor.MiddleCenter);
                    ITMUI.Local(tnb.rectTransform, 0, 60, 320, 40);
                    ITMUI.UmaLinha(tnb, 28, 14);
                    var cad = ITMUI.Img(esc.transform, "Cadeado", "Sprites/icone_cadeado", Color.white);
                    ITMUI.Local(cad.rectTransform, 0, 12, 50, 50); cad.preserveAspect = true;
                    var tb = ITMUI.Txt(esc.transform, "T", "", 20, ITMUI.Amarelo, TextAnchor.MiddleCenter);
                    ITMUI.Local(tb.rectTransform, 0, -46, 320, 54);
                    ITMUI.Caber(tb, ITMTacas.ComoAbrir(i), 20, 12);
                }
                moldurasT.Add(Moldura(b.transform));
            }

            // --- setas das versões (aparecem na carta / no kart escolhido)
            btVariante = ITMUI.Botao(palco, "Variante", "Sprites/circulo", ITMUI.Laranja, null, 0, Color.white, () => MudarVariante(1));
            ((RectTransform)btVariante.transform).sizeDelta = new Vector2(62, 62);
            var sv = ITMUI.Img(btVariante.transform, "Seta", "Sprites/seta_dir", ITMUI.AzulEscuro);
            ITMUI.Local(sv.rectTransform, 2, 0, 36, 36); sv.preserveAspect = true;
            var nvv = btVariante.navigation; nvv.mode = Navigation.Mode.None; btVariante.navigation = nvv;
            tVariante = ITMUI.Txt(btVariante.transform, "Nome", "", 18, Color.white, TextAnchor.UpperCenter);
            ITMUI.Local(tVariante.rectTransform, -30, -60, 150, 50);
            tVariante.lineSpacing = 0.85f;
            ITMUI.Contorno(tVariante, ITMUI.AzulEscuro, 2);
            btVarKart = ITMUI.Botao(palco, "VarKart", "Sprites/circulo", ITMUI.Amarelo, null, 0, Color.white, MudarVarKart);
            ((RectTransform)btVarKart.transform).sizeDelta = new Vector2(56, 56);
            var sk = ITMUI.Img(btVarKart.transform, "Seta", "Sprites/seta_dir", ITMUI.AzulEscuro);
            ITMUI.Local(sk.rectTransform, 2, 0, 32, 32); sk.preserveAspect = true;
            var nvk = btVarKart.navigation; nvk.mode = Navigation.Mode.None; btVarKart.navigation = nvk;
            tVarKart = ITMUI.Txt(btVarKart.transform, "Nome", "", 18, Color.white, TextAnchor.MiddleRight);
            ITMUI.Local(tVarKart.rectTransform, -120, 0, 180, 28);
            ITMUI.Contorno(tVarKart, ITMUI.AzulEscuro, 2);

            setaEsq = Seta("SetaEsq", "Sprites/seta_esq", 1153, () => MudarPagina(-1));
            setaDir = Seta("SetaDir", "Sprites/seta_dir", 1326, () => MudarPagina(1));
            textoPagina = ITMUI.Txt(palco, "Pagina", "", 30, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(textoPagina.rectTransform, 1239.5f, 993, 80, 40);
            ITMUI.Contorno(textoPagina, ITMUI.AzulEscuro, 2);

            passos = ITMUI.Txt(palco, "Passos", "", 27, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(passos.rectTransform, 912, 972, 380, 50);
            ITMUI.Contorno(passos, ITMUI.AzulEscuro, 2);

            // carteira
            var cart = ITMUI.Img(palco, "Carteira", "Sprites/pilula", ITMUI.AzulEscuro);
            ITMUI.PosC(cart.rectTransform, 1540, 993, 190, 70);
            cart.pixelsPerUnitMultiplier = 128f / 70f;
            var ic = ITMUI.Img(cart.transform, "Moeda", "Sprites/moeda", Color.white);
            ITMUI.Local(ic.rectTransform, -55, 0, 54, 54); ic.preserveAspect = true;
            tCarteira = ITMUI.Txt(cart.transform, "Valor", "", 36, ITMUI.Amarelo, TextAnchor.MiddleLeft);
            ITMUI.Local(tCarteira.rectTransform, 30, 0, 110, 60);

            principal = ITMUI.Botao(palco, "Principal", "Sprites/hexagono", ITMUI.Laranja, "ESCOLHER\nKART", 42, ITMUI.AzulEscuro, Avancar);
            ITMUI.Pos((RectTransform)principal.transform, 75, 920, 568, 1025);
            principal.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 105f;
            var nav = principal.navigation; nav.mode = Navigation.Mode.None; principal.navigation = nav;

            var voltar = ITMUI.Botao(palco, "Voltar", "Sprites/pilula", ITMUI.Azul, null, 0, Color.white, Voltar);
            ITMUI.PosC((RectTransform)voltar.transform, 660, 972, 110, 70);
            voltar.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 70f;
            var iv = ITMUI.Img(voltar.transform, "Icone", "Sprites/icone_voltar", ITMUI.Laranja);
            ITMUI.Local(iv.rectTransform, 0, 0, 44, 44); iv.preserveAspect = true;

            var logo = ITMUI.Img(palco, "Logo", "logo_itm_kart", Color.white);
            ITMUI.Pos(logo.rectTransform, 1690, 945, 1900, 1050);
            logo.preserveAspect = true;

            // 1 ou 2 jogadores (escolhido no menu principal) e o botão MAPA AO CALHAS
            tModoJog = ITMUI.Txt(palco, "Jogadores", DoisJogadores ? "2 JOGADORES (ecrã dividido)" : "1 JOGADOR", 24, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(tModoJog.rectTransform, 912, 1036, 330, 40);
            ITMUI.Contorno(tModoJog, ITMUI.AzulEscuro, 2);
            btAleatorio = ITMUI.Botao(palco, "Aleatorio", "Sprites/pilula", ITMUI.Amarelo, "MAPA AO CALHAS", 24, ITMUI.AzulEscuro, MapaAoCalhas);
            ITMUI.PosC((RectTransform)btAleatorio.transform, 912, 1036, 330, 46);
            btAleatorio.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 46f;
            var navA = btAleatorio.navigation; navA.mode = Navigation.Mode.None; btAleatorio.navigation = navA;

            aviso = ITMUI.Txt(palco, "Aviso", "", 38, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(aviso.rectTransform, 1239, 892, 1100, 60);
            ITMUI.Contorno(aviso, ITMUI.AzulEscuro, 3);

            AtualizarCarteira();
        }

        Button Tile(Transform pai, string n, int i, System.Action a)
        {
            float x = ColX[i % Cols], y = RowY[i / Cols];
            var b = ITMUI.Botao(pai, n, "Sprites/painel", ITMUI.AzulCeu, null, 0, Color.white, a);
            ITMUI.Pos((RectTransform)b.transform, x, y, x + TileW, y + TileH);
            b.GetComponent<Image>().pixelsPerUnitMultiplier = 2.5f;
            return b;
        }

        // Camada escura com cadeado e preço (aparece enquanto não está comprado).
        static GameObject Bloqueio(Transform pai, int preco, float tamCadeado)
        {
            var esc = ITMUI.Img(pai, "Bloqueado", null, new Color(0.07f, 0.08f, 0.24f, 0.72f));
            ITMUI.Encher(esc.rectTransform);
            var cad = ITMUI.Img(esc.transform, "Cadeado", "Sprites/icone_cadeado", ITMUI.Branco);
            ITMUI.Local(cad.rectTransform, 0, tamCadeado * 0.3f, tamCadeado, tamCadeado);
            cad.preserveAspect = true;
            var etiqueta = ITMUI.Img(esc.transform, "Preco", "Sprites/pilula", ITMUI.Laranja);
            ITMUI.Local(etiqueta.rectTransform, 0, -tamCadeado * 0.45f, 150, 48);
            etiqueta.pixelsPerUnitMultiplier = 128f / 48f;
            var m = ITMUI.Img(etiqueta.transform, "Moeda", "Sprites/moeda", Color.white);
            ITMUI.Local(m.rectTransform, -48, 0, 36, 36); m.preserveAspect = true;
            var t = ITMUI.Txt(etiqueta.transform, "Valor", preco.ToString(), 30, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            ITMUI.Local(t.rectTransform, 16, 0, 96, 48);
            return esc.gameObject;
        }

        static void SombraPainel(Image im)
        {
            var s = im.gameObject.AddComponent<Shadow>();
            s.effectColor = ITMUI.LaranjaSombra;
            s.effectDistance = new Vector2(0, -8);
        }

        static Image Moldura(Transform pai)
        {
            var mold = ITMUI.Img(pai, "Moldura", "Sprites/moldura", ITMUI.Amarelo);
            ITMUI.Encher(mold.rectTransform);
            mold.rectTransform.offsetMin = new Vector2(-9, -9); mold.rectTransform.offsetMax = new Vector2(9, 9);
            mold.pixelsPerUnitMultiplier = 1.1f;
            mold.enabled = false;
            ITMUI.Contorno(mold, ITMUI.AzulEscuro, 2);
            return mold;
        }

        Button Seta(string n, string spr, float cx, System.Action a)
        {
            var b = ITMUI.Botao(palco, n, "Sprites/circulo", ITMUI.Azul, null, 0, Color.white, a);
            ITMUI.PosC((RectTransform)b.transform, cx, 993, 104, 104);
            var ic = ITMUI.Img(b.transform, "Seta", spr, ITMUI.Laranja);
            ITMUI.Local(ic.rectTransform, 0, 0, 62, 62);
            ic.preserveAspect = true;
            return b;
        }

        void AtualizarCarteira()
        {
            tCarteira.text = "x " + ITMLoja.Moedas;
            for (int i = 0; i < bloqP.Count; i++) bloqP[i].SetActive(Bloqueado(i));
            AtualizarPaginaK();
        }

        // ------------------------------------------------------------ passos
        void MudarPasso(Passo p)
        {
            passo = p;
            grelhaP.gameObject.SetActive(p == Passo.Piloto);
            grelhaK.gameObject.SetActive(p == Passo.Kart);
            bool modoTaca = ITMModo.Atual == ITMModo.Modo.Taca;
            grelhaM.gameObject.SetActive(p == Passo.Mapa && !modoTaca);
            grelhaT.gameObject.SetActive(p == Passo.Mapa && modoTaca);
            vista.gameObject.SetActive(p != Passo.Mapa);
            molduraFoto.gameObject.SetActive(p == Passo.Mapa);
            painelDif.gameObject.SetActive(p == Passo.Mapa);
            btAleatorio.gameObject.SetActive(p == Passo.Mapa && !modoTaca);
            tModoJog.gameObject.SetActive(!(p == Passo.Mapa && !modoTaca));
            btVariante.gameObject.SetActive(p == Passo.Piloto);
            btVarKart.gameObject.SetActive(p == Passo.Kart);
            if (p == Passo.Mapa) { EscolherDificuldade(ITMDificuldade.Atual); AtualizarModo(); }
            camEstudio.enabled = p != Passo.Mapa;
            const string A = "<color=#FFD23F>", F = "</color>";
            passos.text = (DoisJogadores && p != Passo.Mapa ? "<color=#7FE7FF>J" + jog + "</color>  " : "") +
                          (p == Passo.Piloto ? A + "1. PILOTO" + F : "1. PILOTO") + " › " +
                          (p == Passo.Kart ? A + "2. KART" + F : "2. KART") + " › " +
                          (p == Passo.Mapa ? A + "3. PARTIDA" + F : "3. PARTIDA");
            bool paginas = (p == Passo.Piloto && PaginasP > 1) || (p == Passo.Kart && PaginasK > 1) || (p == Passo.Mapa && PaginasM > 1 && !modoTaca);
            setaEsq.gameObject.SetActive(paginas); setaDir.gameObject.SetActive(paginas);
            if (!paginas) textoPagina.text = "";
            if (p == Passo.Piloto) EscolherPiloto(piloto, false);
            else if (p == Passo.Kart)
            {
                if (!miniaturasFeitas) StartCoroutine(FazerMiniaturas());
                AtualizarPaginaK();
                EscolherKart(kart, false);
            }
            else if (modoTaca) EscolherTaca(taca, false);
            else EscolherMapa(mapa, false);
        }

        // ------------------------------------------------------------ modo de jogo (passo 3)
        void EscolherModo(ITMModo.Modo m)
        {
            ITMModo.Atual = m;
            MudarPasso(Passo.Mapa);
        }

        void AtualizarModo()
        {
            var atual = ITMModo.Atual;
            for (int i = 0; i < botoesModo.Count; i++)
            {
                bool sel = modosBotoes[i] == atual;
                botoesModo[i].GetComponent<Image>().color = sel ? ITMUI.Laranja : ITMUI.Azul;
                var tx = ITMUI.TextoDe(botoesModo[i]);
                if (tx != null) tx.color = sel ? ITMUI.AzulEscuro : Color.white;
            }
            bool tr = atual == ITMModo.Modo.ContraRelogio;
            foreach (var b in botoesDif) b.gameObject.SetActive(!tr);
            tDif.gameObject.SetActive(!tr);
            tPremio.gameObject.SetActive(!tr);
            painelSerie.gameObject.SetActive(atual == ITMModo.Modo.Serie);
        }

        void AtualizarSerie()
        {
            if (tMelhorDe != null) tMelhorDe.text = "MELHOR DE " + melhorDe;
            if (tHandicap != null) tHandicap.text = "HANDICAP: " + (ITMModo.Handicap ? "SIM" : "NÃO");
        }

        void MapaAoCalhas()
        {
            var l = new List<int>();
            for (int i = 0; i < ITMMapas.Lista.Length; i++) if (ITMMapas.Lista[i].Disponivel && i != mapa) l.Add(i);
            if (l.Count == 0) return;
            EscolherMapa(l[Random.Range(0, l.Count)], true);
            Avisar("AO CALHAS: " + ITMMapas.Lista[mapa].nome + "!");
        }

        // ------------------------------------------------------------ taças
        void CarregouTaca(int i)
        {
            if (i == taca) { Avancar(); return; }
            EscolherTaca(i, true);
        }

        void EscolherTaca(int i, bool som)
        {
            taca = Mathf.Clamp(i, 0, ITMTacas.Lista.Length - 1);
            for (int k = 0; k < moldurasT.Count; k++) moldurasT[k].enabled = k == taca;
            var tc = ITMTacas.Lista[taca];
            nome.text = "‹ " + tc.nome + " ›";
            var m0 = ITMMapas.Lista[ITMMapas.Indice(tc.mapas[0])];
            fotoMapa.sprite = string.IsNullOrEmpty(m0.foto) ? null : ITMUI.Spr(m0.foto);
            fotoMapa.color = fotoMapa.sprite != null ? Color.white : ITMUI.Azul;
            string tro = "";
            for (int d = 0; d < 4; d++)
            {
                int t = ITMTacas.Trofeu(taca, d);
                tro += "<color=#" + ITMTacas.CoresTrofeu[t] + ">" + ITMDificuldade.Nomes[d].Substring(0, 1) + "</color> ";
            }
            bool aberta = ITMTacas.Aberta(taca);
            Desc(tc.descricao + "\n<size=22>4 corridas · pontos 10-7-5-3-2-1 · troféus: " + tro + "</size>" +
                 (aberta ? "" : "\n<color=#E63946><size=24>BLOQUEADA: " + ITMTacas.ComoAbrir(taca) + "</size></color>"));
            TextoPrincipal(aberta ? "COMEÇAR\nTAÇA" : "TAÇA\nBLOQUEADA", aberta);
            if (som) ITMSons.Passar();
        }

        // ------------------------------------------------------------ versões (seta na carta / no kart)
        void PintarCarta(int id)
        {
            if (id < 0 || id >= imgsCartas.Count) return;
            var spr = ITMUI.Spr(ITMVariantes.Carta(id, varSel[id]));
            if (spr == null) spr = ITMUI.Spr(ITMVariantes.Carta(id, 0));
            imgsCartas[id].sprite = spr;
        }

        void MudarVariante(int d)
        {
            if (passo != Passo.Piloto) return;
            varSel[piloto] = (varSel[piloto] + d + 3) % 3;
            if (ITMVariantes.Desbloqueada(piloto, varSel[piloto])) ITMVariantes.Escolher(piloto, varSel[piloto]);
            PintarCarta(piloto);
            ITMSons.Passar();
            EscolherPiloto(piloto, false);
        }

        void MudarVarKart()
        {
            if (passo != Passo.Kart) return;
            if (karts != null && kart >= 0 && kart < karts.Count && karts[kart].chave == ITMKarts.KartITM)
            {
                // Kart ITM (v0.7): a seta passa pelas 6 cores e depois pela pintura dourada
                int estado = varKart == 1 ? ITMKarts.CoresITM.Length : ITMKarts.CorITM(jog);
                int prox = (estado + 1) % (ITMKarts.CoresITM.Length + 1);
                if (prox == ITMKarts.CoresITM.Length) varKart = 1;
                else { varKart = 0; ITMKarts.EscolherCorITM(jog, prox); }
            }
            else varKart = varKart == 0 ? 1 : 0;
            if (varKart == 0 || ITMVariantes.KartDouradoAberto) ITMVariantes.EscolherKart(jog, varKart);
            ITMSons.Passar();
            EscolherKart(kart, false);
        }

        // põe a seta no canto da carta (ou do kart) escolhido
        void ColocarSeta(Button b, RectTransform alvo, Vector2 canto, Vector2 desvio)
        {
            if (b == null || alvo == null) return;
            var r = (RectTransform)b.transform;
            r.SetParent(alvo, false);
            r.anchorMin = r.anchorMax = canto;
            r.pivot = new Vector2(0.5f, 0.5f);
            r.anchoredPosition = desvio;
            r.SetAsLastSibling();
        }

        void EscolherDificuldade(int d)
        {
            ITMDificuldade.Atual = d;
            for (int i = 0; i < botoesDif.Count; i++)
            {
                botoesDif[i].GetComponent<Image>().color = i == d ? ITMUI.Laranja : ITMUI.Azul;
                var tx = ITMUI.TextoDe(botoesDif[i]);
                if (tx != null) tx.color = i == d ? ITMUI.AzulEscuro : Color.white;
            }
            if (tPremio != null) ITMUI.Caber(tPremio, "todos a " + Mathf.RoundToInt(ITMDificuldade.KmhClasse) + " km/h · 1.º lugar: " + ITMDificuldade.Premio(1) + " moedas", 22, 14);
        }

        void TextoPrincipal(string t, bool ativo)
        {
            ITMUI.TextoDe(principal).text = t;
            principal.interactable = ativo;
        }

        void Avancar()
        {
            switch (passo)
            {
                case Passo.Piloto:
                    if (Bloqueado(piloto) && ITMDesbloqueios.Especial(piloto)) { ITMSons.Erro(); Avisar("PARA O DESBLOQUEAR: " + ITMDesbloqueios.Condicao(piloto).ToUpper()); return; }
                    if (Bloqueado(piloto)) { Comprar(ITMLoja.ComprarPiloto(piloto)); EscolherPiloto(piloto, false); return; }
                    if (!ITMVariantes.Desbloqueada(piloto, varSel[piloto]))
                    {
                        if (varSel[piloto] == ITMVariantes.Prata)
                        {
                            bool ok = ITMVariantes.ComprarPrata(piloto);
                            if (ok) ITMVariantes.Escolher(piloto, ITMVariantes.Prata);
                            Comprar(ok);
                            ITMConquistas.Verificar();
                        }
                        else { ITMSons.Erro(); Avisar("A VERSÃO DOURADA GANHA-SE COM A MAESTRIA (NÍVEL 5)"); }
                        EscolherPiloto(piloto, false);
                        return;
                    }
                    ITMVariantes.Escolher(piloto, varSel[piloto]);
                    if (jog == 1) PlayerPrefs.SetInt("ITM_Piloto", piloto);
                    // v0.9o: já não há escolha de kart (o sistema antigo saiu): todos correm com os karts da garagem
                    if (karts.Count == 0) { MudarPasso(Passo.Mapa); break; }
                    kart = IndiceKart(ITMLoja.KartGratis); varKart = 0;
                    goto case Passo.Kart;
                case Passo.Kart:
                    if (!ITMLoja.KartDesbloqueado(karts[kart].chave) && karts[kart].chave == ITMPesadelo.ChaveKart) { ITMSons.Erro(); Avisar("FOGE DA PIZZARIA NO MODO PESADELO PARA O GANHAR"); return; }
            if (!ITMLoja.KartDesbloqueado(karts[kart].chave)) { Comprar(ITMLoja.ComprarKart(karts[kart].chave)); EscolherKart(kart, false); ITMConquistas.Verificar(); return; }
                    if (varKart == 1 && !ITMVariantes.KartDouradoAberto) { ITMSons.Erro(); Avisar("PINTURA DOURADA: GANHA OURO EM 3 TAÇAS"); return; }
                    ITMVariantes.EscolherKart(jog, varKart);
                    if (jog == 2)
                    {
                        PlayerPrefs.SetInt(ITMMultijogador.ChavePiloto2, piloto);
                        PlayerPrefs.SetString(ITMMultijogador.ChaveKart2, karts[kart].chave);
                        PlayerPrefs.Save();
                        MudarPasso(Passo.Mapa);
                        break;
                    }
                    ITMKarts.Guardar(kart);
                    if (DoisJogadores)
                    {
                        // agora escolhe o jogador 2
                        piloto1 = piloto; kart1 = kart; jog = 2;
                        piloto = Mathf.Clamp(PlayerPrefs.GetInt(ITMMultijogador.ChavePiloto2, piloto), 0, total - 1);
                        if (Bloqueado(piloto)) piloto = ITMLoja.PilotoGratis;
                        kart = Mathf.Clamp(ITMMultijogador.IndiceKart2(), 0, karts.Count - 1);
                        if (!ITMLoja.KartDesbloqueado(karts[kart].chave)) kart = IndiceKart(ITMLoja.KartGratis);
                        varKart = ITMVariantes.VarianteKart(2);
                        MudarPasso(Passo.Piloto);
                        Avisar("JOGADOR 2: ESCOLHE O TEU PILOTO");
                        break;
                    }
                    MudarPasso(Passo.Mapa);
                    break;
                case Passo.Mapa:
                    Iniciar();
                    break;
            }
        }

        void Comprar(bool ok)
        {
            if (ok) { ITMSons.Compra(); Avisar("DESBLOQUEADO!"); for (int i = 0; i < total; i++) PintarCarta(i); }
            else { ITMSons.Erro(); Avisar("FALTAM MOEDAS! APANHA-AS NA PISTA."); }
            AtualizarCarteira();
        }

        void Iniciar()
        {
            var modo = ITMModo.Atual;
            if (modo == ITMModo.Modo.Taca)
            {
                if (!ITMTacas.Aberta(taca)) { ITMSons.Erro(); Avisar("ESTA TAÇA AINDA ESTÁ FECHADA"); return; }
                PlayerPrefs.SetInt("ITM_TacaEscolhida", taca);
                GuardarEscolhas();
                ITMModo.ComecarTaca(taca);
                ITMCarregamento.Ir(ITMModo.MapaTaca);
                return;
            }
            var m = ITMMapas.Lista[mapa];
            if (!m.Disponivel)
            {
                ITMSons.Erro();
                Avisar(m.emBreve ? "ESTE MAPA AINDA NÃO ESTÁ PRONTO!" : "ESTE MAPA NÃO ESTÁ NAS BUILD SETTINGS");
                return;
            }
            GuardarEscolhas();
            PlayerPrefs.SetString("ITM_Mapa", m.cena);
            PlayerPrefs.Save();
            if (modo == ITMModo.Modo.Serie) ITMModo.ComecarSerie(melhorDe, m.cena);
            ITMCarregamento.Ir(m.cena);
        }

        void GuardarEscolhas()
        {
            if (jog == 1)
            {
                PlayerPrefs.SetInt("ITM_Piloto", piloto);
                if (karts.Count > 0) ITMKarts.Guardar(kart);
            }
            PlayerPrefs.Save();
        }

        void Voltar()
        {
            if (passo == Passo.Mapa)   // volta à garagem (no 2 jogadores, à do jogador 2)
            {
                if (DoisJogadores) AbrirGaragem2(); else AbrirGaragem();
                return;
            }
            if (passo == Passo.Mapa) { MudarPasso(Passo.Piloto); return; }
            if (passo == Passo.Piloto && jog == 2) { jog = 1; piloto = piloto1; kart = kart1; varKart = 0; MudarPasso(Passo.Piloto); return; }
            if (passo == Passo.Kart) { MudarPasso(Passo.Piloto); return; }
            SceneManager.LoadScene(ITMMenuPrincipal.Cena);
        }

        void Avisar(string t) { ITMUI.Caber(aviso, t, 38, 20); avisoT = 2.2f; }

        // a descrição do painel da esquerda encolhe até caber (nunca sai do painel)
        void Desc(string t) { ITMUI.Caber(descricao, t, 30, 14); }

        // ------------------------------------------------------------ pilotos
        void CarregouPiloto(int id)
        {
            if (id == piloto) { Avancar(); return; }
            EscolherPiloto(id, true);
        }

        void EscolherPiloto(int id, bool som)
        {
            piloto = Mathf.Clamp(id, 0, total - 1);
            MostrarPaginaP(ITMClasses.Posicao(piloto) / PorPaginaP);
            bool bloq = Bloqueado(piloto);
            bool especial = ITMDesbloqueios.Especial(piloto);
            int preco = ITMLoja.PrecoDoPiloto(piloto);
            int v = varSel[piloto];
            bool varBloq = !bloq && !ITMVariantes.Desbloqueada(piloto, v);
            int nv = ITMMaestria.Nivel(piloto);
            nome.text = "‹ " + ITMElenco.Nomes[piloto].ToUpper() + " ›";
            Desc(Descricoes[Mathf.Min(piloto, Descricoes.Length - 1)] +
                             "\n<size=22><color=#" + ITMClasses.CoresRaridade[(int)ITMClasses.RaridadeDe(piloto)] + ">" + ITMClasses.NomeRaridade(piloto) + "</color>" +
                             "  ·  MAESTRIA " + nv + (nv < ITMMaestria.NivelMax ? " (" + ITMMaestria.XP(piloto) + "/" + ITMMaestria.XPNivel[nv + 1] + " XP)" : " (MÁX.)") + "</size>" +
                             "\n<size=20>" + ITMClasses.TextoPeso(piloto) + "</size>" +
                             (bloq && especial ? "\n<color=#C9A6FF><size=24>ESPECIAL: " + ITMDesbloqueios.Texto(piloto) + "</size></color>"
                                   : bloq ? "\n<color=#E63946><size=24>BLOQUEADO · custa " + preco + (preco == 1 ? " moeda" : " moedas") + "</size></color>"
                                   : varBloq ? "\n<color=#E63946><size=24>VERSÃO " + ITMVariantes.Nome(piloto, v) + ": " + ITMVariantes.ComoDesbloquear(piloto, v) + "</size></color>" : ""));
            for (int i = 0; i < moldurasP.Count; i++) moldurasP[i].enabled = i == piloto;
            if (bloq && especial) TextoPrincipal("PILOTO\nESPECIAL", true);
            else if (bloq) TextoPrincipal("COMPRAR\n" + preco + (preco == 1 ? " MOEDA" : " MOEDAS"), true);
            else if (varBloq) TextoPrincipal(v == ITMVariantes.Prata ? ITMVariantes.Nome(piloto, v) + "\n" + ITMVariantes.PrecoPrata(piloto) + " MOEDAS" : ITMVariantes.Nome(piloto, v) + "\nMAESTRIA 5", v == ITMVariantes.Prata);
            else TextoPrincipal("ESCOLHER\nKART", true);
            if (piloto < moldurasP.Count) ColocarSeta(btVariante, (RectTransform)moldurasP[piloto].transform.parent, new Vector2(1f, 0.5f), new Vector2(-4, 40));
            tVariante.text = ITMVariantes.Nome(piloto, v) + (varBloq ? "\n(BLOQ.)" : "");
            geracao++;
            MostrarPiloto(piloto);
            if (som) ITMSons.Passar();
        }

        void MostrarPaginaP(int p)
        {
            paginaP = Mathf.Clamp(p, 0, PaginasP - 1);
            for (int i = 0; i < paginasP.Count; i++) paginasP[i].gameObject.SetActive(i == paginaP);
            if (passo == Passo.Piloto) textoPagina.text = PaginasP > 1 ? (paginaP + 1) + "/" + PaginasP : "";
        }

        // selo da raridade no canto da carta
        static void Raridade(Transform carta, int id)
        {
            var selo = ITMUI.Img(carta, "Raridade", "Sprites/pilula", ITMClasses.CorRaridade(id));
            var r = selo.rectTransform;
            r.anchorMin = r.anchorMax = new Vector2(1, 1); r.pivot = new Vector2(1, 1);
            r.sizeDelta = new Vector2(150, 34); r.anchoredPosition = new Vector2(-6, -6);
            selo.pixelsPerUnitMultiplier = 128f / 34f;
            selo.raycastTarget = false;
            var t = ITMUI.Txt(selo.transform, "T", ITMClasses.NomeRaridade(id), 20, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            ITMUI.Encher(t.rectTransform);
            t.raycastTarget = false;
            if (ITMClasses.RaridadeDe(id) >= ITMClasses.Raridade.Mitico) ITMUI.Contorno(t, Color.white, 1);
        }

        // ------------------------------------------------------------ karts
        int PaginasK { get { return Mathf.Max(1, (karts.Count + PorPagina - 1) / PorPagina); } }
        static int PaginasM { get { return Mathf.Max(1, (ITMMapas.Lista.Length + PorPagina - 1) / PorPagina); } }

        void MostrarPaginaM(int p)
        {
            paginaM = Mathf.Clamp(p, 0, PaginasM - 1);
            for (int i = 0; i < paginasM.Count; i++) paginasM[i].gameObject.SetActive(i == paginaM);
            if (passo == Passo.Mapa) textoPagina.text = PaginasM > 1 ? (paginaM + 1) + "/" + PaginasM : "";
        }

        void MudarPagina(int d)
        {
            if (passo == Passo.Piloto)
            {
                int np = PaginasP;
                if (np <= 1) return;
                int novaP = (paginaP + d + np) % np;
                int posP = Mathf.Min(novaP * PorPaginaP + ITMClasses.Posicao(piloto) % PorPaginaP, total - 1);
                EscolherPiloto(ITMClasses.Ordem[posP], true);
                return;
            }
            if (passo == Passo.Mapa)
            {
                if (ITMModo.Atual == ITMModo.Modo.Taca) return;
                int nm = PaginasM;
                if (nm <= 1) return;
                MostrarPaginaM((paginaM + d + nm) % nm);
                EscolherMapa(Mathf.Min(paginaM * PorPagina + mapa % PorPagina, ITMMapas.Lista.Length - 1), true);
                return;
            }
            if (passo != Passo.Kart) return;
            int n = PaginasK;
            paginaK = (paginaK + d + n) % n;
            AtualizarPaginaK();
            int pos = kart % PorPagina;
            EscolherKart(Mathf.Min(paginaK * PorPagina + pos, karts.Count - 1), true);
        }

        void AtualizarPaginaK()
        {
            if (karts == null) return;
            for (int i = 0; i < PorPagina && i < tilesK.Count; i++)
            {
                int idx = paginaK * PorPagina + i;
                bool existe = idx < karts.Count;
                tilesK[i].gameObject.SetActive(existe);
                if (!existe) continue;
                fotosK[i].texture = idx < miniaturas.Count ? miniaturas[idx] : null;
                fotosK[i].color = fotosK[i].texture != null ? Color.white : new Color(1, 1, 1, 0);
                marcasITM[i].gameObject.SetActive(karts[idx].skin >= 0);
                moldurasK[i].enabled = idx == kart;
                bloqK[i].SetActive(!ITMLoja.KartDesbloqueado(karts[idx].chave));
                bool kp = karts[idx].chave == ITMPesadelo.ChaveKart;
                precosK[i].text = kp ? "PESADELO" : ITMLoja.PrecoDoKart(karts[idx].chave).ToString();
                precosK[i].fontSize = kp ? 20 : 30;
                selosK[i].color = ITMClasses.CorRaridadeKart(karts[idx].chave);
                textosSeloK[i].text = ITMClasses.NomeRaridadeKart(karts[idx].chave);
            }
            if (passo == Passo.Kart) textoPagina.text = (paginaK + 1) + "/" + PaginasK;
        }

        void CarregouKart(int i)
        {
            int idx = paginaK * PorPagina + i;
            if (idx == kart) { Avancar(); return; }
            EscolherKart(idx, true);
        }

        void EscolherKart(int idx, bool som)
        {
            if (karts.Count == 0) return;
            kart = Mathf.Clamp(idx, 0, karts.Count - 1);
            if (kart / PorPagina != paginaK) { paginaK = kart / PorPagina; AtualizarPaginaK(); }
            for (int i = 0; i < PorPagina; i++) moldurasK[i].enabled = paginaK * PorPagina + i == kart;
            bool bloq = !ITMLoja.KartDesbloqueado(karts[kart].chave);
            nome.text = "‹ KART " + (kart + 1) + " / " + karts.Count + " ›";
            int sk = karts[kart].skin;
            string dk = (ITMKartsEspeciais.E(sk) ? ITMKartsEspeciais.Nomes[sk - ITMKartsEspeciais.Base].ToUpper() + "\n<size=24>" + ITMKartsEspeciais.Descricoes[sk - ITMKartsEspeciais.Base] + "</size>" : sk >= 0 ? NomeKartITM(sk) : NomeKartClassico(karts[kart].prefab != null ? karts[kart].prefab.name : karts[kart].chave)) +
"\n<size=22><color=#" + ITMClasses.CoresRaridade[(int)ITMClasses.RaridadeKart(karts[kart].chave)] + ">" + ITMClasses.NomeRaridadeKart(karts[kart].chave) + "</color></size>" +
                             (bloq && karts[kart].chave == ITMPesadelo.ChaveKart ? "\n<color=#C9A6FF><size=24>ESPECIAL: foge da pizzaria no MODO PESADELO (monta o kart e sai pelo portão)</size></color>"
                                   : bloq ? "\n<color=#E63946><size=24>BLOQUEADO · custa " + ITMLoja.PrecoDoKart(karts[kart].chave) + " moedas</size></color>"
                                   : "\n<size=24>Piloto: " + ITMElenco.Nomes[piloto] + "</size>") +
                             "\n<size=22>aceleração " + ((int)ITMClasses.RaridadeKart(karts[kart].chave) + 1) + "/7 · " + ITMConducao.TextoEstilo(karts[kart].chave + "|" + (karts[kart].prefab != null ? karts[kart].prefab.name : "")) + (varKart == 1 ? " · +" + Mathf.RoundToInt(ITMVariantes.BonusDourado) + " km/h dourado" : "") + "</size>";
            bool ouroBloq = varKart == 1 && !ITMVariantes.KartDouradoAberto;
            if (varKart == 1) dk += "\n<size=22><color=#FFD23F>PINTURA DOURADA" + (ouroBloq ? " · ouro em 3 taças (" + ITMTacas.TacasComOuro() + "/3)" : "") + "</color></size>";
            Desc(dk);
            TextoPrincipal(bloq && karts[kart].chave == ITMPesadelo.ChaveKart ? "KART\nESPECIAL" : bloq ? "COMPRAR\n" + ITMLoja.PrecoDoKart(karts[kart].chave) + " MOEDAS" : ouroBloq ? "DOURADO\nBLOQUEADO" : "ESCOLHER\nPARTIDA", !ouroBloq || bloq);
            int slot = kart - paginaK * PorPagina;
            if (slot >= 0 && slot < tilesK.Count) ColocarSeta(btVarKart, (RectTransform)tilesK[slot].transform, new Vector2(1f, 0f), new Vector2(-34, 34));
            bool eITM = karts[kart].chave == ITMKarts.KartITM;
            tVarKart.text = varKart == 1 ? "DOURADO" + (ouroBloq ? " (BLOQ.)" : "") : eITM ? "COR: " + ITMKarts.NomesCoresITM[ITMKarts.CorITM(jog)] : "NORMAL";
            geracao++;
            StartCoroutine(MostrarKart(kart, piloto, geracao));
            if (som) ITMSons.Passar();
        }

        // ------------------------------------------------------------ mapas
        void CarregouMapa(int i)
        {
            if (i == mapa) { Avancar(); return; }
            EscolherMapa(i, true);
        }

        void EscolherMapa(int i, bool som)
        {
            mapa = Mathf.Clamp(i, 0, ITMMapas.Lista.Length - 1);
            if (mapa / PorPagina != paginaM || (passo == Passo.Mapa && !paginasM[paginaM].gameObject.activeSelf)) MostrarPaginaM(mapa / PorPagina);
            else if (passo == Passo.Mapa) MostrarPaginaM(paginaM);
            var m = ITMMapas.Lista[mapa];
            for (int k = 0; k < moldurasM.Count; k++) moldurasM[k].enabled = k == mapa;
            nome.text = "‹ " + m.nome + " ›";
            string dm = m.descricao;
            if (ITMModo.Atual == ITMModo.Modo.ContraRelogio)
            {
                float rec = ITMContraRelogio.Recorde(m.cena);
                int med = ITMContraRelogio.MedalhaGuardada(m.cena);
                dm = m.nome + "\n<size=24>RECORDE: " + (rec > 0f ? ITMProgresso.Tempo(rec) : "--") +
                                 "  ·  MEDALHA: <color=#" + ITMContraRelogio.CoresMedalha[med] + ">" + ITMContraRelogio.NomesMedalha[med] + "</color></size>\n<size=22>sozinho, 3 turbos e o fantasma do recorde</size>";
            }
            Desc(dm);
            fotoMapa.sprite = string.IsNullOrEmpty(m.foto) ? null : ITMUI.Spr(m.foto);
            fotoMapa.color = fotoMapa.sprite != null ? Color.white : ITMUI.Azul;
            TextoPrincipal(m.emBreve ? "EM\nBREVE" : "INICIAR\nPARTIDA", !m.emBreve);
            if (som) ITMSons.Passar();
        }

        // ------------------------------------------------------------ teclado
        void Update()
        {
            if (ITMEscolhaMapa.Aberta || ITMJanelaTaca.Aberta || ITMGaragemTeste.AoJogar != null) return;   // os ecrãs da fase de teste tratam do teclado
            if (avisoT > 0f)
            {
                avisoT -= Time.unscaledDeltaTime;
                var c = aviso.color; c.a = Mathf.Clamp01(avisoT * 2f); aviso.color = c;
            }

            bool modoTaca = passo == Passo.Mapa && ITMModo.Atual == ITMModo.Modo.Taca;
            int cols = passo == Passo.Piloto ? ColsP : Cols;
            int atual = passo == Passo.Piloto ? ITMClasses.Posicao(piloto) : passo == Passo.Kart ? kart : modoTaca ? taca : mapa;
            int max = passo == Passo.Piloto ? total : passo == Passo.Kart ? karts.Count : modoTaca ? ITMTacas.Lista.Length : ITMMapas.Lista.Length;
            if (Input.GetKeyDown(KeyCode.V) || Input.GetKeyDown(KeyCode.Tab)) { if (passo == Passo.Piloto) MudarVariante(1); else if (passo == Passo.Kart) MudarVarKart(); }
            int novo = atual;
            if (Input.GetKeyDown(KeyCode.RightArrow) || Input.GetKeyDown(KeyCode.D)) novo = atual + 1;
            if (Input.GetKeyDown(KeyCode.LeftArrow) || Input.GetKeyDown(KeyCode.A)) novo = atual - 1;
            if (Input.GetKeyDown(KeyCode.DownArrow) || Input.GetKeyDown(KeyCode.S)) novo = atual + cols;
            if (Input.GetKeyDown(KeyCode.UpArrow) || Input.GetKeyDown(KeyCode.W)) novo = atual - cols;
            if (novo != atual && novo >= 0 && novo < max)
            {
                if (passo == Passo.Piloto) EscolherPiloto(ITMClasses.Ordem[novo], true);
                else if (passo == Passo.Kart) EscolherKart(novo, true);
                else if (modoTaca) EscolherTaca(novo, true);
                else EscolherMapa(novo, true);
            }
            if (Input.GetKeyDown(KeyCode.Q) || Input.GetKeyDown(KeyCode.PageUp)) MudarPagina(-1);
            if (Input.GetKeyDown(KeyCode.E) || Input.GetKeyDown(KeyCode.PageDown)) MudarPagina(1);
            if (Input.GetKeyDown(KeyCode.Escape)) Voltar();
            if (EventSystem.current != null && EventSystem.current.currentSelectedGameObject != principal.gameObject)
                EventSystem.current.SetSelectedGameObject(principal.gameObject);

            // rodar sozinho (e com o rato)
            rodar += Time.deltaTime * 32f + arrasto * 0.4f;
            arrasto = 0f;
            if (suporte != null) suporte.localRotation = Quaternion.Euler(0, 200f + rodar, 0);
        }

        // ------------------------------------------------------------ estúdio 3D
        void CriarEstudio()
        {
            estudio = new GameObject("Estudio3D").transform;
            estudio.position = new Vector3(0, -500, 0);

            rt = new RenderTexture(966, 1020, 24, RenderTextureFormat.ARGB32) { antiAliasing = 4, name = "ITM_Preview" };

            var cgo = new GameObject("CameraEstudio");
            cgo.transform.SetParent(estudio, false);
            camEstudio = cgo.AddComponent<Camera>();
            camEstudio.clearFlags = CameraClearFlags.SolidColor;
            // fundo transparente (se o URP ignorar a transparência, fica da cor do painel)
            var cf = ITMUI.Laranja; cf.a = 0f;
            camEstudio.backgroundColor = cf;
            camEstudio.fieldOfView = 28f;
            camEstudio.nearClipPlane = 0.1f; camEstudio.farClipPlane = 60f;
            camEstudio.targetTexture = rt;

            var lgo = new GameObject("LuzEstudio");
            lgo.transform.SetParent(estudio, false);
            lgo.transform.localRotation = Quaternion.Euler(35, -35, 0);
            var l = lgo.AddComponent<Light>();
            l.type = LightType.Directional;
            l.intensity = 1.25f;
            l.color = new Color(1f, 0.96f, 0.9f);
            l.shadows = LightShadows.Soft;
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
            RenderSettings.ambientLight = new Color(0.66f, 0.7f, 0.82f);

            suporte = new GameObject("Suporte").transform;
            suporte.SetParent(estudio, false);

            estudioMini = new GameObject("EstudioMiniaturas").transform;
            estudioMini.position = new Vector3(0, -1000, 0);
            var mgo = new GameObject("CameraMiniaturas");
            mgo.transform.SetParent(estudioMini, false);
            camMini = mgo.AddComponent<Camera>();
            camMini.clearFlags = CameraClearFlags.SolidColor;
            camMini.backgroundColor = ITMUI.AzulCeu;
            camMini.fieldOfView = 26f;
            camMini.nearClipPlane = 0.1f; camMini.farClipPlane = 40f;
            camMini.enabled = false;
        }

        void LimparSuporte()
        {
            for (int i = suporte.childCount - 1; i >= 0; i--) Destroy(suporte.GetChild(i).gameObject);
        }

        void Enquadrar(Camera cam, Bounds b, float alturaVista, float margem)
        {
            float raio = Mathf.Max(new Vector2(b.extents.x, b.extents.z).magnitude, b.extents.y);
            float dist = raio / Mathf.Sin(cam.fieldOfView * 0.5f * Mathf.Deg2Rad) * margem;
            Vector3 alvo = b.center;
            Vector3 dir = Quaternion.Euler(alturaVista, 0, 0) * Vector3.back;
            cam.transform.position = alvo + dir * dist;
            cam.transform.LookAt(alvo);
        }

        void MostrarPiloto(int id)
        {
            LimparSuporte();
            var modelo = ITMElenco.Criar(id);
            if (modelo == null) return;
            var rig = modelo.GetComponent<ITMRig>();
            if (rig != null && rig.sentado) rig.Sentar(false);
            var t = modelo.transform;
            t.SetParent(suporte, false);
            ITMVariantes.Aplicar(modelo, varSel != null && id < varSel.Length ? varSel[id] : 0, id);
            t.localPosition = Vector3.zero; t.localRotation = Quaternion.identity; t.localScale = Vector3.one;
            Bounds b = Limites(modelo);
            t.localScale = Vector3.one * (2.1f / Mathf.Max(0.01f, b.size.y));
            b = Limites(modelo);
            Vector3 c = suporte.InverseTransformPoint(b.center);
            float baseY = suporte.InverseTransformPoint(b.min).y;
            t.localPosition -= new Vector3(c.x, baseY, c.z);
            // ao ser escolhida, a personagem faz um emote (o exclusivo, se já o tiver; senão o emote equipado)
            // (v0.6.2: usa o emote que o jogador equipou para o pódio, em vez de acenar sempre)
            modelo.AddComponent<ITMEmote>().emote = ITMLoja.EmotePodio(id);
            var alvo = estudio.position + new Vector3(0, 1.05f, 0);
            camEstudio.transform.position = alvo + Quaternion.Euler(6, 0, 0) * Vector3.back * 5.4f;
            camEstudio.transform.LookAt(alvo);
        }

        IEnumerator MostrarKart(int idx, int idPiloto, int g)
        {
            LimparSuporte();
            var op = karts[idx];
            if (op.prefab == null) yield break;
            var k = ITMKarts.CriarVisual(op.prefab, suporte);
            k.transform.localPosition = Vector3.zero;
            k.transform.localRotation = Quaternion.identity;
            int skinV = ITMKarts.SkinDe(op, jog);
            if (skinV >= 0) ITMKarts.AplicarSkin(k, skinV);
            ITMVariantes.AplicarKart(k, varKart);
            yield return null;
            yield return null; // o Animator põe o piloto original sentado (para medir o lugar)
            if (g != geracao || k == null) yield break;
            var lugar = ITMSentar.Medir(k.transform);
            var sentado = ITMSentar.Sentar(lugar, idPiloto);
            ITMVariantes.Aplicar(sentado, varSel != null && idPiloto < varSel.Length ? varSel[idPiloto] : 0, idPiloto);
            var b = Limites(k);
            Vector3 c = suporte.InverseTransformPoint(b.center);
            k.transform.localPosition -= new Vector3(c.x, 0, c.z);
            b = new Bounds(suporte.position + new Vector3(0, b.extents.y, 0), b.size);
            Enquadrar(camEstudio, b, 16f, 1.12f);
        }

        // Tira uma "fotografia" de cada kart para os retângulos da grelha.
        IEnumerator FazerMiniaturas()
        {
            miniaturasFeitas = true;
            for (int i = 0; i < karts.Count; i++)
                miniaturas.Add(new RenderTexture(344, 172, 24, RenderTextureFormat.ARGB32) { antiAliasing = 2, name = "ITM_Kart" + i });
            for (int i = 0; i < karts.Count; i++)
            {
                var op = karts[i];
                if (op.prefab == null) continue;
                var k = ITMKarts.CriarVisual(op.prefab, estudioMini);
                int skinM = ITMKarts.SkinDe(op, jog);
                k.transform.localPosition = Vector3.zero;
                k.transform.localRotation = Quaternion.Euler(0, 215, 0);
                if (skinM >= 0) ITMKarts.AplicarSkin(k, skinM);
                var piloto0 = ITMSentar.Procurar(k.transform, "PlayerIdle");
                if (piloto0 != null) piloto0.gameObject.SetActive(false);
                var b = Limites(k);
                camMini.aspect = 2f;
                float dist = b.extents.magnitude / Mathf.Sin(camMini.fieldOfView * 0.5f * Mathf.Deg2Rad) * 0.82f;
                camMini.transform.position = b.center + Quaternion.Euler(14, 0, 0) * Vector3.back * dist;
                camMini.transform.LookAt(b.center);
                camMini.targetTexture = miniaturas[i];
                camMini.enabled = true;
                yield return new WaitForEndOfFrame();
                camMini.enabled = false;
                DestroyImmediate(k);
                if (passo == Passo.Kart) AtualizarPaginaK();
            }
        }

        static Bounds Limites(GameObject go)
        {
            var rs = go.GetComponentsInChildren<Renderer>();
            if (rs.Length == 0) return new Bounds(go.transform.position, Vector3.one);
            Bounds b = rs[0].bounds;
            for (int i = 1; i < rs.Length; i++) b.Encapsulate(rs[i].bounds);
            return b;
        }

        void OnDestroy()
        {
            if (camEstudio != null) camEstudio.targetTexture = null;
            if (camMini != null) camMini.targetTexture = null;
            if (rt != null) rt.Release();
            foreach (var m in miniaturas) if (m != null) m.Release();
        }

        // v0.6.6: nomes a sério (antes metade dos karts chamava-se "Kart clássico do Karting")
        static string NomeKartClassico(string n)
        {
            string m = (n ?? "").ToLowerInvariant();
            if (m.Contains("4x4")) return "MONSTRO 4x4\n<size=24>pesado: arranca devagar, mas não sai do sítio nos choques</size>";
            if (m.Contains("roadster")) return "ROADSTER\n<size=24>descapotável ágil, drift aberto</size>";
            if (m.Contains("muscle")) return "MUSCLE\n<size=24>um pouco mais rápido, mas solto na traseira</size>";
            if (m.Contains("hotrod")) return "HOT ROD\n<size=24>clássico americano, rápido e pesado</size>";
            if (m.Contains("tiny")) return "MINI KART\n<size=24>pequenino e preciso, mini-turbo rápido</size>";
            if (m.Contains("hover")) return "HOVER\n<size=24>flutua: drift muito aberto e solto</size>";
            return "KART CLÁSSICO\n<size=24>o kart de corrida de sempre, equilibrado</size>";
        }

        static readonly string[] CoresITM = { "COROA", "DINO", "RAIO", "MAGMA", "AMARELO", "ITM", "FAVELA", "BRASIL" };
        static string NomeKartITM(int sk)
        {
            return sk == 0 ? "KART ITM COROA\n<size=24>o pretão dourado: o Kart ITM afinado</size>" : "KART ITM\n<size=24>o kart do curso: equilibrado · 6 cores (seta ao lado)</size>";
        }
    }
}
