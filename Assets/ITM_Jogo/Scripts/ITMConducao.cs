using System.Collections.Generic;
using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // Condução ITM (feedback dos testes):
    //  - todos os carros têm a MESMA velocidade máxima (100 km/h); mudam só o estilo
    //    (aceleração, viragem, aderência), para não haver carros "piores";
    //  - viragem progressiva no teclado e DRIFT num botão próprio (SHIFT / RB),
    //    com MINI-TURBO ao largar se o drift durou o suficiente;
    //  - choques entre karts: os dois são empurrados para os lados, mesmo em andamento.
    public class ITMConducao : MonoBehaviour
    {
        public const float VelocidadeMax = 27.8f;   // m/s = 100 km/h

        public static string PerfilJogador = "";      // nome do prefab escolhido no menu

        public ArcadeKart kart;
        public bool bot;
        float driftT, choqueT;
        int nivelMostrado;

        static readonly List<ITMConducao> todos = new List<ITMConducao>();

        // estilo de cada carro: aceleração, viragem, aderência
        struct Perfil { public float acel, viragem, aderencia; public Perfil(float a, float v, float g) { acel = a; viragem = v; aderencia = g; } }

        static Perfil PerfilDe(string nome)
        {
            nome = (nome ?? "").ToLowerInvariant();
            if (nome.Contains("4x4")) return new Perfil(10f, 3.3f, 0.99f);       // pesado e estável
            if (nome.Contains("roadster")) return new Perfil(13f, 3.9f, 0.96f);  // ágil
            if (nome.Contains("muscle")) return new Perfil(12f, 3.4f, 0.92f);    // derrapa mais
            if (nome.Contains("hotrod")) return new Perfil(11.5f, 3.5f, 0.93f);
            if (nome.Contains("tiny")) return new Perfil(14f, 4.1f, 0.97f);      // arranque forte
            if (nome.Contains("hover")) return new Perfil(13.5f, 3.7f, 0.9f);    // flutua
            return new Perfil(12f, 3.7f, 0.96f);                                   // kart clássico
        }

        public static void Aplicar(ArcadeKart k, bool bot)
        {
            if (k == null) return;
            var p = PerfilDe(bot ? "" : PerfilJogador);
            var s = k.baseStats;
            s.TopSpeed = bot ? VelocidadeMax * 0.94f : VelocidadeMax;
            s.Acceleration = p.acel;
            s.AccelerationCurve = 0.8f;
            s.Steer = bot ? 4.2f : p.viragem;
            s.Grip = p.aderencia;
            s.Braking = Mathf.Max(s.Braking, 20f);
            s.ReverseSpeed = 12f;
            s.ReverseAcceleration = Mathf.Max(s.ReverseAcceleration, 5f);
            s.CoastingDrag = 3f;
            k.baseStats = s;
            k.DriftSoBotao = true;
            k.SuavizarViragem = !bot;
            k.DriftAdditionalSteer = 4.5f;
            var c = k.GetComponent<ITMConducao>();
            if (c == null) c = k.gameObject.AddComponent<ITMConducao>();
            c.kart = k; c.bot = bot;
        }

        void OnEnable() { if (!todos.Contains(this)) todos.Add(this); }
        void OnDisable() { todos.Remove(this); }

        public static bool BotaoDrift()
        {
            return Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift) || Input.GetKey(KeyCode.JoystickButton5) || Input.GetKey(KeyCode.JoystickButton4);
        }

        void Update()
        {
            if (kart == null) return;
            if (!bot) kart.DriftButton = BotaoDrift() && !ITMPausa.Pausado;

            // mini-turbo: quanto mais tempo a derrapar, maior (azul > laranja)
            if (kart.IsDrifting) driftT += Time.deltaTime;
            else if (driftT > 0f)
            {
                int nivel = driftT > 1.8f ? 2 : (driftT > 0.8f ? 1 : 0);
                if (nivel > 0)
                {
                    ITMMoeda.Turbo(kart, nivel == 2 ? 7f : 4.5f, nivel == 2 ? 1.1f : 0.7f, "drift");
                    if (!bot) ITMPista.Mensagem(nivel == 2 ? "SUPER MINI-TURBO!" : "MINI-TURBO!");
                }
                driftT = 0f;
            }
        }

        void FixedUpdate()
        {
            if (kart == null || kart.Rigidbody == null) return;
            choqueT -= Time.fixedDeltaTime;
            // choques entre karts (só um dos dois trata cada par)
            foreach (var o in todos)
            {
                if (o == this || o == null || o.kart == null || o.GetInstanceID() < GetInstanceID()) continue;
                Vector3 d = o.kart.transform.position - kart.transform.position;
                if (Mathf.Abs(d.y) > 1.6f) continue;
                d.y = 0f;
                float dist = d.magnitude;
                if (dist > 1.9f || dist < 0.01f) continue;
                Vector3 n = d / dist;
                var ra = kart.Rigidbody; var rb = o.kart.Rigidbody;
                if (rb == null) continue;
                // separa-os (nunca passam um por cima do outro) e troca parte da velocidade na direção do choque
                float entra = 1.9f - dist;
                ra.position -= n * entra * 0.5f;
                rb.position += n * entra * 0.5f;
                float va = Vector3.Dot(ra.velocity, n), vb = Vector3.Dot(rb.velocity, n);
                float rel = va - vb;
                if (rel > 0f)
                {
                    float imp = rel * 0.9f + 2.5f;
                    ra.velocity -= n * imp * 0.6f;
                    rb.velocity += n * imp * 0.6f;
                    if (choqueT <= 0f && (!bot || !o.bot))
                    {
                        choqueT = 0.4f; o.choqueT = 0.4f;
                        ITMSons.Erro();
                    }
                }
                // nunca empurra para cima (era isto que os fazia passar por cima)
                if (ra.velocity.y > 2f) ra.velocity = new Vector3(ra.velocity.x, 2f, ra.velocity.z);
                if (rb.velocity.y > 2f) rb.velocity = new Vector3(rb.velocity.x, 2f, rb.velocity.z);
            }
        }
    }
}
