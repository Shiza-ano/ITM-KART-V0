using UnityEngine;

namespace ITMJogo
{
    // Balanço suave (barcos no rio).
    public class ITMBalanco : MonoBehaviour
    {
        public float amplitude = 0.15f, inclinacao = 2.5f, velocidade = 0.8f;
        Vector3 origem; Quaternion rot0; float fase;

        void Start() { origem = transform.localPosition; rot0 = transform.localRotation; fase = Random.value * 10f; }

        void Update()
        {
            float t = Time.time * velocidade + fase;
            transform.localPosition = origem + Vector3.up * Mathf.Sin(t) * amplitude;
            transform.localRotation = rot0 * Quaternion.Euler(Mathf.Sin(t * 0.7f) * inclinacao * 0.5f, 0f, Mathf.Sin(t * 1.1f) * inclinacao);
        }
    }
}
