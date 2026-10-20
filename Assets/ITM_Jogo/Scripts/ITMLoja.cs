using UnityEngine;

namespace ITMJogo
{
    // Carteira de moedas e compras (versão de teste):
    //  - as moedas apanhadas na pista ficam guardadas na carteira;
    //  - só o Paulo e um kart (o kart ITM azul) começam desbloqueados;
    //  - tudo o resto custa 1 moeda; os mapas estão todos livres.
    public static class ITMLoja
    {
        const string ChaveMoedas = "ITM_Moedas";
        public const int PrecoPiloto = 1;
        public const int PrecoKart = 1;
        public const int PilotoGratis = 0;          // Paulo
        public const string KartGratis = "itm:5";   // kart ITM azul e dourado

        public static int Moedas
        {
            get { return PlayerPrefs.GetInt(ChaveMoedas, 0); }
            private set { PlayerPrefs.SetInt(ChaveMoedas, Mathf.Max(0, value)); PlayerPrefs.Save(); }
        }

        public static void Ganhar(int n) { if (n > 0) Moedas = Moedas + n; }

        public static bool Gastar(int n)
        {
            if (Moedas < n) return false;
            Moedas = Moedas - n;
            return true;
        }

        // ---------------------------------------------------------- pilotos
        public static bool PilotoDesbloqueado(int id)
        {
            return id == PilotoGratis || PlayerPrefs.GetInt("ITM_Comprado_P_" + id, 0) == 1;
        }

        // raridade celestial: os bots nunca a usam (para ser mesmo especial)
        public static bool Raro(int id) { return ITMClasses.RaridadeDe(id) == ITMClasses.Raridade.Celestial; }
        // por agora tudo custa o mesmo (versão de teste); mudar aqui para pôr preços por raridade
        public static int PrecoDoPiloto(int id) { return PrecoPiloto; }

        public static bool ComprarPiloto(int id)
        {
            if (PilotoDesbloqueado(id)) return true;
            if (!Gastar(PrecoDoPiloto(id))) return false;
            PlayerPrefs.SetInt("ITM_Comprado_P_" + id, 1);
            PlayerPrefs.Save();
            return true;
        }

        // ---------------------------------------------------------- karts
        public static bool KartDesbloqueado(string chave)
        {
            return chave == KartGratis || PlayerPrefs.GetInt("ITM_Comprado_K_" + chave, 0) == 1;
        }

        public static bool ComprarKart(string chave)
        {
            if (KartDesbloqueado(chave)) return true;
            if (!Gastar(PrecoKart)) return false;
            PlayerPrefs.SetInt("ITM_Comprado_K_" + chave, 1);
            PlayerPrefs.Save();
            return true;
        }

        // ---------------------------------------------------------- emotes
        public const int PrecoEmote = 1;
        public const int EmoteGratis = 0; // ACENAR

        public static bool EmoteDesbloqueado(int i)
        {
            return i == EmoteGratis || PlayerPrefs.GetInt("ITM_Comprado_E_" + i, 0) == 1;
        }

        public static bool ComprarEmote(int i)
        {
            if (EmoteDesbloqueado(i)) return true;
            if (!Gastar(PrecoEmote)) return false;
            PlayerPrefs.SetInt("ITM_Comprado_E_" + i, 1);
            PlayerPrefs.Save();
            return true;
        }

        // emote que o teu piloto faz no pódio
        public static int EmoteEquipado
        {
            get
            {
                int e = PlayerPrefs.GetInt("ITM_Emote", EmoteGratis);
                return EmoteDesbloqueado(e) ? e : EmoteGratis;
            }
            set { PlayerPrefs.SetInt("ITM_Emote", value); PlayerPrefs.Save(); }
        }

        // ---------------------------------------------------------- teste
        // Volta ao início: 0 moedas, só o Paulo e o kart grátis.
        public static void ReporProgresso()
        {
            PlayerPrefs.DeleteKey(ChaveMoedas);
            for (int i = 0; i < 64; i++) { PlayerPrefs.DeleteKey("ITM_Comprado_P_" + i); PlayerPrefs.DeleteKey("ITM_Comprado_E_" + i); }
            PlayerPrefs.DeleteKey("ITM_Emote");
            foreach (var o in ITMKarts.Opcoes) PlayerPrefs.DeleteKey("ITM_Comprado_K_" + o.chave);
            PlayerPrefs.SetInt("ITM_Piloto", PilotoGratis);
            PlayerPrefs.SetString(ITMKarts.Chave, KartGratis);
            PlayerPrefs.Save();
        }
    }
}
