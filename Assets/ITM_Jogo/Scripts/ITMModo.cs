using System.Collections.Generic;
using UnityEngine;

namespace ITMJogo
{
    // Modo de jogo escolhido no passo "PARTIDA" e o estado das taças / séries
    // (fica em memória enquanto o jogo está aberto; ao voltar ao menu acaba).
    public static class ITMModo
    {
        public enum Modo { Corrida, Taca, ContraRelogio, Serie, Fruta }
        public static readonly string[] Nomes = { "CORRIDA LIVRE", "TAÇA", "CONTRA-RELÓGIO", "SÉRIE", "APANHA-FRUTA" };

        public static Modo Atual
        {
            get
            {
                var m = (Modo)Mathf.Clamp(PlayerPrefs.GetInt("ITM_Modo", 0), 0, 4);
                if (m == Modo.Fruta && ITMMultijogador.Ativo) m = Modo.Corrida;        // v0.9n: apanha-fruta só a 1
                if (m == Modo.Serie && !ITMMultijogador.Ativo) m = Modo.Corrida;      // série só a 2
                if (m == Modo.ContraRelogio && ITMMultijogador.Ativo) m = Modo.Corrida; // contra-relógio só a 1
                return m;
            }
            set { PlayerPrefs.SetInt("ITM_Modo", (int)value); PlayerPrefs.Save(); }
        }

        public static bool ContraRelogio { get { return Atual == Modo.ContraRelogio; } }
        public static bool Fruta { get { return Atual == Modo.Fruta; } }
        // sozinho na pista (sem bots): contra-relógio e apanha-fruta
        public static bool Sozinho { get { return ContraRelogio || Fruta; } }

        // ------------------------------------------------------------ taça (4 corridas seguidas, com pontos)
        public static readonly int[] PontosPorLugar = { 10, 7, 5, 3, 2, 1, 0, 0, 0, 0 };
        public static int Taca = -1;          // índice em ITMTacas.Lista (-1 = nenhuma em curso)
        public static int CorridaTaca;        // 0..3
        public static readonly List<int> BotsFixos = new List<int>();          // pilotos dos bots (os mesmos nas 4 corridas)
        public static readonly Dictionary<int, int> Pontos = new Dictionary<int, int>(); // -1 = J1, -2 = J2, id = bot
        public static int DificuldadeTaca;

        public static bool EmTaca { get { return Atual == Modo.Taca && Taca >= 0; } }
        public static bool UltimaDaTaca { get { return CorridaTaca >= 3; } }

        public static void ComecarTaca(int t)
        {
            Taca = Mathf.Clamp(t, 0, ITMTacas.Lista.Length - 1);
            CorridaTaca = 0;
            BotsFixos.Clear();
            Pontos.Clear();
            DificuldadeTaca = ITMDificuldade.Atual;
        }

        public static string MapaTaca { get { return EmTaca ? ITMTacas.Lista[Taca].mapas[Mathf.Clamp(CorridaTaca, 0, 3)] : null; } }

        public static int PontosDe(int chave) { int p; return Pontos.TryGetValue(chave, out p) ? p : 0; }

        public static void SomarPontos(int chave, int lugar)
        {
            Pontos[chave] = PontosDe(chave) + PontosPorLugar[Mathf.Clamp(lugar - 1, 0, PontosPorLugar.Length - 1)];
        }

        // classificação da taça: chaves ordenadas por pontos
        public static List<int> ClassificacaoTaca()
        {
            var l = new List<int>(Pontos.Keys);
            l.Sort((a, b) => PontosDe(b).CompareTo(PontosDe(a)));
            return l;
        }

        public static string NomeChave(int chave)
        {
            if (chave == -1) return ITMProgresso.Nome(1);
            if (chave == -2) return ITMProgresso.Nome(2);
            return chave >= 0 && chave < ITMPersonagens.ITMElenco.Total ? ITMPersonagens.ITMElenco.Nomes[chave].ToUpperInvariant() : "?";
        }

        // ------------------------------------------------------------ série (2 jogadores, melhor de 3 ou 5)
        public static int SerieMelhorDe = 3;
        public static readonly int[] SerieVitorias = new int[3];  // [1] = J1, [2] = J2
        public static int SerieCorrida;
        public static bool SerieAtiva;
        public static readonly List<string> SerieMapas = new List<string>();

        public static bool Handicap
        {
            get { return PlayerPrefs.GetInt("ITM_Handicap", 1) == 1; }
            set { PlayerPrefs.SetInt("ITM_Handicap", value ? 1 : 0); PlayerPrefs.Save(); }
        }

        public static void ComecarSerie(int melhorDe, string primeiroMapa)
        {
            SerieMelhorDe = melhorDe;
            SerieVitorias[1] = SerieVitorias[2] = 0;
            SerieCorrida = 0;
            SerieAtiva = true;
            SerieMapas.Clear();
            SerieMapas.Add(primeiroMapa);
        }

        public static int VitoriasParaGanhar { get { return SerieMelhorDe / 2 + 1; } }
        public static bool SerieAcabou { get { return SerieVitorias[1] >= VitoriasParaGanhar || SerieVitorias[2] >= VitoriasParaGanhar; } }

        // próximo mapa da série: ao calhas, sem repetir enquanto houver mapas novos
        public static string ProximoMapaSerie()
        {
            var livres = new List<string>();
            foreach (var m in ITMMapas.Lista) if (m.Disponivel && !SerieMapas.Contains(m.cena)) livres.Add(m.cena);
            if (livres.Count == 0) foreach (var m in ITMMapas.Lista) if (m.Disponivel) livres.Add(m.cena);
            string c = livres.Count > 0 ? livres[Random.Range(0, livres.Count)] : "ITM_Favela";
            SerieMapas.Add(c);
            return c;
        }

        // handicap: quem vai à frente na série anda um pouco menos (km/h a tirar ao jogador j)
        public static float PenalizacaoHandicap(int jogador)
        {
            if (!SerieAtiva || !Handicap || Atual != Modo.Serie) return 0f;
            int outro = jogador == 1 ? 2 : 1;
            int avanco = SerieVitorias[jogador] - SerieVitorias[outro];
            return avanco > 0 ? Mathf.Min(avanco * 2f, 5f) : 0f;
        }

        // ------------------------------------------------------------ sair (voltar ao menu)
        public static void Terminar()
        {
            Taca = -1;
            CorridaTaca = 0;
            BotsFixos.Clear();
            Pontos.Clear();
            SerieAtiva = false;
        }
    }

    // As 6 taças (4 mapas cada) e os troféus ganhos em cada dificuldade.
    public static class ITMTacas
    {
        public struct Taca
        {
            public string nome, cor, descricao;
            public string[] mapas;
        }

        public static readonly Taca[] Lista =
        {
            new Taca { nome = "TAÇA ITM", cor = "FF9F1C", descricao = "A casa: a escola, o Porto, o Rio e o estádio.",
                       mapas = new[] { "ITM_Colgaia", "ITM_Porto", "ITM_Favela", "ITM_Arena" } },
            new Taca { nome = "TAÇA MUNDO", cor = "2F6BEA", descricao = "Mónaco, desfiladeiros, fundo do mar e neve.",
                       mapas = new[] { "ITM_Monaco", "ITM_Canyon", "ITM_Submerso", "ITM_Natal" } },
            new Taca { nome = "TAÇA ESPECIAL", cor = "E63946", descricao = "Uma secretária gigante, nuvens, espaço e... a pizzaria.",
                       mapas = new[] { "ITM_Escritorio", "ITM_Nuvens", "ITM_Galactico", "ITM_Pizzaria" } },
        };

        // o que abre cada taça: -1 = aberta, n = troféu na taça n, -2 = troféu em todas as outras
        static readonly int[] Requisito = { -1, -1, 1 };

        public static readonly string[] NomesTrofeu = { "-", "BRONZE", "PRATA", "OURO" };
        public static readonly string[] CoresTrofeu = { "6B7486", "D08A4A", "D6DCE6", "FFC93C" };

        // 0 = nada, 1 = bronze, 2 = prata, 3 = ouro
        public static int Trofeu(int taca, int dificuldade) { return PlayerPrefs.GetInt("ITM_Trofeu_" + taca + "_" + dificuldade, 0); }

        public static int MelhorTrofeu(int taca)
        {
            int m = 0;
            for (int d = 0; d < 4; d++) m = Mathf.Max(m, Trofeu(taca, d));
            return m;
        }

        // as 3 primeiras estão abertas; as outras abrem com qualquer troféu na anterior
        public static bool Aberta(int taca)
        {
            if (ITMProgresso.Flag("adm_taca_" + taca)) return true;
            int r = taca >= 0 && taca < Requisito.Length ? Requisito[taca] : taca - 1;
            if (r == -1) return true;
            if (r == -2)
            {
                for (int t = 0; t < Lista.Length; t++) if (t != taca && MelhorTrofeu(t) == 0) return false;
                return true;
            }
            return MelhorTrofeu(r) > 0;
        }

        public static string ComoAbrir(int taca)
        {
            int r = taca >= 0 && taca < Requisito.Length ? Requisito[taca] : taca - 1;
            if (r == -1) return "";
            if (r == -2)
            {
                int n = 0;
                for (int t = 0; t < Lista.Length; t++) if (t != taca && MelhorTrofeu(t) > 0) n++;
                return "ganha um troféu em todas as outras taças (" + n + "/" + (Lista.Length - 1) + ")";
            }
            return "ganha um troféu na " + Lista[r].nome;
        }

        public static int TacasComOuro()
        {
            int n = 0;
            for (int t = 0; t < Lista.Length; t++) if (MelhorTrofeu(t) >= 3) n++;
            return n;
        }

        // guarda o troféu (se for melhor) e devolve as moedas ganhas
        public static int Entregar(int taca, int dificuldade, int lugar)
        {
            int trofeu = lugar == 1 ? 3 : lugar == 2 ? 2 : lugar == 3 ? 1 : 0;
            if (trofeu == 0) return 0;
            int[] base_ = { 0, 120, 200, 300 };
            int moedas = Mathf.RoundToInt(base_[trofeu] * ITMDificuldade.Multiplicador[Mathf.Clamp(dificuldade, 0, 3)]);
            if (trofeu > Trofeu(taca, dificuldade))
            {
                moedas *= 2; // primeira vez com este troféu nesta dificuldade
                PlayerPrefs.SetInt("ITM_Trofeu_" + taca + "_" + dificuldade, trofeu);
                PlayerPrefs.Save();
            }
            return moedas;
        }

        public static int IndiceMapa(string cena)
        {
            for (int t = 0; t < Lista.Length; t++) for (int i = 0; i < 4; i++) if (Lista[t].mapas[i] == cena) return t;
            return -1;
        }
    }

    // Rivalidade entre dois nomes (no mesmo PC): séries e corridas ganhas por cada um.
    public static class ITMRivalidade
    {
        static string Chave(out bool trocado)
        {
            string a = ITMProgresso.Nome(1), b = ITMProgresso.Nome(2);
            trocado = string.CompareOrdinal(a, b) > 0;
            return "ITM_Riv_" + (trocado ? b + "|" + a : a + "|" + b);
        }

        // [0] séries do J1, [1] séries do J2, [2] corridas do J1, [3] corridas do J2
        public static int[] Ler()
        {
            bool tr;
            var p = PlayerPrefs.GetString(Chave(out tr), "0,0,0,0").Split(',');
            var v = new int[4];
            for (int i = 0; i < 4 && i < p.Length; i++) int.TryParse(p[i], out v[i]);
            if (tr) { int x = v[0]; v[0] = v[1]; v[1] = x; x = v[2]; v[2] = v[3]; v[3] = x; }
            return v;
        }

        static void Escrever(int[] v)
        {
            bool tr;
            string k = Chave(out tr);
            var w = (int[])v.Clone();
            if (tr) { int x = w[0]; w[0] = w[1]; w[1] = x; x = w[2]; w[2] = w[3]; w[3] = x; }
            PlayerPrefs.SetString(k, w[0] + "," + w[1] + "," + w[2] + "," + w[3]);
            PlayerPrefs.Save();
        }

        public static void Corrida(int vencedor) { var v = Ler(); v[vencedor == 1 ? 2 : 3]++; Escrever(v); }
        public static void Serie(int vencedor) { var v = Ler(); v[vencedor == 1 ? 0 : 1]++; Escrever(v); }

        public static string Texto()
        {
            var v = Ler();
            return "RIVALIDADE " + ITMProgresso.Nome(1) + " vs " + ITMProgresso.Nome(2) + "\nséries " + v[0] + " - " + v[1] + "   ·   corridas " + v[2] + " - " + v[3];
        }
    }
}
