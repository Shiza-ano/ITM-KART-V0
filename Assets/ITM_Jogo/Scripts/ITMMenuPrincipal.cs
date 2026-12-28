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
        Text aviso, legenda, tCarteira;
        float avisoT;
        Button primeiro;
        // nome, frase por baixo, ícone
        static readonly string[][] Itens =
        {
            new[] { "JOGAR", "entra no teu galpão e escolhe uma porta", "jogar" }, new[] { "2 JOGADORES", "ecrã dividido no mesmo PC", "dois" },
            new[] { "JOGAR COM AMIGOS", "online, 2 a 5 jogadores", "amigos" }, new[] { "DESAFIOS", "do dia e da semana", "desafios" },
            new[] { "PERFIL", "maestria, conquistas, taças e recordes", "perfil" }, new[] { "LOJA", "decoração, pilotos e karts", "loja" },
            new[] { "EQUIPAS", "a tua equipa contra as outras", "equipas" }, new[] { "OPÇÕES", "som, gráficos e comandos", "opcoes" },
            new[] { "TUTORIAL", "aprende a conduzir", "controlos" }, new[] { "CRÉDITOS", "quem fez o jogo", "creditos" }, new[] { "SAIR", "fechar o jogo", "sair" },
        };
        readonly Image[] icones = new Image[Itens.Length]; readonly Button[] botoes = new Button[Itens.Length]; Text legendaSub;
        static readonly Color CorIcone = new Color(0.36f, 0.78f, 1f);
        GameObject lojaMenu;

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
            // 22/12 MENU ESTILO LEGO STAR WARS: elenco 3D nas rochas, logo ao centro em cima e uma barra de ícones em baixo.
            // O nome do ícone escolhido aparece por baixo; as setas (ou o rato) mudam de ícone. JOGAR leva ao GALPÃO.
            ITMGalpao.Origem = false;
            ITMMenuCena.Criar();
            var logoImg = ITMUI.Img(palco, "Logo", "logo_itm_kart", Color.white);
            logo = ITMUI.PosC(logoImg.rectTransform, 960, 172, 620, 290); Ancorar(logo, 0.5f, 1f); logoImg.preserveAspect = true; logoImg.raycastTarget = false;

            var barra = ITMUI.Img(palco, "Barra", "Fundos/barra_menu", Color.white); barra.raycastTarget = false;
            barra.rectTransform.anchorMin = Vector2.zero; barra.rectTransform.anchorMax = new Vector2(1f, 0f); barra.rectTransform.pivot = new Vector2(0.5f, 0f);
            barra.rectTransform.sizeDelta = new Vector2(0f, 300f); barra.rectTransform.anchoredPosition = Vector2.zero;

            for (int i = 0; i < Itens.Length; i++)
            {
                int k = i; bool grande = i == 0;
                var b = ITMUI.Botao(palco, "Botao_" + Itens[i][0], "Sprites/circulo", new Color(1f, 1f, 1f, 0f), null, 0, Color.white, () => Carregou(k));
                ITMUI.PosC((RectTransform)b.transform, 960f + (i - (Itens.Length - 1) * 0.5f) * 98f, 880, 92, 92); Ancorar((RectTransform)b.transform, 0.5f, 0f);
                b.transition = Selectable.Transition.None;
                var ic = ITMUI.Img(b.transform, "Icone", "Sprites/icone_" + Itens[i][2], CorIcone); ic.preserveAspect = true; ic.raycastTarget = false;
                ITMUI.Local(ic.rectTransform, 0, 0, 62, 62); ITMUI.Sombra(ic, new Color(0f, 0.02f, 0.12f, 0.8f), 3f);
                var nav = b.navigation; nav.mode = Navigation.Mode.Explicit; b.navigation = nav;
                var dica = b.gameObject.AddComponent<ITMDica>(); dica.texto = Itens[i][0]; dica.menu = this;
                icones[i] = ic; botoes[i] = b;
                if (grande) primeiro = b;
            }
            for (int i = 0; i < botoes.Length; i++)
            {
                var nav = botoes[i].navigation; nav.selectOnLeft = botoes[(i + botoes.Length - 1) % botoes.Length]; nav.selectOnRight = botoes[(i + 1) % botoes.Length]; botoes[i].navigation = nav;
            }
            legenda = ITMUI.Txt(palco, "Legenda", "", 46, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(legenda.rectTransform, 960, 976, 1100, 60); Ancorar(legenda.rectTransform, 0.5f, 0f); ITMUI.Contorno(legenda, ITMUI.AzulEscuro, 3f);
            legendaSub = ITMUI.Txt(palco, "LegendaSub", "", 25, ITMUI.AzulCeu, TextAnchor.MiddleCenter);
            ITMUI.PosC(legendaSub.rectTransform, 960, 1026, 1200, 36); Ancorar(legendaSub.rectTransform, 0.5f, 0f);

            aviso = ITMUI.Txt(palco, "Aviso", "", 54, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(aviso.rectTransform, 960, 720, 1100, 80);
            ITMUI.Contorno(aviso, ITMUI.AzulEscuro, 3);

            // carteira de moedas (debaixo do logo)
            var cart = ITMUI.Img(palco, "Carteira", "Sprites/pilula", ITMUI.Hex("1E2240"));
            ITMUI.PosC(cart.rectTransform, 1780, 62, 210, 66); Ancorar(cart.rectTransform, 1f, 1f);
            ITMUI.Contorno(cart, ITMUI.Amarelo, 2f); ITMUI.Sombra(cart, new Color(0f, 0f, 0.1f, 0.55f), 4f);
            cart.pixelsPerUnitMultiplier = 128f / 66f;
            var icMoeda = ITMUI.Img(cart.transform, "Moeda", "Sprites/moeda", Color.white);
            ITMUI.Local(icMoeda.rectTransform, -62, 0, 54, 54); icMoeda.preserveAspect = true;
            tCarteira = ITMUI.Txt(cart.transform, "Valor", "x " + ITMLoja.Moedas, 36, ITMUI.Amarelo, TextAnchor.MiddleLeft);
            ITMUI.Local(tCarteira.rectTransform, 30, 0, 130, 60); ITMUI.UmaLinha(tCarteira, 36, 16);   // 21/12: 9 algarismos partiam em duas linhas
            // V2.1r: as JOIAS também à vista no menu (ao lado das moedas)
            var cartJ = ITMUI.Img(palco, "CarteiraJoias", "Sprites/pilula", ITMUI.Hex("1E2240"));
            ITMUI.PosC(cartJ.rectTransform, 1560, 62, 190, 66); Ancorar(cartJ.rectTransform, 1f, 1f);
            ITMUI.Contorno(cartJ, ITMUI.LaranjaClaro, 2f); ITMUI.Sombra(cartJ, new Color(0f, 0f, 0.1f, 0.55f), 4f);
            cartJ.pixelsPerUnitMultiplier = 128f / 66f;
            var icJ = ITMUI.Img(cartJ.transform, "Joia", "Sprites/joia", Color.white); icJ.preserveAspect = true;
            ITMUI.Local(icJ.rectTransform, -58, 0, 52, 52);
            var tJ = ITMUI.Txt(cartJ.transform, "Valor", "x " + ITMGemas.Joias, 36, ITMUI.LaranjaClaro, TextAnchor.MiddleLeft);
            ITMUI.Local(tJ.rectTransform, 25, 0, 120, 60); ITMUI.UmaLinha(tJ, 36, 16);



            // aviso de desafios novos (um ponto em cima do botão DESAFIOS)
            int porFazer = 0;
            foreach (var d in ITMDesafios.DoDia()) if (!d.feito) porFazer++;
            if (porFazer > 0)
            {
                var ponto = ITMUI.Img(botoes[3].transform, "Novos", "Sprites/circulo", ITMUI.Vermelho);
                ITMUI.Local(ponto.rectTransform, 28, 28, 36, 36);
                var pt = ITMUI.Txt(ponto.transform, "N", porFazer.ToString(), 22, Color.white, TextAnchor.MiddleCenter);
                ITMUI.Encher(pt.rectTransform);
            }

            ITMModo.Terminar();
            ITMGalpao.Ativo = false;
            ITMDesbloqueios.Verificar();
            StartCoroutine(Entrada());
            // primeira vez: pergunta UMA vez se quer ver o tutorial (depois fica no botão TUTORIAL)
            if (!PlayerPrefs.HasKey(ITMTutorial.ChavePerguntado)) StartCoroutine(PerguntarTutorial());
            else if (ITMDiaria.Disponivel) StartCoroutine(MostrarDiaria());   // v0.9o: prémio diário
            EventSystem.current.SetSelectedGameObject(primeiro.gameObject);
        }

        // ------------------------------------------------------------ v0.9o JOGAR JÁ
        // ------------------------------------------------------------ V2 IDENTIDADE VISUAL (botões e painéis iguais em todo o menu)
        static readonly Color CorJogar = ITMUI.Laranja, CorSecundario = ITMUI.Amarelo, CorJogarJa = ITMUI.Azul;
        static readonly Color CorPainel = new Color(0.071f, 0.078f, 0.165f, 0.9f);

        // as posições do layout estão em 1920x1080 a contar do canto de cima à esquerda; isto prende o elemento a outro
        // canto (direita / baixo) para nada ficar cortado ou por cima dos pilotos noutras proporções de ecrã
        static void Ancorar(RectTransform r, float ax, float ay)
        {
            if (r == null) return;
            var p = r.anchoredPosition;
            r.anchorMin = r.anchorMax = new Vector2(ax, ay);
            r.anchoredPosition = new Vector2(p.x - ax * 1920f, p.y + (1f - ay) * 1080f);
        }

        // a barra sobe e o nome do ícone aparece
        IEnumerator Entrada()
        {
            var r = botoes; var fim = new Vector2[r.Length]; for (int i = 0; i < r.Length; i++) fim[i] = ((RectTransform)r[i].transform).anchoredPosition;
            for (float t = 0f; t < 1.1f; t += Time.unscaledDeltaTime)
            {
                for (int i = 0; i < r.Length; i++) { float u = Mathf.Clamp01((t - i * 0.05f) / 0.45f), e = 1f - Mathf.Pow(1f - u, 3f); ((RectTransform)r[i].transform).anchoredPosition = fim[i] - new Vector2(0f, 220f * (1f - e)); }
                yield return null;
            }
            for (int i = 0; i < r.Length; i++) ((RectTransform)r[i].transform).anchoredPosition = fim[i];
        }

        // o ícone escolhido fica amarelo e maior; o nome aparece por baixo da barra
        void Destacar()
        {
            if (botoes == null) return;   // o código mudou com o jogo aberto
            var es = EventSystem.current; var sel = es != null ? es.currentSelectedGameObject : null;
            for (int i = 0; i < botoes.Length; i++)
            {
                bool on = sel == botoes[i].gameObject; float a = on ? 1.32f : 1f;
                icones[i].color = Color.Lerp(icones[i].color, on ? ITMUI.Laranja : CorIcone, Time.unscaledDeltaTime * 12f);
                icones[i].transform.localScale = Vector3.Lerp(icones[i].transform.localScale, Vector3.one * a, Time.unscaledDeltaTime * 12f);
                if (on && legenda.text != Itens[i][0]) { legenda.text = Itens[i][0]; legendaSub.text = Itens[i][1]; }
            }
        }

        void Update()
        {
            Destacar();
            // logo a "respirar"
            if (logo != null) logo.localScale = Vector3.one * (1f + Mathf.Sin(Time.unscaledTime * 2.2f) * 0.025f);

            if (avisoT > 0f)
            {
                avisoT -= Time.unscaledDeltaTime;
                var c = aviso.color; c.a = Mathf.Clamp01(avisoT * 2f); aviso.color = c;
            }

            // comandos escondidos (ver ITMAdmin)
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
                    var vf = adm.GetComponent<ITMVitoriaFinal>();
                    if (vf != null) vf.aoFechar = AoFecharEcra;
                }
                if (tCarteira != null) tCarteira.text = "x " + ITMLoja.Moedas;
            }
            else if (painelAtual.name == "UI Admin") { if (tCarteira != null) tCarteira.text = "x " + ITMLoja.Moedas; }

            if (!ITMCarreiraUI.Bloqueia && Input.GetKeyDown(KeyCode.Escape) && painelAtual != null && painelAtual.GetComponent<ITMLojaEmotes>() == null && painelAtual.GetComponent<ITMPerfil>() == null && painelAtual.GetComponent<ITMAdminPainel>() == null && painelAtual.GetComponent<ITMTutorial>() == null && painelAtual.GetComponent<ITMCreditos>() == null && painelAtual.GetComponent<ITMPersonagensEcra>() == null && painelAtual.GetComponent<ITMDiaria>() == null) FecharPainel();

            // se o rato clicar no vazio, devolve a seleção ao teclado
            if (EventSystem.current != null && EventSystem.current.currentSelectedGameObject == null && painelAtual == null &&
                (Input.GetAxisRaw("Vertical") != 0 || Input.GetAxisRaw("Horizontal") != 0))
                EventSystem.current.SetSelectedGameObject(primeiro.gameObject);
        }

        // o rato por cima de um ícone escolhe-o (ITMDica)
        public void MostrarLegenda(string t)
        {
            if (string.IsNullOrEmpty(t) || painelAtual != null || EventSystem.current == null || EventSystem.current.alreadySelecting) return;
            for (int i = 0; i < Itens.Length; i++) if (Itens[i][0] == t && botoes[i] != null) EventSystem.current.SetSelectedGameObject(botoes[i].gameObject);
        }

        void Carregou(int i)
        {
            if (painelAtual != null || lojaMenu != null) return;
            switch (i)
            {
                case 0: PlayerPrefs.SetInt(ITMMultijogador.ChaveJogadores, 1); PlayerPrefs.Save(); ITMSons.Passar(); ITMGalpao.Comecar(); return;
                case 1: CarregouHex(1); return;
                case 2: ITMSons.Clique(); ITMOnlineUI.AbrirMenu(); return;
                case 3: CarregouHex(2); return;
                case 4: CarregouHex(3); return;
                case 5: ITMSons.Passar(); lojaMenu = ITMLojaUI.Abrir(palco, () => { if (lojaMenu != null) Destroy(lojaMenu); lojaMenu = null; }); return;
                case 6:
                {
                    var p = NovoPainel("EQUIPAS", 620);
                    ITMEquipas.Painel(p, 960, 500);
                    var eq = p.Find("Equipas") as RectTransform; if (eq != null) { ITMUI.Local(eq, 0, 10, eq.sizeDelta.x, eq.sizeDelta.y); eq.localScale = Vector3.one * 1.5f; }
                    return;
                }
                default: CarregouPilula(i - 7); return;
            }
        }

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
                    ITMCortina.Cena(CenaSelecao);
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
        static bool diariaVista;
        IEnumerator MostrarDiaria()
        {
            yield return new WaitForSecondsRealtime(1.1f);
            if (painelAtual != null || !ITMDiaria.Disponivel || diariaVista) yield break;
            diariaVista = true;   // 22/12: aparece 1 vez por sessão (abria de novo sempre que se voltava ao menu)
            var d = ITMDiaria.Abrir();
            painelAtual = (RectTransform)d.transform;
            d.aoFechar = AoFecharEcra;
        }

        // ------------------------------------------------------------ primeira vez: tutorial?
        // V2.1q: na 1.ª vez abre logo o COMO JOGAR (3 cartões com os comandos); dali vai-se ao tutorial completo
        IEnumerator PerguntarTutorial()
        {
            yield return new WaitForSecondsRealtime(1.3f);
            if (painelAtual != null) yield break;
            var cj = ITMComoJogar.Abrir();
            painelAtual = (RectTransform)cj.transform;
            cj.aoFechar = AoFecharEcra;
        }

        // ------------------------------------------------------------ desafios do dia e da semana
        void AbrirDesafios()
        {
            var p = NovoPainel("DESAFIOS", 860);
            ((RectTransform)p).sizeDelta = new Vector2(1300, 860);
            var dia = ITMDesafios.DoDia();
            for (int i = 0; i < dia.Count; i++) LinhaDesafio(p, dia[i], 300 - i * 118, false);
            var b = ITMUI.Txt(p, "Bonus", ITMDesafios.BonusRecebido ? "BÓNUS DOS 3 DESAFIOS: RECEBIDO!" : "faz os 3 de hoje: bónus de +" + ITMDesafios.PremioBonus + " moedas",
                              28, ITMDesafios.BonusRecebido ? ITMUI.Laranja : ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.Local(b.rectTransform, 0, -20, 1100, 40);
            ITMUI.Contorno(b, ITMUI.AzulEscuro, 2);
            LinhaDesafio(p, ITMDesafios.DaSemana(), -100, true);
            // v0.9o: desafio de amigo no contra-relógio (código copiado)
            var bc = ITMUI.Botao(p, "ColarCodigo", "Sprites/hexagono", ITMUI.Azul, "COLAR CÓDIGO DE UM AMIGO", 26, Color.white, () => { var msg = ITMDesafioAmigo.Colar().Split('\n'); ITMAvisos.Mostrar(msg[0], msg.Length > 1 ? msg[1].Replace("<size=32>", "").Replace("<size=30>", "").Replace("</size>", "") : "", ITMUI.Azul); });
            ITMUI.Local((RectTransform)bc.transform, 465, -250, 290, 70); ITMUI.UmaLinha(ITMUI.TextoDe(bc), 26, 12);
            var brec = ITMUI.Botao(p, "Recordes", "Sprites/hexagono", ITMUI.Amarelo, "RANKING DO CONTRA-RELÓGIO", 24, ITMUI.AzulEscuro, ITMRecordesEcra.Abrir);   // v0.9p
            ITMUI.Local((RectTransform)brec.transform, -465, -250, 290, 70); ITMUI.UmaLinha(ITMUI.TextoDe(brec), 24, 12);
            // V2.1r: os 4 botões numa fila a y -250 (antes estavam à altura do VOLTAR e tapavam-se)
            // V2.1l: missões das personagens e evento da semana
            var bmis = ITMUI.Botao(p, "Missoes", "Sprites/hexagono", ITMUI.LaranjaClaro, "CADERNETA · MISSÕES " + ITMMissoes.FeitasTotal() + "/" + ITMMissoes.MaxTotal, 24, ITMUI.AzulEscuro, ITMMissoes.Abrir);
            ITMUI.Local((RectTransform)bmis.transform, -155, -250, 290, 70); ITMUI.UmaLinha(ITMUI.TextoDe(bmis), 24, 12);
            var bev = ITMUI.Botao(p, "Evento", "Sprites/hexagono", ITMUI.AzulTurbo, "EVENTO: " + ITMEventoSemana.Atual.nome + (ITMEventoSemana.Feito ? " (FEITO)" : ""), 24, Color.white, ITMEventoSemana.AbrirJanela);
            ITMUI.Local((RectTransform)bev.transform, 155, -250, 290, 70); ITMUI.UmaLinha(ITMUI.TextoDe(bev), 24, 12);
            var r = ITMUI.Txt(p, "Renova", "novos desafios daqui a " + ITMDesafios.TempoAteAmanha() + " · sem castigos se faltares um dia", 24, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(r.rectTransform, 0, -182, 1100, 36);
        }

        void LinhaDesafio(Transform p, ITMDesafios.Desafio d, float y, bool semanal)
        {
            var c = ITMUI.Img(p, "Desafio", "Sprites/painel", d.feito ? new Color(0.24f, 0.7f, 0.29f, 0.95f) : (semanal ? new Color(0.61f, 0.3f, 1f, 0.9f) : new Color(0.071f, 0.078f, 0.165f, 0.9f)));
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
                    "<color=#FFD23F>SHIFT</color>   segurar a virar = DRIFT  ·  <color=#FFD23F>ESPAÇO</color>   saltar\n<size=26>(larga o SHIFT para o MINI-TURBO: azul > laranja > roxo)</size>\n" +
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
            var p = ITMUI.Img(escuro.transform, "Painel", "Sprites/painel", new Color(0.071f, 0.078f, 0.165f, 0.97f));
            ITMUI.Local(p.rectTransform, 0, 0, 900, h);
            ITMUI.Contorno(p, new Color(1f, 1f, 1f, 0.2f), 4f);
            // V2.1r: clicar FORA do painel fecha (testers); clicar no painel não
            var fora = escuro.gameObject.AddComponent<Button>(); fora.transition = Selectable.Transition.None; fora.onClick.AddListener(() => { if (painelAtual == escuro.rectTransform) FecharPainel(); });
            p.raycastTarget = true; p.gameObject.AddComponent<Button>().transition = Selectable.Transition.None;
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
            var p = NovoPainel("OPÇÕES", 960);   // V2.1q: + volumes de MÚSICA, EFEITOS e VOZES (pedido dos testers)
            float vol = PlayerPrefs.GetFloat("ITM_Volume", 1f);

            Text tVol = null, tMus = null, tEf = null, tVoz = null, tEcra = null, tQual = null, tAssist = null;
            System.Action atualizar = () =>
            {
                tVol.text = "VOLUME GERAL:  " + Mathf.RoundToInt(AudioListener.volume * 100f) + "%";
                tMus.text = "MÚSICA:  " + Mathf.RoundToInt(ITMAudio.Musica * 100f) + "%";
                tEf.text = "EFEITOS:  " + Mathf.RoundToInt(ITMAudio.Efeitos * 100f) + "%";
                tVoz.text = "VOZES:  " + Mathf.RoundToInt(ITMAudio.Vozes * 100f) + "%";
                tEcra.text = "ECRÃ INTEIRO:  " + (ITMGraficos.EcraInteiro ? "SIM" : "NÃO") + (Application.isEditor ? "  <size=22>(só no jogo exportado)</size>" : "");
                tQual.text = "GRÁFICOS:  " + ITMGraficos.Nomes[ITMGraficos.Nivel] + "  <size=22>" + ITMGraficos.Detalhe() + "</size>";
                tAssist.text = "CONDUÇÃO ASSISTIDA:  " + (ITMAssistencia.Ligada ? "SIM" : "NÃO") + "\n<size=20>(acelera sozinho)</size>";
            };
            System.Func<float, System.Action<float>, Text> linhaVol = (y, mudar) =>
            {
                var t = Linha(p, y, null); t.fontSize = 34;
                var menos = ITMUI.Botao(p, "Menos", "Sprites/pilula", ITMUI.Laranja, "-", 44, ITMUI.AzulEscuro, () => { mudar(-0.05f); ITMSons.Clique(); atualizar(); });
                ITMUI.Local((RectTransform)menos.transform, -330, y, 84, 54);
                var mais = ITMUI.Botao(p, "Mais", "Sprites/pilula", ITMUI.Laranja, "+", 44, ITMUI.AzulEscuro, () => { mudar(0.05f); ITMSons.Clique(); atualizar(); });
                ITMUI.Local((RectTransform)mais.transform, 330, y, 84, 54);
                return t;
            };
            tVol = linhaVol(320, d => MudarVolume(d * 2f));
            tMus = linhaVol(255, d => ITMAudio.Musica = Mathf.Round((ITMAudio.Musica + d) * 20f) / 20f);
            tEf = linhaVol(190, d => ITMAudio.Efeitos = Mathf.Round((ITMAudio.Efeitos + d) * 20f) / 20f);
            tVoz = linhaVol(125, d => ITMAudio.Vozes = Mathf.Round((ITMAudio.Vozes + d) * 20f) / 20f);

            var ecra = ITMUI.Botao(p, "Ecra", "Sprites/painel", new Color(1, 1, 1, 0.08f), null, 0, Color.white, () => { ITMSons.Clique(); ITMGraficos.EcraInteiro = !ITMGraficos.EcraInteiro; StartCoroutine(DepoisDeUmFrame(atualizar)); });
            ITMUI.Local((RectTransform)ecra.transform, 0, 45, 760, 64);
            tEcra = Linha(ecra.transform, 0, null); ITMUI.Local(tEcra.rectTransform, 0, 0, 740, 60);

            var qual = ITMUI.Botao(p, "Qualidade", "Sprites/painel", new Color(1, 1, 1, 0.08f), null, 0, Color.white, () =>
            {
                ITMSons.Clique();
                ITMGraficos.Nivel = (ITMGraficos.Nivel + 1) % ITMGraficos.Nomes.Length;   // V2.1r: BAIXO › MÉDIO › ALTO › ULTRA
                atualizar();
            });
            ITMUI.Local((RectTransform)qual.transform, 0, -30, 760, 64);
            tQual = Linha(qual.transform, 0, null); ITMUI.Local(tQual.rectTransform, 0, 0, 740, 60);

            var assist = ITMUI.Botao(p, "Assistida", "Sprites/painel", new Color(1, 1, 1, 0.08f), null, 0, Color.white, () => { ITMAssistencia.Ligada = !ITMAssistencia.Ligada; atualizar(); });
            ITMUI.Local((RectTransform)assist.transform, 0, -110, 760, 80);
            // REMAKE: mudar as teclas
            var bcom = ITMUI.Botao(p, "Comandos", "Sprites/painel", ITMUI.AzulTurbo, "COMANDOS (MUDAR TECLAS)", 26, Color.white, () => { ITMSons.Clique(); ITMComandosUI.Abrir(); });
            ITMUI.Local((RectTransform)bcom.transform, 0, -172, 560, 48);
            tAssist = Linha(assist.transform, 0, null);
            ITMUI.Local(tAssist.rectTransform, 0, 0, 740, 84);

            // volta a 0 moedas e bloqueia tudo outra vez
            var repor = ITMUI.Botao(p, "Repor", "Sprites/painel", new Color(0.9f, 0.22f, 0.27f, 0.9f), "REPOR PROGRESSO", 28, Color.white, () =>
            {
                ITMLoja.ReporProgresso();
                tCarteira.text = "x " + ITMLoja.Moedas;
                Avisar("PROGRESSO REPOSTO: 0 MOEDAS");
            });
            ITMUI.Local((RectTransform)repor.transform, 0, -230, 560, 56);
            // V2.1r: cópia da conta inteira num ficheiro do PC
            var bg = ITMUI.Botao(p, "GuardarConta", "Sprites/painel", ITMUI.Azul, "GUARDAR CÓPIA DA CONTA", 24, Color.white, () =>
            { if (ITMContaLocal.Guardar(ITMContaLocal.FicheiroCopia)) { ITMSons.Compra(); Avisar("CONTA GUARDADA NO PC"); } else { ITMSons.Erro(); Avisar("NÃO DEU PARA GUARDAR"); } });
            ITMUI.Local((RectTransform)bg.transform, -200, -300, 380, 56);
            var bcar = ITMUI.Botao(p, "CarregarConta", "Sprites/painel", ITMUI.Azul, "CARREGAR CÓPIA DA CONTA", 24, Color.white, () =>
            { if (ITMContaLocal.Carregar(ITMContaLocal.FicheiroCopia)) { ITMSons.Compra(); ITMCortina.Cena(Cena); } else { ITMSons.Erro(); Avisar("AINDA NÃO HÁ CÓPIA GUARDADA"); } });
            ITMUI.Local((RectTransform)bcar.transform, 200, -300, 380, 56);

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

    // V2.1r GRÁFICOS E ECRÃ (o projeto só tem 1 nível de qualidade, "DEFAULT", por isso o botão antigo não fazia nada).
    // Agora 4 níveis mexem diretamente no URP: escala de render, distância das sombras, antisserrilhado (MSAA) e LOD.
    // Fica guardado em PlayerPrefs e aplica-se logo no arranque. No Editor os valores originais do URP voltam ao sair.
    public static class ITMGraficos
    {
        public static readonly string[] Nomes = { "BAIXO", "MÉDIO", "ALTO", "ULTRA" };
        static readonly float[] Escala = { 0.7f, 0.85f, 1f, 1f };
        static readonly float[] Sombras = { 25f, 50f, 90f, 150f };
        static readonly int[] Msaa = { 1, 1, 2, 4 };
        static readonly float[] Lod = { 0.6f, 0.8f, 1f, 1.5f };

        public static int Nivel
        {
            get { return Mathf.Clamp(PlayerPrefs.GetInt("ITM_Graficos", 2), 0, Nomes.Length - 1); }
            set { PlayerPrefs.SetInt("ITM_Graficos", Mathf.Clamp(value, 0, Nomes.Length - 1)); PlayerPrefs.Save(); Aplicar(); }
        }

        public static string Detalhe()
        {
            int n = Nivel;
            return "(" + Mathf.RoundToInt(Escala[n] * 100f) + "% resolução · sombras " + Mathf.RoundToInt(Sombras[n]) + " m" + (Msaa[n] > 1 ? " · MSAA " + Msaa[n] + "x" : "") + ")";
        }

        public static bool EcraInteiro
        {
            get { return Screen.fullScreen; }
            set
            {
                if (value) { var r = Screen.currentResolution; Screen.SetResolution(r.width, r.height, FullScreenMode.FullScreenWindow); }
                else { Screen.fullScreenMode = FullScreenMode.Windowed; Screen.SetResolution(1600, 900, false); }
                PlayerPrefs.SetInt("ITM_EcraInteiro", value ? 1 : 0); PlayerPrefs.Save();
            }
        }

        static bool guardado; static float escala0, sombras0; static int msaa0, mapa0; static float lod0;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Arranque() { Aplicar(); }

        public static void Aplicar()
        {
            int n = Nivel;
            var urp = UnityEngine.Rendering.GraphicsSettings.currentRenderPipeline as UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset;
            if (urp != null)
            {
                if (!guardado)
                {
                    guardado = true; escala0 = urp.renderScale; sombras0 = urp.shadowDistance; msaa0 = urp.msaaSampleCount; lod0 = QualitySettings.lodBias;
                    mapa0 = LerInt(urp, "mainLightShadowmapResolution"); if (Application.isEditor) Application.quitting += Repor;   // no Editor não estraga o asset do URP
                }
                urp.renderScale = Escala[n];
                urp.shadowDistance = Sombras[n]; Cascatas(urp, n == 3 ? 4 : n == 0 ? 1 : 2);   // 21/12: 4 cascatas desenhavam o mapa 5 vezes por imagem
                urp.msaaSampleCount = Msaa[n];
                // 22/12 (sonda no Mónaco: 40 ms por imagem, 12 das sombras e 7,5 do SSAO): o mapa das sombras passa de 4096 para 2048
                // (só o ULTRA fica com 4096) e o SSAO só fica no ALTO e no ULTRA
                Por(urp, "mainLightShadowmapResolution", n == 3 ? 4096 : n == 0 ? 1024 : 2048);
                foreach (var f in Resources.FindObjectsOfTypeAll<UnityEngine.Rendering.Universal.ScriptableRendererFeature>()) { if (f.name.StartsWith("SSAO")) f.SetActive(n >= 2); if (f.name == "ITM Nevoa") f.SetActive(n >= 1); }
            }
            QualitySettings.lodBias = Lod[n];
        }

        static int LerInt(object urp, string nome) { var p = urp.GetType().GetProperty(nome); return p != null ? (int)p.GetValue(urp, null) : 0; }
        static void Por(object urp, string nome, int v)
        {
            var p = urp.GetType().GetProperty(nome); if (p == null || v <= 0) return; var s = p.GetSetMethod(true);
            if (s != null) s.Invoke(urp, new object[] { v });
        }

        static void Cascatas(object urp, int n)
        {
            var p = urp.GetType().GetProperty("shadowCascadeCount");   // por reflexão: o "set" nem sempre é público
            if (p != null && p.GetSetMethod(true) != null) p.GetSetMethod(true).Invoke(urp, new object[] { n });
        }

        static void Repor()
        {
            var urp = UnityEngine.Rendering.GraphicsSettings.currentRenderPipeline as UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset;
            if (urp != null && guardado) { urp.renderScale = escala0; urp.shadowDistance = sombras0; Cascatas(urp, 4); urp.msaaSampleCount = msaa0; Por(urp, "mainLightShadowmapResolution", mapa0); }
            foreach (var f in Resources.FindObjectsOfTypeAll<UnityEngine.Rendering.Universal.ScriptableRendererFeature>()) if (f.name.StartsWith("SSAO") || f.name == "ITM Nevoa") f.SetActive(true);
            QualitySettings.lodBias = lod0;
        }
    }
}
