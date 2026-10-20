using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;

namespace ITMJogo
{
    // Classes e raridades das personagens. A grelha da escolha de piloto mostra-as
    // agrupadas por classe e, dentro de cada classe, da mais comum para a mais rara.
    // (Os números das personagens - os ids - não mudam, para não estragar escolhas e compras guardadas.)
    public static class ITMClasses
    {
        public enum Raridade { Comum, Raro, SuperRaro, Epico, Mitico, Lendario, Celestial }

        public static readonly string[] NomesClasse = { "CLASSE PAULO", "CLASSE DINO", "MALTA DO ITM", "MEMES", "RUA", "LENDAS" };
        public static readonly string[] NomesRaridade = { "COMUM", "RARO", "SUPER RARO", "ÉPICO", "MÍTICO", "LENDÁRIO", "CELESTIAL" };
        public static readonly string[] CoresRaridade = { "9AA3AD", "3CB44B", "2F6BEA", "9B4DFF", "E63946", "FFB000", "7FE7FF" };

        // por id de personagem (ver ITMElenco.Nomes): classe e raridade
        static readonly int[] classe =
        {
            0, 0, 0, 0, 0,      // Paulo, Paulo Judo, Mecha Paulo, Paulo Animatronic, Paulo Golden Animatronic
            1, 1, 0, 1, 1,      // Dino, Mecha Dino, Paulo Indian Pride, Team Dino Guy, Team Magma Guy
            2, 2, 2, 1, 3,      // Mourão, Jhonny B., Santos, Magma, .PNG Guy
            2, 3, 2, 2, 2,      // MJC, Francesinha, João o Sujo, Vicente, Santos Gym
            2, 5, 4, 4, 2,      // Hélder, Espectro, Cria do Rio, Guna do Porto, João o Limpo
            3, 5, 5, 3, 0,      // Mentelisa, Dragão Azul, Gavião, Coxinha, Paula
        };
        static readonly Raridade[] raridade =
        {
            Raridade.Comum, Raridade.Raro, Raridade.Epico, Raridade.SuperRaro, Raridade.Mitico,
            Raridade.Comum, Raridade.Epico, Raridade.Raro, Raridade.Raro, Raridade.Raro,
            Raridade.Comum, Raridade.Raro, Raridade.Comum, Raridade.Mitico, Raridade.SuperRaro,
            Raridade.Epico, Raridade.Epico, Raridade.Raro, Raridade.Comum, Raridade.SuperRaro,
            Raridade.Comum, Raridade.Lendario, Raridade.Raro, Raridade.Raro, Raridade.Celestial,
            Raridade.Mitico, Raridade.Lendario, Raridade.Lendario, Raridade.Epico, Raridade.SuperRaro,
        };

        public static int Classe(int id) { return id >= 0 && id < classe.Length ? classe[id] : 3; }
        public static Raridade RaridadeDe(int id) { return id >= 0 && id < raridade.Length ? raridade[id] : Raridade.Comum; }
        public static string NomeRaridade(int id) { return NomesRaridade[(int)RaridadeDe(id)]; }
        public static Color CorRaridade(int id) { return ITMUI.Hex(CoresRaridade[(int)RaridadeDe(id)]); }
        public static string NomeClasse(int id) { return NomesClasse[Classe(id)]; }

        static int[] ordem;
        static int[] indice;

        // ids pela ordem em que aparecem na grelha
        public static int[] Ordem
        {
            get
            {
                int total = ITMElenco.Total;
                if (ordem != null && ordem.Length == total) return ordem;
                var l = new List<int>();
                for (int i = 0; i < total; i++) l.Add(i);
                l.Sort((a, b) =>
                {
                    int c = Classe(a).CompareTo(Classe(b));
                    if (c != 0) return c;
                    c = RaridadeDe(a).CompareTo(RaridadeDe(b));
                    return c != 0 ? c : a.CompareTo(b);
                });
                ordem = l.ToArray();
                indice = new int[total];
                for (int k = 0; k < total; k++) indice[ordem[k]] = k;
                return ordem;
            }
        }

        // posição de um id na grelha
        public static int Posicao(int id)
        {
            var o = Ordem;
            return id >= 0 && id < indice.Length ? indice[id] : 0;
        }
    }
}
