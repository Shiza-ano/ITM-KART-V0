using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace ITMJogo.Editor
{
    // v0.9o CAPA DO MENU (feita com o próprio jogo):
    //   7. FUNDO: abre o PORTO, tira os karts, as moedas e as caixas da estrada e fotografa a estrada VAZIA de 5 sítios
    //      (Ribeira com a ponte e a Serra do Pilar, tabuleiro de cima, chegada ao mosteiro, partida, cais de Gaia), em 4K,
    //      com a luz do jogo (dia) e com a luz de PÔR DO SOL. Não grava a cena.
    //   8. KARTS E PILOTOS: entra em Play, o ITMFotosCapa monta cada kart com o piloto sentado e tira fotos transparentes;
    //      no fim sai do Play sozinho.
    // Tudo vai para a pasta "Capa", ao lado da pasta Assets.
    [InitializeOnLoad]
    static class ITMCapa
    {
        const int Largura = 3840, Altura = 2160;
        const string ChaveKarts = "ITM_CapaKarts";

        struct Vista
        {
            public string nome; public float x, z, altura, rumo, inclinar, fov;
            public Vista(string n, float x_, float z_, float alt, float r, float inc, float f) { nome = n; x = x_; z = z_; altura = alt; rumo = r; inclinar = inc; fov = f; }
        }

        // (x, z) na estrada, altura da câmara acima dela, rumo (0 = norte/+z, 90 = este/+x), inclinação para cima, campo de visão
        static readonly Vista[] Vistas =
        {
            new Vista("1_ribeira_ponte_mosteiro", -105f, 58.5f, 2.2f, 110f, 5f, 52f),
            new Vista("2_tabuleiro_de_cima", 0f, -29f, 2.4f, 0f, 3f, 55f),
            new Vista("3_chegada_ao_mosteiro", 100f, -118f, 2.4f, -15f, 6f, 55f),
            new Vista("4_partida_jardim", 60f, -101f, 2.4f, -73f, 3f, 55f),
            new Vista("5_cais_de_gaia", -89.6f, -56.7f, 2.3f, 80f, 7f, 52f),
        };

        [System.Serializable] class DadosMapa { public float[] amostras; }

        static ITMCapa() { EditorApplication.update += Vigiar; }

        // ------------------------------------------------------------------ 7. FUNDO
        [MenuItem("ITM/Jogo/7. Capa: fundo do Porto (estrada vazia, 4K)", false, 26)]
        static void Fundo()
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            string cena = ITMJogoMenu.PastaCenas + "/ITM_Porto.unity";
            string dados = ITMConstrutorMapa.PastaDados + "/ITM_Porto.json";
            if (!File.Exists(cena) || !File.Exists(dados)) { EditorUtility.DisplayDialog("ITM Kart", "Não encontrei o mapa do Porto (corre primeiro o 2b).", "OK"); return; }
            Directory.CreateDirectory(ITMFotosCapa.Pasta);
            var feitas = new List<string>();
            try
            {
                EditorSceneManager.OpenScene(cena);
                DynamicGI.UpdateEnvironment();
                var d = JsonUtility.FromJson<DadosMapa>(File.ReadAllText(dados));
                EsconderCorrida();
                Color horizonte, topo;
                CoresDia(out horizonte, out topo);
                for (int i = 0; i < Vistas.Length; i++)
                {
                    EditorUtility.DisplayProgressBar("ITM Kart · capa", "Dia: " + Vistas[i].nome, i / (Vistas.Length * 2f));
                    if (Foto(d.amostras, Vistas[i], false, horizonte, topo, Vistas[i].nome + "_dia")) feitas.Add(Vistas[i].nome + "_dia");
                }
                PorDoSol();
                for (int i = 0; i < Vistas.Length; i++)
                {
                    EditorUtility.DisplayProgressBar("ITM Kart · capa", "Pôr do sol: " + Vistas[i].nome, 0.5f + i / (Vistas.Length * 2f));
                    if (Foto(d.amostras, Vistas[i], true, new Color(1f, 0.68f, 0.4f), new Color(0.4f, 0.28f, 0.62f), Vistas[i].nome + "_pordosol")) feitas.Add(Vistas[i].nome + "_pordosol");
                }
            }
            finally { EditorUtility.ClearProgressBar(); }
            // volta ao menu SEM gravar o Porto (a luz e os karts escondidos ficam como estavam)
            var menu = ITMJogoMenu.PastaCenas + "/" + ITMMenuPrincipal.Cena + ".unity";
            if (File.Exists(menu)) EditorSceneManager.OpenScene(menu);
            EditorUtility.DisplayDialog("ITM Kart", feitas.Count == 0 ? "Não consegui tirar as fotos (vê a consola)." :
                "Fundos da capa (" + feitas.Count + ") na pasta:\n" + ITMFotosCapa.Pasta + "\n\n" + string.Join("\n", feitas.ToArray()), "OK");
            EditorUtility.RevealInFinder(ITMFotosCapa.Pasta);
        }

        // tira da fotografia tudo o que é da corrida: karts (jogador e bots), moedas, caixas e checkpoints
        internal static void EsconderCorrida()
        {
            foreach (var nome in new[] { "ITM_Itens", "ITM_Bots", "ITM_CheckpointsVolta", "ITM_CheckpointsIA" })
            {
                var g = GameObject.Find(nome);
                if (g != null) foreach (var r in g.GetComponentsInChildren<Renderer>(true)) r.enabled = false;
            }
            // 22/12: no Editor os obstáculos ainda têm a peça provisória (só ganham o modelo em jogo): ficavam bolas castanhas nas fotos
            foreach (var t in Object.FindObjectsByType<Transform>(FindObjectsSortMode.None))
                if (t.name.StartsWith("Obstaculo_")) foreach (var r in t.GetComponentsInChildren<Renderer>(true)) r.enabled = false;
            foreach (var k in Object.FindObjectsByType<KartGame.KartSystems.ArcadeKart>(FindObjectsSortMode.InstanceID))
                foreach (var r in k.GetComponentsInChildren<Renderer>(true)) r.enabled = false;
        }

        static void CoresDia(out Color horizonte, out Color topo)
        {
            horizonte = RenderSettings.fog ? RenderSettings.fogColor : new Color(0.72f, 0.84f, 0.95f);
            topo = Color.Lerp(horizonte, new Color(0.25f, 0.5f, 0.92f), 0.6f);
            var sky = RenderSettings.skybox;
            if (sky != null && sky.HasProperty("_SkyTint")) topo = Color.Lerp(sky.GetColor("_SkyTint"), new Color(0.2f, 0.45f, 0.9f), 0.35f);
        }

        static Light sol;
        static void PorDoSol()
        {
            sol = RenderSettings.sun;
            if (sol == null) foreach (var l in Object.FindObjectsByType<Light>(FindObjectsSortMode.InstanceID)) if (l.type == LightType.Directional && l.enabled) { sol = l; break; }
            if (sol != null) { sol.color = new Color(1f, 0.64f, 0.38f); sol.intensity = 1.5f; }
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = new Color(0.56f, 0.44f, 0.7f);
            RenderSettings.ambientEquatorColor = new Color(0.86f, 0.58f, 0.42f);
            RenderSettings.ambientGroundColor = new Color(0.28f, 0.2f, 0.2f);
            RenderSettings.fogColor = new Color(0.98f, 0.66f, 0.46f);
        }

        static Vector3 Ponto(float[] a, int i) { int n = a.Length / 4; i = ((i % n) + n) % n; return new Vector3(a[i * 4], a[i * 4 + 1], a[i * 4 + 2]); }

        static bool Foto(float[] a, Vista v, bool tarde, Color horizonte, Color topo, string nome)
        {
            // a altura da estrada no ponto da pista mais perto
            int n = a.Length / 4, melhor = 0; float dm = float.MaxValue;
            for (int i = 0; i < n; i++)
            {
                var p = Ponto(a, i); float dd = (p.x - v.x) * (p.x - v.x) + (p.z - v.z) * (p.z - v.z);
                if (dd < dm) { dm = dd; melhor = i; }
            }
            var pos = new Vector3(v.x, Ponto(a, melhor).y + v.altura, v.z);
            var rot = Quaternion.Euler(-v.inclinar, v.rumo, 0f);
            // pôr do sol: o sol baixo, à frente e à direita da câmara (luz rasante e quente nas fachadas)
            Vector3 dirSol = Quaternion.Euler(-11f, v.rumo + 55f, 0f) * Vector3.forward;
            if (tarde && sol != null) sol.transform.rotation = Quaternion.LookRotation(-dirSol);

            var go = new GameObject("ITM Camara Capa");
            RenderTexture rt = null;
            try
            {
                var cam = go.AddComponent<Camera>();
                if (Camera.main != null) cam.CopyFrom(Camera.main);
                cam.enabled = false;
                cam.clearFlags = CameraClearFlags.SolidColor;
                cam.fieldOfView = v.fov; cam.nearClipPlane = 0.2f; cam.farClipPlane = 4000f; cam.allowHDR = false;
                go.transform.position = pos; go.transform.rotation = rot;
                rt = new RenderTexture(Largura, Altura, 24, RenderTextureFormat.ARGB32);
                rt.antiAliasing = 8; rt.Create();
                cam.targetTexture = rt;
                // duas fotos (fundo preto e fundo branco): onde mudam é céu
                Color[] preto = Render(cam, rt, Color.black), branco = Render(cam, rt, Color.white);
                Vector3 vs = cam.WorldToViewportPoint(pos + dirSol * 1000f);
                bool solVisivel = tarde && vs.z > 0f;
                var px = new Color[preto.Length];
                for (int y = 0; y < Altura; y++)
                {
                    float fy = y / (float)(Altura - 1);
                    Color ceu = tarde
                        ? (fy < 0.55f ? Color.Lerp(horizonte, new Color(0.96f, 0.46f, 0.38f), Mathf.Pow(fy / 0.55f, 1.3f))
                                      : Color.Lerp(new Color(0.96f, 0.46f, 0.38f), topo, (fy - 0.55f) / 0.45f))
                        : Color.Lerp(horizonte, topo, Mathf.Pow(fy, 0.8f));
                    for (int x = 0; x < Largura; x++)
                    {
                        int k = y * Largura + x;
                        Color cp = preto[k], cb = branco[k];
                        float al = Mathf.Clamp01(1f - Mathf.Max(cb.r - cp.r, Mathf.Max(cb.g - cp.g, cb.b - cp.b)));
                        Color c = ceu;
                        if (solVisivel)   // brilho do sol no céu
                        {
                            float dx = (x / (float)Largura - vs.x) * (Largura / (float)Altura), dy = fy - vs.y;
                            float r = Mathf.Sqrt(dx * dx + dy * dy);
                            c = Color.Lerp(c, new Color(1f, 0.93f, 0.7f), Mathf.Clamp01(0.85f * Mathf.Exp(-r * r / 0.02f) + (r < 0.035f ? 1f : 0f)));
                        }
                        if (al > 0.004f) c = Color.Lerp(c, new Color(Mathf.Clamp01(cp.r / al), Mathf.Clamp01(cp.g / al), Mathf.Clamp01(cp.b / al)), al);
                        c.a = 1f; px[k] = c;
                    }
                }
                var tex = new Texture2D(Largura, Altura, TextureFormat.RGBA32, false);
                tex.SetPixels(px); tex.Apply();
                File.WriteAllBytes(Path.Combine(ITMFotosCapa.Pasta, nome + ".png"), tex.EncodeToPNG());
                Object.DestroyImmediate(tex);
                return true;
            }
            catch (System.Exception e) { Debug.LogWarning("ITM capa: " + nome + ": " + e.Message); return false; }
            finally
            {
                Object.DestroyImmediate(go);
                if (rt != null) { rt.Release(); Object.DestroyImmediate(rt); }
            }
        }

        static Color[] Render(Camera cam, RenderTexture rt, Color fundo)
        {
            cam.backgroundColor = new Color(fundo.r, fundo.g, fundo.b, 0f);
            cam.Render();
            var antes = RenderTexture.active;
            RenderTexture.active = rt;
            var t = new Texture2D(rt.width, rt.height, TextureFormat.RGBA32, false);
            t.ReadPixels(new Rect(0, 0, rt.width, rt.height), 0, 0);
            t.Apply();
            RenderTexture.active = antes;
            var c = t.GetPixels();
            Object.DestroyImmediate(t);
            return c;
        }

        // ------------------------------------------------------------------ 8. KARTS E PILOTOS
        [MenuItem("ITM/Jogo/8. Capa: karts e pilotos (fotos transparentes)", false, 27)]
        static void Karts()
        {
            if (EditorApplication.isPlaying) { EditorUtility.DisplayDialog("ITM Kart", "Sai primeiro do Play.", "OK"); return; }
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            var menu = ITMJogoMenu.PastaCenas + "/" + ITMMenuPrincipal.Cena + ".unity";
            if (File.Exists(menu)) EditorSceneManager.OpenScene(menu);
            SessionState.SetBool(ChaveKarts, true);
            EditorApplication.isPlaying = true;
        }

        static bool criado;
        static void Vigiar()
        {
            if (!EditorApplication.isPlaying) { criado = false; return; }
            if (SessionState.GetBool(ChaveKarts, false) && !criado)
            {
                criado = true;
                SessionState.SetBool(ChaveKarts, false);
                ITMFotosCapa.Terminado = false;
                new GameObject("ITM Fotos Capa").AddComponent<ITMFotosCapa>();
                return;
            }
            if (criado && ITMFotosCapa.Terminado)
            {
                ITMFotosCapa.Terminado = false;
                string resumo = ITMFotosCapa.Resumo;
                EditorApplication.isPlaying = false;
                EditorApplication.delayCall += () =>
                {
                    EditorUtility.DisplayDialog("ITM Kart", "Fotos dos karts e pilotos prontas:\n" + resumo, "OK");
                    EditorUtility.RevealInFinder(ITMFotosCapa.Pasta);
                };
            }
        }
    }
}
