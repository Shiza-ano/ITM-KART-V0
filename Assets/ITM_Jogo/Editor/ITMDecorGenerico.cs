using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace ITMJogo.Editor
{
    // Peças genéricas para os mapas novos (feitas em Python com formas simples):
    //   g_caixa[:textura]  caixa com a base em y (s = largura, altura, fundo)
    //   g_cil              cilindro com a base em y (s = diâmetro x, altura, diâmetro z)
    //   g_cilh             cilindro deitado ao longo de z (s = diâmetro x, diâmetro y, comprimento)
    //   g_esf              esfera/elipsoide com a base em y
    //   g_cone             cone com a base em y
    //   g_pir              pirâmide de 4 lados com a base em y
    //   g_luz              luz pontual (s.x = alcance, s.y = intensidade)
    // A cor vem em "c" como 0xRRGGBB; bits extra: 1<<24 brilha (emissão), 1<<25 tem colisor,
    // 1<<26 metálico/brilhante, 1<<27 roda devagar sobre si mesmo (y), 1<<28 roda no eixo z (rodas gigantes).
    static partial class ITMDecor
    {
        const int Brilha = 1 << 24, Colide = 1 << 25, Metal = 1 << 26, RodaY = 1 << 27, RodaZ = 1 << 28;
        static Mesh malhaCone, malhaPiramide;
        static string pastaMalhas;
        public static int ignorados;   // peças de cenário que não foram postas por invadirem a pista

        static void ConferirPasta()
        {
            if (pastaMalhas == PastaGerado) return;
            pastaMalhas = PastaGerado; malhaCone = null; malhaPiramide = null;
        }

        static Color CorDe(int c)
        {
            return new Color(((c >> 16) & 255) / 255f, ((c >> 8) & 255) / 255f, (c & 255) / 255f);
        }

        static Material MatGenerico(int c, string tex)
        {
            var cor = CorDe(c);
            bool brilha = (c & Brilha) != 0, metal = (c & Metal) != 0;
            string nome = "G_" + (c & 0xFFFFFF).ToString("X6") + (brilha ? "_luz" : "") + (metal ? "_metal" : "") + (tex != null ? "_" + tex : "");
            return Mat(nome, tex != null ? Color.Lerp(Color.white, cor, 0.35f) : cor, tex, metal ? 0.75f : 0.2f,
                brilha ? (Color?)(cor * 1.45f) : null, null, false, metal ? 0.7f : 0f);
        }

        static Material MatFaixa(int c)
        {
            var cor = Color.Lerp(Color.white, CorDe(c & 0xFFFFFF), 0.4f);
            var m = Mat("G_faixa_" + (c & 0xFFFFFF).ToString("X6"), cor, "faixa_itm", 0.3f, cor * 0.85f);
            var t = m.GetTexture("_BaseMap");
            if (t != null) { m.SetTexture("_EmissionMap", t); EditorUtility.SetDirty(m); }
            return m;
        }

        static readonly Mesh[] rochas = new Mesh[8];
        // icosaedro subdividido uma vez, com os vértices empurrados ao acaso (seed fixa por feitio), base achatada,
        // faces planas (vértices separados por triângulo) e UV em altura para as camadas da textura de rocha
        static Mesh RochaMalha(int v)
        {
            if (rochas[v] != null) return rochas[v];
            float t = (1f + Mathf.Sqrt(5f)) / 2f;
            var vs = new List<Vector3> { new Vector3(-1, t, 0), new Vector3(1, t, 0), new Vector3(-1, -t, 0), new Vector3(1, -t, 0), new Vector3(0, -1, t), new Vector3(0, 1, t),
                new Vector3(0, -1, -t), new Vector3(0, 1, -t), new Vector3(t, 0, -1), new Vector3(t, 0, 1), new Vector3(-t, 0, -1), new Vector3(-t, 0, 1) };
            int[] f = { 0,11,5, 0,5,1, 0,1,7, 0,7,10, 0,10,11, 1,5,9, 5,11,4, 11,10,2, 10,7,6, 7,1,8, 3,9,4, 3,4,2, 3,2,6, 3,6,8, 3,8,9, 4,9,5, 2,4,11, 6,2,10, 8,6,7, 9,8,1 };
            var meio = new Dictionary<long, int>(); var tri = new List<int>();
            System.Func<int, int, int> M = (a, b) => { long k = a < b ? ((long)a << 32) | (uint)b : ((long)b << 32) | (uint)a; int i; if (meio.TryGetValue(k, out i)) return i; vs.Add((vs[a] + vs[b]) * 0.5f); meio[k] = vs.Count - 1; return vs.Count - 1; };
            for (int i = 0; i < f.Length; i += 3)
            {
                int a = f[i], b = f[i + 1], c = f[i + 2], ab = M(a, b), bc = M(b, c), ca = M(c, a);
                tri.AddRange(new[] { a, ab, ca, b, bc, ab, c, ca, bc, ab, bc, ca });
            }
            var r = new System.Random(1000 + v * 77);
            float ex = 0.85f + (float)r.NextDouble() * 0.35f, ez = 0.85f + (float)r.NextDouble() * 0.35f;
            for (int i = 0; i < vs.Count; i++)
            {
                var q = vs[i].normalized * (0.82f + (float)r.NextDouble() * 0.3f);
                q.x *= ex; q.z *= ez;
                if (q.y < -0.35f) q.y = -0.35f - (q.y + 0.35f) * 0.15f;   // base achatada (assenta no chão)
                if (q.y > 0.55f && v % 3 == 0) q.y = 0.55f + (q.y - 0.55f) * 0.3f;   // alguns feitios de topo plano (mesa)
                vs[i] = q * 0.5f;
            }
            var pv = new List<Vector3>(); var uv = new List<Vector2>(); var ix = new List<int>();
            for (int i = 0; i < tri.Count; i++) { var q = vs[tri[i]]; pv.Add(q); uv.Add(new Vector2((q.x + q.z) * 1.5f, q.y * 2.2f)); ix.Add(i); }
            var m = new Mesh { name = "ITM_Rocha" + v };
            m.SetVertices(pv); m.SetUVs(0, uv); m.SetTriangles(ix, 0);
            m.RecalculateNormals(); m.RecalculateBounds();
            return rochas[v] = m;
        }

        // 22/12: picos de montanha com cristas e barrancos (em vez de cones lisos). parte 0 = inteiro, 1 = só rocha, 2 = só neve
        static readonly Dictionary<int, Mesh> picos = new Dictionary<int, Mesh>();
        static Mesh PicoMalha(int v, int parte)
        {
            Mesh ja; int ch = v * 3 + parte;
            if (picos.TryGetValue(ch, out ja) && ja != null) return ja;
            var r = new System.Random(4000 + v * 91);
            const int L = 20, A = 8;
            var fase = new float[5]; for (int i = 0; i < 5; i++) fase[i] = (float)r.NextDouble() * 6.283f;
            float desvX = ((float)r.NextDouble() - 0.5f) * 0.16f, desvZ = ((float)r.NextDouble() - 0.5f) * 0.16f;
            var g = new Vector3[A + 1, L];
            for (int i = 0; i <= A; i++)
            {
                float t = i / (float)A;
                for (int k = 0; k < L; k++)
                {
                    float a = k * Mathf.PI * 2f / L;
                    float crista = Mathf.Abs(Mathf.Sin(a * 2f + fase[0] + t * 0.7f)) * 0.30f + Mathf.Abs(Mathf.Sin(a * 3.5f + fase[1])) * 0.20f + ((float)r.NextDouble() - 0.5f) * 0.14f;
                    float raio = 0.5f * Mathf.Pow(1f - t, 1.15f) * (0.72f + crista * (0.4f + 0.6f * (1f - t)) * 1.1f);
                    float y = i == A ? 1f : t + (i == 0 ? 0f : ((float)r.NextDouble() - 0.5f) * 0.06f + 0.05f * Mathf.Sin(a * 3f + fase[2]));
                    g[i, k] = new Vector3(Mathf.Cos(a) * raio + desvX * t, y, Mathf.Sin(a) * raio + desvZ * t);
                }
            }
            var pv = new List<Vector3>(); var uv = new List<Vector2>(); var ix = new List<int>();
            System.Action<Vector3, Vector3, Vector3> tri = (p0, p1, p2) =>
            {
                var c = (p0 + p1 + p2) / 3f; var n = Vector3.Cross(p1 - p0, p2 - p0);
                if (n.sqrMagnitude < 1e-12f) return;
                if (Vector3.Dot(n, new Vector3(c.x - desvX * c.y, 0.12f, c.z - desvZ * c.y)) < 0f) { var q = p1; p1 = p2; p2 = q; }
                if (parte != 0)
                {
                    float ang = Mathf.Atan2(c.z, c.x), linha = 0.52f + 0.13f * Mathf.Sin(ang * 3f + fase[3]) + 0.08f * Mathf.Sin(ang * 7f + fase[4]);
                    if ((c.y > linha) != (parte == 2)) return;
                    if (parte == 2) { var f = new Vector3(c.x, 0.05f, c.z).normalized * 0.004f; p0 += f; p1 += f; p2 += f; }
                }
                foreach (var q in new[] { p0, p1, p2 }) { ix.Add(pv.Count); pv.Add(q); uv.Add(new Vector2((q.x + q.z) * 3f, q.y * 3f)); }
            };
            for (int i = 0; i < A; i++)
                for (int k = 0; k < L; k++) { int k2 = (k + 1) % L; tri(g[i, k], g[i + 1, k], g[i + 1, k2]); tri(g[i, k], g[i + 1, k2], g[i, k2]); }
            var m = new Mesh { name = "ITM_Pico" + ch };
            m.SetVertices(pv); m.SetUVs(0, uv); m.SetTriangles(ix, 0); m.RecalculateNormals(); m.RecalculateBounds();
            picos[ch] = m; return m;
        }

        // 22/12: bloco de gelo partido (serac): prisma irregular com o topo inclinado e facetado
        static readonly Mesh[] gelos = new Mesh[6];
        static Mesh GeloMalha(int v)
        {
            if (gelos[v] != null) return gelos[v];
            var r = new System.Random(7000 + v * 53); int L = 6 + v % 3;
            var an = new Vector3[4, L]; float ix0 = ((float)r.NextDouble() - 0.5f) * 0.4f, iz0 = ((float)r.NextDouble() - 0.5f) * 0.4f;
            for (int k = 0; k < L; k++)
            {
                float a = (k + ((float)r.NextDouble() - 0.5f) * 0.5f) * Mathf.PI * 2f / L, q = 0.5f + (float)r.NextDouble() * 0.12f, x = Mathf.Cos(a), z = Mathf.Sin(a);
                float topo = 0.80f + x * ix0 + z * iz0;
                an[0, k] = new Vector3(x * q * 1.06f, 0f, z * q * 1.06f); an[1, k] = new Vector3(x * q, topo * 0.55f, z * q);
                an[2, k] = new Vector3(x * q * 0.9f, topo, z * q * 0.9f); an[3, k] = new Vector3(x * q * 0.55f, topo + 0.13f + (float)r.NextDouble() * 0.05f, z * q * 0.55f);
            }
            var pv = new List<Vector3>(); var uv = new List<Vector2>(); var ix = new List<int>();
            System.Action<Vector3, Vector3, Vector3> tri = (p0, p1, p2) =>
            {
                var c = (p0 + p1 + p2) / 3f; var n = Vector3.Cross(p1 - p0, p2 - p0);
                if (Vector3.Dot(n, new Vector3(c.x, c.y > 0.6f ? 0.4f : 0f, c.z)) < 0f) { var q = p1; p1 = p2; p2 = q; }
                foreach (var q in new[] { p0, p1, p2 }) { ix.Add(pv.Count); pv.Add(q); uv.Add(new Vector2((q.x + q.z) * 1.2f, q.y * 1.2f)); }
            };
            for (int i = 0; i < 3; i++)
                for (int k = 0; k < L; k++) { int k2 = (k + 1) % L; tri(an[i, k], an[i + 1, k], an[i + 1, k2]); tri(an[i, k], an[i + 1, k2], an[i, k2]); }
            var cen = Vector3.zero; for (int k = 0; k < L; k++) cen += an[3, k] / L;
            for (int k = 0; k < L; k++) tri(an[3, k], cen, an[3, (k + 1) % L]);
            var m = new Mesh { name = "ITM_Gelo" + v };
            m.SetVertices(pv); m.SetUVs(0, uv); m.SetTriangles(ix, 0); m.RecalculateNormals(); m.RecalculateBounds();
            return gelos[v] = m;
        }

        // 22/12: labareda (várias línguas torcidas; a cor vem da textura 'labareda', clara em baixo e vermelha na ponta)
        static readonly Mesh[] fogos = new Mesh[5];
        static Mesh FogoMalha(int v)
        {
            if (fogos[v] != null) return fogos[v];
            var r = new System.Random(9100 + v * 37); const int L = 7, A = 7;
            var pv = new List<Vector3>(); var uv = new List<Vector2>(); var ix = new List<int>();
            for (int q = 0; q < 5; q++)
            {
                float a0 = q * 1.57f + (float)r.NextDouble(), dist = q == 0 ? 0f : 0.20f + (float)r.NextDouble() * 0.10f, alt = q == 0 ? 1f : 0.40f + (float)r.NextDouble() * 0.38f, raio = q == 0 ? 0.27f : 0.15f + (float)r.NextDouble() * 0.05f, fase = (float)r.NextDouble() * 6.28f;
                int b0 = pv.Count;
                for (int i = 0; i <= A; i++)
                {
                    float t = i / (float)A, rr = raio * Mathf.Pow(Mathf.Max(0f, Mathf.Sin(Mathf.PI * Mathf.Min(0.985f, 0.30f + t * 0.70f))), 0.9f) * (1f - t * 0.25f);
                    var c = new Vector3(Mathf.Cos(a0) * dist * (1f - t * 0.35f) + Mathf.Sin(t * 4.5f + fase) * 0.09f * t, t * alt, Mathf.Sin(a0) * dist * (1f - t * 0.35f) + Mathf.Cos(t * 4f + fase) * 0.09f * t);
                    for (int k = 0; k <= L; k++) { float a = k * Mathf.PI * 2f / L + t * 1.6f; pv.Add(c + new Vector3(Mathf.Cos(a) * rr, 0f, Mathf.Sin(a) * rr)); uv.Add(new Vector2(k / (float)L + q * 0.2f, Mathf.Clamp(t * (0.55f + 0.42f * alt), 0.01f, 0.98f))); }
                }
                for (int i = 0; i < A; i++)
                    for (int k = 0; k < L; k++) { int a = b0 + i * (L + 1) + k, b = a + L + 1; ix.AddRange(new[] { a, b, a + 1, a + 1, b, b + 1 }); }
            }
            var m = new Mesh { name = "ITM_Fogo" + v };
            m.SetVertices(pv); m.SetUVs(0, uv); m.SetTriangles(ix, 0); m.RecalculateNormals(); m.RecalculateBounds();
            return fogos[v] = m;
        }

        static Material MatFogo()
        {
            var m = Mat("G_labareda", Color.black, "labareda", 0f, Color.white * 1.25f);
            var t = m.GetTexture("_BaseMap");
            if (t != null) { m.SetTexture("_EmissionMap", t); EditorUtility.SetDirty(m); }
            return m;
        }

        // 22/12: cristal facetado (era um cone liso todo a brilhar): coluna de 6 lados com ponta e dois cristais pequenos ao lado
        static readonly Mesh[] cristais = new Mesh[4];
        static Mesh CristalMalha(int v)
        {
            if (cristais[v] != null) return cristais[v];
            var r = new System.Random(5200 + v * 61); var pv = new List<Vector3>(); var uv = new List<Vector2>(); var ix = new List<int>();
            for (int q = 0; q < 3; q++)
            {
                float a0 = q * 2.4f + v, alt = q == 0 ? 1f : 0.42f + (float)r.NextDouble() * 0.2f, raio = q == 0 ? 0.30f : 0.16f, ombro = 0.62f + (float)r.NextDouble() * 0.12f;
                var b = q == 0 ? Vector3.zero : new Vector3(Mathf.Cos(a0) * 0.30f, 0f, Mathf.Sin(a0) * 0.30f); var inc = q == 0 ? Vector3.zero : new Vector3(Mathf.Cos(a0), 0f, Mathf.Sin(a0)) * 0.22f;
                System.Func<int, float, float, Vector3> pt = (k, y, rr) => { float a = k * Mathf.PI / 3f + v; return b + inc * y + new Vector3(Mathf.Cos(a) * rr, y * alt, Mathf.Sin(a) * rr); };
                var ponta = b + inc + new Vector3(0.02f, alt, -0.02f);
                for (int k = 0; k < 6; k++)
                {
                    Vector3 p0 = pt(k, 0f, raio * 0.82f), p1 = pt(k + 1, 0f, raio * 0.82f), p2 = pt(k, ombro, raio), p3 = pt(k + 1, ombro, raio);
                    foreach (var w in new[] { p0, p2, p1, p1, p2, p3, p2, ponta, p3 }) { ix.Add(pv.Count); pv.Add(w); uv.Add(new Vector2(w.x + w.z, w.y)); }
                }
            }
            var m = new Mesh { name = "ITM_Cristal" + v };
            m.SetVertices(pv); m.SetUVs(0, uv); m.SetTriangles(ix, 0); m.RecalculateNormals(); m.RecalculateBounds();
            return cristais[v] = m;
        }

        static int Feitio(O o, int n) { return Mathf.Abs(Mathf.RoundToInt(o.x * 7f + o.z * 13f)) % n; }
        static bool TexRocha(string t) { return t == "granito" || t == "rk_rocha" || t == "rocha_vermelha" || t == "rocha_vulcanica" || t == "pedra_areia"; }

        static Mesh Cone()
        {
            ConferirPasta();
            if (malhaCone != null) return malhaCone;
            malhaCone = Object.Instantiate(ITMPersonagens.ITMKit.ObterMesh(ITMPersonagens.Forma.Cone, 0f));
            malhaCone.name = "Cone";
            string caminho = PastaGerado + "/Malhas/Cone.asset";
            AssetDatabase.DeleteAsset(caminho);
            AssetDatabase.CreateAsset(malhaCone, caminho);
            return malhaCone;
        }

        static Mesh Piramide()
        {
            ConferirPasta();
            if (malhaPiramide != null) return malhaPiramide;
            var t = new Vector3(0, 1, 0);
            var b = new[] { new Vector3(-0.5f, 0, -0.5f), new Vector3(0.5f, 0, -0.5f), new Vector3(0.5f, 0, 0.5f), new Vector3(-0.5f, 0, 0.5f) };
            var v = new System.Collections.Generic.List<Vector3>();
            var uv = new System.Collections.Generic.List<Vector2>();
            var tri = new System.Collections.Generic.List<int>();
            for (int i = 0; i < 4; i++)
            {
                int k = v.Count;
                v.Add(b[i]); v.Add(t); v.Add(b[(i + 1) % 4]);
                uv.Add(new Vector2(0, 0)); uv.Add(new Vector2(0.5f, 1)); uv.Add(new Vector2(1, 0));
                tri.Add(k); tri.Add(k + 1); tri.Add(k + 2);
            }
            int f = v.Count;
            foreach (var p in b) { v.Add(p); uv.Add(new Vector2(p.x + 0.5f, p.z + 0.5f)); }
            tri.AddRange(new[] { f, f + 2, f + 1, f, f + 3, f + 2 });
            malhaPiramide = new Mesh { name = "Piramide" };
            malhaPiramide.SetVertices(v); malhaPiramide.SetUVs(0, uv); malhaPiramide.SetTriangles(tri, 0);
            malhaPiramide.RecalculateNormals(); malhaPiramide.RecalculateBounds();
            string caminho = PastaGerado + "/Malhas/Piramide.asset";
            AssetDatabase.DeleteAsset(caminho);
            AssetDatabase.CreateAsset(malhaPiramide, caminho);
            return malhaPiramide;
        }

        // v0.9t PROPS DO KENNEY (Racing Kit, CC0): bancadas, boxes, tendas, torres de faixas, outdoors, pórticos de luzes...
        // A malha vem de Resources/ITM_Teste/kr_<nome>.bytes (Ferramentas/kenney/kr.py) com uma submalha por cor ("c_rrggbb")
        // ou por textura ("t_<nome>" -> Resources/ITM_Teste/kr_t_<nome>.png). Escala uniforme = sx. A frente é o +Z local.
        static void PropKenney(Transform raiz, Juntador j, O o, string nome)
        {
            if (string.IsNullOrEmpty(nome)) return;
            var d = ITMJogo.ITMEstiloNovo.Malha("kr_" + nome);
            if (d == null || d.malha == null) return;
            float e = Mathf.Max(0.01f, o.sx);
            var r = Yaw(o.yaw);
            var p = new Vector3(o.x, o.y, o.z);
            var b = d.malha.bounds;
            Vector3 centro = p + r * (b.center * e), tam = b.size * e;
            // 22/12: s = (escala, modo do colisor, forçar): modo 2 = colisor igual à malha (arcos, túneis, salas); forçar = 1 -> pode estar por cima da pista
            float yP; bool forcar = o.sz == 9f;
            if (!forcar && ITMConstrutorMapa.InvadePista(new Vector3(centro.x, p.y, centro.z), o.yaw, tam.x, tam.z, p.y + b.min.y * e, p.y + b.max.y * e, out yP)) { ignorados++; return; }
            var mtx = TRS(p, r, Vector3.one * e);
            for (int i = 0; i < d.malha.subMeshCount && i < d.materiais.Length; i++) j.Add(d.malha, mtx, MatKit(d.materiais[i], SemSombra(nome)), i);
            if (o.sy == 2f)
            {
                var g = new GameObject("Colisor_kr_" + nome); g.transform.SetParent(raiz, false); g.transform.position = p; g.transform.rotation = r; g.transform.localScale = Vector3.one * e; g.layer = LayerAmbiente;
                g.AddComponent<MeshCollider>().sharedMesh = MalhaColisor("kr_" + nome, d.malha);
            }
            else if ((o.cor & Colide) != 0)
                Bloqueio(raiz, "Colisor_kr_" + nome, centro, r, new Vector3(Mathf.Max(0.3f, tam.x), tam.y, Mathf.Max(0.3f, tam.z)));
        }

        // 23/12: PEÇAS DO CIRCUITO iguais em todos os mapas (Ferramentas/remake/kit56/circ56.py): antes eram cubos e cilindros lisos
        static bool PecaKit(Juntador j, string nome, Vector3 p, Quaternion r, Vector3 e)
        {
            var d = ITMJogo.ITMEstiloNovo.Malha("kr_" + nome); if (d == null || d.malha == null) return false;
            var mtx = TRS(p, r, e); for (int i = 0; i < d.malha.subMeshCount && i < d.materiais.Length; i++) j.Add(d.malha, mtx, MatKit(d.materiais[i], false), i);
            return true;
        }
        // as setas estavam viradas para FORA da pista (via-se só um retângulo preto); agora olham para a estrada, 25 graus para quem chega
        static bool PlacaCurva(Transform raiz, Juntador j, O o)
        {
            bool dir = o.sx >= 0f; var p = new Vector3(o.x, o.y, o.z); var r = Yaw(o.yaw + (dir ? 25f : -25f)); if (!PecaKit(j, dir ? "cr_placa_d" : "cr_placa_e", p, r, Vector3.one)) return false;
            Bloqueio(raiz, "Colisor_placa", p + Vector3.up * 1.1f, r, new Vector3(3.5f, 2.2f, 0.4f)); return true;
        }
        static bool Portico(Transform raiz, Juntador j, O o)
        {
            var p = new Vector3(o.x, o.y, o.z); var r = Yaw(o.yaw); if (!PecaKit(j, "cr_partida", p, r, Vector3.one)) return false;
            foreach (float x in new[] { -9f, 9f }) Bloqueio(raiz, "Colisor_portico", p + r * new Vector3(x, 4.5f, 0), r, new Vector3(2.2f, 9f, 2.2f));
            var g = Grupo(raiz, "Portico_Partida", o.x, o.y, o.z, o.yaw); var logo = Mat("LogoITM", Color.white, "Assets/ITM_Jogo/Resources/ITM_UI/logo_itm_kart.png", 0.3f, new Color(0.25f, 0.25f, 0.25f), null, true);
            Prim(PrimitiveType.Quad, g, "LogoFrente", new Vector3(0, 10.5f, -0.9f), Vector3.zero, new Vector3(7.6f, 3.8f, 1f), logo);
            Prim(PrimitiveType.Quad, g, "LogoTras", new Vector3(0, 10.5f, 0.9f), new Vector3(0, 180, 0), new Vector3(7.6f, 3.8f, 1f), logo); return true;
        }
        /// peça solta (fora do lote do cenário); a malha fica gravada como asset
        public static GameObject PecaSolta(Transform pai, string nome, Vector3 p, Quaternion r, Vector3 e)
        {
            var d = ITMJogo.ITMEstiloNovo.Malha("kr_" + nome); if (d == null || d.malha == null) return null;
            var g = new GameObject(nome); g.transform.SetParent(pai, false); g.transform.SetPositionAndRotation(p, r); g.transform.localScale = e; g.AddComponent<MeshFilter>().sharedMesh = MalhaColisor("kr_" + nome, d.malha);
            var ms = new Material[d.materiais.Length]; for (int i = 0; i < ms.Length; i++) ms[i] = MatKit(d.materiais[i], false); g.AddComponent<MeshRenderer>().sharedMaterials = ms; return g;
        }

        // a malha do colisor tem de ser um asset (senão perde-se ao gravar a cena)
        static Mesh MalhaColisor(string nome, Mesh m)
        {
            string c = "Assets/ITM_Jogo/Mapas/Gerado/Colisores/" + nome + ".asset";
            var a = AssetDatabase.LoadAssetAtPath<Mesh>(c);
            if (a != null && a.vertexCount == m.vertexCount && (a.bounds.size - m.bounds.size).sqrMagnitude < 0.0001f) return a;
            System.IO.Directory.CreateDirectory("Assets/ITM_Jogo/Mapas/Gerado/Colisores");
            var n = Object.Instantiate(m); n.name = nome;
            if (a != null) AssetDatabase.DeleteAsset(c);
            AssetDatabase.CreateAsset(n, c); return n;
        }

        // 22/12: materiais do KIT 5.6 (Ferramentas/remake/kit56): c_ cor · e_ luz · m_ metal · v_ vidro · f_<textura>[@cor] · t_/ta_ texturas dos pacotes · a_ anime (toon com contorno)
        // paredes e tetos das salas não fazem sombra (senão o sol nunca entrava e ficava tudo às escuras)
        static bool SemSombra(string n) { foreach (var q in new[] { "cl_teto", "cl_janela", "cl_quadro", "cl_parede", "cl_porta", "ho_teto", "ho_parede", "ho_janela", "ho_porta", "me_teto", "me_parede", "es_planeta" }) if (n == q) return true; return false; }

        static Material MatKit(string mn, bool ss)
        {
            var m = MatKit(mn); if (!ss) return m;
            string nome = (m.name.StartsWith("G_") ? "K5_c_" + m.name.Substring(2) : m.name) + "_ss", c = "Assets/ITM_Jogo/Mapas/Gerado/Materiais/" + nome + ".mat";
            var k = AssetDatabase.LoadAssetAtPath<Material>(c); if (k != null) return k;
            k = new Material(m) { name = nome }; System.IO.Directory.CreateDirectory("Assets/ITM_Jogo/Mapas/Gerado/Materiais"); AssetDatabase.CreateAsset(k, c); return k;
        }

        static Material MatKit(string mn)
        {
            const string PR = "Assets/ITM_Jogo/Resources/ITM_Teste/kr_";
            if (mn.StartsWith("ta_")) return Mat("KR_" + mn, Color.white, PR + mn + ".png", 0.1f, null, null, true);
            if (mn.StartsWith("t_")) return Mat("KR_" + mn, Color.white, PR + mn + ".png", 0.15f);
            string res = mn.Length > 2 ? mn.Substring(2) : "";
            if (mn.StartsWith("f_"))
            {
                int k = res.IndexOf('@'); string tex = k < 0 ? res : res.Substring(0, k); Color cor = Color.white;
                if (k >= 0) ColorUtility.TryParseHtmlString("#" + res.Substring(k + 1), out cor);
                bool lava = tex == "lava"; float br = tex == "gelo" || tex.StartsWith("azulejo") ? 0.6f : 0.15f;
                return Mat("K5_" + res.Replace("@", "_"), cor, tex, br, lava ? (Color?)(Color.white * 1.6f) : null);
            }
            int c = 0xcccccc; if (res.Length >= 6) int.TryParse(res.Substring(0, 6), System.Globalization.NumberStyles.HexNumber, null, out c);
            Color q = CorDe(c); q.a = 1f;
            if (mn.StartsWith("e_"))
            {
                // 22/12: as janelas acesas (cores claras) saíam brancas a encandear; quanto menos cor tem a luz, menos brilha
                float hh, ss, vv; Color.RGBToHSV(q, out hh, out ss, out vv); var es = Color.HSVToRGB(hh, Mathf.Min(1f, ss * 1.25f), vv);
                return Mat("K5_e_" + res, Color.Lerp(q * 0.35f, q, ss), null, 0.3f, es * (0.35f + 1.55f * ss));
            }
            if (mn.StartsWith("m_")) return Mat("K5_m_" + res, q, null, 0.62f, null, null, false, 0.7f);
            if (mn.StartsWith("v_")) return Mat("K5_v_" + res, q, null, 0.88f, null, null, false, 0.15f);
            if (mn.StartsWith("a_")) return MatAnime(res, q);
            return MatGenerico(c, null);   // "G_RRGGBB": as cores lisas de cada zona vão todas numa malha só (paleta)
        }

        static Material MatAnime(string nome, Color q)
        {
            string c = "Assets/ITM_Jogo/Mapas/Gerado/Materiais/K5_a_" + nome + ".mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(c); if (m != null) return m;
            m = new Material(ITMJogo.ITMEstiloNovo.Toon(q, null, 0f, 0.02f, 0.12f)) { name = "K5_a_" + nome };
            System.IO.Directory.CreateDirectory("Assets/ITM_Jogo/Mapas/Gerado/Materiais");
            AssetDatabase.CreateAsset(m, c); return m;
        }

        // 21/12 (noite): PRÉDIO a sério: fachada com janelas, varandas e relevo (fp_<estilo>.png: 8 x 8 vãos de 3 x 3,3 m), lojas no
        // rés do chão, platibanda e coisas no telhado. "g_predio:<estilo>_<opções>": n = noite (janelas acesas), l = lojas, t = já tem telhado.
        static Material MatPredio(string estilo, Color cor, bool noite)
        {
            float q = estilo == "neon" ? 0f : estilo == "vidro" ? 0.3f : estilo == "lojas" ? 0f : 0.6f;
            var c = Color.Lerp(Color.white, cor, q);
            c = new Color(Mathf.Round(c.r * 6f) / 6f, Mathf.Round(c.g * 6f) / 6f, Mathf.Round(c.b * 6f) / 6f);
            bool luz = noite || estilo == "neon";
            string nome = "FP_" + estilo + "_" + ColorUtility.ToHtmlStringRGB(c) + (luz ? "_n" : "");
            var m = Mat(nome, c, "fp_" + estilo, estilo == "vidro" ? 0.72f : 0.22f, luz ? (Color?)(Color.white * (estilo == "neon" ? 2.1f : 1.5f)) : null);
            if (luz)
            {
                var e = AssetDatabase.LoadAssetAtPath<Texture2D>(PastaTex + "fp_" + estilo + "_e.png");
                if (e != null) m.SetTexture("_EmissionMap", e);
            }
            return m;
        }

        static Mesh Parede(float w, float fundo, float y0, float y1, float u0, float u1W, float u1F, float v0, float v1)
        {
            // 4 paredes (frente, direita, trás, esquerda) com UV por parede
            var v = new List<Vector3>(); var n = new List<Vector3>(); var uv = new List<Vector2>(); var t = new List<int>();
            float a = w * 0.5f, b = fundo * 0.5f;
            var cantos = new[] { new Vector3(a, 0, b), new Vector3(-a, 0, b), new Vector3(-a, 0, -b), new Vector3(a, 0, -b), new Vector3(a, 0, b) };
            for (int k = 0; k < 4; k++)
            {
                Vector3 p = cantos[k], q = cantos[k + 1]; var nn = k == 0 ? Vector3.forward : k == 1 ? Vector3.left : k == 2 ? Vector3.back : Vector3.right;
                float u1 = k % 2 == 0 ? u1W : u1F, du = u0 + k * 0.25f; int i = v.Count;
                v.Add(p + Vector3.up * y0); v.Add(p + Vector3.up * y1); v.Add(q + Vector3.up * y1); v.Add(q + Vector3.up * y0);
                for (int z = 0; z < 4; z++) n.Add(nn);
                uv.Add(new Vector2(du, v0)); uv.Add(new Vector2(du, v1)); uv.Add(new Vector2(du + u1, v1)); uv.Add(new Vector2(du + u1, v0));
                t.AddRange(new[] { i, i + 1, i + 2, i, i + 2, i + 3 });
            }
            var m = new Mesh { name = "ITM_Parede" }; m.SetVertices(v); m.SetNormals(n); m.SetUVs(0, uv); m.SetTriangles(t, 0);
            // confere a orientação: a frente tem de olhar para fora
            if (Vector3.Dot(Vector3.Cross(v[1] - v[0], v[2] - v[0]), n[0]) < 0f) { t.Reverse(); m.SetTriangles(t, 0); }
            m.RecalculateBounds(); m.RecalculateTangents(); return m;
        }

        static void Predio(Juntador j, Vector3 p, Quaternion r, Vector3 s, int cor, string desc, int sorte)
        {
            var partes = desc.Split('_'); string estilo = partes[0], op = partes.Length > 1 ? partes[1] : "";
            bool noite = op.Contains("n"), lojas = op.Contains("l"), telhado = op.Contains("t");
            var c = CorDe(cor); float y0 = 0f, h = s.y; var mtx = TRS(p, r, Vector3.one);
            // o chão ali: as lojas assentam no passeio, não na base enterrada do prédio
            var ter = Terrain.activeTerrain; float chao = 0f;
            if (ter != null) chao = Mathf.Clamp(ter.SampleHeight(p) + ter.transform.position.y - p.y, 0f, h * 0.45f);
            var liso = MatGenerico((cor & 0xFFFFFF), null);
            int nW = Mathf.Max(1, Mathf.RoundToInt(s.x / 3f)), nF = Mathf.Max(1, Mathf.RoundToInt(s.z / 3f));
            float u0 = (sorte % 8) / 8f, vb = (sorte / 8 % 8) / 8f;
            if (lojas && h - chao > 12f)
            {
                if (chao > 0.3f) j.Add(Parede(s.x, s.z, 0f, chao, 0, 1, 1, 0, 1), mtx, liso);
                float lv = (sorte & 1) * 0.5f;
                j.Add(Parede(s.x + 0.24f, s.z + 0.24f, chao - 0.2f, chao + 4.4f, (sorte % 4) / 4f, Mathf.Max(1, Mathf.RoundToInt(s.x / 4f)) / 4f, Mathf.Max(1, Mathf.RoundToInt(s.z / 4f)) / 4f, lv + 0.002f, lv + 0.498f), mtx, MatPredio("lojas", c, noite));
                j.Add(malhaCubo, mtx * Matrix4x4.TRS(new Vector3(0, chao + 4.5f, 0), Quaternion.identity, new Vector3(s.x + 0.9f, 0.28f, s.z + 0.9f)), MatGenerico(0x6E6A66, null));
                y0 = chao + 4.4f;
            }
            else if (chao > 4f) { j.Add(Parede(s.x, s.z, 0f, chao - 1f, 0, 1, 1, 0, 1), mtx, liso); y0 = chao - 1f; }
            int pisos = Mathf.Max(1, Mathf.RoundToInt((h - y0) / 3.3f));
            j.Add(Parede(s.x, s.z, y0, h, u0, nW / 8f, nF / 8f, vb, vb + pisos / 8f), mtx, MatPredio(estilo, c, noite));
            if (telhado) return;
            // telhado: laje, platibanda e tralha
            var laje = MatGenerico(estilo == "neon" ? 0x1C1E2A : 0x8A8782, null); var borda = MatGenerico(estilo == "neon" ? 0x34384C : (cor & 0xFFFFFF), null);
            j.Add(malhaCubo, mtx * Matrix4x4.TRS(new Vector3(0, h - 0.1f, 0), Quaternion.identity, new Vector3(s.x, 0.2f, s.z)), laje);
            for (int k = -1; k <= 1; k += 2)
            {
                j.Add(malhaCubo, mtx * Matrix4x4.TRS(new Vector3(0, h + 0.3f, k * (s.z * 0.5f)), Quaternion.identity, new Vector3(s.x + 0.6f, 1.3f, 0.5f)), borda);
                j.Add(malhaCubo, mtx * Matrix4x4.TRS(new Vector3(k * (s.x * 0.5f), h + 0.3f, 0), Quaternion.identity, new Vector3(0.5f, 1.3f, s.z + 0.6f)), borda);
            }
            var rr = new System.Random(sorte); int n = 1 + sorte % 3;
            for (int k = 0; k < n; k++)
            {
                float x = (float)(rr.NextDouble() - 0.5) * s.x * 0.6f, z = (float)(rr.NextDouble() - 0.5) * s.z * 0.6f; int tipo = rr.Next(3);
                if (tipo == 0) { j.Add(malhaCubo, mtx * Matrix4x4.TRS(new Vector3(x, h + 1.4f, z), Quaternion.identity, new Vector3(3.2f, 2.8f, 3.6f)), laje); }
                else if (tipo == 1) { j.Add(malhaCilindro, mtx * Matrix4x4.TRS(new Vector3(x, h + 2.2f, z), Quaternion.identity, new Vector3(2.6f, 1.3f, 2.6f)), MatGenerico(0x7A5A44, null)); j.Add(malhaCubo, mtx * Matrix4x4.TRS(new Vector3(x, h + 0.5f, z), Quaternion.identity, new Vector3(1.7f, 1f, 1.7f)), MatGenerico(0x3A3D42, null)); }
                else { for (int q = 0; q < 2; q++) j.Add(malhaCubo, mtx * Matrix4x4.TRS(new Vector3(x + q * 1.9f, h + 0.65f, z), Quaternion.identity, new Vector3(1.4f, 1.2f, 1.4f)), MatGenerico(0xC4C8CC, null)); }
            }
            if (sorte % 5 == 0 && h > 35f) j.Add(malhaCilindro, mtx * Matrix4x4.TRS(new Vector3(0, h + 5f, 0), Quaternion.identity, new Vector3(0.25f, 5f, 0.25f)), MatGenerico(0xB03030, null));
        }

        static bool ObjetoGenerico(Transform raiz, Juntador j, O o)
        {
            if (!o.t.StartsWith("g_")) return false;
            string tipo = o.t, tex = null;
            int dp = tipo.IndexOf(':');
            if (dp > 0) { tex = tipo.Substring(dp + 1); tipo = tipo.Substring(0, dp); }
            var p = new Vector3(o.x, o.y, o.z);
            var r = Yaw(o.yaw);
            var s = new Vector3(o.sx, o.sy, o.sz);

            if (tipo == "g_kr") { PropKenney(raiz, j, o, tex); return true; }   // v0.9t: props do Racing Kit do Kenney (CC0)

            if (tipo == "g_luz")
            {
                var g = Grupo(raiz, "Luz", o.x, o.y, o.z, 0);
                var l = g.gameObject.AddComponent<Light>();
                l.type = LightType.Point; l.range = o.sx; l.intensity = o.sy; l.color = CorDe(o.cor);
                l.shadows = LightShadows.None;
                return true;
            }

            // 22/12: os picos assentam em encostas: enterram-se para a base não ficar no ar do lado de baixo
            if (tipo == "g_monte" || tipo == "g_montneve") { float enterra = Mathf.Max(s.x, s.z) * 0.38f; p.y -= enterra; s.y += enterra; }

            // nunca no meio da pista: lajes rasas descem para baixo do asfalto; peças grandes encolhem; o resto não se põe
            float yP;
            float yLo = Mathf.Min(p.y, p.y + s.y), yHi = Mathf.Max(p.y, p.y + s.y);
            if (ITMConstrutorMapa.InvadePista(p, o.yaw, s.x, s.z, yLo, yHi, out yP))
            {
                if (s.y > 0f && s.y <= 0.6f && p.y + s.y <= yP + 0.6f) { p.y = yP - 0.06f - s.y; }
                else if (Mathf.Max(s.x, s.z) > 20f)
                {
                    int tent = 0;
                    while (tent++ < 14 && ITMConstrutorMapa.InvadePista(p, o.yaw, s.x, s.z, Mathf.Min(p.y, p.y + s.y), Mathf.Max(p.y, p.y + s.y), out yP)) s *= 0.86f;
                    if (tent >= 15) { ignorados++; return true; }
                }
                else { ignorados++; return true; }
            }

            if (tipo == "g_predio")
            {
                Predio(j, p, r, s, o.cor, tex ?? "escritorio", Sorte(o, 9973));
                if ((o.cor & Colide) != 0) Bloqueio(raiz, "Colisor_g_predio", p + Vector3.up * s.y * 0.5f, r, s);
                return true;
            }

            if (tex == "granito" && (tipo == "g_rocha" || tipo == "g_esf" || tipo == "g_monte")) tex = "rk_rocha";   // o granito é um muro de pedra aparelhada
            // 22/12: as placas lisas a brilhar por cima da pista (pórticos dos mapas A-B) passam a faixa desenhada
            bool faixa = tipo == "g_caixa" && tex == null && (o.cor & Brilha) != 0 && s.x >= 20f && s.z <= 0.5f && s.y >= 1.4f && s.y <= 2.4f;
            if (faixa) { p.y -= 0.25f; s.y += 0.5f; }
            bool cristal = tex == null && (o.cor & Brilha) != 0 && s.y > 0.9f && (tipo == "g_cone" || tipo == "g_pir");
            var mat = cristal ? Mat("G_cristal_" + (o.cor & 0xFFFFFF).ToString("X6"), CorDe(o.cor & 0xFFFFFF), null, 0.85f, CorDe(o.cor & 0xFFFFFF) * 0.55f) : tipo == "g_fogo" ? MatFogo() : faixa ? MatFaixa(o.cor) : MatGenerico(o.cor, tex);
            Mesh m; Matrix4x4 mtx;
            switch (tipo)
            {
                case "g_caixa":
                    if (faixa) { m = CaixaUV(s, s.x, s.y, true); mtx = TRS(p, r, Vector3.one); }
                    else if (tex != null) { m = CaixaUV(s, 4f, 4f, true); mtx = TRS(p, r, Vector3.one); }
                    else { m = malhaCubo; mtx = TRS(p + Vector3.up * s.y * 0.5f, r, s); }
                    break;
                case "g_cilh": m = malhaCilindro; mtx = TRS(p + Vector3.up * s.y * 0.5f, r * Quaternion.Euler(90, 0, 0), new Vector3(s.x, s.z * 0.5f, s.y)); break;
                case "g_cil": m = malhaCilindro; mtx = TRS(p + Vector3.up * s.y * 0.5f, r, new Vector3(s.x, s.y * 0.5f, s.z)); break;
                case "g_esf" when TexRocha(tex): m = RochaMalha(Feitio(o, 8)); mtx = TRS(p + Vector3.up * s.y * 0.24f, r, new Vector3(s.x * 1.08f, s.y * 1.4f, s.z * 1.08f)); break;   // 22/12: pedregulho facetado em vez de bola
                case "g_esf": m = malhaEsfera; mtx = TRS(p + Vector3.up * s.y * 0.5f, r, s); break;
                // 21/12: rocha facetada (low-poly) em vez do "ovo deitado" — 8 feitios, escolhidos pela posição
                case "g_rocha": m = RochaMalha(Mathf.Abs(Mathf.RoundToInt(o.x * 7f + o.z * 13f)) % 8); mtx = TRS(p + Vector3.up * s.y * 0.16f, r, s); break;   // base achatada a -0,175 → assenta em p
                // altura negativa = virado para baixo (rodar 180 graus em vez de escala negativa, que estraga as faces ao juntar malhas)
                case "g_cone" when cristal:
                case "g_pir" when cristal: m = CristalMalha(Feitio(o, 4)); mtx = TRS(p, r, new Vector3(s.x * 1.1f, s.y, s.z * 1.1f)); break;
                case "g_monte": m = PicoMalha(Feitio(o, 6), 1); mtx = TRS(p, r, s); break;       // rocha do pico
                case "g_montneve": m = PicoMalha(Feitio(o, 6), 2); mtx = TRS(p, r, s); break;    // neve do mesmo pico
                case "g_fogo": m = FogoMalha(Feitio(o, 5)); mtx = TRS(p, r, s); break;
                case "g_gelo": m = GeloMalha(Feitio(o, 6)); mtx = TRS(p, r, s); break;
                case "g_cone" when s.y > 12f && s.x > 4f && s.z > 4f: m = PicoMalha(Feitio(o, 6), 0); mtx = TRS(p, r, new Vector3(s.x * 1.12f, s.y, s.z * 1.12f)); break;   // cones grandes = picos
                case "g_cone": m = Cone(); mtx = s.y < 0 ? TRS(p, r * Quaternion.Euler(180, 0, 0), new Vector3(s.x, -s.y, s.z)) : TRS(p, r, s); break;
                case "g_pir": m = Piramide(); mtx = s.y < 0 ? TRS(p, r * Quaternion.Euler(180, 0, 0), new Vector3(s.x, -s.y, s.z)) : TRS(p, r, s); break;
                default: return false;
            }

            if ((o.cor & (RodaY | RodaZ)) != 0)
            {
                // peça solta (não junta) para poder rodar
                var g = new GameObject(tipo + "_roda");
                g.transform.SetParent(raiz, false);
                g.transform.position = mtx.GetColumn(3);
                g.transform.rotation = r;
                var filho = new GameObject("Malha");
                filho.transform.SetParent(g.transform, false);
                filho.transform.localScale = mtx.lossyScale;
                filho.AddComponent<MeshFilter>().sharedMesh = m;
                filho.AddComponent<MeshRenderer>().sharedMaterial = mat;
                var rod = g.AddComponent<ITMRodar>();
                rod.grausPorSegundo = (o.cor & RodaZ) != 0 ? new Vector3(0, 0, 12f) : new Vector3(0, 20f, 0);
            }
            else j.Add(m, mtx, mat);

            if ((o.cor & Colide) != 0)
                Bloqueio(raiz, "Colisor_" + tipo, p + Vector3.up * s.y * 0.5f, r, new Vector3(Mathf.Max(0.3f, s.x * (tipo == "g_caixa" ? 1f : 0.75f)), s.y, Mathf.Max(0.3f, s.z * (tipo == "g_caixa" ? 1f : 0.75f))));
            return true;
        }
    }
}
