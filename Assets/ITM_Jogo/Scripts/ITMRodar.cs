using UnityEngine;

namespace ITMJogo
{
    // Roda um objeto sem parar (coroas, ventoinhas...).
    public class ITMRodar : MonoBehaviour
    {
        public Vector3 grausPorSegundo = new Vector3(0, 45, 0);
        void Update() { transform.Rotate(grausPorSegundo * Time.deltaTime, Space.Self); }
    }
}
