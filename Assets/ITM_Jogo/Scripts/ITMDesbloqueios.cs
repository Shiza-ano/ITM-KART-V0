using UnityEngine;

namespace ITMJogo
{
    // 7 personagens que NÃO se compram: desbloqueiam-se a jogar (a carta mostra como).
    // Quando a condição é cumprida, a personagem fica liberada para sempre (ITM_Comprado_P_<id>).
    // No admin (CTRL+SHIFT+ALT+J) dá para liberar / bloquear à mesma; bloquear volta ao normal
    // (se a condição já estiver cumprida, volta a liberar na próxima verificação).
    public static class ITMDesbloqueios
    {
        //                                       Mecha Paulo, P. Animatronic, P. Golden, Espectro, João o Limpo, Dragão Azul, Gavião
        public static readonly int[] Ids = { 2, 3, 4, 21, 24, 26, 27 };

        public static bool Especial(int id)
        {
            foreach (int i in Ids) if (i == id) return true;
            return false;
        }

        public static string Condicao(int id)
        {
            switch (id)
            {
                case 2: return "ganha uma taça no DIFÍCIL ou no INSANO";
                case 3: return "sobrevive às 6 horas do MODO PESADELO (noite normal)";
                case 4: return "sobrevive à 6.ª NOITE do MODO PESADELO";
                case 21: return "medalha de OURO no contra-relógio em 5 mapas";
                case 24: return "ganha uma corrida com o JOÃO O SUJO no CHUVEIRO";
                case 26: return "ganha a TAÇA DOS CAMPEÕES (1.º lugar)";
                case 27: return "faz 15 conquistas";
            }
            return "";
        }

        public static string Progresso(int id)
        {
            switch (id)
            {
                case 21: return Mathf.Min(5, MapasComOuro()) + "/5";
                case 27: return Mathf.Min(15, ITMConquistas.Feitas()) + "/15";
            }
            return "";
        }

        public static string Texto(int id)
        {
            string p = Progresso(id);
            return Condicao(id) + (p.Length > 0 ? " (" + p + ")" : "");
        }

        static int MapasComOuro()
        {
            int n = 0;
            foreach (var m in ITMMapas.Lista) if (ITMContraRelogio.MedalhaGuardada(m.cena) >= 3) n++;
            return n;
        }

        public static bool Cumprida(int id)
        {
            switch (id)
            {
                case 2:
                    for (int t = 0; t < ITMTacas.Lista.Length; t++)
                        if (ITMTacas.Trofeu(t, 2) >= 3 || ITMTacas.Trofeu(t, 3) >= 3) return true;
                    return false;
                case 3: return ITMProgresso.Flag("pesadelo_1");
                case 4: return ITMProgresso.Flag("pesadelo_2");
                case 21: return MapasComOuro() >= 5;
                case 24: return ITMProgresso.Flag("limpo_ok");
                case 26: return ITMTacas.Trofeu(10, 0) >= 3 || ITMTacas.Trofeu(10, 1) >= 3 || ITMTacas.Trofeu(10, 2) >= 3 || ITMTacas.Trofeu(10, 3) >= 3;
                case 27: return ITMConquistas.Feitas() >= 15;
            }
            return false;
        }

        // fim de cada corrida (antes da verificação)
        public static void FimCorrida(ITMResultado r)
        {
            if (r != null && r.Venceu && r.piloto == 17 && r.kart == "esp:chuveiro") ITMProgresso.Marcar("limpo_ok");
        }

        // liberta quem já cumpriu a condição (com aviso no ecrã)
        public static void Verificar()
        {
            foreach (int id in Ids)
            {
                if (ITMLoja.PilotoDesbloqueado(id) || !Cumprida(id)) continue;
                PlayerPrefs.SetInt("ITM_Comprado_P_" + id, 1);
                PlayerPrefs.Save();
                ITMAvisos.Mostrar("NOVO PILOTO!", ITMPersonagens.ITMElenco.Nomes[id] + " está desbloqueado", ITMUI.Amarelo);
            }
        }
    }
}
