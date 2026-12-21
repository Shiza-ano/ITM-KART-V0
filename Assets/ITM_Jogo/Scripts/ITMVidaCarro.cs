using System.Collections.Generic;
using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.Rendering;

namespace ITMJogo
{
    // "Vida" dos carros ITM: a carroçaria inclina nas curvas e ao acelerar/travar, treme ao ralenti,
    // os farolins acendem a travar, os néons pulsam, e os escapes deitam fumo (e chamas no turbo).
    // Usa as peças com nome "Escape"/"Chamine", "Farolim*" e "Neon" (Ferramentas/carros_vida.py).
    public class ITMVidaCarro : MonoBehaviour
    {
        ArcadeKart kart;
        Transform kit;
        Quaternion rot0;
        Vector3 pos0;
        readonly List<Transform> escapes = new List<Transform>();
        readonly List<bool> vertical = new List<bool>();
        readonly List<Renderer> farolins = new List<Renderer>(), neons = new List<Renderer>();
        readonly List<Color> corFarolin = new List<Color>(), corNeon = new List<Color>();
        MaterialPropertyBlock mpb;
        float roll, pitch, vAnt, acel, proxFumo;
        int nFumo;

        class Puff { public Transform t; public Renderer r; public Vector3 vel; public float vida, dur, t0, t1; public Color cor; }
        readonly List<Puff> puffs = new List<Puff>();
        static Material matFumo;

        public static void Ligar(GameObject kartGo, Transform kit)
        {
            if (kartGo == null || kit == null) return;
            var v = kartGo.GetComponent<ITMVidaCarro>();
            if (v == null) v = kartGo.AddComponent<ITMVidaCarro>();
            v.Montar(kit);
        }

        void Montar(Transform k)
        {
            kit = k;
            rot0 = kit.localRotation;
            pos0 = kit.localPosition;
            escapes.Clear(); vertical.Clear(); farolins.Clear(); neons.Clear(); corFarolin.Clear(); corNeon.Clear();
            foreach (var t in kit.GetComponentsInChildren<Transform>(true))
            {
                if (t.name == "Escape") { escapes.Add(t); vertical.Add(false); }
                else if (t.name == "Chamine") { escapes.Add(t); vertical.Add(true); }
                var r = t.GetComponent<Renderer>();
                if (r == null || r.sharedMaterial == null) continue;
                bool em = r.sharedMaterial.HasProperty("_EmissionColor");
                if (t.name.StartsWith("Farolim")) { farolins.Add(r); corFarolin.Add(em ? r.sharedMaterial.GetColor("_EmissionColor") : Color.red); }
                else if (t.name == "Neon") { neons.Add(r); corNeon.Add(em ? r.sharedMaterial.GetColor("_EmissionColor") : Color.cyan); }
            }
            // carros sem escapes (karts ITM): dois pontos atrás, em centímetros como o resto da carenagem
            if (escapes.Count == 0)
                foreach (float x in new[] { -18f, 18f })
                {
                    var e = new GameObject("EscapeVirtual").transform;
                    e.SetParent(kit, false);
                    e.localPosition = new Vector3(x, 14f, -98f);
                    escapes.Add(e); vertical.Add(false);
                }
        }

        static Material MatFumo()
        {
            if (matFumo != null) return matFumo;
            var sh = Shader.Find("Universal Render Pipeline/Particles/Unlit");
            if (sh == null) sh = Shader.Find("Sprites/Default");
            matFumo = new Material(sh) { name = "ITM_Fumo" };
            matFumo.mainTexture = ITMTransparencia.TexFumo(); if (matFumo.HasProperty("_BaseMap")) matFumo.SetTexture("_BaseMap", matFumo.mainTexture);
            ITMTransparencia.Por(matFumo);
            return matFumo;
        }

        Puff NovoPuff()
        {
            foreach (var p in puffs) if (!p.t.gameObject.activeSelf) return p;
            if (puffs.Count >= 24) return null;
            var g = GameObject.CreatePrimitive(PrimitiveType.Quad);
            g.name = "ITM_Fumo";
            Destroy(g.GetComponent<Collider>());
            var r = g.GetComponent<Renderer>();
            r.sharedMaterial = MatFumo();
            r.shadowCastingMode = ShadowCastingMode.Off;
            r.receiveShadows = false;
            var np = new Puff { t = g.transform, r = r };
            puffs.Add(np);
            return np;
        }

        void Cor(Renderer r, Color c, string prop)
        {
            mpb.SetColor(prop, c);
            if (prop == "_Color") mpb.SetColor("_BaseColor", c);
            r.SetPropertyBlock(mpb);
        }

        void Update()
        {
            if (kit == null) return;
            if (kart == null) kart = GetComponent<ArcadeKart>();
            if (kart == null || kart.Rigidbody == null) return;
            // v0.6.6: karts longe da câmara não deitam fumo nem animam a carroçaria (ninguém vê e cada fumo é um desenho)
            if (ITMPerto.Longe(transform.position, 45f)) return;
            if (mpb == null) mpb = new MaterialPropertyBlock();
            float dt = Mathf.Max(Time.deltaTime, 0.0001f), t = Time.time;
            var rb = kart.Rigidbody;
            Vector3 lv = transform.InverseTransformDirection(rb.linearVelocity);
            float fwd = lv.z;
            acel = Mathf.Lerp(acel, (fwd - vAnt) / dt, 1f - Mathf.Exp(-dt * 6f));
            vAnt = fwd;
            float viragem = rb.angularVelocity.y;

            // inclinação: rola para fora da curva, levanta o nariz a acelerar e baixa a travar
            float alvoRoll = Mathf.Clamp(viragem * Mathf.Abs(fwd) * 0.3f, -6f, 6f);
            float alvoPitch = Mathf.Clamp(-acel * 0.35f, -4f, 4f);
            roll = Mathf.Lerp(roll, alvoRoll, 1f - Mathf.Exp(-dt * 8f));
            pitch = Mathf.Lerp(pitch, alvoPitch, 1f - Mathf.Exp(-dt * 6f));
            kit.localRotation = rot0 * Quaternion.Euler(pitch, 0f, roll);
            // motor ao ralenti: treme um bocadinho
            float treme = Mathf.Abs(fwd) < 1f ? Mathf.Sin(t * 45f) * 0.004f : 0f;
            kit.localPosition = pos0 + Vector3.up * treme;

            // farolins: acendem a travar
            bool travar = kart.Input.Brake && fwd > 1f || acel < -8f;
            for (int i = 0; i < farolins.Count; i++)
                if (farolins[i] != null) Cor(farolins[i], corFarolin[i] * (travar ? 3.5f : 1f), "_EmissionColor");

            // turbo ativo (a velocidade máxima subiu com um power-up)?
            bool turbo = kart.GetMaxSpeed() > kart.baseStats.TopSpeed + 1.5f;
            for (int i = 0; i < neons.Count; i++)
                if (neons[i] != null) Cor(neons[i], corNeon[i] * ((turbo ? 1.8f : 0.8f) + 0.25f * Mathf.Sin(t * 4f + i)), "_EmissionColor");

            // fumo (e chamas no turbo) a sair dos escapes
            bool acelera = kart.Input.Accelerate;
            float intervalo = turbo ? 0.03f : (acelera ? 0.09f : 0.22f);
            if (t > proxFumo && escapes.Count > 0)
            {
                proxFumo = t + intervalo;
                int i = nFumo++ % escapes.Count;
                var e = escapes[i];
                var p = e != null ? NovoPuff() : null;
                if (p != null)
                {
                    Vector3 dir = vertical[i] ? Vector3.up : -transform.forward;
                    p.t.position = e.position + dir * 0.06f;
                    p.vel = dir * (turbo ? 3.5f : 1.2f) + Vector3.up * 0.35f + Random.insideUnitSphere * 0.25f;
                    p.vida = 0f;
                    p.dur = turbo ? 0.25f : Random.Range(0.5f, 0.9f);
                    p.t0 = turbo ? 0.12f : 0.06f; p.t1 = turbo ? 0.05f : 0.3f;
                    p.cor = turbo ? (Random.value < 0.5f ? new Color(1f, 0.55f, 0.1f, 0.95f) : new Color(0.35f, 0.6f, 1f, 0.9f))
                                  : new Color(0.75f, 0.75f, 0.78f, acelera ? 0.45f : 0.25f);
                    p.t.gameObject.SetActive(true);
                }
            }
            var cp = Camera.main;
            foreach (var p in puffs)
            {
                if (!p.t.gameObject.activeSelf) continue;
                p.vida += dt;
                float k = p.vida / p.dur;
                if (k >= 1f) { p.t.gameObject.SetActive(false); continue; }
                p.t.position += p.vel * dt;
                p.vel *= 1f - dt * 2f;
                p.t.localScale = Vector3.one * Mathf.Lerp(p.t0, p.t1, k) * 1.7f;
                if (cp != null) p.t.rotation = cp.transform.rotation;
                var c = p.cor; c.a *= 1f - k;
                Cor(p.r, c, "_Color");
            }
        }

        void OnDisable() { foreach (var p in puffs) if (p.t != null) p.t.gameObject.SetActive(false); }
        void OnDestroy() { foreach (var p in puffs) if (p.t != null) Destroy(p.t.gameObject); }
    }
}
