// 21/12/2026 (noite): EXPORTAR MODELOS DOS PACOTES DA ASSET STORE para o formato do jogo (Resources/ITM_Teste/kr_*.bytes).
// Os pacotes (palmeiras, coníferas, plantas do Terrain Sample...) trazem as malhas como .asset do Unity — só se leem cá dentro.
// Menu: ITM > Remake > Exportar modelos dos pacotes. Para cada prefab das pastas abaixo junta o LOD0 numa malha com uma
// submalha por textura ("t_<tex>", ou "ta_<tex>" se a textura tiver transparência — folhas), grava kr_pk_<nome>.bytes e as
// texturas kr_t_*.png / kr_ta_*.png (máx. 512 px). Depois os mapas usam "g_kr:pk_<nome>". Os pacotes podem ser apagados a seguir.
using System.Collections.Generic;
using System.IO;
using System.Text;
using System.Text.RegularExpressions;
using UnityEditor;
using UnityEngine;

namespace ITMRemake
{
    public static class ITMExportarPacotes
    {
        static readonly string[] Pastas =
        {
            "Assets/Coconut Palm Tree Pack/Prefabs",
            "Assets/Forst/Conifers [BOTD]/Prefabs",
            "Assets/NatureStarterKit2/Nature",
            "Assets/TerrainSampleAssets/Prefabs",
        };
        const string Saida = "Assets/ITM_Jogo/Resources/ITM_Teste/";

        [MenuItem("ITM/Remake/Exportar modelos dos pacotes (.bytes)")]
        public static void Exportar()
        {
            var feitos = new List<string>();
            foreach (var pasta in Pastas)
            {
                if (!AssetDatabase.IsValidFolder(pasta)) continue;
                foreach (var g in AssetDatabase.FindAssets("t:Prefab", new[] { pasta }))
                {
                    string p = AssetDatabase.GUIDToAssetPath(g);
                    if (p.Contains("/AFS/") || p.Contains("TreeCreatorEditable") || p.Contains("Demo")) continue;
                    var go = AssetDatabase.LoadAssetAtPath<GameObject>(p);
                    if (go == null) continue;
                    string nome = "pk_" + Limpo(Path.GetFileNameWithoutExtension(p));
                    try { if (Um(go, nome)) feitos.Add(nome); }
                    catch (System.Exception e) { Debug.LogWarning("ITM exportar: " + p + ": " + e.Message); }
                }
            }
            AssetDatabase.Refresh();
            File.WriteAllText(Saida + "pk_lista.txt", string.Join("\n", feitos));
            AssetDatabase.Refresh();
            EditorUtility.DisplayDialog("ITM Remake", "Exportados " + feitos.Count + " modelos:\n" + string.Join(", ", feitos), "OK");
        }

        static string Limpo(string s) { return Regex.Replace(s.ToLowerInvariant(), "[^a-z0-9]+", "_").Trim('_'); }

        static bool Um(GameObject go, string nome)
        {
            // só o LOD0 (se houver LODGroup)
            var usar = new HashSet<Renderer>();
            var lg = go.GetComponentInChildren<LODGroup>();
            if (lg != null && lg.GetLODs().Length > 0) foreach (var r in lg.GetLODs()[0].renderers) { if (r != null) usar.Add(r); }
            else foreach (var r in go.GetComponentsInChildren<MeshRenderer>()) usar.Add(r);
            var vs = new List<Vector3>(); var ns = new List<Vector3>(); var uvs = new List<Vector2>();
            var subs = new Dictionary<string, List<int>>();
            var raizInv = go.transform.worldToLocalMatrix;
            foreach (var r in usar)
            {
                var mf = r.GetComponent<MeshFilter>(); if (mf == null || mf.sharedMesh == null) continue;
                var m = mf.sharedMesh; var mtx = raizInv * r.transform.localToWorldMatrix;
                var v = m.vertices; var n = m.normals; var uv = m.uv;
                int b = vs.Count;
                for (int i = 0; i < v.Length; i++)
                {
                    vs.Add(mtx.MultiplyPoint3x4(v[i]));
                    ns.Add(n != null && n.Length == v.Length ? mtx.MultiplyVector(n[i]).normalized : Vector3.up);
                    uvs.Add(uv != null && uv.Length == v.Length ? uv[i] : Vector2.zero);
                }
                var mats = r.sharedMaterials;
                for (int s = 0; s < m.subMeshCount; s++)
                {
                    var mat = s < mats.Length ? mats[s] : null;
                    string sn = NomeSub(mat);
                    List<int> l; if (!subs.TryGetValue(sn, out l)) subs[sn] = l = new List<int>();
                    foreach (var k in m.GetTriangles(s)) l.Add(b + k);
                }
            }
            if (vs.Count == 0) return false;
            // base em y = 0, centrado em x/z
            var bb = new Bounds(vs[0], Vector3.zero); foreach (var p in vs) bb.Encapsulate(p);
            var off = new Vector3(bb.center.x, bb.min.y, bb.center.z);
            using (var w = new BinaryWriter(File.Create(Saida + "kr_" + nome + ".bytes")))
            {
                w.Write(Encoding.ASCII.GetBytes("ITM1")); w.Write(vs.Count); w.Write(subs.Count);
                for (int i = 0; i < vs.Count; i++)
                {
                    var p = vs[i] - off; w.Write(p.x); w.Write(p.y); w.Write(p.z);
                    w.Write(ns[i].x); w.Write(ns[i].y); w.Write(ns[i].z);
                    w.Write(uvs[i].x); w.Write(uvs[i].y);
                    w.Write((byte)255); w.Write((byte)255); w.Write((byte)255); w.Write((byte)255);
                }
                foreach (var kv in subs)
                {
                    var bn = Encoding.UTF8.GetBytes(kv.Key); w.Write(bn.Length); w.Write(bn);
                    w.Write(kv.Value.Count); foreach (var k in kv.Value) w.Write(k);
                }
            }
            Debug.Log("ITM exportar: kr_" + nome + " — " + vs.Count + " vértices, altura " + bb.size.y.ToString("0.0") + " m, submalhas: " + string.Join(", ", subs.Keys));
            return true;
        }

        static string NomeSub(Material mat)
        {
            if (mat == null) return "c_cccccc";
            Texture t = null;
            foreach (var prop in new[] { "_BaseMap", "_MainTex", "_BaseColorMap", "_Albedo", "_DiffuseMap" })
                if (mat.HasProperty(prop) && mat.GetTexture(prop) != null) { t = mat.GetTexture(prop); break; }
            if (t == null)
            {
                var c = mat.HasProperty("_BaseColor") ? mat.GetColor("_BaseColor") : (mat.HasProperty("_Color") ? mat.GetColor("_Color") : Color.gray);
                return "c_" + ColorUtility.ToHtmlStringRGB(c).ToLowerInvariant();
            }
            string sh = mat.shader != null ? mat.shader.name.ToLowerInvariant() : "";
            bool alfa = sh.Contains("leaf") || sh.Contains("leaves") || sh.Contains("cutout") || sh.Contains("foliage") || sh.Contains("grass") || sh.Contains("detail")
                        || mat.IsKeywordEnabled("_ALPHATEST_ON") || (mat.HasProperty("_AlphaClip") && mat.GetFloat("_AlphaClip") > 0.5f) || mat.renderQueue >= 2450;
            string tn = (alfa ? "ta_" : "t_") + Limpo(t.name);
            string dst = Saida + "kr_" + tn + ".png";
            if (!File.Exists(dst)) GravarPng(t, dst, alfa);
            return tn;
        }

        static void GravarPng(Texture t, string dst, bool alfa)
        {
            int w = Mathf.Min(512, t.width), h = Mathf.Min(512, t.height);
            var rt = RenderTexture.GetTemporary(w, h, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
            Graphics.Blit(t, rt);
            var ant = RenderTexture.active; RenderTexture.active = rt;
            var tx = new Texture2D(w, h, TextureFormat.RGBA32, false);
            tx.ReadPixels(new Rect(0, 0, w, h), 0, 0); tx.Apply();
            RenderTexture.active = ant; RenderTexture.ReleaseTemporary(rt);
            if (!alfa) { var px = tx.GetPixels32(); for (int i = 0; i < px.Length; i++) px[i].a = 255; tx.SetPixels32(px); tx.Apply(); }
            File.WriteAllBytes(dst, tx.EncodeToPNG());
            Object.DestroyImmediate(tx);
        }
    }
}
