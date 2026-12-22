using System.Collections;
using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace ITMJogo
{
    // 21/12/2026 — O GALPÃO (protótipo). Substitui o Modo Pesadelo (que saiu; reaproveita a ideia de construir uma cena
    // inteira por código, os blocos, as luzes e os sons feitos por código).
    // É o armazém do jogador, visto na 3.ª pessoa com o piloto escolhido:
    //  · ao fundo, uma baia por kart (os que tens, no nível em que estão; os outros tapados com uma lona e um "?");
    //  · à direita, a bancada dos pilotos: os que tens em cima do pedestal, os outros em silhueta preta;
    //  · no resto, 18 sítios de decoração que se compram (sofá com TV, arcade, jukebox, bilhar, dino insuflável...).
    //    Um galpão novo está quase vazio (pó, caixas, uma lâmpada); um galpão completo tem tudo.
    // E = interagir (comprar, escolher piloto/kart) · L = LOJA · ESC = voltar ao menu.
    public static class ITMGalpao
    {
        public static bool Ativo;
        static int contador;

        public class Deco { public string id, nome, desc; public int preco; public Deco(string i, string n, int p, string d) { id = i; nome = n; preco = p; desc = d; } }
        public static readonly Deco[] Decos =
        {
            new Deco("luzes", "CANDEEIROS INDUSTRIAIS", 300, "luz a sério no galpão (adeus lâmpada a piscar)"),
            new Deco("plantas", "PLANTAS", 250, "verde nos cantos"),
            new Deco("cafe", "MÁQUINA DE CAFÉ", 350, "para as noites de afinação"),
            new Deco("tapete", "TAPETE AXADREZADO", 400, "a meta no meio da sala"),
            new Deco("posters", "PAREDE DE POSTERS", 450, "os pilotos e as pistas na parede"),
            new Deco("bandeiras", "BANDEIRAS DINO vs MAGMA", 500, "escolhe o teu lado"),
            new Deco("frigo", "FRIGORÍFICO DE BEBIDAS", 600, "com luz e tudo"),
            new Deco("bancada", "BANCADA DE FERRAMENTAS", 700, "chaves, painel e macaco hidráulico"),
            new Deco("pingue", "MESA DE PINGUE-PONGUE", 800, "intervalo entre corridas"),
            new Deco("neon", "NÉON ITM KART", 900, "o logo a brilhar por cima dos karts"),
            new Deco("trofeus", "ESTANTE DE TROFÉUS", 1000, "as taças que já ganhaste"),
            new Deco("jukebox", "JUKEBOX", 1100, "a banda sonora do ITM"),
            new Deco("sofa", "SOFÁ, TV E CONSOLA", 1200, "o canto do jogo"),
            new Deco("bilhar", "MESA DE BILHAR", 1400, "para os pilotos descansarem"),
            new Deco("arcade", "MÁQUINA DE ARCADE ITM", 1500, "o ITM Kart dentro do ITM Kart"),
            new Deco("podio", "PÓDIO DOS CAMPEÕES", 1800, "1.º, 2.º e 3.º com holofotes"),
            new Deco("pista", "MINI PISTA DE SLOT CARS", 2000, "uma pista de brinquedo a rodar"),
            new Deco("dino", "DINO INSUFLÁVEL GIGANTE", 2500, "a mascote do curso, com 6 m"),
            // 21/12 (2.ª leva)
            new Deco("pipocas", "MÁQUINA DE PIPOCAS", 300, "o cheiro do cinema"),
            new Deco("cacifos", "CACIFOS DOS PILOTOS", 550, "um cacifo para cada um"),
            new Deco("graffiti", "PAREDE DE GRAFFITI", 650, "ITM em letras gigantes"),
            new Deco("disco", "BOLA DE ESPELHOS", 750, "a pista de dança do galpão"),
            new Deco("dj", "MESA DE DJ", 1300, "os pilotos dançam à volta"),
            new Deco("kartparede", "KART ANTIGO NA PAREDE", 1600, "o primeiro ITM Kart pendurado"),
            new Deco("magma", "ESTÁTUA DO MAGMA", 2200, "o rival, em pedra de lava"),
            new Deco("espectro", "HOLOGRAMA DO ESPECTRO", 3000, "ele está sempre a ver..."),
        };

        // 21/12: personalização (tecla C no galpão)
        public static readonly string[][] Paredes = { new[] { "6f84a6", "61759a" }, new[] { "5a2a30", "4a2228" }, new[] { "2a4a3a", "223e30" }, new[] { "e8e4da", "d8d2c6" }, new[] { "1a1a22", "121218" } };
        public static readonly string[] NomesParedes = { "AÇO AZUL", "TIJOLO", "VERDE MILITAR", "BRANCO", "PRETO" };
        public static readonly string[] Chaos = { "8a8a86", "5a3a22", "2a2e36", "d8d8d8" };
        public static readonly string[] NomesChaos = { "BETÃO", "MADEIRA", "ASFALTO", "AZULEJO" };
        public static readonly string[] Neons = { "2563eb", "ff8a2b", "b04aff", "40c070", "ff2a3a" };
        public static string[] CorParede { get { return Paredes[Mathf.Clamp(PlayerPrefs.GetInt("ITM_Galpao_Parede", 0), 0, Paredes.Length - 1)]; } }
        public static string CorChao { get { return Chaos[Mathf.Clamp(PlayerPrefs.GetInt("ITM_Galpao_Chao", 0), 0, Chaos.Length - 1)]; } }
        public static string CorNeon { get { return Neons[Mathf.Clamp(PlayerPrefs.GetInt("ITM_Galpao_Neon", 0), 0, Neons.Length - 1)]; } }
        public static string Nome { get { return PlayerPrefs.GetString("ITM_Galpao_Nome", ""); } }

        public static bool Tem(string id) { return ITMProgresso.Flag("adm_galpao") || PlayerPrefs.GetInt("ITM_Deco_" + id, 0) == 1; }
        public static bool Comprar(Deco d)
        {
            if (Tem(d.id)) return false;
            if (!ITMLoja.Gastar(d.preco)) return false;
            PlayerPrefs.SetInt("ITM_Deco_" + d.id, 1); PlayerPrefs.Save();
            return true;
        }

        // percentagem do galpão: decoração + pilotos base + karts
        public static float Completo()
        {
            int tem = 0, tot = 0;
            foreach (var d in Decos) { tot++; if (Tem(d.id)) tem++; }
            foreach (int id in ITMClasses.OrdemBases) { tot++; if (ITMLoja.PilotoDesbloqueado(id)) tem++; }
            for (int k = 0; k < ITMGaragemTeste.Total; k++) { tot++; if (ITMGaragemTeste.Aberto(k)) tem++; }
            return tot > 0 ? tem / (float)tot : 0f;
        }

        // 22/12: o JOGAR do menu traz para aqui; as portas do pátio levam às corridas e o VOLTAR dessas janelas traz de novo ao galpão
        public static bool Origem;
        public static void VoltarOuMenu() { if (Origem) Comecar(); else SceneManager.LoadScene(ITMMenuPrincipal.Cena); }

        public static void Comecar()
        {
            Ativo = true; Origem = true; ITMHistoria.Sair(); ITMTacasAB.EventoAtivo = -1; ITMEventoSemana.Ativo = false;
            Time.timeScale = 1f; AudioListener.pause = false;
            foreach (var m in Object.FindObjectsByType<ITMMusicaMenu>(FindObjectsSortMode.InstanceID)) Object.Destroy(m.gameObject);
            var antigas = new List<Scene>();
            for (int i = 0; i < SceneManager.sceneCount; i++) antigas.Add(SceneManager.GetSceneAt(i));
            var nova = SceneManager.CreateScene("ITM_Galpao_" + (++contador));
            SceneManager.SetActiveScene(nova);
            new GameObject("ITM_Galpao").AddComponent<ITMGalpaoJogo>();
            foreach (var s in antigas) if (s.isLoaded && s != nova) SceneManager.UnloadSceneAsync(s);
        }

        public static void Sair()
        {
            Ativo = false; Origem = false; Time.timeScale = 1f;
            Cursor.lockState = CursorLockMode.None; Cursor.visible = true;
            SceneManager.LoadScene(ITMMenuPrincipal.Cena);
        }

        public static void AoCarregar(Scene cena) { Ativo = false; }
    }

    public class ITMGalpaoJogo : MonoBehaviour
    {
        // galpão de 44 x 30 m: x -22..22, z -15..15; o portão é em z = +15
        const float L = 22f, P = 15f, ALT = 9f;
        Transform raiz, jogador, modelo, camT;
        Camera camara;
        CharacterController cc;
        ITMRig rig;
        static readonly Color CorCeu = new Color(0.53f, 0.74f, 0.93f); int saltos, idEu;
        float yawCam = 180f, pitchCam = 14f, vy, passo;
        RectTransform palco;
        Text txtMoedas, txtPct, txtAviso, txtPrompt;
        Image barraPct;
        float avisoT;
        bool lojaAberta;
        GameObject loja;
        AudioSource som;

        class Ponto { public Vector3 p; public string tipo; public int idx; public Transform t; public bool movel; }

        // 21/12: sítios onde os pilotos vão fazer coisas (preenchido depois da decoração): posição, para onde olham e o quê
        public class Destino { public Vector3 p, olhar; public int acao; public bool ocupado; }   // 0 olhar à volta, 1 sentar, 2 dançar, 3 jogar, 4 festejar
        public readonly List<Destino> destinos = new List<Destino>();
        void Destinos()
        {
            destinos.Clear();
            System.Action<string, Vector3, Vector3, int> D = (id, local, olharLocal, acao) =>
            {
                Transform g; if (!ITMGalpao.Tem(id) || !decoT.TryGetValue(id, out g) || g == null) return;
                destinos.Add(new Destino { p = g.TransformPoint(local), olhar = g.TransformDirection(olharLocal), acao = acao });
            };
            for (int i = -1; i <= 1; i++) D("sofa", new Vector3(i * 1.05f, 0, 0.05f), Vector3.back, 1);
            D("arcade", new Vector3(0, 0, 1.2f), Vector3.back, 3);
            D("jukebox", new Vector3(0.3f, 0, 1.5f), Vector3.back, 2);
            D("pingue", new Vector3(0, 0, 1.9f), Vector3.back, 3); D("pingue", new Vector3(0, 0, -1.9f), Vector3.forward, 3);
            D("bilhar", new Vector3(1.4f, 0, 0.5f), Vector3.left, 3); D("bilhar", new Vector3(-1.4f, 0, -0.5f), Vector3.right, 3);
            D("podio", new Vector3(0, 1.2f, 0), Vector3.back, 4);
            D("pista", new Vector3(0, 0, -1.8f), Vector3.forward, 3);
            D("frigo", new Vector3(0, 0, 1.3f), Vector3.back, 0); D("cafe", new Vector3(0, 0, 1.1f), Vector3.back, 0);
            D("trofeus", new Vector3(0, 0, -1.3f), Vector3.forward, 0); D("bancada", new Vector3(0, 0, -1.2f), Vector3.forward, 3);
            for (int i = 0; i < 4; i++) D("disco", new Vector3(-0.8f + (i % 2) * 1.6f, 0, -0.8f + (i / 2) * 1.6f), new Vector3(Mathf.Sin(i), 0, Mathf.Cos(i)), 2);
            D("dj", new Vector3(0, 0, 0.9f), Vector3.back, 2);
            D("espectro", new Vector3(0, 0, 2.6f), Vector3.back, 0); D("magma", new Vector3(0, 0, 2.6f), Vector3.back, 0);
            D("pipocas", new Vector3(0, 0, -1f), Vector3.forward, 0);
            destinos.Add(new Destino { p = new Vector3(-17f, 0, 9.9f), olhar = Vector3.forward, acao = 0 }); destinos.Add(new Destino { p = new Vector3(-15.2f, 0, 9.9f), olhar = Vector3.forward, acao = 0 });
            for (int i = 0; i < 6; i++) destinos.Add(new Destino { p = new Vector3(-14.5f + (i % 3) * 1.6f, 0, 27.5f + (i / 3) * 1.7f), olhar = Vector3.back, acao = 2 });   // a dançar em frente à banda
            for (int i = 0; i < 6; i++) destinos.Add(new Destino { p = new Vector3(Random.Range(-10f, 14f), 0, Random.Range(18f, 38f)), olhar = Random.onUnitSphere, acao = 0 });
            for (int i = 0; i < 8; i++) destinos.Add(new Destino { p = new Vector3(Random.Range(-14f, 10f), 0, Random.Range(-7f, 11f)), olhar = Random.onUnitSphere, acao = 0 });
        }
        readonly List<Ponto> pontos = new List<Ponto>();
        readonly Dictionary<string, Transform> decoT = new Dictionary<string, Transform>();

        // onde fica cada decoração (centro no chão, rumo). 22/12: a estante, a bancada, os cacifos, o graffiti, o pódio, as pipocas e o DJ
        // estavam virados para a parede (via-se só as costas e os pilotos iam para fora do galpão)
        static readonly Dictionary<string, Vector4> Sitio = new Dictionary<string, Vector4>
        {
            { "luzes", new Vector4(0f, 0f, 0f, 0f) }, { "neon", new Vector4(0f, 0f, -14.6f, 0f) },
            { "tapete", new Vector4(-3f, 0f, 1f, 0f) }, { "sofa", new Vector4(-3f, 0f, 4.5f, 0f) },
            { "arcade", new Vector4(-9f, 0f, -6.5f, 0f) }, { "jukebox", new Vector4(-6.5f, 0f, -6.5f, 0f) },
            { "pingue", new Vector4(5f, 0f, -3f, 90f) }, { "frigo", new Vector4(-21f, 0f, 8f, 90f) },
            { "cafe", new Vector4(-21f, 0f, 10.5f, 90f) }, { "bancada", new Vector4(-21f, 0f, -2f, -90f) },
            { "trofeus", new Vector4(-21.4f, 0f, 3.5f, -90f) }, { "posters", new Vector4(-21.8f, 0f, -7.5f, 90f) },
            { "bandeiras", new Vector4(9.5f, 0f, 12.5f, 180f) }, { "plantas", new Vector4(0f, 0f, 0f, 0f) },
            { "bilhar", new Vector4(5f, 0f, 5f, 0f) }, { "podio", new Vector4(-12f, 0f, 6.6f, 0f) },
            { "pista", new Vector4(-12.5f, 0f, 1.5f, 0f) }, { "dino", new Vector4(-17f, 0f, -9.5f, 45f) },
            { "pipocas", new Vector4(-6.5f, 0f, 9.5f, 0f) }, { "cacifos", new Vector4(8.2f, 0f, 14.5f, 0f) },
            { "graffiti", new Vector4(-8.9f, 0f, 14.75f, 0f) }, { "disco", new Vector4(9.5f, 0f, 5f, 0f) },
            { "dj", new Vector4(12.2f, 0f, 9f, 90f) }, { "kartparede", new Vector4(-21.7f, 0f, -11.5f, 90f) },
            { "magma", new Vector4(9.5f, 0f, -6.5f, 0f) }, { "espectro", new Vector4(0f, 0f, -6.5f, 0f) },
        };

        IEnumerator Start()
        {
            for (int i = 0; i < 120 && SceneManager.sceneCount > 1; i++) yield return null;
            Ambiente();
            raiz = new GameObject("Galpao").transform;
            Estrutura();
            Karts();
            Pilotos();
            foreach (var d in ITMGalpao.Decos) PorDeco(d);
            Loja(); Patio();
            Destinos();
            Jogador();
            UI();
            Cursor.lockState = CursorLockMode.Locked; Cursor.visible = false; idEu = Mathf.Clamp(PlayerPrefs.GetInt("ITM_Piloto", 0), 0, ITMElenco.Total - 1);
            Aviso(ITMGalpao.Completo() < 0.1f ? "O TEU GALPÃO ESTÁ VAZIO...\n<size=30>compra decoração, pilotos e karts para o encher</size>" : "BEM-VINDO AO TEU GALPÃO", 4f);
        }

        // ------------------------------------------------------------ materiais e peças
        static readonly Dictionary<string, Material> mats = new Dictionary<string, Material>();
        static Material Mat(string nome, Color c, float brilho = 0f, float suave = 0.25f, float metal = 0f)
        {
            Material m;
            if (mats.TryGetValue(nome, out m) && m != null) return m;
            var sh = Shader.Find("Universal Render Pipeline/Lit"); if (sh == null) sh = Shader.Find("Standard");
            m = new Material(sh) { name = "Galpao_" + nome, color = c };
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", c);
            if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", suave);
            if (m.HasProperty("_Metallic")) m.SetFloat("_Metallic", metal);
            if (brilho > 0f) { m.EnableKeyword("_EMISSION"); m.SetColor("_EmissionColor", c * brilho); }
            mats[nome] = m; return m;
        }
        // 21/12 (noite): personagem verdadeira do elenco como estátua / holograma / boneco (altura em m; mat = null mantém as cores)
        Transform Figura(Transform pai, int id, float altura, Vector3 pos, Material mat)
        {
            GameObject m = null;
            try { m = ITMElenco.Criar(id); } catch { m = null; }
            if (m == null) return null;
            foreach (var c in m.GetComponentsInChildren<Collider>()) Destroy(c);
            var b = new Bounds(m.transform.position, Vector3.zero); bool tem = false;
            foreach (var r in m.GetComponentsInChildren<Renderer>())
            {
                if (!tem) { b = r.bounds; tem = true; } else b.Encapsulate(r.bounds);
                if (mat != null) { var ms = r.sharedMaterials; for (int i = 0; i < ms.Length; i++) ms[i] = mat; r.sharedMaterials = ms; }
            }
            // 22/12: as auras e as brasas não contam para a altura. Todas as personagens são feitas com
            // os pés em y = 0, por isso o chão é a origem delas e não a peça mais baixa.
            b.min = new Vector3(b.min.x, m.transform.position.y, b.min.z);
            var raizF = new GameObject("Figura_" + id).transform; raizF.SetParent(pai, false); raizF.localPosition = pos;
            m.transform.SetParent(raizF, false);
            m.transform.localPosition = Vector3.zero;   // (a conta antiga media já dentro do pedestal e subia 0,8 m × 2,5 = 2 m)
            raizF.localScale = Vector3.one * (altura / Mathf.Max(0.3f, b.size.y));
            var rg = m.GetComponent<ITMRig>(); if (rg != null) rg.enabled = false;
            return raizF;
        }

        static Material Pedra(string hex, Color brasa)
        {
            Material m;
            if (mats.TryGetValue("pedra_" + hex, out m) && m != null) return m;
            const int n = 128; var tx = new Texture2D(n, n, TextureFormat.RGBA32, true) { wrapMode = TextureWrapMode.Repeat };
            var c = ITMUI.Hex(hex);
            for (int y = 0; y < n; y++) for (int x = 0; x < n; x++)
            {
                float v = Mathf.PerlinNoise(x * 0.09f, y * 0.09f) * 0.6f + Mathf.PerlinNoise(x * 0.31f + 7f, y * 0.31f) * 0.4f;
                float fenda = Mathf.Abs(Mathf.PerlinNoise(x * 0.05f + 3f, y * 0.05f) - 0.5f) < 0.025f ? 1f : 0f;   // fendas de lava
                var p = c * (0.7f + v * 0.6f); p.a = 1f;
                tx.SetPixel(x, y, Color.Lerp(p, brasa, fenda));
            }
            tx.Apply();
            m = Mat("pedra_" + hex, Color.white, 0f, 0.1f);
            m.mainTexture = tx; if (m.HasProperty("_BaseMap")) m.SetTexture("_BaseMap", tx);
            m.EnableKeyword("_EMISSION"); m.SetColor("_EmissionColor", brasa * 0.35f); if (m.HasProperty("_EmissionMap")) m.SetTexture("_EmissionMap", tx);
            mats["pedra_" + hex] = m; return m;
        }

        static Material Holograma()
        {
            Material m;
            if (mats.TryGetValue("holograma", out m) && m != null) return m;
            m = Mat("holograma", new Color(0.55f, 0.22f, 0.9f, 0.26f), 0.35f, 0.9f);
            if (m.HasProperty("_Surface"))
            {
                m.SetFloat("_Surface", 1f); m.SetFloat("_Blend", 0f);
                m.SetOverrideTag("RenderType", "Transparent"); m.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
                m.SetInt("_SrcBlend", (int)UnityEngine.Rendering.BlendMode.SrcAlpha); m.SetInt("_DstBlend", (int)UnityEngine.Rendering.BlendMode.One);
                m.SetInt("_ZWrite", 0); m.renderQueue = 3000;
            }
            var c = new Color(0.55f, 0.22f, 0.9f, 0.26f); m.color = c; if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", c);
            mats["holograma"] = m; return m;
        }
        static Material M(string hex, float brilho = 0f, float suave = 0.25f, float metal = 0f) { return Mat(hex + "_" + brilho + "_" + suave + "_" + metal, ITMUI.Hex(hex), brilho, suave, metal); }

        static Transform B(Transform pai, PrimitiveType t, Vector3 pos, Vector3 esc, Material m, bool col = false, float ry = 0f, float rx = 0f, float rz = 0f)
        {
            var g = GameObject.CreatePrimitive(t);
            if (!col) { var c = g.GetComponent<Collider>(); if (c != null) Destroy(c); }
            g.transform.SetParent(pai, false);
            g.transform.localPosition = pos; g.transform.localRotation = Quaternion.Euler(rx, ry, rz); g.transform.localScale = esc;
            g.GetComponent<Renderer>().sharedMaterial = m;
            return g.transform;
        }
        static Transform Cubo(Transform pai, Vector3 pos, Vector3 esc, Material m, bool col = false, float ry = 0f) { return B(pai, PrimitiveType.Cube, pos, esc, m, col, ry); }
        static Transform Grupo(Transform pai, string nome, Vector4 s)
        {
            var g = new GameObject(nome).transform; g.SetParent(pai, false);
            g.localPosition = new Vector3(s.x, s.y, s.z); g.localRotation = Quaternion.Euler(0f, s.w, 0f); return g;
        }
        static Light Luz(Transform pai, Vector3 pos, Color cor, float alcance, float intensidade, LightType tipo = LightType.Point)
        {
            var l = new GameObject("Luz").AddComponent<Light>();
            l.transform.SetParent(pai, false); l.transform.localPosition = pos;
            l.type = tipo; l.color = cor; l.range = alcance; l.intensity = intensidade; l.shadows = LightShadows.None;
            return l;
        }

        void Ambiente()
        {
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
            bool luzes = ITMGalpao.Tem("luzes");
            RenderSettings.ambientLight = luzes ? new Color(0.98f, 0.98f, 1.03f) : new Color(0.62f, 0.62f, 0.70f);
            RenderSettings.fog = true; RenderSettings.fogMode = FogMode.Linear; RenderSettings.fogColor = CorCeu; RenderSettings.fogStartDistance = 70f; RenderSettings.fogEndDistance = 190f;
            RenderSettings.skybox = null;
        }

        // ------------------------------------------------------------ o armazém
        void Estrutura()
        {
            var pc = ITMGalpao.CorParede; var cc = ITMGalpao.CorChao;
            var chao = M(cc, 0f, 0.35f); var parede = M(pc[0], 0f, 0.3f, 0.3f); var parede2 = M(pc[1], 0f, 0.3f, 0.3f);
            var aco = M("2a2e36", 0f, 0.5f, 0.7f); var amarelo = M("ffc23d");
            Cubo(raiz, new Vector3(0, -0.25f, 0), new Vector3(2 * L, 0.5f, 2 * P), chao, true).GetComponent<Renderer>().enabled = false;
            // 22/12: o chão eram 44 x 30 m numa peça só e o URP só dá 8 luzes por peça (por isso os 15 candeeiros quase não
            // se viam). Agora são placas de betão de 4 m, cada uma apanha as luzes que tem por cima.
            int nx = Mathf.CeilToInt(2 * L / 4f), nz = Mathf.CeilToInt(2 * P / 4f); float lx = 2 * L / nx, lz = 2 * P / nz;
            var claro = Mat("chaoA_" + cc, Color.Lerp(ITMUI.Hex(cc), Color.white, 0.14f), 0f, 0.45f); var escuro = Mat("chaoB_" + cc, Color.Lerp(ITMUI.Hex(cc), Color.white, 0.10f), 0f, 0.4f);
            Cubo(raiz, new Vector3(0, -0.06f, 0), new Vector3(2 * L, 0.1f, 2 * P), M("14161c"));   // juntas entre as placas
            for (int i = 0; i < nx; i++) for (int j = 0; j < nz; j++)
                Cubo(raiz, new Vector3(-L + lx * (i + 0.5f), -0.05f, -P + lz * (j + 0.5f)), new Vector3(lx - 0.05f, 0.1f, lz - 0.05f), (i * 7 + j * 3) % 5 < 2 ? escuro : claro);
            // paredes de chapa ondulada (faixas alternadas)
            for (int k = 0; k < 44; k++)
            {
                float x = -L + 0.5f + k;
                Cubo(raiz, new Vector3(x, ALT / 2, -P), new Vector3(1f, ALT, 0.3f), k % 2 == 0 ? parede : parede2, true);
                if (Mathf.Abs(x) > 4f) Cubo(raiz, new Vector3(x, ALT / 2, P), new Vector3(1f, ALT, 0.3f), k % 2 == 0 ? parede : parede2, true);
            }
            for (int k = 0; k < 30; k++)
            {
                float z = -P + 0.5f + k;
                Cubo(raiz, new Vector3(-L, ALT / 2, z), new Vector3(0.3f, ALT, 1f), k % 2 == 0 ? parede : parede2, true);
                Cubo(raiz, new Vector3(L, ALT / 2, z), new Vector3(0.3f, ALT, 1f), k % 2 == 0 ? parede : parede2, true);
            }
            // portão de enrolar, aberto para o pátio (22/12): o rolo em cima, 0,6 m de chapa à vista e as calhas dos lados
            B(raiz, PrimitiveType.Cylinder, new Vector3(0, 5.25f, P - 0.35f), new Vector3(0.75f, 4.1f, 0.75f), M("6a7080", 0f, 0.4f, 0.5f)).localRotation = Quaternion.Euler(0, 0, 90f);
            Cubo(raiz, new Vector3(0, 4.75f, P), new Vector3(8f, 0.7f, 0.12f), M("6a7080", 0f, 0.4f, 0.5f));
            for (int k = 0; k < 8; k++) Cubo(raiz, new Vector3(-3.5f + k, 4.5f, P - 0.08f), new Vector3(0.5f, 0.2f, 0.05f), k % 2 == 0 ? amarelo : M("1a1a1e"));
            for (int k = -1; k <= 1; k += 2) Cubo(raiz, new Vector3(k * 4f, 2.6f, P - 0.1f), new Vector3(0.18f, 5.2f, 0.3f), aco);
            Cubo(raiz, new Vector3(0, 7f, P), new Vector3(8f, 4f, 0.3f), parede, true);
            Cubo(raiz, new Vector3(0, ALT + 0.15f, 0), new Vector3(2 * L, 0.3f, 2 * P), M("2e3440"));
            for (int k = 0; k < 7; k++)
            {
                float x = -L + 3f + k * 6.3f;
                if (ITMGalpaoMoveis.Modelo(raiz, "asna", new Vector3(x, ALT - 1.15f, 0)) == null) Cubo(raiz, new Vector3(x, ALT - 0.4f, 0), new Vector3(0.35f, 0.5f, 2 * P), aco);
                Cubo(raiz, new Vector3(x, ALT - 0.05f, 0), new Vector3(2.4f, 0.1f, 2 * P - 6f), M("c8e0ff", 0.6f));   // claraboia
            }
            // linhas amarelas no chão (corredores)
            Cubo(raiz, new Vector3(0, 0.01f, -9.5f), new Vector3(2 * L - 2f, 0.02f, 0.15f), amarelo);
            Cubo(raiz, new Vector3(14.5f, 0.01f, 0), new Vector3(0.15f, 0.02f, 2 * P - 2f), amarelo);
            var sol = Luz(raiz, new Vector3(0, 30, 0), new Color(1f, 0.97f, 0.9f), 100f, 1.05f, LightType.Directional);
            sol.transform.rotation = Quaternion.Euler(70f, 30f, 0f); sol.shadows = LightShadows.Soft;
            if (!ITMGalpao.Tem("luzes"))
            {
                // galpão novo: uma lâmpada só, caixas e pó
                B(raiz, PrimitiveType.Cylinder, new Vector3(0, 6.5f, 0), new Vector3(0.02f, 2.5f, 0.02f), M("111111"));
                B(raiz, PrimitiveType.Sphere, new Vector3(0, 4f, 0), new Vector3(0.3f, 0.35f, 0.3f), M("fff0c0", 2f));
                Luz(raiz, new Vector3(0, 3.8f, 0), new Color(1f, 0.88f, 0.6f), 18f, 2.2f).gameObject.AddComponent<ITMGalpaoPisca>();
                var cart = M("a87a4a");
                var r = new System.Random(3);
                for (int k = 0; k < 14; k++)
                {
                    float x = (float)(r.NextDouble() * 30 - 15), z = (float)(r.NextDouble() * 18 - 8), s = 0.6f + (float)r.NextDouble() * 0.6f;
                    var cx = Cubo(raiz, new Vector3(x, s / 2, z), new Vector3(s, s, s), cart, true, (float)r.NextDouble() * 90f);
                    if (ITMGalpaoMoveis.Modelo(raiz, "caixote", new Vector3(x, 0, z), cx.localEulerAngles.y, s) != null) cx.GetComponent<Renderer>().enabled = false;
                }
            }
        }

        // ------------------------------------------------------------ karts (parede do fundo)
        void Karts()
        {
            int n = ITMGaragemTeste.Total; float passo = Mathf.Min(2.8f, (2 * L - 4f) / Mathf.Max(1, n));
            for (int k = 0; k < n; k++)
            {
                float x = -L + 2f + passo * (k + 0.5f);
                var baia = new GameObject("Baia_" + k).transform; baia.SetParent(raiz, false); baia.localPosition = new Vector3(x, 0, -12.6f);
                Cubo(baia, new Vector3(0, 0.02f, 0), new Vector3(passo - 0.2f, 0.04f, 3.6f), M("2a2e36", 0f, 0.6f));
                Cubo(baia, new Vector3(-passo / 2 + 0.1f, 0.03f, 0), new Vector3(0.08f, 0.05f, 3.6f), M("ffc23d"));
                bool tem = ITMGaragemTeste.Aberto(k);
                if (tem)
                {
                    int[] g; bool ouro; ITMGaragemTeste.ProgressoDe(k, out g, out ouro);
                    int nivel = ITMGaragemTeste.SoLenda(k) ? 5 : ITMGaragemTeste.NivelDeGomos(g[0] + g[1] + g[2] + g[3]);
                    var v = new GameObject("Kart").transform; v.SetParent(baia, false); v.localPosition = new Vector3(0, 0.14f, 0);
                    v.localScale = Vector3.one * 0.01f * ITMGaragemTeste.EscalaKart * Mathf.Min(1f, passo / 2.8f);
                    ITMGaragemTeste.Vitrine(v, k, nivel);
                    Luz(baia, new Vector3(0, 3.2f, 0.8f), new Color(1f, 0.95f, 0.85f), 4.5f, 1.4f, LightType.Spot).transform.localRotation = Quaternion.Euler(80f, 0, 0);
                }
                else
                {
                    var lona = M("5a6070", 0f, 0.15f);
                    if (ITMGalpaoMoveis.Modelo(baia, "lona", new Vector3(0, 0.04f, 0), 0f, ITMGaragemTeste.EscalaKart * Mathf.Min(1f, passo / 2.8f)) == null)
                        B(baia, PrimitiveType.Sphere, new Vector3(0, 0.45f, 0), new Vector3(1.5f, 0.9f, 2.3f), lona);
                    B(baia, PrimitiveType.Cube, new Vector3(0, 1.3f, 0), new Vector3(0.4f, 0.4f, 0.4f), M("ffc23d", 1.2f), false, 45f).gameObject.AddComponent<ITMGirar>().grausPorSegundo = 60f;
                }
                pontos.Add(new Ponto { p = baia.position + new Vector3(0, 0, 1.6f), tipo = "kart", idx = k, t = baia });
            }
        }

        // ------------------------------------------------------------ pilotos (bancada à direita)
        void Pilotos()
        {
            var ids = ITMClasses.OrdemBases;
            int idJogador = PlayerPrefs.GetInt("ITM_Piloto", 0), npcs = 0;
            int porFila = Mathf.CeilToInt(ids.Length / 2f);
            var degrau = M("3a4256", 0f, 0.4f); var preto = M("08080a", 0f, 0.6f);
            for (int f = 0; f < 2; f++)
                Cubo(raiz, new Vector3(19.5f - f * 1.6f + 0.8f, 0.35f + f * 0.7f - 0.35f, 0), new Vector3(1.6f, 0.7f + f * 0.7f, 2 * P - 2f), degrau, true);
            float passo = (2 * P - 4f) / porFila;
            for (int i = 0; i < ids.Length; i++)
            {
                int id = ids[i], fila = i / porFila, k = i % porFila;
                float x = fila == 0 ? 18f : 20.3f, y = fila == 0 ? 0.7f : 1.4f, z = -P + 2f + passo * (k + 0.5f);
                var ped = new GameObject("Piloto_" + id).transform; ped.SetParent(raiz, false); ped.localPosition = new Vector3(x, y, z);
                ped.localRotation = Quaternion.Euler(0, -90f, 0);
                bool tem = ITMLoja.PilotoDesbloqueado(id);
                B(ped, PrimitiveType.Cylinder, new Vector3(0, 0.08f, 0), new Vector3(0.9f, 0.08f, 0.9f), tem ? M("ffc23d", 0.3f, 0.6f, 0.6f) : M("2a2e36"));
                if (tem)
                {
                    // no pedestal fica a ESTÁTUA DOURADA do piloto; os primeiros 18 que tens passeiam pelo galpão e pelo pátio
                    if (!Estatua(ped, id, 1.35f)) B(ped, PrimitiveType.Cylinder, new Vector3(0, 0.6f, 0), new Vector3(0.5f, 0.5f, 0.5f), M("ffc23d", 0.2f, 0.9f));
                    if (id != idJogador && npcs < 18 && PorPiloto(id, new Vector3(Random.Range(-14f, 10f), 0, Random.Range(-7f, 11f)))) npcs++;
                }
                else
                {
                    GameObject p = null;
                    try { p = ITMElenco.Criar(id); } catch { }
                    if (p != null)
                    {
                        p.transform.SetParent(ped, false); Ajustar(p.transform, 1.35f); p.transform.localPosition += Vector3.up * 0.16f;
                        foreach (var r in p.GetComponentsInChildren<Renderer>()) { var ms = r.sharedMaterials; for (int q = 0; q < ms.Length; q++) ms[q] = preto; r.sharedMaterials = ms; }
                    }
                }
                pontos.Add(new Ponto { p = ped.position + new Vector3(-1.3f, 0, 0), tipo = "piloto", idx = id, t = ped });
            }
        }

        const float ALTURA = 1.5f;
        // um piloto a passear (com corpo: não se passa por dentro dele)
        bool PorPiloto(int id, Vector3 pos)
        {
            GameObject p = null; try { p = ITMElenco.Criar(id); } catch { }
            if (p == null) return false;
            var corpo = new GameObject("NPC_" + id).transform; corpo.SetParent(raiz, false); corpo.position = pos;
            p.transform.SetParent(corpo, false); Ajustar(p.transform, ALTURA);
            foreach (var c in p.GetComponentsInChildren<Collider>()) Destroy(c);
            var cap = corpo.gameObject.AddComponent<CapsuleCollider>(); cap.radius = 0.32f; cap.height = 1.5f; cap.center = new Vector3(0, 0.75f, 0);
            var rb = corpo.gameObject.AddComponent<Rigidbody>(); rb.isKinematic = true;
            var npc = corpo.gameObject.AddComponent<ITMGalpaoNPC>(); npc.rig = p.GetComponent<ITMRig>(); npc.modelo = p.transform; npc.jogo = this;
            pontos.Add(new Ponto { p = pos, tipo = "piloto", idx = id, t = corpo, movel = true });
            return true;
        }

        // 22/12 TROCAR DE CORPO, como nos jogos LEGO: tu passas a ser o piloto que está à tua frente, no sítio onde ele está, e o
        // teu piloto antigo fica no teu lugar e começa a passear. Nunca há dois iguais.
        void Trocar(Ponto q)
        {
            int novo = q.idx, velho = idEu; if (novo == velho || jogador == null) return;
            var corpoNovo = pontos.Find(x => x.tipo == "piloto" && x.movel && x.idx == novo && x.t != null);
            var aqui = jogador.position; Vector3 ali = aqui; Quaternion rumo = modelo != null ? modelo.rotation : Quaternion.identity, rumoNovo = rumo;
            if (corpoNovo != null) { ali = corpoNovo.t.position; rumoNovo = corpoNovo.t.rotation; corpoNovo.t.gameObject.SetActive(false); Destroy(corpoNovo.t.gameObject); pontos.Remove(corpoNovo); }
            Clarao(aqui); Clarao(ali);
            cc.enabled = false; jogador.position = ali + Vector3.up * 0.05f; cc.enabled = true; vy = 0f;
            Vestir(novo); if (modelo != null) modelo.rotation = rumoNovo;
            if (corpoNovo == null) aqui += jogador.right * 1.1f;   // era só uma estátua: o teu antigo aparece ao teu lado
            aqui.y = 0f; if (PorPiloto(velho, aqui)) pontos[pontos.Count - 1].t.rotation = rumo;
            PlayerPrefs.SetInt("ITM_Piloto", novo); PlayerPrefs.Save(); ITMSons.Passar();
            Aviso("<size=44>" + ITMElenco.Nomes[novo].ToUpperInvariant() + "</size>", 1.6f);
        }
        void Clarao(Vector3 p)
        {
            var l = Luz(raiz, p + Vector3.up, new Color(0.6f, 0.85f, 1f), 5f, 6f); Destroy(l.gameObject, 0.18f);
            var c = B(raiz, PrimitiveType.Cylinder, p + Vector3.up * 0.9f, new Vector3(0.9f, 0.9f, 0.9f), M("7fd8ff", 3f)); Destroy(c.gameObject, 0.1f);
        }

        // ------------------------------------------------------------ LOJA: balcão com o lojista atrás
        static readonly string[] FalasLoja = { "Bom dia! O pastel é por minha conta, o resto paga-se.", "Decoração, pilotos e karts. Fiado só amanhã.", "Esse casaco pede um kart novo...", "Leva a mesa de bilhar. Confia.", "Tudo original. Quase tudo." };
        string falaLoja = FalasLoja[0];
        void Loja()
        {
            var g = Grupo(raiz, "Loja", new Vector4(-16f, 0f, 12.3f, 180f));
            if (ITMGalpaoMoveis.Modelo(g, "balcao", Vector3.zero) == null) Cubo(g, new Vector3(0, 0.5f, 0), new Vector3(4.2f, 1f, 0.8f), M("7a4a28"));
            Colisor(g, new Vector3(0, 0.55f, 0), new Vector3(4.5f, 1.1f, 1f)); Colisor(g, new Vector3(0, 1.6f, -2f), new Vector3(4.6f, 3.2f, 0.6f));
            Placa(g, "LOJA", new Vector3(0, 3.45f, -1.87f), 0.5f, "ffd86a", 180f);
            Luz(g, new Vector3(0, 3.6f, 0.6f), new Color(1f, 0.88f, 0.6f), 7f, 2f);
            Figurante(g, 48, new Vector3(0, 0, -0.95f), 0f, 1.6f, 5);
            pontos.Add(new Ponto { p = g.TransformPoint(new Vector3(0, 0, 1.4f)), tipo = "loja", t = g });
        }

        // uma personagem que fica no seu posto (lojista, banda); modo 5 = ao balcão, 6 guitarra, 7 voz, 8 bateria
        void Figurante(Transform pai, int id, Vector3 pos, float yaw, float altura, int modo)
        {
            GameObject p = null; try { p = ITMElenco.Criar(id); } catch { }
            if (p == null) return;
            foreach (var c in p.GetComponentsInChildren<Collider>()) Destroy(c);
            var g = new GameObject("Figurante_" + id).transform; g.SetParent(pai, false); g.localPosition = pos;
            p.transform.SetParent(g, false); Ajustar(p.transform, altura); g.localRotation = Quaternion.Euler(0, yaw, 0);
            var f = g.gameObject.AddComponent<ITMGalpaoFigurante>(); f.rig = p.GetComponent<ITMRig>(); f.modo = modo; f.modelo = p.transform;
        }

        void Colisor(Transform pai, Vector3 centro, Vector3 tam)
        {
            var c = new GameObject("Colisor").AddComponent<BoxCollider>(); c.transform.SetParent(pai, false); c.transform.localPosition = centro; c.size = tam;
        }

        void Placa(Transform pai, string texto, Vector3 pos, float alt, string cor, float yaw)
        {
            // numa tela do mundo (e não TextMesh): assim o texto fica tapado pelas paredes, como tudo o resto
            var o = new GameObject("Placa", typeof(RectTransform)); o.transform.SetParent(pai, false);
            var c = o.AddComponent<Canvas>(); c.renderMode = RenderMode.WorldSpace; var r = (RectTransform)o.transform; r.sizeDelta = new Vector2(700f, 130f);
            r.localPosition = pos; r.localRotation = Quaternion.Euler(0, yaw, 0); r.localScale = Vector3.one * (alt / 72f);
            var t = ITMUI.Txt(o.transform, "T", texto, 90, ITMUI.Hex(cor), TextAnchor.MiddleCenter); t.font = ITMUI.FonteTitulo; t.raycastTarget = false; ITMUI.Encher(t.rectTransform);
            t.horizontalOverflow = HorizontalWrapMode.Overflow; t.verticalOverflow = VerticalWrapMode.Overflow;
        }

        // ------------------------------------------------------------ PÁTIO: as portas para as corridas, a banda e a rua à volta
        // pátio de 44 x 30 m à frente do galpão (z 15 a 45). Portas 0 a 5 = biomas da história, 10 = corrida livre, 11 = amigos (online)
        const float FUNDO = 45f;
        static string NomePorta(int b) { return b == 10 ? "CORRIDA LIVRE" : "JOGAR COM AMIGOS"; }
        static string FrasePorta(int b) { return b == 10 ? "qualquer mapa, modo e kart que já abriste" : "online, 2 a 5 jogadores"; }
        bool aSair;
        void EntrarPorta(int b)
        {
            if (aSair) return;
            if (b == 11) { if (Time.unscaledTime < proxOnline) return; proxOnline = Time.unscaledTime + 3f; Cursor.lockState = CursorLockMode.None; Cursor.visible = true; ITMSons.Passar(); ITMOnlineUI.AbrirMenu(); emOnline = true; return; }
            aSair = true; ITMSons.Passar();
            PlayerPrefs.SetInt(ITMMultijogador.ChaveJogadores, 1); PlayerPrefs.Save();
            ITMSelecaoPersonagem.AbrirHistoriaAoEntrar = b != 10;
            if (b != 10)
            {
                int pi = 0; for (int p = 0; p < ITMHistoria.NPistas; p++) if (ITMHistoria.PistaAberta(b, p)) { pi = p; if (!ITMHistoria.PistaFeita(b, p)) break; }
                ITMHistoria.FocoBioma = b; ITMHistoria.FocoPista = pi; ITMHistoriaUI.AbrirNaPista = true;
            }
            ITMGalpao.Ativo = false; SceneManager.LoadScene(ITMSelecaoPersonagem.Cena);
        }
        bool emOnline; float proxOnline;

        void Patio()
        {
            var g = new GameObject("Patio").transform; g.SetParent(raiz, false);
            var relva = M("5f9a44", 0f, 0.1f); var calc = M("a39b8c", 0f, 0.2f); var calc2 = M("948c7d", 0f, 0.2f); var asf = M("4a4e58", 0f, 0.25f);
            Cubo(g, new Vector3(0, -0.3f, 60f), new Vector3(260f, 0.5f, 260f), relva);
            Colisor(g, new Vector3(0, -0.25f, 30f), new Vector3(60f, 0.5f, 34f));
            for (int i = 0; i < 11; i++) for (int j = 0; j < 8; j++) Cubo(g, new Vector3(-20f + i * 4f, -0.04f, 17f + j * 4f), new Vector3(3.96f, 0.08f, 3.96f), (i * 5 + j * 3) % 4 == 0 ? calc2 : calc);
            Cubo(g, new Vector3(0, -0.03f, 52f), new Vector3(200f, 0.1f, 9f), asf); for (int i = 0; i < 24; i++) Cubo(g, new Vector3(-94f + i * 8f, 0.03f, 52f), new Vector3(3f, 0.02f, 0.2f), M("f2f2f2"));
            // portas: 4 ao fundo, 2 de cada lado
            Porta(g, 0, new Vector3(-13.5f, 0, 43f), 180f); Porta(g, 1, new Vector3(-4.5f, 0, 43f), 180f); Porta(g, 2, new Vector3(4.5f, 0, 43f), 180f); Porta(g, 3, new Vector3(13.5f, 0, 43f), 180f);
            Porta(g, 4, new Vector3(20.6f, 0, 34.5f), -90f); Porta(g, 5, new Vector3(20.6f, 0, 26f), -90f);
            Porta(g, 11, new Vector3(20.6f, 0, 18.5f), -90f); Porta(g, 10, new Vector3(-20.6f, 0, 37f), 90f);
            // vedação (com paredes invisíveis de 6 m)
            for (int i = 0; i < 11; i++) ITMGalpaoMoveis.Modelo(g, "vedacao", new Vector3(-20f + i * 4f, 0, FUNDO), 0f);
            for (int i = 0; i < 7; i++) for (int s = -1; s <= 1; s += 2) ITMGalpaoMoveis.Modelo(g, "vedacao", new Vector3(s * 22f, 0, 17f + i * 4f), 90f);
            Colisor(g, new Vector3(0, 3f, FUNDO + 0.4f), new Vector3(46f, 6f, 1f)); Colisor(g, new Vector3(-22.4f, 3f, 30f), new Vector3(1f, 6f, 32f)); Colisor(g, new Vector3(22.4f, 3f, 30f), new Vector3(1f, 6f, 32f));
            foreach (var q in new[] { new Vector3(-6.5f, 0, 16.6f), new Vector3(6.5f, 0, 16.6f), new Vector3(-9f, 0, 41f), new Vector3(0f, 0, 41.5f), new Vector3(9f, 0, 41f) }) { ITMGalpaoMoveis.Modelo(g, "poste", q); Colisor(g, q + Vector3.up * 1.5f, new Vector3(0.4f, 3f, 0.4f)); }
            foreach (var q in new[] { new Vector3(7f, 0, 33f), new Vector3(-7f, 0, 36f), new Vector3(12f, 0, 19f) }) { ITMGalpaoMoveis.Modelo(g, "planta", q, 0f, 1.4f); Colisor(g, q + Vector3.up * 0.6f, new Vector3(0.9f, 1.2f, 0.9f)); }
            // palco com a banda: quem passeia vai lá dançar
            var pal = Grupo(g, "Palco", new Vector4(-13.2f, 0f, 21f, 0f));
            if (ITMGalpaoMoveis.Modelo(pal, "palco", Vector3.zero) != null) { Colisor(pal, new Vector3(0, 0.3f, 0), new Vector3(8f, 0.6f, 4.6f)); Colisor(pal, new Vector3(0, 2.6f, -2.15f), new Vector3(8f, 4f, 0.2f)); }
            Figurante(pal, 51, new Vector3(1.6f, 0.61f, 0.95f), 0f, 1.65f, 7); Figurante(pal, 84, new Vector3(-1.9f, 0.61f, 0.8f), 12f, 1.6f, 6); Figurante(pal, 47, new Vector3(0f, 0.61f, -1.35f), 0f, 1.7f, 8);
            Luz(pal, new Vector3(-2f, 4.2f, 1f), new Color(1f, 0.4f, 0.5f), 8f, 2.2f).gameObject.AddComponent<ITMGalpaoCores>(); Luz(pal, new Vector3(2f, 4.2f, 1f), new Color(0.4f, 0.7f, 1f), 8f, 2.2f).gameObject.AddComponent<ITMGalpaoCores>();
            // 22/12 (noite): a banda tinha a SUA música em 3D (mudava de ouvido e de volume ao rodar a câmara) e a da jukebox tocava por cima.
            // Agora há uma música só, igual nos dois ouvidos, que começa em TocarFaixa() e a jukebox/DJ trocam.
            // um kart de exposição no meio do pátio (o que estás a usar) e a rua: casas do Porto e árvores
            var ex = Grupo(g, "Expo", new Vector4(2f, 0f, 27.5f, 30f)); B(ex, PrimitiveType.Cylinder, new Vector3(0, 0.12f, 0), new Vector3(4.6f, 0.12f, 4.6f), M("12224f", 0f, 0.6f)); B(ex, PrimitiveType.Cylinder, new Vector3(0, 0.22f, 0), new Vector3(4.2f, 0.04f, 4.2f), M("ffc23d", 0.4f));
            Colisor(ex, new Vector3(0, 0.6f, 0), new Vector3(3f, 1.2f, 3.4f));
            var roda = new GameObject("Roda").transform; roda.SetParent(ex, false); roda.localPosition = new Vector3(0, 0.26f, 0); roda.gameObject.AddComponent<ITMGirar>().grausPorSegundo = 18f;
            var v = new GameObject("Kart").transform; v.SetParent(roda, false); v.localScale = Vector3.one * 0.01f * ITMGaragemTeste.EscalaKart * 1.2f;
            int ka = ITMGaragemTeste.KartAtual(); int[] gm; bool ou; ITMGaragemTeste.ProgressoDe(ka, out gm, out ou); ITMGaragemTeste.Vitrine(v, ka, ITMGaragemTeste.SoLenda(ka) ? 5 : ITMGaragemTeste.NivelDeGomos(gm[0] + gm[1] + gm[2] + gm[3]));
            Bairro(g);
        }

        // 22/12 (noite): o que se vê à volta do pátio. Não dá para lá ir, mas tem de parecer um sítio a sério:
        // o galpão visto de fora, a rua com casas dos dois lados, lojas, gente, árvores, carros e o canto da oficina.
        void Bairro(Transform g)
        {
            Peca(g, "gx_fora", 0f, 0f, 0f, 0f); Peca(g, "gx_canto", -25.2f, 0f, 20f, 0f, 0.8f);
            var pass = M("b8b0a0", 0f, 0.2f); Cubo(g, new Vector3(0, -0.02f, 46.2f), new Vector3(200f, 0.12f, 2.6f), pass); Cubo(g, new Vector3(0, -0.02f, 57.8f), new Vector3(200f, 0.12f, 2.8f), pass);
            for (int k = -1; k <= 1; k += 2) { Cubo(g, new Vector3(k * 31f, -0.02f, 24f), new Vector3(6f, 0.1f, 52f), M("4a4e58", 0f, 0.25f)); Cubo(g, new Vector3(k * 26.6f, 0f, 24f), new Vector3(2.4f, 0.12f, 52f), pass); }
            // rua da frente: fila seguida de casas do Porto e duas lojas; filas laterais viradas para o pátio
            float x = -86f; int n = 0;
            while (x < 86f) { bool loja = n % 6 == 3; float w = loja ? 9.4f : Largura("kr_pt_casa" + (n * 7 + 2) % 10); Peca(g, loja ? "sp_loja" + (n / 6 % 2 == 0 ? 0 : 3) : "pt_casa" + (n * 7 + 2) % 10, x + w / 2f, 0f, 65.5f, 180f); x += w; n++; }
            for (int k = -1; k <= 1; k += 2) { float z = -2f; int m = 0; while (z < 46f) { string c = "pt_casa" + (m * 3 + (k > 0 ? 1 : 5)) % 10; float w = Largura("kr_" + c); Peca(g, c, k * 40f, 0f, z + w / 2f, k > 0 ? -90f : 90f); z += w; m++; } }
            // segunda linha, mais longe, para fechar o horizonte
            for (int i = 0; i < 13; i++) Peca(g, "g_vila" + (1 + i % 3), -84f + i * 14f, 0f, 84f + (i % 2) * 5f, 180f);
            // passeio: árvores, candeeiros, gente, paragem, banca, carros
            for (int i = 0; i < 9; i++) { Peca(g, i % 3 == 0 ? "av_velha_dourada" : "av_velha_verde", -72f + i * 18f, 0f, 58f, i * 40f, 0.32f); Peca(g, "jm_candeeiro", -63f + i * 18f, 0f, 57.2f, 0f); }
            for (int k = -1; k <= 1; k += 2) for (int i = 0; i < 3; i++) { Peca(g, "av_velha_verde", k * 26.5f, 0f, 18f + i * 11f, i * 70f, 0.34f); Peca(g, "gt_pe" + i % 3, k * 27f, 0.05f, 23f + i * 10f, i * 80f); }
            Peca(g, "cg_paragem", 12f, 0f, 58.4f, 180f); Peca(g, "ga_esplanada", -16f, 0.05f, 58f, 0f); Peca(g, "ga_esplanada", -19.5f, 0.05f, 58.4f, 40f);
            foreach (var q in new[] { new Vector3(-9f, 1, 0), new Vector3(3f, 0, 0), new Vector3(20f, 2, 0), new Vector3(-28f, 0, 0), new Vector3(33f, 1, 0) }) Peca(g, "gt_pe" + (int)q.y, q.x, 0.05f, 57.6f, q.x * 20f);
        }
        static float Largura(string n) { var d = ITMEstiloNovo.Malha(n); return d == null || d.malha == null ? 8f : d.malha.bounds.size.x; }
        static void Peca(Transform pai, string n, float x, float y, float z, float yaw, float e = 1f)
        {
            var c = ITMKitModelo.Criar("kr_" + n, pai); if (c == null) return;
            c.localPosition = new Vector3(x, y, z); c.localRotation = Quaternion.Euler(0f, yaw, 0f); c.localScale = Vector3.one * e;
        }

        void Porta(Transform pai, int b, Vector3 pos, float yaw)
        {
            var g = Grupo(pai, "Porta_" + b, new Vector4(pos.x, pos.y, pos.z, yaw)); bool hist = b < 6, ab = !hist || ITMHistoria.BiomaAberto(b);
            ITMGalpaoMoveis.Modelo(g, "porta", Vector3.zero);
            Colisor(g, new Vector3(-2.25f, 2.6f, 0), new Vector3(1f, 5.2f, 1.2f)); Colisor(g, new Vector3(2.25f, 2.6f, 0), new Vector3(1f, 5.2f, 1.2f)); Colisor(g, new Vector3(0, 2.6f, -0.35f), new Vector3(4f, 5.2f, 0.3f));
            Colisor(g, new Vector3(0, 0.08f, 1f), new Vector3(4.4f, 0.2f, 0.9f));
            string cor = hist ? ITMHistoria.Biomas[b].cor : b == 10 ? "FFC23D" : "B040FF";
            // o portal: a arte do bioma a brilhar dentro do arco (apagada e com cadeado se ainda não abriu)
            var tx = Resources.Load<Texture2D>("ITM_UI/" + (hist ? ITMHistoria.Arte(b) : b == 10 ? "Mapas/favela" : "Mapas/colgaia"));
            if (tx != null)
            {
                var r = ITMGalpaoMoveis.Imagem(g, tx, new Vector3(0, 2.4f, -0.2f), 3.66f, 4.7f, 180f, ab ? 1.15f : 0.22f);
                float at = tx.width / (float)tx.height, aq = 3.66f / 4.7f; var m = r.sharedMaterial;   // corta a imagem para não esticar
                if (at > aq) { m.mainTextureScale = new Vector2(aq / at, 1f); m.mainTextureOffset = new Vector2((1f - aq / at) / 2f, 0f); } else { m.mainTextureScale = new Vector2(1f, at / aq); m.mainTextureOffset = new Vector2(0f, (1f - at / aq) / 2f); }
            }
            var pl = Cubo(g, new Vector3(0, 6.75f, 0.15f), new Vector3(5.4f, 0.95f, 0.18f), M(ab ? "12224f" : "3a3f4c", 0f, 0.4f)); Cubo(g, new Vector3(0, 6.22f, 0.2f), new Vector3(5.4f, 0.1f, 0.2f), M(ab ? cor : "5a6070", ab ? 1.2f : 0f));
            string n = hist ? ITMHistoria.Biomas[b].nome : NomePorta(b); Placa(g, n, new Vector3(0, 6.75f, 0.26f), n.Length > 14 ? 0.5f : 0.7f, ab ? "ffffff" : "9aa6c0", 180f);
            if (hist) Placa(g, ab ? "★ " + ITMHistoria.EstrelasBioma(b) + " / 48" : "FECHADA", new Vector3(0, 0.75f, -0.05f), 0.34f, ab ? "ffd84a" : "ff6a6a", 180f);
            if (ab) Luz(g, new Vector3(0, 2.4f, 1.4f), ITMUI.Hex(cor), 6f, 2f);
            pontos.Add(new Ponto { p = g.TransformPoint(new Vector3(0, 0, 1.2f)), tipo = "porta", idx = b, t = g });
        }

        // a personagem toda numa malha só, em ouro (1 peça em vez de 60 a 200)
        bool Estatua(Transform ped, int id, float altura)
        {
            var f = Figura(ped, id, altura, new Vector3(0f, 0.16f, 0f), null); if (f == null) return false;
            var partes = new List<CombineInstance>(); var inv = f.worldToLocalMatrix;
            foreach (var mf in f.GetComponentsInChildren<MeshFilter>())
            {
                var r = mf.GetComponent<MeshRenderer>(); var malha = mf.sharedMesh;
                if (r == null || !r.enabled || malha == null || !malha.isReadable || (r.sharedMaterial != null && r.sharedMaterial.renderQueue >= 2900)) continue;
                for (int i = 0; i < malha.subMeshCount; i++) partes.Add(new CombineInstance { mesh = malha, subMeshIndex = i, transform = inv * mf.transform.localToWorldMatrix });
            }
            foreach (var sm in f.GetComponentsInChildren<SkinnedMeshRenderer>())
            {
                if (!sm.enabled || sm.sharedMesh == null) continue;
                var bk = new Mesh(); sm.BakeMesh(bk, true);
                for (int i = 0; i < bk.subMeshCount; i++) partes.Add(new CombineInstance { mesh = bk, subMeshIndex = i, transform = inv * sm.transform.localToWorldMatrix });
            }
            for (int i = f.childCount - 1; i >= 0; i--) Destroy(f.GetChild(i).gameObject);
            if (partes.Count == 0) return false;
            var m = new Mesh { name = "Estatua_" + id, indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 };
            m.CombineMeshes(partes.ToArray(), true, true);
            var g = new GameObject("Ouro"); g.transform.SetParent(f, false);
            g.AddComponent<MeshFilter>().sharedMesh = m; g.AddComponent<MeshRenderer>().sharedMaterial = M("e0a83a", 0.12f, 0.75f, 0.55f);
            return true;
        }

        public static void Ajustar(Transform t, float altura)
        {
            var rs = t.GetComponentsInChildren<Renderer>(); if (rs.Length == 0) return;
            var b = rs[0].bounds; foreach (var r in rs) b.Encapsulate(r.bounds);
            float e = altura / Mathf.Max(0.05f, b.size.y);
            t.localScale *= e;
            b = rs[0].bounds; foreach (var r in rs) b.Encapsulate(r.bounds);
            t.position += new Vector3(t.parent.position.x - b.center.x, t.parent.position.y - b.min.y, t.parent.position.z - b.center.z);
        }

        // ------------------------------------------------------------ decoração
        void PorDeco(ITMGalpao.Deco d)
        {
            Transform velho; if (decoT.TryGetValue(d.id, out velho) && velho != null) Destroy(velho.gameObject);
            var s = Sitio[d.id];
            var g = Grupo(raiz, "Deco_" + d.id, s); decoT[d.id] = g;
            if (!ITMGalpao.Tem(d.id))
            {
                if (d.id == "luzes" || d.id == "plantas") { pontos.Add(new Ponto { p = d.id == "luzes" ? new Vector3(0, 0, 2f) : new Vector3(13f, 0, 13f), tipo = "deco", idx = System.Array.IndexOf(ITMGalpao.Decos, d), t = g }); if (d.id == "plantas") Contorno(Grupo(raiz, "Deco_plantas_sitio", new Vector4(13f, 0, 13f, 0)), 1.6f, 1.6f); return; }
                Contorno(g, 2.2f, 1.8f);
                pontos.Add(new Ponto { p = g.position, tipo = "deco", idx = System.Array.IndexOf(ITMGalpao.Decos, d), t = g });
                return;
            }
            pontos.RemoveAll(q => q.tipo == "deco" && q.idx == System.Array.IndexOf(ITMGalpao.Decos, d));
            // 21/12 (noite): as decorações compradas também se USAM (E): jukebox/DJ mudam a música, sofá para sentar,
            // frigorífico, troféus, arcade e pódio têm reação
            if (System.Array.IndexOf(Usaveis, d.id) >= 0) { pontos.RemoveAll(q => q.tipo == "usar" && q.idx == System.Array.IndexOf(ITMGalpao.Decos, d)); pontos.Add(new Ponto { p = g.position, tipo = "usar", idx = System.Array.IndexOf(ITMGalpao.Decos, d), t = g }); }
            if (ITMGalpaoMoveis.Por(d.id, g, ALT)) return;   // 22/12: mobília modelada; o que vem a seguir é a versão antiga (se faltar o modelo)
            switch (d.id)
            {
                case "luzes":
                    for (int x = -2; x <= 2; x++)
                        for (int z = -1; z <= 1; z++)
                        {
                            var p = new Vector3(x * 8f, ALT - 1.6f, z * 8f);
                            B(g, PrimitiveType.Cylinder, p + Vector3.up * 0.9f, new Vector3(0.03f, 0.9f, 0.03f), M("111111"));
                            B(g, PrimitiveType.Cylinder, p, new Vector3(1.2f, 0.25f, 1.2f), M("2a2e36", 0f, 0.5f, 0.6f));
                            B(g, PrimitiveType.Cylinder, p - Vector3.up * 0.26f, new Vector3(0.9f, 0.02f, 0.9f), M("fff4d8", 2.5f));
                            Luz(g, p - Vector3.up * 0.6f, new Color(1f, 0.96f, 0.86f), 14f, 1.8f);
                        }
                    break;
                case "neon":
                    Cubo(g, new Vector3(0, 6.2f, 0.2f), new Vector3(14f, 2.6f, 0.15f), M("0a1430"));
                    var lg = ITMUI.Spr("logo_itm_kart");
                    if (lg != null) { var q = B(g, PrimitiveType.Quad, new Vector3(0, 6.2f, 0.3f), new Vector3(9f, 4.2f, 1f), Mat("neon_logo", Color.white, 1.4f), false, 180f); var mm = new Material(q.GetComponent<Renderer>().sharedMaterial); mm.mainTexture = lg.texture; if (mm.HasProperty("_BaseMap")) mm.SetTexture("_BaseMap", lg.texture); mm.SetTexture("_EmissionMap", lg.texture); mm.SetColor("_EmissionColor", Color.white * 1.2f); q.GetComponent<Renderer>().material = mm; }
                    Cubo(g, new Vector3(0, 4.85f, 0.3f), new Vector3(14f, 0.12f, 0.1f), M(ITMGalpao.CorNeon, 3f));
                    Cubo(g, new Vector3(0, 7.55f, 0.3f), new Vector3(14f, 0.12f, 0.1f), M("ff8a2b", 3f));
                    Luz(g, new Vector3(0, 6.2f, 2f), new Color(0.4f, 0.6f, 1f), 12f, 2f);
                    break;
                case "tapete":
                    for (int i = 0; i < 8; i++) for (int j = 0; j < 6; j++)
                        Cubo(g, new Vector3(-3.5f + i, 0.015f, -2.5f + j), new Vector3(1f, 0.02f, 1f), (i + j) % 2 == 0 ? M("f2f2f2") : M("16161a"));
                    break;
                case "sofa":
                    var sofa = M("c8202a", 0f, 0.2f);
                    Cubo(g, new Vector3(0, 0.3f, 0), new Vector3(3.4f, 0.6f, 1.1f), sofa, true);
                    Cubo(g, new Vector3(0, 0.85f, 0.45f), new Vector3(3.4f, 0.9f, 0.25f), sofa);
                    Cubo(g, new Vector3(-1.65f, 0.6f, 0), new Vector3(0.25f, 0.55f, 1.1f), sofa); Cubo(g, new Vector3(1.65f, 0.6f, 0), new Vector3(0.25f, 0.55f, 1.1f), sofa);
                    Cubo(g, new Vector3(0, 0.25f, -2.6f), new Vector3(2.6f, 0.5f, 0.6f), M("2a2e36"), true);
                    Cubo(g, new Vector3(0, 1.35f, -2.65f), new Vector3(2.8f, 1.6f, 0.08f), M("0a0a0e", 0f, 0.8f));
                    Cubo(g, new Vector3(0, 1.35f, -2.6f), new Vector3(2.6f, 1.45f, 0.02f), M("2563eb", 1.6f));
                    Cubo(g, new Vector3(0.6f, 0.56f, -2.6f), new Vector3(0.6f, 0.12f, 0.4f), M("f2f2f2"));
                    break;
                case "arcade":
                    Cubo(g, new Vector3(0, 0.9f, 0), new Vector3(1f, 1.8f, 0.9f), M("2563eb"), true);
                    Cubo(g, new Vector3(0, 1.45f, 0.42f), new Vector3(0.8f, 0.6f, 0.05f), M("40ff9a", 1.8f));
                    Cubo(g, new Vector3(0, 1.95f, 0.38f), new Vector3(1f, 0.3f, 0.2f), M("ffc23d", 1.5f));
                    Cubo(g, new Vector3(0, 0.95f, 0.55f), new Vector3(0.9f, 0.1f, 0.4f), M("16161a"));
                    B(g, PrimitiveType.Sphere, new Vector3(-0.2f, 1.05f, 0.55f), Vector3.one * 0.1f, M("ff2a3a", 0.8f));
                    break;
                case "jukebox":
                    Cubo(g, new Vector3(0, 0.8f, 0), new Vector3(1.1f, 1.6f, 0.7f), M("7a1424", 0f, 0.6f), true);
                    B(g, PrimitiveType.Cylinder, new Vector3(0, 1.6f, 0), new Vector3(1.1f, 0.35f, 0.7f), M("ffc23d", 1.6f), false, 0, 90f);
                    Cubo(g, new Vector3(0, 0.9f, 0.36f), new Vector3(0.7f, 0.5f, 0.02f), M("ff8a2b", 1.8f));
                    break;
                case "pingue":
                    Cubo(g, new Vector3(0, 0.76f, 0), new Vector3(1.5f, 0.05f, 2.7f), M("1f6e3a", 0f, 0.4f), true);
                    Cubo(g, new Vector3(0, 0.88f, 0), new Vector3(1.6f, 0.15f, 0.02f), M("f2f2f2"));
                    for (int i = 0; i < 4; i++) Cubo(g, new Vector3((i % 2 - 0.5f) * 1.3f, 0.37f, (i / 2 - 0.5f) * 2.4f), new Vector3(0.06f, 0.74f, 0.06f), M("16161a"));
                    break;
                case "frigo":
                    Cubo(g, new Vector3(0, 1f, 0), new Vector3(1.2f, 2f, 0.8f), M("e8e8ec", 0f, 0.6f), true);
                    Cubo(g, new Vector3(0, 1.1f, 0.41f), new Vector3(1f, 1.6f, 0.02f), M("9ad8ff", 1.2f));
                    for (int i = 0; i < 4; i++) for (int j = 0; j < 5; j++) B(g, PrimitiveType.Cylinder, new Vector3(-0.36f + j * 0.18f, 0.55f + i * 0.4f, 0.3f), new Vector3(0.08f, 0.1f, 0.08f), j % 2 == 0 ? M("ff2a3a") : M("40c070"));
                    break;
                case "cafe":
                    Cubo(g, new Vector3(0, 0.45f, 0), new Vector3(1f, 0.9f, 0.6f), M("2a2e36"), true);
                    Cubo(g, new Vector3(0, 1.15f, 0), new Vector3(0.6f, 0.5f, 0.45f), M("c0c4cc", 0f, 0.7f, 0.8f));
                    B(g, PrimitiveType.Cylinder, new Vector3(0.25f, 0.97f, 0.15f), new Vector3(0.1f, 0.06f, 0.1f), M("f2f2f2"));
                    break;
                case "bancada":
                    Cubo(g, new Vector3(0, 0.9f, 0), new Vector3(3.6f, 0.1f, 0.9f), M("8a5a30"), true);
                    for (int i = 0; i < 4; i++) Cubo(g, new Vector3((i % 2 - 0.5f) * 3.3f, 0.45f, (i / 2 - 0.5f) * 0.7f), new Vector3(0.1f, 0.9f, 0.1f), M("2a2e36"));
                    Cubo(g, new Vector3(0, 2.1f, 0.42f), new Vector3(3.6f, 1.8f, 0.05f), M("3a4050"));
                    for (int i = 0; i < 9; i++) Cubo(g, new Vector3(-1.5f + i * 0.38f, 1.9f + (i % 3) * 0.35f, 0.38f), new Vector3(0.06f, 0.45f, 0.04f), i % 2 == 0 ? M("c0c4cc", 0f, 0.7f, 0.8f) : M("ff2a3a"));
                    Cubo(g, new Vector3(0, 0.25f, -1f), new Vector3(0.8f, 0.5f, 0.5f), M("ff2a3a"));
                    break;
                case "trofeus":
                    Cubo(g, new Vector3(0, 1.4f, 0.1f), new Vector3(2.4f, 2.8f, 0.5f), M("5a3a22"), true);
                    int tacas = Mathf.Clamp(ITMProgresso.Contador("vitorias"), 3, 12);
                    for (int i = 0; i < tacas; i++)
                    {
                        var p = new Vector3(-0.9f + (i % 4) * 0.6f, 0.6f + (i / 4) * 0.8f, -0.1f);
                        B(g, PrimitiveType.Cylinder, p, new Vector3(0.2f, 0.06f, 0.2f), M("f0b93a", 0.4f, 0.8f, 0.9f));
                        B(g, PrimitiveType.Sphere, p + Vector3.up * 0.25f, new Vector3(0.28f, 0.32f, 0.28f), M("f0b93a", 0.4f, 0.8f, 0.9f));
                    }
                    break;
                case "posters":
                    string[] cs = { "2563eb", "ff8a2b", "ffc23d", "40c070", "b04aff", "ff2a3a" };
                    for (int i = 0; i < 6; i++) Cubo(g, new Vector3(-2.5f + i, 2.2f + (i % 2) * 0.4f, 0f), new Vector3(0.85f, 1.2f, 0.03f), M(cs[i], 0.25f));
                    break;
                case "bandeiras":
                    for (int i = 0; i < 2; i++)
                    {
                        B(g, PrimitiveType.Cylinder, new Vector3(-1.5f + i * 3f, 2f, 0), new Vector3(0.08f, 2f, 0.08f), M("c0c4cc", 0f, 0.7f, 0.8f));
                        Cubo(g, new Vector3(-0.9f + i * 3f, 3.3f, 0), new Vector3(1.2f, 0.8f, 0.03f), i == 0 ? M("2563eb", 0.3f) : M("d8304a", 0.3f));
                    }
                    break;
                case "plantas":
                    foreach (var c in new[] { new Vector3(13f, 0, 13f), new Vector3(-20.5f, 0, 13.5f), new Vector3(13f, 0, -10f), new Vector3(-20.5f, 0, -13.5f) })
                    {
                        B(g, PrimitiveType.Cylinder, c + Vector3.up * 0.3f, new Vector3(0.6f, 0.3f, 0.6f), M("a85a30"));
                        B(g, PrimitiveType.Sphere, c + Vector3.up * 1.1f, new Vector3(1.1f, 1.2f, 1.1f), M("3a9a3a"));
                    }
                    break;
                case "bilhar":
                    Cubo(g, new Vector3(0, 0.75f, 0), new Vector3(1.6f, 0.15f, 2.8f), M("1f7a3a", 0f, 0.1f), true);
                    Cubo(g, new Vector3(0, 0.68f, 0), new Vector3(1.8f, 0.2f, 3f), M("5a3a22"));
                    for (int i = 0; i < 4; i++) Cubo(g, new Vector3((i % 2 - 0.5f) * 1.5f, 0.3f, (i / 2 - 0.5f) * 2.6f), new Vector3(0.18f, 0.6f, 0.18f), M("5a3a22"));
                    for (int i = 0; i < 6; i++) B(g, PrimitiveType.Sphere, new Vector3(-0.3f + (i % 3) * 0.12f, 0.87f, -0.6f + (i / 3) * 0.12f), Vector3.one * 0.1f, M(new[] { "ffc23d", "2563eb", "ff2a3a", "b04aff", "ff8a2b", "16161a" }[i], 0f, 0.8f));
                    break;
                case "podio":
                    var pd = M("e8e8ec", 0f, 0.5f);
                    Cubo(g, new Vector3(0, 0.6f, 0), new Vector3(1.6f, 1.2f, 1.4f), pd, true); Cubo(g, new Vector3(-1.6f, 0.4f, 0), new Vector3(1.6f, 0.8f, 1.4f), pd, true); Cubo(g, new Vector3(1.6f, 0.25f, 0), new Vector3(1.6f, 0.5f, 1.4f), pd, true);
                    Cubo(g, new Vector3(0, 0.6f, -0.71f), new Vector3(0.5f, 0.5f, 0.02f), M("f0b93a", 0.6f)); Cubo(g, new Vector3(-1.6f, 0.4f, -0.71f), new Vector3(0.5f, 0.5f, 0.02f), M("c9d6f2", 0.4f)); Cubo(g, new Vector3(1.6f, 0.25f, -0.71f), new Vector3(0.4f, 0.4f, 0.02f), M("c88a4a", 0.4f));
                    Luz(g, new Vector3(0, 5f, -1f), new Color(1f, 0.9f, 0.6f), 9f, 2.5f, LightType.Spot).transform.localRotation = Quaternion.Euler(70f, 0, 0);
                    break;
                case "pista":
                    Cubo(g, new Vector3(0, 0.45f, 0), new Vector3(4.2f, 0.9f, 2.6f), M("3a4256"), true);
                    Cubo(g, new Vector3(0, 0.91f, 0), new Vector3(4f, 0.02f, 2.4f), M("3a9a3a"));
                    var carro = new GameObject("Carrinho").transform; carro.SetParent(g, false); carro.localPosition = new Vector3(0, 0.95f, 0);
                    for (int i = 0; i < 24; i++) { float a = i * Mathf.PI * 2f / 24f; Cubo(g, new Vector3(Mathf.Cos(a) * 1.6f, 0.93f, Mathf.Sin(a) * 0.9f), new Vector3(0.45f, 0.02f, 0.45f), M("2a2a2e")); }
                    var c1 = Cubo(carro, new Vector3(1.6f, 0.06f, 0), new Vector3(0.25f, 0.1f, 0.12f), M("ff2a3a", 0.3f)); var c2 = Cubo(carro, new Vector3(-1.6f, 0.06f, 0), new Vector3(0.25f, 0.1f, 0.12f), M("2563eb", 0.3f));
                    carro.gameObject.AddComponent<ITMGalpaoOval>();
                    break;
                case "pipocas":
                    Cubo(g, new Vector3(0, 0.5f, 0), new Vector3(0.8f, 1f, 0.6f), M("d8304a"), true);
                    Cubo(g, new Vector3(0, 1.4f, 0), new Vector3(0.75f, 0.8f, 0.55f), M("fff6d8", 0.5f, 0.9f));
                    for (int i = 0; i < 12; i++) B(g, PrimitiveType.Sphere, new Vector3(-0.25f + (i % 4) * 0.17f, 1.1f + (i / 4) * 0.1f, -0.1f + (i % 3) * 0.1f), Vector3.one * 0.1f, M("fff0a0"));
                    break;
                case "cacifos":
                    for (int i = 0; i < 8; i++)
                    {
                        Cubo(g, new Vector3(-2.8f + i * 0.8f, 1f, 0), new Vector3(0.75f, 2f, 0.5f), M(i % 2 == 0 ? "2563eb" : "3a6ef0", 0f, 0.5f, 0.5f), true);
                        for (int f = 0; f < 3; f++) Cubo(g, new Vector3(-2.8f + i * 0.8f, 1.7f - f * 0.08f, -0.26f), new Vector3(0.4f, 0.03f, 0.02f), M("16161a"));
                    }
                    break;
                case "graffiti":
                    string[] gc = { "ff2a3a", "ffc23d", "2563eb", "40c070", "b04aff", "ff8a2b" };
                    Cubo(g, new Vector3(0, 2.5f, 0), new Vector3(9f, 5f, 0.05f), M("2a2e36"));
                    for (int i = 0; i < 14; i++) Cubo(g, new Vector3(-4f + i * 0.6f, 2.5f + Mathf.Sin(i * 1.3f) * 1.2f, -0.05f), new Vector3(0.9f, 1.4f + (i % 3) * 0.4f, 0.03f), M(gc[i % 6], 0.35f), false, 0);
                    break;
                case "disco":
                    B(g, PrimitiveType.Cylinder, new Vector3(0, ALT - 0.8f, 0), new Vector3(0.03f, 0.8f, 0.03f), M("111111"));
                    B(g, PrimitiveType.Sphere, new Vector3(0, ALT - 2f, 0), Vector3.one * 0.9f, M("e8e8f0", 0.6f, 0.95f, 1f)).gameObject.AddComponent<ITMGirar>().grausPorSegundo = 40f;
                    for (int i = 0; i < 4; i++) Luz(g, new Vector3(Mathf.Cos(i * 1.57f) * 2f, 3f, Mathf.Sin(i * 1.57f) * 2f), Color.HSVToRGB(i * 0.25f, 0.7f, 1f), 6f, 1.6f);
                    for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) Cubo(g, new Vector3(-1.5f + i, 0.012f, -1.5f + j), new Vector3(0.96f, 0.02f, 0.96f), M(new[] { "b04aff", "2563eb", "ff2a3a", "ffc23d" }[(i + j) % 4], 0.9f));
                    break;
                case "dj":
                    Cubo(g, new Vector3(0, 0.5f, 0), new Vector3(2.4f, 1f, 0.9f), M("16161a", 0f, 0.6f), true);
                    Cubo(g, new Vector3(0, 0.55f, -0.46f), new Vector3(2.2f, 0.6f, 0.02f), M("2563eb", 1.5f));
                    for (int i = 0; i < 2; i++) B(g, PrimitiveType.Cylinder, new Vector3(-0.6f + i * 1.2f, 1.03f, 0), new Vector3(0.6f, 0.02f, 0.6f), M("2a2a2e")).gameObject.AddComponent<ITMGirar>().grausPorSegundo = 120f;
                    for (int i = 0; i < 2; i++) { Cubo(g, new Vector3(-1.7f + i * 3.4f, 0.9f, 0), new Vector3(0.8f, 1.8f, 0.8f), M("2a2e36"), true); B(g, PrimitiveType.Cylinder, new Vector3(-1.7f + i * 3.4f, 1.2f, -0.41f), new Vector3(0.6f, 0.02f, 0.6f), M("0a0a0e"), false, 0, 90f); }
                    break;
                case "kartparede":
                    Cubo(g, new Vector3(0, 4.6f, 0.2f), new Vector3(1.4f, 0.5f, 2.4f), M("ffc23d", 0f, 0.5f), false);
                    Cubo(g, new Vector3(0, 4.95f, -0.2f), new Vector3(0.9f, 0.4f, 0.9f), M("2563eb"));
                    for (int i = 0; i < 4; i++) B(g, PrimitiveType.Cylinder, new Vector3((i % 2 - 0.5f) * 1.6f, 4.4f, (i / 2 - 0.5f) * 1.8f + 0.2f), new Vector3(0.55f, 0.15f, 0.55f), M("16161a"), false, 0, 0, 90f);
                    Cubo(g, new Vector3(0, 3.6f, 0.2f), new Vector3(1.8f, 0.4f, 0.05f), M("0a1430"));
                    break;
                case "magma":
                    // 21/12 (noite): o MAGMA VERDADEIRO (modelo do elenco) com o corpo todo em pedra de lava
                    Cubo(g, new Vector3(0, 0.4f, 0), new Vector3(2.4f, 0.8f, 2.4f), M("2a2e36"), true);
                    if (Figura(g, 13, 4.2f, new Vector3(0, 0.8f, 0), Pedra("3a3436", new Color(1f, 0.35f, 0.08f))) == null)
                        B(g, PrimitiveType.Sphere, new Vector3(0, 2.4f, 0), new Vector3(1.8f, 2.6f, 1.5f), M("3a1410", 0f, 0.2f));
                    Luz(g, new Vector3(0, 2.5f, 2f), new Color(1f, 0.4f, 0.1f), 7f, 1.8f);
                    break;
                case "espectro":
                    // 21/12 (noite): o ESPECTRO VERDADEIRO em holograma roxo transparente, sempre a olhar para ti
                    var holo = M("8a3ad8", 1.1f, 0.9f);
                    B(g, PrimitiveType.Cylinder, new Vector3(0, 0.15f, 0), new Vector3(2.2f, 0.15f, 2.2f), M("16161a", 0f, 0.8f, 0.8f), true);
                    B(g, PrimitiveType.Cylinder, new Vector3(0, 0.31f, 0), new Vector3(1.9f, 0.01f, 1.9f), holo);
                    var esp = Figura(g, 21, 3.6f, new Vector3(0, 0.35f, 0), Holograma());
                    if (esp != null) { esp.gameObject.AddComponent<ITMGalpaoOlhar>(); esp.gameObject.AddComponent<ITMGalpaoRespira>(); }
                    Luz(g, new Vector3(0, 2f, 0), new Color(0.7f, 0.2f, 1f), 9f, 2.2f);
                    break;
                case "dino":
                    // 21/12 (noite): o DINO VERDADEIRO, insuflável de 6 m (com as cores dele)
                    if (Figura(g, 5, 6f, Vector3.zero, null) == null)
                        B(g, PrimitiveType.Sphere, new Vector3(0, 2.2f, 0), new Vector3(2.6f, 3f, 2.4f), M("3aa85a", 0f, 0.6f));
                    g.gameObject.AddComponent<ITMGalpaoRespira>();
                    break;
            }
        }

        // marca no chão de um sítio ainda vazio (com o "?" a rodar por cima)
        void Contorno(Transform g, float w, float d)
        {
            var b = M("f2f2f2", 0.4f);
            Cubo(g, new Vector3(0, 0.02f, -d / 2), new Vector3(w, 0.02f, 0.06f), b); Cubo(g, new Vector3(0, 0.02f, d / 2), new Vector3(w, 0.02f, 0.06f), b);
            Cubo(g, new Vector3(-w / 2, 0.02f, 0), new Vector3(0.06f, 0.02f, d), b); Cubo(g, new Vector3(w / 2, 0.02f, 0), new Vector3(0.06f, 0.02f, d), b);
            B(g, PrimitiveType.Cube, new Vector3(0, 1.2f, 0), Vector3.one * 0.35f, M("ffc23d", 1.2f), false, 45f).gameObject.AddComponent<ITMGirar>().grausPorSegundo = 60f;
        }

        // ------------------------------------------------------------ jogador (3.ª pessoa)
        void Jogador()
        {
            jogador = new GameObject("Jogador").transform;
            jogador.position = new Vector3(0, 0.1f, 11f);
            cc = jogador.gameObject.AddComponent<CharacterController>();
            cc.height = 1.6f; cc.radius = 0.35f; cc.center = new Vector3(0, 0.8f, 0);
            int id = Mathf.Clamp(PlayerPrefs.GetInt("ITM_Piloto", 0), 0, ITMElenco.Total - 1);
            Vestir(id);
            var gc = new GameObject("Camara"); camT = gc.transform;
            camara = gc.AddComponent<Camera>();
            camara.clearFlags = CameraClearFlags.SolidColor; camara.backgroundColor = CorCeu;
            camara.nearClipPlane = 0.1f; camara.farClipPlane = 320f; camara.fieldOfView = 62f;
            gc.AddComponent<AudioListener>(); gc.tag = "MainCamera";
            som = gc.AddComponent<AudioSource>(); som.playOnAwake = false; som.spatialBlend = 0f; som.dopplerLevel = 0f; som.loop = true; TocarFaixa();
        }

        // o boneco que anda no galpão (22/12: também muda logo quando escolhes outro piloto)
        void Vestir(int id)
        {
            GameObject p = null;
            try { p = ITMElenco.Criar(id); } catch { }
            if (p == null) return;
            var rumo = modelo != null ? modelo.localRotation : Quaternion.identity;
            if (modelo != null) Destroy(modelo.gameObject);
            modelo = new GameObject("Modelo").transform; modelo.SetParent(jogador, false);
            foreach (var c in p.GetComponentsInChildren<Collider>()) Destroy(c);
            p.transform.SetParent(modelo, false); Ajustar(p.transform, ALTURA); modelo.localRotation = rumo; idEu = id;
            rig = p.GetComponent<ITMRig>();
        }

        // ------------------------------------------------------------ interface
        void UI()
        {
            Canvas cv; palco = ITMUI.NovoCanvas("UI Galpao", 20, out cv);
            var caixa = ITMUI.Img(palco, "Caixa", "Sprites/painel", new Color(0.05f, 0.10f, 0.24f, 1f));
            ITMUI.PosC(caixa.rectTransform, 260, 92, 460, 140); ITMUI.Contorno(caixa, ITMUI.Laranja, 3f);
            var t = ITMUI.Txt(caixa.transform, "T", string.IsNullOrEmpty(ITMGalpao.Nome) ? "O MEU GALPÃO" : ITMGalpao.Nome.ToUpperInvariant(), 40, ITMUI.Laranja, TextAnchor.MiddleLeft); ITMUI.Local(t.rectTransform, 0, 38, 420, 50); t.font = ITMUI.FonteTitulo;
            var fundoB = ITMUI.Img(caixa.transform, "BarraF", null, new Color(0, 0, 0, 0.5f)); ITMUI.Local(fundoB.rectTransform, -40, -6, 340, 22);
            barraPct = ITMUI.Img(fundoB.transform, "Barra", null, ITMUI.Laranja); barraPct.rectTransform.anchorMin = Vector2.zero; barraPct.rectTransform.anchorMax = new Vector2(0, 1); barraPct.rectTransform.offsetMin = barraPct.rectTransform.offsetMax = Vector2.zero; barraPct.rectTransform.pivot = new Vector2(0, 0.5f);
            txtPct = ITMUI.Txt(caixa.transform, "Pct", "", 26, Color.white, TextAnchor.MiddleRight); ITMUI.Local(txtPct.rectTransform, 170, -6, 100, 30);
            txtMoedas = ITMUI.Txt(caixa.transform, "Moedas", "", 28, ITMUI.Amarelo, TextAnchor.MiddleLeft); ITMUI.Local(txtMoedas.rectTransform, 0, -44, 420, 34);
            var dicas = ITMUI.Txt(palco, "Dicas", "WASD andar · RATO ou SETAS olhar · SHIFT correr · ESPAÇO saltar (2x) · E interagir / trocar de corpo · C personalizar · ESC menu", 24, new Color(1, 1, 1, 0.8f), TextAnchor.MiddleCenter);
            ITMUI.PosC(dicas.rectTransform, 960, 1050, 1200, 36); ITMUI.Contorno(dicas, Color.black, 2f);
            txtPrompt = ITMUI.Txt(palco, "Prompt", "", 34, Color.white, TextAnchor.MiddleCenter); ITMUI.PosC(txtPrompt.rectTransform, 960, 890, 1400, 170); txtPrompt.verticalOverflow = VerticalWrapMode.Overflow; ITMUI.Contorno(txtPrompt, ITMUI.AzulEscuro, 3f);
            txtAviso = ITMUI.Txt(palco, "Aviso", "", 54, ITMUI.Laranja, TextAnchor.MiddleCenter); ITMUI.PosC(txtAviso.rectTransform, 960, 300, 1500, 180); ITMUI.Contorno(txtAviso, ITMUI.AzulEscuro, 4f); txtAviso.font = ITMUI.FonteTitulo;
            Atualizar();
        }

        void Atualizar()
        {
            float c = ITMGalpao.Completo();
            if (barraPct != null) barraPct.rectTransform.anchorMax = new Vector2(c, 1);
            if (txtPct != null) txtPct.text = Mathf.RoundToInt(c * 100f) + "%";
            if (txtMoedas != null) txtMoedas.text = ITMLoja.Moedas + " moedas";
        }

        void Aviso(string s, float d) { if (txtAviso != null) { txtAviso.text = s; avisoT = d; } }

        // ------------------------------------------------------------ cada fotograma
        void Update()
        {
            if (jogador == null) return;
            float dt = Time.deltaTime;
            if (avisoT > 0f) { avisoT -= dt; if (avisoT <= 0f && txtAviso != null) txtAviso.text = ""; }
            if (lojaAberta) { if (Input.GetKeyDown(KeyCode.Escape) || Input.GetKeyDown(KeyCode.L)) FecharLoja(); return; }
            if (jogo != null) { Partida(dt); return; }
            if (emOnline) { if (GameObject.Find("UI Online Menu") != null) return; emOnline = false; Cursor.lockState = CursorLockMode.Locked; Cursor.visible = false; }
            if (Input.GetKeyDown(KeyCode.Escape)) { ITMGalpao.Sair(); return; }
            if (Input.GetKeyDown(KeyCode.L)) { AbrirLoja(); return; }
            if (Input.GetKeyDown(KeyCode.C)) { AbrirPersonalizar(); return; }
            yawCam += Input.GetAxis("Mouse X") * 2.4f; pitchCam = Mathf.Clamp(pitchCam - Input.GetAxis("Mouse Y") * 1.6f, -5f, 50f);
            yawCam += ((Input.GetKey(KeyCode.RightArrow) ? 1f : 0f) - (Input.GetKey(KeyCode.LeftArrow) ? 1f : 0f)) * 130f * dt;   // 22/12: as setas também rodam a câmara
            pitchCam = Mathf.Clamp(pitchCam + ((Input.GetKey(KeyCode.UpArrow) ? 1f : 0f) - (Input.GetKey(KeyCode.DownArrow) ? 1f : 0f)) * 60f * dt, -5f, 50f);
            if (sentado)
            {
                if (Input.GetKeyDown(KeyCode.E) || Input.GetKeyDown(KeyCode.W) || Input.GetKeyDown(KeyCode.S)) { sentado = false; cc.enabled = false; jogador.position += (modelo != null ? modelo.forward : Vector3.forward) * 1.2f; cc.enabled = true; }
                if (rig != null) { if (rig.pernaE) rig.pernaE.localRotation = Quaternion.Euler(-80f, 0, 0); if (rig.pernaD) rig.pernaD.localRotation = Quaternion.Euler(-80f, 0, 0); }
                var alvoS = jogador.position + Vector3.up * 1.1f;
                camT.position = CamDentro(alvoS, alvoS + Quaternion.Euler(pitchCam, yawCam, 0) * new Vector3(0, 0.6f, -5.2f)); camT.LookAt(alvoS);
                txtPrompt.text = "<size=28>E: LEVANTAR</size>"; Atualizar();
                yawCam += Input.GetAxis("Mouse X") * 2.4f; pitchCam = Mathf.Clamp(pitchCam - Input.GetAxis("Mouse Y") * 1.6f, -5f, 50f);
                return;
            }
            var ent = new Vector3((Input.GetKey(KeyCode.D) ? 1 : 0) - (Input.GetKey(KeyCode.A) ? 1 : 0), 0f, (Input.GetKey(KeyCode.W) ? 1 : 0) - (Input.GetKey(KeyCode.S) ? 1 : 0));
            var rot = Quaternion.Euler(0, yawCam, 0);
            var mov = rot * ent.normalized * (Input.GetKey(KeyCode.LeftShift) ? 6.5f : 3.8f);
            bool noChao = cc.isGrounded; if (noChao && vy < 0f) { vy = -2f; saltos = 0; }
            if (Input.GetKeyDown(KeyCode.Space) && (noChao || saltos < 2)) { vy = saltos == 1 ? 6.4f : 7.4f; saltos = noChao ? 1 : 2; ITMSons.Passar(); }   // 1,35 m; o 2.º salto no ar dá mais 1 m
            vy -= 20f * dt;
            cc.Move((mov + Vector3.up * vy) * dt);
            bool anda = ent.sqrMagnitude > 0.01f;
            if (anda && modelo != null) modelo.rotation = Quaternion.Slerp(modelo.rotation, Quaternion.LookRotation(new Vector3(mov.x, 0, mov.z)), 12f * dt);
            passo = anda ? passo + dt * 9f : Mathf.MoveTowards(passo, Mathf.Round(passo / Mathf.PI) * Mathf.PI, dt * 6f);
            if (rig != null)
            {
                float a = Mathf.Sin(passo) * (anda ? 32f : 0f); if (!noChao) a = 26f;
                if (rig.pernaE) rig.pernaE.localRotation = Quaternion.Euler(a, 0, 0); if (rig.pernaD) rig.pernaD.localRotation = Quaternion.Euler(-a, 0, 0);
                if (rig.bracoE) rig.bracoE.localRotation = noChao ? Quaternion.Euler(-a * 0.8f, 0, -8f) : Quaternion.Euler(-120f, 0, -30f); if (rig.bracoD) rig.bracoD.localRotation = noChao ? Quaternion.Euler(a * 0.8f, 0, 8f) : Quaternion.Euler(-120f, 0, 30f);
            }
            var alvo = jogador.position + Vector3.up * 1.3f;
            camT.position = CamDentro(alvo, alvo + Quaternion.Euler(pitchCam, yawCam, 0) * new Vector3(0, 0.6f, -5.2f));
            camT.LookAt(alvo);
            Interagir();
            Atualizar();
        }

        // 21/12 (noite): a câmara deixava de ver o galpão ao encostar a uma parede (ia para fora). Fica sempre dentro
        // do armazém e chega-se ao jogador se houver alguma coisa (móvel, kart) no meio.
        Vector3 CamDentro(Vector3 alvo, Vector3 quer)
        {
            var dir = quer - alvo; float dist = dir.magnitude;
            RaycastHit h;
            if (dist > 0.01f && Physics.SphereCast(alvo, 0.25f, dir / dist, out h, dist, ~0, QueryTriggerInteraction.Ignore) && h.transform != jogador && !h.transform.IsChildOf(jogador))
                quer = alvo + dir / dist * Mathf.Max(0.8f, h.distance - 0.1f);
            if (alvo.z < P)
            {
                quer.x = Mathf.Clamp(quer.x, -L + 0.6f, L - 0.6f); quer.y = Mathf.Clamp(quer.y, 0.5f, ALT - 0.5f);
                quer.z = Mathf.Clamp(quer.z, -P + 0.6f, Mathf.Abs(quer.x) < 3.6f && quer.y < 4.6f ? 99f : P - 0.6f);
            }
            else quer.y = Mathf.Max(0.5f, quer.y);
            return quer;
        }

        void Interagir()
        {
            Ponto melhor = null; float dm = 3.1f;
            foreach (var q in pontos)
            {
                if (q.tipo == "piloto" && q.idx == idEu) continue;
                if (q.movel && q.t != null) q.p = q.t.position;
                float d = Vector2.Distance(new Vector2(q.p.x, q.p.z), new Vector2(jogador.position.x, jogador.position.z));
                if (q.movel) d += 0.7f; else if (q.tipo == "loja" || q.tipo == "usar") d -= 1f;   // 22/12: um piloto a passear não rouba o E ao bilhar, ao sofá...
                if (d < dm) { dm = d; melhor = q; }
            }
            if (melhor == null) { txtPrompt.text = ""; return; }
            string texto = "";
            if (melhor.tipo == "porta")
            {
                int b = melhor.idx; bool hist = b < ITMHistoria.Biomas.Length; var bi = ITMHistoria.Biomas[hist ? b : 0]; bool ab = !hist || ITMHistoria.BiomaAberto(b);
                texto = "<color=#FFC23D>" + (hist ? bi.nome : NomePorta(b)) + "</color>\n<size=26>" + (!hist ? FrasePorta(b) : ab ? bi.frase + "  ·  ★ " + ITMHistoria.EstrelasBioma(b) + " / 48" : "vence o boss de " + ITMHistoria.Biomas[b - 1].nome + " para abrir esta porta") + "</size>" + (ab ? "\n<size=28>E: ENTRAR</size>" : "");
                if (Input.GetKeyDown(KeyCode.E)) { if (ab) EntrarPorta(b); else ITMSons.Erro(); }
                if (ab && Mathf.Abs(jogador.position.x - melhor.t.position.x) + Mathf.Abs(jogador.position.z - melhor.t.position.z) < 0.9f) EntrarPorta(b);   // ou é só atravessar o arco
            }
            else if (melhor.tipo == "loja")
            {
                texto = "<color=#FFC23D>LOJA DO GALPÃO</color>\n<size=26>" + falaLoja + "</size>\n<size=28>E: COMPRAR</size>";
                if (Input.GetKeyDown(KeyCode.E)) { falaLoja = FalasLoja[Random.Range(0, FalasLoja.Length)]; ITMSons.Clique(); AbrirLoja(); }
            }
            else if (melhor.tipo == "deco")
            {
                var d = ITMGalpao.Decos[melhor.idx];
                texto = "<color=#FFC23D>" + d.nome + "</color>  ·  " + d.preco + " moedas\n<size=24>" + d.desc + "</size>\n<size=28>E: COMPRAR</size>";
                if (Input.GetKeyDown(KeyCode.E))
                {
                    if (ITMGalpao.Comprar(d)) { ITMSons.Compra(); ITMSons.Fanfarra(); PorDeco(d); Destinos(); if (d.id == "luzes") Ambiente(); Aviso("NOVO NO GALPÃO!\n<size=34>" + d.nome + "</size>", 2.5f); }
                    else { ITMSons.Erro(); Aviso("<size=40>FALTAM " + Mathf.Max(0, d.preco - ITMLoja.Moedas) + " MOEDAS</size>", 1.6f); }
                }
            }
            else if (melhor.tipo == "kart")
            {
                int k = melhor.idx;
                if (ITMGaragemTeste.Aberto(k))
                {
                    texto = "<color=#FFC23D>" + ITMGaragemTeste.NomeKart(k) + "</color>\n<size=28>E: CORRER COM ESTE KART</size>";
                    if (Input.GetKeyDown(KeyCode.E)) { ITMGaragemTeste.GuardarKartAtual(k); ITMSons.Passar(); Aviso("KART ESCOLHIDO\n<size=34>" + ITMGaragemTeste.NomeKart(k) + "</size>", 1.8f); }
                }
                else texto = "<color=#9AA6C0>KART POR DESCOBRIR</color>\n<size=26>" + ITMGaragemTeste.OndeSeGanha(k) + "</size>";
            }
            else if (melhor.tipo == "piloto")
            {
                int id = melhor.idx;
                if (ITMLoja.PilotoDesbloqueado(id))
                {
                    texto = "<color=#FFC23D>" + ITMElenco.Nomes[id].ToUpperInvariant() + "</color>\n<size=28>E: TROCAR DE CORPO</size>";
                    if (Input.GetKeyDown(KeyCode.E)) Trocar(melhor);
                }
                else
                {
                    int pr = ITMLoja.PrecoDoPiloto(id);
                    texto = "<color=#9AA6C0>???</color>  ·  " + pr + " moedas\n<size=28>E: COMPRAR</size>";
                    if (Input.GetKeyDown(KeyCode.E))
                    {
                        if (ITMLoja.ComprarPiloto(id)) { ITMSons.Fanfarra(); Aviso("NOVO PILOTO!\n<size=34>" + ITMElenco.Nomes[id] + "</size>", 2.5f); Recarregar(); }
                        else { ITMSons.Erro(); Aviso("<size=40>AINDA NÃO DÁ PARA COMPRAR</size>", 1.6f); }
                    }
                }
            }
            else if (melhor.tipo == "usar")
            {
                var d = ITMGalpao.Decos[melhor.idx];
                texto = "<color=#FFC23D>" + d.nome + "</color>\n<size=28>E: " + AcaoDe(d.id) + "</size>";
                if (Input.GetKeyDown(KeyCode.E)) Usar(d.id, melhor.t);
            }
            txtPrompt.text = sentado ? "<size=28>E: LEVANTAR</size>" : texto;
        }

        static readonly string[] Usaveis = { "jukebox", "dj", "sofa", "frigo", "trofeus", "arcade", "podio", "pingue", "bilhar" };
        static string AcaoDe(string id)
        {
            switch (id)
            {
                case "jukebox": case "dj": return "MUDAR A MÚSICA";
                case "sofa": return "SENTAR";
                case "frigo": return "TIRAR UMA BEBIDA";
                case "trofeus": return "VER AS TAÇAS";
                case "arcade": return "JOGAR (3 NÍVEIS)";
                case "podio": return "SUBIR AO PÓDIO";
                default: return "JOGAR UMA PARTIDA";
            }
        }
        bool sentado; int faixa;
        void TocarFaixa()
        {
            var clip = ITMMusica.Clip(Faixas[faixa]); if (clip == null || som == null) return;
            foreach (var a in Object.FindObjectsByType<AudioSource>(FindObjectsSortMode.None)) if (a != som && a.isPlaying && a.loop) a.Stop();   // nunca duas músicas ao mesmo tempo
            som.Stop(); som.clip = clip; som.volume = 0.5f * ITMAudio.Musica; som.Play();
        }
        static readonly string[] Faixas = { "geral_todos_1", "geral_todos_3", "geral_voltas_1", "geral_voltas_2", "geral_ab_1", "mapa_rio_1", "mapa_canyon_1", "mapa_arena", "mapa_mecha_1" };
        void Usar(string id, Transform t)
        {
            switch (id)
            {
                case "jukebox": case "dj":
                    faixa = (faixa + 1) % Faixas.Length;
                    TocarFaixa();
                    ITMSons.Clique(); Aviso("<size=40>♪ " + Faixas[faixa].Replace("_", " ").ToUpperInvariant() + "</size>", 1.8f);
                    break;
                case "sofa":
                    sentado = true; if (t != null) { cc.enabled = false; jogador.position = t.position + Vector3.up * 0.1f; cc.enabled = true; if (modelo != null) modelo.rotation = t.rotation * Quaternion.Euler(0, 180f, 0); }
                    break;
                case "frigo": ITMSons.Compra(); Aviso("<size=40>GLUP GLUP... +100% DE ENERGIA</size>", 1.6f); break;
                case "trofeus": Aviso("<size=40>TAÇAS NA ESTANTE: " + ContarTacas() + "</size>", 2f); break;
                case "podio": if (t != null) { cc.enabled = false; jogador.position = t.position + Vector3.up * 1.2f; cc.enabled = true; } ITMSons.Fanfarra(); Aviso("CAMPEÃO DO GALPÃO!", 2f); break;
                default: ComecarPartida(id); break;
            }
        }

        // 22/12: bilhar, pingue-pongue e arcade jogam-se mesmo: 3 jogadas, carrega E com o marcador na zona verde.
        // A zona encolhe (22% → 16% → 11% da barra) e o marcador acelera; 2 acertos ganham.
        GameObject jogo; string jogoId; int jogada, acertos; float marca, sentido, zona, zonaL, pausa;
        RectTransform rtMarca, rtZona; Text txtJogo; const float BARRA = 900f;
        void ComecarPartida(string id)
        {
            jogoId = id; jogada = acertos = 0; txtPrompt.text = ""; ITMSons.Clique();
            var cx = ITMUI.Img(palco, "Partida", "Sprites/painel", new Color(0.04f, 0.08f, 0.19f, 0.94f)); jogo = cx.gameObject;
            ITMUI.PosC(cx.rectTransform, 960, 820, 1080, 250); ITMUI.Contorno(cx, ITMUI.Laranja, 4f);
            txtJogo = ITMUI.Txt(cx.transform, "T", "", 40, Color.white, TextAnchor.MiddleCenter); ITMUI.Local(txtJogo.rectTransform, 0, 70, 1020, 60);
            var bar = ITMUI.Img(cx.transform, "Barra", null, new Color(0f, 0f, 0f, 0.6f)); ITMUI.Local(bar.rectTransform, 0, -5, BARRA, 54);
            var z = ITMUI.Img(bar.transform, "Zona", null, ITMUI.Hex("3ad06a")); rtZona = z.rectTransform;
            var m = ITMUI.Img(bar.transform, "Marca", null, Color.white); rtMarca = m.rectTransform;
            var aj = ITMUI.Txt(cx.transform, "A", "E: JOGAR NO VERDE  ·  ESC: SAIR", 26, new Color(1f, 1f, 1f, 0.8f), TextAnchor.MiddleCenter); ITMUI.Local(aj.rectTransform, 0, -80, 1020, 40);
            NovaJogada();
        }
        void NovaJogada()
        {
            zonaL = jogada == 0 ? 0.22f : jogada == 1 ? 0.16f : 0.11f; zona = Random.Range(0.12f + zonaL / 2f, 0.88f - zonaL / 2f);
            marca = 0f; sentido = 1f; pausa = 0f;
            ITMUI.Local(rtZona, (zona - 0.5f) * BARRA, 0, zonaL * BARRA, 54);
            string nome = jogoId == "bilhar" ? "TACADA" : jogoId == "pingue" ? "PONTO" : "NÍVEL";
            txtJogo.text = nome + " " + (jogada + 1) + " DE 3   <color=#3AD06A>" + acertos + " CERTAS</color>";
        }
        void Partida(float dt)
        {
            if (Input.GetKeyDown(KeyCode.Escape)) { Destroy(jogo); jogo = null; return; }
            if (pausa > 0f)
            {
                pausa -= dt; if (pausa > 0f) return;
                jogada++;
                if (jogada < 3) { NovaJogada(); return; }
                Destroy(jogo); jogo = null;
                if (acertos >= 2) { ITMSons.Fanfarra(); Aviso(acertos == 3 ? "PERFEITO!\n<size=34>3 em 3</size>" : "GANHASTE!\n<size=34>2 em 3</size>", 2.2f); }
                else { ITMSons.Erro(); Aviso("PERDESTE...\n<size=34>" + acertos + " em 3: carrega E para a desforra</size>", 2.2f); }
                return;
            }
            marca += sentido * dt * (0.75f + 0.3f * jogada);
            if (marca > 1f) { marca = 1f; sentido = -1f; } else if (marca < 0f) { marca = 0f; sentido = 1f; }
            ITMUI.Local(rtMarca, (marca - 0.5f) * BARRA, 0, 10, 74);
            if (Input.GetKeyDown(KeyCode.E))
            {
                bool certo = Mathf.Abs(marca - zona) <= zonaL / 2f; if (certo) { acertos++; ITMSons.Moeda(); } else ITMSons.Erro();
                txtJogo.text = certo ? "<color=#3AD06A>EM CHEIO!</color>" : "<color=#FF6A5A>AO LADO!</color>"; pausa = 0.8f;
            }
        }
        static int ContarTacas()
        {
            int n = 0;
            for (int t = 0; t < ITMTacasAB.Lista.Length; t++) for (int e = 0; e < 3; e++) if (ITMTacasAB.Feito(t, e)) n++;
            return n;
        }

        void Recarregar() { var p = jogador.position; ITMGalpao.Comecar(); }

        // ------------------------------------------------------------ loja dentro do galpão
        void AbrirLoja()
        {
            lojaAberta = true; Cursor.lockState = CursorLockMode.None; Cursor.visible = true;
            loja = ITMLojaUI.Abrir(palco, () => FecharLoja(), d => { PorDeco(d); Destinos(); if (d.id == "luzes") Ambiente(); });
        }
        // ------------------------------------------------------------ personalizar (tecla C)
        void AbrirPersonalizar()
        {
            lojaAberta = true; Cursor.lockState = CursorLockMode.None; Cursor.visible = true;
            var fundo = ITMUI.Img(palco, "Personalizar", null, new Color(0.02f, 0.04f, 0.1f, 0.92f)); ITMUI.Encher(fundo.rectTransform);
            loja = fundo.gameObject;
            var t = ITMUI.Txt(fundo.transform, "T", "PERSONALIZAR O GALPÃO", 70, ITMUI.Laranja, TextAnchor.MiddleCenter); ITMUI.PosC(t.rectTransform, 960, 110, 1400, 100); t.font = ITMUI.FonteTitulo;
            System.Action<string, string[], string[], string, float> Linha = (titulo, cores, nomes, chave, y) =>
            {
                var tl = ITMUI.Txt(fundo.transform, "L" + chave, titulo, 36, Color.white, TextAnchor.MiddleRight); ITMUI.PosC(tl.rectTransform, 420, y, 380, 60);
                for (int i = 0; i < cores.Length; i++)
                {
                    int k = i; bool sel = PlayerPrefs.GetInt(chave, 0) == i;
                    var b = ITMUI.Botao(fundo.transform, chave + i, "Sprites/painel", ITMUI.Hex(cores[i]), nomes != null ? nomes[i] : "", 22, ITMUI.Hex(cores[i]).grayscale > 0.6f ? ITMUI.AzulEscuro : Color.white, () => { PlayerPrefs.SetInt(chave, k); PlayerPrefs.Save(); ITMSons.Passar(); ITMGalpao.Comecar(); });
                    ITMUI.PosC((RectTransform)b.transform, 720 + i * 230, y, 210, 80); ITMUI.Contorno(b.GetComponent<Image>(), sel ? ITMUI.Laranja : ITMUI.Linha, sel ? 5f : 2f);
                }
            };
            var cp = new string[ITMGalpao.Paredes.Length]; for (int i = 0; i < cp.Length; i++) cp[i] = ITMGalpao.Paredes[i][0];
            Linha("PAREDES", cp, ITMGalpao.NomesParedes, "ITM_Galpao_Parede", 300);
            Linha("CHÃO", ITMGalpao.Chaos, ITMGalpao.NomesChaos, "ITM_Galpao_Chao", 430);
            Linha("NÉON", ITMGalpao.Neons, null, "ITM_Galpao_Neon", 560);
            var tn = ITMUI.Txt(fundo.transform, "LNome", "NOME", 36, Color.white, TextAnchor.MiddleRight); ITMUI.PosC(tn.rectTransform, 420, 690, 380, 60);
            var campoBg = ITMUI.Img(fundo.transform, "Campo", "Sprites/painel", ITMUI.Painel); ITMUI.PosC(campoBg.rectTransform, 1170, 690, 900, 80); ITMUI.Contorno(campoBg, ITMUI.Linha, 2f);
            var tx = ITMUI.Txt(campoBg.transform, "Texto", "", 34, Color.white, TextAnchor.MiddleLeft); ITMUI.Local(tx.rectTransform, 0, 0, 860, 70); tx.supportRichText = false;
            var campo = campoBg.gameObject.AddComponent<InputField>(); campo.textComponent = tx; campo.characterLimit = 24; campo.text = ITMGalpao.Nome;
            var ph = ITMUI.Txt(campoBg.transform, "Ph", "ex.: GALPÃO DO AUGUSTO", 34, new Color(1, 1, 1, 0.35f), TextAnchor.MiddleLeft); ITMUI.Local(ph.rectTransform, 0, 0, 860, 70); campo.placeholder = ph;
            campo.onEndEdit.AddListener(v => { PlayerPrefs.SetString("ITM_Galpao_Nome", v.Trim()); PlayerPrefs.Save(); });
            var ok = ITMUI.Botao(fundo.transform, "Ok", "Sprites/painel", ITMUI.Laranja, "GUARDAR E VOLTAR", 34, ITMUI.AzulEscuro, () => { PlayerPrefs.SetString("ITM_Galpao_Nome", campo.text.Trim()); PlayerPrefs.Save(); ITMSons.Passar(); ITMGalpao.Comecar(); });
            ITMUI.PosC((RectTransform)ok.transform, 960, 880, 460, 90);
        }

        void FecharLoja()
        {
            lojaAberta = false; if (loja != null) Destroy(loja); Cursor.lockState = CursorLockMode.Locked; Cursor.visible = false;
        }

        void OnDestroy() { Cursor.lockState = CursorLockMode.None; Cursor.visible = true; }
    }

    // a lâmpada do galpão vazio a tremeluzir
    public class ITMGalpaoPisca : MonoBehaviour
    {
        Light l; float b;
        void Start() { l = GetComponent<Light>(); b = l.intensity; }
        void Update() { l.intensity = b * (Random.value < 0.03f ? 0.25f : 1f); }
    }
    // pilotos e dino a "respirar"
    public class ITMGalpaoRespira : MonoBehaviour
    {
        Vector3 e; float f;
        void Start() { e = transform.localScale; f = Random.value * 6f; }
        void Update() { float s = 1f + Mathf.Sin(Time.time * 2f + f) * 0.015f; transform.localScale = new Vector3(e.x, e.y * s, e.z); }
    }
    // os dois carrinhos da mini pista às voltas na oval
    public class ITMGalpaoOval : MonoBehaviour
    {
        void Update()
        {
            for (int i = 0; i < transform.childCount; i++)
            {
                float a = Time.time * (1.6f + i * 0.25f) + i * Mathf.PI;
                var c = transform.GetChild(i);
                c.localPosition = new Vector3(Mathf.Cos(a) * 1.6f, 0.06f, Mathf.Sin(a) * 0.9f);
                c.localRotation = Quaternion.LookRotation(new Vector3(-Mathf.Sin(a) * 1.6f, 0, Mathf.Cos(a) * 0.9f));
            }
        }
    }

    // 21/12: o holograma do Espectro vira-se sempre para o jogador ("ele está sempre a ver...")
    public class ITMGalpaoOlhar : MonoBehaviour
    {
        void Update()
        {
            var c = Camera.main; if (c == null) return;
            var d = c.transform.position - transform.position; d.y = 0;
            if (d.sqrMagnitude > 0.01f) transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(d), Time.deltaTime * 2f);
            transform.localPosition = new Vector3(0, 0.3f + Mathf.Sin(Time.time * 1.5f) * 0.15f, 0);
        }
    }

    // 21/12: piloto livre no galpão — escolhe um sítio (sofá, arcade, jukebox, bilhar, pódio, pista de dança...), vai até lá
    // a andar, faz a ação 5–12 s (sentar, dançar, jogar, festejar, olhar à volta) e escolhe outro. Afasta-se dos outros.
    public class ITMGalpaoNPC : MonoBehaviour
    {
        public ITMRig rig; public Transform modelo; public ITMGalpaoJogo jogo;
        ITMGalpaoJogo.Destino alvo; float tempo, passo, fase, preso, lado = 1f;
        static readonly List<ITMGalpaoNPC> todos = new List<ITMGalpaoNPC>();
        void OnEnable() { todos.Add(this); fase = Random.value * 10f; tempo = Random.Range(0.5f, 3f); }
        void OnDisable() { todos.Remove(this); if (alvo != null) alvo.ocupado = false; }

        void Escolher()
        {
            if (alvo != null) alvo.ocupado = false;
            alvo = null;
            if (jogo == null || jogo.destinos.Count == 0) return;
            for (int i = 0; i < 8; i++)
            {
                var d = jogo.destinos[Random.Range(0, jogo.destinos.Count)];
                if (!d.ocupado) { alvo = d; d.ocupado = true; break; }
            }
        }

        void Update()
        {
            float dt = Time.deltaTime;
            if (alvo == null) { tempo -= dt; if (tempo <= 0f) { Escolher(); tempo = 0f; } Pose(0, dt); return; }
            var p = transform.position; var dest = alvo.p; dest.y = 0;
            var falta = new Vector3(dest.x - p.x, 0, dest.z - p.z);
            if (falta.magnitude > 0.15f && tempo <= 0f)
            {
                var dir = falta.normalized;
                foreach (var o in todos)   // afastar dos outros pilotos
                {
                    if (o == this) continue;
                    var dd = p - o.transform.position; dd.y = 0;
                    if (dd.magnitude < 1.1f && dd.magnitude > 0.01f) dir += dd.normalized * (1.1f - dd.magnitude) * 2f;
                }
                dir.y = 0; dir.Normalize();
                RaycastHit h; preso += dt;
                if (falta.magnitude > 1.7f && Physics.SphereCast(p + Vector3.up * 0.7f, 0.3f, dir, out h, 0.9f, ~0, QueryTriggerInteraction.Ignore) && h.transform != transform)
                    dir = Quaternion.Euler(0, lado * 75f, 0) * dir;   // contorna o móvel (ou o jogador) sempre pelo mesmo lado
                if (preso > 14f) { preso = 0f; lado = -lado; Escolher(); return; }
                transform.position = new Vector3(p.x + dir.x * 1.7f * dt, Mathf.MoveTowards(p.y, 0f, dt * 2f), p.z + dir.z * 1.7f * dt);
                transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(dir), 8f * dt);
                passo += dt * 8f;
                Pose(-1, dt);
                return;
            }
            preso = 0f;
            if (tempo <= 0f) { tempo = Random.Range(5f, 12f); transform.position = new Vector3(dest.x, alvo.p.y, dest.z); }
            if (alvo.olhar.sqrMagnitude > 0.01f) { var o = alvo.olhar; o.y = 0; transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(o.normalized), 5f * dt); }
            tempo -= dt;
            Pose(alvo.acao, dt);
            if (tempo <= 0f) { Escolher(); tempo = 0f; }
        }

        void Pose(int acao, float dt)
        {
            if (rig == null) return;
            float t = Time.time + fase;
            float a = acao == -1 ? Mathf.Sin(passo) * 30f : 0f;
            Vector3 pe = new Vector3(a, 0, 0), pd = new Vector3(-a, 0, 0), be = new Vector3(-a * 0.8f, 0, -8f), bd = new Vector3(a * 0.8f, 0, 8f);
            float desce = 0f;
            switch (acao)
            {
                case 1: pe = pd = new Vector3(-85f, 0, 0); desce = -0.32f; be = new Vector3(-20f, 0, -12f); bd = new Vector3(-20f, 0, 12f); break;     // sentado
                case 2: float b = Mathf.Sin(t * 7f); be = new Vector3(-150f + b * 25f, 0, -20f); bd = new Vector3(-150f - b * 25f, 0, 20f); pe = new Vector3(b * 15f, 0, 0); pd = new Vector3(-b * 15f, 0, 0); desce = Mathf.Abs(b) * 0.06f; break;   // a dançar
                case 3: be = new Vector3(-60f + Mathf.Sin(t * 9f) * 8f, 0, -10f); bd = new Vector3(-60f + Mathf.Cos(t * 11f) * 8f, 0, 10f); break;      // a jogar
                case 4: be = new Vector3(-170f, 0, -15f + Mathf.Sin(t * 6f) * 10f); bd = new Vector3(-170f, 0, 15f - Mathf.Sin(t * 6f) * 10f); desce = Mathf.Abs(Mathf.Sin(t * 5f)) * 0.25f; break;   // a festejar
                case 0: if (rig.cabeca) rig.cabeca.localRotation = Quaternion.Euler(0, Mathf.Sin(t * 0.8f) * 35f, 0); break;
            }
            if (rig.pernaE) rig.pernaE.localRotation = Quaternion.Slerp(rig.pernaE.localRotation, Quaternion.Euler(pe), 10f * dt);
            if (rig.pernaD) rig.pernaD.localRotation = Quaternion.Slerp(rig.pernaD.localRotation, Quaternion.Euler(pd), 10f * dt);
            if (rig.bracoE) rig.bracoE.localRotation = Quaternion.Slerp(rig.bracoE.localRotation, Quaternion.Euler(be), 10f * dt);
            if (rig.bracoD) rig.bracoD.localRotation = Quaternion.Slerp(rig.bracoD.localRotation, Quaternion.Euler(bd), 10f * dt);
            if (modelo != null) { var lp = modelo.localPosition; modelo.localPosition = new Vector3(lp.x, Mathf.Lerp(lp.y, baseY + desce, 10f * dt), lp.z); }
        }
        float baseY = float.NaN;
        void Start() { if (modelo != null) baseY = modelo.localPosition.y; }
    }

    // 22/12: lojista ao balcão e a banda no palco
    public class ITMGalpaoFigurante : MonoBehaviour
    {
        public ITMRig rig; public Transform modelo; public int modo; float baseY;
        void Start() { if (modelo != null) baseY = modelo.localPosition.y; }
        static void R(Transform t, float x, float y, float z) { if (t != null) t.localRotation = Quaternion.Euler(x, y, z); }
        void Update()
        {
            if (rig == null) return;
            float t = Time.time, b = Mathf.Sin(t * 8f), s = Mathf.Sin(t * 1.6f);
            if (modo == 5)
            {
                var c = Camera.main; float y = s * 12f;
                if (c != null) { var d = transform.InverseTransformPoint(c.transform.position); y = Mathf.Clamp(Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, -60f, 60f); }
                if (rig.cabeca != null) rig.cabeca.localRotation = Quaternion.Slerp(rig.cabeca.localRotation, Quaternion.Euler(0, y, 0), Time.deltaTime * 4f);
                R(rig.bracoE, -52f + s * 3f, 12f, -10f); R(rig.bracoD, Mathf.Sin(t * 0.5f) > 0.6f ? -120f + Mathf.Sin(t * 6f) * 15f : -52f - s * 3f, -12f, 10f); return;
            }
            R(rig.cabeca, b * 7f, s * 14f, 0f);
            if (modo == 6) { R(rig.bracoE, -48f, 30f, -22f + b * 3f); R(rig.bracoD, -38f + Mathf.Sin(t * 16f) * 12f, -30f, 12f); }
            else if (modo == 7) { R(rig.bracoD, -105f + s * 6f, -28f, 6f); R(rig.bracoE, -40f + s * 45f, 0f, -34f); }
            else { R(rig.bracoE, -58f + Mathf.Sin(t * 16f) * 22f, 8f, -16f); R(rig.bracoD, -58f - Mathf.Sin(t * 16f) * 22f, -8f, 16f); R(rig.pernaE, -70f, 0f, -8f); R(rig.pernaD, -70f, 0f, 8f); }
            if (modelo != null) { var p = modelo.localPosition; p.y = baseY + (modo == 8 ? -0.22f : Mathf.Abs(b) * 0.05f); modelo.localPosition = p; }
        }
    }
}
