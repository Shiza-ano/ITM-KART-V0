using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace ITMPersonagens
{
    // Efeitos especiais das personagens, feitos com peças simples (sem sistemas de partículas):
    //  Sujo  - moscas a voar à volta da cabeça, nuvens de cheiro verde e "ondas" de fedor a subir
    //  Aura  - aura roxa: chamas a subir, orbes em órbita, brilho pulsante, fumo escuro nos pés,
    //          faíscas e uma luz roxa
    // Os efeitos só aparecem no Start (depois de a personagem ser medida e sentada no kart),
    // por isso não mudam o tamanho com que a personagem é encaixada.
    public class ITMEfeitos : MonoBehaviour
    {
        public enum Tipo { Nenhum, Sujo, Aura }
        public Tipo tipo;

        class Peca
        {
            public Transform t;
            public Renderer r;
            public Color cor;
            public Vector3 pos, vel;
            public float vida, dur, tam0, tam1, fase, raio, rapidez;
            public Transform asaE, asaD;
        }

        static Material matTransp;
        readonly List<Peca> moscas = new List<Peca>(), fumos = new List<Peca>(), ondas = new List<Peca>(),
            chamas = new List<Peca>(), orbes = new List<Peca>(), sombras = new List<Peca>(), faiscas = new List<Peca>(), cascas = new List<Peca>();
        MaterialPropertyBlock mpb;
        Transform raiz;
        Light luz;
        Transform circulo;
        readonly List<Peca> runas = new List<Peca>();
        readonly List<Transform> pontasChifre = new List<Transform>();
        float proxPonta;
        float proxFumo, proxChama, proxSombra, proxFaisca;
        int camada = -1;

        static Material MatTransp()
        {
            if (matTransp != null) return matTransp;
            var sh = Shader.Find("Sprites/Default");
            if (sh == null) sh = Shader.Find("Universal Render Pipeline/Unlit");
            matTransp = new Material(sh) { name = "ITM_Efeito" };
            matTransp.renderQueue = 3100;
            return matTransp;
        }

        void Start()
        {
            mpb = new MaterialPropertyBlock();
            raiz = new GameObject("Efeitos").transform;
            raiz.SetParent(transform, false);
            if (tipo == Tipo.Sujo) CriarSujo();
            else if (tipo == Tipo.Aura) CriarAura();
            Camada();
        }

        void Camada()
        {
            if (camada == gameObject.layer) return;
            camada = gameObject.layer;
            foreach (var t in raiz.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = camada;
        }

        Peca Nova(PrimitiveType forma, Color cor, bool transp = true, Transform pai = null)
        {
            var g = GameObject.CreatePrimitive(forma);
            var c = g.GetComponent<Collider>();
            if (c != null) Destroy(c);
            g.transform.SetParent(pai != null ? pai : raiz, false);
            var r = g.GetComponent<Renderer>();
            r.shadowCastingMode = ShadowCastingMode.Off;
            r.receiveShadows = false;
            r.sharedMaterial = transp ? MatTransp() : ITMKit.ObterMaterial("preto");
            var p = new Peca { t = g.transform, r = r, cor = cor };
            Cor(p, cor);
            return p;
        }

        void Cor(Peca p, Color c)
        {
            if (p.r.sharedMaterial != matTransp) return;
            mpb.SetColor("_Color", c);
            mpb.SetColor("_BaseColor", c);
            p.r.SetPropertyBlock(mpb);
        }

        // ================================================================ João o Sujo
        void CriarSujo()
        {
            for (int i = 0; i < 7; i++)
            {
                var m = Nova(PrimitiveType.Sphere, Color.black, false);
                m.t.localScale = new Vector3(0.045f, 0.035f, 0.06f);
                m.fase = Random.value * 10f;
                m.raio = Random.Range(0.32f, 0.55f);
                m.rapidez = Random.Range(2.2f, 4f) * (Random.value < 0.5f ? -1f : 1f);
                m.vida = Random.value * Mathf.PI * 2f;
                m.asaE = Nova(PrimitiveType.Sphere, new Color(0.9f, 0.95f, 1f, 0.55f), true, m.t).t;
                m.asaD = Nova(PrimitiveType.Sphere, new Color(0.9f, 0.95f, 1f, 0.55f), true, m.t).t;
                foreach (var a in new[] { m.asaE, m.asaD }) a.localScale = new Vector3(1.1f, 0.25f, 0.7f);
                moscas.Add(m);
            }
            for (int i = 0; i < 16; i++)
            {
                var f = Nova(PrimitiveType.Sphere, new Color(0.5f, 0.85f, 0.2f, 0f));
                f.vida = 0f; f.t.gameObject.SetActive(false);
                fumos.Add(f);
            }
            // 3 "ondas" de fedor (tracinhos verdes a subir em zigue-zague)
            for (int o = 0; o < 3; o++)
                for (int i = 0; i < 7; i++)
                {
                    var p = Nova(PrimitiveType.Sphere, new Color(0.45f, 0.8f, 0.15f, 0.8f));
                    p.t.localScale = Vector3.one * 0.045f;
                    p.fase = o * 2.1f; p.raio = i / 7f; p.rapidez = o;
                    ondas.Add(p);
                }
        }

        void AtualizarSujo(float t, float dt)
        {
            Vector3 cabeca = new Vector3(0f, 1.38f, 0f);
            foreach (var m in moscas)
            {
                m.vida += m.rapidez * dt;
                float r = m.raio + Mathf.Sin(t * 1.7f + m.fase) * 0.08f;
                float y = cabeca.y + Mathf.Sin(t * 2.3f + m.fase) * 0.22f + (Mathf.PerlinNoise(t * 3f, m.fase) - 0.5f) * 0.12f;
                Vector3 p = new Vector3(Mathf.Cos(m.vida) * r, y, Mathf.Sin(m.vida) * r);
                p.x += (Mathf.PerlinNoise(m.fase, t * 4f) - 0.5f) * 0.1f;
                Vector3 tang = new Vector3(-Mathf.Sin(m.vida), 0f, Mathf.Cos(m.vida)) * Mathf.Sign(m.rapidez);
                m.t.localPosition = p;
                m.t.localRotation = Quaternion.LookRotation(tang, Vector3.up);
                float bate = Mathf.Sin(t * 70f + m.fase) * 35f;
                m.asaE.localPosition = new Vector3(-0.6f, 0.6f, 0f); m.asaE.localRotation = Quaternion.Euler(0, 0, 20 + bate);
                m.asaD.localPosition = new Vector3(0.6f, 0.6f, 0f); m.asaD.localRotation = Quaternion.Euler(0, 0, -20 - bate);
            }

            if (t > proxFumo)
            {
                proxFumo = t + 0.18f;
                foreach (var f in fumos)
                {
                    if (f.t.gameObject.activeSelf) continue;
                    float a = Random.value * Mathf.PI * 2f;
                    f.pos = new Vector3(Mathf.Cos(a) * 0.3f, Random.Range(0.35f, 1.15f), Mathf.Sin(a) * 0.22f);
                    f.vel = new Vector3(Mathf.Cos(a) * 0.08f, Random.Range(0.35f, 0.55f), Mathf.Sin(a) * 0.08f);
                    f.dur = Random.Range(1.6f, 2.4f); f.vida = 0f; f.fase = Random.value * 6f;
                    f.tam0 = Random.Range(0.06f, 0.1f); f.tam1 = Random.Range(0.25f, 0.36f);
                    f.t.gameObject.SetActive(true);
                    break;
                }
            }
            foreach (var f in fumos)
            {
                if (!f.t.gameObject.activeSelf) continue;
                f.vida += dt;
                float k = f.vida / f.dur;
                if (k >= 1f) { f.t.gameObject.SetActive(false); continue; }
                f.pos += f.vel * dt;
                f.t.localPosition = f.pos + new Vector3(Mathf.Sin(t * 3f + f.fase) * 0.05f, 0f, 0f);
                f.t.localScale = Vector3.one * Mathf.Lerp(f.tam0, f.tam1, Mathf.Sqrt(k));
                Cor(f, new Color(0.48f, 0.82f, 0.18f, 0.42f * (1f - k) * Mathf.Clamp01(k * 6f)));
            }

            foreach (var p in ondas)
            {
                int o = (int)p.rapidez;
                float ciclo = Mathf.Repeat(t * 0.45f + p.fase * 0.3f, 1f);
                float h = p.raio * 0.35f + ciclo * 0.35f;
                float x0 = (o - 1) * 0.16f;
                p.t.localPosition = new Vector3(x0 + Mathf.Sin(h * 22f - t * 5f) * 0.035f, 0.95f + h, 0.2f + (o == 1 ? 0.04f : 0f));
                float alfa = Mathf.Sin(ciclo * Mathf.PI) * 0.85f;
                Cor(p, new Color(0.42f, 0.78f, 0.14f, alfa));
            }
        }

        // ================================================================ Espectro
        void CriarAura()
        {
            var rig = GetComponent<ITMRig>();
            // brilho à volta do corpo, do tronco e da cabeça
            var corpo = Nova(PrimitiveType.Capsule, new Color(0.55f, 0.15f, 0.95f, 0.12f));
            corpo.t.localPosition = new Vector3(0f, 0.9f, 0f); corpo.t.localScale = new Vector3(0.95f, 0.98f, 0.7f);
            cascas.Add(corpo);
            if (rig != null && rig.tronco != null)
            {
                var tr = Nova(PrimitiveType.Sphere, new Color(0.6f, 0.2f, 1f, 0.16f), true, rig.tronco);
                tr.t.localPosition = new Vector3(0f, 0.18f, 0f); tr.t.localScale = new Vector3(0.75f, 0.7f, 0.55f);
                cascas.Add(tr);
            }
            if (rig != null && rig.cabeca != null)
            {
                var cb = Nova(PrimitiveType.Sphere, new Color(0.65f, 0.25f, 1f, 0.16f), true, rig.cabeca);
                cb.t.localPosition = new Vector3(0f, 0.38f, 0f); cb.t.localScale = new Vector3(1.0f, 1.05f, 1.0f);
                cascas.Add(cb);
            }
            for (int i = 0; i < 44; i++)
            {
                var c = Nova(PrimitiveType.Sphere, Color.clear);
                c.t.gameObject.SetActive(false);
                chamas.Add(c);
            }
            for (int anel = 0; anel < 2; anel++)
                for (int i = 0; i < 5; i++)
                {
                    var o = Nova(PrimitiveType.Sphere, new Color(0.9f, 0.7f, 1f, 1f));
                    o.t.localScale = Vector3.one * 0.06f;
                    var halo = Nova(PrimitiveType.Sphere, new Color(0.7f, 0.3f, 1f, 0.28f), true, o.t);
                    halo.t.localScale = Vector3.one * 2.6f;
                    o.fase = i * Mathf.PI * 2f / 5f; o.rapidez = anel == 0 ? 1.6f : -2.1f;
                    o.raio = anel == 0 ? 0.6f : 0.48f; o.tam0 = anel == 0 ? 0.55f : 1.25f; o.tam1 = anel == 0 ? 20f : -28f;
                    orbes.Add(o);
                }
            for (int i = 0; i < 10; i++)
            {
                var s = Nova(PrimitiveType.Sphere, Color.clear);
                s.t.gameObject.SetActive(false);
                sombras.Add(s);
            }
            for (int i = 0; i < 12; i++)
            {
                var f = Nova(PrimitiveType.Sphere, Color.clear);
                f.t.gameObject.SetActive(false);
                faiscas.Add(f);
            }
            // círculo de runas no chão, a rodar
            circulo = new GameObject("CirculoRunas").transform;
            circulo.SetParent(raiz, false);
            circulo.localPosition = new Vector3(0f, 0.025f, 0f);
            for (int i = 0; i < 2; i++)
            {
                var anel = Nova(PrimitiveType.Cylinder, new Color(0.7f, 0.3f, 1f, 0.5f), true, circulo);
                float d = i == 0 ? 1.25f : 0.95f;
                anel.t.localScale = new Vector3(d, 0.004f, d);
                anel.t.localPosition = new Vector3(0f, i * 0.003f, 0f);
                var furo = Nova(PrimitiveType.Cylinder, new Color(0.08f, 0.0f, 0.15f, 0.55f), true, circulo);
                furo.t.localScale = new Vector3(d - 0.06f, 0.005f, d - 0.06f);
                furo.t.localPosition = new Vector3(0f, i * 0.003f + 0.001f, 0f);
                runas.Add(anel); runas.Add(furo);
            }
            for (int i = 0; i < 8; i++)
            {
                float a = i * Mathf.PI / 4f;
                var rn = Nova(PrimitiveType.Cube, new Color(0.9f, 0.6f, 1f, 0.8f), true, circulo);
                rn.t.localPosition = new Vector3(Mathf.Cos(a) * 0.55f, 0.01f, Mathf.Sin(a) * 0.55f);
                rn.t.localRotation = Quaternion.Euler(0f, -a * Mathf.Rad2Deg + (i % 2) * 45f, 0f);
                rn.t.localScale = new Vector3(0.09f, 0.006f, i % 2 == 0 ? 0.03f : 0.09f);
                rn.fase = i;
                runas.Add(rn);
            }
            // pontas dos chifres (deitam chamas)
            foreach (var tr in GetComponentsInChildren<Transform>(true))
                if (tr.name.StartsWith("ChifrePonta")) pontasChifre.Add(tr);

            var lg = new GameObject("LuzAura");
            lg.transform.SetParent(raiz, false);
            lg.transform.localPosition = new Vector3(0f, 1.0f, 0.3f);
            luz = lg.AddComponent<Light>();
            luz.type = LightType.Point;
            luz.color = new Color(0.62f, 0.25f, 1f);
            luz.shadows = LightShadows.None;
        }

        Peca Livre(List<Peca> l)
        {
            foreach (var p in l) if (!p.t.gameObject.activeSelf) return p;
            return null;
        }

        void AtualizarAura(float t, float dt)
        {
            float pulso = 0.5f + 0.5f * Mathf.Sin(t * 3.2f);
            foreach (var c in cascas)
            {
                var k = c.cor; k.a = c.cor.a * (0.6f + 0.8f * pulso);
                Cor(c, k);
            }
            if (luz != null)
            {
                luz.intensity = 1.2f + pulso * 1.3f + Mathf.PerlinNoise(t * 6f, 0f) * 0.5f;
                luz.range = 2.6f * Mathf.Abs(transform.lossyScale.y);
            }

            // chamas roxas a subir à volta do corpo
            if (t > proxChama)
            {
                proxChama = t + 0.045f;
                var c = Livre(chamas);
                if (c != null)
                {
                    float a = Random.value * Mathf.PI * 2f;
                    float y = Mathf.Pow(Random.value, 1.6f) * 1.5f;
                    float r = Mathf.Lerp(0.36f, 0.26f, y / 1.5f);
                    c.pos = new Vector3(Mathf.Cos(a) * r, y, Mathf.Sin(a) * r * 0.8f);
                    c.vel = new Vector3(Mathf.Cos(a) * 0.05f, Random.Range(0.7f, 1.1f), Mathf.Sin(a) * 0.05f);
                    c.dur = Random.Range(0.8f, 1.4f); c.vida = 0f; c.fase = Random.value * 6f;
                    c.tam0 = Random.Range(0.08f, 0.13f);
                    c.cor = Random.value < 0.25f ? new Color(0.85f, 0.55f, 1f) : new Color(0.55f, 0.15f, 0.95f);
                    c.t.gameObject.SetActive(true);
                }
            }
            foreach (var c in chamas)
            {
                if (!c.t.gameObject.activeSelf) continue;
                c.vida += dt;
                float k = c.vida / c.dur;
                if (k >= 1f) { c.t.gameObject.SetActive(false); continue; }
                c.pos += c.vel * dt;
                c.t.localPosition = c.pos + new Vector3(Mathf.Sin(t * 7f + c.fase) * 0.03f, 0f, 0f);
                float w = c.tam0 * (1f - k * 0.8f);
                c.t.localScale = new Vector3(w, c.tam0 * (1.6f + k * 1.8f), w);
                var cor = c.cor; cor.a = 0.55f * (1f - k) * Mathf.Clamp01(k * 8f);
                Cor(c, cor);
            }

            // círculo de runas: roda devagar e pulsa
            if (circulo != null)
            {
                circulo.localRotation = Quaternion.Euler(0f, t * 25f, 0f);
                foreach (var rn in runas)
                {
                    var k = rn.cor; k.a = rn.cor.a * (0.55f + 0.45f * Mathf.Sin(t * 4f + rn.fase));
                    Cor(rn, k);
                }
            }

            // chamas pequenas nas pontas dos chifres
            if (pontasChifre.Count > 0 && t > proxPonta)
            {
                proxPonta = t + 0.07f;
                var c = Livre(chamas);
                if (c != null)
                {
                    var tip = pontasChifre[Random.Range(0, pontasChifre.Count)];
                    if (tip != null)
                    {
                        c.pos = raiz.InverseTransformPoint(tip.position);
                        c.vel = new Vector3(0f, Random.Range(0.5f, 0.8f), 0f);
                        c.dur = Random.Range(0.4f, 0.7f); c.vida = 0f; c.fase = Random.value * 6f;
                        c.tam0 = Random.Range(0.05f, 0.08f);
                        c.cor = new Color(0.9f, 0.6f, 1f);
                        c.t.gameObject.SetActive(true);
                    }
                }
            }

            // dois anéis de orbes em órbita
            foreach (var o in orbes)
            {
                float a = o.fase + t * o.rapidez;
                var p = new Vector3(Mathf.Cos(a) * o.raio, 0f, Mathf.Sin(a) * o.raio * 0.85f);
                p = Quaternion.Euler(o.tam1, 0f, 0f) * p;
                p.y += o.tam0 + Mathf.Sin(t * 2f + o.fase) * 0.05f;
                o.t.localPosition = p;
                o.t.localScale = Vector3.one * (0.05f + 0.02f * Mathf.Sin(t * 9f + o.fase));
            }

            // fumo escuro a espalhar-se no chão
            if (t > proxSombra)
            {
                proxSombra = t + 0.2f;
                var s = Livre(sombras);
                if (s != null)
                {
                    float a = Random.value * Mathf.PI * 2f;
                    s.pos = new Vector3(Mathf.Cos(a) * 0.12f, 0.04f, Mathf.Sin(a) * 0.12f);
                    s.vel = new Vector3(Mathf.Cos(a) * 0.35f, 0.05f, Mathf.Sin(a) * 0.35f);
                    s.dur = Random.Range(1.4f, 2f); s.vida = 0f;
                    s.t.gameObject.SetActive(true);
                }
            }
            foreach (var s in sombras)
            {
                if (!s.t.gameObject.activeSelf) continue;
                s.vida += dt;
                float k = s.vida / s.dur;
                if (k >= 1f) { s.t.gameObject.SetActive(false); continue; }
                s.pos += s.vel * dt;
                s.t.localPosition = s.pos;
                float w = Mathf.Lerp(0.15f, 0.45f, k);
                s.t.localScale = new Vector3(w, w * 0.35f, w);
                Cor(s, new Color(0.12f, 0.02f, 0.2f, 0.55f * (1f - k)));
            }

            // faíscas rápidas
            if (t > proxFaisca)
            {
                proxFaisca = t + Random.Range(0.08f, 0.2f);
                var f = Livre(faiscas);
                if (f != null)
                {
                    float a = Random.value * Mathf.PI * 2f;
                    f.pos = new Vector3(Mathf.Cos(a) * 0.3f, Random.Range(0.2f, 1.3f), Mathf.Sin(a) * 0.25f);
                    f.vel = new Vector3(Mathf.Cos(a) * 0.6f, Random.Range(1.2f, 2f), Mathf.Sin(a) * 0.6f);
                    f.dur = Random.Range(0.35f, 0.6f); f.vida = 0f;
                    f.t.gameObject.SetActive(true);
                }
            }
            foreach (var f in faiscas)
            {
                if (!f.t.gameObject.activeSelf) continue;
                f.vida += dt;
                float k = f.vida / f.dur;
                if (k >= 1f) { f.t.gameObject.SetActive(false); continue; }
                f.pos += f.vel * dt;
                f.vel.y -= 2f * dt;
                f.t.localPosition = f.pos;
                f.t.localScale = new Vector3(0.025f, 0.07f, 0.025f) * (1f - k * 0.5f);
                Cor(f, new Color(0.95f, 0.8f, 1f, 1f - k));
            }
        }

        void Update()
        {
            if (raiz == null) return;
            Camada();
            float t = Time.time, dt = Time.deltaTime;
            if (tipo == Tipo.Sujo) AtualizarSujo(t, dt);
            else if (tipo == Tipo.Aura) AtualizarAura(t, dt);
        }
    }
}
