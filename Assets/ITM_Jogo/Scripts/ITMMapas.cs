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
            public bool Existe { get { return !emBreve && !string.IsNullOrEmpty(cena) && Application.CanStreamedLevelBeLoaded(cena); } }
            // V2.1: no free play um mapa só abre quando chegas à pista dele no MODO HISTÓRIA
            public bool Disponivel { get { return Existe && ITMHistoria.MapaAberto(cena); } }
        }

        // v0.9n: os MAPAS A-B (3,5 km sempre a descer, de ponto A a ponto B) vêm primeiro; depois os circuitos de 3 voltas.
        // A DESCIDA DO TESTE passou a chamar-se MONTES VERDES. 
        // v0.9o: pela ordem das taças (Rio, Porto, Açores, Canyon, Mónaco). Os MONTES VERDES passaram a ser os AÇORES ·
        // SETE CIDADES (crateras verdes com as duas lagoas, hortênsias azuis, muros de pedra e vacas).
        public static readonly Mapa[] AB =
        {
            new Mapa { cena = "ITM_RioAB", nome = "RIO · MORRO ABAIXO", foto = "Mapas/rio_ab", ab = true,
                       descricao = "Do Cristo Redentor a Copacabana: ganchos na favela, mata e a reta da praia.\n<size=22>A-B · 3,5 km a descer</size>" },
            new Mapa { cena = "ITM_PortoAB", nome = "PORTO · RIBEIRA ABAIXO", foto = "Mapas/porto_ab", ab = true,
                       descricao = "Da Sé ao Douro: ruas de casas coloridas em escada, os Clérigos, as caves e os rabelos.\n<size=22>A-B · 3,5 km a descer</size>" },
            new Mapa { cena = "ITM_Descida", nome = "AÇORES · SETE CIDADES", foto = "Mapas/montes_verdes", ab = true,
                       descricao = "Crateras verdes, a Lagoa Azul e a Lagoa Verde, hortênsias, muros de pedra e vacas a pastar.\n<size=22>A-B · 3,5 km a descer</size>" },
            new Mapa { cena = "ITM_CanyonAB", nome = "CANYON · DESFILADEIRO", foto = "Mapas/canyon_ab", ab = true,
                       descricao = "Rocha vermelha, curvas largas, mesas de pedra, cactos e o acampamento dos mineiros.\n<size=22>A-B · 3,5 km a descer</size>" },
            new Mapa { cena = "ITM_MonacoAB", nome = "MÓNACO · CORNICHE", foto = "Mapas/monaco_ab", ab = true,
                       descricao = "Estrada de falésia com ganchos apertados, moradias, um túnel e o porto dos iates.\n<size=22>A-B · 3,5 km a descer</size>" },
            new Mapa { cena = "ITM_EspectroAB", nome = "QUEDA DO ESPECTRO", foto = "Mapas/espectro_ab", ab = true,
                       descricao = "Do altar à cratera: espiral pela torre em ruínas, mina de cristais, fenda de lava e curvas inclinadas.\n<size=22>A-B · 3,5 km a descer · a corrida do boss Espectro</size>" },
            // REMAKE (18/12/2026): mapas A-B novos
            new Mapa { cena = "ITM_TemploAura", nome = "TEMPLO DA AURA", foto = "Mapas/templo_aura_ab", ab = true,
                       descricao = "Do templo no céu, por portões dourados, pontes de pedra e um mar de nuvens.\n<size=22>A-B · 3,5 km a descer</size>" },
            new Mapa { cena = "ITM_Evereste", nome = "MONTE EVERESTE", foto = "Mapas/evereste_ab", ab = true,
                       descricao = "Do cume com as bandeiras de oração, pela cascata de gelo do Khumbu e as escadas sobre as fendas, até ao acampamento base.\n<size=22>A-B · 3,5 km a descer</size>" },
            new Mapa { cena = "ITM_Minhocao", nome = "SÃO PAULO · MINHOCÃO", foto = "Mapas/minhocao_ab", ab = true,
                       descricao = "O elevado à noite, a descida da Consolação e o centro: grafitis, o Copan e o Theatro Municipal.\n<size=22>A-B · 3,5 km a descer</size>" },
            new Mapa { cena = "ITM_FugaAulas", nome = "COLÉGIO DE GAIA · EXPOCOLGAIA", foto = "Mapas/fuga_aulas_ab", ab = true,
                       descricao = "A Expo abriu: parte do stand do ITM (Dino ou Magma?) e desce pela feira dos cursos até ao arco da meta.\n<size=22>A-B · 3,5 km a descer</size>" },
            new Mapa { cena = "ITM_Reentrada", nome = "GALACTIC WAR · REENTRADA", foto = "Mapas/reentrada_ab", ab = true,
                       descricao = "Sai do hangar da nave, atravessa a atmosfera em chamas e aterra num planeta de cristais.\n<size=22>A-B · 3,5 km a descer</size>" },
            new Mapa { cena = "ITM_Autodestruicao", nome = "BASE MECHA · AUTODESTRUIÇÃO", foto = "Mapas/autodestruicao_ab", ab = true,
                       descricao = "A base vai explodir: alarmes, incêndios e corredores até ao foguetão de fuga.\n<size=22>A-B · 3,5 km a descer</size>" },
            new Mapa { cena = "ITM_RioLava", nome = "DINO vs MAGMA · RIO DE LAVA", foto = "Mapas/rio_lava_ab", ab = true,
                       descricao = "Da cratera do vulcão, por rios de lava e pontes de pedra, até ao acampamento Dino.\n<size=22>A-B · 3,5 km a descer</size>" },
        };
        static Mapa[] todos;
        public static Mapa[] Lista
        {
            get
            {
                if (todos == null) { todos = new Mapa[AB.Length + Base.Length]; AB.CopyTo(todos, 0); Base.CopyTo(todos, AB.Length); }
                return todos;
            }
        }

        // mapas de um modo: A-B (corrida, contra-relógio, apanha-fruta, taças) ou circuitos (3 voltas)
        public static System.Collections.Generic.List<int> DoModo(bool ab)
        {
            var l = new System.Collections.Generic.List<int>();
            var lista = Lista;
            for (int i = 0; i < lista.Length; i++) if (lista[i].ab == ab && !string.IsNullOrEmpty(lista[i].cena)) l.Add(i);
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
            new Mapa { cena = "ITM_Natal", nome = "LAPÓNIA · ROVANIEMI", foto = "Mapas/natal",
                       descricao = "A Aldeia do Pai Natal no Círculo Polar Ártico: aurora boreal, renas, huskies e iglus de vidro.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Canyon", nome = "CANYON", foto = "Mapas/canyon",
                       descricao = "Mesas de pedra vermelha e um arco natural.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Batalha", nome = "DINO vs MAGMA", foto = "Mapas/batalha",
                       descricao = "O campo de batalha: a selva e o forte do Dino, as terras queimadas e o vulcão do Magma, e a terra de ninguém no meio.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Mecha", nome = "BASE MECHA", foto = "Mapas/mecha",
                       descricao = "Dentro do quartel: o Mecha Paulo e o Mecha Dino gigantes à volta da mesa holográfica a planear a queda do Magma e do Espectro. Chicanes, passadiço e ganchos.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Espectro", nome = "REINO DO ESPECTRO", foto = "Mapas/espectro",
                       descricao = "O mundo das sombras: cemitério dos pilotos, catedral de obsidiana, ponte de correntes sobre o abismo, salão dos espelhos e cristais. Dois Espectros gigantes estão a ver...\n<size=22>3 voltas · 4 bots · turbos</size>" },

            // REMAKE (18/12/2026): mapas novos
            new Mapa { cena = "ITM_CavesGaia", nome = "GAIA · CAVES DO VINHO", foto = "Mapas/caves_gaia",
                       descricao = "Adegas com corredores de pipas, o cais com os rabelos, vinhas em socalcos e o Porto do outro lado do Douro.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_NeoPorto", nome = "NEO-PORTO 2077", foto = "Mapas/neo_porto",
                       descricao = "A Ribeira em 2077: néon, chuva e hologramas. A Ponte Luiz I tem dois tabuleiros e passas pelos dois.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_ClubeLiteratura", nome = "CLUBE DE LITERATURA", foto = "Mapas/clube_literatura",
                       descricao = "Uma escola japonesa: corredor dos cacifos, biblioteca, pátio das cerejeiras e as casas do bairro.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_BolsaCripto", nome = "BOLSA CRIPTO", foto = "Mapas/bolsa_cripto",
                       descricao = "O salão da bolsa com os gráficos a subir e a descer, arranha-céus de vidro e moedas gigantes.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Hospital", nome = "HOSPITAL DO DOUTOR", foto = "Mapas/hospital",
                       descricao = "Corredores com macas, a sala de raio-X onde se vê o esqueleto, ambulâncias e o heliporto.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Paulista", nome = "SÃO PAULO · AVENIDA PAULISTA", foto = "Mapas/paulista",
                       descricao = "À noite, com garoa: o vão livre do MASP, os prédios iluminados, as antenas, o Trianon e os motoboys.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_25Marco", nome = "SÃO PAULO · 25 DE MARÇO", foto = "Mapas/vinte_cinco_marco",
                       descricao = "O mercado mais cheio do Brasil: bancas de todas as cores, multidão, lojas e o Mercadão.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Liberdade", nome = "SÃO PAULO · LIBERDADE", foto = "Mapas/liberdade",
                       descricao = "O bairro japonês ao pôr do sol: lanternas vermelhas, toriis no viaduto e lojas com letreiros.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Ponte25", nome = "LISBOA · PONTE 25 DE ABRIL", foto = "Mapas/ponte25",
                       descricao = "Corres por cima do tabuleiro da ponte e passas por baixo dela. O Cristo Rei, o Tejo e Belém.\n<size=22>3 voltas · 4 bots · turbos</size>" },
        };

        public static int Indice(string cena)
        {
            for (int i = 0; i < Lista.Length; i++) if (Lista[i].cena == cena) return i;
            return 0;
        }
    }
}
