using UnityEngine;

namespace ITMPersonagens
{
    // Faz a personagem rodar devagar na galeria.
    public class ITMGira : MonoBehaviour
    {
        public float velocidade = 35f;
        void Update() { transform.Rotate(0f, velocidade * Time.deltaTime, 0f, Space.World); }
    }
}
