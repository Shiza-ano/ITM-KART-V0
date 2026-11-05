using UnityEngine;
using UnityEngine.SceneManagement;

namespace ITMJogo
{
    // Música dos menus: continua a tocar entre o menu, a escolha de piloto e o carregamento,
    // e pára quando a corrida começa.
    [RequireComponent(typeof(AudioSource))]
    public class ITMMusicaMenu : MonoBehaviour
    {
        static ITMMusicaMenu instancia;
        static readonly string[] CenasDeMenu = { ITMMenuPrincipal.Cena, ITMSelecaoPersonagem.Cena, ITMCarregamento.Cena };

        AudioSource fonte;
        bool aSair;
        public bool ASair { get { return aSair; } }

        void Awake()
        {
            if (instancia != null && instancia != this) { Destroy(gameObject); return; }
            instancia = this;
            transform.SetParent(null);
            DontDestroyOnLoad(gameObject);
            fonte = GetComponent<AudioSource>();
            SceneManager.sceneLoaded += AoCarregar;
        }

        void OnDestroy()
        {
            if (instancia == this) { instancia = null; SceneManager.sceneLoaded -= AoCarregar; }
        }

        void AoCarregar(Scene s, LoadSceneMode m)
        {
            if (System.Array.IndexOf(CenasDeMenu, s.name) < 0) aSair = true;
        }

        void Update()
        {
            if (!aSair) return;
            fonte.volume -= Time.unscaledDeltaTime * 1.5f;
            if (fonte.volume <= 0.01f) Destroy(gameObject);
        }
    }
}
