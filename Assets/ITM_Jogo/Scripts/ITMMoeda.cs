using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // Moeda dourada a rodar. Quem lhe toca ganha um pequeno turbo; o jogador soma-a ao contador.
    // Volta a aparecer passados alguns segundos.
    public class ITMMoeda : MonoBehaviour
    {
        public float velocidadeRodar = 180f;
        public float reaparecer = 6f;
        public float turboVelocidade = 3f;
        public float turboTempo = 1.2f;

        Renderer[] rends;
        Collider col;
        float escondidaT;
        Vector3 basePos;
        float fase;

        void Awake()
        {
            rends = GetComponentsInChildren<Renderer>();
            col = GetComponent<Collider>();
            basePos = transform.position;
            fase = Random.value * 6f;
        }

        void Update()
        {
            transform.Rotate(0f, velocidadeRodar * Time.deltaTime, 0f, Space.World);
            transform.position = basePos + Vector3.up * Mathf.Sin(Time.time * 3f + fase) * 0.15f;
            if (escondidaT > 0f)
            {
                escondidaT -= Time.deltaTime;
                if (escondidaT <= 0f) Mostrar(true);
            }
        }

        void Mostrar(bool m)
        {
            foreach (var r in rends) r.enabled = m;
            if (col) col.enabled = m;
        }

        void OnTriggerEnter(Collider other)
        {
            if (escondidaT > 0f) return;
            var k = other.GetComponentInParent<ArcadeKart>();
            if (k == null) return;
            Turbo(k, turboVelocidade, turboTempo, "moeda");
            ITMPista.ApanhouMoeda(k, 1);
            Mostrar(false);
            escondidaT = reaparecer;
        }

        // Turbo temporário usando o sistema de power-ups do ArcadeKart.
        public static void Turbo(ArcadeKart k, float velocidade, float tempo, string id)
        {
            k.AddPowerup(new ArcadeKart.StatPowerup
            {
                PowerUpID = id,
                MaxTime = tempo,
                modifiers = new ArcadeKart.Stats { TopSpeed = velocidade, Acceleration = velocidade * 1.5f }
            });
            var rb = k.Rigidbody;
            if (rb != null) rb.AddForce(k.transform.forward * velocidade * 0.6f, ForceMode.VelocityChange);
        }
    }
}
