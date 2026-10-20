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
    //  1. PILOTO: cartões das 15 personagens (5x3) e, à esquerda, a personagem em 3D de pé a rodar.
    //  2. KART:   grelha com os karts (ITM + os do Karting) e, à esquerda, o kart a rodar já com o piloto.
    //  3. MAPA:   fotos dos mapas; à esquerda, a foto grande e a descrição.
    // Pilotos e karts bloqueados compram-se com as moedas apanhadas na pista (ITMLoja).
    public class ITMSelecaoPersonagem : MonoBehaviour
    {
        public const string Cena = "ITM_SelecaoPersonagem";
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
            "A diretora de turma do ITM. Ninguém lhe escapa nas curvas.",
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

        int total, piloto, kart, mapa, paginaK, paginaM, paginaP;
        // multijogador local: quem está a escolher (1 ou 2) e as escolhas do jogador 1
        int jog = 1, piloto1, kart1;
        Text tJogadores, tPremio;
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
            total = ITMElenco.Total;
            karts = ITMKarts.Opcoes;
            piloto = Mathf.Clamp(PlayerPrefs.GetInt("ITM_Piloto", 0), 0, total - 1);
            if (Bloqueado(piloto)) piloto = ITMLoja.PilotoGratis;
            kart = karts.Count > 0 ? ITMKarts.IndiceEscolhido() : 0;
            if (karts.Count > 0 && !ITMLoja.KartDesbloqueado(karts[kart].chave)) kart = IndiceKart(ITMLoja.KartGratis);
            paginaK = kart / PorPagina;
            mapa = ITMMapas.Indice(PlayerPrefs.GetString("ITM_Mapa", pista));

            CriarEstudio();
            CriarUI();
            MudarPasso(Passo.Piloto);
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
            nome.resizeTextForBestFit = true; nome.resizeTextMinSize = 24; nome.resizeTextMaxSize = 50;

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
            ITMUI.Pos(molduraFoto.rectTransform, 95, 240, 558, 480);
            molduraFoto.pixelsPerUnitMultiplier = 2.5f;
            fotoMapa = ITMUI.Img(molduraFoto.transform, "Foto", null, Color.white);
            ITMUI.Encher(fotoMapa.rectTransform);
            fotoMapa.rectTransform.offsetMin = new Vector2(6, 6); fotoMapa.rectTransform.offsetMax = new Vector2(-6, -6);

            // dificuldade dos bots (só no passo 3): mais difícil = bots mais rápidos e prémio maior
            painelDif = ITMUI.Novo(palco, "Dificuldade");
            ITMUI.Encher(painelDif);
            var tDif = ITMUI.Txt(painelDif, "Titulo", "DIFICULDADE DOS BOTS", 26, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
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
                var im = b.GetComponent<Image>();
                im.sprite = ITMUI.Spr("Cartas/" + id.ToString("00") + "_" + ITMElenco.Ficheiros[id]);
                var sombra = b.GetComponent<Shadow>();
                if (sombra != null) { sombra.effectColor = new Color(0, 0, 0.15f, 0.55f); sombra.effectDistance = new Vector2(5, -7); }
                Raridade(b.transform, id);
            }
            for (int id = 0; id < total; id++)
            {
                bloqP.Add(Bloqueio(cartasP[id].transform, ITMLoja.PrecoDoPiloto(id), 84));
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

            // botão 1 / 2 jogadores (ecrã dividido no mesmo PC)
            var bJ = ITMUI.Botao(palco, "Jogadores", "Sprites/pilula", ITMUI.AzulEscuro, "1 JOGADOR", 26, ITMUI.Amarelo, MudarJogadores);
            ITMUI.PosC((RectTransform)bJ.transform, 912, 1036, 330, 44);
            bJ.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 44f;
            tJogadores = ITMUI.TextoDe(bJ);
            var navJ = bJ.navigation; navJ.mode = Navigation.Mode.None; bJ.navigation = navJ;
            AtualizarJogadores();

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
            grelhaM.gameObject.SetActive(p == Passo.Mapa);
            vista.gameObject.SetActive(p != Passo.Mapa);
            molduraFoto.gameObject.SetActive(p == Passo.Mapa);
            painelDif.gameObject.SetActive(p == Passo.Mapa);
            if (p == Passo.Mapa) EscolherDificuldade(ITMDificuldade.Atual);
            camEstudio.enabled = p != Passo.Mapa;
            const string A = "<color=#FFD23F>", F = "</color>";
            passos.text = (DoisJogadores && p != Passo.Mapa ? "<color=#7FE7FF>J" + jog + "</color>  " : "") +
                          (p == Passo.Piloto ? A + "1. PILOTO" + F : "1. PILOTO") + " › " +
                          (p == Passo.Kart ? A + "2. KART" + F : "2. KART") + " › " +
                          (p == Passo.Mapa ? A + "3. MAPA" + F : "3. MAPA");
            bool paginas = (p == Passo.Piloto && PaginasP > 1) || (p == Passo.Kart && PaginasK > 1) || (p == Passo.Mapa && PaginasM > 1);
            setaEsq.gameObject.SetActive(paginas); setaDir.gameObject.SetActive(paginas);
            if (!paginas) textoPagina.text = "";
            if (p == Passo.Piloto) EscolherPiloto(piloto, false);
            else if (p == Passo.Kart)
            {
                if (!miniaturasFeitas) StartCoroutine(FazerMiniaturas());
                AtualizarPaginaK();
                EscolherKart(kart, false);
            }
            else EscolherMapa(mapa, false);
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
            if (tPremio != null) tPremio.text = "bots a " + Mathf.RoundToInt(ITMDificuldade.KmhBots) + " km/h · prémio do 1.º lugar: " + ITMDificuldade.Premio(1) + " moedas";
        }

        void AtualizarJogadores()
        {
            if (tJogadores != null) tJogadores.text = DoisJogadores ? "2 JOGADORES (ecrã dividido)" : "1 JOGADOR · carrega para 2";
        }

        void MudarJogadores()
        {
            PlayerPrefs.SetInt(ITMMultijogador.ChaveJogadores, DoisJogadores ? 1 : 2);
            PlayerPrefs.Save();
            AtualizarJogadores();
            if (jog == 2) { jog = 1; piloto = piloto1; kart = kart1; }
            MudarPasso(Passo.Piloto);
            Avisar(DoisJogadores ? "JOGADOR 1: WASD · JOGADOR 2: SETAS" : "1 JOGADOR");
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
                    if (Bloqueado(piloto)) { Comprar(ITMLoja.ComprarPiloto(piloto)); EscolherPiloto(piloto, false); return; }
                    if (jog == 1) PlayerPrefs.SetInt("ITM_Piloto", piloto);
                    MudarPasso(karts.Count > 0 ? Passo.Kart : Passo.Mapa);
                    break;
                case Passo.Kart:
                    if (!ITMLoja.KartDesbloqueado(karts[kart].chave)) { Comprar(ITMLoja.ComprarKart(karts[kart].chave)); EscolherKart(kart, false); return; }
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
            if (ok) { ITMSons.Compra(); Avisar("DESBLOQUEADO!"); }
            else { ITMSons.Erro(); Avisar("FALTAM MOEDAS! APANHA-AS NA PISTA."); }
            AtualizarCarteira();
        }

        void Iniciar()
        {
            var m = ITMMapas.Lista[mapa];
            if (!m.Disponivel)
            {
                ITMSons.Erro();
                Avisar(m.emBreve ? "ESTE MAPA AINDA NÃO ESTÁ PRONTO!" : "ESTE MAPA NÃO ESTÁ NAS BUILD SETTINGS");
                return;
            }
            if (jog == 1)
            {
                PlayerPrefs.SetInt("ITM_Piloto", piloto);
                if (karts.Count > 0) ITMKarts.Guardar(kart);
            }
            PlayerPrefs.SetString("ITM_Mapa", m.cena);
            PlayerPrefs.Save();
            ITMCarregamento.Ir(m.cena);
        }

        void Voltar()
        {
            if (passo == Passo.Mapa) { MudarPasso(karts.Count > 0 ? Passo.Kart : Passo.Piloto); return; }
            if (passo == Passo.Piloto && jog == 2) { jog = 1; piloto = piloto1; kart = kart1; MudarPasso(Passo.Kart); return; }
            if (passo == Passo.Kart) { MudarPasso(Passo.Piloto); return; }
            SceneManager.LoadScene(ITMMenuPrincipal.Cena);
        }

        void Avisar(string t) { aviso.text = t; avisoT = 2.2f; }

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
            int preco = ITMLoja.PrecoDoPiloto(piloto);
            nome.text = "‹ " + ITMElenco.Nomes[piloto].ToUpper() + " ›";
            descricao.text = Descricoes[Mathf.Min(piloto, Descricoes.Length - 1)] +
                             "\n<size=22><color=#" + ITMClasses.CoresRaridade[(int)ITMClasses.RaridadeDe(piloto)] + ">" + ITMClasses.NomeRaridade(piloto) + "</color></size>" +
                             (bloq ? "\n<color=#E63946><size=24>BLOQUEADO · custa " + preco + (preco == 1 ? " moeda" : " moedas") + "</size></color>" : "");
            for (int i = 0; i < moldurasP.Count; i++) moldurasP[i].enabled = i == piloto;
            TextoPrincipal(bloq ? "COMPRAR\n" + preco + (preco == 1 ? " MOEDA" : " MOEDAS") : "ESCOLHER\nKART", true);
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
                precosK[i].text = ITMLoja.PrecoDoKart(karts[idx].chave).ToString();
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
            descricao.text = (ITMKartsEspeciais.E(sk) ? ITMKartsEspeciais.Nomes[sk - ITMKartsEspeciais.Base].ToUpper() + "\n<size=24>" + ITMKartsEspeciais.Descricoes[sk - ITMKartsEspeciais.Base] + "</size>" : sk >= 0 ? "Kart ITM" : "Kart clássico do Karting") +
"\n<size=22><color=#" + ITMClasses.CoresRaridade[(int)ITMClasses.RaridadeKart(karts[kart].chave)] + ">" + ITMClasses.NomeRaridadeKart(karts[kart].chave) + "</color></size>" +
                             (bloq ? "\n<color=#E63946><size=24>BLOQUEADO · custa " + ITMLoja.PrecoDoKart(karts[kart].chave) + " moedas</size></color>"
                                   : "\n<size=24>Piloto: " + ITMElenco.Nomes[piloto] + "</size>") +
                             "\n<size=22>" + Mathf.RoundToInt(ITMConducao.PerfilDe(karts[kart].chave + "|" + (karts[kart].prefab != null ? karts[kart].prefab.name : "")).kmh) + " km/h</size>";
            TextoPrincipal(bloq ? "COMPRAR\n" + ITMLoja.PrecoDoKart(karts[kart].chave) + " MOEDAS" : "ESCOLHER\nMAPA", true);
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
            descricao.text = m.descricao;
            fotoMapa.sprite = string.IsNullOrEmpty(m.foto) ? null : ITMUI.Spr(m.foto);
            fotoMapa.color = fotoMapa.sprite != null ? Color.white : ITMUI.Azul;
            TextoPrincipal(m.emBreve ? "EM\nBREVE" : "INICIAR\nPARTIDA", !m.emBreve);
            if (som) ITMSons.Passar();
        }

        // ------------------------------------------------------------ teclado
        void Update()
        {
            if (avisoT > 0f)
            {
                avisoT -= Time.unscaledDeltaTime;
                var c = aviso.color; c.a = Mathf.Clamp01(avisoT * 2f); aviso.color = c;
            }

            int cols = passo == Passo.Piloto ? ColsP : Cols;
            int atual = passo == Passo.Piloto ? ITMClasses.Posicao(piloto) : passo == Passo.Kart ? kart : mapa;
            int max = passo == Passo.Piloto ? total : passo == Passo.Kart ? karts.Count : ITMMapas.Lista.Length;
            int novo = atual;
            if (Input.GetKeyDown(KeyCode.RightArrow) || Input.GetKeyDown(KeyCode.D)) novo = atual + 1;
            if (Input.GetKeyDown(KeyCode.LeftArrow) || Input.GetKeyDown(KeyCode.A)) novo = atual - 1;
            if (Input.GetKeyDown(KeyCode.DownArrow) || Input.GetKeyDown(KeyCode.S)) novo = atual + cols;
            if (Input.GetKeyDown(KeyCode.UpArrow) || Input.GetKeyDown(KeyCode.W)) novo = atual - cols;
            if (novo != atual && novo >= 0 && novo < max)
            {
                if (passo == Passo.Piloto) EscolherPiloto(ITMClasses.Ordem[novo], true);
                else if (passo == Passo.Kart) EscolherKart(novo, true);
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
            t.localPosition = Vector3.zero; t.localRotation = Quaternion.identity; t.localScale = Vector3.one;
            Bounds b = Limites(modelo);
            t.localScale = Vector3.one * (2.1f / Mathf.Max(0.01f, b.size.y));
            b = Limites(modelo);
            Vector3 c = suporte.InverseTransformPoint(b.center);
            float baseY = suporte.InverseTransformPoint(b.min).y;
            t.localPosition -= new Vector3(c.x, baseY, c.z);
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
            if (op.skin >= 0) ITMKarts.AplicarSkin(k, op.skin);
            yield return null;
            yield return null; // o Animator põe o piloto original sentado (para medir o lugar)
            if (g != geracao || k == null) yield break;
            var lugar = ITMSentar.Medir(k.transform);
            ITMSentar.Sentar(lugar, idPiloto);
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
                k.transform.localPosition = Vector3.zero;
                k.transform.localRotation = Quaternion.Euler(0, 215, 0);
                if (op.skin >= 0) ITMKarts.AplicarSkin(k, op.skin);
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
    }
}
