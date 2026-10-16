using UnityEditor;
using UnityEngine;

namespace ITMPersonagens.EditorTools
{
    // O Karting Microgame lê os botões "Accelerate", "Brake" e "Pause Menu", que vivem no
    // ProjectSettings (que não vem quando se exporta só a pasta Assets). Sem eles o kart não anda.
    // Este script acrescenta-os automaticamente se faltarem.
    [InitializeOnLoad]
    public static class ITMControlosKarting
    {
        static ITMControlosKarting()
        {
            EditorApplication.delayCall += () => Corrigir(false);
        }

        [MenuItem("ITM/Corrigir controlos do Karting", false, 50)]
        public static void CorrigirMenu() { Corrigir(true); }

        static void Corrigir(bool avisar)
        {
#if !ENABLE_LEGACY_INPUT_MANAGER
            if (avisar || !SessionState.GetBool("ITM_AvisoInput", false))
            {
                SessionState.SetBool("ITM_AvisoInput", true);
                Debug.LogWarning("ITM: o Karting usa o Input Manager antigo, que está desligado neste projeto. " +
                    "Vai a Edit > Project Settings > Player > Other Settings > Active Input Handling, escolhe 'Both' e reinicia o Unity.");
                if (avisar)
                    EditorUtility.DisplayDialog("ITM", "O Karting usa o Input Manager antigo, que está desligado neste projeto.\n\n" +
                        "Vai a Edit > Project Settings > Player > Other Settings > Active Input Handling, escolhe 'Both' e reinicia o Unity.", "OK");
            }
#endif
            var objs = AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/InputManager.asset");
            if (objs == null || objs.Length == 0) return;
            var so = new SerializedObject(objs[0]);
            var eixos = so.FindProperty("m_Axes");
            if (eixos == null) return;
            int antes = eixos.arraySize;
            Garantir(eixos, "Accelerate", "up", "w");
            Garantir(eixos, "Brake", "down", "s");
            Garantir(eixos, "Pause Menu", "escape", "p");
            if (eixos.arraySize != antes)
            {
                so.ApplyModifiedProperties();
                AssetDatabase.SaveAssets();
                Debug.Log("ITM: acrescentei os controlos do Karting (Accelerate = W/seta cima, Brake = S/seta baixo, Pause Menu = Esc).");
            }
            if (avisar) EditorUtility.DisplayDialog("ITM", eixos.arraySize != antes ? "Controlos do Karting acrescentados." : "Os controlos do Karting já estavam configurados.", "OK");
        }

        static void Garantir(SerializedProperty eixos, string nome, string tecla, string alt)
        {
            for (int i = 0; i < eixos.arraySize; i++)
                if (eixos.GetArrayElementAtIndex(i).FindPropertyRelative("m_Name").stringValue == nome) return;
            eixos.arraySize++;
            var e = eixos.GetArrayElementAtIndex(eixos.arraySize - 1);
            e.FindPropertyRelative("m_Name").stringValue = nome;
            e.FindPropertyRelative("descriptiveName").stringValue = "";
            e.FindPropertyRelative("descriptiveNegativeName").stringValue = "";
            e.FindPropertyRelative("negativeButton").stringValue = "";
            e.FindPropertyRelative("positiveButton").stringValue = tecla;
            e.FindPropertyRelative("altNegativeButton").stringValue = "";
            e.FindPropertyRelative("altPositiveButton").stringValue = alt;
            e.FindPropertyRelative("gravity").floatValue = 1000f;
            e.FindPropertyRelative("dead").floatValue = 0.001f;
            e.FindPropertyRelative("sensitivity").floatValue = 1000f;
            e.FindPropertyRelative("snap").boolValue = false;
            e.FindPropertyRelative("invert").boolValue = false;
            e.FindPropertyRelative("type").intValue = 0;
            e.FindPropertyRelative("axis").intValue = 0;
            e.FindPropertyRelative("joyNum").intValue = 0;
        }
    }
}
