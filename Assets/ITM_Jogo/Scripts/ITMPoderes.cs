using UnityEngine;

namespace ITMJogo
{
    // v0.9i FASE DE TESTE · PODER ÚNICO POR PILOTO (só nos mapas de ponto A a ponto B, como a DESCIDA DO TESTE):
    // não há caixas; cada piloto tem SEMPRE o mesmo poder, que volta a carregar uns segundos depois de o usar.
    // (Os bots ainda não sabem que piloto levam: ficam com um poder fixo cada um.)
    public static class ITMPoderes
    {
        public static bool Ativo { get { return ITMPista.Atual != null && ITMPista.Atual.fimIdx > 0; } }

        // poder de cada personagem (pela ordem de ITMElenco: 0 Paulo, 1 Paulo Judo, 2 Mecha Paulo, ...)
        static readonly ITMItens.Item[] porPiloto =
        {
            ITMItens.Item.TriploTurbo, ITMItens.Item.Escudo, ITMItens.Item.Muro, ITMItens.Item.Fumo, ITMItens.Item.Lenda,          // Paulo, Judo, Mecha, Animatronic, Golden
            ITMItens.Item.Bola, ITMItens.Item.Picos, ITMItens.Item.Turbo, ITMItens.Item.Oleo, ITMItens.Item.Bola,                   // Dino, Mecha Dino, Indian Pride, Team Dino, Team Magma
            ITMItens.Item.Nata, ITMItens.Item.Turbo, ITMItens.Item.Escudo, ITMItens.Item.Picos, ITMItens.Item.Fumo,                 // Mourão, Jhonny B., Santos, Magma, .PNG Guy
            ITMItens.Item.Trovoada, ITMItens.Item.Oleo, ITMItens.Item.Oleo, ITMItens.Item.TriploTurbo, ITMItens.Item.Muro,          // MJC, Francesinha, João o Sujo, Vicente, Santos Gym
            ITMItens.Item.Escudo, ITMItens.Item.Fumo, ITMItens.Item.SuperSaco, ITMItens.Item.Bola, ITMItens.Item.Escudo,            // Hélder, Espectro, Cria do Rio, Guna do Porto, João o Limpo
            ITMItens.Item.Trovoada, ITMItens.Item.Lenda, ITMItens.Item.TriploTurbo, ITMItens.Item.Nata, ITMItens.Item.Turbo,        // Mentelisa, Dragão Azul, Gavião, Coxinha, Paula
        };

        public static ITMItens.Item De(int piloto) { return porPiloto[Mathf.Abs(piloto) % porPiloto.Length]; }

        // segundos até voltar a ter o poder (os mais fortes demoram mais)
        public static float Recarga(ITMItens.Item i)
        {
            switch (i)
            {
                case ITMItens.Item.Lenda: case ITMItens.Item.Trovoada: return 22f;
                case ITMItens.Item.TriploTurbo: case ITMItens.Item.SuperSaco: return 14f;
                case ITMItens.Item.Turbo: return 7f;
                default: return 10f;
            }
        }

        public static ITMItens.Item Para(ITMItens it)
        {
            if (!it.bot && it.jogadorN == 1) return De(PlayerPrefs.GetInt("ITM_Piloto", 0));
            if (!it.bot) return De(PlayerPrefs.GetInt("ITM_Piloto2", 0));
            return De(Mathf.Abs(it.GetInstanceID()) % porPiloto.Length);
        }
    }
}
