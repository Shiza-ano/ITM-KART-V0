using System.Collections;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace ITMJogo
{
    // Menu principal do ITM Kart (baseado no desenho do Canva).
    // Fundo = arte da corrida na favela, logo no canto superior direito,
    // 4 botões hexagonais à esquerda e 4 botões redondos em baixo.
    public class ITMMenuPrincipal : MonoBehaviour
    {
        public const string Cena = "ITM_Menu";
        public const string CenaSelecao = "ITM_SelecaoPersonagem";

        RectTransform palco, logo, painelAtual;
        Image fundoMenu;
        Text aviso, legenda, tCarteira;
        float avisoT;
        Button primeiro;
        readonly RectTransform[] hex = new RectTransform[NHex];
        const int NHex = 4;
        RectTransform cartaoPesadelo;
        public static bool PedirPesadelo;   // V2: o comando de ADM pede para abrir o painel do Modo Pesadelo
        readonly RectTransform[] pilulas = new RectTransform[4];

        void Start()
        {
            Time.timeScale = 1f;
            Canvas cv;
            palco = ITMUI.NovoCanvas("UI Menu", 0, out cv);
            // V2.1 MARGENS: o palco do menu passa a ocupar o ecrã TODO (antes era uma caixa de 1920x1080 ao meio e, em ecrãs
            // mais largos, sobravam ~90 px de cada lado). O que está preso à direita (moedas, ícones, evento) vai até à
            // borda, o passe estica até às margens e o lado esquerdo encosta à esquerda.
            palco.anchorMin = Vector2.zero; palco.anchorMax = Vector2.one; palco.sizeDelta = Vector2.zero; palco.anchoredPosition = Vector2.zero;
            ITMHistoria.Sair(); ITMGaragemTeste.FiltroKarts = null; ITMGaragemTeste.TemaBioma = -1; ITMEventoSemana.Ativo = false;   // V2.1: de volta ao menu
            fundoMenu = ITMUI.Fundo(cv.transform, ITMAdmin.CaminhoFundo, Color.white);

            // v0.9p MENU REFEITO: fundo 3D com 5 pilotos, gradiente suave à esquerda (para os botões se lerem), logo em cima à
            // esquerda, ícones e moedas em cima à direita, "chips" com o que há para fazer hoje e o PASSE em faixa horizontal em
            // baixo (como no FC Mobile: vês logo as próximas recompensas).
            var grad = ITMUI.Novo(cv.transform, "Gradiente");
            grad.anchorMin = new Vector2(0, 0); grad.anchorMax = new Vector2(0, 1); grad.pivot = new Vector2(0, 0.5f);
            grad.sizeDelta = new Vector2(760, 0);   // V2: mais curto e mais leve (os pilotos do fundo veem-se melhor)
            grad.anchoredPosition = Vector2.zero; grad.SetSiblingIndex(1);
            var gi = grad.gameObject.AddComponent<RawImage>(); gi.raycastTarget = false;
            var gt = new Texture2D(64, 1, TextureFormat.RGBA32, false); gt.wrapMode = TextureWrapMode.Clamp;
            for (int x = 0; x < 64; x++) { float u = x / 63f; gt.SetPixel(x, 0, new Color(0.05f, 0.03f, 0.18f, 0.28f * (1f - u * u))); }   // V2: quase nada (o fundo novo vê-se inteiro)
            gt.Apply(); gi.texture = gt;

            // V2.1: bandeira axadrezada a ondular no lado esquerdo, atrás do logo e dos botões
            ITMBandeiraUI.Criar(palco, 150, 520, 1060, 1560, -14f, 0.4f);   // V2.1: maquete ITM_KART_16 (borda de ~820 px em cima a ~600 px em baixo)
            var logoImg = ITMUI.Img(palco, "Logo", "logo_itm_kart", Color.white);
            logo = ITMUI.PosC(logoImg.rectTransform, 380, 168, 560, 262);   // V2.1: logo um pouco mais acima (o JOGAR fica sozinho)
            logoImg.preserveAspect = true;

            string[] nomes = { "JOGAR", "2 JOGADORES", "DESAFIOS", "PERFIL" };
            string[] subs = { "modo história · free play", "ecrã dividido no mesmo PC", "do dia e da semana", "maestria · conquistas · taças · recordes" };
            float[] ys = { 432, 600, 697, 794 };   // V2.1: JOGAR mais sozinho e os 3 amarelos mais afastados (maquete ITM_KART_15)
            for (int i = 0; i < NHex; i++)
            {
                int k = i;
                bool grande = i == 0;
                var cor = grande ? CorJogar : CorSecundario;
                var b = ITMUI.Botao(palco, "Botao_" + nomes[i], "Sprites/painel", cor, nomes[i], grande ? 70 : 40, grande ? Color.white : ITMUI.AzulEscuro, () => CarregouHex(k));
                ITMUI.PosC((RectTransform)b.transform, grande ? 373 : 361, ys[i], grande ? 545 : 420, grande ? 140 : 76);   // V2.1: +28 px (dentro da margem)
                Estilo3D(b, cor, grande ? 9f : 6f);
                var tb = ITMUI.TextoDe(b);
                ITMUI.UmaLinha(tb, grande ? 70 : 40, 20);
                tb.rectTransform.offsetMin = new Vector2(20, grande ? 34 : 6); tb.rectTransform.offsetMax = new Vector2(-20, grande ? -4 : -6);
                if (grande)
                {
                    ITMUI.Contorno(tb, ITMUI.Hex("17621a"), 4f);
                    var st = ITMUI.Txt(b.transform, "Sub", subs[i], 22, Color.white, TextAnchor.MiddleCenter);
                    ITMUI.Local(st.rectTransform, 0, -36, 480, 28); ITMUI.UmaLinha(st, 22, 14); ITMUI.Contorno(st, ITMUI.Hex("17621a"), 2f);
                }
                else ITMUI.Contorno(tb, new Color(1f, 1f, 1f, 0.35f), 1.5f);
                hex[i] = (RectTransform)b.transform;
                if (i == 0) primeiro = b;
            }

            // v0.9o JOGAR JÁ (repete o último mapa, modo, piloto e kart: a corrida fica a 1 clique) e o painel da JORNADA
            // V2 (layout do Augusto): o JOGAR JÁ e o cartão do mapa da semana saíram do menu
            Chips();
            FaixaPasse();
            ITMEquipas.Painel(palco, 1640, 810);   // V2: evento de equipas no lado direito, por baixo dos desafios
            var peq = palco.Find("Equipas") as RectTransform;
            if (peq != null) { EstiloPainel(peq.GetComponent<Image>()); Ancorar(peq, 1f, 1f); peq.anchoredPosition += new Vector2(-46f, 0f); }   // V2.1: dentro da margem

            // MODO PESADELO: cartão especial (vermelho-escuro, a pulsar; cinzento e com cadeado enquanto está fechado)
            var pc = ITMUI.Botao(palco, "Pesadelo", "Sprites/painel", ITMPesadelo.Aberto ? ITMUI.Hex("5a0c16") : ITMUI.Hex("3a3440"), "", 0, Color.white, AbrirPesadelo);
            cartaoPesadelo = (RectTransform)pc.transform; ITMUI.PosC(cartaoPesadelo, 1708, 470, 320, 150); Ancorar(cartaoPesadelo, 1f, 1f);
            ITMUI.Contorno(pc.GetComponent<Image>(), ITMPesadelo.Aberto ? ITMUI.Hex("ff2a3a") : ITMUI.Hex("6a6470"), 4f);
            var tp1 = ITMUI.Txt(pc.transform, "T", "MODO PESADELO", 40, ITMPesadelo.Aberto ? ITMUI.Hex("ff4a5a") : ITMUI.Hex("9a94a0"), TextAnchor.MiddleCenter);
            ITMUI.Local(tp1.rectTransform, 0, 22, 300, 54); ITMUI.UmaLinha(tp1, 40, 18); ITMUI.Contorno(tp1, Color.black, 3f);
            var tp2 = ITMUI.Txt(pc.transform, "S", ITMPesadelo.Aberto ? "foge da pizzaria... se conseguires" : "corre 10 vezes para abrir", 22, new Color(1, 1, 1, 0.75f), TextAnchor.MiddleCenter);
            ITMUI.Local(tp2.rectTransform, 0, -30, 300, 30); ITMUI.UmaLinha(tp2, 22, 12);
            pc.gameObject.SetActive(false);   // V2: o cartão NUNCA aparece; o modo abre-se só com o comando de ADM (CTRL+SHIFT+ALT+P)
            if (!ITMPesadelo.Aberto)
            {
                var cad = ITMUI.Img(pc.transform, "Cadeado", "Sprites/icone_cadeado", Color.white); cad.preserveAspect = true;
                ITMUI.Local(cad.rectTransform, -170, 24, 44, 44);
            }

            string[] icones = { "icone_opcoes", "icone_controlos", "icone_creditos", "icone_sair" };
            string[] dicas = { "OPÇÕES", "TUTORIAL", "CRÉDITOS", "SAIR" };
            float[] xs = { 1578, 1674, 1770, 1866 };
            for (int i = 0; i < 4; i++)
            {
                int k = i;
                var b = ITMUI.Botao(palco, "Pilula_" + dicas[i], "Sprites/circulo", ITMUI.Hex("1a2170"), null, 0, Color.white, () => CarregouPilula(k));
                ITMUI.PosC((RectTransform)b.transform, xs[i], 62, 78, 78); Ancorar((RectTransform)b.transform, 1f, 1f);
                ITMUI.Sombra(b.GetComponent<Image>(), new Color(0f, 0f, 0.1f, 0.55f), 4f);
                ITMUI.Contorno(b.GetComponent<Image>(), ITMUI.Amarelo, 3f);
                var ic = ITMUI.Img(b.transform, "Icone", "Sprites/" + icones[i], ITMUI.Amarelo);
                ITMUI.Local(ic.rectTransform, 0, 0, 42, 42);
                ic.preserveAspect = true;
                var dica = b.gameObject.AddComponent<ITMDica>();
                dica.texto = dicas[i];
                dica.menu = this;
                pilulas[i] = (RectTransform)b.transform;
            }

            legenda = ITMUI.Txt(palco, "Legenda", "", 26, Color.white, TextAnchor.MiddleRight);
            ITMUI.Pos(legenda.rectTransform, 1300, 106, 1906, 140); Ancorar(legenda.rectTransform, 1f, 1f);
            ITMUI.Sombra(legenda, new Color(0, 0, 0.25f, 0.9f), 2);

            aviso = ITMUI.Txt(palco, "Aviso", "", 54, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(aviso.rectTransform, 1100, 880, 1100, 80);
            ITMUI.Contorno(aviso, ITMUI.AzulEscuro, 3);

            // carteira de moedas (debaixo do logo)
            var cart = ITMUI.Img(palco, "Carteira", "Sprites/pilula", ITMUI.Hex("1e1f24"));
            ITMUI.PosC(cart.rectTransform, 1410, 62, 210, 66); Ancorar(cart.rectTransform, 1f, 1f);
            ITMUI.Contorno(cart, ITMUI.Amarelo, 2f); ITMUI.Sombra(cart, new Color(0f, 0f, 0.1f, 0.55f), 4f);
            cart.pixelsPerUnitMultiplier = 128f / 66f;
            var icMoeda = ITMUI.Img(cart.transform, "Moeda", "Sprites/moeda", Color.white);
            ITMUI.Local(icMoeda.rectTransform, -62, 0, 54, 54); icMoeda.preserveAspect = true;
            tCarteira = ITMUI.Txt(cart.transform, "Valor", "x " + ITMLoja.Moedas, 36, ITMUI.Amarelo, TextAnchor.MiddleLeft);
            ITMUI.Local(tCarteira.rectTransform, 30, 0, 130, 60);



            // aviso de desafios novos (um ponto em cima do botão DESAFIOS)
            int porFazer = 0;
            foreach (var d in ITMDesafios.DoDia()) if (!d.feito) porFazer++;
            if (porFazer > 0)
            {
                var ponto = ITMUI.Img(hex[2], "Novos", "Sprites/circulo", ITMUI.Vermelho);
                ITMUI.Local(ponto.rectTransform, 205, 30, 46, 46);
                var pt = ITMUI.Txt(ponto.transform, "N", porFazer.ToString(), 28, Color.white, TextAnchor.MiddleCenter);
                ITMUI.Encher(pt.rectTransform);
            }

            ITMModo.Terminar();
            ITMPesadelo.Ativo = false;
            ITMDesbloqueios.Verificar();
            StartCoroutine(Entrada());
            // primeira vez: pergunta UMA vez se quer ver o tutorial (depois fica no botão TUTORIAL)
            if (!PlayerPrefs.HasKey(ITMTutorial.ChavePerguntado)) StartCoroutine(PerguntarTutorial());
            else if (ITMDiaria.Disponivel) StartCoroutine(MostrarDiaria());   // v0.9o: prémio diário
            EventSystem.current.SetSelectedGameObject(primeiro.gameObject);
        }

        // ------------------------------------------------------------ v0.9o JOGAR JÁ
        // ------------------------------------------------------------ V2 IDENTIDADE VISUAL (botões e painéis iguais em todo o menu)
        static readonly Color CorJogar = ITMUI.Hex("38c43a"), CorSecundario = ITMUI.Hex("ffc72c"), CorJogarJa = ITMUI.Hex("2aa8e8");
        static readonly Color CorPainel = new Color(0.06f, 0.07f, 0.26f, 0.9f);

        // botão "3D" de jogo mobile: lábio escuro por baixo (sombra da própria imagem), contorno azul-noite, brilho
        // branco na metade de cima e uma linha de luz no topo
        static void Estilo3D(Button b, Color cor, float labio)
        {
            var im = b.GetComponent<Image>();
            Color.RGBToHSV(cor, out float h, out float s, out float v);
            var escuro = Color.HSVToRGB(h, Mathf.Min(1f, s * 1.1f), v * 0.55f);
            im.pixelsPerUnitMultiplier = 128f / Mathf.Max(40f, ((RectTransform)b.transform).sizeDelta.y);
            ITMUI.Sombra(im, escuro, labio);
            ITMUI.Contorno(im, ITMUI.Hex("10133f"), 3f);
            var rt = (RectTransform)b.transform;
            var brilho = ITMUI.Img(b.transform, "Brilho", "Sprites/painel", new Color(1f, 1f, 1f, 0.22f));
            brilho.raycastTarget = false; brilho.pixelsPerUnitMultiplier = im.pixelsPerUnitMultiplier * 1.4f;
            ITMUI.Local(brilho.rectTransform, 0, rt.sizeDelta.y * 0.2f, rt.sizeDelta.x - 18, rt.sizeDelta.y * 0.42f);
            brilho.transform.SetAsFirstSibling();
            var linha = ITMUI.Img(b.transform, "LinhaLuz", null, new Color(1f, 1f, 1f, 0.55f));
            linha.raycastTarget = false;
            ITMUI.Local(linha.rectTransform, 0, rt.sizeDelta.y * 0.5f - 7f, rt.sizeDelta.x - 46, 3);
            linha.transform.SetSiblingIndex(1);
        }

        // painel escuro com orla dourada e sombra (desafios, evento, passe)
        static void EstiloPainel(Image im)
        {
            if (im == null) return;
            ITMUI.Sombra(im, new Color(0f, 0f, 0.08f, 0.6f), 6f);
            var orla = im.GetComponent<Outline>();
            if (orla == null) ITMUI.Contorno(im, new Color(1f, 0.82f, 0.25f, 0.9f), 3f);
        }

        // as posições do layout estão em 1920x1080 a contar do canto de cima à esquerda; isto prende o elemento a outro
        // canto (direita / baixo) para nada ficar cortado ou por cima dos pilotos noutras proporções de ecrã
        static void Ancorar(RectTransform r, float ax, float ay)
        {
            if (r == null) return;
            var p = r.anchoredPosition;
            r.anchorMin = r.anchorMax = new Vector2(ax, ay);
            r.anchoredPosition = new Vector2(p.x - ax * 1920f, p.y + (1f - ay) * 1080f);
        }

        void BotaoJogarJa()
        {
            int m; ITMModo.Modo modo; string nomeModo;
            UltimaCorrida(out m, out modo, out nomeModo);
            // V2: o JOGAR JÁ fica por baixo do PERFIL (mais pequeno, azul-ciano) — continua a 1 clique da última corrida
            var b = ITMUI.Botao(palco, "JogarJa", "Sprites/painel", CorJogarJa, "JOGAR JÁ ▶", 34, Color.white, JogarJa);
            ITMUI.PosC((RectTransform)b.transform, 322, 842, 430, 74);
            Estilo3D(b, CorJogarJa, 6f);
            var tb = ITMUI.TextoDe(b); tb.rectTransform.offsetMin = new Vector2(20, 24); tb.rectTransform.offsetMax = new Vector2(-20, -2);
            ITMUI.Contorno(tb, ITMUI.Hex("0b4a78"), 3f);
            var st = ITMUI.Txt(b.transform, "Sub", ITMMapas.Lista[m].nome + " · " + nomeModo, 18, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(st.rectTransform, 0, -20, 400, 22); ITMUI.UmaLinha(st, 18, 12);
            b.gameObject.AddComponent<ITMPulsar>();
        }

        // o último mapa e modo jogados (ou, na 1.ª vez, a 1.ª descida A-B)
        static void UltimaCorrida(out int m, out ITMModo.Modo modo, out string nomeModo)
        {
            m = ITMMapas.Indice(PlayerPrefs.GetString("ITM_Mapa", ""));
            if (m < 0 || m >= ITMMapas.Lista.Length || !ITMMapas.Lista[m].Disponivel) m = 0;
            int mm = PlayerPrefs.HasKey("ITM_Mapa") ? ITMEscolhaMapa.ModoEscolhido : 0;
            if (mm == 4) mm = ITMMapas.Lista[m].ab ? 0 : 1;   // (as taças não se repetem assim: corrida normal nesse mapa)
            if (mm >= 5) mm = 1;   // v0.9u: sem ELIMINAÇÃO
            modo = mm == 2 ? ITMModo.Modo.ContraRelogio : mm == 3 ? ITMModo.Modo.Fruta : ITMModo.Modo.Corrida;
            nomeModo = mm == 2 ? "CONTRA-RELÓGIO" : mm == 3 ? "APANHA-FRUTA" : ITMMapas.Lista[m].ab ? "CORRIDA A-B" : "3 VOLTAS";
        }

        void JogarJa()
        {
            if (painelAtual != null) return;
            int m; ITMModo.Modo modo; string nomeModo;
            UltimaCorrida(out m, out modo, out nomeModo);
            PlayerPrefs.SetInt(ITMMultijogador.ChaveJogadores, 1);
            ITMTacasAB.EventoAtivo = -1;
            ITMHistoria.Sair();
            ITMModo.Atual = modo;
            ITMSelecaoPersonagem.GuardarChassis();
            PlayerPrefs.SetString("ITM_Mapa", ITMMapas.Lista[m].cena);
            PlayerPrefs.Save();
            ITMSons.Clique();
            ITMCarregamento.Ir(ITMMapas.Lista[m].cena);
        }

        // ------------------------------------------------------------ v0.9p "chips" do dia (à direita, por cima dos pilotos)
        void Chips()
        {
            int ps = ITMJornada.ProgressoSemana;
            int g = ITMJornada.GomosGratis;
            int porFazer = 0; foreach (var d in ITMDesafios.DoDia()) if (!d.feito) porFazer++;
            if (false) Chip(0, "MAPA DA SEMANA ×2", ITMJornada.NomeMapaSemana + " · pódios " + Mathf.Min(ps, ITMJornada.MetaSemana) + "/" + ITMJornada.MetaSemana + (ps >= ITMJornada.MetaSemana ? " ✔" : ""), ITMUI.Amarelo, "Sprites/icone_modo_voltas");
            if (false) Chip(1, "1.ª VITÓRIA DO DIA", ITMJornada.VitoriaDoDiaPorGanhar ? "+" + ITMJornada.BonusVitoriaDia + " moedas por ganhar" : "feita ✔", ITMJornada.VitoriaDoDiaPorGanhar ? ITMUI.Laranja : ITMUI.Hex("3CB44B"), "Sprites/medalha");
            if (false) Chip(2, g > 0 ? g + " MELHORIA" + (g > 1 ? "S" : "") + " GRÁTIS" : "MELHORIA GRÁTIS", g > 0 ? "abre na garagem" : "faltam " + ITMJornada.KmParaGomo.ToString("0") + " km", ITMUI.Hex("7CE07A"), "Sprites/brilho");
            if (false) Chip(1, "DESAFIOS DE HOJE", porFazer > 0 ? porFazer + " por fazer" : "todos feitos ✔", porFazer > 0 ? Color.white : ITMUI.Hex("3CB44B"), "Sprites/icone_modo_taca");
        }

        void Chip(int i, string titulo, string sub, Color cor, string icone)
        {
            // V2: cartões do lado direito (mapa da semana em cima, DESAFIOS DE HOJE por cima do evento de equipas)
            var c = ITMUI.Img(palco, "Chip" + i, "Sprites/pilula", CorPainel);
            ITMUI.PosC(c.rectTransform, 1712, 578 + i * 92, 290, 80);
            c.pixelsPerUnitMultiplier = 128f / 80f;
            ITMUI.Contorno(c, new Color(cor.r, cor.g, cor.b, 0.85f), 3f);
            ITMUI.Sombra(c, new Color(0f, 0f, 0.08f, 0.6f), 5f);
            Ancorar(c.rectTransform, 1f, 1f);
            var bola = ITMUI.Img(c.transform, "Bola", "Sprites/circulo", new Color(cor.r * 0.35f, cor.g * 0.35f, cor.b * 0.35f, 1f));
            ITMUI.Local(bola.rectTransform, -108, 0, 62, 62);
            var ic = ITMUI.Img(bola.transform, "Ic", icone, cor); ic.preserveAspect = true;
            ITMUI.Local(ic.rectTransform, 0, 0, 38, 38);
            var t = ITMUI.Txt(c.transform, "T", titulo, 20, cor, TextAnchor.MiddleLeft);
            ITMUI.Local(t.rectTransform, 30, 13, 200, 28); ITMUI.UmaLinha(t, 20, 12); ITMUI.Contorno(t, ITMUI.AzulEscuro, 2f);
            var s = ITMUI.Txt(c.transform, "S", sub, 16, new Color(1, 1, 1, 0.85f), TextAnchor.MiddleLeft);
            ITMUI.Local(s.rectTransform, 30, -14, 200, 24); ITMUI.UmaLinha(s, 16, 10);
        }

        // ------------------------------------------------------------ v0.9p PASSE em faixa (estilo FC Mobile)
        public static string PremioCurto(int n)
        {
            switch (n)
            {
                case 5: return "3 MELHORIAS";
                case 10: return "EMOTE";
                case 15: return "PILOTO";
                case 20: return "5 MELHORIAS";
                case 25: return "PRATA";
                case 30: return "KART\n+3 000";
            }
            return "250";
        }
        static string IconePremio(int n)
        {
            switch (n)
            {
                case 5: case 20: return "Sprites/passe_gomo";
                case 10: return "Sprites/passe_emote";
                case 15: return "Sprites/passe_piloto";
                case 25: return "Sprites/passe_prata";
                case 30: return "Sprites/passe_kart";
            }
            return "Sprites/moeda";
        }
        static bool PremioGrande(int n) { return n % 5 == 0; }

        // um quadrado de recompensa (usado na faixa do menu e no ecrã do passe)
        void Recompensa(Transform pai, int n, float x, float y, float w, float h, int nv)
        {
            bool porRec = ITMJornada.PorRecolher(n);
            bool feito = n <= nv && !porRec, proximo = n == nv + 1, grande = PremioGrande(n);
            if (porRec)
            {
                // por recolher: quadrado dourado a pulsar; carregar dá o prémio
                var bt = ITMUI.Botao(pai, "Recolher" + n, "Sprites/painel", ITMUI.Amarelo, null, 0, Color.white, () => RecolherPasse(n));
                ITMUI.Local((RectTransform)bt.transform, x, y, w, h);
                bt.GetComponent<Image>().pixelsPerUnitMultiplier = 2.5f;
                ITMUI.Contorno(bt.GetComponent<Image>(), Color.white, 3f);
                bt.gameObject.AddComponent<ITMPulsar>();
                float l2 = Mathf.Min(w, h) * 0.42f;
                var ic2 = ITMUI.Img(bt.transform, "Ic", IconePremio(n), Color.white); ic2.preserveAspect = true;
                ITMUI.Local(ic2.rectTransform, 0, h * 0.14f, l2, l2);
                var t2 = ITMUI.Txt(bt.transform, "T", "RECOLHER!", Mathf.RoundToInt(h * 0.2f), ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
                ITMUI.Local(t2.rectTransform, 0, -h * 0.3f, w - 8, h * 0.36f);
                t2.resizeTextForBestFit = true; t2.resizeTextMinSize = 10; t2.resizeTextMaxSize = Mathf.RoundToInt(h * 0.2f);
                return;
            }
            Color fundo = feito ? new Color(0.12f, 0.36f, 0.2f, 0.95f) : grande ? new Color(0.36f, 0.16f, 0.55f, 0.97f) : new Color(0.08f, 0.1f, 0.32f, 0.95f);
            var c = ITMUI.Img(pai, "Nivel" + n, "Sprites/painel", fundo);
            ITMUI.Local(c.rectTransform, x, y, w, h);
            c.pixelsPerUnitMultiplier = 2.5f;
            ITMUI.Contorno(c, proximo ? ITMUI.Amarelo : grande ? ITMUI.Hex("C9A6FF") : new Color(1, 1, 1, 0.18f), proximo ? 4f : 2f);
            if (proximo) c.gameObject.AddComponent<ITMPulsar>();
            float lado = Mathf.Min(w, h) * 0.42f;
            var ic = ITMUI.Img(c.transform, "Ic", IconePremio(n), Color.white);
            ic.preserveAspect = true;
            ITMUI.Local(ic.rectTransform, 0, h * 0.14f, lado, lado);
            if (feito) ic.color = new Color(ic.color.r, ic.color.g, ic.color.b, 0.45f);
            var t = ITMUI.Txt(c.transform, "T", PremioCurto(n), Mathf.RoundToInt(h * 0.2f), feito ? new Color(1, 1, 1, 0.6f) : Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(t.rectTransform, 0, -h * 0.3f, w - 8, h * 0.36f); ITMUI.Contorno(t, ITMUI.AzulEscuro, 2f);
            t.resizeTextForBestFit = true; t.resizeTextMinSize = 10; t.resizeTextMaxSize = Mathf.RoundToInt(h * 0.2f); t.lineSpacing = 0.8f;
            if (feito)
            {
                var v = ITMUI.Txt(c.transform, "Ok", "✔", Mathf.RoundToInt(h * 0.34f), ITMUI.Hex("7CFF8A"), TextAnchor.MiddleCenter);
                ITMUI.Local(v.rectTransform, w * 0.3f, h * 0.3f, 40, 40); ITMUI.Contorno(v, Color.black, 2f);
            }
        }

        // a linha de progresso com os números dos níveis por baixo dos quadrados
        static void Linha(Transform pai, int primeiro, int quantos, float x0, float passo, float y, int nv, float progresso, float raio)
        {
            var fundo = ITMUI.Img(pai, "Linha", null, new Color(1, 1, 1, 0.16f));
            ITMUI.Local(fundo.rectTransform, x0 + passo * (quantos - 1) * 0.5f, y, passo * (quantos - 1), 8);
            // parte cheia: até ao nível atual + a fração do próximo
            float cheio = Mathf.Clamp((nv - primeiro) + progresso, 0f, quantos - 1);
            if (cheio > 0f)
            {
                var ch = ITMUI.Img(pai, "Cheia", null, ITMUI.Hex("B060FF"));
                ITMUI.Local(ch.rectTransform, x0 + passo * cheio * 0.5f, y, passo * cheio, 8);
            }
            for (int k = 0; k < quantos; k++)
            {
                int n = primeiro + k;
                bool feito = n <= nv, proximo = n == nv + 1;
                var bola = ITMUI.Img(pai, "No" + n, "Sprites/circulo", feito ? ITMUI.Hex("B060FF") : proximo ? ITMUI.Amarelo : ITMUI.Hex("232a66"));
                ITMUI.Local(bola.rectTransform, x0 + k * passo, y, raio * 2, raio * 2);
                ITMUI.Contorno(bola, ITMUI.AzulEscuro, 2f);
                var tn = ITMUI.Txt(bola.transform, "N", n.ToString(), Mathf.RoundToInt(raio * 1.05f), proximo ? ITMUI.AzulEscuro : Color.white, TextAnchor.MiddleCenter);
                ITMUI.Encher(tn.rectTransform);
            }
        }

        RectTransform faixaPasse;
        void RecolherPasse(int n)
        {
            string p = ITMJornada.Recolher(n);
            if (p == null) return;
            ITMSons.Compra();
            ITMAvisos.Mostrar("PASSE · NÍVEL " + n, p, ITMUI.Hex("B060FF"));
            if (tCarteira != null) tCarteira.text = "x " + ITMLoja.Moedas;
            if (faixaPasse != null) Destroy(faixaPasse.gameObject);
            FaixaPasse();
            if (conteudoPasse != null && conteudoPasse.parent != null) PaginaPasse((RectTransform)conteudoPasse.parent);
        }

        void FaixaPasse()
        {
            int nv = ITMJornada.NivelPasse;
            var f = ITMUI.Botao(palco, "Passe", "Sprites/painel", new Color(0.04f, 0.05f, 0.2f, 0.9f), null, 0, Color.white, AbrirHistoriaMenu);
            var fr = (RectTransform)f.transform; ITMUI.PosC(fr, 960, 989, 1820, 138); faixaPasse = fr;
            EstiloPainel(f.GetComponent<Image>()); Ancorar(fr, 0.5f, 0f);   // V2: colada ao fundo do ecrã em qualquer proporção
            // V2.1: o passe estica até 64 px das bordas do ecrã, sempre centrado; o conteúdo fica ao meio
            fr.anchorMin = new Vector2(0f, 0f); fr.anchorMax = new Vector2(1f, 0f);
            fr.sizeDelta = new Vector2(-128f, fr.sizeDelta.y); fr.anchoredPosition = new Vector2(0f, fr.anchoredPosition.y);
            f.GetComponent<Image>().pixelsPerUnitMultiplier = 2f;
            ITMUI.Contorno(f.GetComponent<Image>(), ITMUI.Hex("FFC93C"), 3f);
            // V2.1: o PASSE saiu (os testers não o queriam). A faixa de baixo mostra a VOLTA AO MUNDO ITM: os 6 biomas do
            // modo história com as estrelas de cada um; carregar abre o modo história.
            var t1 = ITMUI.Txt(f.transform, "T", "VOLTA AO MUNDO ITM", 26, ITMUI.Amarelo, TextAnchor.MiddleLeft);
            ITMUI.Local(t1.rectTransform, -735, 30, 290, 34); ITMUI.UmaLinha(t1, 26, 14); ITMUI.Contorno(t1, ITMUI.AzulEscuro, 2f);
            var t2 = ITMUI.Txt(f.transform, "N", "★ " + ITMHistoria.EstrelasTotal() + "<size=24> / " + (ITMHistoria.Biomas.Length * ITMHistoria.NPistas * 12) + "</size>", 40, Color.white, TextAnchor.MiddleLeft);
            ITMUI.Local(t2.rectTransform, -735, -10, 290, 48); ITMUI.Contorno(t2, ITMUI.AzulEscuro, 3f);
            var t3 = ITMUI.Txt(f.transform, "V", "modo história ▶", 18, ITMUI.Amarelo, TextAnchor.MiddleLeft);
            ITMUI.Local(t3.rectTransform, -735, -46, 280, 24);
            for (int b = 0; b < ITMHistoria.Biomas.Length; b++)
            {
                var bi = ITMHistoria.Biomas[b];
                bool aberto = ITMHistoria.BiomaAberto(b);
                float x = -440f + b * 222f;
                var moldura = ITMUI.Img(f.transform, "Bioma" + b, "Sprites/painel", aberto ? ITMUI.Hex(bi.cor) : ITMUI.Hex("3a3d50"));
                ITMUI.Local(moldura.rectTransform, x, 0, 210, 108);
                var mask = ITMUI.Img(moldura.transform, "Mascara", "Sprites/painel", Color.white);
                ITMUI.Local(mask.rectTransform, 0, 0, 200, 98); mask.gameObject.AddComponent<Mask>().showMaskGraphic = false; mask.raycastTarget = false;
                var foto = ITMUI.Img(mask.transform, "Foto", ITMHistoria.Arte(b), aberto ? Color.white : new Color(0.3f, 0.3f, 0.38f));
                ITMUI.Local(foto.rectTransform, 0, 14, 200, 416); foto.raycastTarget = false;   // V2.1g: a arte do bioma (parte do meio)
                var simbM = ITMUI.Img(moldura.transform, "Simbolo", ITMHistoria.Simbolo(b), aberto ? Color.white : new Color(0.45f, 0.45f, 0.55f)); simbM.preserveAspect = true;
                ITMUI.Local(simbM.rectTransform, -78, 34, 54, 54); simbM.raycastTarget = false;
                var faixaN = ITMUI.Img(mask.transform, "Faixa", null, new Color(0.03f, 0.04f, 0.18f, 0.72f));
                ITMUI.Local(faixaN.rectTransform, 0, -30, 200, 38); faixaN.raycastTarget = false;
                var tn = ITMUI.Txt(faixaN.transform, "T", aberto ? bi.nome + "  <color=#FFD23F>★" + ITMHistoria.EstrelasBioma(b) + "</color>" : bi.nome, 18, Color.white, TextAnchor.MiddleCenter);
                ITMUI.Encher(tn.rectTransform); ITMUI.UmaLinha(tn, 18, 10); tn.raycastTarget = false;
                if (!aberto)
                {
                    tn.text = bi.nome;
                    var cad = ITMUI.Img(mask.transform, "Cadeado", "Sprites/icone_cadeado", Color.white); cad.preserveAspect = true; cad.raycastTarget = false;
                    ITMUI.Local(cad.rectTransform, 0, 14, 44, 44);
                }
                else if (ITMHistoria.BiomaFeito(b))
                {
                    var ok = ITMUI.Txt(mask.transform, "Ok", "✔", 34, ITMUI.Hex("7CFF8A"), TextAnchor.MiddleCenter);
                    ITMUI.Local(ok.rectTransform, 74, 28, 44, 44); ITMUI.Contorno(ok, ITMUI.AzulEscuro, 3f); ok.raycastTarget = false;
                }
            }
        }

        // V2.1: abre o modo história (ecrã dos biomas)
        void AbrirHistoriaMenu()
        {
            if (painelAtual != null) return;
            PlayerPrefs.SetInt(ITMMultijogador.ChaveJogadores, 1);
            PlayerPrefs.Save();
            ITMSelecaoPersonagem.AbrirHistoriaAoEntrar = true;
            ITMHistoriaUI.AbrirNoMundo = true;   // V2.1l: a faixa VOLTA AO MUNDO vai direto aos biomas
            SceneManager.LoadScene(CenaSelecao);
        }

        int paginaPasse;
        RectTransform conteudoPasse;
        void AbrirPasse()
        {
            if (painelAtual != null) return;
            var p = NovoPainel("PASSE DE " + ITMJornada.NomeMes, 760);
            p.sizeDelta = new Vector2(1780, 760);
            int nv = ITMJornada.NivelPasse;
            paginaPasse = Mathf.Clamp(nv / 10, 0, 2);
            var info = ITMUI.Txt(p, "Info", "NÍVEL " + nv + " / " + ITMJornada.Niveis + "  ·  " + (nv < ITMJornada.Niveis ? Mathf.RoundToInt(ITMJornada.ProgressoNivel * ITMJornada.XPNivel) + " / " + ITMJornada.XPNivel + " XP para o próximo" : "COMPLETO!") +
                "\n<size=22><color=#C9A6FF>ganhas XP em todas as corridas · carrega nos quadrados dourados para RECOLHER · o passe recomeça no dia 1</color></size>", 32, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(info.rectTransform, 0, 250, 1500, 90); ITMUI.Contorno(info, ITMUI.AzulEscuro, 2f);
            var esq = ITMUI.Botao(p, "Esq", "Sprites/circulo", ITMUI.Laranja, "◀", 40, ITMUI.AzulEscuro, () => { paginaPasse = Mathf.Max(0, paginaPasse - 1); PaginaPasse(p); });
            ITMUI.Local((RectTransform)esq.transform, -830, 0, 80, 80);
            var dir = ITMUI.Botao(p, "Dir", "Sprites/circulo", ITMUI.Laranja, "▶", 40, ITMUI.AzulEscuro, () => { paginaPasse = Mathf.Min(2, paginaPasse + 1); PaginaPasse(p); });
            ITMUI.Local((RectTransform)dir.transform, 830, 0, 80, 80);
            PaginaPasse(p);
        }

        void PaginaPasse(RectTransform p)
        {
            if (conteudoPasse != null) Destroy(conteudoPasse.gameObject);
            conteudoPasse = ITMUI.Novo(p, "Pagina"); ITMUI.Local(conteudoPasse, 0, 0, 1600, 500);
            int nv = ITMJornada.NivelPasse, primeiro = paginaPasse * 10 + 1;
            float x0 = -702f, passo = 156f;
            for (int k = 0; k < 10; k++) Recompensa(conteudoPasse, primeiro + k, x0 + k * passo, 40, 140, 190, nv);
            Linha(conteudoPasse, primeiro, 10, x0, passo, -100, nv, ITMJornada.ProgressoNivel, 22);
            var pg = ITMUI.Txt(conteudoPasse, "Pg", "níveis " + primeiro + "–" + (primeiro + 9) + "   ·   página " + (paginaPasse + 1) + "/3", 24, new Color(1, 1, 1, 0.75f), TextAnchor.MiddleCenter);
            ITMUI.Local(pg.rectTransform, 0, -165, 800, 32);
            // o prémio grande desta página, por extenso
            int grande = primeiro + 9;
            var tg = ITMUI.Txt(conteudoPasse, "Grande", "NÍVEL " + (primeiro + 4) + ": " + ITMJornada.TextoPremio(primeiro + 4) + "   ·   NÍVEL " + grande + ": " + ITMJornada.TextoPremio(grande), 26, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.Local(tg.rectTransform, 0, -205, 1500, 34); ITMUI.Contorno(tg, ITMUI.AzulEscuro, 2f);
        }

        // os botões entram a deslizar da esquerda
        IEnumerator Entrada()
        {
            var finais = new Vector2[NHex + 4];
            for (int i = 0; i < NHex; i++) finais[i] = hex[i].anchoredPosition;
            for (int i = 0; i < 4; i++) finais[NHex + i] = pilulas[i].anchoredPosition;
            float t = 0;
            while (t < 1.2f)
            {
                t += Time.unscaledDeltaTime;
                for (int i = 0; i < NHex + 4; i++)
                {
                    var r = i < NHex ? hex[i] : pilulas[i - NHex];
                    float u = Mathf.Clamp01((t - i * 0.07f) / 0.45f);
                    float e = 1f - Mathf.Pow(1f - u, 3f);
                    r.anchoredPosition = finais[i] + (i < NHex ? new Vector2(-560f * (1f - e), 0) : new Vector2(0, 160f * (1f - e)));
                }
                yield return null;
            }
            for (int i = 0; i < NHex + 4; i++) (i < NHex ? hex[i] : pilulas[i - NHex]).anchoredPosition = finais[i];
        }

        void Update()
        {
            if (PedirPesadelo) { PedirPesadelo = false; if (ITMPesadelo.Aberto) AbrirPesadelo(); }
            // logo a "respirar"
            if (logo != null) logo.localScale = Vector3.one * (1f + Mathf.Sin(Time.unscaledTime * 2.2f) * 0.025f);
            if (cartaoPesadelo != null && ITMPesadelo.Aberto) cartaoPesadelo.localScale = Vector3.one * (1f + Mathf.Sin(Time.unscaledTime * 3f) * 0.025f);

            if (avisoT > 0f)
            {
                avisoT -= Time.unscaledDeltaTime;
                var c = aviso.color; c.a = Mathf.Clamp01(avisoT * 2f); aviso.color = c;
            }

            // comandos escondidos (ver ITMAdmin)
            if (ITMAdmin.TrocouFundo() && fundoMenu != null)
            {
                PlayerPrefs.SetInt("ITM_FundoTeste", ITMAdmin.FundoTeste ? 0 : 1);
                PlayerPrefs.Save();
                var sp = ITMUI.Spr(ITMAdmin.CaminhoFundo);
                if (sp != null)
                {
                    fundoMenu.sprite = sp;
                    var arf = fundoMenu.GetComponent<AspectRatioFitter>();
                    if (arf != null) arf.aspectRatio = sp.rect.width / sp.rect.height;
                }
                Avisar(ITMAdmin.FundoTeste ? "FUNDO DE TESTE" : "FUNDO ORIGINAL");
            }
            if (painelAtual == null)
            {
                var adm = ITMAdmin.Verificar();
                if (adm != null)
                {
                    painelAtual = adm;
                    var loja = adm.GetComponent<ITMLojaEmotes>();
                    if (loja != null) loja.aoFechar = AoFecharEcra;
                    var pa = adm.GetComponent<ITMAdminPainel>();
                    if (pa != null) pa.aoFechar = AoFecharEcra;
                }
                if (tCarteira != null) tCarteira.text = "x " + ITMLoja.Moedas;
            }
            else if (painelAtual.name == "UI Admin") { if (tCarteira != null) tCarteira.text = "x " + ITMLoja.Moedas; }

            if (Input.GetKeyDown(KeyCode.Escape) && painelAtual != null && painelAtual.GetComponent<ITMLojaEmotes>() == null && painelAtual.GetComponent<ITMPerfil>() == null && painelAtual.GetComponent<ITMAdminPainel>() == null && painelAtual.GetComponent<ITMTutorial>() == null && painelAtual.GetComponent<ITMCreditos>() == null && painelAtual.GetComponent<ITMPersonagensEcra>() == null && painelAtual.GetComponent<ITMDiaria>() == null) FecharPainel();

            // se o rato clicar no vazio, devolve a seleção ao teclado
            if (EventSystem.current != null && EventSystem.current.currentSelectedGameObject == null && painelAtual == null &&
                (Input.GetAxisRaw("Vertical") != 0 || Input.GetAxisRaw("Horizontal") != 0))
                EventSystem.current.SetSelectedGameObject(primeiro.gameObject);
        }

        public void MostrarLegenda(string t) { if (legenda != null) legenda.text = t; }

        void Avisar(string t)
        {
            aviso.text = t;
            avisoT = 2.2f;
        }

        void CarregouHex(int i)
        {
            if (painelAtual != null) return;
            switch (i)
            {
                case 0: // sozinho (contra os bots)
                case 1: // 2 jogadores no mesmo PC (ecrã dividido)
                    PlayerPrefs.SetInt(ITMMultijogador.ChaveJogadores, i == 0 ? 1 : 2);
                    PlayerPrefs.Save();
                    // V2.1j: 2 JOGADORES é só FREE PLAY (karts, personagens e mapas que o jogador já tem) — nada da história
                    ITMHistoria.Sair(); ITMTacasAB.EventoAtivo = -1; ITMGaragemTeste.FiltroKarts = null; ITMGaragemTeste.TemaBioma = -1;
                    ITMHistoriaUI.AbrirNaPista = ITMHistoriaUI.AbrirGaragemAoEntrar = false; ITMEventoSemana.Ativo = false;
                    if (i == 1) ITMModo.Atual = ITMModo.Modo.Corrida;
                    ITMSelecaoPersonagem.AbrirHistoriaAoEntrar = i == 0;   // V2.1: JOGAR abre o MODO HISTÓRIA (com o FREE PLAY lá dentro)
                    SceneManager.LoadScene(CenaSelecao);
                    return;
                case 2: AbrirDesafios(); return;   // (v0.9o: os PERSONAGENS estão na garagem, no botão do piloto)
                case 3:
                {
                    var perfil = ITMPerfil.Abrir();
                    painelAtual = (RectTransform)perfil.transform;
                    perfil.aoFechar = AoFecharEcra;
                    return;
                }
                // (v0.9o: os EMOTES passaram para a garagem; o MODO PESADELO é o cartão do canto)
            }
        }

        void AoFecharEcra()
        {
            painelAtual = null;
            if (tCarteira != null) tCarteira.text = "x " + ITMLoja.Moedas;
            EventSystem.current.SetSelectedGameObject(primeiro.gameObject);
        }

        // ------------------------------------------------------------ v0.9o prémio diário
        IEnumerator MostrarDiaria()
        {
            yield return new WaitForSecondsRealtime(1.1f);
            if (painelAtual != null || !ITMDiaria.Disponivel) yield break;
            var d = ITMDiaria.Abrir();
            painelAtual = (RectTransform)d.transform;
            d.aoFechar = AoFecharEcra;
        }

        // ------------------------------------------------------------ primeira vez: tutorial?
        IEnumerator PerguntarTutorial()
        {
            yield return new WaitForSecondsRealtime(1.3f);
            if (painelAtual != null) yield break;
            PlayerPrefs.SetInt(ITMTutorial.ChavePerguntado, 1);
            PlayerPrefs.Save();
            var p = NovoPainel("PRIMEIRA VEZ?", 560);
            var t = ITMUI.Txt(p, "Texto", "", 36, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(t.rectTransform, 0, 40, 780, 200);
            ITMUI.Caber(t, "Queres ver como se joga?\n<size=26>(podes ver mais tarde no botão TUTORIAL, em baixo no menu)</size>", 36, 18);
            // o VOLTAR do painel passa a ser "AGORA NÃO"
            var voltar = p.Find("Voltar");
            if (voltar != null) { ((RectTransform)voltar).anchoredPosition = new Vector2(190, -210); ITMUI.TextoDe(voltar.GetComponent<Button>()).text = "AGORA NÃO"; }
            var sim = ITMUI.Botao(p, "Sim", "Sprites/hexagono", ITMUI.Amarelo, "VER TUTORIAL", 34, ITMUI.AzulEscuro, () =>
            {
                FecharPainel();
                var tut = ITMTutorial.Abrir();
                painelAtual = (RectTransform)tut.transform;
                tut.aoFechar = AoFecharEcra;
            });
            ITMUI.Local((RectTransform)sim.transform, -190, -210, 330, 76);
            sim.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 76f;
            EventSystem.current.SetSelectedGameObject(sim.gameObject);
        }

        // ------------------------------------------------------------ modo pesadelo
        void AbrirPesadelo()
        {
            if (!ITMPesadelo.Aberto)
            {
                ITMSons.Erro();
                Avisar("MODO PESADELO: " + ITMPesadelo.ComoAbrir.ToUpper());
                return;
            }
            var p = NovoPainel("MODO PESADELO", 800);
            p.sizeDelta = new Vector2(1300, 800);
            p.GetComponent<Image>().color = ITMUI.Hex("2A0E16");
            var t = ITMUI.Txt(p, "Texto", "", 30, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(t.rectTransform, 0, 215, 1150, 130);
            ITMUI.Caber(t, "Ficaste preso na pizzaria abandonada. Encontra as 4 peças do teu kart, monta-o na oficina e FOGE antes das 6 da manhã.\n<size=24>Só cabem 2 peças nos bolsos · Q (ou clique direito) = FLASH que atordoa o Paulo · a 1.ª fuga dá o <color=#FF2A4A>KART PESADELO</color> " +
                (ITMLoja.KartDesbloqueado(ITMPesadelo.ChaveKart) ? "<color=#7CFF8A>(já é teu ✔)</color>" : "") + "</size>", 30, 16);
            Noite(p, 1, -300, "NOITE NORMAL", "o Paulo Animatronic anda à tua procura", 3, true);
            Noite(p, 2, 300, "6.ª NOITE", "o Paulo Golden e o Animatronic... mais rápidos", 4, ITMPesadelo.SextaAberta);
        }

        void Noite(RectTransform p, int noite, float x, string titulo, string sub, int premio, bool aberta)
        {
            bool feita = ITMProgresso.Flag(noite == 1 ? "pesadelo_1" : "pesadelo_2");
            var c = ITMUI.Img(p, "Noite" + noite, "Sprites/painel", aberta ? (noite == 1 ? ITMUI.Hex("5A1420") : ITMUI.Hex("6B5210")) : ITMUI.Hex("333038"));
            ITMUI.Local(c.rectTransform, x, -40, 540, 330);
            c.pixelsPerUnitMultiplier = 2f;
            var carta = ITMUI.Img(c.transform, "Carta", ITMVariantes.Carta(premio, 0), aberta ? Color.white : new Color(0.3f, 0.3f, 0.3f));
            ITMUI.Local(carta.rectTransform, -170, 0, 160, 195);
            carta.preserveAspect = true;
            var tt = ITMUI.Txt(c.transform, "T", titulo, 44, noite == 1 ? ITMUI.Hex("FF5A5A") : ITMUI.Amarelo, TextAnchor.MiddleLeft);
            ITMUI.Local(tt.rectTransform, 80, 110, 330, 56);
            ITMUI.UmaLinha(tt, 44, 20);
            ITMUI.Contorno(tt, Color.black, 2);
            var ts = ITMUI.Txt(c.transform, "S", "", 24, Color.white, TextAnchor.UpperLeft);
            ITMUI.Local(ts.rectTransform, 80, 10, 330, 130);
            ITMUI.Caber(ts, sub + "\n<color=#FFD23F>prémio: " + ITMPersonagens.ITMElenco.Nomes[premio].ToUpper() + "</color>" +
                (feita ? "\n<color=#7CFF8A>FUGISTE ✔</color>" : !aberta ? "\n<color=#FF8080>foge primeiro na noite normal</color>" : ""), 24, 12);
            var b = ITMUI.Botao(c.transform, "Jogar", "Sprites/hexagono", aberta ? ITMUI.Laranja : ITMUI.Hex("555060"), aberta ? "JOGAR" : "FECHADA", 34, ITMUI.AzulEscuro, () =>
            {
                if (!aberta) { ITMSons.Erro(); return; }
                ITMPesadelo.Comecar(noite);
            });
            ITMUI.Local((RectTransform)b.transform, 80, -115, 300, 70);
            b.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 70f;
        }

        // ------------------------------------------------------------ desafios do dia e da semana
        void AbrirDesafios()
        {
            var p = NovoPainel("DESAFIOS", 860);
            ((RectTransform)p).sizeDelta = new Vector2(1300, 860);
            var dia = ITMDesafios.DoDia();
            for (int i = 0; i < dia.Count; i++) LinhaDesafio(p, dia[i], 250 - i * 130, false);
            var b = ITMUI.Txt(p, "Bonus", ITMDesafios.BonusRecebido ? "BÓNUS DOS 3 DESAFIOS: RECEBIDO!" : "faz os 3 de hoje: bónus de +" + ITMDesafios.PremioBonus + " moedas",
                              28, ITMDesafios.BonusRecebido ? ITMUI.Hex("3CB44B") : ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.Local(b.rectTransform, 0, -120, 1100, 40);
            ITMUI.Contorno(b, ITMUI.AzulEscuro, 2);
            LinhaDesafio(p, ITMDesafios.DaSemana(), -210, true);
            // v0.9o: desafio de amigo no contra-relógio (código copiado)
            var bc = ITMUI.Botao(p, "ColarCodigo", "Sprites/hexagono", ITMUI.Hex("2F6BEA"), "COLAR CÓDIGO DE UM AMIGO", 26, Color.white, () => { var msg = ITMDesafioAmigo.Colar().Split('\n'); ITMAvisos.Mostrar(msg[0], msg.Length > 1 ? msg[1].Replace("<size=32>", "").Replace("<size=30>", "").Replace("</size>", "") : "", ITMUI.Hex("2F6BEA")); });
            ITMUI.Local((RectTransform)bc.transform, 465, -360, 290, 70); ITMUI.UmaLinha(ITMUI.TextoDe(bc), 26, 12);
            var brec = ITMUI.Botao(p, "Recordes", "Sprites/hexagono", ITMUI.Amarelo, "RANKING DO CONTRA-RELÓGIO", 24, ITMUI.AzulEscuro, ITMRecordesEcra.Abrir);   // v0.9p
            ITMUI.Local((RectTransform)brec.transform, -465, -360, 290, 70); ITMUI.UmaLinha(ITMUI.TextoDe(brec), 24, 12);
            // V2.1l: missões das personagens e evento da semana
            var bmis = ITMUI.Botao(p, "Missoes", "Sprites/hexagono", ITMUI.Hex("3FE0D0"), "MISSÕES · " + ITMMissoes.FeitasTotal() + "/" + (ITMPersonagens.ITMElenco.Total * 3), 24, ITMUI.AzulEscuro, ITMMissoes.Abrir);
            ITMUI.Local((RectTransform)bmis.transform, -155, -360, 290, 70); ITMUI.UmaLinha(ITMUI.TextoDe(bmis), 24, 12);
            var bev = ITMUI.Botao(p, "Evento", "Sprites/hexagono", ITMUI.Hex("FF7A1A"), "EVENTO: " + ITMEventoSemana.Atual.nome + (ITMEventoSemana.Feito ? " (FEITO)" : ""), 24, Color.white, ITMEventoSemana.AbrirJanela);
            ITMUI.Local((RectTransform)bev.transform, 155, -360, 290, 70); ITMUI.UmaLinha(ITMUI.TextoDe(bev), 24, 12);
            var r = ITMUI.Txt(p, "Renova", "novos desafios daqui a " + ITMDesafios.TempoAteAmanha() + " · sem castigos se faltares um dia", 24, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(r.rectTransform, 0, -300, 1100, 36);
        }

        void LinhaDesafio(Transform p, ITMDesafios.Desafio d, float y, bool semanal)
        {
            var c = ITMUI.Img(p, "Desafio", "Sprites/painel", d.feito ? new Color(0.24f, 0.7f, 0.29f, 0.95f) : (semanal ? new Color(0.61f, 0.3f, 1f, 0.9f) : new Color(0.07f, 0.09f, 0.29f, 0.9f)));
            ITMUI.Local(c.rectTransform, 0, y, 1150, 112);
            c.pixelsPerUnitMultiplier = 2.5f;
            var t = ITMUI.Txt(c.transform, "Texto", (semanal ? "<color=#FFD23F>SEMANAL:</color> " : "") + ITMDesafios.Texto(d), 30, Color.white, TextAnchor.MiddleLeft);
            ITMUI.Local(t.rectTransform, -120, 18, 860, 50);
            var fundo = ITMUI.Img(c.transform, "Barra", "Sprites/pilula", new Color(0, 0, 0, 0.45f));
            ITMUI.Local(fundo.rectTransform, -120, -26, 860, 20);
            fundo.pixelsPerUnitMultiplier = 8f;
            var ench = ITMUI.Img(fundo.transform, "Enche", null, d.feito ? Color.white : ITMUI.Amarelo);
            var er = ench.rectTransform;
            er.anchorMin = Vector2.zero; er.anchorMax = new Vector2(Mathf.Clamp01(d.progresso / (float)Mathf.Max(1, d.meta)), 1);
            er.offsetMin = new Vector2(3, 3); er.offsetMax = new Vector2(-3, -3);
            var pr = ITMUI.Txt(c.transform, "Premio", d.feito ? "FEITO!" : d.progresso + "/" + d.meta + "\n<size=24>+" + d.premio + " moedas</size>", 30, d.feito ? Color.white : ITMUI.Amarelo, TextAnchor.MiddleRight);
            ITMUI.Local(pr.rectTransform, 440, 0, 230, 96);
            ITMUI.Contorno(pr, ITMUI.AzulEscuro, 2);
        }

        void CarregouPilula(int i)
        {
            if (painelAtual != null) return;
            switch (i)
            {
                case 0: AbrirOpcoes(); break;
                case 1:
                {
                    var tut = ITMTutorial.Abrir();
                    painelAtual = (RectTransform)tut.transform;
                    tut.aoFechar = AoFecharEcra;
                    break;
                }
                case 2:
                {
                    var cr = ITMCreditos.Abrir();
                    painelAtual = (RectTransform)cr.transform;
                    cr.aoFechar = AoFecharEcra;
                    break;
                }
                case 99: AbrirTexto("CONTROLOS",
                    "<color=#FFD23F>W / CIMA</color>   Acelerar  ·  <color=#FFD23F>S / BAIXO</color>   Travar\n" +
                    "<color=#FFD23F>A D / SETAS</color>   Virar\n" +
                    "<color=#FFD23F>ESPAÇO</color>   toque = saltinho · segurar a virar = DRIFT\n<size=26>(larga para o MINI-TURBO: claro > forte > ULTRA)</size>\n" +
                    "<color=#FFD23F>ESPAÇO no ar</color>   truque (turbo ao aterrar)\n" +
                    "<color=#FFD23F>E</color>   Usar item  ·  <color=#FFD23F>R</color>   Voltar à pista  ·  <color=#FFD23F>ESC</color>   Pausa\n" +
                    "<size=26>Arranque perfeito: acelera logo que as 5 luzes apagam · Vácuo: cola-te atrás de um kart</size>\n" +
                    "<size=24><color=#7FE7FF>2 JOGADORES</color>: J1 = WASD, ESPAÇO, E, R · J2 = SETAS, SHIFT dir., ENTER, BACKSPACE</size>"); break;
                case 98: AbrirTexto("CRÉDITOS",
                    "<color=#FFD23F>ITM KART</color>\nUm jogo da turma do ITM\n\n" +
                    "Augusto · João · Mourão · Paulo\n\n" +
                    "<size=24>Base: Unity Karting Microgame\nLetra: Archivo Black (SIL OFL)</size>"); break;
                case 3:
#if UNITY_EDITOR
                    UnityEditor.EditorApplication.isPlaying = false;
#else
                    Application.Quit();
#endif
                    break;
            }
        }

        // ------------------------------------------------------------ painéis
        RectTransform NovoPainel(string titulo, float h)
        {
            var escuro = ITMUI.Img(palco.parent, "Escurecer", null, new Color(0.03f, 0.04f, 0.15f, 0.65f));
            ITMUI.Encher(escuro.rectTransform);
            escuro.raycastTarget = true;
            // v0.9o: painel no estilo novo (azul-noite, faixa amarela com o título, borda clara)
            var p = ITMUI.Img(escuro.transform, "Painel", "Sprites/painel", new Color(0.05f, 0.07f, 0.25f, 0.97f));
            ITMUI.Local(p.rectTransform, 0, 0, 900, h);
            ITMUI.Contorno(p, new Color(1f, 1f, 1f, 0.2f), 4f);
            var fx = ITMUI.Img(p.transform, "Faixa", "Sprites/pilula", ITMUI.Amarelo);
            ITMUI.Local(fx.rectTransform, 0, h * 0.5f, 620, 92);
            ITMUI.Sombra(fx, new Color(0, 0, 0, 0.4f), 5f);
            var t = ITMUI.Txt(fx.transform, "Titulo", titulo, 54, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            ITMUI.Encher(t.rectTransform); ITMUI.UmaLinha(t, 54, 22);
            var voltar = ITMUI.Botao(p.transform, "Voltar", "Sprites/hexagono", ITMUI.Laranja, "VOLTAR", 38, ITMUI.AzulEscuro, FecharPainel);
            ITMUI.Local((RectTransform)voltar.transform, 0, -h * 0.5f + 70, 300, 76);
            voltar.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 76f;
            painelAtual = escuro.rectTransform;
            StartCoroutine(Abrir(p.rectTransform));
            EventSystem.current.SetSelectedGameObject(voltar.gameObject);
            return p.rectTransform;
        }

        IEnumerator Abrir(RectTransform r)
        {
            float t = 0;
            while (t < 0.25f && r != null)
            {
                t += Time.unscaledDeltaTime;
                float u = Mathf.Clamp01(t / 0.25f);
                float e = 1f + 2.2f * Mathf.Pow(u - 1f, 3f) + 1.2f * Mathf.Pow(u - 1f, 2f); // pequeno "salto"
                r.localScale = Vector3.one * e;
                yield return null;
            }
            if (r != null) r.localScale = Vector3.one;
        }

        void FecharPainel()
        {
            if (painelAtual != null) Destroy(painelAtual.gameObject);
            painelAtual = null;
            EventSystem.current.SetSelectedGameObject(primeiro.gameObject);
        }

        void AbrirTexto(string titulo, string corpo)
        {
            var p = NovoPainel(titulo, 640);
            var t = ITMUI.Txt(p, "Corpo", corpo, 36, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(t.rectTransform, 0, 10, 780, 380);
            t.lineSpacing = 1.1f;
        }

        void AbrirOpcoes()
        {
            var p = NovoPainel("OPÇÕES", 840);   // v0.9s: mais alto, o REPOR já não fica por cima do VOLTAR
            float vol = PlayerPrefs.GetFloat("ITM_Volume", 1f);

            Text tVol = null, tEcra = null, tQual = null, tAssist = null;
            System.Action atualizar = () =>
            {
                tVol.text = "VOLUME:  " + Mathf.RoundToInt(AudioListener.volume * 100f) + "%";
                tEcra.text = "ECRÃ INTEIRO:  " + (Screen.fullScreen ? "SIM" : "NÃO");
                var q = QualitySettings.names;
                tQual.text = "GRÁFICOS:  " + (q.Length > 0 ? q[QualitySettings.GetQualityLevel()].ToUpper() : "-");
                tAssist.text = "CONDUÇÃO ASSISTIDA:  " + (ITMAssistencia.Ligada ? "SIM" : "NÃO") + "\n<size=22>(acelera sozinho e não sai da estrada)</size>";
            };

            tVol = Linha(p, 250, null);
            var menos = ITMUI.Botao(p, "Menos", "Sprites/pilula", ITMUI.Laranja, "-", 50, ITMUI.AzulEscuro, () => { MudarVolume(-0.1f); atualizar(); });
            ITMUI.Local((RectTransform)menos.transform, -330, 250, 90, 62);
            var mais = ITMUI.Botao(p, "Mais", "Sprites/pilula", ITMUI.Laranja, "+", 50, ITMUI.AzulEscuro, () => { MudarVolume(0.1f); atualizar(); });
            ITMUI.Local((RectTransform)mais.transform, 330, 250, 90, 62);

            var ecra = ITMUI.Botao(p, "Ecra", "Sprites/painel", new Color(1, 1, 1, 0.08f), null, 0, Color.white, () => { Screen.fullScreen = !Screen.fullScreen; StartCoroutine(DepoisDeUmFrame(atualizar)); });
            ITMUI.Local((RectTransform)ecra.transform, 0, 160, 760, 70);
            tEcra = Linha(ecra.transform, 0, null);

            var qual = ITMUI.Botao(p, "Qualidade", "Sprites/painel", new Color(1, 1, 1, 0.08f), null, 0, Color.white, () =>
            {
                int n = QualitySettings.names.Length;
                if (n > 0) QualitySettings.SetQualityLevel((QualitySettings.GetQualityLevel() + 1) % n, true);
                atualizar();
            });
            ITMUI.Local((RectTransform)qual.transform, 0, 70, 760, 70);
            tQual = Linha(qual.transform, 0, null);

            var assist = ITMUI.Botao(p, "Assistida", "Sprites/painel", new Color(1, 1, 1, 0.08f), null, 0, Color.white, () => { ITMAssistencia.Ligada = !ITMAssistencia.Ligada; atualizar(); });
            ITMUI.Local((RectTransform)assist.transform, 0, -40, 760, 96);
            tAssist = Linha(assist.transform, 0, null);
            ITMUI.Local(tAssist.rectTransform, 0, 0, 740, 90);

            // só para testes: volta a 0 moedas e bloqueia tudo outra vez
            var repor = ITMUI.Botao(p, "Repor", "Sprites/painel", new Color(0.9f, 0.22f, 0.27f, 0.9f), "REPOR PROGRESSO (TESTE)", 28, Color.white, () =>
            {
                ITMLoja.ReporProgresso();
                tCarteira.text = "x " + ITMLoja.Moedas;
                Avisar("PROGRESSO REPOSTO: 0 MOEDAS");
            });
            ITMUI.Local((RectTransform)repor.transform, 0, -160, 560, 58);

            AudioListener.volume = vol;
            atualizar();
        }

        IEnumerator DepoisDeUmFrame(System.Action a) { yield return null; yield return null; a(); }

        Text Linha(Transform pai, float y, string s)
        {
            var t = ITMUI.Txt(pai, "Linha", s ?? "", 40, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(t.rectTransform, 0, y, 560, 60);
            return t;
        }

        static void MudarVolume(float d)
        {
            float v = Mathf.Clamp01(Mathf.Round((AudioListener.volume + d) * 10f) / 10f);
            AudioListener.volume = v;
            PlayerPrefs.SetFloat("ITM_Volume", v);
        }
    }
}
