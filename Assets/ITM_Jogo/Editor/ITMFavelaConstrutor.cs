using System.Collections.Generic;
using System.IO;
using KartGame.KartSystems;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;
using O = ITMJogo.Editor.ITMFavelaDados.Obj;

namespace ITMJogo.Editor
{
    // Constrói a pista "Favela do Rio" no estilo das pistas do Karting Microgame:
    // copia a MainScene, troca a pista oval pelas peças modulares do kit (com o traçado gerado),
    // põe 3 bots, voltas, checkpoints e todo o cenário (favela nos morros, Cristo, cascata,
    // dirigível, arco "KART", muro do grafite, chevrons, pneus, candeeiros, palmeiras, moedas e caixas "?").
    static class ITMFavelaConstrutor
    {
        const string Origem = "Assets/Karting/Scenes/MainScene.unity";
        const string Destino = ITMJogoMenu.PastaCenas + "/ITM_Favela.unity";
        const string PastaGerado = "Assets/ITM_Jogo/Favela/Gerado";
        const string PastaTex = "Assets/ITM_Jogo/Favela/Texturas/";
        const string PrefabReta = "Assets/Karting/ModularTrackKit/Prefabs/ModularTrackStraight.prefab";
        const string PrefabCurva = "Assets/Karting/ModularTrackKit/Prefabs/ModularTrackCurveLarge.prefab";
        const string PrefabVoltas = "Assets/Karting/Prefabs/GameModes/ObjectiveLaps.prefab";
        const string PrefabCheckpointVolta = "Assets/Karting/Prefabs/Props/LapCheckpoint.prefab";
        const string PrefabBot = "Assets/Karting/Prefabs/KartClassic/KartClassic_MLAgent.prefab";

        const int LayerIgnorar = 2, LayerAmbiente = 10, LayerCheckpointsIA = 14;
        const float AlturaKart = 0.25f;

        static readonly Color[] CoresCasas =
        {
            new Color(0.93f, 0.36f, 0.58f), new Color(0.99f, 0.82f, 0.25f), new Color(0.25f, 0.80f, 0.80f), new Color(0.98f, 0.56f, 0.20f),
            new Color(0.60f, 0.86f, 0.25f), new Color(0.60f, 0.38f, 0.82f), new Color(0.88f, 0.26f, 0.24f), new Color(0.30f, 0.50f, 0.92f),
        };

        static Mesh malhaCubo, malhaCilindro, malhaEsfera, malhaQuad;
        static System.Random rnd;

        public static void Construir(bool avisar)
        {
            ITMJogoMenu.CriarPasta(ITMJogoMenu.PastaCenas);
            ITMJogoMenu.CriarPasta(PastaGerado + "/Materiais");
            ITMJogoMenu.CriarPasta(PastaGerado + "/Malhas");
            if (!File.Exists(Origem)) { EditorUtility.DisplayDialog("ITM Kart", "Não encontrei " + Origem, "OK"); return; }

            AssetDatabase.ImportAsset("Assets/ITM_Jogo/Favela/Texturas", ImportAssetOptions.ImportRecursive);
            if (File.Exists(Destino)) AssetDatabase.DeleteAsset(Destino);
            AssetDatabase.CopyAsset(Origem, Destino);
            AssetDatabase.Refresh();
            var cena = EditorSceneManager.OpenScene(Destino, OpenSceneMode.Single);
            rnd = new System.Random(2026);
            ObterMalhasPrimitivas();

            try
            {
                EditorUtility.DisplayProgressBar("ITM Kart", "A limpar a cena...", 0.05f);
                Limpar(cena);
                EditorUtility.DisplayProgressBar("ITM Kart", "A montar a pista...", 0.15f);
                var pontos = MontarPista();
                EditorUtility.DisplayProgressBar("ITM Kart", "Karts, bots e voltas...", 0.3f);
                MontarCorrida(cena, pontos);
                EditorUtility.DisplayProgressBar("ITM Kart", "A construir a favela...", 0.45f);
                MontarCenario();
                EditorUtility.DisplayProgressBar("ITM Kart", "A guardar...", 0.95f);
            }
            finally { EditorUtility.ClearProgressBar(); }

            RenderSettings.fog = true;
            RenderSettings.fogMode = FogMode.Linear;
            RenderSettings.fogColor = new Color(0.72f, 0.84f, 0.95f);
            RenderSettings.fogStartDistance = 220f;
            RenderSettings.fogEndDistance = 750f;

            EditorSceneManager.MarkSceneDirty(cena);
            EditorSceneManager.SaveScene(cena);
            AssetDatabase.SaveAssets();
            if (avisar) EditorUtility.DisplayDialog("ITM Kart", "Pista da Favela criada em " + Destino + ".\nCarrega no Play para testar (ou usa ITM > Jogo > 3. Configurar Build Settings para a ligar ao menu).", "Bora!");
        }

        // ------------------------------------------------------------ limpeza
        static void Limpar(Scene cena)
        {
            foreach (var go in cena.GetRootGameObjects())
            {
                string n = go.name;
                if (n == "OvalTrack" || n == "AdditionalTrack" || n.StartsWith("Checkpoint") || n == "ObjectiveTimeLimit")
                    Object.DestroyImmediate(go);
            }
            var amb = Raiz(cena, "Environment");
            if (amb != null)
            {
                foreach (var nome in new[] { "Trees", "Stones", "Hills" })
                {
                    var t = amb.transform.Find(nome);
                    if (t != null) Object.DestroyImmediate(t.gameObject);
                }
                var mc = amb.GetComponent<MeshCombiner>();
                if (mc != null) { mc.combineParents.RemoveAll(g => g == null); EditorUtility.SetDirty(mc); }
            }
        }

        static GameObject Raiz(Scene cena, string nome)
        {
            foreach (var go in cena.GetRootGameObjects()) if (go.name == nome) return go;
            return null;
        }

        // ------------------------------------------------------------ pista
        static Vector3[] MontarPista()
        {
            var raiz = new GameObject("ITM_Pista_Favela").transform;
            var reta = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabReta);
            var curva = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabCurva);
            var d = ITMFavelaDados.Pecas;
            for (int i = 0; i < d.Length; i += 4)
            {
                var pf = d[i] < 0.5f ? reta : curva;
                var go = (GameObject)PrefabUtility.InstantiatePrefab(pf);
                go.transform.SetParent(raiz, false);
                go.transform.localPosition = new Vector3(d[i + 1], 0f, d[i + 2]);
                go.transform.localRotation = Quaternion.Euler(0f, d[i + 3], 0f);
                go.name = (d[i] < 0.5f ? "Reta " : "Curva ") + (i / 4);
            }
            var c = ITMFavelaDados.Centro;
            var pts = new Vector3[c.Length / 3];
            for (int i = 0; i < pts.Length; i++) pts[i] = new Vector3(c[i * 3], 0f, c[i * 3 + 1]);
            return pts;
        }

        static void Camada(GameObject g, int layer)
        {
            foreach (var t in g.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = layer;
        }

        static Quaternion Yaw(float y) { return Quaternion.Euler(0f, y, 0f); }

        // ------------------------------------------------------------ karts, bots, voltas
        static void MontarCorrida(Scene cena, Vector3[] pontos)
        {
            var g = ITMFavelaDados.Grelha;
            var p = ITMFavelaDados.Partida;
            Vector3 posPartida = new Vector3(p[0], 0f, p[1]);
            float yawPartida = p[2];

            // linha de partida/meta (prefab que já estava na MainScene)
            var meta = Raiz(cena, "StartFinishLine");
            if (meta != null)
            {
                meta.transform.SetPositionAndRotation(posPartida + Vector3.up * 0.16f, Yaw(yawPartida));
                Camada(meta, LayerIgnorar);
            }

            // objetivo: 3 voltas
            var objVoltas = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(PrefabVoltas));
            objVoltas.transform.position = Vector3.zero;
            var ocl = objVoltas.GetComponent<ObjectiveCompleteLaps>();
            if (ocl != null)
            {
                ocl.lapsToComplete = 3;
                ocl.title = "Completa as 3 voltas!";
                EditorUtility.SetDirty(ocl);
            }

            // checkpoints de volta (os triggers que contam a volta)
            var raizVoltas = new GameObject("ITM_CheckpointsVolta").transform;
            var cv = ITMFavelaDados.CheckpointsVolta;
            var pfCv = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabCheckpointVolta);
            for (int i = 0; i < cv.Length; i += 3)
            {
                var go = (GameObject)PrefabUtility.InstantiatePrefab(pfCv);
                go.name = "LapCheckpoint " + (i / 3 + 1);
                go.transform.SetParent(raizVoltas, false);
                go.transform.SetPositionAndRotation(new Vector3(cv[i], 0f, cv[i + 1]), Yaw(cv[i + 2]));
                go.transform.localScale = new Vector3(1.8f, 1f, 1f);
                Camada(go, LayerIgnorar);
            }

            // checkpoints da IA (os bots seguem-nos por ordem)
            var raizIA = new GameObject("ITM_CheckpointsIA").transform;
            var ia = ITMFavelaDados.CheckpointsIA;
            var cols = new List<Collider>();
            for (int i = 0; i < ia.Length; i += 3)
            {
                var go = new GameObject("CheckpointIA " + (i / 3));
                go.layer = LayerCheckpointsIA;
                go.transform.SetParent(raizIA, false);
                go.transform.SetPositionAndRotation(new Vector3(ia[i], 1.7f, ia[i + 1]), Yaw(ia[i + 2]));
                go.transform.localScale = new Vector3(14f, 3f, 0.5f);
                var bc = go.AddComponent<BoxCollider>();
                bc.isTrigger = true;
                cols.Add(bc);
            }

            // jogador
            var jogador = Raiz(cena, "KartClassic_Player");
            ArcadeKart kartJogador = null;
            if (jogador != null)
            {
                jogador.transform.SetPositionAndRotation(new Vector3(g[0], AlturaKart, g[1]), Yaw(g[2]));
                kartJogador = jogador.GetComponent<ArcadeKart>();
            }

            // bots
            var raizBots = new GameObject("ITM_Bots").transform;
            var pfBot = AssetDatabase.LoadAssetAtPath<GameObject>(PrefabBot);
            for (int i = 1; i < g.Length / 3; i++)
            {
                var bot = (GameObject)PrefabUtility.InstantiatePrefab(pfBot);
                bot.name = "Bot " + i;
                bot.transform.SetParent(raizBots, false);
                bot.transform.SetPositionAndRotation(new Vector3(g[i * 3], AlturaKart, g[i * 3 + 1]), Yaw(g[i * 3 + 2]));
                // os bots não podem ter a tag Player (senão contavam as voltas do jogador)
                foreach (var t in bot.GetComponentsInChildren<Transform>(true))
                    if (t.CompareTag("Player")) t.gameObject.tag = "Untagged";
                ConfigurarAgente(bot, cols);
            }

            // câmara atrás do jogador
            Vector3 fwd = Yaw(g[2]) * Vector3.forward;
            Vector3 camPos = new Vector3(g[0], 0f, g[1]) - fwd * 6f + Vector3.up * 3f;
            foreach (var n in new[] { "CinemachineVirtualCamera", "Main Camera" })
            {
                var cam = Raiz(cena, n);
                if (cam != null) cam.transform.SetPositionAndRotation(camPos, Quaternion.LookRotation(fwd + Vector3.down * 0.25f));
            }

            // o GameFlowManager tem de saber qual é o kart do jogador
            if (kartJogador != null)
            {
                foreach (var gfm in Object.FindObjectsOfType<GameFlowManager>())
                {
                    gfm.playerKart = kartJogador;
                    EditorUtility.SetDirty(gfm);
                }
            }

            // gestor da pista (posição, moedas, voltar à pista)
            var gp = new GameObject("ITM_GestorPista");
            var pista = gp.AddComponent<ITMPista>();
            pista.pontos = pontos;
            pista.voltas = 3;
        }

        static void ConfigurarAgente(GameObject bot, List<Collider> cols)
        {
            MonoBehaviour agente = null;
            foreach (var mb in bot.GetComponentsInChildren<MonoBehaviour>(true))
                if (mb != null && mb.GetType().Name == "KartAgent") { agente = mb; break; }
            if (agente == null) { Debug.LogWarning("ITM: o bot não tem KartAgent."); return; }
            var so = new SerializedObject(agente);
            var arr = so.FindProperty("Colliders");
            arr.arraySize = cols.Count;
            for (int i = 0; i < cols.Count; i++) arr.GetArrayElementAtIndex(i).objectReferenceValue = cols[i];
            var ini = so.FindProperty("InitCheckpointIndex");
            if (ini != null) ini.intValue = cols.Count - 1;
            var modo = so.FindProperty("Mode");
            if (modo != null) modo.enumValueIndex = 1; // Inferencing
            so.ApplyModifiedPropertiesWithoutUndo();
        }

        // ------------------------------------------------------------ materiais e malhas
        static void ObterMalhasPrimitivas()
        {
            foreach (var t in new[] { PrimitiveType.Cube, PrimitiveType.Cylinder, PrimitiveType.Sphere, PrimitiveType.Quad })
            {
                var g = GameObject.CreatePrimitive(t);
                var m = g.GetComponent<MeshFilter>().sharedMesh;
                if (t == PrimitiveType.Cube) malhaCubo = m;
                else if (t == PrimitiveType.Cylinder) malhaCilindro = m;
                else if (t == PrimitiveType.Sphere) malhaEsfera = m;
                else malhaQuad = m;
                Object.DestroyImmediate(g);
            }
        }

        static readonly Dictionary<string, Material> mats = new Dictionary<string, Material>();

        static Material Mat(string nome, Color cor, string tex = null, float brilho = 0.15f, Color? emissao = null, Vector2? tiling = null, bool recorte = false, float metal = 0f)
        {
            string caminho = PastaGerado + "/Materiais/" + nome + ".mat";
            Material m;
            if (mats.TryGetValue(nome, out m) && m != null) return m;
            m = AssetDatabase.LoadAssetAtPath<Material>(caminho);
            bool novo = m == null;
            var sh = Shader.Find("Universal Render Pipeline/Lit");
            if (sh == null) sh = Shader.Find("Standard");
            if (novo) m = new Material(sh);
            else m.shader = sh;
            m.SetColor("_BaseColor", cor);
            m.color = cor;
            Texture2D t = null;
            if (tex != null)
            {
                t = AssetDatabase.LoadAssetAtPath<Texture2D>(tex.StartsWith("Assets/") ? tex : PastaTex + tex + ".png");
                if (t != null) { m.SetTexture("_BaseMap", t); m.mainTexture = t; }
            }
            Vector2 til = tiling ?? Vector2.one;
            m.SetTextureScale("_BaseMap", til);
            m.mainTextureScale = til;
            m.SetFloat("_Smoothness", brilho);
            m.SetFloat("_Metallic", metal);
            if (emissao.HasValue)
            {
                m.EnableKeyword("_EMISSION");
                m.SetColor("_EmissionColor", emissao.Value);
                if (t != null) m.SetTexture("_EmissionMap", t);
                m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeEmissive;
            }
            else m.DisableKeyword("_EMISSION");
            if (recorte)
            {
                m.SetFloat("_AlphaClip", 1f);
                m.SetFloat("_Cutoff", 0.5f);
                m.EnableKeyword("_ALPHATEST_ON");
                m.SetOverrideTag("RenderType", "TransparentCutout");
                m.renderQueue = (int)RenderQueue.AlphaTest;
                m.SetFloat("_Cull", 0f); // dos dois lados
            }
            if (novo) AssetDatabase.CreateAsset(m, caminho);
            else EditorUtility.SetDirty(m);
            mats[nome] = m;
            return m;
        }

        // Cria uma primitiva já com material; sem colisor, a não ser que se peça.
        static GameObject Prim(PrimitiveType tipo, Transform pai, string nome, Vector3 pos, Vector3 rot, Vector3 esc, Material m, bool colisor = false)
        {
            var g = GameObject.CreatePrimitive(tipo);
            g.name = nome;
            g.transform.SetParent(pai, false);
            g.transform.localPosition = pos;
            g.transform.localRotation = Quaternion.Euler(rot);
            g.transform.localScale = esc;
            g.GetComponent<Renderer>().sharedMaterial = m;
            var c = g.GetComponent<Collider>();
            if (!colisor && c != null) Object.DestroyImmediate(c);
            else if (c != null) g.layer = LayerAmbiente;
            return g;
        }

        static Transform Grupo(Transform pai, string nome, float x, float y, float z, float yaw)
        {
            var g = new GameObject(nome).transform;
            g.SetParent(pai, false);
            g.localPosition = new Vector3(x, y, z);
            g.localRotation = Yaw(yaw);
            return g;
        }

        static float R(float a, float b) { return a + (float)rnd.NextDouble() * (b - a); }

        // Junta muitas peças numa malha por material (muito mais leve para o jogo).
        class Juntador
        {
            readonly Dictionary<Material, List<CombineInstance>> grupos = new Dictionary<Material, List<CombineInstance>>();
            public void Add(Mesh m, Matrix4x4 mtx, Material mat)
            {
                List<CombineInstance> l;
                if (!grupos.TryGetValue(mat, out l)) grupos[mat] = l = new List<CombineInstance>();
                l.Add(new CombineInstance { mesh = m, transform = mtx });
            }
            public void Criar(Transform pai, string nome)
            {
                int k = 0;
                foreach (var kv in grupos)
                {
                    var mesh = new Mesh { name = nome + "_" + k, indexFormat = IndexFormat.UInt32 };
                    mesh.CombineMeshes(kv.Value.ToArray(), true, true);
                    mesh.RecalculateBounds();
                    string caminho = PastaGerado + "/Malhas/" + nome + "_" + k + ".asset";
                    AssetDatabase.DeleteAsset(caminho);
                    AssetDatabase.CreateAsset(mesh, caminho);
                    var go = new GameObject(nome + "_" + kv.Key.name);
                    go.transform.SetParent(pai, false);
                    go.AddComponent<MeshFilter>().sharedMesh = mesh;
                    go.AddComponent<MeshRenderer>().sharedMaterial = kv.Key;
                    GameObjectUtility.SetStaticEditorFlags(go, StaticEditorFlags.BatchingStatic | StaticEditorFlags.OccluderStatic | StaticEditorFlags.OccludeeStatic);
                    k++;
                }
            }
        }

        // ------------------------------------------------------------ cenário
        static void MontarCenario()
        {
            var raiz = new GameObject("ITM_Favela_Cenario").transform;
            var itens = new GameObject("ITM_Itens").transform;
            var casas = new Juntador();

            var objs = ITMFavelaDados.Objetos;
            for (int i = 0; i < objs.Length; i++)
            {
                if (i % 50 == 0) EditorUtility.DisplayProgressBar("ITM Kart", "A construir a favela... (" + i + "/" + objs.Length + ")", 0.45f + 0.5f * i / objs.Length);
                var o = objs[i];
                switch (o.t)
                {
                    case "casa": Casa(casas, o); break;
                    case "monte": Monte(raiz, o); break;
                    case "montanha": Montanha(raiz, o); break;
                    case "cristo": Cristo(raiz, o); break;
                    case "rocha": Rocha(raiz, o); break;
                    case "cascata": Cascata(raiz, o); break;
                    case "grafite": Grafite(raiz, o); break;
                    case "arco": Arco(raiz, o); break;
                    case "dirigivel": Dirigivel(raiz, o); break;
                    case "chevron": Chevron(raiz, o); break;
                    case "pneus": Pneus(raiz, o); break;
                    case "candeeiro": Candeeiro(raiz, o); break;
                    case "palmeira": Palmeira(raiz, o); break;
                    case "moeda": Moeda(itens, o); break;
                    case "caixa": Caixa(itens, o); break;
                }
            }
            var raizCasas = new GameObject("Casas (juntas)").transform;
            raizCasas.SetParent(raiz, false);
            casas.Criar(raizCasas, "Favela_Casas");
        }

        static void Casa(Juntador j, O o)
        {
            var rot = Yaw(o.yaw);
            var basePos = new Vector3(o.x, o.y, o.z);
            Material parede = Mat("Casa_" + o.cor, CoresCasas[o.cor % CoresCasas.Length], "fachada", 0.1f);
            // corpo
            j.Add(malhaCubo, Matrix4x4.TRS(basePos + Vector3.up * (o.sy * 0.5f), rot, new Vector3(o.sx, o.sy, o.sz)), parede);
            // laje / telhado
            bool telha = rnd.NextDouble() < 0.35;
            var mLaje = telha ? Mat("Telha", new Color(0.70f, 0.32f, 0.18f), null, 0.2f) : Mat("Laje", new Color(0.62f, 0.60f, 0.57f), null, 0.05f);
            j.Add(malhaCubo, Matrix4x4.TRS(basePos + Vector3.up * (o.sy + 0.12f), rot, new Vector3(o.sx + 0.35f, 0.25f, o.sz + 0.35f)), mLaje);
            // caixa de água azul (clássico das favelas)
            if (rnd.NextDouble() < 0.33)
            {
                var off = rot * new Vector3(R(-o.sx * 0.25f, o.sx * 0.25f), 0, R(-o.sz * 0.25f, o.sz * 0.25f));
                j.Add(malhaCilindro, Matrix4x4.TRS(basePos + off + Vector3.up * (o.sy + 0.7f), Quaternion.identity, new Vector3(1.1f, 0.45f, 1.1f)), Mat("CaixaAgua", new Color(0.18f, 0.48f, 0.82f), null, 0.4f));
            }
            // toldo / varanda colorida de vez em quando
            if (rnd.NextDouble() < 0.25)
            {
                var c = CoresCasas[(o.cor + 3) % CoresCasas.Length];
                j.Add(malhaCubo, Matrix4x4.TRS(basePos + rot * new Vector3(0, o.sy * 0.55f, -o.sz * 0.5f - 0.5f), rot * Quaternion.Euler(-15, 0, 0), new Vector3(o.sx * 0.7f, 0.12f, 1.1f)), Mat("Toldo_" + ((o.cor + 3) % 8), c * 0.85f, null, 0.2f));
            }
        }

        static void Monte(Transform pai, O o)
        {
            var g = Prim(PrimitiveType.Sphere, pai, "Morro", new Vector3(o.x, o.y, o.z), Vector3.zero, new Vector3(o.sx, o.sy, o.sz), Mat("Morro", new Color(0.36f, 0.55f, 0.24f), null, 0.05f));
            g.layer = LayerAmbiente;
            g.AddComponent<MeshCollider>().sharedMesh = malhaEsfera;
            GameObjectUtility.SetStaticEditorFlags(g, StaticEditorFlags.BatchingStatic);
        }

        static void Montanha(Transform pai, O o)
        {
            var m = o.cor == 0 ? Mat("Montanha", new Color(0.30f, 0.50f, 0.25f), null, 0.05f) : Mat("MontanhaRocha", new Color(0.45f, 0.50f, 0.40f), null, 0.05f);
            var g = Prim(PrimitiveType.Sphere, pai, "Montanha", new Vector3(o.x, o.y, o.z), Vector3.zero, new Vector3(o.sx, o.sy, o.sz), m);
            GameObjectUtility.SetStaticEditorFlags(g, StaticEditorFlags.BatchingStatic);
            // manchas de rocha
            for (int i = 0; i < 4; i++)
            {
                float a = R(0, Mathf.PI * 2);
                var p = new Vector3(o.x + Mathf.Cos(a) * o.sx * 0.3f, o.y + o.sy * R(0.2f, 0.38f), o.z + Mathf.Sin(a) * o.sz * 0.3f - o.sz * 0.1f);
                Prim(PrimitiveType.Sphere, pai, "Rocha", p, new Vector3(0, R(0, 360), 0), new Vector3(o.sx * 0.3f, o.sy * 0.2f, o.sz * 0.25f), Mat("MontanhaRocha", new Color(0.45f, 0.50f, 0.40f), null, 0.05f));
            }
        }

        // Estátua estilizada de braços abertos no topo da montanha.
        static void Cristo(Transform pai, O o)
        {
            var g = Grupo(pai, "Estatua_Cristo", o.x, o.y, o.z, o.yaw);
            g.localScale = Vector3.one * 3f;
            var pedra = Mat("Pedra", new Color(0.90f, 0.88f, 0.83f), null, 0.2f);
            Prim(PrimitiveType.Cube, g, "Pedestal", new Vector3(0, 2f, 0), Vector3.zero, new Vector3(3.2f, 4f, 3.2f), pedra);
            Prim(PrimitiveType.Cylinder, g, "Manto", new Vector3(0, 9f, 0), Vector3.zero, new Vector3(2.4f, 5f, 2.2f), pedra);
            Prim(PrimitiveType.Cylinder, g, "MantoBaixo", new Vector3(0, 5.5f, 0), Vector3.zero, new Vector3(3f, 1.5f, 2.6f), pedra);
            Prim(PrimitiveType.Cube, g, "Bracos", new Vector3(0, 12.6f, 0), Vector3.zero, new Vector3(15f, 1.4f, 1.5f), pedra);
            Prim(PrimitiveType.Sphere, g, "Ombros", new Vector3(0, 12.8f, 0), Vector3.zero, new Vector3(3.4f, 2f, 2.2f), pedra);
            Prim(PrimitiveType.Sphere, g, "Cabeca", new Vector3(0, 14.9f, 0), Vector3.zero, new Vector3(1.7f, 2f, 1.8f), pedra);
            Prim(PrimitiveType.Sphere, g, "MaoE", new Vector3(-7.6f, 12.5f, 0), Vector3.zero, new Vector3(1f, 1.3f, 1f), pedra);
            Prim(PrimitiveType.Sphere, g, "MaoD", new Vector3(7.6f, 12.5f, 0), Vector3.zero, new Vector3(1f, 1.3f, 1f), pedra);
        }

        static void Rocha(Transform pai, O o)
        {
            var g = Grupo(pai, "Rochedo_Cascata", o.x, o.y, o.z, o.yaw);
            var m = Mat("Rochedo", new Color(0.52f, 0.47f, 0.41f), null, 0.1f);
            Prim(PrimitiveType.Cube, g, "Bloco", new Vector3(0, o.sy * 0.5f, 0), Vector3.zero, new Vector3(o.sx, o.sy, o.sz), m, true);
            // blocos à volta para parecer um penhasco (sem tapar a face da cascata, +x)
            var verde = Mat("Morro", new Color(0.36f, 0.55f, 0.24f), null, 0.05f);
            for (int i = 0; i < 7; i++)
            {
                float bx = R(-o.sx * 0.55f, o.sx * 0.15f), bz = R(-o.sz * 0.6f, o.sz * 0.6f);
                float bh = R(o.sy * 0.35f, o.sy * 0.95f);
                Prim(PrimitiveType.Cube, g, "Bloco", new Vector3(bx, bh * 0.5f, bz), new Vector3(R(-6, 6), R(0, 90), R(-6, 6)), new Vector3(R(7, 13), bh, R(7, 13)), m, true);
                Prim(PrimitiveType.Sphere, g, "Mato", new Vector3(bx, bh, bz), Vector3.zero, new Vector3(R(7, 12), R(2, 3.5f), R(7, 12)), verde);
            }
            Prim(PrimitiveType.Sphere, g, "Topo", new Vector3(0, o.sy, 0), Vector3.zero, new Vector3(o.sx * 1.05f, 5f, o.sz * 1.05f), verde);
            for (int i = 0; i < 6; i++)
                Prim(PrimitiveType.Sphere, g, "Pedra", new Vector3(R(-o.sx * 0.5f, o.sx * 0.5f), R(0.5f, 2f), R(-o.sz * 0.5f, o.sz * 0.5f)), new Vector3(R(0, 40), R(0, 360), 0), new Vector3(R(2, 5), R(1.5f, 4), R(2, 5)), m);
        }

        static void Cascata(Transform pai, O o)
        {
            // água a cair pela face do rochedo virada para a reta da partida (+x local)
            var g = Grupo(pai, "Cascata", o.x, o.y, o.z, o.yaw);
            var agua = Mat("Agua", new Color(0.65f, 0.88f, 1f), "agua", 0.9f, new Color(0.25f, 0.45f, 0.6f), new Vector2(1f, 3f));
            var queda = Prim(PrimitiveType.Quad, g, "Queda", new Vector3(13.08f, 11f, 1f), new Vector3(0, -90, 0), new Vector3(7f, 22f, 1f), agua);
            queda.AddComponent<ITMCascata>().velocidade = new Vector2(0f, 1.2f);
            var agua2 = Mat("AguaLago", new Color(0.35f, 0.70f, 0.95f), "agua", 0.95f, new Color(0.08f, 0.2f, 0.3f), new Vector2(3f, 3f));
            var lago = Prim(PrimitiveType.Cylinder, g, "Lago", new Vector3(18f, 0.06f, 1f), Vector3.zero, new Vector3(13f, 0.05f, 10f), agua2);
            lago.AddComponent<ITMCascata>().velocidade = new Vector2(0.05f, 0.08f);
            var espuma = Mat("Espuma", Color.white, null, 0.5f, new Color(0.3f, 0.3f, 0.3f));
            for (int i = 0; i < 7; i++)
                Prim(PrimitiveType.Sphere, g, "Espuma", new Vector3(14f + R(0, 2.5f), 0.3f, 1f + R(-3f, 3f)), Vector3.zero, Vector3.one * R(0.8f, 1.8f), espuma);
            var pedra = Mat("Rochedo", new Color(0.52f, 0.47f, 0.41f), null, 0.1f);
            for (int i = 0; i < 10; i++)
            {
                float a = i / 10f * Mathf.PI * 2f;
                Prim(PrimitiveType.Sphere, g, "Margem", new Vector3(18f + Mathf.Cos(a) * 6.7f, 0.3f, 1f + Mathf.Sin(a) * 5.2f), Vector3.zero, new Vector3(R(1.5f, 2.5f), R(0.8f, 1.4f), R(1.5f, 2.5f)), pedra);
            }
        }

        static void Grafite(Transform pai, O o)
        {
            var g = Grupo(pai, "Muro_Grafite", o.x, o.y, o.z, o.yaw);
            var tijolo = Mat("Tijolo", Color.white, "tijolo", 0.05f, null, new Vector2(5f, 2.5f));
            Prim(PrimitiveType.Cube, g, "Muro", new Vector3(0, 4.25f, 0), Vector3.zero, new Vector3(18f, 8.5f, 0.8f), tijolo, true);
            Prim(PrimitiveType.Cube, g, "Topo", new Vector3(0, 8.6f, 0), Vector3.zero, new Vector3(18.4f, 0.3f, 1.1f), Mat("Laje", new Color(0.62f, 0.60f, 0.57f), null, 0.05f));
            var graf = Mat("Grafite", Color.white, "grafite", 0.2f, null, null, true);
            Prim(PrimitiveType.Quad, g, "Grafite", new Vector3(0, 4.3f, 0.42f), new Vector3(0, 180, 0), new Vector3(17.4f, 8.1f, 1f), graf);
            Prim(PrimitiveType.Quad, g, "GrafiteTras", new Vector3(0, 4.3f, -0.42f), Vector3.zero, new Vector3(17.4f, 8.1f, 1f), graf);
        }

        // Arco de partida azul com o logo "ITM KART" e a coroa por cima.
        static void Arco(Transform pai, O o)
        {
            var g = Grupo(pai, "Arco_Partida", o.x, 0f, o.z, o.yaw);
            var xadrez = Mat("Xadrez", Color.white, "xadrez", 0.2f, null, new Vector2(1f, 4f));
            var azul = Mat("AzulITM", new Color(0.17f, 0.18f, 0.56f), null, 0.35f);
            var ouro = Mat("Ouro", new Color(1f, 0.78f, 0.15f), null, 0.75f, new Color(0.35f, 0.25f, 0.02f), null, false, 0.8f);
            foreach (float lado in new[] { -9f, 9f })
            {
                Prim(PrimitiveType.Cube, g, "Pilar", new Vector3(lado, 4.5f, 0), Vector3.zero, new Vector3(1.8f, 9f, 1.8f), xadrez, true);
                Prim(PrimitiveType.Cube, g, "Base", new Vector3(lado, 0.4f, 0), Vector3.zero, new Vector3(2.4f, 0.8f, 2.4f), azul);
            }
            Prim(PrimitiveType.Cube, g, "Viga", new Vector3(0, 10f, 0), Vector3.zero, new Vector3(21f, 3.2f, 1.6f), azul);
            Prim(PrimitiveType.Cube, g, "FrisoCima", new Vector3(0, 11.7f, 0), Vector3.zero, new Vector3(21.4f, 0.3f, 1.8f), ouro);
            Prim(PrimitiveType.Cube, g, "FrisoBaixo", new Vector3(0, 8.3f, 0), Vector3.zero, new Vector3(21.4f, 0.3f, 1.8f), ouro);
            var logo = Mat("LogoITM", Color.white, "Assets/ITM_Jogo/Resources/ITM_UI/logo_itm_kart.png", 0.3f, new Color(0.25f, 0.25f, 0.25f), null, true);
            // logo dos dois lados (o quad só se vê de um lado, por isso há dois)
            Prim(PrimitiveType.Quad, g, "LogoFrente", new Vector3(0, 10f, -0.82f), Vector3.zero, new Vector3(7.6f, 3.8f, 1f), logo);
            Prim(PrimitiveType.Quad, g, "LogoTras", new Vector3(0, 10f, 0.82f), new Vector3(0, 180, 0), new Vector3(7.6f, 3.8f, 1f), logo);
            var faixa = Mat("XadrezFaixa", Color.white, "xadrez", 0.2f, null, new Vector2(3f, 1f));
            foreach (float lado in new[] { -6.8f, 6.8f })
            {
                Prim(PrimitiveType.Quad, g, "Xadrez", new Vector3(lado, 10f, -0.82f), Vector3.zero, new Vector3(5f, 1.6f, 1f), faixa);
                Prim(PrimitiveType.Quad, g, "Xadrez", new Vector3(lado, 10f, 0.82f), new Vector3(0, 180, 0), new Vector3(5f, 1.6f, 1f), faixa);
            }
            var coroa = Mat("Coroa", Color.white, "coroa", 0.7f, new Color(0.45f, 0.35f, 0.05f), null, true);
            var c = Grupo(g, "Coroa", 0, 14.2f, 0, 0);
            Prim(PrimitiveType.Quad, c, "CoroaA", Vector3.zero, Vector3.zero, new Vector3(4.6f, 4.6f, 1f), coroa);
            Prim(PrimitiveType.Quad, c, "CoroaB", Vector3.zero, new Vector3(0, 180, 0), new Vector3(4.6f, 4.6f, 1f), coroa);
        }

        static void Dirigivel(Transform pai, O o)
        {
            var g = Grupo(pai, "Dirigivel", o.x, o.y, o.z, 0);
            var d = g.gameObject.AddComponent<ITMDirigivel>();
            d.centro = new Vector3(o.x, o.y, o.z);
            d.raio = 95f;
            var branco = Mat("Dirigivel", new Color(0.93f, 0.93f, 0.97f), null, 0.5f);
            var azul = Mat("AzulITM", new Color(0.17f, 0.18f, 0.56f), null, 0.35f);
            var ouro = Mat("Ouro", new Color(1f, 0.78f, 0.15f), null, 0.75f, new Color(0.35f, 0.25f, 0.02f), null, false, 0.8f);
            Prim(PrimitiveType.Sphere, g, "Corpo", Vector3.zero, Vector3.zero, new Vector3(8f, 8f, 24f), branco);
            Prim(PrimitiveType.Sphere, g, "Faixa", Vector3.zero, Vector3.zero, new Vector3(8.1f, 8.1f, 7f), azul);
            Prim(PrimitiveType.Cube, g, "Gondola", new Vector3(0, -4.3f, 1f), Vector3.zero, new Vector3(2.2f, 1.4f, 5f), azul);
            foreach (var r in new[] { 0f, 90f, 180f, 270f })
            {
                var f = Grupo(g, "Leme", 0, 0, -10f, 0);
                f.localRotation = Quaternion.Euler(0, 0, r);
                Prim(PrimitiveType.Cube, f, "Barbatana", new Vector3(0, 3.6f, 0), new Vector3(20, 0, 0), new Vector3(0.3f, 4f, 4f), azul);
            }
            var logo = Mat("LogoITM", Color.white, "Assets/ITM_Jogo/Resources/ITM_UI/logo_itm_kart.png", 0.3f, new Color(0.25f, 0.25f, 0.25f), null, true);
            Prim(PrimitiveType.Quad, g, "LogoE", new Vector3(-4.12f, 0.3f, 4.5f), new Vector3(0, 90, 0), new Vector3(9f, 4.5f, 1f), logo);
            Prim(PrimitiveType.Quad, g, "LogoD", new Vector3(4.12f, 0.3f, 4.5f), new Vector3(0, -90, 0), new Vector3(9f, 4.5f, 1f), logo);
            var coroa = Mat("Coroa", Color.white, "coroa", 0.7f, new Color(0.45f, 0.35f, 0.05f), null, true);
            Prim(PrimitiveType.Quad, g, "CoroaE", new Vector3(-0.02f, 5.2f, 2f), new Vector3(0, 90, 0), new Vector3(3.2f, 3.2f, 1f), coroa);
            Prim(PrimitiveType.Quad, g, "CoroaD", new Vector3(0.02f, 5.2f, 2f), new Vector3(0, -90, 0), new Vector3(3.2f, 3.2f, 1f), coroa);
            Prim(PrimitiveType.Cylinder, g, "Helice", new Vector3(0, -4.3f, -2.2f), new Vector3(90, 0, 0), new Vector3(1.6f, 0.05f, 1.6f), ouro);
        }

        // Placa amarela e preta com setas, por fora das curvas.
        static void Chevron(Transform pai, O o)
        {
            var g = Grupo(pai, "Chevron", o.x, 0f, o.z, o.yaw);
            var escuro = Mat("Escuro", new Color(0.12f, 0.12f, 0.14f), null, 0.2f);
            var chev = Mat("Chevron", Color.white, "chevron", 0.3f, new Color(0.15f, 0.12f, 0f));
            Prim(PrimitiveType.Cube, g, "Placa", new Vector3(0, 1.25f, 0), Vector3.zero, new Vector3(3.4f, 1.5f, 0.3f), escuro, true);
            Prim(PrimitiveType.Quad, g, "Setas", new Vector3(0, 1.25f, 0.16f), new Vector3(0, 180, 0), new Vector3(3.3f * (o.sx < 0 ? -1f : 1f), 1.4f, 1f), chev);
            Prim(PrimitiveType.Cylinder, g, "Poste", new Vector3(-1.3f, 0.5f, -0.05f), Vector3.zero, new Vector3(0.15f, 0.5f, 0.15f), escuro);
            Prim(PrimitiveType.Cylinder, g, "Poste", new Vector3(1.3f, 0.5f, -0.05f), Vector3.zero, new Vector3(0.15f, 0.5f, 0.15f), escuro);
        }

        static void Pneus(Transform pai, O o)
        {
            var g = Grupo(pai, "Pneus", o.x, 0f, o.z, o.yaw);
            var preto = Mat("Pneu", new Color(0.08f, 0.08f, 0.09f), null, 0.25f);
            var branco = Mat("PneuBranco", new Color(0.92f, 0.92f, 0.92f), null, 0.25f);
            var vermelho = Mat("PneuVermelho", new Color(0.85f, 0.15f, 0.12f), null, 0.25f);
            int pilhas = 2 + rnd.Next(2);
            for (int p = 0; p < pilhas; p++)
            {
                int n = 2 + rnd.Next(3);
                var pos = new Vector3((p - (pilhas - 1) * 0.5f) * 1.35f, 0, R(-0.2f, 0.2f));
                for (int k = 0; k < n; k++)
                    Prim(PrimitiveType.Cylinder, g, "Pneu", pos + Vector3.up * (0.22f + k * 0.44f), new Vector3(0, R(0, 360), 0), new Vector3(1.3f, 0.22f, 1.3f), k % 2 == 0 ? preto : (p % 2 == 0 ? branco : vermelho), k == 0);
            }
        }

        static void Candeeiro(Transform pai, O o)
        {
            var g = Grupo(pai, "Candeeiro", o.x, 0f, o.z, o.yaw);
            var metal = Mat("Metal", new Color(0.22f, 0.24f, 0.27f), null, 0.6f, null, null, false, 0.6f);
            var luz = Mat("LuzCandeeiro", new Color(1f, 0.93f, 0.7f), null, 0.5f, new Color(2.2f, 1.9f, 1.2f));
            Prim(PrimitiveType.Cylinder, g, "Poste", new Vector3(0, 3.3f, 0), Vector3.zero, new Vector3(0.28f, 3.3f, 0.28f), metal, true);
            Prim(PrimitiveType.Cube, g, "Braco", new Vector3(0, 6.5f, 0.85f), Vector3.zero, new Vector3(0.16f, 0.16f, 1.8f), metal);
            Prim(PrimitiveType.Cube, g, "Cabeca", new Vector3(0, 6.35f, 1.7f), Vector3.zero, new Vector3(0.7f, 0.25f, 1f), metal);
            Prim(PrimitiveType.Cube, g, "Luz", new Vector3(0, 6.2f, 1.7f), Vector3.zero, new Vector3(0.55f, 0.08f, 0.85f), luz);
        }

        static void Palmeira(Transform pai, O o)
        {
            var g = Grupo(pai, "Palmeira", o.x, 0f, o.z, o.yaw);
            g.localScale = Vector3.one * o.sy;
            var tronco = Mat("Tronco", new Color(0.55f, 0.42f, 0.27f), null, 0.1f);
            var folha = Mat("Folha", new Color(0.18f, 0.55f, 0.22f), null, 0.15f);
            var coco = Mat("Coco", new Color(0.35f, 0.25f, 0.12f), null, 0.2f);
            Vector3 p = Vector3.zero;
            float inclina = R(4f, 10f);
            for (int i = 0; i < 6; i++)
            {
                var seg = Prim(PrimitiveType.Cylinder, g, "Tronco", p + Vector3.up * 0.75f, new Vector3(inclina * i * 0.4f, 0, 0), new Vector3(0.55f - i * 0.04f, 0.8f, 0.55f - i * 0.04f), tronco, i == 0);
                p = seg.transform.localPosition + seg.transform.localRotation * Vector3.up * 0.75f;
            }
            var topo = Grupo(g, "Copa", p.x, p.y, p.z, 0);
            for (int i = 0; i < 8; i++)
            {
                var f = Grupo(topo, "Folha", 0, 0, 0, i * 45f + R(-8, 8));
                Prim(PrimitiveType.Sphere, f, "Folha", new Vector3(0, -0.4f, 1.9f), new Vector3(R(22, 34), 0, 0), new Vector3(1.0f, 0.12f, 4.0f), folha);
            }
            for (int i = 0; i < 3; i++)
                Prim(PrimitiveType.Sphere, topo, "Coco", new Vector3(Mathf.Cos(i * 2.1f) * 0.35f, -0.35f, Mathf.Sin(i * 2.1f) * 0.35f), Vector3.zero, Vector3.one * 0.45f, coco);
        }

        static void Moeda(Transform pai, O o)
        {
            var g = Grupo(pai, "Moeda", o.x, o.y, o.z, o.yaw);
            g.gameObject.layer = LayerIgnorar;
            var ouro = Mat("Moeda", new Color(1f, 0.78f, 0.12f), null, 0.85f, new Color(0.45f, 0.3f, 0.02f), null, false, 0.9f);
            var ouroEsc = Mat("MoedaCentro", new Color(0.9f, 0.62f, 0.05f), null, 0.85f, new Color(0.3f, 0.2f, 0.01f), null, false, 0.9f);
            var d = Prim(PrimitiveType.Cylinder, g, "Disco", Vector3.zero, new Vector3(90, 0, 0), new Vector3(1.2f, 0.07f, 1.2f), ouro);
            d.layer = LayerIgnorar;
            var c = Prim(PrimitiveType.Cylinder, g, "Centro", Vector3.zero, new Vector3(90, 0, 0), new Vector3(0.75f, 0.09f, 0.75f), ouroEsc);
            c.layer = LayerIgnorar;
            var sc = g.gameObject.AddComponent<SphereCollider>();
            sc.isTrigger = true;
            sc.radius = 1.1f;
            g.gameObject.AddComponent<ITMMoeda>();
        }

        static void Caixa(Transform pai, O o)
        {
            var g = Grupo(pai, "CaixaSurpresa", o.x, o.y, o.z, o.yaw);
            g.gameObject.layer = LayerIgnorar;
            var m = Mat("CaixaSurpresa", Color.white, "caixa_interrogacao", 0.6f, new Color(0.35f, 0.35f, 0.35f));
            var cubo = Prim(PrimitiveType.Cube, g, "Caixa", Vector3.zero, Vector3.zero, Vector3.one * 1.5f, m);
            cubo.layer = LayerIgnorar;
            var bc = g.gameObject.AddComponent<BoxCollider>();
            bc.isTrigger = true;
            bc.size = Vector3.one * 1.8f;
            g.gameObject.AddComponent<ITMCaixaSurpresa>();
        }
    }
}
