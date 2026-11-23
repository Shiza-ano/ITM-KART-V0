using UnityEngine;
using UnityEngine.Rendering;

namespace ITMJogo
{
    // V2 REFLEXOS DO MAPA: uma "reflection probe" em tempo real que segue o kart do jogador. Os karts dourados, cromados e
    // de laca passam a refletir o céu, as casas e as luzes do próprio mapa (antes refletiam só o céu genérico do Unity).
    // Barato: 128x128 px por face e só uma face por frame (o cubo completo atualiza-se a cada ~0,2 s).
    public class ITMReflexo : MonoBehaviour
    {
        ReflectionProbe sonda;
        float proxima;

        public static void Ligar()
        {
            if (QualitySettings.GetQualityLevel() <= 0) return;   // qualidade mais baixa: sem reflexos
            if (Object.FindFirstObjectByType<ITMReflexo>() != null) return;
            new GameObject("ITM Reflexo").AddComponent<ITMReflexo>();
        }

        void Start()
        {
            sonda = gameObject.AddComponent<ReflectionProbe>();
            sonda.mode = ReflectionProbeMode.Realtime;
            sonda.refreshMode = ReflectionProbeRefreshMode.ViaScripting;
            sonda.timeSlicingMode = ReflectionProbeTimeSlicingMode.IndividualFaces;
            sonda.resolution = 128;
            sonda.size = new Vector3(120f, 60f, 120f);
            sonda.farClipPlane = 250f;
            sonda.nearClipPlane = 0.5f;
            sonda.hdr = true;
            sonda.importance = 10;
            sonda.cullingMask = ~(1 << 5);   // sem a camada de UI
        }

        void LateUpdate()
        {
            var p = ITMPista.Atual;
            if (p != null && p.KartJogador != null) transform.position = p.KartJogador.transform.position + Vector3.up * 2f;
            if (Time.time >= proxima && sonda != null) { proxima = Time.time + 0.2f; sonda.RenderProbe(); }
        }
    }
}
