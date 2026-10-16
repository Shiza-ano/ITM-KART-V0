using UnityEngine;
using UnityEngine.EventSystems;

namespace ITMJogo
{
    // Cresce um bocadinho quando o rato passa por cima (ou quando é escolhido com o teclado).
    public class ITMBotaoAnimado : MonoBehaviour, IPointerEnterHandler, IPointerExitHandler, ISelectHandler, IDeselectHandler, IPointerDownHandler, IPointerUpHandler
    {
        public float escalaPorCima = 1.07f;
        public float escalaCarregado = 0.96f;
        public bool somAoPassar = true;

        Vector3 base_;
        bool porCima, selecionado, carregado;

        void Awake() { base_ = transform.localScale; }

        void OnDisable()
        {
            porCima = selecionado = carregado = false;
            transform.localScale = base_;
        }

        public void OnPointerEnter(PointerEventData e) { porCima = true; if (somAoPassar) ITMSons.Passar(); }
        public void OnPointerExit(PointerEventData e) { porCima = false; carregado = false; }
        public void OnSelect(BaseEventData e) { if (!selecionado && !porCima && somAoPassar) ITMSons.Passar(); selecionado = true; }
        public void OnDeselect(BaseEventData e) { selecionado = false; }
        public void OnPointerDown(PointerEventData e) { carregado = true; }
        public void OnPointerUp(PointerEventData e) { carregado = false; }

        void Update()
        {
            float alvo = carregado ? escalaCarregado : (porCima || selecionado) ? escalaPorCima : 1f;
            transform.localScale = Vector3.Lerp(transform.localScale, base_ * alvo, 1f - Mathf.Exp(-18f * Time.unscaledDeltaTime));
        }
    }
}
