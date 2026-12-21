using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // Progresso guardado no PC (PlayerPrefs): nomes dos jogadores, títulos, estatísticas, flags.
    // Tudo o resto (maestria, conquistas, desafios, troféus, recordes) usa estas funções.
    public static class ITMProgresso
    {
        // ------------------------------------------------------------ nomes e títulos
        public static string Nome(int jogador)
        {
            string n = PlayerPrefs.GetString("ITM_Nome" + jogador, "");
            return string.IsNullOrEmpty(n) ? "JOGADOR " + jogador : n;
        }

        public static void MudarNome(int jogador, string n)
        {
            n = (n ?? "").Trim();
            if (n.Length > 14) n = n.Substring(0, 14);
            PlayerPrefs.SetString("ITM_Nome" + jogador, n.ToUpperInvariant());
            PlayerPrefs.Save();
        }

        // título equipado (id do título; "" = sem título)
        public static string Titulo(int jogador)
        {
            string t = PlayerPrefs.GetString("ITM_Titulo" + jogador, "");
            return TituloDesbloqueado(t) && PodeUsar(jogador, t) && !DePersonagemRemovida(t) ? t : "";
        }

        // V2.1m: personagem a que o título pertence (m:ID, d:ID, f:ID.N); -1 se não for de personagem
        public static int PersonagemDoTitulo(string id)
        {
            if (string.IsNullOrEmpty(id) || id.Length < 3 || id[1] != ':' || (id[0] != 'm' && id[0] != 'd' && id[0] != 'f')) return -1;
            string v = id.Substring(2); int k = v.IndexOf('.'); if (k >= 0) v = v.Substring(0, k);
            int n; return int.TryParse(v, out n) ? n : -1;
        }
        // títulos de personagens que saíram do jogo (Indian Pride) deixam de aparecer e de se poder usar
        public static bool DePersonagemRemovida(string id) { int p = PersonagemDoTitulo(id); return p >= 0 && ITMSkins.Removido(p); }

        // títulos de admin ("a:...") são só do jogador 1
        public static bool PodeUsar(int jogador, string id) { return !(id != null && id.StartsWith("a:") && jogador != 1); }
        public static bool Brilhante(string id) { return id != null && (id.StartsWith("a:") || ITMFama.ArcoIris(id)); }

        // cor própria do título (fama); null = a cor normal
        public static Color? CorTitulo(string id)
        {
            if (id == ITMEquipas.TituloImponente) return ITMUI.Hex("B040FF");   // V2: roxo do Imponente
            string c = ITMFama.CorTitulo(id);
            if (string.IsNullOrEmpty(c) || ITMFama.ArcoIris(id)) return null;
            return ITMUI.Hex(c);
        }

        // REMAKE: raridade dos títulos (a placa do cartão de batalha e a lista de títulos ganham a cor dela)
        //   0 COMUM: feitos · 1 RARO: maestria nível 2 e medalhas de OURO · 2 ÉPICO: maestria nível 5 e missões completas
        //   3 LENDÁRIO: medalhas LENDA e fama · 4 MÍTICO: feitos secretos, Imponente e admin
        public static readonly string[] NomesRaridadeTitulo = { "COMUM", "RARO", "ÉPICO", "LENDÁRIO", "MÍTICO" };
        public static readonly string[] CoresRaridadeTitulo = { "C9D6F2", "4FD18B", "B040FF", "FFC23D", "FF8A2B" };
        public static int RaridadeTitulo(string id)
        {
            if (string.IsNullOrEmpty(id) || id.Length < 2) return 0;
            if (id.StartsWith("a:") || id == ITMEquipas.TituloImponente) return 4;
            string v = id.Substring(2); int n;
            switch (id[0])
            {
                case 'c': return int.TryParse(v, out n) && n >= 0 && n < ITMConquistas.Total && ITMConquistas.Lista[n].secreta ? 4 : 0;
                case 'm': return 1;
                case 'd': case 'p': return 2;
                case 'f': return 3;
                case 't': return v.EndsWith(".4") ? 3 : 1;
            }
            return 1;
        }

        public static void EquiparTitulo(int jogador, string id)
        {
            PlayerPrefs.SetString("ITM_Titulo" + jogador, id ?? "");
            PlayerPrefs.Save();
        }

        public static bool TituloDesbloqueado(string id)
        {
            if (string.IsNullOrEmpty(id)) return false;
            return PlayerPrefs.GetInt("ITM_TitOK_" + id, 0) == 1;
        }

        public static void DesbloquearTitulo(string id)
        {
            if (string.IsNullOrEmpty(id) || TituloDesbloqueado(id)) return;
            PlayerPrefs.SetInt("ITM_TitOK_" + id, 1);
            string lista = PlayerPrefs.GetString("ITM_Titulos", "");
            PlayerPrefs.SetString("ITM_Titulos", lista.Length == 0 ? id : lista + ";" + id);
            PlayerPrefs.Save();
        }

        // V2.1m: a lista para escolher já não mostra (1) títulos de personagens removidas nem (2) os níveis de FAMA
        // ultrapassados: de FAMOSO a IMORTAL eram 6 títulos por personagem (33 × 6 = 198); agora fica só o mais alto de cada uma.
        // todos = true devolve a lista crua (para o "repor progresso" apagar tudo).
        public static List<string> TitulosDesbloqueados(bool todos = false)
        {
            var r = new List<string>();
            foreach (var t in PlayerPrefs.GetString("ITM_Titulos", "").Split(';'))
            {
                if (string.IsNullOrEmpty(t) || !TituloDesbloqueado(t) || r.Contains(t)) continue;
                if (!todos)
                {
                    if (DePersonagemRemovida(t)) continue;
                    if (t.StartsWith("f:"))
                    {
                        var p = t.Substring(2).Split('.'); int id, n;
                        if (p.Length == 2 && int.TryParse(p[0], out id) && int.TryParse(p[1], out n) && n < ITMFama.Nivel(id)) continue;
                    }
                }
                r.Add(t);
            }
            return r;
        }

        // texto de um título: "c:N" = conquista N, "m:ID" = maestria nível 2, "d:ID" = maestria nível 5, "x:nome" = especial
        public static string TextoTitulo(string id)
        {
            if (string.IsNullOrEmpty(id) || id.Length < 3) return "";
            string v = id.Substring(2);
            int n;
            switch (id[0])
            {
                case 'c': return int.TryParse(v, out n) ? ITMConquistas.Nome(n) : "";
                case 'm': return int.TryParse(v, out n) ? ITMMaestria.Titulo(n) : "";
                case 'd': return int.TryParse(v, out n) ? ITMMaestria.TituloDourado(n) : "";
                case 'x': return v.ToUpperInvariant();
                case 'a': return "ADMIN SUPREMO DO ITM";
                case 'f': return ITMFama.TextoTitulo(v);
                case 't': return ITMCarreira.TextoTitulo(v);                                    // REMAKE: medalhas OURO/LENDA
                case 'p': return int.TryParse(v, out n) && n >= 0 && n < ITMPersonagens.ITMElenco.Total ? ITMMissoes.TituloFa(n) : "";   // REMAKE: missões
            }
            return "";
        }

        // ------------------------------------------------------------ contadores e flags
        public static int Contador(string chave) { return PlayerPrefs.GetInt("ITM_St_" + chave, 0); }
        public static int Somar(string chave, int n = 1)
        {
            int v = Contador(chave) + n;
            PlayerPrefs.SetInt("ITM_St_" + chave, v);
            return v;
        }
        public static void Definir(string chave, int v) { PlayerPrefs.SetInt("ITM_St_" + chave, v); }

        public static bool Flag(string chave) { return PlayerPrefs.GetInt("ITM_Fl_" + chave, 0) == 1; }
        public static void Marcar(string chave) { PlayerPrefs.SetInt("ITM_Fl_" + chave, 1); }
        public static void Desmarcar(string chave) { PlayerPrefs.DeleteKey("ITM_Fl_" + chave); }

        public static void Guardar() { PlayerPrefs.Save(); }

        // tempo em texto: 1:23.45
        public static string Tempo(float s)
        {
            if (s <= 0f || float.IsInfinity(s)) return "--:--.--";
            int m = Mathf.FloorToInt(s / 60f);
            float r = s - m * 60f;
            return m + ":" + r.ToString("00.00", System.Globalization.CultureInfo.InvariantCulture);
        }

        // apaga também o progresso novo (botão de teste nas Opções)
        public static void Repor()
        {
            var chaves = new List<string>();
            for (int i = 0; i < 64; i++)
            {
                chaves.Add("ITM_XP_" + i); chaves.Add("ITM_MaeN_" + i); chaves.Add("ITM_VarP_" + i);
                chaves.Add("ITM_Prata_" + i); chaves.Add("ITM_Fama_" + i); chaves.Add("ITM_FamaN_" + i);
            }
            foreach (var t in TitulosDesbloqueados(true)) chaves.Add("ITM_TitOK_" + t);
            chaves.Add("ITM_Titulos"); chaves.Add("ITM_Titulo1"); chaves.Add("ITM_Titulo2");
            for (int i = 0; i < ITMConquistas.Total; i++) chaves.Add("ITM_Conq_" + i);
            foreach (var tc in ITMTacasAB.Lista) for (int e = 0; e < 5; e++) chaves.Add("ITM_TacaAB2_" + tc.cena + "_" + e);
            for (int t = 0; t < 5; t++) for (int e = 0; e < 5; e++) chaves.Add("ITM_TacaAB_" + t + "_" + e);
            foreach (var m in ITMMapas.Lista) { chaves.Add("ITM_Rec_" + m.cena); chaves.Add("ITM_Med_" + m.cena); chaves.Add("ITM_Fl_corrido_" + m.cena); }
            for (int i = 0; i < 128; i++) chaves.Add("ITM_Fl_ganhou_" + i);
            foreach (var f in new[] { "pesadelo_1", "pesadelo_2", "pesadelo_kart", "limpo_ok" }) chaves.Add("ITM_Fl_" + f);
            foreach (var k in chaves) PlayerPrefs.DeleteKey(k);
            foreach (var c in ITMConquistas.ChavesContadores) PlayerPrefs.DeleteKey("ITM_St_" + c);
            ITMDesafios.Repor();
            ITMCarreira.Repor();
            foreach (var b in ITMMissoes.Bases()) PlayerPrefs.DeleteKey("ITM_Fl_poder_" + b);
            ITMContraRelogio.ApagarFantasmas();
            PlayerPrefs.Save();
        }
    }

    // ---------------------------------------------------------------- estatísticas da corrida
    // O que cada jogador fez na corrida atual (para desafios, conquistas e maestria).
    public class ITMStatsCorrida
    {
        public int miniTurbos, superTurbos, ultraTurbos, truques, vacuos, acertos, acertosBola, atingido, escudoSalvou;
        public int itensUsados, moedas, foraPista, saltos;
        public int poderes, saltosCarregados, bloqueiosAtras, refletidos;   // REMAKE (caderneta)
        public bool travou, trovoadaEmUltimo, usouItemDeAtaque;
        public int arranque;          // 1 perfeito, -1 motor afogado, 0 normal
        public float tempoEmUltimo;
        public int posicaoAntesDoFim = 99;  // posição a 10% do fim (para o "foto-finish")
        public bool foiUltimo;
    }

    public static class ITMEventos
    {
        static readonly ITMStatsCorrida[] stats = { new ITMStatsCorrida(), new ITMStatsCorrida(), new ITMStatsCorrida() };

        public static void Reset() { for (int i = 0; i < stats.Length; i++) stats[i] = new ITMStatsCorrida(); }

        // 1 ou 2 se o kart é de um jogador, 0 se é bot
        public static int Jogador(KartGame.KartSystems.ArcadeKart k)
        {
            var p = ITMPista.Atual;
            if (p == null || k == null) return 0;
            if (k == p.KartJogador) return 1;
            if (k == p.KartJogador2) return 2;
            return 0;
        }

        public static ITMStatsCorrida De(int jogador) { return stats[Mathf.Clamp(jogador, 0, 2)]; }
        public static ITMStatsCorrida De(KartGame.KartSystems.ArcadeKart k) { return stats[Jogador(k)]; }
    }

    // ---------------------------------------------------------------- avisos no ecrã (conquistas, desafios, níveis)
    // Aparecem em cima, um de cada vez, em qualquer cena (o canvas não é destruído ao mudar de cena).
    public class ITMAvisos : MonoBehaviour
    {
        struct Aviso { public string titulo, texto; public Color cor; }
        static ITMAvisos inst;
        readonly Queue<Aviso> fila = new Queue<Aviso>();
        RectTransform caixa;
        Text tTitulo, tTexto;
        Image fundo;
        float t = -1f;

        public static void Mostrar(string titulo, string texto, Color cor)
        {
            if (inst == null)
            {
                Canvas cv;
                ITMUI.NovoCanvas("ITM Avisos", 200, out cv);
                DontDestroyOnLoad(cv.gameObject);
                inst = cv.gameObject.AddComponent<ITMAvisos>();
                inst.Montar(cv);
            }
            inst.fila.Enqueue(new Aviso { titulo = titulo, texto = texto, cor = cor });
        }

        void Montar(Canvas cv)
        {
            var raiz = (RectTransform)cv.transform;
            fundo = ITMUI.Img(raiz, "Aviso", "Sprites/painel", ITMUI.AzulEscuro);
            caixa = fundo.rectTransform;
            caixa.anchorMin = caixa.anchorMax = new Vector2(0.5f, 1f);
            caixa.pivot = new Vector2(0.5f, 1f);
            caixa.sizeDelta = new Vector2(760, 120);
            caixa.anchoredPosition = new Vector2(0, 200);
            fundo.pixelsPerUnitMultiplier = 2f;
            tTitulo = ITMUI.Txt(caixa, "Titulo", "", 30, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.Local(tTitulo.rectTransform, 0, 26, 720, 44);
            ITMUI.Contorno(tTitulo, Color.black, 2);
            tTexto = ITMUI.Txt(caixa, "Texto", "", 24, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(tTexto.rectTransform, 0, -22, 720, 56);
            tTexto.resizeTextForBestFit = true; tTexto.resizeTextMinSize = 14; tTexto.resizeTextMaxSize = 24;   // v0.9o: textos longos (códigos, jornada) cabem
        }

        void Update()
        {
            if (t < 0f)
            {
                if (fila.Count == 0) return;
                var a = fila.Dequeue();
                tTitulo.text = a.titulo; tTexto.text = a.texto;
                fundo.color = new Color(a.cor.r * 0.35f, a.cor.g * 0.35f, a.cor.b * 0.35f, 0.95f);
                tTitulo.color = a.cor;
                t = 0f;
                ITMSons.Caixa();
            }
            t += Time.unscaledDeltaTime;
            float y = t < 0.35f ? Mathf.Lerp(200f, -20f, t / 0.35f) : t < 3.2f ? -20f : Mathf.Lerp(-20f, 200f, (t - 3.2f) / 0.35f);
            caixa.anchoredPosition = new Vector2(0, y);
            if (t > 3.6f) t = -1f;
        }
    }

    // Texto a brilhar com as cores do arco-íris (título de admin).
    public class ITMArcoIris : MonoBehaviour
    {
        Graphic g;
        void Start() { g = GetComponent<Graphic>(); }
        void Update()
        {
            if (g == null) return;
            var c = Color.HSVToRGB(Mathf.Repeat(Time.unscaledTime * 0.35f, 1f), 0.55f, 1f);
            c.a = g.color.a;
            g.color = c;
        }
    }
}
