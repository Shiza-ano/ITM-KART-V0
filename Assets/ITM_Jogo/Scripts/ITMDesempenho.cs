using System.Reflection;
using UnityEngine;
using UnityEngine.Rendering;

namespace ITMJogo
{
    // v0.6.4 otimização geral nas corridas (o tester apanhava quebras de frames, sobretudo no Submerso e no Natal):
    //  - a câmara só desenha até onde o nevoeiro deixa ver (+40 m);
    //  - sombras só até 70 m (antes as milhares de peças dos mapas faziam sombra até longe);
    //  - no fim da corrida repõe a distância das sombras do projeto (para não estragar o ficheiro do URP).
    public class ITMDesempenho : MonoBehaviour
    {
        static PropertyInfo propEscala;
        static Object asset;

        public static float Distancia(float atual)
        {
            if (!RenderSettings.fog || RenderSettings.fogMode != FogMode.Linear) return atual;
            float fim = RenderSettings.fogEndDistance;
            if (fim < 50f) return atual;
            return Mathf.Min(atual, fim + 40f);
        }

        public static void Ligar(GameObject g)
        {
            if (g.GetComponent<ITMDesempenho>() == null) g.AddComponent<ITMDesempenho>();
        }

        void Start()
        {
            var cam = Camera.main;
            if (cam != null) cam.farClipPlane = Distancia(cam.farClipPlane);
            // V2.1q (testers: lag nos TÚNEIS da Arena e do Galactic, no Rio...): as luzes pequenas (candeeiros, néons, túneis)
            // deixam de fazer sombras — cada luz com sombra voltava a desenhar a cena toda à volta dela. Só o sol faz sombras.
            foreach (var l in FindObjectsByType<Light>(FindObjectsSortMode.None))
                if (l.type != LightType.Directional) l.shadows = LightShadows.None;
            // v0.6.5: terreno (Natal, Submerso, Colégio...) desenhado pela placa gráfica em vez do processador,
            // sem sombras próprias e com menos detalhe ao longe — a grande velocidade o terreno recalculava os pedaços
            foreach (var t in FindObjectsByType<Terrain>(FindObjectsSortMode.InstanceID))
            {
                // V2.1r (terreno INVISÍVEL no .exe): o "instanced" só era ligado aqui, em jogo, e a build cortava essas
                // variantes do shader do terreno. Fica como vem na cena; se o material não servir, põe um Terrain/Lit novo.
                if (t.materialTemplate == null || t.materialTemplate.shader == null || !t.materialTemplate.shader.isSupported)
                {
                    var sh = Shader.Find("Universal Render Pipeline/Terrain/Lit");
                    if (sh != null) t.materialTemplate = new Material(sh);
                }
                // v0.9u: menos agressivo (com 8 de erro e o "basemap" a 150 m as paisagens ficavam desfocadas e a mudar de
                // forma ao longe — era a queixa de "o cenário não renderiza como antes")
                t.heightmapPixelError = Mathf.Clamp(t.heightmapPixelError, 1f, 3f);
                t.basemapDistance = Mathf.Max(t.basemapDistance, 650f);
                t.shadowCastingMode = ShadowCastingMode.Off;
            }
            // depois de um pico, o Unity tentava "apanhar" a física com até 16 passos seguidos (ainda mais lag)
            // V2.1s (ecrã "poluído" em cima): do HUD antigo do Karting fica só o tempo da volta atual; a lista das voltas
            // feitas e a "melhor volta" (que repetiam tempos por baixo do cartão do boss) desaparecem
            foreach (var td in FindObjectsByType<KartGame.Track.TimeDisplay>(FindObjectsInactive.Include, FindObjectsSortMode.None))
            {
                if (td.finishedLapsParent != null) td.finishedLapsParent.gameObject.SetActive(false);
                if (td.bestLapText != null) td.bestLapText.gameObject.SetActive(false);
            }
            Time.maximumDeltaTime = 0.1f;
            Physics.reuseCollisionCallbacks = true;
            gcAntes = System.GC.CollectionCount(0);
            ITMLuz.Ligar();   // v0.9p luz, cor e sombra de contacto dos karts
            var nuv = GameObject.Find("Clouds");   // v0.9u: nuvens que a câmara atravessa nas descidas A-B (manchas cor-de-rosa no ecrã)
            if (nuv != null && nuv.GetComponent<ITMNuvensLonge>() == null) nuv.AddComponent<ITMNuvensLonge>();
            // v0.7.1: sem resolução dinâmica nem sombras cortadas (o jogo ficava desfocado/"morto"); se alguma versão
            // antiga deixou o URP a menos de 100 %, repõe a escala a 1
            asset = GraphicsSettings.currentRenderPipeline;
            if (asset == null) return;
            propEscala = asset.GetType().GetProperty("renderScale", BindingFlags.Instance | BindingFlags.Public);
            ITMGraficos.Aplicar();   // V2.1r: a escala/sombras vêm agora do nível de GRÁFICOS das opções (ALTO = 100 %, como antes)
        }

        // ------------------------------------------------------------ registo de picos de lag (v0.6.5)
        // Guarda cada frame com mais de 50 ms (quando, a que velocidade, se estava a derrapar, se o "lixo" da memória
        // foi limpo nesse frame). F3 mostra/esconde o resumo no ecrã. No fim grava em ITM_lag_<mapa>.txt
        // (pasta persistentDataPath do Unity) para o tester mandar.
        const float Pico = 0.05f;
        readonly System.Text.StringBuilder registo = new System.Text.StringBuilder();
        int frames, picos, picosGC, gcAntes;
        float tempo, pior;
        bool mostrar;
        float agora;

        // V2.1 (testers: "desce para 30 fps quando tenho gente à minha frente"): cada kart com piloto tem dezenas de peças e
        // todas desenhavam sombra. Os karts dos OUTROS a mais de 25 m deixam de fazer sombra (de perto não se nota a
        // diferença e a sombra de contacto do ITMLuz continua). Revisto 4 vezes por segundo.
        readonly System.Collections.Generic.Dictionary<KartGame.KartSystems.ArcadeKart, Renderer[]> pecasKart =
            new System.Collections.Generic.Dictionary<KartGame.KartSystems.ArcadeKart, Renderer[]>();
        readonly System.Collections.Generic.Dictionary<KartGame.KartSystems.ArcadeKart, bool> sombraKart =
            new System.Collections.Generic.Dictionary<KartGame.KartSystems.ArcadeKart, bool>();
        readonly System.Collections.Generic.Dictionary<Renderer, ShadowCastingMode> sombraOriginal =
            new System.Collections.Generic.Dictionary<Renderer, ShadowCastingMode>();
        // 21/12 (noite): metade dos ~4000 lotes por imagem eram as peças pequeninas dos 5 karts (parafusos, botões, dedos), cada
        // uma desenhada também para as sombras. Peças com menos de 22 cm não fazem sombra; ao longe nem se desenham.
        class PecaK { public Renderer r; public float t; }
        readonly System.Collections.Generic.Dictionary<KartGame.KartSystems.ArcadeKart, PecaK[]> miudas = new System.Collections.Generic.Dictionary<KartGame.KartSystems.ArcadeKart, PecaK[]>();
        void Pequenas(KartGame.KartSystems.ArcadeKart k, Vector3 cam, bool refazer)
        {
            PecaK[] ps;
            if (refazer || !miudas.TryGetValue(k, out ps))
            {
                var l = new System.Collections.Generic.List<PecaK>();
                foreach (var r in k.GetComponentsInChildren<MeshRenderer>(true))
                {
                    var b = r.bounds.size; float t = Mathf.Max(b.x, Mathf.Max(b.y, b.z)); if (t > 0.45f || t <= 0f) continue;
                    if (t < 0.22f) r.shadowCastingMode = ShadowCastingMode.Off;
                    l.Add(new PecaK { r = r, t = t });
                }
                miudas[k] = ps = l.ToArray();
            }
            float d = (k.transform.position - cam).magnitude;
            float corte = d < 14f ? 0f : d < 30f ? 0.09f : d < 55f ? 0.2f : 0.45f;   // a 30 m uma peça de 9 cm tem 2 píxeis
            foreach (var p in ps) if (p.r != null) { bool fora = p.t < corte; if (p.r.forceRenderingOff != fora) p.r.forceRenderingOff = fora; }
        }

        float sombrasT, refazerT;
        void SombrasKarts()
        {
            if (Time.unscaledTime < sombrasT) return;
            sombrasT = Time.unscaledTime + 0.25f;
            var cam = Camera.main; if (cam == null) return;
            bool refazer = Time.unscaledTime > refazerT;   // os modelos (piloto, kart) entram depois: volta a ler as peças
            if (refazer) { refazerT = Time.unscaledTime + 3f; pecasKart.Clear(); sombraKart.Clear(); }
            foreach (var k in FindObjectsByType<KartGame.KartSystems.ArcadeKart>(FindObjectsSortMode.None))
            {
                if (k != null) Pequenas(k, cam.transform.position, refazer);
                if (k == null || ITMPista.EJogador(k)) continue;
                Renderer[] rs;
                if (!pecasKart.TryGetValue(k, out rs)) { rs = k.GetComponentsInChildren<Renderer>(true); pecasKart[k] = rs; }
                bool perto = (k.transform.position - cam.transform.position).sqrMagnitude < 25f * 25f;
                bool antes;
                if (sombraKart.TryGetValue(k, out antes) && antes == perto) continue;
                sombraKart[k] = perto;
                foreach (var r in rs)
                {
                    if (r == null || r is ParticleSystemRenderer || r is TrailRenderer) continue;
                    ShadowCastingMode orig;
                    if (!sombraOriginal.TryGetValue(r, out orig)) { orig = r.shadowCastingMode; sombraOriginal[r] = orig; }
                    r.shadowCastingMode = perto ? orig : ShadowCastingMode.Off;
                }
            }
        }

        void Update()
        {
            SombrasKarts();
            if (Input.GetKeyDown(KeyCode.F3)) mostrar = !mostrar;
            if (Time.unscaledDeltaTime > 0f) agora = Mathf.Lerp(agora <= 0f ? 60f : agora, 1f / Time.unscaledDeltaTime, 0.05f);   // v0.9p fps ao vivo
            var p = ITMPista.Atual;
            if (p == null || !p.Comecou) return;
            float dt = Time.unscaledDeltaTime;
            frames++; tempo += dt;
            int gc = System.GC.CollectionCount(0);
            bool limpou = gc != gcAntes;
            gcAntes = gc;
            if (dt < Pico) return;
            picos++;
            if (limpou) picosGC++;
            pior = Mathf.Max(pior, dt);
            if (registo.Length < 20000)
            {
                var k = p.KartJogador;
                float v = k != null && k.Rigidbody != null ? k.Rigidbody.linearVelocity.magnitude * 3.6f : 0f;
                registo.Append(ITMPista.TempoCorrida.ToString("0.0")).Append(" s · ").Append(Mathf.RoundToInt(dt * 1000f)).Append(" ms · ")
                       .Append(Mathf.RoundToInt(v)).Append(" km/h").Append(k != null && k.IsDrifting ? " · drift" : "")
                       .Append(limpou ? " · GC" : "").Append('\n');
            }
        }

        string Resumo()
        {
            float fps = tempo > 0f ? frames / tempo : 0f;
            return UnityEngine.SceneManagement.SceneManager.GetActiveScene().name + " · agora " + Mathf.RoundToInt(agora) + " fps · média " + Mathf.RoundToInt(fps) + " fps · picos > 50 ms: " + picos +
                   " (com GC: " + picosGC + ") · pior: " + Mathf.RoundToInt(pior * 1000f) + " ms";
        }

        void OnGUI()
        {
            if (!mostrar) return;
            GUI.Box(new Rect(10, 10, 760, 26), Resumo());
        }

        void OnDestroy()
        {
            Repor();
            if (frames < 300) return;
            try
            {
                string f = System.IO.Path.Combine(Application.persistentDataPath, "ITM_lag_" + UnityEngine.SceneManagement.SceneManager.GetActiveScene().name + ".txt");
                System.IO.File.WriteAllText(f, Resumo() + "\n" + SystemInfo.processorType + " · " + SystemInfo.graphicsDeviceName + " · " + Screen.width + "x" + Screen.height +
                    " · gráficos " + QualitySettings.GetQualityLevel() + " · vSync " + QualitySettings.vSyncCount + "\n\n" + registo);
                Debug.Log("ITM: registo de lag em " + f);
            }
            catch (System.Exception) { }
        }
        void OnApplicationQuit() { Repor(); }

        static void Repor() { }
    }

    // v0.9u: esconde as nuvens que ficam perto da câmara (nas descidas A-B a estrada passa ao nível delas e a câmara
    // entrava-lhes por dentro: apareciam formas cor-de-rosa enormes a tapar o ecrã)
    public class ITMNuvensLonge : MonoBehaviour
    {
        Renderer[] rs; float prox;
        void Start() { rs = GetComponentsInChildren<Renderer>(true); }
        void Update()
        {
            if (Time.time < prox || rs == null) return;
            prox = Time.time + 0.2f;
            var cam = Camera.main; if (cam == null) return;
            var p = cam.transform.position;
            foreach (var r in rs)
            {
                if (r == null) continue;
                var b = r.bounds;
                float d = Mathf.Sqrt(b.SqrDistance(p));
                r.enabled = d > 60f;
            }
        }
    }
}
