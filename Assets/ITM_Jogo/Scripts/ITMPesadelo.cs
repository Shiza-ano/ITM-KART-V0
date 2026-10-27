using System.Collections;
using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace ITMJogo
{
    // MODO PESADELO ("5 noites com o Paulo"), no estilo dos FNAF do Roblox — versão v0.6 (FUGA):
    // uma pizzaria PEQUENA feita só para isto e um (ou dois) Paulos atrás de ti. O objetivo é FUGIR:
    //  - apanha as 4 peças do teu kart (só cabem 2 nos bolsos de cada vez) e leva-as à OFICINA;
    //  - com as 4 entregues, monta o kart (barulho!) e abre o portão da garagem (demora: aguenta até abrir);
    //  - entra no kart e foge. Se der as 6 da manhã antes disso, perdeste.
    //  - O relógio só faz pressão: a cada hora o Paulo fica mais agressivo. Sai do palco logo no início.
    //  - Armários: o MEDO enche depressa (~8 s). Se o Paulo te viu entrar, aparece o aviso — sai já!
    //  - Lanterna: F liga/desliga; clique direito (ou Q) = FLASH, atordoa o Paulo ~2 s mas gasta muita bateria.
    //  - Correr (SHIFT) até ao fim do fôlego deixa-te EXAUSTO: lento, a arfar, e o Paulo ouve-te.
    //  - NOITE NORMAL -> PAULO ANIMATRONIC · 6.ª NOITE -> PAULO GOLDEN · 1.ª fuga (qualquer) -> KART PESADELO
    // A pizzaria é construída por código numa cena vazia (não carrega o mapa grande das corridas).
    public static class ITMPesadelo
    {
        public const string ChaveKart = "esp:pesadelo";
        public const int CorridasParaAbrir = 10;
        public static bool Ativo;
        public static int Noite = 1;   // 1 = noite normal, 2 = 6.ª noite
        static int contador;

        public static bool Aberto { get { return ITMProgresso.Flag("adm_pesadelo") || ITMProgresso.Flag("pesadelo_1") || ITMProgresso.Contador("corridas") >= CorridasParaAbrir; } }
        public static bool SextaAberta { get { return ITMProgresso.Flag("pesadelo_1") || ITMProgresso.Flag("adm_sexta"); } }
        public static string ComoAbrir { get { return "faz " + CorridasParaAbrir + " corridas (" + Mathf.Min(CorridasParaAbrir, ITMProgresso.Contador("corridas")) + "/" + CorridasParaAbrir + ")"; } }

        // cria uma cena nova e vazia, troca para ela e fecha as outras
        public static void Comecar(int noite)
        {
            Ativo = true;
            Noite = Mathf.Clamp(noite, 1, 2);
            Time.timeScale = 1f;
            AudioListener.pause = false;
            foreach (var m in Object.FindObjectsOfType<ITMMusicaMenu>()) Object.Destroy(m.gameObject);
            var antigas = new List<Scene>();
            for (int i = 0; i < SceneManager.sceneCount; i++) antigas.Add(SceneManager.GetSceneAt(i));
            var nova = SceneManager.CreateScene("ITM_Pesadelo_" + (++contador));
            SceneManager.SetActiveScene(nova);
            new GameObject("ITM_Pesadelo").AddComponent<ITMPesadeloJogo>();
            foreach (var s in antigas) if (s.isLoaded && s != nova) SceneManager.UnloadSceneAsync(s);
        }

        public static void Sair()
        {
            Ativo = false;
            Time.timeScale = 1f;
            AudioListener.pause = false;
            Cursor.lockState = CursorLockMode.None;
            Cursor.visible = true;
            SceneManager.LoadScene(ITMMenuPrincipal.Cena);
        }

        // chamado pelo ITMArranque sempre que uma cena "normal" abre (o pesadelo usa uma cena criada à parte)
        public static void AoCarregar(Scene cena) { Ativo = false; }

        // ------------------------------------------------------------ sons (feitos por código)
        static readonly Dictionary<string, AudioClip> sons = new Dictionary<string, AudioClip>();

        static AudioClip Gerar(string nome, float duracao, System.Func<float, float> f)
        {
            AudioClip c;
            if (sons.TryGetValue(nome, out c) && c != null) return c;
            int sr = 22050, n = Mathf.CeilToInt(sr * duracao);
            var d = new float[n];
            for (int i = 0; i < n; i++) d[i] = Mathf.Clamp(f((float)i / sr), -1f, 1f);
            c = AudioClip.Create(nome, n, 1, sr, false);
            c.SetData(d, 0);
            sons[nome] = c;
            return c;
        }

        static float Ruido() { return Random.value * 2f - 1f; }
        static float Sen(float hz, float t) { return Mathf.Sin(2f * Mathf.PI * hz * t); }

        public static AudioClip Passo { get { return Gerar("passo", 0.14f, t => Sen(80f, t) * Mathf.Exp(-t * 35f) * 0.5f + Ruido() * Mathf.Exp(-t * 70f) * 0.15f); } }
        public static AudioClip PassoMetal { get { return Gerar("passoMetal", 0.4f, t => Sen(55f, t) * Mathf.Exp(-t * 18f) * 0.8f + (Sen(910f, t) + Sen(1370f, t) * 0.6f) * Mathf.Exp(-t * 14f) * 0.18f + Ruido() * Mathf.Exp(-t * 50f) * 0.2f); } }
        public static AudioClip Coracao { get { return Gerar("coracao", 0.55f, t => Sen(48f, t) * (Mathf.Exp(-t * 22f) + (t > 0.2f ? Mathf.Exp(-(t - 0.2f) * 22f) * 0.8f : 0f)) * 0.9f); } }
        public static AudioClip Grito
        {
            get
            {
                return Gerar("grito", 1.4f, t =>
                {
                    float f = Mathf.Lerp(1100f, 260f, t / 1.4f);
                    float saw = 2f * Mathf.Repeat(f * t, 1f) - 1f;
                    float env = Mathf.Min(1f, t * 30f) * Mathf.Clamp01(1.4f - t);
                    return (saw * 0.7f + Ruido() * 0.6f + Sen(f * 1.5f, t) * 0.4f) * env * 1.4f;
                });
            }
        }
        public static AudioClip Sino { get { return Gerar("sino", 2.2f, t => (Sen(523f, t) + Sen(1046f, t) * 0.5f + Sen(1568f, t) * 0.25f) * Mathf.Exp(-t * 2.2f) * 0.35f); } }
        public static AudioClip Zumbido { get { return Gerar("zumbido", 4f, t => (Sen(45f, t) * 0.5f + Sen(46.5f, t) * 0.4f + Sen(90f, t) * 0.1f) * 0.25f + Ruido() * 0.02f); } }
        public static AudioClip Arfar { get { return Gerar("arfar", 0.7f, t => Ruido() * Mathf.Sin(Mathf.PI * Mathf.Clamp01(t / 0.7f)) * (0.35f + 0.25f * Sen(3f, t))); } }
        public static AudioClip FlashSom { get { return Gerar("flash", 0.45f, t => (Sen(2400f - 3000f * t, t) * 0.4f + Ruido() * 0.3f) * Mathf.Exp(-t * 9f)); } }
        public static AudioClip Motor { get { return Gerar("motor", 1.6f, t => { float f = 55f + 90f * Mathf.Clamp01(t / 1.2f); float saw = 2f * Mathf.Repeat(f * t, 1f) - 1f; return (saw * 0.5f + Ruido() * 0.15f) * Mathf.Min(1f, t * 8f) * Mathf.Clamp01((1.6f - t) * 3f); }); } }
        public static AudioClip Clique { get { return Gerar("clique", 0.05f, t => Ruido() * Mathf.Exp(-t * 120f) * 0.6f); } }
        public static AudioClip Porta { get { return Gerar("porta", 0.5f, t => (Sen(140f + 60f * t, t) * 0.4f + Ruido() * 0.25f) * Mathf.Exp(-t * 6f)); } }
        public static AudioClip Ferramenta { get { return Gerar("ferramenta", 0.25f, t => (Sen(1800f, t) * 0.3f + Ruido() * 0.5f) * Mathf.Exp(-t * 16f)); } }
        public static AudioClip Musica
        {
            get
            {
                return Gerar("caixinha", 3.2f, t =>
                {
                    float[] n = { 659f, 587f, 523f, 587f, 659f, 659f, 659f, 0f };
                    float f = n[Mathf.Min(7, (int)(t / 0.4f))];
                    float u = Mathf.Repeat(t, 0.4f);
                    return f > 0f ? Sen(f, t) * Mathf.Exp(-u * 7f) * 0.12f : 0f;
                });
            }
        }
    }

    // ---------------------------------------------------------------- a pizzaria (grelha de salas)
    // Cada letra é uma casa de 2,5 m:  # parede · . chão · S palco · T mesa · A máquina da arcada · K bancada da cozinha
    // W cabine da casa de banho · D secretária · C armário (esconderijo) · P sítio possível de peça/pilha
    // J início (escritório) · B bancada da oficina (onde se monta o kart)
    public static class ITMPizzariaMapa
    {
        public const float C = 2.5f, Altura = 3.2f;
        public static readonly string[] Grelha =
        {
            "####################",
            "#AAA.#SSSSSSSS#KKKK#",
            "#...P#SSSSSSSS#...P#",
            "#C...#........#C...#",
            "#A..........T.....K#",
            "#A...#.T....T.#...K#",
            "######........######",
            "#W..C#.T....T.#P..C#",
            "#W.....T....T.....P#",
            "#W...#........#....#",
            "####.###.####.###.##",
            "#D...#P.......#...B#",
            "#J.............C...#",
            "#D..C#..P..C..#P...#",
            "####################",
        };
        public const int PortaoR = 12, PortaoC = 19;   // parede leste da oficina
        public static int Linhas { get { return Grelha.Length; } }
        public static int Colunas { get { return Grelha[0].Length; } }

        public struct Sala { public string nome; public int r0, c0, r1, c1, wr, wc; }
        public static readonly Sala[] Salas =
        {
            new Sala { nome = "ARCADA", r0 = 1, c0 = 1, r1 = 5, c1 = 4, wr = 3, wc = 3 },
            new Sala { nome = "PALCO", r0 = 1, c0 = 6, r1 = 2, c1 = 13, wr = 2, wc = 9 },
            new Sala { nome = "SALA DE JANTAR", r0 = 3, c0 = 5, r1 = 9, c1 = 14, wr = 6, wc = 9 },
            new Sala { nome = "COZINHA", r0 = 1, c0 = 15, r1 = 5, c1 = 18, wr = 3, wc = 16 },
            new Sala { nome = "CASAS DE BANHO", r0 = 7, c0 = 1, r1 = 9, c1 = 4, wr = 8, wc = 3 },
            new Sala { nome = "ARRECADAÇÃO", r0 = 7, c0 = 15, r1 = 9, c1 = 18, wr = 8, wc = 16 },
            new Sala { nome = "ESCRITÓRIO", r0 = 11, c0 = 1, r1 = 13, c1 = 4, wr = 12, wc = 3 },
            new Sala { nome = "BASTIDORES", r0 = 11, c0 = 5, r1 = 13, c1 = 13, wr = 12, wc = 9 },
            new Sala { nome = "OFICINA", r0 = 11, c0 = 14, r1 = 13, c1 = 18, wr = 12, wc = 17 },
        };

        public static char Em(int r, int c) { return r < 0 || c < 0 || r >= Linhas || c >= Colunas ? '#' : Grelha[r][c]; }
        public static bool Andavel(int r, int c) { char ch = Em(r, c); return ch == '.' || ch == 'S' || ch == 'P' || ch == 'J'; }
        public static Vector3 Centro(int r, int c) { return new Vector3(c * C + C * 0.5f, Em(r, c) == 'S' ? 0.4f : 0f, -(r * C + C * 0.5f)); }
        public static void Casa(Vector3 p, out int r, out int c) { r = Mathf.FloorToInt(-p.z / C); c = Mathf.FloorToInt(p.x / C); }

        public static string SalaDe(int r, int c)
        {
            foreach (var s in Salas) if (r >= s.r0 && r <= s.r1 && c >= s.c0 && c <= s.c1) return s.nome;
            return "CORREDOR";
        }

        // caminho mais curto (BFS) entre duas casas andáveis
        public static List<Vector2Int> Caminho(int r0, int c0, int r1, int c1)
        {
            var l = new List<Vector2Int>();
            Proxima(ref r1, ref c1);
            Proxima(ref r0, ref c0);
            int Cc = Colunas;
            var vindo = new int[Linhas * Cc];
            for (int i = 0; i < vindo.Length; i++) vindo[i] = -1;
            var fila = new Queue<int>();
            int ini = r0 * Cc + c0, fim = r1 * Cc + c1;
            vindo[ini] = ini;
            fila.Enqueue(ini);
            int[] dr = { 1, -1, 0, 0 }, dc = { 0, 0, 1, -1 };
            while (fila.Count > 0)
            {
                int k = fila.Dequeue();
                if (k == fim) break;
                int r = k / Cc, c = k % Cc;
                for (int d = 0; d < 4; d++)
                {
                    int nr = r + dr[d], nc = c + dc[d];
                    if (!Andavel(nr, nc)) continue;
                    int nk = nr * Cc + nc;
                    if (vindo[nk] >= 0) continue;
                    vindo[nk] = k;
                    fila.Enqueue(nk);
                }
            }
            if (vindo[fim] < 0) return l;
            for (int k = fim; k != ini; k = vindo[k]) l.Add(new Vector2Int(k / Cc, k % Cc));
            l.Reverse();
            return l;
        }

        // a casa andável mais perto (para quando o alvo está num armário ou numa mesa)
        public static void Proxima(ref int r, ref int c)
        {
            if (Andavel(r, c)) return;
            for (int raio = 1; raio < 6; raio++)
                for (int dr = -raio; dr <= raio; dr++)
                    for (int dc = -raio; dc <= raio; dc++)
                        if (Andavel(r + dr, c + dc)) { r += dr; c += dc; return; }
        }
    }

    public class ITMArmario
    {
        public Transform t;
        public Vector3 frente, dentro, saida;
        public int fr, fc;   // casa da frente
        public float rumo;
    }

    public class ITMPecaPesadelo
    {
        public Transform t;
        public string nome, rotulo;
        public bool pilha, apanhada;
        public Text marca;
    }

    // ---------------------------------------------------------------- o jogo
    public class ITMPesadeloJogo : MonoBehaviour
    {
        public const float SegPorHora = 50f;     // 6 horas = 5 minutos para fugir
        enum Estado { Carregar, Intro, Jogo, Pausa, Susto, Fim }
        Estado estado = Estado.Carregar;

        CharacterController cc;
        Transform jogador, cam;
        Camera camara;
        Light lanterna;
        AudioSource somJog, somAmbiente, somCoracao;
        float yaw, pitch, vy, bob, bateria = 100f, folego = 100f, medo, cansadoT, coracaoT, ruidoT, flashT, arfarT;
        bool lanternaLigada = true, cansado, correu;
        public bool Escondido { get; private set; }
        public bool ACorrer { get { return correu; } }
        public ITMArmario ArmarioAtual { get; private set; }
        float rumoArmario;
        string salaAtual = "";

        readonly List<ITMArmario> armarios = new List<ITMArmario>();
        readonly List<ITMPecaPesadelo> pecas = new List<ITMPecaPesadelo>();
        readonly List<ITMPesadeloInimigo> inimigos = new List<ITMPesadeloInimigo>();
        public List<ITMArmario> Armarios { get { return armarios; } }
        Vector3 bancada;
        Text marcaBancada;
        int pecasApanhadas, entregues;
        const int PecasPrecisas = 4, Bolsos = 2;
        readonly List<string> mochila = new List<string>();
        bool kartMontado, portaoAberto, fugiu;
        float montarT, tempo, portaoT = -1f;
        const float TempoPortao = 12f;
        Transform portao;
        readonly List<GameObject> kartVisual = new List<GameObject>();
        Light luzFlash;
        int hora;

        RectTransform palco, marcas, painelIntro, painelPausa, painelFim;
        Text tHora, tNoite, tTarefas, tPrompt, tMsg, tBateria, tSala, tMedo;
        Image barraBateria, barraFolego, barraMedo, fundoMedo, perigo, preto, clarao, barraMontar, fundoMontar;
        float msgT, salaT;

        static int Noite { get { return ITMPesadelo.Noite; } }
        public bool EmJogo { get { return estado == Estado.Jogo; } }
        public Vector3 PosJogador { get { return jogador != null ? jogador.position : Vector3.zero; } }
        public Vector3 OlhosJogador { get { return cam != null ? cam.position : PosJogador; } }
        public bool LanternaAcesa { get { return lanternaLigada && bateria > 0f && !Escondido; } }
        public bool Exausto { get { return cansado; } }
        public int Hora { get { return hora; } }
        public float Tempo { get { return tempo; } }

        // o Paulo está na luz da lanterna? (abranda e gasta mais bateria)
        public bool Iluminado(Vector3 pos)
        {
            if (!LanternaAcesa || cam == null) return false;
            var d = pos + Vector3.up * 1.4f - cam.position;
            if (d.magnitude > 13f || Vector3.Angle(cam.forward, d) > 22f) return false;
            RaycastHit h;
            if (Physics.Raycast(cam.position, d.normalized, out h, d.magnitude - 0.6f, ~0, QueryTriggerInteraction.Ignore))
                if (h.collider.GetComponent<CharacterController>() == null) return false;
            return true;
        }

        IEnumerator Start()
        {
            // espera que o menu (ou a noite anterior) acabe de fechar
            for (int i = 0; i < 120 && SceneManager.sceneCount > 1; i++) yield return null;
            Time.timeScale = 1f;
            Ambiente();
            CriarPizzaria();
            CriarJogador();
            CriarInimigos();
            CriarUI();
            estado = Estado.Intro;
            Cursor.lockState = CursorLockMode.None;
            Cursor.visible = true;
        }

        void Ambiente()
        {
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
            RenderSettings.ambientLight = Noite == 2 ? new Color(0.075f, 0.06f, 0.05f) : new Color(0.06f, 0.065f, 0.09f);
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogStartDistance = 6f;
            RenderSettings.fogEndDistance = 32f;
            RenderSettings.fogColor = new Color(0.02f, 0.02f, 0.03f);
        }

        // ------------------------------------------------------------ construção
        static readonly Dictionary<string, Material> mats = new Dictionary<string, Material>();

        static Material Mat(string nome, Color c, Color emissao, Texture2D tex = null, Vector2 tiling = default(Vector2))
        {
            Material m;
            if (mats.TryGetValue(nome, out m) && m != null) return m;
            var sh = Shader.Find("Universal Render Pipeline/Lit");
            if (sh == null) sh = Shader.Find("Standard");
            m = new Material(sh) { name = "Pesadelo_" + nome, color = c };
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", c);
            if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", 0.25f);
            if (tex != null) { m.mainTexture = tex; m.mainTextureScale = tiling; }
            if (emissao.maxColorComponent > 0.01f)
            {
                m.EnableKeyword("_EMISSION");
                m.SetColor("_EmissionColor", emissao);
            }
            mats[nome] = m;
            return m;
        }

        static Texture2D Xadrez()
        {
            var t = new Texture2D(2, 2, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Repeat };
            var a = new Color(0.85f, 0.85f, 0.82f); var b = new Color(0.08f, 0.08f, 0.1f);
            t.SetPixels(new[] { a, b, b, a });
            t.Apply();
            return t;
        }

        static Transform Bloco(Transform pai, PrimitiveType tipo, Vector3 pos, Vector3 esc, Material m, bool colisao = true, Vector3 rot = default(Vector3))
        {
            var g = GameObject.CreatePrimitive(tipo);
            if (!colisao) { var c = g.GetComponent<Collider>(); if (c != null) Destroy(c); }
            g.transform.SetParent(pai, false);
            g.transform.localPosition = pos;
            g.transform.localRotation = Quaternion.Euler(rot);
            g.transform.localScale = esc;
            g.GetComponent<Renderer>().sharedMaterial = m;
            return g.transform;
        }

        static Light Luz(Transform pai, Vector3 pos, Color cor, float alcance, float intensidade, LightType tipo = LightType.Point)
        {
            var l = new GameObject("Luz").AddComponent<Light>();
            l.transform.SetParent(pai, false);
            l.transform.localPosition = pos;
            l.type = tipo; l.color = cor; l.range = alcance; l.intensity = intensidade;
            l.shadows = LightShadows.None;
            return l;
        }

        void CriarPizzaria()
        {
            const float C = ITMPizzariaMapa.C, H = ITMPizzariaMapa.Altura;
            int L = ITMPizzariaMapa.Linhas, Cc = ITMPizzariaMapa.Colunas;
            var raiz = new GameObject("Pizzaria").transform;

            var chao = Mat("chao", Color.white, Color.black, Xadrez(), new Vector2(2f, 2f));
            var parede = Mat("parede", new Color(0.78f, 0.72f, 0.6f), Color.black);
            var faixa = Mat("faixa", new Color(0.55f, 0.08f, 0.1f), Color.black);
            var teto = Mat("teto", new Color(0.12f, 0.11f, 0.12f), Color.black);
            var madeira = Mat("palco", new Color(0.32f, 0.16f, 0.1f), Color.black);
            var cortina = Mat("cortina", new Color(0.45f, 0.05f, 0.12f), Color.black);
            var branco = Mat("mesa", new Color(0.85f, 0.85f, 0.9f), Color.black);
            var toalha = Mat("toalha", new Color(0.8f, 0.15f, 0.2f), Color.black);
            var pizza = Mat("pizza", new Color(0.95f, 0.65f, 0.2f), Color.black);
            var metal = Mat("metal", new Color(0.55f, 0.58f, 0.62f), Color.black);
            var escuro = Mat("escuro", new Color(0.1f, 0.1f, 0.12f), Color.black);
            var armario = Mat("armario", new Color(0.2f, 0.5f, 0.55f), Color.black);
            var verde = Mat("verdeLuz", new Color(0.3f, 1f, 0.45f), new Color(0.4f, 1.8f, 0.6f));
            var forno = Mat("forno", new Color(1f, 0.45f, 0.1f), new Color(2f, 0.7f, 0.15f));

            // chão e teto aos quadrados (um por casa): assim cada bocado recebe as luzes que tem perto
            // (o URP só ilumina cada objeto com algumas luzes; um chão inteiro ficava sem a lanterna)
            for (int r = 0; r < L; r++)
                for (int c = 0; c < Cc; c++)
                {
                    if (ITMPizzariaMapa.Em(r, c) == '#') continue;
                    var p0 = ITMPizzariaMapa.Centro(r, c); p0.y = 0f;
                    Bloco(raiz, PrimitiveType.Cube, p0 + Vector3.down * 0.1f, new Vector3(C, 0.2f, C), chao);
                    Bloco(raiz, PrimitiveType.Cube, p0 + Vector3.up * (H + 0.1f), new Vector3(C, 0.2f, C), teto);
                }

            var cores = new[] { new Color(1f, 0.2f, 0.6f), new Color(0.2f, 0.8f, 1f), new Color(1f, 0.85f, 0.2f), new Color(0.5f, 1f, 0.3f) };
            int nArcada = 0;
            for (int r = 0; r < L; r++)
                for (int c = 0; c < Cc; c++)
                {
                    char ch = ITMPizzariaMapa.Em(r, c);
                    var p = ITMPizzariaMapa.Centro(r, c); p.y = 0f;
                    switch (ch)
                    {
                        case '#':
                            if (r == ITMPizzariaMapa.PortaoR && c == ITMPizzariaMapa.PortaoC) break;   // vão do portão da garagem
                            Bloco(raiz, PrimitiveType.Cube, p + Vector3.up * H * 0.5f, new Vector3(C, H, C), parede);
                            Bloco(raiz, PrimitiveType.Cube, p + Vector3.up * 0.55f, new Vector3(C + 0.04f, 1.1f, C + 0.04f), faixa, false);
                            break;
                        case 'S':
                            Bloco(raiz, PrimitiveType.Cube, p + Vector3.up * 0.2f, new Vector3(C, 0.4f, C), madeira);
                            break;
                        case 'T':
                        {
                            var t = Grupo(raiz, "Mesa", p);
                            Bloco(t, PrimitiveType.Cylinder, new Vector3(0, 0.78f, 0), new Vector3(1.7f, 0.03f, 1.7f), toalha);
                            Bloco(t, PrimitiveType.Cylinder, new Vector3(0, 0.38f, 0), new Vector3(0.12f, 0.38f, 0.12f), metal);
                            Bloco(t, PrimitiveType.Cylinder, new Vector3(0.2f, 0.83f, 0.1f), new Vector3(0.6f, 0.015f, 0.6f), pizza, false);
                            for (int k = 0; k < 4; k++)
                            {
                                float a = k * Mathf.PI * 0.5f;
                                var cp = new Vector3(Mathf.Cos(a) * 1.05f, 0.25f, Mathf.Sin(a) * 1.05f);
                                Bloco(t, PrimitiveType.Cube, cp, new Vector3(0.45f, 0.5f, 0.45f), branco, false);
                                Bloco(t, PrimitiveType.Cylinder, new Vector3(cp.x * 0.6f, 0.92f, cp.z * 0.6f), new Vector3(0.12f, 0.1f, 0.12f), Mat("chapeu" + k, cores[k], cores[k] * 0.4f), false);
                            }
                            break;
                        }
                        case 'A':
                        {
                            var t = Grupo(raiz, "Arcada", p);
                            t.rotation = Quaternion.LookRotation(ParaAberto(r, c));
                            Bloco(t, PrimitiveType.Cube, new Vector3(0, 0.95f, 0), new Vector3(1.2f, 1.9f, 1.0f), escuro);
                            var cor = cores[nArcada % cores.Length];
                            Bloco(t, PrimitiveType.Cube, new Vector3(0, 1.3f, 0.51f), new Vector3(0.9f, 0.6f, 0.02f), Mat("ecra" + (nArcada % cores.Length), cor, cor * 1.6f), false);
                            Luz(t, new Vector3(0, 1.3f, 1.2f), cor, 4f, 1.1f);
                            nArcada++;
                            break;
                        }
                        case 'K':
                        {
                            var t = Grupo(raiz, "Cozinha", p);
                            t.rotation = Quaternion.LookRotation(ParaAberto(r, c));
                            Bloco(t, PrimitiveType.Cube, new Vector3(0, 0.5f, -0.3f), new Vector3(C - 0.1f, 1f, C - 0.6f), metal);
                            if ((r + c) % 3 == 0)
                            {
                                Bloco(t, PrimitiveType.Cube, new Vector3(0, 0.5f, (C - 0.6f) * 0.5f - 0.29f), new Vector3(0.9f, 0.5f, 0.02f), forno, false);
                                Luz(t, new Vector3(0, 0.6f, 1.0f), new Color(1f, 0.5f, 0.15f), 4f, 1f);
                            }
                            break;
                        }
                        case 'W':
                        {
                            var t = Grupo(raiz, "Cabine", p);
                            Bloco(t, PrimitiveType.Cube, new Vector3(0, 1f, C * 0.5f - 0.05f), new Vector3(C, 2f, 0.08f), armario);
                            Bloco(t, PrimitiveType.Cylinder, new Vector3(-0.6f, 0.25f, 0), new Vector3(0.45f, 0.25f, 0.55f), branco);
                            break;
                        }
                        case 'D':
                        {
                            var t = Grupo(raiz, "Secretaria", p);
                            t.rotation = Quaternion.LookRotation(ParaAberto(r, c));
                            Bloco(t, PrimitiveType.Cube, new Vector3(0, 0.4f, 0), new Vector3(1.8f, 0.8f, 1f), madeira);
                            Bloco(t, PrimitiveType.Cube, new Vector3(0, 1.05f, 0), new Vector3(0.6f, 0.45f, 0.4f), escuro, false);
                            Bloco(t, PrimitiveType.Cube, new Vector3(0, 1.05f, 0.21f), new Vector3(0.5f, 0.35f, 0.01f), Mat("monitor", new Color(0.3f, 0.6f, 1f), new Color(0.5f, 1f, 1.6f)), false);
                            Luz(t, new Vector3(0, 1.3f, 0.8f), new Color(0.4f, 0.7f, 1f), 4f, 0.8f);
                            break;
                        }
                        case 'C': CriarArmario(raiz, r, c, armario, verde); break;
                        case 'B':
                        {
                            bancada = p;
                            var t = Grupo(raiz, "Bancada", p);
                            t.rotation = Quaternion.LookRotation(ParaAberto(r, c));
                            Bloco(t, PrimitiveType.Cube, new Vector3(0, 0.45f, -0.3f), new Vector3(2.2f, 0.9f, 1.1f), madeira);
                            Bloco(t, PrimitiveType.Cube, new Vector3(0, 0.95f, -0.3f), new Vector3(1.5f, 0.08f, 0.8f), metal, false);
                            Luz(t, new Vector3(0, 2.6f, 0.6f), new Color(1f, 0.65f, 0.3f), 6f, 1.6f);
                            break;
                        }
                    }
                }

            // palco: cortinas e luz vermelha
            var cPalco = (ITMPizzariaMapa.Centro(1, 6) + ITMPizzariaMapa.Centro(2, 13)) * 0.5f;
            Bloco(raiz, PrimitiveType.Cube, ITMPizzariaMapa.Centro(1, 6) + new Vector3(-0.9f, 1.4f, -1.2f), new Vector3(0.3f, 2.8f, 2.4f), cortina, false);
            Bloco(raiz, PrimitiveType.Cube, ITMPizzariaMapa.Centro(1, 13) + new Vector3(0.9f, 1.4f, -1.2f), new Vector3(0.3f, 2.8f, 2.4f), cortina, false);
            Luz(raiz, cPalco + new Vector3(0, 2.6f, -1.5f), new Color(1f, 0.25f, 0.3f), 9f, 1.4f);

            // candeeiros das salas (alguns a piscar)
            var lampada = Mat("lampada", new Color(1f, 0.95f, 0.8f), new Color(1.2f, 1.1f, 0.9f));
            foreach (var s in ITMPizzariaMapa.Salas)
            {
                var p = ITMPizzariaMapa.Centro(s.wr, s.wc);
                var l = Luz(raiz, new Vector3(p.x, H - 0.3f, p.z), Noite == 2 ? new Color(1f, 0.8f, 0.55f) : new Color(0.9f, 0.85f, 0.7f), 9f, 0.9f);
                if (Random.value < 0.45f) l.gameObject.AddComponent<ITMLuzPisca>();
                Bloco(raiz, PrimitiveType.Sphere, new Vector3(p.x, H - 0.15f, p.z), new Vector3(0.4f, 0.2f, 0.4f), lampada, false);
            }

            CriarPecas(raiz);
            CriarGaragem(raiz, metal, escuro);
        }

        // portão da garagem (na parede da oficina) e o kart que vai aparecendo à medida que entregas peças
        void CriarGaragem(Transform raiz, Material metal, Material escuro)
        {
            const float C = ITMPizzariaMapa.C, H = ITMPizzariaMapa.Altura;
            int br, bc;
            ITMPizzariaMapa.Casa(bancada, out br, out bc);
            var pp = ITMPizzariaMapa.Centro(ITMPizzariaMapa.PortaoR, ITMPizzariaMapa.PortaoC); pp.y = 0f;
            portao = Bloco(raiz, PrimitiveType.Cube, pp + new Vector3(0f, H * 0.5f, 0f), new Vector3(0.3f, H, C + 0.2f), Mat("portao", new Color(0.45f, 0.42f, 0.38f), Color.black), true);
            // lá fora: um bocado de rua (chão, parede ao fundo invisível e um candeeiro azulado)
            var fora = pp + Vector3.right * C;
            Bloco(raiz, PrimitiveType.Cube, pp + new Vector3(C * 0.75f, -0.1f, 0f), new Vector3(C * 2.6f, 0.2f, C * 3f), Mat("rua", new Color(0.12f, 0.12f, 0.14f), Color.black));
            var muroFora = Bloco(raiz, PrimitiveType.Cube, fora + new Vector3(C * 1.5f, H * 0.5f, 0f), new Vector3(0.2f, H * 2f, C * 3f), escuro);
            muroFora.GetComponent<Renderer>().enabled = false;
            Luz(raiz, fora + new Vector3(C, H + 1f, 0f), new Color(0.5f, 0.6f, 1f), 9f, 1.2f);
            for (int k = 0; k < 6; k++)
                Bloco(portao, PrimitiveType.Cube, new Vector3(-0.6f, -0.42f + k * 0.17f, 0f), new Vector3(0.3f, 0.02f, 1f), escuro, false);
            var luz = Luz(raiz, pp + new Vector3(-1.4f, H - 0.4f, 0f), new Color(1f, 0.25f, 0.2f), 5f, 1.4f);
            luz.gameObject.AddComponent<ITMLuzPisca>();

            // o kart (peças por ordem: chassis -> RODA -> VOLANTE -> MOTOR -> ESCAPE)
            var kp = ITMPizzariaMapa.Centro(br + 1, bc - 1); kp.y = 0f;
            var k0 = Grupo(raiz, "KartPesadelo", kp);
            k0.rotation = Quaternion.LookRotation(Vector3.right);
            var roxo = Mat("kartRoxo", new Color(0.3f, 0.08f, 0.35f), Color.black);
            var verm = Mat("kartVerm", new Color(0.85f, 0.1f, 0.15f), new Color(0.6f, 0.05f, 0.05f));
            Bloco(k0, PrimitiveType.Cube, new Vector3(0, 0.3f, 0), new Vector3(1.2f, 0.25f, 2.1f), roxo, false);
            var rodas = Grupo(k0, "Rodas", kp);
            foreach (var q in new[] { new Vector3(-0.68f, 0.28f, 0.7f), new Vector3(0.68f, 0.28f, 0.7f), new Vector3(-0.68f, 0.28f, -0.7f), new Vector3(0.68f, 0.28f, -0.7f) })
                Bloco(rodas, PrimitiveType.Cylinder, q, new Vector3(0.55f, 0.12f, 0.55f), escuro, false, new Vector3(0, 0, 90));
            var vol = Grupo(k0, "Volante", kp);
            Bloco(vol, PrimitiveType.Cylinder, new Vector3(0, 0.85f, 0.25f), new Vector3(0.4f, 0.03f, 0.4f), escuro, false, new Vector3(60, 0, 0));
            Bloco(vol, PrimitiveType.Cube, new Vector3(0, 0.55f, -0.2f), new Vector3(0.6f, 0.5f, 0.15f), verm, false);
            var mot = Grupo(k0, "Motor", kp);
            Bloco(mot, PrimitiveType.Cube, new Vector3(0, 0.6f, -0.75f), new Vector3(0.7f, 0.45f, 0.5f), metal, false);
            var esc = Grupo(k0, "Escape", kp);
            Bloco(esc, PrimitiveType.Cylinder, new Vector3(0.25f, 0.6f, -1.15f), new Vector3(0.14f, 0.25f, 0.14f), verm, false, new Vector3(90, 0, 0));
            Bloco(esc, PrimitiveType.Cylinder, new Vector3(-0.25f, 0.6f, -1.15f), new Vector3(0.14f, 0.25f, 0.14f), verm, false, new Vector3(90, 0, 0));
            foreach (var g in new[] { rodas, vol, mot, esc }) { g.localPosition = Vector3.zero; g.localRotation = Quaternion.identity; g.gameObject.SetActive(false); kartVisual.Add(g.gameObject); }
        }

        static Transform Grupo(Transform raiz, string nome, Vector3 p)
        {
            var t = new GameObject(nome).transform;
            t.SetParent(raiz, false);
            t.position = p;
            return t;
        }

        // direção de uma casa para a casa andável vizinha (para virar os móveis para a sala)
        static Vector3 ParaAberto(int r, int c)
        {
            int[] dr = { 1, -1, 0, 0 }, dc = { 0, 0, 1, -1 };
            for (int d = 0; d < 4; d++)
                if (ITMPizzariaMapa.Andavel(r + dr[d], c + dc[d])) return new Vector3(dc[d], 0f, -dr[d]);
            return Vector3.forward;
        }

        void CriarArmario(Transform raiz, int r, int c, Material m, Material luzVerde)
        {
            const float C = ITMPizzariaMapa.C;
            var dir = ParaAberto(r, c);
            var centro = ITMPizzariaMapa.Centro(r, c); centro.y = 0f;
            var a = new GameObject("Armario").transform;
            a.SetParent(raiz, false);
            a.position = centro - dir * (C * 0.5f - 0.55f);   // encostado à parede do fundo da casa
            a.rotation = Quaternion.LookRotation(dir);
            Bloco(a, PrimitiveType.Cube, new Vector3(0, 1.15f, -0.45f), new Vector3(1.3f, 2.3f, 0.08f), m);
            Bloco(a, PrimitiveType.Cube, new Vector3(-0.62f, 1.15f, 0), new Vector3(0.06f, 2.3f, 0.95f), m);
            Bloco(a, PrimitiveType.Cube, new Vector3(0.62f, 1.15f, 0), new Vector3(0.06f, 2.3f, 0.95f), m);
            Bloco(a, PrimitiveType.Cube, new Vector3(0, 2.32f, 0), new Vector3(1.3f, 0.06f, 0.95f), m);
            // porta com grelhas (sem colisão, para se poder entrar)
            for (int k = 0; k < 6; k++) Bloco(a, PrimitiveType.Cube, new Vector3(0, 0.4f + k * 0.33f, 0.46f), new Vector3(1.18f, 0.2f, 0.03f), m, false);
            // luzinha verde por cima: os esconderijos veem-se ao longe
            Bloco(a, PrimitiveType.Sphere, new Vector3(0, 2.5f, 0.3f), Vector3.one * 0.16f, luzVerde, false);
            Luz(a, new Vector3(0, 2.4f, 0.7f), new Color(0.3f, 1f, 0.45f), 3.2f, 1.2f);
            int fr = r, fc = c;
            ITMPizzariaMapa.Proxima(ref fr, ref fc);
            armarios.Add(new ITMArmario { t = a, dentro = a.position, frente = a.position + dir * 1.0f, saida = a.position + dir * 1.25f, rumo = a.eulerAngles.y, fr = fr, fc = fc });
        }

        void CriarPecas(Transform raiz)
        {
            // sítios possíveis (P): as peças e as pilhas vão para os 6 mais longe da oficina, ao calhas
            var sitios = new List<Vector2Int>();
            for (int r = 0; r < ITMPizzariaMapa.Linhas; r++)
                for (int c = 0; c < ITMPizzariaMapa.Colunas; c++)
                    if (ITMPizzariaMapa.Em(r, c) == 'P') sitios.Add(new Vector2Int(r, c));
            int br, bc;
            ITMPizzariaMapa.Casa(bancada, out br, out bc);
            sitios.Sort((x, y) => (Mathf.Abs(y.x - br) + Mathf.Abs(y.y - bc)).CompareTo(Mathf.Abs(x.x - br) + Mathf.Abs(x.y - bc)));
            var longe = sitios.GetRange(0, Mathf.Min(sitios.Count, 6));
            for (int i = longe.Count - 1; i > 0; i--) { int j = Random.Range(0, i + 1); var tmp = longe[i]; longe[i] = longe[j]; longe[j] = tmp; }
            string[] nomes = { "RODA", "VOLANTE", "MOTOR", "ESCAPE" };
            var brilho = Mat("peca", new Color(1f, 0.82f, 0.25f), new Color(1.6f, 1.2f, 0.25f));
            var verde = Mat("pilha", new Color(0.3f, 1f, 0.4f), new Color(0.3f, 1.4f, 0.4f));
            int n = 0;
            foreach (var s in longe)
            {
                bool pilha = n >= nomes.Length;
                string nome = pilha ? "PILHA" : nomes[n];
                var p = new GameObject("Peca_" + nome).transform;
                p.SetParent(raiz, false);
                p.position = ITMPizzariaMapa.Centro(s.x, s.y) + new Vector3(Random.Range(-0.5f, 0.5f), 0f, Random.Range(-0.5f, 0.5f));
                var m = pilha ? verde : brilho;
                switch (nome)
                {
                    case "RODA": Bloco(p, PrimitiveType.Cylinder, new Vector3(0, 0.45f, 0), new Vector3(0.75f, 0.15f, 0.75f), m, false, new Vector3(0, 0, 90)); break;
                    case "VOLANTE": Bloco(p, PrimitiveType.Cylinder, new Vector3(0, 0.5f, 0), new Vector3(0.6f, 0.04f, 0.6f), m, false, new Vector3(70, 0, 0)); break;
                    case "MOTOR": Bloco(p, PrimitiveType.Cube, new Vector3(0, 0.4f, 0), new Vector3(0.6f, 0.5f, 0.5f), m, false); break;
                    case "ESCAPE": Bloco(p, PrimitiveType.Cylinder, new Vector3(0, 0.45f, 0), new Vector3(0.2f, 0.4f, 0.2f), m, false, new Vector3(90, 0, 0)); break;
                    default: Bloco(p, PrimitiveType.Cylinder, new Vector3(0, 0.35f, 0), new Vector3(0.2f, 0.22f, 0.2f), m, false); break;
                }
                Luz(p, new Vector3(0, 1f, 0), pilha ? new Color(0.4f, 1f, 0.5f) : new Color(1f, 0.8f, 0.3f), 4f, 1.4f);
                p.gameObject.AddComponent<ITMRodar>();
                pecas.Add(new ITMPecaPesadelo { t = p, nome = nome, pilha = pilha, rotulo = pilha ? "◆ PILHA" : "◆ " + nome });
                n++;
                if (n >= nomes.Length + 2) break;
            }
        }

        void CriarJogador()
        {
            int jr = 12, jc = 1;
            for (int r = 0; r < ITMPizzariaMapa.Linhas; r++)
                for (int c = 0; c < ITMPizzariaMapa.Colunas; c++)
                    if (ITMPizzariaMapa.Em(r, c) == 'J') { jr = r; jc = c; }
            jogador = new GameObject("Jogador").transform;
            jogador.position = ITMPizzariaMapa.Centro(jr, jc) + Vector3.up * 0.1f;
            yaw = 90f;   // a olhar para a porta do escritório
            jogador.rotation = Quaternion.Euler(0f, yaw, 0f);
            cc = jogador.gameObject.AddComponent<CharacterController>();
            cc.height = 1.8f; cc.radius = 0.32f; cc.center = new Vector3(0f, 0.9f, 0f);
            cc.stepOffset = 0.45f; cc.slopeLimit = 50f;

            var gc = new GameObject("Camara");
            cam = gc.transform;
            cam.SetParent(jogador, false);
            cam.localPosition = new Vector3(0f, 1.65f, 0f);
            camara = gc.AddComponent<Camera>();
            camara.clearFlags = CameraClearFlags.SolidColor;
            camara.backgroundColor = Color.black;
            camara.nearClipPlane = 0.05f;
            camara.farClipPlane = 80f;
            camara.fieldOfView = 72f;
            gc.AddComponent<AudioListener>();
            gc.tag = "MainCamera";

            lanterna = Luz(cam, new Vector3(0.2f, -0.15f, 0.1f), new Color(1f, 0.95f, 0.82f), 20f, 5f, LightType.Spot);
            lanterna.spotAngle = 58f;
            lanterna.shadows = LightShadows.Soft;
            Luz(cam, Vector3.zero, new Color(0.6f, 0.65f, 0.9f), 4.5f, 0.45f);

            somJog = gc.AddComponent<AudioSource>();
            somJog.playOnAwake = false; somJog.spatialBlend = 0f;
            somAmbiente = gc.AddComponent<AudioSource>();
            somAmbiente.clip = ITMPesadelo.Zumbido; somAmbiente.loop = true; somAmbiente.volume = 0.45f; somAmbiente.spatialBlend = 0f;
            somAmbiente.Play();
            somCoracao = gc.AddComponent<AudioSource>();
            somCoracao.playOnAwake = false; somCoracao.spatialBlend = 0f;
        }

        void CriarInimigos()
        {
            // começam no palco (como no FNAF) e saem à 1 da manhã
            if (Noite == 2)
            {
                inimigos.Add(ITMPesadeloInimigo.Criar(this, 4, 1, 9, true));
                inimigos.Add(ITMPesadeloInimigo.Criar(this, 3, 1, 11, false));
            }
            else inimigos.Add(ITMPesadeloInimigo.Criar(this, 3, 1, 10, false));
        }

        // ------------------------------------------------------------ interface
        void CriarUI()
        {
            Canvas cv;
            palco = ITMUI.NovoCanvas("UI Pesadelo", 20, out cv);
            var raiz = cv.transform;

            perigo = ITMUI.Img(raiz, "Perigo", null, new Color(0.6f, 0f, 0f, 0f));
            ITMUI.Encher(perigo.rectTransform);
            perigo.rectTransform.SetAsFirstSibling();
            clarao = ITMUI.Img(raiz, "Clarao", null, new Color(1f, 1f, 1f, 0f));
            ITMUI.Encher(clarao.rectTransform);
            clarao.raycastTarget = false;


            marcas = ITMUI.Novo(raiz, "Marcas");
            ITMUI.Encher(marcas);

            var mira = ITMUI.Img(palco, "Mira", "Sprites/circulo", new Color(1, 1, 1, 0.5f));
            ITMUI.PosC(mira.rectTransform, 960, 540, 8, 8);

            tNoite = ITMUI.Txt(palco, "Noite", Noite == 2 ? "6.ª NOITE" : "NOITE NORMAL", 28, new Color(1f, 0.4f, 0.4f), TextAnchor.UpperRight);
            ITMUI.Pos(tNoite.rectTransform, 1400, 30, 1890, 70);
            ITMUI.Contorno(tNoite, Color.black, 2);
            tHora = ITMUI.Txt(palco, "Hora", "12 AM", 72, Color.white, TextAnchor.UpperRight);
            ITMUI.Pos(tHora.rectTransform, 1400, 64, 1890, 150);
            ITMUI.Contorno(tHora, Color.black, 3);

            tTarefas = ITMUI.Txt(palco, "Tarefas", "", 28, Color.white, TextAnchor.UpperLeft);
            ITMUI.Pos(tTarefas.rectTransform, 30, 26, 1000, 200);
            ITMUI.Contorno(tTarefas, Color.black, 2);

            tSala = ITMUI.Txt(palco, "Sala", "", 40, new Color(1f, 1f, 1f, 0f), TextAnchor.MiddleCenter);
            ITMUI.PosC(tSala.rectTransform, 960, 70, 700, 60);
            ITMUI.Contorno(tSala, Color.black, 3);

            Image fundoTmp;
            tBateria = ITMUI.Txt(palco, "Bateria", "LANTERNA (F)", 22, Color.white, TextAnchor.MiddleLeft);
            ITMUI.Pos(tBateria.rectTransform, 30, 980, 330, 1010);
            ITMUI.Contorno(tBateria, Color.black, 2);
            barraBateria = Barra(30, 1012, new Color(1f, 0.85f, 0.3f), out fundoTmp);
            var tF = ITMUI.Txt(palco, "Folego", "FÔLEGO (SHIFT)", 22, Color.white, TextAnchor.MiddleLeft);
            ITMUI.Pos(tF.rectTransform, 360, 980, 660, 1010);
            ITMUI.Contorno(tF, Color.black, 2);
            barraFolego = Barra(360, 1012, new Color(0.5f, 0.85f, 1f), out fundoTmp);
            tMedo = ITMUI.Txt(palco, "Medo", "MEDO", 26, new Color(1f, 0.5f, 0.5f), TextAnchor.MiddleCenter);
            ITMUI.PosC(tMedo.rectTransform, 960, 880, 500, 36);
            ITMUI.Contorno(tMedo, Color.black, 2);
            barraMedo = Barra(810, 905, new Color(1f, 0.3f, 0.35f), out fundoMedo);
            tMedo.gameObject.SetActive(false); fundoMedo.gameObject.SetActive(false);

            tPrompt = ITMUI.Txt(palco, "Prompt", "", 34, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(tPrompt.rectTransform, 960, 780, 1300, 60);
            ITMUI.Contorno(tPrompt, Color.black, 3);
            fundoMontar = ITMUI.Img(palco, "Montar", "Sprites/pilula", new Color(0, 0, 0, 0.6f));
            ITMUI.PosC(fundoMontar.rectTransform, 960, 830, 420, 26);
            barraMontar = ITMUI.Img(fundoMontar.transform, "Enche", null, ITMUI.Amarelo);
            var bm = barraMontar.rectTransform;
            bm.anchorMin = Vector2.zero; bm.anchorMax = new Vector2(0, 1); bm.offsetMin = new Vector2(4, 4); bm.offsetMax = new Vector2(-4, -4);
            fundoMontar.gameObject.SetActive(false);

            tMsg = ITMUI.Txt(palco, "Mensagem", "", 64, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(tMsg.rectTransform, 960, 330, 1600, 160);
            ITMUI.Contorno(tMsg, Color.black, 4);

            // marcadores das peças e da oficina (veem-se através das paredes, como nos jogos do Roblox)
            foreach (var p in pecas) p.marca = Marca(p.pilha ? new Color(0.5f, 1f, 0.6f) : ITMUI.Amarelo);
            marcaBancada = Marca(new Color(1f, 0.55f, 0.25f));

            preto = ITMUI.Img(raiz, "Preto", null, new Color(0, 0, 0, 1f));
            ITMUI.Encher(preto.rectTransform);
            preto.raycastTarget = false;

            AtualizarTarefas();
            MostrarIntro();
        }

        Text Marca(Color cor)
        {
            var t = ITMUI.Txt(marcas, "Marca", "", 22, cor, TextAnchor.MiddleCenter);
            var r = t.rectTransform;
            r.anchorMin = r.anchorMax = Vector2.zero;
            r.sizeDelta = new Vector2(260, 60);
            ITMUI.Contorno(t, Color.black, 2);
            t.gameObject.SetActive(false);
            return t;
        }

        Image Barra(float x, float y, Color cor, out Image fundo)
        {
            fundo = ITMUI.Img(palco, "Barra", "Sprites/pilula", new Color(0, 0, 0, 0.6f));
            ITMUI.Pos(fundo.rectTransform, x, y, x + 300, y + 22);
            fundo.pixelsPerUnitMultiplier = 6f;
            var e = ITMUI.Img(fundo.transform, "Enche", null, cor);
            var r = e.rectTransform;
            r.anchorMin = Vector2.zero; r.anchorMax = Vector2.one; r.offsetMin = new Vector2(3, 3); r.offsetMax = new Vector2(-3, -3);
            return e;
        }

        static void Encher(Image barra, float v)
        {
            if (barra == null) return;
            barra.rectTransform.anchorMax = new Vector2(Mathf.Clamp01(v), 1);
        }

        RectTransform Painel(string titulo, string texto, Color corTitulo)
        {
            var esc = ITMUI.Img(palco.parent, "Painel", null, new Color(0, 0, 0, 0.9f));
            ITMUI.Encher(esc.rectTransform);
            esc.raycastTarget = true;
            var t = ITMUI.Txt(esc.transform, "Titulo", titulo, 84, corTitulo, TextAnchor.MiddleCenter);
            ITMUI.Local(t.rectTransform, 0, 300, 1600, 120);
            ITMUI.Contorno(t, Color.black, 4);
            var c = ITMUI.Txt(esc.transform, "Texto", "", 34, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(c.rectTransform, 0, 20, 1400, 400);
            ITMUI.Caber(c, texto, 34, 16);
            c.lineSpacing = 1.15f;
            return esc.rectTransform;
        }

        void BotaoPainel(RectTransform p, string texto, float x, float y, Color cor, System.Action a)
        {
            var b = ITMUI.Botao(p, texto, "Sprites/hexagono", cor, texto, 38, ITMUI.AzulEscuro, a);
            ITMUI.Local((RectTransform)b.transform, x, y, 420, 90);
            b.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 90f;
        }

        void MostrarIntro()
        {
            string quem = Noite == 2 ? "O <color=#FFD23F>Paulo Golden</color> e o <color=#FF5A5A>Paulo Animatronic</color> já andam" : "O <color=#FF5A5A>Paulo Animatronic</color> já anda";
            painelIntro = Painel(Noite == 2 ? "6.ª NOITE" : "MODO PESADELO",
                "O teu kart desfez-se à porta da pizzaria abandonada e ficaste preso lá dentro.\n" + quem + " pelas salas à tua procura.\n\n" +
                "<color=#FFD23F>FOGE ANTES DAS 6 DA MANHÃ</color>: apanha as 4 peças, monta o kart na OFICINA e sai pelo portão.\n\n" +
                "<size=27>Só cabem <color=#FFD23F>2 peças</color> nos bolsos: leva-as à oficina e volta.\n" +
                "<color=#FFD23F>F</color> lanterna · <color=#FFD23F>clique direito / Q</color> = FLASH (atordoa o Paulo, gasta muita bateria)\n" +
                "<color=#7CFF8A>Armários</color>: E para te esconderes, mas só aguentas uns segundos. Se ele te viu entrar, SAI!\n" +
                "<color=#8FD3FF>SHIFT</color> corre, mas se gastares o fôlego todo ficas EXAUSTO (lento e a arfar alto).</size>\n\n" +
                "<size=30>carrega em <color=#FFD23F>ESPAÇO</color> para começar</size>", new Color(1f, 0.25f, 0.3f));
        }

        // ------------------------------------------------------------ ciclo
        void Update()
        {
            switch (estado)
            {
                case Estado.Intro:
                    if (Input.GetKeyDown(KeyCode.Space) || Input.GetKeyDown(KeyCode.Return) || Input.GetMouseButtonDown(0))
                    {
                        if (painelIntro != null) Destroy(painelIntro.gameObject);
                        estado = Estado.Jogo;
                        Cursor.lockState = CursorLockMode.Locked;
                        Cursor.visible = false;
                        StartCoroutine(Desvanecer());
                        Mensagem("12 AM", 2.5f);
                        somJog.PlayOneShot(ITMPesadelo.Musica, 0.7f);
                    }
                    break;
                case Estado.Jogo:
                    if (Input.GetKeyDown(KeyCode.Escape)) { Pausar(); break; }
                    Jogar();
                    break;
                case Estado.Pausa:
                    if (Input.GetKeyDown(KeyCode.Escape)) Continuar();
                    break;
            }
            if (msgT > 0f && tMsg != null)
            {
                msgT -= Time.unscaledDeltaTime;
                var c = tMsg.color; c.a = Mathf.Clamp01(msgT * 1.5f); tMsg.color = c;
            }
        }

        IEnumerator Desvanecer()
        {
            for (float t = 0; t < 1.2f; t += Time.deltaTime)
            {
                preto.color = new Color(0, 0, 0, 1f - t / 1.2f);
                yield return null;
            }
            preto.color = new Color(0, 0, 0, 0);
        }

        public void Mensagem(string t, float dur)
        {
            if (tMsg == null) return;
            tMsg.text = t;
            msgT = dur;
        }

        void Jogar()
        {
            float dt = Time.deltaTime;
            tempo += dt;
            int h = Mathf.Min(6, Mathf.FloorToInt(tempo / SegPorHora));
            if (h != hora)
            {
                hora = h;
                somJog.PlayOneShot(ITMPesadelo.Sino, 0.8f);
                if (hora >= 6) { Amanheceu(); return; }
                Mensagem(hora + " AM" + (hora == 5 ? "\n<size=36><color=#FF5A5A>última hora! foge!</color></size>" : "\n<size=30><color=#FF8080>ele está mais rápido...</color></size>"), 2.5f);
            }
            tHora.text = (hora == 0 ? 12 : hora) + " AM";

            Olhar(dt);
            if (Escondido) DentroDoArmario(dt); else Mover(dt);
            Lanterna(dt);
            Flash(dt);
            Interagir(dt);
            if (fugiu) return;
            ApanharPecas();
            Portao(dt);
            Perigo(dt);
            Marcas();
            NomeDaSala(dt);
        }

        void Olhar(float dt)
        {
            float mx = Input.GetAxis("Mouse X") * 2.2f, my = Input.GetAxis("Mouse Y") * 2.2f;
            if (Input.GetKey(KeyCode.LeftArrow)) mx -= 140f * dt;
            if (Input.GetKey(KeyCode.RightArrow)) mx += 140f * dt;
            if (Input.GetKey(KeyCode.UpArrow)) my += 90f * dt;
            if (Input.GetKey(KeyCode.DownArrow)) my -= 90f * dt;
            yaw += mx;
            pitch = Mathf.Clamp(pitch - my, -75f, 75f);
            if (Escondido) yaw = rumoArmario + Mathf.Clamp(Mathf.DeltaAngle(rumoArmario, yaw), -50f, 50f);
            jogador.rotation = Quaternion.Euler(0f, yaw, 0f);
            cam.localRotation = Quaternion.Euler(pitch, 0f, 0f);
        }

        void Mover(float dt)
        {
            var ent = new Vector3((Input.GetKey(KeyCode.D) ? 1 : 0) - (Input.GetKey(KeyCode.A) ? 1 : 0), 0f, (Input.GetKey(KeyCode.W) ? 1 : 0) - (Input.GetKey(KeyCode.S) ? 1 : 0));
            bool anda = ent.sqrMagnitude > 0.01f;
            bool shift = Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift);
            correu = anda && shift && !cansado && folego > 0f;
            if (correu)
            {
                folego -= 20f * dt; cansadoT = 0f;
                if (folego <= 0f)
                {
                    folego = 0f; cansado = true;
                    Mensagem("<size=40><color=#8FD3FF>EXAUSTO!</color> <size=30>(a arfar... ele ouve-te)</size></size>", 1.8f);
                }
            }
            else
            {
                cansadoT += dt;
                // recupera mais depressa parado do que a andar: gerir o fôlego compensa
                if (cansadoT > 0.4f) folego = Mathf.Min(100f, folego + (anda ? 12f : 28f) * dt);
                if (cansado && folego > 45f) cansado = false;
            }
            if (cansado)
            {
                // a arfar: faz barulho que os Paulos ouvem
                arfarT -= dt;
                if (arfarT <= 0f)
                {
                    arfarT = 0.9f;
                    somJog.PlayOneShot(ITMPesadelo.Arfar, 0.6f);
                    foreach (var ini in inimigos) if (ini != null) ini.Ouvir(jogador.position, 12f);
                }
            }
            Encher(barraFolego, folego / 100f);
            barraFolego.color = cansado ? new Color(1f, 0.35f, 0.35f) : new Color(0.5f, 0.85f, 1f);
            medo = Mathf.Max(0f, medo - dt * 0.25f);

            float vel = correu ? 6.2f : cansado ? 2.1f : 3.4f;
            var mov = jogador.TransformDirection(ent.normalized) * vel;
            if (cc.isGrounded && vy < 0f) vy = -2f;
            vy -= 20f * dt;
            mov.y = vy;
            cc.Move(mov * dt);

            if (anda && cc.isGrounded)
            {
                float antes = bob;
                bob += dt * (correu ? 13f : 8.5f);
                if (Mathf.Floor(antes / Mathf.PI) != Mathf.Floor(bob / Mathf.PI)) somJog.PlayOneShot(ITMPesadelo.Passo, correu ? 0.55f : 0.3f);
            }
            cam.localPosition = new Vector3(0f, 1.65f + Mathf.Sin(bob * 2f) * (anda ? 0.035f : 0f), 0f);
            if (jogador.position.y < -5f) Teleportar(ITMPizzariaMapa.Centro(12, 1) + Vector3.up * 0.2f);
        }

        void Teleportar(Vector3 p)
        {
            cc.enabled = false;
            jogador.position = p;
            cc.enabled = true;
            vy = 0f;
        }

        void Lanterna(float dt)
        {
            if (Input.GetKeyDown(KeyCode.F) && !Escondido)
            {
                lanternaLigada = !lanternaLigada;
                somJog.PlayOneShot(ITMPesadelo.Clique, 0.7f);
            }
            bool acesa = LanternaAcesa;
            bool noPaulo = false;
            foreach (var ini in inimigos) if (ini != null && ini.ForaDoPalco && Iluminado(ini.transform.position)) noPaulo = true;
            // ~4 minutos acesa; apontada ao Paulo gasta muito mais
            if (acesa) bateria = Mathf.Max(0f, bateria - dt * (noPaulo ? 0.9f : 0.32f));
            float tremer = bateria < 15f && Random.value < 0.08f ? 0.2f : 1f;
            lanterna.enabled = acesa;
            lanterna.intensity = 5f * Mathf.Lerp(0.5f, 1f, bateria / 100f) * tremer;
            Encher(barraBateria, bateria / 100f);
            barraBateria.color = bateria < 20f ? new Color(1f, 0.35f, 0.35f) : new Color(1f, 0.85f, 0.3f);
            tBateria.text = "LANTERNA (F) · FLASH (Q)  " + Mathf.CeilToInt(bateria) + "%";
        }

        // FLASH: gasta 22% da bateria, atordoa os Paulos à frente (até 11 m). 3,5 s até poder repetir.
        void Flash(float dt)
        {
            flashT -= dt;
            if (clarao != null && clarao.color.a > 0f) clarao.color = new Color(1f, 1f, 1f, Mathf.Max(0f, clarao.color.a - dt * 2.2f));
            if (luzFlash != null) luzFlash.intensity = Mathf.Max(0f, luzFlash.intensity - dt * 60f);
            bool carregou = Input.GetMouseButtonDown(1) || Input.GetKeyDown(KeyCode.Q);
            if (!carregou || Escondido) return;
            if (flashT > 0f || bateria < 22f)
            {
                somJog.PlayOneShot(ITMPesadelo.Clique, 0.5f);
                Mensagem(bateria < 22f ? "<size=34>bateria fraca para o flash</size>" : "<size=34>o flash ainda está a carregar...</size>", 1f);
                return;
            }
            flashT = 3.5f;
            bateria -= 22f;
            somJog.PlayOneShot(ITMPesadelo.FlashSom, 0.9f);
            if (luzFlash == null)
            {
                luzFlash = Luz(cam, new Vector3(0f, 0f, 0.3f), Color.white, 16f, 0f, LightType.Spot);
                luzFlash.spotAngle = 70f;
            }
            luzFlash.intensity = 30f;
            if (clarao != null) clarao.color = new Color(1f, 1f, 1f, 0.6f);
            bool acertou = false;
            foreach (var ini in inimigos)
            {
                if (ini == null || !ini.ForaDoPalco) continue;
                var d = ini.transform.position + Vector3.up * 1.4f - cam.position;
                if (d.magnitude > 11f || Vector3.Angle(cam.forward, d) > 35f) continue;
                RaycastHit h;
                if (Physics.Raycast(cam.position, d.normalized, out h, d.magnitude - 0.6f, ~0, QueryTriggerInteraction.Ignore)
                    && h.collider.GetComponent<CharacterController>() == null) continue;
                ini.Atordoar(ini.Golden ? 1.6f : 2.2f);
                acertou = true;
            }
            if (acertou) Mensagem("<size=40><color=#FFFFFF>ATORDOADO! FOGE!</color></size>", 1.3f);
        }

        // ------------------------------------------------------------ armários e oficina
        void Interagir(float dt)
        {
            bool e = Input.GetKeyDown(KeyCode.E);
            if (Escondido)
            {
                tPrompt.text = "E — sair do armário";
                if (e) Sair(false);
                return;
            }
            string prompt = "";
            ITMArmario perto = null; float dmin = 1.8f;
            foreach (var a in armarios)
            {
                var d = a.frente - jogador.position; d.y = 0f;
                if (d.magnitude < dmin) { dmin = d.magnitude; perto = a; }
            }
            var db = bancada - jogador.position; db.y = 0f;
            bool naBancada = db.magnitude < 3.2f;
            bool montar = false;
            if (naBancada && mochila.Count > 0) Entregar();
            if (perto != null)
            {
                prompt = medo > 0.5f ? "ainda estás a tremer... (espera um bocado)" : "E — esconder-te no armário";
                if (e && medo <= 0.5f) { Esconder(perto); tPrompt.text = ""; return; }
            }
            else if (naBancada && portaoAberto)
            {
                prompt = "E — ENTRAR NO KART E FUGIR!";
                if (e) { Fugir(); tPrompt.text = ""; return; }
            }
            else if (naBancada && kartMontado) prompt = "o portão está a abrir... aguenta!";
            else if (naBancada && !kartMontado)
            {
                if (entregues < PecasPrecisas) prompt = "OFICINA: faltam " + (PecasPrecisas - entregues) + " peças para montar o kart";
                else
                {
                    prompt = "SEGURA E — montar o kart (faz barulho!)";
                    if (Input.GetKey(KeyCode.E))
                    {
                        montar = true;
                        montarT += dt;
                        ruidoT -= dt;
                        if (ruidoT <= 0f)
                        {
                            ruidoT = 0.6f;
                            somJog.PlayOneShot(ITMPesadelo.Ferramenta, 0.8f);
                            foreach (var ini in inimigos) if (ini != null) ini.Ouvir(bancada, 22f);
                        }
                    }
                }
            }
            if (!montar) montarT = Mathf.Max(0f, montarT - dt * 1.5f);
            fundoMontar.gameObject.SetActive(montarT > 0f && !kartMontado);
            Encher(barraMontar, montarT / 5f);
            if (montarT >= 5f && !kartMontado) Montar();
            tPrompt.text = prompt;
        }

        void Esconder(ITMArmario a)
        {
            Escondido = true;
            ArmarioAtual = a;
            rumoArmario = a.rumo;
            yaw = a.rumo;
            pitch = 0f;
            Teleportar(a.dentro);
            cc.enabled = false;
            tMedo.text = "MEDO";
            tMedo.gameObject.SetActive(true); fundoMedo.gameObject.SetActive(true);
            somJog.PlayOneShot(ITMPesadelo.Porta, 0.8f);
            foreach (var ini in inimigos)
                if (ini != null && ini.ViuAEsconder(a))
                {
                    // telegrafado: dá para sair a tempo (antes ele matava-te lá dentro sem aviso)
                    tMedo.text = "<color=#FF3030>ELE VIU-TE A ENTRAR! SAI JÁ!</color>";
                    Mensagem("<size=44><color=#FF3030>ELE VIU-TE A ENTRAR!</color></size>", 2f);
                }
        }

        public void AvisoArmario(bool vem)
        {
            if (Escondido && vem) tMedo.text = "<color=#FF3030>ELE VEM AÍ! SAI JÁ!</color>";
        }

        // o medo enche dentro do armário: quando chega ao fim, tens de sair
        void DentroDoArmario(float dt)
        {
            cam.localPosition = new Vector3(0f, 1.6f, 0f);
            folego = Mathf.Min(100f, folego + 20f * dt);
            Encher(barraFolego, folego / 100f);
            medo += dt / (Noite == 2 ? 6.5f : 8f);
            Encher(barraMedo, medo);
            if (medo >= 1f) { Sair(true); Mensagem("<size=44><color=#FF8080>Não aguentaste mais lá dentro!</color></size>", 2.5f); }
        }

        void Sair(bool forcado)
        {
            Escondido = false;
            tMedo.gameObject.SetActive(false); fundoMedo.gameObject.SetActive(false);
            if (forcado) medo = 1f;
            cc.enabled = true;
            Teleportar(ArmarioAtual != null ? ArmarioAtual.saida : jogador.position);
            ArmarioAtual = null;
            somJog.PlayOneShot(ITMPesadelo.Porta, 0.6f);
        }

        void Montar()
        {
            kartMontado = true;
            fundoMontar.gameObject.SetActive(false);
            portaoT = 0f;
            ITMSons.Fanfarra();
            Mensagem("<color=#FF2A4A>KART MONTADO!</color>\n<size=34>o portão da garagem está a abrir... ELES OUVIRAM. Aguenta " + Mathf.RoundToInt(TempoPortao) + " s!</size>", 4f);
            foreach (var ini in inimigos) if (ini != null) ini.Ouvir(bancada, 999f);
            AtualizarTarefas();
        }

        // entrega o que tens nos bolsos na oficina (o kart vai aparecendo)
        void Entregar()
        {
            foreach (var n in mochila)
            {
                entregues++;
                int i = System.Array.IndexOf(new[] { "RODA", "VOLANTE", "MOTOR", "ESCAPE" }, n);
                if (i >= 0 && i < kartVisual.Count) kartVisual[i].SetActive(true);
            }
            mochila.Clear();
            somJog.PlayOneShot(ITMPesadelo.Ferramenta, 0.7f);
            Mensagem("<size=44><color=#FFD23F>PEÇAS ENTREGUES (" + entregues + "/" + PecasPrecisas + ")</color>" + (entregues >= PecasPrecisas ? "\nsegura E na bancada para montar" : "") + "</size>", 2.5f);
            AtualizarTarefas();
        }

        // portão: abre devagar; os Paulos vêm à oficina enquanto isso
        void Portao(float dt)
        {
            if (portaoT < 0f || portaoAberto) return;
            portaoT += dt;
            float k = Mathf.Clamp01(portaoT / TempoPortao);
            if (portao != null)
            {
                var pp = portao.position;
                portao.position = new Vector3(pp.x, ITMPizzariaMapa.Altura * 0.5f + k * (ITMPizzariaMapa.Altura - 0.4f), pp.z);
            }
            ruidoT -= dt;
            if (ruidoT <= 0f) { ruidoT = 1.5f; somJog.PlayOneShot(ITMPesadelo.Porta, 0.5f); foreach (var ini in inimigos) if (ini != null) ini.Ouvir(bancada, 999f); }
            tPrompt.text = "";
            if (k >= 1f)
            {
                portaoAberto = true;
                Mensagem("<size=50><color=#7CFF8A>O PORTÃO ABRIU!</color>\nvai ao kart e FOGE!</size>", 3f);
                ITMSons.Fanfarra();
                AtualizarTarefas();
            }
        }

        void Fugir()
        {
            fugiu = true;
            foreach (var ini in inimigos) if (ini != null) ini.gameObject.SetActive(false);
            StartCoroutine(Fuga());
        }

        IEnumerator Fuga()
        {
            estado = Estado.Fim;
            tPrompt.text = "";
            somJog.PlayOneShot(ITMPesadelo.Motor, 1f);
            for (float t = 0; t < 1.6f; t += Time.deltaTime)
            {
                preto.color = new Color(0, 0, 0, t / 1.6f);
                if (cam != null) cam.localPosition += new Vector3(Random.Range(-0.01f, 0.01f), Random.Range(-0.01f, 0.01f), 0f);
                yield return null;
            }
            preto.color = Color.black;
            ITMSons.Fanfarra();
            Fim(true);
        }

        void Amanheceu()
        {
            estado = Estado.Susto;
            foreach (var ini in inimigos) if (ini != null) ini.gameObject.SetActive(false);
            preto.color = Color.black;
            Fim(false, true);
        }

        void ApanharPecas()
        {
            foreach (var p in pecas)
            {
                if (p.apanhada || p.t == null) continue;
                var d = p.t.position - jogador.position; d.y = 0f;
                if (d.magnitude > 1.5f) continue;
                if (!p.pilha && mochila.Count >= Bolsos)
                {
                    if (msgT <= 0f) Mensagem("<size=36>bolsos cheios! leva as peças à OFICINA</size>", 1.5f);
                    continue;
                }
                p.apanhada = true;
                p.t.gameObject.SetActive(false);
                if (p.marca != null) p.marca.gameObject.SetActive(false);
                if (p.pilha)
                {
                    bateria = Mathf.Min(100f, bateria + 45f);
                    Mensagem("<size=44><color=#7CFF8A>PILHA: +45% de bateria</color></size>", 2f);
                }
                else
                {
                    pecasApanhadas++;
                    mochila.Add(p.nome);
                    Mensagem("<size=44><color=#FFD23F>" + p.nome + "</color> <size=32>(nos bolsos: " + mochila.Count + "/" + Bolsos + ")</size>" + (mochila.Count >= Bolsos || pecasApanhadas == PecasPrecisas ? "\n<size=34>leva-as à OFICINA!</size>" : "") + "</size>", 2.5f);
                }
                ITMSons.Compra();
                AtualizarTarefas();
            }
        }

        void AtualizarTarefas()
        {
            string s = "<color=#FFD23F>FOGE ANTES DAS 6 AM</color>\n<size=24>";
            if (portaoAberto) s += "<color=#7CFF8A>O PORTÃO ABRIU: vai ao kart e foge!</color>";
            else if (kartMontado) s += "<color=#FF9F1C>o portão está a abrir... aguenta!</color>";
            else if (entregues >= PecasPrecisas) s += "<color=#FF9F1C>monta o kart na OFICINA (segura E)</color>";
            else
            {
                s += "peças na oficina: " + entregues + "/" + PecasPrecisas + "  ";
                foreach (var p in pecas)
                    if (!p.pilha) s += (mochila.Contains(p.nome) ? "<color=#FFD23F>" : p.apanhada ? "<color=#7CFF8A>" : "<color=#999999>") + p.nome + "</color> ";
                s += "\nbolsos: " + (mochila.Count == 0 ? "vazios" : string.Join(", ", mochila.ToArray())) + " (" + mochila.Count + "/" + Bolsos + ")";
            }
            tTarefas.text = s + "</size>";
        }

        // marcadores no ecrã (com a distância)
        void Marcas()
        {
            bool esc = Escondido;
            foreach (var p in pecas)
                if (p.marca != null && !p.apanhada) Marcar(p.marca, p.rotulo, p.t.position + Vector3.up * 1.4f, esc);
            if (marcaBancada != null)
            {
                string rot = portaoAberto ? "▲ FUGIR!" : kartMontado ? "" : entregues >= PecasPrecisas ? "▲ MONTAR O KART" : mochila.Count > 0 ? "▲ OFICINA (entregar)" : "";
                if (rot.Length > 0) Marcar(marcaBancada, rot, bancada + Vector3.up * 1.6f, esc);
                else marcaBancada.gameObject.SetActive(false);
            }
        }

        void Marcar(Text t, string rotulo, Vector3 mundo, bool esconder)
        {
            var sp = camara.WorldToViewportPoint(mundo);
            bool ve = !esconder && sp.z > 0.3f && sp.x > 0.02f && sp.x < 0.98f && sp.y > 0.05f && sp.y < 0.95f;
            t.gameObject.SetActive(ve);
            if (!ve) return;
            var tam = marcas.rect.size;
            t.rectTransform.anchoredPosition = new Vector2(sp.x * tam.x, sp.y * tam.y);
            t.text = rotulo + "\n<size=18>" + Mathf.RoundToInt(Vector3.Distance(jogador.position, mundo)) + " m</size>";
        }

        // nome da sala quando se entra
        void NomeDaSala(float dt)
        {
            int r, c;
            ITMPizzariaMapa.Casa(jogador.position, out r, out c);
            string s = ITMPizzariaMapa.SalaDe(r, c);
            if (s != salaAtual) { salaAtual = s; tSala.text = s; salaT = 2.2f; }
            salaT -= dt;
            tSala.color = new Color(1f, 1f, 1f, Mathf.Clamp01(salaT));
        }

        void Perigo(float dt)
        {
            float d = float.MaxValue;
            foreach (var ini in inimigos) if (ini != null && ini.ForaDoPalco) d = Mathf.Min(d, Vector3.Distance(ini.transform.position, jogador.position));
            float k = Mathf.Clamp01((13f - d) / 10f);
            perigo.color = new Color(0.5f, 0f, 0f, k * 0.3f);
            if (k > 0.05f)
            {
                coracaoT -= dt;
                if (coracaoT <= 0f) { somCoracao.PlayOneShot(ITMPesadelo.Coracao, 0.4f + k * 0.6f); coracaoT = Mathf.Lerp(1.1f, 0.42f, k); }
            }
            somAmbiente.volume = Mathf.Lerp(0.4f, 0.7f, k);
        }

        // ------------------------------------------------------------ apanhado / vitória
        public void Apanhado(ITMPesadeloInimigo quem)
        {
            if (estado != Estado.Jogo) return;
            estado = Estado.Susto;
            if (Escondido) Escondido = false;
            StartCoroutine(Susto(quem));
        }

        IEnumerator Susto(ITMPesadeloInimigo quem)
        {
            tPrompt.text = "";
            fundoMontar.gameObject.SetActive(false);
            tMedo.gameObject.SetActive(false); fundoMedo.gameObject.SetActive(false);
            foreach (Transform m in marcas) m.gameObject.SetActive(false);
            lanterna.enabled = true;
            lanterna.intensity = 5f;
            somAmbiente.Stop();
            somJog.PlayOneShot(ITMPesadelo.Grito, 1f);
            quem.Susto(cam);
            float t = 0f;
            var rot0 = cam.localRotation;
            while (t < 1.5f)
            {
                t += Time.deltaTime;
                camara.fieldOfView = Mathf.Lerp(72f, 42f, Mathf.Clamp01(t * 4f));
                cam.localRotation = rot0 * Quaternion.Euler(Random.Range(-3f, 3f), Random.Range(-3f, 3f), Random.Range(-4f, 4f));
                perigo.color = new Color(0.8f, 0f, 0f, 0.6f * Mathf.Abs(Mathf.Sin(t * 20f)));
                yield return null;
            }
            preto.color = Color.black;
            Fim(false);
        }

        void Fim(bool venceu, bool amanheceu = false)
        {
            estado = Estado.Fim;
            Cursor.lockState = CursorLockMode.None;
            Cursor.visible = true;
            tPrompt.text = "";
            tMedo.gameObject.SetActive(false); fundoMedo.gameObject.SetActive(false);
            foreach (Transform m in marcas) m.gameObject.SetActive(false);
            int moedas = venceu ? (Noite == 2 ? 600 : 300) : 25 * hora + 30 * entregues;
            ITMLoja.Ganhar(moedas);
            string extra = "";
            if (venceu)
            {
                int id = Noite == 2 ? 4 : 3;
                bool novo = !ITMLoja.PilotoDesbloqueado(id);
                ITMProgresso.Marcar(Noite == 2 ? "pesadelo_2" : "pesadelo_1");
                PlayerPrefs.Save();
                ITMDesbloqueios.Verificar();
                if (novo) extra += "\n<color=#FFD23F>NOVO PILOTO: " + ITMElenco.Nomes[id].ToUpperInvariant() + "!</color>";
                if (Noite == 1) extra += "\n<size=28>A <color=#FF5A5A>6.ª NOITE</color> está aberta... o Paulo Golden espera-te.</size>";
                bool kartNovo = !ITMLoja.KartDesbloqueado(ITMPesadelo.ChaveKart);
                PlayerPrefs.SetInt("ITM_Comprado_K_" + ITMPesadelo.ChaveKart, 1);
                ITMProgresso.Marcar("pesadelo_kart");
                PlayerPrefs.Save();
                if (kartNovo) extra += "\n<color=#FF2A4A>NOVO KART: KART PESADELO!</color>";
            }
            else extra += "\n<size=28>peças entregues: " + entregues + "/" + PecasPrecisas + "</size>";
            ITMConquistas.Verificar();

            string mm = Mathf.FloorToInt(tempo / 60f) + ":" + Mathf.FloorToInt(tempo % 60f).ToString("00");
            painelFim = Painel(venceu ? "FUGISTE!" : amanheceu ? "6 AM..." : "APANHADO ÀS " + (hora == 0 ? 12 : hora) + " AM",
                (venceu ? "Saíste da pizzaria a acelerar às " + (hora == 0 ? 12 : hora) + " AM (" + mm + ")." :
                 amanheceu ? "Amanheceu e ainda estavas lá dentro. Os Paulos ficaram contigo..." :
                 "O " + (Noite == 2 ? "Paulo" : "Paulo Animatronic") + " encontrou-te...") +
                "\n\n<color=#FFD23F>+" + moedas + " moedas</color>" + extra, venceu ? ITMUI.Amarelo : new Color(1f, 0.25f, 0.3f));
            int noite = Noite;
            BotaoPainel(painelFim, "OUTRA VEZ", -240, -340, ITMUI.Laranja, () => ITMPesadelo.Comecar(noite));
            BotaoPainel(painelFim, "MENU", 240, -340, ITMUI.Azul, ITMPesadelo.Sair);
        }

        void Pausar()
        {
            estado = Estado.Pausa;
            Time.timeScale = 0f;
            AudioListener.pause = true;
            Cursor.lockState = CursorLockMode.None;
            Cursor.visible = true;
            painelPausa = Painel("PAUSA", "As horas não passam enquanto estás aqui.", Color.white);
            BotaoPainel(painelPausa, "CONTINUAR", -240, -340, ITMUI.Laranja, Continuar);
            BotaoPainel(painelPausa, "DESISTIR", 240, -340, ITMUI.Azul, ITMPesadelo.Sair);
        }

        void Continuar()
        {
            if (painelPausa != null) Destroy(painelPausa.gameObject);
            Time.timeScale = 1f;
            AudioListener.pause = false;
            estado = Estado.Jogo;
            Cursor.lockState = CursorLockMode.Locked;
            Cursor.visible = false;
        }

        void OnDestroy()
        {
            Time.timeScale = 1f;
            AudioListener.pause = false;
            Cursor.lockState = CursorLockMode.None;
            Cursor.visible = true;
        }
    }

    // candeeiro avariado (pisca de vez em quando)
    public class ITMLuzPisca : MonoBehaviour
    {
        Light l; float base_, t;
        void Start() { l = GetComponent<Light>(); base_ = l != null ? l.intensity : 1f; }
        void Update()
        {
            if (l == null) return;
            t -= Time.deltaTime;
            if (t <= 0f) { t = Random.Range(0.05f, Random.value < 0.15f ? 0.4f : 2.5f); l.intensity = Random.value < 0.3f ? base_ * 0.1f : base_; }
        }
    }

    // ---------------------------------------------------------------- os Paulos
    // Começam no palco e saem à 1 AM. Andam de sala em sala (caminho mais curto na grelha) com "oportunidades
    // de movimento" (como no FNAF), mais agressivos a cada hora. Se te veem, perseguem-te. Ouvem-te a correr e a
    // montar o kart. Se te viram entrar num armário, vão lá abrir; se não, às vezes vão verificar o armário mais perto
    // de onde te perderam de vista. A lanterna apontada a eles abranda-os.
    public class ITMPesadeloInimigo : MonoBehaviour
    {
        enum Estado { Palco, Parado, Patrulha, Investigar, Procurar, VerArmario, Perseguir, Susto }
        Estado estado = Estado.Palco;

        ITMPesadeloJogo jogo;
        CharacterController cc;
        ITMRig rig;
        AudioSource som;
        bool golden;
        float velPatrulha, velPerseguir, visao, intervalo, tOport, tPerdeu, tProcura, tAbrir, tCaminho, passoFase, vy, tPreso, saidaPalco;
        Vector3 ultimoVisto, posAntes;
        ITMArmario armarioAlvo;
        List<Vector2Int> caminho = new List<Vector2Int>();
        int iCaminho;
        Quaternion pE, pD, bE, bD;
        int[] agressividade;

        public bool ForaDoPalco { get { return estado != Estado.Palco; } }
        public bool Golden { get { return golden; } }
        float atordoado;

        // flash da lanterna: fica parado, a tremer, uns segundos
        public void Atordoar(float s)
        {
            if (estado == Estado.Palco || estado == Estado.Susto) return;
            atordoado = Mathf.Max(atordoado, s);
            som.PlayOneShot(ITMPesadelo.PassoMetal, 1f);
        }

        public static ITMPesadeloInimigo Criar(ITMPesadeloJogo jogo, int id, int r, int c, bool golden)
        {
            var g = new GameObject(golden ? "Paulo Golden" : "Paulo Animatronic");
            var e = g.AddComponent<ITMPesadeloInimigo>();
            e.jogo = jogo;
            e.golden = golden;
            g.transform.position = ITMPizzariaMapa.Centro(r, c) + Vector3.up * 0.05f;
            g.transform.rotation = Quaternion.LookRotation(Vector3.back);
            e.cc = g.AddComponent<CharacterController>();
            e.cc.height = 2.2f; e.cc.radius = 0.42f; e.cc.center = new Vector3(0f, 1.1f, 0f); e.cc.stepOffset = 0.5f;

            var p = ITMElenco.Criar(id);
            p.transform.SetParent(g.transform, false);
            var b = Limites(p);
            p.transform.localScale = Vector3.one * (2.2f / Mathf.Max(0.1f, b.size.y));
            b = Limites(p);
            p.transform.position += new Vector3(g.transform.position.x - b.center.x, g.transform.position.y - b.min.y, g.transform.position.z - b.center.z);
            e.rig = p.GetComponent<ITMRig>();
            if (e.rig != null)
            {
                if (e.rig.pernaE) e.pE = e.rig.pernaE.localRotation;
                if (e.rig.pernaD) e.pD = e.rig.pernaD.localRotation;
                if (e.rig.bracoE) e.bE = e.rig.bracoE.localRotation;
                if (e.rig.bracoD) e.bD = e.rig.bracoD.localRotation;
            }
            var olhos = new GameObject("Olhos").AddComponent<Light>();
            olhos.transform.SetParent(g.transform, false);
            olhos.transform.localPosition = new Vector3(0f, 1.95f, 0.5f);
            olhos.type = LightType.Point; olhos.range = 4.5f; olhos.intensity = 2.4f;
            olhos.color = golden ? new Color(1f, 0.8f, 0.2f) : new Color(1f, 0.1f, 0.1f);

            e.som = g.AddComponent<AudioSource>();
            e.som.spatialBlend = 1f; e.som.rolloffMode = AudioRolloffMode.Linear; e.som.minDistance = 2f; e.som.maxDistance = 26f;
            e.som.playOnAwake = false;

            bool sexta = ITMPesadelo.Noite == 2;
            e.velPatrulha = golden ? 2.6f : 2.1f;
            e.velPerseguir = golden ? 5.3f : 4.6f;    // o jogador a correr faz 6
            e.visao = golden ? 17f : 14f;
            e.intervalo = golden ? 3f : 4f;
            e.agressividade = sexta ? (golden ? new[] { 11, 13, 15, 17, 19, 20, 20 } : new[] { 9, 11, 13, 15, 17, 19, 20 })
                                    : new[] { 8, 10, 12, 14, 16, 18, 20 };
            // o Golden sai mais cedo; na 6.ª noite o Animatronic sai um bocado depois dele
            // sai do palco logo no início (antes só à 1 AM: era um "walking simulator" até lá)
            e.saidaPalco = golden ? 6f : (sexta ? 16f : 10f);
            return e;
        }

        static Bounds Limites(GameObject g)
        {
            var b = new Bounds(); bool tem = false;
            foreach (var r in g.GetComponentsInChildren<Renderer>()) { if (!tem) { b = r.bounds; tem = true; } else b.Encapsulate(r.bounds); }
            return b;
        }

        int Agress { get { return agressividade[Mathf.Clamp(jogo.Hora, 0, agressividade.Length - 1)]; } }

        // devolve true se te viu entrar (o jogo mostra o aviso)
        public bool ViuAEsconder(ITMArmario a)
        {
            if (estado == Estado.Perseguir && Dist(transform.position, a.dentro) < 12f) { VerArmario(a); return true; }
            return false;
        }

        void VerArmario(ITMArmario a)
        {
            armarioAlvo = a;
            IrPara(a.fr, a.fc);
            estado = Estado.VerArmario;
            tAbrir = 0f;
        }

        public void Ouvir(Vector3 p, float alcance)
        {
            if (estado == Estado.Palco || estado == Estado.Perseguir || estado == Estado.VerArmario) return;
            if (Dist(transform.position, p) > alcance) return;
            ultimoVisto = p;
            estado = Estado.Investigar;
            IrPara(ultimoVisto);
        }

        bool Ve()
        {
            if (jogo.Escondido) return false;
            Vector3 olho = transform.position + Vector3.up * 1.9f;
            var d = jogo.OlhosJogador - olho;
            float dist = d.magnitude;
            if (dist < 2.5f) return true;
            float alcance = visao + (jogo.LanternaAcesa ? 5f : 0f);
            if (dist > alcance) return false;
            var dh = d; dh.y = 0f;
            if (Vector3.Angle(transform.forward, dh) > 65f) return false;
            RaycastHit h;
            if (Physics.Raycast(olho, d / dist, out h, dist - 0.3f, ~0, QueryTriggerInteraction.Ignore))
                if (!h.transform.IsChildOf(transform) && h.collider.GetComponent<CharacterController>() == null) return false;
            return true;
        }

        void Update()
        {
            if (jogo == null || !jogo.EmJogo || estado == Estado.Susto) return;
            float dt = Time.deltaTime;

            if (estado == Estado.Palco)
            {
                Animar(0f, dt);
                if (jogo.Tempo >= saidaPalco) { estado = Estado.Parado; tOport = 0f; }
                return;
            }

            if (atordoado > 0f)
            {
                atordoado -= dt;
                transform.Rotate(0f, Mathf.Sin(Time.time * 40f) * 120f * dt, 0f);
                Animar(0f, dt);
                Gravidade(dt);
                return;
            }

            var pj = jogo.PosJogador;
            float dist = Dist(transform.position, pj);
            // velocidade sobe a cada hora (+6 % por hora)
            float lento = (jogo.Iluminado(transform.position) ? 0.75f : 1f) * (1f + 0.06f * jogo.Hora);

            // apanhou-te?
            if (dist < 1.35f && !jogo.Escondido && Mathf.Abs(transform.position.y - pj.y) < 2f) { jogo.Apanhado(this); return; }

            bool ve = estado != Estado.VerArmario && Ve();
            if (ve)
            {
                if (estado != Estado.Perseguir) jogo.Mensagem("<size=40><color=#FF5A5A>ELE VIU-TE! FOGE!</color></size>", 1.5f);
                estado = Estado.Perseguir;
                ultimoVisto = pj;
                tPerdeu = 0f;
            }
            else if (jogo.ACorrer && dist < 11f && estado != Estado.Perseguir && estado != Estado.VerArmario && estado != Estado.Investigar)
            {
                // ouviu-te a correr
                ultimoVisto = pj;
                estado = Estado.Investigar;
                IrPara(ultimoVisto);
            }

            switch (estado)
            {
                case Estado.Perseguir:
                    if (ve)
                    {
                        // perto e à vista: vai direto; senão, pelo caminho da grelha
                        if (dist < 4f) Andar(pj, velPerseguir * lento, dt);
                        else { tCaminho -= dt; if (tCaminho <= 0f) { tCaminho = 0.35f; IrPara(pj); } Seguir(velPerseguir * lento, dt); }
                    }
                    else
                    {
                        tPerdeu += dt;
                        Seguir(velPerseguir * lento, dt);
                        if (tPerdeu > 1.5f) { estado = Estado.Investigar; IrPara(ultimoVisto); }
                    }
                    break;
                case Estado.Investigar:
                    if (Seguir(velPatrulha * 1.4f * lento, dt)) { estado = Estado.Procurar; tProcura = 2.5f; }
                    break;
                case Estado.Procurar:
                    tProcura -= dt;
                    transform.Rotate(0f, 110f * dt, 0f);
                    Animar(0f, dt);
                    if (tProcura <= 0f)
                    {
                        // às vezes vai abrir o armário mais perto (se lá estiveres...)
                        ITMArmario perto = null; float dm = 7f;
                        foreach (var a in jogo.Armarios) { float d = Dist(a.dentro, transform.position); if (d < dm) { dm = d; perto = a; } }
                        if (perto != null && Random.value < 0.15f + 0.05f * jogo.Hora)
                        {
                            VerArmario(perto);
                            if (jogo.ArmarioAtual == perto) jogo.AvisoArmario(true);
                        }
                        else { estado = Estado.Parado; tOport = 0.5f; }
                    }
                    break;
                case Estado.VerArmario:
                    if (Seguir(velPerseguir * 0.85f * lento, dt) || Dist(transform.position, armarioAlvo.frente) < 1.3f)
                    {
                        var olha = armarioAlvo.dentro - transform.position; olha.y = 0f;
                        if (olha.sqrMagnitude > 0.01f) transform.rotation = Quaternion.LookRotation(olha);
                        Animar(0f, dt);
                        tAbrir += dt;
                        if (tAbrir > 0.9f)
                        {
                            som.PlayOneShot(ITMPesadelo.Porta, 1f);
                            if (jogo.Escondido && jogo.ArmarioAtual == armarioAlvo) { jogo.Apanhado(this); return; }
                            armarioAlvo = null;
                            estado = Estado.Parado; tOport = 1f;
                        }
                    }
                    break;
                case Estado.Patrulha:
                    Oportunidade(dt);
                    if (estado == Estado.Patrulha && Seguir(velPatrulha * lento, dt)) estado = Estado.Parado;
                    break;
                case Estado.Parado:
                    Oportunidade(dt);
                    Animar(0f, dt);
                    break;
            }
            Gravidade(dt);
        }

        void Oportunidade(float dt)
        {
            tOport -= dt;
            if (tOport > 0f) return;
            tOport = intervalo;
            if (Random.Range(0, 20) >= Agress) return;   // desta vez não se mexe
            float caca = 0.3f + 0.1f * jogo.Hora + (golden ? 0.1f : 0f);
            if (Random.value < caca) IrPara(jogo.PosJogador);
            else
            {
                var s = ITMPizzariaMapa.Salas[Random.Range(0, ITMPizzariaMapa.Salas.Length)];
                IrPara(s.wr, s.wc);
            }
            estado = Estado.Patrulha;
        }

        void IrPara(Vector3 p) { int r, c; ITMPizzariaMapa.Casa(p, out r, out c); IrPara(r, c); }

        void IrPara(int r, int c)
        {
            int r0, c0;
            ITMPizzariaMapa.Casa(transform.position, out r0, out c0);
            caminho = ITMPizzariaMapa.Caminho(r0, c0, r, c);
            iCaminho = 0;
        }

        // segue o caminho; devolve true quando chegou ao fim
        bool Seguir(float vel, float dt)
        {
            if (caminho == null || iCaminho >= caminho.Count) { Animar(0f, dt); return true; }
            var alvo = ITMPizzariaMapa.Centro(caminho[iCaminho].x, caminho[iCaminho].y);
            if (Andar(alvo, vel, dt) < 0.45f) iCaminho++;
            return iCaminho >= caminho.Count;
        }

        float Andar(Vector3 alvo, float vel, float dt)
        {
            var d = alvo - transform.position; d.y = 0f;
            float dist = d.magnitude;
            if (dist < 0.05f) { Animar(0f, dt); return dist; }
            var dir = d / dist;
            transform.rotation = Quaternion.RotateTowards(transform.rotation, Quaternion.LookRotation(dir), 360f * dt);
            cc.Move(dir * Mathf.Min(vel * dt, dist));
            // encravado numa esquina: recalcula o caminho
            float andou = Dist(transform.position, posAntes);
            posAntes = transform.position;
            if (andou < vel * dt * 0.2f) tPreso += dt; else tPreso = 0f;
            if (tPreso > 1f) { tPreso = 0f; if (caminho != null && caminho.Count > 0) IrPara(caminho[caminho.Count - 1].x, caminho[caminho.Count - 1].y); }
            Animar(vel, dt);
            return dist;
        }

        void Gravidade(float dt)
        {
            if (cc.isGrounded && vy < 0f) vy = -2f;
            vy -= 20f * dt;
            cc.Move(new Vector3(0f, vy * dt, 0f));
        }

        void Animar(float vel, float dt)
        {
            float antes = passoFase;
            passoFase += dt * vel * 2.4f;
            float a = vel > 0.1f ? Mathf.Sin(passoFase) * 32f : 0f;
            if (vel > 0.1f && Mathf.Floor(antes / Mathf.PI) != Mathf.Floor(passoFase / Mathf.PI)) som.PlayOneShot(ITMPesadelo.PassoMetal, vel > 3.5f ? 1f : 0.75f);
            if (rig == null || rig.plano) return;
            if (rig.pernaE) rig.pernaE.localRotation = pE * Quaternion.Euler(a, 0f, 0f);
            if (rig.pernaD) rig.pernaD.localRotation = pD * Quaternion.Euler(-a, 0f, 0f);
            float bracos = estado == Estado.Palco ? 0f : -70f;   // no palco fica parado, como um boneco
            if (rig.bracoE) rig.bracoE.localRotation = bE * Quaternion.Euler(bracos - a * 0.4f, 0f, 0f);
            if (rig.bracoD) rig.bracoD.localRotation = bD * Quaternion.Euler(bracos + a * 0.4f, 0f, 0f);
        }

        public void Susto(Transform cam)
        {
            estado = Estado.Susto;
            cc.enabled = false;
            var fw = cam.forward; fw.y = 0f;
            if (fw.sqrMagnitude < 0.01f) fw = cam.parent.forward;
            fw.Normalize();
            transform.position = cam.position + fw * 1.0f - Vector3.up * 1.85f;
            transform.rotation = Quaternion.LookRotation(-fw);
            if (rig != null)
            {
                if (rig.bracoE) rig.bracoE.localRotation = bE * Quaternion.Euler(-110f, 0f, -20f);
                if (rig.bracoD) rig.bracoD.localRotation = bD * Quaternion.Euler(-110f, 0f, 20f);
            }
        }

        static float Dist(Vector3 a, Vector3 b) { a.y = 0f; b.y = 0f; return Vector3.Distance(a, b); }
    }
}
