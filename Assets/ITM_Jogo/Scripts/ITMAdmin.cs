using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace ITMJogo
{
    // Comandos de admin ESCONDIDOS (CTRL + SHIFT + ALT seguros + a tecla). Lista em vigor (V2.1p, pedido do Augusto):
    //  só no MENU PRINCIPAL:
    //   J  PAINEL DE ADMIN COMPLETO (personagens e skins, versões, karts e nível, pintura, emotes, exclusivos, XP/fama,
    //      história, mapas, taças, GERAL = moedas, joias, abrir/fechar tudo; extras)
    //   T  título « ADMIN SUPREMO DO ITM » no jogador 1   L  abrir/fechar todos os karts   P  galpão completo (toda a decoração)
    //   V  ver o ecrã da VITÓRIA FINAL (o que aparece ao vencer o Espectro)
    //   D  REMAKE: troca entre a condução nova e a antiga (para comparar)
    //  em QUALQUER ecrã (ITMJornada):   Z  zera o jogo   C  +10 000 moedas
    //  (apagados na V2.1p: M, K, N, F, U, B, H — o que faziam está no painel J)
    // Não aparecem em lado nenhum do jogo.
    // 21/12: CTRL+SHIFT+ALT+F numa corrida = ACABAR A CORRIDA já (o jogador ganha em 1.º; para testar mapas sem as 3 voltas).
    public static class ITMAdmin
    {
        public static bool Combo()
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
            if (sim) PlayerPrefs.SetInt("ITM_TodosPossuidos", 1); else PlayerPrefs.DeleteKey("ITM_TodosPossuidos");
            foreach (var c in new[] { "adm_pesadelo", "adm_sexta", "pesadelo_1", "pesadelo_2", "limpo_ok", "adm_tacas", "adm_karts", "adm_historia" })   // V2.1j: + todos os biomas, pistas e mapas
                if (sim) ITMProgresso.Marcar(c); else ITMProgresso.Desmarcar(c);
            if (!sim) { PlayerPrefs.SetInt("ITM_Piloto", ITMLoja.PilotoGratis); }
            PlayerPrefs.Save();
            ITMSons.Compra();
            ITMAvisos.Mostrar(sim ? "ADMIN: TUDO LIBERADO" : "ADMIN: TUDO BLOQUEADO", "a maestria e a fama ficaram como estavam", sim ? ITMUI.Laranja : ITMUI.Vermelho);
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

        public static void ApagarPista(int b, int p)
        {
            PlayerPrefs.DeleteKey(ITMHistoria.K("R", b, p));
            for (int e = 0; e < ITMHistoria.NEventos; e++) PlayerPrefs.DeleteKey(ITMHistoria.K("E", b, p, e));
        }

        // V2.1j CTRL+SHIFT+ALT+Z: ZERAR O JOGO — apaga o progresso do modo história, as joias e tira tudo (como um jogo novo).
        // As moedas, a maestria e a fama ficam.
        public static void Zerar()
        {
            for (int b = 0; b < ITMHistoria.Biomas.Length; b++)
            {
                PlayerPrefs.DeleteKey(ITMHistoria.K("T", b, -1));
                for (int m = 0; m < 3; m++) PlayerPrefs.DeleteKey("ITM_H2_Cena_" + ITMHistoria.IdsBioma[b] + "_" + m);   // as cenas voltam a aparecer
                for (int p = 0; p < ITMHistoria.NPistas(b); p++) ApagarPista(b, p);
            }
            PlayerPrefs.DeleteKey("ITM_H_Inicio");
            ITMGemas.Gastar(ITMGemas.Joias);
            ITMHistoria.FocoBioma = -1; ITMHistoria.FocoPista = -1;
            TudoOuNada(false);
            ITMAvisos.Mostrar("ADMIN: JOGO ZERADO", "modo história do início, sem joias, só o Kart do Colégio e o piloto grátis", ITMUI.Vermelho);
            ITMHistoriaUI.Refrescar();
        }

        // CTRL+SHIFT+ALT+F: troca o fundo do menu pelo fundo de teste (e volta ao original). Só para testes.
        // V2.1q: o fundo de teste do menu (atalho F) foi apagado

        // devolve o ecrã aberto (ou null)
        public static RectTransform Verificar()
        {
            if (!Combo()) return null;
            if (Input.GetKeyDown(KeyCode.J)) return (RectTransform)ITMAdminPainel.Abrir().transform;
            if (Input.GetKeyDown(KeyCode.T)) { TituloAdmin(); return null; }
            if (Input.GetKeyDown(KeyCode.V)) return (RectTransform)ITMVitoriaFinal.Abrir().transform;   // V2.1q: ver o ecrã da vitória final
            if (Input.GetKeyDown(KeyCode.D))   // REMAKE: condução nova / antiga (para comparar)
            {
                KartGame.KartSystems.ArcadeKart.ModeloRemake = !KartGame.KartSystems.ArcadeKart.ModeloRemake;
                PlayerPrefs.SetInt("ITM_CondAntiga", KartGame.KartSystems.ArcadeKart.ModeloRemake ? 0 : 1); PlayerPrefs.Save();
                ITMAvisos.Mostrar(KartGame.KartSystems.ArcadeKart.ModeloRemake ? "CONDUÇÃO NOVA" : "CONDUÇÃO ANTIGA", "CTRL+SHIFT+ALT+D para trocar", ITMUI.Amarelo);
                return null;
            }
            // V2.1p: M (moedas) e K (garagem de teste) apagados — as moedas e as joias estão no painel J (separador GERAL)
            if (Input.GetKeyDown(KeyCode.L))
            {
                bool abriu = ITMGaragemTeste.AlternarTodos();
                ITMAvisos.Mostrar(abriu ? "TODOS OS KARTS ABERTOS" : "KARTS FECHADOS",
                    abriu ? "Os 12 karts da garagem (e o dourado) estão livres. CTRL+SHIFT+ALT+L outra vez para fechar." : "Voltou ao normal: só os Comuns, os comprados... e o resto ganha-se nos bosses.", ITMUI.Amarelo);
                return null;
            }
            // V2.1p: N (teste do estilo Kenney) apagado
            // V2.1j: o CTRL+SHIFT+ALT+H passou para o ITMJornada (funciona em qualquer ecrã; aqui no menu disparava 2 vezes e anulava-se)
            if (Input.GetKeyDown(KeyCode.P))
            {
                // 21/12: o Modo Pesadelo saiu; o P passou a ser o GALPÃO COMPLETO (toda a decoração do galpão, para testar)
                bool on = !ITMProgresso.Flag("adm_galpao");
                if (on) ITMProgresso.Marcar("adm_galpao"); else ITMProgresso.Desmarcar("adm_galpao");
                PlayerPrefs.Save();
                ITMAvisos.Mostrar(on ? "GALPÃO COMPLETO" : "GALPÃO NORMAL", on ? "Toda a decoração do galpão fica tua (CTRL+SHIFT+ALT+P outra vez para voltar)." : "A decoração volta a ser só a comprada.", ITMUI.Amarelo);
                return null;
            }
            return null;
        }

        public static void TituloAdmin()
        {
            ITMProgresso.DesbloquearTitulo("a:1");
            ITMProgresso.EquiparTitulo(1, "a:1");
            ITMAvisos.Mostrar("ADMIN", "Título « ADMIN SUPREMO DO ITM » equipado no jogador 1", ITMUI.Amarelo);
        }
    }

    // A página de admin (CTRL+SHIFT+ALT+J no menu): escolhe-se uma coisa e LIBERA-se ou BLOQUEIA-se outra vez.
    // Bloquear volta ao estado normal (apaga o que o admin pôs), para não estragar o progresso a sério.
    public class ITMAdminPainel : MonoBehaviour
    {
        public System.Action aoFechar;

        // V2.1p: painel 100 % completo — 0 PERSONAGENS (e skins) · 1 VERSÕES · 2 KARTS (e nível LENDA) · 3 PINTURA · 4 EMOTES ·
        // 5 EXCLUSIVOS · 6 XP/FAMA · 7 HISTÓRIA (24 pistas) · 8 MAPAS do free play · 9 GERAL (moedas, joias, tudo) · 10 EXTRAS
        static readonly string[] Abas = { "PERSONAGENS", "VERSÕES", "KARTS", "PINTURA", "EMOTES", "EXCLUSIVOS", "XP / FAMA", "HISTÓRIA", "MAPAS", "GERAL", "EXTRAS" };   // V2.1q: sem TAÇAS (saíram do jogo)
        // EXTRAS: flags do modo pesadelo, condições especiais e o tutorial ("@tut" = a pergunta do 1.º arranque)
        static readonly string[,] Extras =
        {
            { "GALPÃO COMPLETO: toda a decoração (atalho CTRL+SHIFT+ALT+P)", "adm_galpao" },
            { "6.ª NOITE aberta", "adm_sexta" },
            { "JOÃO O LIMPO: ganhou com o Sujo no Chuveiro", "limpo_ok" },
            { "TUTORIAL já perguntado (bloquear = volta a perguntar)", "@tut" },
            { "TODOS OS KARTS DA GARAGEM abertos", "adm_karts" },
            { "TODOS OS BIOMAS, PISTAS E MAPAS abertos (sem jogar)", "adm_historia" },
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
                ITMUI.PosC((RectTransform)b.transform, 296 + i * 136, 50, 132, 58);
                var tab = ITMUI.TextoDe(b);
                tab.rectTransform.offsetMin = new Vector2(8, 4); tab.rectTransform.offsetMax = new Vector2(-8, -4);
                ITMUI.UmaLinha(tab, 20, 10);
                b.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 58f;
                fundosAbas.Add(b.GetComponent<Image>());
            }
            grelha = ITMUI.Novo(palco, "Grelha");
            ITMUI.Pos(grelha, 40, 100, 1880, 720);
            var info = ITMUI.Img(palco, "Info", "Sprites/painel", new Color(0.118f, 0.133f, 0.250f, 0.95f));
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
                case 7:   // V2.1p: os 30 mapas da história (liberar = duelo ganho + 6 estrelas + a personagem do mapa)
                    for (int b = 0; b < ITMHistoria.Biomas.Length; b++)
                        for (int p = 0; p < ITMHistoria.NPistas(b); p++)
                        {
                            int pid = ITMHistoria.Biomas[b].pistas[p].personagem;
                            itens.Add(new Item { nome = ITMHistoria.Biomas[b].nome + " · " + (ITMHistoria.EBoss(b, p) ? "BOSS " : "") + ITMHistoria.Biomas[b].pistas[p].nome + (pid >= 0 ? " (" + ITMElenco.Nomes[pid] + ")" : ""), a = b, b = p });
                        }
                    break;
                case 8:   // V2.1p: mapas do free play
                    for (int m = 0; m < ITMMapas.Lista.Length; m++)
                        if (ITMMapas.Lista[m].Existe) itens.Add(new Item { nome = ITMMapas.Lista[m].nome, chave = ITMMapas.Lista[m].cena });
                    break;
                case 9: break;   // GERAL: só botões
                case 10:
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
                case 7: return ITMHistoria.PistaFeita(it.a, it.b);
                case 8: return ITMHistoria.MapaAberto(it.chave);
                case 10: return it.chave == "@tut" ? PlayerPrefs.HasKey(ITMTutorial.ChavePerguntado) : ITMProgresso.Flag(it.chave);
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
                {
                    int b = it.a, p = it.b, pid = ITMHistoria.Biomas[b].pistas[p].personagem;
                    if (sim) { PlayerPrefs.SetInt(ITMHistoria.K("R", b, p), 3); PlayerPrefs.SetInt(ITMHistoria.K("E", b, p, 0), 3); PlayerPrefs.SetInt(ITMHistoria.K("E", b, p, ITMHistoria.Desafio(b, p)), 3); if (pid >= 0) PlayerPrefs.SetInt("ITM_Comprado_P_" + pid, 1); }
                    else ITMAdmin.ApagarPista(b, p);
                    break;
                }
                case 8:
                    if (sim) ITMProgresso.Marcar("adm_mapa_" + it.chave); else ITMProgresso.Desmarcar("adm_mapa_" + it.chave);
                    break;
                case 10:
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
            if (aba == 6 || aba == 9) return;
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
                string extra = aba == 2 ? "  ·  " + ITMGaragemTeste.AdmNivelTexto(it.chave) : aba == 6 ? "  ·  nível " + ITMMaestria.Nivel(it.a) + " (" + ITMMaestria.XP(it.a) + " XP)" + (ITMFama.Nivel(it.a) > 0 ? " · " + ITMFama.Nomes[ITMFama.Nivel(it.a)] : "") : "";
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

            if (aba == 9)   // V2.1p GERAL: carteira e comandos globais (o que faziam os atalhos M, U, B e H)
            {
                tInfo.text = "GERAL\n<color=#FFD23F>" + ITMLoja.Moedas.ToString("#,0").Replace(",", " ") + " MOEDAS  ·  " + ITMGemas.Joias + " JOIAS</color>\n" +
                             "<size=22>ABRIR TUDO = personagens, versões, karts, emotes, taças, biomas e mapas (a maestria e a fama ficam).</size>";
                Acao("+1 000 MOEDAS", 175, 80, () => { ITMLoja.Ganhar(1000); ITMSons.Compra(); Desenhar(); });
                Acao("+10 000 MOEDAS", 420, 80, () => { ITMLoja.Ganhar(10000); ITMSons.Compra(); Desenhar(); });
                Acao("ZERO MOEDAS", 665, 80, () => { ITMLoja.DefinirMoedas(0); ITMSons.Passar(); Desenhar(); });
                Acao("+10 JOIAS", 175, -10, () => { ITMGemas.AdmDefinir(ITMGemas.Joias + 10); ITMSons.Compra(); Desenhar(); });
                Acao("+100 JOIAS", 420, -10, () => { ITMGemas.AdmDefinir(ITMGemas.Joias + 100); ITMSons.Compra(); Desenhar(); });
                Acao("ZERO JOIAS", 665, -10, () => { ITMGemas.AdmDefinir(0); ITMSons.Passar(); Desenhar(); });
                Acao("ABRIR TUDO", 175, -100, () => { ITMAdmin.TudoOuNada(true); Desenhar(); });
                Acao("FECHAR TUDO", 420, -100, () => { ITMAdmin.TudoOuNada(false); Desenhar(); });
                Acao("FECHAR", 900, -100, Fechar);
                return;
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
                if (aba == 2)   // V2.1p: nível do kart (gomos)
                {
                    Acao("NÍVEL LENDA", 175, 80, () => { ITMGaragemTeste.AdmNivel(it.chave, true); ITMSons.Compra(); Desenhar(); });
                    Acao("NÍVEL 1", 175, -10, () => { ITMGaragemTeste.AdmNivel(it.chave, false); ITMSons.Passar(); Desenhar(); });
                    Acao("TODOS LENDA", 175, -100, () => { for (int q = 0; q < ITMGaragemTeste.Total; q++) ITMGaragemTeste.AdmNivel(ITMGaragemTeste.IdKart(q), true); ITMSons.Compra(); Desenhar(); });
                }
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

    // V2.1r CONTA LOCAL + MODO APRESENTAÇÃO (pedido do Augusto para mostrar o jogo na aula)
    //  - O progresso fica sempre guardado no PC (PlayerPrefs, no registo do Windows). O jogo exportado (.exe) começa
    //    com uma conta NOVA: o Editor guarda noutro sítio, por isso o que se fez no Unity não passa para o .exe.
    //  - Opções > GUARDAR CÓPIA / CARREGAR CÓPIA: cópia de TODA a conta para um ficheiro (ITM_conta_local.sav).
    //  - CTRL+SHIFT+ALT+A (qualquer ecrã, também no .exe): 1.ª vez guarda a tua conta e LIBERA TUDO (personagens,
    //    versões, karts LENDA, emotes, maestria 5 e fama máxima em todos, 99 999 999 moedas, 99 999 joias, história e
    //    mapas abertos); 2.ª vez volta exatamente à tua conta. Funciona mesmo que feches o jogo pelo meio.
    public static class ITMContaLocal
    {
        public const string FicheiroCopia = "ITM_conta_local.sav", FicheiroApresentacao = "ITM_antes_da_apresentacao.sav";
        static string Caminho(string f) { return System.IO.Path.Combine(Application.persistentDataPath, f); }
        public static bool EmApresentacao { get { return System.IO.File.Exists(Caminho(FicheiroApresentacao)); } }

        // o registo do Windows por reflexão (assim compila em qualquer perfil do .NET e não parte noutros sistemas)
        static object ChaveRegisto()
        {
            var tReg = System.Type.GetType("Microsoft.Win32.Registry, mscorlib") ?? System.Type.GetType("Microsoft.Win32.Registry, Microsoft.Win32.Registry");
            if (tReg == null) return null;
            var cu = tReg.GetField("CurrentUser").GetValue(null);
            string sub = (Application.isEditor ? @"Software\Unity\UnityEditor\" : @"Software\") + Application.companyName + @"\" + Application.productName;
            return cu.GetType().GetMethod("OpenSubKey", new[] { typeof(string) }).Invoke(cu, new object[] { sub });
        }

        // grava a conta inteira num ficheiro: uma linha por valor (tipo|nome|dados em base64)
        public static bool Guardar(string ficheiro)
        {
            try
            {
                PlayerPrefs.Save();
                var k = ChaveRegisto(); if (k == null) return false;
                var t = k.GetType();
                var nomes = (string[])t.GetMethod("GetValueNames").Invoke(k, null);
                var sb = new System.Text.StringBuilder();
                foreach (var n in nomes)
                {
                    var v = t.GetMethod("GetValue", new[] { typeof(string) }).Invoke(k, new object[] { n });
                    byte[] dados; string tipo;
                    if (v is int) { tipo = "i"; dados = System.BitConverter.GetBytes((int)v); }
                    else if (v is long) { tipo = "q"; dados = System.BitConverter.GetBytes((long)v); }
                    else if (v is byte[]) { tipo = "b"; dados = (byte[])v; }
                    else continue;
                    sb.Append(tipo).Append('|').Append(System.Convert.ToBase64String(System.Text.Encoding.UTF8.GetBytes(n))).Append('|').Append(System.Convert.ToBase64String(dados)).Append('\n');
                }
                t.GetMethod("Close").Invoke(k, null);
                System.IO.File.WriteAllText(Caminho(ficheiro), sb.ToString());
                return nomes.Length > 0;
            }
            catch (System.Exception e) { Debug.LogWarning("ITM conta local: não deu para guardar (" + e.Message + ")"); return false; }
        }

        // repõe: apaga tudo e volta a pôr cada valor pelo próprio PlayerPrefs (o Unity fica a par das mudanças)
        public static bool Carregar(string ficheiro)
        {
            string c = Caminho(ficheiro);
            if (!System.IO.File.Exists(c)) return false;
            try
            {
                var linhas = System.IO.File.ReadAllLines(c);
                if (linhas.Length == 0) return false;
                PlayerPrefs.DeleteAll();
                foreach (var l in linhas)
                {
                    var p = l.Split('|'); if (p.Length != 3) continue;
                    string nome = System.Text.Encoding.UTF8.GetString(System.Convert.FromBase64String(p[1]));
                    int h = nome.LastIndexOf("_h"); if (h > 0) nome = nome.Substring(0, h);   // o Unity junta "_h<número>" ao nome
                    var d = System.Convert.FromBase64String(p[2]);
                    if (p[0] == "i") PlayerPrefs.SetInt(nome, System.BitConverter.ToInt32(d, 0));
                    else if (p[0] == "q") PlayerPrefs.SetFloat(nome, (float)System.BitConverter.Int64BitsToDouble(System.BitConverter.ToInt64(d, 0)));
                    else
                    {
                        int n = d.Length; while (n > 0 && d[n - 1] == 0) n--;
                        PlayerPrefs.SetString(nome, System.Text.Encoding.UTF8.GetString(d, 0, n));
                    }
                }
                PlayerPrefs.Save();
                return true;
            }
            catch (System.Exception e) { Debug.LogWarning("ITM conta local: não deu para carregar (" + e.Message + ")"); return false; }
        }

        public static void AlternarApresentacao()
        {
            if (EmApresentacao)
            {
                if (!Carregar(FicheiroApresentacao)) { ITMAvisos.Mostrar("ERRO", "não deu para voltar à tua conta", ITMUI.Vermelho); return; }
                System.IO.File.Delete(Caminho(FicheiroApresentacao));
                ITMSons.Compra();
                ITMAvisos.Mostrar("DE VOLTA À TUA CONTA", "o progresso verdadeiro voltou tal e qual", ITMUI.Amarelo);
                UnityEngine.SceneManagement.SceneManager.LoadScene(ITMMenuPrincipal.Cena);
                return;
            }
            if (!Guardar(FicheiroApresentacao)) { ITMAvisos.Mostrar("ERRO", "não deu para guardar a tua conta (só funciona no Windows)", ITMUI.Vermelho); return; }
            ITMAdmin.TudoOuNada(true);
            ITMLoja.DefinirMoedas(99999999);
            ITMGemas.AdmDefinir(99999);
            for (int id = 0; id < ITMElenco.Total; id++)
            {
                PlayerPrefs.SetInt("ITM_XP_" + id, ITMMaestria.XPNivel[ITMMaestria.NivelMax]);
                PlayerPrefs.SetInt("ITM_MaeN_" + id, ITMMaestria.NivelMax);
                ITMProgresso.DesbloquearTitulo("m:" + id); ITMProgresso.DesbloquearTitulo("d:" + id);
                ITMFama.Definir(id, ITMFama.XPFama[ITMFama.Max]);
            }
            for (int k = 0; k < ITMGaragemTeste.Total; k++) ITMGaragemTeste.AdmNivel(ITMGaragemTeste.IdKart(k), true);
            ITMProgresso.DesbloquearTitulo("a:1");
            PlayerPrefs.Save();
            ITMAvisos.Mostrar("MODO APRESENTAÇÃO: TUDO LIBERADO", "CTRL+SHIFT+ALT+A outra vez = voltar à tua conta", ITMUI.Laranja);
            UnityEngine.SceneManagement.SceneManager.LoadScene(ITMMenuPrincipal.Cena);
        }
    }
}
