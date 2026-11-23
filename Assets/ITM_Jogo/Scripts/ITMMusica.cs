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
            else { var lista = ITMMapas.EAB(cena) ? AB : Voltas; r = lista[Random.Range(0, lista.Length)]; }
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
            gestor.fonte.volume = 0.85f;
        }

        AudioSource fonte;
        int cenaAtual = -1;
        AudioClip musica;
        bool corrida, comecou, acabou;
        float volume = 0.85f;   // v0.9v: a música é o som mais alto (era 0,4)
        float volAlvo = 0.85f, abafarAte, abafarNivel = 1f, abafarAtual = 1f;

        // v0.9v: baixa a música enquanto o piloto fala ou um power-up é ativado; depois volta sozinha
        public static void Abafar(float segundos, float nivel = 0.35f)
        {
            if (gestor == null) return;
            bool jaAbafada = Time.unscaledTime < gestor.abafarAte;
            gestor.abafarNivel = jaAbafada ? Mathf.Min(gestor.abafarNivel, nivel) : nivel;
            gestor.abafarAte = Mathf.Max(gestor.abafarAte, Time.unscaledTime + segundos);
        }

        void LateUpdate()
        {
            float alvo = Time.unscaledTime < abafarAte ? abafarNivel : 1f;
            abafarAtual = Mathf.MoveTowards(abafarAtual, alvo, Time.unscaledDeltaTime * (alvo < abafarAtual ? 6f : 1.5f));
            if (fonte != null && fonte.clip != null) fonte.volume = volAlvo * abafarAtual;
        }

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
                    var intro = Clip("intro");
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
                var mm = Object.FindFirstObjectByType<ITMMusicaMenu>();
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
            fonte.Stop(); fonte.clip = c; fonte.loop = loop; volAlvo = vol; fonte.volume = vol * abafarAtual; fonte.Play();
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
                yield return new WaitForSecondsRealtime(j.length + 0.3f);
            }
            if (musica != null) yield return Tocar(musica, true, volume * 0.6f);
        }
    }
}
