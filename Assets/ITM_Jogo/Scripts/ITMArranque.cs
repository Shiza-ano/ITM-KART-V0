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
            ITMCorrecoesMapa.AoCarregar(cena);
            ITMPesadelo.AoCarregar(cena);
            if (cena.name == "IntroMenu" && Application.CanStreamedLevelBeLoaded(ITMMenuPrincipal.Cena))
                SceneManager.LoadScene(ITMMenuPrincipal.Cena);
        }
    }

    // Correções aos mapas já gerados (para não ser preciso voltar a gerar as cenas).
    static class ITMCorrecoesMapa
    {
        public static void AoCarregar(Scene cena)
        {
            if (cena.name == "ITM_Porto")
            {
                // o chão sólido do tabuleiro de baixo da ponte ia até às pontas, onde a estrada ainda vem a subir:
                // a borda dele fazia um degrau e ninguém passava. Fica só na parte do meio.
                foreach (var raiz in cena.GetRootGameObjects())
                    foreach (var t in raiz.GetComponentsInChildren<Transform>(true))
                    {
                        if (t.name != "ChaoTabuleiroBaixo") continue;
                        var bc = t.GetComponent<BoxCollider>();
                        if (bc != null) { var sz = bc.size; sz.z = Mathf.Min(sz.z, 44f); bc.size = sz; }
                    }
            }
        }
    }
}
