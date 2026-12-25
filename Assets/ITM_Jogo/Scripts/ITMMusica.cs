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

        // V2.1r LISTAS DE MÚSICA POR MAPA (pedido do Augusto): cada mapa tem pelo menos 3 músicas (a Arena só tem uma).
        // Ficheiros em Resources/ITM_Musica (Ogg, sem silêncio no início/fim, para o loop não ter buraco):
        //   geral_*  = músicas de qualquer mapa · mapa_<nome>_N = exclusivas · boss_historia / boss_final = bosses.
        // A escolha aleatória fica guardada por cena carregada (o HUD mostra o título da mesma música que está a tocar).
        static readonly string[] Voltas = { "geral_voltas_1", "geral_voltas_2", "geral_todos_1", "geral_todos_3" };   // V2.1r: sem a geral_todos_2 (testers: "parece um anúncio")
        static readonly string[] AB = { "geral_ab_1", "geral_todos_1", "geral_todos_3" };
        public static readonly System.Collections.Generic.Dictionary<string, string[]> Listas = new System.Collections.Generic.Dictionary<string, string[]>
        {
            { "ITM_Arena",     new[] { "mapa_arena" } },
            { "ITM_Favela",    new[] { "mapa_rio_1", "mapa_rio_2", "geral_todos_1" } },
            { "ITM_RioAB",     new[] { "mapa_rio_1", "mapa_rio_2", "geral_ab_1" } },
            { "ITM_Pizzaria",  new[] { "mapa_pizzaria_1", "geral_voltas_2", "geral_todos_1" } },
            { "ITM_Mecha",     new[] { "mapa_mecha_1", "mapa_mecha_2", "mapa_mecha_espectro_batalha" } },
            { "ITM_MechaEspectro", new[] { "mapa_mecha_espectro_batalha", "mapa_mecha_1" } },
            { "ITM_Batalha",   new[] { "mapa_mecha_espectro_batalha", "geral_voltas_1", "geral_todos_3" } },
            { "ITM_Espectro",  new[] { "mapa_mecha_espectro_batalha", "geral_voltas_2", "geral_todos_3" } },
            { "ITM_Canyon",    new[] { "mapa_canyon_1", "geral_voltas_1", "geral_todos_1" } },
            { "ITM_Sambodromo", new[] { "mapa_rio_1", "mapa_rio_2", "geral_todos_1" } },
            { "ITM_PortoSeguro", new[] { "mapa_mecha_1", "geral_voltas_2", "geral_todos_1" } },
            { "ITM_PortoRuinas", new[] { "mapa_mecha_espectro_batalha", "geral_voltas_1", "geral_todos_3" } },
            { "ITM_PaulistaRuinas", new[] { "mapa_mecha_espectro_batalha", "geral_voltas_2", "geral_todos_3" } },
            { "ITM_ColegioRuinas", new[] { "mapa_mecha_espectro_batalha", "geral_voltas_2", "geral_todos_3" } },
            { "ITM_CanyonAB",  new[] { "mapa_canyon_1", "geral_ab_1", "geral_todos_1" } },
        };
        public static string[] ListaDe(string cena)
        {
            string[] l;
            if (cena != null && Listas.TryGetValue(cena, out l)) return l;
            return ITMMapas.EAB(cena) ? AB : Voltas;
        }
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
            if (ITMTacasAB.EmBoss) r = ITMHistoria.EmFinal && Clip("boss_final") != null ? "boss_final" : "boss_historia";   // boss final = Queda do Espectro
            else
            {
                var lista = ListaDe(cena);
                r = lista[Random.Range(0, lista.Length)];
            }
            // V2.1r: se o ficheiro escolhido não carregar, experimenta as outras da lista e depois as gerais (nunca fica mudo)
            if (Clip(r) == null)
            {
                Debug.LogWarning("ITM Música: não encontrei Resources/" + Pasta + r + " (reimportar a pasta ITM_Musica?)");
                string alt = null;
                foreach (var n in ListaDe(cena)) if (Clip(n) != null) { alt = n; break; }
                if (alt == null) foreach (var n in Voltas) if (Clip(n) != null) { alt = n; break; }
                if (alt == null) foreach (var c in Resources.LoadAll<AudioClip>(Pasta)) if (c != null && c.name != Menu && c.name != "intro" && c.name != "ganhar" && c.name != "perder") { alt = c.name; break; }
                if (alt != null) r = alt;
            }
            if (s.name == cena) { escolhaCena = s.handle; escolha = r; }
            return r;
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
            gestor.fonte.ignoreListenerVolume = true;   // V2.1s: a música não fica muda nos 1,5 s do arranque (a fanfarra chegava tarde)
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

        // V2.1r (testers: "som terrível" ao entrar no mapa, quando os karts e os pilotos ITM substituem os do Karting):
        // nos primeiros 1,5 s de cada corrida o som geral fica a zero e depois sobe em 0,5 s.
        float inicioCena = -10f;
        bool volPendente;
        void LateUpdate()
        {
            float tc = Time.realtimeSinceStartup - inicioCena;
            // V2.2b (online sem som nenhum): o volume só voltava ao normal se houvesse um frame entre 2,5 e 2,6 s. Online, a
            // criar os karts dos amigos, um frame pode demorar mais de 0,1 s e saltar essa janela -> o som ficava a ZERO a
            // corrida toda (efeitos, vozes e motor). Agora fica marcado como pendente até ser reposto, aconteça o que acontecer.
            if (corrida && volPendente)
            {
                float v = PlayerPrefs.GetFloat("ITM_Volume", 1f);
                if (tc < 2.5f) AudioListener.volume = v * Mathf.Clamp01((tc - 1.5f) / 0.5f);
                else { AudioListener.volume = ITMPausa.Pausado ? v * 0.4f : v; volPendente = false; }
            }
            if (fonte != null && fonte.clip != null) fonte.volume = volAlvo * fade * ITMAudio.Musica * (corrida ? 1f : ITMAudio.MenuMusica) * PlayerPrefs.GetFloat("ITM_Volume", 1f) * (ITMPausa.Pausado ? 0.4f : 1f);   // volume geral à mão (ignora o AudioListener)   // V2.1q: volume das opções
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
                if (corrida) { inicioCena = Time.realtimeSinceStartup; AudioListener.volume = 0f; volPendente = true; }
                else if (volPendente) { volPendente = false; AudioListener.volume = PlayerPrefs.GetFloat("ITM_Volume", 1f); }
                comecou = acabou = false;
                musica = corrida ? Clip(nome) : null;
                if (corrida && musica != null)
                {
                    musica.LoadAudioData();
                    var intro = Clip("intro");
                    StartCoroutine(intro != null ? Tocar(intro, false, VolIntro, 0.3f, 0.05f) : Tocar(musica, true, volume));   // V2.1s: fanfarra entra logo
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
        System.Collections.IEnumerator Tocar(AudioClip c, bool loop, float vol, float tSai = 0.6f, float tEntra = 0.8f)
        {
            if (c.loadState != AudioDataLoadState.Loaded) c.LoadAudioData();
            float limite = Time.realtimeSinceStartup + 5f;
            while (c.loadState == AudioDataLoadState.Loading && Time.realtimeSinceStartup < limite) yield return null;
            // fade: a música que está a tocar desce em 0,6 s e a nova sobe em 0,8 s
            if (fonte.isPlaying && fonte.clip != null && fonte.clip != c)
            {
                while (fade > 0f) { fade = Mathf.MoveTowards(fade, 0f, Time.unscaledDeltaTime / tSai); yield return null; }
            }
            fonte.Stop(); fonte.clip = c; fonte.loop = loop; volAlvo = vol; fade = 0f; fonte.volume = 0f; fonte.Play();
            while (fade < 1f) { fade = Mathf.MoveTowards(fade, 1f, Time.unscaledDeltaTime / tEntra); yield return null; }
        }

        // V2.1s (tester): ao saltar os cartões dos pilotos com ENTER a fanfarra desaparece em 0,4 s
        public static void SaltarIntro()
        {
            if (gestor == null || !gestor.corrida || gestor.comecou || gestor.fonte == null || !gestor.fonte.isPlaying || gestor.fonte.loop) return;
            gestor.StopAllCoroutines();
            gestor.StartCoroutine(gestor.SairIntro());
        }
        System.Collections.IEnumerator SairIntro()
        {
            while (fade > 0f) { fade = Mathf.MoveTowards(fade, 0f, Time.unscaledDeltaTime / 0.4f); yield return null; }
            fonte.Stop();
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
                // V2.1r: a música do mapa desce em 1,2 s e o jingle entra em 1 s (antes cortava de repente)
                yield return Tocar(j, false, volume, 0.35f, 0.25f);   // V2.1r: menos de 1 s (testers)
                yield return new WaitForSecondsRealtime(Mathf.Max(0f, j.length - 0.25f));
            }
            // V2: música do pódio (Resources/ITM_Musica/podio.mp3) se existir; senão volta a do mapa
            var podio = ganhou ? Clip("podio") : null;
            if (podio != null) yield return Tocar(podio, true, volume);
            else if (musica != null) yield return Tocar(musica, true, volume * 0.7f, 0.6f, 2.5f);
        }
    }
}
