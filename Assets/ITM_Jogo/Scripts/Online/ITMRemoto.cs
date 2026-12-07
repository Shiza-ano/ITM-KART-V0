using System.Collections.Generic;
using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // V2.2 ONLINE: o kart de um AMIGO (conduzido no PC dele). Não tem física própria nem IA: segue as posições que chegam
    // pela rede, com 0,12 s de atraso para ficar suave (interpolação entre duas posições; se faltar uma, adivinha pela
    // velocidade durante 0,25 s no máximo). Os colisores ficam "fantasma" (trigger): os choques com o teu kart são feitos
    // pelo ITMOnlineCorrida, que empurra os dois de forma justa.
    public class ITMRemoto : MonoBehaviour
    {
        public int lugar = -1;
        public string nome = "";
        public int piloto, variante;
        public bool terminou;
        public ArcadeKart kart;
        public Vector3 VelAlvo { get; private set; }
        public byte Flags { get; private set; }
        public bool TemEstado { get { return snaps.Count > 0; } }

        const double Atraso = 0.12;
        struct Snap { public double t; public Vector3 p, v; public Quaternion q; public byte f; }
        readonly List<Snap> snaps = new List<Snap>(32);
        Rigidbody rb;
        readonly List<Transform> rodas = new List<Transform>();
        bool rodasITM;
        GameObject faiscaE, faiscaD, chama;
        Material matFaisca, matChama;

        // chamado logo depois de o kart ser criado (antes do Start dos scripts do kart)
        public void Preparar()
        {
            kart = GetComponent<ArcadeKart>();
            rb = GetComponent<Rigidbody>();
            var anim = GetComponentInChildren<KartAnimation>(true);
            if (anim != null)
                foreach (var w in new[] { anim.frontLeftWheel, anim.frontRightWheel, anim.rearLeftWheel, anim.rearRightWheel })
                    if (w != null && w.wheelTransform != null) rodas.Add(w.wheelTransform);
            // sem condução, sem IA, sem som de motor nem animações do Karting: quem manda é a rede
            foreach (var mb in GetComponentsInChildren<MonoBehaviour>(true))
            {
                if (mb == null || mb == this) continue;
                var ns = mb.GetType().Namespace;
                if (ns != null && ns.StartsWith("KartGame")) mb.enabled = false;
            }
            // V2.2b: o som do motor do Karting continuava (as AudioSource já estavam a tocar desde o Awake): cala-as todas.
            // (no PC de cada um o kart dele também não tem motor; os sons do jogo são os nossos)
            ITMConducao.SemMotor(gameObject);
            foreach (var a in GetComponentsInChildren<AudioSource>(true)) { a.mute = true; a.Stop(); a.playOnAwake = false; }
            foreach (var wc in GetComponentsInChildren<WheelCollider>(true)) wc.enabled = false;
            foreach (var c in GetComponentsInChildren<Collider>(true)) if (!(c is WheelCollider)) c.isTrigger = true;
            if (rb != null)
            {
                rb.isKinematic = false;
                rb.useGravity = false;
                rb.interpolation = RigidbodyInterpolation.Interpolate;
                rb.constraints = RigidbodyConstraints.None;
                rb.linearVelocity = Vector3.zero; rb.angularVelocity = Vector3.zero;
            }
        }

        public void Receber(double t, Vector3 p, Quaternion q, Vector3 v, byte f)
        {
            if (snaps.Count > 0 && t <= snaps[snaps.Count - 1].t) return;   // chegou fora de ordem (UDP): ignora
            snaps.Add(new Snap { t = t, p = p, q = q, v = v, f = f });
            double limite = ITMOnlineRede.Tempo - 1.0;
            while (snaps.Count > 2 && (snaps[0].t < limite || snaps.Count > 30)) snaps.RemoveAt(0);
        }

        void Amostra(double rt, out Vector3 p, out Quaternion q, out Vector3 v, out byte f)
        {
            var ult = snaps[snaps.Count - 1];
            if (rt >= ult.t)
            {
                float dt = Mathf.Min((float)(rt - ult.t), 0.25f);
                p = ult.p + ult.v * dt; q = ult.q; v = ult.v; f = ult.f;
                return;
            }
            if (rt <= snaps[0].t || snaps.Count == 1) { var a0 = snaps[0]; p = a0.p; q = a0.q; v = a0.v; f = a0.f; return; }
            for (int i = snaps.Count - 2; i >= 0; i--)
            {
                var a = snaps[i];
                if (a.t > rt) continue;
                var b = snaps[i + 1];
                float k = (float)((rt - a.t) / System.Math.Max(0.0001, b.t - a.t));
                p = Vector3.Lerp(a.p, b.p, k); q = Quaternion.Slerp(a.q, b.q, k); v = Vector3.Lerp(a.v, b.v, k); f = k < 0.5f ? a.f : b.f;
                return;
            }
            var z = snaps[0]; p = z.p; q = z.q; v = z.v; f = z.f;
        }

        void FixedUpdate()
        {
            if (rb == null || snaps.Count == 0) return;
            Vector3 p, v; Quaternion q; byte f;
            Amostra(ITMOnlineRede.Tempo - Atraso, out p, out q, out v, out f);
            Vector3 d = p - rb.position;
            if (d.sqrMagnitude > 100f)
            {
                // salto grande (voltou à pista, kart partido): teletransporta
                rb.position = p; transform.position = p; rb.linearVelocity = v;
            }
            else rb.linearVelocity = d / Mathf.Max(0.005f, Time.fixedDeltaTime);
            rb.angularVelocity = Vector3.zero;
            rb.MoveRotation(q);
            VelAlvo = v; Flags = f;
        }

        void Update()
        {
            float vel = VelAlvo.magnitude;
            // rodas a rodar (as do Karting e as dos karts da garagem)
            if (!rodasITM)
            {
                rodasITM = true;
                foreach (var t in GetComponentsInChildren<Transform>(true)) if (t.name == "RodaITM") rodas.Add(t);
            }
            float ang = vel / 0.35f * Mathf.Rad2Deg * Time.deltaTime;
            foreach (var r in rodas) if (r != null) r.Rotate(Vector3.right, ang, Space.Self);
            Efeitos();
        }

        // faíscas do drift (cor do nível do mini-turbo) e chama do turbo, para se ver o que o amigo está a fazer
        void Efeitos()
        {
            bool drift = (Flags & 1) != 0, boost = (Flags & 2) != 0;
            int nivel = (Flags >> 5) & 3;
            if (drift && faiscaE == null)
            {
                matFaisca = new Material(Shader.Find("Sprites/Default"));
                faiscaE = Bola("FaiscaE", new Vector3(-0.7f, 0.15f, -1.1f), 0.28f, matFaisca);
                faiscaD = Bola("FaiscaD", new Vector3(0.7f, 0.15f, -1.1f), 0.28f, matFaisca);
            }
            if (faiscaE != null)
            {
                faiscaE.SetActive(drift); faiscaD.SetActive(drift);
                if (drift)
                {
                    var c = ITMConducao.CoresMiniTurbo[Mathf.Clamp(nivel, 0, ITMConducao.CoresMiniTurbo.Length - 1)];
                    c.a = 0.75f + 0.25f * Mathf.Sin(Time.time * 40f);
                    matFaisca.color = c;
                    float s = (0.22f + 0.08f * nivel) * (0.8f + 0.4f * Random.value);
                    faiscaE.transform.localScale = faiscaD.transform.localScale = Vector3.one * s;
                }
            }
            if (boost && chama == null)
            {
                matChama = new Material(Shader.Find("Sprites/Default"));
                matChama.color = new Color(1f, 0.55f, 0.1f, 0.8f);
                chama = Bola("Chama", new Vector3(0f, 0.45f, -1.5f), 0.4f, matChama);
            }
            if (chama != null)
            {
                chama.SetActive(boost);
                if (boost) chama.transform.localScale = new Vector3(0.45f, 0.45f, 0.9f + 0.4f * Random.value);
            }
        }

        GameObject Bola(string n, Vector3 local, float tam, Material m)
        {
            var g = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            g.name = n;
            DestroyImmediate(g.GetComponent<Collider>());
            g.transform.SetParent(transform, false);
            g.transform.localPosition = local;
            g.transform.localScale = Vector3.one * tam;
            var r = g.GetComponent<Renderer>();
            r.sharedMaterial = m;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            g.SetActive(false);
            return g;
        }

        void OnDestroy()
        {
            if (matFaisca != null) Destroy(matFaisca);
            if (matChama != null) Destroy(matChama);
        }
    }
}
