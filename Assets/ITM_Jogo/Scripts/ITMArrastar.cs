using UnityEngine;
using UnityEngine.EventSystems;

namespace ITMJogo
{
    // Arrastar com o rato por cima da pré-visualização para rodar a personagem.
    public class ITMArrastar : MonoBehaviour, IDragHandler
    {
        public System.Action<float> aoArrastar;
        public void OnDrag(PointerEventData e) { if (aoArrastar != null) aoArrastar(-e.delta.x); }
    }
}
