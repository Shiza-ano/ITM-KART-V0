using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // Bola gigante (mapa do Colégio): rola de um lado ao outro da pista (eixo x local do objeto),
    // como no campo de futebol / no pavilhão. Quem leva com ela dá um pião e é empurrado.
    // Criada pelo construtor dos mapas (tipo "bola_gigante"): Rigidbody cinemático + SphereCollider.
    [RequireComponent(typeof(Rigidbody))]
    public class ITMBolaGigante : MonoBehaviour
    {
        public float amplitude = 9f;     // metros para cada lado
        public float periodo = 4f;       // segundos de uma ida e volta
        public float fase;               // 0..1
        public Transform visual;         // a esfera que roda (filho)
        Vector3 origem, eixo;
        Rigidbody rb;
        float raio = 1f, ultimoX;

        void Start()
        {
            rb = GetComponent<Rigidbody>();
            rb.isKinematic = true;
            rb.interpolation = RigidbodyInterpolation.Interpolate;
            origem = transform.position;
            eixo = transform.right; eixo.y = 0f; eixo.Normalize();
            var sc = GetComponent<SphereCollider>();
            if (sc != null) raio = sc.radius * transform.lossyScale.x;
            ultimoX = Desvio(0f);
            // 22/12: a bola própria do mapa (raio 1 no ficheiro ob_<mapa>_r)
            if (visual != null)
            {
                var molde = new GameObject("BolaModelo").transform; molde.SetParent(visual, false);
                float e = 1f; var mf = visual.GetComponent<MeshFilter>(); if (mf != null && mf.sharedMesh != null) e = mf.sharedMesh.bounds.extents.y;
                if (ITMObstaculo.Modelo(molde, 'r', e)) { var rr = visual.GetComponent<Renderer>(); if (rr != null) rr.enabled = false; }
                else Destroy(molde.gameObject);
            }
        }

        float Desvio(float t)
        {
            // ida e volta suave (pára um instante em cada lado: dá para ler o padrão e passar)
            float k = Mathf.Sin((t / Mathf.Max(0.5f, periodo) + fase) * Mathf.PI * 2f);
            return amplitude * Mathf.Sign(k) * Mathf.Pow(Mathf.Abs(k), 0.75f);
        }

        void FixedUpdate()
        {
            float x = Desvio(Time.time);
            rb.MovePosition(origem + eixo * x);
            if (visual != null && raio > 0.01f)
            {
                float rodou = (x - ultimoX) / raio * Mathf.Rad2Deg;
                visual.Rotate(Vector3.Cross(Vector3.up, eixo), -rodou, Space.World);
            }
            // V2.1s: som da bola a rolar sempre que arranca para o outro lado
            float dir = Mathf.Sign(x - ultimoX);
            if (Mathf.Abs(x - ultimoX) > 0.001f && dir != ultimaDir) { ultimaDir = dir; ITMSons.Obstaculo("bola", transform.position, 0.9f); }
            ultimoX = x;
        }
        float ultimaDir;

        float ultimoToque;
        void OnCollisionEnter(Collision c)
        {
            var k = c.collider.GetComponentInParent<ArcadeKart>();
            if (k == null || Time.time - ultimoToque < 0.3f) return;
            ultimoToque = Time.time;
            var it = k.GetComponent<ITMItens>();
            if (it != null && it.Protegido) return;
            ITMPowerups.Atingir(k, null, "bola_gigante");
            if (k.Rigidbody != null)
            {
                // V2.1o: empurra para o lado mas guarda metade da velocidade para a frente (antes ficava a 0 km/h no meio da estrada)
                Vector3 empurra = k.transform.position - transform.position; empurra.y = 0f;
                Vector3 frente = Vector3.Project(k.Rigidbody.linearVelocity, k.transform.forward); frente.y = 0f;
                k.Rigidbody.linearVelocity = frente * 0.5f + empurra.normalized * 6f + Vector3.up * 3f;
            }
            if (ITMPista.EJogador(k)) ITMPista.Mensagem("BOLADA!");
        }
    }
}
