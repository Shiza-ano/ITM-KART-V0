using UnityEngine;

namespace ITMJogo
{
    // Faz a água da cascata (ou de um rio) correr, deslizando a textura.
    public class ITMCascata : MonoBehaviour
    {
        public Vector2 velocidade = new Vector2(0f, 0.9f);
        Material mat;
        Vector2 off;

        void Start()
        {
            var r = GetComponent<Renderer>();
            if (r != null) mat = r.material;
        }

        void Update()
        {
            if (mat == null) return;
            off += velocidade * Time.deltaTime;
            off.x %= 1f; off.y %= 1f;
            mat.mainTextureOffset = off;
        }
    }
}
