using System.Collections.Generic;
using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // REMAKE (18/12/2026): mecânicas NOVAS dos poderes dos pilotos — cada base passa a ter um poder só dela (antes havia
    // repetidos: duas ondas, três "turbo + escudo", chinelos = natas...). Ver a tabela em ITMPoderes.
    public static class ITMPoderesRK
    {
        // ------------------------------------------------------------ ajudas
        static GameObject Raiz(string nome, Transform pai)
        {
            var g = new GameObject(nome); g.layer = 2;
            if (pai != null) { g.transform.SetParent(pai, false); g.transform.localPosition = Vector3.zero; }
            return g;
        }
        static GameObject P(PrimitiveType t, Transform pai, Vector3 pos, Vector3 esc, Color c, bool transp = false) { return ITMPowerups.Peca(t, pai, pos, esc, c, transp); }
        static bool EJogador(ArcadeKart k) { return ITMPista.EJogador(k) || (k != null && k.GetComponent<ITMJogador2>() != null); }
        static void Msg(ArcadeKart k, string t) { if (ITMPista.EJogador(k)) ITMPista.Mensagem(t); else if (k != null && k.GetComponent<ITMJogador2>() != null) ITMMultijogador.Mensagem2(t); }
        static bool Protegido(ArcadeKart o) { var io = o != null ? o.GetComponent<ITMItens>() : null; return io != null && io.Protegido; }
        static void MaisVelocidade(ArcadeKart k, float extra, float dur, string id)
        {
            k.AddPowerup(new ArcadeKart.StatPowerup { PowerUpID = id, MaxTime = dur, modifiers = new ArcadeKart.Stats { TopSpeed = extra, Acceleration = extra } });
        }
        static IEnumerable<ArcadeKart> Outros(ArcadeKart k) { foreach (var o in ITMPowerups.Karts()) if (o != null && o != k) yield return o; }

        // os N karts imediatamente à frente (se fores em 1.º, os de trás mais perto)
        static List<ArcadeKart> AFrente(ArcadeKart k, int n)
        {
            var cl = ITMPowerups.Karts(); int eu = cl.IndexOf(k);
            var l = new List<ArcadeKart>();
            for (int i = eu - 1; i >= 0 && l.Count < n; i--) if (cl[i] != null && cl[i] != k) l.Add(cl[i]);
            for (int i = eu + 1; i < cl.Count && l.Count < n; i++) if (i >= 0 && cl[i] != null && cl[i] != k) l.Add(cl[i]);
            return l;
        }

        // ------------------------------------------------------------ PAULO · CAMISA DO BAIANO: escudo que devolve o golpe
        public static void Refletir(ITMItens it, float dur)
        {
            it.escudoT = Mathf.Max(it.escudoT, dur); it.refletirT = dur;
            it.MostrarEscudo(new Color(1f, 0.85f, 0.2f, 0.32f));
            Msg(it.kart, "CAMISA DO BAIANO: QUEM TE ACERTAR LEVA DE VOLTA!");
        }

        // ------------------------------------------------------------ MOURÃO · FORNADA: 3 natas, uma para cada kart da frente
        public static void Fornada(ITMItens it)
        {
            var alvos = AFrente(it.kart, 3);
            for (int i = 0; i < alvos.Count; i++) ITMNata.LancarPara(it.kart, alvos[i], (i - 1) * 18f);
            if (alvos.Count == 0) ITMNata.Lancar(it.kart);
        }

        // ------------------------------------------------------------ JHONNY B. · TROCA DE LUGAR (até 40 m à frente)
        public static void Troca(ITMItens it)
        {
            var k = it.kart; var p = ITMPista.Atual;
            var alvos = AFrente(k, 1);
            var cl = ITMPowerups.Karts();
            if (p == null || alvos.Count == 0 || cl.IndexOf(k) <= 0) { ITMMoeda.Turbo(k, 12f, 2f, "item"); Msg(k, "JÁ VAIS EM 1.º: TURBO!"); return; }
            var a = alvos[0];
            float d = p.MetrosDe(a) - p.MetrosDe(k);
            if (d <= 0f || d > 40f || Protegido(a)) { ITMMoeda.Turbo(k, 12f, 2f, "item"); Msg(k, d > 40f ? "LONGE DEMAIS: TURBO!" : "PROTEGIDO: TURBO!"); return; }
            ITMPowerups.Explosao(k.transform.position + Vector3.up, 0.1f, k);   // só o "puf" (raio pequeno = não acerta em ninguém)
            ITMPowerups.Explosao(a.transform.position + Vector3.up, 0.1f, a);
            p.Teletransportar(k, a, -1.5f, 0f);
            p.Teletransportar(a, k, d + 1.5f, 0f);
            if (EJogador(a)) ITMPowerups.Ecra(new Color(1f, 0.3f, 0.5f, 0.4f), 0.8f);
            Msg(k, "TROCA DE LUGAR!");
        }

        // ------------------------------------------------------------ MJC · FALTA DE MATERIAL: os 3 da frente abrandam 2,5 s
        public static void Falta(ITMItens it, int quantos, float dur)
        {
            int feitos = 0;
            foreach (var o in AFrente(it.kart, quantos))
            {
                if (Protegido(o)) continue;
                feitos++;
                MaisVelocidade(o, -o.baseStats.TopSpeed * 0.4f, dur, "falta");
                var g = Raiz("Falta", o.transform);
                // um X vermelho por cima do kart (o carimbo da MJC)
                var x = Raiz("X", g.transform); x.transform.localPosition = new Vector3(0, 2.8f, 0);
                P(PrimitiveType.Cube, x.transform, Vector3.zero, new Vector3(1.6f, 0.3f, 0.1f), new Color(0.9f, 0.1f, 0.15f)).transform.localRotation = Quaternion.Euler(0, 0, 45);
                P(PrimitiveType.Cube, x.transform, Vector3.zero, new Vector3(1.6f, 0.3f, 0.1f), new Color(0.9f, 0.1f, 0.15f)).transform.localRotation = Quaternion.Euler(0, 0, -45);
                ITMDurante.Correr(g, dur, t => x.transform.localRotation = Quaternion.Euler(0, t * 180f, 0));
                if (EJogador(o)) ITMPowerups.Ecra(new Color(0.9f, 0.1f, 0.15f, 0.3f), dur);
            }
            Msg(it.kart, feitos > 0 ? "FALTA DE MATERIAL!" : "NINGUÉM À FRENTE");
        }

        // ------------------------------------------------------------ VICENTE · CARTÃO DOURADO: compra um item forte + moedas
        static readonly ITMItens.Item[] Compras = { ITMItens.Item.TriploTurbo, ITMItens.Item.Lenda, ITMItens.Item.Picos, ITMItens.Item.Escudo, ITMItens.Item.Trovoada };
        public static void Compra(ITMItens it)
        {
            ITMPista.ApanhouMoeda(it.kart, 4);
            var i = Compras[Random.Range(0, Compras.Length)];
            it.Receber(i);
            Msg(it.kart, "CARTÃO DOURADO: " + ITMItens.Nome(i) + " + 4 MOEDAS!");
        }

        // ------------------------------------------------------------ CRIA DO RIO · CHINELADA EM CADEIA
        public static void Ricochete(ITMItens it, int saltos)
        {
            var c = new GameObject("Chinelo").AddComponent<ITMChinelo>();
            c.dono = it.kart; c.saltos = saltos;
            c.transform.position = it.kart.transform.position + it.kart.transform.forward * 2.2f + Vector3.up * 0.8f;
        }

        // ------------------------------------------------------------ GUNA DO PORTO · MARTELADA: quem está ao lado roda e larga moedas
        public static void Martelada(ITMItens it, float raio)
        {
            var k = it.kart;
            var g = Raiz("Poder_Martelo", k.transform);
            var m = Raiz("Martelo", g.transform); m.transform.localPosition = new Vector3(0, 1.2f, 0);
            P(PrimitiveType.Cylinder, m.transform, new Vector3(0, 1.4f, 0), new Vector3(0.2f, 1.4f, 0.2f), new Color(1f, 0.82f, 0.12f));
            var cab = P(PrimitiveType.Cylinder, m.transform, new Vector3(0, 2.9f, 0), new Vector3(0.9f, 0.7f, 0.9f), new Color(0.9f, 0.15f, 0.17f));
            cab.transform.localRotation = Quaternion.Euler(0, 0, 90);
            int roubadas = 0; bool bateu = false;
            ITMDurante.Correr(g, 0.9f, t =>
            {
                m.transform.localRotation = Quaternion.Euler(0, t * 720f, Mathf.Lerp(0f, 80f, Mathf.Clamp01(t / 0.4f)));
                if (bateu || t < 0.4f) return;
                bateu = true;
                foreach (var o in Outros(k))
                    if ((o.transform.position - k.transform.position).sqrMagnitude < raio * raio && !Protegido(o))
                    { ITMPowerups.Atingir(o, k, "martelo", 1.0f); roubadas += 2; }
                if (roubadas > 0) ITMPista.ApanhouMoeda(k, roubadas);
                Msg(k, roubadas > 0 ? "MARTELADA! +" + roubadas + " MOEDAS" : "MARTELADA!");
            });
        }

        // ------------------------------------------------------------ MEI VOX · NOTA ALTA: cone de som à frente (35 m)
        public static void Grito(ITMItens it, float alcance, float meiaAbertura)
        {
            var k = it.kart;
            var g = Raiz("Poder_Grito", null); g.transform.SetPositionAndRotation(k.transform.position + Vector3.up, k.transform.rotation);
            var aneis = new List<GameObject>();
            for (int i = 0; i < 5; i++) aneis.Add(P(PrimitiveType.Cylinder, g.transform, Vector3.zero, new Vector3(1f, 0.04f, 1f), new Color(0.95f, 0.35f, 0.95f, 0.5f), true));
            foreach (var a in aneis) a.transform.localRotation = Quaternion.Euler(90, 0, 0);
            var atingidos = new HashSet<ArcadeKart>();
            ITMDurante.Correr(g, 0.9f, t =>
            {
                for (int i = 0; i < aneis.Count; i++)
                {
                    float u = Mathf.Repeat(t * 1.6f + i * 0.2f, 1f);
                    aneis[i].transform.localPosition = new Vector3(0, 0, u * alcance);
                    float r = 2f + u * Mathf.Tan(meiaAbertura * Mathf.Deg2Rad) * alcance * 2f;
                    aneis[i].transform.localScale = new Vector3(r, 0.04f, r);
                }
                foreach (var o in Outros(k))
                {
                    if (atingidos.Contains(o)) continue;
                    Vector3 d = o.transform.position - g.transform.position; d.y = 0f;
                    if (d.magnitude > alcance * Mathf.Min(1f, t * 1.6f)) continue;
                    if (Vector3.Angle(g.transform.forward, d) > meiaAbertura) continue;
                    atingidos.Add(o);
                    ITMPowerups.Atingir(o, k, "nota", 1.0f);
                    var rb = o.Rigidbody; if (rb != null) rb.linearVelocity += Vector3.Cross(Vector3.up, g.transform.forward) * Mathf.Sign(Vector3.Dot(d, g.transform.right)) * 8f;
                }
            });
            ITMMoeda.Turbo(k, 8f, 1.2f, "item");
        }

        // ------------------------------------------------------------ RUI TURBO · PIT STOP PERFEITO: arranja o kart + turbo
        public static void PitStop(ITMItens it)
        {
            var k = it.kart;
            ITMDano.Reparar(k);
            it.imuneT = Mathf.Max(it.imuneT, 1.5f);
            ITMMoeda.Turbo(k, 12.5f, 2.6f, "item");
            var g = Raiz("Poder_Pit", k.transform);
            for (int i = 0; i < 4; i++)   // pneus novos a "aparecer" nas rodas
            {
                float x = i % 2 == 0 ? -0.9f : 0.9f, z = i < 2 ? 0.9f : -0.8f;
                var pn = P(PrimitiveType.Cylinder, g.transform, new Vector3(x, 0.35f, z), new Vector3(0.75f, 0.2f, 0.75f), new Color(1f, 0.85f, 0.1f, 0.8f), true);
                pn.transform.localRotation = Quaternion.Euler(0, 0, 90);
            }
            ITMDurante.Correr(g, 0.8f, t => g.transform.localScale = Vector3.one * (1.4f - t * 0.5f));
            Msg(k, "PIT STOP PERFEITO: KART COMO NOVO!");
        }

        // ------------------------------------------------------------ O DOUTOR · CONSULTA MARCADA: zona tonta atrás (10 s)
        public static void ZonaTonta(ITMItens it, float raio, float dur)
        {
            var k = it.kart;
            var g = Raiz("Poder_Consulta", null);
            Vector3 c = k.transform.position - k.transform.forward * 6f, chao;
            if (ITMPowerups.NoChao(c, out chao)) c = chao;
            g.transform.position = c + Vector3.up * 0.05f;
            P(PrimitiveType.Cylinder, g.transform, Vector3.zero, new Vector3(raio * 2f, 0.02f, raio * 2f), new Color(0.2f, 1f, 0.55f, 0.35f), true);
            var cruz = Raiz("Cruz", g.transform); cruz.transform.localPosition = new Vector3(0, 2.2f, 0);
            P(PrimitiveType.Cube, cruz.transform, Vector3.zero, new Vector3(2.4f, 0.7f, 0.25f), new Color(0.2f, 1f, 0.55f));
            P(PrimitiveType.Cube, cruz.transform, Vector3.zero, new Vector3(0.7f, 2.4f, 0.25f), new Color(0.2f, 1f, 0.55f));
            var tontos = new Dictionary<ArcadeKart, float>();
            ITMDurante.Correr(g, dur, t =>
            {
                cruz.transform.localRotation = Quaternion.Euler(0, t * 90f, 0);
                foreach (var o in Outros(k))
                {
                    if ((o.transform.position - g.transform.position).sqrMagnitude > raio * raio) continue;
                    float ate; if (tontos.TryGetValue(o, out ate) && Time.time < ate) continue;
                    if (Protegido(o)) continue;
                    tontos[o] = Time.time + 3f;
                    MaisVelocidade(o, -o.baseStats.TopSpeed * 0.3f, 2f, "consulta");
                    if (EJogador(o)) ITMPowerups.Ecra(new Color(0.2f, 1f, 0.55f, 0.35f), 1.5f);
                    var rb = o.Rigidbody; if (rb != null) rb.linearVelocity += o.transform.right * Random.Range(-9f, 9f);
                }
            });
            Msg(k, "CONSULTA MARCADA: ZONA VERDE ATRÁS DE TI!");
        }

        // ------------------------------------------------------------ PREPÚCIO LOPEZ · TERRAMOTO DE SALSA: o chão abana (16 m)
        public static void Abanao(ITMItens it, float raio)
        {
            var k = it.kart; int n = 0;
            foreach (var o in Outros(k))
            {
                if ((o.transform.position - k.transform.position).sqrMagnitude > raio * raio || Protegido(o)) continue;
                n++;
                var rb = o.Rigidbody;
                if (rb != null) rb.linearVelocity = new Vector3(rb.linearVelocity.x * 0.6f, 6.5f, rb.linearVelocity.z * 0.6f);
                if (EJogador(o)) ITMPowerups.Ecra(new Color(1f, 0.55f, 0.1f, 0.35f), 0.8f);
            }
            var g = Raiz("Poder_Salsa", null); g.transform.position = k.transform.position + Vector3.up * 0.1f;
            var onda = P(PrimitiveType.Cylinder, g.transform, Vector3.zero, new Vector3(1f, 0.05f, 1f), new Color(1f, 0.55f, 0.1f, 0.45f), true);
            ITMDurante.Correr(g, 0.6f, t => onda.transform.localScale = new Vector3(raio * 2f * t / 0.6f, 0.05f, raio * 2f * t / 0.6f));
            ITMMoeda.Turbo(k, 7f, 1f, "item");
            Msg(k, n > 0 ? "TERRAMOTO DE SALSA!" : "SALSA! (NINGUÉM PERTO)");
        }

        // ------------------------------------------------------------ AURÉLIO SUPREMO · AURA MÁXIMA: afasta quem chega perto
        public static void Aura(ITMItens it, float raio, float dur)
        {
            var k = it.kart;
            it.imuneT = Mathf.Max(it.imuneT, dur * 0.5f);
            MaisVelocidade(k, 2.5f, dur, "aura");
            var g = Raiz("Poder_Aura", k.transform);
            var esf = P(PrimitiveType.Sphere, g.transform, new Vector3(0, 0.8f, 0), new Vector3(raio, raio * 0.6f, raio), new Color(1f, 0.85f, 0.3f, 0.18f), true);
            var anel = P(PrimitiveType.Cylinder, g.transform, new Vector3(0, 0.1f, 0), new Vector3(raio * 2f, 0.03f, raio * 2f), new Color(0.75f, 0.45f, 1f, 0.3f), true);
            ITMDurante.Correr(g, dur, t =>
            {
                float s = 1f + 0.06f * Mathf.Sin(t * 8f);
                esf.transform.localScale = new Vector3(raio, raio * 0.6f, raio) * s;
                anel.transform.Rotate(0, 120f * Time.deltaTime, 0);
                foreach (var o in Outros(k))
                {
                    Vector3 d = o.transform.position - k.transform.position; d.y = 0f;
                    if (d.sqrMagnitude > raio * raio || d.sqrMagnitude < 0.01f) continue;
                    var rb = o.Rigidbody; if (rb == null) continue;
                    rb.linearVelocity += d.normalized * (60f * Time.deltaTime);
                }
            });
            Msg(k, "AURA MÁXIMA!");
        }

        // ------------------------------------------------------------ FRANCISCO MOEDAS · MOEDAS FALSAS: 3 verdadeiras + 5 armadilhas
        public static void MoedasFalsas(ITMItens it, int falsas, float dur)
        {
            var k = it.kart;
            ITMPista.ApanhouMoeda(k, 3);
            var g = Raiz("Poder_MoedasFalsas", null);
            var lista = new List<Transform>();
            for (int i = 0; i < falsas; i++)
            {
                Vector3 p = k.transform.position - k.transform.forward * (4f + i * 3f) + k.transform.right * Random.Range(-2.5f, 2.5f), chao;
                if (ITMPowerups.NoChao(p, out chao)) p = chao;
                var m = P(PrimitiveType.Cylinder, g.transform, p + Vector3.up * 0.9f, new Vector3(1.1f, 0.08f, 1.1f), new Color(1f, 0.78f, 0.15f));
                m.transform.rotation = Quaternion.Euler(90, 0, 0);
                lista.Add(m.transform);
            }
            ITMDurante.Correr(g, dur, t =>
            {
                for (int i = lista.Count - 1; i >= 0; i--)
                {
                    var m = lista[i]; if (m == null) { lista.RemoveAt(i); continue; }
                    m.Rotate(0, 0, 200f * Time.deltaTime, Space.Self);
                    foreach (var o in Outros(k))
                        if ((o.transform.position + Vector3.up * 0.9f - m.position).sqrMagnitude < 2.6f)
                        {
                            ITMPowerups.Atingir(o, k, "moeda_falsa", 1.0f);
                            Object.Destroy(m.gameObject); lista.RemoveAt(i); break;
                        }
                }
            });
            Msg(k, "+3 MOEDAS (E 5 FALSAS ATRÁS DE TI)");
        }

        // ------------------------------------------------------------ YUMI HOSHINO · PÁGINA EM BRANCO: apaga os itens dos 3 da frente
        public static void Apagar(ITMItens it, int quantos)
        {
            int n = 0;
            foreach (var o in AFrente(it.kart, quantos))
            {
                var io = o.GetComponent<ITMItens>();
                if (io == null || io.Protegido) continue;
                if (io.Apagar()) n++;
                var g = Raiz("Paginas", o.transform);
                var pags = new List<GameObject>();
                for (int i = 0; i < 6; i++) pags.Add(P(PrimitiveType.Cube, g.transform, new Vector3(0, 2f, 0), new Vector3(0.6f, 0.8f, 0.02f), new Color(0.98f, 0.97f, 0.92f)));
                ITMDurante.Correr(g, 1.2f, t =>
                {
                    for (int i = 0; i < pags.Count; i++)
                    {
                        float a = t * 4f + i;
                        pags[i].transform.localPosition = new Vector3(Mathf.Cos(a) * (1f + t * 2f), 2f + t * 2f, Mathf.Sin(a) * (1f + t * 2f));
                        pags[i].transform.localRotation = Quaternion.Euler(t * 300f + i * 40f, a * 57f, 0);
                    }
                });
            }
            ITMMoeda.Turbo(it.kart, 9f, 1.5f, "item");
            Msg(it.kart, n > 0 ? "PÁGINA EM BRANCO: " + n + " ITENS APAGADOS!" : "PÁGINA EM BRANCO!");
        }
    }

    // chinelo da CHINELADA EM CADEIA: vai ao kart da frente e, se acertar, salta para o seguinte
    public class ITMChinelo : MonoBehaviour
    {
        public ArcadeKart dono; public int saltos = 2;
        ArcadeKart alvo; float vida = 8f; readonly HashSet<ArcadeKart> feitos = new HashSet<ArcadeKart>();
        Transform modelo;

        void Start()
        {
            modelo = new GameObject("Modelo").transform; modelo.SetParent(transform, false);
            if (ITMSkins.Base(ITMPista.PilotoDe(dono)) == 92)   // Vaz.: é uma bola de futebol
            {
                ITMPowerups.Peca(PrimitiveType.Sphere, modelo, Vector3.zero, Vector3.one * 0.85f, new Color(0.96f, 0.96f, 0.93f));
                for (int k = 0; k < 8; k++) { var v = Quaternion.Euler(k * 47f, k * 90f, 0f) * Vector3.forward; ITMPowerups.Peca(PrimitiveType.Sphere, modelo, v * 0.34f, Vector3.one * 0.24f, k % 2 == 0 ? new Color(0.9f, 0.2f, 0.4f) : new Color(0.1f, 0.1f, 0.14f)); }
                Proximo(dono); return;
            }
            ITMPowerups.Peca(PrimitiveType.Cube, modelo, Vector3.zero, new Vector3(0.5f, 0.08f, 1.1f), new Color(0.15f, 0.75f, 0.35f));
            ITMPowerups.Peca(PrimitiveType.Cube, modelo, new Vector3(0, 0.08f, 0.15f), new Vector3(0.42f, 0.05f, 0.08f), new Color(1f, 0.85f, 0.1f));
            Proximo(dono);
        }

        void Proximo(ArcadeKart de)
        {
            alvo = null;
            var cl = ITMPowerups.Karts(); int i = cl.IndexOf(de);
            for (int j = i - 1; j >= 0; j--) if (cl[j] != null && cl[j] != dono && !feitos.Contains(cl[j])) { alvo = cl[j]; break; }
            if (alvo == null && de == dono) for (int j = i + 1; j < cl.Count; j++) if (j >= 0 && cl[j] != null && cl[j] != dono) { alvo = cl[j]; break; }
        }

        void Update()
        {
            vida -= Time.deltaTime;
            if (vida <= 0f || alvo == null) { Destroy(gameObject); return; }
            modelo.Rotate(0, 900f * Time.deltaTime, 0);
            Vector3 d = alvo.transform.position + Vector3.up * 0.8f - transform.position;
            if (d.magnitude < 2.2f)
            {
                feitos.Add(alvo);
                ITMPowerups.Atingir(alvo, dono, "chinelo", 1.0f);
                saltos--;
                if (saltos <= 0) { Destroy(gameObject); return; }
                Proximo(alvo);
                return;
            }
            transform.position += d.normalized * Mathf.Max(48f, (alvo.Rigidbody != null ? alvo.Rigidbody.linearVelocity.magnitude : 0f) + 18f) * Time.deltaTime;
        }
    }
}
