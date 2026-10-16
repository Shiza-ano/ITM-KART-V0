using UnityEngine;

namespace ITMJogo
{
    // O dirigível com a coroa às voltas por cima da pista.
    public class ITMDirigivel : MonoBehaviour
    {
        public Vector3 centro = new Vector3(-34, 52, 0);
        public float raio = 95f;
        public float graus_por_segundo = 6f;
        float ang;

        void Start() { ang = Random.value * 360f; }

        void Update()
        {
            ang += graus_por_segundo * Time.deltaTime;
            float a = ang * Mathf.Deg2Rad;
            var p = centro + new Vector3(Mathf.Cos(a) * raio, Mathf.Sin(Time.time * 0.5f) * 1.5f, Mathf.Sin(a) * raio);
            // direção do movimento (tangente ao círculo)
            var dir = new Vector3(-Mathf.Sin(a), 0f, Mathf.Cos(a));
            transform.SetPositionAndRotation(p, Quaternion.LookRotation(dir, Vector3.up) * Quaternion.Euler(0, 0, Mathf.Sin(Time.time * 0.7f) * 2f));
        }
    }
}
