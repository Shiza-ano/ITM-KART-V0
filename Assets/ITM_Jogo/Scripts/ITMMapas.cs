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
                       descricao = "Morros coloridos, cascata e o Cristo a ver tudo.\n<size=22>3 voltas contra 3 bots</size>" },
            new Mapa { cena = "MainScene", nome = "OVAL CLÁSSICO", foto = "Mapas/oval",
                       descricao = "A pista original do Karting.\n<size=22>Contra-relógio pelos checkpoints</size>" },
            new Mapa { nome = "COLÉGIO COLGAIA", emBreve = true, descricao = "A escola ao longo das épocas.\n<size=22>Em breve</size>" },
            new Mapa { nome = "MODO PESADELO", emBreve = true, descricao = "Cinco noites com o Paulo...\n<size=22>Em breve</size>" },
        };

        public static int Indice(string cena)
        {
            for (int i = 0; i < Lista.Length; i++) if (Lista[i].cena == cena) return i;
            return 0;
        }
    }
}
