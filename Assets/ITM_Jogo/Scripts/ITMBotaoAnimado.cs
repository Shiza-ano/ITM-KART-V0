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

        // v0.9u: o efeito vai POR CIMA da escala que outros scripts escrevem (ITMPulsar, entradas animadas) e nunca
        // junto com o ITMBotaoVivo: os dois ao mesmo tempo multiplicavam-se frame a frame e os botões cresciam sem parar
        Vector3 base_, escrita; bool tem; float atual = 1f;
        bool porCima, selecionado, carregado;

        void Start() { var v = GetComponent<ITMBotaoVivo>(); if (v != null) Destroy(v); }

        void OnDisable()
        {
            porCima = selecionado = carregado = false;
            if (tem) transform.localScale = base_;
            atual = 1f; tem = false;
        }

        public void OnPointerEnter(PointerEventData e) { porCima = true; if (somAoPassar) ITMSons.Passar(); }
        public void OnPointerExit(PointerEventData e) { porCima = false; carregado = false; }
        public void OnSelect(BaseEventData e) { if (!selecionado && !porCima && somAoPassar) ITMSons.Passar(); selecionado = true; }
        public void OnDeselect(BaseEventData e) { selecionado = false; }
        public void OnPointerDown(PointerEventData e) { carregado = true; }
        public void OnPointerUp(PointerEventData e) { carregado = false; }

        void LateUpdate()
        {
            var agora = transform.localScale;
            if (!tem || (agora - escrita).sqrMagnitude > 1e-8f) { base_ = agora; tem = true; }
            float alvo = carregado ? escalaCarregado : (porCima || selecionado) ? escalaPorCima : 1f;
            atual = Mathf.Abs(atual - alvo) < 0.002f ? alvo : Mathf.Lerp(atual, alvo, 1f - Mathf.Exp(-18f * Time.unscaledDeltaTime));
            escrita = base_ * atual;
            transform.localScale = escrita;
        }
    }
}
