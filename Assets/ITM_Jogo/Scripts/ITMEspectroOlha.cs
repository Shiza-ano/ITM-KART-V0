using UnityEngine;

namespace ITMJogo
{
    // 21/12/2026: a cabeça do Espectro gigante (mapas do Espectro) vira-se devagar para a câmara do jogador e respira:
    // "ele está sempre a ver".
    public class ITMEspectroOlha : MonoBehaviour
    {
        Quaternion base0; Vector3 pos0;
        void Start() { base0 = transform.localRotation; pos0 = transform.localPosition; }
        void Update()
        {
            var c = Camera.main;
            if (c != null)
            {
                var d = c.transform.position - transform.position;
                if (d.sqrMagnitude > 1f) transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(d), Time.deltaTime * 0.8f);
            }
            transform.localPosition = pos0 + Vector3.up * Mathf.Sin(Time.time * 0.6f) * pos0.y * 0.01f;
        }
    }
}
