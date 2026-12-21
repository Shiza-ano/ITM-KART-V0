using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // REMAKE (18/12/2026) — CADERNETA: rework das conquistas e missões ("são deixadas muito de lado").
    //  1) CARREIRA: 18 categorias que sobem sempre (nunca se perdem), cada uma com 5 medalhas
    //     BRONZE → PRATA → OURO → PLATINA → LENDA. Cada medalha dá moedas (e joias a partir do OURO), o OURO e a LENDA
    //     dão um título. Todas juntas dão o NÍVEL DE CARREIRA (1 ponto por medalha: 18 × 5 = 90 pontos).
    //  2) FEITOS: as 31 conquistas antigas + 10 novas da condução e dos poderes do REMAKE (as chaves ITM_Conq_N ficam).
    //  3) MISSÕES: agora por PILOTO BASE (as skins contam para a base), 5 missões cada — as 3 de antes + 2 novas:
    //     o PODER da personagem e uma de MESTRE (vencer no DIFÍCIL ou acima). As 5 feitas dão o título "FÃ N.º 1 DE …".
    // Um ecrã só, com 3 separadores (ITMCarreiraUI). Abre-se no menu (MISSÕES), no perfil e no mundo da história.
    public static class ITMCarreira
    {
        public static readonly string[] Medalhas = { "BRONZE", "PRATA", "OURO", "PLATINA", "LENDA" };
        public static readonly string[] CoresMedalha = { "CD7F32", "C9CCF2", "FFE14D", "5BC0FF", "FF8A2B" };
        public static readonly int[] MoedasMedalha = { 100, 250, 500, 1000, 2500 };
        public static readonly int[] JoiasMedalha = { 0, 0, 2, 5, 15 };

        public class Cat
        {
            public string id, nome, desc, tituloOuro, tituloLenda;
            public int[] metas;
            public Cat(string i, string n, string d, int[] m, string tOuro, string tLenda) { id = i; nome = n; desc = d; metas = m; tituloOuro = tOuro; tituloLenda = tLenda; }
        }

        public static readonly Cat[] Lista =
        {
            new Cat("corridas", "PILOTO", "corridas feitas", new[] { 10, 50, 150, 400, 1000 }, "VETERANO DO ASFALTO", "MIL CORRIDAS NAS COSTAS"),
            new Cat("vitorias", "VENCEDOR", "vitórias", new[] { 3, 25, 75, 200, 500 }, "COLECIONADOR DE VITÓRIAS", "O IMBATÍVEL"),
            new Cat("podios", "PÓDIO", "pódios", new[] { 5, 40, 120, 300, 750 }, "SEMPRE NO PÓDIO", "DONO DO PÓDIO"),
            new Cat("drift", "DRIFTER", "turbos de drift", new[] { 50, 300, 1000, 3000, 8000 }, "MESTRE DO DRIFT", "PNEUS DE FUMO"),
            new Cat("ultra", "ULTRA", "ULTRA mini-turbos (roxos)", new[] { 5, 40, 150, 400, 1000 }, "ROXO É A MINHA COR", "ULTRA INSTINTO ETERNO"),
            new Cat("saltos", "SALTADOR", "saltos carregados", new[] { 10, 75, 250, 700, 2000 }, "PERNAS DE MOLA", "A GRAVIDADE É OPCIONAL"),
            new Cat("truques", "ACROBATA", "truques no ar", new[] { 10, 80, 300, 800, 2000 }, "ACROBATA DO ITM", "CIRCO DE UM HOMEM SÓ"),
            new Cat("acertos", "ATIRADOR", "ataques que acertaram", new[] { 10, 75, 250, 700, 2000 }, "MIRA DE ÁGUIA", "NINGUÉM ME ESCAPA"),
            new Cat("poderes", "PODEROSO", "poderes usados", new[] { 10, 60, 200, 500, 1200 }, "CHEIO DE PODER", "PODER ABSOLUTO"),
            new Cat("defesa", "MURALHA", "ataques bloqueados (escudo, item atrás ou reflexo)", new[] { 5, 30, 100, 250, 600 }, "PAREDE HUMANA", "INTOCÁVEL"),
            new Cat("moedas", "CAÇA-MOEDAS", "moedas apanhadas na pista", new[] { 100, 750, 2500, 7000, 20000 }, "BOLSOS CHEIOS", "BANQUEIRO DA PISTA"),
            new Cat("vacuos", "VÁCUO", "vácuos apanhados", new[] { 10, 60, 200, 500, 1200 }, "COLADO AO PARA-CHOQUES", "SOMBRA DE TODOS"),
            new Cat("arranques", "ARRANQUE", "arranques perfeitos", new[] { 3, 25, 80, 200, 500 }, "REFLEXOS DE GATO", "LUZ VERDE NA ALMA"),
            new Cat("km", "VIAJANTE", "km percorridos", new[] { 10, 50, 200, 500, 1500 }, "ESTRADA É CASA", "VOLTA AO MUNDO DE KART"),
            new Cat("mapas", "CONQUISTADOR", "mapas diferentes vencidos", new[] { 3, 8, 15, 25, 34 }, "BANDEIRA EM TODO O LADO", "DONO DO MAPA-MÚNDI"),
            new Cat("elenco", "ELENCO", "personagens diferentes com vitória", new[] { 3, 8, 15, 25, 39 }, "AMIGO DE TODOS", "O ELENCO É MEU"),
            new Cat("reviravoltas", "REVIRAVOLTA", "vitórias depois de estar em último", new[] { 1, 5, 15, 40, 100 }, "NUNCA DESISTE", "RESSURREIÇÃO"),
            new Cat("dificeis", "SEM MEDO", "vitórias no DIFÍCIL ou INSANO", new[] { 1, 10, 40, 100, 250 }, "FAZ O DIFÍCIL PARECER FÁCIL", "O INSANO SOU EU"),
        };

        public static int Total { get { return Lista.Length; } }

        public static int Valor(int c)
        {
            var cat = Lista[c];
            switch (cat.id)
            {
                case "km": return Mathf.FloorToInt(ITMJornada.KmTotal);
                case "mapas": { int n = 0; foreach (var m in ITMMapas.Lista) if (m.Existe && ITMProgresso.Flag("venceu_" + m.cena)) n++; return n; }
                case "elenco": { var b = new HashSet<int>(); for (int i = 0; i < ITMElenco.Total; i++) if (ITMProgresso.Flag("ganhou_" + i)) b.Add(ITMSkins.Base(i)); return b.Count; }
            }
            return ITMProgresso.Contador("car_" + cat.id);
        }

        // medalha já ganha: -1 = nenhuma, 0..4
        public static int Medalha(int c) { return PlayerPrefs.GetInt("ITM_Car_" + Lista[c].id, -1); }
        public static int Pontos() { int n = 0; for (int c = 0; c < Total; c++) n += Medalha(c) + 1; return n; }
        public static int PontosMax { get { return Total * 5; } }
        public static int Nivel { get { return 1 + Pontos() / 3; } }   // 90 pontos = nível 31
        public static float Progresso(int c)
        {
            int m = Medalha(c); if (m >= 4) return 1f;
            int ant = m < 0 ? 0 : Lista[c].metas[m], prox = Lista[c].metas[m + 1];
            return Mathf.Clamp01((Valor(c) - ant) / (float)Mathf.Max(1, prox - ant));
        }

        public static string TextoTitulo(string v)
        {
            var p = v.Split('.'); int c, m;
            if (p.Length != 2 || !int.TryParse(p[0], out c) || !int.TryParse(p[1], out m) || c < 0 || c >= Total) return "";
            return m >= 4 ? Lista[c].tituloLenda : Lista[c].tituloOuro;
        }

        // soma o que o jogador fez na corrida e dá as medalhas novas
        public static void FimCorrida(ITMResultado r)
        {
            if (r == null) return;
            var s = r.stats ?? new ITMStatsCorrida();
            bool corrida = r.modo != ITMModo.Modo.ContraRelogio;
            ITMProgresso.Somar("car_corridas");
            if (r.Venceu) { ITMProgresso.Somar("car_vitorias"); ITMProgresso.Marcar("venceu_" + r.mapa); }
            if (corrida && r.lugar >= 1 && r.lugar <= 3) ITMProgresso.Somar("car_podios");
            Somar("drift", s.miniTurbos + s.superTurbos + s.ultraTurbos);
            Somar("ultra", s.ultraTurbos);
            Somar("saltos", s.saltosCarregados);
            Somar("truques", s.truques);
            Somar("acertos", s.acertos);
            Somar("poderes", s.poderes);
            Somar("defesa", s.escudoSalvou + s.bloqueiosAtras + s.refletidos);
            Somar("moedas", s.moedas);
            Somar("vacuos", s.vacuos);
            if (s.arranque == 1) ITMProgresso.Somar("car_arranques");
            if (r.Venceu && s.foiUltimo) ITMProgresso.Somar("car_reviravoltas");
            if (r.Venceu && r.dificuldade >= 2) ITMProgresso.Somar("car_dificeis");
            Verificar();
        }

        static void Somar(string id, int n) { if (n > 0) ITMProgresso.Somar("car_" + id, n); }

        public static void Verificar()
        {
            for (int c = 0; c < Total; c++)
            {
                int m = Medalha(c), v = Valor(c);
                while (m < 4 && v >= Lista[c].metas[m + 1])
                {
                    m++;
                    PlayerPrefs.SetInt("ITM_Car_" + Lista[c].id, m);
                    ITMLoja.Ganhar(MoedasMedalha[m]);
                    if (JoiasMedalha[m] > 0) ITMGemas.Ganhar(JoiasMedalha[m], "MEDALHA " + Medalhas[m] + " · " + Lista[c].nome);
                    string tit = m == 2 || m == 4 ? "t:" + c + "." + m : null;
                    if (tit != null) ITMProgresso.DesbloquearTitulo(tit);
                    ITMAvisos.Mostrar("MEDALHA " + Medalhas[m] + " · " + Lista[c].nome,
                                      "+" + MoedasMedalha[m] + " moedas" + (JoiasMedalha[m] > 0 ? " · +" + JoiasMedalha[m] + " joias" : "")
                                      + (tit != null ? " · título «" + TextoTitulo(tit.Substring(2)) + "»" : ""), ITMUI.Hex(CoresMedalha[m]));
                }
            }
            PlayerPrefs.Save();
        }

        public static void Repor()
        {
            foreach (var c in Lista) { PlayerPrefs.DeleteKey("ITM_Car_" + c.id); PlayerPrefs.DeleteKey("ITM_St_car_" + c.id); }
            foreach (var m in ITMMapas.Lista) PlayerPrefs.DeleteKey("ITM_Fl_venceu_" + m.cena);
        }
    }

    // ==================================================================================================== ECRÃ
    public class ITMCarreiraUI : MonoBehaviour
    {
        static readonly string[] Abas = { "CARREIRA", "FEITOS", "MISSÕES" };
        int aba, pagina, paginas, piloto = -1;
        RectTransform palco, conteudo;
        readonly List<Image> botoesAba = new List<Image>();
        Text tPagina, tCabeca;
        GameObject setaE, setaD;
        System.Action aoFechar;
        static ITMCarreiraUI inst; static int fechouFrame = -1;
        // os ecrãs de trás não reagem ao ESC enquanto a caderneta está aberta (nem no frame em que fecha)
        public static bool Bloqueia { get { return inst != null || Time.frameCount == fechouFrame || ITMComandosUI.Bloqueia; } }
        void Awake() { inst = this; }
        void OnDestroy() { if (inst == this) inst = null; fechouFrame = Time.frameCount; }

        public static ITMCarreiraUI Abrir(int aba = 0, System.Action aoFechar = null)
        {
            Canvas cv;
            var p = ITMUI.NovoCanvas("UI Caderneta", 66, out cv);
            var ui = cv.gameObject.AddComponent<ITMCarreiraUI>();
            ui.palco = p; ui.aoFechar = aoFechar;
            ui.Montar();
            ui.MudarAba(aba);
            return ui;
        }

        void Montar()
        {
            ITMEstiloUI.Fundo(palco, ITMUI.Laranja);
            var t = ITMUI.Txt(palco, "Titulo", "CADERNETA", 64, ITMUI.Branco, TextAnchor.MiddleLeft);
            t.font = ITMUI.FonteTitulo; ITMUI.Pos(t.rectTransform, 70, 30, 760, 120); ITMUI.Sombra(t, ITMUI.AzulEscuro, 6f);
            for (int i = 0; i < Abas.Length; i++)
            {
                int a = i;
                var b = ITMUI.Botao(palco, "Aba" + i, "Sprites/pilula", ITMUI.Azul, Abas[i], 30, ITMUI.Branco, () => { ITMSons.Passar(); MudarAba(a); });
                ITMUI.PosC((RectTransform)b.transform, 920 + i * 300, 75, 280, 74);
                botoesAba.Add(b.GetComponent<Image>());
            }
            tCabeca = ITMUI.Txt(palco, "Cabeca", "", 26, ITMUI.AzulCeu, TextAnchor.MiddleLeft);
            ITMUI.Pos(tCabeca.rectTransform, 72, 125, 1850, 165);
            conteudo = ITMUI.Novo(palco, "Conteudo"); ITMUI.Pos(conteudo, 0, 170, 1920, 960);
            var f = ITMUI.Botao(palco, "Fechar", "Sprites/hexagono", ITMUI.Laranja, "VOLTAR", 34, ITMUI.AzulEscuro, Fechar);
            ITMUI.PosC((RectTransform)f.transform, 960, 1022, 300, 76);
            var e = ITMUI.Botao(palco, "Ant", "Sprites/hexagono", ITMUI.Amarelo, "◀", 44, ITMUI.AzulEscuro, () => MudarPagina(-1));
            ITMUI.PosC((RectTransform)e.transform, 640, 1022, 130, 76); setaE = e.gameObject;
            var d = ITMUI.Botao(palco, "Seg", "Sprites/hexagono", ITMUI.Amarelo, "▶", 44, ITMUI.AzulEscuro, () => MudarPagina(1));
            ITMUI.PosC((RectTransform)d.transform, 1280, 1022, 130, 76); setaD = d.gameObject;
            tPagina = ITMUI.Txt(palco, "Pg", "", 24, ITMUI.AzulCeu, TextAnchor.MiddleCenter); ITMUI.PosC(tPagina.rectTransform, 1500, 1022, 200, 40);
        }

        void Fechar() { ITMSons.Passar(); Destroy(gameObject); if (aoFechar != null) aoFechar(); }

        void Update()
        {
            if (Input.GetKeyDown(KeyCode.Escape)) Fechar();
            if (Input.GetKeyDown(KeyCode.Q)) MudarAba((aba + Abas.Length - 1) % Abas.Length);
            if (Input.GetKeyDown(KeyCode.E)) MudarAba((aba + 1) % Abas.Length);
            if (Input.GetKeyDown(KeyCode.LeftArrow)) MudarPagina(-1);
            if (Input.GetKeyDown(KeyCode.RightArrow)) MudarPagina(1);
        }

        void MudarAba(int a)
        {
            aba = a; pagina = 0;
            for (int i = 0; i < botoesAba.Count; i++)
            {
                botoesAba[i].color = i == aba ? ITMUI.Amarelo : ITMUI.Azul;
                var tx = botoesAba[i].GetComponentInChildren<Text>(); if (tx != null) tx.color = i == aba ? ITMUI.AzulEscuro : ITMUI.Branco;
                botoesAba[i].transform.localScale = Vector3.one * (i == aba ? 1.06f : 1f);
            }
            Desenhar();
        }

        void MudarPagina(int d) { if (paginas <= 1) return; pagina = (pagina + d + paginas) % paginas; ITMSons.Passar(); Desenhar(); }

        void Desenhar()
        {
            for (int i = conteudo.childCount - 1; i >= 0; i--) Destroy(conteudo.GetChild(i).gameObject);
            paginas = 1;
            if (aba == 0) Carreira(); else if (aba == 1) Feitos(); else Missoes();
            setaE.SetActive(paginas > 1); setaD.SetActive(paginas > 1);
            tPagina.text = paginas > 1 ? (pagina + 1) + " / " + paginas : "";
        }

        // ------------------------------------------------------------ peças
        RectTransform Cartao(float x0, float y0, float x1, float y1, Color borda, float alfa = 0.94f)
        {
            var p = ITMUI.Img(conteudo, "Cartao", "Sprites/painel", new Color(ITMUI.Painel.r, ITMUI.Painel.g, ITMUI.Painel.b, alfa));
            ITMUI.Pos(p.rectTransform, x0, y0, x1, y1); ITMUI.Contorno(p, borda, 3f);
            return p.rectTransform;
        }
        Text T(Transform pai, string s, int tam, Color c, TextAnchor a, float x, float y, float w, float h, bool titulo = false)
        {
            var t = ITMUI.Txt(pai, "T", s, tam, c, a); ITMUI.Local(t.rectTransform, x, y, w, h);
            if (titulo) t.font = ITMUI.FonteTitulo;
            t.horizontalOverflow = HorizontalWrapMode.Wrap; t.resizeTextForBestFit = true; t.resizeTextMinSize = Mathf.Min(12, tam); t.resizeTextMaxSize = tam;
            return t;
        }
        void Barra(Transform pai, float x, float y, float w, float v, Color c)
        {
            var f = ITMUI.Img(pai, "Barra", null, ITMUI.Linha); ITMUI.Local(f.rectTransform, x, y, w, 12);
            var b = ITMUI.Img(f.transform, "Cheio", null, c);
            b.rectTransform.anchorMin = Vector2.zero; b.rectTransform.anchorMax = new Vector2(Mathf.Clamp01(v), 1f); b.rectTransform.offsetMin = b.rectTransform.offsetMax = Vector2.zero;
        }
        void Medalha(Transform pai, float x, float y, float tam, int m)
        {
            var h = ITMUI.Img(pai, "Medalha", "Sprites/hexagono", m >= 0 ? ITMUI.Hex(ITMCarreira.CoresMedalha[m]) : ITMUI.Linha);
            ITMUI.Local(h.rectTransform, x, y, tam, tam); h.preserveAspect = true;
            ITMUI.Contorno(h, ITMUI.AzulEscuro, 3f);
            if (m >= 4) h.gameObject.AddComponent<ITMArcoIris>();
            var t = T(h.transform, m >= 0 ? new[] { "I", "II", "III", "IV", "V" }[m] : "—", (int)(tam * 0.36f), ITMUI.AzulEscuro, TextAnchor.MiddleCenter, 0, 0, tam, tam, true);
        }

        // ------------------------------------------------------------ CARREIRA
        void Carreira()
        {
            int pts = ITMCarreira.Pontos();
            tCabeca.text = "NÍVEL DE CARREIRA <color=#FFE14D>" + ITMCarreira.Nivel + "</color>   ·   " + pts + " / " + ITMCarreira.PontosMax
                         + " medalhas   ·   OURO e LENDA dão títulos, OURO para cima dá joias";
            const int cols = 6;
            for (int c = 0; c < ITMCarreira.Total; c++)
            {
                var cat = ITMCarreira.Lista[c];
                int m = ITMCarreira.Medalha(c), v = ITMCarreira.Valor(c);
                float x0 = 60 + (c % cols) * 302, y0 = 10 + (c / cols) * 258;
                var cor = m >= 0 ? ITMUI.Hex(ITMCarreira.CoresMedalha[m]) : ITMUI.Linha;
                var k = Cartao(x0, y0, x0 + 288, y0 + 246, cor);
                Medalha(k, -88, 60, 96, m);
                T(k, cat.nome, 30, ITMUI.Branco, TextAnchor.MiddleLeft, 52, 80, 160, 40, true);
                T(k, v.ToString("N0").Replace(",", " "), 34, ITMUI.Amarelo, TextAnchor.MiddleLeft, 52, 40, 160, 40);
                T(k, cat.desc, 17, ITMUI.AzulCeu, TextAnchor.UpperCenter, 0, -18, 262, 44);
                Barra(k, 0, -58, 250, ITMCarreira.Progresso(c), m < 4 ? ITMUI.Hex(ITMCarreira.CoresMedalha[m + 1]) : ITMUI.Laranja);
                string prox = m >= 4 ? "TUDO FEITO" : ITMCarreira.Medalhas[m + 1] + " aos " + cat.metas[m + 1].ToString("N0").Replace(",", " ")
                            + " · +" + ITMCarreira.MoedasMedalha[m + 1] + (ITMCarreira.JoiasMedalha[m + 1] > 0 ? " · " + ITMCarreira.JoiasMedalha[m + 1] + " joias" : "");
                T(k, prox, 17, ITMUI.Branco, TextAnchor.MiddleCenter, 0, -82, 270, 24);
                for (int i = 0; i < 5; i++)
                {
                    var pip = ITMUI.Img(k, "Pip", "Sprites/circulo", i <= m ? ITMUI.Hex(ITMCarreira.CoresMedalha[i]) : ITMUI.Linha);
                    ITMUI.Local(pip.rectTransform, -60 + i * 30, -106, 18, 18);
                }
            }
        }

        // ------------------------------------------------------------ FEITOS
        void Feitos()
        {
            tCabeca.text = "FEITOS <color=#FFE14D>" + ITMConquistas.Feitas() + " / " + ITMConquistas.Total + "</color>   ·   cada feito dá moedas e um título com o nome dele";
            const int porPag = 12;
            paginas = Mathf.CeilToInt(ITMConquistas.Total / (float)porPag);
            for (int j = 0; j < porPag; j++)
            {
                int i = pagina * porPag + j;
                if (i >= ITMConquistas.Total) break;
                var d = ITMConquistas.Lista[i];
                bool feita = ITMConquistas.Feita(i), oculta = d.secreta && !feita;
                float x0 = 60 + (j % 4) * 452, y0 = 10 + (j / 4) * 258;
                var k = Cartao(x0, y0, x0 + 436, y0 + 246, feita ? ITMUI.Amarelo : ITMUI.Linha, feita ? 0.98f : 0.85f);
                var selo = ITMUI.Img(k, "Selo", "Sprites/medalha", feita ? Color.white : new Color(0.25f, 0.27f, 0.42f));
                ITMUI.Local(selo.rectTransform, -160, 62, 80, 80); selo.preserveAspect = true;
                T(k, oculta ? "???" : d.nome, 28, feita ? ITMUI.Amarelo : ITMUI.Branco, TextAnchor.MiddleLeft, 40, 62, 300, 80, true);
                T(k, oculta ? "Feito secreto. Há coisas que só vê quem fica até ao fim..." : d.descricao, 20, ITMUI.AzulCeu, TextAnchor.UpperLeft, 0, -30, 396, 90);
                string prog = ITMConquistas.Progresso(i);
                T(k, feita ? "FEITO" : "+" + d.moedas + " moedas" + (prog.Length > 0 ? "   ·   " + prog : ""), 22, feita ? ITMUI.Laranja : ITMUI.Amarelo, TextAnchor.MiddleLeft, 0, -96, 396, 30);
            }
        }

        // ------------------------------------------------------------ MISSÕES (grelha de pilotos à esquerda, detalhe à direita)
        void Missoes()
        {
            var bases = ITMMissoes.Bases();
            tCabeca.text = "MISSÕES <color=#FFE14D>" + ITMMissoes.FeitasTotal() + " / " + ITMMissoes.MaxTotal + "</color>   ·   correr com uma skin conta para a personagem base   ·   as 5 feitas dão o título FÃ N.º 1";
            if (piloto < 0 || !bases.Contains(piloto))
            {
                piloto = bases[0];
                int atual = ITMSkins.Base(PlayerPrefs.GetInt("ITM_Piloto", 0));
                if (bases.Contains(atual)) piloto = atual;
            }
            const int porPag = 20;
            paginas = Mathf.Max(1, Mathf.CeilToInt(bases.Count / (float)porPag));
            for (int j = 0; j < porPag; j++)
            {
                int i = pagina * porPag + j; if (i >= bases.Count) break;
                int id = bases[i];
                bool tem = ITMLoja.PilotoDesbloqueado(id);
                int f = ITMMissoes.FeitasDe(id);
                float cx = 150 + (j % 5) * 168, cy = 85 + (j / 5) * 196;
                var b = ITMUI.Botao(conteudo, "P" + id, "Sprites/painel", id == piloto ? ITMUI.Amarelo : ITMUI.Painel, null, 0, Color.white, () => { piloto = id; ITMSons.Passar(); Desenhar(); });
                var r = (RectTransform)b.transform; r.anchorMin = r.anchorMax = new Vector2(0, 1); r.pivot = new Vector2(0.5f, 0.5f);
                r.sizeDelta = new Vector2(156, 184); r.anchoredPosition = new Vector2(cx, -cy);
                var cara = ITMUI.Img(b.transform, "Cara", "Caras/" + id.ToString("00") + "_" + ITMElenco.Ficheiros[id], tem ? Color.white : new Color(0.2f, 0.2f, 0.28f));
                cara.preserveAspect = true; ITMUI.Local(cara.rectTransform, 0, 16, 130, 130); cara.raycastTarget = false;
                var tf = T(b.transform, f + "/" + ITMMissoes.PorPiloto, 22, id == piloto ? ITMUI.AzulEscuro : (f == ITMMissoes.PorPiloto ? ITMUI.Laranja : ITMUI.Amarelo), TextAnchor.MiddleCenter, 0, -70, 140, 30);
                tf.raycastTarget = false;
            }
            DetalheMissoes(piloto);
        }

        void DetalheMissoes(int id)
        {
            bool tem = ITMLoja.PilotoDesbloqueado(id);
            var k = Cartao(930, 0, 1860, 790, ITMUI.Laranja);
            var ret = ITMUI.Img(k, "Retrato", "Retratos/" + id.ToString("00") + "_" + ITMElenco.Ficheiros[id], tem ? Color.white : new Color(0.15f, 0.15f, 0.22f));
            if (ret.sprite == null) ret.sprite = ITMUI.Spr("Caras/" + id.ToString("00") + "_" + ITMElenco.Ficheiros[id]);
            ret.preserveAspect = true; ITMUI.Local(ret.rectTransform, -300, 230, 280, 280);
            T(k, ITMElenco.Nomes[id].ToUpperInvariant(), 48, ITMUI.Branco, TextAnchor.MiddleLeft, 110, 300, 600, 70, true);
            var pod = ITMPoderes.De(id);
            T(k, "PODER: <color=#FFE14D>" + pod.nome + "</color>\n<size=20>" + pod.desc + "</size>", 26, ITMUI.AzulCeu, TextAnchor.UpperLeft, 110, 200, 600, 110);
            bool todas = ITMMissoes.FeitasDe(id) == ITMMissoes.PorPiloto;
            T(k, (todas ? "<color=#FFC23D>TÍTULO GANHO: </color>" : "prémio final: título ") + "«" + ITMMissoes.TituloFa(id) + "»", 22, todas ? ITMUI.Branco : ITMUI.AzulCeu, TextAnchor.MiddleLeft, 110, 120, 600, 34);
            if (!tem) T(k, "Ainda não tens esta personagem: ganha-a no MODO HISTÓRIA para fazer as missões dela.", 24, ITMUI.Vermelho, TextAnchor.MiddleCenter, 0, 60, 820, 60);
            for (int m = 0; m < ITMMissoes.PorPiloto; m++)
            {
                var mi = ITMMissoes.De(id, m); bool ok = ITMMissoes.Feita(id, m); int pr = ITMMissoes.Progresso(id, m);
                float y = 20 - m * 96;
                var linha = ITMUI.Img(k, "M" + m, "Sprites/painel", ok ? new Color(0.18f, 0.9f, 0.65f, 0.25f) : new Color(0.07f, 0.08f, 0.16f, 0.9f));
                ITMUI.Local(linha.rectTransform, 0, y, 850, 84); ITMUI.Contorno(linha, ok ? ITMUI.Laranja : ITMUI.Linha, 2f);
                T(linha.transform, ITMMissoes.Etiqueta(m), 18, ITMUI.AzulTurbo, TextAnchor.MiddleLeft, -300, 22, 220, 26, true);
                T(linha.transform, ITMMissoes.Texto(mi, id), 24, ITMUI.Branco, TextAnchor.MiddleLeft, -80, 22, 640, 30);
                Barra(linha.transform, -80, -18, 640, mi.meta > 0 ? pr / (float)mi.meta : 0f, ok ? ITMUI.Laranja : ITMUI.Amarelo);
                T(linha.transform, ok ? "FEITA" : pr + " / " + mi.meta, 24, ok ? ITMUI.Laranja : ITMUI.Amarelo, TextAnchor.MiddleRight, 340, 14, 140, 30);
                T(linha.transform, "+" + mi.joias + " joias", 18, ITMUI.LaranjaClaro, TextAnchor.MiddleRight, 340, -20, 140, 26);
            }
        }
    }
}
