using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // Pastel de nata teleguiado: persegue o kart que vai à frente de quem o lançou.
    public class ITMNata : MonoBehaviour
    {
        public ArcadeKart dono, alvo;
        float vida = 7f;
        Vector3 dir;

        public static void Lancar(ArcadeKart k)
        {
            ArcadeKart alvo = null;
            if (ITMPista.Atual != null)
            {
                var cl = ITMPista.Atual.Classificacao();
                int i = cl.IndexOf(k);
                if (i > 0) alvo = cl[i - 1];
            }
            var go = new GameObject("Nata");
            go.transform.position = k.transform.position + k.transform.forward * 2.2f + Vector3.up * 0.7f;
            var massa = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            Destroy(massa.GetComponent<Collider>());
            massa.transform.SetParent(go.transform, false);
            massa.transform.localScale = new Vector3(0.9f, 0.18f, 0.9f);
            massa.GetComponent<Renderer>().sharedMaterial = ITMKarts.Mat(new Color(0.77f, 0.5f, 0.18f), 0.3f);
            var creme = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            Destroy(creme.GetComponent<Collider>());
            creme.transform.SetParent(go.transform, false);
            creme.transform.localPosition = new Vector3(0, 0.1f, 0);
            creme.transform.localScale = new Vector3(0.72f, 0.1f, 0.72f);
            creme.GetComponent<Renderer>().sharedMaterial = ITMKarts.Mat(new Color(1f, 0.84f, 0.35f), 0.5f);
            for (int q = 0; q < 4; q++)
            {
                var tost = GameObject.CreatePrimitive(PrimitiveType.Sphere);
                Destroy(tost.GetComponent<Collider>());
                tost.transform.SetParent(go.transform, false);
                tost.transform.localPosition = new Vector3(Random.Range(-0.22f, 0.22f), 0.2f, Random.Range(-0.22f, 0.22f));
                tost.transform.localScale = new Vector3(0.14f, 0.04f, 0.14f);
                tost.GetComponent<Renderer>().sharedMaterial = ITMKarts.Mat(new Color(0.4f, 0.2f, 0.07f), 0.3f);
            }
            var n = go.AddComponent<ITMNata>();
            n.dono = k; n.alvo = alvo;
            n.dir = k.transform.forward;
        }

        void Update()
        {
            vida -= Time.deltaTime;
            if (vida <= 0f) { Destroy(gameObject); return; }
            Vector3 p = transform.position;
            if (alvo != null)
            {
                Vector3 d = (alvo.transform.position + Vector3.up * 0.6f) - p;
                if (d.magnitude < 1.6f)
                {
                    var it = alvo.GetComponent<ITMItens>();
                    if (it != null) it.Atingido(dono, "nata");
                    Destroy(gameObject);
                    return;
                }
                dir = Vector3.Slerp(dir, d.normalized, Time.deltaTime * 4f);
            }
            transform.position = p + dir * 32f * Time.deltaTime;
            // segue o chão
            RaycastHit hit;
            if (Physics.Raycast(transform.position + Vector3.up * 3f, Vector3.down, out hit, 8f, ~0, QueryTriggerInteraction.Ignore))
                transform.position = new Vector3(transform.position.x, Mathf.Lerp(transform.position.y, hit.point.y + 0.7f, Time.deltaTime * 10f), transform.position.z);
            transform.Rotate(0, 720f * Time.deltaTime, 0, Space.World);
        }
    }
}
