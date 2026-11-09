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

        // v0.8 teste: com o estilo novo ligado (CTRL+SHIFT+ALT+G) aparece também o mapa VALE DO TESTE
        // v0.9h fase de teste: a DESCIDA DO TESTE (ponto A -> B, 3 km) aparece sempre, em primeiro
        static Mapa[] comTeste, comDescida;
        static readonly Mapa Descida = new Mapa
        {
            cena = "ITM_Descida", nome = "DESCIDA DO TESTE", foto = "Mapas/teste_toon",
            descricao = "TESTE · de ponto A a ponto B: 3,5 km sempre a descer a montanha, estrada enorme e saltos.\n<size=22>1 volta · meta lá em baixo</size>"
        };
        public static Mapa[] Lista
        {
            get
            {
                if (comDescida == null) { comDescida = new Mapa[Base.Length + 1]; comDescida[0] = Descida; Base.CopyTo(comDescida, 1); }
                if (!ITMEstiloNovo.Ativo) return comDescida;
                if (comTeste == null) { comTeste = new Mapa[comDescida.Length + 1]; comDescida.CopyTo(comTeste, 0); comTeste[comDescida.Length] = ITMEstiloNovo.MapaTeste(); }
                return comTeste;
            }
        }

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
