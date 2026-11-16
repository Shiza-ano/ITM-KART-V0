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
        RawImage xadrezMenu;
        RectTransform cartaoPesadelo;
        readonly RectTransform[] pilulas = new RectTransform[4];

        void Start()
        {
            Time.timeScale = 1f;
            Canvas cv;
            palco = ITMUI.NovoCanvas("UI Menu", 0, out cv);
            fundoMenu = ITMUI.Fundo(cv.transform, ITMAdmin.CaminhoFundo, Color.white);

            // v0.9o MENU NO ESTILO NOVO (o fundo fica): faixa azul-noite à esquerda com o xadrez de corrida a deslizar e as
            // riscas laranja e amarela (como no ecrã dos mapas), botões hexagonais grandes, ícones redondos em baixo e o
            // MODO PESADELO como um cartão especial no canto (a pulsar).
            var faixaR = ITMUI.Novo(cv.transform, "FaixaEsquerda");
            faixaR.anchorMin = new Vector2(0, 0); faixaR.anchorMax = new Vector2(0, 1); faixaR.pivot = new Vector2(0, 0.5f);
            faixaR.sizeDelta = new Vector2(640, 0); faixaR.anchoredPosition = Vector2.zero; faixaR.SetSiblingIndex(1);
            var fx = faixaR.gameObject.AddComponent<Image>(); fx.color = new Color(0.05f, 0.07f, 0.25f, 0.88f); fx.raycastTarget = false;
            var xm = ITMUI.Novo(faixaR, "Xadrez"); ITMUI.Encher(xm);
            xadrezMenu = xm.gameObject.AddComponent<RawImage>(); xadrezMenu.raycastTarget = false;
            var tx = new Texture2D(2, 2, TextureFormat.RGBA32, false);
            var ca = new Color(1f, 1f, 1f, 0.07f); var cb = new Color(1f, 1f, 1f, 0f);
            tx.SetPixels(new[] { ca, cb, cb, ca }); tx.filterMode = FilterMode.Point; tx.wrapMode = TextureWrapMode.Repeat; tx.Apply();
            xadrezMenu.texture = tx; xadrezMenu.uvRect = new Rect(0, 0, 640f / 80f, 1080f / 80f);
            for (int k = 0; k < 2; k++)
            {
                var r = ITMUI.Img(faixaR, "Risca" + k, null, k == 0 ? ITMUI.Laranja : ITMUI.Amarelo);
                var rr = r.rectTransform; rr.anchorMin = new Vector2(1, 0); rr.anchorMax = new Vector2(1, 1); rr.pivot = new Vector2(0, 0.5f);
                rr.sizeDelta = new Vector2(k == 0 ? 16 : 7, 0); rr.anchoredPosition = new Vector2(k * 22, 0);
            }

            var logoImg = ITMUI.Img(palco, "Logo", "logo_itm_kart", Color.white);
            logo = ITMUI.PosC(logoImg.rectTransform, 1672, 122, 480, 240);
            logoImg.preserveAspect = true;

            string[] nomes = { "JOGAR", "2 JOGADORES", "DESAFIOS", "PERFIL" };
            string[] subs = { "garagem · pilotos · mapas · taças", "ecrã dividido no mesmo PC", "do dia e da semana", "maestria · conquistas · taças · recordes" };
            float[] ys = { 330, 470, 580, 690 };
            for (int i = 0; i < NHex; i++)
            {
                int k = i;
                bool grande = i == 0;
                var cor = grande ? ITMUI.Hex("3cc43a") : ITMUI.Laranja;
                var b = ITMUI.Botao(palco, "Botao_" + nomes[i], "Sprites/hexagono", cor, nomes[i], grande ? 66 : 42, grande ? Color.white : ITMUI.AzulEscuro, () => CarregouHex(k));
                ITMUI.PosC((RectTransform)b.transform, 300, ys[i], grande ? 500 : 440, grande ? 130 : 88);
                b.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / (grande ? 130f : 88f);
                var tb = ITMUI.TextoDe(b);
                ITMUI.UmaLinha(tb, grande ? 66 : 42, 20);
                tb.rectTransform.offsetMin = new Vector2(20, grande ? 26 : 16); tb.rectTransform.offsetMax = new Vector2(-20, grande ? -6 : -4);
                if (grande) ITMUI.Contorno(tb, ITMUI.Hex("1d6a1c"), 4f);
                var st = ITMUI.Txt(b.transform, "Sub", subs[i], grande ? 22 : 18, grande ? new Color(1, 1, 1, 0.85f) : ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
                ITMUI.Local(st.rectTransform, 0, grande ? -38 : -26, 400, 26);
                hex[i] = (RectTransform)b.transform;
                if (i == 0) primeiro = b;
            }

            // v0.9o JOGAR JÁ (repete o último mapa, modo, piloto e kart: a corrida fica a 1 clique) e o painel da JORNADA
            BotaoJogarJa();
            PainelJornada();
            ITMEquipas.Painel(palco, 1660, 870);   // v0.9p evento de equipas

            // MODO PESADELO: cartão especial (vermelho-escuro, a pulsar; cinzento e com cadeado enquanto está fechado)
            var pc = ITMUI.Botao(palco, "Pesadelo", "Sprites/painel", ITMPesadelo.Aberto ? ITMUI.Hex("5a0c16") : ITMUI.Hex("3a3440"), "", 0, Color.white, AbrirPesadelo);
            cartaoPesadelo = (RectTransform)pc.transform; ITMUI.PosC(cartaoPesadelo, 1640, 880, 420, 170);
            ITMUI.Contorno(pc.GetComponent<Image>(), ITMPesadelo.Aberto ? ITMUI.Hex("ff2a3a") : ITMUI.Hex("6a6470"), 4f);
            var tp1 = ITMUI.Txt(pc.transform, "T", "MODO PESADELO", 40, ITMPesadelo.Aberto ? ITMUI.Hex("ff4a5a") : ITMUI.Hex("9a94a0"), TextAnchor.MiddleCenter);
            ITMUI.Local(tp1.rectTransform, 0, 24, 400, 54); ITMUI.Contorno(tp1, Color.black, 3f);
            var tp2 = ITMUI.Txt(pc.transform, "S", ITMPesadelo.Aberto ? "foge da pizzaria... se conseguires" : "corre 10 vezes para abrir", 22, new Color(1, 1, 1, 0.75f), TextAnchor.MiddleCenter);
            ITMUI.Local(tp2.rectTransform, 0, -30, 400, 30);
            pc.gameObject.SetActive(ITMPesadelo.Aberto);   // v0.9o: o cartão só aparece com o comando de ADM
            if (!ITMPesadelo.Aberto)
            {
                var cad = ITMUI.Img(pc.transform, "Cadeado", "Sprites/icone_cadeado", Color.white); cad.preserveAspect = true;
                ITMUI.Local(cad.rectTransform, -170, 24, 44, 44);
            }

            string[] icones = { "icone_opcoes", "icone_controlos", "icone_creditos", "icone_sair" };
            string[] dicas = { "OPÇÕES", "TUTORIAL", "CRÉDITOS", "SAIR" };
            float[] xs = { 120, 240, 360, 480 };
            for (int i = 0; i < 4; i++)
            {
                int k = i;
                var b = ITMUI.Botao(palco, "Pilula_" + dicas[i], "Sprites/circulo", ITMUI.Hex("1a2170"), null, 0, Color.white, () => CarregouPilula(k));
                ITMUI.PosC((RectTransform)b.transform, xs[i], 880, 92, 92);
                ITMUI.Contorno(b.GetComponent<Image>(), ITMUI.Amarelo, 3f);
                var ic = ITMUI.Img(b.transform, "Icone", "Sprites/" + icones[i], ITMUI.Amarelo);
                ITMUI.Local(ic.rectTransform, 0, 0, 48, 48);
                ic.preserveAspect = true;
                var dica = b.gameObject.AddComponent<ITMDica>();
                dica.texto = dicas[i];
                dica.menu = this;
                pilulas[i] = (RectTransform)b.transform;
            }

            legenda = ITMUI.Txt(palco, "Legenda", "", 32, Color.white, TextAnchor.MiddleLeft);
            ITMUI.Pos(legenda.rectTransform, 46, 928, 700, 970);
            ITMUI.Sombra(legenda, new Color(0, 0, 0.25f, 0.9f), 2);

            aviso = ITMUI.Txt(palco, "Aviso", "", 54, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(aviso.rectTransform, 960, 980, 1200, 80);
            ITMUI.Contorno(aviso, ITMUI.AzulEscuro, 3);

            // carteira de moedas (debaixo do logo)
            var cart = ITMUI.Img(palco, "Carteira", "Sprites/pilula", ITMUI.Hex("1e1f24"));
            ITMUI.PosC(cart.rectTransform, 1672, 282, 210, 70);
            cart.pixelsPerUnitMultiplier = 128f / 70f;
            var icMoeda = ITMUI.Img(cart.transform, "Moeda", "Sprites/moeda", Color.white);
            ITMUI.Local(icMoeda.rectTransform, -62, 0, 54, 54); icMoeda.preserveAspect = true;
            tCarteira = ITMUI.Txt(cart.transform, "Valor", "x " + ITMLoja.Moedas, 36, ITMUI.Amarelo, TextAnchor.MiddleLeft);
            ITMUI.Local(tCarteira.rectTransform, 30, 0, 130, 60);

            var versao = ITMUI.Txt(palco, "Versao", "ITM KART  v0.9   ·   Augusto · João · Mourão · Paulo", 24, new Color(1, 1, 1, 0.85f), TextAnchor.LowerRight);
            ITMUI.Pos(versao.rectTransform, 1100, 1030, 1900, 1070);
            ITMUI.Sombra(versao, new Color(0, 0, 0, 0.8f), 2);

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
        void BotaoJogarJa()
        {
            int m; ITMModo.Modo modo; string nomeModo;
            UltimaCorrida(out m, out modo, out nomeModo);
            var b = ITMUI.Botao(palco, "JogarJa", "Sprites/hexagono", ITMUI.Amarelo, "JOGAR JÁ ▶", 46, ITMUI.AzulEscuro, JogarJa);
            ITMUI.PosC((RectTransform)b.transform, 300, 190, 460, 104);
            var tb = ITMUI.TextoDe(b); tb.rectTransform.offsetMin = new Vector2(20, 22); tb.rectTransform.offsetMax = new Vector2(-20, -4);
            var st = ITMUI.Txt(b.transform, "Sub", ITMMapas.Lista[m].nome + " · " + nomeModo, 18, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            ITMUI.Local(st.rectTransform, 0, -30, 420, 24); ITMUI.UmaLinha(st, 18, 12);
            b.gameObject.AddComponent<ITMPulsar>();
        }

        // o último mapa e modo jogados (ou, na 1.ª vez, a 1.ª descida A-B)
        static bool elim;
        static void UltimaCorrida(out int m, out ITMModo.Modo modo, out string nomeModo)
        {
            m = ITMMapas.Indice(PlayerPrefs.GetString("ITM_Mapa", ""));
            if (m < 0 || m >= ITMMapas.Lista.Length || !ITMMapas.Lista[m].Disponivel) m = 0;
            int mm = PlayerPrefs.HasKey("ITM_Mapa") ? ITMEscolhaMapa.ModoEscolhido : 0;
            if (mm == 4) mm = ITMMapas.Lista[m].ab ? 0 : 1;   // (as taças não se repetem assim: corrida normal nesse mapa)
            if (mm == 5 && !ITMMapas.Lista[m].ab) mm = 1;
            elim = mm == 5;
            modo = mm == 2 ? ITMModo.Modo.ContraRelogio : mm == 3 ? ITMModo.Modo.Fruta : ITMModo.Modo.Corrida;
            nomeModo = mm == 2 ? "CONTRA-RELÓGIO" : mm == 3 ? "APANHA-FRUTA" : mm == 5 ? "ELIMINAÇÃO" : ITMMapas.Lista[m].ab ? "CORRIDA A-B" : "3 VOLTAS";
        }

        void JogarJa()
        {
            if (painelAtual != null) return;
            int m; ITMModo.Modo modo; string nomeModo;
            UltimaCorrida(out m, out modo, out nomeModo);
            PlayerPrefs.SetInt(ITMMultijogador.ChaveJogadores, 1);
            ITMTacasAB.EventoAtivo = -1;
            ITMModo.Atual = modo;
            ITMEliminacao.Ativo = elim;
            ITMSelecaoPersonagem.GuardarChassis();
            PlayerPrefs.SetString("ITM_Mapa", ITMMapas.Lista[m].cena);
            PlayerPrefs.Save();
            ITMSons.Clique();
            ITMCarregamento.Ir(ITMMapas.Lista[m].cena);
        }

        // ------------------------------------------------------------ v0.9o painel da JORNADA (o que há para fazer hoje)
        void PainelJornada()
        {
            var p = ITMUI.Img(palco, "Jornada", "Sprites/painel", new Color(0.05f, 0.07f, 0.25f, 0.9f));
            ITMUI.PosC(p.rectTransform, 1660, 560, 460, 430);
            ITMUI.Contorno(p, ITMUI.Hex("B060FF"), 4f);
            float y = 175f;
            System.Func<string, int, Color, Text> L = (s, tam, c) =>
            {
                var t = ITMUI.Txt(p.transform, "L", s, tam, c, TextAnchor.MiddleLeft);
                ITMUI.Local(t.rectTransform, 0, y, 410, tam + 12); ITMUI.Contorno(t, ITMUI.AzulEscuro, 2f);
                y -= tam + 14; return t;
            };
            int nv = ITMJornada.NivelPasse;
            L("PASSE DE " + ITMJornada.NomeMes, 30, ITMUI.Hex("C9A6FF"));
            L("NÍVEL " + nv + " / " + ITMJornada.Niveis + (nv < ITMJornada.Niveis ? "  ·  próximo: " + ITMJornada.TextoPremio(nv + 1) : "  ·  COMPLETO!"), 20, Color.white);
            var barra = ITMUI.Img(p.transform, "Barra", "Sprites/pilula", new Color(1, 1, 1, 0.15f));
            ITMUI.Local(barra.rectTransform, 0, y + 4, 410, 20);
            var enche = ITMUI.Img(barra.transform, "Enche", "Sprites/pilula", ITMUI.Hex("B060FF"));
            var er = enche.rectTransform; er.anchorMin = Vector2.zero; er.anchorMax = new Vector2(Mathf.Max(0.04f, ITMJornada.ProgressoNivel), 1); er.offsetMin = er.offsetMax = Vector2.zero;
            y -= 34;
            int ps = ITMJornada.ProgressoSemana;
            L("MAPA DA SEMANA · PRÉMIOS ×2", 24, ITMUI.Amarelo);
            L(ITMJornada.NomeMapaSemana + "  ·  pódios " + Mathf.Min(ps, ITMJornada.MetaSemana) + "/" + ITMJornada.MetaSemana + (ps >= ITMJornada.MetaSemana ? " ✔" : " (+" + ITMJornada.PremioSemana + ")"), 20, Color.white);
            y -= 6;
            L("1.ª VITÓRIA DO DIA: " + (ITMJornada.VitoriaDoDiaPorGanhar ? "+" + ITMJornada.BonusVitoriaDia + " por ganhar" : "feita ✔"), 22, ITMJornada.VitoriaDoDiaPorGanhar ? ITMUI.Laranja : ITMUI.Hex("3CB44B"));
            int g = ITMJornada.GomosGratis;
            L((g > 0 ? g + " GOMO" + (g > 1 ? "S" : "") + " GRÁTIS na garagem" : "gomo grátis a cada " + ITMJornada.KmPorGomo.ToString("0") + " km") + "  ·  faltam " + ITMJornada.KmParaGomo.ToString("0") + " km", 20, ITMUI.Hex("7CE07A"));
            int porFazer = 0; foreach (var d in ITMDesafios.DoDia()) if (!d.feito) porFazer++;
            L(porFazer > 0 ? porFazer + " DESAFIO" + (porFazer > 1 ? "S" : "") + " DE HOJE POR FAZER" : "DESAFIOS DE HOJE FEITOS ✔", 22, porFazer > 0 ? Color.white : ITMUI.Hex("3CB44B"));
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
                    r.anchoredPosition = finais[i] + (i < NHex ? new Vector2(-560f * (1f - e), 0) : new Vector2(0, -160f * (1f - e)));
                }
                yield return null;
            }
            for (int i = 0; i < NHex + 4; i++) (i < NHex ? hex[i] : pilulas[i - NHex]).anchoredPosition = finais[i];
        }

        void Update()
        {
            // logo a "respirar"
            if (logo != null) logo.localScale = Vector3.one * (1f + Mathf.Sin(Time.unscaledTime * 2.2f) * 0.025f);
            if (xadrezMenu != null) { var r = xadrezMenu.uvRect; r.y = Mathf.Repeat(Time.unscaledTime * 0.25f, 2f); xadrezMenu.uvRect = r; }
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
            ITMUI.Local((RectTransform)bc.transform, 380, -360, 420, 70);
            var brec = ITMUI.Botao(p, "Recordes", "Sprites/hexagono", ITMUI.Amarelo, "RECORDES DO CONTRA-RELÓGIO", 24, ITMUI.AzulEscuro, ITMRecordesEcra.Abrir);   // v0.9p
            ITMUI.Local((RectTransform)brec.transform, -380, -360, 420, 70);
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
            var p = NovoPainel("OPÇÕES", 720);
            float vol = PlayerPrefs.GetFloat("ITM_Volume", 1f);

            Text tVol = null, tEcra = null, tQual = null, tAssist = null;
            System.Action atualizar = () =>
            {
                tVol.text = "VOLUME:  " + Mathf.RoundToInt(AudioListener.volume * 100f) + "%";
                tEcra.text = "ECRÃ INTEIRO:  " + (Screen.fullScreen ? "SIM" : "NÃO");
                var q = QualitySettings.names;
                tQual.text = "GRÁFICOS:  " + (q.Length > 0 ? q[QualitySettings.GetQualityLevel()].ToUpper() : "-");
                tAssist.text = "CONDUÇÃO ASSISTIDA:  " + (ITMAssistencia.Ligada ? "SIM" : "NÃO") + "  <size=22>(acelera sozinho e não sai da estrada)</size>";
            };

            tVol = Linha(p, 120, null);
            var menos = ITMUI.Botao(p, "Menos", "Sprites/pilula", ITMUI.Laranja, "-", 50, ITMUI.AzulEscuro, () => { MudarVolume(-0.1f); atualizar(); });
            ITMUI.Local((RectTransform)menos.transform, -330, 120, 90, 62);
            var mais = ITMUI.Botao(p, "Mais", "Sprites/pilula", ITMUI.Laranja, "+", 50, ITMUI.AzulEscuro, () => { MudarVolume(0.1f); atualizar(); });
            ITMUI.Local((RectTransform)mais.transform, 330, 120, 90, 62);

            var ecra = ITMUI.Botao(p, "Ecra", "Sprites/painel", new Color(1, 1, 1, 0.08f), null, 0, Color.white, () => { Screen.fullScreen = !Screen.fullScreen; StartCoroutine(DepoisDeUmFrame(atualizar)); });
            ITMUI.Local((RectTransform)ecra.transform, 0, 20, 760, 70);
            tEcra = Linha(ecra.transform, 0, null);

            var qual = ITMUI.Botao(p, "Qualidade", "Sprites/painel", new Color(1, 1, 1, 0.08f), null, 0, Color.white, () =>
            {
                int n = QualitySettings.names.Length;
                if (n > 0) QualitySettings.SetQualityLevel((QualitySettings.GetQualityLevel() + 1) % n, true);
                atualizar();
            });
            ITMUI.Local((RectTransform)qual.transform, 0, -80, 760, 70);
            tQual = Linha(qual.transform, 0, null);

            var assist = ITMUI.Botao(p, "Assistida", "Sprites/painel", new Color(1, 1, 1, 0.08f), null, 0, Color.white, () => { ITMAssistencia.Ligada = !ITMAssistencia.Ligada; atualizar(); });
            ITMUI.Local((RectTransform)assist.transform, 0, -180, 760, 70);
            tAssist = Linha(assist.transform, 0, null);

            // só para testes: volta a 0 moedas e bloqueia tudo outra vez
            var repor = ITMUI.Botao(p, "Repor", "Sprites/painel", new Color(0.9f, 0.22f, 0.27f, 0.9f), "REPOR PROGRESSO (TESTE)", 28, Color.white, () =>
            {
                ITMLoja.ReporProgresso();
                tCarteira.text = "x " + ITMLoja.Moedas;
                Avisar("PROGRESSO REPOSTO: 0 MOEDAS");
            });
            ITMUI.Local((RectTransform)repor.transform, 0, -270, 560, 58);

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
