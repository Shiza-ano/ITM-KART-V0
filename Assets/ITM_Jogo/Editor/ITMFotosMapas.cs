using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace ITMJogo.Editor
{
    // v0.9o FOTOS DOS MAPAS tiradas no próprio Unity: abre a cena de cada mapa, põe uma câmara atrás e acima da estrada
    // (a olhar para a frente, pela pista) e grava a foto em Resources/ITM_UI/Mapas/<foto>.png. As fotos antigas eram
    // renders da pré-visualização (Python/three.js), que não sabia desenhar as malhas, as texturas nem os prédios
    // (daí os blocos azuis, o chão com falhas e os prédios vazios).
    // Uso: ITM > Jogo > 6. Tirar fotos dos mapas (depois do 2b, para os mapas estarem atualizados).
    static class ITMFotosMapas
    {
        const string PastaFotos = "Assets/ITM_Jogo/Resources/ITM_UI/Mapas/";
        const int Largura = 1372, Altura = 686;

        [System.Serializable] class DadosMapa { public float[] amostras; }

        // onde fica a câmara em cada mapa: fração da pista (0 = partida), metros para trás, altura
        // REMAKE (18/12/2026): câmaras escolhidas vendo 6 sítios de cada mapa (fração da pista, metros para trás, altura)
        static readonly Dictionary<string, Vector3> Sitio = new Dictionary<string, Vector3>
        {
            { "ITM_25Marco", new Vector3(0.58f, 28f, 14f) },
            { "ITM_Arena", new Vector3(0.08f, 28f, 14f) },
            { "ITM_Autodestruicao", new Vector3(0.17f, 26f, 9f) },
            { "ITM_BolsaCripto", new Vector3(0.75f, 28f, 14f) },
            { "ITM_Canyon", new Vector3(0.75f, 28f, 14f) },
            { "ITM_CanyonAB", new Vector3(0.42f, 28f, 14f) },
            { "ITM_CavesGaia", new Vector3(0.58f, 28f, 14f) },
            { "ITM_ClubeLiteratura", new Vector3(0.75f, 28f, 14f) },
            { "ITM_Descida", new Vector3(0.08f, 28f, 14f) },
            { "ITM_Evereste", new Vector3(0.455f, 28f, 11f) },   // nas A-B a corrida acaba a ~0,5: daí para a frente a pista está vazia
            { "ITM_Galactico", new Vector3(0.75f, 28f, 14f) },
            { "ITM_Hospital", new Vector3(0.58f, 28f, 14f) },
            { "ITM_Liberdade", new Vector3(0.58f, 28f, 14f) },
            { "ITM_Minhocao", new Vector3(0.08f, 28f, 14f) },
            { "ITM_Monaco", new Vector3(0.75f, 28f, 14f) },
            { "ITM_Natal", new Vector3(0.08f, 28f, 14f) },
            { "ITM_Paulista", new Vector3(0.75f, 28f, 14f) },
            { "ITM_Pizzaria", new Vector3(0.10f, 22f, 9f) },
            { "ITM_PortoAB", new Vector3(0.42f, 28f, 14f) },
            { "ITM_Reentrada", new Vector3(0.25f, 28f, 14f) },
            { "ITM_RioAB", new Vector3(0.25f, 28f, 14f) },
            // 25/12: os 9 mapas novos
            { "ITM_Aeroporto", new Vector3(0.44f, 28f, 11f) },
            { "ITM_Sambodromo", new Vector3(0.03f, 28f, 11f) },
            { "ITM_LagoGelado", new Vector3(0.45f, 28f, 11f) },
            { "ITM_Degelo", new Vector3(0.62f, 28f, 11f) },
            { "ITM_GrutaGelo", new Vector3(0.33f, 14f, 6f) },
            { "ITM_PortoRuinas", new Vector3(0.2f, 28f, 11f) },
            { "ITM_PaulistaRuinas", new Vector3(0.2f, 28f, 11f) },
            { "ITM_ColegioRuinas", new Vector3(0.12f, 28f, 11f) },
            { "ITM_PortoSeguro", new Vector3(0.52f, 28f, 11f) },
            { "ITM_RioLava", new Vector3(0.42f, 28f, 14f) },
        };
        static readonly Vector3 SitioAB = new Vector3(0.18f, 30f, 13f);
        // v0.9o: mapas com a câmara posta à mão (posição, ponto para onde olha): o Porto visto do alto do relvado do Jardim
        // do Morro — a partida, a Serra do Pilar à direita, a ponte ao meio e a Ribeira do outro lado do rio
        static readonly Dictionary<string, Vector3[]> Manual = new Dictionary<string, Vector3[]>
        {
            // v0.9q: os mapas novos vistos do sítio que os caracteriza
            // v0.9u: o Colégio visto da Rua de Pádua Correia, por cima das casas: o complexo todo ligado (Setor D, torre, capela)
            { "ITM_Colgaia", new[] { new Vector3(58f, 24f, 6f), new Vector3(-34f, 3f, -30f) } },   // 22/12: o pátio em U, com a escadaria e a ExpoColgaia
            { "ITM_Monaco", new[] { new Vector3(72f, 30f, -128f), new Vector3(-50f, 6f, 40f) } },
            { "ITM_Pizzaria", new[] { new Vector3(58f, 9.4f, 58f), new Vector3(-12f, 2.5f, 126f) } },
            { "ITM_CavesGaia", new[] { new Vector3(-196f, 17f, -126f), new Vector3(-40f, 3f, -90f) } },
            { "ITM_MechaEspectro", new[] { new Vector3(4f, 34f, -176f), new Vector3(0f, 24f, 0f) } },
            { "ITM_Batalha", new[] { new Vector3(66f, 26f, -112f), new Vector3(0f, 26f, -8f) } },
            { "ITM_Porto", new[] { new Vector3(66f, 41f, -104f), new Vector3(18f, 26f, -40f) } },
            // v0.9u: o morro da favela com as bandeirinhas, as pipas e o Cristo ao fundo
            { "ITM_Favela", new[] { new Vector3(-70f, 42f, -70f), new Vector3(-30f, 38f, 200f) } },
            // 21/12 (feedback: "foto do Mónaco com a câmara num sítio péssimo", "foto do Rio A-B estragada"):
            // Mónaco visto do mar, por cima do porto com os iates e a cidade atrás; Rio A-B a descer a rua da favela
            // V2.1: a câmara à mão do Rio A-B (praia/Pão de Açúcar) dava uma foto com o chão cor-de-rosa e montes pretos: saiu
        };

        // v0.9s: fotos a voltar a tirar porque a câmara mudou (o 2b tira-as uma vez, mesmo sem refazer o mapa)
        // v0.9u: os mapas remodelados (Rio, Rio A-B, Porto, Colégio, Canyon, Canyon A-B) e os de obstáculos novos
        static readonly Dictionary<string, string> FotosRefazer = new Dictionary<string, string>
        {
            // REMAKE: todos os mapas mudaram (texturas, preenchimento, mapas novos) — o 2b volta a tirar todas as fotos uma vez
            { "ITM_25Marco", "k56" },
            { "ITM_Arena", "k56n" },
            { "ITM_Autodestruicao", "k56" },
            { "ITM_Batalha", "k56n" }, { "ITM_MechaEspectro", "k56" },
            { "ITM_BolsaCripto", "k56" },
            { "ITM_Canyon", "k56" },
            { "ITM_CanyonAB", "k56" },
            { "ITM_CavesGaia", "k56n" },
            { "ITM_ClubeLiteratura", "k56" },
            { "ITM_Colgaia", "k56n" },
            { "ITM_Descida", "k56" },
            { "ITM_Espectro", "k56" },
            { "ITM_EspectroAB", "k56" },
            { "ITM_Evereste", "k56" },
            { "ITM_Favela", "k56" },
            { "ITM_Galactico", "k56" },
            { "ITM_Hospital", "k56" },
            { "ITM_Liberdade", "k56" },
            { "ITM_Mecha", "k56" },
            { "ITM_Minhocao", "k56" },
            { "ITM_Monaco", "k56n" },
            { "ITM_Natal", "k56" },
            { "ITM_Paulista", "k56" },
            { "ITM_Pizzaria", "k56n" },
            { "ITM_Porto", "k56n" },
            { "ITM_PortoAB", "k56" },
            { "ITM_Reentrada", "k56" },
            { "ITM_RioAB", "k56" },
            { "ITM_RioLava", "k56" },
            { "ITM_Aeroporto", "k35" }, { "ITM_Sambodromo", "k35" }, { "ITM_LagoGelado", "k35" }, { "ITM_Degelo", "k35" }, { "ITM_GrutaGelo", "k35" }, { "ITM_PortoRuinas", "k35" }, { "ITM_PaulistaRuinas", "k35" }, { "ITM_ColegioRuinas", "k35" }, { "ITM_PortoSeguro", "k35" },
        };
        public static List<string> Pendentes()
        {
            var l = new List<string>();
            foreach (var kv in FotosRefazer) if (EditorPrefs.GetString("ITM_Foto_" + kv.Key, "") != kv.Value) l.Add(kv.Key);
            return l;
        }
        public static void MarcarFeitas(ICollection<string> cenas)
        {
            foreach (var c in cenas) { string v; if (FotosRefazer.TryGetValue(c, out v)) EditorPrefs.SetString("ITM_Foto_" + c, v); }
        }

        [MenuItem("ITM/Jogo/6. Tirar fotos dos mapas", false, 25)]
        static void Tirar()
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            var feitas = TirarDe(null);
            EditorUtility.DisplayDialog("ITM Kart", feitas.Count == 0 ? "Não encontrei mapas criados (corre primeiro o 2b)." :
                "Fotos novas (" + feitas.Count + "):\n\n" + string.Join("\n", feitas.ToArray()), "OK");
        }

        // v0.9p: o 2b tira logo as fotos dos mapas que refez (as capas nunca ficam desatualizadas). so = cenas (null = todas)
        public static List<string> TirarDe(ICollection<string> so)
        {
            var feitas = new List<string>();
            var lista = ITMMapas.Lista;
            try
            {
                for (int i = 0; i < lista.Length; i++)
                {
                    var m = lista[i];
                    if (string.IsNullOrEmpty(m.cena) || string.IsNullOrEmpty(m.foto)) continue;
                    if (so != null && !so.Contains(m.cena)) continue;
                    string cena = ITMJogoMenu.PastaCenas + "/" + m.cena + ".unity";
                    string dados = ITMConstrutorMapa.PastaDados + "/" + m.cena + ".json";
                    if (!File.Exists(cena) || !File.Exists(dados)) continue;
                    EditorUtility.DisplayProgressBar("ITM Kart", "Foto de " + m.nome, i / (float)lista.Length);
                    EditorSceneManager.OpenScene(cena);
                    DynamicGI.UpdateEnvironment();   // luz ambiente do céu (sem isto o mapa saía escuro)
                    ITMCapa.EsconderCorrida(); foreach (var gg in Object.FindObjectsByType<ITMGigante>(FindObjectsSortMode.None)) gg.Montar();      // v0.9o: sem os karts e bots da cena (são os modelos antigos), moedas e caixas
                    var d = JsonUtility.FromJson<DadosMapa>(File.ReadAllText(dados));
                    if (d == null || d.amostras == null || d.amostras.Length < 40) continue;
                    Vector3 s;
                    if (!Sitio.TryGetValue(m.cena, out s)) s = m.ab ? SitioAB : new Vector3(0.1f, 26f, 11f);
                    string ficheiro = PastaFotos + m.foto.Substring(m.foto.LastIndexOf('/') + 1) + ".png";
                    Vector3[] mao;
                    CenaFoto = m.cena;
                    bool ok = Manual.TryGetValue(m.cena, out mao) ? Foto(mao[0], mao[1], ficheiro) : Foto(d.amostras, s, ficheiro);
                    if (ok) feitas.Add(m.nome);
                }
            }
            finally
            {
                EditorUtility.ClearProgressBar();
            }
            AssetDatabase.Refresh();
            var menu = ITMJogoMenu.PastaCenas + "/" + ITMMenuPrincipal.Cena + ".unity";
            if (File.Exists(menu)) EditorSceneManager.OpenScene(menu);
            return feitas;
        }

        static Vector3 Ponto(float[] a, int i)
        {
            int n = a.Length / 4;
            i = ((i % n) + n) % n;
            return new Vector3(a[i * 4], a[i * 4 + 1], a[i * 4 + 2]);
        }

        // anda pela estrada a partir do ponto i até somar 'metros' (para trás se negativo)
        static int Andar(float[] a, int i, float metros)
        {
            int n = a.Length / 4, passo = metros < 0 ? -1 : 1;
            float falta = Mathf.Abs(metros);
            for (int k = 0; k < n && falta > 0f; k++)
            {
                falta -= Vector3.Distance(Ponto(a, i), Ponto(a, i + passo));
                i = ((i + passo) % n + n) % n;
            }
            return i;
        }

        // cores do céu do mapa: o horizonte é a cor do nevoeiro (é a que o céu tem junto ao chão no jogo) e o topo vem do
        // skybox procedural (tinta do céu) ou, sem ele, um azul mais forte que o horizonte
        static void CoresCeu(out Color horizonte, out Color topo)
        {
            horizonte = RenderSettings.fog ? RenderSettings.fogColor : new Color(0.72f, 0.84f, 0.95f);
            topo = Color.Lerp(horizonte, new Color(0.25f, 0.5f, 0.92f), 0.6f);
            var sky = RenderSettings.skybox;
            if (sky != null && sky.HasProperty("_SkyTint"))
            {
                Color t = sky.GetColor("_SkyTint");
                topo = Color.Lerp(t, new Color(0.2f, 0.45f, 0.9f), 0.35f);
            }
            float lh = horizonte.r * 0.3f + horizonte.g * 0.59f + horizonte.b * 0.11f;
            if (lh < 0.15f) topo = horizonte * 0.6f;   // mapas de noite (pizzaria): céu escuro de propósito
        }

        static bool Foto(float[] a, Vector3 sitio, string ficheiro)
        {
            int n = a.Length / 4;
            int i = Mathf.Clamp(Mathf.RoundToInt(n * sitio.x), 0, n - 1);
            Vector3 aqui = Ponto(a, i);
            Vector3 atras = Ponto(a, Andar(a, i, -sitio.y));
            Vector3 frente = Ponto(a, Andar(a, i, 45f));
            return Foto(atras + Vector3.up * sitio.z, Vector3.Lerp(aqui, frente, 0.6f) + Vector3.up * 1.5f, ficheiro);
        }

        // 21/12: mapas de noite cuja foto saía quase preta — durante a foto a luz ambiente sobe (o mapa não muda)
        static readonly HashSet<string> FotoClara = new HashSet<string> { "ITM_RioAB", "ITM_Monaco" };
        public static string CenaFoto;

        static bool Foto(Vector3 pos, Vector3 alvo, string ficheiro)
        {
            var ambAntes = RenderSettings.ambientLight; var modoAntes = RenderSettings.ambientMode; float nevAntes = RenderSettings.fogDensity; bool fogAntes = RenderSettings.fog;
            bool clara = CenaFoto != null && FotoClara.Contains(CenaFoto);
            if (clara)
            {
                RenderSettings.ambientMode = AmbientMode.Flat;
                RenderSettings.ambientLight = new Color(0.62f, 0.66f, 0.8f);
                RenderSettings.fog = false;
            }
            try { return FotoDentro(pos, alvo, ficheiro); }
            finally { if (clara) { RenderSettings.ambientLight = ambAntes; RenderSettings.ambientMode = modoAntes; RenderSettings.fog = fogAntes; RenderSettings.fogDensity = nevAntes; } }
        }

        static bool FotoDentro(Vector3 pos, Vector3 alvo, string ficheiro)
        {

            var go = new GameObject("ITM Camara Foto");
            RenderTexture rt = null;
            Texture2D tex = null;
            try
            {
                var cam = go.AddComponent<Camera>();
                var principal = Camera.main;
                if (principal != null) { cam.CopyFrom(principal); }
                // v0.9o: o céu desenha-se à mão (o skybox não aparece quando a câmara renderiza fora do Play e as fotos
                // saíam com o céu preto): fundo transparente e depois um degradê com as cores do céu do mapa
                cam.clearFlags = CameraClearFlags.SolidColor;
                Color horizonte, topo;
                CoresCeu(out horizonte, out topo);
                cam.backgroundColor = new Color(horizonte.r, horizonte.g, horizonte.b, 0f);
                cam.fieldOfView = 58f;
                cam.nearClipPlane = 0.3f;
                cam.farClipPlane = 3000f;
                cam.allowHDR = false;
                go.transform.position = pos;
                go.transform.rotation = Quaternion.LookRotation(alvo - pos, Vector3.up);
                rt = new RenderTexture(Largura, Altura, 24, RenderTextureFormat.ARGB32);
                rt.antiAliasing = 8;
                rt.Create();
                cam.targetTexture = rt;
                cam.Render();
                var antes = RenderTexture.active;
                RenderTexture.active = rt;
                tex = new Texture2D(Largura, Altura, TextureFormat.RGBA32, false);
                tex.ReadPixels(new Rect(0, 0, Largura, Altura), 0, 0);
                var px = tex.GetPixels();
                // 24/12: com céu pintado (panorama), a foto usa as nuvens verdadeiras do mapa
                Texture2D pan = null; var sb = RenderSettings.skybox;
                if (sb != null && sb.HasProperty("_MainTex") && sb.GetTexture("_MainTex") != null)
                {
                    string cp = AssetDatabase.GetAssetPath(sb.GetTexture("_MainTex"));
                    if (!string.IsNullOrEmpty(cp) && cp.EndsWith(".png")) { pan = new Texture2D(2, 2, TextureFormat.RGB24, false); if (!pan.LoadImage(File.ReadAllBytes(cp))) { Object.DestroyImmediate(pan); pan = null; } }
                }
                float tg = Mathf.Tan(29f * Mathf.Deg2Rad), asp = Largura / (float)Altura; var rq = go.transform.rotation;
                for (int y = 0; y < Altura; y++)
                {
                    // degradê do céu: cor do horizonte em baixo, cor do topo em cima
                    Color ceu = Color.Lerp(horizonte, topo, Mathf.Pow(y / (float)(Altura - 1), 0.8f));
                    for (int x = 0; x < Largura; x++)
                    {
                        int k = y * Largura + x;
                        Color c = px[k];
                        if (pan != null && c.a < 0.999f)
                        {
                            var dr = (rq * new Vector3((2f * (x + 0.5f) / Largura - 1f) * tg * asp, (2f * (y + 0.5f) / Altura - 1f) * tg, 1f)).normalized;
                            ceu = pan.GetPixelBilinear(Mathf.Repeat(0.5f - Mathf.Atan2(dr.z, dr.x) / (2f * Mathf.PI), 1f), 1f - Mathf.Acos(Mathf.Clamp(dr.y, -1f, 1f)) / Mathf.PI);
                        }
                        c = Color.Lerp(ceu, new Color(c.r, c.g, c.b, 1f), Mathf.Clamp01(c.a));
                        c.a = 1f; px[k] = c;
                    }
                }
                if (pan != null) Object.DestroyImmediate(pan);
                tex.SetPixels(px);
                tex.Apply();
                RenderTexture.active = antes;
                cam.targetTexture = null;
                File.WriteAllBytes(ficheiro, tex.EncodeToPNG());
                return true;
            }
            catch (System.Exception e)
            {
                Debug.LogWarning("ITM: não consegui tirar a foto " + ficheiro + ": " + e.Message);
                return false;
            }
            finally
            {
                Object.DestroyImmediate(go);
                if (rt != null) { rt.Release(); Object.DestroyImmediate(rt); }
                if (tex != null) Object.DestroyImmediate(tex);
            }
        }
    }
}
