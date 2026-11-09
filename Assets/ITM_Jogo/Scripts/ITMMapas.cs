using UnityEngine;

namespace ITMJogo
{
    // Mapas que aparecem no 3.º passo da escolha (todos livres nesta versão).
    public static class ITMMapas
    {
        public struct Mapa
        {
            public string cena, nome, descricao, foto;
            public bool emBreve, ab;
            public bool Disponivel { get { return !emBreve && !string.IsNullOrEmpty(cena) && Application.CanStreamedLevelBeLoaded(cena); } }
        }

        // v0.9n: os MAPAS A-B (3,5 km sempre a descer, de ponto A a ponto B) vêm primeiro; depois os circuitos de 3 voltas.
        // A DESCIDA DO TESTE passou a chamar-se MONTES VERDES. Com o estilo novo ligado aparece também o VALE DO TESTE.
        public static readonly Mapa[] AB =
        {
            new Mapa { cena = "ITM_Descida", nome = "MONTES VERDES", foto = "Mapas/montes_verdes", ab = true,
                       descricao = "Desfiladeiro de terra rosada em ziguezague, com tendas, torres de vigia e árvores fofas.\n<size=22>A-B · 3,5 km a descer</size>" },
            new Mapa { cena = "ITM_PortoAB", nome = "PORTO · RIBEIRA ABAIXO", foto = "Mapas/porto_ab", ab = true,
                       descricao = "Da Sé ao Douro: ruas de casas coloridas em escada, os Clérigos, as caves e os rabelos.\n<size=22>A-B · 3,5 km a descer</size>" },
            new Mapa { cena = "ITM_RioAB", nome = "RIO · MORRO ABAIXO", foto = "Mapas/rio_ab", ab = true,
                       descricao = "Do Cristo Redentor a Copacabana: ganchos na favela, mata e a reta da praia.\n<size=22>A-B · 3,5 km a descer</size>" },
            new Mapa { cena = "ITM_MonacoAB", nome = "MÓNACO · CORNICHE", foto = "Mapas/monaco_ab", ab = true,
                       descricao = "Estrada de falésia com ganchos apertados, moradias, um túnel e o porto dos iates.\n<size=22>A-B · 3,5 km a descer</size>" },
            new Mapa { cena = "ITM_CanyonAB", nome = "CANYON · DESFILADEIRO", foto = "Mapas/canyon_ab", ab = true,
                       descricao = "Rocha vermelha, curvas largas, mesas de pedra, cactos e o acampamento dos mineiros.\n<size=22>A-B · 3,5 km a descer</size>" },
        };
        static Mapa[] comTeste, todos;
        public static Mapa[] Lista
        {
            get
            {
                if (todos == null) { todos = new Mapa[AB.Length + Base.Length]; AB.CopyTo(todos, 0); Base.CopyTo(todos, AB.Length); }
                if (!ITMEstiloNovo.Ativo) return todos;
                if (comTeste == null) { comTeste = new Mapa[todos.Length + 1]; todos.CopyTo(comTeste, 0); comTeste[todos.Length] = ITMEstiloNovo.MapaTeste(); }
                return comTeste;
            }
        }

        // mapas de um modo: A-B (corrida, contra-relógio, apanha-fruta, taças) ou circuitos (3 voltas)
        public static System.Collections.Generic.List<int> DoModo(bool ab)
        {
            var l = new System.Collections.Generic.List<int>();
            var lista = Lista;
            for (int i = 0; i < lista.Length; i++) if (lista[i].ab == ab && !string.IsNullOrEmpty(lista[i].cena) && lista[i].cena != "ITM_TesteToon") l.Add(i);
            return l;
        }

        public static bool EAB(string cena) { foreach (var m in AB) if (m.cena == cena) return true; return false; }

        static readonly Mapa[] Base =
        {
            new Mapa { cena = "ITM_Favela", nome = "RIO DE JANEIRO", foto = "Mapas/favela",
                       descricao = "A favela de um lado, Copacabana do outro: morro, calçadão e praia.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Colgaia", nome = "COLÉGIO DE GAIA", foto = "Mapas/colgaia",
                       descricao = "O pátio, o campo e a pista de atletismo.\n<size=22>3 voltas · 4 bots</size>" },
            new Mapa { cena = "ITM_Porto", nome = "PORTO", foto = "Mapas/porto",
                       descricao = "Jardim do Morro, ponte e Ribeira.\n<size=22>3 voltas · 4 bots · subidas</size>" },
            new Mapa { cena = "ITM_Pizzaria", nome = "PIZZARIA ABANDONADA", foto = "Mapas/pizzaria",
                       descricao = "Ninguém volta depois do fecho...\n<size=22>3 voltas · 4 bots</size>" },
            new Mapa { cena = "ITM_Arena", nome = "NEO QUÍMICA ARENA", foto = "Mapas/arena",
                       descricao = "À volta do relvado do estádio e pelas ruas de São Paulo.\n<size=22>3 voltas · 4 bots · turbos</size>" },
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
            new Mapa { cena = "ITM_Escritorio", nome = "ESCRITÓRIO", foto = "Mapas/escritorio",
                       descricao = "Os karts são brinquedos: pista laranja pelo chão e por cima da secretária.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Nuvens", nome = "CIDADE DAS NUVENS", foto = "Mapas/nuvens",
                       descricao = "Ilhas voadoras e ventiladores gigantes. Sem muros: quem sai, cai!\n<size=22>3 voltas · 4 bots · turbos</size>" },
        };

        public static int Indice(string cena)
        {
            for (int i = 0; i < Lista.Length; i++) if (Lista[i].cena == cena) return i;
            return 0;
        }
    }
}
