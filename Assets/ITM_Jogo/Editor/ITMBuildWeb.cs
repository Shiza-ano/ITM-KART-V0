using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEngine;

namespace ITMJogo.Editor
{
    // v0.6.4: um clique para gerar a versão de BROWSER (WebGL) pronta para o itch.io.
    // Antes: instalar o módulo "WebGL Build Support" no Unity Hub (na versão 2022.3 do projeto).
    // Depois: comprimir a pasta Builds/ITMKart_Web num .zip (o index.html fica logo dentro do zip) e enviar para o itch.io
    // como projeto "HTML", com "This file will be played in the browser".
    [InitializeOnLoad]
    static class ITMBuildWeb
    {
        // v0.7.1: depois da build de browser o editor ficava na plataforma WebGL com as texturas limitadas a 1024 px
        // (menu, ecrã de carregamento e jogo com ar "morto"/pixelizado). Ao abrir o Unity repõe tudo para o PC.
        static ITMBuildWeb()
        {
            EditorApplication.delayCall += () =>
            {
                if (SessionState.GetBool("ITM_GraficosVistos", false)) return;
                SessionState.SetBool("ITM_GraficosVistos", true);
                if (EditorUserBuildSettings.overrideMaxTextureSize != 0)
                {
                    EditorUserBuildSettings.overrideMaxTextureSize = 0;
                    Debug.Log("ITM: limite de 1024 px nas texturas desligado (só era para o browser).");
                }
                if (EditorUserBuildSettings.activeBuildTarget == BuildTarget.WebGL &&
                    EditorUtility.DisplayDialog("ITM Kart · Gráficos",
                        "O projeto ficou na plataforma de BROWSER (WebGL) desde a última build: é por isso que os gráficos parecem piores.\n\nVoltar à plataforma de PC? (demora uns minutos a reimportar)",
                        "Voltar ao PC", "Agora não"))
                    VoltarAoPC();
            };
        }

        [MenuItem("ITM/Jogo/5. Voltar aos gráficos de PC", false, 24)]
        static void VoltarAoPC()
        {
            EditorUserBuildSettings.overrideMaxTextureSize = 0;
            var alvo = Application.platform == RuntimePlatform.OSXEditor ? BuildTarget.StandaloneOSX : BuildTarget.StandaloneWindows64;
            if (EditorUserBuildSettings.activeBuildTarget != alvo)
                EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTargetGroup.Standalone, alvo);
        }

        const string Pasta = "Builds/ITMKart_Web";
        const long LimiteItch = 200L * 1024 * 1024;   // o itch.io aceita no máximo 200 MB por ficheiro (500 MB no total)

        [MenuItem("ITM/Jogo/4. Build para o browser (itch.io)", false, 23)]
        static void Build()
        {
            if (!BuildPipeline.IsBuildTargetSupported(BuildTargetGroup.WebGL, BuildTarget.WebGL))
            {
                EditorUtility.DisplayDialog("ITM Kart · Browser",
                    "Falta o módulo WebGL.\n\nAbre o Unity Hub > Installs > (a versão 2022.3 do projeto) > Add modules > \"WebGL Build Support\" e volta a tentar.", "OK");
                return;
            }
            if (!EditorUtility.DisplayDialog("ITM Kart · Browser",
                "Vai gerar a versão de browser em " + Pasta + ".\n\nA primeira vez o Unity muda a plataforma para WebGL e pode demorar bastante (10-30 min). Continuar?",
                "Gerar", "Cancelar")) return;

            // definições que funcionam em qualquer site (itch.io, Netlify, GitHub Pages) sem configurar o servidor
            // Brotli comprime ~20-30 % mais do que o Gzip (a 1.ª build deu 223 MB com Gzip; o itch.io só aceita 200 MB por ficheiro).
            // Com o "Decompression Fallback" funciona em qualquer site, mesmo sem o servidor estar configurado para Brotli.
            PlayerSettings.WebGL.compressionFormat = WebGLCompressionFormat.Brotli;
            PlayerSettings.WebGL.decompressionFallback = true;
            PlayerSettings.WebGL.dataCaching = true;          // da 2.ª vez não volta a descarregar tudo
            PlayerSettings.WebGL.exceptionSupport = WebGLExceptionSupport.ExplicitlyThrownExceptionsOnly;
            PlayerSettings.defaultWebScreenWidth = 1280;
            PlayerSettings.defaultWebScreenHeight = 720;

            // texturas no máximo 1024 px SÓ na versão de browser (é uma definição da plataforma WebGL nas Build Settings:
            // não mexe nos ficheiros das texturas nem no .exe). No ecrã de um browser quase não se nota.
            if (EditorUserBuildSettings.overrideMaxTextureSize == 0 || EditorUserBuildSettings.overrideMaxTextureSize > 1024)
                EditorUserBuildSettings.overrideMaxTextureSize = 1024;

            ITMJogoMenu.ConfigurarBuild(false);
            var cenas = new List<string>();
            foreach (var c in EditorBuildSettings.scenes) if (c.enabled) cenas.Add(c.path);
            if (cenas.Count == 0) { EditorUtility.DisplayDialog("ITM Kart · Browser", "Não há cenas nas Build Settings. Corre primeiro ITM > Jogo > Fazer tudo.", "OK"); return; }

            if (EditorUserBuildSettings.activeBuildTarget != BuildTarget.WebGL)
                EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTargetGroup.WebGL, BuildTarget.WebGL);
            Directory.CreateDirectory(Pasta);
            BuildPipeline.BuildPlayer(cenas.ToArray(), Pasta, BuildTarget.WebGL, BuildOptions.None);

            if (!File.Exists(Path.Combine(Pasta, "index.html")))
            {
                EditorUtility.DisplayDialog("ITM Kart · Browser", "A build falhou. Vê os erros a vermelho na Consola.", "OK");
                VoltarAoPC();
                return;
            }
            // tamanhos (o itch.io recusa ficheiros com mais de 200 MB)
            long total = 0, maior = 0; string nomeMaior = "";
            foreach (var f in Directory.GetFiles(Pasta, "*", SearchOption.AllDirectories))
            {
                long t = new FileInfo(f).Length;
                total += t;
                if (t > maior) { maior = t; nomeMaior = Path.GetFileName(f); }
            }
            string mb(long b) { return (b / (1024f * 1024f)).ToString("0") + " MB"; }
            string aviso = maior > LimiteItch
                ? "\n\nATENÇÃO: " + nomeMaior + " tem " + mb(maior) + " (o itch.io só aceita até 200 MB por ficheiro). Diz ao Claude estes números."
                : "\n\nCabe no itch.io (máx. 200 MB por ficheiro, 500 MB no total).";
            EditorUtility.DisplayDialog("ITM Kart · Browser",
                "Pronto! Total: " + mb(total) + " · maior ficheiro: " + nomeMaior + " (" + mb(maior) + ")" + aviso +
                "\n\nAgora: comprime a pasta ITMKart_Web num .zip (botão direito > Comprimir) e envia para o itch.io.", "OK");
            EditorUtility.RevealInFinder(Path.Combine(Pasta, "index.html"));
            // volta logo ao PC: o editor não pode ficar com as definições do browser
            VoltarAoPC();
        }
    }
}
