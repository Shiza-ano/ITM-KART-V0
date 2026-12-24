using System.Collections.Generic;
using UnityEngine;

namespace ITMJogo
{
    // MODO HISTÓRIA (refeito a 23/12/2026; a ideia toda está em REMAKE/HISTORIA.md): TEAM DINO contra TEAM MAGMA.
    // 7 biomas de 5 mapas (lugares decididos pelo Augusto a 23/12/2026); cada mapa liberta UMA personagem e tem só 3 coisas:
    //   CORRIDA (até 3 ★) · UM DESAFIO, diferente de mapa para mapa: fruta, cronómetro ou caçada (até 3 ★) · DUELO (abre com 3 ★).
    // O duelo é 1 corrida; nos bosses (o último mapa do capítulo) e no Magma são 3 rondas. O boss abre com METADE das ★ dos outros mapas.
    // Os mapas abrem 2 a 2 e mais 1 por cada 3 ★ ou por cada duelo ganho: quem encrava num pode seguir.
    // (por dentro o capítulo continua a chamar-se "Bioma" e o duelo "Desbloqueio", para não mexer em 25 ficheiros)
    public static class ITMHistoria
    {
        public struct Pista
        {
            public string nome, cena, frase; public bool troco; public int personagem, desafio;   // desafio: 1 fruta · 2 cronómetro · 3 caçada
        }
        public static readonly string[] IdsBioma = { "porto", "brasil", "gelo", "destruicao", "cidade", "espaco", "espectro" };
        // cartões ao alto dos capítulos (os antigos dos biomas serviram para 4) e fundo grande de cada um (Ferramentas/capitulos_fundos.py)
        static readonly string[] artes = { "porto", "brasil", "atlantico", "destruicao", "cidade", "espaco", "espectro" };
        public static string Arte(int b) { return "Biomas/" + artes[Mathf.Clamp(b, 0, artes.Length - 1)]; }
        public static string Simbolo(int b) { return "Biomas/s_" + artes[Mathf.Clamp(b, 0, artes.Length - 1)]; }
        public static string Fundo(int b) { return "Capitulos/" + IdsBioma[Mathf.Clamp(b, 0, IdsBioma.Length - 1)]; }

        public struct Bioma
        {
            public string nome, frase, cor, foto; public Pista[] pistas; public string[] karts;
        }

        public static readonly string[] NomesEvento = { "CORRIDA", "APANHA-FRUTA", "CRONÓMETRO", "CAÇADA", "DUELO" };
        public static readonly string[] IconesEvento = { "Sprites/icone_modo_voltas", "Sprites/icone_modo_fruta", "Sprites/icone_modo_relogio", "Itens/bola", "Sprites/icone_modo_taca" };
        public static readonly string[] CoresEvento = { "2F6BEA", "7CC44A", "7FE7FF", "FF7A1A", "FFC93C" };

        // TUDO o que se muda na história está aqui: ordem, mapas, quem se liberta, desafio, frase e karts.
        // karts: o 1.º ao abrir o capítulo, o último com o boss e os do meio pelo caminho (com 4 karts, o 2.º vem com o 1.º duelo ganho).
        // O PLANO tem os 35 mapas; os que ainda não foram construídos (sem entrada no ITMMapas) ficam de fora de Biomas e entram sozinhos
        // quando existirem. Até lá, a personagem desse mapa é dada com o boss do capítulo.
        public static readonly Bioma[] Plano =
        {
            new Bioma { nome = "PORTO", frase = "Chega um convite: torneio Team Dino contra Team Magma.", cor = "2F6BEA", foto = "Mapas/porto_ab",
                karts = new[] { "colegio", "rabelo", "eletrico", "trono" }, pistas = new[] {
                new Pista { nome = "COLÉGIO DE GAIA", cena = "ITM_Colgaia", personagem = 15, desafio = 1, frase = "A MJC marca falta a quem chegar em último." },
                new Pista { nome = "PORTO", cena = "ITM_Porto", personagem = 23, desafio = 3, frase = "O Guna conhece os atalhos todos. Todos." },
                new Pista { nome = "RIBEIRA DE GAIA", cena = "ITM_CavesGaia", personagem = 18, desafio = 2, frase = "O Vicente veio de iate. Estacionou mal." },
                new Pista { nome = "PORTO · RIBEIRA ABAIXO", cena = "ITM_PortoAB", personagem = 93, desafio = 2, frase = "O Tiago finta até os candeeiros." },
                new Pista { nome = "AEROPORTO", cena = "ITM_Aeroporto", personagem = 16, desafio = 2, frase = "O tempo está estranho. O voo sai na mesma." } } },
            new Bioma { nome = "BRASIL", frase = "Um público que aplaude sempre nos mesmos 3 segundos.", cor = "2F9E4A", foto = "Mapas/rio_ab",
                karts = new[] { "banana", "kombi", "fusca", "senna" }, pistas = new[] {
                new Pista { nome = "RIO DE JANEIRO", cena = "ITM_Favela", personagem = 22, desafio = 3, frase = "O Cria joga em casa." },
                new Pista { nome = "LIBERDADE", cena = "ITM_Liberdade", personagem = 30, desafio = 1, frase = "A Mei Vox canta em todas as curvas. Afinada." },
                new Pista { nome = "NEO QUÍMICA ARENA", cena = "ITM_Arena", personagem = 27, desafio = 3, frase = "São 4 adeptos copiados 200 vezes." },
                new Pista { nome = "SÃO PAULO · MINHOCÃO", cena = "ITM_Minhocao", personagem = 28, desafio = 2, frase = "Vende-se coxinha em todas as saídas. Todas." },
                new Pista { nome = "SAMBÓDROMO", cena = "ITM_Sambodromo", personagem = 12, desafio = 3, frase = "O Santos desfila de fato e gravata." } } },
            new Bioma { nome = "GELO", frase = "A neve está a derreter. Por baixo há qualquer coisa a arder.", cor = "2FA8A0", foto = "Mapas/evereste_ab",
                karts = new[] { "treno", "motaneve", "limpaneves", "vulcao" }, pistas = new[] {
                new Pista { nome = "LAPÓNIA · ROVANIEMI", cena = "ITM_Natal", personagem = 10, desafio = 3, frase = "O Mourão perguntou se a neve é obrigatória." },
                new Pista { nome = "LAGO GELADO", cena = "ITM_LagoGelado", personagem = 14, desafio = 1, frase = "O .PNG Guy não se reflete no gelo." },
                new Pista { nome = "MONTE EVERESTE", cena = "ITM_Evereste", personagem = 20, desafio = 2, frase = "O Hélder trouxe a prancha. Neve também é água." },
                new Pista { nome = "O DEGELO", cena = "ITM_Degelo", personagem = 1, desafio = 3, frase = "O Kuma hibernava aqui. Hibernava." },
                new Pista { nome = "GRUTA DE GELO", cena = "ITM_GrutaGelo", personagem = 26, desafio = 2, frase = "O fumo roxo vem lá do fundo." } } },
            new Bioma { nome = "DESTRUIÇÃO", frase = "São os mesmos sítios. O Magma já passou por aqui.", cor = "E8562A", foto = "Mapas/canyon_ab",
                karts = new[] { "tanque", "broca", "trex", "diligencia" }, pistas = new[] {
                new Pista { nome = "PORTO EM RUÍNAS", cena = "ITM_PortoRuinas", personagem = 92, desafio = 3, frase = "Já cá estiveste. Estava inteiro." },
                new Pista { nome = "PAULISTA EM RUÍNAS", cena = "ITM_PaulistaRuinas", personagem = 29, desafio = 2, frase = "A Paula veio buscar o que restou." },
                new Pista { nome = "COLÉGIO EM RUÍNAS", cena = "ITM_ColegioRuinas", personagem = 95, desafio = 1, frase = "Hoje não há aulas. Alguém apagou o horário." },
                new Pista { nome = "CANYON", cena = "ITM_Canyon", personagem = 11, desafio = 3, frase = "O Jhonny B. diz que aqui está tudo bem." },
                new Pista { nome = "CANYON · DESFILADEIRO", cena = "ITM_CanyonAB", personagem = 35, desafio = 1, frase = "A nave está à espera lá em baixo." } } },
            new Bioma { nome = "CIDADE MALUCA", frase = "Nada aqui faz sentido. Nem as regras.", cor = "E0389A", foto = "Mapas/hospital",
                karts = new[] { "jdm", "taco", "maca", "pizza" }, pistas = new[] {
                new Pista { nome = "HOSPITAL DO DOUTOR", cena = "ITM_Hospital", personagem = 34, desafio = 1, frase = "O Doutor receita velocidade, de 8 em 8 horas." },
                new Pista { nome = "BOLSA CRIPTO", cena = "ITM_BolsaCripto", personagem = 37, desafio = 2, frase = "O Francisco garante que é só subir." },
                new Pista { nome = "CLUBE DE LITERATURA", cena = "ITM_ClubeLiteratura", personagem = 38, desafio = 1, frase = "Silêncio na sala. Os motores contam." },
                new Pista { nome = "MÓNACO", cena = "ITM_Monaco", personagem = 31, desafio = 2, frase = "O Rui Turbo já deu 40 voltas à tua espera." },
                new Pista { nome = "PIZZARIA ABANDONADA", cena = "ITM_Pizzaria", personagem = 3, desafio = 3, frase = "Não olhes para o palco." } } },
            new Bioma { nome = "GUERRA NO ESPAÇO", frase = "Ninguém sabe quem começou a guerra. Toda a gente dispara.", cor = "6A4AF0", foto = "Mapas/reentrada_ab",
                karts = new[] { "chuveiro", "nave", "ninja", "mecha" }, pistas = new[] {
                new Pista { nome = "PORTO SEGURO", cena = "ITM_PortoSeguro", personagem = 91, desafio = 1, frase = "A malta esperou por ti." },
                new Pista { nome = "BASE MECHA", cena = "ITM_Mecha", personagem = 8, desafio = 3, frase = "O Team Dino Guy grita por ti em cada curva." },
                new Pista { nome = "GALACTIC WAR", cena = "ITM_Galactico", personagem = 25, desafio = 1, frase = "A Mentelisa já sabe para que lado vais virar." },
                new Pista { nome = "GALACTIC WAR · REENTRADA", cena = "ITM_Reentrada", personagem = 36, desafio = 2, frase = "O Aurélio cai com muita elegância." },
                new Pista { nome = "BASE MECHA · AUTODESTRUIÇÃO", cena = "ITM_Autodestruicao", personagem = 17, desafio = 2, frase = "O João o Sujo só queria um chuveiro. Carregou no botão errado." } } },
            new Bioma { nome = "ESPECTRO", frase = "O piloto que nunca aparecia na fotografia.", cor = "B040FF", foto = "Mapas/espectro_ab",
                karts = new[] { "dragao", "pesadelo", "sombras", "coroa" }, pistas = new[] {
                new Pista { nome = "DINO vs MAGMA", cena = "ITM_Batalha", personagem = 5, desafio = 3, frase = "O Dino está cansado, mas ainda corre." },
                new Pista { nome = "RIO DE LAVA", cena = "ITM_RioLava", personagem = 13, desafio = 2, frase = "O Magma não perde há milhões de anos." },
                new Pista { nome = "MECHA vs ESPECTRO", cena = "ITM_MechaEspectro", personagem = 2, desafio = 3, frase = "O fato Mecha é teu, se o apanhares." },
                new Pista { nome = "QUEDA DO ESPECTRO", cena = "ITM_EspectroAB", personagem = 94, desafio = 2, frase = "Há alguém acorrentado lá em baixo." },
                new Pista { nome = "REINO DO ESPECTRO", cena = "ITM_Espectro", personagem = 21, desafio = 1, frase = "3 voltas. Ele contra a malta toda." } } }
        };

        public static readonly Bioma[] Biomas = SoOsQueExistem();
        static Bioma[] SoOsQueExistem()
        {
            var l = new Bioma[Plano.Length];
            for (int b = 0; b < l.Length; b++)
            {
                l[b] = Plano[b]; var ps = new List<Pista>();
                foreach (var p in Plano[b].pistas) if (ITMMapas.Indice(p.cena) >= 0) ps.Add(p);
                l[b].pistas = ps.ToArray();
            }
            return l;
        }
        public const int NEventos = 5, EventoDesbloqueio = 4;
        public static int NPistas(int b) { return Biomas[Mathf.Clamp(b, 0, Biomas.Length - 1)].pistas.Length; }
        public static int PistaBoss(int b) { return NPistas(b) - 1; }
        public static bool EBoss(int b, int p) { return p == PistaBoss(b); }
        public const int Magma = 13;   // cai a meio do último capítulo, mas o duelo é de boss (3 rondas)
        public static bool DueloBoss(int b, int p) { return EBoss(b, p) || Biomas[b].pistas[p].personagem == Magma; }
        public static int RondasPara(int b, int p) { return DueloBoss(b, p) ? 3 : 1; }
        public static bool MagmaCaiu { get { int mb, mp; return OndeGanha(Magma, out mb, out mp) && PistaFeita(mb, mp); } }
        public static int Desafio(int b, int p) { return Mathf.Clamp(Biomas[b].pistas[p].desafio, 1, 3); }
        public static bool TemEvento(int b, int p, int e) { return e == 0 || e == EventoDesbloqueio || e == Desafio(b, p); }
        public static int EstrelasMax(int b) { return NPistas(b) * 6; }
        public static int EstrelasMaxTotal { get { int n = 0; for (int b = 0; b < Biomas.Length; b++) n += EstrelasMax(b); return n; } }
        public static int MapasTotal { get { int n = 0; for (int b = 0; b < Biomas.Length; b++) n += NPistas(b); return n; } }
        const int TrocoAmostras = 760;   // ~1,5 km (amostras de 2 m)

        // ------------------------------------------------------------ estado da corrida em curso
        public static bool Ativo;
        public static int B, P, E;          // bioma, pista, evento
        public static int RondaAtual;       // 0..2 no desbloqueio
        public static int FocoBioma = -1, FocoPista = -1;   // o ecrã da história abre aqui

        public static Bioma BiomaAtual { get { return Biomas[Mathf.Clamp(B, 0, Biomas.Length - 1)]; } }
        public static Pista PistaAtual { get { return BiomaAtual.pistas[Mathf.Clamp(P, 0, NPistas(B) - 1)]; } }
        public static bool EmDesbloqueio { get { return Ativo && E == EventoDesbloqueio; } }
        public static bool EmCacada { get { return Ativo && E == 3; } }
        public static bool EmCronometro { get { return Ativo && E == 2; } }
        public static bool EmPistaBoss { get { return Ativo && DueloBoss(B, P); } }
        // na 3.ª ronda do boss os outros 4 bots também correm (no combate final já na 1.ª: são as sombras)
        public static bool BossComEscolta { get { return EmDesbloqueio && DueloBoss(B, P) && (RondaAtual >= 2 || EmFinal && RondaAtual == 0); } }
        // o combate final (Reino do Espectro): 3 rondas com regras próprias — ver ITMEspectroFinal
        public static bool EmFinal { get { return EmDesbloqueio && B == Biomas.Length - 1 && EBoss(B, P); } }
        public static bool FinalVencido;   // a barra de vida chegou a zero na 3.ª ronda

        // rival do desbloqueio: o personagem da pista
        public static int Rival(int b, int p) { int id = Biomas[b].pistas[p].personagem; return id >= 0 ? id : 0; }

        public static void Sair() { Ativo = false; }

        // ------------------------------------------------------------ guardado
        // guardado pelo NOME DA CENA (ITM_H2_E_<cena>_<evento>): pode mudar-se a ordem dos mapas sem ninguém perder estrelas
        public static string K(string tipo, int b, int p, int e = -1) { return "ITM_H2_" + tipo + "_" + (p < 0 ? IdsBioma[b] : Biomas[b].pistas[p].cena) + (e >= 0 ? "_" + e : ""); }
        public static int Estrelas(int b, int p, int e) { return PlayerPrefs.GetInt(K("E", b, p, e), 0); }
        public static int EstrelasPista(int b, int p) { return Estrelas(b, p, 0) + Estrelas(b, p, Desafio(b, p)); }
        public static int EstrelasBioma(int b) { int n = 0; for (int p = 0; p < NPistas(b); p++) n += EstrelasPista(b, p); return n; }
        static int EstrelasSemBoss(int b) { return EstrelasBioma(b) - EstrelasPista(b, PistaBoss(b)); }
        public static int Feitas(int b, bool comBoss = false) { int n = 0; for (int p = 0; p < NPistas(b) - (comBoss ? 0 : 1); p++) if (PistaFeita(b, p)) n++; return n; }
        public static int EstrelasTotal() { int n = 0; for (int b = 0; b < Biomas.Length; b++) n += EstrelasBioma(b); return n; }
        public static int Rondas(int b, int p) { return PlayerPrefs.GetInt(K("R", b, p), 0); }
        public static bool PistaFeita(int b, int p) { return Rondas(b, p) >= RondasPara(b, p); }
        static bool Adm { get { return ITMProgresso.Flag("adm_historia"); } }

        public static bool BiomaAberto(int b)
        {
            if (b <= 0) return true;
            if (b >= Biomas.Length) return false;
            return Adm || PistaFeita(b - 1, PistaBoss(b - 1));
        }
        public static bool PistaAberta(int b, int p)
        {
            if (!BiomaAberto(b)) return false;
            if (Adm || PistaFeita(b, p)) return true;
            if (EBoss(b, p)) return EstrelasSemBoss(b) >= EstrelasBiomaParaBoss(b);
            int passos = Mathf.Max(Feitas(b), EstrelasSemBoss(b) / 3);
            return p < (b == 0 && passos == 0 ? 1 : 2 + passos);   // no Porto começa-se só com o tutorial
        }
        public static int EstrelasParaDesbloqueio(int b, int p) { return EBoss(b, p) ? 0 : 3; }
        public static int EstrelasBiomaParaBoss(int b) { return 3 * (NPistas(b) - 1); }   // metade: Porto 12 de 24, Brasil 18 de 36...
        // A ÚLTIMA CORRIDA faz-se com o KART COROA no nível LENDA (pedido do Augusto): "" = já o tens
        static bool EFinal(int b, int p) { return b == Biomas.Length - 1 && EBoss(b, p); }
        public static string FaltaCoroa(int b, int p)
        {
            if (!EFinal(b, p) || Adm) return "";
            if (!Tem("coroa")) return "compra o KART COROA";
            int n = ITMGaragemTeste.NivelDe("coroa"); return n >= 5 ? "" : "melhora o KART COROA até LENDA (está no nível " + n + ")";
        }
        public static bool DesbloqueioAberto(int b, int p)
        {
            if (!PistaAberta(b, p) || FaltaCoroa(b, p) != "") return false;
            return Adm || PistaFeita(b, p) || EstrelasPista(b, p) >= EstrelasParaDesbloqueio(b, p);
        }
        // o que falta para abrir ("" se já está aberto)
        public static string FaltaDesbloqueio(int b, int p)
        {
            if (DesbloqueioAberto(b, p)) return "";
            if (!PistaAberta(b, p)) return FaltaPista(b, p);
            if (FaltaCoroa(b, p) != "") return FaltaCoroa(b, p);
            int f = EstrelasParaDesbloqueio(b, p) - EstrelasPista(b, p); return "falta" + (f > 1 ? "m " : " ") + f + " ★ neste mapa";
        }
        public static string FaltaPista(int b, int p)
        {
            if (PistaAberta(b, p)) return "";
            if (!BiomaAberto(b)) return "vence o boss do capítulo " + b;
            return EBoss(b, p) ? "abre com " + EstrelasBiomaParaBoss(b) + " ★ (tens " + EstrelasSemBoss(b) + ")" : "ganha mais ★ ou um duelo";
        }
        public static bool BiomaFeito(int b) { return b >= 0 && b < Biomas.Length && PistaFeita(b, PistaBoss(b)); }

        // o marcador: 15 contra 15; quem perde um duelo contigo passa para a Team Dino
        public static int NaTeamDino()
        {
            int n = 0;
            for (int id = 0; id < ITMPersonagens.ITMElenco.Total; id++)
            {
                int casa = ITMEquipas.Casa(id), hb, hp;
                if (casa == 1 || casa == 2 && OndeGanha(id, out hb, out hp) && PistaFeita(hb, hp)) n++;
            }
            return n;
        }

        // free play: um mapa abre quando chegas à pista dele na história
        // (o 1.º mapa de cada capítulo está sempre aberto na corrida livre)
        public static bool MapaAberto(string cena)
        {
            if (string.IsNullOrEmpty(cena) || Adm) return true;
            if (ITMProgresso.Flag("adm_mapa_" + cena)) return true;   // V2.1p: mapa aberto no painel de admin
            if (ITMEventoSemana.Ativo && ITMEventoSemana.Atual.cena == cena) return true;   // o mapa do evento da semana
            bool existe = false;
            for (int b = 0; b < Biomas.Length; b++)
                for (int p = 0; p < NPistas(b); p++)
                {
                    if (Biomas[b].pistas[p].cena != cena) continue;
                    existe = true;
                    if (p == 0 || PistaAberta(b, p)) return true;
                }
            return !existe;
        }

        // onde se ganha um personagem (para os textos do ecrã de personagens)
        public static bool OndeGanha(int id, out int b, out int p)
        {
            for (b = 0; b < Biomas.Length; b++)
                for (p = 0; p < NPistas(b); p++)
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
                for (p = 0; p < NPistas(b); p++) if (PistaAberta(b, p) && !PistaFeita(b, p)) return;
            }
            b = Mathf.Clamp(b - 1, 0, Biomas.Length - 1); p = PistaBoss(b);
        }

        // ------------------------------------------------------------ regras da corrida
        public static int Dificuldade { get { return new[] { 1, 1, 1, 2, 2, 3, 3 }[Mathf.Clamp(B, 0, 6)]; } }
        // V2.1q: os rivais do desbloqueio ficam mais fortes de bioma para bioma (Porto 0,55/0,70/0,85 ... Espectro 0,95/1/1)
        public static float HabilidadeBots
        {
            get
            {
                if (EmDesbloqueio) return Mathf.Min(1f, 0.70f + 0.05f * Mathf.Clamp(B, 0, 6) + 0.13f * Mathf.Clamp(RondaAtual, 0, 2) + (DueloBoss(B, P) ? 0.05f : 0f));
                return new[] { 0.68f, 0.74f, 0.80f, 0.86f, 0.91f, 0.96f, 1f }[Mathf.Clamp(B, 0, 6)];   // V2.1s: mais difíceis   // V2.1r: mais difíceis (eram 0,45 ... 1)
            }
        }
        // velocidade do rival no desbloqueio: perto da do jogador e cada ronda um pouco mais (o boss do bioma ainda mais)
        // V2.1r DIFICULDADE A SÉRIO (Augusto: "ganhei ao boss com o kart inicial sem melhorias"): o rival já não copia a
        // velocidade do teu kart. Anda a uma velocidade FIXA do bioma: entre o 1.º kart do bioma sem melhorias e o melhor
        // kart do bioma no LENDA, a subir com a pista e a ronda. Ex. Porto A-B: pista 1 ronda 1 ≈ 113 km/h ...
        // boss ronda 3 ≈ 125,6 km/h (o Trono LENDA faz 127). Para o boss é preciso melhorar o kart ou ter o melhor do bioma.
        // 0 no 1.º mapa do capítulo, 3 no boss, tenha ele 3 ou 7 mapas
        static float PassoP { get { return 3f * P / Mathf.Max(1, NPistas(B) - 1); } }
        public static float KmhRival(float kmhJogador, bool ab = true)
        {
            var ks = BiomaAtual.karts;
            int k0 = ITMGaragemTeste.IndiceKart(ks[0]), k3 = ITMGaragemTeste.IndiceKart(ks[ks.Length - 1]);
            float lento = ITMGaragemTeste.Kmh(k0, 0, ab), rapido = ITMGaragemTeste.Kmh(k3, ITMGaragemTeste.Segmentos, ab);
            float prog = Mathf.Clamp(0.16f + 0.22f * PassoP + 0.08f * Mathf.Clamp(RondaAtual, 0, 2) + (DueloBoss(B, P) ? 0.05f : 0f), 0f, 0.92f);   // V2.1s: +0,04 (o boss continua com teto de 0,92)
            return Mathf.Lerp(lento, rapido, prog);
        }
        // os bots normais dos 4 eventos: um pouco abaixo do rival da mesma pista (1.ª ronda)
        public static float KmhBots(bool ab)
        {
            var ks = BiomaAtual.karts;
            int k0 = ITMGaragemTeste.IndiceKart(ks[0]), k3 = ITMGaragemTeste.IndiceKart(ks[ks.Length - 1]);
            float lento = ITMGaragemTeste.Kmh(k0, 0, ab), rapido = ITMGaragemTeste.Kmh(k3, ITMGaragemTeste.Segmentos, ab);
            return Mathf.Lerp(lento, rapido, Mathf.Clamp01(0.14f + 0.2f * PassoP));   // V2.1s: era 0,05 + 0,2 por pista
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
            return "1 contra 1. Ganha e a personagem fica contigo.";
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
            bool magma = ITMEquipas.Casa(Rival(B, P)) == 2; int nr = RondasPara(B, P);
            if (EmFinal) return derrota ? "ISTO NÃO ACABA AQUI." : new[] { "PRIMEIRO, AS VOSSAS SOMBRAS.", "TROQUEM DE PILOTO À VONTADE. EU NÃO ME CANSO.", "JÁ GANHEI ESTA CORRIDA NOUTRO MUNDO." }[Mathf.Clamp(RondaAtual, 0, 2)];
            if (derrota) return RondaAtual >= nr - 1 ? (magma ? "ESTÁ BEM, MUDO DE EQUIPA. MAS FICO COM O BONÉ." : "BOA! VAMOS JUNTOS, TEAM DINO!") : "SORTE DE PRINCIPIANTE. A PRÓXIMA RONDA É MAIS A SÉRIO!";
            if (nr == 1) return magma ? n + ": A TEAM MAGMA NÃO PERDE!" : n + ": MOSTRA-ME O QUE VALES, COLEGA.";
            string[] f = { n + " DESAFIA-TE! VAMOS VER SE AGUENTAS O MEU RITMO.", "RONDA 2: AGORA JÁ NÃO ESTOU A BRINCAR.", "RONDA FINAL. SE GANHARES, CORRO NA TUA EQUIPA." };
            return f[Mathf.Clamp(RondaAtual, 0, 2)];
        }
        public static readonly string[] FalasRival = { "EI! ESSA FOI SÓ SORTE!", "COMES O MEU PÓ!", "A META JÁ É MINHA!", "MODO FÚRIA!" };

        // ------------------------------------------------------------ começar um evento
        public static void Comecar(int b, int p, int e)
        {
            // V2.1r: porta única — um boss/rival fechado nunca arranca, venha o pedido de onde vier
            if (!PistaAberta(b, p) || (e == EventoDesbloqueio && !DesbloqueioAberto(b, p))) { Debug.LogWarning("ITM História: pista/desbloqueio fechado (" + b + "," + p + "," + e + ")"); return; }
            B = Mathf.Clamp(b, 0, Biomas.Length - 1); P = Mathf.Clamp(p, 0, NPistas(B) - 1); E = TemEvento(B, P, e) ? e : 0;
            RondaAtual = Mathf.Clamp(Rondas(B, P), 0, RondasPara(B, P) - 1); FinalVencido = false;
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
            if (EmFinal && Tem("coroa")) { ITMGaragemTeste.PrepararKartCorrida("coroa"); return; }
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
                int nr = RondasPara(b, p); bool boss = nr > 1;
                r.passou = lugar == 1 || (EmFinal && RondaAtual == 2 && FinalVencido); FinalVencido = false;
                if (r.passou)
                {
                    int novas = Mathf.Max(Rondas(b, p), RondaAtual + 1);
                    PlayerPrefs.SetInt(K("R", b, p), novas);
                    int ganho = boss ? 100 * (RondaAtual + 1) : 200; ITMLoja.Ganhar(ganho); r.premio = "+" + ganho + " moedas";
                    if (novas >= nr && RondaAtual == nr - 1) PistaCompleta(b, p, ref r);
                    else r.texto = "RONDA " + (RondaAtual + 1) + " GANHA! FALTAM " + (nr - novas) + " CONTRA " + nomeRival;
                    RondaAtual = Mathf.Min(novas, nr - 1);
                }
                else r.texto = "AINDA NÃO: GANHA A " + nomeRival + (boss ? " PARA PASSAR A RONDA " + (RondaAtual + 1) : "");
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
                int moedas = (est - r.antes) * 60;
                ITMLoja.Ganhar(moedas);
                int joias = pistaDepois / 3 - pistaAntes / 3;   // 1 joia a cada 3 estrelas novas na pista
                if (joias > 0) ITMGemas.Ganhar(joias, "estrelas da história");
                r.premio = "+" + moedas + " moedas" + (joias > 0 ? " · +" + joias + " joia" + (joias > 1 ? "s" : "") : "");
                if (EstrelasBioma(b) >= EstrelasMax(b) && PlayerPrefs.GetInt(K("T", b, -1), 0) == 0)
                {
                    PlayerPrefs.SetInt(K("T", b, -1), 1);
                    ITMGemas.Ganhar(ITMGemas.PorBiomaPerfeito, "todas as estrelas do " + Biomas[b].nome);
                }
                bool abriu = !abertoAntes && DesbloqueioAberto(b, p);
                r.texto = "+" + (est - r.antes) + " ★ NOVA" + (est - r.antes > 1 ? "S" : "") + (abriu ? " · O DUELO COM " + nomeRival + " ABRIU!" : "");
            }
            else r.texto = est > 0 ? "JÁ TINHAS " + r.antes + " ★ NESTE EVENTO" : "SEM ESTRELAS DESTA VEZ";
            PlayerPrefs.Save();
            Ultimo = r;
            return r;
        }

        public const int DeusDaMorte = 97;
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
                string nm = ITMPersonagens.ITMElenco.Nomes[id].ToUpperInvariant(); bool magma = ITMEquipas.Casa(id) == 2;
                r.texto = id == 2 ? "O FATO MECHA É TEU!" : magma ? nm + " PASSOU PARA A TEAM DINO!" : nm + " JUNTOU-SE A TI!";
                if (id == Magma) ITMGemas.Ganhar(ITMGemas.PorBoss, "o Magma caiu");
                ITMAvisos.Mostrar("PERSONAGEM NOVA: " + nm, "Já a podes escolher na garagem.", ITMUI.Amarelo);
            }
            if (id < 0) { ITMLoja.Ganhar(150); r.texto = "DUELO GANHO!"; }
            KartsDoCapitulo(b, ref r);
            if (EBoss(b, p))
            {
                r.biomaFeito = true;
                foreach (var pp in Plano[b].pistas)   // personagens de mapas que ainda não existem
                    if (pp.personagem >= 0 && ITMMapas.Indice(pp.cena) < 0 && !ITMLoja.PilotoDesbloqueado(pp.personagem)) { ITMLoja.DarPiloto(pp.personagem); extra += " · " + ITMPersonagens.ITMElenco.Nomes[pp.personagem].ToUpperInvariant() + " VEIO TAMBÉM"; }
                ITMGemas.Ganhar(ITMGemas.PorBoss, "boss: " + bi.nome);
                if (b + 1 < Biomas.Length)
                {
                    Dar(Biomas[b + 1].karts[0]);
                    extra += " · CAPÍTULO " + (b + 2) + " ABERTO: " + Biomas[b + 1].nome;
                }
                else
                {
                    extra += " · A MALTA VENCEU!";
                    // V2.1q: o Espectro vencido abre todos os POSSUÍDOS (antes era a taça antiga) e mostra o ecrã da vitória final
                    if (PlayerPrefs.GetInt("ITM_TodosPossuidos", 0) == 0)
                    {
                        PlayerPrefs.SetInt("ITM_TodosPossuidos", 1);
                        ITMAvisos.Mostrar("O ESPECTRO POSSUIU TODOS!", "todas as versões POSSUÍDO estão abertas", ITMUI.Hex("B040FF"));
                    }
                    if (!ITMLoja.PilotoDesbloqueado(DeusDaMorte)) { ITMLoja.DarPiloto(DeusDaMorte); ITMAvisos.Mostrar("DYAZE DEUS DA MORTE", "as correntes partiram-se: já o podes escolher", ITMUI.Hex("FF7A1A")); }
                    if (PlayerPrefs.GetInt("ITM_VitoriaFinal", 0) == 0) { PlayerPrefs.SetInt("ITM_VitoriaFinal", 1); ITMVitoriaFinal.Pendente = true; }
                }
            }
            r.texto += extra;
            PlayerPrefs.Save();
        }

        // karts do capítulo pelo que já fizeste (dar duas vezes não faz mal)
        static void KartsDoCapitulo(int b, ref Resultado r)
        {
            if (b >= Biomas.Length) return;
            var ks = Biomas[b].karts; int meio = Mathf.Max(1, NPistas(b) / 2), f = Feitas(b), n = 1;
            if (ks.Length > 3) { if (f >= 1) n = 2; if (f >= meio) n = 3; } else if (f >= meio) n = 2;
            if (BiomaFeito(b)) n = ks.Length;
            for (int i = 0; i < n; i++) if (ks[i] != "coroa" && !Tem(ks[i])) { Dar(ks[i]); int ki = ITMGaragemTeste.IndiceKart(ks[i]); r.texto += " · KART NOVO: " + (ki >= 0 ? ITMGaragemTeste.NomeKart(ki) : ks[i].ToUpperInvariant()); }
        }
    }
}
