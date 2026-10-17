using UnityEngine;

namespace ITMJogo
{
    // Mapas que aparecem no 3.º passo da escolha (todos livres nesta versão).
    public static class ITMMapas
    {
        public struct Mapa
        {
            public string cena, nome, descricao, foto;
            public bool emBreve;
            public bool Disponivel { get { return !emBreve && !string.IsNullOrEmpty(cena) && Application.CanStreamedLevelBeLoaded(cena); } }
        }

        public static readonly Mapa[] Lista =
        {
            new Mapa { cena = "ITM_Favela", nome = "FAVELA DO RIO", foto = "Mapas/favela",
                       descricao = "Sobe o morro, passa nos becos e desce a abrir.\n<size=22>3 voltas · 4 bots · saltos</size>" },
            new Mapa { cena = "ITM_Colgaia", nome = "COLÉGIO DE GAIA", foto = "Mapas/colgaia",
                       descricao = "O pátio, o campo e a pista de atletismo.\n<size=22>3 voltas · 4 bots</size>" },
            new Mapa { cena = "ITM_Porto", nome = "PORTO", foto = "Mapas/porto",
                       descricao = "Jardim do Morro, ponte e Ribeira.\n<size=22>3 voltas · 4 bots · subidas</size>" },
            new Mapa { cena = "ITM_Pizzaria", nome = "PIZZARIA ABANDONADA", foto = "Mapas/pizzaria",
                       descricao = "Ninguém volta depois do fecho...\n<size=22>3 voltas · 4 bots</size>" },
        };

        public static int Indice(string cena)
        {
            for (int i = 0; i < Lista.Length; i++) if (Lista[i].cena == cena) return i;
            return 0;
        }
    }
}
