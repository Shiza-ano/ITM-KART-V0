using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace ITMJogo
{
    // V2 (Unity 6.3): limpeza depois de abrir o projeto da V1.
    // O ML-Agents saiu (não funciona no Unity 6): os karts-bot tinham componentes dele (Behavior Parameters,
    // Decision Requester) que agora aparecem como "Missing Script" e enchem a consola de avisos. Este menu tira
    // esses componentes vazios de TODOS os prefabs e das cenas das Build Settings. Não mexe em mais nada.
    public static class ITMV2Migracao
    {
        [MenuItem("ITM/V2/1. Limpar scripts em falta (restos do ML-Agents)", false, 1)]
        static void LimparEmFalta()
        {
            if (!EditorUtility.DisplayDialog("ITM Kart · V2",
                "Vou tirar os componentes 'Missing Script' de todos os prefabs e cenas do jogo (restos do ML-Agents).\n\nGuarda a cena aberta antes. Continuar?",
                "Limpar", "Cancelar")) return;
            int prefabs = 0, cenas = 0, total = 0;
            var guids = AssetDatabase.FindAssets("t:Prefab", new[] { "Assets" });
            for (int i = 0; i < guids.Length; i++)
            {
                string p = AssetDatabase.GUIDToAssetPath(guids[i]);
                EditorUtility.DisplayProgressBar("ITM Kart · V2", "Prefabs: " + p, (float)i / Mathf.Max(1, guids.Length));
                var raiz = PrefabUtility.LoadPrefabContents(p);
                if (raiz == null) continue;
                int n = Limpar(raiz);
                if (n > 0) { PrefabUtility.SaveAsPrefabAsset(raiz, p); prefabs++; total += n; }
                PrefabUtility.UnloadPrefabContents(raiz);
            }
            var lista = new List<string>();
            foreach (var c in EditorBuildSettings.scenes) if (c != null && c.enabled) lista.Add(c.path);
            for (int i = 0; i < lista.Count; i++)
            {
                EditorUtility.DisplayProgressBar("ITM Kart · V2", "Cenas: " + lista[i], (float)i / Mathf.Max(1, lista.Count));
                var cena = EditorSceneManager.OpenScene(lista[i], OpenSceneMode.Single);
                int n = 0;
                foreach (var g in cena.GetRootGameObjects()) n += Limpar(g);
                if (n > 0) { EditorSceneManager.SaveScene(cena); cenas++; total += n; }
            }
            EditorUtility.ClearProgressBar();
            AssetDatabase.SaveAssets();
            EditorUtility.DisplayDialog("ITM Kart · V2", "Feito: " + total + " componentes vazios tirados (" + prefabs + " prefabs, " + cenas + " cenas).", "OK");
        }

        // ------------------------------------------------------------ V2 GRÁFICOS DO UNITY 6
        const string Pipeline = "Assets/Rendering/Default_PipelineAsset.asset";
        const string Renderer = "Assets/Rendering/Default_PipelineAsset_ForwardRenderer.asset";

        // muda um campo enum/int de um asset pelo NOME do valor (não depende dos números internos do URP)
        static bool PorEnum(SerializedObject so, string campo, string valor, int seNaoForEnum)
        {
            var p = so.FindProperty(campo);
            if (p == null) { Debug.LogWarning("ITM V2: campo " + campo + " não existe nesta versão do URP"); return false; }
            if (p.propertyType == SerializedPropertyType.Enum && p.enumNames != null)
            {
                int i = System.Array.IndexOf(p.enumNames, valor);
                if (i < 0) { Debug.LogWarning("ITM V2: " + campo + " não tem o valor " + valor); return false; }
                p.enumValueIndex = i;
            }
            else p.intValue = seNaoForEnum;
            return true;
        }

        static void PorFloat(SerializedObject so, string campo, float v) { var p = so.FindProperty(campo); if (p != null) p.floatValue = v; }

        // SSAO (sombra suave nos cantos), Forward+ (muitas luzes) e GPU Resident Drawer (props repetidos com pouco CPU)
        [MenuItem("ITM/V2/2. Gráficos do Unity 6 (SSAO + Forward+ + GPU Resident Drawer)", false, 2)]
        static void Graficos()
        {
            var pipe = AssetDatabase.LoadAssetAtPath<ScriptableObject>(Pipeline);
            var rend = AssetDatabase.LoadAssetAtPath<ScriptableObject>(Renderer);
            if (pipe == null || rend == null) { EditorUtility.DisplayDialog("ITM Kart · V2", "Não encontrei o pipeline em Assets/Rendering.", "OK"); return; }
            var r = new List<string>();
            // Forward+ no renderer (precisa para o GPU Resident Drawer; o ITM_Toon já conhece o Forward+)
            var sr = new SerializedObject(rend);
            if (PorEnum(sr, "m_RenderingMode", "ForwardPlus", 2)) r.Add("Forward+");
            // SSAO como "renderer feature", com intensidade baixa para não sujar o estilo desenho-animado
            var tipo = System.Type.GetType("UnityEngine.Rendering.Universal.ScreenSpaceAmbientOcclusion, Unity.RenderPipelines.Universal.Runtime");
            var lista = sr.FindProperty("m_RendererFeatures");
            var mapa = sr.FindProperty("m_RendererFeatureMap");
            bool jaTem = false;
            if (lista != null)
                for (int i = 0; i < lista.arraySize; i++)
                {
                    var o = lista.GetArrayElementAtIndex(i).objectReferenceValue;
                    if (o != null && tipo != null && o.GetType() == tipo) jaTem = true;
                }
            if (tipo != null && lista != null && !jaTem)
            {
                var f = ScriptableObject.CreateInstance(tipo);
                f.name = "SSAO (ITM)";
                AssetDatabase.AddObjectToAsset(f, rend);
                var sf = new SerializedObject(f);
                PorFloat(sf, "m_Settings.Intensity", 0.6f);
                PorFloat(sf, "m_Settings.Radius", 0.35f);
                PorFloat(sf, "m_Settings.DirectLightingStrength", 0.2f);
                sf.ApplyModifiedProperties();
                int n = lista.arraySize;
                lista.InsertArrayElementAtIndex(n);
                lista.GetArrayElementAtIndex(n).objectReferenceValue = f;
                if (mapa != null)
                {
                    long id; string g;
                    mapa.InsertArrayElementAtIndex(n);
                    if (AssetDatabase.TryGetGUIDAndLocalFileIdentifier(f, out g, out id)) mapa.GetArrayElementAtIndex(n).longValue = id;
                }
                r.Add("SSAO");
            }
            else if (jaTem) r.Add("SSAO (já estava)");
            sr.ApplyModifiedProperties();
            // GPU Resident Drawer no pipeline
            var sp = new SerializedObject(pipe);
            if (PorEnum(sp, "m_GPUResidentDrawerMode", "InstancedDrawing", 1)) r.Add("GPU Resident Drawer");
            sp.ApplyModifiedProperties();
            // o GPU Resident Drawer precisa das variantes BatchRendererGroup ("Keep All")
            foreach (var o in AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/GraphicsSettings.asset"))
            {
                if (o == null) continue;
                var sg = new SerializedObject(o);
                if (sg.FindProperty("m_BrgStripping") != null && PorEnum(sg, "m_BrgStripping", "KeepAll", 2)) { sg.ApplyModifiedProperties(); r.Add("BRG: Keep All"); }
            }
            EditorUtility.SetDirty(rend); EditorUtility.SetDirty(pipe);
            AssetDatabase.SaveAssets();
            EditorUtility.DisplayDialog("ITM Kart · V2", "Ligado: " + string.Join(", ", r.ToArray()) + "\n\nSe algo ficar estranho, desfaz com o git (Assets/Rendering).", "OK");
        }

        // PC fraco (escola): desenha a 77 % da resolução e sobe com o STP do Unity 6 (pouca perda de qualidade)
        [MenuItem("ITM/V2/3. Modo PC fraco (77% + STP) — ligar ou desligar", false, 3)]
        static void PCFraco()
        {
            var pipe = AssetDatabase.LoadAssetAtPath<ScriptableObject>(Pipeline);
            if (pipe == null) return;
            var sp = new SerializedObject(pipe);
            var esc = sp.FindProperty("m_RenderScale");
            bool ligar = esc != null && esc.floatValue > 0.99f;
            if (esc != null) esc.floatValue = ligar ? 0.77f : 1f;
            PorEnum(sp, "m_UpscalingFilter", ligar ? "STP" : "Auto", ligar ? 4 : 0);
            sp.ApplyModifiedProperties(); EditorUtility.SetDirty(pipe); AssetDatabase.SaveAssets();
            EditorUtility.DisplayDialog("ITM Kart · V2", ligar ? "Modo PC fraco LIGADO: 77 % da resolução + STP." : "Modo PC fraco DESLIGADO: 100 % da resolução.", "OK");
        }

        // ------------------------------------------------------------ V2 BUILDS (perfis de PC e de browser)
        [MenuItem("ITM/V2/4. Build para PC (Windows)", false, 20)]
        static void BuildPC()
        {
            ITMJogoMenu.ConfigurarBuild(false);
            var cenas = new List<string>();
            foreach (var c in EditorBuildSettings.scenes) if (c.enabled) cenas.Add(c.path);
            if (cenas.Count == 0) { EditorUtility.DisplayDialog("ITM Kart", "Não há cenas nas Build Settings.", "OK"); return; }
            EditorUserBuildSettings.overrideMaxTextureSize = 0;
            if (EditorUserBuildSettings.activeBuildTarget != BuildTarget.StandaloneWindows64)
                EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTargetGroup.Standalone, BuildTarget.StandaloneWindows64);
            string pasta = "Builds/ITMKart_PC";
            System.IO.Directory.CreateDirectory(pasta);
            BuildPipeline.BuildPlayer(cenas.ToArray(), pasta + "/ITMKart.exe", BuildTarget.StandaloneWindows64, BuildOptions.None);
            EditorUtility.RevealInFinder(pasta + "/ITMKart.exe");
        }

        static int Limpar(GameObject g)
        {
            int n = GameObjectUtility.RemoveMonoBehavioursWithMissingScript(g);
            foreach (Transform f in g.transform) n += Limpar(f.gameObject);
            return n;
        }
    }
}
