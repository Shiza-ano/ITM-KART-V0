using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace ITMJogo
{
    // Comandos de admin ESCONDIDOS (só no menu principal, com CTRL + SHIFT + ALT seguros):
    //   CTRL+SHIFT+ALT+J  página de admin: liberar / bloquear personagens, versões, karts, pintura dourada,
    //                     emotes, emotes exclusivos, taças e extras (modo pesadelo, tutorial...) e mudar XP / fama
    //   CTRL+SHIFT+ALT+M  mudar o número de moedas
    //   CTRL+SHIFT+ALT+C  +10 000 moedas em QUALQUER ecrã (garagem, corrida...) — v0.9o, ver ITMFoto
    //   CTRL+SHIFT+ALT+T  título de admin brilhante (só para o jogador 1)
    //   CTRL+SHIFT+ALT+G  liga/desliga o TESTE do estilo novo (ITMEstiloNovo)
    //   CTRL+SHIFT+ALT+N  liga/desliga o TESTE do estilo Kenney em 5 personagens (ITMKenney)
    //   CTRL+SHIFT+ALT+K  GARAGEM de teste: o kart novo a evoluir em 5 níveis (ITMGaragemTeste)
    // Não aparecem em lado nenhum do jogo.
    public static class ITMAdmin
    {
        static bool Combo()
        {
            return (Input.GetKey(KeyCode.LeftControl) || Input.GetKey(KeyCode.RightControl))
                && (Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift))
                && (Input.GetKey(KeyCode.LeftAlt) || Input.GetKey(KeyCode.RightAlt) || Input.GetKey(KeyCode.AltGr));
        }

        // v0.9p CTRL+SHIFT+ALT+U = LIBERA TUDO · CTRL+SHIFT+ALT+B = TIRA TUDO (pilotos, versões, karts, emotes, taças e extras;
        // a maestria e a fama ficam como estão). Funciona em qualquer ecrã.
        public static void TudoOuNada(bool sim)
        {
            for (int id = 0; id < ITMElenco.Total; id++)
            {
                if (sim) PlayerPrefs.SetInt("ITM_Comprado_P_" + id, 1); else if (id != ITMLoja.PilotoGratis) PlayerPrefs.DeleteKey("ITM_Comprado_P_" + id);
                if (sim) PlayerPrefs.SetInt("ITM_Prata_" + id, 1); else PlayerPrefs.DeleteKey("ITM_Prata_" + id);
                if (sim) ITMProgresso.Marcar("adm_ouro_" + id); else ITMProgresso.Desmarcar("adm_ouro_" + id);
                if (sim) ITMProgresso.Marcar("adm_excl_" + id); else ITMProgresso.Desmarcar("adm_excl_" + id);
                for (int v = ITMVariantes.Sombra; v < ITMVariantes.Total; v++) { if (sim) ITMProgresso.Marcar("adm_ver_" + v + "_" + id); else ITMProgresso.Desmarcar("adm_ver_" + v + "_" + id); }
                if (!sim) { PlayerPrefs.DeleteKey("ITM_VarS_" + id); PlayerPrefs.DeleteKey("ITM_EqPts_1_" + id); PlayerPrefs.DeleteKey("ITM_EqPts_2_" + id); PlayerPrefs.DeleteKey("ITM_VarP_" + id); }
            }
            for (int k = 0; k < ITMGaragemTeste.Total; k++) { string kid = ITMGaragemTeste.IdKart(k); if (sim) ITMGaragemTeste.Dar(kid); else if (k > 0) PlayerPrefs.DeleteKey("ITM_GaragemTem_" + kid); }
            if (sim) ITMProgresso.Marcar("adm_kartouro"); else ITMProgresso.Desmarcar("adm_kartouro");
            for (int e = 0; e < ITMEmote.Total; e++) { if (sim) PlayerPrefs.SetInt("ITM_Comprado_E_" + e, 1); else PlayerPrefs.DeleteKey("ITM_Comprado_E_" + e); }
            for (int t = 0; t < ITMTacasAB.Lista.Length; t++)
                for (int e = 0; e < 5; e++) { if (sim) ITMTacasAB.Marcar(t, e); else PlayerPrefs.DeleteKey("ITM_TacaAB2_" + ITMTacasAB.Lista[t].cena + "_" + e); }
            foreach (var c in new[] { "adm_pesadelo", "adm_sexta", "pesadelo_1", "pesadelo_2", "limpo_ok", "adm_tacas", "adm_karts", "adm_historia" })   // V2.1j: + todos os biomas, pistas e mapas
                if (sim) ITMProgresso.Marcar(c); else ITMProgresso.Desmarcar(c);
            if (!sim) { PlayerPrefs.SetInt("ITM_Piloto", ITMLoja.PilotoGratis); }
            PlayerPrefs.Save();
            ITMSons.Compra();
            ITMAvisos.Mostrar(sim ? "ADMIN: TUDO LIBERADO" : "ADMIN: TUDO BLOQUEADO", "a maestria e a fama ficaram como estavam", sim ? ITMUI.Hex("3CC43A") : ITMUI.Vermelho);
        }

        // V2.1j CTRL+SHIFT+ALT+H: abre/fecha TODOS os biomas, pistas e mapas do free play (qualquer ecrã)
        public static void AlternarHistoria()
        {
            bool on = !ITMProgresso.Flag("adm_historia");
            if (on) ITMProgresso.Marcar("adm_historia"); else ITMProgresso.Desmarcar("adm_historia");
            PlayerPrefs.Save();
            ITMSons.Compra();
            ITMAvisos.Mostrar(on ? "MODO HISTÓRIA + MAPAS ABERTOS" : "MODO HISTÓRIA NORMAL", on ? "Os 6 biomas, as 24 pistas e todos os mapas do free play ficam abertos. CTRL+SHIFT+ALT+H outra vez para fechar." : "Os biomas voltam a abrir só ao vencer o boss do anterior.", ITMUI.Amarelo);
            ITMHistoriaUI.Refrescar();
        }

        // V2.1j CTRL+SHIFT+ALT+Z: ZERAR O JOGO — apaga o progresso do modo história, as joias e tira tudo (como um jogo novo).
        // As moedas, a maestria e a fama ficam.
        public static void Zerar()
        {
            for (int b = 0; b < ITMHistoria.Biomas.Length; b++)
            {
                PlayerPrefs.DeleteKey("ITM_H_T_" + b + "_0");
                for (int p = 0; p < ITMHistoria.NPistas; p++)
                {
                    PlayerPrefs.DeleteKey("ITM_H_R_" + b + "_" + p);
                    for (int e = 0; e < ITMHistoria.NEventos; e++) PlayerPrefs.DeleteKey("ITM_H_E_" + b + "_" + p + "_" + e);
                }
            }
            PlayerPrefs.DeleteKey("ITM_H_Inicio");
            ITMGemas.Gastar(ITMGemas.Joias);
            ITMHistoria.FocoBioma = -1; ITMHistoria.FocoPista = -1;
            TudoOuNada(false);
            ITMAvisos.Mostrar("ADMIN: JOGO ZERADO", "modo história do início, sem joias, só o Kart do Colégio e o piloto grátis", ITMUI.Vermelho);
            ITMHistoriaUI.Refrescar();
        }

        // CTRL+SHIFT+ALT+F: troca o fundo do menu pelo fundo de teste (e volta ao original). Só para testes.
        public static bool TrocouFundo() { return Combo() && Input.GetKeyDown(KeyCode.F); }
        public static bool FundoTeste { get { return PlayerPrefs.GetInt("ITM_FundoTeste", 0) == 1; } }
        public static string CaminhoFundo { get { return FundoTeste ? "Fundos/fundo_menu_teste" : "Fundos/fundo_menu"; } }

        // devolve o ecrã aberto (ou null)
        public static RectTransform Verificar()
        {
            if (!Combo()) return null;
            if (Input.GetKeyDown(KeyCode.J)) return (RectTransform)ITMAdminPainel.Abrir().transform;
            if (Input.GetKeyDown(KeyCode.T)) { TituloAdmin(); return null; }
            if (Input.GetKeyDown(KeyCode.M)) return PainelMoedas();
            if (Input.GetKeyDown(KeyCode.K)) return ITMGaragemTeste.Abrir(null);   // v0.8 teste: garagem com o kart a evoluir
            if (Input.GetKeyDown(KeyCode.L))
            {
                bool abriu = ITMGaragemTeste.AlternarTodos();
                ITMAvisos.Mostrar(abriu ? "TODOS OS KARTS ABERTOS" : "KARTS FECHADOS",
                    abriu ? "Os 12 karts da garagem (e o dourado) estão livres. CTRL+SHIFT+ALT+L outra vez para fechar." : "Voltou ao normal: só os Comuns, os comprados... e o resto ganha-se nos bosses.", ITMUI.Amarelo);
                return null;
            }
            if (Input.GetKeyDown(KeyCode.N))
            {
                // v0.9t: TESTE do estilo Kenney em 5 personagens (Mourão, João o Sujo, Hélder, Guna do Porto, Paula)
                bool on = ITMKenney.Alternar();
                ITMKit.LimparCache();
                ITMAvisos.Mostrar(on ? "ESTILO KENNEY LIGADO" : "ESTILO KENNEY DESLIGADO",
                    on ? "Mourão, João o Sujo, Hélder, Guna do Porto e Paula no estilo Kenney (sai e volta a entrar no ecrã). CTRL+SHIFT+ALT+N outra vez para desligar." : "As 5 personagens voltaram ao estilo normal.", ITMUI.Amarelo);
                return null;
            }
            // V2.1j: o CTRL+SHIFT+ALT+H passou para o ITMJornada (funciona em qualquer ecrã; aqui no menu disparava 2 vezes e anulava-se)
            if (Input.GetKeyDown(KeyCode.P))
            {
                // v0.9o: o MODO PESADELO só aparece no menu com este comando (volta ao carregar outra vez)
                bool on = !ITMProgresso.Flag("adm_pesadelo");
                if (on) ITMProgresso.Marcar("adm_pesadelo"); else ITMProgresso.Desmarcar("adm_pesadelo");
                PlayerPrefs.Save();
                ITMMenuPrincipal.PedirPesadelo = on;   // V2: abre logo o painel (o cartão já não aparece no menu)
                ITMAvisos.Mostrar(on ? "MODO PESADELO LIGADO" : "MODO PESADELO DESLIGADO", on ? "No menu principal abre-se logo o painel do Modo Pesadelo (o cartão não aparece no menu)." : "O Modo Pesadelo voltou a ficar fechado.", ITMUI.Amarelo);
                return null;
            }
            return null;
        }

        static void TituloAdmin()
        {
            ITMProgresso.DesbloquearTitulo("a:1");
            ITMProgresso.EquiparTitulo(1, "a:1");
            ITMAvisos.Mostrar("ADMIN", "Título « ADMIN SUPREMO DO ITM » equipado no jogador 1", ITMUI.Amarelo);
        }

        static RectTransform PainelMoedas()
        {
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Admin", 30, out cv);
            var escuro = ITMUI.Img(cv.transform, "Escuro", null, new Color(0.03f, 0.04f, 0.15f, 0.8f));
            ITMUI.Encher(escuro.rectTransform); escuro.raycastTarget = true; escuro.rectTransform.SetAsFirstSibling();
            var p = ITMUI.Img(palco, "Painel", "Sprites/painel", ITMUI.Azul);
            ITMUI.PosC(p.rectTransform, 960, 540, 700, 360);
            var t = ITMUI.Txt(p.transform, "T", "MOEDAS (ADMIN)", 48, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.Local(t.rectTransform, 0, 120, 640, 60);
            var fundo = ITMUI.Img(p.transform, "Campo", "Sprites/pilula", Color.white);
            ITMUI.Local(fundo.rectTransform, 0, 20, 500, 76);
            fundo.pixelsPerUnitMultiplier = 2f; fundo.raycastTarget = true;
            var tx = ITMUI.Txt(fundo.transform, "Texto", "", 44, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            ITMUI.Encher(tx.rectTransform); tx.supportRichText = false;
            var campo = fundo.gameObject.AddComponent<InputField>();
            campo.textComponent = tx;
            campo.contentType = InputField.ContentType.IntegerNumber;
            campo.characterLimit = 9;
            campo.targetGraphic = fundo;
            campo.text = ITMLoja.Moedas.ToString();
            var raiz = cv.gameObject;
            System.Action aplicar = () =>
            {
                int n;
                if (int.TryParse(campo.text, out n)) { ITMLoja.DefinirMoedas(Mathf.Max(0, n)); ITMAvisos.Mostrar("ADMIN", "Carteira: " + ITMLoja.Moedas + " moedas", ITMUI.Amarelo); }
                Object.Destroy(raiz);
            };
            var ok = ITMUI.Botao(p.transform, "OK", "Sprites/hexagono", ITMUI.Laranja, "GUARDAR", 36, ITMUI.AzulEscuro, aplicar);
            ITMUI.Local((RectTransform)ok.transform, -130, -110, 240, 70);
            var sair = ITMUI.Botao(p.transform, "Sair", "Sprites/hexagono", ITMUI.Azul, "SAIR", 36, Color.white, () => Object.Destroy(raiz));
            ITMUI.Local((RectTransform)sair.transform, 130, -110, 240, 70);
            if (EventSystem.current != null) EventSystem.current.SetSelectedGameObject(fundo.gameObject);
            campo.ActivateInputField();
            return (RectTransform)cv.transform;
        }
    }

    // A página de admin (CTRL+SHIFT+ALT+J no menu): escolhe-se uma coisa e LIBERA-se ou BLOQUEIA-se outra vez.
    // Bloquear volta ao estado normal (apaga o que o admin pôs), para não estragar o progresso a sério.
    public class ITMAdminPainel : MonoBehaviour
    {
        public System.Action aoFechar;

        static readonly string[] Abas = { "PERSONAGENS", "VERSÕES", "KARTS", "PINTURA", "EMOTES", "EXCLUSIVOS", "XP / FAMA", "TAÇAS", "EXTRAS" };
        // EXTRAS: flags do modo pesadelo, condições especiais e o tutorial ("@tut" = a pergunta do 1.º arranque)
        static readonly string[,] Extras =
        {
            { "MODO PESADELO no menu (só por ADM; atalho CTRL+SHIFT+ALT+P)", "adm_pesadelo" },
            { "6.ª NOITE aberta", "adm_sexta" },
            { "FUGA na NOITE NORMAL (liberta o Paulo Animatronic)", "pesadelo_1" },
            { "FUGA na 6.ª NOITE (liberta o Paulo Golden)", "pesadelo_2" },
            { "JOÃO O LIMPO: ganhou com o Sujo no Chuveiro", "limpo_ok" },
            { "TUTORIAL já perguntado (bloquear = volta a perguntar)", "@tut" },
            { "TAÇAS A-B todas abertas (sem vencer os bosses)", "adm_tacas" },
            { "TODOS OS KARTS DA GARAGEM abertos", "adm_karts" },
        };
        const int PorPagina = 24, Cols = 6;
        int aba, pagina, sel;
        RectTransform palco, grelha;
        readonly List<Image> fundosAbas = new List<Image>();
        Text tInfo, tPagina;
        RectTransform acoes;

        struct Item { public string nome; public int a, b; public string chave; }
        readonly List<Item> itens = new List<Item>();

        public static ITMAdminPainel Abrir()
        {
            Canvas cv;
            ITMUI.NovoCanvas("UI AdminPainel", 30, out cv);
            var p = cv.gameObject.AddComponent<ITMAdminPainel>();
            p.Montar(cv);
            return p;
        }

        void Montar(Canvas cv)
        {
            palco = (RectTransform)cv.transform.Find("Palco");
            var escuro = ITMUI.Img(cv.transform, "Escuro", null, new Color(0.03f, 0.03f, 0.08f, 0.94f));
            ITMUI.Encher(escuro.rectTransform); escuro.raycastTarget = true; escuro.rectTransform.SetAsFirstSibling();
            var t = ITMUI.Txt(palco, "Titulo", "ADMIN", 44, ITMUI.Vermelho, TextAnchor.MiddleLeft);
            ITMUI.Pos(t.rectTransform, 30, 20, 210, 80);
            ITMUI.Contorno(t, Color.black, 2);
            for (int i = 0; i < Abas.Length; i++)
            {
                int k = i;
                var b = ITMUI.Botao(palco, "Aba" + i, "Sprites/pilula", ITMUI.Azul, Abas[i], 22, Color.white, () => { aba = k; pagina = 0; sel = 0; Desenhar(); });
                ITMUI.PosC((RectTransform)b.transform, 300 + i * 178, 50, 172, 58);
                var tab = ITMUI.TextoDe(b);
                tab.rectTransform.offsetMin = new Vector2(8, 4); tab.rectTransform.offsetMax = new Vector2(-8, -4);
                ITMUI.UmaLinha(tab, 22, 12);
                b.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 58f;
                fundosAbas.Add(b.GetComponent<Image>());
            }
            grelha = ITMUI.Novo(palco, "Grelha");
            ITMUI.Pos(grelha, 40, 100, 1880, 720);
            var info = ITMUI.Img(palco, "Info", "Sprites/painel", new Color(0.1f, 0.12f, 0.3f, 0.95f));
            ITMUI.Pos(info.rectTransform, 40, 740, 1880, 1060);
            info.pixelsPerUnitMultiplier = 2f;
            tInfo = ITMUI.Txt(info.transform, "Texto", "", 34, Color.white, TextAnchor.UpperLeft);
            ITMUI.Local(tInfo.rectTransform, -420, 40, 960, 220);
            acoes = ITMUI.Novo(info.transform, "Acoes");
            ITMUI.Encher(acoes);
            tPagina = ITMUI.Txt(palco, "Pagina", "", 28, Color.white, TextAnchor.MiddleRight);
            ITMUI.Pos(tPagina.rectTransform, 1400, 744, 1870, 782);
            Desenhar();
        }

        // ------------------------------------------------------------ lista de cada aba
        void Encher()
        {
            itens.Clear();
            switch (aba)
            {
                case 0: case 6:
                    foreach (int id in ITMClasses.Ordem) itens.Add(new Item { nome = ITMElenco.Nomes[id], a = id });
                    break;
                case 1:
                    foreach (int id in ITMClasses.Ordem)
                    {
                        itens.Add(new Item { nome = ITMElenco.Nomes[id] + " · " + ITMVariantes.Nome(id, ITMVariantes.Prata), a = id, b = ITMVariantes.Prata });
                        itens.Add(new Item { nome = ITMElenco.Nomes[id] + " · " + ITMVariantes.Nome(id, ITMVariantes.Ouro), a = id, b = ITMVariantes.Ouro });
                    }
                    break;
                case 2:   // v0.9o: os 12 karts da garagem
                    for (int i = 0; i < ITMGaragemTeste.Total; i++)
                        itens.Add(new Item { nome = ITMGaragemTeste.NomeKart(i) + " · " + ITMGaragemTeste.NomesRaridade[ITMGaragemTeste.Raridade(i)], a = i, chave = ITMGaragemTeste.IdKart(i) });
                    break;
                case 3:
                    itens.Add(new Item { nome = "PINTURA DOURADA DOS KARTS (+" + Mathf.RoundToInt(ITMVariantes.BonusDourado) + " km/h)" });
                    break;
                case 4:
                    for (int i = 0; i < ITMEmote.Total; i++) itens.Add(new Item { nome = ITMEmote.Nome(i), a = i });
                    break;
                case 5:
                    foreach (int id in ITMClasses.Ordem) itens.Add(new Item { nome = ITMEmote.Nome(ITMEmote.Exclusivo(id)) + " (" + ITMElenco.Nomes[id] + ")", a = id });
                    break;
                case 7:
                    for (int i = 0; i < ITMTacasAB.Lista.Length; i++) itens.Add(new Item { nome = ITMTacasAB.Lista[i].nome + " (boss vencido)", a = i });
                    break;
                case 8:
                    for (int i = 0; i < Extras.GetLength(0); i++) itens.Add(new Item { nome = Extras[i, 0], chave = Extras[i, 1] });
                    break;
            }
        }

        bool Livre(Item it)
        {
            switch (aba)
            {
                case 0: return ITMLoja.PilotoDesbloqueado(it.a);
                case 1: return ITMVariantes.Desbloqueada(it.a, it.b);
                case 2: return ITMGaragemTeste.Aberto(it.a);
                case 3: return ITMVariantes.KartDouradoAberto;
                case 4: return ITMLoja.EmoteDesbloqueado(it.a);
                case 5: return ITMMaestria.EmoteExclusivo(it.a);
                case 6: return ITMMaestria.Nivel(it.a) >= ITMMaestria.NivelMax;
                case 7: return ITMTacasAB.Feito(it.a, 4);
                case 8: return it.chave == "@tut" ? PlayerPrefs.HasKey(ITMTutorial.ChavePerguntado) : ITMProgresso.Flag(it.chave);
            }
            return false;
        }

        void Liberar(Item it, bool sim)
        {
            switch (aba)
            {
                case 0:
                    if (sim) PlayerPrefs.SetInt("ITM_Comprado_P_" + it.a, 1); else PlayerPrefs.DeleteKey("ITM_Comprado_P_" + it.a);
                    break;
                case 1:
                    if (it.b == ITMVariantes.Prata) { if (sim) PlayerPrefs.SetInt("ITM_Prata_" + it.a, 1); else PlayerPrefs.DeleteKey("ITM_Prata_" + it.a); }
                    else { if (sim) ITMProgresso.Marcar("adm_ouro_" + it.a); else ITMProgresso.Desmarcar("adm_ouro_" + it.a); }
                    break;
                case 2:
                    if (sim) ITMGaragemTeste.Dar(it.chave); else PlayerPrefs.DeleteKey("ITM_GaragemTem_" + it.chave);
                    break;
                case 3:
                    if (sim) ITMProgresso.Marcar("adm_kartouro"); else ITMProgresso.Desmarcar("adm_kartouro");
                    break;
                case 4:
                    if (sim) PlayerPrefs.SetInt("ITM_Comprado_E_" + it.a, 1); else PlayerPrefs.DeleteKey("ITM_Comprado_E_" + it.a);
                    break;
                case 5:
                    if (sim) ITMProgresso.Marcar("adm_excl_" + it.a); else ITMProgresso.Desmarcar("adm_excl_" + it.a);
                    break;
                case 7:
                    for (int e = 0; e < 5; e++) { if (sim) ITMTacasAB.Marcar(it.a, e); else PlayerPrefs.DeleteKey("ITM_TacaAB2_" + ITMTacasAB.Lista[it.a].cena + "_" + e); }
                    break;
                case 8:
                    if (it.chave == "@tut") { if (sim) PlayerPrefs.SetInt(ITMTutorial.ChavePerguntado, 1); else PlayerPrefs.DeleteKey(ITMTutorial.ChavePerguntado); }
                    else if (sim) ITMProgresso.Marcar(it.chave); else ITMProgresso.Desmarcar(it.chave);
                    break;
            }
            PlayerPrefs.Save();
            ITMSons.Compra();
            Desenhar();
        }

        void LiberarTudo(bool sim)
        {
            if (aba == 6) return;
            var copia = new List<Item>(itens);
            foreach (var it in copia) Liberar(it, sim);
        }

        // XP: muda direto (sem dar as moedas outra vez); os títulos dos níveis 2 e 5 ficam desbloqueados
        void MudarXP(int id, int xp)
        {
            xp = Mathf.Clamp(xp, 0, ITMMaestria.XPNivel[ITMMaestria.NivelMax]);
            PlayerPrefs.SetInt("ITM_XP_" + id, xp);
            int n = ITMMaestria.Nivel(id);
            PlayerPrefs.SetInt("ITM_MaeN_" + id, n);
            if (n >= 2) ITMProgresso.DesbloquearTitulo("m:" + id);
            if (n >= 5) ITMProgresso.DesbloquearTitulo("d:" + id);
            PlayerPrefs.Save();
            ITMSons.Passar();
            Desenhar();
        }

        // FAMA (depois da maestria 5): muda direto, sem moedas; os títulos acompanham
        void MudarFama(int id, int xp)
        {
            ITMFama.Definir(id, xp);
            ITMSons.Passar();
            Desenhar();
        }

        // ------------------------------------------------------------ desenhar
        void Desenhar()
        {
            for (int i = 0; i < fundosAbas.Count; i++) fundosAbas[i].color = i == aba ? ITMUI.Vermelho : ITMUI.Azul;
            Encher();
            int paginas = Mathf.Max(1, Mathf.CeilToInt(itens.Count / (float)PorPagina));
            pagina = Mathf.Clamp(pagina, 0, paginas - 1);
            sel = Mathf.Clamp(sel, 0, Mathf.Max(0, itens.Count - 1));
            tPagina.text = "página " + (pagina + 1) + "/" + paginas + "  (Q / E)";
            for (int i = grelha.childCount - 1; i >= 0; i--) Destroy(grelha.GetChild(i).gameObject);
            for (int i = acoes.childCount - 1; i >= 0; i--) Destroy(acoes.GetChild(i).gameObject);

            for (int k = 0; k < PorPagina; k++)
            {
                int idx = pagina * PorPagina + k;
                if (idx >= itens.Count) break;
                var it = itens[idx];
                bool livre = Livre(it);
                string extra = aba == 6 ? "  ·  nível " + ITMMaestria.Nivel(it.a) + " (" + ITMMaestria.XP(it.a) + " XP)" + (ITMFama.Nivel(it.a) > 0 ? " · " + ITMFama.Nomes[ITMFama.Nivel(it.a)] : "") : "";
                var b = ITMUI.Botao(grelha, "Item" + idx, "Sprites/painel", livre ? new Color(0.18f, 0.6f, 0.25f) : new Color(0.55f, 0.15f, 0.18f),
                                    it.nome + extra, 22, Color.white, () => { sel = idx; Desenhar(); });
                var r = (RectTransform)b.transform;
                r.anchorMin = r.anchorMax = new Vector2(0, 1); r.pivot = new Vector2(0.5f, 0.5f);
                float w = 1840f / Cols - 10f, h = 140f;
                r.sizeDelta = new Vector2(w, h);
                r.anchoredPosition = new Vector2((k % Cols) * (w + 10f) + w * 0.5f, -((k / Cols) * (h + 10f) + h * 0.5f));
                b.GetComponent<Image>().pixelsPerUnitMultiplier = 2.5f;
                var tb = ITMUI.TextoDe(b);
                tb.resizeTextForBestFit = true; tb.resizeTextMinSize = 12; tb.resizeTextMaxSize = 24;
                if (idx == sel)
                {
                    var m = ITMUI.Img(b.transform, "Sel", "Sprites/moldura", ITMUI.Amarelo);
                    ITMUI.Encher(m.rectTransform);
                }
            }

            if (itens.Count == 0) { tInfo.text = ""; return; }
            var s = itens[sel];
            bool l = Livre(s);
            tInfo.text = Abas[aba] + "\n<color=#FFD23F>" + s.nome + "</color>\n" + (aba == 6
                ? "Maestria " + ITMMaestria.Nivel(s.a) + "  ·  " + ITMMaestria.XP(s.a) + " XP  ·  FAMA " + ITMFama.XP(s.a) + (ITMFama.Nivel(s.a) > 0 ? " (" + ITMFama.Nomes[ITMFama.Nivel(s.a)] + ")" : "")
                : (l ? "<color=#3CB44B>LIBERADO</color>" : "<color=#E63946>BLOQUEADO</color>")) +
                "\n<size=22>Bloquear volta ao normal (o que se ganhou a jogar continua).</size>";

            if (aba == 6)
            {
                int id = s.a, xp = ITMMaestria.XP(s.a);
                Acao("+100 XP", 420, 80, () => MudarXP(id, xp + 100));
                Acao("+500 XP", 680, 80, () => MudarXP(id, xp + 500));
                Acao("-100 XP", 420, -10, () => MudarXP(id, xp - 100));
                Acao("MÁXIMO", 680, -10, () => MudarXP(id, 99999));
                Acao("ZERO", 420, -100, () => MudarXP(id, 0));
                int fama = ITMFama.XP(s.a);
                Acao("+500 FAMA", 175, 80, () => MudarFama(id, fama + 500));
                Acao("FAMA MÁX.", 175, -10, () => MudarFama(id, ITMFama.XPFama[ITMFama.Max]));
                Acao("FAMA ZERO", 175, -100, () => MudarFama(id, 0));
            }
            else
            {
                var it = s;
                Acao("LIBERAR", 420, 80, () => Liberar(it, true));
                Acao("BLOQUEAR", 680, 80, () => Liberar(it, false));
                Acao("LIBERAR TUDO", 420, -10, () => LiberarTudo(true));
                Acao("BLOQUEAR TUDO", 680, -10, () => LiberarTudo(false));
            }
            Acao("FECHAR", aba == 6 ? 680 : 550, -100, Fechar);
        }

        void Acao(string texto, float x, float y, System.Action a)
        {
            var b = ITMUI.Botao(acoes, texto, "Sprites/pilula", texto == "FECHAR" ? ITMUI.Azul : ITMUI.Laranja, texto, 26, texto == "FECHAR" ? Color.white : ITMUI.AzulEscuro, a);
            ITMUI.Local((RectTransform)b.transform, x, y, 220, 70);
            b.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 70f;
        }

        void Update()
        {
            if (Input.GetKeyDown(KeyCode.Escape)) { Fechar(); return; }
            if (Input.GetKeyDown(KeyCode.Q)) { pagina--; Desenhar(); }
            if (Input.GetKeyDown(KeyCode.E)) { pagina++; Desenhar(); }
        }

        public void Fechar()
        {
            ITMConquistas.Verificar();
            if (aoFechar != null) aoFechar();
            Destroy(gameObject);
        }
    }
}
