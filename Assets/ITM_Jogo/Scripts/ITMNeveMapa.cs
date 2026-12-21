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
                    if (r.name == "Mar") Gelo(r); else FolhasComNeve(r);
            }
            foreach (var t in Object.FindObjectsByType<Terrain>(FindObjectsSortMode.None)) TerrenoBranco(t);
            MontesNaBerma();
        }

        // 21/12: palmeiras, árvores e arbustos dos pacotes ganham folhas nevadas (textura kr_ta_pk_*_neve)
        static readonly Dictionary<string, Material> folhas = new Dictionary<string, Material>();
        static void FolhasComNeve(MeshRenderer r)
        {
            var m = r.sharedMaterial; if (m == null || !m.name.StartsWith("KR_ta_pk_") || m.name.Contains("neve")) return;
            Material nv;
            if (!folhas.TryGetValue(m.name, out nv) || nv == null)
            {
                var t = Resources.Load<Texture2D>("ITM_Teste/kr_" + m.name.Substring(3) + "_neve"); if (t == null) return;
                nv = new Material(m) { mainTexture = t }; if (nv.HasProperty("_BaseMap")) nv.SetTexture("_BaseMap", t); folhas[m.name] = nv;
            }
            r.sharedMaterial = nv;
        }

        static void Gelo(MeshRenderer r)
        {
            var m = r.material;
            if (m.shader != null && m.shader.name.Contains("SimpleWater")) { var lit = Shader.Find("Universal Render Pipeline/Lit"); if (lit != null) m.shader = lit; }   // gelo é sólido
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
                // 21/12 (noite): pedido do Augusto — com NEVE o chão todo passa a ser NEVE de verdade (tipo Lapónia), não a relva
                // pintada de branco. As 4 camadas ficam com a mesma textura de neve (com um tom ligeiramente diferente cada).
                float tom = 1f - i * 0.025f;
                var l = new TerrainLayer
                {
                    diffuseTexture = TexNeve(), normalMapTexture = null, tileSize = new Vector2(8f, 8f), tileOffset = a.tileOffset,
                    smoothness = 0.35f, metallic = 0f,
                    diffuseRemapMin = Vector4.zero, diffuseRemapMax = new Vector4(tom, tom, 1f, 1f),
                };
                novas[i] = l;
            }
            td.terrainLayers = novas;
            t.terrainData = td;
        }

        static Texture2D texNeve;
        static Texture2D TexNeve()   // neve: branco-azulado com montinhos e brilhos (256 px, repete sem costura)
        {
            if (texNeve != null) return texNeve;
            // 21/12: neve verdadeira do pacote Terrain Sample do Augusto (se faltar, faz-se uma por código)
            texNeve = Resources.Load<Texture2D>("ITM_Teste/neve_real");
            if (texNeve != null) return texNeve;
            const int n = 256; texNeve = new Texture2D(n, n, TextureFormat.RGBA32, true) { wrapMode = TextureWrapMode.Repeat, name = "ITM_Neve" };
            var rnd = new System.Random(11);
            for (int y = 0; y < n; y++) for (int x = 0; x < n; x++)
            {
                float u = x / (float)n * Mathf.PI * 2f, v = y / (float)n * Mathf.PI * 2f;
                // ruído "periódico" (sem costura): somas de senos com fases fixas
                float r = 0.5f + 0.18f * Mathf.Sin(u * 3 + Mathf.Sin(v * 2) * 1.3f) * Mathf.Cos(v * 4 + 0.7f) + 0.12f * Mathf.Sin(u * 9 + v * 7) + 0.06f * Mathf.Sin(u * 23 - v * 17);
                float b = 0.86f + r * 0.14f;
                var c = new Color(b * 0.97f, b * 0.985f, Mathf.Min(1f, b * 1.03f), 1f);
                if (rnd.NextDouble() < 0.004) c = new Color(1f, 1f, 1f, 1f);   // brilhos
                texNeve.SetPixel(x, y, c);
            }
            texNeve.Apply(true);
            return texNeve;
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
