// ITM Kart REMAKE · recursos do Poly Haven (CC0)
// Os materiais (Assets/Materials/Remake/M_*.mat) e as definições das texturas já vêm prontos nos ficheiros .meta.
// Este script faz o que precisa do Unity aberto:
//   1. cria os céus (Skybox/Panoramic) a partir dos .exr em Assets/Textures/Ceus;
//   2. cria um prefab por modelo FBX em Assets/Prefabs/Cenario (LODs, colisões nas pedras e troncos, estático);
//   3. menu "ITM > Remake > Cena de teste dos recursos" para ver tudo junto, com o céu como luz ambiente.
// Corre sozinho uma vez quando o projeto abre (se faltarem os prefabs ou os céus) e pode voltar a correr pelo menu.
using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace ITMRemake
{
    [InitializeOnLoad]
    public static class ITMRemakeRecursos
    {
        const string PastaModelos = "Assets/Models";
        const string PastaPrefabs = "Assets/Prefabs/Cenario";
        const string PastaCeus = "Assets/Textures/Ceus";
        const string PastaMatCeus = "Assets/Materials/Ceus";
        public const string CeuPrincipal = "kloofendal_48d_partly_cloudy";   // céu de dia, com nuvens

        // modelos que levam colisão (os karts batem neles); arbustos e suculentas não
        static readonly string[] ComColisao = { "boulder_01", "dead_tree_trunk_02", "dead_quiver_trunk", "barrel_03" };

        static ITMRemakeRecursos()
        {
            EditorApplication.delayCall += () =>
            {
                if (EditorApplication.isPlayingOrWillChangePlaymode) return;
                if (!Directory.Exists(PastaModelos)) return;
                if (FaltaAlgo()) Preparar(false);
            };
        }

        static bool FaltaAlgo()
        {
            if (!File.Exists(PastaMatCeus + "/Ceu_" + CeuPrincipal + ".mat")) return true;
            foreach (var g in AssetDatabase.FindAssets("t:Model", new[] { PastaModelos }))
            {
                string p = AssetDatabase.GUIDToAssetPath(g);
                if (!File.Exists(PastaPrefabs + "/" + Path.GetFileNameWithoutExtension(p) + ".prefab")) return true;
            }
            return false;
        }

        [MenuItem("ITM/Remake/Preparar recursos (céus e prefabs)")]
        public static void PrepararMenu() { Preparar(true); }

        public static void Preparar(bool avisar)
        {
            Pasta(PastaPrefabs); Pasta(PastaMatCeus);
            int ceus = CriarCeus();
            int prefabs = CriarPrefabs();
            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();
            string msg = "ITM Remake: " + ceus + " céus e " + prefabs + " prefabs prontos.";
            Debug.Log(msg);
            if (avisar) EditorUtility.DisplayDialog("ITM Remake", msg, "OK");
        }

        static void Pasta(string p)
        {
            if (AssetDatabase.IsValidFolder(p)) return;
            string pai = Path.GetDirectoryName(p).Replace('\\', '/');
            Pasta(pai);
            AssetDatabase.CreateFolder(pai, Path.GetFileName(p));
        }

        // ---------------------------------------------------------------- céus
        static int CriarCeus()
        {
            var sh = Shader.Find("Skybox/Panoramic");
            if (sh == null) { Debug.LogError("ITM Remake: não encontrei o shader Skybox/Panoramic"); return 0; }
            int n = 0;
            foreach (var f in Directory.GetFiles(PastaCeus, "*.exr"))
            {
                string p = f.Replace('\\', '/');
                var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(p);
                if (tex == null) continue;
                string nome = Path.GetFileNameWithoutExtension(p).Replace("_2k", "");
                string mp = PastaMatCeus + "/Ceu_" + nome + ".mat";
                var m = AssetDatabase.LoadAssetAtPath<Material>(mp);
                if (m == null) { m = new Material(sh); AssetDatabase.CreateAsset(m, mp); }
                m.shader = sh;
                m.SetTexture("_MainTex", tex);
                m.SetFloat("_Mapping", 1f);      // latitude-longitude
                m.SetFloat("_ImageType", 0f);    // 360 graus
                m.SetFloat("_Exposure", nome.StartsWith("noga") ? 1.1f : 1f);
                m.SetFloat("_Rotation", 0f);
                EditorUtility.SetDirty(m);
                n++;
            }
            return n;
        }

        public static Material Ceu(string nome)
        {
            if (nome == "kloofendal") nome = CeuPrincipal;   // 21/12: os mapas pediam "kloofendal" e o ficheiro tem o nome completo — o céu nunca era posto
            return AssetDatabase.LoadAssetAtPath<Material>(PastaMatCeus + "/Ceu_" + nome + ".mat");
        }

        // põe o céu na cena aberta e usa-o como luz ambiente e reflexos
        [MenuItem("ITM/Remake/Usar o céu de dia na cena aberta")]
        public static void AplicarCeuDia() { AplicarCeu(CeuPrincipal); }

        [MenuItem("ITM/Remake/Usar o céu noga na cena aberta")]
        public static void AplicarCeuNoga() { AplicarCeu("noga"); }

        public static void AplicarCeu(string nome)
        {
            var m = Ceu(nome);
            if (m == null) { Preparar(false); m = Ceu(nome); }
            if (m == null) { Debug.LogError("ITM Remake: falta o céu " + nome); return; }
            RenderSettings.skybox = m;
            RenderSettings.ambientMode = AmbientMode.Skybox;
            RenderSettings.ambientIntensity = 1f;
            RenderSettings.defaultReflectionMode = DefaultReflectionMode.Skybox;
            RenderSettings.reflectionIntensity = 1f;
            DynamicGI.UpdateEnvironment();
            EditorSceneManager.MarkSceneDirty(EditorSceneManager.GetActiveScene());
        }

        // ---------------------------------------------------------------- prefabs
        static int CriarPrefabs()
        {
            int n = 0;
            foreach (var g in AssetDatabase.FindAssets("t:Model", new[] { PastaModelos }))
            {
                string p = AssetDatabase.GUIDToAssetPath(g);
                var modelo = AssetDatabase.LoadAssetAtPath<GameObject>(p);
                if (modelo == null) continue;
                string nome = Path.GetFileNameWithoutExtension(p);
                string pasta = Path.GetFileName(Path.GetDirectoryName(p));
                var go = (GameObject)PrefabUtility.InstantiatePrefab(modelo);
                go.name = nome;
                AjustarLODs(go);
                bool colide = System.Array.IndexOf(ComColisao, pasta) >= 0;
                if (colide) Colisao(go);
                foreach (var r in go.GetComponentsInChildren<MeshRenderer>(true))
                {
                    r.shadowCastingMode = r.name.EndsWith("_LOD3") ? ShadowCastingMode.Off : ShadowCastingMode.On;
                    GameObjectUtility.SetStaticEditorFlags(r.gameObject, StaticEditorFlags.BatchingStatic | StaticEditorFlags.OccluderStatic | StaticEditorFlags.OccludeeStatic | StaticEditorFlags.ReflectionProbeStatic);
                }
                PrefabUtility.SaveAsPrefabAsset(go, PastaPrefabs + "/" + nome + ".prefab");
                Object.DestroyImmediate(go);
                n++;
            }
            return n;
        }

        // o Unity cria o LODGroup sozinho (nomes _LOD0, _LOD1...); aqui só se afinam as distâncias
        static void AjustarLODs(GameObject go)
        {
            var lg = go.GetComponent<LODGroup>();
            if (lg == null) return;
            var lods = lg.GetLODs();
            float[] corte = { 0.45f, 0.2f, 0.08f, 0.02f };
            for (int i = 0; i < lods.Length; i++) lods[i].screenRelativeTransitionHeight = corte[Mathf.Min(i, corte.Length - 1)] * (lods.Length == 1 ? 0.05f : 1f);
            lg.SetLODs(lods);
            lg.RecalculateBounds();
        }

        // colisão com a malha mais leve (último LOD), para não pesar na física
        static void Colisao(GameObject go)
        {
            MeshFilter leve = null; int tris = int.MaxValue;
            foreach (var mf in go.GetComponentsInChildren<MeshFilter>(true))
            {
                if (mf.sharedMesh == null) continue;
                int t = mf.sharedMesh.triangles.Length / 3;
                if (t < tris) { tris = t; leve = mf; }
            }
            if (leve == null) return;
            var mc = go.AddComponent<MeshCollider>();
            mc.sharedMesh = leve.sharedMesh;
            mc.convex = false;
        }

        // ---------------------------------------------------------------- cena de teste
        [MenuItem("ITM/Remake/Cena de teste dos recursos")]
        public static void CenaTeste()
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            Preparar(false);
            var cena = EditorSceneManager.NewScene(NewSceneSetup.DefaultGameObjects, NewSceneMode.Single);
            AplicarCeu(CeuPrincipal);
            var sol = Object.FindFirstObjectByType<Light>();
            if (sol != null)
            {
                sol.transform.rotation = Quaternion.Euler(42f, -35f, 0f);
                sol.intensity = 1.6f; sol.color = new Color(1f, 0.95f, 0.86f);
                sol.shadows = LightShadows.Soft;
            }
            // 8 chãos de 12 x 12 m com UV em metros (é assim que as pistas do remake vão ser geradas)
            var chaos = new List<string>();
            foreach (var g in AssetDatabase.FindAssets("M_ t:Material", new[] { "Assets/Materials/Remake" }))
            {
                var m = AssetDatabase.LoadAssetAtPath<Material>(AssetDatabase.GUIDToAssetPath(g));
                if (m != null && m.GetTextureScale("_BaseMap").x < 0.99f) chaos.Add(AssetDatabase.GUIDToAssetPath(g));
            }
            chaos.Sort();
            for (int i = 0; i < chaos.Count; i++)
            {
                var m = AssetDatabase.LoadAssetAtPath<Material>(chaos[i]);
                var q = new GameObject(m.name);
                q.AddComponent<MeshFilter>().sharedMesh = ChaoMetros(12f, 12f);
                q.AddComponent<MeshRenderer>().sharedMaterial = m;
                q.AddComponent<MeshCollider>();
                q.transform.position = new Vector3((i % 4) * 12.5f, 0f, (i / 4) * 12.5f);
            }
            // os prefabs em fila, por cima dos chãos
            int k = 0;
            foreach (var g in AssetDatabase.FindAssets("t:Prefab", new[] { PastaPrefabs }))
            {
                var pf = AssetDatabase.LoadAssetAtPath<GameObject>(AssetDatabase.GUIDToAssetPath(g));
                var o = (GameObject)PrefabUtility.InstantiatePrefab(pf);
                o.transform.position = new Vector3(2f + (k % 8) * 5.5f, 0f, 3f + (k / 8) * 8f);
                if (pf.name.StartsWith("rock_09")) o.transform.localScale = Vector3.one * 6f;   // a rock_09 é um seixo de 14 cm
                k++;
            }
            var cam = Camera.main;
            if (cam != null) { cam.transform.position = new Vector3(24f, 9f, -14f); cam.transform.rotation = Quaternion.Euler(24f, -8f, 0f); }
            Pasta("Assets/ITM_Remake/Cenas");
            EditorSceneManager.SaveScene(cena, "Assets/ITM_Remake/Cenas/Teste_Recursos.unity");
        }

        // quad com UV = posição em metros (tiling dos materiais = 1 / tamanho real da textura)
        public static Mesh ChaoMetros(float x, float z)
        {
            var m = new Mesh { name = "Chao_" + x + "x" + z };
            m.vertices = new[] { new Vector3(0, 0, 0), new Vector3(0, 0, z), new Vector3(x, 0, z), new Vector3(x, 0, 0) };
            m.uv = new[] { new Vector2(0, 0), new Vector2(0, z), new Vector2(x, z), new Vector2(x, 0) };
            m.triangles = new[] { 0, 1, 2, 0, 2, 3 };
            m.RecalculateNormals(); m.RecalculateTangents(); m.RecalculateBounds();
            return m;
        }
    }
}
