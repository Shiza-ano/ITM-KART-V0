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
            // REMAKE: cada jogador vê o SEU cartão de batalha (o mesmo do início das corridas) e muda o nome e o título ao lado
            for (int j = 1; j <= 2; j++)
            {
                int jj = j;
                float x0 = j == 1 ? 20 : 900;
                var c = Caixa(x0, 10, x0 + 860, 470, new Color(0.03f, 0.04f, 0.15f, 0.7f));
                int pid = j == 1 ? PlayerPrefs.GetInt("ITM_Piloto", 0) : PlayerPrefs.GetInt(ITMMultijogador.ChavePiloto2, 0);
                pid = Mathf.Clamp(pid, 0, ITMElenco.Total - 1);
                var cart = ITMCartaoBatalha.Criar(c, j, pid, ITMVariantes.Escolhida(pid), 0.57f);
                ITMUI.Local(cart, -255, 0, cart.sizeDelta.x, cart.sizeDelta.y);
                Texto(c, "JOGADOR " + j, 34, j == 1 ? ITMUI.Laranja : ITMUI.AzulTurbo, TextAnchor.MiddleLeft, 190, 190, 400, 50);
                Texto(c, "NOME", 24, ITMUI.AzulCeu, TextAnchor.MiddleLeft, 190, 135, 400, 34);
                Campo(c, ITMProgresso.Nome(j), 110, 90, nomeNovo => { ITMProgresso.MudarNome(jj, nomeNovo); Desenhar(); });
                Texto(c, "TÍTULO", 24, ITMUI.AzulCeu, TextAnchor.MiddleLeft, 190, 20, 400, 34);
                string tid = ITMProgresso.Titulo(j);
                string tit = ITMProgresso.TextoTitulo(tid);
                var bt = ITMUI.Botao(c, "Titulo", null, new Color(0, 0, 0, 0), null, 0, Color.white, () => MostrarTitulos(jj));
                ITMUI.Local((RectTransform)bt.transform, 165, -30, 470, 62);
                ITMCartaoBatalha.PlacaTitulo(bt.transform, tid, tit.Length > 0 ? tit : "(sem título)", 0, 0, 470, 62).raycastTarget = false;
                Texto(c, "carrega para escolher · " + Titulos(j).Count + " títulos", 20, ITMUI.AzulCeu, TextAnchor.MiddleLeft, 190, -80, 400, 30);
                Texto(c, "a foto e a versão vêm da personagem escolhida", 18, new Color(1, 1, 1, 0.5f), TextAnchor.MiddleLeft, 190, -190, 400, 30);
            }
            var e = Caixa(20, 490, 1760, 750, new Color(0.03f, 0.04f, 0.15f, 0.6f));
            string resumo = "CORRIDAS: <color=#FFE14D>" + ITMProgresso.Contador("corridas") + "</color>     VITÓRIAS: <color=#FFE14D>" + ITMProgresso.Contador("vitorias") + "</color>" +
                       "     NÍVEL DE CARREIRA: <color=#FFE14D>" + ITMCarreira.Nivel + "</color>     FEITOS: <color=#FFE14D>" + ITMConquistas.Feitas() + "/" + ITMConquistas.Total + "</color>" +
                       "\nHISTÓRIA: <color=#FFE14D>★ " + ITMHistoria.EstrelasTotal() + "/" + ITMHistoria.EstrelasMaxTotal + "</color>" +
                       "     BOSSES: <color=#FFE14D>" + BossesHistoria() + "/" + ITMHistoria.Biomas.Length + "</color>" +
                       "     PERSONAGENS: <color=#FFE14D>" + ITMSkins.Tens + "/" + ITMSkins.Ativos + "</color>\n" +
                       "<size=26>" + ITMRivalidade.Texto() + "</size>\n" +
                       "<size=22>Títulos: FEITOS e MEDALHAS da caderneta, MISSÕES completas, MAESTRIA e FAMA. A cor da placa é a raridade do título.</size>";
            var t = Texto(e, resumo, 30, Color.white, TextAnchor.MiddleCenter, 0, 0, 1680, 240);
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
            l.Sort((x, y) => ITMProgresso.RaridadeTitulo(y).CompareTo(ITMProgresso.RaridadeTitulo(x)));   // REMAKE: os mais raros primeiro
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
                var b = ITMUI.Botao(conteudo, "T" + i, "Sprites/pilula", eq ? ITMUI.Laranja : new Color(0, 0, 0, 0), null, 0, Color.white, () =>
                {
                    ITMProgresso.EquiparTitulo(j, id);
                    pagina = 0;
                    listaTitulos = 0;
                    ITMSons.Compra();
                    Desenhar();
                });
                var r = (RectTransform)b.transform;
                r.anchorMin = r.anchorMax = new Vector2(0, 1); r.pivot = new Vector2(0.5f, 0.5f);
                r.sizeDelta = new Vector2(560, 72);
                r.anchoredPosition = new Vector2(x0 + 280, -(y0 + 36));
                ITMCartaoBatalha.PlacaTitulo(b.transform, id, txt, 0, 0, eq ? 540 : 556, eq ? 56 : 66).raycastTarget = false;
            }
            bool p = paginas > 1;
            setaE.gameObject.SetActive(p); setaD.gameObject.SetActive(p);
            tPagina.text = p ? (pagina + 1) + "/" + paginas : "";
        }

        void Campo(Transform pai, string valor, float x, float y, System.Action<string> aoMudar)
        {
            var fundo = ITMUI.Img(pai, "Campo", "Sprites/pilula", Color.white);
            ITMUI.Local(fundo.rectTransform, x + 55, y, 470, 64);   // 22/12: tinha 640 e tapava o cartão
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
        // 21/12: MAESTRIA nova — à esquerda a grelha das caras (com o nível num selo), à direita o detalhe da personagem
        // escolhida: foto de ação, nível, barra de XP, o CAMINHO dos 5 níveis com o prémio de cada um e, no fim, a FAMA.
        int maeSel = -1;
        void DesenharMaestria()
        {
            const int cols = 6, porPag = 30;
            var ordem = ITMClasses.Ordem;
            paginas = Mathf.CeilToInt(ordem.Length / (float)porPag);
            if (maeSel < 0 || System.Array.IndexOf(ordem, maeSel) < 0) maeSel = ordem[0];
            var grelha = Caixa(20, 10, 820, 740, new Color(0.03f, 0.06f, 0.18f, 0.7f));
            for (int k = 0; k < porPag; k++)
            {
                int o = pagina * porPag + k;
                if (o >= ordem.Length) break;
                int id = ordem[o];
                int n = ITMMaestria.Nivel(id);
                bool tem = ITMLoja.PilotoDesbloqueado(id);
                float cx = -330 + (k % cols) * 132, cy = 300 - (k / cols) * 140;
                Color corN = n >= 5 ? ITMUI.Laranja : n > 0 ? ITMUI.Azul : ITMUI.Linha;
                var b = ITMUI.Botao(grelha, "M" + id, "Sprites/hexagono", id == maeSel ? ITMUI.Branco : corN, null, 0, Color.white, () => { maeSel = id; ITMSons.Passar(); Desenhar(); });
                ITMUI.Local((RectTransform)b.transform, cx, cy, 118, 118);
                var cara = ITMUI.Img(b.transform, "Cara", "Caras/" + id.ToString("00") + "_" + ITMElenco.Ficheiros[id], tem ? Color.white : new Color(0.25f, 0.27f, 0.4f));
                cara.preserveAspect = true; cara.raycastTarget = false; ITMUI.Local(cara.rectTransform, 0, 6, 92, 92);
                var selo = ITMUI.Img(b.transform, "Selo", "Sprites/circulo", ITMUI.AzulEscuro); selo.raycastTarget = false;
                ITMUI.Local(selo.rectTransform, 40, -40, 40, 40); ITMUI.Contorno(selo, corN, 3f);
                var tn = Texto(selo.transform, n.ToString(), 24, n >= 5 ? ITMUI.Laranja : Color.white, TextAnchor.MiddleCenter, 0, 0, 40, 40);
                tn.font = ITMUI.FonteTitulo; tn.raycastTarget = false;
            }
            DetalheMaestria(maeSel);
        }

        void DetalheMaestria(int id)
        {
            int n = ITMMaestria.Nivel(id);
            var c = Caixa(840, 10, 1760, 740, new Color(0.03f, 0.06f, 0.18f, 0.85f));
            var foto = ITMUI.Img(c, "Foto", ITMCartaoBatalha.Foto(id), Color.white);
            if (foto.sprite == null) foto.sprite = ITMUI.Spr(ITMVariantes.Carta(id, 0));
            foto.preserveAspect = true; ITMUI.Local(foto.rectTransform, -300, 60, 290, 368);
            if (n >= 5) ITMBrilhoCarta.Por(foto);
            var tNome = Texto(c, ITMElenco.Nomes[id].ToUpperInvariant(), 44, Color.white, TextAnchor.MiddleLeft, 150, 316, 560, 60);
            tNome.font = ITMUI.FonteTitulo; ITMUI.UmaLinha(tNome, 44, 18);
            Texto(c, "MAESTRIA " + (n >= 5 ? "MÁXIMA" : "NÍVEL " + n) + "   ·   " + ITMMaestria.XP(id) + " XP", 26, n >= 5 ? ITMUI.Laranja : ITMUI.Amarelo, TextAnchor.MiddleLeft, 150, 266, 560, 36);
            if (n < ITMMaestria.NivelMax)
            {
                Barra(c, 150, 232, 540, ITMMaestria.Progresso(id), ITMUI.Laranja);
                Texto(c, "faltam " + (ITMMaestria.XPNivel[n + 1] - ITMMaestria.XP(id)) + " XP para o nível " + (n + 1) + " (ganha-se XP a correr com esta personagem)", 18, ITMUI.AzulCeu, TextAnchor.MiddleLeft, 150, 206, 560, 26);
            }
            // o caminho dos 5 níveis
            for (int l = 1; l <= ITMMaestria.NivelMax; l++)
            {
                bool ok = n >= l, prox = n + 1 == l;
                float y = 150 - (l - 1) * 74;
                var linha = ITMUI.Img(c, "Nivel" + l, "Sprites/painel", ok ? new Color(1f, 0.76f, 0.24f, 0.22f) : prox ? new Color(0.15f, 0.39f, 0.92f, 0.35f) : new Color(0f, 0f, 0f, 0.3f));
                ITMUI.Local(linha.rectTransform, 150, y, 560, 64); ITMUI.Contorno(linha, ok ? ITMUI.Laranja : prox ? ITMUI.Azul : ITMUI.Linha, 2f);
                var hx = ITMUI.Img(linha.transform, "Hex", "Sprites/hexagono", ok ? ITMUI.Laranja : prox ? ITMUI.Azul : ITMUI.Linha);
                ITMUI.Local(hx.rectTransform, -242, 0, 54, 54); hx.preserveAspect = true;
                var tl = Texto(hx.transform, l.ToString(), 26, ok ? ITMUI.AzulEscuro : Color.white, TextAnchor.MiddleCenter, 0, 0, 54, 54); tl.font = ITMUI.FonteTitulo;
                Texto(linha.transform, ITMMaestria.Recompensas[l], 22, Color.white, TextAnchor.MiddleLeft, 30, 10, 440, 30);
                Texto(linha.transform, ok ? "GANHO" : ITMMaestria.XPNivel[l] + " XP", 18, ok ? ITMUI.Laranja : ITMUI.AzulCeu, TextAnchor.MiddleLeft, 30, -16, 440, 26);
            }
            // fama (depois do nível 5)
            int f = ITMFama.Nivel(id);
            string fama = n < 5 ? "Depois do nível 5 começa a FAMA: títulos raros e moedas."
                        : f >= ITMFama.Max ? "FAMA MÁXIMA · « " + ITMFama.TextoTitulo(id + "." + f) + " »"
                        : "FAMA " + (f > 0 ? ITMFama.Nomes[f] : "—") + " · " + ITMFama.XP(id) + "/" + ITMFama.XPFama[f + 1] + " · próximo título: " + ITMFama.Nomes[f + 1];
            var tf = Texto(c, fama, 20, n >= 5 ? (f > 0 ? ITMUI.Hex(ITMFama.Cores[f]) : ITMUI.Amarelo) : ITMUI.AzulCeu, TextAnchor.MiddleCenter, 0, -330, 880, 40);
            if (f >= ITMFama.Max) tf.gameObject.AddComponent<ITMArcoIris>();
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
                float y0 = 4 + b * 106;
                var cor = ITMUI.Hex(bi.cor); cor.a = 0.9f;
                var c = Caixa(20, y0, 1760, y0 + 99, aberto ? cor : new Color(0.2f, 0.2f, 0.25f, 0.8f));
                var arte = ITMUI.Img(c, "Arte", ITMHistoria.Arte(b), aberto ? Color.white : new Color(0.3f, 0.3f, 0.38f)); arte.preserveAspect = false;
                ITMUI.Local(arte.rectTransform, -790, 0, 140, 88);
                var simb = ITMUI.Img(c, "Simb", ITMHistoria.Simbolo(b), Color.white); simb.preserveAspect = true;
                ITMUI.Local(simb.rectTransform, -680, 0, 70, 70);
                var tn = Texto(c, (b + 1) + ". " + bi.nome + (aberto ? "" : "  (FECHADO)"), 32, Color.white, TextAnchor.MiddleLeft, -380, 20, 520, 46);
                ITMUI.Contorno(tn, ITMUI.AzulEscuro, 2);
                int feitas = 0; for (int q = 0; q < ITMHistoria.NPistas(b); q++) if (ITMHistoria.PistaFeita(b, q)) feitas++;
                var ti = Texto(c, "★ " + ITMHistoria.EstrelasBioma(b) + "/" + ITMHistoria.EstrelasMax(b) + "   ·   DUELOS " + feitas + "/" + ITMHistoria.NPistas(b) + "   ·   " + (boss ? "<color=#FFD23F>BOSS VENCIDO</color>" : "boss por vencer"), 22, Color.white, TextAnchor.MiddleLeft, -380, -24, 520, 34);
                ITMUI.Contorno(ti, ITMUI.AzulEscuro, 2);
                for (int q = 0; q < ITMHistoria.NPistas(b); q++)
                {
                    int id = bi.pistas[q].personagem;
                    if (id < 0) continue;
                    bool tem = ITMLoja.PilotoDesbloqueado(id);
                    var f = ITMUI.Img(c, "P" + q, "Caras/" + id.ToString("00") + "_" + ITMElenco.Ficheiros[Mathf.Clamp(id, 0, ITMElenco.Ficheiros.Length - 1)], tem ? Color.white : new Color(0.12f, 0.12f, 0.2f, 0.9f));
                    f.preserveAspect = true;
                    ITMUI.Local(f.rectTransform, 150 + q * 114, 10, 74, 74);
                    var tq = Texto(c, ITMElenco.Nomes[id].ToUpperInvariant(), 15, tem ? ITMUI.Amarelo : Color.white, TextAnchor.MiddleCenter, 150 + q * 114, -38, 110, 20);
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
