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
        // REMAKE (18/12/2026): UM PODER SÓ DE CADA BASE — 30 bases, 30 poderes diferentes (as skins usam o da base).
        // Saíram os repetidos (duas ondas, três "turbo + escudo", chinelos que eram natas, bolas de picos em dois pilotos).
        const ITMItens.Item REFL = ITMItens.Item.Refletir, FORN = ITMItens.Item.Fornada, TROCA = ITMItens.Item.Troca, FALTA = ITMItens.Item.Falta,
                            COMPRA = ITMItens.Item.Compra, RICO = ITMItens.Item.Ricochete, MART = ITMItens.Item.Martelada, GRITO = ITMItens.Item.Grito,
                            PIT = ITMItens.Item.PitStop, ZONA = ITMItens.Item.ZonaTonta, SALSA = ITMItens.Item.Abanao, AURA = ITMItens.Item.Aura,
                            FALSAS = ITMItens.Item.MoedasFalsas, APAGAR = ITMItens.Item.Apagar;
        static readonly Poder[] porPiloto =
        {
            /* 0 Paulo · COMUM */             P("CAMISA DO BAIANO", "escudo de 6 s que devolve o golpe a quem te acertar", REFL, 1, Fx(REFL, 0f, 6f)),
            /* 1 Kuma · MÍTICO */             P("IPPON", "agarra o kart da frente (até 40 m) e atira-o por cima de ti para trás + turbo", IPPON, 1, Fx(IPPON)),
            /* 2 Mecha Paulo · skin */        P("CAMISA DO BAIANO", "", REFL, 1, Fx(REFL, 0f, 6f)),
            /* 3 Animatronic · LENDÁRIO */    P("SUSTO DA MEIA-NOITE", "rebenta à volta: roda quem estiver a 12 m + turbo", ONDA, 1, Fx(ONDA, 12f, 10f)),
            /* 4 Golden · skin */             P("SUSTO DA MEIA-NOITE", "", ONDA, 1, Fx(ONDA, 12f, 10f)),
            /* 5 Dino · LENDÁRIO */           P("OVOS EM ÓRBITA", "3 ovos a girar à volta 12 s (rodam quem toca) e +10 % de velocidade", ORB, 1, Fx(ORB, 0f, 12f)),
            /* 6 Mecha Dino · skin */         P("OVOS EM ÓRBITA", "", ORB, 1, Fx(ORB, 0f, 12f)),
            /* 7 Indian Pride · removido */   P("ORGULHO", "turbo longo com escudo enquanto dura", TURBO, 1, Turbo(11f, 2.8f), Escudo(2.8f)),
            /* 8 Team Dino Guy · ÉPICO */     P("LASER DA EQUIPA DINO", "raio de 80 m: acerta em todos os que estão à frente", LASER, 1, Fx(LASER, 80f)),
            /* 9 Team Magma · skin */         P("LASER DA EQUIPA DINO", "", LASER, 1, Fx(LASER, 80f)),
            /* 10 Mourão · COMUM */           P("FORNADA", "3 natas, cada uma atrás de um kart da frente", FORN, 1, Fx(FORN)),
            /* 11 Jhonny B. · COMUM */        P("TROCA DE LUGAR", "troca de sítio com o kart da frente (até 40 m)", TROCA, 1, Fx(TROCA)),
            /* 12 Santos · SUPER RARO */      P("STARBOY", "modo lenda 3,5 s: invencível, mais rápido e roda quem tocar", LENDA, 1, Lenda(3.5f)),
            /* 13 Magma · MÍTICO */           P("RASTO DE LAVA", "turbo forte de 3 s que deixa lava atrás (9 s)", LAVA, 1, Fx(LAVA, 13f, 3f)),
            /* 14 .PNG Guy · ÉPICO */         P("FUNDO TRANSPARENTE", "intangível 5 s: atravessa karts e nada lhe acerta", INTANG, 1, Fx(INTANG, 0f, 5f)),
            /* 15 MJC · COMUM */              P("FALTA DE MATERIAL", "os 3 karts da frente perdem 40 % da velocidade 2,5 s", FALTA, 1, Fx(FALTA, 3f, 2.5f)),
            /* 16 Francesinha · RARO */       P("TORNADO PICANTE", "tornado de 60 m pela estrada: roda o 1.º kart que apanhar", TORN, 1, Fx(TORN, 60f, 1f)),
            /* 17 João o Sujo · LENDÁRIO */   P("NUVEM DE MOSCAS", "trovoada por cima de si 8 s (a 10 m) + turbo", NUVEM, 1, Fx(NUVEM, 10f, 8f)),
            /* 18 Vicente · RARO */           P("CARTÃO DOURADO", "compra um item forte ao calhas + 4 moedas", COMPRA, 1, Fx(COMPRA)),
            /* 19 Santos Gym · skin */        P("STARBOY", "", LENDA, 1, Lenda(3.5f)),
            /* 20 Hélder · SUPER RARO */      P("DESCIDA DE SKI", "3 turbos, cada um com escudo de 1,5 s", TRIPLO, 3, Turbo(10.5f, 1.6f), Escudo(1.5f)),
            /* 21 Espectro · CELESTIAL */     P("TEMPO PARADO", "os outros em câmara lenta 3 s e ele em modo lenda", TEMPO, 1, Fx(TEMPO, 0f, 3f)),
            /* 22 Cria do Rio · SUPER RARO */ P("CHINELADA EM CADEIA", "o chinelo acerta no kart da frente e salta para o seguinte", RICO, 1, Fx(RICO, 2f)),
            /* 23 Guna do Porto · S. RARO */  P("MARTELADA DE SÃO JOÃO", "quem estiver a 7 m roda e dá-te 2 moedas", MART, 1, Fx(MART, 7f)),
            /* 24 João o Limpo · skin */      P("NUVEM DE MOSCAS", "", NUVEM, 1, Fx(NUVEM, 10f, 8f)),
            /* 25 Mentelisa · LENDÁRIO */     P("HIPNOSE", "os 3 da frente andam aos ziguezagues e mais lentos 4 s", HIPN, 1, Fx(HIPN, 3f, 4f)),
            /* 26 Dragão Azul · LENDÁRIO */   P("SOPRO AZUL", "voa por cima da pista 6 s em piloto automático, imune", VOO, 1, Fx(VOO, 0f, 6f)),
            /* 27 Gavião · ÉPICO */           P("VOO RASANTE", "mergulha para a frente do kart da frente e fá-lo rodar", MERG, 1, Fx(MERG)),
            /* 28 Coxinha · SUPER RARO */     P("CROCÂNCIA", "coxinha gigante a rolar 5 s: empurra os karts para os lados", ROLO, 1, Fx(ROLO, 0f, 5f)),
            /* 29 Paula · RARO */             P("CARACÓIS", "bolha 6 s que protege e puxa as moedas a 6 m", BOLHA, 1, Fx(BOLHA, 6f, 6f)),
            /* 30 Mei Vox · MÍTICO */         P("NOTA ALTA", "cone de som de 35 m à frente: roda e empurra quem lá estiver", GRITO, 1, Fx(GRITO, 35f, 22f)),
            /* 31 Rui Turbo · MÍTICO */       P("PIT STOP PERFEITO", "arranja o kart (todas as peças), 1,5 s imune e turbo de 2,6 s", PIT, 1, Fx(PIT)),
            /* 32 Mei Sakura · skin */        P("NOTA ALTA", "", GRITO, 1, Fx(GRITO, 35f, 22f)),
            /* 33 Rui Retro · skin */         P("PIT STOP PERFEITO", "", PIT, 1, Fx(PIT)),
            /* 34 O Doutor · ÉPICO */         P("CONSULTA MARCADA", "zona verde de 6 m atrás de ti durante 10 s: quem passar fica tonto", ZONA, 1, Fx(ZONA, 6f, 10f)),
            /* 35 Prepúcio Lopez · RARO */    P("TERRAMOTO DE SALSA", "o chão abana a 16 m: os outros saltam e perdem 40 % da velocidade", SALSA, 1, Fx(SALSA, 16f)),
            /* 36 Aurélio Supremo · MÍTICO */ P("AURA MÁXIMA", "aura de 9 m durante 6 s que afasta os karts + mais velocidade", AURA, 1, Fx(AURA, 9f, 6f)),
            /* 37 Francisco Moedas · S. R. */ P("MOEDAS FALSAS", "+3 moedas e 5 moedas falsas atrás (quem apanhar roda)", FALSAS, 1, Fx(FALSAS, 5f, 20f)),
            /* 38 Yumi Hoshino · ÉPICO */     P("PÁGINA EM BRANCO", "apaga o item (ou o poder) dos 3 karts da frente + turbo", APAGAR, 1, Fx(APAGAR, 3f)),
            // 24/12: bases 91–95 (ver ITMSkins.Linha)
            /* 91 Makene · MÍTICO */          P("SCROLL INFINITO", "os 2 da frente ficam a olhar para o telemóvel: aos ziguezagues 5 s", HIPN, 1, Fx(HIPN, 2f, 5f)),
            /* 92 Vaz. · ÉPICO */             P("REMATE EM ARCO", "a bola acerta no kart da frente e faz tabela até mais 2", RICO, 1, Fx(RICO, 3f)),
            /* 93 Tiago · RARO */             P("FINTA DE FUTSAL", "4 s a passar pelo meio dos karts sem ninguém lhe tocar", INTANG, 1, Fx(INTANG, 0f, 4f)),
            /* 94 Dyaze · CELESTIAL */        P("CORRENTES EM BRASA", "turbo de 4 s com escudo, a deixar um rasto de brasas (9 s)", LAVA, 1, Fx(LAVA, 14f, 4f), Escudo(4f)),
            /* 95 Vírus · ÉPICO */            P("CTRL + ALT + DEL", "apaga o item dos 4 karts da frente e ficas intangível 2 s", APAGAR, 1, Fx(APAGAR, 4f), Fx(INTANG, 0f, 2f)),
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
                for (int i = 0; i < porPiloto.Length; i++) porPiloto[i].recarga = RecargaRaridade[Mathf.Clamp((int)ITMClasses.RaridadeDe(i > 38 ? i + 52 : i), 0, RecargaRaridade.Length - 1)];
            }
            int b = ITMSkins.Linha(Mathf.Abs(piloto));
            return porPiloto[b >= 0 && b < porPiloto.Length ? b : 0];   // as skins usam o poder da base (REMAKE: também as skins 39–90)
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
            int id = ITMSkins.Base(Mathf.Abs(piloto) % ITMPersonagens.ITMElenco.Total);   // REMAKE: o ícone do poder é o da base
            return "Poderes/" + id.ToString("00") + "_" + ITMPersonagens.ITMElenco.Ficheiros[id];
        }
    }
}
