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

        bool CorridaAcabou()
        {
            return pista != null && pista.JogadorTerminou;
        }

        void Update()
        {
            bool tecla = !ITMComandosUI.Bloqueia && (Input.GetKeyDown(KeyCode.Escape) || Input.GetKeyDown(KeyCode.P) || Input.GetKeyDown(KeyCode.JoystickButton7));
            if (!tecla) return;
            if (Pausado) Retomar();
            else if (!CorridaAcabou()) Pausar();
        }

        void Pausar()
        {
            if (raiz == null) Montar();
            raiz.SetActive(true);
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

        void Montar()
        {
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Pausa", 60, out cv);
            raiz = cv.gameObject;
            var escuro = ITMUI.Img(cv.transform, "Escurecer", null, new Color(0.03f, 0.04f, 0.15f, 0.7f));
            ITMUI.Encher(escuro.rectTransform);
            escuro.rectTransform.SetAsFirstSibling();

            var titulo = ITMUI.Txt(palco, "Titulo", "PAUSA", 110, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(titulo.rectTransform, 960, 260, 1000, 140);
            ITMUI.Contorno(titulo, ITMUI.AzulEscuro, 5);

            string cena = SceneManager.GetActiveScene().name;
            if (ITMOnline.EmCorrida)
            {
                // V2.2 ONLINE: sem recomeçar (a corrida é de todos)
                titulo.text = "MENU  <size=40>(o jogo continua!)</size>";
                continuar = Botao(palco, "Continuar", "CONTINUAR", 430, Retomar);
                Botao(palco, "ComoJogar", "COMO JOGAR", 540, () => ITMComoJogar.Abrir(90));
                Botao(palco, "Opcoes", "OPÇÕES", 650, () => AbrirOpcoes(palco));
                Botao(palco, "SairSala", "SAIR DA SALA", 760, () => Sair(() => ITMOnline.Sair()));
                var dOn = ITMUI.Txt(palco, "Dica", "ESC / P para continuar", 30, Color.white, TextAnchor.MiddleCenter);
                ITMUI.PosC(dOn.rectTransform, 960, 975, 1000, 50);
                ITMUI.Contorno(dOn, ITMUI.AzulEscuro, 3);
                return;
            }
            continuar = Botao(palco, "Continuar", "CONTINUAR", 430, Retomar);
            Botao(palco, "Recomecar", "RECOMEÇAR", 540, () => Sair(() => ITMCarregamento.Ir(cena)));
            Botao(palco, "ComoJogar", "COMO JOGAR", 650, () => ITMComoJogar.Abrir(90));   // V2.1q
            Botao(palco, "Opcoes", "OPÇÕES", 760, () => AbrirOpcoes(palco));              // V2.1r: volumes e gráficos também na pausa
            Botao(palco, "Menu", "VOLTAR AO MENU", 870, () => Sair(() => SceneManager.LoadScene(ITMMenuPrincipal.Cena)));

            var dica = ITMUI.Txt(palco, "Dica", "ESC / P para continuar", 30, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(dica.rectTransform, 960, 975, 1000, 50);
            ITMUI.Contorno(dica, ITMUI.AzulEscuro, 3);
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

        static Button Botao(RectTransform palco, string nome, string texto, float y, System.Action acao)
        {
            var b = ITMUI.Botao(palco, nome, "Sprites/hexagono", ITMUI.Laranja, texto, 44, ITMUI.AzulEscuro, acao);
            ITMUI.PosC((RectTransform)b.transform, 960, y, 520, 100);
            b.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 100f;
            return b;
        }
    }
}
