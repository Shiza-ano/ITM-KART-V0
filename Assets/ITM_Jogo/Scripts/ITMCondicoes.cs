using System.Collections;
using System.Collections.Generic;
using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;

namespace ITMJogo
{
    // REMAKE: CONDIÇÕES DA CORRIDA — clima (com aderência), hora do dia e modo espelho, escolhidos antes da corrida.
    //  Aderência (kart a 140 km/h): seco 100 %, chuva 80 % (poças tiram 10 km/h), neve 65 %, nevoeiro 100 % (vê-se ~40 m),
    //  vento 100 % (empurra de lado nas rajadas). "DO MAPA" usa o clima natural de cada mapa (Lapónia neve, Neo-Porto chuva...).
    public static class ITMCondicoes
    {
        public enum Clima { DoMapa, Seco, Chuva, Neve, Nevoeiro, Vento, AoCalhas }
        public enum Hora { DoMapa, Dia, PorDoSol, Noite }
        public static readonly string[] NomesClima = { "DO MAPA", "SECO", "CHUVA", "NEVE", "NEVOEIRO", "VENTO", "AO CALHAS" };
        public static readonly string[] NomesHora = { "DO MAPA", "DIA", "PÔR DO SOL", "NOITE" };

        public static Clima Escolhido
        {
            get { return (Clima)Mathf.Clamp(PlayerPrefs.GetInt("ITM_Clima", 0), 0, NomesClima.Length - 1); }
            set { PlayerPrefs.SetInt("ITM_Clima", (int)value); PlayerPrefs.Save(); }
        }
        public static Hora HoraEscolhida
        {
            get { return (Hora)Mathf.Clamp(PlayerPrefs.GetInt("ITM_Hora", 0), 0, NomesHora.Length - 1); }
            set { PlayerPrefs.SetInt("ITM_Hora", (int)value); PlayerPrefs.Save(); }
        }
        public static bool EspelhoEscolhido
        {
            get { return PlayerPrefs.GetInt("ITM_Espelho", 0) == 1; }
            set { PlayerPrefs.SetInt("ITM_Espelho", value ? 1 : 0); PlayerPrefs.Save(); }
        }

        // clima e hora naturais de cada mapa (quando se escolhe "DO MAPA")
        static readonly Dictionary<string, Clima> ClimaMapa = new Dictionary<string, Clima>
        {
            { "ITM_Natal", Clima.Neve }, { "ITM_Evereste", Clima.Neve }, { "ITM_Paulista", Clima.Chuva },
            { "ITM_Minhocao", Clima.Chuva }, { "ITM_LagoGelado", Clima.Neve },
        };
        static readonly Dictionary<string, Hora> HoraMapa = new Dictionary<string, Hora>
        {
            { "ITM_Paulista", Hora.Noite }, { "ITM_Liberdade", Hora.PorDoSol }, { "ITM_Pizzaria", Hora.Noite },
        };

        // valores desta corrida (já com "do mapa" e "ao calhas" resolvidos)
        public static Clima Atual { get; private set; }
        public static Hora HoraAtual { get; private set; }
        public static bool EspelhoAtual { get; private set; }

        public static float FatorAderencia
        {
            get
            {
                switch (Atual) { case Clima.Chuva: return 0.8f; case Clima.Neve: return 0.65f; default: return 1f; }
            }
        }

        // chamado pelo ITMConducao quando configura os karts (antes de a corrida começar)
        static int resolvidaEm = -1;
        public static void Resolver(string cena)
        {
            int h0 = SceneManager.GetActiveScene().handle;
            if (resolvidaEm == h0) return;   // uma vez por corrida ("ao calhas" não muda a meio)
            resolvidaEm = h0;
            bool online = ITMOnline.EmCorrida;   // online: todos iguais (seco, hora do mapa, sem espelho)
            var c = online ? Clima.Seco : Escolhido;
            if (c == Clima.AoCalhas) c = (Clima)Random.Range((int)Clima.Seco, (int)Clima.Vento + 1);
            if (c == Clima.DoMapa) { Clima n; c = ClimaMapa.TryGetValue(cena, out n) ? n : Clima.Seco; }
            Atual = c;
            var h = online ? Hora.DoMapa : HoraEscolhida;
            if (h == Hora.DoMapa) { Hora n; h = HoraMapa.TryGetValue(cena, out n) ? n : Hora.DoMapa; }
            HoraAtual = h;
            EspelhoAtual = !online && EspelhoEscolhido;
            KeyboardInput.Espelho = EspelhoAtual;
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Iniciar()
        {
            SceneManager.sceneLoaded += (s, m) => { KeyboardInput.Espelho = false; ITMCondicoesCena.Talvez(s); };
            ITMCondicoesCena.Talvez(SceneManager.GetActiveScene());
        }
    }

    // aplica as condições na cena de corrida (só se houver uma pista ITM)
    public class ITMCondicoesCena : MonoBehaviour
    {
        public static void Talvez(Scene s)
        {
            if (!s.name.StartsWith("ITM_")) return;
            var go = new GameObject("ITM_Condicoes");
            go.AddComponent<ITMCondicoesCena>();
        }

        ParticleSystem chuva, neve;
        Camera cam;
        Vector3 ventoDir;
        readonly List<Vector3> pocas = new List<Vector3>();
        readonly Dictionary<Rigidbody, float> pocaT = new Dictionary<Rigidbody, float>();
        ArcadeKart[] karts = new ArcadeKart[0];
        float procurar;

        IEnumerator Start()
        {
            if (GameObject.Find("ITM_Pista") == null) { Destroy(gameObject); yield break; }
            ITMCondicoes.Resolver(SceneManager.GetActiveScene().name);   // (o ITMConducao pode já ter resolvido)
            yield return null; yield return null;   // depois da luz própria do mapa (ITMLuz)
            yield return new WaitForSeconds(0.1f);
            AplicarHora(ITMCondicoes.HoraAtual);
            AplicarClima(ITMCondicoes.Atual);
            if (ITMCondicoes.EspelhoAtual)
            {
                RenderPipelineManager.beginCameraRendering += AntesCamara;
                RenderPipelineManager.endCameraRendering += DepoisCamara;
            }
        }

        void OnDestroy()
        {
            RenderPipelineManager.beginCameraRendering -= AntesCamara;
            RenderPipelineManager.endCameraRendering -= DepoisCamara;
            GL.invertCulling = false;
        }

        // ---------------------------------------------------------------- espelho (imagem ao contrário, direção trocada)
        static bool Espelhavel(Camera c) { return c != null && c.cameraType == CameraType.Game && c.targetTexture == null; }
        void AntesCamara(ScriptableRenderContext ctx, Camera c)
        {
            if (!Espelhavel(c)) return;
            c.ResetProjectionMatrix();
            c.projectionMatrix = c.projectionMatrix * Matrix4x4.Scale(new Vector3(-1f, 1f, 1f));
            GL.invertCulling = true;
        }
        void DepoisCamara(ScriptableRenderContext ctx, Camera c)
        {
            if (!Espelhavel(c)) return;
            GL.invertCulling = false;
            c.ResetProjectionMatrix();
        }

        // ---------------------------------------------------------------- hora do dia
        static Light Sol()
        {
            foreach (var l in FindObjectsByType<Light>(FindObjectsSortMode.None)) if (l.type == LightType.Directional) return l;
            return null;
        }

        void AplicarHora(ITMCondicoes.Hora h)
        {
            if (h == ITMCondicoes.Hora.DoMapa) return;
            // 22/12: a Pizzaria é dentro de casa: a hora do dia não lhe mexe na luz (ficava tudo azul-escuro); à noite só acende os faróis
            if (UnityEngine.SceneManagement.SceneManager.GetActiveScene().name.Contains("Pizzaria")) { if (h == ITMCondicoes.Hora.Noite) FarolDosKarts(); return; }
            ITMCeu.Criar(h);   // 21/12: o CÉU muda todo (cúpula nova de dia, pôr do sol ou noite com estrelas e lua), não só o brilho
            var sol = Sol();
            var sky = RenderSettings.skybox;
            switch (h)
            {
                case ITMCondicoes.Hora.Dia:
                    if (sol) { sol.color = new Color(1f, 0.96f, 0.88f); sol.intensity = 1.6f; sol.transform.rotation = Quaternion.Euler(50, -30, 0); }
                    RenderSettings.ambientLight = new Color(0.55f, 0.6f, 0.7f);
                    break;
                case ITMCondicoes.Hora.PorDoSol:
                    if (sol) { sol.color = new Color(1f, 0.58f, 0.3f); sol.intensity = 1.3f; sol.transform.rotation = Quaternion.Euler(9, -70, 0); }
                    RenderSettings.ambientLight = new Color(0.55f, 0.38f, 0.32f);
                    RenderSettings.fogColor = new Color(0.95f, 0.6f, 0.42f);
                    if (sky != null && sky.HasProperty("_Tint")) sky.SetColor("_Tint", new Color(1f, 0.7f, 0.55f));
                    break;
                case ITMCondicoes.Hora.Noite:
                    if (sol) { sol.color = new Color(0.55f, 0.65f, 1f); sol.intensity = 0.7f; sol.transform.rotation = Quaternion.Euler(35, 40, 0); }
                    RenderSettings.ambientMode = AmbientMode.Flat;
                    RenderSettings.ambientLight = new Color(0.27f, 0.31f, 0.48f);   // 21/12: noite de luar (antes não se via o cenário)
                    RenderSettings.fogColor = new Color(0.05f, 0.06f, 0.12f);
                    if (sky != null && sky.HasProperty("_Exposure")) sky.SetFloat("_Exposure", 0.12f);
                    FarolDosKarts();
                    break;
            }
        }

        // à noite cada kart leva um farol (luz à frente) para se ver a pista
        void FarolDosKarts()
        {
            foreach (var k in FindObjectsByType<ArcadeKart>(FindObjectsSortMode.None))
            {
                var g = new GameObject("ITM_Farol");
                g.transform.SetParent(k.transform, false);
                g.transform.localPosition = new Vector3(0, 0.8f, 1.2f);
                g.transform.localRotation = Quaternion.Euler(12, 0, 0);
                var l = g.AddComponent<Light>();
                l.type = LightType.Spot; l.range = 38f; l.spotAngle = 70f; l.intensity = 6f; l.color = new Color(1f, 0.95f, 0.82f);
                l.shadows = LightShadows.None;
            }
        }

        // ---------------------------------------------------------------- clima
        void AplicarClima(ITMCondicoes.Clima c)
        {
            cam = Camera.main;
            switch (c)
            {
                case ITMCondicoes.Clima.Chuva:
                    chuva = Particulas("ITM_Chuva", new Color(0.82f, 0.88f, 0.97f, 0.42f), 3200, 26f, new Vector3(0.03f, 1.1f, 0.03f), true);
                    Molhado(0.72f, 0.82f);
                    PorPocas(Longo() ? 48 : 18, false);
                    Nevoeiro(ITMCondicoes.HoraAtual == ITMCondicoes.Hora.Noite ? new Color(0.07f, 0.08f, 0.13f) : new Color(0.55f, 0.6f, 0.68f), 40f, 420f);
                    { var sl = Sol(); ITMCeu.Chuva(ITMCondicoes.HoraAtual == ITMCondicoes.Hora.Noite || (sl != null && sl.intensity < 1.2f)); if (sl != null && sl.intensity > 1.3f) { sl.intensity *= 0.6f; sl.color = Color.Lerp(sl.color, new Color(0.8f, 0.86f, 0.95f), 0.7f); } }
                    break;
                case ITMCondicoes.Clima.Neve:
                    PorPocas(Longo() ? 60 : 22, true);   // 22/12: manchas de neve na estrada (pedido do Augusto)
                    neve = Particulas("ITM_Neve", new Color(1f, 1f, 1f, 0.95f), 3000, 3.4f, new Vector3(0.16f, 0.12f, 0.12f), false);
                    Molhado(0.35f, 1.15f);
                    ITMNeveMapa.Aplicar();   // REMAKE: o mapa inteiro fica com neve
                    Nevoeiro(ITMCondicoes.HoraAtual == ITMCondicoes.Hora.Noite ? new Color(0.12f, 0.14f, 0.2f) : new Color(0.82f, 0.86f, 0.92f), 30f, 320f);
                    break;
                case ITMCondicoes.Clima.Nevoeiro:
                    Nevoeiro(new Color(0.7f, 0.72f, 0.76f), 6f, 46f);
                    break;
                case ITMCondicoes.Clima.Vento:
                    float a = Random.Range(0f, 360f) * Mathf.Deg2Rad;
                    ventoDir = new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a));
                    break;
            }
        }

        static void Nevoeiro(Color cor, float ini, float fim)
        {
            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogColor = cor;
            RenderSettings.fogStartDistance = ini;
            RenderSettings.fogEndDistance = fim;
        }

        // estrada molhada (brilha) ou com neve (mais clara)
        static void Molhado(float liso, float claro)
        {
            var feitos = new HashSet<Material>();
            var pista = GameObject.Find("ITM_Pista");
            if (pista == null) return;
            foreach (var r in pista.GetComponentsInChildren<MeshRenderer>())
            {
                if (!r.name.StartsWith("Estrada")) continue;
                var m = r.material;
                if (feitos.Contains(m)) continue;
                feitos.Add(m);
                if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", liso);
                if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", m.GetColor("_BaseColor") * claro);
            }
        }

        // 21/12 (noite): a chuva e a neve não apareciam — o Unity recusa velocidades com modos diferentes em x/y/z
        // ("Particle Velocity curves must all be in the same mode", 999+ erros). Agora os 3 eixos usam dois valores,
        // o material é transparente (antes era opaco) e a neve usa a partícula redonda e suave do fim de corrida.
        ParticleSystem Particulas(string nome, Color cor, int max, float vel, Vector3 tam, bool riscos)
        {
            var g = new GameObject(nome);
            if (cam != null) g.transform.position = cam.transform.position + Vector3.up * 14f;
            var ps = g.AddComponent<ParticleSystem>();
            ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            var r = g.GetComponent<ParticleSystemRenderer>();
            var mat = new Material(ITMFimCorrida.MatParticula());
            if (riscos) mat.mainTexture = TexRisco();
            if (mat.HasProperty("_BaseMap")) mat.SetTexture("_BaseMap", mat.mainTexture);
            if (mat.HasProperty("_BaseColor")) mat.SetColor("_BaseColor", cor);
            mat.color = cor;
            r.sharedMaterial = mat;
            r.renderMode = riscos ? ParticleSystemRenderMode.Stretch : ParticleSystemRenderMode.Billboard;
            if (riscos) { r.velocityScale = 0.05f; r.lengthScale = 2f; r.maxParticleSize = 0.35f; } else r.maxParticleSize = 0.03f;   // perto da câmara não tapam o ecrã
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false;
            var main = ps.main;
            main.maxParticles = max; main.startLifetime = riscos ? 1.2f : 7f; main.startSpeed = 0f;
            main.startSize = riscos ? new ParticleSystem.MinMaxCurve(0.022f, 0.04f) : new ParticleSystem.MinMaxCurve(tam.x * 0.6f, tam.x * 1.5f);
            main.startColor = cor; main.simulationSpace = ParticleSystemSimulationSpace.World; main.gravityModifier = 0f;
            main.prewarm = false;
            var em = ps.emission; em.rateOverTime = max / main.startLifetime.constant;
            var sh = ps.shape; sh.shapeType = ParticleSystemShapeType.Box; sh.scale = riscos ? new Vector3(55f, 1f, 55f) : new Vector3(70f, 1f, 70f);
            var v = ps.velocityOverLifetime; v.enabled = true; v.space = ParticleSystemSimulationSpace.World;
            float lado = riscos ? 1f : 0.8f;
            v.x = new ParticleSystem.MinMaxCurve(-lado, lado);
            v.y = new ParticleSystem.MinMaxCurve(-vel * 1.1f, -vel * 0.9f);
            v.z = new ParticleSystem.MinMaxCurve(-lado, lado);
            if (!riscos)
            {
                var nz = ps.noise; nz.enabled = true; nz.strength = 0.6f; nz.frequency = 0.35f; nz.scrollSpeed = 0.3f;
                var rot = ps.rotationOverLifetime; rot.enabled = true; rot.z = new ParticleSystem.MinMaxCurve(-1f, 1f);
            }
            ps.Play();
            return ps;
        }

        static Texture2D texRisco;
        static Texture2D TexRisco()   // gota de chuva: fina, mais forte no meio, a desvanecer nas pontas
        {
            if (texRisco != null) return texRisco;
            const int w = 8, h = 64; texRisco = new Texture2D(w, h, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
            for (int y = 0; y < h; y++) for (int x = 0; x < w; x++)
            {
                float dx = 1f - Mathf.Abs((x + 0.5f) / w * 2f - 1f), dy = Mathf.Sin((y + 0.5f) / h * Mathf.PI);
                texRisco.SetPixel(x, y, new Color(1, 1, 1, Mathf.Clamp01(dx * dx * dy)));
            }
            texRisco.Apply();
            return texRisco;
        }

        // poças: pontos ao calhas no meio da estrada; passar por cima tira 10 km/h (2,8 m/s) uma vez por poça
        // 22/12: na chuva são poças, na neve são manchas de neve calcada; em cima delas o kart fica com menos 45 % de aderência
        // durante 0,8 s (além dos 10 km/h). O Trenó, o Rabelo e a Coroa LENDA passam por cima sem perder nada.
        static bool Longo() { string c = SceneManager.GetActiveScene().name; foreach (var m in ITMMapas.Lista) if (m.cena == c) return m.ab; return false; }
        void PorPocas(int n, bool gelo)
        {
            var pista = GameObject.Find("ITM_Pista");
            if (pista == null) return;
            var cands = new List<Vector3>();
            // 22/12: lê a malha do COLISOR: a do MeshFilter vem junta pelo "static batching" e não se deixa ler (não nascia nenhuma poça nem mancha)
            foreach (var mf in pista.GetComponentsInChildren<MeshCollider>())
            {
                if (!mf.name.StartsWith("Estrada") || mf.sharedMesh == null || !mf.sharedMesh.isReadable) continue;
                var v = mf.sharedMesh.vertices;
                for (int k = 0; k + 1 < v.Length; k += 4 * 9)
                    cands.Add(mf.transform.TransformPoint((v[k] + v[k + 1]) * 0.5f));
            }
            if (cands.Count < 10) return;
            // 21/12: poças de recorte irregular e transparentes, coladas à inclinação da estrada (eram elipses pretas opacas)
            var mat = new Material(Shader.Find("Universal Render Pipeline/Lit") ?? Shader.Find("Standard"));
            mat.mainTexture = ITMTransparencia.TexPoca(); if (mat.HasProperty("_BaseMap")) mat.SetTexture("_BaseMap", mat.mainTexture);
            mat.color = gelo ? new Color(0.95f, 0.98f, 1f, 0.93f) : new Color(0.20f, 0.25f, 0.32f, 0.62f); if (mat.HasProperty("_BaseColor")) mat.SetColor("_BaseColor", mat.color);
            ITMTransparencia.Por(mat);
            if (mat.HasProperty("_Smoothness")) mat.SetFloat("_Smoothness", gelo ? 0.35f : 0.95f);
            for (int i = 0; i < n; i++)
            {
                var p = cands[(int)((i + 0.5f) / n * cands.Count + Random.Range(-3, 4) + cands.Count) % cands.Count];
                p += new Vector3(Random.Range(-2.5f, 2.5f), 0.03f, Random.Range(-2.5f, 2.5f));
                var g = GameObject.CreatePrimitive(PrimitiveType.Quad);
                g.name = "ITM_Poca";
                Destroy(g.GetComponent<Collider>());
                RaycastHit hp; Vector3 nn = Vector3.up;
                if (Physics.Raycast(p + Vector3.up * 2f, Vector3.down, out hp, 5f, ~(1 << 2), QueryTriggerInteraction.Ignore)) { nn = hp.normal; p = hp.point + nn * 0.03f; }
                g.transform.position = p;
                g.transform.rotation = Quaternion.LookRotation(-nn, Quaternion.Euler(0, Random.Range(0f, 360f), 0) * Vector3.forward);
                g.transform.localScale = gelo ? new Vector3(Random.Range(4.5f, 7f), Random.Range(3.5f, 5.5f), 1f) : new Vector3(Random.Range(3.4f, 5.6f), Random.Range(2.8f, 4.4f), 1f);
                g.GetComponent<MeshRenderer>().sharedMaterial = mat;
                if (gelo)   // segunda camada, mais pequena e alta: dá espessura à neve
                {
                    var g2 = Instantiate(g, g.transform.parent); g2.transform.position = p + nn * 0.05f; g2.transform.localScale *= 0.68f; g2.transform.Rotate(0, 0, 70f, Space.Self);
                }
                pocas.Add(p);
            }
        }

        void FixedUpdate()
        {
            procurar -= Time.fixedDeltaTime;
            if (procurar <= 0f) { karts = FindObjectsByType<ArcadeKart>(FindObjectsSortMode.None); procurar = 2f; }
            if (ITMCondicoes.Atual == ITMCondicoes.Clima.Vento)
            {
                // rajadas: até 2,5 m/s² de lado, a subir e descer em ~6 s
                float raj = Mathf.Max(0f, Mathf.Sin(Time.time * 1.05f) * 0.7f + Mathf.Sin(Time.time * 0.37f + 1.3f) * 0.5f);
                foreach (var k in karts)
                {
                    if (k == null) continue;
                    var rb = k.GetComponent<Rigidbody>();
                    if (rb != null) rb.AddForce(ventoDir * 2.5f * raj, ForceMode.Acceleration);
                }
            }
            if (pocas.Count > 0)
            {
                foreach (var k in karts)
                {
                    if (k == null) continue;
                    var rb = k.GetComponent<Rigidbody>();
                    if (rb == null) continue;
                    float t;
                    if (pocaT.TryGetValue(rb, out t) && Time.time - t < 1.2f) continue;
                    foreach (var p in pocas)
                    {
                        var d = rb.position - p; d.y = 0f;
                        if (d.sqrMagnitude > (ITMCondicoes.Atual == ITMCondicoes.Clima.Neve ? 7f : 4.8f)) continue;
                        var vel = rb.linearVelocity;
                        float s = vel.magnitude;
                        if (s > 3f) rb.linearVelocity = vel * ((s - 2.8f) / s);
                        pocaT[rb] = Time.time;
                        if (k.baseStats.Grip < 0.93f)   // quem tem um LENDA "sem clima" fica com a aderência inteira e não derrapa
                            k.AddPowerup(new ArcadeKart.StatPowerup { PowerUpID = "ITM_Mancha", MaxTime = 0.8f, modifiers = new ArcadeKart.Stats { Grip = -0.45f * k.baseStats.Grip } });
                        break;
                    }
                }
            }
        }

        void LateUpdate()
        {
            // a chuva e a neve seguem a câmara SEM serem filhas dela: a câmara da apresentação do início é destruída e
            // levava a chuva com ela (era por isso que nunca chovia). Só a posição e o rumo (yaw), nunca a inclinação.
            var c = Camera.main;
            if (c == null) return;
            cam = c;
            var fr = c.transform.forward; fr.y = 0f; if (fr.sqrMagnitude < 0.01f) fr = Vector3.forward; fr.Normalize();
            if (chuva != null) { chuva.transform.position = c.transform.position + Vector3.up * 16f + fr * 14f; chuva.transform.rotation = Quaternion.LookRotation(fr); }
            if (neve != null) { neve.transform.position = c.transform.position + Vector3.up * 12f + fr * 18f; neve.transform.rotation = Quaternion.LookRotation(fr); }
        }
    }

    // 21/12: CÉU POR HORA — uma cúpula gigante (raio 900 m) que segue a câmara, com o gradiente do céu pintado numa textura:
    //   DIA azul-claro com nuvens · PÔR DO SOL laranja/rosa com o sol grande no horizonte · NOITE azul-escuro com estrelas e lua.
    // Substitui o skybox do mapa e o nevoeiro fica com a cor do horizonte (o cenário ao longe "funde" com o céu).
    public class ITMCeu : MonoBehaviour
    {
        Transform cam;
        public static bool Pintado(string nome, Color horizonte)
        {
            var t = Resources.Load<Texture2D>("ITM_Teste/ceu_" + nome); var sh = Shader.Find("Skybox/Panoramic");
            if (t == null || sh == null) return false;
            var m = new Material(sh) { name = "ITM_CeuHora" }; m.SetTexture("_MainTex", t); m.SetFloat("_Mapping", 1f); m.SetFloat("_ImageType", 0f); m.SetFloat("_Exposure", 1f);
            RenderSettings.skybox = m; RenderSettings.fog = true; RenderSettings.fogColor = horizonte;
            foreach (var c in Camera.allCameras) if (c.targetTexture == null) c.clearFlags = CameraClearFlags.Skybox;
            foreach (var tr in Object.FindObjectsByType<Transform>(FindObjectsSortMode.None)) if (tr != null && tr.name == "Clouds") tr.gameObject.SetActive(false);
            foreach (var l in Object.FindObjectsByType<Light>(FindObjectsSortMode.None)) if (l.type == LightType.Directional) foreach (var r in l.GetComponentsInChildren<Renderer>()) r.enabled = false;   // o sol-bola do Karting
            return true;
        }
        // chuva: céu tapado (nos mapas com céu próprio fica o deles)
        public static void Chuva(bool noite)
        {
            string cena = SceneManager.GetActiveScene().name;
            foreach (var n in new[] { "Espectro", "Galactico", "Reentrada", "Autodestruicao", "CavesGaia", "Pizzaria", "Mecha" }) if (cena.Contains(n)) return;
            Pintado(noite ? "chuvanoite" : "chuva", RenderSettings.fogColor);
        }
        public static void Criar(ITMCondicoes.Hora h)
        {
            var velho = GameObject.Find("ITM_Ceu"); if (velho != null) Destroy(velho);
            // mapas com céu próprio (espaço, dimensão do Espectro, grutas e templo): a cúpula não entra
            string cena = SceneManager.GetActiveScene().name;
            foreach (var n in new[] { "Espectro", "Galactico", "Reentrada", "Autodestruicao", "CavesGaia" })
                if (cena.Contains(n)) return;
            // 21/12 (noite): céus pintados a sério (Ferramentas/remake/ceus.py HORAS); a cúpula antiga fica só se faltarem
            if (Pintado(h == ITMCondicoes.Hora.PorDoSol ? "tarde" : h == ITMCondicoes.Hora.Noite ? "noite" : "dia",
                        h == ITMCondicoes.Hora.PorDoSol ? new Color(0.98f, 0.66f, 0.42f) : h == ITMCondicoes.Hora.Noite ? new Color(0.2f, 0.26f, 0.46f) : new Color(0.8f, 0.9f, 0.98f))) return;
            Color topo, meio, horiz; bool estrelas = h == ITMCondicoes.Hora.Noite, nuvens = h == ITMCondicoes.Hora.Dia;
            switch (h)
            {
                case ITMCondicoes.Hora.PorDoSol: topo = new Color(0.18f, 0.2f, 0.48f); meio = new Color(0.86f, 0.42f, 0.46f); horiz = new Color(1f, 0.64f, 0.32f); break;
                case ITMCondicoes.Hora.Noite: topo = new Color(0.01f, 0.02f, 0.07f); meio = new Color(0.04f, 0.06f, 0.16f); horiz = new Color(0.1f, 0.13f, 0.28f); break;
                default: topo = new Color(0.16f, 0.45f, 0.92f); meio = new Color(0.42f, 0.7f, 1f); horiz = new Color(0.8f, 0.9f, 1f); break;
            }
            // textura: v=0 em baixo, v=1 em cima (UV da esfera do Unity)
            const int W = 512, H = 256;
            var tx = new Texture2D(W, H, TextureFormat.RGBA32, false); tx.wrapMode = TextureWrapMode.Clamp;
            var px = new Color[W * H]; var rnd = new System.Random(7);
            for (int y = 0; y < H; y++)
            {
                float v = y / (float)(H - 1);                 // 0,5 = horizonte
                float alt = Mathf.Clamp01((v - 0.5f) * 2f);
                Color c = v < 0.5f ? horiz * 0.85f : (alt < 0.25f ? Color.Lerp(horiz, meio, alt / 0.25f) : Color.Lerp(meio, topo, Mathf.Pow((alt - 0.25f) / 0.75f, 0.8f)));
                c.a = 1f;
                for (int x = 0; x < W; x++) px[y * W + x] = c;
            }
            if (estrelas)
                for (int k = 0; k < 900; k++)
                {
                    int x = rnd.Next(W), y = H / 2 + 8 + rnd.Next(H / 2 - 8); float b = 0.5f + (float)rnd.NextDouble() * 0.5f;
                    px[y * W + x] = new Color(b, b, Mathf.Min(1f, b + 0.1f), 1f);
                }
            tx.SetPixels(px); tx.Apply();

            var raiz = new GameObject("ITM_Ceu");
            var ceu = raiz.AddComponent<ITMCeu>();
            var esf = GameObject.CreatePrimitive(PrimitiveType.Sphere); Destroy(esf.GetComponent<Collider>());
            esf.name = "Cupula"; esf.transform.SetParent(raiz.transform, false); esf.transform.localScale = Vector3.one * 1800f;
            var mf = esf.GetComponent<MeshFilter>(); var m = Instantiate(mf.sharedMesh);
            var tri = m.triangles; for (int i = 0; i < tri.Length; i += 3) { int t0 = tri[i]; tri[i] = tri[i + 1]; tri[i + 1] = t0; } m.triangles = tri;   // virada para dentro
            mf.sharedMesh = m;
            var mat = new Material(Shader.Find("Universal Render Pipeline/Unlit") ?? Shader.Find("Sprites/Default"));
            mat.mainTexture = tx; if (mat.HasProperty("_BaseMap")) mat.SetTexture("_BaseMap", tx);
            mat.renderQueue = 1000;
            var r = esf.GetComponent<Renderer>(); r.sharedMaterial = mat; r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false;

            // sol / lua
            Color cs = h == ITMCondicoes.Hora.Noite ? new Color(0.92f, 0.94f, 1f) : h == ITMCondicoes.Hora.PorDoSol ? new Color(1f, 0.55f, 0.25f) : new Color(1f, 0.97f, 0.8f);
            var sol = GameObject.CreatePrimitive(PrimitiveType.Sphere); Destroy(sol.GetComponent<Collider>());
            sol.name = "SolLua"; sol.transform.SetParent(raiz.transform, false);
            var dir = h == ITMCondicoes.Hora.PorDoSol ? Quaternion.Euler(-6, 110, 0) * Vector3.forward : h == ITMCondicoes.Hora.Noite ? Quaternion.Euler(-35, -140, 0) * Vector3.forward : Quaternion.Euler(-50, 150, 0) * Vector3.forward;
            sol.transform.localPosition = dir * 820f; sol.transform.localScale = Vector3.one * (h == ITMCondicoes.Hora.PorDoSol ? 110f : 70f);
            var ms = new Material(mat.shader); ms.color = cs; if (ms.HasProperty("_BaseColor")) ms.SetColor("_BaseColor", cs); ms.renderQueue = 1001;
            var rs = sol.GetComponent<Renderer>(); rs.sharedMaterial = ms; rs.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;

            // nuvens de dia: tufos brancos achatados à volta
            if (nuvens)
            {
                var mn = new Material(mat.shader); var cn = new Color(1f, 1f, 1f); mn.color = cn; if (mn.HasProperty("_BaseColor")) mn.SetColor("_BaseColor", cn); mn.renderQueue = 1002;
                for (int k = 0; k < 14; k++)
                {
                    float a = k / 14f * 360f + (float)rnd.NextDouble() * 15f, el = 8f + (float)rnd.NextDouble() * 18f;
                    var centro = Quaternion.Euler(-el, a, 0) * Vector3.forward * 700f;
                    for (int j = 0; j < 4; j++)
                    {
                        var n = GameObject.CreatePrimitive(PrimitiveType.Sphere); Destroy(n.GetComponent<Collider>());
                        n.transform.SetParent(raiz.transform, false);
                        n.transform.localPosition = centro + Quaternion.Euler(0, a, 0) * new Vector3((j - 1.5f) * 34f, (float)rnd.NextDouble() * 12f, 0);
                        n.transform.localScale = new Vector3(70f + (float)rnd.NextDouble() * 40f, 26f + (float)rnd.NextDouble() * 14f, 40f);
                        n.transform.localRotation = Quaternion.Euler(0, a, 0);
                        var rn = n.GetComponent<Renderer>(); rn.sharedMaterial = mn; rn.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                    }
                }
            }

            RenderSettings.skybox = null;
            RenderSettings.fog = true; RenderSettings.fogColor = horiz;
            if (RenderSettings.fogMode == FogMode.Linear) RenderSettings.fogEndDistance = Mathf.Max(RenderSettings.fogEndDistance, 450f);
            foreach (var c in Camera.allCameras) { c.clearFlags = CameraClearFlags.SolidColor; c.backgroundColor = horiz; c.farClipPlane = Mathf.Max(c.farClipPlane, 1000f); }
        }

        void LateUpdate()
        {
            if (cam == null) { var c = Camera.main; if (c == null) return; cam = c.transform; }
            transform.position = cam.position;
        }
    }
}
