using UnityEngine;
using UnityEngine.SceneManagement;

namespace ITMJogo
{
    // BANDA SONORA (v0.8): um GESTOR que existe desde o arranque do jogo (não depende de eventos de carregamento) e a
    // cada frame vê em que cena está:
    //   - menus: o objeto MusicaMenu toca o "Go! Theme";
    //   - corridas: cala a música que vem na cena e toca ele próprio "Race Intro" nos semáforos e, quando a corrida
    //     começa, a música do mapa (Resources/ITM_Musica); no fim, "Win Race" ou "Lose Race".
    // A música original do Karting foi apagada do projeto (v0.8).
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
                case "ITM_TesteToon": return "songbird";
                case "ITM_Descida": return "songbird";
                case "ITM_PortoAB": return "hot_streak";
                case "ITM_RioAB": return "samba_quadra";
                case "ITM_MonacoAB": return "races_high";
                case "ITM_CanyonAB": return "rocky_roads";
            }
            return null;
        }

        public static AudioClip Clip(string nome)
        {
            return string.IsNullOrEmpty(nome) ? null : Resources.Load<AudioClip>(Pasta + nome);
        }

        static ITMMusica gestor;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Iniciar()
        {
            if (gestor != null) return;
            var go = new GameObject("ITM_Musica");
            DontDestroyOnLoad(go);
            gestor = go.AddComponent<ITMMusica>();
            gestor.fonte = go.AddComponent<AudioSource>();
            gestor.fonte.playOnAwake = false;
            gestor.fonte.spatialBlend = 0f;
            gestor.fonte.volume = 0.4f;
        }

        AudioSource fonte;
        int cenaAtual = -1;
        AudioClip musica;
        bool corrida, comecou, acabou;
        float volume = 0.4f;

        void Update()
        {
            var s = SceneManager.GetActiveScene();
            if (s.handle != cenaAtual)            // cena nova OU a mesma recarregada (recomeçar)
            {
                cenaAtual = s.handle;
                StopAllCoroutines();
                fonte.Stop();
                string nome = DoMapa(s.name);
                corrida = nome != null;
                comecou = acabou = false;
                musica = corrida ? Clip(nome) : null;
                if (corrida && musica != null)
                {
                    musica.LoadAudioData();
                    var intro = Clip("race_intro");
                    StartCoroutine(intro != null ? Tocar(intro, false, volume) : Tocar(musica, true, volume));
                }
            }
            if (corrida && musica != null)
            {
                CalarCena(s);
                var p = ITMPista.Atual;
                if (!comecou && !acabou && p != null && p.Comecou)
                {
                    comecou = true;
                    StopAllCoroutines();
                    StartCoroutine(Tocar(musica, true, volume));
                }
            }
            else
            {
                // menus: o MusicaMenu toca o tema do ITM Kart
                var mm = Object.FindObjectOfType<ITMMusicaMenu>();
                if (mm != null && !mm.ASair)
                {
                    var a = mm.GetComponent<AudioSource>();
                    var c = Clip(Menu);
                    if (a != null && c != null && a.clip != c) { c.LoadAudioData(); a.clip = c; a.loop = true; a.Play(); }
                }
            }
        }

        // cala qualquer outra música que venha na cena (e a do menu que ainda estivesse a desaparecer)
        void CalarCena(Scene s)
        {
            if (Time.frameCount % 15 != 0 && comecou) return;
            foreach (var a in Object.FindObjectsOfType<AudioSource>())
            {
                if (a == fonte || !a.isPlaying) continue;
                bool musicaCena = a.gameObject.name.Contains("Music") || a.GetComponent<ITMMusicaMenu>() != null;
                if (!musicaCena) continue;
                if (fonte.outputAudioMixerGroup == null && a.outputAudioMixerGroup != null) fonte.outputAudioMixerGroup = a.outputAudioMixerGroup;
                a.Stop();
                if (a.GetComponent<ITMMusicaMenu>() != null) Destroy(a.gameObject);
            }
        }

        // toca quando o ficheiro já estiver carregado (os mp3 carregam em segundo plano; Play antes disso ficava mudo)
        System.Collections.IEnumerator Tocar(AudioClip c, bool loop, float vol)
        {
            if (c.loadState != AudioDataLoadState.Loaded) c.LoadAudioData();
            float limite = Time.realtimeSinceStartup + 5f;
            while (c.loadState == AudioDataLoadState.Loading && Time.realtimeSinceStartup < limite) yield return null;
            fonte.Stop(); fonte.clip = c; fonte.loop = loop; fonte.volume = vol; fonte.Play();
        }

        // fim da corrida: jingle de vitória (pódio) ou de derrota, e depois a música do mapa mais baixinha
        public static void Fim(bool ganhou)
        {
            if (gestor == null || gestor.acabou || !gestor.corrida) return;
            gestor.acabou = true;
            gestor.StopAllCoroutines();
            gestor.StartCoroutine(gestor.Jingle(ganhou));
        }

        System.Collections.IEnumerator Jingle(bool ganhou)
        {
            var j = Clip(ganhou ? "win_race" : "lose_race");
            if (j != null)
            {
                yield return Tocar(j, false, volume);
                yield return new WaitForSecondsRealtime(j.length + 0.3f);
            }
            if (musica != null) yield return Tocar(musica, true, volume * 0.6f);
        }
    }
}
