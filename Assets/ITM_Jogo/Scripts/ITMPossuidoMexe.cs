using UnityEngine;

namespace ITMJogo
{
    // V2.1: anima as peças dos possuídos (auréola partida e cristais): roda à volta do próprio eixo Y e sobe/desce um pouco.
    // Só mexe no próprio objeto (posição e rotação LOCAIS), nunca em materiais nem no boneco.
    public class ITMPossuidoMexe : MonoBehaviour
    {
        public float girar = 20f;      // graus por segundo
        public float flutuar = 0f;     // metros (no mundo) de subida/descida
        public float fase;
        Vector3 base0; bool guardou;

        void Update()
        {
            float dt = Time.unscaledDeltaTime;   // também na pausa e nos menus
            transform.Rotate(0f, girar * dt, 0f, Space.Self);
            if (flutuar <= 0f || transform.parent == null) return;
            if (!guardou) { base0 = transform.localPosition; guardou = true; }
            float esc = Mathf.Max(1e-4f, transform.parent.lossyScale.y);
            transform.localPosition = base0 + Vector3.up * (Mathf.Sin(Time.unscaledTime * 1.7f + fase * 2f) * flutuar / esc);
        }
    }
}
