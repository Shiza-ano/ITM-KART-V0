using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace ITMPersonagens.EditorTools
{
    // Menu ITM > Personagens
    public static class ITMMenu
    {
        const string Pasta = "Assets/ITM_Personagens";
        const string PastaPrefabs = Pasta + "/Prefabs";
        const string PastaGerado = Pasta + "/Gerado";
        const string CenaGaleria = Pasta + "/ITM_Galeria.unity";

        static string CaminhoPrefab(int i) { return PastaPrefabs + "/" + (i + 1).ToString("00") + "_" + ITMElenco.Ficheiros[i] + ".prefab"; }

        // ------------------------------------------------------------ 1. prefabs
        [MenuItem("ITM/Personagens/1. Criar prefabs das personagens", false, 1)]
        public static void CriarPrefabs()
        {
            CriarPrefabsSemAviso();
            EditorUtility.DisplayDialog("ITM", "Criei " + ITMElenco.Total + " prefabs em " + PastaPrefabs + ".\n\nPróximo passo: ITM > Personagens > 2. Abrir galeria.", "OK");
        }

        static void CriarPrefabsSemAviso()
        {
            if (!AssetDatabase.IsValidFolder(PastaPrefabs)) AssetDatabase.CreateFolder(Pasta, "Prefabs");
            if (AssetDatabase.IsValidFolder(PastaGerado)) AssetDatabase.DeleteAsset(PastaGerado);
            AssetDatabase.CreateFolder(Pasta, "Gerado");
            ITMKit.LimparCache();
            try
            {
                for (int i = 0; i < ITMElenco.Total; i++)
                {
                    EditorUtility.DisplayProgressBar("ITM", "A criar " + ITMElenco.Nomes[i], i / (float)ITMElenco.Total);
                    var go = ITMElenco.Criar(i);
                    GuardarAssets(go);
                    PrefabUtility.SaveAsPrefabAsset(go, CaminhoPrefab(i));
                    Object.DestroyImmediate(go);
                }
            }
            finally { EditorUtility.ClearProgressBar(); }
            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();
            Debug.Log("ITM: " + ITMElenco.Total + " prefabs criados em " + PastaPrefabs);
        }

        static void GuardarAssets(GameObject go)
        {
            foreach (var mf in go.GetComponentsInChildren<MeshFilter>(true))
            {
                var m = mf.sharedMesh;
                if (m != null && !EditorUtility.IsPersistent(m))
                    AssetDatabase.CreateAsset(m, AssetDatabase.GenerateUniqueAssetPath(PastaGerado + "/Mesh_" + m.name + ".asset"));
            }
            foreach (var r in go.GetComponentsInChildren<Renderer>(true))
                foreach (var mat in r.sharedMaterials)
                    if (mat != null && !EditorUtility.IsPersistent(mat))
                        AssetDatabase.CreateAsset(mat, AssetDatabase.GenerateUniqueAssetPath(PastaGerado + "/" + mat.name + ".mat"));
        }

        static GameObject[] CarregarPrefabs(bool criarSeFaltar)
        {
            var arr = new GameObject[ITMElenco.Total];
            bool falta = false;
            for (int i = 0; i < arr.Length; i++)
            {
                arr[i] = AssetDatabase.LoadAssetAtPath<GameObject>(CaminhoPrefab(i));
                if (arr[i] == null) falta = true;
            }
            if (falta && criarSeFaltar)
            {
                CriarPrefabsSemAviso();
                for (int i = 0; i < arr.Length; i++) arr[i] = AssetDatabase.LoadAssetAtPath<GameObject>(CaminhoPrefab(i));
            }
            return arr;
        }

        // ------------------------------------------------------------ 2. galeria
        [MenuItem("ITM/Personagens/2. Abrir galeria", false, 2)]
        public static void AbrirGaleria()
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            var prefabs = CarregarPrefabs(true);
            var cena = EditorSceneManager.NewScene(NewSceneSetup.DefaultGameObjects, NewSceneMode.Single);

            var cam = Camera.main;
            if (cam != null)
            {
                cam.transform.position = new Vector3(0f, 3.4f, 7.2f);
                cam.transform.LookAt(new Vector3(0f, 0.6f, -2.2f));
                cam.fieldOfView = 50f;
                cam.clearFlags = CameraClearFlags.SolidColor;
                cam.backgroundColor = new Color(0.36f, 0.25f, 0.71f);
            }
            var sol = Object.FindFirstObjectByType<Light>();
            if (sol != null) { sol.transform.rotation = Quaternion.Euler(40f, 200f, 0f); sol.intensity = 1.3f; sol.shadows = LightShadows.Soft; }

            var chao = GameObject.CreatePrimitive(PrimitiveType.Plane);
            chao.name = "Chão";
            chao.transform.position = new Vector3(0f, 0f, -2.2f);
            chao.transform.localScale = new Vector3(2.2f, 1f, 1.4f);
            chao.GetComponent<Renderer>().sharedMaterial = MaterialChao();

            Font fonte = null;
            try { fonte = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf"); } catch { }
            const int porLinha = 5;
            for (int i = 0; i < prefabs.Length; i++)
            {
                int col = i % porLinha, lin = i / porLinha;
                var pos = new Vector3((col - (porLinha - 1) / 2f) * 1.9f, 0f, -lin * 2.4f);
                GameObject go = prefabs[i] != null ? (GameObject)PrefabUtility.InstantiatePrefab(prefabs[i]) : ITMElenco.Criar(i);
                go.transform.position = pos;
                go.AddComponent<ITMGira>();
                if (fonte != null)
                {
                    var t = new GameObject("Nome: " + ITMElenco.Nomes[i]);
                    t.transform.position = pos + new Vector3(0f, 0.08f, 0.75f);
                    t.transform.rotation = Quaternion.Euler(50f, 180f, 0f);
                    var tm = t.AddComponent<TextMesh>();
                    tm.text = (i + 1) + ". " + ITMElenco.Nomes[i].ToUpper();
                    tm.font = fonte; tm.fontSize = 64; tm.characterSize = 0.035f; tm.fontStyle = FontStyle.Bold;
                    tm.anchor = TextAnchor.MiddleCenter; tm.alignment = TextAlignment.Center; tm.color = Color.white;
                    t.GetComponent<MeshRenderer>().sharedMaterial = fonte.material;
                }
            }
            EditorSceneManager.SaveScene(cena, CenaGaleria);
            Debug.Log("ITM: galeria criada em " + CenaGaleria + ". Carrega em Play para as ver a rodar.");
        }

        static Material MaterialChao()
        {
            string p = Pasta + "/Chao_Galeria.mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(p);
            if (m != null) return m;
            bool urp = GraphicsSettings.currentRenderPipeline != null;
            m = new Material(Shader.Find(urp ? "Universal Render Pipeline/Lit" : "Standard"));
            var c = new Color(0.29f, 0.2f, 0.58f);
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", c);
            if (m.HasProperty("_Color")) m.SetColor("_Color", c);
            if (!AssetDatabase.IsValidFolder(PastaGerado)) AssetDatabase.CreateFolder(Pasta, "Gerado");
            AssetDatabase.CreateAsset(m, p);
            return m;
        }

        // ------------------------------------------------------------ 3. pilotos nos karts
        [MenuItem("ITM/Personagens/3. Pôr os pilotos nos karts desta cena", false, 3)]
        public static void PorPilotos()
        {
            var cena = EditorSceneManager.GetActiveScene();
            var p = Object.FindFirstObjectByType<ITMPilotos>();
            if (p == null) p = new GameObject("ITM_Pilotos").AddComponent<ITMPilotos>();
            p.prefabs = CarregarPrefabs(true);
            EditorUtility.SetDirty(p);
            EditorSceneManager.MarkSceneDirty(cena);
            EditorSceneManager.SaveScene(cena);
            Selection.activeGameObject = p.gameObject;
            bool temKarts = false;
            foreach (var mb in Object.FindObjectsByType<MonoBehaviour>(FindObjectsSortMode.None))
                if (mb != null && mb.GetType().Name == "ArcadeKart") { temKarts = true; break; }
            EditorUtility.DisplayDialog("ITM",
                temKarts ? "Pronto! Carrega em Play.\n\nDurante o jogo: C = piloto seguinte, V = piloto anterior.\nNo Inspector do objeto ITM_Pilotos podes escolher o piloto inicial e ligar/desligar os bots."
                         : "Adicionei o ITM_Pilotos, mas esta cena não tem karts.\n\nAbre a cena Assets/Karting/Scenes/MainScene e usa este menu outra vez.",
                "OK");
        }

        [MenuItem("ITM/Personagens/Tirar os pilotos desta cena", false, 20)]
        public static void TirarPilotos()
        {
            var p = Object.FindFirstObjectByType<ITMPilotos>();
            if (p == null) { EditorUtility.DisplayDialog("ITM", "Esta cena não tem o ITM_Pilotos.", "OK"); return; }
            Object.DestroyImmediate(p.gameObject);
            var cena = EditorSceneManager.GetActiveScene();
            EditorSceneManager.MarkSceneDirty(cena);
            EditorSceneManager.SaveScene(cena);
        }
    }
}
