using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;

namespace ITMJogo
{
    // 24/12: ESPELHO DE ÁGUA (planar reflection). Uma segunda câmara, debaixo de água, desenha o mundo ao contrário a 1/3 da resolução e o shader da água
    // mostra-o com as ondas. Desenhar o mapa duas vezes custa, por isso só existe no ULTRA e nos mapas com mar; nos outros a água reflete o céu.
    public class ITMEspelho : MonoBehaviour
    {
        Camera cam, esp; RenderTexture rt; float y; int quadro;

        public static void Ligar()
        {
            Shader.SetGlobalFloat("_ITMEspelhoLigado", 0f); if (ITMGraficos.Nivel < 3 || Camera.main == null) return;
            foreach (var r in FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None))
            {
                if (r.sharedMaterial == null || r.sharedMaterial.shader == null || !r.sharedMaterial.shader.name.Contains("SimpleWater")) continue;
                var e = Camera.main.gameObject.GetComponent<ITMEspelho>(); if (e == null) e = Camera.main.gameObject.AddComponent<ITMEspelho>(); e.y = r.bounds.max.y; return;
            }
        }

        void OnEnable() { cam = GetComponent<Camera>(); RenderPipelineManager.beginCameraRendering += Antes; RenderPipelineManager.endCameraRendering += Depois; }
        void OnDisable() { RenderPipelineManager.beginCameraRendering -= Antes; RenderPipelineManager.endCameraRendering -= Depois; Shader.SetGlobalFloat("_ITMEspelhoLigado", 0f); if (esp != null) Destroy(esp.gameObject); if (rt != null) { rt.Release(); Destroy(rt); } }
        void Antes(ScriptableRenderContext c, Camera k) { if (k == esp) GL.invertCulling = true; }
        void Depois(ScriptableRenderContext c, Camera k) { if (k == esp) GL.invertCulling = false; }

        void LateUpdate()
        {
            if (cam == null || ++quadro % 2 == 0 || cam.transform.position.y < y) return;   // de dois em dois quadros
            if (esp == null)
            {
                rt = new RenderTexture(Mathf.Max(256, Screen.width / 3), Mathf.Max(144, Screen.height / 3), 24) { name = "ITMEspelho" };
                var g = new GameObject("CamaraEspelho") { hideFlags = HideFlags.HideAndDontSave }; esp = g.AddComponent<Camera>(); esp.enabled = false; esp.targetTexture = rt;
                Shader.SetGlobalTexture("_ITMEspelho", rt); Shader.SetGlobalFloat("_ITMEspelhoLigado", 1f);
            }
            esp.CopyFrom(cam); esp.targetTexture = rt; esp.enabled = false; esp.farClipPlane = 260f; esp.cullingMask = cam.cullingMask & ~((1 << 4) | (1 << 5));
            var dados = UnityEngine.Rendering.Universal.CameraExtensions.GetUniversalAdditionalCameraData(esp); if (dados != null) { dados.renderPostProcessing = false; dados.renderShadows = false; }
            var m = Matrix4x4.identity; m.m11 = -1f; m.m13 = 2f * y; esp.worldToCameraMatrix = cam.worldToCameraMatrix * m;
            var p = esp.worldToCameraMatrix.MultiplyPoint(new Vector3(0f, y + 0.05f, 0f)); var n = esp.worldToCameraMatrix.MultiplyVector(Vector3.up).normalized;
            esp.projectionMatrix = cam.projectionMatrix; esp.projectionMatrix = cam.CalculateObliqueMatrix(new Vector4(n.x, n.y, n.z, -Vector3.Dot(p, n)));
            esp.Render();
        }
    }

    // 24/12: névoa com volume (shader ITM/Nevoa). A cor vem do nevoeiro do mapa; os raios de sol (10 passos) só no ULTRA.
    public static class ITMNevoa
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Arranque() { SceneManager.sceneLoaded -= Limpar; SceneManager.sceneLoaded += Limpar; Application.quitting += () => Por(Color.black, 0f, 0f, 0, 6f); }
        static void Limpar(Scene s, LoadSceneMode m) { Por(Color.black, 0f, 0f, 0, 6f); Shader.SetGlobalFloat("_ITMEspelhoLigado", 0f); }

        public static void Por(Color cor, float densidade, float raios, int passos, float altura, float maximo = 0.3f)
        {
            Shader.SetGlobalVector("_ITMNevoaCor", new Vector4(cor.r, cor.g, cor.b, densidade)); Shader.SetGlobalVector("_ITMNevoaRaios", new Vector4(raios, passos, altura, maximo));
            var t = Resources.Load<Texture2D>("ITM_Shaders/parede_detalhe"); if (t != null) Shader.SetGlobalTexture("_ITMNevoaRuido", t);
        }

        public static void DoMapa(bool noite, bool tarde)
        {
            if (ITMGraficos.Nivel < 1) { Por(Color.black, 0f, 0f, 0, 6f); return; }
            string c = SceneManager.GetActiveScene().name; var f = RenderSettings.fogColor.linear;
            bool guerra = c.Contains("Batalha") || c.Contains("Destruicao") || c.Contains("Lava") || c.Contains("MechaEspectro") || c.Contains("Ruinas") || c.Contains("Degelo") || c.Contains("Espectro"), dentro = c.Contains("Pizzaria") || c.Contains("Clube") || c.Contains("Hospital") || c == "ITM_Mecha" || c == "ITM_PortoSeguro", serra = c.Contains("Descida") || c.Contains("Evereste") || c.Contains("Porto") || c.Contains("Natal") || c.Contains("Gelo") || c.Contains("Gelado");
            float d = dentro ? 0.0022f : guerra ? 0.008f : serra ? 0.0042f : noite ? 0.006f : tarde ? 0.0045f : 0.0022f;
            Por(f, d, dentro ? 0f : noite ? 0.03f : tarde ? 0.10f : 0.045f, !dentro && ITMGraficos.Nivel >= 3 ? 10 : 0, guerra ? 5f : 4f, guerra ? 0.42f : noite ? 0.34f : 0.24f);
        }
    }
}
