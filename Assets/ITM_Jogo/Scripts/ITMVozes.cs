using System.Collections.Generic;
using UnityEngine;

namespace ITMJogo
{
    // v0.9v VOZES DAS PERSONAGENS (Resources/ITM_Vozes/<voz>/<momento>_<n>.ogg, feitas a partir dos ficheiros de falas do
    // Augusto). Momentos: "esc" (ao escolher a personagem), "cor" (durante a corrida, ao usar um item), "dan" (quando é
    // atingida) e "vit" (pódio no fim da corrida). As versões (prateado, dourado, possuído, equipas) usam a voz da personagem;
    // as skins sem ficheiro próprio usam a da personagem original. Quem partilha a mesma fala sem ser skin tem uma pasta
    // própria com a fala editada (ex.: Santos Gym = Santos mais grave e "maromba"; os MECHA soam a robô).
    public static class ITMVozes
    {
        // id da personagem (ITMElenco) -> pasta da voz
        static readonly string[] Pastas =
        {
            "paulo", "kuma", "mecha_paulo", "animatronic", "animatronic",       // 0 Paulo · 1 Kuma (V2.1n: voz do Paulo mais aguda) · 2 Mecha Paulo · 3 Animatronic · 4 Golden
            "dino", "mecha_dino", "paulo", "team_dino", "team_magma",           // 5 Dino · 6 Mecha Dino · 7 (Indian Pride) · 8 Team Dino · 9 Team Magma
            "mourao", "jhonny", "santos", "magma", "png",                       // 10 Mourão · 11 Jhonny B. · 12 Santos · 13 Magma · 14 .PNG Guy
            "mjc", "francesinha", "joao_sujo", "vicente", "santos_gym",         // 15 MJC · 16 Francesinha · 17 João o Sujo · 18 Vicente · 19 Santos Gym
            "helder", "espectro", "cria", "guna", "joao_limpo",                 // 20 Hélder · 21 Espectro · 22 Cria do Rio · 23 Guna do Porto · 24 João o Limpo
            "mentelisa", "dragao", "gaviao", "coxinha", "paula",                // 25 Mentelisa · 26 Dragão Azul · 27 Gavião · 28 Coxinha · 29 Paula
            "mei", "rui", "mei", "rui",                                         // 30 Mei Vox · 31 Rui Turbo · 32 Mei Sakura · 33 Rui Retro
        };

        static AudioSource fonte;
        static float livreEm;
        static readonly Dictionary<string, AudioClip[]> cache = new Dictionary<string, AudioClip[]>();

        static AudioSource Fonte()
        {
            if (fonte == null)
            {
                var go = new GameObject("ITM_Vozes");
                Object.DontDestroyOnLoad(go);
                fonte = go.AddComponent<AudioSource>();
                fonte.playOnAwake = false;
                fonte.spatialBlend = 0f;
                fonte.volume = 0.9f;
            }
            return fonte;
        }

        public static string Pasta(int id) { if (id >= Pastas.Length) id = ITMSkins.Base(id); return id >= 0 && id < Pastas.Length ? Pastas[id] : null; }   // REMAKE: as skins novas usam a voz da base (vozes próprias depois)

        static AudioClip[] Clips(string voz, string momento)
        {
            string k = voz + "/" + momento;
            AudioClip[] r;
            if (cache.TryGetValue(k, out r)) return r;
            var lista = new List<AudioClip>();
            foreach (var c in Resources.LoadAll<AudioClip>("ITM_Vozes/" + voz))
                if (c != null && c.name.StartsWith(momento + "_")) lista.Add(c);
            r = lista.ToArray();
            cache[k] = r;
            return r;
        }

        // toca uma fala da personagem. "forcar" corta a fala anterior (ao escolher no menu); sem isso espera que acabe.
        public static bool Tocar(int id, string momento, bool forcar = false)
        {
            string voz = Pasta(id);
            if (voz == null || (!forcar && Time.unscaledTime < livreEm)) return false;
            var cs = Clips(voz, momento);
            if (cs.Length == 0) return false;
            var c = cs[Random.Range(0, cs.Length)];
            var f = Fonte();
            f.Stop(); f.clip = c; f.volume = 0.9f * ITMAudio.Vozes; f.Play();   // V2.1q: volume das VOZES das opções
            livreEm = Time.unscaledTime + c.length + (forcar ? 0.2f : 0.8f);   // v0.9v: pausa curta entre falas (era 2,5 s)
            ITMMusica.Abafar(c.length + 0.25f, 0.35f);                          // a música baixa enquanto fala
            Conversa.Garantir();
            return true;
        }

        // v0.9v: durante a corrida o piloto também fala sozinho: na partida, quando ultrapassa e de vez em quando
        class Conversa : MonoBehaviour
        {
            static Conversa eu;
            int ultimaPos = 99; bool partiu; float proxima;
            public static void Garantir()
            {
                if (eu != null) return;
                var go = new GameObject("ITM_VozesConversa"); Object.DontDestroyOnLoad(go); eu = go.AddComponent<Conversa>();
            }
            void Update()
            {
                var p = ITMPista.Atual;
                if (p == null || p.KartJogador == null) { partiu = false; ultimaPos = 99; return; }
                if (!p.Comecou) return;
                if (!partiu) { partiu = true; proxima = Time.time + Random.Range(10f, 16f); Jogador(1, "esc", 1f); }
                int pos = p.Posicao(p.KartJogador);
                if (pos < ultimaPos && ultimaPos != 99) Jogador(1, "cor", 0.7f);   // ultrapassou alguém
                ultimaPos = pos;
                if (Time.time > proxima) { proxima = Time.time + Random.Range(12f, 20f); Jogador(1, Random.value < 0.6f ? "cor" : "esc", 1f); }
            }
        }

        // fala do piloto do jogador 1 ou 2, com uma probabilidade
        public static void Jogador(int n, string momento, float chance = 1f)
        {
            Conversa.Garantir();
            if (Random.value > chance) return;
            int id = PlayerPrefs.GetInt(n == 2 ? ITMMultijogador.ChavePiloto2 : "ITM_Piloto", 0);
            if (n == 1) id = ITMOnline.PilotoLocal(id);   // V2.2: online, a voz do piloto escolhido na sala
            Tocar(id, momento, momento == "vit");
        }
    }
}
