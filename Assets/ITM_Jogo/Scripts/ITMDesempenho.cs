using System.Reflection;
using UnityEngine;
using UnityEngine.Rendering;

namespace ITMJogo
{
    // v0.6.4 otimização geral nas corridas (o tester apanhava quebras de frames, sobretudo no Submerso e no Natal):
    //  - a câmara só desenha até onde o nevoeiro deixa ver (+40 m);
    //  - sombras só até 70 m (antes as milhares de peças dos mapas faziam sombra até longe);
    //  - no fim da corrida repõe a distância das sombras do projeto (para não estragar o ficheiro do URP).
    public class ITMDesempenho : MonoBehaviour
    {
        const float SombrasAte = 70f;
        static float sombrasOriginal = -1f;
        static PropertyInfo propSombras;
        static Object asset;

        public static float Distancia(float atual)
        {
            if (!RenderSettings.fog || RenderSettings.fogMode != FogMode.Linear) return atual;
            float fim = RenderSettings.fogEndDistance;
            if (fim < 50f) return atual;
            return Mathf.Min(atual, fim + 40f);
        }

        public static void Ligar(GameObject g)
        {
            if (g.GetComponent<ITMDesempenho>() == null) g.AddComponent<ITMDesempenho>();
        }

        void Start()
        {
            var cam = Camera.main;
            if (cam != null) cam.farClipPlane = Distancia(cam.farClipPlane);
            // distância das sombras do URP (por reflexão: o código do jogo não depende do pacote do URP)
            asset = GraphicsSettings.currentRenderPipeline;
            if (asset == null) return;
            propSombras = asset.GetType().GetProperty("shadowDistance", BindingFlags.Instance | BindingFlags.Public);
            if (propSombras == null || !propSombras.CanWrite) return;
            float d = (float)propSombras.GetValue(asset, null);
            if (sombrasOriginal < 0f) sombrasOriginal = d;
            if (d > SombrasAte) propSombras.SetValue(asset, SombrasAte, null);
        }

        void OnDestroy() { Repor(); }
        void OnApplicationQuit() { Repor(); }

        static void Repor()
        {
            if (propSombras == null || asset == null || sombrasOriginal < 0f) return;
            propSombras.SetValue(asset, sombrasOriginal, null);
        }
    }
}
