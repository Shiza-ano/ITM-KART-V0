using ITMPersonagens;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace ITMJogo
{
    // Menu de pausa das corridas (ESC ou P): Continuar, Recomeçar e Voltar ao menu.
    // Substitui o menu de pausa antigo do Karting (que não tinha forma de sair da corrida).
    public class ITMPausa : MonoBehaviour
    {
        public ITMPista pista;
        GameObject raiz;
        Button continuar;
        float volumeAntes = 1f;

        public static bool Pausado { get; private set; }

        void Start()
        {
            // desliga o menu de pausa antigo para não abrirem os dois
            foreach (var m in FindObjectsByType<InGameMenuManager>(FindObjectsSortMode.InstanceID))
            {
                if (m.menuRoot != null) m.menuRoot.SetActive(false);
                m.enabled = false;
            }
            Pausado = false;
        }

        void OnDestroy()
        {
            if (Pausado) { Time.timeScale = 1f; AudioListener.volume = volumeAntes; }
            Pausado = false;
        }

        string Lugar()
        {
            return pista != null && ITMModo.Atual == ITMModo.Modo.Corrida ? pista.PosicaoJogador() + ".º LUGAR" : "";
        }

        bool CorridaAcabou()
        {
            return pista != null && pista.JogadorTerminou;
        }

        void Update()
        {
            Desenhar();
            bool tecla = !ITMComandosUI.Bloqueia && (Input.GetKeyDown(KeyCode.Escape) || Input.GetKeyDown(KeyCode.P) || Input.GetKeyDown(KeyCode.JoystickButton7));
            if (!tecla) return;
            if (Pausado) Retomar();
            else if (!CorridaAcabou()) Pausar();
        }

        void Pausar()
        {
            if (raiz == null) Montar();
            raiz.SetActive(true);
            tMoedas.text = ITMLoja.Moedas.ToString("#,0").Replace(",", " "); tLugar.text = Lugar();
            Pausado = true;
            // V2.2 ONLINE: o jogo não pára (os amigos continuam a correr); o menu fica por cima
            if (!ITMOnline.EmCorrida) Time.timeScale = 0f;
            volumeAntes = AudioListener.volume;
            AudioListener.volume = volumeAntes * 0.4f;
            Cursor.lockState = CursorLockMode.None;
            Cursor.visible = true;
            if (EventSystem.current != null) EventSystem.current.SetSelectedGameObject(continuar.gameObject);
        }

        void Retomar()
        {
            if (raiz != null) raiz.SetActive(false);
            Pausado = false;
            Time.timeScale = 1f;
            AudioListener.volume = volumeAntes;
        }

        void Sair(System.Action acao)
        {
            Retomar();
            acao();
        }

        // 22/12 PAUSA ESTILO LEGO STAR WARS: elenco em azul dos dois lados, anel ao centro com o mapa e o lugar, moedas em cima e
        // a barra de ícones em baixo (o nome do ícone escolhido aparece por baixo).
        // bioma da pista (na história); "livre" no jogo livre, no online e nos outros modos
        static readonly string[] Grupos = { "porto", "brasil", "gelo", "destruicao", "cidade", "espaco", "espectro" };
        static string GrupoDaPausa()
        {
            if (!ITMHistoria.Ativo || ITMOnline.EmCorrida) return "livre"; string cena = SceneManager.GetActiveScene().name;
            for (int b = 0; b < ITMHistoria.Plano.Length && b < Grupos.Length; b++) foreach (var p in ITMHistoria.Plano[b].pistas) if (p.cena == cena) return Grupos[b];
            return "livre";
        }
        Text legenda, tLugar, tMoedas; Button[] botoes; Image[] icones; string[] nomes; RectTransform anel;
        void Montar()
        {
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Pausa", 60, out cv);
            raiz = cv.gameObject;
            var escuro = ITMUI.Img(cv.transform, "Escurecer", null, new Color(0.01f, 0.035f, 0.13f, 0.9f));
            ITMUI.Encher(escuro.rectTransform);
            escuro.rectTransform.SetAsFirstSibling();
            // 23/12: Team Dino à esquerda e Team Magma à direita, 5 contra 5 com a malta do bioma onde estás; no jogo livre está o elenco todo, cada um do seu lado
            string grupo = GrupoDaPausa(); bool todos = grupo == "livre";
            var ge = ITMUI.Img(palco, "TeamDino", "Fundos/pausa_" + grupo + "_d", Color.white); if (ge.sprite == null) ge.sprite = ITMUI.Spr("Fundos/pausa_livre_d"); ge.preserveAspect = true; ge.raycastTarget = false; ITMUI.PosC(ge.rectTransform, todos ? 330 : 310, todos ? 468 : 480, todos ? 1080 : 880, todos ? 890 : 880);
            var gd = ITMUI.Img(palco, "TeamMagma", "Fundos/pausa_" + grupo + "_m", Color.white); if (gd.sprite == null) gd.sprite = ITMUI.Spr("Fundos/pausa_livre_m"); gd.preserveAspect = true; gd.raycastTarget = false; ITMUI.PosC(gd.rectTransform, todos ? 1590 : 1610, todos ? 468 : 480, todos ? 1080 : 880, todos ? 890 : 880);
            for (int k = 0; k < 2; k++) { var te = ITMUI.Txt(palco, "Equipa" + k, k == 0 ? "TEAM DINO" : "TEAM MAGMA", 40, k == 0 ? new Color(0.42f, 0.74f, 1f) : new Color(1f, 0.52f, 0.26f), TextAnchor.MiddleCenter); te.font = ITMUI.FonteTitulo; ITMUI.PosC(te.rectTransform, k == 0 ? 640 : 1280, 160, 340, 60); ITMUI.UmaLinha(te, 40, 20); ITMUI.Contorno(te, ITMUI.AzulEscuro, 4f); }
            int eu = Mathf.Clamp(PlayerPrefs.GetInt("ITM_Piloto", 0), 0, ITMElenco.Total - 1);
            var fx = ITMUI.Img(palco, "Eu", "Sprites/pilula", new Color(0.05f, 0.14f, 0.36f, 0.95f)); ITMUI.PosC(fx.rectTransform, 270, 62, 420, 70); ITMUI.Contorno(fx, CorIcone, 3f);
            var ca = ITMUI.Img(fx.transform, "Cara", "Cabecas/Normal/" + eu.ToString("00") + "_" + ITMElenco.Ficheiros[eu], Color.white); ca.preserveAspect = true; ITMUI.Local(ca.rectTransform, -168, 4, 92, 92);
            var tn = ITMUI.Txt(fx.transform, "Nome", ITMElenco.Nomes[eu], 32, Color.white, TextAnchor.MiddleLeft); ITMUI.Local(tn.rectTransform, 45, 0, 290, 60); ITMUI.UmaLinha(tn, 32, 16);

            var an = ITMUI.Img(palco, "Anel", "Fundos/anel_pausa", Color.white); anel = ITMUI.PosC(an.rectTransform, 960, 470, 660, 660); an.raycastTarget = false;
            var titulo = ITMUI.Txt(palco, "Titulo", ITMOnline.EmCorrida ? "O JOGO CONTINUA" : "PAUSA", 62, CorIcone, TextAnchor.MiddleCenter);
            ITMUI.PosC(titulo.rectTransform, 960, 330, 460, 90); ITMUI.UmaLinha(titulo, 62, 24); ITMUI.Contorno(titulo, ITMUI.AzulEscuro, 4f);
            string cena = SceneManager.GetActiveScene().name; int m = ITMMapas.Indice(cena);
            for (int k = 0; k < 2; k++) { var li = ITMUI.Img(palco, "Linha" + k, null, new Color(1f, 1f, 1f, 0.85f)); ITMUI.PosC(li.rectTransform, 960, 400 + k * 140, 430, 3); }
            var tm = ITMUI.Txt(palco, "Mapa", m >= 0 ? ITMMapas.Lista[m].nome.ToUpperInvariant() : "ITM KART", 58, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(tm.rectTransform, 960, 470, 420, 120); ITMUI.UmaLinha(tm, 58, 22); ITMUI.Contorno(tm, ITMUI.AzulEscuro, 3f);
            tLugar = ITMUI.Txt(palco, "Lugar", "", 38, ITMUI.Laranja, TextAnchor.MiddleCenter); ITMUI.PosC(tLugar.rectTransform, 960, 595, 440, 60); ITMUI.Contorno(tLugar, ITMUI.AzulEscuro, 3f);
            var cx = ITMUI.Img(palco, "Moedas", "Sprites/pilula", new Color(0.05f, 0.14f, 0.36f, 0.95f)); ITMUI.PosC(cx.rectTransform, 960, 62, 380, 70); ITMUI.Contorno(cx, CorIcone, 3f);
            var im = ITMUI.Img(cx.transform, "Moeda", "Sprites/moeda", Color.white); im.preserveAspect = true; ITMUI.Local(im.rectTransform, -145, 0, 50, 50);
            tMoedas = ITMUI.Txt(cx.transform, "T", "", 40, Color.white, TextAnchor.MiddleCenter); ITMUI.Local(tMoedas.rectTransform, 15, 0, 260, 60);

            var barra = ITMUI.Img(palco, "Barra", "Fundos/barra_menu", Color.white); barra.raycastTarget = false; ITMUI.PosC(barra.rectTransform, 960, 932, 2700, 300);
            var l = new System.Collections.Generic.List<System.Action>(); var n = new System.Collections.Generic.List<string>(); var ic = new System.Collections.Generic.List<string>();
            System.Action<string, string, System.Action> A = (nome, icone, acao) => { n.Add(nome); ic.Add(icone); l.Add(acao); };
            A("CONTINUAR", "continuar", Retomar);
            if (!ITMOnline.EmCorrida) A("RECOMEÇAR", "recomecar", () => Sair(() => ITMCarregamento.Ir(cena)));
            A("COMO JOGAR", "controlos", () => ITMComoJogar.Abrir(90));
            A("OPÇÕES", "opcoes", () => AbrirOpcoes(palco));
            if (ITMOnline.EmCorrida) A("SAIR DA SALA", "sair", () => Sair(() => ITMOnline.Sair()));
            else
            {
                if (!ITMMultijogador.Ativo) A("GALPÃO", "galpao", () => Sair(() => { ITMModo.Terminar(); ITMGalpao.Comecar(); }));
                A("VOLTAR AO MENU", "sair", () => Sair(() => SceneManager.LoadScene(ITMMenuPrincipal.Cena)));
            }
            nomes = n.ToArray(); botoes = new Button[nomes.Length]; icones = new Image[nomes.Length];
            for (int i = 0; i < nomes.Length; i++)
            {
                var b = ITMUI.Botao(palco, nomes[i], "Sprites/circulo", new Color(1f, 1f, 1f, 0f), null, 0, Color.white, l[i]); b.transition = Selectable.Transition.None;
                ITMUI.PosC((RectTransform)b.transform, 960f + (i - (nomes.Length - 1) * 0.5f) * 130f, 890, 110, 100);
                icones[i] = ITMUI.Img(b.transform, "Icone", "Sprites/icone_" + ic[i], CorIcone); icones[i].preserveAspect = true; icones[i].raycastTarget = false; ITMUI.Local(icones[i].rectTransform, 0, 0, 68, 68);
                b.gameObject.AddComponent<ITMEscolheRato>(); botoes[i] = b;
            }
            for (int i = 0; i < botoes.Length; i++)
            {
                var nav = botoes[i].navigation; nav.mode = Navigation.Mode.Explicit; nav.selectOnLeft = botoes[(i + botoes.Length - 1) % botoes.Length]; nav.selectOnRight = botoes[(i + 1) % botoes.Length]; botoes[i].navigation = nav;
            }
            continuar = botoes[0];
            legenda = ITMUI.Txt(palco, "Legenda", "", 44, Color.white, TextAnchor.MiddleCenter); ITMUI.PosC(legenda.rectTransform, 960, 988, 900, 60); ITMUI.Contorno(legenda, ITMUI.AzulEscuro, 3f);
            var dica = ITMUI.Txt(palco, "Dica", "ESC  continuar", 26, ITMUI.AzulCeu, TextAnchor.MiddleLeft); ITMUI.PosC(dica.rectTransform, 200, 1030, 320, 40);
            var dica2 = ITMUI.Txt(palco, "Dica2", "ENTER  escolher", 26, ITMUI.AzulCeu, TextAnchor.MiddleRight); ITMUI.PosC(dica2.rectTransform, 1720, 1030, 320, 40);
        }
        static readonly Color CorIcone = new Color(0.36f, 0.78f, 1f);

        void Desenhar()
        {
            if (raiz == null || !raiz.activeSelf || botoes == null) return;
            var es = EventSystem.current; var sel = es != null ? es.currentSelectedGameObject : null; float dt = Time.unscaledDeltaTime * 12f;
            for (int i = 0; i < botoes.Length; i++)
            {
                bool on = sel == botoes[i].gameObject; icones[i].color = Color.Lerp(icones[i].color, on ? ITMUI.Laranja : CorIcone, dt);
                icones[i].transform.localScale = Vector3.Lerp(icones[i].transform.localScale, Vector3.one * (on ? 1.3f : 1f), dt); if (on) legenda.text = nomes[i];
            }
            anel.localRotation = Quaternion.Euler(0f, 0f, Time.unscaledTime * 4f);
        }

        // V2.1r OPÇÕES NA PAUSA: música, efeitos, vozes e gráficos. Clicar fora do painel também fecha.
        void AbrirOpcoes(RectTransform palco)
        {
            var fundo = ITMUI.Img(palco, "OpcoesFundo", null, new Color(0f, 0f, 0.05f, 0.97f)); ITMUI.Encher(fundo.rectTransform);
            fundo.raycastTarget = true;
            var fb = fundo.gameObject.AddComponent<Button>(); fb.transition = Selectable.Transition.None;
            fb.onClick.AddListener(() => { ITMSons.Clique(); Destroy(fundo.gameObject); });
            var p = ITMUI.Img(fundo.transform, "Painel", "Sprites/painel", new Color(0.071f, 0.078f, 0.165f, 0.97f));
            ITMUI.Local(p.rectTransform, 0, 0, 900, 660); ITMUI.Contorno(p, new Color(1, 1, 1, 0.2f), 4f);
            p.raycastTarget = true; p.gameObject.AddComponent<Button>().transition = Selectable.Transition.None;   // clicar no painel não fecha
            var t = ITMUI.Txt(p.transform, "Titulo", "OPÇÕES", 60, ITMUI.Amarelo, TextAnchor.MiddleCenter); ITMUI.Local(t.rectTransform, 0, 250, 800, 80); ITMUI.Contorno(t, ITMUI.AzulEscuro, 3f);
            Text tMus = null, tEf = null, tVoz = null, tGr = null;
            System.Action atualizar = () =>
            {
                tMus.text = "MÚSICA:  " + Mathf.RoundToInt(ITMAudio.Musica * 100f) + "%";
                tEf.text = "EFEITOS:  " + Mathf.RoundToInt(ITMAudio.Efeitos * 100f) + "%";
                tVoz.text = "VOZES:  " + Mathf.RoundToInt(ITMAudio.Vozes * 100f) + "%";
                tGr.text = "GRÁFICOS:  " + ITMGraficos.Nomes[ITMGraficos.Nivel];
            };
            System.Func<float, System.Action<float>, Text> linha = (y, mudar) =>
            {
                var tx = ITMUI.Txt(p.transform, "Linha", "", 36, Color.white, TextAnchor.MiddleCenter); ITMUI.Local(tx.rectTransform, 0, y, 520, 60);
                var m = ITMUI.Botao(p.transform, "Menos", "Sprites/pilula", ITMUI.Laranja, "-", 44, ITMUI.AzulEscuro, () => { mudar(-0.05f); ITMSons.Clique(); atualizar(); });
                ITMUI.Local((RectTransform)m.transform, -330, y, 84, 54);
                var M = ITMUI.Botao(p.transform, "Mais", "Sprites/pilula", ITMUI.Laranja, "+", 44, ITMUI.AzulEscuro, () => { mudar(0.05f); ITMSons.Clique(); atualizar(); });
                ITMUI.Local((RectTransform)M.transform, 330, y, 84, 54);
                return tx;
            };
            tMus = linha(140, d => ITMAudio.Musica = Mathf.Round((ITMAudio.Musica + d) * 20f) / 20f);
            tEf = linha(60, d => ITMAudio.Efeitos = Mathf.Round((ITMAudio.Efeitos + d) * 20f) / 20f);
            tVoz = linha(-20, d => ITMAudio.Vozes = Mathf.Round((ITMAudio.Vozes + d) * 20f) / 20f);
            var g = ITMUI.Botao(p.transform, "Graficos", "Sprites/painel", new Color(1, 1, 1, 0.08f), null, 0, Color.white, () => { ITMSons.Clique(); ITMGraficos.Nivel = (ITMGraficos.Nivel + 1) % ITMGraficos.Nomes.Length; atualizar(); });
            ITMUI.Local((RectTransform)g.transform, 0, -110, 760, 64);
            tGr = ITMUI.Txt(g.transform, "T", "", 36, Color.white, TextAnchor.MiddleCenter); ITMUI.Encher(tGr.rectTransform);
            Text tAs = null;
            var asb = ITMUI.Botao(p.transform, "Assistida", "Sprites/painel", new Color(1, 1, 1, 0.08f), null, 0, Color.white, () => { ITMSons.Clique(); ITMAssistencia.Ligada = !ITMAssistencia.Ligada; tAs.text = "CONDUÇÃO ASSISTIDA:  " + (ITMAssistencia.Ligada ? "SIM" : "NÃO"); });
            ITMUI.Local((RectTransform)asb.transform, 0, -180, 760, 56);
            tAs = ITMUI.Txt(asb.transform, "T", "CONDUÇÃO ASSISTIDA:  " + (ITMAssistencia.Ligada ? "SIM" : "NÃO"), 32, Color.white, TextAnchor.MiddleCenter); ITMUI.Encher(tAs.rectTransform);
            var f = ITMUI.Botao(p.transform, "Fechar", "Sprites/hexagono", ITMUI.Laranja, "FECHAR", 40, ITMUI.AzulEscuro, () => { ITMSons.Clique(); Destroy(fundo.gameObject); });
            ITMUI.Local((RectTransform)f.transform, 160, -262, 300, 70);
            var bcom = ITMUI.Botao(p.transform, "Comandos", "Sprites/hexagono", ITMUI.AzulTurbo, "COMANDOS", 34, Color.white, () => { ITMSons.Clique(); ITMComandosUI.Abrir(); });   // REMAKE
            ITMUI.Local((RectTransform)bcom.transform, -160, -262, 300, 70);
            atualizar();
        }

    }

    // o rato por cima escolhe o botão (o teclado e o rato mostram sempre o mesmo ícone aceso)
    public class ITMEscolheRato : MonoBehaviour, IPointerEnterHandler
    {
        public void OnPointerEnter(PointerEventData e) { if (EventSystem.current != null) EventSystem.current.SetSelectedGameObject(gameObject); }
    }
}
