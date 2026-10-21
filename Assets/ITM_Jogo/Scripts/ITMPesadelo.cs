using System.Collections;
using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace ITMJogo
{
    // MODO PESADELO ("5 noites com o Paulo"): o kart despistou-se à porta da pizzaria abandonada.
    // A pé e no escuro, sobrevive das 12 às 6 da manhã (1 minuto = 1 hora) sem seres apanhado pelo Paulo.
    //  - NOITE NORMAL: o Paulo Animatronic anda à tua procura   -> sobreviver liberta o PAULO ANIMATRONIC
    //  - 6.ª NOITE:    o Paulo Golden (mais rápido) e o Animatronic -> sobreviver liberta o PAULO GOLDEN ANIMATRONIC
    //  - Nas duas: apanha as 5 peças espalhadas e monta o KART PESADELO na bancada (tão difícil numa como noutra).
    //  - Esconde-te nos armários (E), lanterna (F, gasta bateria), correr (SHIFT, cansa).
    // Usa o mapa da pizzaria: a corrida, os karts e os bots são desligados quando a cena abre.
    public static class ITMPesadelo
    {
        public const string Cena = "ITM_Pizzaria";
        public const string ChaveKart = "esp:pesadelo";
        public const int CorridasParaAbrir = 10;
        public static bool Ativo;
        public static int Noite = 1;   // 1 = noite normal, 2 = 6.ª noite

        public static bool Aberto { get { return ITMProgresso.Flag("adm_pesadelo") || ITMProgresso.Flag("pesadelo_1") || ITMProgresso.Contador("corridas") >= CorridasParaAbrir; } }
        public static bool SextaAberta { get { return ITMProgresso.Flag("pesadelo_1") || ITMProgresso.Flag("adm_sexta"); } }
        public static string ComoAbrir { get { return "faz " + CorridasParaAbrir + " corridas (" + Mathf.Min(CorridasParaAbrir, ITMProgresso.Contador("corridas")) + "/" + CorridasParaAbrir + ")"; } }

        public static void Comecar(int noite)
        {
            Ativo = true;
            Noite = Mathf.Clamp(noite, 1, 2);
            ITMCarregamento.Ir(Cena);
        }

        public static void Sair()
        {
            Ativo = false;
            Time.timeScale = 1f;
            Cursor.lockState = CursorLockMode.None;
            Cursor.visible = true;
            SceneManager.LoadScene(ITMMenuPrincipal.Cena);
        }

        // chamado pelo ITMArranque em cada cena que abre
        public static void AoCarregar(Scene cena)
        {
            if (!Ativo) return;
            if (cena.name != Cena)
            {
                if (cena.name != ITMCarregamento.Cena) Ativo = false;
                return;
            }
            Preparar(cena);
        }

        static void Preparar(Scene cena)
        {
            Vector3[] pontos = null;
            float[] larguras = null;
            var pista = Object.FindObjectOfType<ITMPista>();
            if (pista != null) { pontos = pista.pontos; larguras = pista.larguras; }

            // desliga tudo o que é da corrida (karts, bots, pilotos, itens, câmaras, música, fluxo do Karting)
            string[] fora = { "ITM_GestorPista", "ITM_Itens", "ITM_Pilotos", "ITM_Bots", "ITM_CheckpointsVolta", "ITM_CheckpointsIA", "BackgroundMusic", "Main Camera" };
            foreach (var raiz in cena.GetRootGameObjects())
            {
                string n = raiz.name;
                if (System.Array.IndexOf(fora, n) >= 0 || n.Contains("PLAYER") || n.Contains("GAME MODE")) { raiz.SetActive(false); continue; }
                foreach (var mb in raiz.GetComponentsInChildren<MonoBehaviour>(true))
                {
                    if (mb == null) continue;
                    string t = mb.GetType().Name;
                    if (t == "ArcadeKart" || t == "GameFlowManager" || t == "TimeManager" || t == "ITMPista" || t.StartsWith("Cinemachine") || t == "KartAgent")
                        mb.gameObject.SetActive(false);
                }
            }
            foreach (var c in Object.FindObjectsOfType<Camera>()) c.gameObject.SetActive(false);
            foreach (var al in Object.FindObjectsOfType<AudioListener>()) al.enabled = false;

            var go = new GameObject("ITM_Pesadelo");
            var j = go.AddComponent<ITMPesadeloJogo>();
            j.pontos = pontos;
            j.larguras = larguras;
        }

        // ------------------------------------------------------------ sons (feitos por código)
        static readonly Dictionary<string, AudioClip> sons = new Dictionary<string, AudioClip>();

        static AudioClip Gerar(string nome, float dur, System.Func<float, float> f, bool loop = false)
        {
            AudioClip c;
            if (sons.TryGetValue(nome, out c) && c != null) return c;
            int sr = 22050, n = Mathf.CeilToInt(sr * dur);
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
        public static AudioClip Zumbido { get { return Gerar("zumbido", 4f, t => (Sen(45f, t) * 0.5f + Sen(46.5f, t) * 0.4f + Sen(90f, t) * 0.1f) * 0.25f + Ruido() * 0.02f, true); } }
        public static AudioClip Clique { get { return Gerar("clique", 0.05f, t => Ruido() * Mathf.Exp(-t * 120f) * 0.6f); } }
        public static AudioClip Porta { get { return Gerar("porta", 0.5f, t => (Sen(140f + 60f * t, t) * 0.4f + Ruido() * 0.25f) * Mathf.Exp(-t * 6f)); } }
    }

    // ---------------------------------------------------------------- armário (esconderijo)
    public class ITMArmario
    {
        public Transform t;
        public Vector3 frente, dentro, saida;
        public float rumo;   // para onde se olha de dentro (yaw)
    }

    // ---------------------------------------------------------------- peça (ou pilha)
    public class ITMPecaPesadelo
    {
        public Transform t;
        public string nome;
        public bool pilha, apanhada;
    }

    // ---------------------------------------------------------------- o jogo
    public class ITMPesadeloJogo : MonoBehaviour
    {
        public Vector3[] pontos;
        public float[] larguras;

        public const float SegPorHora = 60f;
        enum Estado { Intro, Jogo, Pausa, Susto, Fim }
        Estado estado = Estado.Intro;

        // jogador
        CharacterController cc;
        Transform jogador, cam;
        Camera camara;
        Light lanterna;
        AudioSource somJog, somAmbiente, somCoracao;
        float yaw, pitch, vy, bob, bateria = 100f, folego = 100f, cansadoT, coracaoT, avisoForaT;
        bool lanternaLigada = true, cansado, correu;
        public bool Escondido { get; private set; }
        public bool ACorrer { get { return correu; } }
        ITMArmario armarioAtual;
        float rumoArmario;

        // mundo
        readonly List<ITMArmario> armarios = new List<ITMArmario>();
        readonly List<ITMPecaPesadelo> pecas = new List<ITMPecaPesadelo>();
        readonly List<ITMPesadeloInimigo> inimigos = new List<ITMPesadeloInimigo>();
        Vector3 bancada;
        int pecasApanhadas;
        bool kartMontado;
        float montarT, tempo;
        int hora;
        int N { get { return pontos != null ? pontos.Length : 0; } }

        // interface
        RectTransform palco;
        Text tHora, tNoite, tPecas, tPrompt, tMsg, tBateria;
        Image barraBateria, barraFolego, perigo, preto, ripas, barraMontar, fundoMontar;
        RectTransform painelIntro, painelPausa, painelFim;
        float msgT;

        public bool EmJogo { get { return estado == Estado.Jogo; } }
        public Vector3 PosJogador { get { return jogador != null ? jogador.position : Vector3.zero; } }
        public Vector3 OlhosJogador { get { return cam != null ? cam.position : PosJogador; } }
        public bool LanternaAcesa { get { return lanternaLigada && bateria > 0f && !Escondido; } }
        public int Hora { get { return hora; } }
        public Transform Camara { get { return cam; } }

        // ------------------------------------------------------------ preparar
        void Start()
        {
            Time.timeScale = 1f;
            if (pontos == null || pontos.Length < 8) pontos = Circulo();
            if (larguras == null || larguras.Length != pontos.Length)
            {
                larguras = new float[pontos.Length];
                for (int i = 0; i < larguras.Length; i++) larguras[i] = 6f;
            }
            Escuro();
            CriarJogador();
            CriarMundo();
            CriarInimigos();
            CriarUI();
            Cursor.lockState = CursorLockMode.None;
            Cursor.visible = true;
        }

        static Vector3[] Circulo()
        {
            var p = new Vector3[64];
            for (int i = 0; i < p.Length; i++) { float a = i * Mathf.PI * 2f / p.Length; p[i] = new Vector3(Mathf.Cos(a) * 60f, 0f, Mathf.Sin(a) * 60f); }
            return p;
        }

        public Vector3 No(int i) { return pontos[((i % N) + N) % N]; }
        public float Largura(int i) { return larguras[((i % N) + N) % N]; }

        public Vector3 Direcao(int i)
        {
            var d = No(i + 1) - No(i - 1); d.y = 0f;
            return d.sqrMagnitude > 0.001f ? d.normalized : Vector3.forward;
        }

        public int MaisProximo(Vector3 p)
        {
            int m = 0; float best = float.MaxValue;
            for (int i = 0; i < N; i++)
            {
                var d = pontos[i] - p; d.y *= 0.3f;
                float s = d.sqrMagnitude;
                if (s < best) { best = s; m = i; }
            }
            return m;
        }

        // ponto no chão por baixo de p: primeiro procura perto (para não ir parar ao telhado de um edifício por cima da pista)
        public static Vector3 Chao(Vector3 p)
        {
            RaycastHit h;
            if (Physics.Raycast(p + Vector3.up * 3f, Vector3.down, out h, 12f, ~0, QueryTriggerInteraction.Ignore)) return h.point;
            if (Physics.Raycast(p + Vector3.up * 25f, Vector3.down, out h, 80f, ~0, QueryTriggerInteraction.Ignore)) return h.point;
            return p;
        }

        void Escuro()
        {
            foreach (var l in FindObjectsOfType<Light>())
            {
                if (l.type == LightType.Directional) l.enabled = false;
                else l.intensity *= 0.45f;
            }
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
            RenderSettings.ambientLight = Noite == 2 ? new Color(0.035f, 0.025f, 0.02f) : new Color(0.025f, 0.028f, 0.045f);
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.ExponentialSquared;
            RenderSettings.fogDensity = 0.045f;
            RenderSettings.fogColor = new Color(0.01f, 0.01f, 0.02f);
        }

        static int Noite { get { return ITMPesadelo.Noite; } }

        void CriarJogador()
        {
            var dir = Direcao(0);
            var inicio = Chao(No(0) - dir * 2f) + Vector3.up * 0.2f;
            jogador = new GameObject("Jogador").transform;
            jogador.position = inicio;
            yaw = Quaternion.LookRotation(dir).eulerAngles.y;
            jogador.rotation = Quaternion.Euler(0f, yaw, 0f);
            cc = jogador.gameObject.AddComponent<CharacterController>();
            cc.height = 1.8f; cc.radius = 0.35f; cc.center = new Vector3(0f, 0.9f, 0f);
            cc.stepOffset = 0.45f; cc.slopeLimit = 50f;

            var gc = new GameObject("Camara");
            cam = gc.transform;
            cam.SetParent(jogador, false);
            cam.localPosition = new Vector3(0f, 1.65f, 0f);
            camara = gc.AddComponent<Camera>();
            camara.clearFlags = CameraClearFlags.SolidColor;
            camara.backgroundColor = Color.black;
            camara.nearClipPlane = 0.05f;
            camara.farClipPlane = 220f;
            camara.fieldOfView = 70f;
            gc.AddComponent<AudioListener>();
            gc.tag = "MainCamera";

            var gl = new GameObject("Lanterna");
            gl.transform.SetParent(cam, false);
            gl.transform.localPosition = new Vector3(0.25f, -0.2f, 0.1f);
            lanterna = gl.AddComponent<Light>();
            lanterna.type = LightType.Spot;
            lanterna.range = 30f;
            lanterna.spotAngle = 62f;
            lanterna.intensity = 2.6f;
            lanterna.color = new Color(1f, 0.94f, 0.8f);
            lanterna.shadows = LightShadows.Soft;
            // luz fraquinha à volta (para se ver o chão perto)
            var gp = new GameObject("LuzPerto");
            gp.transform.SetParent(cam, false);
            var lp = gp.AddComponent<Light>();
            lp.type = LightType.Point; lp.range = 5f; lp.intensity = 0.35f; lp.color = new Color(0.6f, 0.65f, 0.9f);

            somJog = gc.AddComponent<AudioSource>();
            somJog.playOnAwake = false; somJog.spatialBlend = 0f;
            somAmbiente = gc.AddComponent<AudioSource>();
            somAmbiente.clip = ITMPesadelo.Zumbido; somAmbiente.loop = true; somAmbiente.volume = 0.5f; somAmbiente.spatialBlend = 0f;
            somAmbiente.Play();
            somCoracao = gc.AddComponent<AudioSource>();
            somCoracao.playOnAwake = false; somCoracao.spatialBlend = 0f;
        }

        // ------------------------------------------------------------ armários, peças, pilhas e bancada
        static Material Mat(Color c, Color emissao)
        {
            var sh = Shader.Find("Universal Render Pipeline/Lit");
            if (sh == null) sh = Shader.Find("Standard");
            var m = new Material(sh) { color = c };
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", c);
            if (emissao.maxColorComponent > 0.01f)
            {
                m.EnableKeyword("_EMISSION");
                m.SetColor("_EmissionColor", emissao);
            }
            return m;
        }

        static Transform Bloco(Transform pai, PrimitiveType tipo, Vector3 pos, Vector3 esc, Material m, bool colisao, Vector3 rot = default(Vector3))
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

        Vector3 Lado(int i, float extra, int lado)
        {
            var dir = Direcao(i);
            var dirLado = Vector3.Cross(Vector3.up, dir) * lado;
            return Chao(No(i) + dirLado * (Largura(i) + extra));
        }

        void CriarMundo()
        {
            var raiz = new GameObject("Pesadelo_Mundo").transform;
            var madeira = Mat(new Color(0.24f, 0.15f, 0.09f), Color.black);
            var madeiraClara = Mat(new Color(0.34f, 0.22f, 0.13f), Color.black);
            var ferro = Mat(new Color(0.25f, 0.26f, 0.28f), Color.black);
            var brilho = Mat(new Color(1f, 0.82f, 0.25f), new Color(1.6f, 1.2f, 0.25f));
            var verde = Mat(new Color(0.3f, 1f, 0.4f), new Color(0.3f, 1.4f, 0.4f));

            // bancada ao pé da partida (onde se monta o kart)
            bancada = Lado(0, 3.5f, 1);
            var b = new GameObject("Bancada").transform;
            b.SetParent(raiz, false);
            b.position = bancada;
            b.rotation = Quaternion.LookRotation(-Vector3.Cross(Vector3.up, Direcao(0)));
            Bloco(b, PrimitiveType.Cube, new Vector3(0, 0.45f, 0), new Vector3(2.4f, 0.9f, 1.1f), madeira, true);
            Bloco(b, PrimitiveType.Cube, new Vector3(0, 0.95f, 0), new Vector3(1.6f, 0.08f, 0.8f), ferro, false);   // chassis por montar
            for (int s = -1; s <= 1; s += 2)
                Bloco(b, PrimitiveType.Cylinder, new Vector3(s * 0.7f, 1.02f, 0.2f), new Vector3(0.05f, 0.4f, 0.05f), ferro, false, new Vector3(0, 0, 90));
            var luzB = new GameObject("LuzBancada").AddComponent<Light>();
            luzB.transform.SetParent(b, false); luzB.transform.localPosition = new Vector3(0, 2.4f, 0);
            luzB.type = LightType.Point; luzB.range = 7f; luzB.intensity = 1.4f; luzB.color = new Color(1f, 0.7f, 0.35f);

            // 10 armários à volta da pista (alternando os lados)
            int nArm = 10;
            for (int k = 0; k < nArm; k++)
            {
                int i = Mathf.RoundToInt((k + 0.5f) * N / (float)nArm) + Random.Range(-2, 3);
                int lado = k % 2 == 0 ? 1 : -1;
                var pos = Lado(i, 2.2f, lado);
                var paraPista = (Chao(No(i)) - pos); paraPista.y = 0f;
                if (paraPista.sqrMagnitude < 0.01f) paraPista = Vector3.forward;
                paraPista.Normalize();
                var a = new GameObject("Armario").transform;
                a.SetParent(raiz, false);
                a.position = pos;
                a.rotation = Quaternion.LookRotation(paraPista);
                // caixa oca: costas, lados, teto e a porta com ripas (a porta não tem colisão para se poder entrar)
                Bloco(a, PrimitiveType.Cube, new Vector3(0, 1.2f, -0.55f), new Vector3(1.5f, 2.4f, 0.1f), madeira, true);
                Bloco(a, PrimitiveType.Cube, new Vector3(-0.72f, 1.2f, 0), new Vector3(0.08f, 2.4f, 1.1f), madeira, true);
                Bloco(a, PrimitiveType.Cube, new Vector3(0.72f, 1.2f, 0), new Vector3(0.08f, 2.4f, 1.1f), madeira, true);
                Bloco(a, PrimitiveType.Cube, new Vector3(0, 2.42f, 0), new Vector3(1.5f, 0.08f, 1.1f), madeira, true);
                for (int r = 0; r < 7; r++)
                    Bloco(a, PrimitiveType.Cube, new Vector3(0, 0.3f + r * 0.3f, 0.52f), new Vector3(1.36f, 0.18f, 0.04f), madeiraClara, false);
                Bloco(a, PrimitiveType.Sphere, new Vector3(0.5f, 1.2f, 0.58f), Vector3.one * 0.09f, ferro, false);
                armarios.Add(new ITMArmario
                {
                    t = a,
                    dentro = a.position + a.forward * 0.05f,
                    frente = a.position + a.forward * 1.1f,
                    saida = a.position + a.forward * 1.3f,
                    rumo = a.eulerAngles.y
                });
            }

            // 5 peças do kart + 2 pilhas, espalhadas (longe da partida)
            string[] nomes = { "RODA", "VOLANTE", "MOTOR", "ESCAPE", "BANCO", "PILHA", "PILHA" };
            for (int k = 0; k < nomes.Length; k++)
            {
                int i = Mathf.RoundToInt((k + 1) * N / (float)(nomes.Length + 1)) + Random.Range(-N / 20, N / 20 + 1);
                var pos = Lado(i, Random.Range(0.5f, 3.5f), Random.value < 0.5f ? 1 : -1) + Vector3.up * 0.05f;
                var p = new GameObject("Peca_" + nomes[k]).transform;
                p.SetParent(raiz, false);
                p.position = pos;
                bool pilha = nomes[k] == "PILHA";
                var m = pilha ? verde : brilho;
                switch (nomes[k])
                {
                    case "RODA": Bloco(p, PrimitiveType.Cylinder, new Vector3(0, 0.35f, 0), new Vector3(0.7f, 0.15f, 0.7f), m, false, new Vector3(0, 0, 90)); break;
                    case "VOLANTE": Bloco(p, PrimitiveType.Cylinder, new Vector3(0, 0.35f, 0), new Vector3(0.55f, 0.04f, 0.55f), m, false, new Vector3(70, 0, 0)); break;
                    case "MOTOR": Bloco(p, PrimitiveType.Cube, new Vector3(0, 0.3f, 0), new Vector3(0.6f, 0.5f, 0.5f), m, false); break;
                    case "ESCAPE": Bloco(p, PrimitiveType.Cylinder, new Vector3(0, 0.25f, 0), new Vector3(0.18f, 0.4f, 0.18f), m, false, new Vector3(90, 0, 0)); break;
                    case "BANCO": Bloco(p, PrimitiveType.Cube, new Vector3(0, 0.35f, 0), new Vector3(0.6f, 0.7f, 0.15f), m, false); break;
                    default: Bloco(p, PrimitiveType.Cylinder, new Vector3(0, 0.2f, 0), new Vector3(0.18f, 0.2f, 0.18f), m, false); break;
                }
                var lz = new GameObject("Brilho").AddComponent<Light>();
                lz.transform.SetParent(p, false); lz.transform.localPosition = new Vector3(0, 0.8f, 0);
                lz.type = LightType.Point; lz.range = 4.5f; lz.intensity = 1.2f; lz.color = pilha ? new Color(0.4f, 1f, 0.5f) : new Color(1f, 0.8f, 0.3f);
                p.gameObject.AddComponent<ITMRodar>();
                pecas.Add(new ITMPecaPesadelo { t = p, nome = nomes[k], pilha = pilha });
            }
        }

        void CriarInimigos()
        {
            if (Noite == 2)
            {
                inimigos.Add(ITMPesadeloInimigo.Criar(this, 4, N / 2, true));
                inimigos.Add(ITMPesadeloInimigo.Criar(this, 3, (N * 3) / 4, false));
            }
            else inimigos.Add(ITMPesadeloInimigo.Criar(this, 3, N / 2, false));
        }

        // ------------------------------------------------------------ interface
        void CriarUI()
        {
            Canvas cv;
            palco = ITMUI.NovoCanvas("UI Pesadelo", 20, out cv);
            var raiz = cv.transform;

            // ecrã a ficar vermelho quando um Paulo está perto
            perigo = ITMUI.Img(raiz, "Perigo", null, new Color(0.6f, 0f, 0f, 0f));
            ITMUI.Encher(perigo.rectTransform);
            perigo.rectTransform.SetAsFirstSibling();

            ripas = ITMUI.Img(raiz, "Ripas", null, new Color(0, 0, 0, 0));
            ITMUI.Encher(ripas.rectTransform);
            for (int r = 0; r < 9; r++)
            {
                var rp = ITMUI.Img(ripas.transform, "Ripa", null, new Color(0.05f, 0.03f, 0.02f, 0.97f));
                var rr = rp.rectTransform;
                rr.anchorMin = new Vector2(0, r / 9f); rr.anchorMax = new Vector2(1, r / 9f + 0.075f);
                rr.offsetMin = rr.offsetMax = Vector2.zero;
            }
            ripas.gameObject.SetActive(false);

            var mira = ITMUI.Img(palco, "Mira", "Sprites/circulo", new Color(1, 1, 1, 0.5f));
            ITMUI.PosC(mira.rectTransform, 960, 540, 8, 8);

            tNoite = ITMUI.Txt(palco, "Noite", Noite == 2 ? "6.ª NOITE" : "NOITE NORMAL", 28, new Color(1f, 0.4f, 0.4f), TextAnchor.UpperRight);
            ITMUI.Pos(tNoite.rectTransform, 1400, 30, 1890, 70);
            ITMUI.Contorno(tNoite, Color.black, 2);
            tHora = ITMUI.Txt(palco, "Hora", "12 AM", 72, Color.white, TextAnchor.UpperRight);
            ITMUI.Pos(tHora.rectTransform, 1400, 64, 1890, 150);
            ITMUI.Contorno(tHora, Color.black, 3);

            tPecas = ITMUI.Txt(palco, "Pecas", "", 30, ITMUI.Amarelo, TextAnchor.UpperLeft);
            ITMUI.Pos(tPecas.rectTransform, 30, 30, 900, 130);
            ITMUI.Contorno(tPecas, Color.black, 2);

            tBateria = ITMUI.Txt(palco, "Bateria", "LANTERNA (F)", 22, Color.white, TextAnchor.MiddleLeft);
            ITMUI.Pos(tBateria.rectTransform, 30, 980, 330, 1010);
            ITMUI.Contorno(tBateria, Color.black, 2);
            barraBateria = Barra(30, 1012, new Color(1f, 0.85f, 0.3f));
            var tF = ITMUI.Txt(palco, "Folego", "FÔLEGO (SHIFT)", 22, Color.white, TextAnchor.MiddleLeft);
            ITMUI.Pos(tF.rectTransform, 360, 980, 660, 1010);
            ITMUI.Contorno(tF, Color.black, 2);
            barraFolego = Barra(360, 1012, new Color(0.5f, 0.85f, 1f));

            tPrompt = ITMUI.Txt(palco, "Prompt", "", 34, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(tPrompt.rectTransform, 960, 760, 1200, 60);
            ITMUI.Contorno(tPrompt, Color.black, 3);
            fundoMontar = ITMUI.Img(palco, "Montar", "Sprites/pilula", new Color(0, 0, 0, 0.6f));
            ITMUI.PosC(fundoMontar.rectTransform, 960, 810, 420, 26);
            barraMontar = ITMUI.Img(fundoMontar.transform, "Enche", null, ITMUI.Amarelo);
            var bm = barraMontar.rectTransform;
            bm.anchorMin = Vector2.zero; bm.anchorMax = new Vector2(0, 1); bm.offsetMin = new Vector2(4, 4); bm.offsetMax = new Vector2(-4, -4);
            fundoMontar.gameObject.SetActive(false);

            tMsg = ITMUI.Txt(palco, "Mensagem", "", 64, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(tMsg.rectTransform, 960, 330, 1600, 160);
            ITMUI.Contorno(tMsg, Color.black, 4);

            preto = ITMUI.Img(raiz, "Preto", null, new Color(0, 0, 0, 1f));
            ITMUI.Encher(preto.rectTransform);
            preto.raycastTarget = false;

            AtualizarPecas();
            MostrarIntro();
        }

        Image Barra(float x, float y, Color cor)
        {
            var f = ITMUI.Img(palco, "Barra", "Sprites/pilula", new Color(0, 0, 0, 0.6f));
            ITMUI.Pos(f.rectTransform, x, y, x + 300, y + 22);
            f.pixelsPerUnitMultiplier = 6f;
            var e = ITMUI.Img(f.transform, "Enche", null, cor);
            var r = e.rectTransform;
            r.anchorMin = Vector2.zero; r.anchorMax = Vector2.one; r.offsetMin = new Vector2(3, 3); r.offsetMax = new Vector2(-3, -3);
            return e;
        }

        static void Encher(Image barra, float v)
        {
            if (barra == null) return;
            var r = barra.rectTransform;
            r.anchorMax = new Vector2(Mathf.Clamp01(v), 1);
        }

        RectTransform Painel(string titulo, string texto, Color corTitulo)
        {
            var esc = ITMUI.Img(palco.parent, "Painel", null, new Color(0, 0, 0, 0.88f));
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

        Button BotaoPainel(RectTransform p, string texto, float x, float y, Color cor, System.Action a)
        {
            var b = ITMUI.Botao(p, texto, "Sprites/hexagono", cor, texto, 38, ITMUI.AzulEscuro, a);
            ITMUI.Local((RectTransform)b.transform, x, y, 420, 90);
            b.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 90f;
            return b;
        }

        void MostrarIntro()
        {
            string quem = Noite == 2 ? "o <color=#FFD23F>Paulo Golden</color> e o <color=#FF5A5A>Paulo Animatronic</color> andam" : "o <color=#FF5A5A>Paulo Animatronic</color> anda";
            painelIntro = Painel(Noite == 2 ? "6.ª NOITE" : "MODO PESADELO",
                "O teu kart despistou-se à porta da pizzaria abandonada...\nNinguém volta depois do fecho. Esta noite " + quem + " à tua procura.\n\n" +
                "<color=#FFD23F>Sobrevive até às 6 da manhã.</color>\n" +
                "<size=28>WASD andar · RATO olhar · SHIFT correr · F lanterna · E esconder-te nos armários\n" +
                "Apanha as <color=#FFD23F>5 peças</color> e monta o <color=#FF2A4A>KART PESADELO</color> na bancada (luz laranja da partida).\n" +
                "A lanterna gasta bateria (as pilhas verdes recarregam) e vê-se ao longe. Correr faz barulho.</size>\n\n" +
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
            if (msgT > 0f)
            {
                msgT -= Time.unscaledDeltaTime;
                var c = tMsg.color; c.a = Mathf.Clamp01(msgT * 1.5f); tMsg.color = c;
            }
        }

        IEnumerator Desvanecer()
        {
            for (float t = 0; t < 1.5f; t += Time.deltaTime)
            {
                preto.color = new Color(0, 0, 0, 1f - t / 1.5f);
                yield return null;
            }
            preto.color = new Color(0, 0, 0, 0);
        }

        public void Mensagem(string t, float dur)
        {
            tMsg.text = t;
            msgT = dur;
        }

        void Jogar()
        {
            float dt = Time.deltaTime;
            // tempo: 1 minuto por hora
            tempo += dt;
            int h = Mathf.Min(6, Mathf.FloorToInt(tempo / SegPorHora));
            if (h != hora)
            {
                hora = h;
                somJog.PlayOneShot(ITMPesadelo.Sino, 0.8f);
                if (hora >= 6) { Vencer(); return; }
                Mensagem(hora + " AM", 2.5f);
            }
            tHora.text = (hora == 0 ? 12 : hora) + " AM";

            Olhar(dt);
            if (Escondido) Escondido_(dt); else Mover(dt);
            Lanterna(dt);
            Interagir(dt);
            ApanharPecas();
            Perigo(dt);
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
            if (Escondido) yaw = rumoArmario + Mathf.Clamp(Mathf.DeltaAngle(rumoArmario, yaw), -55f, 55f);
            jogador.rotation = Quaternion.Euler(0f, yaw, 0f);
            cam.localRotation = Quaternion.Euler(pitch, 0f, 0f);
        }

        void Mover(float dt)
        {
            var ent = new Vector3((Input.GetKey(KeyCode.D) ? 1 : 0) - (Input.GetKey(KeyCode.A) ? 1 : 0), 0f, (Input.GetKey(KeyCode.W) ? 1 : 0) - (Input.GetKey(KeyCode.S) ? 1 : 0));
            bool anda = ent.sqrMagnitude > 0.01f;
            bool shift = Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift);
            correu = anda && shift && !cansado && folego > 0f;
            if (correu) { folego -= 24f * dt; cansadoT = 0f; if (folego <= 0f) { folego = 0f; cansado = true; } }
            else
            {
                cansadoT += dt;
                if (cansadoT > 0.6f) folego = Mathf.Min(100f, folego + 15f * dt);
                if (cansado && folego > 30f) cansado = false;
            }
            Encher(barraFolego, folego / 100f);
            barraFolego.color = cansado ? new Color(1f, 0.35f, 0.35f) : new Color(0.5f, 0.85f, 1f);

            float vel = correu ? 5.6f : 3.3f;
            var mov = jogador.TransformDirection(ent.normalized) * vel;
            if (cc.isGrounded && vy < 0f) vy = -2f;
            vy -= 20f * dt;
            mov.y = vy;
            cc.Move(mov * dt);

            // balanço da cabeça e passos
            if (anda && cc.isGrounded)
            {
                float antes = bob;
                bob += dt * (correu ? 13f : 8.5f);
                if (Mathf.Floor(antes / Mathf.PI) != Mathf.Floor(bob / Mathf.PI)) somJog.PlayOneShot(ITMPesadelo.Passo, correu ? 0.55f : 0.3f);
            }
            cam.localPosition = new Vector3(0f, 1.65f + Mathf.Sin(bob * 2f) * (anda ? 0.035f : 0f), 0f);

            // não deixa fugir para o escuro (longe da pista)
            int i = MaisProximo(jogador.position);
            var d = jogador.position - No(i); d.y = 0f;
            float lim = Largura(i) + 24f;
            if (d.magnitude > lim)
            {
                cc.Move(-d.normalized * (d.magnitude - lim + 0.05f));
                avisoForaT -= dt;
                if (avisoForaT <= 0f) { Mensagem("<size=40>Está demasiado escuro para ir por aí...</size>", 2f); avisoForaT = 4f; }
            }
            // caiu do mapa: volta à pista
            if (jogador.position.y < No(i).y - 30f) Teleportar(Chao(No(i)) + Vector3.up * 0.5f);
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
            if (acesa) bateria = Mathf.Max(0f, bateria - dt * (100f / 230f));
            // a acabar a bateria a luz treme
            float tremer = bateria < 15f && Random.value < 0.08f ? 0.2f : 1f;
            lanterna.enabled = acesa;
            lanterna.intensity = 2.6f * Mathf.Lerp(0.45f, 1f, bateria / 100f) * tremer;
            Encher(barraBateria, bateria / 100f);
            barraBateria.color = bateria < 20f ? new Color(1f, 0.35f, 0.35f) : new Color(1f, 0.85f, 0.3f);
            tBateria.text = "LANTERNA (F)  " + Mathf.CeilToInt(bateria) + "%";
        }

        // ------------------------------------------------------------ armários, bancada
        void Interagir(float dt)
        {
            string prompt = "";
            bool e = Input.GetKeyDown(KeyCode.E);
            if (Escondido)
            {
                prompt = "E — sair do armário";
                if (e) Sair();
                tPrompt.text = prompt;
                return;
            }
            ITMArmario perto = null; float dmin = 1.9f;
            foreach (var a in armarios)
            {
                var d = a.frente - jogador.position; d.y = 0f;
                if (d.magnitude < dmin) { dmin = d.magnitude; perto = a; }
            }
            var db = bancada - jogador.position; db.y = 0f;
            bool naBancada = db.magnitude < 3.2f;
            bool montar = false;
            if (perto != null)
            {
                prompt = "E — esconder-te no armário";
                if (e) { Esconder(perto); tPrompt.text = ""; return; }
            }
            else if (naBancada && !kartMontado)
            {
                if (pecasApanhadas < 5) prompt = "BANCADA: faltam " + (5 - pecasApanhadas) + " peças para montar o kart";
                else
                {
                    prompt = "SEGURA E — montar o KART PESADELO";
                    if (Input.GetKey(KeyCode.E)) { montar = true; montarT += dt; }
                }
            }
            else if (naBancada && kartMontado) prompt = "O KART PESADELO está montado. Agora é sobreviver!";
            if (!montar) montarT = Mathf.Max(0f, montarT - dt * 2f);
            fundoMontar.gameObject.SetActive(montarT > 0f && !kartMontado);
            Encher(barraMontar, montarT / 4f);
            if (montarT >= 4f && !kartMontado) Montar();
            tPrompt.text = prompt;
        }

        void Esconder(ITMArmario a)
        {
            Escondido = true;
            armarioAtual = a;
            rumoArmario = a.rumo;
            yaw = a.rumo;
            pitch = 0f;
            Teleportar(a.dentro);
            cc.enabled = false;
            ripas.gameObject.SetActive(true);
            somJog.PlayOneShot(ITMPesadelo.Porta, 0.8f);
            // se algum Paulo te viu a entrar, vai lá ter
            foreach (var ini in inimigos) ini.ViuAEsconder(jogador.position);
        }

        void Escondido_(float dt)
        {
            cam.localPosition = new Vector3(0f, 1.6f, 0f);
            folego = Mathf.Min(100f, folego + 20f * dt);
            Encher(barraFolego, folego / 100f);
        }

        void Sair()
        {
            Escondido = false;
            ripas.gameObject.SetActive(false);
            cc.enabled = true;
            Teleportar(armarioAtual != null ? armarioAtual.saida : jogador.position);
            armarioAtual = null;
            somJog.PlayOneShot(ITMPesadelo.Porta, 0.6f);
        }

        void Montar()
        {
            kartMontado = true;
            fundoMontar.gameObject.SetActive(false);
            bool novo = !ITMLoja.KartDesbloqueado(ITMPesadelo.ChaveKart);
            PlayerPrefs.SetInt("ITM_Comprado_K_" + ITMPesadelo.ChaveKart, 1);
            ITMProgresso.Marcar("pesadelo_kart");
            PlayerPrefs.Save();
            ITMSons.Fanfarra();
            Mensagem("<color=#FF2A4A>KART PESADELO MONTADO!</color>" + (novo ? "\n<size=34>já o podes escolher nas corridas</size>" : ""), 4f);
            AtualizarPecas();
        }

        void ApanharPecas()
        {
            foreach (var p in pecas)
            {
                if (p.apanhada || p.t == null) continue;
                var d = p.t.position - jogador.position; d.y = 0f;
                if (d.magnitude > 1.7f) continue;
                p.apanhada = true;
                p.t.gameObject.SetActive(false);
                if (p.pilha)
                {
                    bateria = Mathf.Min(100f, bateria + 40f);
                    Mensagem("<size=44><color=#7CFF8A>PILHA: +40% de bateria</color></size>", 2f);
                }
                else
                {
                    pecasApanhadas++;
                    Mensagem("<size=44><color=#FFD23F>" + p.nome + " (" + pecasApanhadas + "/5)</color>" + (pecasApanhadas == 5 && !kartMontado ? "\nleva-as à bancada!" : "") + "</size>", 2.5f);
                }
                ITMSons.Compra();
                AtualizarPecas();
            }
        }

        void AtualizarPecas()
        {
            string s = kartMontado ? "<color=#FF2A4A>KART PESADELO MONTADO ✔</color>" : "PEÇAS DO KART: " + pecasApanhadas + "/5";
            if (!kartMontado)
            {
                s += "\n<size=22>";
                foreach (var p in pecas) if (!p.pilha) s += (p.apanhada ? "<color=#7CFF8A>" : "<color=#888888>") + p.nome + "</color>  ";
                s += "</size>";
            }
            tPecas.text = s;
        }

        // ------------------------------------------------------------ perigo (vinheta vermelha + coração)
        void Perigo(float dt)
        {
            float d = float.MaxValue;
            foreach (var ini in inimigos) if (ini != null) d = Mathf.Min(d, Vector3.Distance(ini.transform.position, jogador.position));
            float k = Mathf.Clamp01((16f - d) / 12f);
            perigo.color = new Color(0.5f, 0f, 0f, k * 0.32f);
            if (k > 0.05f)
            {
                coracaoT -= dt;
                if (coracaoT <= 0f) { somCoracao.PlayOneShot(ITMPesadelo.Coracao, 0.4f + k * 0.6f); coracaoT = Mathf.Lerp(1.1f, 0.42f, k); }
            }
            somAmbiente.volume = Mathf.Lerp(0.45f, 0.75f, k);
        }

        // ------------------------------------------------------------ apanhado / vitória
        public void Apanhado(ITMPesadeloInimigo quem)
        {
            if (estado != Estado.Jogo) return;
            estado = Estado.Susto;
            StartCoroutine(Susto(quem));
        }

        IEnumerator Susto(ITMPesadeloInimigo quem)
        {
            tPrompt.text = "";
            ripas.gameObject.SetActive(false);
            fundoMontar.gameObject.SetActive(false);
            lanterna.enabled = true;
            lanterna.intensity = 3f;
            somAmbiente.Stop();
            somJog.PlayOneShot(ITMPesadelo.Grito, 1f);
            quem.Susto(cam);
            float t = 0f;
            var rot0 = cam.localRotation;
            while (t < 1.5f)
            {
                t += Time.deltaTime;
                camara.fieldOfView = Mathf.Lerp(70f, 42f, Mathf.Clamp01(t * 4f));
                cam.localRotation = rot0 * Quaternion.Euler(Random.Range(-3f, 3f), Random.Range(-3f, 3f), Random.Range(-4f, 4f));
                perigo.color = new Color(0.8f, 0f, 0f, 0.6f * Mathf.Abs(Mathf.Sin(t * 20f)));
                yield return null;
            }
            preto.color = Color.black;
            Fim(false);
        }

        void Vencer()
        {
            estado = Estado.Fim;
            foreach (var ini in inimigos) if (ini != null) ini.gameObject.SetActive(false);
            ITMSons.Fanfarra();
            Fim(true);
        }

        void Fim(bool venceu)
        {
            estado = Estado.Fim;
            Cursor.lockState = CursorLockMode.None;
            Cursor.visible = true;
            ripas.gameObject.SetActive(false);
            tPrompt.text = "";
            int moedas = venceu ? (Noite == 2 ? 600 : 300) : 40 * hora;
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
            }
            if (kartMontado) extra += "\n<color=#FF2A4A>KART PESADELO: desbloqueado</color>";
            else extra += "\n<size=28>peças do kart: " + pecasApanhadas + "/5</size>";
            ITMConquistas.Verificar();

            painelFim = Painel(venceu ? "6 AM!" : "APANHADO ÀS " + (hora == 0 ? 12 : hora) + " AM",
                (venceu ? "Sobreviveste à " + (Noite == 2 ? "6.ª noite" : "noite") + " na pizzaria." : "O " + (Noite == 2 ? "Paulo" : "Paulo Animatronic") + " encontrou-te...") +
                "\n\n<color=#FFD23F>+" + moedas + " moedas</color>" + extra, venceu ? ITMUI.Amarelo : new Color(1f, 0.25f, 0.3f));
            BotaoPainel(painelFim, "OUTRA VEZ", -240, -340, ITMUI.Laranja, () => ITMPesadelo.Comecar(Noite));
            BotaoPainel(painelFim, "MENU", 240, -340, ITMUI.Azul, ITMPesadelo.Sair);
        }

        // ------------------------------------------------------------ pausa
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

    // ---------------------------------------------------------------- os Paulos
    // Andam pela pista com "oportunidades de movimento" (como no FNAF): de x em x segundos tentam mover-se,
    // e cada hora são mais agressivos (vão mais vezes para onde estás). Se te veem, correm atrás de ti.
    // Também te ouvem a correr e veem a lanterna de mais longe. Dentro de um armário não te veem...
    // a não ser que te tenham visto a entrar.
    public class ITMPesadeloInimigo : MonoBehaviour
    {
        enum Estado { Parado, Patrulha, Investigar, Procurar, Perseguir, Susto }
        Estado estado = Estado.Parado;

        ITMPesadeloJogo jogo;
        CharacterController cc;
        Transform corpo;
        ITMRig rig;
        AudioSource som;
        bool golden;
        int idx, alvoNo, sentido = 1;
        float velPatrulha, velPerseguir, visao, tOport, intervalo, tPerdeu, tProcura, passoFase, vy, tPreso;
        Vector3 ultimoVisto, posAntes;
        bool viuEsconder;
        Vector3 desvio; float tDesvio;
        Quaternion pE, pD, bE, bD;
        // agressividade por hora (0..20): quanto maior, mais vezes se mexe e mais vezes vai na tua direção
        int[] agressividade;

        public static ITMPesadeloInimigo Criar(ITMPesadeloJogo jogo, int id, int no, bool golden)
        {
            var g = new GameObject(golden ? "Paulo Golden" : "Paulo Animatronic");
            var e = g.AddComponent<ITMPesadeloInimigo>();
            e.jogo = jogo;
            e.golden = golden;
            e.idx = no;
            e.alvoNo = no;
            g.transform.position = ITMPesadeloJogo.Chao(jogo.No(no)) + Vector3.up * 0.1f;
            e.cc = g.AddComponent<CharacterController>();
            e.cc.height = 2.2f; e.cc.radius = 0.45f; e.cc.center = new Vector3(0f, 1.1f, 0f); e.cc.stepOffset = 0.5f;

            // personagem em pé, com 2,3 m de altura
            var p = ITMElenco.Criar(id);
            p.transform.SetParent(g.transform, false);
            var b = new Bounds(); bool tem = false;
            foreach (var r in p.GetComponentsInChildren<Renderer>()) { if (!tem) { b = r.bounds; tem = true; } else b.Encapsulate(r.bounds); }
            float h = tem ? Mathf.Max(0.1f, b.size.y) : 1f;
            p.transform.localScale = Vector3.one * (2.3f / h);
            b = new Bounds(); tem = false;
            foreach (var r in p.GetComponentsInChildren<Renderer>()) { if (!tem) { b = r.bounds; tem = true; } else b.Encapsulate(r.bounds); }
            if (tem) p.transform.position += new Vector3(g.transform.position.x - b.center.x, g.transform.position.y - b.min.y, g.transform.position.z - b.center.z);
            e.corpo = p.transform;
            e.rig = p.GetComponent<ITMRig>();
            if (e.rig != null)
            {
                if (e.rig.pernaE) e.pE = e.rig.pernaE.localRotation;
                if (e.rig.pernaD) e.pD = e.rig.pernaD.localRotation;
                if (e.rig.bracoE) e.bE = e.rig.bracoE.localRotation;
                if (e.rig.bracoD) e.bD = e.rig.bracoD.localRotation;
            }
            // olhos a brilhar no escuro
            var olhos = new GameObject("Olhos").AddComponent<Light>();
            olhos.transform.SetParent(g.transform, false);
            olhos.transform.localPosition = new Vector3(0f, 2.05f, 0.45f);
            olhos.type = LightType.Point; olhos.range = 5f; olhos.intensity = 2.2f;
            olhos.color = golden ? new Color(1f, 0.8f, 0.2f) : new Color(1f, 0.1f, 0.1f);

            e.som = g.AddComponent<AudioSource>();
            e.som.spatialBlend = 1f; e.som.rolloffMode = AudioRolloffMode.Linear; e.som.minDistance = 2f; e.som.maxDistance = 32f;
            e.som.playOnAwake = false;

            bool sexta = ITMPesadelo.Noite == 2;
            e.velPatrulha = golden ? 2.9f : 2.3f;
            e.velPerseguir = golden ? 4.9f : 4.1f;
            e.visao = golden ? 19f : 15f;
            e.intervalo = golden ? 3.5f : 4.5f;
            e.agressividade = sexta ? (golden ? new[] { 8, 10, 12, 14, 16, 18, 20 } : new[] { 5, 7, 9, 11, 13, 15, 17 })
                                    : new[] { 3, 5, 7, 9, 11, 13, 15 };
            e.tOport = e.intervalo + Random.value * 2f + 4f;   // dá uns segundos ao início
            return e;
        }

        int Agress { get { return agressividade[Mathf.Clamp(jogo.Hora, 0, agressividade.Length - 1)]; } }

        public void ViuAEsconder(Vector3 p)
        {
            if (estado == Estado.Perseguir && Vector3.Distance(transform.position, p) < 9f) { viuEsconder = true; ultimoVisto = p; }
        }

        bool Ve()
        {
            if (jogo.Escondido) return false;
            Vector3 olho = transform.position + Vector3.up * 2f;
            Vector3 alvo = jogo.OlhosJogador;
            var d = alvo - olho;
            float dist = d.magnitude;
            float alcance = visao + (jogo.LanternaAcesa ? 7f : 0f);
            if (dist < 3f) return true;   // mesmo atrás, sente-te
            if (dist > alcance) return false;
            var fw = transform.forward; var dh = d; dh.y = 0f;
            if (Vector3.Angle(fw, dh) > 62f) return false;
            RaycastHit h;
            if (Physics.Raycast(olho, d / dist, out h, dist - 0.4f, ~0, QueryTriggerInteraction.Ignore))
            {
                // o próprio corpo e o do jogador não contam
                if (!h.transform.IsChildOf(transform) && h.collider.GetComponent<CharacterController>() == null) return false;
            }
            return true;
        }

        void Update()
        {
            if (jogo == null || !jogo.EmJogo || estado == Estado.Susto) return;
            float dt = Time.deltaTime;
            var pj = jogo.PosJogador;
            float dist = Dist(transform.position, pj);

            // apanhou?
            if (dist < 1.4f && (!jogo.Escondido || viuEsconder) && Mathf.Abs(transform.position.y - pj.y) < 2.5f)
            {
                jogo.Apanhado(this);
                return;
            }

            if (Ve())
            {
                if (estado != Estado.Perseguir && dist > 6f) jogo.Mensagem("<size=40><color=#FF5A5A>ELE VIU-TE! FOGE!</color></size>", 1.5f);
                estado = Estado.Perseguir;
                ultimoVisto = pj;
                tPerdeu = 0f;
            }
            else if (jogo.ACorrer && dist < 13f && estado != Estado.Perseguir)
            {
                // ouviu-te a correr
                estado = Estado.Investigar;
                ultimoVisto = pj;
            }

            switch (estado)
            {
                case Estado.Perseguir:
                    if (viuEsconder && jogo.Escondido) Ir(ultimoVisto, velPerseguir, dt);
                    else if (jogo.Escondido || !Ve())
                    {
                        tPerdeu += dt;
                        Ir(ultimoVisto, velPerseguir, dt);
                        if (tPerdeu > 1.2f) estado = Estado.Investigar;
                    }
                    else Ir(pj, velPerseguir, dt);
                    break;
                case Estado.Investigar:
                    viuEsconder = viuEsconder && jogo.Escondido;
                    if (Ir(ultimoVisto, velPatrulha * 1.35f, dt) < 1.6f) { estado = Estado.Procurar; tProcura = 3.5f; }
                    break;
                case Estado.Procurar:
                    tProcura -= dt;
                    transform.Rotate(0f, 90f * dt * (Mathf.Sin(tProcura * 1.7f) > 0 ? 1 : -1), 0f);
                    Animar(0f, dt);
                    if (tProcura <= 0f) { estado = Estado.Patrulha; idx = jogo.MaisProximo(transform.position); alvoNo = idx; }
                    break;
                case Estado.Patrulha:
                case Estado.Parado:
                    Oportunidade(dt);
                    if (estado == Estado.Patrulha) Patrulhar(dt); else Animar(0f, dt);
                    break;
            }
            Gravidade(dt);
        }

        void Oportunidade(float dt)
        {
            tOport -= dt;
            if (tOport > 0f) return;
            tOport = intervalo;
            if (Random.Range(0, 20) >= Agress) return;   // não se mexe desta vez
            int n = jogo.pontos.Length;
            float caca = 0.25f + 0.09f * jogo.Hora + (golden ? 0.1f : 0f);
            if (Random.value < caca) alvoNo = jogo.MaisProximo(jogo.PosJogador);
            else alvoNo = (idx + Random.Range(-n / 6, n / 6 + 1) + n) % n;
            int fw = ((alvoNo - idx) % n + n) % n;
            sentido = fw <= n / 2 ? 1 : -1;
            estado = Estado.Patrulha;
        }

        void Patrulhar(float dt)
        {
            int n = jogo.pontos.Length;
            var alvo = jogo.No(idx);
            if (Ir(alvo, velPatrulha, dt) < 2.5f)
            {
                if (idx == alvoNo) { estado = Estado.Parado; return; }
                idx = ((idx + sentido) % n + n) % n;
            }
        }

        // anda para "alvo"; devolve a distância que falta
        float Ir(Vector3 alvo, float vel, float dt)
        {
            var d = alvo - transform.position; d.y = 0f;
            float dist = d.magnitude;
            if (dist < 0.3f) { Animar(0f, dt); return dist; }
            var dir = d / dist;
            if (tDesvio > 0f) { tDesvio -= dt; dir = (dir + desvio).normalized; }
            var rot = Quaternion.LookRotation(dir);
            transform.rotation = Quaternion.RotateTowards(transform.rotation, rot, 300f * dt);
            cc.Move(dir * vel * dt);
            // preso numa parede: desvia para um lado durante um bocado
            float andou = Dist(transform.position, posAntes);
            posAntes = transform.position;
            if (andou < vel * dt * 0.25f) tPreso += dt; else tPreso = 0f;
            if (tPreso > 0.8f)
            {
                tPreso = 0f;
                desvio = Quaternion.Euler(0f, Random.value < 0.5f ? 80f : -80f, 0f) * dir;
                tDesvio = 1f;
                if (estado == Estado.Patrulha) idx = jogo.MaisProximo(transform.position);
            }
            Animar(vel, dt);
            return dist;
        }

        void Gravidade(float dt)
        {
            if (cc.isGrounded && vy < 0f) vy = -2f;
            vy -= 20f * dt;
            cc.Move(new Vector3(0f, vy * dt, 0f));
            if (transform.position.y < jogo.No(idx).y - 30f)
            {
                cc.enabled = false;
                transform.position = ITMPesadeloJogo.Chao(jogo.No(idx)) + Vector3.up * 0.2f;
                cc.enabled = true;
            }
        }

        // pernas e braços a balançar (passos metálicos que se ouvem ao longe)
        void Animar(float vel, float dt)
        {
            float antes = passoFase;
            passoFase += dt * vel * 2.2f;
            float a = vel > 0.1f ? Mathf.Sin(passoFase) * 32f : 0f;
            if (vel > 0.1f && Mathf.Floor(antes / Mathf.PI) != Mathf.Floor(passoFase / Mathf.PI)) som.PlayOneShot(ITMPesadelo.PassoMetal, vel > 3.5f ? 1f : 0.75f);
            if (rig == null || rig.plano) return;
            if (rig.pernaE) rig.pernaE.localRotation = pE * Quaternion.Euler(a, 0f, 0f);
            if (rig.pernaD) rig.pernaD.localRotation = pD * Quaternion.Euler(-a, 0f, 0f);
            // braços esticados para a frente, como um boneco avariado
            if (rig.bracoE) rig.bracoE.localRotation = bE * Quaternion.Euler(-70f - a * 0.4f, 0f, 0f);
            if (rig.bracoD) rig.bracoD.localRotation = bD * Quaternion.Euler(-70f + a * 0.4f, 0f, 0f);
        }

        // salta para a frente da câmara
        public void Susto(Transform cam)
        {
            estado = Estado.Susto;
            cc.enabled = false;
            var fw = cam.forward; fw.y = 0f;
            if (fw.sqrMagnitude < 0.01f) fw = cam.parent.forward;
            fw.Normalize();
            transform.position = cam.position + fw * 1.1f - Vector3.up * 1.95f;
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
