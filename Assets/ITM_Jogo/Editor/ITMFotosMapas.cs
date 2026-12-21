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
            { "ITM_Autodestruicao", new Vector3(0.25f, 28f, 14f) },
            { "ITM_BolsaCripto", new Vector3(0.75f, 28f, 14f) },
            { "ITM_Canyon", new Vector3(0.75f, 28f, 14f) },
            { "ITM_CanyonAB", new Vector3(0.42f, 28f, 14f) },
            { "ITM_CavesGaia", new Vector3(0.58f, 28f, 14f) },
            { "ITM_ClubeLiteratura", new Vector3(0.75f, 28f, 14f) },
            { "ITM_Descida", new Vector3(0.08f, 28f, 14f) },
            { "ITM_Evereste", new Vector3(0.08f, 28f, 14f) },
            { "ITM_FugaAulas", new Vector3(0.42f, 28f, 14f) },
            { "ITM_Galactico", new Vector3(0.75f, 28f, 14f) },
            { "ITM_Hospital", new Vector3(0.58f, 28f, 14f) },
            { "ITM_Liberdade", new Vector3(0.58f, 28f, 14f) },
            { "ITM_Minhocao", new Vector3(0.08f, 28f, 14f) },
            { "ITM_Monaco", new Vector3(0.75f, 28f, 14f) },
            { "ITM_MonacoAB", new Vector3(0.58f, 28f, 14f) },
            { "ITM_Natal", new Vector3(0.08f, 28f, 14f) },
            { "ITM_NeoPorto", new Vector3(0.75f, 28f, 14f) },
            { "ITM_Paulista", new Vector3(0.75f, 28f, 14f) },
            { "ITM_Pizzaria", new Vector3(0.10f, 22f, 9f) },
            { "ITM_Ponte25", new Vector3(0.92f, 28f, 14f) },
            { "ITM_PortoAB", new Vector3(0.42f, 28f, 14f) },
            { "ITM_Reentrada", new Vector3(0.25f, 28f, 14f) },
            { "ITM_RioAB", new Vector3(0.25f, 28f, 14f) },
            { "ITM_RioLava", new Vector3(0.42f, 28f, 14f) },
            { "ITM_TemploAura", new Vector3(0.25f, 28f, 14f) },
        };
        static readonly Vector3 SitioAB = new Vector3(0.18f, 30f, 13f);
        // v0.9o: mapas com a câmara posta à mão (posição, ponto para onde olha): o Porto visto do alto do relvado do Jardim
        // do Morro — a partida, a Serra do Pilar à direita, a ponte ao meio e a Ribeira do outro lado do rio
        static readonly Dictionary<string, Vector3[]> Manual = new Dictionary<string, Vector3[]>
        {
            { "ITM_Porto", new[] { new Vector3(92f, 50f, -165f), new Vector3(8f, 22f, -18f) } },
            // v0.9q: os mapas novos vistos do sítio que os caracteriza
            { "ITM_Batalha", new[] { new Vector3(-20f, 38f, -70f), new Vector3(-130f, 10f, 36f) } },        // terra de ninguém -> forte do Dino
            { "ITM_Mecha", new[] { new Vector3(70f, 16f, -95f), new Vector3(0f, 14f, 8f) } },              // sala de planeamento (mesa e gigantes)
            { "ITM_EspectroAB", new[] { new Vector3(-70f, 322f, 190f), new Vector3(-184f, 272f, 284f) } },   // v0.9s: a espiral da torre vista de fora
            { "ITM_Espectro", new[] { new Vector3(30f, 30f, -95f), new Vector3(0f, 22f, 10f) } },          // cemitério, catedral e o espinho de cristal
            // v0.9u: o Colégio visto da Rua de Pádua Correia, por cima das casas: o complexo todo ligado (Setor D, torre, capela)
            { "ITM_Colgaia", new[] { new Vector3(-10f, 42f, -165f), new Vector3(-12f, 6f, -40f) } },
            // v0.9u: o morro da favela com as bandeirinhas, as pipas e o Cristo ao fundo
            { "ITM_Favela", new[] { new Vector3(-70f, 42f, -70f), new Vector3(-30f, 38f, 200f) } },
            // 21/12 (feedback: "foto do Mónaco com a câmara num sítio péssimo", "foto do Rio A-B estragada"):
            // Mónaco visto do mar, por cima do porto com os iates e a cidade atrás; Rio A-B a descer a rua da favela
            { "ITM_Monaco", new[] { new Vector3(40f, 38f, -175f), new Vector3(0f, 10f, -20f) } },
            { "ITM_RioAB", new[] { new Vector3(218.1f, 305.2f, 299.6f), new Vector3(358.1f, 271.6f, 299.6f) } },
            // V2.1: a câmara à mão do Rio A-B (praia/Pão de Açúcar) dava uma foto com o chão cor-de-rosa e montes pretos: saiu
        };

        // v0.9s: fotos a voltar a tirar porque a câmara mudou (o 2b tira-as uma vez, mesmo sem refazer o mapa)
        // v0.9u: os mapas remodelados (Rio, Rio A-B, Porto, Colégio, Canyon, Canyon A-B) e os de obstáculos novos
        static readonly Dictionary<string, string> FotosRefazer = new Dictionary<string, string>
        {
            // REMAKE: todos os mapas mudaram (texturas, preenchimento, mapas novos) — o 2b volta a tirar todas as fotos uma vez
            { "ITM_25Marco", "rk1" },
            { "ITM_Arena", "rk1" },
            { "ITM_Autodestruicao", "rk1" },
            { "ITM_Batalha", "rk1" },
            { "ITM_BolsaCripto", "rk1" },
            { "ITM_Canyon", "rk1" },
            { "ITM_CanyonAB", "rk1" },
            { "ITM_CavesGaia", "rk1" },
            { "ITM_ClubeLiteratura", "rk1" },
            { "ITM_Colgaia", "rk1" },
            { "ITM_Descida", "rk1" },
            { "ITM_Espectro", "rk1" },
            { "ITM_EspectroAB", "rk1" },
            { "ITM_Evereste", "rk1" },
            { "ITM_Favela", "rk1" },
            { "ITM_FugaAulas", "rk1" },
            { "ITM_Galactico", "rk1" },
            { "ITM_Hospital", "rk1" },
            { "ITM_Liberdade", "rk1" },
            { "ITM_Mecha", "rk1" },
            { "ITM_Minhocao", "rk1" },
            { "ITM_Monaco", "rk2" },
            { "ITM_MonacoAB", "rk1" },
            { "ITM_Natal", "rk1" },
            { "ITM_NeoPorto", "rk1" },
            { "ITM_Paulista", "rk1" },
            { "ITM_Pizzaria", "rk1" },
            { "ITM_Ponte25", "rk1" },
            { "ITM_Porto", "rk1" },
            { "ITM_PortoAB", "rk1" },
            { "ITM_Reentrada", "rk1" },
            { "ITM_RioAB", "rk2" },
            { "ITM_RioLava", "rk1" },
            { "ITM_TemploAura", "rk1" },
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
                    ITMCapa.EsconderCorrida();       // v0.9o: sem os karts e bots da cena (são os modelos antigos), moedas e caixas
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
                for (int y = 0; y < Altura; y++)
                {
                    // degradê do céu: cor do horizonte em baixo, cor do topo em cima
                    Color ceu = Color.Lerp(horizonte, topo, Mathf.Pow(y / (float)(Altura - 1), 0.8f));
                    for (int x = 0; x < Largura; x++)
                    {
                        int k = y * Largura + x;
                        Color c = px[k];
                        c = Color.Lerp(ceu, new Color(c.r, c.g, c.b, 1f), Mathf.Clamp01(c.a));
                        c.a = 1f; px[k] = c;
                    }
                }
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
