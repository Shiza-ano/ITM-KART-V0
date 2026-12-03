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
        public static bool Ativo { get { return ITMPista.Atual != null && ITMPista.Atual.fimIdx > 0 && (!ITMOnline.EmCorrida || ITMOnline.RegrasCorrida.poderes); } }   // V2.2: na sala online o anfitrião pode desligar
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

        static Passo Fx(ITMItens.Item t, float forca = 0f, float dur = 0f) { return new Passo(t, 1, forca, dur); }
        const ITMItens.Item ONDA = ITMItens.Item.Onda, INTANG = ITMItens.Item.Intangivel, BOLHA = ITMItens.Item.BolhaIma, BOMBA = ITMItens.Item.Bomba,
                            TORN = ITMItens.Item.Tornado, ROLO = ITMItens.Item.BolaRolante, ORB = ITMItens.Item.Orbita, LASER = ITMItens.Item.Laser,
                            LAVA = ITMItens.Item.Lava, HIPN = ITMItens.Item.Hipnose, NUVEM = ITMItens.Item.Nuvem, TEMPO = ITMItens.Item.TempoParado,
                            VOO = ITMItens.Item.Voo, MERG = ITMItens.Item.Mergulho, IPPON = ITMItens.Item.Ippon;

        // pela ordem de ITMElenco (0 Paulo, 1 Kuma, 2 Mecha Paulo, ...); a raridade está no comentário.
        // v0.9o (2.ª versão): 24 personagens (as SKINS usam o poder da base — ver ITMSkins) e, do Super Raro para cima,
        // cada uma com uma MECÂNICA só dela (inspiradas no Angry Birds Go). Os Comuns e Raros usam os itens simples.
        static readonly Poder[] porPiloto =
        {
            /* 0 Paulo · COMUM */           P("CAMISA DO BAIANO", "escudo de 6 s", ESCUDO, 1, Escudo(6f)),
            /* 1 Kuma · MÍTICO */           P("IPPON", "agarra o kart da frente (até 40 m) e atira-o por cima de ti para trás + turbo", IPPON, 1, Fx(IPPON)),   // V2.1p: próprio
            /* 2 Mecha Paulo · skin (V2.1n: usa o do Paulo) */     P("MÍSSEIS MECHA", "2 bolas de picos teleguiadas", PICOS, 1, Arma(PICOS, 2)),
            /* 3 Animatronic · LENDÁRIO */  P("SUSTO DA MEIA-NOITE", "rebenta à volta: roda quem estiver a 12 m + turbo", ONDA, 1, Fx(ONDA, 12f, 10f)),   // V2.1p: era 8 m (menos que a Mei Vox)
            /* 4 Golden · skin */           P("SUSTO DA MEIA-NOITE", "rebenta à volta: roda quem estiver a 12 m + turbo", ONDA, 1, Fx(ONDA, 12f, 10f)),
            /* 5 Dino · LENDÁRIO */         P("OVOS EM ÓRBITA", "3 ovos a girar à volta 12 s (rodam quem toca) e +10 % de velocidade", ORB, 1, Fx(ORB, 0f, 12f)),
            /* 6 Mecha Dino · LENDÁRIO */   P("LASER DO MECHA", "raio de 80 m: acerta em todos os que estão à frente", LASER, 1, Fx(LASER, 80f)),
            /* 7 Indian Pride · ÉPICO */    P("ORGULHO", "turbo longo com escudo enquanto dura", TURBO, 1, Turbo(11f, 2.8f), Escudo(2.8f)),
            /* 8 Team Dino Guy · ÉPICO */   P("BOLAS DA TEAM DINO", "2 bolas de picos teleguiadas", PICOS, 1, Arma(PICOS, 2)),   // V2.1p: era 1
            /* 9 Team Magma · skin */       P("BOLAS DA TEAM DINO", "2 bolas de picos teleguiadas", PICOS, 1, Arma(PICOS, 2)),
            /* 10 Mourão · COMUM */         P("PASTEL DE NATA", "uma nata lançada para a frente", NATA, 1, Arma(NATA)),
            /* 11 Jhonny B. · COMUM */      P("ÓLEO DE BARBA", "uma mancha de óleo atrás", OLEO, 1, Arma(OLEO)),
            /* 12 Santos · COMUM */         P("ZERO MEDO DAS CURVAS", "3 turbos curtos", TRIPLO, 3, Turbo(9f, 1.1f)),
            /* 13 Magma · LENDÁRIO */       P("RASTO DE LAVA", "turbo forte de 3 s que deixa lava atrás (6 s)", LAVA, 1, Fx(LAVA, 13f, 3f)),
            /* 14 .PNG Guy · S. RARO */     P("FUNDO TRANSPARENTE", "intangível 5 s: atravessa karts e nada lhe acerta", INTANG, 1, Fx(INTANG, 0f, 5f)),
            /* 15 MJC · COMUM */            P("CARTÃO VERMELHO", "bomba à frente que rebenta numa área de 6 m", BOMBA, 1, Fx(BOMBA, 6f)),   // V2.1p: era 10 m
            /* 16 Francesinha · RARO */     P("TORNADO PICANTE", "tornado de 60 m pela estrada: roda o 1.º kart que apanhar", TORN, 1, Fx(TORN, 60f, 1f)),   // V2.1p: era todos
            /* 17 João o Sujo · CELESTIAL */P("NUVEM DE MOSCAS", "trovoada por cima de si 8 s (a 10 m) + turbo", NUVEM, 1, Fx(NUVEM, 10f, 8f)),
            /* 18 Vicente · COMUM */        P("CABEÇADA", "uma bola rematada para a frente", BOLA, 1, Arma(BOLA)),
            /* 19 Santos Gym · skin */      P("ZERO MEDO DAS CURVAS", "3 turbos curtos", TRIPLO, 3, Turbo(9f, 1.1f)),
            /* 20 Hélder · S. RARO (boss) */P("DESCIDA DE SKI", "3 turbos, cada um com escudo de 1,5 s", TRIPLO, 3, Turbo(10.5f, 1.6f), Escudo(1.5f)),   // V2.1p: eram 2 turbos
            /* 21 Espectro · CELESTIAL */   P("TEMPO PARADO", "os outros em câmara lenta 3 s e ele em modo lenda", TEMPO, 1, Fx(TEMPO, 0f, 3f)),
            /* 22 Cria do Rio · S. RARO */  P("CHINELO VOADOR", "3 chinelos seguidos", NATA, 1, Arma(NATA, 3)),   // V2.1p: eram 2
            /* 23 Guna do Porto · skin */   P("CHINELO VOADOR", "3 chinelos seguidos", NATA, 1, Arma(NATA, 3)),
            /* 24 João o Limpo · skin */    P("NUVEM DE MOSCAS", "trovoada por cima de si 8 s (a 10 m) + turbo", NUVEM, 1, Fx(NUVEM, 10f, 8f)),
            /* 25 Mentelisa · LENDÁRIO */   P("HIPNOSE", "os 3 da frente andam aos ziguezagues e mais lentos 4 s", HIPN, 1, Fx(HIPN, 3f, 4f)),
            /* 26 Dragão Azul · CELESTIAL */P("SOPRO AZUL", "voa por cima da pista 6 s em piloto automático, imune", VOO, 1, Fx(VOO, 0f, 6f)),
            /* 27 Gavião · ÉPICO */     P("VOO RASANTE", "mergulha para a frente do kart da frente e fá-lo rodar", MERG, 1, Fx(MERG)),
            /* 28 Coxinha · MÍTICO */       P("CROCÂNCIA", "coxinha gigante a rolar 5 s: empurra os karts para os lados", ROLO, 1, Fx(ROLO, 0f, 5f)),
            /* 29 Paula · S. RARO */        P("CARACÓIS", "bolha 6 s que protege e puxa as moedas a 6 m", BOLHA, 1, Fx(BOLHA, 6f, 6f)),
            /* 30 Mei Vox · MÍTICO */       P("NOTA ALTA", "onda de som: roda quem estiver a 10 m + turbo", ONDA, 1, Fx(ONDA, 10f, 9f)),
            /* 31 Rui Turbo · ÉPICO */      P("PIT STOP PERFEITO", "turbo longo de 3 s com escudo (pneus novos!)", TURBO, 1, Turbo(11.5f, 3f), Escudo(3f)),
            /* 32 Mei Sakura · skin */      P("NOTA ALTA", "onda de som: roda quem estiver a 10 m + turbo", ONDA, 1, Fx(ONDA, 10f, 9f)),
            /* 33 Rui Retro · skin */       P("PIT STOP PERFEITO", "turbo longo de 3 s com escudo (pneus novos!)", TURBO, 1, Turbo(11.5f, 3f), Escudo(3f)),
        };

        // v0.9o EQUILÍBRIO: os poderes mais fortes recarregam mais devagar (Comum 45 s ... Celestial 70 s), para todos usarem o
        // poder um número de vezes parecido em cada descida e os Comuns não ficarem para trás
        static readonly float[] RecargaRaridade = { 45f, 48f, 52f, 55f, 58f, 62f, 70f };
        static bool recargasFeitas;
        public static Poder De(int piloto)
        {
            if (!recargasFeitas)
            {
                recargasFeitas = true;
                for (int i = 0; i < porPiloto.Length; i++) porPiloto[i].recarga = RecargaRaridade[Mathf.Clamp((int)ITMClasses.RaridadeDe(i), 0, RecargaRaridade.Length - 1)];
            }
            return porPiloto[ITMSkins.Base(Mathf.Abs(piloto) % porPiloto.Length)];   // as skins usam o poder da base
        }
        public static int Total { get { return porPiloto.Length; } }

        // texto curto para a garagem: "PODER: BAIANO TURBO · um turbo"
        public static string Texto(int piloto) { var p = De(piloto); return "PODER: " + p.nome + "  ·  " + p.desc; }

        public static Poder Para(ITMItens it) { return De(IdPara(it)); }
        public static int IdPara(ITMItens it)
        {
            if (!it.bot && it.jogadorN == 1) return ITMOnline.PilotoLocal(PlayerPrefs.GetInt("ITM_Piloto", 0));   // V2.2: online, o piloto da sala
            if (!it.bot) return PlayerPrefs.GetInt(ITMMultijogador.ChavePiloto2, 0);
            int id = ITMPista.PilotoDe(it.kart);
            return id >= 0 ? id : Mathf.Abs(it.GetInstanceID()) % porPiloto.Length;
        }
        // v0.9o: ÍCONE PRÓPRIO de cada piloto (cara + aro da raridade + símbolo do efeito; Ferramentas/icones_poderes.py)
        public static string Icone(int piloto)
        {
            int id = Mathf.Abs(piloto) % porPiloto.Length;
            return "Poderes/" + id.ToString("00") + "_" + ITMPersonagens.ITMElenco.Ficheiros[id];
        }
    }
}
