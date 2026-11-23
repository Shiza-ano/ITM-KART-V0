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

        static int Limpar(GameObject g)
        {
            int n = GameObjectUtility.RemoveMonoBehavioursWithMissingScript(g);
            foreach (Transform f in g.transform) n += Limpar(f.gameObject);
            return n;
        }
    }
}
