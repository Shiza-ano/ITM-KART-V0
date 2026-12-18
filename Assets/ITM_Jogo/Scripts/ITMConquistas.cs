using System;
using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;

namespace ITMJogo
{
    // Resultado de uma corrida para um jogador (é o que alimenta conquistas, desafios e maestria).
    public class ITMResultado
    {
        public int jogador, lugar, total, piloto, dificuldade;
        public string mapa, kart;
        public ITMModo.Modo modo;
        public ITMStatsCorrida stats;
        public bool recordeBatido;
        public bool Venceu { get { return lugar == 1 && modo != ITMModo.Modo.ContraRelogio; } }
        public bool Ultimo { get { return total > 1 && lugar == total && modo != ITMModo.Modo.ContraRelogio; } }
    }

    // 30 conquistas, cada uma dá moedas e um título com o nome dela (as 5 últimas são "missões" de títulos especiais).
    public static class ITMConquistas
    {
        public struct Def
        {
            public string nome, descricao;
            public int moedas;
            public bool secreta;   // v0.9o: aparece como "???" no perfil até ser feita
            public Def(string n, string d, int m, bool s = false) { nome = n; descricao = d; moedas = m; secreta = s; }
        }

        public static readonly Def[] Lista =
        {
            new Def("HIGIENE EM DIA", "Ganha uma corrida com o João o Sujo e outra com o João o Limpo.", 300),
            new Def("O PAULO MULTIVERSO", "Ganha corridas com as 5 versões do Paulo: Paulo, Mecha, Animatronic, Golden e Paula.", 400),
            new Def("SEM TRAVÕES, SEM LIMITES", "Acaba no pódio sem tocar uma única vez no travão.", 200),
            new Def("PAPEL CARTÃO DE OURO", "Fica em último lugar 3 corridas seguidas. Alguém tinha de ser.", 150),
            new Def("PIÃO DO CAMPEÃO", "Ganha uma corrida depois de seres atingido 5 vezes nela.", 300),
            new Def("ULTRA INSTINTO", "Faz 3 ULTRA mini-turbos (roxos) na mesma corrida.", 250),
            new Def("O ESCUDO É DE CHUMBO", "Bloqueia 2 ataques com o escudo na mesma corrida.", 200),
            new Def("FRANCESINHA COM MOLHO", "Ganha no PORTO (circuito ou Ribeira Abaixo) com a Francesinha ao volante.", 250),
            new Def("CHUTEIRA DE OURO", "Acerta 3 karts com a BOLA na mesma corrida.", 300),
            new Def("RAIO QUE O PARTA", "Usa a TROVOADA em último lugar e acaba no pódio.", 300),
            new Def("DINOS NÃO SE EXTINGUEM", "Ganha no CANYON (circuito ou desfiladeiro) com o Dino ou o Mecha Dino.", 250),
            new Def("CRIA DA FAVELA", "Ganha no RIO (circuito ou Morro Abaixo) com o Cria do Rio.", 250),
            new Def("MUSCULADO DEMAIS PARA TRAVAR", "Ganha no INSANO com o Santos Gym.", 400),
            new Def("SIX SEVEN", "Acaba uma corrida com exatamente 67 moedas apanhadas (ou a carteira a acabar em 67).", 167),
            new Def("ARRANQUE DE FÓRMULA 1", "Faz 5 arranques perfeitos seguidos (acelera logo que as luzes vermelhas apagam).", 300),
            new Def("MOTOR AFOGADO, CORAÇÃO QUENTE", "Afoga o motor no arranque e mesmo assim ganha.", 250),
            new Def("PÉ NO VÁCUO", "Apanha 4 vácuos (cola-te atrás de um kart) na mesma corrida.", 200),
            new Def("TURISTA ACIDENTAL", "Sai da pista 5 vezes na mesma corrida. A paisagem é bonita.", 100),
            new Def("FOTO-FINISH", "Ganha uma corrida estando em 2.º ou pior a 10% da meta.", 300),
            new Def("COLECIONADOR DE PNGs", "Desbloqueia 10 personagens.", 400),
            new Def("PASSAPORTE CARIMBADO", "Corre em todos os mapas do jogo.", 500),   // V2.1m: era "VOLTA AO MUNDO" (igual ao modo história)
            new Def("DONO DO BIOMA", "Vence o BOSS de um bioma no MODO HISTÓRIA.", 300),   // V2.1m: era o boss de uma taça antiga
            new Def("FANTASMA DE TI MESMO", "Bate o teu próprio recorde no contra-relógio 3 vezes.", 300),
            new Def("RIVAL DE ESTIMAÇÃO", "Fica à frente do outro jogador em 3 corridas de 2 JOGADORES.", 300),
            new Def("MIDAS DO ITM", "Desbloqueia a versão DOURADA de qualquer personagem.", 500),
            // títulos especiais (v0.6)
            new Def("TIPO EH, TIPO AN, TIPO NADA HAVER", "Fica em 2.º lugar 3 corridas seguidas. Quase... tipo, nada haver.", 250),
            new Def("AURA + EGO", "Ganha 3 corridas seguidas no DIFÍCIL ou no INSANO.", 400),
            new Def("MORANGUETE", "Ganha 3 corridas com a Paula.", 300),
            new Def("ABACATUDO", "Numa só corrida: usa 6 itens e apanha 20 moedas. Apanha tudo!", 300),
            new Def("42", "Faz 42 corridas. A resposta para tudo.", 420),
            // v0.9o: conquista SECRETA (índice 30): ver os créditos até ao fim
            new Def("FATURA CLAUDE 22€", "Viste os créditos até ao fim. Alguém tinha de pagar a assinatura.", 22, true),
            // REMAKE: feitos da condução nova e dos poderes (31-40)
            new Def("SALTO DE FÉ", "Faz 5 saltos carregados na mesma corrida.", 250),
            new Def("DEVOLVE AO REMETENTE", "Devolve 2 ataques com a CAMISA DO BAIANO (ou outro reflexo) na mesma corrida.", 300),
            new Def("GUARDA-COSTAS", "Bloqueia 3 ataques com um item seguro atrás do kart na mesma corrida.", 300),
            new Def("O PODER DE TODOS", "Usa o poder de 10 personagens diferentes.", 400),
            new Def("DE ÚLTIMO A PRIMEIRO", "Ganha uma corrida depois de teres estado em último.", 300),
            new Def("SEM UM ARRANHÃO", "Ganha uma corrida sem seres atingido uma única vez.", 300),
            new Def("LENDA NA GARAGEM", "Ganha uma corrida com um kart no nível LENDA.", 250),
            new Def("PNEUS DE NEVE", "Ganha uma corrida com o clima NEVE.", 250),
            new Def("PACIFISTA", "Acaba no pódio sem usar nenhum item de ataque.", 250),
            new Def("CADERNETA CHEIA", "Completa as 5 missões de 5 personagens.", 500),
        };

        public static int Total { get { return Lista.Length; } }
        public const int Creditos = 30;
        public static string Nome(int i) { return i >= 0 && i < Lista.Length ? Lista[i].nome : ""; }
        public static bool Feita(int i) { return PlayerPrefs.GetInt("ITM_Conq_" + i, 0) == 1; }

        public static int Feitas()
        {
            int n = 0;
            for (int i = 0; i < Total; i++) if (Feita(i)) n++;
            return n;
        }

        // contadores usados aqui (para o "repor progresso")
        public static readonly string[] ChavesContadores = { "ultimos_seguidos", "arranques_seguidos", "recordes_batidos", "dourados", "pratas", "corridas", "vitorias", "miniturbos",
                                                             "segundos_seguidos", "vit_dificeis_seguidas", "vit_29", "frente_2j" };

        public static void Dar(int i)
        {
            if (i < 0 || i >= Total || Feita(i)) return;
            PlayerPrefs.SetInt("ITM_Conq_" + i, 1);
            ITMLoja.Ganhar(Lista[i].moedas);
            ITMProgresso.DesbloquearTitulo("c:" + i);
            PlayerPrefs.Save();
            ITMAvisos.Mostrar("CONQUISTA: " + Lista[i].nome, "+" + Lista[i].moedas + " moedas · novo título desbloqueado", ITMUI.Amarelo);
        }

        // progresso das conquistas que se vão juntando ("3/5"); "" nas outras
        public static string Progresso(int i)
        {
            switch (i)
            {
                case 0: return (ITMProgresso.Flag("ganhou_17") ? 1 : 0) + (ITMProgresso.Flag("ganhou_24") ? 1 : 0) + "/2";
                case 1: return Mathf.Min(5, VersoesPaulo()) + "/5";
                case 3: return Mathf.Min(3, ITMProgresso.Contador("ultimos_seguidos")) + "/3";
                case 14: return Mathf.Min(5, ITMProgresso.Contador("arranques_seguidos")) + "/5";
                case 19: return Mathf.Min(10, Desbloqueadas()) + "/10";
                case 20: return MapasCorridos() + "/" + MapasExistentes();
                case 22: return Mathf.Min(3, ITMProgresso.Contador("recordes_batidos")) + "/3";
                case 25: return Mathf.Min(3, ITMProgresso.Contador("segundos_seguidos")) + "/3";
                case 26: return Mathf.Min(3, ITMProgresso.Contador("vit_dificeis_seguidas")) + "/3";
                case 27: return Mathf.Min(3, ITMProgresso.Contador("vit_29")) + "/3";
                case 29: return Mathf.Min(42, ITMProgresso.Contador("corridas")) + "/42";
                case 23: return Mathf.Min(3, ITMProgresso.Contador("frente_2j")) + "/3";
                case 34: return Mathf.Min(10, PoderesUsados()) + "/10";
            }
            return "";
        }

        static readonly int[] versoesPaulo = { 0, 2, 3, 4, 29 };   // V2.1n: o Paulo Judo saiu
        static int VersoesPaulo()
        {
            int n = 0;
            foreach (var id in versoesPaulo) if (ITMProgresso.Flag("ganhou_" + id)) n++;
            return n;
        }

        static int Desbloqueadas()
        {
            int n = 0;
            for (int i = 0; i < ITMElenco.Total; i++) if (!ITMSkins.Removido(i) && ITMLoja.PilotoDesbloqueado(i)) n++;
            return n;
        }

        static int MapasCorridos()
        {
            int n = 0;
            foreach (var m in ITMMapas.Lista) if (m.Existe && ITMProgresso.Flag("corrido_" + m.cena)) n++;
            return n;
        }
        // V2.1m: só os mapas que existem mesmo (antes contava a lista toda e a conquista podia ficar impossível)
        static int MapasExistentes() { int n = 0; foreach (var m in ITMMapas.Lista) if (m.Existe) n++; return Mathf.Max(1, n); }

        // ------------------------------------------------------------ verificações
        public static void FimCorrida(ITMResultado r)
        {
            var s = r.stats ?? new ITMStatsCorrida();
            bool corrida = r.modo != ITMModo.Modo.ContraRelogio;
            ITMDesbloqueios.FimCorrida(r);
            ITMProgresso.Marcar("corrido_" + r.mapa);
            if (corrida)
            {
                if (r.Venceu) ITMProgresso.Marcar("ganhou_" + r.piloto);
                if (r.Ultimo) ITMProgresso.Somar("ultimos_seguidos"); else ITMProgresso.Definir("ultimos_seguidos", 0);
                if (s.arranque == 1) ITMProgresso.Somar("arranques_seguidos"); else ITMProgresso.Definir("arranques_seguidos", 0);

                if (ITMProgresso.Flag("ganhou_17") && ITMProgresso.Flag("ganhou_24")) Dar(0);
                if (VersoesPaulo() >= 5) Dar(1);
                if (r.lugar <= 3 && !s.travou) Dar(2);
                if (ITMProgresso.Contador("ultimos_seguidos") >= 3) Dar(3);
                if (r.Venceu && s.atingido >= 5) Dar(4);
                if (s.ultraTurbos >= 3) Dar(5);
                if (s.escudoSalvou >= 2) Dar(6);
                if (r.Venceu && r.piloto == 16 && (r.mapa == "ITM_Porto" || r.mapa == "ITM_PortoAB")) Dar(7);
                if (s.acertosBola >= 3) Dar(8);
                if (s.trovoadaEmUltimo && r.lugar <= 3) Dar(9);
                if (r.Venceu && (r.piloto == 5 || r.piloto == 6) && (r.mapa == "ITM_Canyon" || r.mapa == "ITM_CanyonAB")) Dar(10);
                if (r.Venceu && r.piloto == 22 && (r.mapa == "ITM_Favela" || r.mapa == "ITM_RioAB")) Dar(11);
                if (r.Venceu && r.piloto == 19 && r.dificuldade >= 3) Dar(12);
                if (ITMProgresso.Contador("arranques_seguidos") >= 5) Dar(14);
                if (r.Venceu && s.arranque == -1) Dar(15);
                if (s.vacuos >= 4) Dar(16);
                if (s.foraPista >= 5) Dar(17);
                if (r.Venceu && s.posicaoAntesDoFim >= 2 && s.posicaoAntesDoFim < 99) Dar(18);
                // títulos especiais
                if (r.lugar == 2) ITMProgresso.Somar("segundos_seguidos"); else ITMProgresso.Definir("segundos_seguidos", 0);
                if (ITMProgresso.Contador("segundos_seguidos") >= 3) Dar(25);
                if (r.Venceu && r.dificuldade >= 2) ITMProgresso.Somar("vit_dificeis_seguidas"); else ITMProgresso.Definir("vit_dificeis_seguidas", 0);
                if (ITMProgresso.Contador("vit_dificeis_seguidas") >= 3) Dar(26);
                if (r.Venceu && r.piloto == 29 && ITMProgresso.Somar("vit_29") >= 3) Dar(27);
                if (s.itensUsados >= 6 && s.moedas >= 20) Dar(28);
                if (s.saltosCarregados >= 5) Dar(31);
                if (s.refletidos >= 2) Dar(32);
                if (s.bloqueiosAtras >= 3) Dar(33);
                if (r.Venceu && s.foiUltimo) Dar(35);
                if (r.Venceu && s.atingido == 0) Dar(36);
                if (r.Venceu && ITMGaragemTeste.AtivoNaCorrida && ITMGaragemTeste.NivelDe(r.jogador) >= 5) Dar(37);
                if (r.Venceu && ITMCondicoes.Atual == ITMCondicoes.Clima.Neve) Dar(38);
                if (r.lugar <= 3 && !s.usouItemDeAtaque) Dar(39);
                // v0.9o: 2 jogadores — ficar à frente do outro jogador conta para o RIVAL DE ESTIMAÇÃO
                var pst = ITMPista.Atual;
                if (pst != null && pst.KartJogador != null && pst.KartJogador2 != null)
                {
                    var outro = r.jogador == 2 ? pst.KartJogador : pst.KartJogador2;
                    if (r.lugar < pst.Posicao(outro) && ITMProgresso.Somar("frente_2j") >= 3) Dar(23);
                }
            }
            if (s.moedas == 67 || (corrida && r.jogador == 1 && ITMPista.Moedas == 67) || ITMLoja.Moedas % 100 == 67) Dar(13);
            if (r.recordeBatido && ITMProgresso.Somar("recordes_batidos", 0) >= 3) Dar(22);
            Verificar();
            ITMCarreira.FimCorrida(r);   // REMAKE: medalhas da carreira
        }

        static int PoderesUsados() { int n = 0; foreach (var b in ITMMissoes.Bases()) if (ITMProgresso.Flag("poder_" + b)) n++; return n; }

        // conquistas que não dependem de uma corrida (coleção, troféus, dourados)
        public static void Verificar()
        {
            if (Desbloqueadas() >= 10) Dar(19);
            if (MapasCorridos() >= MapasExistentes()) Dar(20);
            if (ITMHistoria.BiomaFeito(0) || ITMHistoria.BiomaFeito(1) || ITMHistoria.BiomaFeito(2) || ITMHistoria.BiomaFeito(3) || ITMHistoria.BiomaFeito(4) || ITMHistoria.BiomaFeito(5)) Dar(21);
            if (ITMProgresso.Contador("dourados") >= 1) Dar(24);
            if (ITMProgresso.Contador("corridas") >= 42) Dar(29);
            if (PoderesUsados() >= 10) Dar(34);
            { int n = 0; foreach (var b in ITMMissoes.Bases()) if (ITMMissoes.FeitasDe(b) == ITMMissoes.PorPiloto) n++; if (n >= 5) Dar(40); }
            ITMDesbloqueios.Verificar();
        }

        public static void SerieGanha(int perdidas)
        {
            if (perdidas == 0) Dar(23);
        }
    }

    // ---------------------------------------------------------------- desafios diários e semanal
    // 3 desafios novos por dia (iguais em todos os PCs no mesmo dia) e 1 desafio semanal maior.
    // Não há castigos: um dia sem jogar só quer dizer que esses desafios passam.
    public static class ITMDesafios
    {
        public enum Tipo { Corridas, Top3, Vitorias, VitoriaDificil, MiniTurbos, SuperTurbos, MoedasPista, Acertos, Arranques, Vacuos, MapaDoDia, PersonagemDoDia, Itens, Taca }

        public class Desafio
        {
            public Tipo tipo;
            public int meta, progresso, param, premio;
            public bool feito;
        }

        public const int PremioBonus = 150, PremioSemanal = 1000;

        static string Hoje { get { return DateTime.Now.ToString("yyyyMMdd"); } }
        static int Semana
        {
            get
            {
                var d = DateTime.Now;
                var cal = System.Globalization.CultureInfo.InvariantCulture.Calendar;
                return d.Year * 100 + cal.GetWeekOfYear(d, System.Globalization.CalendarWeekRule.FirstFourDayWeek, DayOfWeek.Monday);
            }
        }

        public static string TempoAteAmanha()
        {
            var falta = DateTime.Today.AddDays(1) - DateTime.Now;
            return falta.Hours + "h " + falta.Minutes.ToString("00") + "min";
        }

        // ------------------------------------------------------------ gerar
        static void Garantir()
        {
            if (PlayerPrefs.GetString("ITM_Des_Dia", "") != Hoje) GerarDia();
            if (PlayerPrefs.GetInt("ITM_DesS_Sem", 0) != Semana) GerarSemana();
        }

        static void GerarDia()
        {
            var rng = new System.Random(int.Parse(Hoje));
            var tipos = new List<Tipo> { Tipo.Corridas, Tipo.Top3, Tipo.Vitorias, Tipo.VitoriaDificil, Tipo.MiniTurbos, Tipo.SuperTurbos,
                                         Tipo.MoedasPista, Tipo.Acertos, Tipo.Arranques, Tipo.Vacuos, Tipo.MapaDoDia, Tipo.PersonagemDoDia, Tipo.Itens };
            for (int i = 0; i < 3; i++)
            {
                int k = rng.Next(tipos.Count);
                var t = tipos[k];
                tipos.RemoveAt(k);
                int meta = 1, param = 0, premio = 100;
                switch (t)
                {
                    case Tipo.Corridas: meta = 3 + rng.Next(3); premio = 80; break;
                    case Tipo.Top3: meta = 2 + rng.Next(2); premio = 100; break;
                    case Tipo.Vitorias: meta = 1 + rng.Next(2); premio = 120; break;
                    case Tipo.VitoriaDificil: meta = 1; premio = 150; break;
                    case Tipo.MiniTurbos: meta = 10 + 5 * rng.Next(4); premio = 90; break;
                    case Tipo.SuperTurbos: meta = 3 + rng.Next(4); premio = 110; break;
                    case Tipo.MoedasPista: meta = 30 + 10 * rng.Next(4); premio = 90; break;
                    case Tipo.Acertos: meta = 3 + rng.Next(4); premio = 110; break;
                    case Tipo.Arranques: meta = 1 + rng.Next(2); premio = 100; break;
                    case Tipo.Vacuos: meta = 2 + rng.Next(3); premio = 100; break;
                    case Tipo.MapaDoDia:
                    {
                        var disp = new List<int>();
                        for (int m = 0; m < ITMMapas.Lista.Length; m++) if (ITMMapas.Lista[m].Disponivel) disp.Add(m);
                        param = disp.Count > 0 ? disp[rng.Next(disp.Count)] : 0;
                        meta = 1; premio = 120; break;
                    }
                    case Tipo.PersonagemDoDia:
                    {
                        var donos = new List<int>();
                        for (int id = 0; id < ITMElenco.Total; id++) if (!ITMSkins.Removido(id) && ITMLoja.PilotoDesbloqueado(id)) donos.Add(id);
                        param = donos.Count > 0 ? donos[rng.Next(donos.Count)] : 0;
                        meta = 2; premio = 100; break;
                    }
                    case Tipo.Itens: meta = 8 + 2 * rng.Next(4); premio = 80; break;
                }
                PlayerPrefs.SetInt("ITM_Des_T" + i, (int)t);
                PlayerPrefs.SetInt("ITM_Des_N" + i, meta);
                PlayerPrefs.SetInt("ITM_Des_X" + i, param);
                PlayerPrefs.SetInt("ITM_Des_R" + i, premio);
                PlayerPrefs.SetInt("ITM_Des_P" + i, 0);
                PlayerPrefs.SetInt("ITM_Des_OK" + i, 0);
            }
            PlayerPrefs.SetInt("ITM_Des_Bonus", 0);
            PlayerPrefs.SetString("ITM_Des_Dia", Hoje);
            PlayerPrefs.Save();
        }

        static void GerarSemana()
        {
            var rng = new System.Random(Semana);
            Tipo[] tipos = { Tipo.Vitorias, Tipo.MiniTurbos, Tipo.Corridas, Tipo.Top3, Tipo.Acertos };   // V2.1q: sem o das taças (saíram)
            int[] metas = { 10, 120, 25, 15, 30 };
            int k = rng.Next(tipos.Length);
            PlayerPrefs.SetInt("ITM_DesS_T", (int)tipos[k]);
            PlayerPrefs.SetInt("ITM_DesS_N", metas[k]);
            PlayerPrefs.SetInt("ITM_DesS_P", 0);
            PlayerPrefs.SetInt("ITM_DesS_OK", 0);
            PlayerPrefs.SetInt("ITM_DesS_Sem", Semana);
            PlayerPrefs.Save();
        }

        public static List<Desafio> DoDia()
        {
            Garantir();
            var l = new List<Desafio>();
            for (int i = 0; i < 3; i++)
                l.Add(new Desafio
                {
                    tipo = (Tipo)PlayerPrefs.GetInt("ITM_Des_T" + i, 0),
                    meta = PlayerPrefs.GetInt("ITM_Des_N" + i, 1),
                    param = PlayerPrefs.GetInt("ITM_Des_X" + i, 0),
                    premio = PlayerPrefs.GetInt("ITM_Des_R" + i, 100),
                    progresso = PlayerPrefs.GetInt("ITM_Des_P" + i, 0),
                    feito = PlayerPrefs.GetInt("ITM_Des_OK" + i, 0) == 1,
                });
            return l;
        }

        public static Desafio DaSemana()
        {
            Garantir();
            return new Desafio
            {
                tipo = (Tipo)PlayerPrefs.GetInt("ITM_DesS_T", 0),
                meta = PlayerPrefs.GetInt("ITM_DesS_N", 10),
                progresso = PlayerPrefs.GetInt("ITM_DesS_P", 0),
                premio = PremioSemanal,
                feito = PlayerPrefs.GetInt("ITM_DesS_OK", 0) == 1,
            };
        }

        public static bool BonusRecebido { get { Garantir(); return PlayerPrefs.GetInt("ITM_Des_Bonus", 0) == 1; } }

        public static string Texto(Desafio d)
        {
            switch (d.tipo)
            {
                case Tipo.Corridas: return "Acaba " + d.meta + " corridas";
                case Tipo.Top3: return "Fica no pódio " + d.meta + " vezes";
                case Tipo.Vitorias: return d.meta == 1 ? "Ganha uma corrida" : "Ganha " + d.meta + " corridas";
                case Tipo.VitoriaDificil: return "Ganha uma corrida no DIFÍCIL ou no INSANO";
                case Tipo.MiniTurbos: return "Faz " + d.meta + " mini-turbos";
                case Tipo.SuperTurbos: return "Faz " + d.meta + " mini-turbos laranja ou roxos";
                case Tipo.MoedasPista: return "Apanha " + d.meta + " moedas na pista";
                case Tipo.Acertos: return "Acerta " + d.meta + " vezes noutros karts com itens";
                case Tipo.Arranques: return d.meta == 1 ? "Faz um arranque perfeito" : "Faz " + d.meta + " arranques perfeitos";
                case Tipo.Vacuos: return "Apanha " + d.meta + " vácuos atrás de outros karts";
                case Tipo.MapaDoDia: return "Mapa do dia: fica no pódio em " + ITMMapas.Lista[Mathf.Clamp(d.param, 0, ITMMapas.Lista.Length - 1)].nome;
                case Tipo.PersonagemDoDia: return "Piloto do dia: acaba " + d.meta + " corridas com " + ITMElenco.Nomes[Mathf.Clamp(d.param, 0, ITMElenco.Total - 1)];
                case Tipo.Itens: return "Usa " + d.meta + " itens";
                case Tipo.Taca: return d.meta == 1 ? "Completa um evento das taças" : "Completa " + d.meta + " eventos das taças";
            }
            return "?";
        }

        // quanto uma corrida conta para um tipo de desafio
        static int Conta(Tipo t, int param, ITMResultado r)
        {
            var s = r.stats ?? new ITMStatsCorrida();
            bool corrida = r.modo != ITMModo.Modo.ContraRelogio;
            ITMDesbloqueios.FimCorrida(r);
            switch (t)
            {
                case Tipo.Corridas: return 1;
                case Tipo.Top3: return corrida && r.lugar <= 3 ? 1 : 0;
                case Tipo.Vitorias: return r.Venceu ? 1 : 0;
                case Tipo.VitoriaDificil: return r.Venceu && r.dificuldade >= 2 ? 1 : 0;
                case Tipo.MiniTurbos: return s.miniTurbos + s.superTurbos + s.ultraTurbos;
                case Tipo.SuperTurbos: return s.superTurbos + s.ultraTurbos;
                case Tipo.MoedasPista: return s.moedas;
                case Tipo.Acertos: return s.acertos;
                case Tipo.Arranques: return s.arranque == 1 ? 1 : 0;
                case Tipo.Vacuos: return s.vacuos;
                case Tipo.MapaDoDia: return corrida && r.lugar <= 3 && param >= 0 && param < ITMMapas.Lista.Length && ITMMapas.Lista[param].cena == r.mapa ? 1 : 0;
                case Tipo.PersonagemDoDia: return r.piloto == param ? 1 : 0;
                case Tipo.Itens: return s.itensUsados;
            }
            return 0;
        }

        public static void FimCorrida(ITMResultado r)
        {
            Garantir();
            for (int i = 0; i < 3; i++)
            {
                if (PlayerPrefs.GetInt("ITM_Des_OK" + i, 0) == 1) continue;
                var t = (Tipo)PlayerPrefs.GetInt("ITM_Des_T" + i, 0);
                int n = Conta(t, PlayerPrefs.GetInt("ITM_Des_X" + i, 0), r);
                if (n > 0) Avancar("ITM_Des_", i.ToString(), n, PlayerPrefs.GetInt("ITM_Des_R" + i, 100), t, PlayerPrefs.GetInt("ITM_Des_X" + i, 0));
            }
            if (PlayerPrefs.GetInt("ITM_DesS_OK", 0) == 0)
            {
                var t = (Tipo)PlayerPrefs.GetInt("ITM_DesS_T", 0);
                int n = t == Tipo.Taca ? 0 : Conta(t, 0, r);
                if (n > 0) Avancar("ITM_DesS_", "", n, PremioSemanal, t, 0);
            }
            VerificarBonus();
            PlayerPrefs.Save();
        }

        public static void TrofeuGanho()
        {
            Garantir();
            if (PlayerPrefs.GetInt("ITM_DesS_OK", 0) == 0 && (Tipo)PlayerPrefs.GetInt("ITM_DesS_T", 0) == Tipo.Taca)
                Avancar("ITM_DesS_", "", 1, PremioSemanal, Tipo.Taca, 0);
            PlayerPrefs.Save();
        }

        static void Avancar(string pre, string i, int n, int premio, Tipo t, int param)
        {
            int meta = PlayerPrefs.GetInt(pre + "N" + i, 1);
            int p = Mathf.Min(meta, PlayerPrefs.GetInt(pre + "P" + i, 0) + n);
            PlayerPrefs.SetInt(pre + "P" + i, p);
            if (p >= meta)
            {
                PlayerPrefs.SetInt(pre + "OK" + i, 1);
                ITMLoja.Ganhar(premio);
                var d = new Desafio { tipo = t, meta = meta, param = param };
                ITMAvisos.Mostrar(pre == "ITM_DesS_" ? "DESAFIO SEMANAL FEITO!" : "DESAFIO DO DIA FEITO!", Texto(d) + "  ·  +" + premio + " moedas", ITMUI.Hex("3CB44B"));
            }
        }

        static void VerificarBonus()
        {
            if (PlayerPrefs.GetInt("ITM_Des_Bonus", 0) == 1) return;
            for (int i = 0; i < 3; i++) if (PlayerPrefs.GetInt("ITM_Des_OK" + i, 0) == 0) return;
            PlayerPrefs.SetInt("ITM_Des_Bonus", 1);
            ITMLoja.Ganhar(PremioBonus);
            ITMAvisos.Mostrar("OS 3 DESAFIOS DE HOJE!", "Bónus: +" + PremioBonus + " moedas. Volta amanhã para mais.", ITMUI.Amarelo);
        }

        public static void Repor()
        {
            PlayerPrefs.DeleteKey("ITM_Des_Dia");
            PlayerPrefs.DeleteKey("ITM_DesS_Sem");
        }
    }
}
