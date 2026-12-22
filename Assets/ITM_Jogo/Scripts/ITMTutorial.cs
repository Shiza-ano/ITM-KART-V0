using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // Tutorial em páginas (comandos e como se ganha tudo).
    // Na primeira vez que o jogo abre, o menu pergunta UMA vez se o queres ver; depois fica no botão TUTORIAL do menu.
    public class ITMTutorial : MonoBehaviour
    {
        public const string ChavePerguntado = "ITM_TutorialPerguntado";
        public System.Action aoFechar;

        struct Pagina { public string titulo, texto; public string[] teclas; }

        // v0.9o: páginas atualizadas (garagem, raridades, modos novos, poderes, dano, 2 jogadores). Os números vêm do jogo.
        static Pagina[] paginas;
        static Pagina[] Paginas { get { if (paginas == null) paginas = Fazer(); return paginas; } }

        static Pagina[] Fazer()
        {
            const string Y = "<color=#FFD23F>", F = "</color>";
            int ab = ITMMapas.DoModo(true).Count, voltas = ITMMapas.DoModo(false).Count;
            string precos = "do 1.º ao 4.º kart do Porto " + Y + "6 · 10 · 16 · 26" + F + " joias; cada bioma a seguir é mais caro (ou ganha-os no MODO HISTÓRIA)";
            return new[]
            {
                new Pagina { titulo = "BEM-VINDO AO ITM KART", teclas = new string[0],
                    texto = "Corridas de karts com a malta do ITM:\n" + Y + ITMClasses.OrdemBases.Length + " pilotos" + F + " (e " + (ITMClasses.Ordem.Length - ITMClasses.OrdemBases.Length) + " skins), " + Y + ITMGaragemTeste.Total + " karts" + F + ", " +
                            Y + ab + " descidas de A a B" + F + ", " + Y + voltas + " circuitos" + F + ".\n\n" +
                            "Estas páginas mostram os comandos e como se ganha tudo.\n<size=26>Podes voltar a vê-las quando quiseres no botão TUTORIAL do menu.</size>" },
                new Pagina { titulo = "CONDUZIR", teclas = new[] { "W", "A", "S", "D" },
                    texto = Y + "W" + F + " acelera · " + Y + "S" + F + " trava (e faz marcha-atrás) · " + Y + "A" + F + " e " + Y + "D" + F + " viram\n<size=28>Também dá com as SETAS.</size>\n\n" +
                            "Cuidado com as pancadas: cada pancada forte arranca uma peça ao kart.\nÀ " + Y + "7.ª pancada o kart parte-se" + F + ": ficas 3 s parado e voltas inteiro ao último checkpoint." },
                new Pagina { titulo = "DRIFT E MINI-TURBO", teclas = new[] { "SHIFT" },
                    texto = Y + "Segura o SHIFT enquanto viras" + F + " para fazer DRIFT.\nQuanto mais tempo seguras, mais forte é o turbo quando largas:\n<color=#7FE7FF>CLARO</color>  ›  <color=#FF9F1C>FORTE</color>  ›  <color=#B26BFF>ULTRA</color>\n<size=26>(as 3 bolinhas por cima do velocímetro mostram o nível)</size>\n\n" +
                            Y + "SALTO CARREGADO" + F + ": segura o SHIFT a andar a direito e larga — saltas e ganhas um turbo ao aterrar.\n<size=26>Bater de raspão numa parede faz-te deslizar por ela sem perder velocidade.</size>" },
                new Pagina { titulo = "SALTOS E TRUQUES", teclas = new[] { "ESPAÇO" },
                    texto = "No ar (numa rampa ou num dos saltos grandes das descidas), carrega no " + Y + "ESPAÇO" + F + " para fazer um TRUQUE: ganhas um turbo ao aterrar.\n<size=28>No chão, o ESPAÇO dá um saltinho.</size>\n\n" +
                            "Primeira vez? Nas " + Y + "OPÇÕES" + F + " há a " + Y + "CONDUÇÃO ASSISTIDA" + F + ": acelera sozinho e não te deixa sair da estrada." },
                new Pagina { titulo = "PODERES E OBSTÁCULOS", teclas = new[] { "E" },
                    texto = "Cada piloto tem o seu " + Y + "PODER" + F + ", mais forte quanto mais rara for a carta (os melhores são dos Lendários e Celestiais).\nA caixa em cima enche-se: o primeiro chega aos 18 s e o seguinte quase um minuto depois. Usa-o com " + Y + "E" + F + ".\n<size=26>Itens das caixas: segura o E para levar a nata, a bola ou o óleo ATRÁS do kart (protege-te) e larga a carregar em S para os atirar para trás.</size>\n\n" +
                            "Cada mapa tem os seus obstáculos (esmagadores, bombas, comboios, postes) e caixas de " + Y + "TNT" + F + " que rebentam." },
                new Pagina { titulo = "MODOS DE JOGO", teclas = new string[0],
                    texto = Y + "CORRIDA A-B" + F + " · descer a montanha até à meta, contra 4 bots\n" + Y + "3 VOLTAS" + F + " · circuitos de cerca de 1 km\n" +
                            Y + "CONTRA-RELÓGIO" + F + " · bater o teu recorde e ganhar medalhas\n" + Y + "APANHA-FRUTA" + F + " · apanhar as filas de fruta (estrelas a 22, 40 e 60 % da fruta)\n" +
                            Y + "MODO HISTÓRIA" + F + " · 6 biomas: estrelas em 4 eventos, depois o DESBLOQUEIO contra o rival (3 rondas) e o BOSS.\n\n<size=28>No free play escolhes a dificuldade com Q e E. Na história sobe sozinha de bioma para bioma.</size>" },
                new Pagina { titulo = "A GARAGEM", teclas = new string[0],
                    texto = "Antes de cada corrida escolhes o " + Y + "PILOTO" + F + " e o " + Y + "KART" + F + " na garagem.\nRaridades: <color=#B8C2CC>COMUM</color> · <color=#4FA8FF>RARO</color> · <color=#B060FF>ÉPICO</color> · <color=#FFB020>LENDÁRIO</color> · <color=#7FE7FF>CELESTIAL</color>\n" +
                            "<size=28>" + precos + ". Os Celestiais só se ganham nos bosses.</size>\n\n" +
                            "Compra " + Y + "MELHORIAS" + F + " em cada coluna (velocidade, aceleração, manobra, força) para subir o kart de nível.\nCom os 40 melhorias chega a " + Y + "LENDA" + F + " e abre a pintura " + Y + "DOURADA" + F + "." },
                new Pagina { titulo = "ARRANQUE, VÁCUO E AJUDAS", teclas = new[] { "R", "ESC" },
                    texto = Y + "ARRANQUE PERFEITO" + F + ": espera que as luzes vermelhas APAGUEM e acelera logo (acelerar antes queima a partida).\n" + Y + "VÁCUO" + F + ": cola-te atrás de outro kart para ganhar velocidade.\n\n" +
                            Y + "R" + F + " volta à pista se ficares preso · " + Y + "ESC" + F + " pausa" },
                new Pagina { titulo = "2 JOGADORES", teclas = new string[0],
                    texto = "No mesmo PC, com o ecrã dividido (botão 2 JOGADORES).\nCada jogador escolhe o seu piloto e o seu kart na garagem.\n\n" +
                            "<color=#FF4A55>JOGADOR 1</color>: WASD · SHIFT drift · ESPAÇO salto · E poder · R\n<color=#7FE7FF>JOGADOR 2</color>: SETAS · SHIFT dir. drift · CTRL dir. salto · ENTER · BACKSPACE" },
                new Pagina { titulo = "A JORNADA (TODOS OS DIAS)", teclas = new[] { "F12" },
                    texto = Y + "MAPA DA SEMANA" + F + ": prémios a dobrar e +" + ITMJornada.PremioSemana + " moedas por 5 pódios. " + Y + "1.ª VITÓRIA DO DIA" + F + ": +" + ITMJornada.BonusVitoriaDia + ".\n" +
                            Y + "RIVAL" + F + ": em cada corrida há um bot marcado a vermelho; acaba à frente dele. " + Y + "MELHORIA GRÁTIS" + F + " a cada " + ITMJornada.KmPorGomo.ToString("0") + " km.\n" +
                            "<size=28>Contra-relógio: o jogo dá-te um CÓDIGO para desafiares amigos (eles colam-no nos DESAFIOS). F12 tira uma foto.</size>" },
                new Pagina { titulo = "COMO SE GANHA TUDO", teclas = new string[0],
                    texto = Y + "MOEDAS" + F + ": ganham-se nas corridas e compram MELHORIAS (as barras do kart) e emotes. " + Y + "JOIAS" + F + ": compram karts, dourados e skins (ganham-se no modo história, nas missões e no evento da semana).\n" + Y + "MAESTRIA" + F + ": cada corrida dá XP ao piloto (títulos, emote exclusivo, versão dourada).\n" +
                            Y + "CONQUISTAS" + F + " e " + Y + "DESAFIOS" + F + " do dia dão prémios extra. Os " + Y + "PERSONAGENS" + F + " ganham-se no MODO HISTÓRIA (vence-os nas 3 rondas) e os " + Y + "BOSSES" + F + " dão karts.\n\n<size=28>Abre o jogo todos os dias: o PRÉMIO DIÁRIO cresce até ao 7.º dia seguido.</size>" },
            };
        }

        int pag;
        Text tTitulo, tTexto, tPag;
        RectTransform teclas;
        Button anterior, seguinte;

        public static ITMTutorial Abrir()
        {
            Canvas cv;
            ITMUI.NovoCanvas("UI Tutorial", 40, out cv);
            var t = cv.gameObject.AddComponent<ITMTutorial>();
            t.Montar(cv);
            PlayerPrefs.SetInt(ChavePerguntado, 1);
            PlayerPrefs.Save();
            return t;
        }

        void Montar(Canvas cv)
        {
            var palco = (RectTransform)cv.transform.Find("Palco");
            var escuro = ITMUI.Img(cv.transform, "Escuro", null, new Color(0.03f, 0.04f, 0.15f, 0.85f));
            ITMUI.Encher(escuro.rectTransform); escuro.raycastTarget = true; escuro.rectTransform.SetAsFirstSibling();
            var p = ITMUI.Img(palco, "Painel", "Sprites/painel", ITMUI.Azul);
            ITMUI.PosC(p.rectTransform, 960, 520, 1500, 860);
            var mold = ITMUI.Img(p.transform, "Moldura", "Sprites/moldura", ITMUI.Laranja);
            ITMUI.Encher(mold.rectTransform);
            tTitulo = ITMUI.Txt(p.transform, "Titulo", "", 64, ITMUI.Laranja, TextAnchor.MiddleCenter);
            ITMUI.Local(tTitulo.rectTransform, 0, 345, 1400, 90);
            ITMUI.UmaLinha(tTitulo, 64, 28);
            ITMUI.Sombra(tTitulo, ITMUI.AzulEscuro, 4);
            teclas = ITMUI.Novo(p.transform, "Teclas");
            ITMUI.Local(teclas, 0, 215, 1400, 110);
            tTexto = ITMUI.Txt(p.transform, "Texto", "", 36, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(tTexto.rectTransform, 0, -40, 1360, 380);
            tTexto.lineSpacing = 1.12f;
            tPag = ITMUI.Txt(p.transform, "Pagina", "", 28, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.Local(tPag.rectTransform, 0, -300, 300, 40);
            anterior = Botao(p.transform, "‹ ANTERIOR", -480, () => Ir(-1), ITMUI.Azul, Color.white);
            seguinte = Botao(p.transform, "SEGUINTE ›", 480, () => Ir(1), ITMUI.Laranja, ITMUI.AzulEscuro);
            Botao(p.transform, "FECHAR", 0, Fechar, ITMUI.AzulEscuro, Color.white);
            Mostrar();
        }

        Button Botao(Transform pai, string texto, float x, System.Action a, Color cor, Color corT)
        {
            var b = ITMUI.Botao(pai, texto, "Sprites/hexagono", cor, texto, 32, corT, a);
            ITMUI.Local((RectTransform)b.transform, x, -360, 340, 76);
            b.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 76f;
            return b;
        }

        void Ir(int d)
        {
            int novo = pag + d;
            if (novo >= Paginas.Length) { Fechar(); return; }
            pag = Mathf.Clamp(novo, 0, Paginas.Length - 1);
            ITMSons.Passar();
            Mostrar();
        }

        void Mostrar()
        {
            var pg = Paginas[pag];
            tTitulo.text = pg.titulo;
            ITMUI.Caber(tTexto, pg.texto, 36, 18);
            tPag.text = (pag + 1) + " / " + Paginas.Length;
            for (int i = teclas.childCount - 1; i >= 0; i--) Destroy(teclas.GetChild(i).gameObject);
            float total = 0f;
            foreach (var k in pg.teclas) total += Largura(k) + 18f;
            float x = -total * 0.5f;
            foreach (var k in pg.teclas)
            {
                float w = Largura(k);
                var c = ITMUI.Img(teclas, "Tecla", "Sprites/pilula", Color.white);
                ITMUI.Local(c.rectTransform, x + w * 0.5f, 0, w, 96);
                c.pixelsPerUnitMultiplier = 128f / 96f;
                ITMUI.Sombra(c, ITMUI.AzulEscuro, 6);
                var t = ITMUI.Txt(c.transform, "T", k, k.Length > 1 ? 34 : 52, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
                ITMUI.Encher(t.rectTransform);
                x += w + 18f;
            }
            anterior.interactable = pag > 0;
            ITMUI.TextoDe(seguinte).text = pag == Paginas.Length - 1 ? "JOGAR!" : "SEGUINTE ›";
        }

        static float Largura(string k) { return k.Length > 1 ? 70f + k.Length * 26f : 96f; }

        void Update()
        {
            if (Input.GetKeyDown(KeyCode.Escape)) { Fechar(); return; }
            if (Input.GetKeyDown(KeyCode.RightArrow) || Input.GetKeyDown(KeyCode.D) || Input.GetKeyDown(KeyCode.Return)) Ir(1);
            if (Input.GetKeyDown(KeyCode.LeftArrow) || Input.GetKeyDown(KeyCode.A)) Ir(-1);
        }

        public void Fechar()
        {
            if (aoFechar != null) aoFechar();
            Destroy(gameObject);
        }
    }

    // v0.9o CRÉDITOS no estilo dos créditos de um jogo a sério: fundo azul-noite com o xadrez a deslizar, rolo centrado
    // com secções (cargo em pequeno e maiúsculas, nomes em grande), separadores e o logótipo no fim. Cartas das
    // personagens a passar em baixo. ESPAÇO / seta para baixo acelera, ESC volta.
    public class ITMCreditos : MonoBehaviour
    {
        public System.Action aoFechar;
        RectTransform rolo, fita;
        float y0, alturaRolo, yTopo;

        public static ITMCreditos Abrir()
        {
            Canvas cv;
            ITMUI.NovoCanvas("UI Creditos", 40, out cv);
            var c = cv.gameObject.AddComponent<ITMCreditos>();
            c.Montar(cv);
            return c;
        }

        // secções: { título da secção, cargo, nome, cargo, nome, ... }
        static readonly string[][] Seccoes =
        {
            new[] { "UMA PRODUÇÃO", "", "Turma de Informática e Tecnologias Multimédia", "", "Colégio de Gaia" },
            new[] { "DIREÇÃO DO JOGO", "Direção criativa · design de personagens e mapas · documento de design", "Augusto" },
            new[] { "DESENVOLVIMENTO", "Mecânicas de condução · equilíbrio e jogabilidade", "João",
                    "Programação · controlo de versões", "Paulo", "Programação · testes", "Mourão" },
            new[] { "TESTES DE JOGO", "", "Augusto · João · Paulo · Mourão", "", "e os colegas da turma que testaram cada versão" },
            new[] { "ARTE E MUNDO", "Personagens, karts, mapas e interface", "Equipa ITM KART" },
            new[] { "TECNOLOGIA", "Motor de jogo", "Unity 6 · Universal Render Pipeline 17", "Projeto base", "Unity Karting Microgame (Unity Technologies)",
                    "Modelos 3D dos karts", "Blender", "Tipo de letra", "Lilita One (SIL Open Font License)" },
            new[] { "MODELOS 3D DO SKETCHFAB", "Licença CC BY 4.0", "lexferreira89 · Lucas Soler · Aditya Graphical · Opus Poly", "", "pnhtuan · CeDRI · geoScotia · Arthur.Zim · Juan Milanese",
                    "", "ILUSHANDRO · wildcake · amaniza2010 · light_ua · yanix", "", "futaba@blender · LittleWhiteElk", "", "Jagobo · iGauravRajput · Cesar_24",
                    "Licença CC BY-NC 4.0 (sem fins comerciais)", "AtheneaAtlas · Fanny Ngo · Heinrich" },
            new[] { "ASSISTÊNCIA", "Apoio na programação, ferramentas e modelos", "Claude (Anthropic)" },
        };

        void Montar(Canvas cv)
        {
            var palco = (RectTransform)cv.transform.Find("Palco");
            var fundo = ITMEstiloUI.Fundo(cv.transform, ITMUI.Laranja);
            fundo.GetComponent<Image>().raycastTarget = true;
            var escuro = ITMUI.Img(fundo, "Vinheta", null, new Color(0.02f, 0.03f, 0.12f, 0.55f));
            ITMUI.Encher(escuro.rectTransform);

            var janela = ITMUI.Novo(palco, "Janela");
            ITMUI.Pos(janela, 260, 0, 1660, 880);
            janela.gameObject.AddComponent<RectMask2D>();
            rolo = ITMUI.Novo(janela, "Rolo");
            rolo.anchorMin = rolo.anchorMax = new Vector2(0.5f, 1f); rolo.pivot = new Vector2(0.5f, 1f);
            rolo.sizeDelta = new Vector2(1300, 100);

            float y = 0f;
            System.Func<string, int, Color, float, Text> Linha = (txt, tam, cor, alt) =>
            {
                var t = ITMUI.Txt(rolo, "L", txt, tam, cor, TextAnchor.MiddleCenter);
                var r = t.rectTransform; r.anchorMin = r.anchorMax = new Vector2(0.5f, 1f); r.pivot = new Vector2(0.5f, 1f);
                r.sizeDelta = new Vector2(1300, alt); r.anchoredPosition = new Vector2(0, -y);
                y += alt;
                return t;
            };
            // logótipo no início
            var logo = ITMUI.Img(rolo, "Logo", "logo_itm_kart", Color.white);
            if (logo.sprite != null)
            {
                logo.preserveAspect = true; var lr = logo.rectTransform;
                lr.anchorMin = lr.anchorMax = new Vector2(0.5f, 1f); lr.pivot = new Vector2(0.5f, 1f);
                lr.sizeDelta = new Vector2(620, 320); lr.anchoredPosition = new Vector2(0, -y); y += 340f;
            }
            else { var tl = Linha("ITM KART", 110, ITMUI.Amarelo, 150); ITMUI.Contorno(tl, ITMUI.AzulEscuro, 6f); }
            var sub = Linha("UM JOGO DE KARTS DO CURSO DE ITM", 30, new Color(1, 1, 1, 0.75f), 60);
            y += 120f;

            foreach (var sec in Seccoes)
            {
                var tsec = Linha(sec[0], 46, ITMUI.Laranja, 70);
                ITMUI.Contorno(tsec, ITMUI.AzulEscuro, 3f);
                var barra = ITMUI.Img(rolo, "Barra", null, ITMUI.Laranja);
                var br = barra.rectTransform; br.anchorMin = br.anchorMax = new Vector2(0.5f, 1f); br.pivot = new Vector2(0.5f, 1f);
                br.sizeDelta = new Vector2(120, 5); br.anchoredPosition = new Vector2(0, -y - 4f); y += 40f;
                for (int i = 1; i + 1 < sec.Length; i += 2)
                {
                    if (sec[i].Length > 0) Linha(sec[i].ToUpperInvariant(), 22, new Color(0.75f, 0.8f, 0.95f, 0.85f), 36);
                    var tn = Linha(sec[i + 1], 44, Color.white, 64);
                    ITMUI.Sombra(tn, ITMUI.AzulEscuro, 3);
                    y += 22f;
                }
                y += 90f;
            }

            // elenco: os pilotos em 3 colunas
            var tel = Linha("O ELENCO", 46, ITMUI.Laranja, 70); ITMUI.Contorno(tel, ITMUI.AzulEscuro, 3f);
            y += 30f;
            var l = ITMPersonagens.ITMElenco.Nomes;
            for (int i = 0; i < l.Length; i += 3)
            {
                for (int c = 0; c < 3 && i + c < l.Length; c++)
                {
                    var t = ITMUI.Txt(rolo, "Piloto", l[i + c], 32, Color.white, TextAnchor.MiddleCenter);
                    var r = t.rectTransform; r.anchorMin = r.anchorMax = new Vector2(0.5f, 1f); r.pivot = new Vector2(0.5f, 1f);
                    r.sizeDelta = new Vector2(420, 48); r.anchoredPosition = new Vector2((c - 1) * 430f, -y);
                }
                y += 50f;
            }
            y += 70f;
            Linha("Personagens inspiradas nos alunos, professores e amigos do ITM.", 26, new Color(1, 1, 1, 0.7f), 44);
            y += 220f;
            var fim = Linha("OBRIGADO POR JOGARES!", 64, ITMUI.Amarelo, 100); ITMUI.Contorno(fim, ITMUI.AzulEscuro, 5f);
            Linha("© " + System.DateTime.Now.Year + " ITM KART · Colégio de Gaia", 24, new Color(1, 1, 1, 0.6f), 40);

            alturaRolo = y;
            rolo.sizeDelta = new Vector2(1300, alturaRolo);
            y0 = -880f;
            yTopo = alturaRolo + 40f;
            rolo.anchoredPosition = new Vector2(0, y0);

            // fita de baixo: cartas das personagens a passar, sobre uma faixa escura
            var faixa = ITMUI.Img(cv.transform, "FaixaCartas", null, new Color(0.03f, 0.04f, 0.15f, 0.85f));
            var fr = faixa.rectTransform; fr.anchorMin = new Vector2(0, 0); fr.anchorMax = new Vector2(1, 0); fr.pivot = new Vector2(0.5f, 0);
            fr.sizeDelta = new Vector2(0, 175); fr.anchoredPosition = new Vector2(0, 95);
            fita = ITMUI.Novo(palco, "Cartas");
            fita.anchorMin = fita.anchorMax = new Vector2(0, 0); fita.pivot = new Vector2(0, 0);
            fita.anchoredPosition = new Vector2(0, 110);
            var ordem = ITMClasses.Ordem; int n = ordem.Length;   // V2.1m: sem o Indian Pride (saiu do jogo)
            for (int k = 0; k < n * 2; k++)
            {
                int id = ordem[k % n];
                var im = ITMUI.Img(fita, "Carta", ITMVariantes.Carta(id, 0), Color.white);
                var r = im.rectTransform;
                r.anchorMin = r.anchorMax = new Vector2(0, 0); r.pivot = new Vector2(0, 0);
                r.sizeDelta = new Vector2(120, 146);
                r.anchoredPosition = new Vector2(k * 132f, 0);
            }

            var dica = ITMUI.Txt(palco, "Dica", "ESPAÇO acelera · ESC volta", 22, new Color(1, 1, 1, 0.55f), TextAnchor.MiddleRight);
            ITMUI.PosC(dica.rectTransform, 1700, 1010, 400, 40);
            var b = ITMUI.Botao(palco, "Voltar", "Sprites/hexagono", ITMUI.Laranja, "VOLTAR", 36, ITMUI.AzulEscuro, Fechar);
            ITMUI.PosC((RectTransform)b.transform, 960, 1010, 300, 76);
            b.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 76f;
        }

        void Update()
        {
            float y = rolo.anchoredPosition.y + Time.unscaledDeltaTime * (Input.GetKey(KeyCode.Space) || Input.GetKey(KeyCode.DownArrow) ? 300f : 60f);
            if (y > yTopo) { y = y0; ITMConquistas.Dar(ITMConquistas.Creditos); }   // v0.9o: viu os créditos todos (conquista secreta)
            rolo.anchoredPosition = new Vector2(0, y);
            var f = fita.anchoredPosition;
            f.x -= Time.unscaledDeltaTime * 50f;
            if (f.x < -ITMClasses.Ordem.Length * 132f) f.x += ITMClasses.Ordem.Length * 132f;
            fita.anchoredPosition = f;
            if (Input.GetKeyDown(KeyCode.Escape)) Fechar();
        }

        public void Fechar()
        {
            if (aoFechar != null) aoFechar();
            Destroy(gameObject);
        }
    }
}
