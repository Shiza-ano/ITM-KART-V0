using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // v0.6.4: a câmara não entra dentro dos edifícios. Ex.: Colégio, entrada do pavilhão ("setor D"): a grande velocidade
    // a câmara ficava para trás, ao lado da porta, DENTRO da parede, e não se via nada. Corre depois do Cinemachine:
    // se houver uma parede (camada "ambiente") entre o kart e a câmara, a câmara chega-se à frente.
    [DefaultExecutionOrder(10000)]
    public class ITMCamaraColisao : MonoBehaviour
    {
        public ArcadeKart kart;
        const int Mascara = 1 << 10;   // paredes e edifícios com colisor (camada Ambiente dos mapas)
        static readonly RaycastHit[] hits = new RaycastHit[8];

        public static void Ligar(Camera c, ArcadeKart k)
        {
            if (c == null || k == null) return;
            var cc = c.GetComponent<ITMCamaraColisao>();
            if (cc == null) cc = c.gameObject.AddComponent<ITMCamaraColisao>();
            cc.kart = k;
        }

        void LateUpdate()
        {
            if (kart == null) return;
            Vector3 alvo = kart.transform.position + Vector3.up * 1.6f;
            Vector3 cam = transform.position;
            Vector3 d = cam - alvo;
            float dist = d.magnitude;
            if (dist < 0.5f) return;
            d /= dist;
            int n = Physics.SphereCastNonAlloc(alvo, 0.35f, d, hits, dist + 0.3f, Mascara, QueryTriggerInteraction.Ignore);
            float perto = dist;
            for (int i = 0; i < n; i++)
            {
                if (hits[i].collider == null || hits[i].distance <= 0f) continue;   // começou dentro: ignora
                if (hits[i].collider.GetComponentInParent<ArcadeKart>() != null) continue;
                perto = Mathf.Min(perto, hits[i].distance - 0.25f);
            }
            if (perto < dist) transform.position = alvo + d * Mathf.Max(1.2f, perto);
        }
    }
}
