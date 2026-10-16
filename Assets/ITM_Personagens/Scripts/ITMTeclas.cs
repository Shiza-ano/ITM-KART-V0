using UnityEngine;

namespace ITMPersonagens
{
    // Lê as teclas C e V com o Input Manager (o mesmo que o Karting Microgame usa).
    public static class ITMTeclas
    {
        public static bool Seguinte() { return Carregou(KeyCode.C); }
        public static bool Anterior() { return Carregou(KeyCode.V); }

        static bool Carregou(KeyCode k)
        {
            try { return Input.GetKeyDown(k); }
            catch (System.InvalidOperationException) { return false; }
        }
    }
}
