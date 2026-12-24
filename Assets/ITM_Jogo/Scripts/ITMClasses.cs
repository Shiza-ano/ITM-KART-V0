using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;

namespace ITMJogo
{
    // Raridades (e preços) das personagens e dos carros. As grelhas de escolha mostram-nos
    // da raridade mais comum para a mais rara.
    // (Os números das personagens - os ids - não mudam, para não estragar escolhas e compras guardadas.)
    public static class ITMClasses
    {
        public enum Raridade { Comum, Raro, SuperRaro, Epico, Mitico, Lendario, Celestial }

        public static readonly string[] NomesClasse = { "CLASSE PAULO", "CLASSE DINO", "MALTA DO ITM", "MEMES", "RUA", "LENDAS" };
        public static readonly string[] NomesRaridade = { "COMUM", "RARO", "SUPER RARO", "ÉPICO", "MÍTICO", "LENDÁRIO", "CELESTIAL" };
        public static readonly string[] CoresRaridade = { "9AA3AD", "3CB44B", "2F6BEA", "9B4DFF", "E63946", "FFB000", "7FE7FF" };

        // por id de personagem (ver ITMElenco.Nomes): classe e raridade
        static readonly int[] classe =
        {
            0, 0, 0, 0, 0,      // Paulo, Kuma, Mecha Paulo, Paulo Animatronic, Paulo Golden Animatronic
            1, 1, 0, 1, 1,      // Dino, Mecha Dino, Paulo Indian Pride, Team Dino Guy, Team Magma Guy
            2, 2, 2, 1, 3,      // Mourão, Jhonny B., Santos, Magma, .PNG Guy
            2, 3, 2, 2, 2,      // MJC, Francesinha, João o Sujo, Vicente, Santos Gym
            2, 5, 4, 4, 2,      // Hélder, Espectro, Cria do Rio, Guna do Porto, João o Limpo
            3, 5, 5, 3, 0,      // Mentelisa, Dragão Azul, Gavião, Coxinha, Paula
            3, 4, 3, 4,         // v0.9q Mei Vox, Rui Turbo, Mei Sakura (skin), Rui Retro (skin)
            4, 3, 3, 3, 3,      // REMAKE: O Doutor, Prepúcio Lopez, Aurélio Supremo, Francisco Moedas, Yumi Hoshino (as skins 39–90 usam a da base)
            2, 4, 4, 5, 3,      // 24/12 (ids 91–95, ver Linha): Makene, Vaz., Tiago, Dyaze Preso, Vírus
        };
        // V2.1 MODO HISTÓRIA: a raridade passa a dizer quão longe estás na história (biomas Porto → Espectro); o boss de cada
        // bioma fica um nível acima. Exceções pedidas pelo Augusto: Espectro CELESTIAL, Dino LENDÁRIO, Magma MÍTICO.
        // (Mítico fica ABAIXO de Lendário.) As skins ficam com a raridade da personagem base.
        static readonly Raridade[] raridade =
        {
            Raridade.Comum, Raridade.Mitico, Raridade.Comum, Raridade.Lendario, Raridade.Lendario,   // Paulo, Kuma (Riviera), Mecha Paulo (skin), Paulo Animatronic, Paulo Golden Animatronic
            Raridade.Lendario, Raridade.Lendario, Raridade.Epico, Raridade.Epico, Raridade.Epico,   // Dino, Mecha Dino, Indian Pride, Team Dino Guy, Team Magma Guy
            Raridade.Comum, Raridade.Comum, Raridade.SuperRaro, Raridade.Mitico, Raridade.Epico,   // Mourão, Jhonny B. (V2.1n: Porto), Santos (V2.1n: Brasil), Magma, .PNG Guy
            Raridade.Comum, Raridade.Raro, Raridade.Lendario, Raridade.Raro, Raridade.Raro,   // MJC, Francesinha, João o Sujo, Vicente, Santos Gym
            Raridade.SuperRaro, Raridade.Celestial, Raridade.SuperRaro, Raridade.SuperRaro, Raridade.Lendario,   // Hélder, Espectro, Cria do Rio (V2.1p: S. Raro, trocou com o Gavião), Guna do Porto, João o Limpo
            Raridade.Lendario, Raridade.Lendario, Raridade.Epico, Raridade.SuperRaro, Raridade.Raro,   // Mentelisa, Dragão Azul, Gavião (V2.1p: Épico), Coxinha, Paula (V2.1n: Atlântico)
            Raridade.Mitico, Raridade.Mitico, Raridade.Mitico, Raridade.Mitico,   // Mei Vox, Rui Turbo, Mei Sakura, Rui Retro
            Raridade.Epico, Raridade.Raro, Raridade.Mitico, Raridade.SuperRaro, Raridade.Epico,   // REMAKE: O Doutor, Prepúcio Lopez, Aurélio Supremo, Francisco Moedas, Yumi Hoshino
            Raridade.Mitico, Raridade.Epico, Raridade.Raro, Raridade.Celestial, Raridade.Epico,   // 24/12: Makene, Vaz., Tiago, Dyaze Preso, Vírus
        };

        // ------------------------------------------------------------ PESO (v0.6.2, estilo Mario Kart Wii)
        // A personagem soma-se ao kart: LEVE acelera e vira melhor mas tem menos ponta e é empurrado nos choques;
        // PESADO tem mais ponta e empurra os outros, mas arranca mais devagar.
        //   ex.: Kart ITM 119 km/h -> leve 115 km/h (chega lá mais depressa) · pesado 124 km/h (demora mais)
        public enum Peso { Leve, Medio, Pesado }
        public static readonly string[] NomesPeso = { "LEVE", "MÉDIO", "PESADO" };
        public static readonly string[] CoresPeso = { "7FE7FF", "FFD23F", "FF7A3C" };
        static readonly Peso[] pesos =
        {
            Peso.Medio, Peso.Leve, Peso.Pesado, Peso.Pesado, Peso.Pesado,      // Paulo, Kuma (peluche: leve), Mecha Paulo, Paulo Animatronic, Paulo Golden
            Peso.Medio, Peso.Pesado, Peso.Medio, Peso.Medio, Peso.Medio,       // Dino, Mecha Dino, Indian Pride, Team Dino Guy, Team Magma Guy
            Peso.Medio, Peso.Leve, Peso.Medio, Peso.Pesado, Peso.Leve,         // Mourão, Jhonny B., Santos, Magma, .PNG Guy
            Peso.Medio, Peso.Pesado, Peso.Medio, Peso.Leve, Peso.Pesado,       // MJC, Francesinha, João o Sujo, Vicente, Santos Gym
            Peso.Medio, Peso.Leve, Peso.Leve, Peso.Medio, Peso.Medio,          // Hélder, Espectro, Cria do Rio, Guna do Porto, João o Limpo
            Peso.Leve, Peso.Pesado, Peso.Leve, Peso.Leve, Peso.Leve,           // Mentelisa, Dragão Azul, Gavião, Coxinha, Paula
            Peso.Leve, Peso.Medio, Peso.Leve, Peso.Medio,                       // v0.9q Mei Vox, Rui Turbo, Mei Sakura, Rui Retro
            Peso.Medio, Peso.Leve, Peso.Medio, Peso.Medio, Peso.Leve,           // REMAKE: O Doutor, Prepúcio Lopez, Aurélio Supremo, Francisco Moedas, Yumi Hoshino
            Peso.Pesado, Peso.Medio, Peso.Leve, Peso.Pesado, Peso.Leve,         // 24/12: Makene, Vaz., Tiago, Dyaze Preso, Vírus
        };
        //                                         leve   médio  pesado
        public static readonly float[] PesoVelocidade = { 0.98f, 1f, 1.02f };   // v0.6.4: diferenças pequenas (velocidades comparáveis)
        public static readonly float[] PesoAceleracao = { 1.12f, 1f, 0.90f };
        public static readonly float[] PesoViragem = { 1.08f, 1f, 0.94f };
        public static readonly float[] PesoMassa = { 0.7f, 1f, 1.4f };        // nos choques entre karts

        public static Peso PesoDe(int id) { id = ITMSkins.Linha(id); return id >= 0 && id < pesos.Length ? pesos[id] : Peso.Medio; }

        public static string TextoPeso(int id)
        {
            int p = (int)PesoDe(id);
            string Pc(float f) { int v = Mathf.RoundToInt((f - 1f) * 100f); return v == 0 ? "=" : (v > 0 ? "+" : "") + v + "%"; }
            return "<color=#" + CoresPeso[p] + ">PESO " + NomesPeso[p] + "</color>" +
                   (p == 1 ? " · equilibrado" : " · vel. " + Pc(PesoVelocidade[p]) + " · acel. " + Pc(PesoAceleracao[p]) + " · viragem " + Pc(PesoViragem[p]));
        }

        // preços (moedas) por raridade
        // (mais baratos na v0.4: agora também se ganham moedas com desafios, taças, medalhas, conquistas e maestria)
        public static readonly int[] PrecoPiloto = { 200, 450, 800, 1400, 2200, 3200, 5000 };
        public static readonly int[] PrecoKart = { 150, 350, 650, 1100, 1800, 2600, 4000 };

        // raridade dos carros (pela chave guardada: "itm:N", "esp:nome" ou "asset:NomeDoPrefab")
        public static Raridade RaridadeKart(string chave)
        {
            string c = (chave ?? "").ToLowerInvariant();
            if (c == "itm:0") return Raridade.SuperRaro;   // o pretão com coroa
            if (c.StartsWith("itm:")) return Raridade.Comum;
            switch (c)
            {
                // v0.7: 1 comum · 2 raros · 2 super-raros · 2 épicos · 2 míticos · 2 lendários · 1 celestial
                case "esp:tacho": return Raridade.Raro;
                case "esp:chuveiro": return Raridade.SuperRaro;
                case "esp:hotdog": case "esp:jdm09": return Raridade.Epico;
                case "esp:tanque": return Raridade.Mitico;
                case "esp:furia": case "esp:foguete": return Raridade.Lendario;
                case "esp:pesadelo": return Raridade.Celestial;
                case "esp:fusca": return Raridade.SuperRaro;   // (já não está à venda)
                case "esp:bolha": return Raridade.Epico;       // (já não está à venda)
            }
            if (c.Contains("4x4")) return Raridade.Raro;
            if (c.Contains("hover")) return Raridade.Mitico;
            if (c.Contains("tiny")) return Raridade.Raro;
            if (c.Contains("roadster")) return Raridade.SuperRaro;
            if (c.Contains("hotrod") || c.Contains("muscle")) return Raridade.Epico;
            return Raridade.Comum;   // kart clássico
        }
        public static string NomeRaridadeKart(string chave) { return NomesRaridade[(int)RaridadeKart(chave)]; }
        public static Color CorRaridadeKart(string chave) { return ITMUI.Hex(CoresRaridade[(int)RaridadeKart(chave)]); }

        public static int Classe(int id) { id = ITMSkins.Linha(id); return id >= 0 && id < classe.Length ? classe[id] : 3; }
        // v0.9o: uma SKIN tem a raridade (e o preço e o poder) da personagem base
        public static Raridade RaridadeDe(int id) { id = ITMSkins.Linha(id); return id >= 0 && id < raridade.Length ? raridade[id] : Raridade.Comum; }
        // 23/12 ALTURAS (escolha do Augusto: diferenças pequenas, por família). As skins têm a altura da personagem base.
        //   humanos 1,50 m · entidades 1,62 m (Espectro, .PNG Guy, Mentelisa) · monstros 1,75 m (Dino, Magma, Dragão, Kuma, Animatronic)
        //   outros 1,35 m (Francesinha, Coxinha, Gavião). Usadas no galpão e no pódio.
        public static readonly string[] NomesFamilia = { "HUMANOS", "ENTIDADES", "MONSTROS", "OUTROS" };
        static readonly float[] alturas = { 1.50f, 1.62f, 1.75f, 1.35f };
        public static int Familia(int id)
        {
            switch (ITMSkins.Base(id))
            {
                case 21: case 14: case 25: case 94: case 95: return 1;
                case 5: case 13: case 26: case 1: case 3: return 2;
                case 16: case 28: case 27: return 3;
                default: return 0;
            }
        }
        public static float Altura(int id) { return alturas[Familia(id)]; }
        public static string NomeRaridade(int id) { return NomesRaridade[(int)RaridadeDe(id)]; }
        public static Color CorRaridade(int id) { return ITMUI.Hex(CoresRaridade[(int)RaridadeDe(id)]); }
        public static string NomeClasse(int id) { return NomesClasse[Classe(id)]; }

        static int[] ordem;
        static int[] indice;

        // ids pela ordem em que aparecem na grelha
        public static int[] Ordem
        {
            get
            {
                int total = ITMElenco.Total;
                if (ordem != null) return ordem;
                var l = new List<int>();
                for (int i = 0; i < total; i++) if (!ITMSkins.Removido(i)) l.Add(i);
                // ordem da grelha: da raridade mais comum para a mais rara (o Paulo, o principal, fica em 1.º)
                // v0.9p: por RARIDADE (Comum → Celestial), como o Augusto pediu
                l.Sort((a, b) =>
                {
                    int c = RaridadeDe(a).CompareTo(RaridadeDe(b));
                    return c != 0 ? c : a.CompareTo(b);
                });
                ordem = l.ToArray();
                indice = new int[total];
                for (int k = 0; k < ordem.Length; k++) indice[ordem[k]] = k;
                return ordem;
            }
        }

        // v0.9o: só as personagens BASE (as skins aparecem dentro da carta da base, no botão SKIN)
        static int[] ordemBases;
        public static int[] OrdemBases
        {
            get
            {
                if (ordemBases != null) return ordemBases;
                var l = new List<int>();
                foreach (int id in Ordem) if (ITMSkins.EBase(id)) l.Add(id);
                ordemBases = l.ToArray();
                return ordemBases;
            }
        }

        // posição de um id na grelha
        public static int Posicao(int id)
        {
            var o = Ordem;
            return id >= 0 && id < indice.Length ? indice[id] : 0;
        }
    }

    // v0.9o SKINS: algumas personagens passaram a ser SKINS de outra (30 → 24 personagens). Os ids não mudam (compras,
    // maestria e escolhas guardadas continuam a valer): a skin usa o PODER e a RARIDADE da base e escolhe-se no ecrã de
    // personagens, dentro da carta da base (botão SKIN). Cada skin continua a ter de ser comprada / desbloqueada.
    public static class ITMSkins
    {
        // a primeira de cada grupo é a base
        // REMAKE (18/12/2026): o Guna do Porto passou a BASE; cada base tem até 2 skins novas (ids 39–90)
        static readonly int[][] Grupos =
        {
            new[] { 0, 2, 39 },     // Paulo · Mecha Paulo · Paulo de Gala
            new[] { 1, 44, 45 },    // Kuma · Kuma Sumo · Kuma Panda
            new[] { 3, 4, 46 },     // Paulo Animatronic · Golden · Natal
            new[] { 5, 6, 47 },     // Dino · Mecha Dino · Dino Fóssil
            new[] { 8, 9, 40 },     // Team Dino Guy · Team Magma Guy · Team Espectro Guy
            new[] { 10, 48, 49 },   // Mourão · Pasteleiro · Pai Natal
            new[] { 11, 50, 51 },   // Jhonny B. · Finalista · Rockstar
            new[] { 12, 19, 52 },   // Santos · Santos Gym · After Hours
            new[] { 13, 53, 54 },   // Magma · Gelo · Diamante
            new[] { 14, 55, 56 },   // .PNG Guy · .JPG · .GIF
            new[] { 15, 57, 58 },   // MJC · Diretora · Bruxa
            new[] { 16, 59, 60 },   // Francesinha · Vegetariana · no Prato
            new[] { 17, 24, 61 },   // João o Sujo · João o Limpo · João Pirata
            new[] { 18, 62, 63 },   // Vicente · Golfista · do Iate
            new[] { 20, 64, 65 },   // Hélder · Surfista · Alpinista
            new[] { 21, 66, 67 },   // Espectro · de Luz · Rubro
            new[] { 22, 41, 68 },   // Cria do Rio · Copa · Carnaval
            new[] { 23, 42, 43 },   // Guna do Porto · São João · Inverno
            new[] { 25, 69, 70 },   // Mentelisa · Grito · Pop Art
            new[] { 26, 71, 72 },   // Dragão Azul · Vermelho · Esqueleto
            new[] { 27, 73, 74 },   // Gavião · Polícia · Ninja
            new[] { 28, 75, 76 },   // Coxinha · Pastel de Bacalhau · Dourada
            new[] { 29, 77, 78 },   // Paula · Graffiti · Basquetebolista
            new[] { 30, 32, 79 },   // Mei Vox · Mei Sakura · Halloween
            new[] { 31, 33, 80 },   // Rui Turbo · Rui Retro · Rali
            new[] { 34, 81, 82 },   // O Doutor · de Bata · Praia
            new[] { 35, 83, 84 },   // Prepúcio Lopez · Skater · Mariachi
            new[] { 36, 85, 86 },   // Aurélio Supremo · Imperador · Sombrio
            new[] { 37, 87, 88 },   // Francisco Moedas · Cripto · Natal
            new[] { 38, 89, 90 },   // Yumi Hoshino · Inverno · Clube de Leitura
            new[] { 94, 96, 97 },   // Dyaze Preso · Original (compra-se) · Deus da Morte (ganha-se ao vencer o Reino do Espectro)
        };

        // 24/12: linha das tabelas por personagem (classe, raridade, peso, poder): as bases 91–95 vêm logo a seguir à 38 (39–90 são skins)
        public static int Linha(int id) { id = Base(id); return id >= 91 ? id - 52 : id; }

        // v0.9p: personagens que saíram do jogo (o número fica, para não estragar escolhas e compras guardadas)
        public static bool Removido(int id) { return id == 7; }   // Indian Pride
        // V2.1m: quantas personagens existem mesmo no jogo (sem as removidas): 34 no elenco − 1 = 33
        public static int Ativos { get { int n = 0; for (int i = 0; i < ITMPersonagens.ITMElenco.Total; i++) if (!Removido(i)) n++; return n; } }
        // personagens que o jogador tem (sem contar as removidas, mesmo que um save antigo as tenha)
        public static int Tens { get { int n = 0; for (int i = 0; i < ITMPersonagens.ITMElenco.Total; i++) if (!Removido(i) && ITMLoja.PilotoDesbloqueado(i)) n++; return n; } }

        [RuntimeInitializeOnLoadMethod]
        static void CorrigirEscolhas()
        {
            foreach (var k in new[] { "ITM_Piloto", "ITM_Piloto2" })
                if (PlayerPrefs.HasKey(k) && Removido(PlayerPrefs.GetInt(k))) PlayerPrefs.SetInt(k, 0);
        }

        static int[] Grupo(int id)
        {
            foreach (var g in Grupos) if (System.Array.IndexOf(g, id) >= 0) return g;
            return null;
        }
        public static int Base(int id) { var g = Grupo(id); return g != null ? g[0] : id; }
        public static bool EBase(int id) { return Base(id) == id; }
        public static int[] De(int id) { var g = Grupo(id); return g ?? new[] { id }; }
        public static int Quantas(int id) { return De(id).Length; }
        public static int Indice(int id) { return Mathf.Max(0, System.Array.IndexOf(De(id), id)); }

        // a skin que o jogador escolheu para esta base (por omissão a própria base)
        public static int Atual(int baseId)
        {
            var g = De(baseId);
            int s = PlayerPrefs.GetInt("ITM_Skin_" + g[0], g[0]);
            return System.Array.IndexOf(g, s) >= 0 ? s : g[0];
        }
        public static void Escolher(int skin) { PlayerPrefs.SetInt("ITM_Skin_" + Base(skin), skin); PlayerPrefs.Save(); }
        public static int Seguinte(int skin) { var g = De(skin); return g[(Indice(skin) + 1) % g.Length]; }
    }
}
