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
                       descricao = "Sobe o morro, passa nos becos e desce a abrir.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Colgaia", nome = "COLÉGIO DE GAIA", foto = "Mapas/colgaia",
                       descricao = "O pátio, o campo e a pista de atletismo.\n<size=22>3 voltas · 4 bots</size>" },
            new Mapa { cena = "ITM_Porto", nome = "PORTO", foto = "Mapas/porto",
                       descricao = "Jardim do Morro, ponte e Ribeira.\n<size=22>3 voltas · 4 bots · subidas</size>" },
            new Mapa { cena = "ITM_Pizzaria", nome = "PIZZARIA ABANDONADA", foto = "Mapas/pizzaria",
                       descricao = "Ninguém volta depois do fecho...\n<size=22>3 voltas · 4 bots</size>" },
            new Mapa { cena = "ITM_Arena", nome = "NEO QUÍMICA ARENA", foto = "Mapas/arena",
                       descricao = "À volta do relvado do estádio e pelas ruas de São Paulo.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Toquio", nome = "TÓQUIO", foto = "Mapas/toquio",
                       descricao = "Néon, arranha-céus e uma via rápida suspensa.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Jurassico", nome = "JURÁSSICO", foto = "Mapas/jurassico",
                       descricao = "Selva, vulcão e dinossauros a ver a corrida.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Monaco", nome = "MÓNACO", foto = "Mapas/monaco",
                       descricao = "Porto, iates, túnel e o gancho mais apertado.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Galactico", nome = "GALACTIC WAR", foto = "Mapas/galactico",
                       descricao = "Base espacial, naves e planetas no céu.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Submerso", nome = "SUBMERSO", foto = "Mapas/submerso",
                       descricao = "Corrida no fundo do mar entre corais e medusas.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Natal", nome = "NEVE DE NATAL", foto = "Mapas/natal",
                       descricao = "Aldeia na neve, presentes e a árvore gigante.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Canyon", nome = "CANYON", foto = "Mapas/canyon",
                       descricao = "Mesas de pedra vermelha e um arco natural.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Pantano", nome = "PÂNTANO", foto = "Mapas/pantano",
                       descricao = "Pontes de madeira por cima da água e pirilampos.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Vulcao", nome = "ILHA VULCÂNICA", foto = "Mapas/vulcao",
                       descricao = "À volta da ilha, com lava a escorrer do vulcão.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Aeroporto", nome = "AEROPORTO", foto = "Mapas/aeroporto",
                       descricao = "Acelera na pista de aterragem entre aviões.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Fabrica", nome = "FÁBRICA DE BRINQUEDOS", foto = "Mapas/fabrica",
                       descricao = "Brinquedos gigantes e uma nave da fábrica.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Oeste", nome = "VELHO OESTE", foto = "Mapas/oeste",
                       descricao = "Saloons, catos e poeira no deserto.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Egito", nome = "EGITO ANTIGO", foto = "Mapas/egito",
                       descricao = "Pirâmides, esfinge e o Nilo ao lado.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Medieval", nome = "FEIRA MEDIEVAL", foto = "Mapas/medieval",
                       descricao = "Castelo, tendas e bandeiras da feira.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Parque", nome = "PARQUE DE DIVERSÕES", foto = "Mapas/parque",
                       descricao = "Roda gigante, carrossel e montanha-russa.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Escritorio", nome = "ESCRITÓRIO", foto = "Mapas/escritorio",
                       descricao = "Os karts são brinquedos: pista laranja pelo chão e por cima da secretária.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Nuvens", nome = "CIDADE DAS NUVENS", foto = "Mapas/nuvens",
                       descricao = "Ilhas voadoras e ventiladores gigantes. Sem muros: quem sai, cai!\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Castelo", nome = "CASTELO ASSOMBRADO", foto = "Mapas/castelo",
                       descricao = "Cemitério, abóboras e fantasmas à volta do castelo.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Roma", nome = "ROMA ANTIGA", foto = "Mapas/roma",
                       descricao = "Coliseu, aqueduto, templos e o arco do triunfo.\n<size=22>3 voltas · 4 bots · turbos</size>" },
        };

        public static int Indice(string cena)
        {
            for (int i = 0; i < Lista.Length; i++) if (Lista[i].cena == cena) return i;
            return 0;
        }
    }
}
