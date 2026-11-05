using UnityEngine;
using UnityEngine.SceneManagement;

namespace ITMJogo
{
    // v0.7.1 BANDA SONORA: uma música para cada mapa (Resources/ITM_Musica), o tema dos menus, o "Race Intro" durante os
    // semáforos e "Win Race" / "Lose Race" no fim. Antes o jogo inteiro tinha só a música do Karting.
    // Nas cenas de corrida troca o clip do AudioSource "Music" que já lá está (o HUD lê o nome para o aviso da música).
    public class ITMMusica : MonoBehaviour
    {
        public const string Pasta = "ITM_Musica/";
        public const string Menu = "go_theme";

        public static string DoMapa(string cena)
        {
            switch (cena)
            {
                case "ITM_Favela": return "samba_quadra";
                case "ITM_Colgaia": return "hot_streak";
                case "ITM_Porto": return "songbird";
                case "ITM_Pizzaria": return "boss_battle";
                case "ITM_Arena": return "hino_corinthians";
                case "ITM_Monaco": return "races_high";
                case "ITM_Galactico": return "big_stunt";
                case "ITM_Submerso": return "cobalt";
                case "ITM_Natal": return "aerie_peaks";
                case "ITM_Canyon": return "rocky_roads";
                case "ITM_Escritorio": return "go_theme";
                case "ITM_Nuvens": return "breeze_away";
            }
            return null;
        }

        public static AudioClip Clip(string nome)
        {
            return string.IsNullOrEmpty(nome) ? null : Resources.Load<AudioClip>(Pasta + nome);
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Iniciar()
        {
            SceneManager.sceneLoaded -= AoCarregar;
            SceneManager.sceneLoaded += AoCarregar;
            AoCarregar(SceneManager.GetActiveScene(), LoadSceneMode.Single);
        }

        static void AoCarregar(Scene s, LoadSceneMode modo)
        {
            // menus: o objeto MusicaMenu (ITMMusicaMenu) passa a tocar o tema do ITM Kart
            foreach (var mm in Object.FindObjectsOfType<ITMMusicaMenu>())
            {
                var a = mm.GetComponent<AudioSource>();
                var c = Clip(Menu);
                if (a != null && c != null && a.clip != c && !mm.ASair) { a.clip = c; a.loop = true; a.Play(); }
            }
            string nome = DoMapa(s.name);
            if (nome == null) return;
            AudioSource fonte = null;
            foreach (var a in Object.FindObjectsOfType<AudioSource>())
                if (a.gameObject.name.Contains("Music")) { fonte = a; break; }
            if (fonte == null)
            {
                var go = new GameObject("Music (ITM)");
                fonte = go.AddComponent<AudioSource>();
                fonte.volume = 0.4f;
            }
            fonte.spatialBlend = 0f;
            var gestor = fonte.gameObject.GetComponent<ITMMusica>();
            if (gestor == null) gestor = fonte.gameObject.AddComponent<ITMMusica>();
            gestor.Preparar(fonte, nome);
        }

        AudioSource fonte;
        AudioClip musica;
        float volume;
        bool comecou, acabou;

        void Preparar(AudioSource f, string nome)
        {
            fonte = f;
            musica = Clip(nome);
            if (musica == null) return;               // sem o ficheiro: fica a música antiga
            volume = Mathf.Max(0.3f, f.volume);
            var intro = Clip("race_intro");
            fonte.Stop();
            fonte.loop = false;
            fonte.clip = intro != null ? intro : musica;
            fonte.loop = intro == null;
            fonte.Play();
        }

        void Update()
        {
            if (fonte == null || musica == null || acabou) return;
            var p = ITMPista.Atual;
            if (!comecou && p != null && p.Comecou)
            {
                comecou = true;
                fonte.clip = musica; fonte.loop = true; fonte.volume = volume; fonte.Play();
            }
        }

        // fim da corrida: jingle de vitória (pódio) ou de derrota, e depois a música do mapa mais baixinha
        public static void Fim(bool ganhou)
        {
            foreach (var g in Object.FindObjectsOfType<ITMMusica>())
            {
                if (g.fonte == null || g.acabou) continue;
                g.acabou = true;
                g.StartCoroutine(g.Jingle(ganhou));
            }
        }

        System.Collections.IEnumerator Jingle(bool ganhou)
        {
            var j = Clip(ganhou ? "win_race" : "lose_race");
            if (j != null)
            {
                fonte.Stop(); fonte.loop = false; fonte.clip = j; fonte.volume = volume; fonte.Play();
                yield return new WaitForSecondsRealtime(j.length + 0.3f);
            }
            if (musica != null) { fonte.clip = musica; fonte.loop = true; fonte.volume = volume * 0.6f; fonte.Play(); }
        }
    }
}
