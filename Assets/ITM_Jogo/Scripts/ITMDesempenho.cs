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
        const float SombrasAte = 70f;
        static float sombrasOriginal = -1f, escalaOriginal = -1f;
        static PropertyInfo propSombras, propEscala;
        float escala = 1f, janelaT; int janelaFrames;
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
            // v0.6.5: terreno (Natal, Submerso, Colégio...) desenhado pela placa gráfica em vez do processador,
            // sem sombras próprias e com menos detalhe ao longe — a grande velocidade o terreno recalculava os pedaços
            foreach (var t in FindObjectsOfType<Terrain>())
            {
                t.drawInstanced = true;
                t.heightmapPixelError = Mathf.Max(t.heightmapPixelError, 8f);
                t.basemapDistance = Mathf.Min(t.basemapDistance, 150f);
                t.shadowCastingMode = ShadowCastingMode.Off;
            }
            // depois de um pico, o Unity tentava "apanhar" a física com até 16 passos seguidos (ainda mais lag)
            Time.maximumDeltaTime = 0.1f;
            Physics.reuseCollisionCallbacks = true;
            gcAntes = System.GC.CollectionCount(0);
            // distância das sombras do URP (por reflexão: o código do jogo não depende do pacote do URP)
            asset = GraphicsSettings.currentRenderPipeline;
            if (asset == null) return;
            propSombras = asset.GetType().GetProperty("shadowDistance", BindingFlags.Instance | BindingFlags.Public);
            if (propSombras == null || !propSombras.CanWrite) return;
            float d = (float)propSombras.GetValue(asset, null);
            if (sombrasOriginal < 0f) sombrasOriginal = d;
            if (d > SombrasAte) propSombras.SetValue(asset, SombrasAte, null);
            propEscala = asset.GetType().GetProperty("renderScale", BindingFlags.Instance | BindingFlags.Public);
            if (propEscala != null && propEscala.CanWrite)
            {
                if (escalaOriginal < 0f) escalaOriginal = (float)propEscala.GetValue(asset, null);
                escala = escalaOriginal;
            }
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

        void Update()
        {
            if (Input.GetKeyDown(KeyCode.F3)) mostrar = !mostrar;
            ResolucaoDinamica();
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
                float v = k != null && k.Rigidbody != null ? k.Rigidbody.velocity.magnitude * 3.6f : 0f;
                registo.Append(ITMPista.TempoCorrida.ToString("0.0")).Append(" s · ").Append(Mathf.RoundToInt(dt * 1000f)).Append(" ms · ")
                       .Append(Mathf.RoundToInt(v)).Append(" km/h").Append(k != null && k.IsDrifting ? " · drift" : "")
                       .Append(limpou ? " · GC" : "").Append('\n');
            }
        }

        // v0.6.6 RESOLUÇÃO DINÂMICA: em ecrã inteiro a placa gráfica tem de pintar muitos mais píxeis (o tester notava
        // mais lag em ecrã inteiro). De 2 em 2 s vê a média: abaixo de 50 fps desenha a 90 %, 80 %... (mínimo 70 %)
        // e depois estica para o ecrã; acima de 68 fps volta a subir até 100 %. Ex.: 1920x1080 a 80 % = 1536x864.
        void ResolucaoDinamica()
        {
            if (propEscala == null || asset == null) return;
            janelaT += Time.unscaledDeltaTime; janelaFrames++;
            if (janelaT < 2f) return;
            float fps = janelaFrames / janelaT;
            janelaT = 0f; janelaFrames = 0;
            float nova = escala;
            if (fps < 50f) nova = Mathf.Max(0.7f, escala - 0.1f);
            else if (fps > 68f) nova = Mathf.Min(escalaOriginal > 0f ? escalaOriginal : 1f, escala + 0.05f);
            if (Mathf.Abs(nova - escala) > 0.001f) { escala = nova; propEscala.SetValue(asset, escala, null); }
        }

        string Resumo()
        {
            float fps = tempo > 0f ? frames / tempo : 0f;
            return UnityEngine.SceneManagement.SceneManager.GetActiveScene().name + " · média " + Mathf.RoundToInt(fps) + " fps · resolução " + Mathf.RoundToInt(escala * 100f) + "% · picos > 50 ms: " + picos +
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
                System.IO.File.WriteAllText(f, Resumo() + "\n" + SystemInfo.processorType + " · " + SystemInfo.graphicsDeviceName + " · " + Screen.width + "x" + Screen.height + "\n\n" + registo);
                Debug.Log("ITM: registo de lag em " + f);
            }
            catch (System.Exception) { }
        }
        void OnApplicationQuit() { Repor(); }

        static void Repor()
        {
            if (asset == null) return;
            if (propSombras != null && sombrasOriginal >= 0f) propSombras.SetValue(asset, sombrasOriginal, null);
            if (propEscala != null && escalaOriginal > 0f) propEscala.SetValue(asset, escalaOriginal, null);
        }
    }
}
