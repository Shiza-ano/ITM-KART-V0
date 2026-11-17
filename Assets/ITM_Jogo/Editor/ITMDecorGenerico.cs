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
                brilha ? (Color?)(cor * 2.2f) : null, null, false, metal ? 0.7f : 0f);
        }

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
            float yP;
            if (ITMConstrutorMapa.InvadePista(new Vector3(centro.x, p.y, centro.z), o.yaw, tam.x, tam.z, p.y + b.min.y * e, p.y + b.max.y * e, out yP)) { ignorados++; return; }
            var mtx = TRS(p, r, Vector3.one * e);
            for (int i = 0; i < d.malha.subMeshCount && i < d.materiais.Length; i++)
            {
                string mn = d.materiais[i];
                Material mat;
                if (mn.StartsWith("t_")) mat = Mat("KR_" + mn, Color.white, "Assets/ITM_Jogo/Resources/ITM_Teste/kr_" + mn + ".png", 0.15f);
                else
                {
                    int c = 0xcccccc;
                    if (mn.StartsWith("c_") && mn.Length >= 8) int.TryParse(mn.Substring(2, 6), System.Globalization.NumberStyles.HexNumber, null, out c);
                    mat = MatGenerico(c, null);
                }
                j.Add(d.malha, mtx, mat, i);
            }
            if ((o.cor & Colide) != 0)
                Bloqueio(raiz, "Colisor_kr_" + nome, centro, r, new Vector3(Mathf.Max(0.3f, tam.x), tam.y, Mathf.Max(0.3f, tam.z)));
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

            var mat = MatGenerico(o.cor, tex);
            Mesh m; Matrix4x4 mtx;
            switch (tipo)
            {
                case "g_caixa":
                    if (tex != null) { m = CaixaUV(s, 4f, 4f, true); mtx = TRS(p, r, Vector3.one); }
                    else { m = malhaCubo; mtx = TRS(p + Vector3.up * s.y * 0.5f, r, s); }
                    break;
                case "g_cilh": m = malhaCilindro; mtx = TRS(p + Vector3.up * s.y * 0.5f, r * Quaternion.Euler(90, 0, 0), new Vector3(s.x, s.z * 0.5f, s.y)); break;
                case "g_cil": m = malhaCilindro; mtx = TRS(p + Vector3.up * s.y * 0.5f, r, new Vector3(s.x, s.y * 0.5f, s.z)); break;
                case "g_esf": m = malhaEsfera; mtx = TRS(p + Vector3.up * s.y * 0.5f, r, s); break;
                // altura negativa = virado para baixo (rodar 180 graus em vez de escala negativa, que estraga as faces ao juntar malhas)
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
