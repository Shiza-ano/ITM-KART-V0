using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace ITMJogo
{
    // Secção PERFIL do menu: nome e título dos jogadores, conquistas, maestria das personagens,
    // troféus das taças e recordes do contra-relógio. Páginas com as setas (ou Q / E).
    public class ITMPerfil : MonoBehaviour
    {
        public System.Action aoFechar;

        static readonly string[] Abas = { "PERFIL", "CADERNETA", "MAESTRIA", "HISTÓRIA", "RECORDES" };   // V2.1m: TAÇAS → HISTÓRIA
        int aba, pagina, paginas = 1, listaTitulos;
        RectTransform palco, conteudo;
        readonly List<Image> fundosAbas = new List<Image>();
        Text tPagina;
        Button setaE, setaD;

        public static ITMPerfil Abrir()
        {
            Canvas cv;
            ITMUI.NovoCanvas("UI Perfil", 20, out cv);
            var p = cv.gameObject.AddComponent<ITMPerfil>();
            p.Montar(cv);
            return p;
        }

        void Montar(Canvas cv)
        {
            palco = (RectTransform)cv.transform.Find("Palco");
            ITMEstiloUI.Fundo(cv.transform, ITMUI.Laranja);   // v0.9o: estilo novo

            for (int i = 0; i < Abas.Length; i++)
            {
                int k = i;
                var b = ITMUI.Botao(palco, "Aba" + i, "Sprites/pilula", ITMUI.Hex("232842"), Abas[i], 34, Color.white, () => MudarAba(k));
                ITMUI.PosC((RectTransform)b.transform, 280 + i * 340, 70, 320, 76);
                b.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 76f;
                fundosAbas.Add(b.GetComponent<Image>());
            }

            var painel = ITMEstiloUI.Painel(palco, 60, 130, 1860, 930, new Color(1f, 1f, 1f, 0.15f));
            painel.pixelsPerUnitMultiplier = 1.2f;
            conteudo = ITMUI.Novo(palco, "Conteudo");
            ITMUI.Pos(conteudo, 80, 150, 1840, 910);

            var voltar = ITMUI.Botao(palco, "Voltar", "Sprites/hexagono", ITMUI.Laranja, "VOLTAR", 40, ITMUI.AzulEscuro, Fechar);
            ITMUI.PosC((RectTransform)voltar.transform, 260, 1000, 380, 90);
            voltar.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 90f;
            setaE = Seta("SetaE", "Sprites/seta_esq", 1500, () => MudarPagina(-1));
            setaD = Seta("SetaD", "Sprites/seta_dir", 1760, () => MudarPagina(1));
            tPagina = ITMUI.Txt(palco, "Pagina", "", 32, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(tPagina.rectTransform, 1630, 1000, 140, 50);
            ITMUI.Contorno(tPagina, ITMUI.AzulEscuro, 2);
            var cart = ITMUI.Txt(palco, "Carteira", "MOEDAS: " + ITMLoja.Moedas, 34, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(cart.rectTransform, 880, 1000, 600, 60);
            ITMUI.Contorno(cart, ITMUI.AzulEscuro, 3);

            MudarAba(0);
            if (EventSystem.current != null) EventSystem.current.SetSelectedGameObject(voltar.gameObject);
        }

        Button Seta(string n, string spr, float cx, System.Action a)
        {
            var b = ITMUI.Botao(palco, n, "Sprites/circulo", ITMUI.Azul, null, 0, Color.white, a);
            ITMUI.PosC((RectTransform)b.transform, cx, 1000, 96, 96);
            var ic = ITMUI.Img(b.transform, "Seta", spr, ITMUI.Laranja);
            ITMUI.Local(ic.rectTransform, 0, 0, 56, 56); ic.preserveAspect = true;
            return b;
        }

        void MudarAba(int a)
        {
            aba = Mathf.Clamp(a, 0, Abas.Length - 1);
            pagina = 0;
            listaTitulos = 0;
            for (int i = 0; i < fundosAbas.Count; i++)
            {
                fundosAbas[i].color = i == aba ? ITMUI.Amarelo : ITMUI.Hex("232842");
                var t = fundosAbas[i].GetComponentInChildren<Text>();
                if (t != null) t.color = i == aba ? ITMUI.AzulEscuro : Color.white;
                fundosAbas[i].transform.localScale = Vector3.one * (i == aba ? 1.06f : 1f);
            }
            Desenhar();
        }

        void MudarPagina(int d)
        {
            if (paginas <= 1) return;
            pagina = (pagina + d + paginas) % paginas;
            ITMSons.Passar();
            Desenhar();
        }

        void Limpar()
        {
            for (int i = conteudo.childCount - 1; i >= 0; i--) Destroy(conteudo.GetChild(i).gameObject);
        }

        void Desenhar()
        {
            if (listaTitulos > 0) { MostrarTitulos(listaTitulos); return; }
            Limpar();
            paginas = 1;
            switch (aba)
            {
                case 0: DesenharPerfil(); break;
                case 1: DesenharConquistas(); break;
                case 2: DesenharMaestria(); break;
                case 3: DesenharHistoria(); break;
                case 4: DesenharRecordes(); break;
            }
            bool p = paginas > 1;
            setaE.gameObject.SetActive(p); setaD.gameObject.SetActive(p);
            tPagina.text = p ? (pagina + 1) + "/" + paginas : "";
        }

        // ------------------------------------------------------------ peças
        RectTransform Caixa(float x0, float y0, float x1, float y1, Color cor)
        {
            var im = ITMUI.Img(conteudo, "Caixa", "Sprites/painel", cor);
            var r = im.rectTransform;
            r.anchorMin = r.anchorMax = new Vector2(0, 1); r.pivot = new Vector2(0.5f, 0.5f);
            r.sizeDelta = new Vector2(x1 - x0, y1 - y0);
            r.anchoredPosition = new Vector2((x0 + x1) * 0.5f, -(y0 + y1) * 0.5f);
            im.pixelsPerUnitMultiplier = 2.5f;
            return r;
        }

        Text Texto(Transform pai, string s, int tam, Color cor, TextAnchor al, float x, float y, float w, float h)
        {
            var t = ITMUI.Txt(pai, "T", s, tam, cor, al);
            ITMUI.Local(t.rectTransform, x, y, w, h);
            return t;
        }

        void Barra(Transform pai, float x, float y, float w, float f, Color cor)
        {
            var fundo = ITMUI.Img(pai, "Barra", "Sprites/pilula", new Color(0, 0, 0, 0.45f));
            ITMUI.Local(fundo.rectTransform, x, y, w, 16);
            fundo.pixelsPerUnitMultiplier = 8f;
            var ench = ITMUI.Img(fundo.transform, "Enche", null, cor);
            var r = ench.rectTransform;
            r.anchorMin = new Vector2(0, 0); r.anchorMax = new Vector2(Mathf.Clamp01(f), 1);
            r.offsetMin = new Vector2(3, 3); r.offsetMax = new Vector2(-3, -3);
        }

        // ------------------------------------------------------------ PERFIL (nome, título, números)
        void DesenharPerfil()
        {
            for (int j = 1; j <= 2; j++)
            {
                int jj = j;
                float x0 = j == 1 ? 20 : 900;
                var c = Caixa(x0, 10, x0 + 860, 400, j == 1 ? new Color(1f, 0.62f, 0.11f, 0.9f) : new Color(0.18f, 0.42f, 0.92f, 0.9f));
                Texto(c, "JOGADOR " + j, 40, j == 1 ? ITMUI.AzulEscuro : Color.white, TextAnchor.MiddleCenter, 0, 150, 800, 60);
                Texto(c, "NOME", 26, j == 1 ? ITMUI.AzulEscuro : Color.white, TextAnchor.MiddleLeft, -300, 80, 200, 40);
                Campo(c, ITMProgresso.Nome(j), 0, 30, nomeNovo => { ITMProgresso.MudarNome(jj, nomeNovo); });
                Texto(c, "TÍTULO", 26, j == 1 ? ITMUI.AzulEscuro : Color.white, TextAnchor.MiddleLeft, -300, -50, 200, 40);
                string tit = ITMProgresso.TextoTitulo(ITMProgresso.Titulo(j));
                var bt = ITMUI.Botao(c, "Titulo", "Sprites/pilula", ITMUI.AzulEscuro, tit.Length > 0 ? "« " + tit + " »" : "(sem título)", 28, ITMUI.Amarelo, () => MostrarTitulos(jj));
                ITMUI.Local((RectTransform)bt.transform, 0, -100, 760, 64);
                bt.GetComponent<Image>().pixelsPerUnitMultiplier = 2f;
                if (ITMProgresso.Brilhante(ITMProgresso.Titulo(j))) ITMUI.TextoDe(bt).gameObject.AddComponent<ITMArcoIris>();
                var corFama = ITMProgresso.CorTitulo(ITMProgresso.Titulo(j));
                if (corFama.HasValue) ITMUI.TextoDe(bt).color = corFama.Value;
                Texto(c, "carrega para escolher · " + Titulos(j).Count + " títulos desbloqueados", 20, j == 1 ? ITMUI.AzulEscuro : Color.white, TextAnchor.MiddleCenter, 0, -160, 760, 30);
            }
            var e = Caixa(20, 420, 1760, 750, new Color(0.03f, 0.04f, 0.15f, 0.6f));
            string resumo = "CORRIDAS: <color=#FFD23F>" + ITMProgresso.Contador("corridas") + "</color>     VITÓRIAS: <color=#FFD23F>" + ITMProgresso.Contador("vitorias") + "</color>" +
                       "     CONQUISTAS: <color=#FFD23F>" + ITMConquistas.Feitas() + "/" + ITMConquistas.Total + "</color>" +
                       "\nHISTÓRIA: <color=#FFD23F>★ " + ITMHistoria.EstrelasTotal() + "/" + (ITMHistoria.Biomas.Length * ITMHistoria.NPistas * 12) + "</color>" +
                       "     BOSSES: <color=#FFD23F>" + BossesHistoria() + "/" + ITMHistoria.Biomas.Length + "</color>" +
                       "     PERSONAGENS: <color=#FFD23F>" + ITMSkins.Tens + "/" + ITMSkins.Ativos + "</color>\n\n" +
                       "<size=28>" + ITMRivalidade.Texto() + "</size>\n\n" +
                       "<size=24>Os títulos ganham-se nas CONQUISTAS, na MAESTRIA das personagens (nível 2 e 5) e na FAMA (depois da maestria máxima).\nO teu nome e título aparecem nos cartões do início de cada corrida.</size>";
            var t = Texto(e, resumo, 34, Color.white, TextAnchor.MiddleCenter, 0, 0, 1680, 300);
            t.lineSpacing = 1.1f;
        }

        static int BossesHistoria() { int n = 0; for (int b = 0; b < ITMHistoria.Biomas.Length; b++) if (ITMHistoria.BiomaFeito(b)) n++; return n; }

        static List<string> Titulos(int j)
        {
            var l = new List<string>();
            foreach (var t in ITMProgresso.TitulosDesbloqueados()) if (ITMProgresso.PodeUsar(j, t)) l.Add(t);
            return l;
        }

        // lista de todos os títulos desbloqueados: carregar num para o equipar
        void MostrarTitulos(int j)
        {
            if (listaTitulos != j) pagina = 0;
            listaTitulos = j;
            Limpar();
            var l = Titulos(j);
            l.Insert(0, "");
            const int porPag = 24;
            paginas = Mathf.Max(1, Mathf.CeilToInt(l.Count / (float)porPag));
            pagina = Mathf.Clamp(pagina, 0, paginas - 1);
            var topo = Caixa(20, 0, 1740, 60, new Color(0.03f, 0.04f, 0.15f, 0.6f));
            Texto(topo, "TÍTULO DO JOGADOR " + j + " · escolhe um", 32, ITMUI.Amarelo, TextAnchor.MiddleCenter, 0, 0, 1700, 50);
            string atual = ITMProgresso.Titulo(j);
            for (int k = 0; k < porPag; k++)
            {
                int i = pagina * porPag + k;
                if (i >= l.Count) break;
                string id = l[i];
                float x0 = 20 + (k % 3) * 580, y0 = 75 + (k / 3) * 85;
                bool eq = id == atual;
                string txt = id.Length == 0 ? "(sem título)" : ITMProgresso.TextoTitulo(id);
                var b = ITMUI.Botao(conteudo, "T" + i, "Sprites/pilula", eq ? ITMUI.Laranja : ITMUI.Azul, txt, 26, eq ? ITMUI.AzulEscuro : Color.white, () =>
                {
                    ITMProgresso.EquiparTitulo(j, id);
                    pagina = 0;
                    listaTitulos = 0;
                    ITMSons.Compra();
                    Desenhar();
                });
                ITMUI.UmaLinha(ITMUI.TextoDe(b), 26, 14);   // títulos compridos ("TIPO EH, TIPO AN...") não saem do botão
                var r = (RectTransform)b.transform;
                r.anchorMin = r.anchorMax = new Vector2(0, 1); r.pivot = new Vector2(0.5f, 0.5f);
                r.sizeDelta = new Vector2(560, 72);
                r.anchoredPosition = new Vector2(x0 + 280, -(y0 + 36));
                b.GetComponent<Image>().pixelsPerUnitMultiplier = 2f;
                var tb = ITMUI.TextoDe(b);
                tb.resizeTextForBestFit = true; tb.resizeTextMinSize = 14; tb.resizeTextMaxSize = 26;
                if (ITMProgresso.Brilhante(id)) tb.gameObject.AddComponent<ITMArcoIris>();
                var cf = ITMProgresso.CorTitulo(id);
                if (cf.HasValue) { tb.color = cf.Value; ITMUI.Contorno(tb, ITMUI.AzulEscuro, 2); }
            }
            bool p = paginas > 1;
            setaE.gameObject.SetActive(p); setaD.gameObject.SetActive(p);
            tPagina.text = p ? (pagina + 1) + "/" + paginas : "";
        }

        void Campo(Transform pai, string valor, float x, float y, System.Action<string> aoMudar)
        {
            var fundo = ITMUI.Img(pai, "Campo", "Sprites/pilula", Color.white);
            ITMUI.Local(fundo.rectTransform, x + 60, y, 640, 64);
            fundo.pixelsPerUnitMultiplier = 2f;
            fundo.raycastTarget = true;
            var t = ITMUI.Txt(fundo.transform, "Texto", "", 34, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            ITMUI.Encher(t.rectTransform);
            t.supportRichText = false;
            var ph = ITMUI.Txt(fundo.transform, "Dica", "escreve o teu nome", 28, new Color(0.071f, 0.078f, 0.165f, 0.45f), TextAnchor.MiddleCenter);
            ITMUI.Encher(ph.rectTransform);
            var campo = fundo.gameObject.AddComponent<InputField>();
            campo.textComponent = t;
            campo.placeholder = ph;
            campo.characterLimit = 14;
            campo.targetGraphic = fundo;
            campo.text = valor;
            campo.onEndEdit.AddListener(s => { aoMudar(s); });
        }

        // ------------------------------------------------------------ CONQUISTAS
        void DesenharConquistas()
        {
            // REMAKE: resumo da CADERNETA (carreira, feitos e missões); o ecrã inteiro abre-se no botão
            int pts = ITMCarreira.Pontos();
            var topo = Caixa(20, 10, 1760, 200, new Color(0.03f, 0.04f, 0.15f, 0.75f));
            Texto(topo, "NÍVEL DE CARREIRA " + ITMCarreira.Nivel, 54, ITMUI.Amarelo, TextAnchor.MiddleLeft, -380, 30, 900, 70);
            Texto(topo, pts + " / " + ITMCarreira.PontosMax + " medalhas   ·   feitos " + ITMConquistas.Feitas() + " / " + ITMConquistas.Total
                       + "   ·   missões " + ITMMissoes.FeitasTotal() + " / " + ITMMissoes.MaxTotal, 26, Color.white, TextAnchor.MiddleLeft, -380, -40, 900, 40);
            var b = ITMUI.Botao(topo, "Abrir", "Sprites/hexagono", ITMUI.Laranja, "ABRIR CADERNETA", 30, ITMUI.AzulEscuro, () => ITMCarreiraUI.Abrir(0, Desenhar));
            ITMUI.Local((RectTransform)b.transform, 640, 0, 380, 90);
            // as 6 categorias mais perto da próxima medalha
            var ordem = new List<int>();
            for (int c = 0; c < ITMCarreira.Total; c++) if (ITMCarreira.Medalha(c) < 4) ordem.Add(c);
            ordem.Sort((a, d) => ITMCarreira.Progresso(d).CompareTo(ITMCarreira.Progresso(a)));
            Texto(Caixa(20, 215, 1760, 265, new Color(0, 0, 0, 0)), "QUASE LÁ", 30, ITMUI.AzulCeu, TextAnchor.MiddleLeft, -380, 0, 900, 40);
            for (int k = 0; k < Mathf.Min(6, ordem.Count); k++)
            {
                int c = ordem[k]; var cat = ITMCarreira.Lista[c]; int m = ITMCarreira.Medalha(c);
                float x0 = 20 + (k % 3) * 585, y0 = 280 + (k / 3) * 220;
                var cx = Caixa(x0, y0, x0 + 570, y0 + 205, new Color(0.03f, 0.04f, 0.15f, 0.7f));
                Texto(cx, cat.nome, 36, Color.white, TextAnchor.MiddleLeft, -40, 50, 460, 50);
                Texto(cx, ITMCarreira.Valor(c) + " " + cat.desc, 22, ITMUI.AzulCeu, TextAnchor.MiddleLeft, -40, 5, 460, 34);
                Barra(cx, 0, -40, 520, ITMCarreira.Progresso(c), ITMUI.Hex(ITMCarreira.CoresMedalha[m + 1]));
                Texto(cx, "próxima: " + ITMCarreira.Medalhas[m + 1] + " aos " + cat.metas[m + 1], 22, ITMUI.Hex(ITMCarreira.CoresMedalha[m + 1]), TextAnchor.MiddleLeft, -40, -72, 460, 30);
            }
        }

        // ------------------------------------------------------------ MAESTRIA
        void DesenharMaestria()
        {
            const int cols = 6, porPag = 18;
            var ordem = ITMClasses.Ordem;
            paginas = Mathf.CeilToInt(ordem.Length / (float)porPag);   // V2.1m: 33 (sem o Indian Pride)
            for (int k = 0; k < porPag; k++)
            {
                int o = pagina * porPag + k;
                if (o >= ordem.Length) break;
                int id = ordem[o];
                int n = ITMMaestria.Nivel(id);
                float x0 = 20 + (k % cols) * 293, y0 = 10 + (k / cols) * 250;
                var c = Caixa(x0, y0, x0 + 280, y0 + 238, n >= 5 ? new Color(1f, 0.78f, 0.2f, 0.9f) : new Color(0.03f, 0.04f, 0.15f, 0.6f));
                var carta = ITMUI.Img(c, "Carta", ITMVariantes.Carta(id, n >= 5 ? ITMVariantes.Ouro : ITMVariantes.Normal), Color.white);
                if (carta.sprite == null) carta.sprite = ITMUI.Spr(ITMVariantes.Carta(id, 0));
                if (n >= 5) ITMBrilhoCarta.Por(carta);   // v0.9p
                if (!ITMLoja.PilotoDesbloqueado(id) && n == 0) carta.color = new Color(0.3f, 0.3f, 0.38f);   // V2.1m: ainda não a tens
                ITMUI.Local(carta.rectTransform, -78, -2, 100, 122);
                var tn = Texto(c, ITMElenco.Nomes[id].ToUpperInvariant(), 24, Color.white, TextAnchor.MiddleCenter, 0, 94, 262, 34);
                tn.horizontalOverflow = HorizontalWrapMode.Wrap;
                tn.resizeTextForBestFit = true; tn.resizeTextMinSize = 12; tn.resizeTextMaxSize = 24;
                if (n < ITMMaestria.NivelMax)
                {
                    Texto(c, "NÍVEL " + n, 30, ITMUI.Amarelo, TextAnchor.MiddleLeft, 58, 26, 150, 40);
                    Texto(c, ITMMaestria.XP(id) + "/" + ITMMaestria.XPNivel[n + 1] + " XP", 18, Color.white, TextAnchor.MiddleLeft, 58, -10, 150, 28);
                    Barra(c, 0, -82, 250, ITMMaestria.Progresso(id), ITMUI.Hex("7FE7FF"));
                    Texto(c, "próx.: " + ITMMaestria.Recompensas[n + 1], 17, Color.white, TextAnchor.MiddleCenter, 0, -104, 270, 26);
                }
                else
                {
                    // maestria máxima: mostra a FAMA
                    int f = ITMFama.Nivel(id);
                    var corF = f > 0 ? ITMUI.Hex(ITMFama.Cores[f]) : ITMUI.Amarelo;
                    var tf = Texto(c, f > 0 ? ITMFama.Nomes[f] : "NÍVEL 5", 28, corF, TextAnchor.MiddleLeft, 58, 26, 150, 40);
                    tf.resizeTextForBestFit = true; tf.resizeTextMinSize = 14; tf.resizeTextMaxSize = 28;
                    ITMUI.Contorno(tf, ITMUI.AzulEscuro, 2);
                    if (f >= ITMFama.Max) tf.gameObject.AddComponent<ITMArcoIris>();
                    Texto(c, f < ITMFama.Max ? "fama " + ITMFama.XP(id) + "/" + ITMFama.XPFama[f + 1] : "FAMA MÁXIMA", 18, Color.white, TextAnchor.MiddleLeft, 58, -10, 150, 28);
                    Barra(c, 0, -82, 250, ITMFama.Progresso(id), f < ITMFama.Max ? ITMUI.Hex(ITMFama.Cores[f + 1]) : ITMUI.Laranja);
                    Texto(c, f < ITMFama.Max ? "próx.: título " + ITMFama.Nomes[f + 1] + " + " + ITMFama.Premio[f + 1] + " moedas" : "« " + ITMFama.TextoTitulo(id + "." + f) + " »", 17, Color.white, TextAnchor.MiddleCenter, 0, -104, 270, 26);
                }
            }
        }

        // ------------------------------------------------------------ HISTÓRIA
        // V2.1m: substitui o separador TAÇAS (as 5 taças antigas): os 6 biomas da Volta ao Mundo, com estrelas, pistas,
        // boss e as personagens que cada um dá (cara a cores = já a ganhaste)
        void DesenharHistoria()
        {
            for (int b = 0; b < ITMHistoria.Biomas.Length; b++)
            {
                var bi = ITMHistoria.Biomas[b];
                bool aberto = ITMHistoria.BiomaAberto(b), boss = ITMHistoria.BiomaFeito(b);
                float y0 = 6 + b * 124;
                var cor = ITMUI.Hex(bi.cor); cor.a = 0.9f;
                var c = Caixa(20, y0, 1760, y0 + 114, aberto ? cor : new Color(0.2f, 0.2f, 0.25f, 0.8f));
                var arte = ITMUI.Img(c, "Arte", ITMHistoria.Arte(b), aberto ? Color.white : new Color(0.3f, 0.3f, 0.38f)); arte.preserveAspect = false;
                ITMUI.Local(arte.rectTransform, -790, 0, 140, 100);
                var simb = ITMUI.Img(c, "Simb", ITMHistoria.Simbolo(b), Color.white); simb.preserveAspect = true;
                ITMUI.Local(simb.rectTransform, -680, 0, 70, 70);
                var tn = Texto(c, (b + 1) + ". " + bi.nome + (aberto ? "" : "  (FECHADO)"), 32, Color.white, TextAnchor.MiddleLeft, -380, 20, 520, 46);
                ITMUI.Contorno(tn, ITMUI.AzulEscuro, 2);
                int feitas = 0; for (int q = 0; q < ITMHistoria.NPistas; q++) if (ITMHistoria.PistaFeita(b, q)) feitas++;
                var ti = Texto(c, "★ " + ITMHistoria.EstrelasBioma(b) + "/48   ·   PISTAS " + feitas + "/" + ITMHistoria.NPistas + "   ·   " + (boss ? "<color=#FFD23F>BOSS VENCIDO</color>" : "boss por vencer"), 22, Color.white, TextAnchor.MiddleLeft, -380, -24, 520, 34);
                ITMUI.Contorno(ti, ITMUI.AzulEscuro, 2);
                for (int q = 0; q < ITMHistoria.NPistas; q++)
                {
                    int id = bi.pistas[q].personagem;
                    if (id < 0) continue;
                    bool tem = ITMLoja.PilotoDesbloqueado(id);
                    var f = ITMUI.Img(c, "P" + q, "Caras/" + id.ToString("00") + "_" + ITMElenco.Ficheiros[Mathf.Clamp(id, 0, ITMElenco.Ficheiros.Length - 1)], tem ? Color.white : new Color(0.12f, 0.12f, 0.2f, 0.9f));
                    f.preserveAspect = true;
                    ITMUI.Local(f.rectTransform, 240 + q * 160, 12, 86, 86);
                    var tq = Texto(c, ITMElenco.Nomes[id].ToUpperInvariant(), 15, tem ? ITMUI.Amarelo : Color.white, TextAnchor.MiddleCenter, 240 + q * 160, -44, 156, 22);
                    tq.resizeTextForBestFit = true; tq.resizeTextMinSize = 10; tq.resizeTextMaxSize = 15;
                }
            }
        }

        // ------------------------------------------------------------ RECORDES
        void DesenharRecordes()
        {
            const int porPag = 12;
            int n = ITMMapas.Lista.Length;
            paginas = Mathf.CeilToInt(n / (float)porPag);
            for (int k = 0; k < porPag; k++)
            {
                int i = pagina * porPag + k;
                if (i >= n) break;
                var m = ITMMapas.Lista[i];
                var recs = ITMContraRelogio.Recordes(m.cena);
                int med = ITMContraRelogio.MedalhaGuardada(m.cena);
                float x0 = k % 2 == 0 ? 20 : 900, y0 = 10 + (k / 2) * 123;
                var c = Caixa(x0, y0, x0 + 860, y0 + 113, new Color(0.03f, 0.04f, 0.15f, 0.6f));
                var foto = ITMUI.Img(c, "Foto", string.IsNullOrEmpty(m.foto) ? null : m.foto, Color.white);
                ITMUI.Local(foto.rectTransform, -350, 0, 180, 90);
                Texto(c, m.nome, 28, Color.white, TextAnchor.MiddleLeft, -20, 22, 440, 40);
                Texto(c, recs.Count > 0 ? "RECORDE " + ITMProgresso.Tempo(recs[0].tempo) + " · " + recs[0].nome : "sem recorde", 22, ITMUI.Amarelo, TextAnchor.MiddleLeft, -20, -20, 440, 34);
                var bola = ITMUI.Img(c, "Medalha", "Sprites/medalha", ITMUI.Hex(ITMContraRelogio.CoresMedalha[med]));
                ITMUI.Local(bola.rectTransform, 340, 0, 84, 84);
                Texto(bola.transform, med > 0 ? ITMContraRelogio.NomesMedalha[med].Substring(0, Mathf.Min(3, ITMContraRelogio.NomesMedalha[med].Length)) : "-", 24, ITMUI.AzulEscuro, TextAnchor.MiddleCenter, 0, 0, 84, 84);
            }
        }

        // ------------------------------------------------------------ teclado
        void Update()
        {
            var sel = EventSystem.current != null ? EventSystem.current.currentSelectedGameObject : null;
            bool aEscrever = sel != null && sel.GetComponent<InputField>() != null && sel.GetComponent<InputField>().isFocused;
            if (aEscrever) return;
            if (!ITMCarreiraUI.Bloqueia && Input.GetKeyDown(KeyCode.Escape)) { if (listaTitulos > 0) { listaTitulos = 0; pagina = 0; Desenhar(); } else Fechar(); return; }
            if (Input.GetKeyDown(KeyCode.Q) || Input.GetKeyDown(KeyCode.LeftArrow)) MudarPagina(-1);
            if (Input.GetKeyDown(KeyCode.E) || Input.GetKeyDown(KeyCode.RightArrow)) MudarPagina(1);
            if (Input.GetKeyDown(KeyCode.Tab)) { MudarAba((aba + 1) % Abas.Length); ITMSons.Passar(); }
        }

        public void Fechar()
        {
            if (aoFechar != null) aoFechar();
            Destroy(gameObject);
        }
    }
}
