using System.Collections;
using System.Collections.Generic;
using System.IO;
using ITMPersonagens;
using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // Contra-relógio: sozinho na pista, com 3 turbos. Guarda os 5 melhores tempos por mapa (com nome),
    // dá medalhas (bronze, prata, ouro e a medalha ITM, a mais difícil) e grava o FANTASMA do melhor tempo,
    // para a próxima vez correres contra ti mesmo (ou contra o recorde de um colega no mesmo PC).
    public static class ITMContraRelogio
    {
        public static readonly string[] NomesMedalha = { "-", "BRONZE", "PRATA", "OURO", "ITM" };
        public static readonly string[] CoresMedalha = { "6B7486", "D08A4A", "D6DCE6", "FFC93C", "7FE7FF" };
        static readonly int[] premioMedalha = { 0, 50, 100, 200, 400 };
        // velocidade média (m/s) precisa para cada medalha
        static readonly float[] velMedalha = { 0f, 19.5f, 22.5f, 25f, 27.5f };
        static readonly float[] velMedalhaAB = { 0f, 24f, 27f, 29.5f, 32f };

        public class Registo { public string nome; public float tempo; public int piloto; }

        public static float Comprimento(ITMPista p)
        {
            if (p == null || p.pontos == null || p.pontos.Length < 2) return 1000f;
            float l = 0f;
            // v0.9n: nos mapas A-B só conta a descida (até à meta), não o regresso escondido
            int n = p.fimIdx > 0 ? Mathf.Min(p.fimIdx, p.pontos.Length - 1) : p.pontos.Length;
            for (int i = 0; i < n; i++) l += Vector3.Distance(p.pontos[i], p.pontos[(i + 1) % p.pontos.Length]);
            return p.fimIdx > 0 ? l : l * p.voltas;
        }

        // tempo máximo para cada medalha (índice 1..4); arredondado a décimas
        public static float TempoMedalha(ITMPista p, int medalha)
        {
            // v0.9n: nos mapas A-B (sempre a descer, 110-140 km/h) as medalhas pedem mais velocidade média
            float v = p != null && p.fimIdx > 0 ? velMedalhaAB[Mathf.Clamp(medalha, 1, 4)] : velMedalha[Mathf.Clamp(medalha, 1, 4)];
            float t = Comprimento(p) / v;
            return Mathf.Round(t * 10f) / 10f;
        }

        public static int MedalhaPara(ITMPista p, float tempo)
        {
            for (int m = 4; m >= 1; m--) if (tempo <= TempoMedalha(p, m)) return m;
            return 0;
        }

        public static int MedalhaGuardada(string cena) { return PlayerPrefs.GetInt("ITM_Med_" + cena, 0); }

        // guarda a medalha se for melhor e devolve as moedas (só a primeira vez de cada medalha)
        public static int EntregarMedalha(string cena, int medalha)
        {
            int antes = MedalhaGuardada(cena), moedas = 0;
            for (int m = antes + 1; m <= medalha; m++) moedas += premioMedalha[m];
            if (medalha > antes) { PlayerPrefs.SetInt("ITM_Med_" + cena, medalha); PlayerPrefs.Save(); }
            return moedas;
        }

        // ------------------------------------------------------------ recordes (top 5 por mapa)
        public static List<Registo> Recordes(string cena)
        {
            var l = new List<Registo>();
            string s = PlayerPrefs.GetString("ITM_Rec_" + cena, "");
            foreach (var r in s.Split(';'))
            {
                var p = r.Split('|');
                if (p.Length < 3) continue;
                float t; int id;
                if (!float.TryParse(p[1], System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out t)) continue;
                int.TryParse(p[2], out id);
                l.Add(new Registo { nome = p[0], tempo = t, piloto = id });
            }
            l.Sort((a, b) => a.tempo.CompareTo(b.tempo));
            return l;
        }

        public static float Recorde(string cena)
        {
            var l = Recordes(cena);
            return l.Count > 0 ? l[0].tempo : 0f;
        }

        // devolve a posição (0 = recorde) ou -1 se não entrou no top 5
        public static int Registar(string cena, string nome, float tempo, int piloto)
        {
            var l = Recordes(cena);
            var novo = new Registo { nome = (nome ?? "?").Replace("|", "").Replace(";", ""), tempo = tempo, piloto = piloto };
            l.Add(novo);
            l.Sort((a, b) => a.tempo.CompareTo(b.tempo));
            if (l.Count > 10) l.RemoveRange(10, l.Count - 10);   // V2.1l: ranking com 10 tempos por mapa
            int pos = l.IndexOf(novo);
            var partes = new List<string>();
            foreach (var r in l) partes.Add(r.nome + "|" + r.tempo.ToString("0.000", System.Globalization.CultureInfo.InvariantCulture) + "|" + r.piloto);
            PlayerPrefs.SetString("ITM_Rec_" + cena, string.Join(";", partes.ToArray()));
            PlayerPrefs.Save();
            return pos;
        }

        // ------------------------------------------------------------ fantasma
        public class Gravacao
        {
            public string kart = "";
            public int piloto, variante;
            public float tempo, passo = 0.05f;
            public readonly List<Vector3> pos = new List<Vector3>();
            public readonly List<Quaternion> rot = new List<Quaternion>();
        }

        static string Ficheiro(string cena) { return Path.Combine(Application.persistentDataPath, "ITM_Fantasma_" + cena + ".dat"); }

        public static void GuardarFantasma(string cena, Gravacao g)
        {
            try
            {
                using (var w = new BinaryWriter(File.Open(Ficheiro(cena), FileMode.Create)))
                {
                    w.Write(1);
                    w.Write(g.kart ?? "");
                    w.Write(g.piloto); w.Write(g.variante);
                    w.Write(g.tempo); w.Write(g.passo);
                    w.Write(g.pos.Count);
                    for (int i = 0; i < g.pos.Count; i++)
                    {
                        w.Write(g.pos[i].x); w.Write(g.pos[i].y); w.Write(g.pos[i].z);
                        w.Write(g.rot[i].x); w.Write(g.rot[i].y); w.Write(g.rot[i].z); w.Write(g.rot[i].w);
                    }
                }
            }
            catch (System.Exception e) { Debug.LogWarning("ITM: não deu para guardar o fantasma: " + e.Message); }
        }

        public static Gravacao CarregarFantasma(string cena) { return LerFicheiro(Ficheiro(cena)); }

        // v0.9o FANTASMAS PARTILHADOS (correr contra amigos sem internet): cada recorde novo é copiado para
        // Documentos/ITM Kart/Fantasmas como "<mapa>__<NOME>__<centésimos>.itmf". Os ficheiros de amigos postos nessa
        // pasta aparecem no contra-relógio desse mapa como um 2.º fantasma, cor de laranja (o mais rápido deles).
        public static string PastaPartilha
        {
            get { return Path.Combine(System.Environment.GetFolderPath(System.Environment.SpecialFolder.MyDocuments), "ITM Kart", "Fantasmas"); }
        }
        static string NomeLimpo(string nome)
        {
            var sb = new System.Text.StringBuilder();
            foreach (char c in (nome ?? "").ToUpperInvariant()) if ((c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9')) sb.Append(c);
            return sb.Length > 0 ? sb.ToString() : "EU";
        }
        public static void ExportarFantasma(string cena, string nome)
        {
            try
            {
                string origem = Ficheiro(cena);
                var g = LerFicheiro(origem);
                if (g == null) return;
                Directory.CreateDirectory(PastaPartilha);
                string meu = NomeLimpo(nome);
                foreach (var velho in Directory.GetFiles(PastaPartilha, cena + "__" + meu + "__*.itmf")) File.Delete(velho);
                File.Copy(origem, Path.Combine(PastaPartilha, cena + "__" + meu + "__" + Mathf.RoundToInt(g.tempo * 100f) + ".itmf"), true);
            }
            catch (System.Exception e) { Debug.LogWarning("ITM: não deu para partilhar o fantasma: " + e.Message); }
        }
        public static Gravacao CarregarAmigo(string cena, string meuNome, out string nome)
        {
            nome = null;
            try
            {
                if (!Directory.Exists(PastaPartilha)) return null;
                string meu = NomeLimpo(meuNome), melhor = null; int melhorCs = int.MaxValue;
                foreach (var f in Directory.GetFiles(PastaPartilha, cena + "__*__*.itmf"))
                {
                    var p = Path.GetFileNameWithoutExtension(f).Split(new[] { "__" }, System.StringSplitOptions.None);
                    int cs;
                    if (p.Length != 3 || p[1] == meu || !int.TryParse(p[2], out cs)) continue;
                    if (cs < melhorCs) { melhorCs = cs; melhor = f; nome = p[1]; }
                }
                return melhor != null ? LerFicheiro(melhor) : null;
            }
            catch (System.Exception e) { Debug.LogWarning("ITM: fantasma de amigo: " + e.Message); return null; }
        }

        static Gravacao LerFicheiro(string f)
        {
            if (!File.Exists(f)) return null;
            try
            {
                using (var r = new BinaryReader(File.Open(f, FileMode.Open)))
                {
                    if (r.ReadInt32() != 1) return null;
                    var g = new Gravacao();
                    g.kart = r.ReadString();
                    g.piloto = r.ReadInt32(); g.variante = r.ReadInt32();
                    g.tempo = r.ReadSingle(); g.passo = r.ReadSingle();
                    int n = r.ReadInt32();
                    for (int i = 0; i < n; i++)
                    {
                        g.pos.Add(new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle()));
                        g.rot.Add(new Quaternion(r.ReadSingle(), r.ReadSingle(), r.ReadSingle(), r.ReadSingle()));
                    }
                    return g;
                }
            }
            catch (System.Exception e) { Debug.LogWarning("ITM: fantasma estragado: " + e.Message); return null; }
        }

        public static void ApagarFantasmas()
        {
            foreach (var m in ITMMapas.Lista)
            {
                try { if (File.Exists(Ficheiro(m.cena))) File.Delete(Ficheiro(m.cena)); } catch (System.Exception) { }
            }
        }
    }

    // Grava a volta do jogador (posição e rotação 20 vezes por segundo) a partir do arranque.
    public class ITMGravador : MonoBehaviour
    {
        public ArcadeKart kart;
        public ITMContraRelogio.Gravacao gravacao = new ITMContraRelogio.Gravacao();
        float proximo;
        bool ativo;

        public void Comecar()
        {
            ativo = true;
            proximo = 0f;
            gravacao.pos.Clear(); gravacao.rot.Clear();
        }

        public void Parar() { ativo = false; }

        void Update()
        {
            if (!ativo || kart == null || ITMPausa.Pausado) return;
            float t = ITMPista.TempoCorrida;
            while (t >= proximo)
            {
                gravacao.pos.Add(kart.transform.position);
                gravacao.rot.Add(kart.transform.rotation);
                proximo += gravacao.passo;
                if (gravacao.pos.Count > 36000) { ativo = false; break; } // 30 minutos chega
            }
        }
    }

    // O fantasma: uma cópia transparente do kart (e do piloto) que repete a volta gravada.
    public class ITMFantasma : MonoBehaviour
    {
        public ITMContraRelogio.Gravacao g;
        bool pronto;
        public static ITMFantasma Atual;
        void OnDestroy() { if (Atual == this) Atual = null; }

        // v0.9o: diferença para o fantasma no sítio onde o kart está (segundos; negativo = vais à frente do recorde).
        // Procura o ponto da gravação mais perto do kart, perto do tempo atual, e compara os tempos.
        public bool Diferenca(Vector3 p, out float dif)
        {
            dif = 0f;
            if (g == null || g.pos.Count < 2) return false;
            float t = ITMPista.TempoCorrida;
            int c = Mathf.Clamp(Mathf.RoundToInt(t / g.passo), 0, g.pos.Count - 1);
            int a = Mathf.Max(0, c - 300), b = Mathf.Min(g.pos.Count - 1, c + 300);
            int melhor = -1; float md = 25f * 25f;
            for (int i = a; i <= b; i += 2)
            {
                float d = (g.pos[i] - p).sqrMagnitude;
                if (d < md) { md = d; melhor = i; }
            }
            if (melhor < 0) return false;
            dif = t - melhor * g.passo;
            return true;
        }

        public Color cor = new Color(0.55f, 0.85f, 1f, 0.32f);   // v0.9o: o fantasma de um amigo é cor de laranja
        public static ITMFantasma Criar(ITMContraRelogio.Gravacao g, bool amigo = false)
        {
            if (g == null || g.pos.Count < 2) return null;
            var go = new GameObject(amigo ? "Fantasma Amigo" : "Fantasma ITM");
            var f = go.AddComponent<ITMFantasma>();
            f.g = g;
            if (amigo) f.cor = new Color(1f, 0.6f, 0.2f, 0.36f);
            else Atual = f;
            f.StartCoroutine(f.Montar());
            return f;
        }

        IEnumerator Montar()
        {
            GameObject prefab = null;
            int skin = -1;
            bool garagem = g.kart != null && g.kart.StartsWith("g:");   // v0.9o: "g:id:nível:dourado" (kart da garagem)
            string chassis = garagem ? ITMLoja.KartGratis : g.kart;
            foreach (var o in ITMKarts.Opcoes) if (o.chave == chassis) { prefab = o.prefab; skin = ITMKarts.SkinDe(o, 1); break; }
            if (prefab == null) prefab = ITMKarts.Classico;
            if (prefab == null) yield break;
            var k = ITMKarts.CriarVisual(prefab, transform);
            k.transform.localPosition = Vector3.zero;
            k.transform.localRotation = Quaternion.identity;
            if (skin >= 0) ITMKarts.AplicarSkin(k, skin);   // v0.9o: também no kart da garagem (precisa da carenagem para se montar)
            if (garagem) yield return null;
            if (garagem)
            {
                var pt = g.kart.Split(':');
                int nv = 5, ou = 0;
                if (pt.Length > 2) int.TryParse(pt[2], out nv);
                if (pt.Length > 3) int.TryParse(pt[3], out ou);
                if (pt.Length > 1) ITMGaragemTeste.NoFantasma(k, pt[1], nv, ou == 1);
            }
            yield return null;
            yield return null; // o Animator senta o piloto original (para medir o lugar)
            if (k == null) yield break;
            if (g.piloto >= 0 && g.piloto < ITMElenco.Total)
            {
                var lugar = ITMSentar.Medir(k.transform);
                ITMSentar.Sentar(lugar, g.piloto);
            }
            yield return null;
            // tudo transparente e azulado
            var mat = ITMPowerups.Transp();
            var mpb = new MaterialPropertyBlock();
            mpb.SetColor("_Color", cor);
            foreach (var r in GetComponentsInChildren<Renderer>(true))
            {
                if (r == null) continue;
                var ms = new Material[Mathf.Max(1, r.sharedMaterials.Length)];
                for (int i = 0; i < ms.Length; i++) ms[i] = mat;
                r.sharedMaterials = ms;
                r.SetPropertyBlock(mpb);
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            }
            foreach (var c in GetComponentsInChildren<Collider>(true)) Destroy(c);
            foreach (var t in GetComponentsInChildren<Transform>(true)) t.gameObject.layer = 2;
            pronto = true;
        }

        void Update()
        {
            if (g == null || g.pos.Count < 2) return;
            float t = ITMPista.TempoCorrida;
            float f = t / g.passo;
            int i = Mathf.Clamp(Mathf.FloorToInt(f), 0, g.pos.Count - 1);
            int j = Mathf.Min(i + 1, g.pos.Count - 1);
            float u = Mathf.Clamp01(f - i);
            transform.position = Vector3.Lerp(g.pos[i], g.pos[j], u);
            transform.rotation = Quaternion.Slerp(g.rot[i], g.rot[j], u);
            // o fantasma desaparece quando acaba a volta dele
            if (pronto && i >= g.pos.Count - 1 && t > g.tempo + 1f) gameObject.SetActive(false);
        }
    }
}
