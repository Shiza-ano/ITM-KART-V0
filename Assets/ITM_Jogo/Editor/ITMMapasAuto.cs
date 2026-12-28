using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace ITMJogo.Editor
{
    // Quando o Unity abre (ou depois de um pull), verifica se há mapas por criar ou desatualizados
    // (a cena não existe ou o JSON do mapa mudou desde a última vez) e oferece-se para os criar.
    // Também garante que todas as cenas ITM que existem estão nas Build Settings.
    [InitializeOnLoad]
    static class ITMMapasAuto
    {
        const string Chave = "ITM_MapasAuto_Perguntado";

        static ITMMapasAuto()
        {
            EditorApplication.delayCall += Verificar;
        }

        // sobe este número quando o construtor muda de forma que obriga a recriar os mapas
        // (2: bermas, placas de turbo, ponte do Porto; 3: sem montanhas "Horizon", cenário fora da pista)
        const string VersaoConstrutor = "13";   // V2: bordas que não se dobram nas curvas apertadas

        static string Versao(string nome)
        {
            var f = ITMConstrutorMapa.PastaDados + "/" + nome + ".json";
            return File.Exists(f) ? Hash128.Compute(VersaoConstrutor + File.ReadAllText(f)).ToString() : "";
        }

        static string FicheiroVersao(string nome) { return "Assets/ITM_Jogo/Mapas/Gerado/" + nome + "/versao.txt"; }

        public static void MarcarFeito(string nome)
        {
            var f = FicheiroVersao(nome);
            Directory.CreateDirectory(Path.GetDirectoryName(f));
            File.WriteAllText(f, Versao(nome));
        }

        public static List<string> PorFazer()
        {
            var l = new List<string>();
            foreach (var m in ITMConstrutorMapa.MapasDisponiveis())
            {
                bool cena = File.Exists(ITMJogoMenu.PastaCenas + "/" + m + ".unity");
                var fv = FicheiroVersao(m);
                bool atual = File.Exists(fv) && File.ReadAllText(fv).Trim() == Versao(m);
                if (!cena || !atual) l.Add(m);
            }
            return l;
        }

        // v0.9i: cria SÓ os mapas novos ou com o JSON alterado (o "2. Criar mapas" refaz os 15 todos)
        [MenuItem("ITM/Jogo/2b. Criar só os mapas novos ou alterados", false, 21)]
        static void MenuSoNovos()
        {
            var falta = PorFazer();
            if (falta.Count == 0 && ITMFotosMapas.Pendentes().Count > 0)
            {   // v0.9s: só há fotos novas para tirar (câmara mudada), sem refazer mapas
                var fs = ITMFotosMapas.Pendentes();
                ITMFotosMapas.TirarDe(fs); ITMFotosMapas.MarcarFeitas(fs);
                EditorUtility.DisplayDialog("ITM Kart", "Mapas já atualizados. Fotos novas:\n\n" + string.Join("\n", fs), "Bora!");
                return;
            }
            if (falta.Count == 0) { EditorUtility.DisplayDialog("ITM Kart", "Todos os mapas já estão atualizados.", "OK"); return; }
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            foreach (var m in falta) ITMConstrutorMapa.Construir(m);
            AtualizarBuild();
            { var fs = new List<string>(falta); foreach (var f in ITMFotosMapas.Pendentes()) if (!fs.Contains(f)) fs.Add(f); ITMFotosMapas.TirarDe(fs); ITMFotosMapas.MarcarFeitas(fs); }   // v0.9p: fotos dos mapas refeitos (v0.9s: e das câmaras novas)
            var menu = ITMJogoMenu.PastaCenas + "/" + ITMMenuPrincipal.Cena + ".unity";
            if (File.Exists(menu)) EditorSceneManager.OpenScene(menu);
            EditorUtility.DisplayDialog("ITM Kart", "Mapas criados:\n\n" + string.Join("\n", falta), "Bora!");
        }

        // 28/12: fotos só dos mapas do ficheiro (ordem "fotos"), sem janelas
        [MenuItem("ITM/Remake/Fotos só dos mapas do ficheiro mapas.txt", false, 61)]
        static void FotosDoFicheiro()
        {
            string f = Application.dataPath + "/_Recursos/Extra~/teste/mapas.txt"; if (!File.Exists(f)) return;
            var so = new System.Collections.Generic.List<string>(); foreach (var l in File.ReadAllLines(f)) if (l.Trim() != "") so.Add(l.Trim());
            Debug.Log("ITM: fotos novas: " + string.Join(", ", ITMFotosMapas.TirarDe(so).ToArray()));
        }

        // 21/12: para experimentar uma mudança do construtor em 1 ou 2 mapas antes de refazer tudo (nomes em mapas.txt)
        [MenuItem("ITM/Remake/Criar só os mapas do ficheiro mapas.txt", false, 60)]
        static void MenuDoFicheiro()
        {
            string f = Application.dataPath + "/_Recursos/Extra~/teste/mapas.txt"; if (!File.Exists(f)) { Debug.LogWarning("ITM: falta " + f); return; }
            var t0 = System.DateTime.Now; var feitos = new List<string>();
            foreach (var l in File.ReadAllLines(f)) { string m = l.Trim(); if (m.Length > 4) { ITMConstrutorMapa.Construir(m); feitos.Add(m); } }
            AtualizarBuild();
            EditorSceneManager.OpenScene(ITMJogoMenu.PastaCenas + "/" + ITMMenuPrincipal.Cena + ".unity");
            Debug.Log("ITM: mapas do ficheiro prontos em " + (System.DateTime.Now - t0).TotalSeconds.ToString("0") + " s: " + string.Join(", ", feitos));
        }

        static void Verificar()
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode || EditorApplication.isCompiling || Application.isBatchMode) return;
            AtualizarBuild();
            if (SessionState.GetBool(Chave, false)) return;
            SessionState.SetBool(Chave, true);
            var falta = PorFazer();
            if (falta.Count == 0) return;
            int r = EditorUtility.DisplayDialogComplex("ITM Kart",
                "Há mapas novos ou atualizados que ainda não foram criados:\n\n" + string.Join("\n", falta) +
                "\n\nCriar agora? (pode demorar uns minutos)\nTambém podes fazer depois em ITM > Jogo > 2. Criar mapas.",
                "Criar agora", "Agora não", "");
            if (r != 0) return;
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            foreach (var m in falta) ITMConstrutorMapa.Construir(m);
            AtualizarBuild();
            { var fs = new List<string>(falta); foreach (var f in ITMFotosMapas.Pendentes()) if (!fs.Contains(f)) fs.Add(f); ITMFotosMapas.TirarDe(fs); ITMFotosMapas.MarcarFeitas(fs); }   // v0.9p: fotos dos mapas refeitos (v0.9s: e das câmaras novas)
            var menu = ITMJogoMenu.PastaCenas + "/" + ITMMenuPrincipal.Cena + ".unity";
            if (File.Exists(menu)) EditorSceneManager.OpenScene(menu);
            EditorUtility.DisplayDialog("ITM Kart", "Mapas criados e postos nas Build Settings:\n\n" + string.Join("\n", falta), "Bora!");
        }

        // Põe nas Build Settings todas as cenas ITM que existem (só mexe se faltar alguma).
        static void AtualizarBuild()
        {
            var atuais = new HashSet<string>(EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path));
            bool falta = false;
            if (Directory.Exists(ITMJogoMenu.PastaCenas))
                foreach (var f in Directory.GetFiles(ITMJogoMenu.PastaCenas, "*.unity"))
                    if (!atuais.Contains(f.Replace('\\', '/'))) { falta = true; break; }
            if (falta) ITMJogoMenu.ConfigurarBuild(false);
        }
    }
}
