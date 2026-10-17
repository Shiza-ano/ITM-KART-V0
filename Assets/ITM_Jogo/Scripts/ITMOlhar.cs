using UnityEngine;

namespace ITMJogo
{
    // Vira a cabeça (devagar) para a câmara quando ela passa perto — os robôs do palco "seguem" o jogador.
    public class ITMOlhar : MonoBehaviour
    {
        public float alcance = 70f, velocidade = 40f, limite = 70f;
        Quaternion inicial; float yaw;

        void Start() { inicial = transform.localRotation; }

        void Update()
        {
            var cam = Camera.main;
            float alvo = 0f;
            if (cam != null && transform.parent != null)
            {
                var d = transform.parent.InverseTransformPoint(cam.transform.position) - transform.localPosition;
                if (d.magnitude < alcance) alvo = Mathf.Clamp(Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, -limite, limite);
            }
            yaw = Mathf.MoveTowardsAngle(yaw, alvo, velocidade * Time.deltaTime);
            transform.localRotation = Quaternion.Euler(0f, yaw, 0f) * inicial;
        }
    }
}
