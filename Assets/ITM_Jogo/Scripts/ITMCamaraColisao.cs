using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.Rendering;

namespace ITMJogo
{
    // A câmara não entra dentro dos edifícios (ex.: Colégio, corredor do Setor D e pavilhão: a grande velocidade a câmara
    // ficava para trás, DENTRO da parede, e não se via nada). Se houver uma parede (camada "ambiente") entre o kart e a
    // câmara, a câmara chega-se à frente.
    // v0.6.6: a correção é feita mesmo antes de a câmara desenhar (RenderPipelineManager.beginCameraRendering), depois
    // de o Cinemachine já ter mexido na câmara. Na v0.6.4 era no LateUpdate e o Cinemachine podia correr depois e desfazer.
    public class ITMCamaraColisao : MonoBehaviour
    {
        public ArcadeKart kart;
        const int Mascara = 1 << 10;   // paredes e edifícios com colisor (camada Ambiente dos mapas)
        static readonly RaycastHit[] hits = new RaycastHit[8];
        Camera cam;

        public static void Ligar(Camera c, ArcadeKart k)
        {
            if (c == null || k == null) return;
            var cc = c.GetComponent<ITMCamaraColisao>();
            if (cc == null) cc = c.gameObject.AddComponent<ITMCamaraColisao>();
            cc.kart = k;
            cc.cam = c;
        }

        void OnEnable() { RenderPipelineManager.beginCameraRendering += AntesDeDesenhar; }
        void OnDisable() { RenderPipelineManager.beginCameraRendering -= AntesDeDesenhar; }

        void AntesDeDesenhar(ScriptableRenderContext ctx, Camera c)
        {
            if (c == null || c != cam) return;
            Corrigir();
        }

        void Corrigir()
        {
            if (kart == null) return;
            Vector3 alvo = kart.transform.position + Vector3.up * 1.4f;
            Vector3 pos = transform.position;
            Vector3 olhar = pos + transform.forward * Mathf.Max(4f, (pos - alvo).magnitude);   // ponto para onde a câmara olha
            bool mexeu = false;
            // v0.7.1 TETOS (corredores da Arena, Setor D...): em vez de a câmara se encostar ao kart (não se via nada) ou
            // de atravessar o teto com o turbo (via-se o lado de fora do mapa), DESCE para baixo do teto e continua atrás.
            float subir = pos.y - alvo.y + 0.6f;
            if (subir > 0f)
            {
                RaycastHit h;
                float teto = float.MaxValue;
                if (Physics.Raycast(alvo, Vector3.up, out h, subir, Mascara, QueryTriggerInteraction.Ignore)) teto = Mathf.Min(teto, h.point.y);
                Vector3 baixo = new Vector3(pos.x, alvo.y, pos.z);
                if (Physics.Raycast(baixo, Vector3.up, out h, subir, Mascara, QueryTriggerInteraction.Ignore)) teto = Mathf.Min(teto, h.point.y);
                if (teto < pos.y + 0.45f)
                {
                    pos.y = Mathf.Max(kart.transform.position.y + 0.9f, teto - 0.45f);
                    mexeu = true;
                }
            }
            Vector3 d = pos - alvo;
            float dist = d.magnitude;
            if (dist >= 0.5f)
            {
                d /= dist;
                int n = Physics.SphereCastNonAlloc(alvo, 0.3f, d, hits, dist + 0.4f, Mascara, QueryTriggerInteraction.Ignore);
                float perto = dist;
                for (int i = 0; i < n; i++)
                {
                    if (hits[i].collider == null || hits[i].distance <= 0f) continue;   // começou dentro: ignora
                    if (hits[i].collider.GetComponentInParent<ArcadeKart>() != null) continue;
                    perto = Mathf.Min(perto, hits[i].distance - 0.3f);
                }
                if (perto < dist) { pos = alvo + d * Mathf.Max(1.6f, perto); mexeu = true; }
            }
            if (!mexeu) return;
            transform.position = pos;
            Vector3 o = olhar - pos;
            if (o.sqrMagnitude > 0.01f) transform.rotation = Quaternion.LookRotation(o, Vector3.up);
        }
    }
}
