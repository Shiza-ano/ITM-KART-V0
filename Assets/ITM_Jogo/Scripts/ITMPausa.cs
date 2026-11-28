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
            bool tecla = Input.GetKeyDown(KeyCode.Escape) || Input.GetKeyDown(KeyCode.P) || Input.GetKeyDown(KeyCode.JoystickButton7);
            if (!tecla) return;
            if (Pausado) Retomar();
            else if (!CorridaAcabou()) Pausar();
        }

        void Pausar()
        {
            if (raiz == null) Montar();
            raiz.SetActive(true);
            Pausado = true;
            Time.timeScale = 0f;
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
            continuar = Botao(palco, "Continuar", "CONTINUAR", 460, Retomar);
            Botao(palco, "Recomecar", "RECOMEÇAR", 590, () => Sair(() => ITMCarregamento.Ir(cena)));
            Botao(palco, "Menu", "VOLTAR AO MENU", 850, () => Sair(() => SceneManager.LoadScene(ITMMenuPrincipal.Cena)));
            Botao(palco, "ComoJogar", "COMO JOGAR", 720, () => ITMComoJogar.Abrir(90));   // V2.1q

            var dica = ITMUI.Txt(palco, "Dica", "ESC / P para continuar", 30, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(dica.rectTransform, 960, 960, 1000, 50);
            ITMUI.Contorno(dica, ITMUI.AzulEscuro, 3);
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
