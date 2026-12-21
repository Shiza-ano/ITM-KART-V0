using UnityEngine;
using UnityEngine.SceneManagement;

namespace ITMJogo
{
    // 21/12 (noite): a câmara das corridas vem do Karting SEM a etiqueta "MainCamera", por isso o Camera.main dava sempre
    // null nas pistas e falhava tudo o que precisa dele: chuva e neve (caíam no centro do mapa), colisão da câmara com as
    // paredes, sombras só nos karts perto, nuvens longe da câmara, Espectro a olhar para o jogador, repetição, pódio...
    // Põe a etiqueta mal a cena abre (antes do Start de todos), em todos os mapas, sem ser preciso refazê-los.
    public static class ITMCamaraPrincipal
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Iniciar() { SceneManager.sceneLoaded -= AoAbrir; SceneManager.sceneLoaded += AoAbrir; }

        static void AoAbrir(Scene cena, LoadSceneMode modo)
        {
            if (Camera.main != null) return;
            Camera melhor = null;
            foreach (var g in cena.GetRootGameObjects())
                foreach (var c in g.GetComponentsInChildren<Camera>())
                {
                    if (!c.enabled || c.targetTexture != null) continue;
                    if (c.name == "Main Camera") { c.gameObject.tag = "MainCamera"; return; }
                    if (melhor == null || c.depth > melhor.depth) melhor = c;
                }
            if (melhor != null) melhor.gameObject.tag = "MainCamera";
        }
    }
}
