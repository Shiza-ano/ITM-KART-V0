using UnityEngine;
using UnityEngine.EventSystems;

namespace ITMJogo
{
    // Mostra o nome do botão redondo quando o rato passa por cima.
    public class ITMDica : MonoBehaviour, IPointerEnterHandler, IPointerExitHandler, ISelectHandler, IDeselectHandler
    {
        public string texto;
        public ITMMenuPrincipal menu;
        public void OnPointerEnter(PointerEventData e) { if (menu) menu.MostrarLegenda(texto); }
        public void OnPointerExit(PointerEventData e) { if (menu) menu.MostrarLegenda(""); }
        public void OnSelect(BaseEventData e) { if (menu) menu.MostrarLegenda(texto); }
        public void OnDeselect(BaseEventData e) { if (menu) menu.MostrarLegenda(""); }
    }
}
