using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // v0.9q ADERÊNCIA (feedback do teste: "nenhum kart gruda nas curvas" e "os karts andam muito de lado, os bots
    // sobretudo"):
    //  - no chão e sem derrapar, a velocidade de LADO desaparece depressa (o kart vai para onde aponta);
    //    os bots têm aderência mais forte (andavam de lado em vez de frente);
    //  - nas CURVAS INCLINADAS: a parte da gravidade que puxa o kart para o lado de baixo é anulada e há uma força a
    //    colar o kart à estrada (como nas pistas do Angry Birds Go);
    //  - as RODAS do modelo rodam com a velocidade (peças com "roda"/"pneu"/"wheel" no nome).
    [DefaultExecutionOrder(50)]
    public class ITMAderencia : MonoBehaviour
    {
        public bool bot;
        ArcadeKart k; Rigidbody rb;
        Transform[] rodas; float[] raios; float giro;

        public static void Por(ArcadeKart k, bool bot)
        {
            if (k == null) return;
            var a = k.GetComponent<ITMAderencia>() ?? k.gameObject.AddComponent<ITMAderencia>();
            a.bot = bot;
        }

        void Start()
        {
            k = GetComponent<ArcadeKart>(); rb = GetComponent<Rigidbody>();
            Invoke(nameof(AcharRodas), 0.5f);   // o modelo do kart é posto depois
        }

        void AcharRodas()
        {
            var l = new System.Collections.Generic.List<Transform>();
            foreach (var t in GetComponentsInChildren<Transform>(true))
            {
                string n = t.name.ToLowerInvariant();
                if (t.GetComponent<Renderer>() == null) continue;
                if ((n.Contains("roda") || n.Contains("pneu") || n.Contains("wheel") || n.Contains("tyre") || n.Contains("tire")) && !n.Contains("volante") && !n.Contains("steer")) l.Add(t);
            }
            rodas = l.ToArray(); raios = new float[rodas.Length];
            for (int i = 0; i < rodas.Length; i++)
            {
                var r = rodas[i].GetComponent<Renderer>();
                raios[i] = Mathf.Max(0.12f, r.bounds.size.y * 0.5f);
            }
        }

        void FixedUpdate()
        {
            if (k == null || rb == null || rb.isKinematic) return;
            if (k.GroundPercent <= 0f) return;
            float dt = Time.fixedDeltaTime;
            // normal do chão debaixo do kart
            Vector3 n = Vector3.up;
            RaycastHit h;
            if (Physics.Raycast(transform.position + transform.up * 0.3f, -transform.up, out h, 2.2f, ~(1 << 2), QueryTriggerInteraction.Ignore)) n = h.normal;
            Vector3 dir = Vector3.ProjectOnPlane(transform.right, n).normalized;
            // 1) curvas inclinadas: tira a gravidade "de lado" e cola à estrada
            float incl = Vector3.Angle(n, Vector3.up);
            if (incl > 6f && incl < 50f)
            {
                Vector3 g = Physics.gravity;
                rb.AddForce(-dir * Vector3.Dot(g, dir), ForceMode.Acceleration);
                rb.AddForce(-n * Mathf.Lerp(4f, 14f, Mathf.InverseLerp(6f, 35f, incl)), ForceMode.Acceleration);
            }
            // 2) menos deslize de lado (só sem derrapar: o drift continua a escorregar como deve)
            if (!k.IsDrifting)
            {
                Vector3 v = rb.velocity;
                float lat = Vector3.Dot(v, dir);
                float forca = bot ? 7f : 4f;
                rb.velocity = v - dir * lat * (1f - Mathf.Exp(-forca * dt));
            }
        }

        void Update()
        {
            if (rodas == null || rb == null) return;
            float v = Vector3.Dot(rb.velocity, transform.forward);
            for (int i = 0; i < rodas.Length; i++)
            {
                if (rodas[i] == null) continue;
                float graus = v / (2f * Mathf.PI * raios[i]) * 360f * Time.deltaTime;
                rodas[i].Rotate(graus, 0f, 0f, Space.Self);
            }
        }
    }
}
