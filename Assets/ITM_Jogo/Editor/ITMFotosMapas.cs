using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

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
        static readonly Dictionary<string, Vector3> Sitio = new Dictionary<string, Vector3>
        {
            { "ITM_Favela", new Vector3(0.30f, 26f, 11f) },
            { "ITM_Porto", new Vector3(0.55f, 28f, 12f) },
            { "ITM_Pizzaria", new Vector3(0.10f, 22f, 9f) },
            { "ITM_Arena", new Vector3(0.05f, 26f, 11f) },
            { "ITM_Monaco", new Vector3(0.12f, 26f, 11f) },
            { "ITM_Galactico", new Vector3(0.20f, 26f, 11f) },
            { "ITM_Natal", new Vector3(0.90f, 26f, 11f) },
            { "ITM_Canyon", new Vector3(0.68f, 30f, 13f) },
            { "ITM_Submerso", new Vector3(0.10f, 22f, 9f) },
            { "ITM_Nuvens", new Vector3(0.25f, 28f, 12f) },
            { "ITM_Escritorio", new Vector3(0.15f, 22f, 9f) },
        };
        static readonly Vector3 SitioAB = new Vector3(0.18f, 30f, 13f);

        [MenuItem("ITM/Jogo/6. Tirar fotos dos mapas", false, 25)]
        static void Tirar()
        {
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            var feitas = new List<string>();
            var lista = ITMMapas.Lista;
            try
            {
                for (int i = 0; i < lista.Length; i++)
                {
                    var m = lista[i];
                    if (string.IsNullOrEmpty(m.cena) || string.IsNullOrEmpty(m.foto)) continue;
                    if (m.cena == "ITM_Colgaia") continue;   // a do Colégio já está boa (tirada à mão)
                    string cena = ITMJogoMenu.PastaCenas + "/" + m.cena + ".unity";
                    string dados = ITMConstrutorMapa.PastaDados + "/" + m.cena + ".json";
                    if (!File.Exists(cena) || !File.Exists(dados)) continue;
                    EditorUtility.DisplayProgressBar("ITM Kart", "Foto de " + m.nome, i / (float)lista.Length);
                    EditorSceneManager.OpenScene(cena);
                    var d = JsonUtility.FromJson<DadosMapa>(File.ReadAllText(dados));
                    if (d == null || d.amostras == null || d.amostras.Length < 40) continue;
                    Vector3 s;
                    if (!Sitio.TryGetValue(m.cena, out s)) s = m.ab ? SitioAB : new Vector3(0.1f, 26f, 11f);
                    if (Foto(d.amostras, s, PastaFotos + m.foto.Substring(m.foto.LastIndexOf('/') + 1) + ".png")) feitas.Add(m.nome);
                }
            }
            finally
            {
                EditorUtility.ClearProgressBar();
            }
            AssetDatabase.Refresh();
            var menu = ITMJogoMenu.PastaCenas + "/" + ITMMenuPrincipal.Cena + ".unity";
            if (File.Exists(menu)) EditorSceneManager.OpenScene(menu);
            EditorUtility.DisplayDialog("ITM Kart", feitas.Count == 0 ? "Não encontrei mapas criados (corre primeiro o 2b)." :
                "Fotos novas (" + feitas.Count + "):\n\n" + string.Join("\n", feitas.ToArray()), "OK");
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

        static bool Foto(float[] a, Vector3 sitio, string ficheiro)
        {
            int n = a.Length / 4;
            int i = Mathf.Clamp(Mathf.RoundToInt(n * sitio.x), 0, n - 1);
            Vector3 aqui = Ponto(a, i);
            Vector3 atras = Ponto(a, Andar(a, i, -sitio.y));
            Vector3 frente = Ponto(a, Andar(a, i, 45f));
            Vector3 pos = atras + Vector3.up * sitio.z;
            Vector3 alvo = Vector3.Lerp(aqui, frente, 0.6f) + Vector3.up * 1.5f;

            var go = new GameObject("ITM Camara Foto");
            RenderTexture rt = null;
            Texture2D tex = null;
            try
            {
                var cam = go.AddComponent<Camera>();
                var principal = Camera.main;
                if (principal != null) { cam.CopyFrom(principal); }
                cam.clearFlags = CameraClearFlags.Skybox;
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
                tex = new Texture2D(Largura, Altura, TextureFormat.RGB24, false);
                tex.ReadPixels(new Rect(0, 0, Largura, Altura), 0, 0);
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
