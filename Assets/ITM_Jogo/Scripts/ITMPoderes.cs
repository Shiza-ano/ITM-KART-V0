using UnityEngine;

namespace ITMJogo
{
    // v0.9o PODERES DOS PILOTOS (só nos mapas de ponto A a ponto B; nos circuitos há caixas de itens).
    // Cada um dos 30 pilotos tem o SEU poder. A força vem da RARIDADE do piloto (Comum < Raro < Super Raro < Épico <
    // Mítico < Lendário < Celestial): dentro da mesma raridade os poderes são DIFERENTES mas valem o mesmo (um ataca,
    // outro defende, outro acelera...). Os melhores (combinações, modo lenda, trovoada) são dos Lendários e Celestiais.
    // O 1.º poder chega aos 18 s e volta a carregar depois de usado (1 a 2 por descida de ~1:50).
    public static class ITMPoderes
    {
        public static bool Ativo { get { return ITMPista.Atual != null && ITMPista.Atual.fimIdx > 0; } }
        public const float Primeiro = 18f;

        // um efeito do poder: tipo (efeito base dos itens), quantas vezes (projéteis seguidos), força e duração
        public struct Passo
        {
            public ITMItens.Item tipo; public int vezes; public float forca, dur;
            public Passo(ITMItens.Item t, int v = 1, float f = 0f, float d = 0f) { tipo = t; vezes = v; forca = f; dur = d; }
        }

        public class Poder
        {
            public string nome, desc;
            public ITMItens.Item icone;     // o ícone que aparece na caixa do HUD
            public int cargas = 1;          // usos antes de recarregar (cada uso faz todos os passos)
            public float recarga = 55f;
            public Passo[] passos;
        }

        static Passo Turbo(float f, float d) { return new Passo(ITMItens.Item.Turbo, 1, f, d); }
        static Passo Escudo(float d) { return new Passo(ITMItens.Item.Escudo, 1, 0f, d); }
        static Passo Lenda(float d) { return new Passo(ITMItens.Item.Lenda, 1, 0f, d); }
        static Passo Moedas(int n) { return new Passo(ITMItens.Item.Moedas, n); }
        static Passo Arma(ITMItens.Item t, int vezes = 1) { return new Passo(t, vezes); }
        static Poder P(string nome, string desc, ITMItens.Item icone, int cargas, params Passo[] passos)
        {
            return new Poder { nome = nome, desc = desc, icone = icone, cargas = cargas, passos = passos };
        }

        const ITMItens.Item NATA = ITMItens.Item.Nata, BOLA = ITMItens.Item.Bola, PICOS = ITMItens.Item.Picos, OLEO = ITMItens.Item.Oleo,
                            MURO = ITMItens.Item.Muro, FUMO = ITMItens.Item.Fumo, TROV = ITMItens.Item.Trovoada,
                            TURBO = ITMItens.Item.Turbo, ESCUDO = ITMItens.Item.Escudo, LENDA = ITMItens.Item.Lenda, TRIPLO = ITMItens.Item.TriploTurbo;

        // pela ordem de ITMElenco (0 Paulo, 1 Paulo Judo, 2 Mecha Paulo, ...); a raridade está no comentário
        static readonly Poder[] porPiloto =
        {
            /* 0 Paulo · COMUM */           P("CAMISA DO BAIANO", "escudo de 6 s", ESCUDO, 1, Escudo(6f)),
            /* 1 Paulo Judo · RARO */       P("QUEDA DE JUDO", "escudo de 9 s", ESCUDO, 1, Escudo(9f)),
            /* 2 Mecha Paulo · ÉPICO */     P("MÍSSEIS MECHA", "2 bolas de picos seguidas", PICOS, 1, Arma(PICOS, 2)),
            /* 3 Animatronic · S. RARO */   P("SUSTO DA MEIA-NOITE", "fumo à frente e óleo atrás", FUMO, 1, Arma(FUMO), Arma(OLEO)),
            /* 4 Golden · MÍTICO */         P("6.ª NOITE", "modo lenda de 5 s (invencível e rápido)", LENDA, 1, Lenda(5f)),
            /* 5 Dino · LENDÁRIO */         P("RUGIDO JURÁSSICO", "trovoada em todos os da frente + turbo", TROV, 1, Arma(TROV), Turbo(11f, 2f)),
            /* 6 Mecha Dino · LENDÁRIO */   P("LASER DO MECHA", "3 bolas de picos seguidas + escudo de 5 s", PICOS, 1, Escudo(5f), Arma(PICOS, 3)),
            /* 7 Indian Pride · ÉPICO */    P("ORGULHO", "turbo longo com escudo enquanto dura", TURBO, 1, Turbo(11f, 2.8f), Escudo(2.8f)),
            /* 8 Team Dino Guy · RARO */    P("BOLA DA TEAM DINO", "bola de picos", PICOS, 1, Arma(PICOS)),
            /* 9 Team Magma Guy · RARO */   P("PAREDE DE LAVA", "muro atrás + 2 moedas", MURO, 1, Arma(MURO), Moedas(2)),
            /* 10 Mourão · COMUM */         P("PASTEL DE NATA", "uma nata lançada para a frente", NATA, 1, Arma(NATA)),
            /* 11 Jhonny B. · COMUM */      P("ÓLEO DE BARBA", "uma mancha de óleo atrás", OLEO, 1, Arma(OLEO)),
            /* 12 Santos · COMUM */         P("ZERO MEDO DAS CURVAS", "3 turbos curtos", TRIPLO, 3, Turbo(9f, 1.1f)),
            /* 13 Magma · LENDÁRIO */       P("ERUPÇÃO", "2 muros de lava + turbo forte", MURO, 1, Arma(MURO, 2), Turbo(13f, 2.4f)),
            /* 14 .PNG Guy · S. RARO */     P("FUNDO TRANSPARENTE", "escudo de 7 s + turbo curto", ESCUDO, 1, Escudo(7f), Turbo(9f, 1.2f)),
            /* 15 MJC · ÉPICO */            P("FALTA DISCIPLINAR", "muro atrás e nata à frente", MURO, 1, Arma(MURO), Arma(NATA)),
            /* 16 Francesinha · MÍTICO */   P("MOLHO PICANTE", "3 natas seguidas", NATA, 1, Arma(NATA, 3)),
            /* 17 João o Sujo · CELESTIAL */P("NUVEM DE MOSCAS", "trovoada + fumo + 2 óleos atrás", TROV, 1, Arma(TROV), Arma(FUMO), Arma(OLEO, 2)),
            /* 18 Vicente · COMUM */        P("CABEÇADA", "uma bola rematada para a frente", BOLA, 1, Arma(BOLA)),
            /* 19 Santos Gym · S. RARO */   P("PROTEÍNA", "turbo forte e longo", TURBO, 1, Turbo(13f, 2.6f)),
            /* 20 Hélder · RARO */          P("SEMPRE À FRENTE", "2 turbos", TRIPLO, 2, Turbo(10f, 1.6f)),
            /* 21 Espectro · CELESTIAL */   P("AURA ROXA", "modo lenda de 9 s", LENDA, 1, Lenda(9f)),
            /* 22 Cria do Rio · RARO */     P("CHINELO VOADOR", "2 natas seguidas", NATA, 1, Arma(NATA, 2)),
            /* 23 Guna do Porto · RARO */   P("LÁBIA", "fumo à frente + 3 moedas", FUMO, 1, Arma(FUMO), Moedas(3)),
            /* 24 João o Limpo · CELESTIAL */P("ASAS E AURÉOLA", "escudo de 12 s + 3 turbos", TRIPLO, 3, Turbo(11f, 1.8f), Escudo(4f)),
            /* 25 Mentelisa · LENDÁRIO */   P("OLHAR ENIGMÁTICO", "modo lenda de 7 s", LENDA, 1, Lenda(7f)),
            /* 26 Dragão Azul · CELESTIAL */P("SOPRO AZUL", "trovoada + turbo enorme com escudo", TROV, 1, Arma(TROV), Turbo(14f, 3f), Escudo(3f)),
            /* 27 Gavião · CELESTIAL */     P("VOO RASANTE", "turbo enorme + 3 bolas para a frente", TURBO, 1, Turbo(15f, 3f), Arma(BOLA, 3)),
            /* 28 Coxinha · MÍTICO */       P("CATUPIRY", "2 óleos atrás + escudo de 6 s", OLEO, 1, Arma(OLEO, 2), Escudo(6f)),
            /* 29 Paula · S. RARO */        P("CARACÓIS", "3 turbos", TRIPLO, 3, Turbo(10f, 1.5f)),
        };

        public static Poder De(int piloto) { return porPiloto[Mathf.Abs(piloto) % porPiloto.Length]; }
        public static int Total { get { return porPiloto.Length; } }

        // texto curto para a garagem: "PODER: BAIANO TURBO · um turbo"
        public static string Texto(int piloto) { var p = De(piloto); return "PODER: " + p.nome + "  ·  " + p.desc; }

        public static Poder Para(ITMItens it)
        {
            if (!it.bot && it.jogadorN == 1) return De(PlayerPrefs.GetInt("ITM_Piloto", 0));
            if (!it.bot) return De(PlayerPrefs.GetInt(ITMMultijogador.ChavePiloto2, 1));
            int id = ITMPista.PilotoDe(it.kart);
            return De(id >= 0 ? id : Mathf.Abs(it.GetInstanceID()) % porPiloto.Length);
        }
    }
}
