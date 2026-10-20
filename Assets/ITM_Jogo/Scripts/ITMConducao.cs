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

        public static string PerfilJogador = "";      // chave|prefab do kart escolhido no menu
        public static string PerfilJogador2 = "";     // o mesmo para o jogador 2 (ecrã dividido)
        public int jogadorN = 1;

        public ArcadeKart kart;
        public bool bot;
        float driftT, choqueT;
        int nivelMostrado;

        static readonly List<ITMConducao> todos = new List<ITMConducao>();

        // cada carro: velocidade máxima (km/h, mínimo 100), aceleração, viragem, aderência
        public struct Perfil
        {
            public float kmh, acel, viragem, aderencia;
            public Perfil(float k, float a, float v, float g) { kmh = k; acel = a; viragem = v; aderencia = g; }
        }

        public static Perfil PerfilDe(string chave)
        {
            string n = (chave ?? "").ToLowerInvariant();
            // carros especiais ITM
            if (n.Contains("esp:furia")) return new Perfil(120f, 13f, 3.6f, 0.95f);
            if (n.Contains("esp:tacho")) return new Perfil(100f, 11.5f, 3.9f, 0.99f);
            if (n.Contains("esp:foguete")) return new Perfil(125f, 14f, 3.4f, 0.94f);
            if (n.Contains("esp:jdm09")) return new Perfil(115f, 12.5f, 3.8f, 0.9f);
            if (n.Contains("esp:hotdog")) return new Perfil(108f, 12f, 3.8f, 0.96f);
            if (n.Contains("esp:fusca")) return new Perfil(104f, 14f, 4.1f, 0.97f);
            if (n.Contains("esp:bolha")) return new Perfil(110f, 15f, 4f, 0.93f);
            if (n.Contains("esp:chuveiro")) return new Perfil(102f, 12f, 3.9f, 0.97f);
            if (n.Contains("esp:tanque")) return new Perfil(100f, 10f, 3.3f, 1f);
            if (n.Contains("itm:")) return new Perfil(108f, 12.5f, 3.8f, 0.96f);   // karts ITM (cores)
            // karts que vieram com o Karting
            if (n.Contains("4x4")) return new Perfil(102f, 10f, 3.3f, 0.99f);
            if (n.Contains("roadster")) return new Perfil(112f, 13f, 3.9f, 0.96f);
            if (n.Contains("muscle")) return new Perfil(116f, 12f, 3.4f, 0.92f);
            if (n.Contains("hotrod")) return new Perfil(114f, 11.5f, 3.5f, 0.93f);
            if (n.Contains("tiny")) return new Perfil(104f, 15f, 4.1f, 0.97f);
            if (n.Contains("hover")) return new Perfil(118f, 13.5f, 3.7f, 0.9f);
            return new Perfil(105f, 12f, 3.7f, 0.96f);                               // kart clássico
        }

        public static void Aplicar(ArcadeKart k, bool bot)
        {
            if (k == null) return;
            bool j2 = k.GetComponent<ITMJogador2>() != null;
            var p = bot ? new Perfil(ITMDificuldade.KmhBots, ITMDificuldade.AcelBots, ITMDificuldade.ViragemBots, 0.96f) : PerfilDe(j2 ? PerfilJogador2 : PerfilJogador);
            var s = k.baseStats;
            s.TopSpeed = p.kmh / 3.6f;
            s.Acceleration = p.acel;
            s.AccelerationCurve = 0.8f;
            s.Steer = p.viragem;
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
            c.kart = k; c.bot = bot; c.jogadorN = j2 ? 2 : 1;
        }

        void OnEnable() { if (!todos.Contains(this)) todos.Add(this); }
        void OnDisable() { todos.Remove(this); }

        public static bool BotaoDrift(int jogador = 1)
        {
            if (jogador == 2) return Input.GetKey(KeyCode.RightShift);
            if (ITMMultijogador.Ativo) return Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.JoystickButton5) || Input.GetKey(KeyCode.JoystickButton4);
            return Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift) || Input.GetKey(KeyCode.JoystickButton5) || Input.GetKey(KeyCode.JoystickButton4);
        }

        void Update()
        {
            if (kart == null) return;
            if (!bot) kart.DriftButton = BotaoDrift(jogadorN) && !ITMPausa.Pausado;

            // mini-turbo: quanto mais tempo a derrapar, maior (azul > laranja)
            if (kart.IsDrifting) driftT += Time.deltaTime;
            else if (driftT > 0f)
            {
                int nivel = driftT > 1.8f ? 2 : (driftT > 0.8f ? 1 : 0);
                if (nivel > 0)
                {
                    ITMMoeda.Turbo(kart, nivel == 2 ? 7f : 4.5f, nivel == 2 ? 1.1f : 0.7f, "drift");
                    string t = nivel == 2 ? "SUPER MINI-TURBO!" : "MINI-TURBO!";
                    if (!bot) { if (jogadorN == 2) ITMMultijogador.Mensagem2(t); else ITMPista.Mensagem(t); }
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
