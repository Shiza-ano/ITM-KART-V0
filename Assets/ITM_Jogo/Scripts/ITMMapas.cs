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
            new Mapa { cena = "ITM_EspectroAB", nome = "QUEDA DO ESPECTRO", foto = "Mapas/espectro_ab", ab = true,
                       descricao = "Do altar à cratera: espiral pela torre em ruínas, mina de cristais, fenda de lava e curvas inclinadas.\n<size=22>A-B · 3,5 km a descer · a corrida do boss Espectro</size>" },
            // REMAKE (18/12/2026): mapas A-B novos
            new Mapa { cena = "ITM_Evereste", nome = "MONTE EVERESTE", foto = "Mapas/evereste_ab", ab = true,
                       descricao = "Do cume com as bandeiras de oração, pela cascata de gelo do Khumbu e as escadas sobre as fendas, até ao acampamento base.\n<size=22>A-B · 3,5 km a descer</size>" },
            new Mapa { cena = "ITM_Minhocao", nome = "SÃO PAULO · MINHOCÃO", foto = "Mapas/minhocao_ab", ab = true,
                       descricao = "O elevado à noite, a descida da Consolação e o centro: grafitis, o Copan e o Theatro Municipal.\n<size=22>A-B · 3,5 km a descer</size>" },
            new Mapa { cena = "ITM_Reentrada", nome = "GALACTIC WAR · REENTRADA", foto = "Mapas/reentrada_ab", ab = true,
                       descricao = "Sai do hangar da nave, atravessa a atmosfera em chamas e aterra num planeta de cristais.\n<size=22>A-B · 3,5 km a descer</size>" },
            new Mapa { cena = "ITM_Autodestruicao", nome = "BASE MECHA · AUTODESTRUIÇÃO", foto = "Mapas/autodestruicao_ab", ab = true,
                       descricao = "A base vai explodir: alarmes, incêndios e corredores até ao foguetão de fuga.\n<size=22>A-B · 3,5 km a descer</size>" },
            new Mapa { cena = "ITM_RioLava", nome = "DINO vs MAGMA · RIO DE LAVA", foto = "Mapas/rio_lava_ab", ab = true,
                       descricao = "Da cratera do vulcão, por rios de lava e pontes de pedra, até ao acampamento Dino.\n<size=22>A-B · 3,5 km a descer</size>" },
            // REMAKE (25/12/2026): os 9 mapas que faltavam na história (este e 8 em baixo)
            new Mapa { cena = "ITM_GrutaGelo", nome = "GRUTA DE GELO", foto = "Mapas/gruta_gelo_ab", ab = true,
                       descricao = "Por dentro da montanha: túneis de gelo, salões com colunas, cristais roxos e o Dragão Azul lá no fundo.\n<size=22>A-B · 3,5 km a descer</size>" },
        };
        static Mapa[] todos;
        public static Mapa[] Lista
        {
            get
            {
                if (todos == null)
                {
                    // 25/12: pela ordem do MODO HISTÓRIA (capítulo a capítulo); os que não entram na história ficam no fim
                    var l = new System.Collections.Generic.List<Mapa>(AB); l.AddRange(Base); var o = new System.Collections.Generic.List<Mapa>();
                    foreach (var b in ITMHistoria.Plano) foreach (var p in b.pistas) { int i = l.FindIndex(m => m.cena == p.cena); if (i >= 0) { o.Add(l[i]); l.RemoveAt(i); } }
                    o.AddRange(l); todos = o.ToArray();
                }
                return todos;
            }
        }

        // capítulo da história onde o mapa entra (0..6; -1 = extra) e o lugar dele no capítulo
        public static int Capitulo(string cena, out int lugar, out int total)
        {
            for (int b = 0; b < ITMHistoria.Plano.Length; b++)
            {
                lugar = 0; total = 0; bool aqui = false;
                foreach (var p in ITMHistoria.Plano[b].pistas) { if (System.Array.FindIndex(Lista, m => m.cena == p.cena) < 0) continue; total++; if (p.cena == cena) { lugar = total; aqui = true; } }
                if (aqui) return b;
            }
            lugar = 0; total = 0; foreach (var m in Lista) { bool na = false; foreach (var b in ITMHistoria.Plano) foreach (var p in b.pistas) if (p.cena == m.cena) na = true; if (na) continue; total++; if (m.cena == cena) lugar = total; }
            return -1;
        }
        public static System.Collections.Generic.List<int> Todos() { var l = new System.Collections.Generic.List<int>(); for (int i = 0; i < Lista.Length; i++) if (!string.IsNullOrEmpty(Lista[i].cena)) l.Add(i); return l; }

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
                       descricao = "O corredor do Setor D, o pátio, o pavilhão e o campo.\n<size=22>3 voltas · 4 bots</size>" },
            new Mapa { cena = "ITM_Porto", nome = "PORTO", foto = "Mapas/porto",
                       descricao = "Jardim do Morro, ponte e Ribeira.\n<size=22>3 voltas · 4 bots · subidas</size>" },
            new Mapa { cena = "ITM_Pizzaria", nome = "PIZZARIA ABANDONADA", foto = "Mapas/pizzaria",
                       descricao = "A sala de festas, a enseada do pirata, os corredores e o gabinete do segurança.\n<size=22>3 voltas · 4 bots</size>" },
            new Mapa { cena = "ITM_Arena", nome = "NEO QUÍMICA ARENA", foto = "Mapas/arena",
                       descricao = "À volta do relvado do estádio e pelas ruas de São Paulo.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Monaco", nome = "MÓNACO", foto = "Mapas/monaco",
                       descricao = "A ordem do circuito a sério: Sainte-Dévote, Casino, gancho, túnel, piscina e Rascasse.\n<size=22>3 voltas · 4 bots · turbos</size>" },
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
            new Mapa { cena = "ITM_MechaEspectro", nome = "MECHA vs ESPECTRO", foto = "Mapas/mecha_espectro",
                       descricao = "Dois mundos rasgados ao meio: a cidade destruída dos Mechas e o reino do Espectro, com uma fenda de lava entre os dois.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_CavesGaia", nome = "RIBEIRA DE GAIA", foto = "Mapas/caves_gaia",
                       descricao = "O cais com esplanadas e rabelos, as caves, as casas coloridas e o Porto do outro lado do Douro.\n<size=22>3 voltas · 4 bots · turbos</size>" },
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
            new Mapa { cena = "ITM_Aeroporto", nome = "AEROPORTO", foto = "Mapas/aeroporto",
                       descricao = "A pista de descolagem, os aviões nas mangas e a aerogare por dentro: check-in, tapetes e portas de embarque.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Sambodromo", nome = "SAMBÓDROMO", foto = "Mapas/sambodromo",
                       descricao = "A avenida com as bancadas cheias, os carros alegóricos, o arco da apoteose e as ruas do morro.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_LagoGelado", nome = "LAGO GELADO", foto = "Mapas/lago_gelado",
                       descricao = "À noite em cima do gelo: cabanas de pesca, navios presos, patinadores e a aurora boreal.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_Degelo", nome = "O DEGELO", foto = "Mapas/degelo",
                       descricao = "A Lapónia a derreter: rios de água, placas a boiar, casas a afundar-se e lava a rebentar por baixo.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_PortoRuinas", nome = "PORTO EM RUÍNAS", foto = "Mapas/porto_ruinas",
                       descricao = "O mesmo Porto, depois do ataque: casas abertas ao meio, a Sé partida e fogo nas janelas.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_PaulistaRuinas", nome = "PAULISTA EM RUÍNAS", foto = "Mapas/paulista_ruinas",
                       descricao = "A avenida rasgada por veios de lava, prédios sem paredes e o MASP no meio dos destroços.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_ColegioRuinas", nome = "COLÉGIO EM RUÍNAS", foto = "Mapas/colegio_ruinas",
                       descricao = "O Setor D sem telhado, o pátio com cubos do Vírus a flutuar e nenhuma aula marcada.\n<size=22>3 voltas · 4 bots · turbos</size>" },
            new Mapa { cena = "ITM_PortoSeguro", nome = "PORTO SEGURO", foto = "Mapas/porto_seguro",
                       descricao = "A parte calma da base: jardins, bancas, fonte e a malta já libertada. A guerra vê-se pelas janelas.\n<size=22>3 voltas · 4 bots · turbos</size>" },
        };

        public static int Indice(string cena)
        {
            for (int i = 0; i < Lista.Length; i++) if (Lista[i].cena == cena) return i;
            return 0;
        }
    }
}
