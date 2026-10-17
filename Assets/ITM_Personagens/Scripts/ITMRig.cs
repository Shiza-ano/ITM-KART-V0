using UnityEngine;

namespace ITMPersonagens
{
    // Esqueleto simples das personagens: permite passar de "de pé" para "sentado no kart".
    public class ITMRig : MonoBehaviour
    {
        public Transform pernaE, pernaD, bracoE, bracoD, cabeca, cauda;
        [Tooltip("Articulações extra para os emotes")]
        public Transform antebracoE, antebracoD, canelaE, canelaD, tronco;
        public float anguloPerna = -82f;
        public float anguloBraco = -58f;
        [Tooltip("Personagens planas (o PNG Guy) não dobram")]
        public bool plano;
        public bool sentado;

        [SerializeField, HideInInspector] Vector3 pernaEPe, pernaDPe, bracoEPe, bracoDPe;

        public void GuardarPoseDePe()
        {
            if (pernaE) pernaEPe = pernaE.localEulerAngles;
            if (pernaD) pernaDPe = pernaD.localEulerAngles;
            if (bracoE) bracoEPe = bracoE.localEulerAngles;
            if (bracoD) bracoDPe = bracoD.localEulerAngles;
        }

        public void Sentar(bool s)
        {
            sentado = s;
            if (plano) return;
            Pose(pernaE, pernaEPe, anguloPerna, s);
            Pose(pernaD, pernaDPe, anguloPerna, s);
            Pose(bracoE, bracoEPe, anguloBraco, s);
            Pose(bracoD, bracoDPe, anguloBraco, s);
        }

        static void Pose(Transform t, Vector3 pe, float x, bool s)
        {
            if (t == null) return;
            t.localRotation = Quaternion.Euler(s ? x : pe.x, pe.y, pe.z);
        }
    }
}
