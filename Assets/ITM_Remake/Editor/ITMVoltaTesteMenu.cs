using ITMJogo;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace ITMRemake
{
    // 21/12: liga o piloto de testes (ver ITMVoltaTeste) e sai do Play quando acabar.
    [InitializeOnLoad]
    public static class ITMVoltaTesteMenu
    {
        static bool criado;
        static ITMVoltaTesteMenu() { EditorApplication.update += Vigiar; }

        [MenuItem("ITM/Remake/Volta de teste (todas as pistas)")]
        static void Comecar()
        {
            if (EditorApplication.isPlaying) { Debug.Log("ITM volta de teste: sai primeiro do Play."); return; }
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            EditorSceneManager.OpenScene("Assets/ITM_Jogo/Cenas/ITM_Menu.unity");
            SessionState.SetBool(ITMVoltaTeste.Chave, true);
            EditorApplication.isPlaying = true;
        }

        static void Vigiar()
        {
            if (!EditorApplication.isPlaying) { criado = false; return; }
            if (!criado && SessionState.GetBool(ITMVoltaTeste.Chave, false))
            {
                criado = true; SessionState.SetBool(ITMVoltaTeste.Chave, false); ITMVoltaTeste.Acabou = false;
                new GameObject("ITM Volta de Teste").AddComponent<ITMVoltaTeste>();
            }
            if (criado && ITMVoltaTeste.Acabou) { ITMVoltaTeste.Acabou = false; EditorApplication.isPlaying = false; }
        }
    }
}
