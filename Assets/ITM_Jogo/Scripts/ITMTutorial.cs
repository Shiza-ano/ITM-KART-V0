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

        static readonly Pagina[] Paginas =
        {
            new Pagina { titulo = "BEM-VINDO AO ITM KART", teclas = new string[0],
                texto = "Corridas de karts com a malta do ITM: 30 pilotos, 36 karts, 24 mapas e 11 taças.\n\nEstas páginas mostram os comandos e como se ganha tudo.\n<size=26>Podes voltar a vê-las quando quiseres no botão TUTORIAL do menu.</size>" },
            new Pagina { titulo = "CONDUZIR", teclas = new[] { "W", "A", "S", "D" },
                texto = "<color=#FFD23F>W</color> acelera · <color=#FFD23F>S</color> trava (e faz marcha-atrás)\n<color=#FFD23F>A</color> e <color=#FFD23F>D</color> viram\n\n<size=28>Também dá com as SETAS.</size>" },
            new Pagina { titulo = "DRIFT E MINI-TURBO", teclas = new[] { "SHIFT" },
                texto = "<color=#FFD23F>Segura o SHIFT enquanto viras</color> para fazer DRIFT (começa logo).\nQuanto mais tempo seguras, mais forte é o turbo quando largas:\n<color=#7FE7FF>CLARO</color>  ›  <color=#FF9F1C>FORTE</color>  ›  <color=#B26BFF>ULTRA</color>\n<size=26>(as faíscas têm a cor do teu kart)</size>" },
            new Pagina { titulo = "SALTOS E TRUQUES", teclas = new[] { "ESPAÇO" },
                texto = "Quando estiveres no ar (numa rampa ou salto),\ncarrega no <color=#FFD23F>ESPAÇO</color> para fazer um TRUQUE.\n<size=28>No chão, o ESPAÇO dá um saltinho.</size>\n\nGanhas um turbo ao aterrar!" },
            new Pagina { titulo = "ITENS", teclas = new[] { "E" },
                texto = "Passa pelas caixas para apanhar um item\ne usa-o com <color=#FFD23F>E</color>.\n\nTurbos, escudos, bolas, óleo e mais.\n<size=28>O escudo protege-te de um ataque.</size>" },
            new Pagina { titulo = "ARRANQUE, VÁCUO E AJUDAS", teclas = new[] { "R", "ESC" },
                texto = "<color=#FFD23F>ARRANQUE PERFEITO</color>: espera que as 5 luzes vermelhas APAGUEM e acelera logo (acelerar com luzes acesas queima a partida).\n<color=#FFD23F>VÁCUO</color>: cola-te atrás de outro kart para ganhar velocidade.\n\n<color=#FFD23F>R</color> volta à pista se ficares preso · <color=#FFD23F>ESC</color> pausa" },
            new Pagina { titulo = "2 JOGADORES", teclas = new string[0],
                texto = "No mesmo PC, com o ecrã dividido (botão MULTIPLAYER).\n\n<color=#FF9F1C>JOGADOR 1</color>: WASD · SHIFT drift · ESPAÇO salto · E · R\n<color=#7FE7FF>JOGADOR 2</color>: SETAS · SHIFT dir. drift · CTRL dir. salto · ENTER · BACKSPACE" },
            new Pagina { titulo = "COMO SE GANHA TUDO", teclas = new string[0],
                texto = "<color=#FFD23F>MOEDAS</color>: compram pilotos, karts, versões prateadas e emotes.\n<color=#FFD23F>MAESTRIA</color>: cada corrida dá XP ao piloto (títulos, emote exclusivo, versão dourada) e depois vem a <color=#FFD23F>FAMA</color>.\n<color=#FFD23F>CONQUISTAS</color>, <color=#FFD23F>DESAFIOS</color> do dia e <color=#FFD23F>TAÇAS</color> com troféus.\n7 pilotos <color=#C9A6FF>ESPECIAIS</color> ganham-se a jogar.\n\n<size=28>E depois de 10 corridas... abre o <color=#FF4A55>MODO PESADELO</color>.</size>" },
        };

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

    // Créditos: a lista a subir devagar e as cartas das personagens a passar em baixo.
    public class ITMCreditos : MonoBehaviour
    {
        public System.Action aoFechar;
        RectTransform rolo, fita;
        float y0, alturaTexto;

        public static ITMCreditos Abrir()
        {
            Canvas cv;
            ITMUI.NovoCanvas("UI Creditos", 40, out cv);
            var c = cv.gameObject.AddComponent<ITMCreditos>();
            c.Montar(cv);
            return c;
        }

        void Montar(Canvas cv)
        {
            var palco = (RectTransform)cv.transform.Find("Palco");
            var escuro = ITMUI.Img(cv.transform, "Escuro", null, new Color(0.02f, 0.03f, 0.12f, 0.95f));
            ITMUI.Encher(escuro.rectTransform); escuro.raycastTarget = true; escuro.rectTransform.SetAsFirstSibling();

            var janela = ITMUI.Novo(palco, "Janela");
            ITMUI.Pos(janela, 360, 40, 1560, 800);
            janela.gameObject.AddComponent<RectMask2D>();
            rolo = ITMUI.Novo(janela, "Rolo");
            rolo.anchorMin = new Vector2(0.5f, 1f); rolo.anchorMax = new Vector2(0.5f, 1f); rolo.pivot = new Vector2(0.5f, 1f);
            rolo.sizeDelta = new Vector2(1200, 2600);
            var t = ITMUI.Txt(rolo, "Texto", Texto(), 38, Color.white, TextAnchor.UpperCenter);
            ITMUI.Encher(t.rectTransform);
            t.lineSpacing = 1.15f;
            alturaTexto = Mathf.Max(1200f, t.preferredHeight);
            rolo.sizeDelta = new Vector2(1200, alturaTexto);
            y0 = -780f;
            rolo.anchoredPosition = new Vector2(0, y0);

            // cartas das personagens a passar
            fita = ITMUI.Novo(palco, "Cartas");
            fita.anchorMin = fita.anchorMax = new Vector2(0, 0); fita.pivot = new Vector2(0, 0);
            fita.anchoredPosition = new Vector2(0, 110);
            int n = ITMPersonagens.ITMElenco.Total;
            for (int k = 0; k < n * 2; k++)
            {
                int id = k % n;
                var im = ITMUI.Img(fita, "Carta", ITMVariantes.Carta(id, 0), Color.white);
                var r = im.rectTransform;
                r.anchorMin = r.anchorMax = new Vector2(0, 0); r.pivot = new Vector2(0, 0);
                r.sizeDelta = new Vector2(120, 146);
                r.anchoredPosition = new Vector2(k * 132f, 0);
            }

            var b = ITMUI.Botao(palco, "Voltar", "Sprites/hexagono", ITMUI.Laranja, "VOLTAR", 36, ITMUI.AzulEscuro, Fechar);
            ITMUI.PosC((RectTransform)b.transform, 960, 1010, 300, 76);
            b.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 76f;
        }

        static string Texto()
        {
            string nomes = "";
            var l = ITMPersonagens.ITMElenco.Nomes;
            for (int i = 0; i < l.Length; i++) nomes += l[i] + (i % 3 == 2 ? "\n" : "  ·  ");
            const string A = "<color=#FF9F1C>", Y = "<color=#FFD23F>", F = "</color>";
            return "<size=90>" + Y + "ITM KART" + F + "</size>\nUm jogo da turma do ITM\n\n\n" +
                   A + "EQUIPA" + F + "\n\n" +
                   Y + "Augusto" + F + "\ndireção do jogo, design das personagens e dos mapas, GDD, testes\n\n" +
                   Y + "João" + F + "\nmecânicas de condução, crítica de gameplay, testes\n\n" +
                   Y + "Paulo" + F + "\nestudo de código, versões do jogo (GitHub), testes\n\n" +
                   Y + "Mourão" + F + "\nestudo de código, testes\n\n\n" +
                   A + "PERSONAGENS" + F + "\n<size=30>inspiradas na malta do ITM (e não só)</size>\n\n<size=30>" + nomes + "</size>\n\n\n" +
                   A + "COM A AJUDA DE" + F + "\n<size=32>Claude (IA da Anthropic): apoio na programação e nos modelos dos karts</size>\n\n" +
                   A + "BASE E RECURSOS" + F + "\n<size=32>Unity Karting Microgame (Unity Technologies)\nLetra Lilita One (SIL Open Font License)</size>\n\n\n" +
                   "<size=56>" + Y + "Obrigado por jogares!" + F + "</size>";
        }

        void Update()
        {
            float y = rolo.anchoredPosition.y + Time.unscaledDeltaTime * (Input.GetKey(KeyCode.Space) || Input.GetKey(KeyCode.DownArrow) ? 260f : 70f);
            if (y > alturaTexto + 40f) y = y0;
            rolo.anchoredPosition = new Vector2(0, y);
            var f = fita.anchoredPosition;
            f.x -= Time.unscaledDeltaTime * 60f;
            if (f.x < -ITMPersonagens.ITMElenco.Total * 132f) f.x += ITMPersonagens.ITMElenco.Total * 132f;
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
