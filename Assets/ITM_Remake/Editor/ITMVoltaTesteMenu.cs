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
            EditorUtility.audioMasterMute = true;   // testes sempre sem som (podem correr de noite)
            SessionState.SetBool(ITMVoltaTeste.Chave, true);
            EditorApplication.isPlaying = true;
        }

        // 22/12: ORDENS por ficheiro (para trabalhar de noite sem mexer no rato): teste/ordem.txt com uma linha:
        //   atualizar | mapas (faz os do mapas.txt) | todos (= 2b sem perguntas) | volta (piloto de testes)
        static double proxima;
        static void Ordens()
        {
            if (EditorApplication.timeSinceStartup < proxima || EditorApplication.isPlayingOrWillChangePlaymode || EditorApplication.isCompiling || EditorApplication.isUpdating) return;
            proxima = EditorApplication.timeSinceStartup + 3;
            string f = Application.dataPath + "/_Recursos/Extra~/teste/ordem.txt"; if (!System.IO.File.Exists(f)) return;
            string o = System.IO.File.ReadAllText(f).Trim(); System.IO.File.Delete(f); Debug.Log("ITM ordem: " + o);
            if (o == "atualizar") AssetDatabase.Refresh();
            else if (o == "mapas") EditorApplication.ExecuteMenuItem("ITM/Remake/Criar só os mapas do ficheiro mapas.txt");
            else if (o == "fotos") EditorApplication.ExecuteMenuItem("ITM/Remake/Fotos só dos mapas do ficheiro mapas.txt");
            else if (o == "volta") Comecar();
            else if (o == "guiao") { EditorSceneManager.OpenScene("Assets/ITM_Jogo/Cenas/ITM_Menu.unity"); EditorUtility.audioMasterMute = true; SessionState.SetBool(ITMGuiao.Chave, true); EditorApplication.isPlaying = true; }
            else if (o == "estudio")
            {
                EditorSceneManager.OpenScene("Assets/ITM_Jogo/Cenas/ITM_Menu.unity"); EditorUtility.audioMasterMute = true; SessionState.SetBool(ITMEstudio.Chave, true); EditorApplication.isPlaying = true;
            }
        }

        static void Vigiar()
        {
            Ordens();
            if (!EditorApplication.isPlaying) { criado = false; return; }
            if (!criado && SessionState.GetBool(ITMVoltaTeste.Chave, false))
            {
                criado = true; SessionState.SetBool(ITMVoltaTeste.Chave, false); ITMVoltaTeste.Acabou = false;
                new GameObject("ITM Volta de Teste").AddComponent<ITMVoltaTeste>();
            }
            if (!criado && SessionState.GetBool(ITMEstudio.Chave, false))
            {
                criado = true; SessionState.SetBool(ITMEstudio.Chave, false); ITMEstudio.Acabou = false; new GameObject("ITM Estudio").AddComponent<ITMEstudio>();
            }
            if (!criado && SessionState.GetBool(ITMGuiao.Chave, false)) { criado = true; SessionState.SetBool(ITMGuiao.Chave, false); ITMGuiao.Acabou = false; new GameObject("ITM Guiao").AddComponent<ITMGuiao>(); }
            if (criado && ITMGuiao.Acabou) { ITMGuiao.Acabou = false; EditorApplication.isPlaying = false; }
            if (criado && ITMEstudio.Acabou) { ITMEstudio.Acabou = false; EditorApplication.isPlaying = false; }
            if (criado && ITMVoltaTeste.Acabou) { ITMVoltaTeste.Acabou = false; EditorApplication.isPlaying = false; }
        }
    }
}
