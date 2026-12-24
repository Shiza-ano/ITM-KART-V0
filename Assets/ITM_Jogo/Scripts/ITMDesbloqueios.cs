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
        public static readonly int[] Ids = { };   // V2.1: os outros passaram para o MODO HISTÓRIA · V2.1m: o João o Limpo é uma SKIN
        // do João o Sujo e passa a comprar-se com joias como as outras (o segredo do chuveiro dava-o de graça)

        // V2.1 MODO HISTÓRIA: os personagens já não se compram — cada um ganha-se na pista dele (só as skins se compram)
        public static bool Especial(int id)
        {
            int b, p;
            if (ITMHistoria.OndeGanha(id, out b, out p)) return true;
            if (id == ITMHistoria.DeusDaMorte) return true;   // só se ganha ao vencer o Reino do Espectro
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
            int hb, hp;
            if (ITMHistoria.OndeGanha(id, out hb, out hp))
                return "MODO HISTÓRIA · " + ITMHistoria.Biomas[hb].nome + " · " + ITMHistoria.Biomas[hb].pistas[hp].nome + (ITMHistoria.DueloBoss(hb, hp) ? ": vence o boss (3 rondas)" : ": ganha o duelo");
            int t = TacaDoBoss(id);
            if (t >= 0) return "vence o BOSS da " + ITMTacasAB.Lista[t].nome;
            switch (id)
            {
                case ITMHistoria.DeusDaMorte: return "MODO HISTÓRIA · vence o ESPECTRO no Reino dele";
                case 2: return "faz os 4 eventos de uma taça (antes do boss)";
                case 24: return "ganha uma corrida com o JOÃO O SUJO no kart CHUVEIRO";
                case 26: return "vence os 5 BOSSES das taças";
                case 27: return "faz 15 conquistas";
            }
            return "";
        }

        public static string Progresso(int id)
        {
            int hb, hp;
            if (ITMHistoria.OndeGanha(id, out hb, out hp)) return ITMHistoria.DueloBoss(hb, hp) ? "rondas " + ITMHistoria.Rondas(hb, hp) + "/3" : ITMHistoria.EstrelasPista(hb, hp) + "/6 ★ no mapa";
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
            int hb, hp;
            if (ITMHistoria.OndeGanha(id, out hb, out hp)) return ITMHistoria.PistaFeita(hb, hp);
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
            // V2.1m: o segredo do João o Limpo (ganhar com o Sujo no kart CHUVEIRO) foi desligado: o Limpo compra-se com joias
        }

        // liberta quem já cumpriu a condição (com aviso no ecrã)
        public static void Verificar()
        {
            // V2.1n: a ordem da história mudou — quem já tinha a pista feita recebe o personagem que ela dá agora
            // (ex.: a 1.ª pista do Porto passou a dar o Jhonny B.; a 2.ª da Riviera, o Kuma)
            for (int b = 0; b < ITMHistoria.Biomas.Length; b++)
                for (int p = 0; p < ITMHistoria.NPistas(b); p++)
                {
                    int id = ITMHistoria.Biomas[b].pistas[p].personagem;
                    if (id < 0 || ITMLoja.PilotoDesbloqueado(id) || !ITMHistoria.PistaFeita(b, p)) continue;
                    PlayerPrefs.SetInt("ITM_Comprado_P_" + id, 1); PlayerPrefs.Save();
                    ITMAvisos.Mostrar("NOVO PILOTO!", ITMPersonagens.ITMElenco.Nomes[id] + " juntou-se a ti (" + ITMHistoria.Biomas[b].nome + ")", ITMUI.Amarelo);
                }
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
