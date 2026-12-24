// Nomes das personagens e criação (sempre a versão HD).
using UnityEngine;

namespace ITMPersonagens
{
    public static partial class ITMElenco
    {
        public static readonly string[] Nomes = { "Paulo", "Kuma", "Mecha Paulo", "Paulo Animatronic", "Paulo Golden Animatronic", "Dino", "Mecha Dino", "Indian Pride", "Team Dino Guy", "Team Magma Guy", "Mourão", "Jhonny B.", "Santos", "Magma", ".PNG Guy", "MJC", "Francesinha", "João o Sujo", "Vicente", "Santos Gym", "Hélder", "Espectro", "Cria do Rio", "Guna do Porto", "João o Limpo", "Mentelisa", "Dragão Azul", "Gavião", "Coxinha", "Paula", "Mei Vox", "Rui Turbo", "Mei Sakura", "Rui Retro",
            // REMAKE (18/12/2026): 5 bases novas (34–38) e 52 skins novas (39–90)
            "O Doutor", "Prepúcio Lopez", "Aurélio Supremo", "Francisco Moedas", "Yumi Hoshino", "Paulo de Gala", "Team Espectro Guy", "Cria Copa", "Guna São João", "Guna Inverno", "Kuma Sumo", "Kuma Panda", "Paulo Nightmare", "Dino Fóssil", "Mourão Pasteleiro", "Mourão Pai Natal", "Jhonny Finalista", "Jhonny Rockstar", "Santini Elegantini", "Magma Gelo", "Magma Diamante", ".JPG Guy", ".GIF Guy", "MJC Diretora", "MJC Bruxa", "Francesinha Vegetariana", "Francesinha no Prato", "João Pirata", "Vicente Golfista", "Vicente do Iate", "Hélder Surfista", "Hélder Alpinista", "Espectro de Luz", "Espectro Rubro", "Cria Carnaval", "Mentelisa Grito", "Mentelisa Pop Art", "Dragão Vermelho", "Dragão Esqueleto", "Gavião Polícia", "Gavião Ninja", "Pastel de Bacalhau", "Coxinha Brigadeiro", "Paula Graffiti", "Paula Basquetebolista", "Mei Halloween", "Rui Rali", "Doutor de Bata", "Doutor Praia", "Prepúcio Skater", "Prepúcio Mariachi", "Aurélio Imperador", "Aurélio Sombrio", "Francisco Cripto", "Francisco Natal", "Yumi Inverno", "Yumi Clube de Leitura",
            // 24/12/2026: 4 bases novas (91–94)
            "Makene", "Vaz.", "Tiago", "Dyaze Preso", "Vírus", "Dyaze Original", "Dyaze Deus da Morte" };
        public static readonly string[] Ficheiros = { "Paulo", "Kuma", "MechaPaulo", "PauloAnimatronic", "PauloGolden", "Dino", "MechaDino", "PauloIndianPride", "TeamDinoGuy", "TeamMagmaGuy", "Mourao", "JhonnyB", "Santos", "Magma", "PngGuy", "MJC", "Francesinha", "JoaoSujo", "Vicente", "SantosGym", "Helder", "Espectro", "CriaRio", "GunaPorto", "JoaoLimpo", "Mentelisa", "Dragao", "Gaviao", "Coxinha", "Paula", "MeiVox", "RuiTurbo", "MeiSakura", "RuiRetro",
            "ODoutor", "PrepucioLopez", "AurelioSupremo", "FranciscoMoedas", "YumiHoshino", "PauloGala", "TeamEspectroGuy", "CriaCopa", "GunaSaoJoao", "GunaInverno", "KumaSumo", "KumaPanda", "AnimatronicNatal", "DinoFossil", "MouraoPasteleiro", "MouraoPaiNatal", "JhonnyFinalista", "JhonnyRockstar", "SantosAfterHours", "MagmaGelo", "MagmaDiamante", "JpgGuy", "GifGuy", "MJCDiretora", "MJCBruxa", "FrancesinhaVeg", "FrancesinhaPrato", "JoaoPirata", "VicenteGolfista", "VicenteIate", "HelderSurfista", "HelderAlpinista", "EspectroLuz", "EspectroRubro", "CriaCarnaval", "MentelisaGrito", "MentelisaPop", "DragaoVermelho", "DragaoEsqueleto", "GaviaoPolicia", "GaviaoNinja", "PastelBacalhau", "CoxinhaDourada", "PaulaGraffiti", "PaulaBasket", "MeiHalloween", "RuiRali", "DoutorBata", "DoutorPraia", "PrepucioSkater", "PrepucioMariachi", "AurelioImperador", "AurelioSombrio", "FranciscoCripto", "FranciscoNatal", "YumiInverno", "YumiLeitura",
            "Makene", "Vaz", "Tiago", "DyazePreso", "Virus", "DyazeOriginal", "DyazeDeusDaMorte" };
        public static int Total { get { return Nomes.Length; } }

        // v0.9o: só há as PERSONAGENS HD (ITMElencoHD.cs, geradas por Ferramentas/personagens_hd.py). As versões antigas
        // saíram do jogo: ficam só em Ferramentas/personagens_base/ como ponto de partida do gerador das HD.
        public static bool HD { get { return true; } }

        public static GameObject Criar(int id)
        {
            ITMPele.Preparar(id);
            var hd = CriarHD(id) ?? CriarHD(0);
            ITMPele.Vestir(hd, id);
            if (hd != null) ITMJogo.ITMEstiloNovo.Contornar(hd, 0.006f);
            return hd;
        }
    }
}
