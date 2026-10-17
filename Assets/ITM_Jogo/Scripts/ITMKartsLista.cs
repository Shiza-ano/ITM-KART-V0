using UnityEngine;

namespace ITMJogo
{
    // Lista dos prefabs de karts jogáveis (o primeiro é o kart clássico).
    // É criada e atualizada sozinha pelo editor em Assets/ITM_Jogo/Resources/ITM_Karts.asset.
    public class ITMKartsLista : ScriptableObject
    {
        public GameObject[] karts;
    }
}
