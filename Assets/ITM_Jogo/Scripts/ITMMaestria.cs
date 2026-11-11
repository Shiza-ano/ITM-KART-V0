using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;

namespace ITMJogo
{
    // Maestria por personagem (como no Brawl Stars): cada corrida com uma personagem dá-lhe XP.
    //  Nível 1: +100 moedas · Nível 2: título da personagem · Nível 3: +300 moedas
    //  Nível 4: emote exclusivo · Nível 5: versão DOURADA (com aura), carta dourada e título dourado
    public static class ITMMaestria
    {
        public static readonly int[] XPNivel = { 0, 100, 300, 600, 1000, 1500 };
        public const int NivelMax = 5;

        static readonly string[] titulos =
        {
            "O ORIGINAL", "FAIXA PRETA", "LATA DE CORRIDA", "6.ª NOITE", "BRILHA NO ESCURO",
            "REI DO CRETÁCICO", "T-REX 2.0", "ORGULHO NO VOLANTE", "SOLDADO DINO", "SOLDADO MAGMA",
            "ESTILO SEM ESFORÇO", "CABELO AO VENTO", "CABEDAL E CURVAS", "KAIJU DE LAVA", "FUNDO TRANSPARENTE",
            "DIRETORA DE CURSO", "MOLHO PICANTE", "REI DAS MOSCAS", "PÉ PESADO", "SÓ PROTEÍNA",
            "CARECA VELOZ", "AURA ROXA", "CRIA DA PISTA", "LÁBIA DO PORTO", "CHEIRO A SABONETE",
            "SORRISO ENIGMÁTICO", "ESCAMAS AZUIS", "OLHO DE GAVIÃO", "CROCANTE POR FORA", "CARACÓIS AO VENTO",
        };

        public static readonly string[] Recompensas =
        {
            "", "+100 MOEDAS", "TÍTULO DA PERSONAGEM", "+300 MOEDAS", "EMOTE EXCLUSIVO", "VERSÃO DOURADA + CARTA DOURADA",
        };

        public static string Titulo(int id) { return id >= 0 && id < titulos.Length ? titulos[id] : "PILOTO"; }
        public static string TituloDourado(int id)
        {
            if (id < 0 || id >= ITMElenco.Total) return "DE OURO";
            string v = ITMVariantes.Nome(id, ITMVariantes.Ouro);
            return ITMElenco.Nomes[id].ToUpperInvariant() + (v == "DOURADO" ? " DE OURO" : " " + v);
        }

        public static int XP(int id) { return PlayerPrefs.GetInt("ITM_XP_" + id, 0); }

        public static int Nivel(int id)
        {
            int xp = XP(id), n = 0;
            for (int i = 1; i <= NivelMax; i++) if (xp >= XPNivel[i]) n = i;
            return n;
        }

        // 0..1 dentro do nível atual
        public static float Progresso(int id)
        {
            int n = Nivel(id);
            if (n >= NivelMax) return 1f;
            return Mathf.InverseLerp(XPNivel[n], XPNivel[n + 1], XP(id));
        }

        public static bool EmoteExclusivo(int id) { return Nivel(id) >= 4 || ITMProgresso.Flag("adm_excl_" + id); }
        public static bool Dourado(int id) { return Nivel(id) >= 5; }

        // XP de uma corrida
        public static int XPCorrida(int lugar, int dificuldade)
        {
            int[] base_ = { 60, 45, 35, 25, 18, 12 };
            float[] mult = { 0.8f, 1f, 1.2f, 1.5f };
            return Mathf.RoundToInt(base_[Mathf.Clamp(lugar - 1, 0, base_.Length - 1)] * mult[Mathf.Clamp(dificuldade, 0, 3)]);
        }

        // soma XP e entrega as recompensas dos níveis novos; devolve as mensagens
        public static List<string> Ganhar(int id, int xp)
        {
            var msgs = new List<string>();
            if (id < 0 || id >= ITMElenco.Total || xp <= 0) return msgs;
            int antes = Nivel(id);
            // a XP que passa da maestria máxima vira FAMA (ver ITMFama)
            int sobra = XP(id) + xp - XPNivel[NivelMax];
            if (sobra > 0) msgs.AddRange(ITMFama.Ganhar(id, Mathf.Min(sobra, xp)));
            PlayerPrefs.SetInt("ITM_XP_" + id, Mathf.Min(XP(id) + xp, XPNivel[NivelMax]));
            int depois = Nivel(id);
            int entregue = PlayerPrefs.GetInt("ITM_MaeN_" + id, 0);
            for (int n = Mathf.Max(antes, entregue) + 1; n <= depois; n++)
            {
                switch (n)
                {
                    case 1: ITMLoja.Ganhar(100); break;
                    case 2: ITMProgresso.DesbloquearTitulo("m:" + id); break;
                    case 3: ITMLoja.Ganhar(300); break;
                    case 4: break; // emote exclusivo (fica disponível pelo nível)
                    case 5: ITMProgresso.DesbloquearTitulo("d:" + id); ITMProgresso.Somar("dourados"); break;
                }
                PlayerPrefs.SetInt("ITM_MaeN_" + id, n);
                string m = ITMElenco.Nomes[id].ToUpperInvariant() + " · MAESTRIA " + n + ": " + Recompensas[n];
                msgs.Add(m);
                ITMAvisos.Mostrar("MAESTRIA NÍVEL " + n + "!", ITMElenco.Nomes[id] + ": " + Recompensas[n], n == 5 ? ITMUI.Amarelo : ITMUI.Hex("7FE7FF"));
            }
            PlayerPrefs.Save();
            return msgs;
        }
    }

    // FAMA (como a fama / prestígio do Brawl Stars): depois da maestria 5, a XP continua a contar.
    // Cada nível de fama dá moedas e um título próprio com a sua cor: verde, azul, roxo, laranja, vermelho e,
    // no fim, IMORTAL a brilhar com as cores do arco-íris.
    public static class ITMFama
    {
        public static readonly string[] Nomes = { "", "FAMOSO", "ESTRELA", "ÍDOLO", "LENDA", "MITO", "IMORTAL" };
        public static readonly string[] Cores = { "FFFFFF", "3CB44B", "2F9BFF", "B26BFF", "FF9F1C", "FF3B3B", "FFFFFF" };
        public static readonly int[] XPFama = { 0, 500, 1200, 2200, 3500, 5000, 7000 };
        public static readonly int[] Premio = { 0, 200, 300, 400, 500, 750, 1000 };
        public const int Max = 6;

        public static int XP(int id) { return PlayerPrefs.GetInt("ITM_Fama_" + id, 0); }

        public static int Nivel(int id)
        {
            int xp = XP(id), n = 0;
            for (int i = 1; i <= Max; i++) if (xp >= XPFama[i]) n = i;
            return n;
        }

        public static float Progresso(int id)
        {
            int n = Nivel(id);
            if (n >= Max) return 1f;
            return Mathf.InverseLerp(XPFama[n], XPFama[n + 1], XP(id));
        }

        // id do título: "f:<personagem>.<nível>"
        public static string IdTitulo(int id, int nivel) { return "f:" + id + "." + nivel; }

        public static string TextoTitulo(string v)
        {
            var p = v.Split('.');
            int id, n;
            if (p.Length != 2 || !int.TryParse(p[0], out id) || !int.TryParse(p[1], out n) || id < 0 || id >= ITMElenco.Total) return "";
            return ITMElenco.Nomes[id].ToUpperInvariant() + " " + Nomes[Mathf.Clamp(n, 1, Max)];
        }

        // cor do título ("" se não for de fama)
        public static string CorTitulo(string idTitulo)
        {
            if (idTitulo == null || !idTitulo.StartsWith("f:")) return "";
            var p = idTitulo.Substring(2).Split('.');
            int n;
            return p.Length == 2 && int.TryParse(p[1], out n) ? Cores[Mathf.Clamp(n, 0, Max)] : "";
        }

        public static bool ArcoIris(string idTitulo) { return idTitulo != null && idTitulo.StartsWith("f:") && idTitulo.EndsWith("." + Max); }

        public static List<string> Ganhar(int id, int xp)
        {
            var msgs = new List<string>();
            if (xp <= 0) return msgs;
            int antes = Nivel(id);
            PlayerPrefs.SetInt("ITM_Fama_" + id, Mathf.Min(XP(id) + xp, XPFama[Max] + 99999));
            Entregar(id, antes, msgs);
            return msgs;
        }

        // dá os títulos e moedas dos níveis novos (também usado pelo admin)
        public static void Entregar(int id, int antes, List<string> msgs)
        {
            int depois = Nivel(id);
            int entregue = PlayerPrefs.GetInt("ITM_FamaN_" + id, 0);
            for (int n = Mathf.Max(antes, entregue) + 1; n <= depois; n++)
            {
                ITMProgresso.DesbloquearTitulo(IdTitulo(id, n));
                ITMLoja.Ganhar(Premio[n]);
                PlayerPrefs.SetInt("ITM_FamaN_" + id, n);
                if (msgs != null) msgs.Add(ITMElenco.Nomes[id].ToUpperInvariant() + " · FAMA " + Nomes[n] + ": título + " + Premio[n] + " moedas");
                ITMAvisos.Mostrar("FAMA: " + Nomes[n] + "!", ITMElenco.Nomes[id] + ": novo título e +" + Premio[n] + " moedas", ITMUI.Hex(n == Max ? "FFD23F" : Cores[n]));
            }
        }

        // admin: muda a fama direto (sem moedas); os títulos acompanham
        public static void Definir(int id, int xp)
        {
            xp = Mathf.Max(0, xp);
            PlayerPrefs.SetInt("ITM_Fama_" + id, xp);
            int n = Nivel(id);
            for (int k = 1; k <= Max; k++)
            {
                if (k <= n) ITMProgresso.DesbloquearTitulo(IdTitulo(id, k));
                else PlayerPrefs.DeleteKey("ITM_TitOK_" + IdTitulo(id, k));   // baixar a fama tira os títulos acima
            }
            PlayerPrefs.SetInt("ITM_FamaN_" + id, n);
            PlayerPrefs.Save();
        }
    }

    // Versões das personagens: NORMAL, PRATEADA (compra-se com moedas) e DOURADA (maestria nível 5, com aura).
    // Os karts têm a PINTURA DOURADA (ouro em 3 taças).
    public static class ITMVariantes
    {
        public const int Normal = 0, Prata = 1, Ouro = 2;
        public static readonly string[] Nomes = { "NORMAL", "PRATEADO", "DOURADO" };

        // algumas personagens têm uma 3.ª versão própria (o Golden já é dourado; o Animatronic dourado seria igual ao Golden)
        public static string Nome(int id, int v)
        {
            if (v == Ouro && id == 4) return "DIAMANTE";
            if (v == Ouro && id == 3) return "SOMBRA";
            if (v == Prata && id == 3) return "FANTASMA";   // o prateado ficava igual ao do Golden
            return Nomes[Mathf.Clamp(v, 0, 2)];
        }

        // cores de cada versão: escuro, claro, metálico, cor da aura
        struct Esquema { public Color escuro, claro, aura; public float metal, gama; }
        static Esquema EsquemaDe(int id, int v)
        {
            if (v == Prata && id == 3) return new Esquema { escuro = new Color(0.14f, 0.18f, 0.13f), claro = new Color(0.72f, 0.84f, 0.66f), metal = 0.15f, gama = 0.9f, aura = new Color(0.6f, 0.9f, 0.5f) };
            if (v == Prata) return new Esquema { escuro = new Color(0.42f, 0.44f, 0.5f), claro = new Color(0.97f, 0.98f, 1f), metal = 0.75f, gama = 0.8f, aura = new Color(0.9f, 0.95f, 1f) };
            if (id == 4) return new Esquema { escuro = new Color(0.2f, 0.55f, 0.75f), claro = new Color(0.85f, 1f, 1f), metal = 0.6f, gama = 0.7f, aura = new Color(0.55f, 0.95f, 1f) };
            if (id == 3) return new Esquema { escuro = new Color(0.08f, 0.02f, 0.14f), claro = new Color(0.55f, 0.25f, 0.85f), metal = 0.3f, gama = 1.1f, aura = new Color(0.65f, 0.2f, 1f) };
            return new Esquema { escuro = new Color(0.5f, 0.32f, 0.04f), claro = new Color(1f, 0.87f, 0.36f), metal = 0.85f, gama = 0.7f, aura = new Color(1f, 0.82f, 0.25f) };
        }

        public static int PrecoPrata(int id)
        {
            int p = ITMLoja.PrecoDoPiloto(id);
            return Mathf.Max(150, Mathf.RoundToInt(p * 0.6f / 50f) * 50);
        }

        public static bool Desbloqueada(int id, int v)
        {
            if (v == Prata) return PlayerPrefs.GetInt("ITM_Prata_" + id, 0) == 1;
            if (v == Ouro) return ITMMaestria.Dourado(id) || ITMProgresso.Flag("adm_ouro_" + id);
            return true;
        }

        public static void DarPrata(int id) { PlayerPrefs.SetInt("ITM_Prata_" + id, 1); ITMProgresso.Somar("pratas"); PlayerPrefs.Save(); }   // v0.9o: prémio do passe

        public static bool ComprarPrata(int id)
        {
            if (Desbloqueada(id, Prata)) return true;
            if (!ITMLoja.Gastar(PrecoPrata(id))) return false;
            PlayerPrefs.SetInt("ITM_Prata_" + id, 1);
            ITMProgresso.Somar("pratas");
            PlayerPrefs.Save();
            return true;
        }

        public static int Escolhida(int id)
        {
            int v = Mathf.Clamp(PlayerPrefs.GetInt("ITM_VarP_" + id, 0), 0, 2);
            return Desbloqueada(id, v) ? v : Normal;
        }

        public static void Escolher(int id, int v) { PlayerPrefs.SetInt("ITM_VarP_" + id, Mathf.Clamp(v, 0, 2)); PlayerPrefs.Save(); }

        public static string Carta(int id, int v)
        {
            string pasta = v == Prata ? "CartasPrata/" : v == Ouro ? "CartasOuro/" : "Cartas/";
            return pasta + id.ToString("00") + "_" + ITMElenco.Ficheiros[id];
        }

        public static string ComoDesbloquear(int id, int v)
        {
            if (v == Prata) return "custa " + PrecoPrata(id) + " moedas";
            if (v == Ouro) return "maestria nível 5 (" + ITMMaestria.XP(id) + "/" + ITMMaestria.XPNivel[ITMMaestria.NivelMax] + " XP)";
            return "";
        }

        // ------------------------------------------------------------ aplicar à personagem 3D
        public static void Aplicar(GameObject go, int v) { Aplicar(go, v, -1); }

        public static void Aplicar(GameObject go, int v, int id0)
        {
            if (go == null || v == Normal) return;
            foreach (var r in go.GetComponentsInChildren<Renderer>(true))
            {
                if (r == null || r is ParticleSystemRenderer) continue;
                if (r.name.StartsWith("Contorno_")) continue;   // v0.9o: o contorno preto das HD fica preto (e o shader não tem cor)
                var ms = r.materials;   // cópias só desta personagem
                for (int i = 0; i < ms.Length; i++) if (ms[i] != null) Pintar(ms[i], EsquemaDe(id0, v));
                r.materials = ms;
            }
            if (v == Ouro && go.GetComponent<ITMAuraDourada>() == null) go.AddComponent<ITMAuraDourada>().cor = EsquemaDe(id0, v).aura;
        }

        static void Pintar(Material m, Esquema e)
        {
            if (m.renderQueue >= 3000) return; // efeitos transparentes ficam como estão
            bool baseCor = m.HasProperty("_BaseColor"), cor = m.HasProperty("_Color");
            if (!baseCor && !cor) return;      // v0.9o: shaders sem cor (contorno) — antes dava erro na consola
            Color c = baseCor ? m.GetColor("_BaseColor") : m.GetColor("_Color");
            float lum = c.r * 0.3f + c.g * 0.59f + c.b * 0.11f;
            if (lum < 0.08f) return; // olhos, bocas e buracos continuam escuros
            Color n = Color.Lerp(e.escuro, e.claro, Mathf.Pow(lum, e.gama));
            n.a = c.a;
            if (cor) m.SetColor("_Color", n);
            if (baseCor) m.SetColor("_BaseColor", n);
            if (m.HasProperty("_Metallic")) m.SetFloat("_Metallic", e.metal);
            if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", 0.72f);
            if (m.HasProperty("_Glossiness")) m.SetFloat("_Glossiness", 0.72f);
        }

        // ------------------------------------------------------------ karts: pintura dourada
        public static bool KartDouradoAberto { get { return ITMProgresso.Flag("adm_kartouro"); } }   // (sistema de karts antigo)
        public const float BonusDourado = 4f;    // km/h a mais com a pintura dourada (v0.6.4: era 10; agora as velocidades são iguais para todos)

        public static int VarianteKart(int jogador)
        {
            int v = PlayerPrefs.GetInt("ITM_VarK" + jogador, 0);
            return v == 1 && KartDouradoAberto ? 1 : 0;
        }

        public static void EscolherKart(int jogador, int v) { PlayerPrefs.SetInt("ITM_VarK" + jogador, v); PlayerPrefs.Save(); }

        public static void AplicarKart(GameObject kart, int v)
        {
            if (kart == null || v != 1) return;
            foreach (var r in kart.GetComponentsInChildren<Renderer>(true))
            {
                if (r == null || r is ParticleSystemRenderer || r is TrailRenderer) continue;
                if (DentroDePiloto(r.transform)) continue;
                var ms = r.materials;
                for (int i = 0; i < ms.Length; i++) if (ms[i] != null) Pintar(ms[i], EsquemaDe(-1, Ouro));
                r.materials = ms;
            }
        }

        static bool DentroDePiloto(Transform t)
        {
            for (var p = t; p != null; p = p.parent) if (p.name.StartsWith("Piloto ITM: ")) return true;
            return false;
        }
    }

    // Aura dourada (versão dourada): brilho a pulsar, estrelinhas em órbita e pó dourado a subir.
    public class ITMAuraDourada : MonoBehaviour
    {
        public Color cor = new Color(1f, 0.82f, 0.25f);
        readonly List<Transform> estrelas = new List<Transform>();
        readonly List<Transform> po = new List<Transform>();
        readonly List<float> fases = new List<float>();
        Renderer brilho;
        Transform raiz;
        float altura = 1.8f;

        void Start()
        {
            var rs = GetComponentsInChildren<Renderer>();
            if (rs.Length > 0)
            {
                Bounds b = rs[0].bounds;
                for (int i = 1; i < rs.Length; i++) b.Encapsulate(rs[i].bounds);
                float esc = Mathf.Max(0.0001f, transform.lossyScale.y);
                altura = Mathf.Max(0.2f, b.size.y / esc);
            }
            raiz = new GameObject("AuraDourada").transform;
            raiz.SetParent(transform, false);
            int camada = gameObject.layer;
            var g = ITMPowerups.Peca(PrimitiveType.Sphere, raiz, new Vector3(0, altura * 0.5f, 0), new Vector3(altura * 0.85f, altura * 1.05f, altura * 0.85f), new Color(cor.r, cor.g, cor.b, 0.12f), true);
            brilho = g.GetComponent<Renderer>();
            g.layer = camada;
            for (int i = 0; i < 6; i++)
            {
                var e = ITMPowerups.Peca(PrimitiveType.Cube, raiz, Vector3.zero, Vector3.one * altura * 0.06f, Color.Lerp(cor, Color.white, 0.6f), true);
                e.transform.localRotation = Quaternion.Euler(45, 45, 0);
                e.layer = camada;
                estrelas.Add(e.transform);
            }
            for (int i = 0; i < 10; i++)
            {
                var p = ITMPowerups.Peca(PrimitiveType.Sphere, raiz, Vector3.zero, Vector3.one * altura * 0.035f, new Color(cor.r, cor.g, cor.b, 0.9f), true);
                p.layer = camada;
                po.Add(p.transform);
                fases.Add(Random.value);
            }
        }

        void Update()
        {
            if (raiz == null) return;
            float t = Time.time;
            if (brilho != null) ITMPowerups.CorTransp(brilho, new Color(cor.r, cor.g, cor.b, 0.1f + 0.06f * Mathf.Sin(t * 4f)));
            for (int i = 0; i < estrelas.Count; i++)
            {
                float a = t * 2.2f + i * Mathf.PI * 2f / estrelas.Count;
                estrelas[i].localPosition = new Vector3(Mathf.Cos(a) * altura * 0.45f, altura * (0.45f + 0.25f * Mathf.Sin(t * 1.7f + i)), Mathf.Sin(a) * altura * 0.45f);
                estrelas[i].Rotate(0, 220f * Time.deltaTime, 0, Space.Self);
            }
            for (int i = 0; i < po.Count; i++)
            {
                float k = Mathf.Repeat(t * 0.45f + fases[i], 1f);
                float a = fases[i] * 40f;
                po[i].localPosition = new Vector3(Mathf.Cos(a) * altura * 0.35f, k * altura * 1.15f, Mathf.Sin(a) * altura * 0.35f);
                po[i].localScale = Vector3.one * altura * 0.035f * (1f - k);
            }
        }
    }
}
