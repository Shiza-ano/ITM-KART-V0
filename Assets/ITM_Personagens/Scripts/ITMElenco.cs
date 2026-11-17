// Nomes das personagens e criação (sempre a versão HD).
using UnityEngine;

namespace ITMPersonagens
{
    public static partial class ITMElenco
    {
        public static readonly string[] Nomes = { "Paulo", "Paulo Judo", "Mecha Paulo", "Paulo Animatronic", "Paulo Golden Animatronic", "Dino", "Mecha Dino", "Indian Pride", "Team Dino Guy", "Team Magma Guy", "Mourão", "Jhonny B.", "Santos", "Magma", ".PNG Guy", "MJC", "Francesinha", "João o Sujo", "Vicente", "Santos Gym", "Hélder", "Espectro", "Cria do Rio", "Guna do Porto", "João o Limpo", "Mentelisa", "Dragão Azul", "Gavião", "Coxinha", "Paula", "Mei Vox", "Rui Turbo", "Mei Sakura", "Rui Retro" };
        public static readonly string[] Ficheiros = { "Paulo", "PauloJudo", "MechaPaulo", "PauloAnimatronic", "PauloGolden", "Dino", "MechaDino", "PauloIndianPride", "TeamDinoGuy", "TeamMagmaGuy", "Mourao", "JhonnyB", "Santos", "Magma", "PngGuy", "MJC", "Francesinha", "JoaoSujo", "Vicente", "SantosGym", "Helder", "Espectro", "CriaRio", "GunaPorto", "JoaoLimpo", "Mentelisa", "Dragao", "Gaviao", "Coxinha", "Paula", "MeiVox", "RuiTurbo", "MeiSakura", "RuiRetro" };
        public static int Total { get { return Nomes.Length; } }

        // v0.9o: só há as PERSONAGENS HD (ITMElencoHD.cs, geradas por Ferramentas/personagens_hd.py). As versões antigas
        // saíram do jogo: ficam só em Ferramentas/personagens_base/ como ponto de partida do gerador das HD.
        public static bool HD { get { return true; } }

        public static GameObject Criar(int id)
        {
            // v0.9t: teste do estilo Kenney (5 personagens, CTRL+SHIFT+ALT+N)
            if (ITMJogo.ITMKenney.Ligado && ITMJogo.ITMKenney.Tem(id))
            {
                var kn = ITMJogo.ITMKenney.Criar(id);
                if (kn != null) { ITMJogo.ITMEstiloNovo.Contornar(kn, 0.006f); return kn; }
            }
            var hd = CriarHD(id) ?? CriarHD(0);
            if (hd != null) ITMJogo.ITMEstiloNovo.Contornar(hd, 0.006f);
            return hd;
        }
    }
}
