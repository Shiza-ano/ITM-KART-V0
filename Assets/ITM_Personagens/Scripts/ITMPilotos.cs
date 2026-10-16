using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace ITMPersonagens
{
    // Põe as personagens ITM a conduzir os karts do Karting Microgame.
    // Esconde o piloto original (PlayerIdle) e senta a nossa personagem no mesmo sítio,
    // presa ao osso "Hips" para acompanhar a animação das curvas.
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
        [Tooltip("Prefabs criados pelo menu ITM. Se faltar algum, a personagem é criada por código.")]
        public GameObject[] prefabs;
        public bool mostrarAjuda = true;

        class Piloto
        {
            public Transform kart, ancora;
            public Bounds caixa; // no espaço do kart
            public int layer, id = -1;
            public GameObject atual;
        }

        readonly List<Piloto> pilotos = new List<Piloto>();
        Piloto jogador;
        float avisoT = 6f;

        IEnumerator Start()
        {
            yield return null;
            yield return null; // deixa o Animator pôr o piloto original na pose
            Preparar();
        }

        void Preparar()
        {
            int total = ITMElenco.Total;
            if (usarEscolhaGuardada && PlayerPrefs.HasKey("ITM_Piloto")) pilotoJogador = PlayerPrefs.GetInt("ITM_Piloto");
            pilotoJogador = Mathf.Clamp(pilotoJogador, 0, total - 1);

            var karts = new List<MonoBehaviour>();
            foreach (var mb in Todos()) if (mb != null && mb.GetType().Name == "ArcadeKart") karts.Add(mb);
            if (karts.Count == 0) { Debug.LogWarning("ITM: não encontrei karts (ArcadeKart) nesta cena. Abre a MainScene do Karting."); return; }

            var livres = new List<int>();
            for (int i = 0; i < total; i++) if (i != pilotoJogador) livres.Add(i);

            foreach (var k in karts)
            {
                bool bot = Tem(k.gameObject, "KartAgent");
                var p = Medir(k.transform);
                if (!bot && jogador == null)
                {
                    jogador = p;
                    pilotos.Add(p);
                    Trocar(p, pilotoJogador);
                }
                else if (personagensNosBots)
                {
                    pilotos.Add(p);
                    if (livres.Count == 0) for (int i = 0; i < total; i++) if (i != pilotoJogador) livres.Add(i);
                    int idx = Random.Range(0, livres.Count);
                    Trocar(p, livres[idx]);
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
            if (ITMTeclas.Seguinte()) novo = (pilotoJogador + 1) % total;
            if (ITMTeclas.Anterior()) novo = (pilotoJogador - 1 + total) % total;
            novo = Mathf.Clamp(novo, 0, total - 1);
            if (novo != jogador.id)
            {
                pilotoJogador = novo;
                PlayerPrefs.SetInt("ITM_Piloto", novo);
                Trocar(jogador, novo);
                avisoT = 3f;
            }
        }

        // Guarda onde estava o piloto original (no espaço do kart) e esconde-o.
        Piloto Medir(Transform kart)
        {
            var p = new Piloto { kart = kart, layer = kart.gameObject.layer };
            Transform orig = Procurar(kart, "PlayerIdle");
            var rends = new List<Renderer>();
            if (orig != null) rends.AddRange(orig.GetComponentsInChildren<SkinnedMeshRenderer>(true));
            if (rends.Count == 0)
            {
                rends.AddRange(kart.GetComponentsInChildren<SkinnedMeshRenderer>(true));
                if (rends.Count > 0) orig = rends[0].transform.parent;
            }
            bool tem = false;
            foreach (var r in rends)
            {
                if (!r.enabled || !r.gameObject.activeInHierarchy) continue;
                Juntar(ref p.caixa, ref tem, r.bounds, kart);
                r.enabled = false;
            }
            if (!tem)
            {
                // sem piloto original: senta a personagem no meio do kart
                foreach (var r in kart.GetComponentsInChildren<Renderer>()) Juntar(ref p.caixa, ref tem, r.bounds, kart);
                Vector3 c = p.caixa.center;
                p.caixa = new Bounds(new Vector3(c.x, p.caixa.max.y, c.z - p.caixa.extents.z * 0.15f), new Vector3(0.5f, p.caixa.size.y * 1.2f, 0.6f));
                Debug.LogWarning("ITM: não encontrei o piloto original em " + kart.name + "; a personagem fica no meio do kart.");
            }
            if (orig != null)
            {
                p.layer = orig.gameObject.layer;
                p.ancora = Procurar(orig, "Hips") ?? orig;
            }
            else p.ancora = kart;
            return p;
        }

        void Trocar(Piloto p, int id)
        {
            if (p.atual != null) Destroy(p.atual);
            p.id = id;
            GameObject go = (prefabs != null && id < prefabs.Length && prefabs[id] != null) ? Instantiate(prefabs[id]) : ITMElenco.Criar(id);
            go.name = "Piloto ITM: " + ITMElenco.Nomes[id];
            var rig = go.GetComponent<ITMRig>();
            if (rig != null) rig.Sentar(true);
            foreach (var t in go.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = p.layer;

            var tr = go.transform;
            tr.SetParent(null, false);
            tr.rotation = p.kart.rotation;
            tr.position = p.kart.TransformPoint(p.caixa.center);
            tr.localScale = Vector3.one;
            Bounds cb = LimitesLocal(go, p.kart);
            float s = p.caixa.size.y / Mathf.Max(0.01f, cb.size.y) * ajusteTamanho;
            tr.localScale = Vector3.one * s;
            cb = LimitesLocal(go, p.kart);
            Vector3 off = new Vector3(p.caixa.center.x - cb.center.x, p.caixa.min.y - cb.min.y, p.caixa.center.z - cb.center.z);
            tr.position += p.kart.TransformVector(off);
            tr.SetParent(p.ancora, true);
            p.atual = go;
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

        static Transform Procurar(Transform t, string nome)
        {
            if (t.name == nome) return t;
            for (int i = 0; i < t.childCount; i++)
            {
                var r = Procurar(t.GetChild(i), nome);
                if (r != null) return r;
            }
            return null;
        }

        static void Juntar(ref Bounds b, ref bool tem, Bounds mundo, Transform refT)
        {
            Vector3 mn = mundo.min, mx = mundo.max;
            for (int i = 0; i < 8; i++)
            {
                var c = new Vector3((i & 1) == 0 ? mn.x : mx.x, (i & 2) == 0 ? mn.y : mx.y, (i & 4) == 0 ? mn.z : mx.z);
                var l = refT.InverseTransformPoint(c);
                if (!tem) { b = new Bounds(l, Vector3.zero); tem = true; } else b.Encapsulate(l);
            }
        }

        static Bounds LimitesLocal(GameObject go, Transform refT)
        {
            Bounds b = new Bounds(); bool tem = false;
            foreach (var r in go.GetComponentsInChildren<Renderer>()) Juntar(ref b, ref tem, r.bounds, refT);
            return b;
        }
    }
}
