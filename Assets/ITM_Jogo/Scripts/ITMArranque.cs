using UnityEngine;
using UnityEngine.SceneManagement;

namespace ITMJogo
{
    // Coisas que correm logo ao abrir o jogo:
    //  - repõe o volume escolhido nas Opções;
    //  - sempre que o jogo tentar abrir o menu antigo do Karting (IntroMenu),
    //    abre o nosso menu (ITM_Menu) no lugar dele;
    //  - nas corridas, troca o kart do jogador pelo escolhido no menu.
    static class ITMArranque
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Iniciar()
        {
            AudioListener.volume = PlayerPrefs.GetFloat("ITM_Volume", 1f);
            SceneManager.sceneLoaded -= AoCarregar;
            SceneManager.sceneLoaded += AoCarregar;
        }

        static void AoCarregar(Scene cena, LoadSceneMode modo)
        {
            ITMKartsNaCorrida.AoCarregar(cena);
            if (cena.name == "IntroMenu" && Application.CanStreamedLevelBeLoaded(ITMMenuPrincipal.Cena))
                SceneManager.LoadScene(ITMMenuPrincipal.Cena);
        }
    }
}
