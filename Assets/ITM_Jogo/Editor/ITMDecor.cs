using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace ITMJogo.Editor
{
    // Peças de cenário dos mapas ITM (casas, Cristo, cascata, arco, palmeiras, moedas, caixas...).
    // Cada objeto vem do ficheiro do mapa (gerado em Python) com tipo, posição, rotação, escala e cor.
    static partial class ITMDecor
    {
        public struct O
        {
            public string t; public float x, y, z, yaw, sx, sy, sz; public int cor;
            public O(ObjMapa m)
            {
                t = m.t; x = m.p[0]; y = m.p[1]; z = m.p[2]; yaw = m.r;
                sx = m.s[0]; sy = m.s[1]; sz = m.s[2]; cor = m.c;
            }
        }

        public static string PastaGerado = "Assets/ITM_Jogo/Mapas/Gerado/Comum";
        const string PastaTex = "Assets/ITM_Jogo/Favela/Texturas/";
        public const int LayerIgnorar = 2, LayerAmbiente = 10, LayerPista = 11;

        public static readonly Color[] CoresCasas =
        {
            new Color(0.93f, 0.36f, 0.58f), new Color(0.99f, 0.82f, 0.25f), new Color(0.25f, 0.80f, 0.80f), new Color(0.98f, 0.56f, 0.20f),
            new Color(0.60f, 0.86f, 0.25f), new Color(0.60f, 0.38f, 0.82f), new Color(0.88f, 0.26f, 0.24f), new Color(0.30f, 0.50f, 0.92f),
        };

        static Mesh malhaCubo, malhaCilindro, malhaEsfera, malhaQuad;
        public static System.Random rnd = new System.Random(2026);

        public static void Preparar(string pastaMapa)
        {
            PastaGerado = pastaMapa;
            ITMJogoMenu.CriarPasta(PastaGerado + "/Malhas");
            ITMJogoMenu.CriarPasta("Assets/ITM_Jogo/Mapas/Gerado/Materiais");
            rnd = new System.Random(2026);
            mats.Clear();
            ObterMalhasPrimitivas();
        }
        // ------------------------------------------------------------ materiais e malhas
        public static void ObterMalhasPrimitivas()
        {
            foreach (var t in new[] { PrimitiveType.Cube, PrimitiveType.Cylinder, PrimitiveType.Sphere, PrimitiveType.Quad })
            {
                var g = GameObject.CreatePrimitive(t);
                var m = g.GetComponent<MeshFilter>().sharedMesh;
                if (t == PrimitiveType.Cube) malhaCubo = m;
                else if (t == PrimitiveType.Cylinder) malhaCilindro = m;
                else if (t == PrimitiveType.Sphere) malhaEsfera = m;
                else malhaQuad = m;
                Object.DestroyImmediate(g);
            }
            // v0.6.1: esfera mais leve para o cenário (a do Unity tem 515 vértices; o Submerso tinha ~1800 esferas
            // e o Natal ~400 = quase um milhão de vértices só em bolas -> lag). Esta tem 10 x 18 faixas.
            malhaEsfera = EsferaBaixa();
        }

        static Mesh EsferaBaixa()
        {
            string caminho = PastaGerado + "/Malhas/EsferaBaixa.asset";
            var existente = AssetDatabase.LoadAssetAtPath<Mesh>(caminho);
            if (existente != null) return existente;
            const int lat = 10, lon = 18;
            var v = new List<Vector3>(); var n = new List<Vector3>(); var uv = new List<Vector2>(); var tri = new List<int>();
            for (int i = 0; i <= lat; i++)
            {
                float a = Mathf.PI * i / lat;
                for (int j = 0; j <= lon; j++)
                {
                    float b = 2f * Mathf.PI * j / lon;
                    var d = new Vector3(Mathf.Sin(a) * Mathf.Cos(b), Mathf.Cos(a), Mathf.Sin(a) * Mathf.Sin(b));
                    v.Add(d * 0.5f); n.Add(d); uv.Add(new Vector2(j / (float)lon, 1f - i / (float)lat));
                }
            }
            for (int i = 0; i < lat; i++)
                for (int j = 0; j < lon; j++)
                {
                    int a0 = i * (lon + 1) + j, a1 = a0 + 1, b0 = a0 + lon + 1, b1 = b0 + 1;
                    tri.Add(a0); tri.Add(a1); tri.Add(b0);
                    tri.Add(a1); tri.Add(b1); tri.Add(b0);
                }
            var m = new Mesh { name = "EsferaBaixa" };
            m.SetVertices(v); m.SetNormals(n); m.SetUVs(0, uv); m.SetTriangles(tri, 0);
            m.RecalculateBounds();
            AssetDatabase.CreateAsset(m, caminho);
            return m;
        }

        static readonly Dictionary<string, Material> mats = new Dictionary<string, Material>();

        public static Material Mat(string nome, Color cor, string tex = null, float brilho = 0.15f, Color? emissao = null, Vector2? tiling = null, bool recorte = false, float metal = 0f)
        {
            string caminho = "Assets/ITM_Jogo/Mapas/Gerado/Materiais/" + nome + ".mat";
            Material m;
            if (mats.TryGetValue(nome, out m) && m != null) return m;
            m = AssetDatabase.LoadAssetAtPath<Material>(caminho);
            bool novo = m == null;
            var sh = Shader.Find("Universal Render Pipeline/Lit");
            if (sh == null) sh = Shader.Find("Standard");
            if (novo) m = new Material(sh);
            else m.shader = sh;
            m.SetColor("_BaseColor", cor);
            m.color = cor;
            Texture2D t = null;
            if (tex != null)
            {
                t = AssetDatabase.LoadAssetAtPath<Texture2D>(tex.StartsWith("Assets/") ? tex : PastaTex + tex + ".png");
                if (t != null) { m.SetTexture("_BaseMap", t); m.mainTexture = t; }
                // REMAKE: texturas com normal map ao lado (<nome>_n.png) — estradas e chão dos materiais Poly Haven
                if (t != null && !tex.StartsWith("Assets/"))
                {
                    var nm = AssetDatabase.LoadAssetAtPath<Texture2D>(PastaTex + tex + "_n.png");
                    if (nm != null) { m.SetTexture("_BumpMap", nm); m.EnableKeyword("_NORMALMAP"); m.SetFloat("_BumpScale", 1f); }
                }
            }
            Vector2 til = tiling ?? Vector2.one;
            m.SetTextureScale("_BaseMap", til);
            m.mainTextureScale = til;
            m.SetFloat("_Smoothness", brilho);
            m.SetFloat("_Metallic", metal);
            if (emissao.HasValue)
            {
                m.EnableKeyword("_EMISSION");
                m.SetColor("_EmissionColor", emissao.Value);
                if (t != null) m.SetTexture("_EmissionMap", t);
                m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeEmissive;
            }
            else m.DisableKeyword("_EMISSION");
            if (recorte)
            {
                m.SetFloat("_AlphaClip", 1f);
                m.SetFloat("_Cutoff", 0.5f);
                m.EnableKeyword("_ALPHATEST_ON");
                m.SetOverrideTag("RenderType", "TransparentCutout");
                m.renderQueue = (int)RenderQueue.AlphaTest;
                m.SetFloat("_Cull", 0f); // dos dois lados
            }
            // 24/12: TEXTURAS sem normal map próprio passam para o ITM/Parede (relevo tirado da imagem, partes lisas e ásperas, luz de borda); as folhas para o ITM/Folha
            if (recorte && nome.StartsWith("KR_ta_")) { var sf = Resources.Load<Shader>("ITM_Shaders/ITM_Folha"); if (sf != null) { m.shader = sf; m.renderQueue = (int)RenderQueue.AlphaTest; } }
            else if (t != null && !recorte && !emissao.HasValue && metal < 0.3f && !m.IsKeywordEnabled("_NORMALMAP"))
            {
                var sp = Resources.Load<Shader>("ITM_Shaders/ITM_Parede"); var det = Resources.Load<Texture2D>("ITM_Shaders/parede_detalhe");
                if (sp != null && det != null) { m.shader = sp; m.SetTexture("_BaseMap", t); m.SetTextureScale("_BaseMap", til); m.SetTexture("_Detalhe", det); m.SetFloat("_Forca", 0.55f); m.SetFloat("_Relevo", 1f); m.SetFloat("_Rugoso", 0.45f); m.SetFloat("_Smoothness", brilho); }
            }
            if (novo) AssetDatabase.CreateAsset(m, caminho);
            else EditorUtility.SetDirty(m);
            mats[nome] = m;
            return m;
        }

        // Cria uma primitiva já com material; sem colisor, a não ser que se peça.
        public static GameObject Prim(PrimitiveType tipo, Transform pai, string nome, Vector3 pos, Vector3 rot, Vector3 esc, Material m, bool colisor = false)
        {
            var g = GameObject.CreatePrimitive(tipo);
            g.name = nome;
            g.transform.SetParent(pai, false);
            g.transform.localPosition = pos;
            g.transform.localRotation = Quaternion.Euler(rot);
            g.transform.localScale = esc;
            g.GetComponent<Renderer>().sharedMaterial = m;
            var c = g.GetComponent<Collider>();
            if (!colisor && c != null) Object.DestroyImmediate(c);
            else if (c != null) g.layer = LayerAmbiente;
            return g;
        }

        public static Transform Grupo(Transform pai, string nome, float x, float y, float z, float yaw)
        {
            var g = new GameObject(nome).transform;
            g.SetParent(pai, false);
            g.localPosition = new Vector3(x, y, z);
            g.localRotation = Yaw(yaw);
            return g;
        }

        public static Quaternion Yaw(float y) { return Quaternion.Euler(0f, y, 0f); }

        public static float R(float a, float b) { return a + (float)rnd.NextDouble() * (b - a); }

        // Junta muitas peças numa malha por material (muito mais leve para o jogo).
        public class Juntador
        {
            // v0.6.1: junta por material E por zona do mapa (quadrados de 80 m), para a câmara não desenhar
            // o mapa inteiro de uma vez (o Unity só corta o que está fora do ecrã por objeto).
            const float Zona = 130f;   // 22/12: era 80 (o dobro das malhas para desenhar)
            readonly Dictionary<Material, Dictionary<Vector2Int, List<CombineInstance>>> grupos = new Dictionary<Material, Dictionary<Vector2Int, List<CombineInstance>>>();
            public void Add(Mesh m, Matrix4x4 mtx, Material mat) { Add(m, mtx, mat, 0); }
            public bool semNeve;   // REMAKE: a própria camada de neve não ganha neve por cima
            public void Add(Mesh m, Matrix4x4 mtx, Material mat, int sub)
            {
                if (!semNeve) RegistarNeve(m, mtx, mat);
                Dictionary<Vector2Int, List<CombineInstance>> porZona;
                if (!grupos.TryGetValue(mat, out porZona)) grupos[mat] = porZona = new Dictionary<Vector2Int, List<CombineInstance>>();
                Vector4 c = mtx.GetColumn(3);
                var zona = new Vector2Int(Mathf.FloorToInt(c.x / Zona), Mathf.FloorToInt(c.z / Zona));
                List<CombineInstance> l;
                if (!porZona.TryGetValue(zona, out l)) porZona[zona] = l = new List<CombineInstance>();
                l.Add(new CombineInstance { mesh = m, transform = mtx, subMeshIndex = sub });
            }
            // 21/12 (noite, desempenho): cada cor lisa era um material e cada material x zona uma malha — a Favela chegava a 9896
            // lotes por imagem. Agora as cores lisas ("G_RRGGBB") de cada zona vão todas numa malha só, a ler a cor de uma paleta.
            static bool Lisa(Material m) { return m != null && m.name.Length == 8 && m.name.StartsWith("G_"); }
            void JuntarLisas(string nome)
            {
                var lisas = new List<Material>(); foreach (var g in grupos) if (Lisa(g.Key)) lisas.Add(g.Key);
                if (lisas.Count < 2) return;
                const int N = 64;
                var tx = new Texture2D(N, N, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp, name = nome + "_Paleta" };
                var px = new Color32[N * N]; var zonas = new Dictionary<Vector2Int, List<CombineInstance>>();
                for (int i = 0; i < lisas.Count && i < N * N; i++)
                {
                    px[i] = lisas[i].GetColor("_BaseColor"); px[i].a = 255;
                    var uv0 = new Vector2((i % N + 0.5f) / N, (i / N + 0.5f) / N);
                    foreach (var z in grupos[lisas[i]])
                    {
                        var m = new Mesh { indexFormat = IndexFormat.UInt32 }; m.CombineMeshes(z.Value.ToArray(), true, true);
                        var uv = new Vector2[m.vertexCount]; for (int q = 0; q < uv.Length; q++) uv[q] = uv0; m.uv = uv; m.uv2 = null;
                        List<CombineInstance> l; if (!zonas.TryGetValue(z.Key, out l)) zonas[z.Key] = l = new List<CombineInstance>();
                        l.Add(new CombineInstance { mesh = m, transform = Matrix4x4.identity });
                    }
                    grupos.Remove(lisas[i]);
                }
                tx.SetPixels32(px); tx.Apply();
                string ct = PastaGerado + "/Malhas/" + nome + "_Paleta.asset"; AssetDatabase.DeleteAsset(ct); AssetDatabase.CreateAsset(tx, ct);
                string cm = PastaGerado + "/Malhas/" + nome + "_Paleta.mat"; AssetDatabase.DeleteAsset(cm);
                var mat = new Material(Shader.Find("Universal Render Pipeline/Lit")) { name = "Paleta" }; mat.SetTexture("_BaseMap", tx); mat.SetFloat("_Smoothness", 0.2f); mat.SetFloat("_Metallic", 0f);
                // 23/12: a cor lisa ganha matéria (grão, manchas, escorridos, relevo): shader ITM/Parede com o detalhe em metros do mundo
                var shp = Resources.Load<Shader>("ITM_Shaders/ITM_Parede"); var det = Resources.Load<Texture2D>("ITM_Shaders/parede_detalhe");
                if (shp != null && det != null) { mat.shader = shp; mat.SetTexture("_BaseMap", tx); mat.SetTexture("_Detalhe", det); mat.SetFloat("_Smoothness", 0.2f); mat.SetFloat("_Metallic", 0f); mat.SetFloat("_Forca", 1f); }
                AssetDatabase.CreateAsset(mat, cm); grupos[mat] = zonas;
            }

            public void Criar(Transform pai, string nome)
            {
                int k = 0;
                JuntarLisas(nome);
                // 21/12 (noite): o Unity fazia um "refresh" por cada malha gravada (milhares na Favela: o 2b demorava ~1 h).
                // Agora grava tudo num só lote.
                AssetDatabase.StartAssetEditing();
                try {
                foreach (var porMat in grupos)
                foreach (var kz in porMat.Value)
                {
                    var kv = new KeyValuePair<Material, List<CombineInstance>>(porMat.Key, kz.Value);
                    var mesh = new Mesh { name = nome + "_" + k, indexFormat = IndexFormat.UInt32 };
                    mesh.CombineMeshes(kv.Value.ToArray(), true, true);
                    mesh.RecalculateBounds();
                    string caminho = PastaGerado + "/Malhas/" + nome + "_" + k + ".asset";
                    AssetDatabase.DeleteAsset(caminho);
                    AssetDatabase.CreateAsset(mesh, caminho);
                    var go = new GameObject(nome + "_" + kv.Key.name);
                    go.transform.SetParent(pai, false);
                    go.AddComponent<MeshFilter>().sharedMesh = mesh;
                    var mrk = go.AddComponent<MeshRenderer>(); mrk.sharedMaterial = kv.Key;
                    if (kv.Key.name.EndsWith("_ss")) mrk.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                    // sem "BatchingStatic": já é uma malha junta (o static batching só duplicava a memória)
                    GameObjectUtility.SetStaticEditorFlags(go, StaticEditorFlags.OccluderStatic | StaticEditorFlags.OccludeeStatic);
                    k++;
                }
                } finally { AssetDatabase.StopAssetEditing(); }
            }
        }

        // v0.9u CASAS DA FAVELA refeitas: fachadas pintadas com janelas de grade, portas, lojas e grafitis (4 texturas),
        // casas por acabar em tijolo baiano, um 2.º andar recuado em quase metade, lajes com ferros à espera,
        // caixas de água azuis, antenas parabólicas, estendais com roupa e toldos.
        static readonly Color[] CoresFavela =
        {
            new Color(0.98f, 0.55f, 0.70f), new Color(1f, 0.86f, 0.35f), new Color(0.40f, 0.85f, 0.82f), new Color(1f, 0.64f, 0.32f),
            new Color(0.62f, 0.88f, 0.45f), new Color(0.72f, 0.58f, 0.92f), new Color(0.96f, 0.42f, 0.38f), new Color(0.48f, 0.68f, 0.98f),
            new Color(0.97f, 0.95f, 0.90f), new Color(0.98f, 0.78f, 0.62f),
        };

        static Material ParedeFavela(int cor, out bool bloco)
        {
            bloco = rnd.NextDouble() < 0.18;
            if (bloco) return Mat("Favela_Bloco", Color.white, "favela_bloco", 0.05f);
            int v = rnd.Next(4), c = cor % CoresFavela.Length;
            return Mat("Favela_" + c + "_" + v, CoresFavela[c], "favela_casa" + v, 0.08f);
        }

        static void Casa(Juntador j, O o)
        {
            var rot = Yaw(o.yaw);
            var basePos = new Vector3(o.x, o.y, o.z);
            bool bloco;
            var parede = ParedeFavela(o.cor + rnd.Next(3), out bloco);
            var laje = Mat("Laje", new Color(0.62f, 0.60f, 0.57f), null, 0.05f);
            var ferro = Mat("Vergalhao", new Color(0.30f, 0.20f, 0.16f), null, 0.3f, null, null, false, 0.4f);
            // corpo (rés-do-chão) + laje
            j.Add(malhaCubo, Matrix4x4.TRS(basePos + Vector3.up * (o.sy * 0.5f), rot, new Vector3(o.sx, o.sy, o.sz)), parede);
            j.Add(malhaCubo, Matrix4x4.TRS(basePos + Vector3.up * (o.sy + 0.12f), rot, new Vector3(o.sx + 0.35f, 0.25f, o.sz + 0.35f)), laje);
            float topo = o.sy + 0.25f;
            Vector3 cimaOff = Vector3.zero; float cx = o.sx, cz = o.sz;
            // 2.º andar recuado (muitas vezes ainda em tijolo)
            if (rnd.NextDouble() < 0.45)
            {
                cx = o.sx * R(0.55f, 0.85f); cz = o.sz * R(0.55f, 0.85f);
                float h2 = R(2.5f, 3.2f);
                cimaOff = rot * new Vector3(R(-(o.sx - cx) * 0.5f, (o.sx - cx) * 0.5f), 0, R(-(o.sz - cz) * 0.5f, (o.sz - cz) * 0.5f));
                bool b2;
                var p2 = rnd.NextDouble() < 0.5 ? Mat("Favela_Bloco", Color.white, "favela_bloco", 0.05f) : ParedeFavela(o.cor + 3, out b2);
                j.Add(malhaCubo, Matrix4x4.TRS(basePos + cimaOff + Vector3.up * (topo + h2 * 0.5f), rot, new Vector3(cx, h2, cz)), p2);
                j.Add(malhaCubo, Matrix4x4.TRS(basePos + cimaOff + Vector3.up * (topo + h2 + 0.1f), rot, new Vector3(cx + 0.3f, 0.2f, cz + 0.3f)), laje);
                topo += h2 + 0.2f;
            }
            // ferros à espera do próximo andar (nos 4 cantos)
            if (rnd.NextDouble() < 0.32)
                for (int k = 0; k < 4; k++)
                {
                    var c = rot * new Vector3((k % 2 == 0 ? -0.5f : 0.5f) * (cx - 0.3f), 0, (k < 2 ? -0.5f : 0.5f) * (cz - 0.3f));
                    j.Add(malhaCilindro, Matrix4x4.TRS(basePos + cimaOff + c + Vector3.up * (topo + 0.45f), Quaternion.identity, new Vector3(0.08f, 0.45f, 0.08f)), ferro);
                }
            // caixa de água azul (clássico das favelas)
            if (rnd.NextDouble() < 0.4)
            {
                var off = rot * new Vector3(R(-cx * 0.25f, cx * 0.25f), 0, R(-cz * 0.25f, cz * 0.25f));
                j.Add(malhaCilindro, Matrix4x4.TRS(basePos + cimaOff + off + Vector3.up * (topo + 0.55f), Quaternion.identity, new Vector3(1.1f, 0.45f, 1.1f)), Mat("CaixaAgua", new Color(0.18f, 0.48f, 0.82f), null, 0.4f));
                j.Add(malhaCilindro, Matrix4x4.TRS(basePos + cimaOff + off + Vector3.up * (topo + 1.03f), Quaternion.identity, new Vector3(1.15f, 0.04f, 1.15f)), Mat("CaixaAguaTampa", new Color(0.12f, 0.36f, 0.68f), null, 0.4f));
            }
            // antena parabólica
            if (rnd.NextDouble() < 0.12)
            {
                var off = rot * new Vector3(cx * 0.35f, 0, -cz * 0.3f);
                j.Add(malhaCilindro, Matrix4x4.TRS(basePos + cimaOff + off + Vector3.up * (topo + 0.5f), rot * Quaternion.Euler(-55, 0, 0), new Vector3(0.9f, 0.04f, 0.9f)), Mat("Parabolica", new Color(0.88f, 0.88f, 0.86f), null, 0.3f));
            }
            // estendal com roupa colorida na laje de baixo
            if (rnd.NextDouble() < 0.14)
            {
                var a = rot * new Vector3(0, 0, -o.sz * 0.5f - 0.35f);
                j.Add(malhaCubo, Matrix4x4.TRS(basePos + a + Vector3.up * (o.sy * 0.78f), rot, new Vector3(o.sx * 0.8f, 0.03f, 0.03f)), ferro);
                for (int k = 0; k < 3; k++)
                {
                    var c = CoresCasas[(o.cor + k * 3) % CoresCasas.Length];
                    j.Add(malhaCubo, Matrix4x4.TRS(basePos + a + rot * new Vector3((k - 1) * o.sx * 0.25f, 0, 0) + Vector3.up * (o.sy * 0.78f - 0.35f), rot, new Vector3(0.6f, 0.65f, 0.03f)), Mat("Roupa_" + ((o.cor + k * 3) % 8), c, null, 0.1f));
                }
            }
            // toldo / varanda colorida de vez em quando
            else if (rnd.NextDouble() < 0.18)
            {
                var c = CoresCasas[(o.cor + 3) % CoresCasas.Length];
                j.Add(malhaCubo, Matrix4x4.TRS(basePos + rot * new Vector3(0, o.sy * 0.55f, -o.sz * 0.5f - 0.5f), rot * Quaternion.Euler(-15, 0, 0), new Vector3(o.sx * 0.7f, 0.12f, 1.1f)), Mat("Toldo_" + ((o.cor + 3) % 8), c * 0.85f, null, 0.2f));
            }
            CasaAlma(j, o, rot, basePos, cimaOff, cx, cz, topo, cimaOff != Vector3.zero || cx != o.sx);
        }

        // 21/12 (feedback: "favela bem feita mas sem alma"): cada casa ganha vida própria — rodapé pintado, mureta na laje
        // com plantas e cadeiras de plástico, escada exterior de betão, ar condicionado, varanda com grade no 2.º andar,
        // telhado de fibrocimento, birosca com toldo e placa no rés-do-chão e janelas com grade de ferro.
        static void CasaAlma(Juntador j, O o, Quaternion rot, Vector3 basePos, Vector3 cimaOff, float cx, float cz, float topo, bool segundo)
        {
            var ferro = Mat("Grade", new Color(0.16f, 0.16f, 0.18f), null, 0.3f, null, null, false, 0.5f);
            var betao = Mat("BetaoCasa", new Color(0.58f, 0.57f, 0.55f), "betao", 0.05f);
            var tijolo = Mat("Favela_Bloco", Color.white, "favela_bloco", 0.05f);
            float lajeY = o.sy + 0.25f;
            System.Func<Vector3, Vector3> L = v => basePos + rot * v;
            // rodapé pintado (barra de outra cor até 0,8 m)
            if (rnd.NextDouble() < 0.35)
            {
                var c = CoresCasas[(o.cor + 5) % CoresCasas.Length] * 0.8f; c.a = 1f;
                j.Add(malhaCubo, Matrix4x4.TRS(L(new Vector3(0, 0.4f, 0)), rot, new Vector3(o.sx + 0.04f, 0.8f, o.sz + 0.04f)), Mat("Rodape_" + ((o.cor + 5) % 8), c, null, 0.15f));
            }
            // mureta à volta da laje de baixo (com uma abertura do lado da escada)
            bool mureta = rnd.NextDouble() < 0.45;
            if (mureta)
            {
                var m = rnd.NextDouble() < 0.5 ? tijolo : betao;
                float hx = (o.sx + 0.3f) * 0.5f, hz = (o.sz + 0.3f) * 0.5f, y = lajeY + 0.35f;
                j.Add(malhaCubo, Matrix4x4.TRS(L(new Vector3(0, y, -hz)), rot, new Vector3(o.sx + 0.3f, 0.7f, 0.15f)), m);
                j.Add(malhaCubo, Matrix4x4.TRS(L(new Vector3(0, y, hz)), rot, new Vector3(o.sx + 0.3f, 0.7f, 0.15f)), m);
                j.Add(malhaCubo, Matrix4x4.TRS(L(new Vector3(-hx, y, -hz * 0.35f)), rot, new Vector3(0.15f, 0.7f, hz * 1.3f)), m);
                j.Add(malhaCubo, Matrix4x4.TRS(L(new Vector3(hx, y, 0)), rot, new Vector3(0.15f, 0.7f, o.sz + 0.3f)), m);
            }
            // vida na laje: vasos com plantas e cadeiras de plástico
            if (rnd.NextDouble() < (segundo ? 0.25 : 0.45))
            {
                var verde = Mat("PlantaLaje", new Color(0.24f, 0.62f, 0.22f), null, 0.1f);
                var vaso = Mat("VasoBarro", new Color(0.72f, 0.36f, 0.2f), null, 0.1f);
                int n = 1 + rnd.Next(3);
                for (int k = 0; k < n; k++)
                {
                    var v = new Vector3((o.sx * 0.5f - 0.5f) * (k % 2 == 0 ? 1 : -1), lajeY, -o.sz * 0.5f + 0.5f + k * 0.7f);
                    j.Add(malhaCilindro, Matrix4x4.TRS(L(v + Vector3.up * 0.22f), rot, new Vector3(0.4f, 0.22f, 0.4f)), vaso);
                    j.Add(malhaEsfera, Matrix4x4.TRS(L(v + Vector3.up * 0.75f), rot, new Vector3(0.75f, 0.7f, 0.75f)), verde);
                }
                if (!segundo && rnd.NextDouble() < 0.6)
                {
                    var plast = Mat("CadeiraPlastico", new Color(0.95f, 0.95f, 0.93f), null, 0.4f);
                    for (int k = 0; k < 2; k++)
                    {
                        var v = new Vector3(-0.5f + k * 1.1f, lajeY, 0.2f);
                        j.Add(malhaCubo, Matrix4x4.TRS(L(v + Vector3.up * 0.45f), rot, new Vector3(0.5f, 0.08f, 0.5f)), plast);
                        j.Add(malhaCubo, Matrix4x4.TRS(L(v + new Vector3(0, 0.75f, 0.22f)), rot, new Vector3(0.5f, 0.55f, 0.06f)), plast);
                        for (int q = 0; q < 4; q++) j.Add(malhaCubo, Matrix4x4.TRS(L(v + new Vector3((q % 2 - 0.5f) * 0.42f, 0.22f, (q / 2 - 0.5f) * 0.42f)), rot, new Vector3(0.05f, 0.45f, 0.05f)), plast);
                    }
                    j.Add(malhaCilindro, Matrix4x4.TRS(L(new Vector3(0.05f, lajeY + 0.35f, -0.5f)), rot, new Vector3(0.7f, 0.35f, 0.7f)), Mat("MesaVermelha", new Color(0.8f, 0.14f, 0.12f), null, 0.4f));
                }
            }
            // escada exterior de betão encostada à parede lateral (sobe até à laje)
            if (rnd.NextDouble() < 0.22 && o.sz > 3.2f)
            {
                int degraus = Mathf.Max(5, Mathf.RoundToInt(lajeY / 0.32f));
                float passo = (o.sz - 0.6f) / degraus;
                for (int k = 0; k < degraus; k++)
                {
                    float y = (k + 1) * lajeY / degraus;
                    j.Add(malhaCubo, Matrix4x4.TRS(L(new Vector3(-o.sx * 0.5f - 0.55f, y * 0.5f, -o.sz * 0.5f + 0.3f + passo * (k + 0.5f))), rot, new Vector3(1.0f, y, passo)), betao);
                }
                for (int k = 0; k <= 3; k++)
                    j.Add(malhaCilindro, Matrix4x4.TRS(L(new Vector3(-o.sx * 0.5f - 1.02f, lajeY * k / 3f + 0.5f, -o.sz * 0.5f + 0.3f + (o.sz - 0.6f) * k / 3f)), Quaternion.identity, new Vector3(0.05f, 0.5f, 0.05f)), ferro);
                float ang = Mathf.Atan2(lajeY, o.sz - 0.6f) * Mathf.Rad2Deg;
                j.Add(malhaCubo, Matrix4x4.TRS(L(new Vector3(-o.sx * 0.5f - 1.02f, lajeY * 0.5f + 1f, 0)), rot * Quaternion.Euler(-ang, 0, 0), new Vector3(0.06f, 0.06f, Mathf.Sqrt(lajeY * lajeY + (o.sz - 0.6f) * (o.sz - 0.6f)))), ferro);
            }
            // ar condicionado na parede lateral
            if (rnd.NextDouble() < 0.28)
            {
                float lado = rnd.NextDouble() < 0.5 ? 1f : -1f;
                var ac = new Vector3(lado * (o.sx * 0.5f + 0.2f), o.sy * R(0.55f, 0.8f), R(-o.sz * 0.25f, o.sz * 0.25f));
                j.Add(malhaCubo, Matrix4x4.TRS(L(ac), rot, new Vector3(0.4f, 0.55f, 0.85f)), Mat("ArCondicionado", new Color(0.92f, 0.92f, 0.9f), null, 0.3f));
                j.Add(malhaCubo, Matrix4x4.TRS(L(ac + new Vector3(lado * 0.21f, 0, 0)), rot, new Vector3(0.02f, 0.4f, 0.6f)), ferro);
            }
            // janelas com grade de ferro na frente (2 janelas, ao alto)
            if (rnd.NextDouble() < 0.5 && o.sx > 3.4f)
                for (int w = -1; w <= 1; w += 2)
                {
                    var c0 = new Vector3(w * o.sx * 0.25f, o.sy * 0.62f, -o.sz * 0.5f - 0.06f);
                    j.Add(malhaCubo, Matrix4x4.TRS(L(c0 + new Vector3(0, -0.52f, -0.06f)), rot, new Vector3(1.1f, 0.08f, 0.22f)), betao);
                    for (int b = 0; b < 5; b++) j.Add(malhaCubo, Matrix4x4.TRS(L(c0 + new Vector3(-0.44f + b * 0.22f, 0, 0)), rot, new Vector3(0.04f, 1.0f, 0.04f)), ferro);
                    j.Add(malhaCubo, Matrix4x4.TRS(L(c0 + new Vector3(0, 0.5f, 0)), rot, new Vector3(1.0f, 0.05f, 0.05f)), ferro);
                    j.Add(malhaCubo, Matrix4x4.TRS(L(c0 + new Vector3(0, -0.48f, 0)), rot, new Vector3(1.0f, 0.05f, 0.05f)), ferro);
                }
            // varanda com grade no 2.º andar
            if (segundo && rnd.NextDouble() < 0.35)
            {
                var c0 = cimaOff + rot * new Vector3(0, 0, -cz * 0.5f - 0.6f);
                j.Add(malhaCubo, Matrix4x4.TRS(basePos + c0 + Vector3.up * (lajeY + 0.06f), rot, new Vector3(cx * 0.8f, 0.12f, 1.2f)), betao);
                int n = Mathf.RoundToInt(cx * 0.8f / 0.25f);
                for (int b = 0; b <= n; b++) j.Add(malhaCubo, Matrix4x4.TRS(basePos + c0 + rot * new Vector3(-cx * 0.4f + b * 0.25f, 0, -0.55f) + Vector3.up * (lajeY + 0.55f), rot, new Vector3(0.04f, 0.9f, 0.04f)), ferro);
                j.Add(malhaCubo, Matrix4x4.TRS(basePos + c0 + rot * new Vector3(0, 0, -0.55f) + Vector3.up * (lajeY + 1.0f), rot, new Vector3(cx * 0.8f, 0.06f, 0.06f)), ferro);
            }
            // telhado de fibrocimento inclinado no topo (em vez da laje lisa)
            if (rnd.NextDouble() < 0.12)
            {
                var telha = Mat("Fibrocimento", new Color(0.72f, 0.7f, 0.64f), null, 0.1f);
                j.Add(malhaCubo, Matrix4x4.TRS(basePos + cimaOff + Vector3.up * (topo + 0.38f), rot * Quaternion.Euler(6, 0, 0), new Vector3(cx + 0.2f, 0.05f, cz + 0.2f)), telha);
                for (int k = 0; k < 4; k++) j.Add(malhaCilindro, Matrix4x4.TRS(basePos + cimaOff + rot * new Vector3((k % 2 - 0.5f) * (cx - 0.3f), 0, (k / 2 - 0.5f) * (cz - 0.3f)) + Vector3.up * (topo + 0.25f + (k / 2 == 0 ? 0.3f : -0.2f)), Quaternion.identity, new Vector3(0.1f, 0.3f, 0.1f)), betao);
            }
            // birosca: porta de enrolar aberta, balcão, toldo listrado e placa
            if (rnd.NextDouble() < 0.07 && o.sx > 3.5f)
            {
                var c = CoresCasas[(o.cor + 2) % CoresCasas.Length];
                j.Add(malhaCubo, Matrix4x4.TRS(L(new Vector3(0, 1.0f, -o.sz * 0.5f - 0.02f)), rot, new Vector3(o.sx * 0.6f, 2.0f, 0.04f)), Mat("BiroscaInterior", new Color(0.12f, 0.1f, 0.09f), null, 0.05f));
                j.Add(malhaCubo, Matrix4x4.TRS(L(new Vector3(0, 0.55f, -o.sz * 0.5f - 0.35f)), rot, new Vector3(o.sx * 0.6f, 1.1f, 0.6f)), Mat("Balcao_" + ((o.cor + 2) % 8), c, null, 0.2f));
                for (int k = 0; k < 6; k++)
                    j.Add(malhaCubo, Matrix4x4.TRS(L(new Vector3(-o.sx * 0.35f + (k + 0.5f) * o.sx * 0.7f / 6f, 2.5f, -o.sz * 0.5f - 0.8f)), rot * Quaternion.Euler(-20, 0, 0), new Vector3(o.sx * 0.7f / 6f, 0.08f, 1.6f)), k % 2 == 0 ? Mat("ToldoBranco", new Color(0.96f, 0.96f, 0.94f), null, 0.2f) : Mat("Toldo_" + ((o.cor + 2) % 8), c, null, 0.2f));
                j.Add(malhaCubo, Matrix4x4.TRS(L(new Vector3(0, 3.0f, -o.sz * 0.5f - 0.08f)), rot, new Vector3(o.sx * 0.55f, 0.6f, 0.1f)), Mat("PlacaBirosca", new Color(0.98f, 0.86f, 0.2f), null, 0.2f));
            }
        }

        static void Monte(Transform pai, O o)
        {
            var g = Prim(PrimitiveType.Sphere, pai, "Morro", new Vector3(o.x, o.y, o.z), Vector3.zero, new Vector3(o.sx, o.sy, o.sz), Mat("Morro", new Color(0.36f, 0.55f, 0.24f), null, 0.05f));
            g.layer = LayerAmbiente;
            g.AddComponent<MeshCollider>().sharedMesh = malhaEsfera;
            GameObjectUtility.SetStaticEditorFlags(g, StaticEditorFlags.BatchingStatic);
        }

        static void Montanha(Transform pai, O o)
        {
            var m = o.cor == 0 ? Mat("Montanha", new Color(0.30f, 0.50f, 0.25f), null, 0.05f) : Mat("MontanhaRocha", new Color(0.45f, 0.50f, 0.40f), null, 0.05f);
            var g = Prim(PrimitiveType.Sphere, pai, "Montanha", new Vector3(o.x, o.y, o.z), Vector3.zero, new Vector3(o.sx, o.sy, o.sz), m);
            GameObjectUtility.SetStaticEditorFlags(g, StaticEditorFlags.BatchingStatic);
            // manchas de rocha
            for (int i = 0; i < 4; i++)
            {
                float a = R(0, Mathf.PI * 2);
                var p = new Vector3(o.x + Mathf.Cos(a) * o.sx * 0.3f, o.y + o.sy * R(0.2f, 0.38f), o.z + Mathf.Sin(a) * o.sz * 0.3f - o.sz * 0.1f);
                Prim(PrimitiveType.Sphere, pai, "Rocha", p, new Vector3(0, R(0, 360), 0), new Vector3(o.sx * 0.3f, o.sy * 0.2f, o.sz * 0.25f), Mat("MontanhaRocha", new Color(0.45f, 0.50f, 0.40f), null, 0.05f));
            }
        }

        // Estátua de braços abertos no topo da montanha. v0.9u: mais parecida com o Cristo Redentor (art déco): pedestal
        // em degraus com a capela, túnica que alarga em baixo com pregas, mangas largas a cair dos braços, mãos abertas,
        // cabeça ligeiramente inclinada com cabelo e o coração no peito; projetores à noite.
        static void Cristo(Transform pai, O o)
        {
            var g = Grupo(pai, "Estatua_Cristo", o.x, o.y, o.z, o.yaw);
            g.localScale = Vector3.one * 3f;
            var pedra = Mat("Pedra", new Color(0.90f, 0.88f, 0.83f), null, 0.2f);
            var sombra = Mat("PedraSombra", new Color(0.74f, 0.72f, 0.68f), null, 0.15f);
            // pedestal em degraus + capela
            Prim(PrimitiveType.Cube, g, "Degrau0", new Vector3(0, 0.4f, 0), Vector3.zero, new Vector3(6.5f, 0.8f, 6.5f), sombra);
            Prim(PrimitiveType.Cube, g, "Degrau1", new Vector3(0, 1.1f, 0), Vector3.zero, new Vector3(5.2f, 0.6f, 5.2f), sombra);
            Prim(PrimitiveType.Cube, g, "Pedestal", new Vector3(0, 3.2f, 0), Vector3.zero, new Vector3(3.6f, 3.6f, 3.6f), pedra);
            Prim(PrimitiveType.Cube, g, "Cornija", new Vector3(0, 5.1f, 0), Vector3.zero, new Vector3(4f, 0.3f, 4f), sombra);
            Prim(PrimitiveType.Cube, g, "PortaCapela", new Vector3(0, 2.2f, 1.81f), Vector3.zero, new Vector3(1.1f, 1.8f, 0.05f), Mat("PortaCapela", new Color(0.3f, 0.22f, 0.15f), null, 0.1f));
            // túnica: alarga em baixo, com pregas verticais
            Prim(PrimitiveType.Cylinder, g, "TunicaBaixo", new Vector3(0, 6.6f, 0), Vector3.zero, new Vector3(3.0f, 1.3f, 2.5f), pedra);
            Prim(PrimitiveType.Cylinder, g, "Tunica", new Vector3(0, 9.4f, 0), Vector3.zero, new Vector3(2.5f, 2.2f, 2.1f), pedra);
            Prim(PrimitiveType.Cylinder, g, "Peito", new Vector3(0, 12.0f, 0), Vector3.zero, new Vector3(2.7f, 1.0f, 2.0f), pedra);
            for (int k = -2; k <= 2; k++)
                Prim(PrimitiveType.Cube, g, "Prega", new Vector3(k * 0.45f, 8.2f, 1.05f + (2 - Mathf.Abs(k)) * 0.04f), new Vector3(0, 0, k * 2f), new Vector3(0.12f, 5.2f, 0.12f), sombra);
            Prim(PrimitiveType.Cube, g, "Cinto", new Vector3(0, 10.4f, 0), Vector3.zero, new Vector3(2.6f, 0.25f, 2.15f), sombra);
            // braços abertos com mangas largas a cair
            Prim(PrimitiveType.Cube, g, "Bracos", new Vector3(0, 12.7f, 0), Vector3.zero, new Vector3(15.5f, 1.1f, 1.2f), pedra);
            foreach (float sd in new[] { -1f, 1f })
            {
                Prim(PrimitiveType.Cube, g, "Manga", new Vector3(sd * 4.2f, 11.6f, 0), new Vector3(0, 0, sd * 6f), new Vector3(4.8f, 1.6f, 1.15f), pedra);
                Prim(PrimitiveType.Cube, g, "MangaPonta", new Vector3(sd * 6.0f, 11.3f, 0), new Vector3(0, 0, sd * 12f), new Vector3(1.6f, 1.8f, 1.2f), sombra);
                Prim(PrimitiveType.Sphere, g, "Mao", new Vector3(sd * 7.9f, 12.6f, 0), Vector3.zero, new Vector3(0.9f, 1.25f, 0.45f), pedra);
            }
            Prim(PrimitiveType.Sphere, g, "Ombros", new Vector3(0, 12.9f, 0), Vector3.zero, new Vector3(3.2f, 1.6f, 2.0f), pedra);
            Prim(PrimitiveType.Cube, g, "Coracao", new Vector3(0, 12.1f, 1.0f), new Vector3(0, 0, 45), new Vector3(0.45f, 0.45f, 0.1f), sombra);
            // cabeça inclinada, cabelo e barba
            var cab = Grupo(g, "Cabeca", 0, 14.4f, 0, 0);
            cab.localRotation = Quaternion.Euler(12f, 0, 0);
            Prim(PrimitiveType.Cylinder, cab, "Pescoco", new Vector3(0, -0.3f, 0), Vector3.zero, new Vector3(0.8f, 0.5f, 0.8f), pedra);
            Prim(PrimitiveType.Sphere, cab, "Cara", new Vector3(0, 0.75f, 0.05f), Vector3.zero, new Vector3(1.35f, 1.7f, 1.45f), pedra);
            Prim(PrimitiveType.Sphere, cab, "Cabelo", new Vector3(0, 0.95f, -0.2f), Vector3.zero, new Vector3(1.55f, 1.75f, 1.5f), sombra);
            Prim(PrimitiveType.Sphere, cab, "Barba", new Vector3(0, 0.15f, 0.35f), Vector3.zero, new Vector3(0.95f, 0.8f, 0.8f), sombra);
            // projetores (acendem com a luz da cena)
            var luz = new GameObject("Projetor").AddComponent<Light>();
            luz.transform.SetParent(g, false); luz.transform.localPosition = new Vector3(0, 9f, 7f);
            luz.type = LightType.Point; luz.range = 45f; luz.intensity = 1.2f; luz.color = new Color(1f, 0.95f, 0.85f); luz.shadows = LightShadows.None;
        }

        static void Rocha(Transform pai, O o)
        {
            var g = Grupo(pai, "Rochedo_Cascata", o.x, o.y, o.z, o.yaw);
            var m = Mat("Rochedo", new Color(0.52f, 0.47f, 0.41f), null, 0.1f);
            Prim(PrimitiveType.Cube, g, "Bloco", new Vector3(0, o.sy * 0.5f, 0), Vector3.zero, new Vector3(o.sx, o.sy, o.sz), m, true);
            // blocos à volta para parecer um penhasco (sem tapar a face da cascata, +x)
            var verde = Mat("Morro", new Color(0.36f, 0.55f, 0.24f), null, 0.05f);
            for (int i = 0; i < 7; i++)
            {
                float bx = R(-o.sx * 0.55f, o.sx * 0.15f), bz = R(-o.sz * 0.6f, o.sz * 0.6f);
                float bh = R(o.sy * 0.35f, o.sy * 0.95f);
                Prim(PrimitiveType.Cube, g, "Bloco", new Vector3(bx, bh * 0.5f, bz), new Vector3(R(-6, 6), R(0, 90), R(-6, 6)), new Vector3(R(7, 13), bh, R(7, 13)), m, true);
                Prim(PrimitiveType.Sphere, g, "Mato", new Vector3(bx, bh, bz), Vector3.zero, new Vector3(R(7, 12), R(2, 3.5f), R(7, 12)), verde);
            }
            Prim(PrimitiveType.Sphere, g, "Topo", new Vector3(0, o.sy, 0), Vector3.zero, new Vector3(o.sx * 1.05f, 5f, o.sz * 1.05f), verde);
            for (int i = 0; i < 6; i++)
                Prim(PrimitiveType.Sphere, g, "Pedra", new Vector3(R(-o.sx * 0.5f, o.sx * 0.5f), R(0.5f, 2f), R(-o.sz * 0.5f, o.sz * 0.5f)), new Vector3(R(0, 40), R(0, 360), 0), new Vector3(R(2, 5), R(1.5f, 4), R(2, 5)), m);
        }

        static void Cascata(Transform pai, O o)
        {
            // água a cair pela face do rochedo virada para a reta da partida (+x local)
            var g = Grupo(pai, "Cascata", o.x, o.y, o.z, o.yaw);
            var agua = Mat("Agua", new Color(0.65f, 0.88f, 1f), "agua", 0.9f, new Color(0.25f, 0.45f, 0.6f), new Vector2(1f, 3f));
            var queda = Prim(PrimitiveType.Quad, g, "Queda", new Vector3(13.08f, 11f, 1f), new Vector3(0, -90, 0), new Vector3(7f, 22f, 1f), agua);
            queda.AddComponent<ITMCascata>().velocidade = new Vector2(0f, 1.2f);
            var agua2 = Mat("AguaLago", new Color(0.35f, 0.70f, 0.95f), "agua", 0.95f, new Color(0.08f, 0.2f, 0.3f), new Vector2(3f, 3f));
            var lago = Prim(PrimitiveType.Cylinder, g, "Lago", new Vector3(18f, 0.06f, 1f), Vector3.zero, new Vector3(13f, 0.05f, 10f), agua2);
            lago.AddComponent<ITMCascata>().velocidade = new Vector2(0.05f, 0.08f);
            var espuma = Mat("Espuma", Color.white, null, 0.5f, new Color(0.3f, 0.3f, 0.3f));
            for (int i = 0; i < 7; i++)
                Prim(PrimitiveType.Sphere, g, "Espuma", new Vector3(14f + R(0, 2.5f), 0.3f, 1f + R(-3f, 3f)), Vector3.zero, Vector3.one * R(0.8f, 1.8f), espuma);
            var pedra = Mat("Rochedo", new Color(0.52f, 0.47f, 0.41f), null, 0.1f);
            for (int i = 0; i < 10; i++)
            {
                float a = i / 10f * Mathf.PI * 2f;
                Prim(PrimitiveType.Sphere, g, "Margem", new Vector3(18f + Mathf.Cos(a) * 6.7f, 0.3f, 1f + Mathf.Sin(a) * 5.2f), Vector3.zero, new Vector3(R(1.5f, 2.5f), R(0.8f, 1.4f), R(1.5f, 2.5f)), pedra);
            }
        }

        static void Grafite(Transform pai, O o)
        {
            var g = Grupo(pai, "Muro_Grafite", o.x, o.y, o.z, o.yaw);
            var tijolo = Mat("Tijolo", Color.white, "tijolo", 0.05f, null, new Vector2(5f, 2.5f));
            Prim(PrimitiveType.Cube, g, "Muro", new Vector3(0, 4.25f, 0), Vector3.zero, new Vector3(18f, 8.5f, 0.8f), tijolo, true);
            Prim(PrimitiveType.Cube, g, "Topo", new Vector3(0, 8.6f, 0), Vector3.zero, new Vector3(18.4f, 0.3f, 1.1f), Mat("Laje", new Color(0.62f, 0.60f, 0.57f), null, 0.05f));
            var graf = Mat("Grafite", Color.white, "grafite", 0.2f, null, null, true);
            Prim(PrimitiveType.Quad, g, "Grafite", new Vector3(0, 4.3f, 0.42f), new Vector3(0, 180, 0), new Vector3(17.4f, 8.1f, 1f), graf);
            Prim(PrimitiveType.Quad, g, "GrafiteTras", new Vector3(0, 4.3f, -0.42f), Vector3.zero, new Vector3(17.4f, 8.1f, 1f), graf);
        }

        // Arco de partida azul com o logo "ITM KART" e a coroa por cima.
        static void Arco(Transform pai, O o)
        {
            var g = Grupo(pai, "Arco_Partida", o.x, o.y, o.z, o.yaw);
            var xadrez = Mat("Xadrez", Color.white, "xadrez", 0.2f, null, new Vector2(1f, 4f));
            var azul = Mat("AzulITM", new Color(0.17f, 0.18f, 0.56f), null, 0.35f);
            var ouro = Mat("Ouro", new Color(1f, 0.78f, 0.15f), null, 0.75f, new Color(0.35f, 0.25f, 0.02f), null, false, 0.8f);
            foreach (float lado in new[] { -9f, 9f })
            {
                Prim(PrimitiveType.Cube, g, "Pilar", new Vector3(lado, 4.5f, 0), Vector3.zero, new Vector3(1.8f, 9f, 1.8f), xadrez, true);
                Prim(PrimitiveType.Cube, g, "Base", new Vector3(lado, 0.4f, 0), Vector3.zero, new Vector3(2.4f, 0.8f, 2.4f), azul);
            }
            Prim(PrimitiveType.Cube, g, "Viga", new Vector3(0, 10f, 0), Vector3.zero, new Vector3(21f, 3.2f, 1.6f), azul);
            Prim(PrimitiveType.Cube, g, "FrisoCima", new Vector3(0, 11.7f, 0), Vector3.zero, new Vector3(21.4f, 0.3f, 1.8f), ouro);
            Prim(PrimitiveType.Cube, g, "FrisoBaixo", new Vector3(0, 8.3f, 0), Vector3.zero, new Vector3(21.4f, 0.3f, 1.8f), ouro);
            var logo = Mat("LogoITM", Color.white, "Assets/ITM_Jogo/Resources/ITM_UI/logo_itm_kart.png", 0.3f, new Color(0.25f, 0.25f, 0.25f), null, true);
            // logo dos dois lados (o quad só se vê de um lado, por isso há dois)
            Prim(PrimitiveType.Quad, g, "LogoFrente", new Vector3(0, 10f, -0.82f), Vector3.zero, new Vector3(7.6f, 3.8f, 1f), logo);
            Prim(PrimitiveType.Quad, g, "LogoTras", new Vector3(0, 10f, 0.82f), new Vector3(0, 180, 0), new Vector3(7.6f, 3.8f, 1f), logo);
            var faixa = Mat("XadrezFaixa", Color.white, "xadrez", 0.2f, null, new Vector2(3f, 1f));
            foreach (float lado in new[] { -6.8f, 6.8f })
            {
                Prim(PrimitiveType.Quad, g, "Xadrez", new Vector3(lado, 10f, -0.82f), Vector3.zero, new Vector3(5f, 1.6f, 1f), faixa);
                Prim(PrimitiveType.Quad, g, "Xadrez", new Vector3(lado, 10f, 0.82f), new Vector3(0, 180, 0), new Vector3(5f, 1.6f, 1f), faixa);
            }
            var coroa = Mat("Coroa", Color.white, "coroa", 0.7f, new Color(0.45f, 0.35f, 0.05f), null, true);
            var c = Grupo(g, "Coroa", 0, 14.2f, 0, 0);
            Prim(PrimitiveType.Quad, c, "CoroaA", Vector3.zero, Vector3.zero, new Vector3(4.6f, 4.6f, 1f), coroa);
            Prim(PrimitiveType.Quad, c, "CoroaB", Vector3.zero, new Vector3(0, 180, 0), new Vector3(4.6f, 4.6f, 1f), coroa);
        }

        static void Dirigivel(Transform pai, O o)
        {
            var g = Grupo(pai, "Dirigivel", o.x, o.y, o.z, 0);
            var d = g.gameObject.AddComponent<ITMDirigivel>();
            d.centro = new Vector3(o.x, o.y, o.z);
            d.raio = 95f;
            var branco = Mat("Dirigivel", new Color(0.93f, 0.93f, 0.97f), null, 0.5f);
            var azul = Mat("AzulITM", new Color(0.17f, 0.18f, 0.56f), null, 0.35f);
            var ouro = Mat("Ouro", new Color(1f, 0.78f, 0.15f), null, 0.75f, new Color(0.35f, 0.25f, 0.02f), null, false, 0.8f);
            Prim(PrimitiveType.Sphere, g, "Corpo", Vector3.zero, Vector3.zero, new Vector3(8f, 8f, 24f), branco);
            Prim(PrimitiveType.Sphere, g, "Faixa", Vector3.zero, Vector3.zero, new Vector3(8.1f, 8.1f, 7f), azul);
            Prim(PrimitiveType.Cube, g, "Gondola", new Vector3(0, -4.3f, 1f), Vector3.zero, new Vector3(2.2f, 1.4f, 5f), azul);
            foreach (var r in new[] { 0f, 90f, 180f, 270f })
            {
                var f = Grupo(g, "Leme", 0, 0, -10f, 0);
                f.localRotation = Quaternion.Euler(0, 0, r);
                Prim(PrimitiveType.Cube, f, "Barbatana", new Vector3(0, 3.6f, 0), new Vector3(20, 0, 0), new Vector3(0.3f, 4f, 4f), azul);
            }
            var logo = Mat("LogoITM", Color.white, "Assets/ITM_Jogo/Resources/ITM_UI/logo_itm_kart.png", 0.3f, new Color(0.25f, 0.25f, 0.25f), null, true);
            Prim(PrimitiveType.Quad, g, "LogoE", new Vector3(-4.12f, 0.3f, 4.5f), new Vector3(0, 90, 0), new Vector3(9f, 4.5f, 1f), logo);
            Prim(PrimitiveType.Quad, g, "LogoD", new Vector3(4.12f, 0.3f, 4.5f), new Vector3(0, -90, 0), new Vector3(9f, 4.5f, 1f), logo);
            var coroa = Mat("Coroa", Color.white, "coroa", 0.7f, new Color(0.45f, 0.35f, 0.05f), null, true);
            Prim(PrimitiveType.Quad, g, "CoroaE", new Vector3(-0.02f, 5.2f, 2f), new Vector3(0, 90, 0), new Vector3(3.2f, 3.2f, 1f), coroa);
            Prim(PrimitiveType.Quad, g, "CoroaD", new Vector3(0.02f, 5.2f, 2f), new Vector3(0, -90, 0), new Vector3(3.2f, 3.2f, 1f), coroa);
            Prim(PrimitiveType.Cylinder, g, "Helice", new Vector3(0, -4.3f, -2.2f), new Vector3(90, 0, 0), new Vector3(1.6f, 0.05f, 1.6f), ouro);
        }

        // Placa amarela e preta com setas, por fora das curvas.
        static void Chevron(Transform pai, O o)
        {
            var g = Grupo(pai, "Chevron", o.x, o.y, o.z, o.yaw);
            var escuro = Mat("Escuro", new Color(0.12f, 0.12f, 0.14f), null, 0.2f);
            var chev = Mat("Chevron", Color.white, "chevron", 0.3f, new Color(0.15f, 0.12f, 0f));
            Prim(PrimitiveType.Cube, g, "Placa", new Vector3(0, 1.25f, 0), Vector3.zero, new Vector3(3.4f, 1.5f, 0.3f), escuro, true);
            Prim(PrimitiveType.Quad, g, "Setas", new Vector3(0, 1.25f, 0.16f), new Vector3(0, 180, 0), new Vector3(3.3f * (o.sx < 0 ? -1f : 1f), 1.4f, 1f), chev);
            Prim(PrimitiveType.Cylinder, g, "Poste", new Vector3(-1.3f, 0.5f, -0.05f), Vector3.zero, new Vector3(0.15f, 0.5f, 0.15f), escuro);
            Prim(PrimitiveType.Cylinder, g, "Poste", new Vector3(1.3f, 0.5f, -0.05f), Vector3.zero, new Vector3(0.15f, 0.5f, 0.15f), escuro);
        }

        static void Pneus(Transform pai, O o)
        {
            var g = Grupo(pai, "Pneus", o.x, o.y, o.z, o.yaw);
            var preto = Mat("Pneu", new Color(0.08f, 0.08f, 0.09f), null, 0.25f);
            var branco = Mat("PneuBranco", new Color(0.92f, 0.92f, 0.92f), null, 0.25f);
            var vermelho = Mat("PneuVermelho", new Color(0.85f, 0.15f, 0.12f), null, 0.25f);
            int pilhas = 2 + rnd.Next(2);
            for (int p = 0; p < pilhas; p++)
            {
                int n = 2 + rnd.Next(3);
                var pos = new Vector3((p - (pilhas - 1) * 0.5f) * 1.35f, 0, R(-0.2f, 0.2f));
                for (int k = 0; k < n; k++)
                    Prim(PrimitiveType.Cylinder, g, "Pneu", pos + Vector3.up * (0.22f + k * 0.44f), new Vector3(0, R(0, 360), 0), new Vector3(1.3f, 0.22f, 1.3f), k % 2 == 0 ? preto : (p % 2 == 0 ? branco : vermelho), k == 0);
            }
        }

        static void Candeeiro(Transform pai, O o)
        {
            var g = Grupo(pai, "Candeeiro", o.x, o.y, o.z, o.yaw);
            var metal = Mat("Metal", new Color(0.22f, 0.24f, 0.27f), null, 0.6f, null, null, false, 0.6f);
            var luz = Mat("LuzCandeeiro", new Color(1f, 0.93f, 0.7f), null, 0.5f, new Color(2.2f, 1.9f, 1.2f));
            Prim(PrimitiveType.Cylinder, g, "Poste", new Vector3(0, 3.3f, 0), Vector3.zero, new Vector3(0.28f, 3.3f, 0.28f), metal, true);
            Prim(PrimitiveType.Cube, g, "Braco", new Vector3(0, 6.5f, 0.85f), Vector3.zero, new Vector3(0.16f, 0.16f, 1.8f), metal);
            Prim(PrimitiveType.Cube, g, "Cabeca", new Vector3(0, 6.35f, 1.7f), Vector3.zero, new Vector3(0.7f, 0.25f, 1f), metal);
            Prim(PrimitiveType.Cube, g, "Luz", new Vector3(0, 6.2f, 1.7f), Vector3.zero, new Vector3(0.55f, 0.08f, 0.85f), luz);
        }

        static void Palmeira(Transform pai, O o)
        {
            var g = Grupo(pai, "Palmeira", o.x, o.y, o.z, o.yaw);
            g.localScale = Vector3.one * o.sy;
            var tronco = Mat("Tronco", new Color(0.55f, 0.42f, 0.27f), null, 0.1f);
            var folha = Mat("Folha", new Color(0.18f, 0.55f, 0.22f), null, 0.15f);
            var coco = Mat("Coco", new Color(0.35f, 0.25f, 0.12f), null, 0.2f);
            Vector3 p = Vector3.zero;
            float inclina = R(4f, 10f);
            for (int i = 0; i < 6; i++)
            {
                var seg = Prim(PrimitiveType.Cylinder, g, "Tronco", p + Vector3.up * 0.75f, new Vector3(inclina * i * 0.4f, 0, 0), new Vector3(0.55f - i * 0.04f, 0.8f, 0.55f - i * 0.04f), tronco, i == 0);
                p = seg.transform.localPosition + seg.transform.localRotation * Vector3.up * 0.75f;
            }
            var topo = Grupo(g, "Copa", p.x, p.y, p.z, 0);
            for (int i = 0; i < 8; i++)
            {
                var f = Grupo(topo, "Folha", 0, 0, 0, i * 45f + R(-8, 8));
                Prim(PrimitiveType.Sphere, f, "Folha", new Vector3(0, -0.4f, 1.9f), new Vector3(R(22, 34), 0, 0), new Vector3(1.0f, 0.12f, 4.0f), folha);
            }
            for (int i = 0; i < 3; i++)
                Prim(PrimitiveType.Sphere, topo, "Coco", new Vector3(Mathf.Cos(i * 2.1f) * 0.35f, -0.35f, Mathf.Sin(i * 2.1f) * 0.35f), Vector3.zero, Vector3.one * 0.45f, coco);
        }

        static void Moeda(Transform pai, O o)
        {
            var g = Grupo(pai, "Moeda", o.x, o.y, o.z, o.yaw);
            g.gameObject.layer = LayerIgnorar;
            var ouro = Mat("Moeda", new Color(1f, 0.78f, 0.12f), null, 0.85f, new Color(0.45f, 0.3f, 0.02f), null, false, 0.9f);
            var ouroEsc = Mat("MoedaCentro", new Color(0.9f, 0.62f, 0.05f), null, 0.85f, new Color(0.3f, 0.2f, 0.01f), null, false, 0.9f);
            var d = Prim(PrimitiveType.Cylinder, g, "Disco", Vector3.zero, new Vector3(90, 0, 0), new Vector3(1.2f, 0.07f, 1.2f), ouro);
            d.layer = LayerIgnorar;
            var c = Prim(PrimitiveType.Cylinder, g, "Centro", Vector3.zero, new Vector3(90, 0, 0), new Vector3(0.75f, 0.09f, 0.75f), ouroEsc);
            c.layer = LayerIgnorar;
            var sc = g.gameObject.AddComponent<SphereCollider>();
            sc.isTrigger = true;
            sc.radius = 1.1f;
            g.gameObject.AddComponent<ITMMoeda>();
        }

        static void Caixa(Transform pai, O o)
        {
            var g = Grupo(pai, "CaixaSurpresa", o.x, o.y, o.z, o.yaw);
            g.gameObject.layer = LayerIgnorar;
            var m = Mat("CaixaSurpresa", Color.white, "caixa_interrogacao", 0.6f, new Color(0.35f, 0.35f, 0.35f));
            var cubo = Prim(PrimitiveType.Cube, g, "Caixa", Vector3.zero, Vector3.zero, Vector3.one * 1.5f, m);
            cubo.layer = LayerIgnorar;
            var bc = g.gameObject.AddComponent<BoxCollider>();
            bc.isTrigger = true;
            bc.size = Vector3.one * 1.8f;
            g.gameObject.AddComponent<ITMCaixaSurpresa>();
        }
    }
}
