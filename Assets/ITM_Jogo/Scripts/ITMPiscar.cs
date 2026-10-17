using UnityEngine;

namespace ITMJogo
{
    // Luz avariada: pisca de forma irregular (pizzaria abandonada).
    [RequireComponent(typeof(Light))]
    public class ITMPiscar : MonoBehaviour
    {
        public float intensidade = 2f;
        Light luz; float proxima, fase;

        void Start() { luz = GetComponent<Light>(); fase = Random.value * 100f; }

        void Update()
        {
            if (Time.time > proxima)
            {
                // a maior parte do tempo acesa, de vez em quando uma rajada de falhas
                bool falha = Random.value < 0.35f;
                luz.intensity = falha ? intensidade * Random.Range(0f, 0.3f) : intensidade * Random.Range(0.85f, 1.05f);
                proxima = Time.time + (falha ? Random.Range(0.03f, 0.12f) : Random.Range(0.2f, 2.5f));
            }
        }
    }
}
