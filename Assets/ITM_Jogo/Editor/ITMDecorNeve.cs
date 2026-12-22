using System.Collections.Generic;
using UnityEngine;

namespace ITMJogo.Editor
{
    // REMAKE (18/12/2026): VERSÃO NEVADA de cada mapa. Ao construir o cenário, cada peça virada para cima ganha uma
    // camada de neve por cima (telhados, muros, carros, bancos, copas das árvores...). Fica tudo junto num objeto
    // "ITM_Neve" desligado; o ITMCondicoes liga-o quando se escolhe NEVE (junto com o chão branco e os montes de
    // neve à beira da estrada, que são feitos no jogo).
    static partial class ITMDecor
    {
        struct PecaNeve { public Mesh m; public Matrix4x4 mtx; public Material mat; }
        static readonly List<PecaNeve> pecasNeve = new List<PecaNeve>();
        const float EspNeve = 0.16f;   // espessura da neve (m)

        public static void RegistarNeve(Mesh m, Matrix4x4 mtx, Material mat)
        {
            if (m == null) return;
            pecasNeve.Add(new PecaNeve { m = m, mtx = mtx, mat = mat });
        }

        static bool MaterialSemNeve(Material mat)
        {
            if (mat == null) return false;
            string n = mat.name.ToLowerInvariant();
            if (n.Contains("agua") || n.Contains("mar") || n.Contains("lagoa") || n.Contains("vidro") || n.Contains("luz") || n.Contains("neon")
                || n.Contains("lava") || n.Contains("fogo") || n.Contains("brilha") || n.Contains("holo") || n.Contains("ecra") || n.Contains("neve")) return true;
            return mat.renderQueue >= 2450;   // transparentes
        }

        static Bounds Mundo(Bounds b, Matrix4x4 m)
        {
            var r = new Bounds(m.MultiplyPoint3x4(b.center), Vector3.zero);
            for (int i = 0; i < 8; i++)
                r.Encapsulate(m.MultiplyPoint3x4(b.center + Vector3.Scale(b.extents, new Vector3((i & 1) == 0 ? -1 : 1, (i & 2) == 0 ? -1 : 1, (i & 4) == 0 ? -1 : 1))));
            return r;
        }

        // só as faces viradas para cima (inclinação até ~50 graus) e com mais de 0,06 m2, um pouco levantadas
        static readonly Dictionary<Mesh, Mesh> malhasNeve = new Dictionary<Mesh, Mesh>();
        static Mesh MalhaNeve(Mesh m, float sobe)
        {
            Mesh r; if (malhasNeve.TryGetValue(m, out r)) return r;
            var v = m.vertices; var nv = new List<Vector3>(); var uv = new List<Vector2>(); var tr = new List<int>();
            for (int s = 0; s < m.subMeshCount; s++)
            {
                var t = m.GetTriangles(s);
                for (int i = 0; i + 2 < t.Length; i += 3)
                {
                    Vector3 a = v[t[i]], b = v[t[i + 1]], c = v[t[i + 2]], x = Vector3.Cross(b - a, c - a); float dobro = x.magnitude;
                    if (dobro < 0.12f || x.y / dobro < 0.64f) continue;
                    foreach (var q in new[] { a, b, c }) { tr.Add(nv.Count); nv.Add(q + Vector3.up * sobe); uv.Add(new Vector2(q.x * 0.25f, q.z * 0.25f)); }
                }
            }
            if (nv.Count > 0) { r = new Mesh { name = "Neve_" + m.name }; if (nv.Count > 65000) r.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32; r.SetVertices(nv); r.SetUVs(0, uv); r.SetTriangles(tr, 0); r.RecalculateNormals(); r.RecalculateBounds(); }
            malhasNeve[m] = r; return r;
        }

        static void CamadaNeve(Transform raiz, string nomeMapa, string tema)
        {
            // peças soltas (não juntas): palmeiras, candeeiros, estátuas, adereços Kenney...
            foreach (var r in raiz.GetComponentsInChildren<MeshRenderer>(true))
            {
                if (r.transform.parent != null && (r.transform.parent.name == "Casas (juntas)" || r.transform.parent.name == "Cenario (junto)")) continue;
                if (r.name == "Mar") continue;
                var mf = r.GetComponent<MeshFilter>();
                if (mf == null || mf.sharedMesh == null) continue;
                RegistarNeve(mf.sharedMesh, r.transform.localToWorldMatrix, r.sharedMaterial);
            }
            string t = (tema ?? "").ToLowerInvariant();
            if (t == "pizzaria") { pecasNeve.Clear(); return; }   // é tudo dentro de casa

            // caixas no mundo de cada peça (para não pôr neve no que está debaixo de um teto: túneis, salas, pontes)
            var caixas = new List<Bounds>(pecasNeve.Count);
            var grelha = new Dictionary<Vector2Int, List<int>>();
            for (int i = 0; i < pecasNeve.Count; i++)
            {
                var bw = Mundo(pecasNeve[i].m.bounds, pecasNeve[i].mtx);
                caixas.Add(bw);
                if (bw.size.x < 1.5f || bw.size.z < 1.5f || bw.size.x > 400f || bw.size.z > 400f) continue;
                for (int gx = Mathf.FloorToInt(bw.min.x / 8f); gx <= Mathf.FloorToInt(bw.max.x / 8f); gx++)
                    for (int gz = Mathf.FloorToInt(bw.min.z / 8f); gz <= Mathf.FloorToInt(bw.max.z / 8f); gz++)
                    {
                        List<int> l; var k = new Vector2Int(gx, gz);
                        if (!grelha.TryGetValue(k, out l)) grelha[k] = l = new List<int>();
                        l.Add(i);
                    }
            }
            var branco = Mat("NeveTopo", new Color(0.95f, 0.97f, 1f), "neve", 0.35f, new Color(0.05f, 0.06f, 0.08f), new Vector2(0.5f, 0.5f));
            var j = new Juntador { semNeve = true };
            int n = 0; var feitas = new HashSet<string>();
            for (int idx = 0; idx < pecasNeve.Count; idx++)
            {
                var p = pecasNeve[idx];
                if (MaterialSemNeve(p.mat)) continue;
                Vector3 cima = p.mtx.GetColumn(1);
                float escY = cima.magnitude;
                if (escY < 1e-4f || cima.y / escY < 0.85f) continue;   // só peças direitas (rodadas só em Y)
                Vector3 escX = p.mtx.GetColumn(0), escZ = p.mtx.GetColumn(2);
                Bounds b = p.m.bounds;
                float largX = b.size.x * escX.magnitude, largZ = b.size.z * escZ.magnitude, alt = b.size.y * escY;
                if (largX < 0.25f || largZ < 0.25f || largX > 70f || largZ > 70f) continue;
                Vector4 pos = p.mtx.GetColumn(3);
                if (pos.y + b.max.y * escY < -2f) continue;
                {
                    var bw = caixas[idx]; bool tapado = false; List<int> l;
                    if (grelha.TryGetValue(new Vector2Int(Mathf.FloorToInt(bw.center.x / 8f), Mathf.FloorToInt(bw.center.z / 8f)), out l))
                        foreach (int q in l)
                        {
                            if (q == idx) continue;
                            var o = caixas[q];
                            if (o.min.y > bw.max.y + 0.3f && bw.center.x > o.min.x && bw.center.x < o.max.x && bw.center.z > o.min.z && bw.center.z < o.max.z) { tapado = true; break; }
                        }
                    if (tapado) continue;
                }
                string nm = p.m.name;
                if (nm.Contains("Cone") || nm.Contains("Pir") || nm.Contains("ITMNovo_kr_pk_") || nm.StartsWith("ITM_Pico") || nm.StartsWith("ITM_Gelo")
                    || nm.Contains("ITMNovo_kr_ev_") || nm.Contains("ITMNovo_kr_nv_") || nm.StartsWith("ITM_Rocha") || nm.StartsWith("ITM_Cristal") || nm.StartsWith("ITM_Fogo")) continue;   // 22/12: idem, chapas brancas a voar por cima das rochas

                if (nm.Contains("ITMNovo_"))
                {
                    // 22/12: nas peças do KIT a neve segue a forma (telhados, varandas, muros) em vez de uma chapa a voar por cima
                    if (!feitas.Add(p.m.GetInstanceID() + "|" + pos.x.ToString("0.00") + "|" + pos.y.ToString("0.00") + "|" + pos.z.ToString("0.00"))) continue;
                    var mn = MalhaNeve(p.m, EspNeve * 0.7f / escY); if (mn != null) { j.Add(mn, p.mtx, branco); n++; }
                    continue;
                }
                Mesh forma; Vector3 c, e;
                float tLocal = EspNeve / escY;
                if (nm.Contains("Esfera") || nm.Contains("Sphere"))
                {
                    // copas e arbustos: "chapéu" de neve que tapa o terço de cima
                    forma = malhaEsfera; c = new Vector3(b.center.x, b.center.y + b.size.y * 0.2f, b.center.z);
                    e = new Vector3(b.size.x * 1.05f, b.size.y * 0.66f, b.size.z * 1.05f);
                }
                else if (nm.Contains("Cylinder") || nm.Contains("Cilindro"))
                {
                    forma = malhaCilindro; c = new Vector3(b.center.x, b.max.y + tLocal * 0.5f, b.center.z);
                    e = new Vector3(b.size.x * 1.04f, tLocal * 0.5f, b.size.z * 1.04f);   // o cilindro do Unity tem 2 de altura
                }
                else
                {
                    if (alt < 0.04f) continue;   // decalques e marcas no chão
                    bool caixa = nm.Contains("Cube") || nm.Contains("Caixa") || nm.StartsWith("Casa") || nm.Contains("_Casas");
                    float encolhe = caixa ? 1.04f : 0.86f;   // em modelos (carros, adereços) a neve fica só no "tejadilho"
                    forma = malhaCubo; c = new Vector3(b.center.x, b.max.y + tLocal * 0.5f - (caixa ? 0f : tLocal * 0.6f), b.center.z);
                    e = new Vector3(b.size.x * encolhe, tLocal, b.size.z * encolhe);
                }
                if (forma == null) continue;
                j.Add(forma, p.mtx * Matrix4x4.TRS(c, Quaternion.identity, e), branco);
                n++;
            }
            pecasNeve.Clear();
            var rn = new GameObject("ITM_Neve").transform; rn.SetParent(raiz, false);
            j.Criar(rn, nomeMapa + "_Neve");
            foreach (var r in rn.GetComponentsInChildren<MeshRenderer>(true)) r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            rn.gameObject.SetActive(false);
            Debug.Log("ITM: " + nomeMapa + " - versão com neve: " + n + " peças com neve por cima");
        }
    }
}
