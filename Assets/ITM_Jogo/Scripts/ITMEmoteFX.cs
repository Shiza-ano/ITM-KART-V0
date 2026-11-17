using System.Collections.Generic;
using UnityEngine;

namespace ITMJogo
{
    // Efeitos dos emotes exclusivos (chamas, bolhas, moscas, laser, moldura...), feitos com peças simples.
    // "id" = personagem dona do emote.
    public class ITMEmoteFX : MonoBehaviour
    {
        public int id;

        class Peca { public Transform t; public Renderer r; public Vector3 vel; public float vida, dur, tam; public Color cor; }
        readonly List<Peca> pecas = new List<Peca>();
        readonly List<Transform> fixos = new List<Transform>();
        Transform raiz, boca, volante, bandeira;
        float h = 1.8f, prox, t;
        int camada;

        void Start()
        {
            var rs = GetComponentsInChildren<Renderer>();
            if (rs.Length > 0)
            {
                Bounds b = rs[0].bounds;
                for (int i = 1; i < rs.Length; i++) b.Encapsulate(rs[i].bounds);
                h = Mathf.Max(0.3f, b.size.y / Mathf.Max(0.0001f, transform.lossyScale.y));
            }
            camada = gameObject.layer;
            // v0.7.1: o fogo do Dragão sai da BOCA do modelo (antes saía de um ponto fixo à altura da testa)
            foreach (var tr in GetComponentsInChildren<Transform>(true)) if (tr.name == "Boca") { boca = tr; break; }
            raiz = new GameObject("EmoteFX").transform;
            raiz.SetParent(transform, false);
            switch (id)
            {
                case 6: // laser do visor: sai do VISOR e acompanha a cabeça quando ela roda (antes saía do meio da cabeça, parado)
                    LaserDoVisor();
                    break;
                case 14: // fundo de "transparência" (xadrez) atrás do PNG
                    for (int x = 0; x < 4; x++)
                        for (int y = 0; y < 5; y++)
                            Fixo(PrimitiveType.Cube, new Vector3((x - 1.5f) * h * 0.2f, h * (0.1f + y * 0.2f), -h * 0.25f), new Vector3(h * 0.2f, h * 0.2f, h * 0.01f),
                                 (x + y) % 2 == 0 ? new Color(0.85f, 0.85f, 0.85f, 0.7f) : new Color(1f, 1f, 1f, 0.7f));
                    break;
                case 17: // moscas em órbita
                    for (int i = 0; i < 6; i++) Fixo(PrimitiveType.Sphere, Vector3.zero, Vector3.one * h * 0.04f, new Color(0.08f, 0.08f, 0.08f, 1f));
                    break;
                case 20: // brilho na careca
                    Fixo(PrimitiveType.Cube, new Vector3(h * 0.12f, h * 1.05f, h * 0.05f), Vector3.one * h * 0.09f, new Color(1f, 1f, 0.85f, 1f));
                    Fixo(PrimitiveType.Sphere, new Vector3(h * 0.12f, h * 1.05f, h * 0.05f), Vector3.one * h * 0.22f, new Color(1f, 1f, 0.8f, 0.3f));
                    break;
                case 31: case 33: // VOLTA DE HONRA: volante nas mãos e bandeira de xadrez
                {
                    volante = new GameObject("Volante").transform; volante.SetParent(raiz, false); volante.localPosition = new Vector3(0, h * 0.42f, h * 0.36f);
                    for (int i = 0; i < 12; i++)
                    {
                        float a = i * Mathf.PI * 2f / 12f;
                        var g = ITMPowerups.Peca(PrimitiveType.Cube, volante, new Vector3(Mathf.Cos(a) * h * 0.13f, Mathf.Sin(a) * h * 0.13f, 0), new Vector3(h * 0.07f, h * 0.07f, h * 0.05f), new Color(0.1f, 0.1f, 0.12f, 1f), true);
                        g.layer = camada;
                    }
                    var hub = ITMPowerups.Peca(PrimitiveType.Cube, volante, Vector3.zero, new Vector3(h * 0.2f, h * 0.05f, h * 0.04f), new Color(0.85f, 0.1f, 0.15f, 1f), true); hub.layer = camada;
                    bandeira = new GameObject("Bandeira").transform; bandeira.SetParent(raiz, false); bandeira.localPosition = new Vector3(h * 0.32f, h * 1.05f, 0);
                    var pau = ITMPowerups.Peca(PrimitiveType.Cylinder, bandeira, new Vector3(0, h * 0.2f, 0), new Vector3(h * 0.025f, h * 0.3f, h * 0.025f), new Color(0.85f, 0.85f, 0.88f, 1f), true); pau.layer = camada;
                    for (int x = 0; x < 4; x++)
                        for (int y = 0; y < 3; y++)
                        {
                            var q = ITMPowerups.Peca(PrimitiveType.Cube, bandeira, new Vector3(h * (0.05f + x * 0.08f), h * (0.36f + y * 0.08f), 0), new Vector3(h * 0.08f, h * 0.08f, h * 0.01f), (x + y) % 2 == 0 ? Color.white : new Color(0.05f, 0.05f, 0.05f, 1f), true);
                            q.layer = camada;
                        }
                    break;
                }
                case 25: // moldura dourada do quadro
                {
                    var c = new Color(0.85f, 0.65f, 0.2f, 1f);
                    float w = h * 0.9f, a = h * 1.15f, z = -h * 0.3f, e = h * 0.06f;
                    Fixo(PrimitiveType.Cube, new Vector3(0, a, z), new Vector3(w + e, e, e), c);
                    Fixo(PrimitiveType.Cube, new Vector3(0, h * 0.05f, z), new Vector3(w + e, e, e), c);
                    Fixo(PrimitiveType.Cube, new Vector3(-w * 0.5f, (a + h * 0.05f) * 0.5f, z), new Vector3(e, a, e), c);
                    Fixo(PrimitiveType.Cube, new Vector3(w * 0.5f, (a + h * 0.05f) * 0.5f, z), new Vector3(e, a, e), c);
                    Fixo(PrimitiveType.Cube, new Vector3(0, (a + h * 0.05f) * 0.5f, z - e), new Vector3(w, a, e * 0.3f), new Color(0.25f, 0.3f, 0.2f, 0.9f));
                    break;
                }
            }
        }

        void LaserDoVisor()
        {
            Transform visor = null, cabeca = null;
            foreach (var tr in GetComponentsInChildren<Transform>(true))
            {
                if (tr.name == "Visor" && visor == null) visor = tr;
                if (tr.name == "Cabeca" && cabeca == null) cabeca = tr;
            }
            var rig = GetComponentInChildren<ITMPersonagens.ITMRig>();
            if (rig != null && rig.cabeca != null) cabeca = rig.cabeca;
            if (visor == null || cabeca == null)
            {
                // personagem sem visor: fica como antes
                Fixo(PrimitiveType.Cube, new Vector3(0, h * 0.85f, h * 1.2f), new Vector3(h * 0.04f, h * 0.04f, h * 2.2f), new Color(1f, 0.3f, 0.65f, 0.85f));
                return;
            }
            float escala = transform.lossyScale.y;
            float comp = h * 2.2f * escala;                // comprimento no mundo
            Vector3 frente = cabeca.forward;
            Vector3 inicio = visor.position + frente * (visor.lossyScale.z * 0.5f);
            Vector3[] grossura = { Vector3.one * h * 0.04f * escala, Vector3.one * h * 0.1f * escala };
            Color[] cores = { new Color(1f, 0.3f, 0.65f, 0.85f), new Color(1f, 0.4f, 0.7f, 0.25f) };
            for (int i = 0; i < 2; i++)
            {
                var g = ITMPowerups.Peca(PrimitiveType.Cube, cabeca, Vector3.zero, Vector3.one, cores[i], true);
                g.layer = camada;
                var t = g.transform;
                t.position = inicio + frente * comp * 0.5f;
                t.rotation = cabeca.rotation;
                Vector3 ls = cabeca.lossyScale;
                t.localScale = new Vector3(grossura[i].x / Mathf.Max(1e-4f, ls.x), grossura[i].y / Mathf.Max(1e-4f, ls.y), comp / Mathf.Max(1e-4f, ls.z));
                fixos.Add(t);
            }
            // um brilho no próprio visor
            var b = ITMPowerups.Peca(PrimitiveType.Sphere, cabeca, Vector3.zero, Vector3.one, new Color(1f, 0.5f, 0.8f, 0.5f), true);
            b.layer = camada;
            b.transform.position = inicio;
            Vector3 l2 = cabeca.lossyScale;
            b.transform.localScale = new Vector3(h * 0.14f * escala / Mathf.Max(1e-4f, l2.x), h * 0.14f * escala / Mathf.Max(1e-4f, l2.y), h * 0.14f * escala / Mathf.Max(1e-4f, l2.z));
            fixos.Add(b.transform);
        }

        void Fixo(PrimitiveType tipo, Vector3 pos, Vector3 esc, Color cor)
        {
            var g = ITMPowerups.Peca(tipo, raiz, pos, esc, cor, true);
            g.layer = camada;
            fixos.Add(g.transform);
        }

        void Emitir(Vector3 pos, Vector3 vel, float tam, Color cor, float dur, PrimitiveType tipo = PrimitiveType.Sphere)
        {
            Peca p = null;
            foreach (var q in pecas) if (q.vida <= 0f) { p = q; break; }
            if (p == null)
            {
                if (pecas.Count > 60) return;
                var g = ITMPowerups.Peca(tipo, raiz, pos, Vector3.one * tam, cor, true);
                g.layer = camada;
                p = new Peca { t = g.transform, r = g.GetComponent<Renderer>() };
                pecas.Add(p);
            }
            p.t.gameObject.SetActive(true);
            p.t.localPosition = pos; p.vel = vel; p.vida = dur; p.dur = dur; p.tam = tam; p.cor = cor;
        }

        static Vector3 Ao(float r) { return new Vector3(Random.Range(-r, r), Random.Range(-r, r), Random.Range(-r, r)); }

        void Update()
        {
            if (raiz == null) return;
            t += Time.deltaTime;
            // emissões contínuas
            if (Time.time >= prox)
            {
                prox = Time.time + 0.06f;
                switch (id)
                {
                    case 0: Emitir(new Vector3(Random.Range(-h, h) * 0.5f, h * 1.4f, Random.Range(-h, h) * 0.3f), new Vector3(0, -h * 0.6f, 0), h * 0.04f, Random.value < 0.5f ? new Color(0.1f, 0.7f, 0.3f, 1f) : new Color(1f, 0.85f, 0.1f, 1f), 1.6f, PrimitiveType.Cube); break;
                    case 2: Emitir(new Vector3(Random.Range(-0.1f, 0.1f) * h, h * 0.02f, 0), new Vector3(0, -h * 1.4f, 0) + Ao(h * 0.2f), h * 0.08f, Random.value < 0.5f ? new Color(0.3f, 0.8f, 1f, 0.9f) : new Color(1f, 0.6f, 0.1f, 0.9f), 0.35f); break;
                    case 4: if (Random.value < 0.5f) Emitir(new Vector3(0, h * 0.6f, 0) + Ao(h * 0.3f), Ao(h * 1.2f), h * 0.03f, new Color(1f, 0.85f, 0.2f, 1f), 0.4f, PrimitiveType.Cube); break;
                    case 7: Emitir(new Vector3(Random.Range(-h, h) * 0.4f, h * 1.3f, Random.Range(-h, h) * 0.3f), new Vector3(0, -h * 0.4f, 0), h * 0.05f, new Color(1f, 0.55f, 0.05f, 1f), 2f); break;
                    case 9: Emitir(new Vector3(Random.Range(-0.3f, 0.3f) * h, h * 1.1f, 0), new Vector3(0, h * 0.9f, 0) + Ao(h * 0.15f), h * 0.09f, Random.value < 0.5f ? new Color(1f, 0.35f, 0.05f, 0.9f) : new Color(1f, 0.8f, 0.1f, 0.9f), 0.5f); break;
                    case 13: Emitir(new Vector3(Random.Range(-0.3f, 0.3f) * h, h * 0.2f, Random.Range(-0.3f, 0.3f) * h), new Vector3(0, h * 1.6f, 0) + Ao(h * 0.3f), h * 0.08f, new Color(1f, 0.4f + Random.value * 0.3f, 0.05f, 1f), 0.8f); break;
                    case 16: Emitir(new Vector3(Random.Range(-0.3f, 0.3f) * h, h * 0.75f, Random.Range(-0.2f, 0.2f) * h), new Vector3(0, -h * 1.2f, 0), h * 0.05f, new Color(0.9f, 0.35f, 0.08f, 1f), 0.6f); break;
                    case 18: Emitir(new Vector3(Random.Range(-0.2f, 0.2f) * h, h * 0.05f, -h * 0.3f), new Vector3(0, h * 0.3f, -h * 0.8f) + Ao(h * 0.2f), h * 0.12f, new Color(0.75f, 0.72f, 0.68f, 0.5f), 0.9f); break;
                    case 19: if (Random.value < 0.4f) Emitir(new Vector3(0, h * 0.7f, h * 0.2f) + Ao(h * 0.1f), new Vector3(0, -h * 0.5f, 0) + Ao(h * 0.3f), h * 0.035f, new Color(0.6f, 0.85f, 1f, 0.9f), 0.5f); break;
                    case 21: Emitir(new Vector3(0, h * 0.5f, 0) + Ao(h * 0.5f), new Vector3(0, h * 0.4f, 0), h * 0.06f, new Color(0.65f, 0.2f, 1f, 0.8f), 1.2f); break;
                    case 24: if (Random.value < 0.6f) Emitir(new Vector3(Random.Range(-0.5f, 0.5f) * h, h * 0.8f, Random.Range(-0.5f, 0.5f) * h), new Vector3(0, h * 0.35f, 0) + Ao(h * 0.1f), h * Random.Range(0.06f, 0.12f), new Color(0.75f, 0.95f, 1f, 0.45f), 2.2f); break;
                    case 26:
                    {
                        float c = t % 2.4f;
                        if (c >= 0.9f && c < 2.1f)
                        {
                            Vector3 o = new Vector3(0, h * 0.62f, h * 0.3f), dir = Vector3.forward;
                            if (boca != null)
                            {
                                Vector3 f = boca.parent != null ? boca.parent.forward : boca.forward;
                                o = raiz.InverseTransformPoint(boca.position + f * 0.03f * h);
                                dir = raiz.InverseTransformDirection(f).normalized;
                            }
                            for (int i = 0; i < 3; i++)
                                Emitir(o, dir * h * 2.8f + new Vector3(Random.Range(-0.25f, 0.25f) * h, Random.Range(-0.12f, 0.12f) * h, 0f), h * 0.09f,
                                       Random.value < 0.5f ? new Color(0.25f, 0.6f, 1f, 0.85f) : new Color(0.8f, 0.95f, 1f, 0.85f), 0.45f);
                        }
                        break;
                    }
                    case 27: if (Random.value < 0.3f) Emitir(new Vector3(Random.Range(-0.6f, 0.6f) * h, h * 0.8f, 0), new Vector3(0, -h * 0.3f, 0) + Ao(h * 0.2f), h * 0.05f, Random.value < 0.5f ? Color.white : new Color(0.1f, 0.1f, 0.1f, 1f), 1.5f, PrimitiveType.Cube); break;
                    case 28: if (Random.value < 0.6f) Emitir(new Vector3(Random.Range(-0.25f, 0.25f) * h, h * 0.5f, Random.Range(-0.2f, 0.2f) * h), new Vector3(0, -h * 0.8f, 0) + Ao(h * 0.3f), h * 0.03f, new Color(0.85f, 0.55f, 0.2f, 1f), 0.7f, PrimitiveType.Cube); break;
                    case 31: case 33:   // fumo dos pneus a acelerar (enquanto "conduz")
                        if (t % 4f < 2.2f) Emitir(new Vector3(Random.Range(-0.25f, 0.25f) * h, h * 0.05f, -h * 0.35f), new Vector3(0, h * 0.35f, -h * 1.1f) + Ao(h * 0.2f), h * 0.12f, new Color(0.8f, 0.8f, 0.82f, 0.55f), 0.8f);
                        else if (Random.value < 0.4f) Emitir(new Vector3(0, h * 1.3f, 0) + Ao(h * 0.4f), new Vector3(0, -h * 0.4f, 0) + Ao(h * 0.3f), h * 0.04f, Random.value < 0.5f ? new Color(1f, 0.85f, 0.2f, 1f) : new Color(0.9f, 0.15f, 0.2f, 1f), 1.2f, PrimitiveType.Cube);
                        break;
                    case 29: if (Random.value < 0.5f) Emitir(new Vector3(0, h * 0.9f, 0) + Ao(h * 0.4f), Ao(h * 0.3f), h * 0.04f, new Color(1f, 0.55f, 0.8f, 1f), 0.8f, PrimitiveType.Cube); break;
                }
            }
            // peças a mexer
            foreach (var p in pecas)
            {
                if (p.vida <= 0f) continue;
                p.vida -= Time.deltaTime;
                if (p.vida <= 0f) { p.t.gameObject.SetActive(false); continue; }
                p.t.localPosition += p.vel * Time.deltaTime;
                float k = p.vida / p.dur;
                p.t.localScale = Vector3.one * p.tam * (0.4f + 0.6f * k);
                var c = p.cor; c.a *= Mathf.Clamp01(k * 2f);
                ITMPowerups.CorTransp(p.r, c);
            }
            // peças fixas animadas
            if (id == 17)
                for (int i = 0; i < fixos.Count; i++)
                {
                    float a = t * 6f + i * 1.05f;
                    fixos[i].localPosition = new Vector3(Mathf.Cos(a) * h * 0.4f, h * (0.9f + 0.15f * Mathf.Sin(t * 9f + i)), Mathf.Sin(a) * h * 0.4f);
                }
            if (id == 6)
                foreach (var f in fixos) f.gameObject.SetActive(Mathf.Repeat(t, 0.6f) < 0.45f);
            if ((id == 31 || id == 33) && volante != null)
            {
                float c = t % 4f;
                volante.gameObject.SetActive(c < 2.2f); bandeira.gameObject.SetActive(c >= 2.6f);
                volante.localRotation = Quaternion.Euler(-25f, 0, -40f * Mathf.Sin(c * 5.5f));
                bandeira.localRotation = Quaternion.Euler(0, 25f * Mathf.Sin((c - 2.6f) * 12f), 0);
            }
            if (id == 20 && fixos.Count > 0) fixos[0].Rotate(0, 0, 360f * Time.deltaTime, Space.Self);
            if (id == 14) foreach (var f in fixos) f.gameObject.SetActive(Mathf.Repeat(t * 1.6f, 1f) < 0.5f);
        }
    }
}
