using System.Collections.Generic;
using System.Linq;
using KartGame.KartSystems;
using UnityEditor;
using UnityEngine;

namespace ITMJogo.Editor
{
    // Cria/atualiza sozinho a lista de karts (Resources/ITM_Karts.asset) sempre que o Unity compila.
    // Assim o ecrã de escolha e a corrida sabem que karts existem no projeto.
    [InitializeOnLoad]
    static class ITMKartsRegisto
    {
        const string Caminho = "Assets/ITM_Jogo/Resources/ITM_Karts.asset";
        const string Classico = "Assets/Karting/Prefabs/KartClassic/KartClassic_Player.prefab";

        static ITMKartsRegisto()
        {
            EditorApplication.delayCall += () => Atualizar(false);
        }

        [MenuItem("ITM/Jogo/Atualizar lista de karts", false, 41)]
        static void Menu() { Atualizar(true); }

        public static void Atualizar(bool avisar)
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode) return;
            var lista = new List<GameObject>();
            var c = AssetDatabase.LoadAssetAtPath<GameObject>(Classico);
            if (c != null) lista.Add(c);
            var caminhos = AssetDatabase.FindAssets("t:Prefab", new[] { "Assets/Karting/AddOns" })
                .Select(AssetDatabase.GUIDToAssetPath)
                .Where(p => p.EndsWith("_Player.prefab"))
                .OrderBy(p => p)
                .ToList();
            foreach (var p in caminhos)
            {
                var go = AssetDatabase.LoadAssetAtPath<GameObject>(p);
                if (go == null || go.GetComponent<ArcadeKart>() == null) continue;
                bool bot = false;
                foreach (var mb in go.GetComponentsInChildren<MonoBehaviour>(true))
                    if (mb != null && mb.GetType().Name == "KartAgent") bot = true;
                if (!bot) lista.Add(go);
            }

            ITMJogoMenu.CriarPasta("Assets/ITM_Jogo/Resources");
            var asset = AssetDatabase.LoadAssetAtPath<ITMKartsLista>(Caminho);
            if (asset == null)
            {
                asset = ScriptableObject.CreateInstance<ITMKartsLista>();
                asset.karts = lista.ToArray();
                AssetDatabase.CreateAsset(asset, Caminho);
                AssetDatabase.SaveAssets();
            }
            else if (asset.karts == null || !asset.karts.SequenceEqual(lista))
            {
                asset.karts = lista.ToArray();
                EditorUtility.SetDirty(asset);
                AssetDatabase.SaveAssets();
            }
            if (avisar) EditorUtility.DisplayDialog("ITM Kart", "Lista de karts atualizada: " + lista.Count + " karts do asset + " + ITMKarts.Skins.Length + " karts ITM.", "OK");
        }
    }
}
