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
            InvokeRepeating(nameof(AcharRodas), 0.5f, 1.5f);   // o modelo do kart é posto depois (e pode mudar)
        }

        int assinatura = -1;
        void AcharRodas()
        {
            // só refaz a lista quando o modelo muda
            int sig = transform.GetComponentsInChildren<Renderer>(true).Length;
            if (sig == assinatura && rodas != null) return;
            assinatura = sig;
            // as rodas que já rodam com o kart (eixos RodaITM e as rodas do KartAnimation) ficam de fora: não rodar a dobrar
            var jaRodam = new System.Collections.Generic.HashSet<Transform>();
            var anim = GetComponentInChildren<KartGame.KartSystems.KartAnimation>();
            if (anim != null)
                foreach (var w in new[] { anim.frontLeftWheel, anim.frontRightWheel, anim.rearLeftWheel, anim.rearRightWheel })
                    if (w != null && w.wheelTransform != null) jaRodam.Add(w.wheelTransform);
            var l = new System.Collections.Generic.List<Transform>();
            foreach (var t in GetComponentsInChildren<Transform>(true))
            {
                string n = t.name.ToLowerInvariant();
                if (t.GetComponent<Renderer>() == null) continue;
                if (!((n.Contains("roda") || n.Contains("pneu") || n.Contains("wheel") || n.Contains("tyre") || n.Contains("tire")) && !n.Contains("volante") && !n.Contains("steer"))) continue;
                bool dentro = false;
                for (var a = t; a != null && a != transform; a = a.parent)
                    if (jaRodam.Contains(a) || (a != t && a.name.Contains("RodaITM"))) { dentro = true; break; }
                if (!dentro) l.Add(t);
            }
            rodas = l.ToArray(); raios = new float[rodas.Length];
            for (int i = 0; i < rodas.Length; i++)
            {
                var r = rodas[i].GetComponent<Renderer>();
                raios[i] = Mathf.Max(0.12f, r.bounds.size.y * 0.5f);
            }
        }

        // v0.9r SEGUIR A PISTA (feedback: "nas pistas inclinadas, com velocidade, saltas como se fosse uma rampa").
        // Técnica do "snap to ground" (Catlike Coding, Surface Contact) + gravidade pela normal (Mario Kart 8 /
        // Ishaan35): se o kart acabou de sair de uma estrada INCLINADA DE LADO e há estrada logo abaixo (até 3 m),
        // a velocidade que o leva para fora da estrada é dobrada para o plano dela (a rapidez fica igual) e uma força
        // puxa-o de volta. Rampas e lombas (inclinadas para a FRENTE) não são mexidas: os saltos continuam.
        // Na estrada inclinada há ainda "downforce" ~ v² (como um carro de corrida): cola mais quanto mais depressa,
        // mas um toque forte (TNT, choque, lomba) ainda o levanta — não fica 100% grudado.
        const float SnapDist = 3.0f, SnapTempo = 0.4f;
        Vector3 nChao = Vector3.up; float tChao = -10f, latChao, frenteChao;
        int mascara = (1 << 9) | (1 << 11);   // chão e estrada (as camadas do construtor), nunca o próprio kart

        void Inclinacoes(Vector3 n, Vector3 v, out float lat, out float frente)
        {
            Vector3 f = Vector3.ProjectOnPlane(v.sqrMagnitude > 1f ? v : transform.forward, Vector3.up);
            if (f.sqrMagnitude < 1e-4f) f = Vector3.forward;
            f.Normalize();
            Vector3 dir = Vector3.Cross(Vector3.up, f);
            lat = Mathf.Asin(Mathf.Clamp(Mathf.Abs(Vector3.Dot(n, dir)), 0f, 1f)) * Mathf.Rad2Deg;
            frente = Mathf.Asin(Mathf.Clamp(Mathf.Abs(Vector3.Dot(n, f)), 0f, 1f)) * Mathf.Rad2Deg;
        }

        void FixedUpdate()
        {
            if (k == null || rb == null || rb.isKinematic) return;
            float dt = Time.fixedDeltaTime;
            Vector3 v = rb.velocity;
            RaycastHit h;
            if (k.GroundPercent <= 0f)
            {
                ColarNoAr(v, dt);
                return;
            }
            // normal do chão debaixo do kart
            Vector3 n = Vector3.up;
            if (Physics.Raycast(transform.position + transform.up * 0.3f, -transform.up, out h, 2.2f, mascara, QueryTriggerInteraction.Ignore)) n = h.normal;
            float lat, frente; Inclinacoes(n, v, out lat, out frente);
            nChao = n; tChao = Time.time; latChao = lat; frenteChao = frente;
            Vector3 dir = Vector3.ProjectOnPlane(transform.right, n).normalized;
            // 1) curvas inclinadas: tira a gravidade "de lado", cola à estrada e ganha downforce com a velocidade
            float incl = Vector3.Angle(n, Vector3.up);
            if (incl > 5f && incl < 55f)
            {
                Vector3 g = Physics.gravity;
                rb.AddForce(-dir * Vector3.Dot(g, dir), ForceMode.Acceleration);
                float baixo = Mathf.Lerp(4f, 14f, Mathf.InverseLerp(5f, 35f, incl)) + Mathf.Min(0.012f * v.sqrMagnitude, 22f);
                rb.AddForce(-n * baixo, ForceMode.Acceleration);
                // não deixa a estrada inclinada "atirar" o kart para cima: até 1.5 m/s de saída é normal (lombas)
                if (lat > 4f && frente < 8f)
                {
                    float sai = Vector3.Dot(v, n);
                    if (sai > 1.5f) { v -= n * (sai - 1.5f); rb.velocity = v; }
                }
            }
            // 2) menos deslize de lado (só sem derrapar: o drift continua a escorregar como deve)
            if (!k.IsDrifting)
            {
                float latv = Vector3.Dot(v, dir);
                float forca = bot ? 7f : 4f;
                rb.velocity = v - dir * latv * (1f - Mathf.Exp(-forca * dt));
            }
        }

        // no ar logo depois de uma curva inclinada: procura a estrada abaixo e "dobra" o kart para ela
        void ColarNoAr(Vector3 v, float dt)
        {
            if (Time.time - tChao > SnapTempo) return;
            if (frenteChao > 7f) return;                // saiu de uma rampa/lomba: é um salto a sério
            RaycastHit h;
            Vector3 o = transform.position + nChao * 0.4f;
            bool ok = Physics.Raycast(o, -nChao, out h, SnapDist + 0.4f, mascara, QueryTriggerInteraction.Ignore)
                   || Physics.Raycast(transform.position + Vector3.up * 0.4f, Vector3.down, out h, SnapDist + 0.4f, mascara, QueryTriggerInteraction.Ignore);
            if (!ok) return;
            Vector3 hn = h.normal;
            float incl = Vector3.Angle(hn, Vector3.up);
            if (incl > 55f) return;                     // parede/muro: não cola
            float lat, frente; Inclinacoes(hn, v, out lat, out frente);
            if (latChao < 4f && lat < 4f) return;       // nem vinha nem vai para estrada inclinada de lado
            if (frente > 10f) return;
            float vel = v.magnitude;
            float sai = Vector3.Dot(v, hn);
            if (sai > 0f && vel > 0.1f)
            {
                v = (v - hn * sai).normalized * vel;    // mesma rapidez, agora ao longo da estrada
                rb.velocity = v;
            }
            // puxa de volta (mais forte quanto mais longe), e endireita o kart com a estrada
            float perto = Mathf.InverseLerp(SnapDist, 0.3f, h.distance - 0.4f);
            rb.AddForce(-hn * Mathf.Lerp(45f, 20f, perto), ForceMode.Acceleration);
            Quaternion alvo = Quaternion.FromToRotation(transform.up, hn) * rb.rotation;
            rb.MoveRotation(Quaternion.Slerp(rb.rotation, alvo, 1f - Mathf.Exp(-10f * dt)));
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
