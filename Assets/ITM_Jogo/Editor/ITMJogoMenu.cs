using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.SceneManagement;

namespace ITMJogo.Editor
{
    // Menu "ITM > Jogo": cria as cenas novas (menu, escolha de piloto, carregamento, pista da Favela)
    // e põe-nas nas Build Settings, com o nosso menu em primeiro lugar.
    static class ITMJogoMenu
    {
        public const string PastaCenas = "Assets/ITM_Jogo/Cenas";

        [MenuItem("ITM/Jogo/Fazer tudo (menus + Favela + Build Settings)", false, 0)]
        static void FazerTudo()
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            ITMKartsRegisto.Atualizar(false);
            CriarCenasMenu(false);
            ITMConstrutorMapa.ConstruirTodos(false);
            ConfigurarBuild(false);
            EditorSceneManager.OpenScene(PastaCenas + "/" + ITMMenuPrincipal.Cena + ".unity");
            EditorUtility.DisplayDialog("ITM Kart",
                "Pronto!\n\n- Menu, escolha de piloto e carregamento criados\n- Mapas criados (Favela, Colgaia, Porto, Pizzaria)\n- Build Settings atualizadas\n\nA cena ITM_Menu está aberta: carrega no Play.", "Bora!");
        }

        [MenuItem("ITM/Jogo/1. Criar cenas dos menus", false, 20)]
        static void MenuCenas()
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            CriarCenasMenu(true);
        }

        [MenuItem("ITM/Jogo/2. Criar mapas (todas as pistas)", false, 21)]
        static void MenuMapas()
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            ITMConstrutorMapa.ConstruirTodos(true);
        }

        [MenuItem("ITM/Jogo/3. Configurar Build Settings", false, 22)]
        static void MenuBuild() { ConfigurarBuild(true); }

        [MenuItem("ITM/Jogo/Reimportar imagens do ITM", false, 40)]
        static void Reimportar()
        {
            AssetDatabase.ImportAsset("Assets/ITM_Jogo/Resources/ITM_UI", ImportAssetOptions.ImportRecursive | ImportAssetOptions.ForceUpdate);
            AssetDatabase.ImportAsset("Assets/ITM_Jogo/Favela/Texturas", ImportAssetOptions.ImportRecursive | ImportAssetOptions.ForceUpdate);
        }

        // ------------------------------------------------------------ cenas dos menus
        public static void CriarCenasMenu(bool avisar)
        {
            CriarPasta(PastaCenas);
            Reimportar();
            CriarCenaUI(ITMMenuPrincipal.Cena, typeof(ITMMenuPrincipal), true);
            CriarCenaUI(ITMSelecaoPersonagem.Cena, typeof(ITMSelecaoPersonagem), false);
            CriarCenaUI(ITMCarregamento.Cena, typeof(ITMCarregamento), false);
            if (avisar) EditorUtility.DisplayDialog("ITM Kart", "Cenas criadas em " + PastaCenas + ":\nITM_Menu, ITM_SelecaoPersonagem e ITM_Carregamento.", "OK");
        }

        static void CriarCenaUI(string nome, System.Type componente, bool musica)
        {
            var cena = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);

            var cam = new GameObject("Main Camera");
            cam.tag = "MainCamera";
            var c = cam.AddComponent<Camera>();
            c.clearFlags = CameraClearFlags.SolidColor;
            c.backgroundColor = ITMUI.AzulEscuro;
            c.cullingMask = 0; // só limpa o ecrã; a interface é desenhada por cima
            cam.AddComponent<AudioListener>();

            var es = new GameObject("EventSystem");
            es.AddComponent<EventSystem>();
            es.AddComponent<StandaloneInputModule>();

            var go = new GameObject(nome);
            go.AddComponent(componente);

            if (musica)
            {
                var m = new GameObject("MusicaMenu");
                var a = m.AddComponent<AudioSource>();
                a.clip = AssetDatabase.LoadAssetAtPath<AudioClip>("Assets/ITM_Jogo/Resources/ITM_Musica/go_theme.mp3");   // v0.8: a música original do Karting foi apagada
                a.loop = true;
                a.playOnAwake = true;
                a.volume = 0.45f;
                a.spatialBlend = 0f;
                m.AddComponent<ITMMusicaMenu>();
            }

            EditorSceneManager.SaveScene(cena, PastaCenas + "/" + nome + ".unity");
        }

        // ------------------------------------------------------------ build settings
        public static void ConfigurarBuild(bool avisar)
        {
            var ordem = new List<string>
            {
                PastaCenas + "/" + ITMMenuPrincipal.Cena + ".unity",
                PastaCenas + "/" + ITMSelecaoPersonagem.Cena + ".unity",
                PastaCenas + "/" + ITMCarregamento.Cena + ".unity",
                PastaCenas + "/ITM_Favela.unity",
                PastaCenas + "/ITM_Colgaia.unity",
                PastaCenas + "/ITM_Porto.unity",
                PastaCenas + "/ITM_Pizzaria.unity",
                "Assets/Karting/Scenes/MainScene.unity",
                "Assets/Karting/Scenes/WinScene.unity",
                "Assets/Karting/Scenes/LoseScene.unity",
                "Assets/Karting/Scenes/IntroMenu.unity",
            };
            var lista = new List<EditorBuildSettingsScene>();
            var vistos = new HashSet<string>();
            foreach (var p in ordem)
            {
                if (!File.Exists(p)) continue;
                lista.Add(new EditorBuildSettingsScene(p, true));
                vistos.Add(p);
            }
            // todos os outros mapas ITM que já existem
            if (Directory.Exists(PastaCenas))
            {
                var extra = new List<string>(Directory.GetFiles(PastaCenas, "*.unity"));
                extra.Sort();
                foreach (var f in extra)
                {
                    var p = f.Replace('\\', '/');
                    if (vistos.Contains(p)) continue;
                    lista.Add(new EditorBuildSettingsScene(p, true));
                    vistos.Add(p);
                }
            }
            foreach (var s in EditorBuildSettings.scenes)
                if (!vistos.Contains(s.path) && File.Exists(s.path)) { lista.Add(s); vistos.Add(s.path); }
            EditorBuildSettings.scenes = lista.ToArray();
            if (avisar)
            {
                var txt = "";
                for (int i = 0; i < lista.Count; i++) txt += i + ": " + Path.GetFileNameWithoutExtension(lista[i].path) + "\n";
                EditorUtility.DisplayDialog("ITM Kart", "Build Settings:\n\n" + txt, "OK");
            }
        }

        public static void CriarPasta(string caminho)
        {
            caminho = caminho.Replace('\\', '/');
            if (AssetDatabase.IsValidFolder(caminho)) return;
            string pai = Path.GetDirectoryName(caminho).Replace('\\', '/');
            CriarPasta(pai);
            AssetDatabase.CreateFolder(pai, Path.GetFileName(caminho));
        }
    }
}
