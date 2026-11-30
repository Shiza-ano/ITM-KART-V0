using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace ITMJogo
{
    // V2 (Unity 6.3): limpeza depois de abrir o projeto da V1.
    // O ML-Agents saiu (não funciona no Unity 6): os karts-bot tinham componentes dele (Behavior Parameters,
    // Decision Requester) que agora aparecem como "Missing Script" e enchem a consola de avisos. Este menu tira
    // esses componentes vazios de TODOS os prefabs e das cenas das Build Settings. Não mexe em mais nada.
    public static class ITMV2Migracao
    {
        [MenuItem("ITM/V2/1. Limpar scripts em falta (restos do ML-Agents)", false, 1)]
        static void LimparEmFalta()
        {
            if (!EditorUtility.DisplayDialog("ITM Kart · V2",
                "Vou tirar os componentes 'Missing Script' de todos os prefabs e cenas do jogo (restos do ML-Agents).\n\nGuarda a cena aberta antes. Continuar?",
                "Limpar", "Cancelar")) return;
            int prefabs = 0, cenas = 0, total = 0;
            var guids = AssetDatabase.FindAssets("t:Prefab", new[] { "Assets" });
            for (int i = 0; i < guids.Length; i++)
            {
                string p = AssetDatabase.GUIDToAssetPath(guids[i]);
                EditorUtility.DisplayProgressBar("ITM Kart · V2", "Prefabs: " + p, (float)i / Mathf.Max(1, guids.Length));
                var raiz = PrefabUtility.LoadPrefabContents(p);
                if (raiz == null) continue;
                int n = Limpar(raiz);
                if (n > 0) { PrefabUtility.SaveAsPrefabAsset(raiz, p); prefabs++; total += n; }
                PrefabUtility.UnloadPrefabContents(raiz);
            }
            var lista = new List<string>();
            foreach (var c in EditorBuildSettings.scenes) if (c != null && c.enabled) lista.Add(c.path);
            for (int i = 0; i < lista.Count; i++)
            {
                EditorUtility.DisplayProgressBar("ITM Kart · V2", "Cenas: " + lista[i], (float)i / Mathf.Max(1, lista.Count));
                var cena = EditorSceneManager.OpenScene(lista[i], OpenSceneMode.Single);
                int n = 0;
                foreach (var g in cena.GetRootGameObjects()) n += Limpar(g);
                if (n > 0) { EditorSceneManager.SaveScene(cena); cenas++; total += n; }
            }
            EditorUtility.ClearProgressBar();
            AssetDatabase.SaveAssets();
            EditorUtility.DisplayDialog("ITM Kart · V2", "Feito: " + total + " componentes vazios tirados (" + prefabs + " prefabs, " + cenas + " cenas).", "OK");
        }

        // ------------------------------------------------------------ V2 GRÁFICOS DO UNITY 6
        const string Pipeline = "Assets/Rendering/Default_PipelineAsset.asset";
        const string Renderer = "Assets/Rendering/Default_PipelineAsset_ForwardRenderer.asset";

        // muda um campo enum/int de um asset pelo NOME do valor (não depende dos números internos do URP)
        static bool PorEnum(SerializedObject so, string campo, string valor, int seNaoForEnum)
        {
            var p = so.FindProperty(campo);
            if (p == null) { Debug.LogWarning("ITM V2: campo " + campo + " não existe nesta versão do URP"); return false; }
            if (p.propertyType == SerializedPropertyType.Enum && p.enumNames != null)
            {
                int i = System.Array.IndexOf(p.enumNames, valor);
                if (i < 0) { Debug.LogWarning("ITM V2: " + campo + " não tem o valor " + valor); return false; }
                p.enumValueIndex = i;
            }
            else p.intValue = seNaoForEnum;
            return true;
        }

        static void PorFloat(SerializedObject so, string campo, float v) { var p = so.FindProperty(campo); if (p != null) p.floatValue = v; }

        // SSAO (sombra suave nos cantos), Forward+ (muitas luzes) e GPU Resident Drawer (props repetidos com pouco CPU)
        [MenuItem("ITM/V2/2. Gráficos do Unity 6 (SSAO + Forward+ + GPU Resident Drawer) — NÃO USAR antes da build: ligar o GPU Resident Drawer faz a build demorar mais de 1 h (V2.1s)", false, 2)]
        static void Graficos()
        {
            var pipe = AssetDatabase.LoadAssetAtPath<ScriptableObject>(Pipeline);
            var rend = AssetDatabase.LoadAssetAtPath<ScriptableObject>(Renderer);
            if (pipe == null || rend == null) { EditorUtility.DisplayDialog("ITM Kart · V2", "Não encontrei o pipeline em Assets/Rendering.", "OK"); return; }
            var r = new List<string>();
            // Forward+ no renderer (precisa para o GPU Resident Drawer; o ITM_Toon já conhece o Forward+)
            var sr = new SerializedObject(rend);
            if (PorEnum(sr, "m_RenderingMode", "ForwardPlus", 2)) r.Add("Forward+");
            // SSAO como "renderer feature", com intensidade baixa para não sujar o estilo desenho-animado
            var tipo = System.Type.GetType("UnityEngine.Rendering.Universal.ScreenSpaceAmbientOcclusion, Unity.RenderPipelines.Universal.Runtime");
            var lista = sr.FindProperty("m_RendererFeatures");
            var mapa = sr.FindProperty("m_RendererFeatureMap");
            bool jaTem = false;
            if (lista != null)
                for (int i = 0; i < lista.arraySize; i++)
                {
                    var o = lista.GetArrayElementAtIndex(i).objectReferenceValue;
                    if (o != null && tipo != null && o.GetType() == tipo) jaTem = true;
                }
            if (tipo != null && lista != null && !jaTem)
            {
                var f = ScriptableObject.CreateInstance(tipo);
                f.name = "SSAO (ITM)";
                AssetDatabase.AddObjectToAsset(f, rend);
                var sf = new SerializedObject(f);
                PorFloat(sf, "m_Settings.Intensity", 0.6f);
                PorFloat(sf, "m_Settings.Radius", 0.35f);
                PorFloat(sf, "m_Settings.DirectLightingStrength", 0.2f);
                sf.ApplyModifiedProperties();
                int n = lista.arraySize;
                lista.InsertArrayElementAtIndex(n);
                lista.GetArrayElementAtIndex(n).objectReferenceValue = f;
                if (mapa != null)
                {
                    long id; string g;
                    mapa.InsertArrayElementAtIndex(n);
                    if (AssetDatabase.TryGetGUIDAndLocalFileIdentifier(f, out g, out id)) mapa.GetArrayElementAtIndex(n).longValue = id;
                }
                r.Add("SSAO");
            }
            else if (jaTem) r.Add("SSAO (já estava)");
            sr.ApplyModifiedProperties();
            // GPU Resident Drawer no pipeline
            var sp = new SerializedObject(pipe);
            if (PorEnum(sp, "m_GPUResidentDrawerMode", "InstancedDrawing", 1)) r.Add("GPU Resident Drawer");
            sp.ApplyModifiedProperties();
            // o GPU Resident Drawer precisa das variantes BatchRendererGroup ("Keep All")
            foreach (var o in AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/GraphicsSettings.asset"))
            {
                if (o == null) continue;
                var sg = new SerializedObject(o);
                if (sg.FindProperty("m_BrgStripping") != null && PorEnum(sg, "m_BrgStripping", "KeepAll", 2)) { sg.ApplyModifiedProperties(); r.Add("BRG: Keep All"); }
            }
            EditorUtility.SetDirty(rend); EditorUtility.SetDirty(pipe);
            AssetDatabase.SaveAssets();
            EditorUtility.DisplayDialog("ITM Kart · V2", "Ligado: " + string.Join(", ", r.ToArray()) + "\n\nSe algo ficar estranho, desfaz com o git (Assets/Rendering).", "OK");
        }

        // PC fraco (escola): desenha a 77 % da resolução e sobe com o STP do Unity 6 (pouca perda de qualidade)
        [MenuItem("ITM/V2/3. Modo PC fraco (77% + STP) — ligar ou desligar", false, 3)]
        static void PCFraco()
        {
            var pipe = AssetDatabase.LoadAssetAtPath<ScriptableObject>(Pipeline);
            if (pipe == null) return;
            var sp = new SerializedObject(pipe);
            var esc = sp.FindProperty("m_RenderScale");
            bool ligar = esc != null && esc.floatValue > 0.99f;
            if (esc != null) esc.floatValue = ligar ? 0.77f : 1f;
            PorEnum(sp, "m_UpscalingFilter", ligar ? "STP" : "Auto", ligar ? 4 : 0);
            sp.ApplyModifiedProperties(); EditorUtility.SetDirty(pipe); AssetDatabase.SaveAssets();
            EditorUtility.DisplayDialog("ITM Kart · V2", ligar ? "Modo PC fraco LIGADO: 77 % da resolução + STP." : "Modo PC fraco DESLIGADO: 100 % da resolução.", "OK");
        }

        // ------------------------------------------------------------ V2 BUILDS (perfis de PC e de browser)
        [MenuItem("ITM/V2/4. Build para PC + ZIP de entrega (Builds/ITMKart.zip)", false, 20)]
        static void BuildPC()
        {
            global::ITMJogo.Editor.ITMJogoMenu.ConfigurarBuild(false);
            var cenas = new List<string>();
            foreach (var c in EditorBuildSettings.scenes) if (c.enabled) cenas.Add(c.path);
            if (cenas.Count == 0) { EditorUtility.DisplayDialog("ITM Kart", "Não há cenas nas Build Settings.", "OK"); return; }
            EditorUserBuildSettings.overrideMaxTextureSize = 0;
            if (EditorUserBuildSettings.activeBuildTarget != BuildTarget.StandaloneWindows64)
                EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTargetGroup.Standalone, BuildTarget.StandaloneWindows64);
            // V2.1o ENTREGA: nome "ITM Kart" na janela e ícone da coroa no .exe só durante a build (o productName do projeto
            // fica "kartt" para não apagar os saves que tens no Editor: o Unity guarda-os pelo nome do produto)
            string nomeAntes = PlayerSettings.productName, empresaAntes = PlayerSettings.companyName;
            PlayerSettings.productName = "ITM Kart";
            PlayerSettings.companyName = "ITM Colegio de Gaia";
            var icone = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/ITM_Jogo/Resources/ITM_UI/Icone/icone_exe.png");
            if (icone != null) PlayerSettings.SetIcons(UnityEditor.Build.NamedBuildTarget.Unknown, new[] { icone }, IconKind.Any);
            string pasta = "Builds/ITMKart";
            if (System.IO.Directory.Exists(pasta)) System.IO.Directory.Delete(pasta, true);
            System.IO.Directory.CreateDirectory(pasta);
            try { BuildPipeline.BuildPlayer(cenas.ToArray(), pasta + "/ITMKart.exe", BuildTarget.StandaloneWindows64, BuildOptions.None); }
            finally { PlayerSettings.productName = nomeAntes; PlayerSettings.companyName = empresaAntes; }
            // ZIP com o nome que o professor pede (NomeJogo.zip), sem a pasta "_BurstDebugInformation_DoNotShip"
            string zip = "Builds/ITMKart.zip";
            if (!System.IO.File.Exists(pasta + "/ITMKart.exe")) { EditorUtility.DisplayDialog("ITM Kart", "A build falhou (vê a Consola).", "OK"); return; }
            if (System.IO.File.Exists(zip)) System.IO.File.Delete(zip);
            var ficheiros = System.IO.Directory.GetFiles(pasta, "*", System.IO.SearchOption.AllDirectories);
            using (var fs = new System.IO.FileStream(zip, System.IO.FileMode.Create))
            using (var arq = new System.IO.Compression.ZipArchive(fs, System.IO.Compression.ZipArchiveMode.Create))
                for (int i = 0; i < ficheiros.Length; i++)
                {
                    string rel = "ITMKart/" + ficheiros[i].Substring(pasta.Length + 1).Replace('\\', '/');
                    if (rel.Contains("DoNotShip")) continue;
                    EditorUtility.DisplayProgressBar("ITM Kart", "A fazer o ZIP: " + rel, i / (float)ficheiros.Length);
                    var e = arq.CreateEntry(rel, System.IO.Compression.CompressionLevel.Optimal);
                    using (var dst = e.Open()) using (var src = System.IO.File.OpenRead(ficheiros[i])) src.CopyTo(dst);
                }
            EditorUtility.ClearProgressBar();
            long mb = new System.IO.FileInfo(zip).Length / (1024 * 1024);
            EditorUtility.DisplayDialog("ITM Kart", "Pronto!\n\n" + zip + " (" + mb + " MB)\n\nÉ este ficheiro que se entrega" + (mb > 1900 ? " (passa dos 2 GB do Teams: usa o WeTransfer e avisa o professor)." : "."), "OK");
            EditorUtility.RevealInFinder(zip);
        }

        // ------------------------------------------------------------ V2 LUZ COZINHADA (Adaptive Probe Volumes)
        // O URP do Unity 6 calcula a luz que RESSALTA nas paredes, no chão e nas casas e guarda-a numa grelha de sondas
        // (APV). Os cantos, túneis e ruas estreitas deixam de ter todos o mesmo cinzento do "ambiente". Como prepara:
        //  1) liga o APV no pipeline (Light Probe System = Adaptive Probe Volumes);
        //  2) põe um Probe Volume GLOBAL no mapa;
        //  3) marca o cenário como "Contribute GI", a receber a luz pelas sondas (sem lightmaps = cozinhar rápido);
        //  4) o sol passa a "Mixed" (luz direta em tempo real + luz refletida cozinhada);
        //  5) cozinha (Lightmapping.Bake) e grava a cena.
        // Os karts e pilotos (que se mexem) não entram no cozinhado.
        static readonly string[] CenasMenu = { "ITM_Menu", "ITM_SelecaoPersonagem", "ITM_Carregamento" };

        // V2.1o: menu tirado (a luz cozida APV estragava a relva; ficou só o 5f para desligar)
        static void APVMapaAberto()
        {
            if (!LigarAPVNoPipeline()) return;
            var cena = EditorSceneManager.GetActiveScene();
            if (!Cozinhar(cena)) EditorUtility.DisplayDialog("ITM Kart · APV", "Esta cena não é um mapa (abre um mapa ITM_... primeiro).", "OK");
            else EditorUtility.DisplayDialog("ITM Kart · APV", "Luz cozinhada no mapa " + cena.name + ".", "OK");
        }

        // V2.1o: menu tirado (a luz cozida APV estragava a relva; ficou só o 5f para desligar)
        static void APVTodos()
        {
            if (!EditorUtility.DisplayDialog("ITM Kart · APV", "Vou abrir e cozinhar a luz de TODOS os mapas das Build Settings, um a um.\nPode demorar bastante (minutos por mapa). Continuar?", "Cozinhar", "Cancelar")) return;
            if (!LigarAPVNoPipeline()) return;
            EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo();
            int feitos = 0;
            var lista = new List<string>();
            foreach (var c in EditorBuildSettings.scenes) if (c != null && c.enabled) lista.Add(c.path);
            for (int i = 0; i < lista.Count; i++)
            {
                EditorUtility.DisplayProgressBar("ITM Kart · APV", "A cozinhar " + System.IO.Path.GetFileNameWithoutExtension(lista[i]) + " (" + (i + 1) + "/" + lista.Count + ")", (float)i / lista.Count);
                var cena = EditorSceneManager.OpenScene(lista[i], OpenSceneMode.Single);
                if (Cozinhar(cena)) feitos++;
            }
            EditorUtility.ClearProgressBar();
            EditorUtility.DisplayDialog("ITM Kart · APV", "Luz cozinhada em " + feitos + " mapas.", "OK");
        }

        // V2.1i: CONTINUAR o 5b sem recomeçar: salta os mapas que já têm luz cozida e coze os que faltam com as sondas
        // mais espaçadas (os A-B de 3,5 km com sondas a 1 m demoravam 5-6 h cada e enchiam a memória a 97%).
        // V2.1o: menu tirado (a luz cozida APV estragava a relva; ficou só o 5f para desligar)
        static void APVContinuar()
        {
            var lista = new List<string>(); var feitos = new List<string>();
            foreach (var c in EditorBuildSettings.scenes)
            {
                if (c == null || !c.enabled) continue;
                string nome = System.IO.Path.GetFileNameWithoutExtension(c.path);
                if (!nome.StartsWith("ITM_") || System.Array.IndexOf(CenasMenu, nome) >= 0) continue;
                if (JaCozido(c.path)) feitos.Add(nome); else lista.Add(c.path);
            }
            if (lista.Count == 0) { EditorUtility.DisplayDialog("ITM Kart · APV", "Todos os mapas já têm luz cozida (" + feitos.Count + "). Podes passar ao 5c.", "OK"); return; }
            string nomes = ""; foreach (var l in lista) nomes += "\n• " + System.IO.Path.GetFileNameWithoutExtension(l);
            if (!EditorUtility.DisplayDialog("ITM Kart · APV", feitos.Count + " mapas já estão cozidos (saltam-se).\nFaltam " + lista.Count + ":" + nomes + "\n\nCoze-os com as sondas mais espaçadas (bem mais rápido). Continuar?", "Cozinhar", "Cancelar")) return;
            if (!LigarAPVNoPipeline()) return;
            EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo();
            int n = 0;
            for (int i = 0; i < lista.Count; i++)
            {
                EditorUtility.DisplayProgressBar("ITM Kart · APV", "A cozinhar " + System.IO.Path.GetFileNameWithoutExtension(lista[i]) + " (" + (i + 1) + "/" + lista.Count + ")", (float)i / lista.Count);
                var cena = EditorSceneManager.OpenScene(lista[i], OpenSceneMode.Single);
                if (Cozinhar(cena, true)) n++;
            }
            EditorUtility.ClearProgressBar();
            EditorUtility.DisplayDialog("ITM Kart · APV", "Luz cozinhada em mais " + n + " mapas (" + (n + feitos.Count) + " no total). Agora: commit/push e 5c.", "OK");
        }

        // um mapa está cozido se a pasta com o nome dele (ao lado da cena) já tem os dados das sondas
        static bool JaCozido(string caminhoCena)
        {
            string pasta = System.IO.Path.Combine(System.IO.Path.GetDirectoryName(caminhoCena), System.IO.Path.GetFileNameWithoutExtension(caminhoCena));
            if (!System.IO.Directory.Exists(pasta)) return false;
            foreach (var f in System.IO.Directory.GetFiles(pasta, "*.bytes", System.IO.SearchOption.AllDirectories))
                if (f.EndsWith(".CellData.bytes") && new System.IO.FileInfo(f).Length > 0) return true;
            return false;
        }

        // V2.1k: DESLIGAR a luz cozida e voltar ao visual de antes. Com o APV, a luz do céu azul cozida nas sondas pintava a
        // relva de azul-arroxeado (parecia água mal feita). O pipeline volta às "Light Probes" normais: os mapas usam outra
        // vez a luz ambiente do ITMLuz. Os dados cozidos ficam no disco (5a/5b voltam a ligar o APV).
        [MenuItem("ITM/V2/5f. DESLIGAR luz cozida (voltar ao visual de antes)", false, 36)]
        static void APVDesligar()
        {
            var pipe = AssetDatabase.LoadAssetAtPath<ScriptableObject>(Pipeline);
            if (pipe == null) { EditorUtility.DisplayDialog("ITM Kart · APV", "Não encontrei o pipeline em Assets/Rendering.", "OK"); return; }
            var sp = new SerializedObject(pipe);
            bool ok = PorEnum(sp, "m_LightProbeSystem", "LegacyLightProbes", 0);
            sp.ApplyModifiedProperties(); EditorUtility.SetDirty(pipe); AssetDatabase.SaveAssets();
            EditorUtility.DisplayDialog("ITM Kart · APV", ok ? "Luz cozida DESLIGADA: os mapas voltam ao visual de antes.\nFaz commit/push do ficheiro Default_PipelineAsset para os testers terem o mesmo (já não precisam do ZIP)." : "Não consegui mudar o pipeline (vê a Consola).", "OK");
        }

        static bool LigarAPVNoPipeline()
        {
            var pipe = AssetDatabase.LoadAssetAtPath<ScriptableObject>(Pipeline);
            if (pipe == null) { EditorUtility.DisplayDialog("ITM Kart · APV", "Não encontrei o pipeline em Assets/Rendering.", "OK"); return false; }
            var sp = new SerializedObject(pipe);
            bool ok = PorEnum(sp, "m_LightProbeSystem", "ProbeVolumes", 1);
            sp.ApplyModifiedProperties(); EditorUtility.SetDirty(pipe); AssetDatabase.SaveAssets();
            if (!ok) EditorUtility.DisplayDialog("ITM Kart · APV", "Não consegui ligar o APV no pipeline (vê a Consola).", "OK");
            return ok;
        }

        static bool Cozinhar(UnityEngine.SceneManagement.Scene cena) { return Cozinhar(cena, false); }

        static bool Cozinhar(UnityEngine.SceneManagement.Scene cena, bool leve)
        {
            if (!cena.IsValid() || !cena.name.StartsWith("ITM_") || System.Array.IndexOf(CenasMenu, cena.name) >= 0) return false;
            // 2) Probe Volume global (a classe vem do pacote Core RP; procura-se pelo nome para não depender da versão)
            var tipoPV = System.Type.GetType("UnityEngine.Rendering.ProbeVolume, Unity.RenderPipelines.Core.Runtime");
            if (tipoPV == null) { Debug.LogError("ITM APV: não encontrei o ProbeVolume (o URP 17 está instalado?)"); return false; }
            GameObject pvGo = null;
            foreach (var g in cena.GetRootGameObjects()) if (g.name == "ITM_APV") pvGo = g;
            if (pvGo == null) { pvGo = new GameObject("ITM_APV"); UnityEngine.SceneManagement.SceneManager.MoveGameObjectToScene(pvGo, cena); }
            var pv = pvGo.GetComponent(tipoPV);
            if (pv == null) pv = pvGo.AddComponent(tipoPV);
            var spv = new SerializedObject(pv);
            PorEnum(spv, "mode", "Global", 0);
            if (leve)
            {
                // sondas mais espaçadas: um só nível de subdivisão "do meio" (em vez de chegar ao de 1 m) → muitas menos sondas
                var ov = spv.FindProperty("overridesSubdivLevels"); if (ov != null) ov.boolValue = true;
                var hi = spv.FindProperty("highestSubdivLevelOverride"); if (hi != null) hi.intValue = 1;
                var lo = spv.FindProperty("lowestSubdivLevelOverride"); if (lo != null) lo.intValue = 1;
                var fe = spv.FindProperty("fillEmptySpaces"); if (fe != null) fe.boolValue = false;
                if (ov == null || hi == null) Debug.LogWarning("ITM APV: não encontrei os campos de espaçamento do Probe Volume — coze com o espaçamento normal.");
            }
            spv.ApplyModifiedProperties();
            // 3) cenário estático a contribuir para a luz e a recebê-la pelas sondas (nada de lightmaps)
            foreach (var g in cena.GetRootGameObjects())
            {
                if (g == pvGo) continue;
                foreach (var r in g.GetComponentsInChildren<MeshRenderer>(true))
                {
                    if (r == null || r.GetComponentInParent<Rigidbody>() != null || r.GetComponentInParent<ITMJogo.ITMObstaculo>() != null) continue;
                    if (r.GetComponentInParent<KartGame.KartSystems.ArcadeKart>() != null) continue;
                    var go = r.gameObject;
                    var fl = GameObjectUtility.GetStaticEditorFlags(go);
                    if ((fl & StaticEditorFlags.BatchingStatic) == 0 && !go.isStatic) continue;   // só o que já era cenário fixo
                    GameObjectUtility.SetStaticEditorFlags(go, fl | StaticEditorFlags.ContributeGI);
                    r.receiveGI = ReceiveGI.LightProbes;
                }
                foreach (var t in g.GetComponentsInChildren<Terrain>(true))
                {
                    var fl = GameObjectUtility.GetStaticEditorFlags(t.gameObject);
                    GameObjectUtility.SetStaticEditorFlags(t.gameObject, fl | StaticEditorFlags.ContributeGI);
                    var st = new SerializedObject(t);
                    var rg = st.FindProperty("m_ReceiveGI");
                    if (rg != null) { rg.intValue = (int)ReceiveGI.LightProbes; st.ApplyModifiedProperties(); }
                }
                // 4) sol "Mixed": a luz direta continua em tempo real, a refletida fica cozinhada
                foreach (var l in g.GetComponentsInChildren<Light>(true))
                    if (l.type == LightType.Directional) l.lightmapBakeType = LightmapBakeType.Mixed;
            }
            // definições de luz da cena: só luz indireta cozinhada, rápida
            var ls = Lightmapping.lightingSettings;
            if (ls == null)
            {
                ls = new LightingSettings();
                ls.name = "ITM_Luz_" + cena.name;
                string pasta = System.IO.Path.GetDirectoryName(cena.path);
                AssetDatabase.CreateAsset(ls, pasta + "/" + cena.name + "_Luz.lighting");
                Lightmapping.lightingSettings = ls;
            }
            ls.bakedGI = true; ls.realtimeGI = false;
            ls.lightmapper = LightingSettings.Lightmapper.ProgressiveGPU;
            ls.mixedBakeMode = MixedLightingMode.IndirectOnly;
            ls.lightmapResolution = 2f;
            EditorSceneManager.MarkSceneDirty(cena);
            EditorSceneManager.SaveScene(cena);
            // 5) cozinhar (o Unity cria sozinho o "Baking Set" da cena) e gravar
            bool ok = Lightmapping.Bake();
            EditorSceneManager.SaveScene(cena);
            if (!ok) Debug.LogWarning("ITM APV: o cozinhado de " + cena.name + " não terminou (vê a janela Lighting).");
            return true;
        }

        static int Limpar(GameObject g)
        {
            int n = GameObjectUtility.RemoveMonoBehavioursWithMissingScript(g);
            foreach (Transform f in g.transform) n += Limpar(f.gameObject);
            return n;
        }
    }
}
