using KartGame.KartSystems;
using UnityEngine;

namespace ITMPersonagens
{
    // O piloto ITM inclina-se para o lado das curvas (substitui a animação do piloto original).
    public class ITMInclinar : MonoBehaviour
    {
        public ArcadeKart kart;
        public float inclinacao = 10f;
        public float rodarCabeca = 8f;
        Quaternion base_;
        float s;

        void Start() { base_ = transform.localRotation; }

        void Update()
        {
            float alvo = 0f;
            if (kart != null && kart.enabled) alvo = Mathf.Clamp(kart.Input.TurnInput, -1f, 1f);
            s = Mathf.Lerp(s, alvo, Time.deltaTime * 6f);
            transform.localRotation = base_ * Quaternion.Euler(0f, s * rodarCabeca, -s * inclinacao);
        }
    }
}
