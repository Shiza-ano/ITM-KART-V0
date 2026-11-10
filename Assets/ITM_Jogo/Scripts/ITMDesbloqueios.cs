using UnityEngine;

namespace ITMJogo
{
    // v0.9o PILOTOS QUE NÃO SE COMPRAM (ganham-se a jogar; a carta mostra como). Saíram as 11 taças antigas e o Modo
    // Pesadelo passou a ser só de ADM, por isso o Paulo Animatronic e o Paulo Golden passaram a comprar-se.
    //  - os 5 BOSSES das taças A-B juntam-se a ti quando os vences: Coxinha, Francesinha, Dino, Magma, Espectro;
    //  - Mecha Paulo: faz os 4 eventos de uma taça · João o Limpo: ganha com o João o Sujo no kart CHUVEIRO ·
    //    Dragão Azul: vence os 5 bosses · Gavião: faz 15 conquistas.
    // Quando a condição é cumprida, a personagem fica liberada para sempre (ITM_Comprado_P_<id>).
    public static class ITMDesbloqueios
    {
        //                                   Mecha P., Dino, Magma, Francesinha, Espectro, J. Limpo, Dragão, Gavião, Coxinha
        public static readonly int[] Ids = { 2, 5, 13, 16, 21, 24, 26, 27, 28 };

        public static bool Especial(int id)
        {
            foreach (int i in Ids) if (i == id) return true;
            return false;
        }

        static int TacaDoBoss(int id)
        {
            for (int t = 0; t < ITMTacasAB.Lista.Length; t++) if (ITMTacasAB.Lista[t].piloto == id) return t;
            return -1;
        }

        public static string Condicao(int id)
        {
            int t = TacaDoBoss(id);
            if (t >= 0) return "vence o BOSS da " + ITMTacasAB.Lista[t].nome;
            switch (id)
            {
                case 2: return "faz os 4 eventos de uma taça (antes do boss)";
                case 24: return "ganha uma corrida com o JOÃO O SUJO no kart CHUVEIRO";
                case 26: return "vence os 5 BOSSES das taças";
                case 27: return "faz 15 conquistas";
            }
            return "";
        }

        public static string Progresso(int id)
        {
            switch (id)
            {
                case 26: return ITMTacasAB.BossesVencidos() + "/" + ITMTacasAB.Lista.Length;
                case 27: return Mathf.Min(15, ITMConquistas.Feitas()) + "/15";
            }
            return "";
        }

        public static string Texto(int id)
        {
            string p = Progresso(id);
            return Condicao(id) + (p.Length > 0 ? " (" + p + ")" : "");
        }

        public static bool Cumprida(int id)
        {
            int t = TacaDoBoss(id);
            if (t >= 0) return ITMTacasAB.Feito(t, 4);
            switch (id)
            {
                case 2: return ITMTacasAB.TacaQuaseFeita();
                case 24: return ITMProgresso.Flag("limpo_ok");
                case 26: return ITMTacasAB.BossesVencidos() >= ITMTacasAB.Lista.Length;
                case 27: return ITMConquistas.Feitas() >= 15;
            }
            return false;
        }

        // fim de cada corrida (antes da verificação)
        public static void FimCorrida(ITMResultado r)
        {
            if (r != null && r.Venceu && r.piloto == 17 && (r.kart == "esp:chuveiro" || ITMGaragemTeste.IdKart(ITMGaragemTeste.KartAtual()) == "chuveiro")) ITMProgresso.Marcar("limpo_ok");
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
