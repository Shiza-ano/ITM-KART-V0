using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
using UnityEngine.Rendering;

namespace ITMPersonagens
{
    public enum Forma { Esfera, Cubo, Cilindro, Capsula, CaixaRedonda, Cone, MeioDisco, Quad }

    public struct DefMaterial
    {
        public string cor, emissao, textura;
        public float liso, metal, emissaoI;
        public bool recorte;

        public DefMaterial(string cor, float liso, float metal, string emissao, float emissaoI, string textura, bool recorte)
        {
            this.cor = cor; this.liso = liso; this.metal = metal; this.emissao = emissao;
            this.emissaoI = emissaoI; this.textura = textura; this.recorte = recorte;
        }
    }

    // Peças de construção das personagens: formas, materiais e esqueleto simples.
    // Funciona com o URP (o Karting Microgame usa URP) e com o Built-in.
    public static class ITMKit
    {
        static readonly Dictionary<string, Mesh> meshes = new Dictionary<string, Mesh>();
        static readonly Dictionary<string, Material> mats = new Dictionary<string, Material>();

        internal static int conta; internal static HashSet<int> ficam; internal static Dictionary<int, float[]> muda;

        public static void LimparCache() { meshes.Clear(); mats.Clear(); }

        public static Transform Raiz(string nome) { return new GameObject(nome).transform; }

        public static Transform Grupo(Transform pai, string nome, float px, float py, float pz, float rx, float ry, float rz)
        {
            var t = new GameObject(nome).transform;
            t.SetParent(pai, false);
            t.localPosition = new Vector3(px, py, pz);
            t.localRotation = Quaternion.Euler(rx, ry, rz);
            return t;
        }

        public static void Parte(Transform pai, string nome, Forma forma, float px, float py, float pz,
            float rx, float ry, float rz, float sx, float sy, float sz, string mat, float param)
        {
            // 22/12: personagens 5.6 — só se criam as peças que ficam por cima da malha nova (ver ITMPele)
            int k = conta++;
            if (ficam != null && !ficam.Contains(k)) return;
            float[] mu; if (muda != null && muda.TryGetValue(k, out mu)) { px = mu[0]; py = mu[1]; pz = mu[2]; sx = mu[3]; sy = mu[4]; sz = mu[5]; }
            var go = new GameObject(nome);
            var t = go.transform;
            t.SetParent(pai, false);
            t.localPosition = new Vector3(px, py, pz);
            t.localRotation = Quaternion.Euler(rx, ry, rz);
            t.localScale = new Vector3(sx, sy, sz);
            go.AddComponent<MeshFilter>().sharedMesh = ObterMesh(forma, param);
            go.AddComponent<MeshRenderer>().sharedMaterial = ObterMaterial(mat);
        }

        public static ITMRig Rig(Transform raiz, Transform pernaE, Transform pernaD, Transform bracoE, Transform bracoD,
            Transform cabeca, Transform cauda, float anguloPerna, float anguloBraco, bool plano)
        {
            var r = raiz.gameObject.AddComponent<ITMRig>();
            r.pernaE = pernaE; r.pernaD = pernaD; r.bracoE = bracoE; r.bracoD = bracoD;
            r.cabeca = cabeca; r.cauda = cauda;
            r.anguloPerna = anguloPerna; r.anguloBraco = anguloBraco; r.plano = plano;
            r.GuardarPoseDePe();
            return r;
        }

        // Articulações extra (cotovelos, joelhos e tronco) usadas pelos emotes.
        public static void Articulacoes(Transform raiz, Transform antebracoE, Transform antebracoD, Transform canelaE, Transform canelaD, Transform tronco)
        {
            var r = raiz.GetComponent<ITMRig>();
            if (r == null) return;
            r.antebracoE = antebracoE; r.antebracoD = antebracoD;
            r.canelaE = canelaE; r.canelaD = canelaD;
            r.tronco = tronco;
        }

        // ---------------------------------------------------------------- meshes
        public static Mesh ObterMesh(Forma f, float param)
        {
            string k = f + "_" + param.ToString("0.###", CultureInfo.InvariantCulture);
            Mesh m;
            if (meshes.TryGetValue(k, out m) && m != null) return m;
            switch (f)
            {
                case Forma.Esfera: m = Primitiva(PrimitiveType.Sphere); break;
                case Forma.Cubo: m = Primitiva(PrimitiveType.Cube); break;
                case Forma.Cilindro: m = Primitiva(PrimitiveType.Cylinder); break;
                case Forma.Capsula: m = Primitiva(PrimitiveType.Capsule); break;
                case Forma.CaixaRedonda: m = CaixaRedonda(param); break;
                case Forma.Cone: m = Cone(); break;
                case Forma.MeioDisco: m = MeioDisco(); break;
                default: m = Quad(); break;
            }
            meshes[k] = m;
            return m;
        }

        static Mesh Primitiva(PrimitiveType t)
        {
            var g = GameObject.CreatePrimitive(t);
            var m = g.GetComponent<MeshFilter>().sharedMesh;
            Object.DestroyImmediate(g);
            return m;
        }

        static float Sg(float x, float p) { return x == 0f ? 0f : Mathf.Sign(x) * Mathf.Pow(Mathf.Abs(x), p); }

        // Caixa com cantos redondos (superelipsóide): param baixo = mais quadrada, 1 = esfera.
        static Mesh CaixaRedonda(float e)
        {
            const int nu = 32, nv = 20;
            var v = new List<Vector3>();
            var uvs = new List<Vector2>();   // remake: UV (v = altura) para os degradês
            var tri = new List<int>();
            for (int j = 0; j <= nv; j++)
            {
                float a = -Mathf.PI / 2f + Mathf.PI * j / nv;
                for (int i = 0; i <= nu; i++)
                {
                    float u = 2f * Mathf.PI * i / nu;
                    float cv = Mathf.Cos(a), sv = Mathf.Sin(a), cu = Mathf.Cos(u), su = Mathf.Sin(u);
                    v.Add(new Vector3(0.5f * Sg(cv, e) * Sg(cu, e), 0.5f * Sg(sv, e), 0.5f * Sg(cv, e) * Sg(su, e)));
                    uvs.Add(new Vector2((float)i / nu, 0.5f + 0.5f * Sg(sv, e)));
                }
            }
            int w = nu + 1;
            for (int j = 0; j < nv; j++)
                for (int i = 0; i < nu; i++)
                {
                    int a = j * w + i, b = a + 1, c = a + w, d = c + 1;
                    tri.Add(a); tri.Add(c); tri.Add(b);
                    tri.Add(b); tri.Add(c); tri.Add(d);
                }
            return Finalizar("CaixaRedonda_" + e.ToString("0.##", CultureInfo.InvariantCulture), v, tri, uvs, true);
        }

        static Mesh Cone()
        {
            const int seg = 18;
            var v = new List<Vector3>();
            var tri = new List<int>();
            for (int i = 0; i < seg; i++)
            {
                float u0 = 2f * Mathf.PI * i / seg, u1 = 2f * Mathf.PI * (i + 1) / seg;
                var a = new Vector3(0.5f * Mathf.Cos(u0), 0, 0.5f * Mathf.Sin(u0));
                var b = new Vector3(0.5f * Mathf.Cos(u1), 0, 0.5f * Mathf.Sin(u1));
                int n = v.Count; v.Add(a); v.Add(b); v.Add(new Vector3(0, 1, 0));
                tri.Add(n); tri.Add(n + 2); tri.Add(n + 1);
                n = v.Count; v.Add(Vector3.zero); v.Add(a); v.Add(b);
                tri.Add(n); tri.Add(n + 1); tri.Add(n + 2);
            }
            return Finalizar("Cone", v, tri, null, false);
        }

        // Meio disco (para sorrisos): lado plano em cima, arco em baixo, espessura em Z.
        static Mesh MeioDisco()
        {
            const int seg = 16;
            var pts = new List<Vector2>();
            for (int i = 0; i <= seg; i++)
            {
                float a = Mathf.PI + Mathf.PI * i / seg;
                pts.Add(new Vector2(0.5f * Mathf.Cos(a), 0.5f * Mathf.Sin(a)));
            }
            var v = new List<Vector3>();
            var tri = new List<int>();
            foreach (float z in new[] { 0.5f, -0.5f })
            {
                int ctr = v.Count; v.Add(new Vector3(0, 0, z));
                int st = v.Count;
                foreach (var p in pts) v.Add(new Vector3(p.x, p.y, z));
                for (int i = 0; i < seg; i++) { tri.Add(ctr); tri.Add(st + i); tri.Add(st + i + 1); }
            }
            for (int i = 0; i < seg; i++)
            {
                int n = v.Count;
                v.Add(new Vector3(pts[i].x, pts[i].y, 0.5f)); v.Add(new Vector3(pts[i + 1].x, pts[i + 1].y, 0.5f));
                v.Add(new Vector3(pts[i].x, pts[i].y, -0.5f)); v.Add(new Vector3(pts[i + 1].x, pts[i + 1].y, -0.5f));
                tri.Add(n); tri.Add(n + 2); tri.Add(n + 1);
                tri.Add(n + 1); tri.Add(n + 2); tri.Add(n + 3);
            }
            int q = v.Count;
            v.Add(new Vector3(-0.5f, 0, 0.5f)); v.Add(new Vector3(0.5f, 0, 0.5f));
            v.Add(new Vector3(-0.5f, 0, -0.5f)); v.Add(new Vector3(0.5f, 0, -0.5f));
            tri.Add(q); tri.Add(q + 1); tri.Add(q + 2);
            tri.Add(q + 1); tri.Add(q + 3); tri.Add(q + 2);
            return Finalizar("MeioDisco", v, tri, null, false);
        }

        // Plano 1x1 virado para +Z (a frente da personagem), com a imagem a ler-se bem de frente.
        static Mesh Quad()
        {
            var m = new Mesh { name = "Quad_ITM" };
            m.vertices = new[] { new Vector3(0.5f, -0.5f, 0), new Vector3(-0.5f, -0.5f, 0), new Vector3(-0.5f, 0.5f, 0), new Vector3(0.5f, 0.5f, 0) };
            m.uv = new[] { new Vector2(0, 0), new Vector2(1, 0), new Vector2(1, 1), new Vector2(0, 1) };
            m.normals = new[] { Vector3.forward, Vector3.forward, Vector3.forward, Vector3.forward };
            m.triangles = new[] { 0, 3, 2, 0, 2, 1 };
            m.RecalculateBounds();
            m.RecalculateTangents();
            return m;
        }

        // Todas as formas são convexas: cada triângulo fica virado para fora do centro.
        static Mesh Finalizar(string nome, List<Vector3> v, List<int> tri, List<Vector2> uv, bool soldar)
        {
            Vector3 mn = v[0], mx = v[0];
            foreach (var p in v) { mn = Vector3.Min(mn, p); mx = Vector3.Max(mx, p); }
            Vector3 ctr = (mn + mx) * 0.5f;
            for (int i = 0; i < tri.Count; i += 3)
            {
                Vector3 a = v[tri[i]], b = v[tri[i + 1]], c = v[tri[i + 2]];
                if (Vector3.Dot(Vector3.Cross(b - a, c - a), (a + b + c) / 3f - ctr) < 0f)
                {
                    int t = tri[i + 1]; tri[i + 1] = tri[i + 2]; tri[i + 2] = t;
                }
            }
            var m = new Mesh { name = nome };
            m.SetVertices(v);
            m.SetTriangles(tri, 0);
            if (uv != null) m.SetUVs(0, uv);
            m.RecalculateNormals();
            if (soldar)
            {
                var n = m.normals;
                var grupos = new Dictionary<Vector3Int, Vector3>();
                for (int i = 0; i < v.Count; i++)
                {
                    var k = Vector3Int.RoundToInt(v[i] * 10000f);
                    Vector3 s;
                    grupos.TryGetValue(k, out s);
                    grupos[k] = s + n[i];
                }
                for (int i = 0; i < v.Count; i++) n[i] = grupos[Vector3Int.RoundToInt(v[i] * 10000f)].normalized;
                m.normals = n;
            }
            m.RecalculateBounds();
            return m;
        }

        // ---------------------------------------------------------------- materiais
        public static Material ObterMaterial(string chave)
        {
            Material m;
            if (mats.TryGetValue(chave, out m) && m != null) return m;
            DefMaterial d;
            if (!ITMMateriais.Defs.TryGetValue(chave, out d) && !ITMMateriaisExtra.Defs.TryGetValue(chave, out d) && !ITMMateriaisHD.Defs.TryGetValue(chave, out d))
                d = new DefMaterial("#ff00ff", 0.3f, 0f, null, 0f, null, false);
            bool urp = GraphicsSettings.currentRenderPipeline != null;
            Shader sh = Shader.Find(urp ? "Universal Render Pipeline/Lit" : "Standard");
            if (sh == null) sh = Shader.Find("Standard");
            m = new Material(sh) { name = "ITM_" + chave };
            Color c = Hex(d.cor);
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", c);
            if (m.HasProperty("_Color")) m.SetColor("_Color", c);
            float liso = d.liso * 0.85f;
            if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", liso);
            if (m.HasProperty("_Glossiness")) m.SetFloat("_Glossiness", liso);
            if (m.HasProperty("_Metallic")) m.SetFloat("_Metallic", d.metal);
            if (!string.IsNullOrEmpty(d.emissao))
            {
                m.EnableKeyword("_EMISSION");
                m.SetColor("_EmissionColor", Hex(d.emissao) * d.emissaoI);
                m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeEmissive;
            }
            if (!string.IsNullOrEmpty(d.textura) && d.textura.StartsWith("grad:"))
            {
                // remake: degradê vertical (em baixo a cor do "grad:", em cima a cor do material)
                var tex = Degrade(d.textura.Substring(5), d.cor);
                if (m.HasProperty("_BaseMap")) m.SetTexture("_BaseMap", tex);
                if (m.HasProperty("_MainTex")) m.SetTexture("_MainTex", tex);
                if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", Color.white);
                if (m.HasProperty("_Color")) m.SetColor("_Color", Color.white);
            }
            else if (!string.IsNullOrEmpty(d.textura))
            {
                var tex = Resources.Load<Texture2D>("ITM_Decals/" + d.textura);
                if (tex != null)
                {
                    if (m.HasProperty("_BaseMap")) m.SetTexture("_BaseMap", tex);
                    if (m.HasProperty("_MainTex")) m.SetTexture("_MainTex", tex);
                }
                else Debug.LogWarning("ITM: falta a textura Resources/ITM_Decals/" + d.textura);
            }
            if (d.recorte)
            {
                if (urp)
                {
                    m.SetFloat("_AlphaClip", 1f);
                    m.SetFloat("_Cutoff", 0.5f);
                    m.EnableKeyword("_ALPHATEST_ON");
                }
                else
                {
                    m.SetFloat("_Mode", 1f);
                    m.SetFloat("_Cutoff", 0.5f);
                    m.EnableKeyword("_ALPHATEST_ON");
                }
                m.SetOverrideTag("RenderType", "TransparentCutout");
                m.renderQueue = (int)RenderQueue.AlphaTest;
            }
            mats[chave] = m;
            return m;
        }

        // "grad:#baixo" ou "grad:#baixo:0.4" (0.4 = onde o degradê começa, de 0 a 1 de baixo para cima)
        static Texture2D Degrade(string spec, string corTopo)
        {
            var partes = spec.Split(':');
            Color baixo = Hex(partes[0]), cima = Hex(corTopo);
            float ini = 0f;
            if (partes.Length > 1) float.TryParse(partes[1], NumberStyles.Float, CultureInfo.InvariantCulture, out ini);
            var t = new Texture2D(4, 64, TextureFormat.RGBA32, false) { name = "ITM_Grad", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            for (int y = 0; y < 64; y++)
            {
                float k = Mathf.Clamp01((y / 63f - ini) / Mathf.Max(0.05f, 1f - ini));
                k = k * k * (3f - 2f * k);
                var c = Color.Lerp(baixo, cima, k);
                for (int x = 0; x < 4; x++) t.SetPixel(x, y, c);
            }
            t.Apply(false, true);
            coresDegrade[t] = new KeyValuePair<Color, Color>(cima, baixo);
            return t;
        }

        // REMAKE: as versões (prata, ouro, possuído, equipas) pintam pela cor do material; nos degradês a cor fica
        // branca e a cor verdadeira está na textura, por isso guardam-se aqui as duas pontas de cada degradê
        static readonly Dictionary<Texture, KeyValuePair<Color, Color>> coresDegrade = new Dictionary<Texture, KeyValuePair<Color, Color>>();
        static readonly Dictionary<int, Texture2D> cinzas = new Dictionary<int, Texture2D>();

        public static bool CoresDoDegrade(Material m, out Color topo, out Color baixo)
        {
            topo = baixo = Color.white;
            if (m == null) return false;
            Texture t = m.HasProperty("_BaseMap") ? m.GetTexture("_BaseMap") : m.HasProperty("_MainTex") ? m.GetTexture("_MainTex") : null;
            KeyValuePair<Color, Color> kv;
            if (t == null || !coresDegrade.TryGetValue(t, out kv)) return false;
            topo = kv.Key; baixo = kv.Value; return true;
        }

        // REMAKE: antes de repintar um material (versões, equipas, possuído...): a cor do topo do degradê passa para a
        // cor do material e a textura fica um degradê cinzento com a mesma sombra; assim o código antigo continua a funcionar
        public static void DegradeParaCor(Material m)
        {
            Color topo, baixo;
            if (!CoresDoDegrade(m, out topo, out baixo)) return;
            float lt = topo.r * 0.3f + topo.g * 0.59f + topo.b * 0.11f, lb = baixo.r * 0.3f + baixo.g * 0.59f + baixo.b * 0.11f;
            var cinza = DegradeCinzento(Mathf.Clamp(lb / Mathf.Max(0.01f, lt), 0.35f, 1f));
            if (m.HasProperty("_BaseMap")) m.SetTexture("_BaseMap", cinza);
            if (m.HasProperty("_MainTex")) m.SetTexture("_MainTex", cinza);
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", topo);
            if (m.HasProperty("_Color")) m.SetColor("_Color", topo);
        }

        // degradê cinzento (branco em cima, "escuro" em baixo) para multiplicar por uma cor nova
        public static Texture2D DegradeCinzento(float escuro)
        {
            int k = Mathf.RoundToInt(Mathf.Clamp01(escuro) * 20f);
            Texture2D t;
            if (cinzas.TryGetValue(k, out t) && t != null) return t;
            t = new Texture2D(4, 64, TextureFormat.RGBA32, false) { name = "ITM_GradCinza", wrapMode = TextureWrapMode.Clamp, filterMode = FilterMode.Bilinear };
            float v0 = k / 20f;
            for (int y = 0; y < 64; y++)
            {
                float a = y / 63f; a = a * a * (3f - 2f * a);
                var c = Color.Lerp(new Color(v0, v0, v0), Color.white, a);
                for (int x = 0; x < 4; x++) t.SetPixel(x, y, c);
            }
            t.Apply(false, true);
            cinzas[k] = t;
            return t;
        }

        public static Color Hex(string s)
        {
            Color c;
            return ColorUtility.TryParseHtmlString(s, out c) ? c : Color.magenta;
        }
    }
}
