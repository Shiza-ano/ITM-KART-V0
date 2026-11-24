using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using UnityEditor;
using UnityEngine;

namespace ITMJogo.Editor
{
    // V2.1h · PARTILHAR A LUZ COZIDA (APV) SEM PASSAR PELO GIT
    // Os ficheiros da luz cozida (*.CellData.bytes e afins) têm centenas de MB e o GitHub recusa-os (>100 MB), por isso
    // estão no .gitignore. Quem coze (5b) usa o 5c para os juntar em ZIPs; quem testa descarrega os ZIPs (Release do
    // GitHub, Drive...) e usa o 5d para os pôr no projeto. Cada ZIP fica com no máximo ~1,8 GB (limite das Releases: 2 GB).
    public static class ITMLuzZip
    {
        static readonly string[] Padroes = { ".CellData.bytes", ".CellOptionalData.bytes", ".CellSupportData.bytes", ".CellBricksData.bytes", ".CellSharedData.bytes" };
        const long MaxZip = 1800L * 1024 * 1024;

        static string Raiz { get { return Directory.GetParent(Application.dataPath).FullName; } }

        static List<string> FicheirosLuz()
        {
            var lista = new List<string>();
            foreach (var f in Directory.GetFiles(Application.dataPath, "*.bytes", SearchOption.AllDirectories))
            {
                foreach (var p in Padroes)
                    if (f.EndsWith(p))
                    {
                        lista.Add(f);
                        if (File.Exists(f + ".meta")) lista.Add(f + ".meta");   // o .meta guarda o GUID: sem ele a cena não encontra os dados
                        break;
                    }
            }
            lista.Sort();
            return lista;
        }

        static string Relativo(string f)
        {
            return f.Substring(Raiz.Length + 1).Replace('\\', '/');
        }

        [MenuItem("ITM/V2/5c. Exportar luz cozida para ZIP (para os testers)", false, 32)]
        static void Exportar()
        {
            var fs = FicheirosLuz();
            if (fs.Count == 0) { EditorUtility.DisplayDialog("ITM Kart · Luz", "Não há luz cozida neste projeto. Corre primeiro o 5b.", "OK"); return; }
            string pasta = Path.Combine(System.Environment.GetFolderPath(System.Environment.SpecialFolder.DesktopDirectory), "ITM_Luz_" + System.DateTime.Now.ToString("yyyy-MM-dd"));
            Directory.CreateDirectory(pasta);
            foreach (var velho in Directory.GetFiles(pasta, "ITM_Luz_*.zip")) File.Delete(velho);
            // agrupa por mapa (pasta) para cada mapa ficar inteiro num ZIP
            var grupos = new SortedDictionary<string, List<string>>();
            foreach (var f in fs)
            {
                string d = Path.GetDirectoryName(f);
                if (!grupos.ContainsKey(d)) grupos[d] = new List<string>();
                grupos[d].Add(f);
            }
            var zips = new List<List<string>>(); var atual = new List<string>(); long tam = 0, total = 0;
            foreach (var g in grupos.Values)
            {
                long tg = 0; foreach (var f in g) tg += new FileInfo(f).Length;
                if (atual.Count > 0 && tam + tg > MaxZip) { zips.Add(atual); atual = new List<string>(); tam = 0; }
                atual.AddRange(g); tam += tg; total += tg;
            }
            if (atual.Count > 0) zips.Add(atual);
            try
            {
                for (int z = 0; z < zips.Count; z++)
                {
                    string nome = Path.Combine(pasta, "ITM_Luz_" + (z + 1) + "de" + zips.Count + ".zip");
                    using (var zs = new FileStream(nome, FileMode.Create))
                    using (var arq = new ZipArchive(zs, ZipArchiveMode.Create))
                    {
                        for (int i = 0; i < zips[z].Count; i++)
                        {
                            var f = zips[z][i];
                            EditorUtility.DisplayProgressBar("ITM Kart · Luz", "ZIP " + (z + 1) + "/" + zips.Count + ": " + Path.GetFileName(f), (float)i / zips[z].Count);
                            var e = arq.CreateEntry(Relativo(f), System.IO.Compression.CompressionLevel.Optimal);
                            using (var dst = e.Open()) using (var src = File.OpenRead(f)) src.CopyTo(dst);
                        }
                    }
                }
            }
            finally { EditorUtility.ClearProgressBar(); }
            EditorUtility.RevealInFinder(pasta);
            EditorUtility.DisplayDialog("ITM Kart · Luz", fs.Count + " ficheiros (" + (total / (1024 * 1024)) + " MB) em " + zips.Count + " ZIP(s) na pasta:\n" + pasta +
                "\n\nFaz primeiro o commit/push das cenas (git) e depois põe os ZIPs numa Release do GitHub. Os testers usam o 5d.", "OK");
        }

        [MenuItem("ITM/V2/5d. Importar luz cozida de ZIPs (testers)", false, 33)]
        static void Importar()
        {
            string pasta = EditorUtility.OpenFolderPanel("Pasta onde estão os ZIPs ITM_Luz_*.zip", System.Environment.GetFolderPath(System.Environment.SpecialFolder.UserProfile) + "/Downloads", "");
            if (string.IsNullOrEmpty(pasta)) return;
            var zs = Directory.GetFiles(pasta, "ITM_Luz_*.zip");
            if (zs.Length == 0) { EditorUtility.DisplayDialog("ITM Kart · Luz", "Não encontrei ficheiros ITM_Luz_*.zip nessa pasta.", "OK"); return; }
            int n = 0;
            try
            {
                foreach (var z in zs)
                    using (var arq = new ZipArchive(File.OpenRead(z), ZipArchiveMode.Read))
                        foreach (var e in arq.Entries)
                        {
                            if (string.IsNullOrEmpty(e.Name)) continue;
                            string destino = Path.GetFullPath(Path.Combine(Raiz, e.FullName));
                            if (!destino.StartsWith(Path.GetFullPath(Application.dataPath))) continue;   // só escreve dentro de Assets/
                            EditorUtility.DisplayProgressBar("ITM Kart · Luz", Path.GetFileName(z) + ": " + e.Name, 0.5f);
                            Directory.CreateDirectory(Path.GetDirectoryName(destino));
                            using (var src = e.Open()) using (var dst = new FileStream(destino, FileMode.Create)) src.CopyTo(dst);
                            n++;
                        }
            }
            finally { EditorUtility.ClearProgressBar(); }
            AssetDatabase.Refresh();
            EditorUtility.DisplayDialog("ITM Kart · Luz", n + " ficheiros da luz cozida postos no projeto (" + zs.Length + " ZIP(s)). Abre um mapa para ver.", "OK");
        }
    }
}
