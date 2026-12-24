using UnityEditor;
using UnityEngine;

namespace ITMJogoEditor
{
    // 24/12: junta a passagem "ITM Nevoa" ao desenhador do URP (uma vez). É a FullScreenPassRendererFeature do próprio URP com o nosso shader.
    [InitializeOnLoad]
    static class ITMNevoaInstalar
    {
        const string Renderer = "Assets/Rendering/Default_PipelineAsset_ForwardRenderer.asset", Mate = "Assets/Rendering/ITM_Nevoa.mat";
        static ITMNevoaInstalar() { EditorApplication.delayCall += Instalar; }

        static void Instalar()
        {
            if (Application.isPlaying) return;
            var rend = AssetDatabase.LoadAssetAtPath<ScriptableObject>(Renderer); var sh = Resources.Load<Shader>("ITM_Shaders/ITM_Nevoa"); if (rend == null || sh == null) return;
            var mat = AssetDatabase.LoadAssetAtPath<Material>(Mate); if (mat == null) { mat = new Material(sh) { name = "ITM_Nevoa" }; AssetDatabase.CreateAsset(mat, Mate); }
            foreach (var o in AssetDatabase.LoadAllAssetsAtPath(Renderer)) if (o != null && o.name == "ITM Nevoa") return;
            var tipo = System.Type.GetType("UnityEngine.Rendering.Universal.FullScreenPassRendererFeature, Unity.RenderPipelines.Universal.Runtime"); if (tipo == null) { Debug.LogWarning("ITM: sem FullScreenPassRendererFeature"); return; }
            var f = ScriptableObject.CreateInstance(tipo); f.name = "ITM Nevoa"; AssetDatabase.AddObjectToAsset(f, rend);
            var sf = new SerializedObject(f);
            var pm = sf.FindProperty("passMaterial"); if (pm != null) pm.objectReferenceValue = mat;
            var fc = sf.FindProperty("fetchColorBuffer"); if (fc != null) fc.boolValue = false;
            var rq = sf.FindProperty("requirements"); if (rq != null) rq.intValue = 1;   // profundidade
            var ip = sf.FindProperty("injectionPoint"); if (ip != null) ip.intValue = 550;   // antes do pós-processamento
            sf.ApplyModifiedProperties();
            var sr = new SerializedObject(rend); var lista = sr.FindProperty("m_RendererFeatures"); var mapa = sr.FindProperty("m_RendererFeatureMap"); int n = lista.arraySize;
            lista.InsertArrayElementAtIndex(n); lista.GetArrayElementAtIndex(n).objectReferenceValue = f;
            if (mapa != null) { long id; string g; mapa.InsertArrayElementAtIndex(n); if (AssetDatabase.TryGetGUIDAndLocalFileIdentifier(f, out g, out id)) mapa.GetArrayElementAtIndex(n).longValue = id; }
            sr.ApplyModifiedProperties(); EditorUtility.SetDirty(rend); AssetDatabase.SaveAssets(); Debug.Log("ITM: névoa com volume instalada no URP");
        }
    }
}
