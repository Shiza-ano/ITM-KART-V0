using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace ITMPersonagens
{
    // Põe as personagens ITM a conduzir os karts do Karting Microgame.
    // Desliga por completo o piloto original (PlayerIdle) e senta a nossa personagem no mesmo sítio;
    // ela inclina-se sozinha nas curvas (ITMInclinar).
    // Em Play: C = piloto seguinte, V = piloto anterior.
    public class ITMPilotos : MonoBehaviour
    {
        [Tooltip("Personagem do jogador: 0 Paulo, 1 Judo, 2 Mecha Paulo, 3 Animatronic, 4 Golden, 5 Dino, 6 Mecha Dino, 7 Indian Pride, 8 Team Dino, 9 Team Magma, 10 Mourão, 11 Jhonny B., 12 Santos, 13 Magma, 14 PNG Guy")]
        public int pilotoJogador = 0;
        [Tooltip("Lembra a última personagem escolhida com C/V")]
        public bool usarEscolhaGuardada = true;
        [Tooltip("Os bots também levam personagens ITM (escolhidas ao calhas)")]
        public bool personagensNosBots = true;
        [Tooltip("Aumenta ou diminui o tamanho dos pilotos")]
        [Range(0.6f, 1.6f)] public float ajusteTamanho = 1f;
        [Tooltip("Já não é usado: as personagens são sempre criadas pelo código (ficam sempre atualizadas).")]
        public GameObject[] prefabs;
        public bool mostrarAjuda = true;

        readonly List<ITMSentar.Lugar> pilotos = new List<ITMSentar.Lugar>();
        ITMSentar.Lugar jogador;
        float avisoT = 6f;

        IEnumerator Start()
        {
            yield return null;
            yield return null; // deixa o Animator pôr o piloto original na pose (para medir o lugar)
            Preparar();
        }

        void Preparar()
        {
            int total = ITMElenco.Total;
            if (usarEscolhaGuardada && PlayerPrefs.HasKey("ITM_Piloto")) pilotoJogador = PlayerPrefs.GetInt("ITM_Piloto");
            pilotoJogador = Mathf.Clamp(pilotoJogador, 0, total - 1);
            if (!ITMJogo.ITMLoja.PilotoDesbloqueado(pilotoJogador)) pilotoJogador = ITMJogo.ITMLoja.PilotoGratis;

            var karts = new List<MonoBehaviour>();
            foreach (var mb in Todos()) if (mb != null && mb.GetType().Name == "ArcadeKart" && mb.gameObject.activeInHierarchy) karts.Add(mb);
            if (karts.Count == 0) { Debug.LogWarning("ITM: não encontrei karts (ArcadeKart) nesta cena."); return; }

            var livres = new List<int>();
            for (int i = 0; i < total; i++) if (i != pilotoJogador && i != 3 && i != 4) livres.Add(i);

            foreach (var k in karts)
            {
                bool bot = Tem(k.gameObject, "KartAgent");
                if (!bot && jogador == null)
                {
                    jogador = ITMSentar.Medir(k.transform);
                    pilotos.Add(jogador);
                    ITMSentar.Sentar(jogador, pilotoJogador, ajusteTamanho);
                }
                else if (personagensNosBots)
                {
                    var p = ITMSentar.Medir(k.transform);
                    pilotos.Add(p);
                    if (livres.Count == 0) for (int i = 0; i < total; i++) if (i != pilotoJogador) livres.Add(i);
                    int idx = Random.Range(0, livres.Count);
                    ITMSentar.Sentar(p, livres[idx], ajusteTamanho);
                    livres.RemoveAt(idx);
                }
            }
            Debug.Log("ITM: " + pilotos.Count + " piloto(s) trocado(s). Em Play usa C e V para mudar o teu piloto.");
        }

        void Update()
        {
            if (avisoT > 0f) avisoT -= Time.unscaledDeltaTime;
            if (jogador == null) return;
            int total = ITMElenco.Total;
            int novo = pilotoJogador;
            int passo = ITMTeclas.Seguinte() ? 1 : ITMTeclas.Anterior() ? -1 : 0;
            if (passo != 0)
            {
                // só passa pelos pilotos já comprados
                for (int i = 1; i <= total; i++)
                {
                    int c = ((pilotoJogador + passo * i) % total + total) % total;
                    if (ITMJogo.ITMLoja.PilotoDesbloqueado(c)) { novo = c; break; }
                }
            }
            novo = Mathf.Clamp(novo, 0, total - 1);
            if (novo != jogador.id)
            {
                pilotoJogador = novo;
                PlayerPrefs.SetInt("ITM_Piloto", novo);
                ITMSentar.Sentar(jogador, novo, ajusteTamanho);
                avisoT = 3f;
            }
        }

        // ---------------------------------------------------------------- ajuda no ecrã
        void OnGUI()
        {
            if (!mostrarAjuda || jogador == null) return;
            float a = Mathf.Clamp01(avisoT);
            if (a <= 0f) return;
            var st = new GUIStyle(GUI.skin.label) { fontSize = Mathf.RoundToInt(Screen.height / 36f), fontStyle = FontStyle.Bold };
            st.normal.textColor = new Color(1f, 1f, 1f, a);
            string t = "Piloto: " + ITMElenco.Nomes[jogador.id] + "   (C / V para trocar)";
            var r = new Rect(20, Screen.height - Screen.height / 12f, Screen.width, Screen.height / 15f);
            var sombra = new GUIStyle(st); sombra.normal.textColor = new Color(0, 0, 0, a * 0.7f);
            GUI.Label(new Rect(r.x + 2, r.y + 2, r.width, r.height), t, sombra);
            GUI.Label(r, t, st);
        }

        // ---------------------------------------------------------------- utilidades
        static IEnumerable<MonoBehaviour> Todos()
        {
#if UNITY_2022_2_OR_NEWER
            return Object.FindObjectsByType<MonoBehaviour>(FindObjectsSortMode.None);
#else
            return Object.FindObjectsOfType<MonoBehaviour>();
#endif
        }

        static bool Tem(GameObject g, string tipo)
        {
            foreach (var c in g.GetComponents<MonoBehaviour>()) if (c != null && c.GetType().Name == tipo) return true;
            return false;
        }
    }
}
