using System.Collections.Generic;
using UnityEngine;

namespace ITMJogo
{
    // REMAKE (18/12/2026): a VERSÃO NEVADA de qualquer mapa (quando se escolhe NEVE nas condições da corrida):
    //  - liga a camada "ITM_Neve" feita ao construir o mapa (neve por cima de telhados, muros, carros, árvores...);
    //  - o chão (terreno) fica branco, mantendo o desenho das texturas por baixo;
    //  - montes de neve dos dois lados da estrada (de 4 em 4 m) e a água fica gelada.
    public static class ITMNeveMapa
    {
        public static void Aplicar()
        {
            var cen = GameObject.Find("ITM_Cenario");
            if (cen != null)
            {
                var n = cen.transform.Find("ITM_Neve");
                if (n != null) n.gameObject.SetActive(true);
                foreach (var r in cen.GetComponentsInChildren<MeshRenderer>())
                    if (r.name == "Mar") Gelo(r);
            }
            foreach (var t in Object.FindObjectsByType<Terrain>(FindObjectsSortMode.None)) TerrenoBranco(t);
            MontesNaBerma();
        }

        static void Gelo(MeshRenderer r)
        {
            var m = r.material;
            var c = new Color(0.78f, 0.9f, 1f);
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", c);
            m.color = c;
            if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", 0.92f);
            if (m.HasProperty("_EmissionColor")) m.SetColor("_EmissionColor", new Color(0.05f, 0.08f, 0.1f));
            var cas = r.GetComponent<ITMCascata>(); if (cas != null) cas.enabled = false;   // gelo não corre
        }

        static void TerrenoBranco(Terrain t)
        {
            if (t.terrainData == null || t.terrainData.terrainLayers == null) return;
            var td = Object.Instantiate(t.terrainData);   // cópia: o ficheiro do mapa não muda
            var antigas = td.terrainLayers; var novas = new TerrainLayer[antigas.Length];
            for (int i = 0; i < antigas.Length; i++)
            {
                var a = antigas[i]; if (a == null) continue;
                var l = new TerrainLayer
                {
                    diffuseTexture = a.diffuseTexture, normalMapTexture = a.normalMapTexture, tileSize = a.tileSize, tileOffset = a.tileOffset,
                    smoothness = 0.3f, metallic = 0f,
                    // branco com um bocadinho da textura por baixo (pedras, raízes, carreiros)
                    diffuseRemapMin = new Vector4(0.78f, 0.81f, 0.86f, 0f), diffuseRemapMax = new Vector4(1f, 1f, 1.02f, 1f),
                };
                novas[i] = l;
            }
            td.terrainLayers = novas;
            t.terrainData = td;
        }

        static void MontesNaBerma()
        {
            var pista = ITMPista.Atual != null ? ITMPista.Atual : Object.FindFirstObjectByType<ITMPista>();
            if (pista == null || pista.pontos == null || pista.pontos.Length < 4) return;
            var tmp = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            var malha = tmp.GetComponent<MeshFilter>().sharedMesh;
            Object.Destroy(tmp);
            var lista = new List<CombineInstance>();
            var pts = pista.pontos; int n = pts.Length;
            float acum = 0f; var rnd = new System.Random(7); var ter = Terrain.activeTerrain;
            for (int i = 0; i < n; i++)
            {
                Vector3 a = pts[i], b = pts[(i + 1) % n];
                float d = Vector3.Distance(a, b); acum += d;
                if (acum < 4f || d < 0.01f) continue;
                acum = 0f;
                Vector3 dir = (b - a).normalized, lado = Vector3.Cross(Vector3.up, dir).normalized;
                float larg = pista.larguras != null && i < pista.larguras.Length ? pista.larguras[i] : 7f;
                for (int s = -1; s <= 1; s += 2)
                {
                    float r = (float)rnd.NextDouble();
                    Vector3 p = a + lado * s * (larg + 0.9f + r * 0.8f) + Vector3.down * 0.15f;
                    if (ter != null && Mathf.Abs(ter.SampleHeight(p) + ter.transform.position.y - p.y) > 1.2f) continue;   // pontes e viadutos
                    var e = new Vector3(1.5f + r, 0.5f + 0.35f * r, 5.2f);
                    lista.Add(new CombineInstance { mesh = malha, transform = Matrix4x4.TRS(p, Quaternion.LookRotation(dir, Vector3.up), e) });
                }
            }
            if (lista.Count == 0) return;
            var raiz = new GameObject("ITM_NeveBerma");
            var mat = new Material(Shader.Find("Universal Render Pipeline/Lit") ?? Shader.Find("Standard"));
            var cor = new Color(0.94f, 0.96f, 1f);
            mat.color = cor; if (mat.HasProperty("_BaseColor")) mat.SetColor("_BaseColor", cor);
            if (mat.HasProperty("_Smoothness")) mat.SetFloat("_Smoothness", 0.3f);
            for (int k = 0; k < lista.Count; k += 2000)
            {
                var parte = lista.GetRange(k, Mathf.Min(2000, lista.Count - k)).ToArray();
                var m = new Mesh { indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 };
                m.CombineMeshes(parte, true, true);
                m.RecalculateBounds();
                var g = new GameObject("Montes" + k);
                g.transform.SetParent(raiz.transform, false);
                g.AddComponent<MeshFilter>().sharedMesh = m;
                var mr = g.AddComponent<MeshRenderer>(); mr.sharedMaterial = mat;
                mr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            }
        }
    }
}
