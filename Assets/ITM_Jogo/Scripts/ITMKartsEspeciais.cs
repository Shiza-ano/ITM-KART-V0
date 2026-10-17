using System.Collections.Generic;
using UnityEngine;

namespace ITMJogo
{
    // Karts especiais construídos por cima do kart clássico (a física é a mesma, só muda a "carroçaria"):
    //   100 = supercarro ITM (estilo superdesportivo italiano descapotável, sem marcas)
    //   101 = carro-tacho (da Francesinha): um tacho com molho, a tampa como asa e uma colher de pau à frente
    // As medidas estão em cm no referencial do modelo do kart clássico (as tabelas são geradas por itmgen/carros).
    public static partial class ITMKartsEspeciais
    {
        public const int Super = 100, Tacho = 101;

        public struct Det
        {
            public string prim, nome, mat;
            public Vector3 pos, rot, esc;
            public Det(string p, string n, float x, float y, float z, float rx, float ry, float rz, float sx, float sy, float sz, string m)
            {
                prim = p; nome = n; mat = m;
                pos = new Vector3(x, y, z); rot = new Vector3(rx, ry, rz); esc = new Vector3(sx, sy, sz);
            }
        }

        public static string Nome(int id)
        {
            return id == Super ? "Supercarro ITM" : id == Tacho ? "Carro-tacho" : "Kart ITM";
        }

        // ------------------------------------------------------------ materiais
        static readonly Dictionary<string, Material> mats = new Dictionary<string, Material>();

        static Material Mat(string nome, Color c, float brilho, float metal = 0f, Color? emissao = null, Texture tex = null, bool recorte = false)
        {
            Material m;
            if (mats.TryGetValue(nome, out m) && m != null) return m;
            var sh = Shader.Find("Universal Render Pipeline/Lit");
            if (sh == null) sh = Shader.Find("Standard");
            m = new Material(sh) { name = "ITM_" + nome };
            m.color = c;
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", c);
            if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", brilho);
            if (m.HasProperty("_Metallic")) m.SetFloat("_Metallic", metal);
            if (tex != null) { m.mainTexture = tex; if (m.HasProperty("_BaseMap")) m.SetTexture("_BaseMap", tex); }
            if (emissao.HasValue)
            {
                m.EnableKeyword("_EMISSION");
                m.SetColor("_EmissionColor", emissao.Value);
                m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeEmissive;
            }
            if (recorte)
            {
                m.SetFloat("_AlphaClip", 1f); m.SetFloat("_Cutoff", 0.5f);
                m.EnableKeyword("_ALPHATEST_ON");
                m.SetOverrideTag("RenderType", "TransparentCutout");
                m.renderQueue = 2450;
                if (m.HasProperty("_Cull")) m.SetFloat("_Cull", 0f);
            }
            mats[nome] = m;
            return m;
        }

        static Material MatDet(string n)
        {
            switch (n)
            {
                case "corpo": return Mat("SuperVerde", new Color(0.52f, 0.84f, 0.08f), 0.85f, 0.35f);
                case "preto": return Mat("PretoBrilho", new Color(0.04f, 0.04f, 0.05f), 0.75f);
                case "carbono": return Mat("Carbono", new Color(0.14f, 0.14f, 0.16f), 0.45f, 0.2f);
                case "vidro": return Mat("Vidro", new Color(0.08f, 0.11f, 0.16f), 0.95f, 0.3f);
                case "farol": return Mat("Farol", Color.white, 0.9f, 0f, new Color(2.5f, 2.5f, 2.6f));
                case "traseira": return Mat("Farolim", new Color(1f, 0.1f, 0.1f), 0.9f, 0f, new Color(2.6f, 0.15f, 0.12f));
                case "cromado": return Mat("Cromado", new Color(0.85f, 0.86f, 0.88f), 0.92f, 1f);
                case "tacho": return Mat("Inox", new Color(0.78f, 0.8f, 0.83f), 0.82f, 0.9f);
                case "molho": return Mat("Molho", new Color(0.86f, 0.33f, 0.08f), 0.7f);
                case "molho2": return Mat("MolhoClaro", new Color(0.95f, 0.5f, 0.15f), 0.75f);
                case "baquelite": return Mat("Baquelite", new Color(0.08f, 0.08f, 0.08f), 0.5f);
                case "madeira": return Mat("MadeiraColher", new Color(0.76f, 0.54f, 0.3f), 0.25f);
                case "ovo": return Mat("OvoClara", new Color(0.98f, 0.98f, 0.96f), 0.6f);
                case "gema": return Mat("OvoGema", new Color(1f, 0.68f, 0f), 0.8f);
                case "logo": return Mat("LogoKart", Color.white, 0.4f, 0f, null, Resources.Load<Texture2D>("ITM_UI/logo_itm_kart"), true);
            }
            return Mat("PretoBrilho", new Color(0.04f, 0.04f, 0.05f), 0.75f);
        }

        // ------------------------------------------------------------ aplicar
        public static void Aplicar(GameObject kart, int id)
        {
            Renderer corpo = null;
            foreach (var r in kart.GetComponentsInChildren<Renderer>(true))
            {
                if (r.name == "Kart_Body") { corpo = r; break; }
                if (corpo == null && r.sharedMaterial != null && r.sharedMaterial.name.StartsWith("KartBody")) corpo = r;
            }
            if (corpo == null) { Debug.LogWarning("ITM: não encontrei o corpo do kart em " + kart.name); return; }
            var velho = ITMKarts.Procurar(kart.transform, "ITM_Carenagem");
            if (velho != null) Object.Destroy(velho.gameObject);

            Bounds lb = ITMKarts.LimitesLocal(corpo, kart.transform);
            float k = lb.size.z / 197f;
            Vector3 origem = lb.center + new Vector3(0f, -34.4f, 4.6f) * k;   // ponto (0,0,0) do modelo em cm
            int camada = corpo.gameObject.layer;
            corpo.enabled = false; // o corpo do kart (com banco e volante) fica escondido; a carroçaria nova tapa tudo

            var kit = new GameObject("ITM_Carenagem").transform;
            kit.SetParent(kart.transform, false);
            var cm = new GameObject("cm").transform;
            cm.SetParent(kit, false);
            cm.localPosition = origem;
            cm.localScale = Vector3.one * k;

            Color jante;
            if (id == Tacho)
            {
                Malha(cm, "Tacho", Lathe(TachoPerfil, 48, new Vector3(0, 0, TachoZ)), MatDet("tacho"), camada);
                var tampa = Malha(cm, "Tampa", Lathe(TampaPerfil, 40, Vector3.zero), MatDet("tacho"), camada);
                tampa.transform.localPosition = new Vector3(0, 64f, -94f);
                tampa.transform.localRotation = Quaternion.Euler(-70f, 0, 0);
                Pecas(cm, TachoDet, camada);
                jante = new Color(0.86f, 0.33f, 0.08f);
            }
            else
            {
                Malha(cm, "Carrocaria", Loft(true), MatDet("corpo"), camada);
                Malha(cm, "Fundo", Loft(false), MatDet("preto"), camada);
                Pecas(cm, SuperDet, camada);
                jante = new Color(0.95f, 0.75f, 0.2f);
            }

            // rodas escuras com jantes (as jantes rodam com as rodas)
            var pneu = Mat("Pneu", new Color(0.07f, 0.07f, 0.07f), 0.2f);
            var mJ = Mat("Jante_" + ColorUtility.ToHtmlStringRGB(jante), jante, 0.85f, 0.9f);
            foreach (var r in kart.GetComponentsInChildren<Renderer>(true))
            {
                if (!r.name.StartsWith("Wheel")) continue;
                r.sharedMaterial = pneu;
                var b = ITMKarts.LimitesLocal(r, kart.transform);
                float s = Mathf.Sign(b.center.x);
                float diam = b.size.y;
                var j = ITMKarts.Peca(PrimitiveType.Cylinder, kit, "Jante", b.center + new Vector3(s * (b.extents.x + 0.003f), 0, 0), new Vector3(0, 0, 90), new Vector3(diam * 0.62f, 0.004f, diam * 0.62f), mJ, camada);
                j.transform.SetParent(r.transform, true);
            }
            var osso = ITMKarts.Procurar(kart.transform, "KartBase");
            kit.SetParent(osso != null ? osso : corpo.transform, true);
        }

        static void Pecas(Transform pai, Det[] dets, int camada)
        {
            foreach (var d in dets)
            {
                PrimitiveType t = d.prim == "Cylinder" ? PrimitiveType.Cylinder : d.prim == "Sphere" ? PrimitiveType.Sphere : d.prim == "Quad" ? PrimitiveType.Quad : d.prim == "Capsule" ? PrimitiveType.Capsule : PrimitiveType.Cube;
                ITMKarts.Peca(t, pai, d.nome, d.pos, d.rot, d.esc, MatDet(d.mat), camada);
            }
        }

        static GameObject Malha(Transform pai, string nome, Mesh m, Material mat, int camada)
        {
            var g = new GameObject(nome);
            g.layer = camada;
            g.transform.SetParent(pai, false);
            g.AddComponent<MeshFilter>().sharedMesh = m;
            var r = g.AddComponent<MeshRenderer>();
            r.sharedMaterial = mat;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.On;
            return g;
        }

        // ------------------------------------------------------------ geometria
        static float Interp(float[] t, float z)
        {
            int n = t.Length / 2;
            if (z <= t[0]) return t[1];
            for (int i = 1; i < n; i++)
            {
                float z0 = t[(i - 1) * 2], z1 = t[i * 2];
                if (z <= z1) return Mathf.Lerp(t[(i - 1) * 2 + 1], t[i * 2 + 1], (z - z0) / Mathf.Max(1e-4f, z1 - z0));
            }
            return t[n * 2 - 1];
        }

        static float YBaixo(float z)
        {
            float y = Interp(SuperYB, z);
            for (int i = 0; i < SuperRodas.Length; i += 3)
            {
                float wz = SuperRodas[i], wy = SuperRodas[i + 1], R = SuperRodas[i + 2];
                if (Mathf.Abs(z - wz) < R) y = Mathf.Max(y, wy + Mathf.Sqrt(R * R - (z - wz) * (z - wz)));
            }
            return y;
        }

        const int NQ = 7;

        // Secção em z: carroçaria (lado direito → tejadilho → lado esquerdo) ou fundo (cavas das rodas).
        static List<Vector2> Anel(float z, bool corpo)
        {
            float hw = Interp(SuperHW, z), ys = Interp(SuperYS, z), yt = Interp(SuperYT, z), yl = YBaixo(z);
            var r = new List<Vector2>();
            if (!corpo)
            {
                r.Add(new Vector2(hw, yl)); r.Add(new Vector2(hw - 24f, yl)); r.Add(new Vector2(-hw + 24f, yl)); r.Add(new Vector2(-hw, yl));
                return r;
            }
            var lado = new List<Vector2> { new Vector2(hw, yl) };
            for (int i = 0; i <= NQ; i++)
            {
                float a = i / (float)NQ * Mathf.PI * 0.5f;
                lado.Add(new Vector2(hw * Mathf.Sqrt(Mathf.Abs(Mathf.Cos(a))), ys + (yt - ys) * Mathf.Sqrt(Mathf.Abs(Mathf.Sin(a)))));
            }
            r.AddRange(lado);
            for (int i = lado.Count - 2; i >= 0; i--) r.Add(new Vector2(-lado[i].x, lado[i].y));
            return r;
        }

        static Mesh Loft(bool corpo)
        {
            var v = new List<Vector3>(); var tri = new List<int>();
            var zs = new List<float>();
            for (float z = -110f; z <= 108.01f; z += 2f) zs.Add(z);
            int n = 0;
            for (int k = 0; k < zs.Count; k++)
            {
                var a = Anel(zs[k], corpo); n = a.Count;
                foreach (var p in a) v.Add(new Vector3(p.x, p.y, zs[k]));
                if (k == 0) continue;
                int b0 = (k - 1) * n, b1 = k * n;
                for (int i = 0; i < n - 1; i++)
                {
                    tri.Add(b0 + i); tri.Add(b0 + i + 1); tri.Add(b1 + i);
                    tri.Add(b0 + i + 1); tri.Add(b1 + i + 1); tri.Add(b1 + i);
                }
            }
            // tampas (frente e trás) em leque
            foreach (int k in new[] { 0, zs.Count - 1 })
            {
                int b = k * n;
                float cy = 0f; for (int i = 0; i < n; i++) cy += v[b + i].y; cy /= n;
                int c = v.Count; v.Add(new Vector3(0, cy, zs[k]));
                for (int i = 0; i < n - 1; i++)
                {
                    if (k == 0) { tri.Add(b + i + 1); tri.Add(b + i); tri.Add(c); }
                    else { tri.Add(b + i); tri.Add(b + i + 1); tri.Add(c); }
                }
            }
            var m = new Mesh { name = corpo ? "SuperCarrocaria" : "SuperFundo" };
            m.SetVertices(v); m.SetTriangles(tri, 0);
            m.RecalculateNormals(); m.RecalculateBounds();
            return m;
        }

        // Sólido de revolução: perfil (raio, y) a rodar à volta do eixo y.
        static Mesh Lathe(float[] perfil, int seg, Vector3 centro)
        {
            int n = perfil.Length / 2;
            var v = new List<Vector3>(); var tri = new List<int>();
            for (int s = 0; s <= seg; s++)
            {
                float a = s / (float)seg * Mathf.PI * 2f;
                for (int i = 0; i < n; i++)
                    v.Add(centro + new Vector3(perfil[i * 2] * Mathf.Sin(a), perfil[i * 2 + 1], perfil[i * 2] * Mathf.Cos(a)));
            }
            for (int s = 0; s < seg; s++)
                for (int i = 0; i < n - 1; i++)
                {
                    int a = s * n + i, b = (s + 1) * n + i;
                    tri.Add(a); tri.Add(b); tri.Add(a + 1);
                    tri.Add(a + 1); tri.Add(b); tri.Add(b + 1);
                }
            var m = new Mesh { name = "Lathe" };
            m.SetVertices(v); m.SetTriangles(tri, 0);
            m.RecalculateNormals(); m.RecalculateBounds();
            return m;
        }
    }
}
