using System.Collections.Generic;
using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // Atalhos "SÓ COM TURBO" (v0.6.4): uma rampa na berma da estrada. Quem chega MAIS DEPRESSA do que a velocidade
    // máxima normal do kart (ou seja, com um turbo / mini-turbo) salta por cima do muro e cai num caminho de terra
    // que volta à pista mais à frente. Quem vai devagar bate no muro (perde um bocadinho).
    // O voo é guiado (aterra sempre no sítio certo, mesmo com as forças extra do kart). Durante o atalho o kart não
    // conta como "fora da pista". Dá para fazer TRUQUE no ar (ESPAÇO) = turbo ao aterrar.
    // v0.6.5: corre DEPOIS do ArcadeKart e desliga-o durante o voo. Na v0.6.4 o ArcadeKart reescrevia a velocidade
    // em todos os passos de física (Rigidbody.linearVelocity = ...) e o kart nunca chegava a levantar: "os atalhos não funcionam".
    [DefaultExecutionOrder(500)]
    public class ITMAtalho : MonoBehaviour
    {
        public float fatorTurbo = 1.03f;                       // velocidade mínima = velocidade máxima normal x isto
        public List<Vector3> pontos = new List<Vector3>();      // [0] rampa; os outros por onde passa; o último já na pista
        public List<int> modos = new List<int>();               // modo do troço que ACABA em cada ponto: 0 conduzir, 1 voo com turbo, 2 voo livre

        static readonly List<ITMAtalho> todos = new List<ITMAtalho>();

        class Voo { public ArcadeKart k; public ITMConducao c; public Vector3 a, b, dirFim; public float t0, dur, h, vel; }
        readonly List<Voo> voos = new List<Voo>();
        readonly Dictionary<ArcadeKart, float> avisado = new Dictionary<ArcadeKart, float>();

        // v0.9o: OS ATALHOS SAÍRAM DO JOGO (o Augusto não os quer em mapa nenhum). Cenas antigas (antes do 2b) ainda podem
        // trazer um: apaga-se logo ao carregar, com a rampa e tudo.
        void Awake() { Destroy(gameObject); }
        void OnEnable() { if (!todos.Contains(this)) todos.Add(this); }
        void OnDisable()
        {
            todos.Remove(this);
            foreach (var f in voos) if (f.k != null) f.k.enabled = true;   // nunca deixa um kart desligado
            voos.Clear();
        }

        // ITMPista: dentro do atalho (ou a voar) não é "fora da pista" nem "contramão" — mas SÓ para quem entrou
        // pela rampa com turbo (quem tentar cortar caminho a conduzir continua a ser posto de volta na pista)
        readonly Dictionary<ArcadeKart, float> autorizado = new Dictionary<ArcadeKart, float>();
        public static bool Isento(ArcadeKart k)
        {
            if (k == null) return false;
            Vector3 p = k.transform.position;
            for (int i = 0; i < todos.Count; i++)
            {
                var a = todos[i];
                for (int v = 0; v < a.voos.Count; v++) if (a.voos[v].k == k) return true;
                float ate;
                if (a.autorizado.TryGetValue(k, out ate) && Time.time < ate && a.Perto(p, 8f)) return true;
            }
            return false;
        }

        bool Perto(Vector3 p, float folga)
        {
            for (int i = 0; i + 1 < pontos.Count; i++)
            {
                Vector3 u = pontos[i], v = pontos[i + 1];
                Vector2 a = new Vector2(u.x, u.z), b = new Vector2(v.x, v.z), q = new Vector2(p.x, p.z);
                Vector2 ab = b - a;
                float t = ab.sqrMagnitude > 0.001f ? Mathf.Clamp01(Vector2.Dot(q - a, ab) / ab.sqrMagnitude) : 0f;
                if ((a + ab * t - q).sqrMagnitude < folga * folga) return true;
            }
            return false;
        }

        // v0.7.1: a rampa de entrada fica virada para o SENTIDO DA PISTA (o grupo "Atalho" roda com a pista).
        // Antes apontava para o 1.º ponto do caminho (ex.: na Arena quase de lado): a rampa ficava atravessada na estrada
        // e quem vinha pela pista nunca passava o teste da direção ("as rampas não fazem nada, nem com turbo").
        Vector3 DirRampa(int i)
        {
            if (i > 0) return DirSeg(i);
            Vector3 f = transform.forward; f.y = 0f;
            return f.sqrMagnitude > 0.001f ? f.normalized : DirSeg(0);
        }

        Vector3 DirSeg(int i)
        {
            Vector3 d = pontos[Mathf.Min(i + 1, pontos.Count - 1)] - pontos[i]; d.y = 0f;
            return d.sqrMagnitude > 0.001f ? d.normalized : transform.forward;
        }

        // ------------------------------------------------------------ aspeto
        void Start()
        {
            if (pontos.Count < 2) { enabled = false; return; }
            for (int i = 0; i + 1 < pontos.Count; i++)
            {
                int modo = i + 1 < modos.Count ? modos[i + 1] : 0;
                if (modo == 1 || modo == 2) Rampa(pontos[i], DirRampa(i), modo == 1);
                else if (i + 2 < pontos.Count) Terra(pontos[i], pontos[i + 1]);   // o último troço já é pista
            }
        }

        void Rampa(Vector3 p, Vector3 d, bool soTurbo)
        {
            var g = new GameObject(soTurbo ? "RampaAtalhoTurbo" : "RampaAtalho").transform;
            g.SetParent(transform, true);
            g.position = p;
            g.rotation = Quaternion.LookRotation(d, Vector3.up);
            var amarelo = new Color(1f, 0.78f, 0.1f); var preto = new Color(0.1f, 0.1f, 0.12f);
            var r = ITMPowerups.Peca(PrimitiveType.Cube, g, new Vector3(0, 0.45f, 0.4f), new Vector3(3.6f, 0.25f, 4.6f), preto);
            r.transform.localRotation = Quaternion.Euler(-12f, 0f, 0f);
            for (int k = 0; k < 3; k++)
            {
                var s = ITMPowerups.Peca(PrimitiveType.Cube, r.transform, new Vector3(0, 0.6f, -0.3f + k * 0.3f), new Vector3(0.9f, 0.3f, 0.08f), amarelo);
                s.transform.localScale = new Vector3(0.85f, 0.4f, 0.07f);
            }
            // pórtico com a placa
            foreach (float l in new[] { -1f, 1f })
                ITMPowerups.Peca(PrimitiveType.Cylinder, g, new Vector3(l * 2.3f, 2f, -0.5f), new Vector3(0.18f, 2f, 0.18f), Color.white);
            ITMPowerups.Peca(PrimitiveType.Cube, g, new Vector3(0, 4.1f, -0.5f), new Vector3(5f, 1.3f, 0.15f), soTurbo ? new Color(0.85f, 0.12f, 0.1f) : new Color(0.15f, 0.45f, 0.9f));
            var tx = new GameObject("Texto").AddComponent<TextMesh>();
            tx.transform.SetParent(g, false);
            tx.transform.localPosition = new Vector3(0, 4.1f, -0.6f);
            tx.font = ITMUI.Fonte;
            tx.GetComponent<MeshRenderer>().sharedMaterial = ITMUI.Fonte.material;
            tx.text = soTurbo ? "ATALHO · SÓ COM TURBO!" : "SALTA!";
            tx.fontSize = 90; tx.characterSize = 0.045f;
            tx.anchor = TextAnchor.MiddleCenter; tx.alignment = TextAlignment.Center;
            tx.color = Color.white;
        }

        void Terra(Vector3 a, Vector3 b)
        {
            Vector3 d = b - a; d.y = 0f;
            float L = d.magnitude;
            if (L < 0.5f) return;
            var g = ITMPowerups.Peca(PrimitiveType.Cube, transform, Vector3.zero, new Vector3(5f, 0.04f, L + 4f), new Color(0.55f, 0.4f, 0.25f));
            g.transform.SetParent(transform, true);
            g.transform.position = (a + b) * 0.5f + Vector3.up * 0.09f;
            g.transform.rotation = Quaternion.LookRotation(d / L, Vector3.up);
            g.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        }

        // ------------------------------------------------------------ jogo
        void FixedUpdate()
        {
            // rampas: quem lá passa?
            for (int i = 0; i + 1 < pontos.Count; i++)
            {
                int modo = i + 1 < modos.Count ? modos[i + 1] : 0;
                if (modo != 1 && modo != 2) continue;
                Vector3 d = DirRampa(i);
                var rot = Quaternion.LookRotation(d, Vector3.up);
                foreach (var k in ITMPowerups.Karts())
                {
                    if (k == null || k.Rigidbody == null || AVoar(k)) continue;
                    Vector3 l = Quaternion.Inverse(rot) * (k.transform.position - pontos[i]);
                    if (Mathf.Abs(l.x) > 3f || l.z < -3f || l.z > 3.5f || Mathf.Abs(l.y) > 3f) continue;
                    var c = k.GetComponent<ITMConducao>();
                    if (c == null || c.bot) continue;                 // os bots seguem a pista
                    float autAte;
                    if (modo == 2 && !(autorizado.TryGetValue(k, out autAte) && Time.time < autAte)) continue;
                    float v = k.Rigidbody.linearVelocity.magnitude;
                    if (Vector3.Dot(k.Rigidbody.linearVelocity, d) < v * 0.5f) continue;   // tem de ir no sentido da rampa
                    if (modo == 1 && v < c.baseTop * fatorTurbo)
                    {
                        float t;
                        if (!avisado.TryGetValue(k, out t) || Time.time - t > 2.5f)
                        {
                            avisado[k] = Time.time;
                            if (c.jogadorN == 2) ITMMultijogador.Mensagem2("SÓ COM TURBO!");
                            else ITMPista.Mensagem("SÓ COM TURBO!");
                        }
                        continue;
                    }
                    Lancar(k, c, i, Mathf.Max(v, 24f));
                }
            }
            // voos
            for (int i = voos.Count - 1; i >= 0; i--)
            {
                var f = voos[i];
                if (f.k == null) { voos.RemoveAt(i); continue; }
                if (f.k.enabled) f.k.enabled = false;     // o ArcadeKart não mexe na velocidade durante o voo
                var rb = f.k.Rigidbody;
                float s = (Time.time - f.t0) / f.dur;
                if (s >= 1f)
                {
                    f.k.enabled = true;
                    var q = Quaternion.LookRotation(f.dirFim, Vector3.up);
                    rb.rotation = q; f.k.transform.rotation = q;
                    rb.angularVelocity = Vector3.zero;
                    rb.linearVelocity = f.dirFim * f.vel;
                    voos.RemoveAt(i);
                    continue;
                }
                float s2 = Mathf.Min(1f, s + Time.fixedDeltaTime / f.dur);
                Vector3 alvo = Vector3.Lerp(f.a, f.b, s2) + Vector3.up * (4f * f.h * s2 * (1f - s2));
                rb.linearVelocity = (alvo - rb.position) / Time.fixedDeltaTime;
                Vector3 hd = f.b - f.a; hd.y = 0f;
                var rr = Quaternion.LookRotation(Vector3.Slerp(hd.normalized, f.dirFim, s * s), Vector3.up);
                rb.rotation = rr;
                rb.angularVelocity = Vector3.zero;
                if (f.c != null) f.c.voarAte = Time.time + 0.25f;
            }
        }

        bool AVoar(ArcadeKart k)
        {
            for (int i = 0; i < voos.Count; i++) if (voos[i].k == k) return true;
            return false;
        }

        void Lancar(ArcadeKart k, ITMConducao c, int i, float vel)
        {
            Vector3 a = k.Rigidbody.position, b = pontos[i + 1] + Vector3.up * 0.6f;
            Vector3 hz = b - a; hz.y = 0f;
            float dist = hz.magnitude;
            var f = new Voo
            {
                k = k, c = c, a = a, b = b, t0 = Time.time, vel = vel,
                dur = Mathf.Clamp(dist / vel, 0.9f, 2.2f),
                h = 3f + dist * 0.08f + Mathf.Max(0f, b.y - a.y),
                dirFim = DirSeg(i + 1)
            };
            voos.Add(f);
            k.enabled = false;
            autorizado[k] = Time.time + f.dur + 14f;
            if (c.jogadorN > 0)
            {
                if (c.jogadorN == 2) ITMMultijogador.Mensagem2("ATALHO!");
                else ITMPista.Mensagem("ATALHO!");
                ITMSons.Passar();
            }
        }
    }
}
