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

        static readonly string[] Abas = { "PERFIL", "CONQUISTAS", "MAESTRIA", "TAÇAS", "RECORDES" };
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
                var b = ITMUI.Botao(palco, "Aba" + i, "Sprites/pilula", ITMUI.Hex("1a2170"), Abas[i], 34, Color.white, () => MudarAba(k));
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
                fundosAbas[i].color = i == aba ? ITMUI.Amarelo : ITMUI.Hex("1a2170");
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
                case 3: DesenharTrofeus(); break;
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
                       "     BOSSES VENCIDOS: <color=#FFD23F>" + ITMTacasAB.BossesVencidos() + "/" + ITMTacasAB.Lista.Length + "</color>\n\n" +
                       "<size=28>" + ITMRivalidade.Texto() + "</size>\n\n" +
                       "<size=24>Os títulos ganham-se nas CONQUISTAS, na MAESTRIA das personagens (nível 2 e 5) e na FAMA (depois da maestria máxima).\nO teu nome e título aparecem nos cartões do início de cada corrida.</size>";
            var t = Texto(e, resumo, 34, Color.white, TextAnchor.MiddleCenter, 0, 0, 1680, 300);
            t.lineSpacing = 1.1f;
        }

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
            var ph = ITMUI.Txt(fundo.transform, "Dica", "escreve o teu nome", 28, new Color(0.07f, 0.09f, 0.29f, 0.45f), TextAnchor.MiddleCenter);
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
            const int porPag = 10;
            paginas = Mathf.CeilToInt(ITMConquistas.Total / (float)porPag);
            for (int k = 0; k < porPag; k++)
            {
                int i = pagina * porPag + k;
                if (i >= ITMConquistas.Total) break;
                var d = ITMConquistas.Lista[i];
                bool feita = ITMConquistas.Feita(i);
                float x0 = k % 2 == 0 ? 20 : 900, y0 = 10 + (k / 2) * 150;
                var c = Caixa(x0, y0, x0 + 860, y0 + 140, feita ? new Color(0.24f, 0.7f, 0.29f, 0.9f) : new Color(0.03f, 0.04f, 0.15f, 0.6f));
                bool oculta = d.secreta && !feita;
                Texto(c, oculta ? "??? CONQUISTA SECRETA" : d.nome, 32, feita ? Color.white : oculta ? new Color(0.78f, 0.65f, 1f) : ITMUI.Amarelo, TextAnchor.MiddleLeft, -60, 38, 700, 44);
                Texto(c, oculta ? "Há coisas que só vê quem fica até ao fim..." : d.descricao, 22, Color.white, TextAnchor.UpperLeft, -60, -22, 700, 70);
                string prog = ITMConquistas.Progresso(i);
                Texto(c, feita ? "FEITA!" : ("+" + d.moedas + (prog.Length > 0 ? "\n" + prog : "")), 26, feita ? Color.white : ITMUI.Amarelo, TextAnchor.MiddleRight, 330, 0, 160, 100);
            }
        }

        // ------------------------------------------------------------ MAESTRIA
        void DesenharMaestria()
        {
            const int cols = 6, porPag = 18;
            paginas = Mathf.CeilToInt(ITMElenco.Total / (float)porPag);
            var ordem = ITMClasses.Ordem;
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

        // ------------------------------------------------------------ TROFÉUS
        void DesenharTrofeus()
        {
            // v0.9o: as TAÇAS novas (uma por mapa A-B): eventos feitos, boss e o kart que o boss dá
            for (int i = 0; i < ITMTacasAB.Lista.Length; i++)
            {
                var tc = ITMTacasAB.Lista[i];
                float y0 = 10 + i * 145;
                bool aberta = ITMTacasAB.Aberta(i), boss = ITMTacasAB.Feito(i, 4);
                var cor = ITMUI.Hex(tc.cor); cor.a = 0.9f;
                var c = Caixa(20, y0, 1760, y0 + 132, aberta ? cor : new Color(0.2f, 0.2f, 0.25f, 0.8f));
                var tn = Texto(c, tc.nome + (aberta ? "" : "  (FECHADA)"), 34, Color.white, TextAnchor.MiddleLeft, -560, 0, 560, 50);
                ITMUI.Contorno(tn, ITMUI.AzulEscuro, 2);
                for (int e = 0; e < 5; e++)
                {
                    bool f = ITMTacasAB.Feito(i, e);
                    var bola = ITMUI.Img(c, "E", "Sprites/circulo", f ? ITMUI.Hex("3cc43a") : new Color(0, 0, 0, 0.35f));
                    ITMUI.Local(bola.rectTransform, -60 + e * 120, 10, 74, 74);
                    Texto(bola.transform, e == 4 ? "BOSS" : (e + 1).ToString(), e == 4 ? 20 : 32, Color.white, TextAnchor.MiddleCenter, 0, 0, 74, 74);
                    Texto(c, e == 4 ? tc.boss : ITMTacasAB.NomesEvento[e], 15, Color.white, TextAnchor.MiddleCenter, -60 + e * 120, -46, 118, 22);
                }
                string premio = ITMGaragemTeste.NomeKart(ITMGaragemTeste.IndiceKart(ITMTacasAB_Premio(i)));
                Texto(c, (boss ? "GANHASTE: " : "PRÉMIO DO BOSS: ") + premio, 26, boss ? ITMUI.Amarelo : Color.white, TextAnchor.MiddleRight, 640, 0, 400, 40);
            }
        }

        static string ITMTacasAB_Premio(int t) { return ITMGaragemTeste.PremioBoss[Mathf.Clamp(t, 0, ITMGaragemTeste.PremioBoss.Length - 1)]; }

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
            if (Input.GetKeyDown(KeyCode.Escape)) { if (listaTitulos > 0) { listaTitulos = 0; pagina = 0; Desenhar(); } else Fechar(); return; }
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
