using UnityEngine;

namespace ITMJogo
{
    // v0.9r: faz uma peça rodar à volta do seu eixo da frente (a broca do Broca LENDA). Num kart, roda mais depressa
    // quanto mais depressa o kart anda.
    public class ITMGirar : MonoBehaviour
    {
        public float grausPorSegundo = 540f;
        public Vector3 eixo = Vector3.forward;
        Rigidbody rb;

        void Start() { rb = GetComponentInParent<Rigidbody>(); }

        void Update()
        {
            float k = 1f;
            if (rb != null) k = 1f + Mathf.Clamp(rb.linearVelocity.magnitude / 12f, 0f, 2.5f);
            transform.Rotate(eixo * grausPorSegundo * k * Time.deltaTime, Space.Self);
        }
    }
}
