using UnityEngine;

namespace ITMJogo
{
    // V2 GEMAS: moeda rara que só serve para comprar o DOURADO de um kart que já está no nível LENDA.
    // O dourado comprado dá +4 km/h na corrida (ITMVariantes.BonusDourado).
    // Ganha-se: 1 gema na 1.ª vez que passas cada evento de uma taça (5 taças x 4 = 20), 3 gemas na 1.ª vitória contra
    // cada boss (5 x 3 = 15) e 2 gemas por cada semana completa do evento de equipas.
    // Preço do dourado por raridade do kart: Comum 4 · Raro 5 · Épico 6 · Lendário 8 · Celestial 10 (12 karts = 75 gemas).
    public static class ITMGemas
    {
        const string Chave = "ITM_Gemas";
        public static readonly int[] PrecoDourado = { 4, 5, 6, 8, 10 };
        public const int PorEvento = 1, PorBoss = 3, PorSemanaEquipas = 2;

        public static int Gemas
        {
            get { return PlayerPrefs.GetInt(Chave, 0); }
            private set { PlayerPrefs.SetInt(Chave, Mathf.Max(0, value)); PlayerPrefs.Save(); }
        }

        public static void Ganhar(int n, string porque)
        {
            if (n <= 0) return;
            Gemas = Gemas + n;
            ITMAvisos.Mostrar("+" + n + (n == 1 ? " GEMA" : " GEMAS"), porque + " · tens " + Gemas, ITMUI.Hex("3FE0D0"));
        }

        public static void DefinirGemas(int n) { Gemas = n; }   // modo admin

        public static bool Gastar(int n)
        {
            if (Gemas < n) return false;
            Gemas = Gemas - n;
            return true;
        }

        public static int Preco(int raridadeKart) { return PrecoDourado[Mathf.Clamp(raridadeKart, 0, PrecoDourado.Length - 1)]; }

        // os comandos de ADM do dourado continuam a abrir tudo
        public static bool DouradoComprado(string kartId)
        {
            return PlayerPrefs.GetInt("ITM_OuroG_" + kartId, 0) == 1 || ITMProgresso.Flag("adm_kartouro") || ITMProgresso.Flag("adm_karts");
        }

        public static bool ComprarDourado(string kartId, int raridadeKart)
        {
            if (DouradoComprado(kartId)) return true;
            if (!Gastar(Preco(raridadeKart))) return false;
            PlayerPrefs.SetInt("ITM_OuroG_" + kartId, 1);
            PlayerPrefs.Save();
            return true;
        }
    }
}
