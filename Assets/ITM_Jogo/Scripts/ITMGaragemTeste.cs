using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.Rendering.Universal;
using UnityEngine.UI;

namespace ITMJogo
{
    // v0.8 TESTE · GARAGEM (CTRL+SHIFT+ALT+K no menu principal). Não se corre: só se vê o kart a evoluir.
    // Ecrã ao estilo dos jogos de karts: tábua de madeira com 4 colunas de melhoria (velocidade máxima, aceleração,
    // manobra e força) e, à direita, uma OFICINA SUBTERRÂNEA com o kart numa plataforma giratória (arrasta para rodar)
    // e o Paulo original (com contorno preto) atrás. As setas da placa escolhem um dos 12 karts.
    // Cada vez que uma coluna chega ao fim (10/10) o kart SOBE DE NÍVEL e muda de modelo: L1 SUCATA -> L2 REMENDOS ->
    // L3 PINTADO -> L4 TURBO -> L5 LENDA (4 melhorias). Modelos: Ferramentas/estilo_novo/karts_garagem.py (kg_<kart>_<nível>).
    // COR: no Kart ITM troca a pintura (7 cores + dourado); nos outros liga/desliga o DOURADO.
    // O 3D tem câmara própria (longe de tudo, a 1 km abaixo) que desenha por cima do menu enquanto a garagem está aberta.
    public partial class ITMGaragemTeste : MonoBehaviour
    {
        public static readonly string[] NomesNivel = { "SUCATA", "REMENDOS", "PINTADO", "TURBO", "LENDA" };
        static readonly string[] Stats = { "Velocidade", "Aceleração", "Manobra", "Força" };
        readonly Text[] valoresTxt = new Text[4];
        public const int Segmentos = 10;
        static readonly Vector3 Origem = new Vector3(0f, -1000f, 0f);

        // os 12 karts: nome, modelo, pintura (corpo, detalhe, escuro, jantes, emblema, néon; null = pinturas do Kart ITM), rodas por nível
        // 22/12: os LENDA 5.6 trazem as suas rodas (roda_l5_<kart>_f/_t); os que não têm rodas (trenó, tanque, broca, nave) ficam sem elas
        static string RodaDe(KartG k, int nivel)
        {
            if (nivel == 5 && ITMEstiloNovo.Vivo("kg_" + k.id + "_5")) return Resources.Load<TextAsset>("ITM_Teste/roda_l5_" + k.id + "_f") != null ? "l5_" + k.id : k.id == "ninja" || k.id == "dragao" ? "gorda" : "";
            return k.rodas[Mathf.Clamp(nivel - 1, 0, k.rodas.Length - 1)];
        }

        class KartG
        {
            public string nome, id; public string[] cor; public string[] rodas; public bool soLenda, ia;
            public string rodaIA = "gorda"; public float[] pivosIA;   // karts da IA: estilo da roda e x, altura, z, escala raio, escala largura (frente, trás)
            public KartG(string n, string i, string[] c, string r = "velha,media,gorda,gorda,gorda", bool so = false) { nome = n; id = i; cor = c; rodas = r.Split(','); soLenda = so; }
        }
        // v0.9d: os 15 karts dos conceitos do Augusto. 13 vêm dos modelos 3D gerados por IA (preparar_glb.py + ia_karts.py),
        // com 5 níveis: ESQUELETO (tábuas e tubos) -> CARROÇARIA (metade de baixo, em primário) -> PRIMÁRIO (todo, cinzento)
        // -> PINTURA (cores a meio) -> LENDA (cores chapadas, emblema ITM, jantes de ouro). Tanque e Chuveiro são os nossos.
        // V2.1 MODO HISTÓRIA: 24 karts, 4 por bioma (Porto, Atlântico Norte, Brasil, Faroeste, Riviera do Futuro, Espectro),
        // pela ordem dos biomas. Os 12 novos são feitos por nós (Ferramentas/estilo_novo/karts_v21.py), com os 5 níveis.
        static readonly KartG[] Karts =
        {
            new KartG("KART DO COLÉGIO", "colegio", new[] { "2b2f8f", "ffc93c", "12164a", "ffc93c", "itm", "40e0ff" }),
            new KartG("BARCO RABELO", "rabelo", new[] { "8a4a24", "f2e6c8", "3a2010", "d8b070", "itm", "ffb040" }),
            new KartG("ELÉTRICO 67", "eletrico", new[] { "f2c21f", "c8102e", "3a2a10", "d8dde5", "itm", "ffe080" }),
            new KartG("TRONO", "trono", new[] { "c8102e", "ffc93c", "5a0a14", "f0b93a", "itm", "ffc93c" }),   // v0.9r: LENDA peça a peça; v0.9v: + capa, trombetas, cetro, brasões
            new KartG("CHUVEIRO", "chuveiro", new[] { "2b6fd8", "ffc93c", "2a2c33", "e8b43a", "estrela", "40e0ff" }),
            new KartG("TRENÓ A JATO", "treno", new[] { "d81e2e", "f4f6f8", "4a0a10", "d8dde5", "estrela", "8fe8ff" }, "velha,media,gorda,gorda,"),
            new KartG("KART VULCÃO", "vulcao", new[] { "3a3a40", "ff5a1a", "1a1a1e", "2b2e36", "itm", "ff7a1a" }),
            new KartG("TANQUE", "tanque", new[] { "5a7a3a", "ffc93c", "2e3e22", "5a5f66", "estrela", "7fff5a" }, ",,,,"),
            new KartG("BANANA", "banana", new[] { "ffd21f", "7a3e1e", "5a3a10", "f0b93a", "itm", "ffd21f" }) { ia = true, pivosIA = new[] { 33.5f, 14.5f, 40.0f, 1.055f, 0.694f, 33.5f, 19.0f, -62.5f, 1.166f, 0.618f } },
            new KartG("TACO", "taco", new[] { "c8102e", "ffc93c", "5a2a10", "f0b93a", "itm", "ffb040" }),
            new KartG("FUSCA DE CARNAVAL", "fusca", new[] { "ff4fd8", "ffd21f", "6a1060", "f0b93a", "estrela", "ff8af0" }),
            new KartG("KOMBI DA PRAIA", "kombi", new[] { "2fb8a8", "f4f0e0", "125a52", "d8dde5", "itm", "60ffe0" }),
            new KartG("BROCA", "broca", new[] { "ff8a1f", "ff6fb0", "3a1a10", "2b2e36", "itm", "ff6fb0" }, ",,,,"),   // v0.9r: LENDA "Tuneladora" feito por nós, com a broca a rodar
            new KartG("DILIGÊNCIA DO XERIFE", "diligencia", new[] { "a8682e", "e8c070", "4a2a10", "d8a040", "estrela", "ffc070" }),
            new KartG("ESQUELETO T-REX", "trex", new[] { "e8dcc0", "5a7a3a", "3a3020", "8a7a5a", "itm", "c8ff5a" }),
            new KartG("DRAGÃO", "dragao", new[] { "d01a1a", "ffc93c", "6a0a0a", "f0b93a", "itm", "ff8a1f" }) { ia = true, pivosIA = new[] { 34.5f, 17.0f, 48.5f, 1.236f, 0.880f, 35.5f, 18.5f, -48.5f, 1.135f, 0.764f } },
            new KartG("JDM 09", "jdm", new[] { "d8202a", "f2f2f2", "2a0e10", "d8dde5", "itm", "ff3060" }),   // v0.9v: LENDA refeito por nós (lendas_v09v.py), já sem a malha da IA
            new KartG("NAVE HOVER", "nave", new[] { "eef2f6", "3a8aff", "1a1c26", "2b2e36", "itm", "40c8ff" }),
            new KartG("NINJA", "ninja", new[] { "8a3cff", "c9a0ff", "1a1030", "1b1c22", "itm", "b040ff" }),   // v0.9x: LENDA novo feito por nós (lendas_v09v.py); o da IA fica desligado: { ia = true, pivosIA = new[] { 44.0f, 20.0f, 52.5f, 1.455f, 1.019f, 44.0f, 21.0f, -62.5f, 1.288f, 0.873f } }
            new KartG("PIZZA", "pizza", new[] { "c8102e", "ffc93c", "5a2a10", "f0b93a", "itm", "ffb040" }),   // v0.9v: LENDA refeito por nós (lendas_v09v.py), já sem a malha da IA
            new KartG("PESADELO", "pesadelo", new[] { "18181c", "ff2020", "0a0a0c", "2b2e36", "itm", "ff2020" }),   // v0.9v: LENDA novo, carro-jato imponente (lendas_v09v.py)
            // 23/12: os 6 novos (Ferramentas/remake/lendas_56/lendas56d.py). Saíram a Fórmula e a Abóbora: 28 karts, 4 por bioma.
            new KartG("KART SENNA", "senna", new[] { "ffd21a", "0f8a3c", "1546b8", "f0b93a", "itm", "3ae06a" }),
            new KartG("MOTA DE NEVE", "motaneve", new[] { "1d7ff2", "ff5a1f", "0d1f3d", "d8dde5", "estrela", "9ff3ff" }, ",,,,"),
            new KartG("LIMPA-NEVES", "limpaneves", new[] { "ff9a1f", "20232b", "20232b", "ffd84a", "itm", "ffd84a" }),
            new KartG("MACA DE URGÊNCIA", "maca", new[] { "f3f7f8", "18b59a", "0f4f52", "d8dde5", "itm", "4affb0" }),
            new KartG("MECHA", "mecha", new[] { "22345e", "ff7a1a", "171c2b", "c9d2de", "itm", "35e6ff" }),
            new KartG("TRONO DE SOMBRAS", "sombras", new[] { "1a1226", "8a3cff", "08060d", "2a2036", "itm", "b45cff" }),
            new KartG("KART ITM COROA", "coroa", new[] { "121214", "ffc93c", "1c1c20", "e8b43a", "itm", "ffc93c" }),   // v0.9v: LENDA refeito por nós (lendas_v09v.py), já sem a malha da IA
        };
        public static readonly string[] NomesNivelIA = { "ESQUELETO", "CARROÇARIA", "PRIMÁRIO", "PINTURA", "LENDA" };

        // ------------------------------------------------------------ v0.9n RARIDADES E ESTATÍSTICAS
        // Cada kart tem uma raridade e uma "personalidade" (± velocidade, aceleração, manobra, força). Os gomos que se
        // compram em cada coluna (0..10) sobem a estatística dessa coluna. Velocidade máxima:
        //   mapas A-B: 110 + 3·raridade + gomos·(1,4 + 0,1·raridade) ± personalidade  → LENDA: 124 (Comum) ... 140 (Celestial)
        //   3 voltas:  20 km/h abaixo (mínimo 90)
        public static readonly string[] NomesRaridade = ITMClasses.NomesRaridade;   // V2.1s: as mesmas 7 raridades das personagens
        public static readonly string[] CoresRaridade = ITMClasses.CoresRaridade;
        // v0.9o: 12 karts POR ORDEM DE RARIDADE: 3 Comuns, 3 Raros, 2 Épicos, 2 Lendários (Trono, Pesadelo), 2 Celestiais (Dragão, Coroa)
        // v0.9s: o Trono e o Dragão trocaram de lugar (e de estatísticas): Trono LENDÁRIO, Dragão CELESTIAL
        //                                           TACO PIZZA BANANA JDM CHUV. BROCA NINJA TANQUE TRONO PESADELO DRAGÃO COROA
        // V2.1: raridade pelo bioma — Porto COMUM · Atlântico e Brasil RARO · Faroeste ÉPICO · Riviera e Espectro LENDÁRIO ·
        // a Coroa é a única CELESTIAL (o prémio final da história)
        static readonly int[] raridade =            { 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 3, 1, 2, 2, 3, 3, 3, 4 };
        static readonly string[] papel =
        { "o kart da escola: equilibrado", "barco do Douro: pesado e forte", "elétrico: rápido, demora a arrancar", "trono real: forte e estável", "banheira a jato: equilibrado", "trenó: rapidíssimo, pouco forte", "vulcão: forte e quente", "um muro: lento e pesado", "banana: ágil e leve", "taco: equilibrado", "carnaval: acelera e vira muito", "kombi: rápida e pesada", "tuneladora: fortíssima", "diligência: ágil para o tamanho", "T-Rex: forte e rápido", "dragão: fogo rápido", "JDM: arranque brutal", "nave: vira como ninguém", "ninja: acelera e vira muito", "pizza do inferno: forte", "pesadelo: rápido e forte", "homenagem a um campeão: agarra-se à curva", "mota de neve: leve e nervosa", "limpa-neves: leva tudo à frente", "maca: arranca como uma urgência", "mecha: um robô dobrado em kart, bom em tudo", "trono de sombras: pesado e assustador", "o melhor em tudo" };
        public static int Total { get { return Karts.Length; } }
        static Color CorLenda(KartG k, int i)
        {
            if (k.cor == null || k.cor.Length <= i || k.cor[i] == "itm") return i == 0 ? ITMUI.Laranja : ITMUI.Amarelo;
            return ITMUI.Hex(k.cor[i]);
        }
        public static string TracoLenda(int k) { return ITMLendaRK.Texto(IdKart(k)); }

        // v0.9o: o kart escolhido fica guardado pelo id (a ordem dos karts mudou: agora é por raridade). Quem tinha um
        // número guardado da ordem antiga é convertido uma vez.
        public const string ChaveKartId = "ITM_GaragemKartId";
        static readonly string[] OrdemAntiga = { "coroa", "taco", "dragao", "pizza", "ninja", "banana", "trono", "jdm", "tanque", "chuveiro", "broca", "pesadelo" };
        public static int KartAtual()
        {
            int i = IndiceKart(PlayerPrefs.GetString(ChaveKartId, ""));
            if (i >= 0) return i;
            if (PlayerPrefs.HasKey(ChaveKart))
            {
                int velho = PlayerPrefs.GetInt(ChaveKart, 0);
                i = velho >= 0 && velho < OrdemAntiga.Length ? IndiceKart(OrdemAntiga[velho]) : 0;
            }
            if (i < 0) i = 0;
            GuardarKartAtual(i);
            return i;
        }
        public static void GuardarKartAtual(int k) { k = Mathf.Clamp(k, 0, Karts.Length - 1); PlayerPrefs.SetString(ChaveKartId, Karts[k].id); PlayerPrefs.SetInt(ChaveKart, k); }
        public static string NomeKart(int k) { return Karts[Mathf.Clamp(k, 0, Karts.Length - 1)].nome; }
        public static string IdKart(int k) { return Karts[Mathf.Clamp(k, 0, Karts.Length - 1)].id; }

        // v0.9o COR DO RASTO de cada kart (faíscas do drift, chama do turbo e rasto de luz): uma cor ÚNICA por kart
        static readonly Dictionary<string, string> CoresRasto = new Dictionary<string, string>
        {
            { "taco", "ffa020" },      // laranja
            { "pizza", "ff4a3a" },     // tomate
            { "banana", "e8ff3a" },    // amarelo-lima
            { "jdm", "ff2f8f" },       // rosa choque
            { "chuveiro", "3ae8ff" },  // ciano
            { "broca", "f4f4f4" },     // prata (faíscas de metal)
            { "ninja", "a040ff" },     // roxo
            { "tanque", "4aff5a" },    // verde
            { "dragao", "ff6010" },    // fogo
            { "pesadelo", "c00018" },  // vermelho-sangue
            { "trono", "3a6bff" },     // azul real
            { "coroa", "ffd23a" },     // ouro
            // V2.1 karts novos
            { "colegio", "40e0ff" }, { "rabelo", "e8a050" }, { "eletrico", "ffe040" }, { "treno", "bff4ff" }, { "vulcao", "ff5a1a" },
            { "fusca", "ff4fd8" }, { "kombi", "3ae8a0" }, { "diligencia", "e8c070" }, { "trex", "c8ff5a" }, { "formula", "ff2a2a" },
            { "nave", "5ab0ff" }, { "senna", "ffe02a" }, { "motaneve", "8ae8ff" }, { "limpaneves", "ffc21a" }, { "maca", "4affb0" }, { "mecha", "35e6ff" }, { "sombras", "b45cff" },
        };
        public static bool CorRasto(string id, out Color c)
        {
            string h; c = Color.white;
            if (id == null || !CoresRasto.TryGetValue(id, out h)) return false;
            c = ITMUI.Hex(h); return true;
        }
        public static int IndiceKart(string id) { for (int i = 0; i < Karts.Length; i++) if (Karts[i].id == id) return i; return -1; }

        // V2.1 MODO HISTÓRIA ------------------------------------------------------------------------------------
        // onde se ganha cada kart (bioma e pista)
        public static string OndeSeGanha(int k)
        {
            string id = IdKart(k);
            if (id == "coroa") return "COMPRA-SE · É PRECISA NA ÚLTIMA CORRIDA";
            for (int b = 0; b < ITMHistoria.Biomas.Length; b++)
            {
                var ks = ITMHistoria.Biomas[b].karts;
                for (int i = 0; i < ks.Length; i++) if (ks[i] == id) return "HISTÓRIA · " + ITMHistoria.Biomas[b].nome + " · " + (i == 0 ? "AO ABRIR O CAPÍTULO" : i == ks.Length - 1 ? "VENCENDO O BOSS" : ks.Length > 3 && i == 1 ? "COM O 1.º DUELO" : "A MEIO DO CAPÍTULO");
            }
            return "MODO HISTÓRIA";
        }

        // V2.1p ADMIN: põe um kart no nível LENDA (10 gomos em cada coluna) ou no nível 1, sem gastar moedas
        public static void AdmNivel(string id, bool lenda)
        {
            int k = IndiceKart(id); if (k < 0) return;
            var regs = new List<string>(); bool ouro = false;
            foreach (var reg in PlayerPrefs.GetString("ITM_GaragemProgresso2", "").Split(';'))
            {
                if (reg.Length == 0) continue;
                int dp = reg.IndexOf(':');
                if (dp >= 0 && reg.Substring(0, dp) == id) { var p = reg.Substring(dp + 1).Split(','); ouro = p.Length >= 6 && p[5] == "1"; continue; }
                regs.Add(reg);
            }
            int g = lenda ? Segmentos : 0;
            regs.Add(id + ":" + (lenda ? 5 : 1) + "," + g + "," + g + "," + g + "," + g + "," + (ouro && lenda ? "1" : "0"));
            PlayerPrefs.SetString("ITM_GaragemProgresso2", string.Join(";", regs.ToArray()) + ";");
            PlayerPrefs.Save();
        }
        public static string AdmNivelTexto(string id)
        {
            foreach (var reg in PlayerPrefs.GetString("ITM_GaragemProgresso2", "").Split(';'))
            {
                int dp = reg.IndexOf(':'); if (dp < 0 || reg.Substring(0, dp) != id) continue;
                var p = reg.Substring(dp + 1).Split(','); int s = 0, v;
                for (int c = 1; c <= 4 && c < p.Length; c++) if (int.TryParse(p[c], out v)) s += v;
                return s >= Segmentos * 4 ? "LENDA" : "gomos " + s + "/" + (Segmentos * 4);
            }
            return "nível 1";
        }

        // prepara o kart "id" para a próxima corrida (nível e gomos guardados desse kart), sem abrir a garagem
        public static void PrepararKartCorrida(string id)
        {
            int k = IndiceKart(id); if (k < 0) return;
            int[] g = new int[4]; bool ouro = false;
            foreach (var reg in PlayerPrefs.GetString("ITM_GaragemProgresso2", "").Split(';'))
            {
                int dp = reg.IndexOf(':'); if (dp < 0 || reg.Substring(0, dp) != id) continue;
                var p = reg.Substring(dp + 1).Split(',');
                if (p.Length < 6) continue;
                int v;
                for (int c = 0; c < 4; c++) if (int.TryParse(p[c + 1], out v)) g[c] = Mathf.Clamp(v, 0, Segmentos);
                ouro = p[5] == "1";
            }
            int nivelK = Karts[k].soLenda ? 5 : NivelDeGomos(g[0] + g[1] + g[2] + g[3]);
            GuardarKartAtual(k);
            PlayerPrefs.SetInt(ChaveAtivo, 1);
            PlayerPrefs.SetInt(ChaveNivel, nivelK);
            PlayerPrefs.SetInt(ChaveOuro, ouro && nivelK == 5 ? 1 : 0);
            PlayerPrefs.SetString(ChaveGomos, g[0] + "," + g[1] + "," + g[2] + "," + g[3]);
            PlayerPrefs.Save();
        }

        // nível guardado de um kart (1 a 5), sem abrir a garagem
        public static int NivelDe(string id)
        {
            foreach (var reg in PlayerPrefs.GetString("ITM_GaragemProgresso2", "").Split(';'))
            {
                int dp = reg.IndexOf(':'); if (dp < 0 || reg.Substring(0, dp) != id) continue;
                var p = reg.Substring(dp + 1).Split(','); int t = 0, v;
                for (int c = 0; c < 4 && c + 1 < p.Length; c++) if (int.TryParse(p[c + 1], out v)) t += v;
                return NivelDeGomos(t);
            }
            return 1;
        }

        // a garagem aberta pela história só mostra os karts do bioma, com o tema do bioma
        public static string[] FiltroKarts;
        public static int TemaBioma = -1;
        static bool NoFiltro(int k) { if (FiltroKarts == null) return true; string id = IdKart(k); foreach (var f in FiltroKarts) if (f == id) return true; return false; }

        // ---- v0.9o NÍVEL PELO TOTAL DE GOMOS (0..40 nas 4 colunas): nível 2 aos 8, 3 aos 16, 4 aos 26 e LENDA aos 40
        public static readonly int[] GomosNivel = { 0, 8, 16, 26, 40 };
        public static int NivelDeGomos(int total) { int n = 1; for (int i = 1; i < GomosNivel.Length; i++) if (total >= GomosNivel[i]) n = i + 1; return n; }

        // ---- v0.9o QUEM TEM CADA KART: os Comuns estão abertos; os outros compram-se (Raro 2 000, Épico 5 000, Lendário 10 000)
        // ou ganham-se nos BOSSES das taças (cada boss dá um kart da raridade seguinte). Os Celestiais só se ganham.
        public static readonly int[] PrecoRaridade = ITMGemas.PrecoKart;
        // V2.1r PREÇO PELA POSIÇÃO NO BIOMA (pedido do Augusto: o melhor kart do bioma não pode custar o mesmo que o mais fraco).
        // 1.º kart (dado ao abrir o bioma) 6+4b · 2.º 10+6b · 3.º 16+8b · 4.º (o melhor) 26+12b joias. Ex.: Porto 6/10/16/26,
        // Brasil 14/22/32/50, Espectro 26/40/56/86. A Coroa continua a só se ganhar.
        public static int PrecoJoias(int k)
        {
            // 23/12: a COROA é o melhor kart do jogo e compra-se (é obrigatória, no LENDA, na última corrida). 60 joias: quem chega ao
            // fim só com metade das estrelas já ganhou umas 200.
            if (IdKart(k) == "coroa") return 60;
            if (PrecoRaridade[Raridade(k)] < 0) return -1;
            int b, i; if (!BiomaDe(k, out b, out i)) return PrecoRaridade[Raridade(k)];
            int[] base_ = { 6, 10, 16, 26 }, passo = { 4, 6, 8, 12 };
            if (ITMHistoria.Biomas[b].karts.Length < 4) i = i == 0 ? 0 : i == ITMHistoria.Biomas[b].karts.Length - 1 ? 3 : 2;   // 23/12: capítulos com 3 karts = início, meio e boss
            return base_[i] + passo[i] * Mathf.Min(b, 5);
        }
        public static bool BiomaDe(int k, out int b, out int i)
        {
            string id = IdKart(k);
            for (b = 0; b < ITMHistoria.Biomas.Length; b++)
                for (i = 0; i < ITMHistoria.Biomas[b].karts.Length; i++) if (ITMHistoria.Biomas[b].karts[i] == id) return true;
            b = -1; i = -1; return false;
        }   // V2.1: em JOIAS (Comum 12 · Raro 18 · Épico 26 · Lendário 40; a Coroa só se ganha)
        public static readonly string[] PremioBoss = { "jdm", "ninja", "pesadelo", "dragao", "coroa" };   // v0.9s: o Dragão passou a Celestial (só se ganha) e o Trono a Lendário (compra-se)
        public static bool Aberto(int k)
        {
            if (Karts[Mathf.Clamp(k, 0, Karts.Length - 1)].id == "colegio") return true;   // V2.1: só o Kart do Colégio é de todos
            if (ITMProgresso.Flag("adm_karts")) return true;
            return PlayerPrefs.GetInt("ITM_GaragemTem_" + IdKart(k), 0) == 1;
        }
        public static void Dar(string id) { PlayerPrefs.SetInt("ITM_GaragemTem_" + id, 1); PlayerPrefs.Save(); }
        // v0.9o: prémio do passe — dá o kart mais barato que falta (nunca os Celestiais, que são dos bosses); devolve o nome
        public static string DarKartQueFalta()
        {
            for (int k = 0; k < Karts.Length; k++)
                if (!Aberto(k) && PrecoRaridade[Raridade(k)] > 0) { Dar(Karts[k].id); return Karts[k].nome; }
            return null;
        }
        bool DouradoAberto(int k) { return niveis[k] >= 5 && ITMGemas.DouradoComprado(Karts[k].id); }   // V2: comprado com gemas (ou ADM)
        // V2: o dourado comprado com gemas dá +4 km/h (só no LENDA e com o dourado ligado)
        public static bool DouradoComBonus(int j)
        {
            int k = KartDe(j);
            return OuroDe(j) && NivelDe(j) == 5 && ITMGemas.DouradoComprado(IdKart(k));
        }

        // v0.9o COMANDO DE ADM (CTRL+SHIFT+ALT+L): abre todos os karts (e o dourado) ou volta a fechá-los todos
        public static bool AlternarTodos()
        {
            bool abrir = !ITMProgresso.Flag("adm_karts");
            foreach (var k in Karts)
            {
                if (abrir) PlayerPrefs.SetInt("ITM_GaragemTem_" + k.id, 1); else PlayerPrefs.DeleteKey("ITM_GaragemTem_" + k.id);
            }
            if (abrir) { ITMProgresso.Marcar("adm_karts"); ITMProgresso.Marcar("adm_kartouro"); }
            else { ITMProgresso.Desmarcar("adm_karts"); ITMProgresso.Desmarcar("adm_kartouro"); }
            PlayerPrefs.Save();
            return abrir;
        }

        // V2.1s RARIDADE PELO BIOMA, com a lógica das personagens (em todo o lado: história, free play, garagem, preços):
        // Porto COMUM · Atlântico RARO · Brasil SUPER RARO · Faroeste ÉPICO · Riviera MÍTICO · Espectro LENDÁRIO ·
        // a Coroa é a única CELESTIAL
        static readonly int[] RaridadeBioma = { 0, 1, 2, 3, 3, 4, 5 };   // 23/12: 7 biomas
        public const int Celestial = 6;
        public static int Raridade(int kart)
        {
            int k = Mathf.Clamp(kart, 0, raridade.Length - 1);
            if (raridade[k] >= 4) return Celestial;
            int b, i; return BiomaDe(k, out b, out i) ? RaridadeBioma[b] : raridade[k];
        }
        // V2.1s: velocidade máxima (LENDA) pela posição no bioma — o 4.º de cada bioma é o mais rápido
        static readonly float[,] KmhBioma = { { 121, 123, 125, 127 }, { 126, 128, 129, 131 }, { 128, 129, 131, 133 }, { 131, 132, 134, 136 }, { 133, 134, 136, 138 }, { 135, 136, 138, 140 }, { 137, 138, 140, 143 } };
        static float MaxKmh(int k) { int b, i; return BiomaDe(k, out b, out i) ? KmhBioma[b, i] : maxKmh[k]; }
        // v0.9x TESTE: +15 km/h na velocidade máxima de todos os karts (e do boss, para continuar a ser difícil). Pôr 0 para tirar.
        public const float TesteKmhExtra = 0f;   // V2.1l: o teste dos +15 km/h acabou (140 km/h no Trono comum era demais)
        public static float KmhMaxRaridade(int r, bool ab) { float v = 124f + 4f * r + TesteKmhExtra; return ab ? v : v - 20f; }

        // v0.9o VALORES ÚNICOS: cada kart tem os SEUS valores no nível LENDA (10 gomos na coluna), todos diferentes entre si.
        // Com 0 gomos parte da base da raridade; cada gomo sobe 1/10 do caminho até ao máximo desse kart (a "taxa" de
        // cada kart é diferente). VL (valor do kart) = conta com os 4 valores reais, por isso também é único:
        //   VL = (km/h A-B − 100) × 1,5 + aceleração × 4 + manobra × 12 + força × 30
        //   LENDA: Taco 166 · Pizza 169 · Banana 171 · JDM 174 · Chuveiro 181 · Broca 186 · Ninja 190 · Tanque 197 ·
        //          Dragão 205 · Pesadelo 208 · Trono 218 · Coroa 219
        //                                        TACO   PIZZA  BANANA JDM    CHUV.  BROCA  NINJA  TANQUE TRONO  PESAD. DRAGÃO COROA
        static readonly float[] maxKmh =        { 121, 123, 125, 127, 126, 128, 129, 131, 128, 129, 131, 133, 132, 133, 135, 137, 135, 138, 137, 140, 140, 131, 132, 130, 137, 139, 141, 143 };   // V2.1r: dentro de cada bioma o 4.º kart é o mais rápido
        static readonly float[] maxAcel =       { 12.0f, 11.4f, 10.8f, 11.6f, 12.2f, 11.2f, 11.8f, 11.0f, 12.6f, 12.0f, 12.8f, 11.0f, 11.4f, 12.4f, 12.0f, 12.6f, 13.4f, 13.2f, 13.2f, 13.0f, 13.2f, 12.9f, 13.1f, 11.1f, 13.7f, 13.3f, 12.7f, 13.6f };
        static readonly float[] maxMan =        { 4.25f, 4.10f, 3.95f, 4.05f, 4.25f, 4.10f, 4.05f, 3.90f, 4.40f, 4.25f, 4.35f, 4.00f, 3.95f, 4.35f, 4.05f, 4.30f, 4.45f, 4.60f, 4.55f, 4.40f, 4.45f, 4.52f, 4.42f, 3.92f, 4.38f, 4.48f, 4.12f, 4.60f };
        static readonly float[] maxForca =      { 1.25f, 1.55f, 1.45f, 1.60f, 1.40f, 1.25f, 1.65f, 1.90f, 1.15f, 1.30f, 1.25f, 1.60f, 1.80f, 1.45f, 1.75f, 1.60f, 1.30f, 1.35f, 1.40f, 1.55f, 1.70f, 1.20f, 1.22f, 1.88f, 1.28f, 1.72f, 1.86f, 1.95f };
        static int K(int kart) { return Mathf.Clamp(kart, 0, raridade.Length - 1); }
        static float G(int gomos) { return Mathf.Clamp(gomos, 0, Segmentos) / (float)Segmentos; }

        // V2.1o: velocidade máxima do melhor kart do jogo no nível LENDA (os bots não passam disto)
        public static float KmhTopo(bool ab) { float m = 0f; foreach (var v in maxKmh) m = Mathf.Max(m, v); m += TesteKmhExtra; return ab ? m : m - 20f; }

        // CORRIDA LIVRE (e online): 132 km/h nos A-B e 112 nos de 3 voltas para TODOS os karts; aceleração, curva, força e o traço LENDA contam na mesma
        public static float KmhLivre(bool ab) { return ab ? 132f : 112f; }
        public static float Kmh(int kart, int gomosVel, bool ab)
        {
            int k = K(kart);
            float v = Mathf.Lerp(110f + 2f * Raridade(k), MaxKmh(k), G(gomosVel)) + TesteKmhExtra;
            return ab ? Mathf.Max(110f, v) : Mathf.Max(90f, v - 20f);
        }
        public static float Acel(int kart, int gomos) { int k = K(kart); return Mathf.Lerp(8.5f + 0.3f * Raridade(k), maxAcel[k], G(gomos)); }
        public static float Viragem(int kart, int gomos) { int k = K(kart); return Mathf.Lerp(3.5f + 0.05f * Raridade(k), maxMan[k], G(gomos)); }
        public static float Forca(int kart, int gomos) { int k = K(kart); return Mathf.Lerp(1f, maxForca[k], G(gomos)); }
        public static int VL(int kart, int gv, int ga, int gm, int gf)
        {
            return Mathf.RoundToInt((Kmh(kart, gv, true) - 100f) * 1.5f + Acel(kart, ga) * 4f + Viragem(kart, gm) * 12f + Forca(kart, gf) * 30f);
        }
        int VLAtual(int extraColuna = -1)
        {
            int[] g = new int[4];
            for (int c = 0; c < 4; c++) g[c] = Mathf.Min(Segmentos, valores[atual, c] + (c == extraColuna ? 1 : 0));
            return VL(atual, g[0], g[1], g[2], g[3]);
        }

        // o que foi escolhido na garagem (para a corrida): gomos das 4 colunas
        public const string ChaveGomos = "ITM_GaragemGomos";
        public static int[] GomosEscolhidos() { return GomosEscolhidos(1); }
        public static int[] GomosEscolhidos(int j)
        {
            var g = new int[4];
            var t = PlayerPrefs.GetString(ChaveGomos + (j == 2 ? "2" : ""), PlayerPrefs.GetString(ChaveGomos, "0,0,0,0")).Split(',');
            for (int i = 0; i < 4 && i < t.Length; i++) int.TryParse(t[i], out g[i]);
            return g;
        }
        string NomeNivel(int n) { return NomesNivel[n - 1]; }

        GameObject estudio;
        Camera cam;
        readonly List<Canvas> escondidos = new List<Canvas>();
        Transform prato, kartRaiz, paulo;
        readonly int[,] valores = new int[Karts.Length, 4];
        readonly int[] niveis = Uns(Karts.Length);
        static int[] Uns(int n) { var a = new int[n]; for (int i = 0; i < n; i++) a[i] = 1; return a; }
        readonly bool[] dourado = new bool[Karts.Length];
        readonly List<Image>[] barras = { new List<Image>(), new List<Image>(), new List<Image>(), new List<Image>() };
        Text tNome, tCC, tNivel, tAviso, tCor, tMais, tCarteira, tNota, tJoias;
        readonly List<RectTransform> botoesMais = new List<RectTransform>();
        readonly List<Text> textosMais = new List<Text>();
        Image iconePiloto;
        // v0.9o: a garagem usa as MOEDAS DO JOGO (antes era uma carteira de teste com 9 999 999)
        int carteira { get { return ITMLoja.Moedas; } }
        int selecionada = -1;
        readonly List<Image> estrelas = new List<Image>();
        int atual, pintura = 5;
        float rodar = 18f, ultimoToque = -10f, pulo, avisoT;
        UnityEngine.Rendering.VolumeProfile perfilBrilho;
        float alturaKart = 0.14f;
        Color ambAntes; UnityEngine.Rendering.AmbientMode modoAntes; bool fogAntes;

        int nivel { get { return niveis[atual]; } set { niveis[atual] = value; } }

        // v0.9g FASE DE TESTE: no singleplayer a garagem substitui a escolha de piloto e kart. AoJogar(piloto) segue para os mapas.
        public static System.Action<int> AoJogar;
        public const string ChaveAtivo = "ITM_GaragemAtivo", ChaveKart = "ITM_GaragemKart", ChaveNivel = "ITM_GaragemNivel", ChaveOuro = "ITM_GaragemOuro", ChavePintura = "ITM_GaragemPintura";
        public static bool AtivoNaCorrida { get { return true; } }   // v0.9o: a garagem é o único sistema de karts (o antigo saiu)

        public static RectTransform Abrir(System.Action<int> aoJogar)
        {
            AoJogar = aoJogar; Jogador = 1; AoVoltar = null;
            return Abrir();
        }

        // v0.9o 2 JOGADORES: a garagem abre uma vez para cada jogador. O jogador 2 guarda o piloto e o kart em chaves
        // próprias ("...2"); os níveis e gomos de cada kart são os mesmos (é a mesma garagem).
        public static int Jogador = 1;
        public static System.Action AoVoltar;   // jogador 2: "voltar" reabre a garagem do jogador 1
        public static RectTransform AbrirJogador2(System.Action<int> aoJogar, System.Action aoVoltar)
        {
            AoJogar = aoJogar; Jogador = 2; AoVoltar = aoVoltar;
            return Abrir();
        }
        static string Suf(int j) { return j == 2 ? "2" : ""; }
        public static int KartDe(int j)
        {
            if (j != 2) return KartAtual();
            int i = IndiceKart(PlayerPrefs.GetString(ChaveKartId + "2", ""));
            return i >= 0 ? i : KartAtual();
        }
        public static int NivelDe(int j) { return PlayerPrefs.GetInt(ChaveNivel + Suf(j), PlayerPrefs.GetInt(ChaveNivel, 1)); }
        public static bool OuroDe(int j) { return PlayerPrefs.GetInt(ChaveOuro + Suf(j), 0) == 1; }
        public static int PinturaDe(int j) { return PlayerPrefs.GetInt(ChavePintura + Suf(j), PlayerPrefs.GetInt(ChavePintura, 5)); }

        public static RectTransform Abrir()
        {
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Garagem Teste", 40, out cv);
            var g = cv.gameObject.AddComponent<ITMGaragemTeste>();
            g.Montar(cv, palco);
            return (RectTransform)cv.transform;
        }

        // ------------------------------------------------------------ cena 3D
        bool bonusAviso;
        void Montar(Canvas cv, RectTransform palco)
        {
            // v0.9o: 1.ª vez na garagem com as moedas a sério: 500 moedas de boas-vindas (dá para os primeiros gomos)
            if (PlayerPrefs.GetInt("ITM_BonusGaragem", 0) == 0) { PlayerPrefs.SetInt("ITM_BonusGaragem", 1); ITMLoja.Ganhar(500); bonusAviso = true; }
            // V2.1l: a economia numa frase (uma vez)
            if (PlayerPrefs.GetInt("ITM_DicaMoedas", 0) == 0)
            {
                PlayerPrefs.SetInt("ITM_DicaMoedas", 1);
                ITMAvisos.Mostrar("MOEDAS E JOIAS", "MOEDAS compram MELHORIAS (as barras do painel) · JOIAS compram KARTS, DOURADOS e SKINS", ITMUI.Amarelo);
            }
            ambAntes = RenderSettings.ambientLight; modoAntes = RenderSettings.ambientMode; fogAntes = RenderSettings.fog;
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
            RenderSettings.ambientLight = new Color(0.42f, 0.42f, 0.52f);   // v0.9p: oficina à noite (um pouco mais fria, para os néons se verem)
            // V2.1: garagem da HISTÓRIA com o tema do bioma (luz ambiente e um foco na cor do bioma)
            Color corTema = Color.white; bool comTema = TemaBioma >= 0 && TemaBioma < ITMHistoria.Biomas.Length;
            if (comTema) { corTema = ITMUI.Hex(ITMHistoria.Biomas[TemaBioma].cor); RenderSettings.ambientLight = Color.Lerp(RenderSettings.ambientLight, corTema, 0.18f); }
            RenderSettings.fog = false;

            estudio = new GameObject("Garagem Teste (3D)");
            estudio.transform.position = Origem;
            var t = estudio.transform;
            if (comTema) OficinaBioma(t, TemaBioma);   // V2.1j: cada bioma tem a sua garagem (ITMGaragemBiomas.cs)
            else Oficina(t);
            // plataforma giratória de metal com a orla às riscas amarelas e pretas
            prato = new GameObject("Prato").transform; prato.SetParent(t, false);
            Forma(PrimitiveType.Cylinder, prato, new Vector3(0, 0.05f, 0), new Vector3(3.4f, 0.05f, 3.4f), ITMUI.Hex("3c3f47"), 0.02f);
            Forma(PrimitiveType.Cylinder, prato, new Vector3(0, 0.1f, 0), new Vector3(3.05f, 0.04f, 3.05f), ITMUI.Hex("8d939c"), 0.01f);
            for (int k = 0; k < 24; k++)
            {
                float a = k * Mathf.PI * 2f / 24f;
                var r = Forma(PrimitiveType.Cube, prato, new Vector3(Mathf.Sin(a) * 1.6f, 0.1f, Mathf.Cos(a) * 1.6f), new Vector3(0.36f, 0.035f, 0.2f), ITMUI.Hex(k % 2 == 0 ? "ffc21f" : "1b1c22"), 0f);
                r.transform.localRotation = Quaternion.Euler(0, a * Mathf.Rad2Deg, 0);
            }
            for (int k = 0; k < 7; k++)   // chapa de pontas (losangos em relevo)
                for (int j = 0; j < 7; j++)
                {
                    float x = (k - 3) * 0.38f, z = (j - 3) * 0.38f;
                    if (x * x + z * z > 1.3f * 1.3f) continue;
                    var d = Forma(PrimitiveType.Cube, prato, new Vector3(x, 0.125f, z), new Vector3(0.16f, 0.012f, 0.05f), ITMUI.Hex("a9afb8"), 0f);
                    d.transform.localRotation = Quaternion.Euler(0, (k + j) % 2 == 0 ? 45f : -45f, 0);
                }
            kartRaiz = new GameObject("Kart").transform; kartRaiz.SetParent(prato, false);
            kartRaiz.localPosition = new Vector3(0, 0.14f, 0);
            kartRaiz.localScale = Vector3.one * 0.01f * EscalaKart;      // modelos em cm (maior do que o piloto)
            // o piloto: o último que o jogador escolheu (v0.9o — antes voltava sempre ao Paulo), de pé atrás do kart
            int ult = Mathf.Clamp(Jogador == 2 ? PlayerPrefs.GetInt(ITMMultijogador.ChavePiloto2, 0) : PlayerPrefs.GetInt("ITM_Piloto", 0), 0, ITMElenco.Total - 1);
            PorPiloto(ITMLoja.PilotoDesbloqueado(ult) ? ult : ITMLoja.PilotoGratis);
            // luz: "sol" morno vindo de cima (candeeiros) e duas luzes pontuais dos candeeiros pendurados
            var lg = new GameObject("Luz Oficina"); lg.transform.SetParent(t, false);
            lg.transform.rotation = Quaternion.Euler(58f, 165f, 0f);
            var luz = lg.AddComponent<Light>(); luz.type = LightType.Directional; luz.intensity = 1.05f; luz.color = ITMUI.Hex("ffe6bf"); luz.shadows = LightShadows.Soft;
            if (TemaBioma >= 0 && TemaBioma < ITMHistoria.Biomas.Length)
            {
                // V2.1k: garagem do bioma = interior à noite: pouco sol, ambiente escuro (as luzes da garagem é que iluminam)
                luz.intensity = 0.35f;
                RenderSettings.ambientLight = Color.Lerp(new Color(0.13f, 0.13f, 0.17f), ITMUI.Hex(ITMHistoria.Biomas[TemaBioma].cor), 0.12f);
            }
            var cg = new GameObject("Camara Garagem"); cg.transform.SetParent(t, false);
            cg.transform.localPosition = new Vector3(1.3f, 2.6f, 7.4f);
            cg.transform.LookAt(t.position + new Vector3(1.8f, 0.6f, -0.3f));   // no ecrã, +x do mundo fica à esquerda: o prato aparece à direita da tábua
            cam = cg.AddComponent<Camera>();
            cam.fieldOfView = 30f; cam.nearClipPlane = 0.1f; cam.farClipPlane = 60f;
            cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = ITMUI.Hex("1d1b20");
            // v0.8b: desenha DIRETAMENTE no ecrã, por cima da câmara do menu (antes ia para uma textura com antialiasing
            // e no URP os objetos perto da câmara ficavam só com a silhueta da cor do céu)
            cam.depth = 100f;
            // v0.8f: bloom só nesta câmara (faróis, néon, chamas e os brilhos do ouro "acendem" à volta)
            var dadosCam = cam.GetUniversalAdditionalCameraData();
            if (dadosCam != null) dadosCam.renderPostProcessing = true;
            var vg = new GameObject("Brilho (bloom)"); vg.transform.SetParent(t, false);
            var vol = vg.AddComponent<UnityEngine.Rendering.Volume>();
            vol.isGlobal = true; vol.priority = 50f; vol.weight = 1f;
            perfilBrilho = ScriptableObject.CreateInstance<UnityEngine.Rendering.VolumeProfile>();
            var bl = perfilBrilho.Add<Bloom>(true);
            if (bl != null) { bl.threshold.Override(1.0f); bl.intensity.Override(0.75f); bl.scatter.Override(0.6f); }
            vol.sharedProfile = perfilBrilho;
            foreach (var c in FindObjectsByType<Canvas>(FindObjectsSortMode.InstanceID))
                if (c != cv && c.enabled && c.isRootCanvas) { c.enabled = false; escondidos.Add(c); }

            // ------------------------------------------------------------ interface
            // área invisível por trás da interface que recebe o arrastar (para rodar o kart)
            var fundo = ITMUI.Novo(cv.transform, "Arrastar"); ITMUI.Encher(fundo); fundo.SetAsFirstSibling();
            var img = fundo.gameObject.AddComponent<Image>(); img.color = new Color(0, 0, 0, 0); img.raycastTarget = true;
            var arr = fundo.gameObject.AddComponent<ITMGaragemArrastar>(); arr.garagem = this;

            // v0.8e: interface nova (ideia do Augusto): carteira em cima, cartão branco com ícones, botão verde
            // que cresce e mostra o preço (2.º clique compra), placa em escudo com o nível de poder (VL)
            var cart = ITMUI.Img(palco, "Carteira", "Sprites/pilula", ITMUI.Hex("1E2240"));
            ITMUI.PosC(cart.rectTransform, 205, 92, 330, 74);
            var moeda = ITMUI.Img(palco, "Moeda", "Sprites/moeda", Color.white); moeda.preserveAspect = true;
            ITMUI.PosC(moeda.rectTransform, 62, 92, 96, 96);
            tCarteira = ITMUI.Txt(cart.transform, "Valor", "", 40, ITMUI.Hex("ffb43a"), TextAnchor.MiddleLeft);
            ITMUI.Local(tCarteira.rectTransform, 30, 0, 250, 60);
            // V2.1r: contador de JOIAS por baixo das moedas (antes não aparecia em lado nenhum da garagem)
            var cartJ = ITMUI.Img(palco, "CarteiraJoias", "Sprites/pilula", ITMUI.Hex("1E2240"));
            ITMUI.PosC(cartJ.rectTransform, 560, 92, 280, 64);   // ao lado das moedas (por baixo tapava o cartão)
            var joia = ITMUI.Img(palco, "Joia", "Sprites/joia", Color.white); joia.preserveAspect = true;
            ITMUI.PosC(joia.rectTransform, 435, 92, 76, 76);
            tJoias = ITMUI.Txt(cartJ.transform, "Valor", "", 36, ITMUI.LaranjaClaro, TextAnchor.MiddleLeft);
            ITMUI.Local(tJoias.rectTransform, 40, 0, 200, 56);

            // cartão branco com as 4 melhorias
            var tabua = ITMUI.Img(palco, "Tabua", "Sprites/painel", ITMUI.Hex("f3f2ec"));
            ITMUI.PosC(tabua.rectTransform, 400, 530, 600, 690);
            ITMUI.Sombra(tabua, ITMUI.Hex("2a2c33"), 10f);
            string[] icones = { "garagem_velocidade", "garagem_aceleracao", "garagem_manobra", "garagem_forca" };
            for (int s = 0; s < 4; s++)
            {
                int ss = s;
                float y = 240 - s * 158;
                var ic = ITMUI.Img(tabua.transform, "Ic" + s, "Sprites/" + icones[s], Color.white); ic.preserveAspect = true;
                ITMUI.Local(ic.rectTransform, -230, y + 22, 78, 78);
                var nm = ITMUI.Txt(tabua.transform, "Nome" + s, Stats[s], 34, ITMUI.Hex("2a2c33"), TextAnchor.MiddleLeft);
                ITMUI.Local(nm.rectTransform, -2, y + 28, 380, 46);
                valoresTxt[s] = ITMUI.Txt(tabua.transform, "Valor" + s, "", 26, ITMUI.Hex("8a6a10"), TextAnchor.MiddleRight);
                ITMUI.Local(valoresTxt[s].rectTransform, 50, y + 26, 220, 40);
                var trilho = ITMUI.Img(tabua.transform, "Trilho" + s, "Sprites/pilula", ITMUI.Hex("deddd5"));
                ITMUI.Local(trilho.rectTransform, -42, y - 40, 400, 50);
                for (int k = 0; k < Segmentos; k++)
                {
                    var seg = ITMUI.Img(tabua.transform, "Seg" + s + "_" + k, "Sprites/pilula", ITMUI.Hex("a99d82"));
                    ITMUI.Local(seg.rectTransform, -200 + k * 32, y - 40, 22, 46);
                    seg.rectTransform.localRotation = Quaternion.Euler(0, 0, -10f);
                    barras[s].Add(seg);
                }
                var b = ITMUI.Botao(tabua.transform, "Mais" + s, "Sprites/hexagono", ITMUI.Laranja, "+", 60, ITMUI.AzulEscuro, () => Carregar(ss));
                botoesMais.Add((RectTransform)b.transform);
                var tb = b.GetComponentInChildren<Text>(); ITMUI.Contorno(tb, ITMUI.AzulEscuro, 3f);
                textosMais.Add(tb);
            }
            tNota = ITMUI.Txt(tabua.transform, "Nota", "", 20, ITMUI.Hex("6a6a70"), TextAnchor.MiddleCenter);
            var nota = tNota;
            ITMUI.Local(nota.rectTransform, 0, -318, 580, 30);

            // placa em escudo com o nome (aba laranja) e o nível de poder
            var placa = ITMUI.Img(palco, "Placa", "Sprites/garagem_escudo", Color.white);
            ITMUI.PosC(placa.rectTransform, 1180, 140, 470, 200);
            var aba = ITMUI.Img(palco, "Aba", "Sprites/painel", ITMUI.AzulTurbo);
            ITMUI.PosC(aba.rectTransform, 1180, 74, 420, 74);
            ITMUI.Sombra(aba, ITMUI.Hex("b8500a"), 5f);
            tNome = ITMUI.Txt(aba.transform, "Nome", "", 38, Color.white, TextAnchor.MiddleCenter); ITMUI.Encher(tNome.rectTransform);
            ITMUI.UmaLinha(tNome, 38, 16); tNome.rectTransform.offsetMin = new Vector2(14, 4); tNome.rectTransform.offsetMax = new Vector2(-14, -4);   // V2.1g: nomes compridos cabem na aba
            ITMUI.Contorno(tNome, ITMUI.Hex("8a3a06"), 2f);
            tCC = ITMUI.Txt(placa.transform, "VL", "", 54, Color.white, TextAnchor.MiddleCenter); ITMUI.Local(tCC.rectTransform, -10, 2, 300, 70);
            tMais = ITMUI.Txt(placa.transform, "Mais", "", 40, ITMUI.Hex("4fe04a"), TextAnchor.MiddleLeft); ITMUI.Local(tMais.rectTransform, 160, 20, 120, 54);
            ITMUI.Contorno(tMais, ITMUI.Hex("10301a"), 2f);
            // setas: kart anterior / seguinte (os 12 karts)
            var esq = ITMUI.Botao(palco, "Anterior", "Sprites/seta_esq", Color.white, "", 0, Color.white, () => Trocar(-1));
            ITMUI.PosC((RectTransform)esq.transform, 870, 120, 84, 84);
            var dir = ITMUI.Botao(palco, "Seguinte", "Sprites/seta_dir", Color.white, "", 0, Color.white, () => Trocar(1));
            ITMUI.PosC((RectTransform)dir.transform, 1490, 120, 84, 84);
            for (int k = 0; k < 5; k++)
            {
                var e = ITMUI.Img(palco, "Nivel" + k, "Sprites/circulo", ITMUI.Hex("3a3d44"));
                ITMUI.PosC(e.rectTransform, 1100 + k * 40, 262, 30, 30);
                estrelas.Add(e);
            }
            tNivel = ITMUI.Txt(palco, "TNivel", "", 26, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(tNivel.rectTransform, 1180, 330, 960, 104); tNivel.verticalOverflow = VerticalWrapMode.Truncate;
            ITMUI.Contorno(tNivel, ITMUI.AzulEscuro, 2f);
            tAviso = ITMUI.Txt(palco, "Aviso", "", 72, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(tAviso.rectTransform, 1180, 760, 1100, 120);
            ITMUI.Contorno(tAviso, ITMUI.AzulEscuro, 4f);
            if (TemaBioma >= 0 && TemaBioma < ITMHistoria.Biomas.Length)
            {
                var fbBioma = ITMUI.Img(palco, "FaixaBioma", "Sprites/pilula", ITMUI.Hex(ITMHistoria.Biomas[TemaBioma].cor));
                ITMUI.PosC(fbBioma.rectTransform, 1180, 262, 430, 46); ITMUI.Contorno(fbBioma, ITMUI.AzulEscuro, 4f);   // V2.1l: por baixo do escudo (tapava as setas e o VL)
                var tbBioma = ITMUI.Txt(fbBioma.transform, "T", "GARAGEM · " + ITMHistoria.Biomas[TemaBioma].nome, 34, Color.white, TextAnchor.MiddleCenter);
                ITMUI.Encher(tbBioma.rectTransform); ITMUI.Contorno(tbBioma, ITMUI.AzulEscuro, 3f); ITMUI.UmaLinha(tbBioma, 34, 16);
            }
            var dica = ITMUI.Txt(palco, "Dica", "arrasta para rodar o kart · setas para trocar de kart", 26, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(dica.rectTransform, 960, 905, 620, 40); ITMUI.Contorno(dica, ITMUI.AzulEscuro, 2f);

            // v0.9o: 2 jogadores — etiqueta grande a dizer de quem é a vez
            if (ITMMultijogador.Ativo && AoJogar != null)
            {
                var eti = ITMUI.Img(palco, "VezJogador", "Sprites/pilula", Jogador == 2 ? ITMUI.Azul : ITMUI.Vermelho);
                ITMUI.PosC(eti.rectTransform, 640, 150, 380, 64);
                var te = ITMUI.Txt(eti.rectTransform, "T", "JOGADOR " + Jogador + (Jogador == 2 ? " · SETAS" : " · WASD"), 40, Color.white, TextAnchor.MiddleCenter);
                ITMUI.Encher(te.rectTransform); ITMUI.Contorno(te, ITMUI.AzulEscuro, 3f);
            }

            // botões de baixo: voltar (seta), dourado/cor, piloto (com a carta dele), repor
            var raiz = cv.gameObject;
            bool modoJogo = AoJogar != null;
            var voltar = ITMUI.Botao(palco, "Voltar", "Sprites/hexagono", ITMUI.Laranja, "", 0, ITMUI.AzulEscuro, () =>
            {
                if (modoJogo && AoVoltar != null) { var v = AoVoltar; AoJogar = null; AoVoltar = null; ITMCortina.Fazer(() => { Desmontar(); Destroy(raiz); v(); }); return; }   // V2.1: também a história
                if (modoJogo) { AoJogar = null; ITMCortina.Cena(ITMMenuPrincipal.Cena); return; }
                Destroy(raiz);
            });
            if (modoJogo)
            {
                var jogar = ITMUI.Botao(palco, "Jogar", "Sprites/hexagono", ITMUI.Laranja, "JOGAR", 44, ITMUI.AzulEscuro, Jogar);
                ITMUI.PosC((RectTransform)jogar.transform, 1730, 860, 300, 110);
                // 22/12: sem contorno (azul-escuro sobre azul-escuro virava um borrão)
            }
            ITMUI.PosC((RectTransform)voltar.transform, 170, 990, 230, 100);
            var seta = ITMUI.Img(voltar.transform, "Seta", "Sprites/icone_voltar", Color.white); seta.preserveAspect = true;
            ITMUI.Local(seta.rectTransform, 0, 0, 74, 74); ITMUI.Contorno(seta, ITMUI.Hex("8a3a06"), 3f);
            var corB = ITMUI.Botao(palco, "Cor", "Sprites/hexagono", ITMUI.Azul, "COR", 34, Color.white, Cor);
            ITMUI.PosC((RectTransform)corB.transform, 960, 990, 280, 100);
            tCor = corB.GetComponentInChildren<Text>();
            var piloto = ITMUI.Botao(palco, "Piloto", "Sprites/hexagono", ITMUI.Azul, "", 0, Color.white, () => AbrirPilotos(palco));
            ITMUI.PosC((RectTransform)piloto.transform, 1345, 990, 230, 100);
            // v0.9p: em vez da carta, a CABEÇA do piloto (na versão escolhida) a sair do botão
            iconePiloto = ITMUI.Img(piloto.transform, "Cabeca", null, Color.white); iconePiloto.preserveAspect = true;
            ITMUI.Local(iconePiloto.rectTransform, 0, 30, 150, 150);
            var tpil = ITMUI.Txt(piloto.transform, "Rotulo", "PILOTO", 22, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(tpil.rectTransform, 0, -34, 200, 28); ITMUI.Contorno(tpil, ITMUI.AzulEscuro, 2f);
            // v0.9o: os EMOTES passaram do menu principal para aqui (o teu piloto faz o emote ao lado do kart)
            var emotes = ITMUI.Botao(palco, "Emotes", "Sprites/hexagono", ITMUI.Hex("b040ff"), "EMOTES", 34, Color.white, () => AbrirEmotes(palco));
            ITMUI.PosC((RectTransform)emotes.transform, 565, 990, 260, 100);
            var repor = ITMUI.Botao(palco, "Repor", "Sprites/hexagono", ITMUI.Azul, "REPOR", 34, Color.white, Repor);
            ITMUI.PosC((RectTransform)repor.transform, 1730, 990, 260, 100);
            AtualizarPilotoIcone();
            if (EventSystem.current != null) EventSystem.current.SetSelectedGameObject(null);

            Carregar();
            PorKart(false);
            AtualizarUI();
        }

        static GameObject Forma(PrimitiveType tipo, Transform pai, Vector3 pos, Vector3 esc, Color cor, float contorno)
        {
            var g = GameObject.CreatePrimitive(tipo);
            var c = g.GetComponent<Collider>(); if (c != null) Destroy(c);
            g.transform.SetParent(pai, false); g.transform.localPosition = pos; g.transform.localScale = esc;
            g.GetComponent<Renderer>().sharedMaterial = ITMEstiloNovo.Toon(cor, null, 0f, contorno, 0.05f);
            return g;
        }

        static GameObject Cubo(Transform pai, float x, float y, float z, float sx, float sy, float sz, string cor, float contorno = 0.01f, float yaw = 0f)
        {
            var g = Forma(PrimitiveType.Cube, pai, new Vector3(x, y, z), new Vector3(sx, sy, sz), ITMUI.Hex(cor), contorno);
            if (yaw != 0f) g.transform.localRotation = Quaternion.Euler(0, yaw, 0);
            return g;
        }

        static GameObject Brilho(Transform pai, PrimitiveType tipo, Vector3 pos, Vector3 esc, string cor, float emissao)
        {
            var g = GameObject.CreatePrimitive(tipo);
            var c = g.GetComponent<Collider>(); if (c != null) Destroy(c);
            g.transform.SetParent(pai, false); g.transform.localPosition = pos; g.transform.localScale = esc;
            var r = g.GetComponent<Renderer>();
            r.sharedMaterial = ITMEstiloNovo.Toon(ITMUI.Hex(cor), null, emissao, 0f, 0f);
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            return g;
        }

        // ------------------------------------------------------------ OFICINA SUBTERRÂNEA (v0.8c)
        // A câmara olha para -z; no ecrã a direita é -x. A tábua tapa a parte da esquerda (x > ~3 ao fundo).
        static void Oficina(Transform t)
        {
            // 22/12: a garagem do FREE PLAY é um armazém de tijolo com o portão aberto para a rua (KIT 5.6: uma malha só)
            var nova = ITMKitModelo.Criar("gal_oficina", t);
            if (nova != null)
            {
                RenderSettings.ambientLight = new Color(0.60f, 0.62f, 0.70f);
                var lt = GameObject.CreatePrimitive(PrimitiveType.Quad); var ltc = lt.GetComponent<Collider>(); if (ltc != null) Destroy(ltc);
                lt.transform.SetParent(t, false); lt.transform.localPosition = new Vector3(-0.55f, 3.83f, -5.78f); lt.transform.localRotation = Quaternion.Euler(0, 180f, 0); lt.transform.localScale = new Vector3(1.25f, 0.8f, 1f);
                lt.GetComponent<Renderer>().sharedMaterial = ITMEstiloNovo.Toon(Color.white, Resources.Load<Texture2D>("ITM_KartTex/itm"), 0.6f, 0f, 0f);
                foreach (var q in new[] { new Vector4(-4.2f, 3.8f, -3.4f, 1.6f), new Vector4(-0.8f, 3.8f, -3.4f, 1.8f), new Vector4(-3.8f, 2f, -5.2f, 1.6f) })
                {
                    var lq = new GameObject("Candeeiro"); lq.transform.SetParent(t, false); lq.transform.localPosition = new Vector3(q.x, q.y, q.z);
                    var l = lq.AddComponent<Light>(); l.type = LightType.Point; l.range = 7f; l.intensity = q.w; l.color = q.y < 3f ? ITMUI.Hex("dff0ff") : ITMUI.Hex("ffd9a0");
                }
                return;
            }
            // chão de betão com juntas, manchas de óleo, a mancha de luz debaixo do prato e o círculo de segurança
            Cubo(t, 0, -0.06f, -2f, 30f, 0.12f, 26f, "2b2c35", 0f);
            for (int k = -6; k <= 6; k++)
            {
                Cubo(t, k * 2f, 0.002f, -2f, 0.04f, 0.01f, 26f, "3a3c48", 0f);
                Cubo(t, 0, 0.002f, -2f + k * 2f, 30f, 0.01f, 0.04f, "3a3c48", 0f);
            }
            Forma(PrimitiveType.Cylinder, t, new Vector3(0, 0.003f, 0), new Vector3(5.6f, 0.003f, 5.6f), ITMUI.Hex("363946"), 0f);
            foreach (var m in new[] { new Vector4(-2.3f, -2.9f, 0.9f, 0.5f), new Vector4(1.7f, -3.6f, 0.6f, 0.35f), new Vector4(-1.4f, 2.2f, 0.7f, 0.4f) })
                Forma(PrimitiveType.Cylinder, t, new Vector3(m.x, 0.006f, m.y), new Vector3(m.z, 0.002f, m.w), ITMUI.Hex("1d1e25"), 0f);
            for (int k = 0; k < 40; k++)   // círculo amarelo pintado no chão à volta do prato
            {
                float a = k * Mathf.PI * 2f / 40f;
                Cubo(t, Mathf.Sin(a) * 2.25f, 0.008f, Mathf.Cos(a) * 2.25f, 0.3f, 0.01f, 0.07f, "e8b422", 0f, a * Mathf.Rad2Deg);
            }

            // parede do fundo (betão), faixa escura em baixo, pilares, rocha à mostra nos cantos
            Cubo(t, 0, 2.2f, -6.2f, 30f, 4.4f, 0.4f, "343541", 0.012f);
            Cubo(t, 0, 0.4f, -5.98f, 30f, 0.8f, 0.06f, "22232c", 0f);
            Cubo(t, 0, 0.82f, -5.95f, 30f, 0.06f, 0.06f, "e8b422", 0f);
            foreach (float x in new[] { -5.4f, -0.8f, 3.6f })
                Cubo(t, x, 2.2f, -5.85f, 0.7f, 4.4f, 0.4f, "414352", 0.012f);
            foreach (var r in new[] { new Vector4(-5.2f, 2.9f, 1.4f, 0), new Vector4(-4.4f, 3.4f, 1.0f, 1), new Vector4(3.0f, 3.2f, 1.2f, 0), new Vector4(-1.8f, 3.6f, 0.9f, 1) })
                Forma(PrimitiveType.Sphere, t, new Vector3(r.x, r.y, -6.0f), new Vector3(r.z * 1.4f, r.z, 0.6f), ITMUI.Hex(r.w > 0 ? "2a2b36" : "30313d"), 0.01f);
            // parede da direita com o portão de enrolar e as escadas para a rua
            Cubo(t, -6.2f, 2.2f, -1f, 0.4f, 4.4f, 14f, "2f303b", 0.012f);
            // canos ao longo da parede, com uma válvula vermelha
            foreach (var c in new[] { new Vector3(2.45f, 0.09f, 0), new Vector3(2.62f, 0.06f, 1) })
            {
                var cano = Forma(PrimitiveType.Cylinder, t, new Vector3(0, c.x, -5.85f), new Vector3(c.y * 2f, 15f, c.y * 2f), ITMUI.Hex(c.z > 0 ? "a35a32" : "8d939c"), 0.008f);
                cano.transform.localRotation = Quaternion.Euler(0, 0, 90f);
            }
            var val = Forma(PrimitiveType.Cylinder, t, new Vector3(1.4f, 2.45f, -5.68f), new Vector3(0.26f, 0.02f, 0.26f), ITMUI.Vermelho, 0.008f);
            val.transform.localRotation = Quaternion.Euler(90f, 0, 0);

            // bancada com morsa e o painel de ferramentas por cima (à direita, atrás do Paulo)
            Cubo(t, -1.85f, 0.92f, -5.45f, 1.6f, 0.1f, 0.8f, "b8763c", 0.01f);
            Cubo(t, -1.85f, 0.45f, -5.45f, 1.5f, 0.8f, 0.7f, "4a4d55", 0.01f);
            for (int k = 0; k < 2; k++) Cubo(t, -2.2f + k * 0.7f, 0.55f, -5.08f, 0.6f, 0.18f, 0.04f, "6d727b", 0.004f);
            Cubo(t, -1.25f, 1.05f, -5.4f, 0.22f, 0.16f, 0.2f, "3a5fa8", 0.006f);
            Cubo(t, -1.85f, 1.75f, -5.98f, 1.6f, 1.1f, 0.04f, "c98a3a", 0.008f);
            for (int k = 0; k < 4; k++)   // ferramentas penduradas
            {
                float x = -2.4f + k * 0.36f;
                Cubo(t, x, 1.78f - (k % 2) * 0.08f, -5.95f, 0.06f, 0.55f - (k % 3) * 0.12f, 0.03f, k % 3 == 0 ? "d02a2a" : k % 3 == 1 ? "c9ced6" : "2b2f8f", 0.004f);
                Cubo(t, x, 2.05f - (k % 2) * 0.08f, -5.94f, 0.16f, 0.07f, 0.03f, "c9ced6", 0.004f);
            }
            // pneus, barril e caixotes (peças do Blender)
            Peca(t, "pneus", new Vector3(-2.3f, 0, -3.5f), 10f, 0.8f);
            Peca(t, "barril", new Vector3(-0.2f, 0, -4.9f), 15f, 0.85f);
            Peca(t, "caixote", new Vector3(2.0f, 0, -4.6f), 25f, 0.85f);
            Peca(t, "caixote", new Vector3(2.1f, 0.85f, -4.7f), 60f, 0.65f);
            Peca(t, "pneus", new Vector3(2.7f, 0, -3.0f), 40f, 0.75f);
            // prateleira com latas de tinta (à esquerda)
            Cubo(t, 1.2f, 1.25f, -5.75f, 1.6f, 0.05f, 0.5f, "8a5a34", 0.008f);
            Cubo(t, 1.2f, 1.95f, -5.75f, 1.6f, 0.05f, 0.5f, "8a5a34", 0.008f);
            string[] tintas = { "d02a2a", "2b6fd8", "ffc21f", "1fa34a", "ed5c94", "f2f2f2" };
            for (int k = 0; k < 6; k++)
                Forma(PrimitiveType.Cylinder, t, new Vector3(0.62f + k * 0.23f, k < 3 ? 1.39f : 2.09f, -5.7f), new Vector3(0.18f, 0.12f, 0.18f), ITMUI.Hex(tintas[k]), 0.006f);
            // letreiro ITM luminoso por cima da prateleira
            Cubo(t, 1.2f, 2.45f, -5.95f, 1.3f, 0.5f, 0.06f, "1b1c22", 0.008f);
            var logo = GameObject.CreatePrimitive(PrimitiveType.Quad);
            var lc = logo.GetComponent<Collider>(); if (lc != null) Destroy(lc);
            logo.transform.SetParent(t, false); logo.transform.localPosition = new Vector3(1.2f, 2.45f, -5.9f);
            logo.transform.localRotation = Quaternion.Euler(0, 180f, 0);   // o quad olha para -z: rodado para a câmara
            logo.transform.localScale = new Vector3(0.62f, 0.42f, 1f);
            logo.GetComponent<Renderer>().sharedMaterial = ITMEstiloNovo.Toon(Color.white, Resources.Load<Texture2D>("ITM_KartTex/itm"), 0.6f, 0f, 0f);
            // candeeiros pendurados (fio a subir para o teto, que fica fora do ecrã) com luz pontual
            foreach (var x in new[] { -2.2f, 1.6f })
            {
                Forma(PrimitiveType.Cylinder, t, new Vector3(x, 3.5f, -4.4f), new Vector3(0.02f, 1.1f, 0.02f), ITMUI.AzulEscuro, 0f);
                Forma(PrimitiveType.Sphere, t, new Vector3(x, 2.4f, -4.4f), new Vector3(0.7f, 0.32f, 0.7f), ITMUI.Hex("2f5a3a"), 0.008f);
                Brilho(t, PrimitiveType.Sphere, new Vector3(x, 2.3f, -4.4f), new Vector3(0.36f, 0.2f, 0.36f), "fff2c0", 1.2f);
                var lp = new GameObject("Candeeiro"); lp.transform.SetParent(t, false); lp.transform.localPosition = new Vector3(x, 2.1f, -4.2f);
                var l = lp.AddComponent<Light>(); l.type = LightType.Point; l.range = 6f; l.intensity = 1.6f; l.color = ITMUI.Hex("ffd9a0");
                if (x < 0f) candeeiroVida = l;
            }
            // escadas para a rua encostadas à parede do fundo (sobem para a direita), com a porta de luz do dia lá em cima
            for (int k = 0; k < 6; k++)
            {
                Cubo(t, -3.1f - k * 0.28f, (k + 1) * 0.15f, -5.5f, 0.28f, (k + 1) * 0.3f, 0.9f, "4a4c5a", 0.008f);
                Cubo(t, -2.97f - k * 0.28f, (k + 1) * 0.3f + 0.01f, -5.5f, 0.05f, 0.02f, 0.9f, "e8b422", 0f);
            }
            Cubo(t, -4.6f, 0.9f, -5.5f, 0.6f, 1.8f, 0.9f, "4a4c5a", 0.008f);                                  // patamar
            var corr = Cubo(t, -3.7f, 1.95f, -5.02f, 2.05f, 0.05f, 0.05f, "e8b422", 0.004f);                 // corrimão
            corr.transform.localRotation = Quaternion.Euler(0, 0, -47f);
            foreach (float x in new[] { -3.0f, -4.4f }) Cubo(t, x, x < -4f ? 2.25f : 0.75f, -5.02f, 0.05f, 0.9f, 0.05f, "e8b422", 0.004f);
            Cubo(t, -4.6f, 2.75f, -5.99f, 1.2f, 2.0f, 0.06f, "3a3a40", 0.01f);                                // aro da porta
            Brilho(t, PrimitiveType.Cube, new Vector3(-4.6f, 2.75f, -5.95f), new Vector3(1.0f, 1.85f, 0.04f), "fff6d8", 1.4f);
            var sol = new GameObject("Luz Rua"); sol.transform.SetParent(t, false); sol.transform.localPosition = new Vector3(-4.4f, 2.6f, -5.0f);
            var ls = sol.AddComponent<Light>(); ls.type = LightType.Point; ls.range = 4f; ls.intensity = 1.2f; ls.color = ITMUI.Hex("dff0ff");
            Brilho(t, PrimitiveType.Cube, new Vector3(-3.4f, 2.45f, -5.96f), new Vector3(0.5f, 0.2f, 0.04f), "2fd36a", 0.9f);              // placa de saída
            Remodelacao(t);
            ITMGaragemVida.Montar(t, candeeiroVida);   // V2: ecrã com os mapas, posters, taças, faíscas, pneu a rodar...
        }
        static Light candeeiroVida;

        // v0.9p REMODELAÇÃO: oficina de tuning à noite — chão de epóxi escuro, néons azul e rosa ao longo das paredes, anel de LED
        // por cima do prato com um foco, orla luminosa no prato, armário de ferramentas vermelho e moldura néon no letreiro.
        // (só 1 luz nova: o resto são materiais que brilham com o bloom, para não pesar)
        static void Remodelacao(Transform t)
        {
            Brilho(t, PrimitiveType.Cube, new Vector3(0, 0.04f, -5.9f), new Vector3(30f, 0.04f, 0.06f), "3aa0ff", 1.8f);     // néon do rodapé
            Brilho(t, PrimitiveType.Cube, new Vector3(0, 3.95f, -5.96f), new Vector3(30f, 0.06f, 0.04f), "ff4fa0", 1.6f);    // néon de cima
            Brilho(t, PrimitiveType.Cube, new Vector3(-5.96f, 0.04f, -1f), new Vector3(0.06f, 0.04f, 14f), "3aa0ff", 1.8f);  // parede da direita
            // moldura néon à volta do letreiro ITM
            foreach (var m in new[] { new Vector4(1.2f, 2.73f, 1.42f, 0.04f), new Vector4(1.2f, 2.17f, 1.42f, 0.04f), new Vector4(0.49f, 2.45f, 0.04f, 0.6f), new Vector4(1.91f, 2.45f, 0.04f, 0.6f) })
                Brilho(t, PrimitiveType.Cube, new Vector3(m.x, m.y, -5.9f), new Vector3(m.z, m.w, 0.03f), "ff4fa0", 1.7f);
            // anel de LED suspenso por cima do prato + foco
            for (int k = 0; k < 28; k++)
            {
                float a = k * Mathf.PI * 2f / 28f;
                var g = Brilho(t, PrimitiveType.Cube, new Vector3(Mathf.Sin(a) * 1.9f, 3.4f, Mathf.Cos(a) * 1.9f), new Vector3(0.36f, 0.05f, 0.1f), "d8f0ff", 1.5f);
                g.transform.localRotation = Quaternion.Euler(0, a * Mathf.Rad2Deg, 0);
            }
            var fg = new GameObject("Foco Prato"); fg.transform.SetParent(t, false); fg.transform.localPosition = new Vector3(0, 4.2f, 0.6f);
            fg.transform.localRotation = Quaternion.Euler(84f, 0, 0);
            var fl = fg.AddComponent<Light>(); fl.type = LightType.Spot; fl.spotAngle = 62f; fl.range = 8f; fl.intensity = 2.2f; fl.color = ITMUI.Hex("e6f2ff"); fl.shadows = LightShadows.None;
            // orla luminosa no chão à volta do prato (azul) — por dentro do círculo amarelo
            for (int k = 0; k < 36; k++)
            {
                float a = k * Mathf.PI * 2f / 36f;
                var g = Brilho(t, PrimitiveType.Cube, new Vector3(Mathf.Sin(a) * 1.82f, 0.012f, Mathf.Cos(a) * 1.82f), new Vector3(0.26f, 0.01f, 0.05f), "3aa0ff", 1.4f);
                g.transform.localRotation = Quaternion.Euler(0, a * Mathf.Rad2Deg, 0);
            }
            // armário de ferramentas vermelho com gavetas (à direita no ecrã)
            Cubo(t, -5.25f, 0.6f, -4.9f, 1.1f, 1.2f, 0.65f, "c8242c", 0.01f);
            for (int k = 0; k < 4; k++)
            {
                Cubo(t, -5.25f, 0.25f + k * 0.26f, -4.56f, 1.0f, 0.02f, 0.02f, "6e0d12", 0f);
                Cubo(t, -5.25f, 0.36f + k * 0.26f, -4.56f, 0.3f, 0.035f, 0.03f, "c9ced6", 0.003f);
            }
            Cubo(t, -5.25f, 1.23f, -4.9f, 1.14f, 0.05f, 0.7f, "1b1c22", 0.006f);
            // bandeira de xadrez pintada na parede, entre os pilares (atrás do barril)
            for (int i = 0; i < 6; i++)
                for (int j = 0; j < 3; j++)
                    Cubo(t, -0.2f + i * 0.2f, 3.2f + j * 0.2f, -5.98f, 0.2f, 0.2f, 0.02f, (i + j) % 2 == 0 ? "f2f2f2" : "15161c", 0f);
        }


        static void Peca(Transform pai, string nome, Vector3 pos, float yaw, float esc)
        {
            var g = new GameObject("Peca_" + nome);
            g.transform.SetParent(pai, false); g.transform.localPosition = pos; g.transform.localRotation = Quaternion.Euler(0, yaw, 0);
            g.transform.localScale = Vector3.one * esc;
            var mt = g.AddComponent<ITMMalhaTeste>(); mt.nome = nome;   // carrega no Awake
        }

        // ------------------------------------------------------------ kart do nível atual
        System.Func<string, Material> Cores()
        {
            var k = Karts[atual];
            if (k.cor == null)   // Kart ITM (já não está na lista da v0.9, mas fica o caminho): as pinturas dele (1..7; a 0 é a do Kart ITM Coroa) e o dourado
            {
                var pt = ITMEstiloNovo.Pinturas[pintura];
                return ITMEstiloNovo.CoresPaleta(new[] { pt[0], pt[1], pt[2], pt[3], pt[4], "40e0ff" }, dourado[atual]);
            }
            return ITMEstiloNovo.CoresPaleta(k.cor, dourado[atual] && nivel == 5);   // v0.9x: dourado só no LENDA
        }

        void PorKart(bool festa)
        {
            for (int i = kartRaiz.childCount - 1; i >= 0; i--) Destroy(kartRaiz.GetChild(i).gameObject);
            var k = Karts[atual];
            var cor = Cores();
            if (nivel == 5 && !(dourado[atual] && nivel == 5))
            {
                // LENDA: jantes douradas
                var baseCor = cor;
                cor = n => n == "jante" ? ITMEstiloNovo.Toon(ITMUI.Hex("f0b93a"), null, 0f, 0.008f, 0.9f) : baseCor(n);
            }
            // v0.9b: karts gerados por IA (TRELLIS) a partir dos conceitos: uma malha só, com a textura de cor dela
            // (Ferramentas/estilo_novo/preparar_glb.py → kg_ia_<kart>.bytes + tex_<kart>.png); as rodas já vêm no modelo
            // v0.9e: karts da IA: níveis 1-4 feitos por nós peça a peça (como o Tanque e o Chuveiro, karts_garagem.py montagem);
            // o LENDA é o modelo 3D com a carroçaria em cores lisas ("cor_rrggbb") e as nossas peças, tudo pela paleta
            var corRodas = cor;
            bool lendaIA = k.ia && nivel == 5 && !ITMEstiloNovo.Vivo("kg_" + k.id + "_5");
            if (nivel == 5 && k.id != "tanque" && k.id != "chuveiro")
            {
                // v0.9f: LENDA sem a linha preta (só para comparar; o Tanque e o Chuveiro ficam com ela)
                var c0 = cor; var r0 = corRodas;
                cor = n => ITMEstiloNovo.SemLinha(c0(n));
                corRodas = n => ITMEstiloNovo.SemLinha(r0(n));
            }
            if (lendaIA) cor = ComTexturaIA(k, dourado[atual] && nivel == 5, cor);
            var modelo = ITMEstiloNovo.Por(kartRaiz, lendaIA ? "kg_ia_" + k.id + "_5" : "kg_" + k.id + "_" + nivel, cor, 0);
            if (modelo != null && k.id == "broca" && nivel == 5) BrocaQueGira(kartRaiz, cor, 0);
            if (modelo != null && nivel == 5) ITMLendaRK.Visual(kartRaiz, k.id, CorLenda(k, 0), CorLenda(k, 5), 0);
            if (modelo == null)
                ITMEstiloNovo.Por(kartRaiz, "kart_itm", cor, 0);      // falta o modelo: pelo menos o kart ITM
            if (lendaIA && k.pivosIA != null)
            {
                string estilo = k.rodaIA;
                for (int r = 0; r < 2; r++)
                    foreach (float s in new[] { 1f, -1f })
                    {
                        var p = k.pivosIA; int i = r * 5;
                        var go = ITMEstiloNovo.Por(kartRaiz, "roda_" + estilo + "_" + (r == 0 ? "f" : "t"), corRodas, 0);
                        if (go == null) continue;
                        go.transform.localPosition = new Vector3(s * p[i], p[i + 1], p[i + 2]);
                        float kr = p[i + 3] / (estilo == "velha" ? 0.86f : estilo == "media" ? 0.9f : 0.93f);   // o pneu dos nossos modelos tem 0,86-0,93 do raio do pivô
                        go.transform.localScale = new Vector3(s * p[i + 4], kr, kr);
                    }
            }
            string roda = RodaDe(k, nivel);
            // v0.8f: o ITM Coroa LENDA tem rodas 20% maiores (ar de brinquedo); o kart sobe para as rodas tocarem no prato
            float escRoda = nivel == 5 && !k.ia && !string.IsNullOrEmpty(roda) && !roda.StartsWith("l5_") ? 1.2f : 1f;   // (no LENDA da IA as rodas vão nos pivôs medidos)      // v0.9: todos os LENDA com rodas grandes (os da IA já trazem as rodas)
            alturaKart = 0.14f + (escRoda - 1f) * 0.165f * EscalaKart;
            kartRaiz.localPosition = new Vector3(0, alturaKart, 0);
            // pivôs das rodas (cm): frente z 58,6 · trás z -68,1 (o Tanque usa lagartas do nível 2 em diante)
            if (!string.IsNullOrEmpty(roda) && !lendaIA)
                foreach (var r in new[] { new Vector4(40.4f, 13.35f, 58.6f, 1), new Vector4(40.35f, 15.9f, -68.1f, 0) })
                    foreach (float s in new[] { 1f, -1f })
                    {
                        var go = ITMEstiloNovo.Por(kartRaiz, "roda_" + roda + "_" + (r.w > 0 ? "f" : "t"), cor, 0);
                        if (go == null) continue;
                        go.transform.localPosition = new Vector3(s * r.x, r.y, r.z);
                        go.transform.localScale = new Vector3(s < 0 ? -escRoda : escRoda, escRoda, escRoda);
                    }
            if (festa) { pulo = 1f; Confetis(); }
        }

        // 21/12: kart parado para mostrar fora da garagem (o GALPÃO): o mesmo que o PorKart, com o nível dado e sem dourado
        public static void Vitrine(Transform raiz, int kart, int nivel)
        {
            var k = Karts[Mathf.Clamp(kart, 0, Karts.Length - 1)];
            nivel = Mathf.Clamp(nivel, 1, 5);
            System.Func<string, Material> cor = k.cor == null ? ITMEstiloNovo.CoresPaleta(new[] { ITMEstiloNovo.Pinturas[0][0], ITMEstiloNovo.Pinturas[0][1], ITMEstiloNovo.Pinturas[0][2], ITMEstiloNovo.Pinturas[0][3], ITMEstiloNovo.Pinturas[0][4], "40e0ff" }, false) : ITMEstiloNovo.CoresPaleta(k.cor, false);
            if (nivel == 5) { var b0 = cor; cor = n => n == "jante" ? ITMEstiloNovo.Toon(ITMUI.Hex("f0b93a"), null, 0f, 0.008f, 0.9f) : b0(n); }
            var corRodas = cor;
            bool lendaIA = k.ia && nivel == 5 && !ITMEstiloNovo.Vivo("kg_" + k.id + "_5");
            if (nivel == 5 && k.id != "tanque" && k.id != "chuveiro") { var c0 = cor; var r0 = corRodas; cor = n => ITMEstiloNovo.SemLinha(c0(n)); corRodas = n => ITMEstiloNovo.SemLinha(r0(n)); }
            if (lendaIA) cor = ComTexturaIA(k, false, cor);
            var modelo = ITMEstiloNovo.Por(raiz, lendaIA ? "kg_ia_" + k.id + "_5" : "kg_" + k.id + "_" + nivel, cor, 0);
            if (modelo != null && k.id == "broca" && nivel == 5) BrocaQueGira(raiz, cor, 0);
            if (modelo != null && nivel == 5) ITMLendaRK.Visual(raiz, k.id, CorLenda(k, 0), CorLenda(k, 5), 0);
            if (modelo == null) ITMEstiloNovo.Por(raiz, "kart_itm", cor, 0);
            if (lendaIA && k.pivosIA != null)
            {
                for (int r = 0; r < 2; r++)
                    foreach (float sx in new[] { 1f, -1f })
                    {
                        var pv = k.pivosIA; int i = r * 5;
                        var go = ITMEstiloNovo.Por(raiz, "roda_" + k.rodaIA + "_" + (r == 0 ? "f" : "t"), corRodas, 0);
                        if (go == null) continue;
                        go.transform.localPosition = new Vector3(sx * pv[i], pv[i + 1], pv[i + 2]);
                        float kr = pv[i + 3] / (k.rodaIA == "velha" ? 0.86f : k.rodaIA == "media" ? 0.9f : 0.93f);
                        go.transform.localScale = new Vector3(sx * pv[i + 4], kr, kr);
                    }
                return;
            }
            string roda = RodaDe(k, nivel);
            if (string.IsNullOrEmpty(roda)) return;
            float escRoda = nivel == 5 && !k.ia && !roda.StartsWith("l5_") ? 1.2f : 1f;
            raiz.localPosition += new Vector3(0, (escRoda - 1f) * 0.165f * EscalaKart, 0);
            foreach (var rr in new[] { new Vector4(40.4f, 13.35f, 58.6f, 1), new Vector4(40.35f, 15.9f, -68.1f, 0) })
                foreach (float sx in new[] { 1f, -1f })
                {
                    var go = ITMEstiloNovo.Por(raiz, "roda_" + roda + "_" + (rr.w > 0 ? "f" : "t"), corRodas, 0);
                    if (go == null) continue;
                    go.transform.localPosition = new Vector3(sx * rr.x, rr.y, rr.z);
                    go.transform.localScale = new Vector3(sx < 0 ? -escRoda : escRoda, escRoda, escRoda);
                }
        }

        // v0.9r: a broca do Broca LENDA é uma peça à parte (kg_broca_5_broca, eixo à frente) que roda sem parar
        static void BrocaQueGira(Transform pai, System.Func<string, Material> cor, int camada)
        {
            var b = ITMEstiloNovo.Por(pai, "kg_broca_5_broca", cor, camada);
            if (b == null) return;
            b.transform.localPosition = ITMEstiloNovo.Vivo("kg_broca_5") ? new Vector3(0f, 29f, 84f) : new Vector3(0f, 30f, 58f);   // cm, no centro do anel de ouro
            b.AddComponent<ITMGirar>().grausPorSegundo = 540f;
        }

        // v0.9h: o LENDA da IA usa a textura dele (estilizada em cores chapadas) com sombreado toon e sem linha
        static System.Func<string, Material> ComTexturaIA(KartG k, bool ouro, System.Func<string, Material> resto)
        {
            var tex = Resources.Load<Texture2D>("ITM_Teste/tex_" + k.id);
            // v0.9o: dourado = ouro puro (sem a textura de cores), como os outros karts dourados
            var m = ouro ? ITMEstiloNovo.Toon(ITMUI.Hex("f0b93a"), null, 0.05f, 0f, 0.95f, 0f, 0.85f) : ITMEstiloNovo.Toon(Color.white, tex, 0f, 0f, 0.3f, 0f, 0f);
            var id = k.id;
            return n => n == id ? m : resto(n);
        }
        // o kart fica maior em relação ao piloto (como nos jogos de karts): garagem e corrida
        public const float EscalaKart = 1.35f;

        // ------------------------------------------------------------ NA CORRIDA (fase de teste)
        // O jogador corre sempre com o chassis do Kart ITM (mesma velocidade para todos); por cima vai o modelo da garagem
        // no nível escolhido, com as nossas rodas nos pivôs que viram (RodaITM) ou, no LENDA da IA, nos pivôs medidos.
        public static void NaCorrida(GameObject kart)
        {
            if (!AtivoNaCorrida || kart == null) return;
            NaCorrida(kart, KartAtual(), NivelDe(1), OuroDe(1), PinturaDe(1));
        }

        // v0.9o: o jogador 2 (ecrã dividido) leva o kart que escolheu na SUA garagem
        public static void NoJogador2(GameObject k2)
        {
            if (k2 == null) return;
            NaCorrida(k2, KartDe(2), NivelDe(2), OuroDe(2), PinturaDe(2));
        }

        // V2.2 ONLINE: o meu kart e os dos amigos, com o kart, o nível e o dourado escolhidos na sala
        public static void NoOnline(GameObject k, int kartIdx, int nivelK, bool ouroK)
        {
            if (k == null) return;
            NaCorrida(k, Mathf.Clamp(kartIdx, 0, Karts.Length - 1), nivelK, ouroK, 5);
        }
        public static bool SoLenda(int k) { return Karts[K(k)].soLenda; }
        // melhorias (4 colunas) e dourado ligado do kart k, como estão guardados na garagem
        public static void ProgressoDe(int k, out int[] gomos, out bool ouro)
        {
            gomos = new int[4]; ouro = false;
            string id = IdKart(k);
            foreach (var reg in PlayerPrefs.GetString("ITM_GaragemProgresso2", "").Split(';'))
            {
                int dp = reg.IndexOf(':'); if (dp < 0 || reg.Substring(0, dp) != id) continue;
                var p = reg.Substring(dp + 1).Split(',');
                if (p.Length < 6) continue;
                int v;
                for (int c = 0; c < 4; c++) if (int.TryParse(p[c + 1], out v)) gomos[c] = Mathf.Clamp(v, 0, Segmentos);
                ouro = p[5] == "1";
            }
        }

        // v0.9o: o fantasma do contra-relógio leva o kart da garagem com que o recorde foi feito
        public static void NoFantasma(GameObject k, string id, int nivelK, bool ouroK)
        {
            int i = IndiceKart(id);
            if (k == null || i < 0) return;
            NaCorrida(k, i, nivelK, ouroK, 5);
        }
        public static string ChaveFantasma() { return "g:" + IdKart(KartAtual()) + ":" + NivelDe(1) + ":" + (OuroDe(1) ? 1 : 0); }

        // v0.9l: os bots também correm com os karts novos (um diferente cada um, no LENDA)
        public static void NosBots(IList<GameObject> bots)
        {
            if (!AtivoNaCorrida) return;
            var livres = new List<int>();
            int meu = KartAtual();
            for (int i = 0; i < Karts.Length; i++) if (i != meu) livres.Add(i);
            foreach (var b in bots)
            {
                if (b == null || livres.Count == 0) continue;
                int j = Random.Range(0, livres.Count);
                NaCorrida(b, livres[j], 5, false, 5);
                livres.RemoveAt(j);
            }
        }

        static void NaCorrida(GameObject kart, int kartIdx, int nivelK, bool ouroK, int pinturaK)
        {
            Transform kit = null;
            foreach (var t in kart.GetComponentsInChildren<Transform>(true)) if (t.name == "ITM_Carenagem") { kit = t; break; }
            if (kit == null) { Debug.LogWarning("ITM garagem: o kart não tem ITM_Carenagem"); return; }
            var k = Karts[Mathf.Clamp(kartIdx, 0, Karts.Length - 1)];
            var marca = kart.GetComponent<ITMKartGaragemId>();
            if (marca == null) marca = kart.AddComponent<ITMKartGaragemId>();
            marca.id = k.id;    // v0.9o: para a cor do rasto (ITMConducao)
            int nivel = Mathf.Clamp(nivelK, 1, 5);
            bool ouro = ouroK && Mathf.Clamp(nivelK, 1, 5) == 5;   // v0.9x: dourado só no LENDA
            int camada = kit.gameObject.layer;
            foreach (var r in kit.GetComponentsInChildren<Renderer>(true)) r.enabled = false;
            for (int i = kit.childCount - 1; i >= 0; i--) if (kit.GetChild(i).name.StartsWith("EstiloNovo_")) Destroy(kit.GetChild(i).gameObject);
            System.Func<string, Material> cor = k.cor == null
                ? ITMEstiloNovo.CoresPaleta(ITMEstiloNovo.Pinturas[Mathf.Clamp(pinturaK, 0, ITMEstiloNovo.Pinturas.Length - 1)], ouro)
                : ITMEstiloNovo.CoresPaleta(k.cor, ouro);
            if (nivel == 5 && !ouro)
            {
                var b0 = cor;
                cor = n => n == "jante" ? ITMEstiloNovo.Toon(ITMUI.Hex("f0b93a"), null, 0f, 0.008f, 0.9f) : b0(n);
            }
            if (nivel == 5 && k.id != "tanque" && k.id != "chuveiro") { var c0 = cor; cor = n => ITMEstiloNovo.SemLinha(c0(n)); }
            bool lendaIA = k.ia && nivel == 5 && !ITMEstiloNovo.Vivo("kg_" + k.id + "_5");
            if (lendaIA) cor = ComTexturaIA(k, ouro, cor);
            kit.localScale *= EscalaKart;     // a origem do kit é o chão: as rodas continuam a tocar no chão
            if (ITMEstiloNovo.Por(kit, lendaIA ? "kg_ia_" + k.id + "_5" : "kg_" + k.id + "_" + nivel, cor, camada) == null) return;
            if (k.id == "broca" && nivel == 5) BrocaQueGira(kit, cor, camada);
            if (nivel == 5) ITMLendaRK.Visual(kit, k.id, CorLenda(k, 0), CorLenda(k, 5), camada);   // REMAKE: peças próprias do LENDA
            string roda = lendaIA ? k.rodaIA : RodaDe(k, nivel);
            if (string.IsNullOrEmpty(roda)) return;
            if (lendaIA && k.pivosIA != null)
            {
                // v0.9r: cada roda vai num eixo "RodaITM" que copia o rodar e o virar das rodas reais do kart
                // (ITMRodasFalsas, como nos carros especiais): antes ficavam paradas na corrida
                var eixos = new List<Transform>();
                for (int r = 0; r < 2; r++)
                    foreach (float s in new[] { 1f, -1f })
                    {
                        var p = k.pivosIA; int i = r * 5;
                        var eixo = new GameObject("RodaITM").transform;
                        eixo.SetParent(kit, false);
                        eixo.localPosition = new Vector3(s * p[i], p[i + 1], p[i + 2]);
                        var go = ITMEstiloNovo.Por(eixo, "roda_" + roda + "_" + (r == 0 ? "f" : "t"), cor, camada);
                        if (go == null) { Destroy(eixo.gameObject); continue; }
                        go.name = "EstiloNovo_pneuIA";   // não é apanhada pelo ITMAderencia (quem a faz rodar é o eixo)
                        float kr = p[i + 3] / (roda == "velha" ? 0.86f : roda == "media" ? 0.9f : 0.93f);
                        go.transform.localScale = new Vector3(s * p[i + 4], kr, kr);
                        eixo.name = "EstiloNovo_RodaITM";   // apagado com o resto do kit quando o kart muda
                        eixos.Add(eixo);
                    }
                var anim = kart.GetComponentInChildren<KartGame.KartSystems.KartAnimation>();
                if (anim != null && eixos.Count > 0)
                {
                    var reais = new List<Transform>();
                    foreach (var w in new[] { anim.frontLeftWheel, anim.frontRightWheel, anim.rearLeftWheel, anim.rearRightWheel })
                        if (w != null && w.wheelTransform != null) reais.Add(w.wheelTransform);
                    var rf = kart.GetComponent<ITMRodasFalsas>();
                    if (rf != null) Destroy(rf);
                    kart.AddComponent<ITMRodasFalsas>().Ligar(eixos, reais);
                }
                return;
            }
            float esc = nivel == 5 ? 1.2f : 1f;
            foreach (Transform t in kit.GetComponentsInChildren<Transform>(true))
            {
                if (t.name != "RodaITM") continue;
                var go = ITMEstiloNovo.Por(t, "roda_" + roda + "_" + (t.localPosition.z > 0f ? "f" : "t"), cor, camada);
                if (go != null) go.transform.localScale = new Vector3(t.localPosition.x < 0f ? -esc : esc, esc, esc);
            }
        }

        // V2.1l: no FREE PLAY os karts aparecem do mais fraco ao melhor (pelo VL no LENDA); o Coroa é o último
        static int[] ordemFree;
        public static int[] OrdemFree()
        {
            if (ordemFree != null && ordemFree.Length == Karts.Length) return ordemFree;
            var l = new List<int>(); for (int i = 0; i < Karts.Length; i++) l.Add(i);
            // V2.1s: pela ordem dos BIOMAS (Porto, Atlântico, Brasil, Faroeste, Riviera, Espectro) e, dentro de cada um, do 1.º ao
            // 4.º — assim a raridade sobe sempre (Comuns, Raros, Épicos, Lendários e a Coroa, o único Celestial, no fim)
            System.Func<int, int> chave = k => { int b, i; return BiomaDe(k, out b, out i) ? b * 10 + i : 1000 + k; };
            l.Sort((a, b) => chave(a).CompareTo(chave(b)));
            ordemFree = l.ToArray();
            return ordemFree;
        }
        int PosicaoNaLista() { if (FiltroKarts != null) return atual; int p = System.Array.IndexOf(OrdemFree(), atual); return p < 0 ? atual : p; }

        void Trocar(int d)
        {
            // V2.1s: sempre pela ordem dos biomas; na garagem da história salta os karts de outros biomas
            var o = OrdemFree(); int p = System.Array.IndexOf(o, atual); if (p < 0) p = 0;
            for (int tent = 0; tent < o.Length; tent++)
            {
                p = (p + d + o.Length) % o.Length;
                if (FiltroKarts == null || NoFiltro(o[p])) break;
            }
            atual = o[p];
            selecionada = -1;
            // v0.9p ELEVADOR (como no Angry Birds Go; mais lento a pedido dos testers: ~1,75 s): o kart desce por um buraco no prato e o novo sobe numa base dourada
            if (elevador != null) { StopCoroutine(elevador); LimparElevador(); }
            elevador = StartCoroutine(Elevador());
            AtualizarUI();
        }

        Coroutine elevador; GameObject buraco, baseOuro;

        // V2.1 CONCLUIR (fim da corrida): a garagem abre com o piloto e o kart da corrida e o kart SOBE do chão na base
        // dourada, como quando o acabaste de escolher.
        public static bool EntrarComElevador;
        void Start()
        {
            if (!EntrarComElevador || kartRaiz == null || prato == null) { EntrarComElevador = false; return; }
            EntrarComElevador = false;
            if (elevador != null) { StopCoroutine(elevador); LimparElevador(); }
            elevador = StartCoroutine(ElevadorSubir());
        }

        System.Collections.IEnumerator ElevadorSubir()
        {
            buraco = ITMPowerups.Peca(PrimitiveType.Cylinder, prato, new Vector3(0, 0.138f, 0), new Vector3(2.7f, 0.002f, 2.7f), ITMUI.Hex("0c0d12"));
            baseOuro = ITMPowerups.Peca(PrimitiveType.Cylinder, prato, new Vector3(0, -1.5f, 0), new Vector3(2.5f, 0.04f, 2.5f), ITMUI.Amarelo);
            kartRaiz.localPosition = new Vector3(0, -1.4f, 0);
            float t = 0f;
            while (t < 0.35f) { t += Time.unscaledDeltaTime; yield return null; }   // um instante com o buraco aberto
            t = 0f;
            while (t < 0.85f)
            {
                t += Time.unscaledDeltaTime; float u = Mathf.Clamp01(t / 0.85f);
                float e = 1f + 2.2f * Mathf.Pow(u - 1f, 3f) + 1.2f * Mathf.Pow(u - 1f, 2f);
                float y = Mathf.LerpUnclamped(-1.4f, alturaKart, e);
                kartRaiz.localPosition = new Vector3(0, y, 0);
                baseOuro.transform.localPosition = new Vector3(0, Mathf.Min(y - 0.02f, 0.13f), 0);
                yield return null;
            }
            ITMSons.Moeda();
            t = 0f;
            while (t < 0.45f)
            {
                t += Time.unscaledDeltaTime; float u = 1f - Mathf.Clamp01(t / 0.45f);
                buraco.transform.localScale = new Vector3(2.7f * u, 0.002f, 2.7f * u);
                baseOuro.transform.localScale = new Vector3(2.5f * u, 0.04f, 2.5f * u);
                yield return null;
            }
            LimparElevador();
        }
        void LimparElevador()
        {
            if (buraco != null) Destroy(buraco);
            if (baseOuro != null) Destroy(baseOuro);
            kartRaiz.localPosition = new Vector3(0, alturaKart, 0);
            kartRaiz.localScale = Vector3.one * 0.01f * EscalaKart;
            elevador = null;
        }

        System.Collections.IEnumerator Elevador()
        {
            buraco = ITMPowerups.Peca(PrimitiveType.Cylinder, prato, new Vector3(0, 0.138f, 0), new Vector3(0.1f, 0.002f, 0.1f), ITMUI.Hex("0c0d12"));
            float t = 0f;
            while (t < 0.45f)   // abre o buraco e o kart afunda
            {
                t += Time.unscaledDeltaTime; float u = Mathf.Clamp01(t / 0.45f);
                buraco.transform.localScale = new Vector3(2.7f * Mathf.Min(1f, u * 1.6f), 0.002f, 2.7f * Mathf.Min(1f, u * 1.6f));
                kartRaiz.localPosition = new Vector3(0, Mathf.Lerp(alturaKart, -1.4f, u * u), 0);
                yield return null;
            }
            PorKart(false);
            baseOuro = ITMPowerups.Peca(PrimitiveType.Cylinder, prato, new Vector3(0, -1.5f, 0), new Vector3(2.5f, 0.04f, 2.5f), ITMUI.Amarelo);
            t = 0f;
            while (t < 0.85f)   // sobe com a base dourada e dá um saltinho no fim
            {
                t += Time.unscaledDeltaTime; float u = Mathf.Clamp01(t / 0.85f);
                float e = 1f + 2.2f * Mathf.Pow(u - 1f, 3f) + 1.2f * Mathf.Pow(u - 1f, 2f);   // passa um pouco e volta
                float y = Mathf.LerpUnclamped(-1.4f, alturaKart, e);
                kartRaiz.localPosition = new Vector3(0, y, 0);
                baseOuro.transform.localPosition = new Vector3(0, Mathf.Min(y - 0.02f, 0.13f), 0);
                yield return null;
            }
            ITMSons.Moeda();
            t = 0f;
            while (t < 0.45f)   // o buraco fecha e a base dourada encolhe
            {
                t += Time.unscaledDeltaTime; float u = 1f - Mathf.Clamp01(t / 0.45f);
                buraco.transform.localScale = new Vector3(2.7f * u, 0.002f, 2.7f * u);
                baseOuro.transform.localScale = new Vector3(2.5f * u, 0.04f, 2.5f * u);
                yield return null;
            }
            LimparElevador();
        }

        // v0.9p MELHORAR: nuvem de fumo à volta do kart e o número VL a subir à frente dos olhos
        readonly List<Transform> fumo = new List<Transform>(); readonly List<Vector3> fumoV = new List<Vector3>(); float fumoT; int vlMostrado = -1;
        void Nuvem()
        {
            for (int i = 0; i < 12; i++)
            {
                float a = i * Mathf.PI * 2f / 12f;
                var g = ITMPowerups.Peca(PrimitiveType.Sphere, prato, new Vector3(Mathf.Cos(a) * 0.6f, 0.4f, Mathf.Sin(a) * 0.9f), Vector3.one * 0.35f, new Color(0.95f, 0.93f, 0.88f, 0.9f), true);
                fumo.Add(g.transform); fumoV.Add(new Vector3(Mathf.Cos(a) * 1.4f, Random.Range(0.4f, 1.1f), Mathf.Sin(a) * 1.4f));
            }
            fumoT = 0.7f;
        }

        void Jogar()
        {
            if (!Aberto(atual)) { ITMSons.Erro(); Aviso(PrecoJoias(atual) < 0 ? "AINDA NÃO TENS ESTE KART\n<size=40>" + OndeSeGanha(atual) + "</size>" : "GANHA-O NA HISTÓRIA OU COMPRA-O\n<size=40>CARREGA NUM + (" + PrecoJoias(atual) + " JOIAS)</size>"); return; }
            PlayerPrefs.SetInt(ChaveAtivo, 1);
            string sf = Suf(Jogador);
            if (Jogador == 2) PlayerPrefs.SetString(ChaveKartId + "2", Karts[atual].id); else GuardarKartAtual(atual);
            PlayerPrefs.SetInt(ChaveNivel + sf, nivel);
            PlayerPrefs.SetInt(ChaveOuro + sf, dourado[atual] ? 1 : 0);
            PlayerPrefs.SetInt(ChavePintura + sf, pintura);
            PlayerPrefs.SetInt(Jogador == 2 ? ITMMultijogador.ChavePiloto2 : "ITM_Piloto", pilotoAtual);
            PlayerPrefs.SetString(ChaveGomos + sf, valores[atual, 0] + "," + valores[atual, 1] + "," + valores[atual, 2] + "," + valores[atual, 3]);
            Guardar();
            PlayerPrefs.Save();
            var a = AoJogar; AoJogar = null;
            Desmontar();
            Destroy(gameObject);
            if (a != null) a(pilotoAtual);
        }

        // níveis e gomos de cada kart ficam guardados (fase de teste: as moedas são as da carteira de teste)
        void Guardar()
        {
            // v0.9o: guardado pelo id do kart ("taco:3,4,5,2,0,1;"), para tirar/acrescentar karts sem baralhar tudo
            var sb = new System.Text.StringBuilder();
            for (int i = 0; i < Karts.Length; i++)
            {
                sb.Append(Karts[i].id).Append(':').Append(niveis[i]);
                for (int c = 0; c < 4; c++) sb.Append(',').Append(valores[i, c]);
                sb.Append(dourado[i] ? ",1" : ",0").Append(';');
            }
            PlayerPrefs.SetString("ITM_GaragemProgresso2", sb.ToString());
        }

        void Carregar()
        {
            foreach (var reg in PlayerPrefs.GetString("ITM_GaragemProgresso2", "").Split(';'))
            {
                int dp = reg.IndexOf(':'); if (dp < 0) continue;
                int i = IndiceKart(reg.Substring(0, dp)); if (i < 0) continue;
                var p = reg.Substring(dp + 1).Split(',');
                if (p.Length < 6) continue;
                int v;
                for (int c = 0; c < 4; c++) if (int.TryParse(p[c + 1], out v)) valores[i, c] = Mathf.Clamp(v, 0, Segmentos);
                dourado[i] = p[5] == "1";
                niveis[i] = Karts[i].soLenda ? 5 : NivelDeGomos(Total4(i));
            }
            atual = Mathf.Clamp(KartDe(Jogador), 0, Karts.Length - 1);
            if (!Aberto(atual)) atual = 0;
            if (!NoFiltro(atual))
            {
                for (int k = Karts.Length - 1; k >= 0; k--) if (NoFiltro(k) && Aberto(k)) { atual = k; break; }
                if (!NoFiltro(atual)) for (int k = 0; k < Karts.Length; k++) if (NoFiltro(k)) { atual = k; break; }
            }
        }

        int Total4(int k) { return valores[k, 0] + valores[k, 1] + valores[k, 2] + valores[k, 3]; }

        void Cor()
        {
            if (Karts[atual].cor == null)
            {
                // Kart ITM: pinturas 1..7 e depois o dourado
                if (dourado[atual]) { dourado[atual] = false; pintura = 1; }
                else if (pintura >= ITMEstiloNovo.Pinturas.Length - 1) dourado[atual] = true;
                else pintura++;
            }
            else
            {
                // v0.9o: o DOURADO abre quando o kart chega ao nível LENDA (40 gomos) — ou com o comando de ADM
                if (!dourado[atual] && nivel < 5) { ITMSons.Erro(); Aviso("O DOURADO SÓ EXISTE NO NÍVEL LENDA"); return; }   // v0.9x
                if (!dourado[atual] && !DouradoAberto(atual))
                {
                    // V2: comprar o dourado com JOIAS (+4 km/h)
                    int preco = ITMGemas.Preco(Raridade(atual));
                    if (ITMGemas.Gemas >= preco && !Confirmar("dourado" + atual, "DOURADO POR " + preco + " JOIAS?")) return;
                    if (!ITMGemas.ComprarDourado(Karts[atual].id, Raridade(atual)))
                    {
                        ITMSons.Erro(); Aviso("DOURADO: " + preco + " JOIAS (+4 KM/H)\n<size=40>TENS " + ITMGemas.Gemas + " · GANHAM-SE NO MODO HISTÓRIA</size>"); return;
                    }
                    ITMSons.Compra(); Aviso("DOURADO COMPRADO! +4 KM/H\n<size=40>-" + preco + " JOIAS · TENS " + ITMGemas.Gemas + "</size>");
                }
                dourado[atual] = !dourado[atual];
                if (dourado[atual]) { ITMSons.Fanfarra(); Confetis(); }
            }
            Guardar();
            PorKart(false);
            AtualizarUI();
        }

        // ------------------------------------------------------------ PILOTO (v0.8d): qualquer personagem atrás do kart
        int pilotoAtual;

        void PorPiloto(int id)
        {
            if (paulo != null) Destroy(paulo.gameObject);
            pilotoAtual = id;
            // personagens ORIGINAIS (o Paulo novo do estilo novo fica desligado aqui), só com o contorno preto
            GameObject p = ITMElenco.Criar(id);
            if (p == null) return;
            p.transform.SetParent(estudio.transform, false);
            p.transform.localPosition = new Vector3(-0.35f, 0f, -2.15f);
            p.transform.localRotation = Quaternion.Euler(0, 12f, 0);   // de frente para a câmara (que está em +z)
            p.transform.localScale = Vector3.one * 1.15f;
            foreach (var c in p.GetComponentsInChildren<Collider>(true)) Destroy(c);
            ITMVariantes.Aplicar(p, ITMVariantes.Escolhida(id), id);   // v0.9o: versão escolhida (normal, prateada, dourada)
            ITMEstiloNovo.Contornar(p, 0.006f);
            paulo = p.transform;
            AtualizarPilotoIcone();
        }

        // v0.9o: o botão do piloto abre o ECRÃ DE PERSONAGENS (cartas em 2 páginas, 3D, poder, maestria, versões, comprar).
        // ESCOLHER volta à garagem com esse piloto (no 2 jogadores, para o jogador desta garagem).
        GameObject ecraPilotos;
        void AbrirPilotos(RectTransform palco)
        {
            if (ecraPilotos != null) return;
            var e = ITMPersonagensEcra.Abrir(pilotoAtual, id =>
            {
                PorPiloto(id);
                var pd = ITMPoderes.De(id);
                Aviso(ITMElenco.Nomes[id].ToUpper() + "\n<size=34>PODER: " + pd.nome + "</size>");
            });
            e.aoFechar = () => { ecraPilotos = null; PorPiloto(pilotoAtual); };   // a versão pode ter mudado
            ecraPilotos = e.gameObject;
        }

        // ------------------------------------------------------------ EMOTES (v0.9o, estilo novo)
        // À esquerda: o emote EXCLUSIVO do piloto (abre com a maestria nível 4) e os 15 emotes normais (300 moedas cada).
        // 1.º clique: o piloto faz o emote ao lado do kart · 2.º clique: compra (se faltar) e equipa para o pódio.
        GameObject painelEmotes;
        int emoteSel = -1;
        readonly List<GameObject> escondidosEmotes = new List<GameObject>();

        void AbrirEmotes(RectTransform palco)
        {
            if (painelEmotes != null) return;
            escondidosEmotes.Clear();
            foreach (Transform f in palco)
                if (f.gameObject.activeSelf && f.name != "Carteira" && f.name != "Moeda" && f.name != "Aviso") { f.gameObject.SetActive(false); escondidosEmotes.Add(f.gameObject); }
            var fundo = ITMUI.Img(palco, "Emotes", "Sprites/painel", new Color(0.071f, 0.078f, 0.165f, 0.92f));
            fundo.raycastTarget = true;
            ITMUI.PosC(fundo.rectTransform, 520, 560, 960, 900);
            ITMUI.Contorno(fundo, ITMUI.Hex("b040ff"), 5f);
            painelEmotes = fundo.gameObject;
            var tit = ITMUI.Txt(fundo.transform, "T", "EMOTES · " + ITMElenco.Nomes[pilotoAtual].ToUpper(), 44, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.Local(tit.rectTransform, 0, 400, 900, 60); ITMUI.Contorno(tit, ITMUI.AzulEscuro, 3f); ITMUI.UmaLinha(tit, 44, 20);
            var sub = ITMUI.Txt(fundo.transform, "S", "1.º clique: vês o emote · 2.º clique: equipa para o pódio", 22, new Color(1, 1, 1, 0.75f), TextAnchor.MiddleCenter);
            ITMUI.Local(sub.rectTransform, 0, 355, 900, 30);
            // exclusivo (grande)
            int ex = ITMEmote.Exclusivo(pilotoAtual);
            bool exAberto = ITMMaestria.EmoteExclusivo(pilotoAtual);
            CartaoEmote(fundo.transform, ex, 0, 250, 860, 110, exAberto, true);
            for (int i = 0; i < ITMEmote.Total; i++)
                CartaoEmote(fundo.transform, i, -300 + (i % 3) * 300, 130 - (i / 3) * 104, 280, 90, ITMLoja.EmoteDesbloqueado(i), false);
            var fechar = ITMUI.Botao(fundo.transform, "Fechar", "Sprites/hexagono", ITMUI.Laranja, "FECHAR", 34, ITMUI.AzulEscuro, FecharEmotes);
            ITMUI.Local((RectTransform)fechar.transform, 0, -395, 300, 90);
        }

        void CartaoEmote(Transform pai, int e, float x, float y, float w, float h, bool aberto, bool exclusivo)
        {
            bool equipado = exclusivo ? ITMLoja.UsaExclusivo(pilotoAtual) : ITMLoja.EmoteEquipado == e && !ITMLoja.UsaExclusivo(pilotoAtual);   // v0.9o
            var cor = exclusivo ? (aberto ? ITMUI.Hex("b040ff") : ITMUI.Hex("3a2a5a")) : (aberto ? ITMUI.Hex("232842") : ITMUI.Hex("23263a"));
            var b = ITMUI.Botao(pai, "Emote" + e, "Sprites/pilula", cor, "", 0, Color.white, () => CarregarEmote(e, aberto, exclusivo));
            ITMUI.Local((RectTransform)b.transform, x, y, w, h);
            if (e == emoteSel) ITMUI.Contorno(b.GetComponent<Image>(), ITMUI.Amarelo, 4f);
            var t = ITMUI.Txt(b.transform, "N", (exclusivo ? "EXCLUSIVO: " : "") + ITMEmote.Nome(e), exclusivo ? 36 : 26, aberto ? Color.white : new Color(1, 1, 1, 0.55f), TextAnchor.MiddleCenter);
            ITMUI.Local(t.rectTransform, 0, exclusivo ? 8 : 6, w - 40, h - 20); ITMUI.UmaLinha(t, exclusivo ? 36 : 26, 14);
            string info = exclusivo ? (aberto ? "o teu emote do pódio" : "abre com a MAESTRIA nível 4 deste piloto")
                                    : equipado ? "EQUIPADO" : aberto ? "teu" : ITMLoja.PrecoEmote + " moedas";
            var ti = ITMUI.Txt(b.transform, "I", info, exclusivo ? 22 : 18, equipado ? ITMUI.Amarelo : new Color(1, 1, 1, 0.7f), TextAnchor.MiddleCenter);
            ITMUI.Local(ti.rectTransform, 0, exclusivo ? -32 : -26, w - 30, 26);
            if (!aberto)
            {
                var cad = ITMUI.Img(b.transform, "Cadeado", "Sprites/icone_cadeado", Color.white); cad.preserveAspect = true;
                ITMUI.Local(cad.rectTransform, -w / 2 + 34, 0, 34, 34);
            }
        }

        void CarregarEmote(int e, bool aberto, bool exclusivo)
        {
            if (emoteSel != e)
            {
                emoteSel = e;
                // o piloto faz o emote ao lado do kart
                if (paulo != null)
                {
                    var em = paulo.GetComponent<ITMEmote>();
                    if (em != null) { PorPiloto(pilotoAtual); }
                    em = paulo.gameObject.AddComponent<ITMEmote>(); em.emote = e;
                }
            }
            else if (!exclusivo)
            {
                if (!aberto)
                {
                    if (!ITMLoja.ComprarEmote(e)) { ITMSons.Erro(); Aviso("FALTAM MOEDAS"); return; }
                    ITMSons.Compra();
                }
                ITMLoja.EmoteEquipado = e;
                ITMLoja.EscolherExclusivo(pilotoAtual, false);   // v0.9o: passa a usar o emote comprado (mesmo com o exclusivo aberto)
                Aviso("EQUIPADO!\n<size=40>" + ITMEmote.Nome(e) + "</size>");
            }
            else if (!aberto) { ITMSons.Erro(); Aviso("MAESTRIA NÍVEL 4"); }
            else { ITMLoja.EscolherExclusivo(pilotoAtual, true); Aviso("EQUIPADO!\n<size=40>" + ITMEmote.Nome(e) + "</size>"); }
            // volta a desenhar o painel (molduras e estados)
            var palco = painelEmotes.transform.parent as RectTransform;
            Destroy(painelEmotes); painelEmotes = null;
            foreach (var g in escondidosEmotes) if (g != null) g.SetActive(true);
            AbrirEmotes(palco);
        }

        void FecharEmotes()
        {
            if (painelEmotes != null) Destroy(painelEmotes);
            painelEmotes = null; emoteSel = -1;
            foreach (var g in escondidosEmotes) if (g != null) g.SetActive(true);
            escondidosEmotes.Clear();
            PorPiloto(pilotoAtual);   // volta à pose normal
        }

        // preço de mais um gomo na coluna s (sobe com os gomos já comprados e com o nível do kart)
        // v0.9o: e com a RARIDADE do kart (×1 Comum ... ×2,6 Celestial): até LENDA ~11 000 moedas num Comum, ~28 000 num Celestial
        // V2 PREÇOS JUSTOS: LENDA de um Comum 10 600 → 7 860 moedas; Celestial 27 550 → 15 720 (os 12 karts 216 250 → 135 580)
        // V2.1l: melhorias 40 % mais baratas (os testers e a simulação: os LENDA demoravam muito a pagar)
        int Preco(int s) { return Mathf.RoundToInt((45 + 22 * valores[atual, s] + 30 * (nivel - 1)) * (IdKart(atual) == "coroa" ? 0.75f : 1f + 0.25f * Raridade(atual)) * 1.2f / 5f) * 5; }   // 23/12: a Coroa é obrigatória no fim, por isso aprimora-se barata (~7 000 moedas até LENDA; pela raridade seriam 25 000)   // V2.1r: 2x mais caras (o kart inicial chegava ao máximo logo no início)
        // quanto já se gastou em gomos em cada kart (o REPOR devolve tudo)
        static string ChaveGasto(int k) { return "ITM_GaragemGasto_" + IdKart(k); }

        // 1.º clique: escolhe a melhoria (o botão cresce e mostra o preço, a barra mostra o gomo verde); 2.º clique: compra
        void Carregar(int s)
        {
            if (!Aberto(atual)) { ComprarKart(); return; }
            if (valores[atual, s] >= Segmentos) { ITMSons.Erro(); return; }
            if (selecionada != s) { selecionada = s; AtualizarUI(); return; }
            int preco = Preco(s);
            // v0.9o: GOMOS GRÁTIS (dos quilómetros e do passe) gastam-se primeiro
            if (ITMJornada.UsarGomoGratis()) { Melhorar(s); if (valores[atual, s] >= Segmentos) selecionada = -1; AtualizarUI(); return; }
            if (!ITMLoja.Gastar(preco)) { ITMSons.Erro(); Aviso("FALTAM " + (preco - carteira) + " MOEDAS\n<size=36>ganha-as nas corridas e nas missões</size>"); return; }
            PlayerPrefs.SetInt(ChaveGasto(atual), PlayerPrefs.GetInt(ChaveGasto(atual), 0) + preco);
            Melhorar(s);
            if (valores[atual, s] >= Segmentos) selecionada = -1;
            AtualizarUI();
        }

        void AtualizarPilotoIcone()
        {
            if (iconePiloto == null) return;
            int v = ITMVariantes.Escolhida(pilotoAtual);
            var sp = ITMUI.Spr(ITMVariantes.Cabeca(pilotoAtual, v));
            iconePiloto.sprite = sp != null ? sp : ITMUI.Spr(ITMVariantes.Carta(pilotoAtual, v));
            iconePiloto.transform.localScale = Vector3.one * 1.25f;   // pequeno "pop" quando troca
        }

        void Melhorar(int s)
        {
            if (valores[atual, s] >= Segmentos) { ITMSons.Erro(); return; }
            valores[atual, s]++;
            var seg = barras[s][valores[atual, s] - 1];
            seg.rectTransform.localScale = Vector3.one * 1.5f;
            Nuvem(); ITMSons.Compra(); if (pulo <= 0f) pulo = 0.45f;
            int novo = Karts[atual].soLenda ? 5 : NivelDeGomos(Total4(atual));
            if (novo > nivel)
            {
                nivel = novo;
                ITMSons.Fanfarra();
                PorKart(true);
                Aviso("KART MELHORADO!\n<size=44>NÍVEL " + nivel + " · " + NomeNivel(nivel) + "</size>");
            }
            Guardar();
            AtualizarUI();
        }

        // V2.1r CONFIRMAR COMPRAS (pedido do Augusto): o 1.º clique pergunta, o 2.º (em 5 s) compra
        string confirmar; float confirmarAte;
        bool Confirmar(string chave, string pergunta)
        {
            if (confirmar == chave && Time.unscaledTime < confirmarAte) { confirmar = null; return true; }
            confirmar = chave; confirmarAte = Time.unscaledTime + 5f;
            ITMSons.Passar(); Aviso(pergunta + "\n<size=40>carrega outra vez para confirmar</size>");
            return false;
        }

        void ComprarKart()
        {
            int preco = PrecoJoias(atual);
            if (preco < 0) { ITMSons.Erro(); Aviso("SÓ SE GANHA\n<size=40>" + OndeSeGanha(atual) + "</size>"); return; }
            // V2.1r: só se compram karts de biomas já abertos no modo história
            int bk, ik;
            if (BiomaDe(atual, out bk, out ik) && !ITMHistoria.BiomaAberto(bk)) { ITMSons.Erro(); Aviso("BIOMA FECHADO\n<size=40>abre o " + ITMHistoria.Biomas[bk].nome + " no modo história para o poderes comprar</size>"); return; }
            if (ITMGemas.Joias >= preco && !Confirmar("kart" + atual, "COMPRAR " + Karts[atual].nome + " POR " + preco + " JOIAS?")) return;
            if (!ITMGemas.Gastar(preco)) { ITMSons.Erro(); Aviso("FALTAM " + (preco - ITMGemas.Joias) + " JOIAS\n<size=40>" + OndeSeGanha(atual) + "</size>"); return; }
            Dar(Karts[atual].id);
            ITMSons.Compra();
            PorKart(true);
            Aviso("KART NOVO!\n<size=44>" + Karts[atual].nome + "</size>");
            AtualizarUI();
        }

        void Repor()
        {
            // v0.9o: com as moedas a sério, o REPOR devolve tudo o que se gastou em gomos neste kart (para os repartir de novo)
            int volta = PlayerPrefs.GetInt(ChaveGasto(atual), 0);
            if (Total4(atual) == 0) { ITMSons.Erro(); Aviso("ESTE KART AINDA NÃO TEM MELHORIAS"); return; }
            if (volta > 0) { ITMLoja.Ganhar(volta); PlayerPrefs.DeleteKey(ChaveGasto(atual)); }
            Aviso("MELHORIAS REPOSTAS\n<size=40>+" + volta + " MOEDAS DE VOLTA</size>");
            for (int s = 0; s < 4; s++) valores[atual, s] = 0;
            selecionada = -1;
            nivel = Karts[atual].soLenda ? 5 : 1; dourado[atual] = false; PorKart(false); Guardar(); AtualizarUI();
        }

        void AtualizarUI()
        {
            int total = 0;
            for (int s = 0; s < 4; s++)
            {
                int v = valores[atual, s];
                total += v;
                for (int k = 0; k < Segmentos; k++)
                    barras[s][k].color = k < v ? (v == Segmentos ? ITMUI.Hex("ffb000") : ITMUI.Amarelo)
                                       : (s == selecionada && k == v) ? ITMUI.Hex("4fd14a") : ITMUI.Hex("b3a88c");
                // botão: pequeno "+" · escolhido = largo com o preço · coluna cheia = MÁX cinzento
                float y = 240 - s * 158;
                var rt = botoesMais[s]; var im = rt.GetComponent<Image>(); var t = textosMais[s];
                if (v >= Segmentos) { ITMUI.Local(rt, 262, y - 6, 108, 98); im.color = ITMUI.Hex("9a9aa0"); t.text = "MÁX"; t.fontSize = 28; }
                else if (s == selecionada) { ITMUI.Local(rt, 300, y - 6, 250, 112); im.color = ITMUI.Laranja; bool gr = ITMJornada.GomosGratis > 0; t.text = gr ? "GRÁTIS" : Preco(s).ToString(); t.fontSize = gr ? 44 : 58; }
                else { ITMUI.Local(rt, 262, y - 6, 108, 98); im.color = ITMUI.Laranja; t.text = "+"; t.fontSize = 60; }
            }
            tNome.text = Karts[atual].nome;
            if (tCor != null) tCor.text = Karts[atual].cor == null ? (dourado[atual] ? "DOURADO" : "COR") : (dourado[atual] ? "NORMAL" : DouradoAberto(atual) ? "DOURADO" : nivel < 5 ? "DOURADO (L5)" : "DOURADO " + ITMGemas.Preco(Raridade(atual)) + " JOIAS");
            if (vlMostrado < 0 || !Aberto(atual) || Mathf.Abs(VLAtual() - vlMostrado) > 60) vlMostrado = VLAtual();
            tCC.text = vlMostrado + " VL";
            tMais.text = selecionada >= 0 ? "+" + (VLAtual(selecionada) - VLAtual()) : "";
            // valor real de cada coluna ao lado do nome (os karts são todos diferentes)
            for (int s3 = 0; s3 < 4 && valoresTxt[s3] != null; s3++)
            {
                int g3 = valores[atual, s3];
                valoresTxt[s3].text = s3 == 0 ? Mathf.RoundToInt(Kmh(atual, g3, true)) + " km/h"
                                    : s3 == 1 ? Acel(atual, g3).ToString("0.0")
                                    : s3 == 2 ? Viragem(atual, g3).ToString("0.00")
                                    : Forca(atual, g3).ToString("0.00");
            }
            tCarteira.text = carteira.ToString("#,0").Replace(",", " ");
            if (tJoias != null) tJoias.text = ITMGemas.Joias + " JOIAS";
            if (tNota != null)
                tNota.text = ITMJornada.GomosGratis > 0
                    ? "<color=#2BA84A><b>" + ITMJornada.GomosGratis + " MELHORIA" + (ITMJornada.GomosGratis > 1 ? "S" : "") + " GRÁTIS</b></color> · o próximo em " + ITMJornada.KmParaGomo.ToString("0") + " km"
                    : "1 melhoria grátis a cada " + ITMJornada.KmPorGomo.ToString("0") + " km de corrida · faltam " + ITMJornada.KmParaGomo.ToString("0") + " km";
            int rr = Raridade(atual);
            if (!Aberto(atual))
            {
                { int bk2, ik2; tCC.text = PrecoJoias(atual) < 0 ? "HISTÓRIA" : BiomaDe(atual, out bk2, out ik2) && !ITMHistoria.BiomaAberto(bk2) ? "FECHADO" : PrecoJoias(atual) + " JOIAS"; }
                for (int s2 = 0; s2 < 4; s2++) { var t2 = textosMais[s2]; t2.text = "$"; t2.fontSize = 44; }
            }
            tNivel.text = "<color=#" + CoresRaridade[rr] + ">" + NomesRaridade[rr] + "</color>  ·  NÍVEL " + nivel + " · " + NomeNivel(nivel)
                        + "\n<size=20>A-B " + Mathf.RoundToInt(Kmh(atual, valores[atual, 0], true)) + " KM/H · VOLTAS " + Mathf.RoundToInt(Kmh(atual, valores[atual, 0], false))
                        + " KM/H · " + papel[atual].ToUpper() + " · " + (PosicaoNaLista() + 1) + "/" + Karts.Length
                        + (nivel < 5 && !Karts[atual].soLenda ? "\nFALTAM " + (GomosNivel[nivel] - Total4(atual)) + " MELHORIAS PARA " + NomeNivel(nivel + 1) : "")
                        + "\n<color=#" + (nivel >= 5 ? "FFE14D" : "7A7FA8") + ">" + TracoLenda(atual) + (nivel >= 5 ? "" : " (no LENDA)") + "</color></size>";
            for (int k = 0; k < estrelas.Count; k++) estrelas[k].color = k < nivel ? ITMUI.Amarelo : ITMUI.Hex("3a3d44");
        }

        void Aviso(string txt) { tAviso.text = txt; avisoT = 2.6f; tAviso.rectTransform.localScale = Vector3.one * 0.3f; }

        // ------------------------------------------------------------ confetis 3D (cubinhos coloridos)
        readonly List<Transform> conf = new List<Transform>();
        readonly List<Vector3> confV = new List<Vector3>();
        void Confetis()
        {
            Color[] cs = { ITMUI.Amarelo, ITMUI.Laranja, ITMUI.AzulTurbo, ITMUI.Vermelho, ITMUI.Hex("7cc44a"), Color.white };
            for (int i = 0; i < 70; i++)
            {
                var g = Forma(PrimitiveType.Cube, estudio.transform, new Vector3(Random.Range(-0.8f, 0.8f), 1.2f, Random.Range(-0.8f, 0.8f)), new Vector3(0.07f, 0.012f, 0.05f), cs[i % cs.Length], 0f);
                g.transform.rotation = Random.rotation;
                conf.Add(g.transform);
                confV.Add(new Vector3(Random.Range(-1.2f, 1.2f), Random.Range(2.5f, 4.2f), Random.Range(-1.2f, 0.6f)));
            }
        }

        // ------------------------------------------------------------ rodar e animar
        public void Arrastar(float dx) { ultimoToque = Time.unscaledTime; prato.Rotate(0f, -dx * 0.35f, 0f, Space.Self); }

        void Update()
        {
            if (prato == null) return;
            if (iconePiloto != null) { float e = iconePiloto.transform.localScale.x; if (e > 1.001f) iconePiloto.transform.localScale = Vector3.one * Mathf.Lerp(e, 1f, Time.unscaledDeltaTime * 10f); }
            if (tCarteira != null && Time.frameCount % 15 == 0) { tCarteira.text = carteira.ToString("#,0").Replace(",", " "); if (tJoias != null) tJoias.text = ITMGemas.Joias + " JOIAS"; }   // (o admin pode dar moedas a meio)
            if (bonusAviso && tAviso != null) { bonusAviso = false; Aviso("BEM-VINDO À GARAGEM!\n<size=40>+500 MOEDAS PARA OS PRIMEIRAS MELHORIAS</size>"); }
            float dt = Time.unscaledDeltaTime;
            if (Time.unscaledTime - ultimoToque > 2f) prato.Rotate(0f, rodar * dt, 0f, Space.Self);
            // salto do kart quando sobe de nível
            if (pulo > 0f)
            {
                pulo = Mathf.Max(0f, pulo - dt * 1.4f);
                float k = Mathf.Sin((1f - pulo) * Mathf.PI);
                kartRaiz.localPosition = new Vector3(0, alturaKart + k * 0.35f, 0);
                kartRaiz.localScale = Vector3.one * 0.01f * EscalaKart * (1f + Mathf.Sin((1f - pulo) * Mathf.PI * 3f) * 0.08f * pulo);
            }
            // o Paulo respira e salta de alegria nas melhorias
            if (paulo != null)
                paulo.localPosition = new Vector3(-0.35f, Mathf.Abs(Mathf.Sin(Time.unscaledTime * 2.2f)) * 0.02f + (pulo > 0f ? Mathf.Sin((1f - pulo) * Mathf.PI * 2f) * 0.18f * pulo : 0f), -2.15f);
            for (int i = conf.Count - 1; i >= 0; i--)
            {
                var v = confV[i]; v.y = Mathf.Max(v.y - 7f * dt, -1.2f); v.x *= 1f - dt * 0.8f; v.z *= 1f - dt * 0.8f; confV[i] = v;   // caem devagar, como papelinhos
                conf[i].position += v * dt; conf[i].Rotate(300f * dt, 200f * dt, 0f);
                if (conf[i].position.y < Origem.y + 0.02f) { Destroy(conf[i].gameObject); conf.RemoveAt(i); confV.RemoveAt(i); }
            }
            // v0.9p: o VL conta até ao valor novo e o fumo da melhoria espalha-se e desaparece
            if (tCC != null && vlMostrado >= 0 && Aberto(atual) && vlMostrado != VLAtual())
            {
                vlMostrado = (int)Mathf.MoveTowards(vlMostrado, VLAtual(), Mathf.Max(1f, 40f * dt));
                tCC.text = vlMostrado + " VL"; tCC.rectTransform.localScale = Vector3.one * 1.25f;
            }
            if (tCC != null) tCC.rectTransform.localScale = Vector3.Lerp(tCC.rectTransform.localScale, Vector3.one, dt * 8f);
            if (fumo.Count > 0)
            {
                fumoT -= dt;
                for (int i = fumo.Count - 1; i >= 0; i--)
                {
                    if (fumo[i] == null) { fumo.RemoveAt(i); fumoV.RemoveAt(i); continue; }
                    fumo[i].localPosition += fumoV[i] * dt; fumoV[i] *= 1f - dt * 2.5f;
                    fumo[i].localScale = Vector3.one * Mathf.Lerp(0.9f, 0.35f, Mathf.Clamp01(fumoT / 0.7f));
                    var r = fumo[i].GetComponent<Renderer>(); if (r != null) ITMPowerups.CorTransp(r, new Color(0.95f, 0.93f, 0.88f, 0.9f * Mathf.Clamp01(fumoT / 0.7f)));
                    if (fumoT <= 0f) { Destroy(fumo[i].gameObject); fumo.RemoveAt(i); fumoV.RemoveAt(i); }
                }
            }
            // barras a voltar ao tamanho e o aviso a crescer/desaparecer
            for (int s = 0; s < 4; s++) foreach (var b in barras[s]) b.rectTransform.localScale = Vector3.Lerp(b.rectTransform.localScale, Vector3.one, dt * 10f);
            if (avisoT > 0f)
            {
                avisoT -= dt;
                tAviso.rectTransform.localScale = Vector3.Lerp(tAviso.rectTransform.localScale, Vector3.one, dt * 9f);
                if (avisoT <= 0f) tAviso.text = "";
            }
        }

        void OnDestroy() { Desmontar(); }

        // v0.9o: desfaz a garagem JÁ (e não só no fim do frame, com o Destroy). No 2 jogadores a garagem do jogador 2 abre
        // logo a seguir à do jogador 1: se a 1.ª só se desfizesse depois, voltava a ligar o menu antigo por cima da 2.ª.
        bool desmontada;
        void Desmontar()
        {
            if (desmontada) return;
            desmontada = true;
            Guardar(); PlayerPrefs.Save();
            if (estudio != null) { estudio.SetActive(false); Destroy(estudio); }
            if (perfilBrilho != null) Destroy(perfilBrilho);
            foreach (var c in escondidos) if (c != null) c.enabled = true;
            RenderSettings.ambientLight = ambAntes; RenderSettings.ambientMode = modoAntes; RenderSettings.fog = fogAntes;
            var cv = GetComponent<Canvas>(); if (cv != null) cv.enabled = false;
        }
    }

    // recebe o arrastar no fundo 3D e passa à garagem
    public class ITMGaragemArrastar : MonoBehaviour, IDragHandler
    {
        public ITMGaragemTeste garagem;
        public void OnDrag(PointerEventData e) { if (garagem != null) garagem.Arrastar(e.delta.x); }
    }

    // v0.9o: qual é o kart da garagem que este kart leva (para a cor do rasto)
    public class ITMKartGaragemId : MonoBehaviour { public string id; }
}
