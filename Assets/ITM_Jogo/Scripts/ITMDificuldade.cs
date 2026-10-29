using UnityEngine;

namespace ITMJogo
{
    // Dificuldade dos bots (escolhida antes de cada corrida) e prémio em moedas no fim.
    // Quanto mais difícil, mais rápidos são os bots e maior é o prémio.
    public static class ITMDificuldade
    {
        public const string Chave = "ITM_Dificuldade";
        public static readonly string[] Nomes = { "FÁCIL", "NORMAL", "DIFÍCIL", "INSANO" };
        static readonly float[] kmhBots = { 92f, 104f, 116f, 128f };
        static readonly float[] acelBots = { 5.6f, 6.6f, 7.6f, 8.6f };   // v0.6: aceleração mais natural (como os karts dos jogadores)
        static readonly float[] viragemBots = { 4.2f, 4.4f, 4.6f, 4.9f };
        public static readonly float[] Multiplicador = { 0.6f, 1f, 1.6f, 2.4f };
        // prémio base por lugar (1.º, 2.º, ...); multiplicado pela dificuldade
        static readonly int[] premioBase = { 120, 85, 60, 40, 25, 15 };

        public static int Atual
        {
            get { return Mathf.Clamp(PlayerPrefs.GetInt(Chave, 1), 0, Nomes.Length - 1); }
            set { PlayerPrefs.SetInt(Chave, Mathf.Clamp(value, 0, Nomes.Length - 1)); PlayerPrefs.Save(); }
        }

        public static float KmhBots { get { return kmhBots[Atual]; } }
        // sistema geral (v0.6.1): os bots usam o mesmo perfil de kart que os jogadores, multiplicado por isto
        static readonly float[] fatorBots = { 0.86f, 0.95f, 1.04f, 1.12f };
        static readonly float[] fatorAcelBots = { 0.9f, 1f, 1.12f, 1.25f };
        public static float FatorBots { get { return fatorBots[Atual]; } }
        public static float FatorAcelBots { get { return fatorAcelBots[Atual]; } }
        public static float AcelBots { get { return acelBots[Atual]; } }
        public static float ViragemBots { get { return viragemBots[Atual]; } }

        public static int Premio(int lugar)
        {
            int i = Mathf.Clamp(lugar - 1, 0, premioBase.Length - 1);
            return Mathf.RoundToInt(premioBase[i] * Multiplicador[Atual]);
        }
    }
}
