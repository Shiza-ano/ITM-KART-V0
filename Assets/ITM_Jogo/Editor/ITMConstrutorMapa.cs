using System;
using System.Collections.Generic;
using System.IO;
using KartGame.KartSystems;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;

namespace ITMJogo.Editor
{
    // ---------------------------------------------------------------- dados do mapa (JSON gerado em Python)
    [Serializable] public class ObjMapa { public string t; public float[] p; public float r; public float[] s; public int c; }
    [Serializable] public class TerrenoMapa { public float x0, z0, tam, hmin, hmax; public int res; }
    [Serializable]
    public class ExtraMapa
    {
        public float agua = -99f; public string ceu = "dia"; public float nevoeiro = 0f;
        // mapas novos: texturas do terreno (4), da estrada e do muro; luz, nevoeiro e céu (cores em hex "RRGGBB")
        public string[] camadas;
        public string estrada, estradaCor, muro, muroCor;
        // troços com a flag INTERIOR (64): chão de corredor (ladrilhos) em vez de asfalto
        public string estradaInterior = "piso_escola";
        public string estradaInterior2 = "madeira";   // flag INTERIOR2 (128): soalho (pavilhões)
        public string sol, ambiente, nevoeiroCor, ceuTopo, ceuChao;
        public float solInt = -1f, solAlt = 50f, solRumo = -30f, nevIni = -1f, nevFim = -1f, ceuExposicao = 1.3f;
        // interior: sem nuvens nem chão do Karting (escritório); vazio: sem chão nenhum (cidade das nuvens)
        public bool interior, vazio;
        // REMAKE: céu HDRI ("kloofendal" de dia, "noga") e tamanho (m) de cada camada do terreno
        public string ceuHdri;
        public float[] camadasTam;
    }
    [Serializable]
    public class DadosMapa
    {
        public string nome, tema, extra;
        public float[] amostras;   // x, y, z, meia-largura
        public int[] flags;
        public int[] ia, voltas;
        public int fim = -1;       // corrida de ponto A a ponto B: amostra da meta
        public float[] grelha;     // 5 x (x, y, z, yaw)
        public float[] inclina;    // v0.9q: inclinação lateral da estrada em cada amostra (graus; + = lado direito mais alto)
        public ObjMapa[] objs;
        public TerrenoMapa terreno;
    }

    // Constrói uma cena de corrida ITM a partir de um mapa:
    //  pista com relevo (malha própria), lancis, muros, terreno, partida, checkpoints,
    //  o jogador + 4 bots, moedas, caixas "?", rampas e o cenário do tema.
    static class ITMConstrutorMapa
    {
        public const string PastaDados = "Assets/ITM_Jogo/Editor/Mapas";
        const string Origem = "Assets/Karting/Scenes/MainScene.unity";
        const string PrefabVoltas = "Assets/Karting/Prefabs/GameModes/ObjectiveLaps.prefab";
        const string PrefabCheckpointVolta = "Assets/Karting/Prefabs/Props/LapCheckpoint.prefab";
        const string PrefabBot = "Assets/Karting/Prefabs/KartClassic/KartClassic_MLAgent.prefab";
        const string Tex = "Assets/ITM_Jogo/Favela/Texturas/";
        const int LayerChao = 9, LayerAmbiente = 10, LayerPista = 11, LayerIgnorar = 2, LayerCheckpointsIA = 14;
        public const int LANCIL = 1, PONTE = 2, SEM_MURO_E = 4, SEM_MURO_D = 8, TUNEL = 16, SEM_PILAR = 32, INTERIOR = 64, INTERIOR2 = 128;

        // REMAKE: tamanho real (m) de cada textura Poly Haven no terreno
        static readonly Dictionary<string, float> TamanhoRk = new Dictionary<string, float>
        {
            { "rk_rocha", 7f }, { "rk_areia", 10f }, { "rk_terra", 4f }, { "rk_calcada", 3f }, { "rk_betao", 4f }, { "rk_ladrilho", 3.7f }, { "rk_asfalto", 5f },
            // 21/12: chão real do pacote "Outdoor Ground Textures" do Augusto (substituiu as texturas lisas feitas por código)
            { "relva", 2.6f }, { "terra", 5f }, { "areia", 8f }, { "lama", 5f }, { "relva_escura", 5f }, { "areia_deserto", 9f }, { "neve", 8f },
        };

        public static List<string> MapasDisponiveis()
        {
            var l = new List<string>();
            if (!Directory.Exists(PastaDados)) return l;
            foreach (var f in Directory.GetFiles(PastaDados, "*.json")) l.Add(Path.GetFileNameWithoutExtension(f));
            l.Sort();
            return l;
        }

        public static void ConstruirTodos(bool avisar)
        {
            var feitos = new List<string>();
            foreach (var m in MapasDisponiveis()) { Construir(m); feitos.Add(m); }
            ITMJogoMenu.ConfigurarBuild(false);
            if (avisar) EditorUtility.DisplayDialog("ITM Kart", "Mapas criados:\n" + string.Join("\n", feitos), "Bora!");
        }

        static DadosMapa d;
        public static string NomeMapa = "";   // mapa em construção (para o céu pintado)
        static ExtraMapa ex;
        // 21/12: passeio contínuo que acompanha a estrada (o calçadão era feito de caixas de 6 m em degraus)
        public static Mesh Passeio(int i0, int i1, float lado, float ini, float larg)
        {
            var v = new List<Vector3>(); var uv = new List<Vector2>(); var t = new List<int>(); float ac = 0f; int m = i1 >= i0 ? i1 - i0 : i1 + N - i0;
            for (int k = 0; k <= m; k++)
            {
                int i = (i0 + k) % N; if (k > 0) ac += Vector3.Distance(P[i], P[(i + N - 1) % N]);
                float a = W[i] + ini, y = P[i].y - 0.05f; var d = Dir[i] * lado; int b = v.Count;
                var p0 = new Vector3(P[i].x, y, P[i].z) + d * a; var p1 = p0 + d * larg;
                v.Add(p0 + Vector3.down * 1.2f); v.Add(p0); v.Add(p1); v.Add(p1 + Vector3.down * 2.5f);
                uv.Add(new Vector2(ac / 6f, -0.2f)); uv.Add(new Vector2(ac / 6f, 0f)); uv.Add(new Vector2(ac / 6f, larg / 6f)); uv.Add(new Vector2(ac / 6f, larg / 6f + 0.4f));
                if (k == 0) continue;
                for (int q = 0; q < 3; q++)
                {
                    int A = b - 4 + q, B = b - 3 + q, C = b + 1 + q, D = b + q;
                    if (lado > 0f) t.AddRange(new[] { A, D, B, B, D, C }); else t.AddRange(new[] { A, B, D, B, C, D });
                }
            }
            var me = new Mesh { name = "ITM_Passeio", indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 }; me.SetVertices(v); me.SetUVs(0, uv); me.SetTriangles(t, 0); me.RecalculateNormals();
            // a face de cima tem de olhar para cima
            if (me.normals[me.normals.Length / 2 - me.normals.Length / 2 % 4 + 1].y < 0f) { t.Reverse(); me.SetTriangles(t, 0); me.RecalculateNormals(); }
            me.RecalculateTangents(); me.RecalculateBounds(); return me;
        }

        static Vector3[] P;
        static float[] W;
        static Vector3[] Dir, Frente, DirB;   // DirB = "direita" já inclinada (curvas inclinadas, v0.9q)
        static int N;

        public static void Construir(string nome)
        {
            var ta = AssetDatabase.LoadAssetAtPath<TextAsset>(PastaDados + "/" + nome + ".json");
            if (ta == null) { Debug.LogError("ITM: falta o mapa " + nome); return; }
            d = JsonUtility.FromJson<DadosMapa>(ta.text); NomeMapa = nome;
            ex = string.IsNullOrEmpty(d.extra) ? new ExtraMapa() : JsonUtility.FromJson<ExtraMapa>(d.extra);
            N = d.amostras.Length / 4;
            P = new Vector3[N]; W = new float[N]; Dir = new Vector3[N]; Frente = new Vector3[N];
            for (int i = 0; i < N; i++) { P[i] = new Vector3(d.amostras[i * 4], d.amostras[i * 4 + 1], d.amostras[i * 4 + 2]); W[i] = d.amostras[i * 4 + 3]; }
            for (int i = 0; i < N; i++)
            {
                Vector3 t = P[(i + 2) % N] - P[(i - 2 + N) % N];
                Frente[i] = t.normalized;
                var th = new Vector3(t.x, 0, t.z).normalized;
                Dir[i] = new Vector3(th.z, 0, -th.x); // direita
            }
            DirB = new Vector3[N];
            for (int i = 0; i < N; i++)
            {
                float a = d.inclina != null && d.inclina.Length == N ? d.inclina[i] * Mathf.Deg2Rad : 0f;
                DirB[i] = Dir[i] + Vector3.up * Mathf.Tan(a);   // (fica com o mesmo avanço lateral; sobe/desce o tan)
            }

            string pastaMapa = "Assets/ITM_Jogo/Mapas/Gerado/" + nome;
            ITMJogoMenu.CriarPasta(ITMJogoMenu.PastaCenas);
            ITMJogoMenu.CriarPasta(pastaMapa);
            ITMDecor.Preparar(pastaMapa);
            AssetDatabase.ImportAsset("Assets/ITM_Jogo/Favela/Texturas", ImportAssetOptions.ImportRecursive);

            string destino = ITMJogoMenu.PastaCenas + "/" + nome + ".unity";
            if (File.Exists(destino)) AssetDatabase.DeleteAsset(destino);
            AssetDatabase.CopyAsset(Origem, destino);
            AssetDatabase.Refresh();
            var cena = EditorSceneManager.OpenScene(destino, OpenSceneMode.Single);

            try
            {
                Passo("A limpar a cena...", 0.05f);
                Limpar(cena, d.terreno != null && d.terreno.res > 0 || ex.vazio, d.tema == "pizzaria" || ex.interior);
                if (d.terreno != null && d.terreno.res > 0) { Passo("Terreno...", 0.1f); Terreno(nome, pastaMapa); }
                Passo("Pista...", 0.2f);
                Pista(nome, pastaMapa);
                Passo("Karts, bots e voltas...", 0.35f);
                Corrida(cena);
                Passo("Cenário...", 0.45f);
                ITMDecor.ConstruirMapa(d.objs, d.tema, nome, ex);
                ITMDecor.Ambiente(d.tema, ex);
            }
            finally { EditorUtility.ClearProgressBar(); }

            EditorSceneManager.MarkSceneDirty(cena);
            EditorSceneManager.SaveScene(cena);
            AssetDatabase.SaveAssets();
            ITMMapasAuto.MarcarFeito(nome);
        }

        static void Passo(string t, float f) { EditorUtility.DisplayProgressBar("ITM Kart: " + d.nome, t, f); }

        // ------------------------------------------------------------ limpeza
        static void Limpar(Scene cena, bool temTerreno, bool interior)
        {
            foreach (var go in cena.GetRootGameObjects())
            {
                string n = go.name;
                if (n == "OvalTrack" || n == "AdditionalTrack" || n.StartsWith("Checkpoint") || n == "ObjectiveTimeLimit" || n == "Horizon")
                    UnityEngine.Object.DestroyImmediate(go);
            }
            var amb = Raiz(cena, "Environment");
            if (amb != null)
            {
                // "Horizon" = montanhas do Karting à volta da pista oval pequena: nas nossas pistas
                // (muito maiores) ficavam por cima da estrada, parecendo pirâmides. Sai sempre.
                var tirar = new List<string> { "Trees", "Stones", "Hills", "Horizon" };
                if (temTerreno || interior) tirar.Add("GroundPlane");
                if (interior) tirar.Add("Clouds");
                foreach (var nome in tirar)
                {
                    var t = amb.transform.Find(nome);
                    if (t != null) UnityEngine.Object.DestroyImmediate(t.gameObject);
                }
                // nuvens sempre bem acima da pista mais alta (havia nuvens a 34 m, no meio do cenário)
                var nuvens = amb.transform.Find("Clouds");
                if (nuvens != null)
                {
                    float topo = 0f;
                    foreach (var q in P) topo = Mathf.Max(topo, q.y);
                    float minY = float.MaxValue;
                    foreach (Transform c in nuvens) minY = Mathf.Min(minY, c.position.y);
                    if (minY < float.MaxValue && minY < topo + 70f) nuvens.position += Vector3.up * (topo + 70f - minY);
                }
                var mc = amb.GetComponent<MeshCombiner>();
                if (mc != null) { mc.combineParents.RemoveAll(g => g == null); EditorUtility.SetDirty(mc); }
            }
        }

        public static GameObject Raiz(Scene cena, string nome)
        {
            foreach (var go in cena.GetRootGameObjects()) if (go.name == nome) return go;
            return null;
        }

        static void Camada(GameObject g, int layer)
        {
            foreach (var t in g.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = layer;
        }

        // ------------------------------------------------------------ terreno
        static void Terreno(string nome, string pasta)
        {
            var T = d.terreno;
            int res = T.res;
            var bytesH = AssetDatabase.LoadAssetAtPath<TextAsset>(PastaDados + "/" + nome + "_altura.bytes");
            var bytesC = AssetDatabase.LoadAssetAtPath<TextAsset>(PastaDados + "/" + nome + "_camadas.bytes");
            var td = new TerrainData();
            td.heightmapResolution = res;
            td.size = new Vector3(T.tam, T.hmax - T.hmin, T.tam);
            var h = new float[res, res];
            var b = bytesH.bytes;
            for (int z = 0; z < res; z++)
                for (int x = 0; x < res; x++)
                {
                    int k = (z * res + x) * 2;
                    h[z, x] = (b[k] | (b[k + 1] << 8)) / 65535f;
                }
            td.SetHeights(0, 0, h);

            string[] texs = { "relva", "terra", d.tema == "favela" ? "calcada_ondas" : (d.tema == "colgaia" ? "calcada_cinza" : "betao"), "areia" };
            if (ex.camadas != null && ex.camadas.Length == 4) texs = ex.camadas;
            var camadas = new TerrainLayer[4];
            for (int i = 0; i < 4; i++)
            {
                string cam = pasta + "/Camada_" + texs[i] + ".terrainlayer";
                var tl = AssetDatabase.LoadAssetAtPath<TerrainLayer>(cam);
                if (tl == null) { tl = new TerrainLayer(); AssetDatabase.CreateAsset(tl, cam); }
                tl.diffuseTexture = AssetDatabase.LoadAssetAtPath<Texture2D>(Tex + texs[i] + ".png");
                tl.tileSize = texs[i] == "calcada_ondas" ? new Vector2(10, 10) : new Vector2(12, 12);
                // REMAKE: chão Poly Haven (rk_*): tamanho real da textura e normal map
                float tamRk;
                if (TamanhoRk.TryGetValue(texs[i], out tamRk)) tl.tileSize = new Vector2(tamRk, tamRk);
                if (ex.camadasTam != null && ex.camadasTam.Length == 4 && ex.camadasTam[i] > 0f) tl.tileSize = new Vector2(ex.camadasTam[i], ex.camadasTam[i]);
                tl.normalMapTexture = AssetDatabase.LoadAssetAtPath<Texture2D>(Tex + texs[i] + "_n.png");
                EditorUtility.SetDirty(tl);
                camadas[i] = tl;
            }
            // 22/12 (noite): o ficheiro tem de existir ANTES de pintar as camadas. Antes gravava-se no fim e as texturas da mistura
            // perdiam-se ao fechar a cena: em jogo o chão de TODOS os mapas aparecia só com a 1.ª camada (relva em todo o lado)
            string cam0 = pasta + "/Terreno.asset";
            AssetDatabase.DeleteAsset(cam0);
            AssetDatabase.CreateAsset(td, cam0);
            td.alphamapResolution = 256;
            td.terrainLayers = camadas;
            if (bytesC != null)
            {
                var a = new float[256, 256, 4];
                var c = bytesC.bytes;
                for (int z = 0; z < 256; z++)
                    for (int x = 0; x < 256; x++)
                    {
                        int sz = Mathf.Min(res - 1, Mathf.RoundToInt(z * (res - 1) / 255f));
                        int sx = Mathf.Min(res - 1, Mathf.RoundToInt(x * (res - 1) / 255f));
                        int k = (sz * res + sx) * 4;
                        float s = 0;
                        for (int l = 0; l < 4; l++) { a[z, x, l] = c[k + l] / 255f; s += a[z, x, l]; }
                        if (s <= 0.001f) a[z, x, 0] = 1f; else for (int l = 0; l < 4; l++) a[z, x, l] /= s;
                    }
                // 22/12: nas encostas a sério vê-se a rocha (só nos mapas com 'camadasTam', que têm a rocha na 3.ª camada)
                if (ex.camadasTam != null && ex.camadasTam.Length == 4 && ex.camadasTam[2] > 0f)
                    for (int z = 0; z < 256; z++)
                        for (int x = 0; x < 256; x++)
                        {
                            float t = Mathf.InverseLerp(27f, 41f, td.GetSteepness(x / 255f, z / 255f) + Mathf.PerlinNoise(x * 0.11f, z * 0.11f) * 10f - 5f) * 0.92f;
                            for (int l = 0; l < 4; l++) a[z, x, l] = a[z, x, l] * (1f - t) + (l == 2 ? t : 0f);
                        }
                td.SetAlphamaps(0, 0, a);
            }
            foreach (var at in td.alphamapTextures) if (at != null) { if (string.IsNullOrEmpty(AssetDatabase.GetAssetPath(at))) AssetDatabase.AddObjectToAsset(at, td); EditorUtility.SetDirty(at); }
            EditorUtility.SetDirty(td); AssetDatabase.SaveAssets();
            var go = Terrain.CreateTerrainGameObject(td);
            go.name = "ITM_Terreno";
            go.transform.position = new Vector3(T.x0, T.hmin, T.z0);
            go.layer = LayerChao;
            var terr = go.GetComponent<Terrain>();
            terr.heightmapPixelError = 5;   // era 1 (muito pesado); 5 quase não se nota e alivia a placa gráfica
            terr.basemapDistance = 400;
            GameObjectUtility.SetStaticEditorFlags(go, StaticEditorFlags.BatchingStatic);
        }

        // ------------------------------------------------------------ pista (malha própria)
        static void Pista(string nome, string pasta)
        {
            var raiz = new GameObject("ITM_Pista").transform;
            var asf = ITMDecor.Mat("Asfalto", Color.white, "asfalto", 0.25f, null, new Vector2(1, 1));
            if (!string.IsNullOrEmpty(ex.estrada) || !string.IsNullOrEmpty(ex.estradaCor))
            {
                string et = string.IsNullOrEmpty(ex.estrada) ? "asfalto" : ex.estrada;
                Color ec = string.IsNullOrEmpty(ex.estradaCor) ? Color.white : ITMUI.Hex(ex.estradaCor);
                asf = ITMDecor.Mat("Estrada_" + et + "_" + ex.estradaCor, ec, et, 0.25f, null, new Vector2(1, 1));
            }
            var lan = ITMDecor.Mat("Lancil", Color.white, "lancil", 0.3f);
            var muroTex = d.tema == "pizzaria" ? "xadrez" : "barreira";
            if (!string.IsNullOrEmpty(ex.muro)) muroTex = ex.muro;
            Color muroCor = string.IsNullOrEmpty(ex.muroCor) ? Color.white : ITMUI.Hex(ex.muroCor);
            var mur = ITMDecor.Mat("Muro_" + muroTex + "_" + ex.muroCor, muroCor, muroTex, 0.2f);
            var betao = ITMDecor.Mat("Betao", Color.white, "betao", 0.1f);
            var berma = ITMDecor.Mat("Berma", new Color(0.62f, 0.62f, 0.64f), "betao", 0.15f);

            Material chaoInt = null, chaoInt2 = null;
            const int Pedaco = 80; // amostras por pedaço de malha (melhor para a câmara)
            int k = 0;
            for (int a = 0; a < N; k++)
            {
                // cada pedaço acaba onde muda de exterior para interior (corredores com chão de ladrilho)
                int tipoChao = d.flags[a] & (INTERIOR | INTERIOR2);
                int b = a + 1;
                while (b < N && b - a < Pedaco && (d.flags[b] & (INTERIOR | INTERIOR2)) == tipoChao) b++;
                Material mEstr = asf;
                if ((tipoChao & INTERIOR2) != 0)
                {
                    if (chaoInt2 == null) chaoInt2 = ITMDecor.Mat("EstradaInterior_" + ex.estradaInterior2, new Color(0.95f, 0.8f, 0.62f), ex.estradaInterior2, 0.6f, null, new Vector2(2, 2));
                    mEstr = chaoInt2;
                }
                else if (tipoChao != 0)
                {
                    if (chaoInt == null) chaoInt = ITMDecor.Mat("EstradaInterior_" + ex.estradaInterior, Color.white, ex.estradaInterior, 0.45f, null, new Vector2(1, 1));
                    mEstr = chaoInt;
                }
                var estrada = Estrada(a, b, pasta + "/Malhas/Estrada_" + k + ".asset");
                Objeto(raiz, "Estrada " + k, estrada, mEstr, LayerPista, true);
                var lancis = Lancis(a, b, pasta + "/Malhas/Lancis_" + k + ".asset");
                if (lancis != null) Objeto(raiz, "Lancis " + k, lancis, lan, LayerPista, true);
                var bermas = Bermas(a, b, pasta + "/Malhas/Bermas_" + k + ".asset");
                if (bermas != null) Objeto(raiz, "Bermas " + k, bermas, berma, LayerPista, true);
                var muros = Muros(a, b, pasta + "/Malhas/Muros_" + k + ".asset");
                if (muros != null) Objeto(raiz, "Muros " + k, muros, mur, LayerAmbiente, true);
                a = b;
            }
            // v0.7.1 SOLEIRAS: onde o chão muda (asfalto -> ladrilho -> relva...) o corte era "do nada". Agora há uma
            // soleira de metal com faixas amarelas de lado a lado, como à entrada de um edifício, e o corte fica com intenção.
            var soleira = ITMDecor.Mat("Soleira", new Color(0.62f, 0.64f, 0.68f), null, 0.75f);
            var faixaAm = ITMDecor.Mat("SoleiraFaixa", new Color(1f, 0.78f, 0.12f), null, 0.3f);
            for (int i = 0; i < N; i++)
            {
                int ant = (i - 1 + N) % N;
                if ((d.flags[i] & (INTERIOR | INTERIOR2)) == (d.flags[ant] & (INTERIOR | INTERIOR2))) continue;
                Vector3 c = (P[i] + P[ant]) * 0.5f + Vector3.up * 0.02f;
                float larg = (W[i] + W[ant]) + 0.4f;
                var rot = new Vector3(0, Yaw(i), 0);
                var g = ITMDecor.Prim(PrimitiveType.Cube, raiz, "Soleira", c, rot, new Vector3(larg, 0.03f, 0.9f), soleira);
                foreach (float o in new[] { -0.75f, 0.75f })
                    ITMDecor.Prim(PrimitiveType.Cube, raiz, "SoleiraFaixa", c + Frente[i] * o, rot, new Vector3(larg, 0.025f, 0.3f), faixaAm);
            }
            // pilares debaixo das pontes
            for (int i = 0; i < N; i += 8)
            {
                if ((d.flags[i] & PONTE) == 0 || (d.flags[i] & SEM_PILAR) != 0 || P[i].y < 3f) continue;
                foreach (int lado in new[] { -1, 1 })
                {
                    Vector3 q = P[i] + DirB[i] * lado * (W[i] - 0.5f);
                    float chao = ChaoEm(q);
                    float alt = q.y - 0.6f - chao;
                    if (alt < 1f) continue;
                    var pil = ITMDecor.Prim(PrimitiveType.Cube, raiz, "Pilar", new Vector3(q.x, chao + alt * 0.5f, q.z), new Vector3(0, Yaw(i), 0), new Vector3(1.2f, alt, 1.6f), betao, true);
                }
            }
        }

        static float Yaw(int i) { return Mathf.Atan2(Frente[i].x, Frente[i].z) * Mathf.Rad2Deg; }

        // Uma peça de cenário com esta base (retângulo rodado) e alturas invade a zona de condução?
        // (estrada + berma até ao muro, do chão até 4,5 m acima). Usado para não pôr cenário no meio da pista.
        public static bool InvadePista(Vector3 centro, float yaw, float largura, float fundo, float y0, float y1, out float yPista)
        {
            yPista = float.MaxValue;
            if (P == null || N == 0) return false;
            bool invade = false;
            var r = Quaternion.Euler(0f, yaw, 0f);
            Vector3 ex1 = r * Vector3.right, ez = r * Vector3.forward;
            int nu = Mathf.Clamp(Mathf.CeilToInt(largura / 2f), 1, 60), nv = Mathf.Clamp(Mathf.CeilToInt(fundo / 2f), 1, 60);
            float raio = Mathf.Sqrt(largura * largura + fundo * fundo) * 0.5f;
            for (int i = 0; i < N; i++)
            {
                // despiste rápido: amostra longe de toda a peça
                float dx0 = P[i].x - centro.x, dz0 = P[i].z - centro.z;
                float lim = raio + W[i] + 2f;
                if (dx0 * dx0 + dz0 * dz0 > lim * lim) continue;
                if (y1 < P[i].y - 0.25f || y0 > P[i].y + 4.5f) continue;
                for (int a = 0; a <= nu; a++)
                    for (int b = 0; b <= nv; b++)
                    {
                        Vector3 q = centro + ex1 * ((a / (float)nu - 0.5f) * largura) + ez * ((b / (float)nv - 0.5f) * fundo);
                        float dx = q.x - P[i].x, dz = q.z - P[i].z;
                        float lat = Mathf.Abs(dx * Dir[i].x + dz * Dir[i].z);
                        float lon = Mathf.Abs(dx * Frente[i].x + dz * Frente[i].z);
                        if (lon < 1.6f && lat < W[i] + 0.9f) { invade = true; yPista = Mathf.Min(yPista, P[i].y); a = nu + 1; break; }
                    }
            }
            return invade;
        }

        // Ponto da estrada mais perto (altura e direção), para pousar peças rentes ao asfalto (placas turbo).
        public static bool PistaPerto(Vector3 q, out Vector3 ponto, out Vector3 frente)
        {
            ponto = q; frente = Vector3.forward;
            if (P == null || N == 0) return false;
            int melhor = -1; float md = float.MaxValue;
            for (int i = 0; i < N; i++)
            {
                float dx = P[i].x - q.x, dz = P[i].z - q.z, dy = P[i].y - q.y;
                float dd = dx * dx + dz * dz + dy * dy * 4f;
                if (dd < md) { md = dd; melhor = i; }
            }
            if (melhor < 0 || md > 15f * 15f) return false;
            ponto = P[melhor]; frente = Frente[melhor];
            return true;
        }

        public static float ChaoEm(Vector3 q)
        {
            RaycastHit hit;
            var t = Terrain.activeTerrain;
            if (t != null) return t.SampleHeight(q) + t.transform.position.y;
            if (Physics.Raycast(q + Vector3.up * 0.5f, Vector3.down, out hit, 200f, 1 << LayerChao)) return hit.point.y;
            return 0f;
        }

        static void Objeto(Transform pai, string n, Mesh m, Material mat, int layer, bool colisor)
        {
            var go = new GameObject(n);
            go.transform.SetParent(pai, false);
            go.layer = layer;
            go.AddComponent<MeshFilter>().sharedMesh = m;
            go.AddComponent<MeshRenderer>().sharedMaterial = mat;
            if (colisor) go.AddComponent<MeshCollider>().sharedMesh = m;
            GameObjectUtility.SetStaticEditorFlags(go, StaticEditorFlags.BatchingStatic);
        }

        static Mesh Guardar(Mesh m, string caminho)
        {
            m.RecalculateNormals();
            m.RecalculateBounds();
            AssetDatabase.DeleteAsset(caminho);
            AssetDatabase.CreateAsset(m, caminho);
            return m;
        }

        // faixa da estrada com "saia" dos lados (para não se ver o vão até ao terreno)
        // V2 "BATER EM NADA" NAS CURVAS ANGULARES: com a curva mais apertada do que a largura, a borda de dentro (muro,
        // lancil, berma, estrada) andava para TRÁS e a malha dobrava-se por cima da estrada. O muro dobrado fica de costas
        // para a câmara (invisível) mas o colisor continua lá: o kart batia "em nada" e era atirado para trás.
        // Agora a borda nunca recua: se o ponto novo ficar atrás do anterior, repete o anterior.
        static Vector3 Borda(int j, float lado, float off, ref Vector3 ant, ref bool tem)
        {
            Vector3 q = P[j] + DirB[j] * lado * off;
            if (tem && Vector3.Dot(q - ant, Frente[j]) < 0.02f) { q.x = ant.x; q.z = ant.z; }
            ant = q; tem = true;
            return q;
        }

        static Mesh Estrada(int a, int b, string caminho)
        {
            var v = new List<Vector3>(); var uv = new List<Vector2>(); var tri = new List<int>();
            float dist = 0f;
            Vector3 saiaE = Vector3.zero, saiaD = Vector3.zero;
            Vector3 antE = Vector3.zero, antD = Vector3.zero; bool temE = false, temD = false;
            for (int i = a; i <= b; i++)
            {
                int j = i % N;
                if (i > a) dist += Vector3.Distance(P[j], P[(j - 1 + N) % N]);
                Vector3 l = Borda(j, -1f, W[j], ref antE, ref temE), r = Borda(j, 1f, W[j], ref antD, ref temD);
                // saia inclinada (rampa suave) em vez de uma parede: quem sai da estrada consegue voltar a subir
                Vector3 sl = l - Dir[j] * 2.4f + Vector3.down * 0.8f, sr = r + Dir[j] * 2.4f + Vector3.down * 0.8f;
                // curva muito apertada: a saia do lado de dentro andava para trás e dobrava-se (via-se um buraco)
                if (i > a)
                {
                    if (Vector3.Dot(sl - saiaE, Frente[j]) < 0.02f) sl = saiaE;
                    if (Vector3.Dot(sr - saiaD, Frente[j]) < 0.02f) sr = saiaD;
                }
                saiaE = sl; saiaD = sr;
                v.Add(l); v.Add(r); v.Add(sl); v.Add(sr);
                float vv = dist / 10f;
                uv.Add(new Vector2(0, vv)); uv.Add(new Vector2(1, vv)); uv.Add(new Vector2(0, vv)); uv.Add(new Vector2(1, vv));
                if (i > a)
                {
                    int o = (i - a) * 4, p = o - 4;
                    // superfície
                    tri.AddRange(new[] { p, o, p + 1, p + 1, o, o + 1 });
                    // saia esquerda e direita
                    tri.AddRange(new[] { p + 2, o + 2, p, p, o + 2, o });
                    tri.AddRange(new[] { p + 1, o + 1, p + 3, p + 3, o + 1, o + 3 });
                }
            }
            var m = new Mesh { name = "Estrada", indexFormat = IndexFormat.UInt32 };
            m.SetVertices(v); m.SetUVs(0, uv); m.SetTriangles(tri, 0);
            return Guardar(m, caminho);
        }

        static Mesh Lancis(int a, int b, string caminho)
        {
            var v = new List<Vector3>(); var uv = new List<Vector2>(); var tri = new List<int>();
            const float larg = 1.0f, alt = 0.08f;
            for (int lado = -1; lado <= 1; lado += 2)
            {
                bool aberto = false;
                float dist = 0;
                Vector3 a0 = Vector3.zero, a1 = Vector3.zero; bool t0 = false, t1 = false;
                for (int i = a; i <= b; i++)
                {
                    int j = i % N;
                    bool tem = (d.flags[j] & LANCIL) != 0;
                    if (!tem) { aberto = false; t0 = t1 = false; continue; }
                    dist += 1f;
                    Vector3 dentro = Borda(j, lado, W[j], ref a0, ref t0) + Vector3.up * alt;
                    Vector3 fora = Borda(j, lado, W[j] + larg, ref a1, ref t1) + Vector3.up * alt;
                    int o = v.Count;
                    v.Add(dentro); v.Add(fora); v.Add(fora + Vector3.down * 0.7f);
                    uv.Add(new Vector2(0, dist * 0.5f)); uv.Add(new Vector2(1, dist * 0.5f)); uv.Add(new Vector2(1, dist * 0.5f));
                    if (aberto)
                    {
                        int p = o - 3;
                        if (lado > 0) tri.AddRange(new[] { p, o, p + 1, p + 1, o, o + 1, p + 1, o + 1, p + 2, p + 2, o + 1, o + 2 });
                        else tri.AddRange(new[] { p, p + 1, o, p + 1, o + 1, o, p + 1, p + 2, o + 1, p + 2, o + 2, o + 1 });
                    }
                    aberto = true;
                }
            }
            if (tri.Count == 0) return null;
            var m = new Mesh { name = "Lancis", indexFormat = IndexFormat.UInt32 };
            m.SetVertices(v); m.SetUVs(0, uv); m.SetTriangles(tri, 0);
            return Guardar(m, caminho);
        }

        // berma: chão da estrada até ao muro, para nenhum kart ficar preso no vão entre a pista e o muro
        const float MuroAfast = 1.15f;
        static Mesh Bermas(int a, int b, string caminho)
        {
            var v = new List<Vector3>(); var uv = new List<Vector2>(); var tri = new List<int>();
            for (int lado = -1; lado <= 1; lado += 2)
            {
                int semMuro = lado < 0 ? SEM_MURO_E : SEM_MURO_D;
                bool aberto = false;
                float dist = 0;
                Vector3 a0 = Vector3.zero, a1 = Vector3.zero; bool t0 = false, t1 = false;
                for (int i = a; i <= b; i++)
                {
                    int j = i % N;
                    if ((d.flags[j] & semMuro) != 0) { aberto = false; t0 = t1 = false; continue; }
                    if (i > a) dist += Vector3.Distance(P[j], P[(j - 1 + N) % N]);
                    Vector3 dentro = Borda(j, lado, W[j] - 0.05f, ref a0, ref t0) + Vector3.up * 0.01f;
                    Vector3 fora = Borda(j, lado, W[j] + MuroAfast + 0.15f, ref a1, ref t1) + Vector3.up * 0.01f;
                    int o = v.Count;
                    v.Add(dentro); v.Add(fora); v.Add(fora + Vector3.down * 0.9f);
                    float u = dist / 4f;
                    uv.Add(new Vector2(0, u)); uv.Add(new Vector2(0.3f, u)); uv.Add(new Vector2(0.5f, u));
                    if (aberto)
                    {
                        int p = o - 3;
                        if (lado > 0) tri.AddRange(new[] { p, o, p + 1, p + 1, o, o + 1, p + 1, o + 1, p + 2, p + 2, o + 1, o + 2 });
                        else tri.AddRange(new[] { p, p + 1, o, p + 1, o + 1, o, p + 1, p + 2, o + 1, p + 2, o + 2, o + 1 });
                    }
                    aberto = true;
                }
            }
            if (tri.Count == 0) return null;
            var m = new Mesh { name = "Bermas", indexFormat = IndexFormat.UInt32 };
            m.SetVertices(v); m.SetUVs(0, uv); m.SetTriangles(tri, 0);
            return Guardar(m, caminho);
        }

        static Mesh Muros(int a, int b, string caminho)
        {
            var v = new List<Vector3>(); var uv = new List<Vector2>(); var tri = new List<int>();
            const float alt = 1.0f, esp = 0.45f, afast = MuroAfast;
            for (int lado = -1; lado <= 1; lado += 2)
            {
                int semMuro = lado < 0 ? SEM_MURO_E : SEM_MURO_D;
                bool aberto = false;
                float dist = 0;
                Vector3 a0 = Vector3.zero, a1 = Vector3.zero; bool t0 = false, t1 = false;
                for (int i = a; i <= b; i++)
                {
                    int j = i % N;
                    if ((d.flags[j] & semMuro) != 0) { aberto = false; t0 = t1 = false; continue; }
                    if (i > a) dist += Vector3.Distance(P[j], P[(j - 1 + N) % N]);
                    Vector3 b0 = Borda(j, lado, W[j] + afast, ref a0, ref t0);
                    Vector3 b1 = Borda(j, lado, W[j] + afast + esp, ref a1, ref t1);
                    float chao = Mathf.Min(b0.y, b1.y) - 0.6f;
                    int o = v.Count;
                    // 0 base dentro, 1 topo dentro, 2 topo fora, 3 base fora
                    v.Add(new Vector3(b0.x, chao, b0.z)); v.Add(b0 + Vector3.up * alt); v.Add(b1 + Vector3.up * alt); v.Add(new Vector3(b1.x, chao, b1.z));
                    float u = dist / 4f;
                    uv.Add(new Vector2(u, 0)); uv.Add(new Vector2(u, 1)); uv.Add(new Vector2(u, 1)); uv.Add(new Vector2(u, 0));
                    if (aberto)
                    {
                        int p = o - 4;
                        for (int f = 0; f < 3; f++)
                        {
                            int c0 = p + f, c1 = p + f + 1, n0 = o + f, n1 = o + f + 1;
                            if (lado > 0) tri.AddRange(new[] { c0, n0, c1, c1, n0, n1 });
                            else tri.AddRange(new[] { c0, c1, n0, c1, n1, n0 });
                        }
                    }
                    aberto = true;
                }
            }
            if (tri.Count == 0) return null;
            var m = new Mesh { name = "Muros", indexFormat = IndexFormat.UInt32 };
            m.SetVertices(v); m.SetUVs(0, uv); m.SetTriangles(tri, 0);
            return Guardar(m, caminho);
        }

        // ------------------------------------------------------------ partida, voltas, karts
        static void Corrida(Scene cena)
        {
            Quaternion Rot(int i) { return Quaternion.LookRotation(Frente[i], Vector3.up); }

            var meta = Raiz(cena, "StartFinishLine");
            if (meta != null)
            {
                meta.transform.SetPositionAndRotation(P[0] + Vector3.up * 0.16f, Rot(0));
                meta.transform.localScale = new Vector3((2 * W[0] + 2) / 13.6f, 1, 1);
                Camada(meta, LayerIgnorar);
            }

            var objVoltas = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(PrefabVoltas));
            objVoltas.transform.position = Vector3.zero;
            var ocl = objVoltas.GetComponent<ObjectiveCompleteLaps>();
            if (ocl != null)
            {
                ocl.lapsToComplete = d.fim > 0 ? 1 : 3;
                ocl.title = d.fim > 0 ? "Chega à meta lá em baixo!" : "Completa as 3 voltas!";
                EditorUtility.SetDirty(ocl);
            }

            var raizVoltas = new GameObject("ITM_CheckpointsVolta").transform;
            var pfCv = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabCheckpointVolta);
            foreach (int i in d.voltas)
            {
                var go = (GameObject)PrefabUtility.InstantiatePrefab(pfCv);
                go.transform.SetParent(raizVoltas, false);
                go.transform.SetPositionAndRotation(P[i], Rot(i));
                go.transform.localScale = new Vector3((2 * W[i] + 6) / 10.14f, 1.4f, 1);
                Camada(go, LayerIgnorar);
                // 23/12: arco em treliça com fita de luz (o do Karting era um tubo azul liso; fica só o gatilho)
                bool partida = i < 8 || i > P.Length - 8;   // na partida já está o pórtico
                var arco = partida ? null : ITMDecor.PecaSolta(raizVoltas, "cr_setor", P[i], Rot(i), new Vector3((2 * W[i] + 5f) / 19.4f, 1f, 1f));
                if (arco != null) Camada(arco, LayerIgnorar); if (arco != null || partida) { foreach (var rr in go.GetComponentsInChildren<Renderer>(true)) rr.enabled = false; }
            }

            var raizIA = new GameObject("ITM_CheckpointsIA").transform;
            var cols = new List<Collider>();
            foreach (int i in d.ia)
            {
                var go = new GameObject("CheckpointIA " + cols.Count);
                go.layer = LayerCheckpointsIA;
                go.transform.SetParent(raizIA, false);
                go.transform.SetPositionAndRotation(P[i] + Vector3.up * 1.7f, Rot(i));
                go.transform.localScale = new Vector3(2 * W[i] + 3, 4f, 0.5f);
                var bc = go.AddComponent<BoxCollider>();
                bc.isTrigger = true;
                cols.Add(bc);
            }

            var g = d.grelha;
            var jogador = Raiz(cena, "KartClassic_Player");
            ArcadeKart kartJogador = null;
            if (jogador != null)
            {
                jogador.transform.SetPositionAndRotation(new Vector3(g[0], g[1] + 0.3f, g[2]), Quaternion.Euler(0, g[3], 0));
                kartJogador = jogador.GetComponent<ArcadeKart>();
            }
            var raizBots = new GameObject("ITM_Bots").transform;
            var pfBot = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabBot);
            for (int i = 1; i < g.Length / 4; i++)
            {
                var bot = (GameObject)PrefabUtility.InstantiatePrefab(pfBot);
                bot.name = "Bot " + i;
                bot.transform.SetParent(raizBots, false);
                bot.transform.SetPositionAndRotation(new Vector3(g[i * 4], g[i * 4 + 1] + 0.3f, g[i * 4 + 2]), Quaternion.Euler(0, g[i * 4 + 3], 0));
                foreach (var t in bot.GetComponentsInChildren<Transform>(true))
                    if (t.CompareTag("Player")) t.gameObject.tag = "Untagged";
                ConfigurarAgente(bot, cols);
            }

            Vector3 fwd = Quaternion.Euler(0, g[3], 0) * Vector3.forward;
            Vector3 camPos = new Vector3(g[0], g[1], g[2]) - fwd * 8.8f + Vector3.up * 3.8f;
            foreach (var n in new[] { "CinemachineVirtualCamera", "Main Camera" })
            {
                var cam = Raiz(cena, n);
                if (cam != null && n == "Main Camera") cam.tag = "MainCamera";   // 21/12: vinha sem etiqueta (Camera.main dava null)
                if (cam != null) cam.transform.SetPositionAndRotation(camPos, Quaternion.LookRotation(fwd + Vector3.down * 0.25f));
            }
            if (kartJogador != null)
                foreach (var gfm in UnityEngine.Object.FindObjectsByType<GameFlowManager>(FindObjectsSortMode.InstanceID)) { gfm.playerKart = kartJogador; EditorUtility.SetDirty(gfm); }

            var gp = new GameObject("ITM_GestorPista");
            var pista = gp.AddComponent<ITMPista>();
            pista.pontos = (Vector3[])P.Clone();
            pista.larguras = (float[])W.Clone();
            pista.voltas = d.fim > 0 ? 1 : 3;
            pista.fimIdx = d.fim;
            pista.foraDaPista = 16f;
        }

        static void ConfigurarAgente(GameObject bot, List<Collider> cols)
        {
            MonoBehaviour agente = null;
            foreach (var mb in bot.GetComponentsInChildren<MonoBehaviour>(true))
                if (mb != null && mb.GetType().Name == "KartAgent") { agente = mb; break; }
            if (agente == null) return;
            var so = new SerializedObject(agente);
            var arr = so.FindProperty("Colliders");
            arr.arraySize = cols.Count;
            for (int i = 0; i < cols.Count; i++) arr.GetArrayElementAtIndex(i).objectReferenceValue = cols[i];
            var ini = so.FindProperty("InitCheckpointIndex");
            if (ini != null) ini.intValue = cols.Count - 1;
            var modo = so.FindProperty("Mode");
            if (modo != null) modo.enumValueIndex = 1;
            so.ApplyModifiedPropertiesWithoutUndo();
        }
    }
}
