using System.Collections.Generic;
using UnityEngine;

namespace ITMJogo
{
    // V2 POSSUÍDOS MELHORADOS (todos menos os 2 Imponentes, que têm peças próprias):
    //  - FUMO roxo-escuro a sair dos pés e BRASAS violeta a subir;
    //  - AURÉOLA PARTIDA (6 pedaços de anel a brilhar) a rodar devagar por cima da cabeça;
    //  - 3 FRAGMENTOS de cristal escuro a orbitar à volta do corpo (sobem e descem);
    //  - pulsação do brilho dos olhos/detalhes (respira ao ritmo do fumo).
    // Tudo à escala da personagem (mede a altura dela), sem luzes novas.
    public class ITMPossuidoFX : MonoBehaviour
    {
        Transform aureola, orbita; readonly List<Transform> fragmentos = new List<Transform>();
        float altura = 1f, fase;
        static Material matPart, matHalo, matCristal;

        public static void Por(GameObject go)
        {
            if (go == null || go.GetComponent<ITMPossuidoFX>() != null) return;
            go.AddComponent<ITMPossuidoFX>();
        }

        void Start()
        {
            var rs = GetComponentsInChildren<Renderer>();
            Bounds b = new Bounds(transform.position, Vector3.zero); bool tem = false;
            foreach (var r in rs) { if (r is ParticleSystemRenderer) continue; if (!tem) { b = r.bounds; tem = true; } else b.Encapsulate(r.bounds); }
            float esc = Mathf.Max(0.0001f, transform.lossyScale.y);
            altura = Mathf.Max(0.3f, b.size.y / esc);
            float largura = Mathf.Max(0.2f, Mathf.Max(b.size.x, b.size.z) / esc);
            fase = Random.value * 6f;
            if (matPart == null) { var s = Shader.Find("Sprites/Default"); if (s != null) matPart = new Material(s); }
            if (matHalo == null) matHalo = ITMEstiloNovo.Toon(new Color(0.78f, 0.35f, 1f), null, 1.6f, 0f, 0.4f);
            if (matCristal == null) matCristal = ITMEstiloNovo.Toon(new Color(0.16f, 0.05f, 0.26f), null, 0.35f, 0.006f, 0.9f, 0f, 0.6f);
            int camada = gameObject.layer;
            // fumo e brasas
            Particulas("FumoPossuido", new Vector3(0, altura * 0.05f, 0), largura * 0.45f, new Color(0.18f, 0.05f, 0.3f, 0.55f), new Color(0.05f, 0.01f, 0.1f, 0f),
                       altura * 0.22f, altura * 0.12f, 1.8f, 14f, 0.15f, camada);
            Particulas("BrasasPossuido", new Vector3(0, altura * 0.2f, 0), largura * 0.4f, new Color(0.9f, 0.45f, 1f, 1f), new Color(0.6f, 0.1f, 1f, 0f),
                       altura * 0.03f, altura * 0.35f, 1.4f, 10f, -0.05f, camada);
            // auréola partida por cima da cabeça
            aureola = new GameObject("AureolaPartida").transform; aureola.SetParent(transform, false);
            aureola.localPosition = new Vector3(0, altura * 1.08f, -altura * 0.04f);
            aureola.localRotation = Quaternion.Euler(14f, 0, 0);
            float r0 = largura * 0.32f;
            for (int k = 0; k < 6; k++)
            {
                if (k == 4) continue;   // falta um pedaço: está PARTIDA
                float a = k * 60f;
                var g = GameObject.CreatePrimitive(PrimitiveType.Cube);
                Destroy(g.GetComponent<Collider>());
                g.layer = camada;
                g.transform.SetParent(aureola, false);
                g.transform.localPosition = new Vector3(Mathf.Sin(a * Mathf.Deg2Rad) * r0, (k % 2) * altura * 0.015f, Mathf.Cos(a * Mathf.Deg2Rad) * r0);
                g.transform.localRotation = Quaternion.Euler(0, a + 90f, k * 7f);
                g.transform.localScale = new Vector3(r0 * 0.95f, altura * 0.022f, altura * 0.03f);
                var rr = g.GetComponent<Renderer>(); rr.sharedMaterial = matHalo; rr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            }
            // fragmentos de cristal a orbitar
            orbita = new GameObject("Orbita").transform; orbita.SetParent(transform, false); orbita.localPosition = new Vector3(0, altura * 0.55f, 0);
            for (int k = 0; k < 3; k++)
            {
                var g = GameObject.CreatePrimitive(PrimitiveType.Cube);
                Destroy(g.GetComponent<Collider>());
                g.layer = camada;
                g.transform.SetParent(orbita, false);
                float a = k * 120f * Mathf.Deg2Rad;
                g.transform.localPosition = new Vector3(Mathf.Sin(a) * largura * 0.75f, 0, Mathf.Cos(a) * largura * 0.75f);
                g.transform.localRotation = Quaternion.Euler(45f, k * 30f, 45f);
                g.transform.localScale = new Vector3(altura * 0.05f, altura * 0.11f, altura * 0.05f);
                var rr = g.GetComponent<Renderer>(); rr.sharedMaterial = matCristal; rr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                fragmentos.Add(g.transform);
            }
        }

        void Particulas(string nome, Vector3 pos, float raio, Color c0, Color c1, float tamanho, float subida, float vida, float taxa, float gravidade, int camada)
        {
            var go = new GameObject(nome); go.layer = camada;
            go.transform.SetParent(transform, false); go.transform.localPosition = pos;
            go.transform.localRotation = Quaternion.Euler(-90f, 0, 0);
            var ps = go.AddComponent<ParticleSystem>();
            ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            var m = ps.main; m.loop = true; m.startLifetime = vida; m.startSpeed = subida / vida;
            m.startSize = new ParticleSystem.MinMaxCurve(tamanho * 0.6f, tamanho); m.gravityModifier = gravidade;
            m.maxParticles = 60; m.simulationSpace = ParticleSystemSimulationSpace.World; m.scalingMode = ParticleSystemScalingMode.Hierarchy;
            m.startColor = c0;
            var sh = ps.shape; sh.shapeType = ParticleSystemShapeType.Circle; sh.radius = raio;
            var em = ps.emission; em.rateOverTime = taxa;
            var col = ps.colorOverLifetime; col.enabled = true;
            var g = new Gradient();
            g.SetKeys(new[] { new GradientColorKey(c0, 0f), new GradientColorKey(c1, 1f) },
                      new[] { new GradientAlphaKey(0f, 0f), new GradientAlphaKey(c0.a, 0.2f), new GradientAlphaKey(0f, 1f) });
            col.color = new ParticleSystem.MinMaxGradient(g);
            var r = go.GetComponent<ParticleSystemRenderer>();
            if (matPart != null) r.sharedMaterial = matPart;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            ps.Play();
        }

        void Update()
        {
            float t = Time.time + fase;
            if (aureola != null) aureola.Rotate(0f, 25f * Time.deltaTime, 0f, Space.Self);
            if (orbita != null)
            {
                orbita.Rotate(0f, 60f * Time.deltaTime, 0f, Space.Self);
                for (int k = 0; k < fragmentos.Count; k++)
                {
                    var f = fragmentos[k]; if (f == null) continue;
                    var p = f.localPosition; p.y = Mathf.Sin(t * 1.6f + k * 2.1f) * altura * 0.18f; f.localPosition = p;
                    f.Rotate(90f * Time.deltaTime, 40f * Time.deltaTime, 0f, Space.Self);
                }
            }
            if (matHalo != null && matHalo.HasProperty("_Emissao"))
                matHalo.SetColor("_Emissao", new Color(0.78f, 0.35f, 1f) * (1.1f + 0.5f * Mathf.Sin(t * 2.2f)));
        }
    }
}
