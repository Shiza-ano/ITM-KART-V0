using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // Pastel de nata teleguiado: persegue o kart que vai à frente de quem o lançou.
    public class ITMNata : MonoBehaviour
    {
        public ArcadeKart dono, alvo;
        float vida = 9f;
        Vector3 dir;

        // REMAKE: nata para TRÁS (persegue o kart de trás)
        public static void LancarTras(ArcadeKart k)
        {
            ArcadeKart atras = null;
            if (ITMPista.Atual != null) { var cl = ITMPista.Atual.Classificacao(); int i = cl.IndexOf(k); if (i >= 0 && i + 1 < cl.Count) atras = cl[i + 1]; }
            Lancar(k);
            ITMNata ultima = null; foreach (var n in Object.FindObjectsByType<ITMNata>(FindObjectsSortMode.InstanceID)) if (n.dono == k && n.vida > 8.9f) ultima = n;
            if (ultima == null) return;
            ultima.alvo = atras; ultima.dir = -k.transform.forward;
            ultima.transform.position = k.transform.position - k.transform.forward * 2.4f + Vector3.up * 0.7f;
        }

        // REMAKE (FORNADA do Mourão): nata para um alvo escolhido, a sair com um ângulo (graus) para os lados
        public static void LancarPara(ArcadeKart k, ArcadeKart alvo, float angulo)
        {
            Lancar(k);
            var ns = Object.FindObjectsByType<ITMNata>(FindObjectsSortMode.InstanceID);
            ITMNata ultima = null; foreach (var n in ns) if (n.dono == k && n.vida > 8.9f) ultima = n;
            if (ultima == null) return;
            ultima.alvo = alvo; ultima.dir = Quaternion.Euler(0, angulo, 0) * k.transform.forward;
            ultima.transform.position += ultima.dir * 0.8f;
        }

        public static void Lancar(ArcadeKart k)
        {
            if (ITMPowerups.ParaTras) { ITMPowerups.ParaTras = false; LancarTras(k); return; }
            ArcadeKart alvo = null;
            if (ITMPista.Atual != null)
            {
                var cl = ITMPista.Atual.Classificacao();
                int i = cl.IndexOf(k);
                if (i > 0) alvo = cl[i - 1];
                else if (cl.Count > 1 && i == 0) alvo = cl[1];   // V2.1j: em 1.º, vai atrás do 2.º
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
                if (d.magnitude < 2.4f)
                {
                    var it = alvo.GetComponent<ITMItens>();
                    if (it != null) it.Atingido(dono, "nata");
                    Destroy(gameObject);
                    return;
                }
                dir = Vector3.Slerp(dir, d.normalized, Time.deltaTime * 7f);
            }
            // V2.1j: ia a 32 m/s (115 km/h) e os karts andam a 140+: nunca apanhava ninguém. Agora vai sempre 25 m/s mais
            // rápido do que o alvo (mínimo 55 m/s ≈ 200 km/h) e acelera ao fim de 1 s
            float va = alvo != null && alvo.Rigidbody != null ? alvo.Rigidbody.linearVelocity.magnitude : 0f;
            float vel = Mathf.Max(55f, va + 25f) * (vida < 8f ? 1.15f : 1f);
            transform.position = p + dir * vel * Time.deltaTime;
            // segue o chão
            RaycastHit hit;
            if (Physics.Raycast(transform.position + Vector3.up * 3f, Vector3.down, out hit, 8f, ~0, QueryTriggerInteraction.Ignore))
                transform.position = new Vector3(transform.position.x, Mathf.Lerp(transform.position.y, hit.point.y + 0.7f, Time.deltaTime * 10f), transform.position.z);
            transform.Rotate(0, 720f * Time.deltaTime, 0, Space.World);
        }
    }
}
