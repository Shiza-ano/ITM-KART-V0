using UnityEngine;

namespace ITMJogo
{
    // V2.1 MODO HISTÓRIA "VOLTA AO MUNDO ITM" (ao estilo do Angry Birds Go). 6 biomas, cada um = 1 mapa A-B + 2 circuitos:
    //   pista 1 = troço de cima do A-B (~1,5 km) · pista 2 = circuito A · pista 3 = circuito B · pista 4 (boss) = A-B completo.
    // Cada pista desbloqueia UM personagem (o do Porto da pista 1 é o tutorial) e tem 5 eventos:
    //   CORRIDA (★ 3.º/2.º/1.º) · APANHA-FRUTA (★ pelas estrelas da fruta) · CRONÓMETRO (★ bronze/prata/ouro; se o relógio
    //   chegar a zero o kart rebenta) · CAÇADA (★ 1/3/5 acertos com itens) · DESBLOQUEIO (1 contra 1 com o personagem, 3 rondas
    //   cada vez mais difíceis; abre com 6 das 12 ★ da pista — 8 no boss).
    // Os karts de cada bioma (4) ganham-se: o 1.º ao abrir o bioma, o 2.º com a pista 2, o 3.º com a pista 3 e o 4.º com o boss.
    // O Kart ITM Coroa é o prémio final (vencer o Espectro).
    public static class ITMHistoria
    {
        public struct Pista
        {
            public string nome, cena; public bool troco; public int personagem;   // personagem = -1: tutorial (dá moedas e joias)
        }
        // V2.1g: arte desenhada de cada bioma (cartões) e o símbolo (emblema) — Ferramentas/biomas_arte.py
        public static readonly string[] IdsBioma = { "porto", "brasil", "atlantico", "faroeste", "riviera", "espectro" };
        public static string Arte(int b) { return "Biomas/" + IdsBioma[Mathf.Clamp(b, 0, IdsBioma.Length - 1)]; }
        public static string Simbolo(int b) { return "Biomas/s_" + IdsBioma[Mathf.Clamp(b, 0, IdsBioma.Length - 1)]; }

        public struct Bioma
        {
            public string nome, frase, cor, foto; public Pista[] pistas; public string[] karts;
        }

        public static readonly string[] NomesEvento = { "CORRIDA", "APANHA-FRUTA", "CRONÓMETRO", "CAÇADA", "DESBLOQUEIO" };
        public static readonly string[] IconesEvento = { "Sprites/icone_modo_voltas", "Sprites/icone_modo_fruta", "Sprites/icone_modo_relogio", "Itens/bola", "Sprites/icone_modo_taca" };
        public static readonly string[] CoresEvento = { "2F6BEA", "7CC44A", "7FE7FF", "FF7A1A", "FFC93C" };

        public static readonly Bioma[] Biomas =
        {
            new Bioma { nome = "PORTO", frase = "Casa. Chega um convite sem nome: volta ao mundo de kart. Ninguém lê as letras pequenas.", cor = "2F6BEA", foto = "Mapas/porto_ab",
                karts = new[] { "colegio", "rabelo", "eletrico", "trono" }, pistas = new[] {
                new Pista { nome = "SÉ · RUAS DE PEDRA", cena = "ITM_PortoAB", troco = true, personagem = 11 },
                new Pista { nome = "PORTO · AVENIDA DOS ALIADOS", cena = "ITM_Porto", personagem = 10 },
                new Pista { nome = "COLÉGIO DE GAIA · RECREIO", cena = "ITM_Colgaia", personagem = 15 },
                new Pista { nome = "RIBEIRA ABAIXO", cena = "ITM_PortoAB", personagem = 16 } } },
            new Bioma { nome = "BRASIL", frase = "Do Cristo Redentor ao estádio. O público aplaude sempre nos mesmos 3 segundos...", cor = "2F9E4A", foto = "Mapas/rio_ab",
                karts = new[] { "banana", "pizza", "fusca", "kombi" }   /* V2.1s: a Pizza (comida, como a Banana) */, pistas = new[] {
                new Pista { nome = "MORRO · CRISTO REDENTOR", cena = "ITM_RioAB", troco = true, personagem = 28 },
                new Pista { nome = "FAVELA · BANDEIRINHAS", cena = "ITM_Favela", personagem = 12 },
                new Pista { nome = "NEO QUÍMICA ARENA", cena = "ITM_Arena", personagem = 27 },
                new Pista { nome = "MORRO ABAIXO", cena = "ITM_RioAB", personagem = 22 } } },
            new Bioma { nome = "ATLÂNTICO NORTE", frase = "Um hangar dentro de um vulcão. Quem é que paga isto tudo?", cor = "2FA8A0", foto = "Mapas/montes_verdes",
                karts = new[] { "chuveiro", "treno", "vulcao", "tanque" }, pistas = new[] {
                new Pista { nome = "SETE CIDADES · MIRADOURO", cena = "ITM_Descida", troco = true, personagem = 29 },
                new Pista { nome = "BASE MECHA · HANGAR DO VULCÃO", cena = "ITM_Mecha", personagem = 2 },
                new Pista { nome = "LAPÓNIA · ROVANIEMI", cena = "ITM_Natal", personagem = 18 },
                new Pista { nome = "LAGOAS ABAIXO", cena = "ITM_Descida", personagem = 20 } } },
            new Bioma { nome = "FAROESTE", frase = "O Dino e o Magma lutam aqui desde a versão 0.1.", cor = "E8742A", foto = "Mapas/canyon_ab",
                karts = new[] { "taco", "broca", "diligencia", "trex" }   /* V2.1s: o Taco (México/faroeste) */, pistas = new[] {
                new Pista { nome = "DESFILADEIRO · TOPO", cena = "ITM_CanyonAB", troco = true, personagem = 8 },
                new Pista { nome = "CANYON · CIDADE FANTASMA", cena = "ITM_Canyon", personagem = 14 },
                new Pista { nome = "DINO vs MAGMA", cena = "ITM_Batalha", personagem = 5 },
                new Pista { nome = "DESFILADEIRO ABAIXO", cena = "ITM_CanyonAB", personagem = 13 } } },
            new Bioma { nome = "RIVIERA DO FUTURO", frase = "Mónaco e depois o espaço. O convite traz sempre a mesma assinatura roxa.", cor = "FF4FA0", foto = "Mapas/monaco",
                karts = new[] { "jdm", "formula", "nave", "ninja" }, pistas = new[] {
                new Pista { nome = "REENTRADA · HANGAR", cena = "ITM_Reentrada", troco = true, personagem = 31 },
                new Pista { nome = "MÓNACO · GRANDE PRÉMIO", cena = "ITM_Monaco", personagem = 1 },
                new Pista { nome = "GALACTIC WAR", cena = "ITM_Galactico", personagem = 30 },
                new Pista { nome = "REENTRADA ABAIXO", cena = "ITM_Reentrada", personagem = 25 } } },
            new Bioma { nome = "REINO DO ESPECTRO", frase = "A casa de quem mandou o convite. Ele só queria companhia para correr.", cor = "B040FF", foto = "Mapas/espectro_ab",
                karts = new[] { "dragao", "abobora", "pesadelo", "coroa" }   /* V2.1s: o Dragão (o do Reino do Espectro) */, pistas = new[] {
                new Pista { nome = "ALTAR · TORRE EM RUÍNAS", cena = "ITM_EspectroAB", troco = true, personagem = 17 },
                new Pista { nome = "REINO DO ESPECTRO", cena = "ITM_Espectro", personagem = 26 },
                new Pista { nome = "PIZZARIA ABANDONADA", cena = "ITM_Pizzaria", personagem = 3 },
                new Pista { nome = "QUEDA DO ESPECTRO", cena = "ITM_EspectroAB", personagem = 21 } } },
        };

        public const int NPistas = 4, NEventos = 5, EventoDesbloqueio = 4, PistaBoss = 3;
        const int TrocoAmostras = 760;   // ~1,5 km (amostras de 2 m)

        // ------------------------------------------------------------ estado da corrida em curso
        public static bool Ativo;
        public static int B, P, E;          // bioma, pista, evento
        public static int RondaAtual;       // 0..2 no desbloqueio
        public static int FocoBioma = -1, FocoPista = -1;   // o ecrã da história abre aqui

        public static Bioma BiomaAtual { get { return Biomas[Mathf.Clamp(B, 0, Biomas.Length - 1)]; } }
        public static Pista PistaAtual { get { return BiomaAtual.pistas[Mathf.Clamp(P, 0, NPistas - 1)]; } }
        public static bool EmDesbloqueio { get { return Ativo && E == EventoDesbloqueio; } }
        public static bool EmCacada { get { return Ativo && E == 3; } }
        public static bool EmCronometro { get { return Ativo && E == 2; } }
        public static bool EmPistaBoss { get { return Ativo && P == PistaBoss; } }
        // na 3.ª ronda do boss do bioma os outros 4 bots correm para o proteger
        public static bool BossComEscolta { get { return EmDesbloqueio && P == PistaBoss && RondaAtual >= 2; } }

        // rival do desbloqueio: o personagem da pista
        // V2.1n (ordem do Augusto): Porto Jhonny B · Mourão · MJC · Francesinha | Atlântico Paula · Mecha Paulo · Vicente · Hélder |
        // Brasil Coxinha · Santos · Gavião · Cria | Faroeste Team Dino · .PNG · Dino · Magma | Riviera Rui Turbo · KUMA · Mei Vox ·
        // Mentelisa | Espectro João o Sujo · Dragão · Animatronic · Espectro (24 personagens + o Paulo, que é de todos)
        public static int Rival(int b, int p) { int id = Biomas[b].pistas[p].personagem; return id >= 0 ? id : 0; }

        public static void Sair() { Ativo = false; }

        // ------------------------------------------------------------ guardado
        // 23/12: o BRASIL passou para 2.º e o Atlântico Norte para 3.º (escolha do Augusto). As estrelas continuam guardadas com o
        // número antigo de cada bioma: ninguém perde nada.
        public static int Guarda(int b) { return b == 1 ? 2 : b == 2 ? 1 : b; }
        static string K(string tipo, int b, int p, int e = -1) { return "ITM_H_" + tipo + "_" + Guarda(b) + "_" + p + (e >= 0 ? "_" + e : ""); }
        public static int Estrelas(int b, int p, int e) { return PlayerPrefs.GetInt(K("E", b, p, e), 0); }
        public static int EstrelasPista(int b, int p) { int n = 0; for (int e = 0; e < 4; e++) n += Estrelas(b, p, e); return n; }
        public static int EstrelasBioma(int b) { int n = 0; for (int p = 0; p < NPistas; p++) n += EstrelasPista(b, p); return n; }
        public static int EstrelasTotal() { int n = 0; for (int b = 0; b < Biomas.Length; b++) n += EstrelasBioma(b); return n; }
        public static int Rondas(int b, int p) { return PlayerPrefs.GetInt(K("R", b, p), 0); }
        public static bool PistaFeita(int b, int p) { return Rondas(b, p) >= 3; }
        static bool Adm { get { return ITMProgresso.Flag("adm_historia"); } }

        public static bool BiomaAberto(int b)
        {
            if (b <= 0) return true;
            if (b >= Biomas.Length) return false;
            return Adm || PistaFeita(b - 1, PistaBoss) || EstrelasBioma(b) > 0;   // quem já lá tinha estrelas não fica à porta
        }
        public static bool PistaAberta(int b, int p)
        {
            if (!BiomaAberto(b)) return false;
            if (p <= 0 || Adm) return true;
            return PistaFeita(b, p - 1);
        }
        // V2.1q PROGRESSÃO: o desbloqueio de cada rival pede mais estrelas à medida que se avança no bioma
        // (1.ª pista 5 ★ — 3 no tutorial do Porto —, 2.ª 6 ★, 3.ª 7 ★, boss 8 ★) e o BOSS ainda pede estrelas no bioma todo:
        // 16 ★ no Porto, 18 no Brasil ... 26 no Espectro (de 48). Assim o boss é mesmo o fim do bioma.
        public static int EstrelasParaDesbloqueio(int b, int p) { return p == PistaBoss ? 8 : p == 0 ? (b == 0 ? 3 : 5) : p == 1 ? 6 : 7; }
        public static int EstrelasBiomaParaBoss(int b) { return 16 + 2 * Mathf.Clamp(b, 0, 5); }
        public static bool DesbloqueioAberto(int b, int p)
        {
            if (!PistaAberta(b, p)) return false;
            if (Adm) return true;
            return EstrelasPista(b, p) >= EstrelasParaDesbloqueio(b, p) && (p != PistaBoss || EstrelasBioma(b) >= EstrelasBiomaParaBoss(b));
        }
        // texto do que falta para o desbloqueio ("" se já está aberto)
        public static string FaltaDesbloqueio(int b, int p)
        {
            if (DesbloqueioAberto(b, p)) return "";
            string s = "precisas de " + EstrelasParaDesbloqueio(b, p) + " ★ nesta pista (tens " + EstrelasPista(b, p) + ")";
            if (p == PistaBoss) s += " e " + EstrelasBiomaParaBoss(b) + " ★ no bioma (tens " + EstrelasBioma(b) + ")";
            return s;
        }
        public static bool BiomaFeito(int b) { return PistaFeita(b, PistaBoss); }

        // free play: um mapa abre quando chegas à pista dele na história
        public static readonly string[] MapasGratis = { "ITM_Colgaia", "ITM_Descida", "ITM_Favela", "ITM_CanyonAB", "ITM_Monaco", "ITM_Pizzaria",
            // REMAKE: os mapas novos ficam abertos (ainda não estão no modo história)
            "ITM_MechaEspectro", "ITM_CavesGaia", "ITM_ClubeLiteratura", "ITM_BolsaCripto", "ITM_Hospital", "ITM_Paulista", "ITM_25Marco", "ITM_Liberdade",
            "ITM_Evereste", "ITM_Minhocao", "ITM_Reentrada", "ITM_Autodestruicao", "ITM_RioLava" };   // V2.1l: 1 por bioma
        public static bool MapaAberto(string cena)
        {
            if (string.IsNullOrEmpty(cena) || Adm) return true;
            if (ITMProgresso.Flag("adm_mapa_" + cena)) return true;   // V2.1p: mapa aberto no painel de admin
            if (System.Array.IndexOf(MapasGratis, cena) >= 0) return true;   // V2.1l: 6 mapas abertos desde o início (1 por bioma)
            if (ITMEventoSemana.Ativo && ITMEventoSemana.Atual.cena == cena) return true;   // o mapa do evento da semana
            bool existe = false;
            for (int b = 0; b < Biomas.Length; b++)
                for (int p = 0; p < NPistas; p++)
                {
                    if (Biomas[b].pistas[p].cena != cena) continue;
                    existe = true;
                    if (PistaAberta(b, p)) return true;
                }
            return !existe;
        }

        // onde se ganha um personagem (para os textos do ecrã de personagens)
        public static bool OndeGanha(int id, out int b, out int p)
        {
            for (b = 0; b < Biomas.Length; b++)
                for (p = 0; p < NPistas; p++)
                    if (Biomas[b].pistas[p].personagem == id) return true;
            b = p = -1;
            return false;
        }

        // primeira pista por fazer (o ecrã abre aí)
        public static void Proxima(out int b, out int p)
        {
            for (b = 0; b < Biomas.Length; b++)
            {
                if (!BiomaAberto(b)) break;
                for (p = 0; p < NPistas; p++) if (!PistaFeita(b, p)) return;
            }
            b = Mathf.Clamp(b - 1, 0, Biomas.Length - 1); p = PistaBoss;
        }

        // ------------------------------------------------------------ regras da corrida
        public static int Dificuldade { get { return new[] { 1, 1, 2, 2, 3, 3 }[Mathf.Clamp(B, 0, 5)]; } }
        // V2.1q: os rivais do desbloqueio ficam mais fortes de bioma para bioma (Porto 0,55/0,70/0,85 ... Espectro 0,95/1/1)
        public static float HabilidadeBots
        {
            get
            {
                if (EmDesbloqueio) return Mathf.Min(1f, 0.68f + 0.06f * Mathf.Clamp(B, 0, 5) + 0.15f * Mathf.Clamp(RondaAtual, 0, 2) + (P == PistaBoss ? 0.05f : 0f));
                return new[] { 0.68f, 0.75f, 0.82f, 0.89f, 0.95f, 1f }[Mathf.Clamp(B, 0, 5)];   // V2.1s: mais difíceis   // V2.1r: mais difíceis (eram 0,45 ... 1)
            }
        }
        // velocidade do rival no desbloqueio: perto da do jogador e cada ronda um pouco mais (o boss do bioma ainda mais)
        // V2.1r DIFICULDADE A SÉRIO (Augusto: "ganhei ao boss com o kart inicial sem melhorias"): o rival já não copia a
        // velocidade do teu kart. Anda a uma velocidade FIXA do bioma: entre o 1.º kart do bioma sem melhorias e o melhor
        // kart do bioma no LENDA, a subir com a pista e a ronda. Ex. Porto A-B: pista 1 ronda 1 ≈ 113 km/h ...
        // boss ronda 3 ≈ 125,6 km/h (o Trono LENDA faz 127). Para o boss é preciso melhorar o kart ou ter o melhor do bioma.
        public static float KmhRival(float kmhJogador, bool ab = true)
        {
            var ks = BiomaAtual.karts;
            int k0 = ITMGaragemTeste.IndiceKart(ks[0]), k3 = ITMGaragemTeste.IndiceKart(ks[ks.Length - 1]);
            float lento = ITMGaragemTeste.Kmh(k0, 0, ab), rapido = ITMGaragemTeste.Kmh(k3, ITMGaragemTeste.Segmentos, ab);
            float prog = Mathf.Clamp(0.16f + 0.22f * P + 0.08f * Mathf.Clamp(RondaAtual, 0, 2) + (P == PistaBoss ? 0.05f : 0f), 0f, 0.92f);   // V2.1s: +0,04 (o boss continua com teto de 0,92)
            return Mathf.Lerp(lento, rapido, prog);
        }
        // os bots normais dos 4 eventos: um pouco abaixo do rival da mesma pista (1.ª ronda)
        public static float KmhBots(bool ab)
        {
            var ks = BiomaAtual.karts;
            int k0 = ITMGaragemTeste.IndiceKart(ks[0]), k3 = ITMGaragemTeste.IndiceKart(ks[ks.Length - 1]);
            float lento = ITMGaragemTeste.Kmh(k0, 0, ab), rapido = ITMGaragemTeste.Kmh(k3, ITMGaragemTeste.Segmentos, ab);
            return Mathf.Lerp(lento, rapido, Mathf.Clamp01(0.14f + 0.2f * P));   // V2.1s: era 0,05 + 0,2 por pista
        }
        public static int FimTroco(int fimReal) { return Mathf.Min(fimReal, TrocoAmostras); }
        public static int AcertosPara(int estrelas) { return estrelas >= 3 ? 5 : estrelas == 2 ? 3 : 1; }

        public static string Objetivo(int e)
        {
            switch (e)
            {
                case 0: return "Corrida com 4 bots.\n★ 3.º lugar   ★★ 2.º lugar   ★★★ 1.º lugar";
                case 1: return "Sozinho na pista: apanha a fruta.\n★ 22 %   ★★ 40 %   ★★★ 60 % da fruta";
                case 2: return "Chega à meta antes de o relógio rebentar!\n★ bronze   ★★ prata   ★★★ ouro";
                case 3: return "Acerta nos adversários com itens (as caixas só dão ataques). Basta chegar à meta.\n★ 1 acerto   ★★ 3 acertos   ★★★ 5 acertos";
            }
            return "1 contra 1 contra o personagem, 3 rondas cada vez mais difíceis. Ganha a 3.ª e ele é teu!";
        }

        // TaçaAB "falsa" para o código do boss (cartão, aura, perseguição, teletransporte do Espectro)
        public static ITMTacasAB.TacaAB TacaDesbloqueio
        {
            get
            {
                int id = Rival(B, P);
                return new ITMTacasAB.TacaAB { nome = BiomaAtual.nome, cena = PistaAtual.cena, voltas = PistaAtual.cena, boss = ITMPersonagens.ITMElenco.Nomes[id].ToUpperInvariant(), piloto = id, raridade = 0, cor = BiomaAtual.cor };
            }
        }
        public static string FraseRival(bool derrota)
        {
            string n = ITMPersonagens.ITMElenco.Nomes[Rival(B, P)].ToUpperInvariant();
            if (derrota) return RondaAtual >= 2 ? "ESTÁ BEM... JUNTO-ME A TI. ATÉ À PRÓXIMA CURVA!" : "SORTE DE PRINCIPIANTE. A PRÓXIMA RONDA É MAIS A SÉRIO!";
            string[] f = { n + " DESAFIA-TE! VAMOS VER SE AGUENTAS O MEU RITMO.", "RONDA 2: AGORA JÁ NÃO ESTOU A BRINCAR.", "RONDA FINAL. SE GANHARES, CORRO NA TUA EQUIPA." };
            return f[Mathf.Clamp(RondaAtual, 0, 2)];
        }
        public static readonly string[] FalasRival = { "EI! ESSA FOI SÓ SORTE!", "COMES O MEU PÓ!", "A META JÁ É MINHA!", "MODO FÚRIA!" };

        // ------------------------------------------------------------ começar um evento
        public static void Comecar(int b, int p, int e)
        {
            // V2.1r: porta única — um boss/rival fechado nunca arranca, venha o pedido de onde vier
            if (!PistaAberta(b, p) || (e == EventoDesbloqueio && !DesbloqueioAberto(b, p))) { Debug.LogWarning("ITM História: pista/desbloqueio fechado (" + b + "," + p + "," + e + ")"); return; }
            B = Mathf.Clamp(b, 0, Biomas.Length - 1); P = Mathf.Clamp(p, 0, NPistas - 1); E = Mathf.Clamp(e, 0, NEventos - 1);
            RondaAtual = Mathf.Clamp(Rondas(B, P), 0, 2);
            Ativo = true;
            FocoBioma = B; FocoPista = P;
            ITMTacasAB.EventoAtivo = -1;
            ITMModo.Atual = E == 1 ? ITMModo.Modo.Fruta : E == 2 ? ITMModo.Modo.ContraRelogio : ITMModo.Modo.Corrida;
            KartDoBioma();
            var pista = PistaAtual;
            PlayerPrefs.SetString("ITM_Mapa", pista.cena);
            PlayerPrefs.Save();
            ITMCarregamento.Ir(pista.cena);
        }

        // nas corridas da história só os karts do bioma: se o escolhido não for de cá, usa o melhor que tens daqui
        public static void KartDoBioma()
        {
            var ks = BiomaAtual.karts;
            string atual = ITMGaragemTeste.IdKart(ITMGaragemTeste.KartAtual());
            foreach (var id in ks) if (id == atual && Tem(id)) { ITMGaragemTeste.PrepararKartCorrida(id); return; }
            for (int i = ks.Length - 1; i >= 0; i--) if (Tem(ks[i])) { ITMGaragemTeste.PrepararKartCorrida(ks[i]); return; }
            Dar(ks[0]);
            ITMGaragemTeste.PrepararKartCorrida(ks[0]);
        }
        public static bool Tem(string kartId) { int k = ITMGaragemTeste.IndiceKart(kartId); return k >= 0 && ITMGaragemTeste.Aberto(k); }
        static void Dar(string kartId) { if (ITMGaragemTeste.IndiceKart(kartId) >= 0) ITMGaragemTeste.Dar(kartId); }
        public static bool KartDoBiomaAtual(string kartId) { foreach (var id in BiomaAtual.karts) if (id == kartId) return true; return false; }

        // primeira vez: o 1.º kart do Porto (o Kart do Colégio) é de todos
        [RuntimeInitializeOnLoadMethod]
        static void Iniciar()
        {
            if (PlayerPrefs.GetInt("ITM_H_Inicio", 0) == 1) return;
            PlayerPrefs.SetInt("ITM_H_Inicio", 1);
            Dar("colegio");
            // quem já jogava fica com os karts que eram gratuitos (Taco, Pizza, Banana)
            if (PlayerPrefs.HasKey(ITMGaragemTeste.ChaveKartId)) { Dar("taco"); Dar("pizza"); Dar("banana"); }
            PlayerPrefs.Save();
        }

        // ------------------------------------------------------------ fim de um evento
        public struct Resultado { public int estrelas, antes, ronda; public bool passou, pistaFeita, biomaFeito; public string texto, premio; }
        public static Resultado Ultimo;

        // lugar (corrida/caçada/desbloqueio), medalha (cronómetro), estrelasFruta (fruta)
        public static Resultado Avaliar(int lugar, int medalha, int estrelasFruta)
        {
            var r = new Resultado { premio = "" };
            if (!Ativo) return r;
            int b = B, p = P, e = E;
            string nomeRival = ITMPersonagens.ITMElenco.Nomes[Rival(b, p)].ToUpperInvariant();
            if (e == EventoDesbloqueio)
            {
                r.ronda = RondaAtual;
                r.passou = lugar == 1;
                if (r.passou)
                {
                    int novas = Mathf.Max(Rondas(b, p), RondaAtual + 1);
                    PlayerPrefs.SetInt(K("R", b, p), novas);
                    ITMLoja.Ganhar(100 * (RondaAtual + 1)); r.premio = "+" + (100 * (RondaAtual + 1)) + " moedas";
                    if (novas >= 3 && RondaAtual == 2) PistaCompleta(b, p, ref r);
                    else r.texto = "RONDA " + (RondaAtual + 1) + " GANHA! FALTAM " + (3 - novas) + " CONTRA " + nomeRival;
                    RondaAtual = Mathf.Min(novas, 2);
                }
                else r.texto = "AINDA NÃO: GANHA A " + nomeRival + " PARA PASSAR A RONDA " + (RondaAtual + 1);
                PlayerPrefs.Save();
                Ultimo = r;
                return r;
            }
            int est;
            if (e == 0) est = lugar == 1 ? 3 : lugar == 2 ? 2 : lugar == 3 ? 1 : 0;
            else if (e == 1) est = Mathf.Clamp(estrelasFruta, 0, 3);
            else if (e == 2) est = medalha >= 3 ? 3 : medalha == 2 ? 2 : medalha == 1 ? 1 : 0;
            else
            {
                int a = ITMEventos.De(1).acertos;
                est = lugar <= 0 ? 0 : a >= 5 ? 3 : a >= 3 ? 2 : a >= 1 ? 1 : 0;
            }
            r.estrelas = est;
            r.antes = Estrelas(b, p, e);
            r.passou = est > 0;
            if (est > r.antes)
            {
                int pistaAntes = EstrelasPista(b, p); bool abertoAntes = DesbloqueioAberto(b, p);
                PlayerPrefs.SetInt(K("E", b, p, e), est);
                ITMEquipas.EventoHistoria(b, p, e, est, PlayerPrefs.GetInt("ITM_Piloto", 0));   // V2.1q: segredo do Imponente
                int pistaDepois = EstrelasPista(b, p);
                int moedas = (est - r.antes) * 40;
                ITMLoja.Ganhar(moedas);
                int joias = pistaDepois / 3 - pistaAntes / 3;   // 1 joia a cada 3 estrelas novas na pista
                if (joias > 0) ITMGemas.Ganhar(joias, "estrelas da história");
                r.premio = "+" + moedas + " moedas" + (joias > 0 ? " · +" + joias + " joia" + (joias > 1 ? "s" : "") : "");
                if (EstrelasBioma(b) >= NPistas * 12 && PlayerPrefs.GetInt(K("T", b, 0), 0) == 0)
                {
                    PlayerPrefs.SetInt(K("T", b, 0), 1);
                    ITMGemas.Ganhar(ITMGemas.PorBiomaPerfeito, "todas as estrelas do " + Biomas[b].nome);
                }
                bool abriu = !abertoAntes && DesbloqueioAberto(b, p);
                r.texto = "+" + (est - r.antes) + " ★ NOVA" + (est - r.antes > 1 ? "S" : "") + (abriu ? " · O DESBLOQUEIO CONTRA " + nomeRival + " ABRIU!" : "");
            }
            else r.texto = est > 0 ? "JÁ TINHAS " + r.antes + " ★ NESTE EVENTO" : "SEM ESTRELAS DESTA VEZ";
            PlayerPrefs.Save();
            Ultimo = r;
            return r;
        }

        static void PistaCompleta(int b, int p, ref Resultado r)
        {
            r.pistaFeita = true;
            var bi = Biomas[b];
            int id = bi.pistas[p].personagem;
            string extra = "";
            if (id >= 0)
            {
                if (!ITMLoja.PilotoDesbloqueado(id)) ITMLoja.DarPiloto(id);
                ITMGemas.Ganhar(ITMGemas.PorPersonagem, "personagem desbloqueado");
                r.texto = ITMPersonagens.ITMElenco.Nomes[id].ToUpperInvariant() + " JUNTOU-SE A TI!";
                ITMAvisos.Mostrar("PERSONAGEM NOVO: " + ITMPersonagens.ITMElenco.Nomes[id].ToUpperInvariant(), "Ganhaste-lhe as 3 rondas. Já o podes escolher na garagem.", ITMUI.Amarelo);
            }
            else { ITMLoja.Ganhar(150); ITMGemas.Ganhar(2, "tutorial feito"); r.texto = "TUTORIAL FEITO! A PRÓXIMA PISTA ABRIU"; }
            // karts: pista 2 → 2.º kart, pista 3 → 3.º, boss → 4.º
            int kk = p == 1 ? 1 : p == 2 ? 2 : p == PistaBoss ? 3 : -1;
            if (kk >= 0 && kk < bi.karts.Length && !Tem(bi.karts[kk]))
            {
                Dar(bi.karts[kk]);
                int ki = ITMGaragemTeste.IndiceKart(bi.karts[kk]);
                extra = " · KART NOVO: " + (ki >= 0 ? ITMGaragemTeste.NomeKart(ki) : bi.karts[kk].ToUpperInvariant());
            }
            if (p == PistaBoss)
            {
                r.biomaFeito = true;
                ITMGemas.Ganhar(ITMGemas.PorBoss, "boss do " + bi.nome + " vencido");
                if (b + 1 < Biomas.Length)
                {
                    Dar(Biomas[b + 1].karts[0]);
                    extra += " · O " + Biomas[b + 1].nome + " ABRIU!";
                }
                else
                {
                    extra += " · VOLTA AO MUNDO COMPLETA!";
                    // V2.1q: o Espectro vencido abre todos os POSSUÍDOS (antes era a taça antiga) e mostra o ecrã da vitória final
                    if (PlayerPrefs.GetInt("ITM_TodosPossuidos", 0) == 0)
                    {
                        PlayerPrefs.SetInt("ITM_TodosPossuidos", 1);
                        ITMAvisos.Mostrar("O ESPECTRO POSSUIU TODOS!", "todas as versões POSSUÍDO estão abertas", ITMUI.Hex("B040FF"));
                    }
                    if (PlayerPrefs.GetInt("ITM_VitoriaFinal", 0) == 0) { PlayerPrefs.SetInt("ITM_VitoriaFinal", 1); ITMVitoriaFinal.Pendente = true; }
                }
            }
            r.texto += extra;
            PlayerPrefs.Save();
        }
    }
}
