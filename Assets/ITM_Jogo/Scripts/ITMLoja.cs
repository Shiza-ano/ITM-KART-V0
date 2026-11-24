using UnityEngine;

namespace ITMJogo
{
    // Carteira de moedas e compras (versão de teste):
    //  - as moedas apanhadas na pista ficam guardadas na carteira;
    //  - só o Paulo e um kart (o kart ITM azul) começam desbloqueados;
    //  - pilotos e karts custam conforme a raridade (ITMClasses); os emotes custam 300 moedas; 7 pilotos ganham-se a jogar (ITMDesbloqueios); os mapas estão livres;
    //  - as versões PRATEADAS compram-se com moedas; as DOURADAS só pela maestria (ITMMaestria).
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
        public static void DefinirMoedas(int n) { Moedas = n; }   // só para o modo admin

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
        // preço pela raridade (o Paulo é de todos: grátis)
        public static int PrecoDoPiloto(int id) { return id == PilotoGratis ? 0 : ITMClasses.PrecoPiloto[(int)ITMClasses.RaridadeDe(id)]; }
        public static int PrecoDoKart(string chave) { return chave == KartGratis ? 0 : ITMClasses.PrecoKart[(int)ITMClasses.RaridadeKart(chave)]; }

        public static bool ComprarPiloto(int id)
        {
            if (PilotoDesbloqueado(id)) return true;
            if (ITMDesbloqueios.Especial(id)) return false;   // estes ganham-se a jogar
            if (!ITMSkins.EBase(id)) { if (!ITMGemas.Gastar(ITMGemas.PrecoSkin(id))) return false; }   // V2.1: as SKINS compram-se com JOIAS
            else if (!Gastar(PrecoDoPiloto(id))) return false;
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
            if (chave == ITMPesadelo.ChaveKart) return false;   // ganha-se ao fugir no MODO PESADELO
            if (!Gastar(PrecoDoKart(chave))) return false;
            PlayerPrefs.SetInt("ITM_Comprado_K_" + chave, 1);
            PlayerPrefs.Save();
            return true;
        }

        // ---------------------------------------------------------- emotes
        public const int PrecoEmote = 300;   // todos os emotes custam o mesmo (mais ou menos uma boa corrida)
        public const int EmoteGratis = 0; // ACENAR

        public static bool EmoteDesbloqueado(int i)
        {
            return i == EmoteGratis || PlayerPrefs.GetInt("ITM_Comprado_E_" + i, 0) == 1;
        }

        // v0.9o: prémios do passe (sem custar moedas)
        public static void DarEmote(int i) { PlayerPrefs.SetInt("ITM_Comprado_E_" + i, 1); PlayerPrefs.Save(); }
        public static void DarPiloto(int id) { PlayerPrefs.SetInt("ITM_Comprado_P_" + id, 1); PlayerPrefs.Save(); }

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

        // emote do pódio: o exclusivo da personagem (maestria nível 4) ou o equipado
        public static int EmotePodio(int piloto)
        {
            return UsaExclusivo(piloto) ? ITMEmote.Exclusivo(piloto) : EmoteEquipado;
        }

        // v0.9o: com o emote exclusivo aberto, o jogador escolhe se usa o exclusivo ou um emote comprado (antes ficava
        // preso ao exclusivo). Guardado por piloto; por defeito usa o exclusivo.
        public static bool UsaExclusivo(int piloto) { return ITMMaestria.EmoteExclusivo(piloto) && PlayerPrefs.GetInt("ITM_UsaExcl_" + piloto, 1) == 1; }
        public static void EscolherExclusivo(int piloto, bool sim) { PlayerPrefs.SetInt("ITM_UsaExcl_" + piloto, sim ? 1 : 0); PlayerPrefs.Save(); }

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
            ITMProgresso.Repor();
            PlayerPrefs.Save();
        }
    }
}
