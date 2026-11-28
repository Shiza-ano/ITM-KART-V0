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
        public const string Menu = "menu";

        // v0.9v BANDA SONORA NOVA (zip do Augusto): menu, músicas aleatórias por tipo de mapa (3 voltas / A-B / todos),
        // e mapas com música própria (Arena, os do Rio) e as corridas contra os BOSSES. A escolha aleatória fica guardada
        // por cena carregada (o HUD mostra o título da mesma música que está a tocar).
        static readonly string[] Voltas = { "voltas_1", "voltas_2", "todos_1", "todos_2", "todos_3" };
        static readonly string[] AB = { "ab_1", "ab_2", "todos_1", "todos_2", "todos_3" };
        static int escolhaCena = -1; static string escolha;

        static bool EMapa(string cena)
        {
            if (string.IsNullOrEmpty(cena)) return false;
            if (ITMMapas.EAB(cena)) return true;
            foreach (var m in ITMMapas.Lista) if (m.cena == cena) return true;
            return false;
        }

        public static string DoMapa(string cena)
        {
            if (!EMapa(cena)) return null;   // menus e cenas que não são corridas
            var s = SceneManager.GetActiveScene();
            if (s.name == cena && s.handle == escolhaCena) return escolha;
            string r;
            if (ITMTacasAB.EmBoss) r = "boss";
            else if (cena == "ITM_Arena") r = "arena";
            else if (cena == "ITM_Favela" || cena == "ITM_RioAB") r = "rio";
            else if (Clip(Propria(cena)) != null) r = Propria(cena);   // V2: música própria do mapa, se existir
            else { var lista = ITMMapas.EAB(cena) ? AB : Voltas; r = lista[Random.Range(0, lista.Length)]; }
            if (s.name == cena) { escolhaCena = s.handle; escolha = r; }
            return r;
        }

        // V2: nome do ficheiro da música própria de um mapa: ITM_Canyon e ITM_CanyonAB -> "mapa_canyon"
        // (pôr em Resources/ITM_Musica/mapa_<nome>.mp3; lista em Ferramentas/sons/LEIA-ME.md)
        public static string Propria(string cena)
        {
            string n = cena.StartsWith("ITM_") ? cena.Substring(4) : cena;
            if (n.EndsWith("AB")) n = n.Substring(0, n.Length - 2);
            return "mapa_" + n.ToLowerInvariant();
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
            gestor.fonte.volume = 1f;
        }

        AudioSource fonte;
        int cenaAtual = -1;
        AudioClip musica;
        bool corrida, comecou, acabou;
        // V2 (pedido do Augusto e do tester): música a 100 % e SEM baixar quando há falas, power-ups ou drift.
        // A fanfarra dos semáforos fica a 45 % (estava alta e não ligava com nada) e há FADE entre músicas.
        float volume = 1f;
        const float VolIntro = 0.45f;
        float volAlvo = 1f, fade = 1f;

        // já não baixa a música (fica para os scripts que ainda a chamam)
        public static void Abafar(float segundos, float nivel = 0.35f) { }

        void LateUpdate()
        {
            if (fonte != null && fonte.clip != null) fonte.volume = volAlvo * fade * ITMAudio.Musica * (corrida ? 1f : ITMAudio.MenuMusica);   // V2.1q: volume das opções
        }

        void Update()
        {
            var s = SceneManager.GetActiveScene();
            if (s.handle != cenaAtual)            // cena nova OU a mesma recarregada (recomeçar)
            {
                cenaAtual = s.handle;
                StopAllCoroutines(); aTocarMenu = false;
                bool eraMenu = fonte.isPlaying && fonte.clip == Clip(Menu) && EMenu(s.name);
                if (!eraMenu) fonte.Stop();   // entre ecrãs de menu o tema continua sem recomeçar
                string nome = DoMapa(s.name);
                corrida = nome != null;
                comecou = acabou = false;
                musica = corrida ? Clip(nome) : null;
                if (corrida && musica != null)
                {
                    musica.LoadAudioData();
                    var intro = Clip("intro");
                    StartCoroutine(intro != null ? Tocar(intro, false, VolIntro) : Tocar(musica, true, volume));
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
                var mm = Object.FindFirstObjectByType<ITMMusicaMenu>();
                if (mm != null && !mm.ASair)
                {
                    var a = mm.GetComponent<AudioSource>();
                    var c = Clip(Menu);
                    if (a != null && c != null && a.clip != c) { c.LoadAudioData(); a.clip = c; a.loop = true; a.Play(); }
                    if (a != null) a.volume = ITMAudio.Musica * ITMAudio.MenuMusica;   // V2.1q
                    if (fonte.isPlaying && fonte.clip == c) { StopAllCoroutines(); fonte.Stop(); }
                }
                else if (mm == null && EMenu(s.name))
                {
                    // V2.1 (bug dos testers): depois de uma corrida, "OUTRO MAPA" / "CONCLUIR" vão para a garagem e a escolha
                    // de mapa SEM o objeto da música do menu (foi apagado quando a corrida começou) -> ficava tudo em silêncio.
                    // Agora o próprio gestor toca o tema do menu.
                    var c = Clip(Menu);
                    if (c != null && (fonte.clip != c || !fonte.isPlaying) && !aTocarMenu) { aTocarMenu = true; StopAllCoroutines(); StartCoroutine(TocarMenu(c)); }
                }
            }
        }

        bool aTocarMenu;
        System.Collections.IEnumerator TocarMenu(AudioClip c)
        {
            yield return Tocar(c, true, volume);
            aTocarMenu = false;
        }

        static bool EMenu(string cena)
        {
            return cena == ITMMenuPrincipal.Cena || cena == ITMSelecaoPersonagem.Cena || cena == ITMCarregamento.Cena;
        }

        // cala qualquer outra música que venha na cena (e a do menu que ainda estivesse a desaparecer)
        void CalarCena(Scene s)
        {
            if (Time.frameCount % 15 != 0 && comecou) return;
            foreach (var a in Object.FindObjectsByType<AudioSource>(FindObjectsSortMode.InstanceID))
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
            // fade: a música que está a tocar desce em 0,6 s e a nova sobe em 0,8 s
            if (fonte.isPlaying && fonte.clip != null && fonte.clip != c)
            {
                while (fade > 0f) { fade = Mathf.MoveTowards(fade, 0f, Time.unscaledDeltaTime / 0.6f); yield return null; }
            }
            fonte.Stop(); fonte.clip = c; fonte.loop = loop; volAlvo = vol; fade = 0f; fonte.volume = 0f; fonte.Play();
            while (fade < 1f) { fade = Mathf.MoveTowards(fade, 1f, Time.unscaledDeltaTime / 0.8f); yield return null; }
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
            var j = Clip(ganhou ? "ganhar" : "perder");
            if (j != null)
            {
                yield return Tocar(j, false, volume);
                yield return new WaitForSecondsRealtime(Mathf.Max(0f, j.length - 0.8f));
            }
            // V2: música do pódio (Resources/ITM_Musica/podio.mp3) se existir; senão volta a do mapa
            var podio = ganhou ? Clip("podio") : null;
            if (podio != null) yield return Tocar(podio, true, volume);
            else if (musica != null) yield return Tocar(musica, true, volume * 0.7f);
        }
    }
}
