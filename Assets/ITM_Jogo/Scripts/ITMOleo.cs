using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // Mancha de óleo largada atrás do kart.
    public class ITMOleo : MonoBehaviour
    {
        public ArcadeKart dono;
        float vida = 30f, criado;

        public static void Largar(ArcadeKart k)
        {
            Vector3 p = k.transform.position - k.transform.forward * 2.6f + Vector3.up * 2f;
            RaycastHit hit;
            if (Physics.Raycast(p, Vector3.down, out hit, 6f, ~0, QueryTriggerInteraction.Ignore)) p = hit.point + hit.normal * 0.03f;
            else p.y -= 1.9f;
            var go = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            go.name = "Oleo";
            go.layer = 2;
            Destroy(go.GetComponent<Collider>());
            go.transform.position = p;
            go.transform.localScale = new Vector3(2.6f, 0.02f, 2.6f);
            go.GetComponent<Renderer>().sharedMaterial = ITMKarts.Mat(new Color(0.05f, 0.05f, 0.07f), 0.95f);
            var sc = go.AddComponent<SphereCollider>();
            sc.isTrigger = true;
            sc.radius = 0.5f;
            sc.center = Vector3.zero;
            var o = go.AddComponent<ITMOleo>();
            o.dono = k;
            o.criado = Time.time;
        }

        void Update()
        {
            vida -= Time.deltaTime;
            if (vida <= 0f) Destroy(gameObject);
        }

        void OnTriggerEnter(Collider c)
        {
            var k = c.GetComponentInParent<ArcadeKart>();
            if (k == null || (k == dono && Time.time - criado < 1.5f)) return;
            var it = k.GetComponent<ITMItens>();
            if (it != null) it.Atingido();
            Destroy(gameObject);
        }
    }
}
