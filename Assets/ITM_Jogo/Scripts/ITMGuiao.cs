using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Reflection;
using ITMPersonagens;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace ITMJogo
{
    // 23/12: GUIÃO DE TESTES — ordem "guiao" (teste/ordem.txt). Lê teste/guiao.txt, uma ação por linha, e escreve em teste/guiao/:
    //   cena ITM_Pizzaria | espera 3 | foto nome (ecrã com menus) | vista nome x y z  ax ay az [fov] (câmara livre, sem menus)
    //   faz Classe.Metodo [números] (métodos estáticos) | filme nome id acao [segundos] [rumo] (acao: anda:1.6 corre:6 para senta joga festeja emote:5)
    //   objetos nome x z raio (lista o que está perto de um ponto)
    public class ITMGuiao : MonoBehaviour
    {
        public const string Chave = "ITM_Guiao"; public static bool Acabou; string pasta; readonly List<string> log = new List<string>();
        static float N(string s) { return float.Parse(s, CultureInfo.InvariantCulture); }

        IEnumerator Start()
        {
            DontDestroyOnLoad(gameObject); Application.runInBackground = true; string raiz = Application.dataPath + "/_Recursos/Extra~/teste/"; pasta = raiz + "guiao/"; Directory.CreateDirectory(pasta);
            Application.logMessageReceived += Erros;
            yield return new WaitForSecondsRealtime(1.5f);
            foreach (var l in File.ReadAllLines(raiz + "guiao.txt"))
            {
                var p = l.Trim().Split(new[] { ' ' }, System.StringSplitOptions.RemoveEmptyEntries); if (p.Length == 0 || p[0].StartsWith("#")) continue;
                if (p[0] == "cena") { ITMMapas_Carregar(p[1]); yield return null; yield return new WaitForSecondsRealtime(1f); }
                else if (p[0] == "espera") yield return new WaitForSecondsRealtime(N(p[1]));
                else if (p[0] == "foto") { yield return new WaitForEndOfFrame(); var t = ScreenCapture.CaptureScreenshotAsTexture(); File.WriteAllBytes(pasta + p[1] + ".jpg", t.EncodeToJPG(88)); Destroy(t); }
                else if (p[0] == "vista") Vista(p);
                else if (p[0] == "faz") Fazer(p);
                else if (p[0] == "pref") { log.Add("pref " + p[1] + " era " + PlayerPrefs.GetInt(p[1], -1)); if (p[2] == "x") PlayerPrefs.DeleteKey(p[1]); else PlayerPrefs.SetInt(p[1], int.Parse(p[2])); }
                else if (p[0] == "objetos") Objetos(p);
                else if (p[0] == "pista") Pista(p);
                else if (p[0] == "grupo") yield return Grupo(p);
                else if (p[0] == "nokart") yield return NoKart(p);
                else if (p[0] == "filme") yield return Filme(p);
                else if (p[0] == "manda") { Component ob = null; foreach (var mb in FindObjectsByType<MonoBehaviour>(FindObjectsSortMode.InstanceID)) if (mb.GetType().Name == p[1]) { ob = mb; break; } log.Add("manda " + p[1] + "." + p[2] + (ob == null ? " NÃO HÁ" : "")); if (ob != null) ob.SendMessage(p[2], SendMessageOptions.DontRequireReceiver); }
                else if (p[0] == "campo")   // campo Classe Nome 0|1 (bool estático)
                {
                    var f = System.Type.GetType("ITMJogo." + p[1]).GetField(p[2], BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic); if (f == null) log.Add("sem campo " + p[2]); else f.SetValue(null, f.FieldType == typeof(bool) ? (object)(p[3] == "1") : (object)int.Parse(p[3]));
                }
                else if (p[0] == "clica")   // clica no primeiro botão visível com este texto
                {
                    string alvo = l.Trim().Substring(6).ToUpperInvariant(); bool feito = false;
                    foreach (var bt in FindObjectsByType<UnityEngine.UI.Button>(FindObjectsSortMode.InstanceID))
                    {
                        if (!bt.isActiveAndEnabled) continue; bool e = bt.name.ToUpperInvariant() == alvo; foreach (var tx in bt.GetComponentsInChildren<UnityEngine.UI.Text>()) if (tx.text.ToUpperInvariant().Contains(alvo)) e = true;
                        if (e) { bt.onClick.Invoke(); feito = true; break; }
                    }
                    log.Add("clica " + alvo + (feito ? "" : " NÃO ENCONTREI"));
                }
                yield return null;
            }
            log.Add("FIM"); File.WriteAllLines(pasta + "log.txt", log.ToArray()); Application.logMessageReceived -= Erros; Time.captureFramerate = 0; Acabou = true;
        }
        void Erros(string m, string st, LogType t) { if (t == LogType.Error || t == LogType.Exception) { if (log.Count < 400) log.Add(t + ": " + m + " | " + (st.Length > 260 ? st.Substring(0, 260) : st).Replace("\n", " < ")); } }
        static void ITMMapas_Carregar(string cena) { Time.timeScale = 1f; SceneManager.LoadScene(cena); }

        void Fazer(string[] p)
        {
            try
            {
                int d = p[1].LastIndexOf('.'); var tipo = System.Type.GetType("ITMJogo." + p[1].Substring(0, d)); var args = new List<string>(p); args.RemoveRange(0, 2);
                foreach (var m in tipo.GetMethods(BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic))
                {
                    if (m.Name != p[1].Substring(d + 1)) continue; var ps = m.GetParameters(); if (ps.Length != args.Count) continue; var v = new object[ps.Length];
                    for (int i = 0; i < v.Length; i++) { var pt = ps[i].ParameterType; v[i] = pt == typeof(string) ? args[i] : pt == typeof(bool) ? args[i] == "1" : pt.IsEnum ? System.Enum.Parse(pt, args[i]) : System.Convert.ChangeType(N(args[i]), pt); }
                    var r = m.Invoke(null, v); log.Add(p[1] + " -> " + r); return;
                }
                log.Add("não encontrei " + p[1]);
            }
            catch (System.Exception e) { log.Add("ERRO " + p[1] + " " + (e.InnerException ?? e)); }
        }

        void Vista(string[] p)
        {
            var de = new Vector3(N(p[2]), N(p[3]), N(p[4])); var para = new Vector3(N(p[5]), N(p[6]), N(p[7])); var velha = Camera.main;
            var g = new GameObject("CamGuiao"); var c = g.AddComponent<Camera>(); if (velha != null) c.CopyFrom(velha); c.enabled = false; c.fieldOfView = p.Length > 8 ? N(p[8]) : 60f; c.farClipPlane = 1500f; c.nearClipPlane = 0.05f; c.cullingMask &= ~(1 << 5); { var dd = UnityEngine.Rendering.Universal.CameraExtensions.GetUniversalAdditionalCameraData(c); if (dd != null) dd.renderPostProcessing = true; }
            g.transform.position = de; g.transform.rotation = Quaternion.LookRotation(para - de); Tirar(c, 1280, 720, p[1]); Destroy(g);
        }
        // grupo nome lado(d|m) id id id... : fotografia de equipa com fundo transparente (menu da pausa). Filas: a primeira à frente, as outras em degraus
        IEnumerator Grupo(string[] p)
        {
            bool magma = p[2] == "m"; int n = p.Length - 3; var filas = n <= 5 ? new[] { 2, 3 } : new[] { 4, 5, 6, 6 }; var mesa = new GameObject("MesaGrupo").transform; mesa.position = new Vector3(0, 700, 0); var velhas = new List<Light>();
            foreach (var v in FindObjectsByType<Light>(FindObjectsSortMode.InstanceID)) if (v.enabled) { v.enabled = false; velhas.Add(v); }
            var amb = RenderSettings.ambientLight; var modo = RenderSettings.ambientMode; RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat; RenderSettings.ambientLight = magma ? new Color(0.46f, 0.36f, 0.38f) : new Color(0.36f, 0.42f, 0.54f); bool nev = RenderSettings.fog; RenderSettings.fog = false;
            System.Action<Vector3, Color, float> L = (r, c, f) => { var l = new GameObject("L").AddComponent<Light>(); l.transform.SetParent(mesa); l.type = LightType.Directional; l.transform.rotation = Quaternion.Euler(r); l.color = c; l.intensity = f; l.shadows = LightShadows.None; };
            L(new Vector3(34, magma ? 212 : 148, 0), new Color(1f, 0.96f, 0.9f), 1.15f); L(new Vector3(12, magma ? 40 : -40, 0), magma ? new Color(1f, 0.45f, 0.2f) : new Color(0.35f, 0.65f, 1f), 1.7f); L(new Vector3(15, 180 + (magma ? 60 : -60), 0), magma ? new Color(1f, 0.4f, 0.25f) : new Color(0.4f, 0.7f, 1f), 0.6f);
            int k = 0; float topo = 0f, larg = 0f;
            for (int f = 0; f < filas.Length && k < n; f++)
                for (int i = 0, q = Mathf.Min(filas[f], n - k); i < q; i++, k++)
                {
                    int id = (int)N(p[3 + k]); GameObject b = null; try { b = ITMElenco.Criar(id); } catch (System.Exception e) { log.Add("grupo " + e.Message); } if (b == null) continue;
                    var pe = new GameObject("G" + id).transform; pe.SetParent(mesa, false); float x = (i - (q - 1) * 0.5f) * (n <= 5 ? 1.02f : 0.98f), h = ITMClasses.Altura(id) * (id == 21 || id == 13 || id == 5 || id == 26 || id == 1 ? 1.12f : 1f); pe.localPosition = new Vector3(x, f * (n <= 5 ? 0.62f : 0.66f), -f * 0.85f); b.transform.SetParent(pe, false); ITMGalpaoJogo.Ajustar(b.transform, h); pe.localRotation = Quaternion.Euler(0, (magma ? -1f : 1f) * -16f - x * 5f, 0);
                    var ps = pe.gameObject.AddComponent<ITMMenuPose>(); ps.rig = b.GetComponent<ITMRig>(); ps.corpo = b.transform; ps.pose = new[] { 2, 0, 1, 5, 6, 0, 2, 3 }[(id + k) % 8]; topo = Mathf.Max(topo, pe.localPosition.y + h); larg = Mathf.Max(larg, Mathf.Abs(x) + 0.75f);
                    yield return null;
                }
            yield return new WaitForSecondsRealtime(0.8f);
            int W = n <= 5 ? 1000 : 1400, H = n <= 5 ? 1000 : 1150; var cg = new GameObject("CamGrupo"); var c = cg.AddComponent<Camera>(); c.enabled = false; c.clearFlags = CameraClearFlags.SolidColor; c.backgroundColor = new Color(0, 0, 0, 0); c.allowHDR = false; c.fieldOfView = 24f; c.nearClipPlane = 0.1f; c.farClipPlane = 80f; c.aspect = W / (float)H;
            float dist = Mathf.Max((topo * 0.5f + 0.12f) / Mathf.Tan(12f * Mathf.Deg2Rad), larg / (Mathf.Tan(12f * Mathf.Deg2Rad) * c.aspect)) + 1.5f; cg.transform.position = mesa.position + new Vector3(0, topo * 0.5f + 0.5f, dist); cg.transform.rotation = Quaternion.LookRotation(mesa.position + new Vector3(0, topo * 0.5f, 0) - cg.transform.position);
            var rt = new RenderTexture(W, H, 24, RenderTextureFormat.ARGB32); rt.antiAliasing = 8; c.targetTexture = rt; c.Render(); RenderTexture.active = rt; var t = new Texture2D(W, H, TextureFormat.RGBA32, false); t.ReadPixels(new Rect(0, 0, W, H), 0, 0); t.Apply(); RenderTexture.active = null; c.targetTexture = null; File.WriteAllBytes(pasta + p[1] + ".png", t.EncodeToPNG());
            Destroy(t); rt.Release(); Destroy(rt); Destroy(cg); Destroy(mesa.gameObject); foreach (var v in velhas) if (v != null) v.enabled = true; RenderSettings.ambientMode = modo; RenderSettings.ambientLight = amb; RenderSettings.fog = nev; yield return null;
        }

        // pista nome quantas : fotos ao longo da pista (câmara a 3,2 m, a olhar em frente), numa folha só
        void Pista(string[] p)
        {
            var g0 = GameObject.Find("ITM_CheckpointsIA"); if (g0 == null) g0 = GameObject.Find("ITM_CheckpointsVolta"); if (g0 == null) { log.Add("sem checkpoints " + p[1]); return; }
            int n = (int)N(p[2]), t = g0.transform.childCount, cols = 3, W = 640, H = 360, lin = (n + cols - 1) / cols; var folha = new Texture2D(W * cols, H * lin, TextureFormat.RGB24, false); var velha = Camera.main;
            var g = new GameObject("CamGuiao"); var c = g.AddComponent<Camera>(); if (velha != null) c.CopyFrom(velha); c.enabled = false; c.fieldOfView = 62f; c.farClipPlane = 1500f; c.cullingMask &= ~(1 << 5); var rt = new RenderTexture(W, H, 24, RenderTextureFormat.ARGB32); rt.antiAliasing = 4;
            var dd = UnityEngine.Rendering.Universal.CameraExtensions.GetUniversalAdditionalCameraData(c); if (dd != null) dd.renderPostProcessing = true;
            for (int k = 0; k < n; k++)
            {
                int i = k * t / n; var a = g0.transform.GetChild(i).position; var b = g0.transform.GetChild(Mathf.Min(t - 1, i + Mathf.Max(1, t / 40)) == i ? 0 : Mathf.Min(t - 1, i + Mathf.Max(1, t / 40))).position; var d = b - a; d.y *= 0.5f; if (d.sqrMagnitude < 0.01f) d = Vector3.forward;
                g.transform.position = a + Vector3.up * 2.6f - d.normalized * 3f; g.transform.rotation = Quaternion.LookRotation(d.normalized + Vector3.down * 0.05f); c.aspect = W / (float)H; c.targetTexture = rt; c.Render(); RenderTexture.active = rt; folha.ReadPixels(new Rect(0, 0, W, H), k % cols * W, (lin - 1 - k / cols) * H); RenderTexture.active = null; c.targetTexture = null; log.Add(p[1] + " " + k + " " + a.ToString("F1"));
            }
            folha.Apply(); File.WriteAllBytes(pasta + p[1] + ".jpg", folha.EncodeToJPG(85)); Destroy(folha); rt.Release(); Destroy(rt); Destroy(g);
        }
        void Tirar(Camera c, int w, int h, string nome)
        {
            var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32); rt.antiAliasing = 4; c.aspect = w / (float)h; c.targetTexture = rt; c.Render(); RenderTexture.active = rt; var t = new Texture2D(w, h, TextureFormat.RGB24, false); t.ReadPixels(new Rect(0, 0, w, h), 0, 0); t.Apply(); RenderTexture.active = null; c.targetTexture = null;
            File.WriteAllBytes(pasta + nome + ".jpg", t.EncodeToJPG(88)); Destroy(t); rt.Release(); Destroy(rt);
        }
        void Objetos(string[] p)
        {
            var c = new Vector2(N(p[2]), N(p[3])); float r = N(p[4]); var ls = new List<string>();
            foreach (var x in FindObjectsByType<Renderer>(FindObjectsSortMode.InstanceID)) { var b = x.bounds; if (Vector2.Distance(new Vector2(b.center.x, b.center.z), c) > r) continue; ls.Add(x.name + " | pai " + (x.transform.parent != null ? x.transform.parent.name : "-") + " | c " + b.center.ToString("F2") + " t " + b.size.ToString("F2") + " | " + (x.sharedMaterial != null ? x.sharedMaterial.name : "-")); }
            File.WriteAllLines(pasta + p[1] + ".txt", ls.ToArray());
        }

        // nokart nome kart id id id...: cada piloto sentado no kart LENDA, em 3 ângulos (uma linha por piloto)
        IEnumerator NoKart(string[] p)
        {
            const int W = 560, H = 420; int n = p.Length - 3; var folha = new Texture2D(W * 3, H * n, TextureFormat.RGB24, false); var rt = new RenderTexture(W, H, 24, RenderTextureFormat.ARGB32); rt.antiAliasing = 4;
            var lg = new GameObject("L").AddComponent<Light>(); lg.type = LightType.Directional; lg.transform.rotation = Quaternion.Euler(42, 200, 0); lg.intensity = 1.2f;
            for (int i = 0; i < n; i++)
            {
                var raiz = new GameObject("MesaKart").transform; raiz.position = new Vector3(0, 800, 0); GameObject prefab = null; int skin = -1;
                foreach (var o in ITMKarts.Opcoes) if (o.chave == ITMLoja.KartGratis) { prefab = o.prefab; skin = ITMKarts.SkinDe(o, 1); break; }
                if (prefab == null) prefab = ITMKarts.Classico; if (prefab == null) { log.Add("sem chassis"); yield break; }
                var k = ITMKarts.CriarVisual(prefab, raiz); k.transform.localPosition = Vector3.zero; k.transform.localRotation = Quaternion.identity; if (skin >= 0) ITMKarts.AplicarSkin(k, skin); yield return null;
                ITMGaragemTeste.NoFantasma(k, p[2], 5, false); yield return null; yield return null; ITMSentar.Sentar(ITMSentar.Medir(k.transform), (int)N(p[3 + i])); yield return null; yield return null;
                var cg = new GameObject("CamKart"); var c = cg.AddComponent<Camera>(); c.enabled = false; c.clearFlags = CameraClearFlags.SolidColor; c.backgroundColor = new Color(0.42f, 0.55f, 0.78f); c.fieldOfView = 26f; c.nearClipPlane = 0.05f; c.farClipPlane = 60f; c.aspect = W / (float)H;
                for (int a = 0; a < 3; a++)
                {
                    var d = Quaternion.Euler(0, new[] { 35f, 90f, 215f }[a], 0) * Vector3.forward * 6.6f + Vector3.up * 2.1f; cg.transform.position = raiz.position + d + Vector3.up * 0.7f; cg.transform.rotation = Quaternion.LookRotation(-d);
                    yield return new WaitForEndOfFrame(); c.targetTexture = rt; c.Render(); RenderTexture.active = rt; folha.ReadPixels(new Rect(0, 0, W, H), a * W, (n - 1 - i) * H); RenderTexture.active = null; c.targetTexture = null;
                }
                Destroy(cg); Destroy(raiz.gameObject); yield return null;
            }
            folha.Apply(); File.WriteAllBytes(pasta + p[1] + ".jpg", folha.EncodeToJPG(88)); Destroy(folha); rt.Release(); Destroy(rt); Destroy(lg.gameObject);
        }

        // tira de 16 instantes (8 x 2) de uma personagem a mexer-se, sobre um chão
        IEnumerator Filme(string[] p)
        {
            int id = (int)N(p[2]); string ac = p[3]; float dur = p.Length > 4 ? N(p[4]) : 1.2f, rumo = p.Length > 5 ? N(p[5]) : 35f; const int W = 250, H = 300;
            var mesa = new GameObject("MesaFilme").transform; mesa.position = new Vector3(0, 900, 0); var chao = GameObject.CreatePrimitive(PrimitiveType.Cube); chao.transform.SetParent(mesa, false); chao.transform.localPosition = new Vector3(0, -0.05f, 0); chao.transform.localScale = new Vector3(6, 0.1f, 6);
            var l = new GameObject("L").AddComponent<Light>(); l.type = LightType.Directional; l.transform.SetParent(mesa); l.transform.rotation = Quaternion.Euler(42, 200, 0); l.intensity = 1.3f; l.shadows = LightShadows.Soft;
            GameObject b = null; try { b = ITMElenco.Criar(id); } catch (System.Exception e) { log.Add("filme " + e.Message); }
            if (b == null) yield break; b.transform.SetParent(mesa, false); ITMGalpaoJogo.Ajustar(b.transform, ITMClasses.Altura(id)); var rig = b.GetComponent<ITMRig>(); mesa.rotation = Quaternion.Euler(0, rumo - 180f, 0);
            var cg = new GameObject("CamFilme"); var c = cg.AddComponent<Camera>(); c.enabled = false; c.clearFlags = CameraClearFlags.SolidColor; c.backgroundColor = new Color(0.42f, 0.55f, 0.78f); c.fieldOfView = 26f; c.nearClipPlane = 0.05f; c.farClipPlane = 60f; cg.transform.position = mesa.position + new Vector3(0, 1.25f, -4.9f); cg.transform.rotation = Quaternion.LookRotation(new Vector3(0, -0.42f, 4.9f));
            string[] q = ac.Split(':'); ITMAndar an = null; if (q[0] == "emote") { var em = b.AddComponent<ITMEmote>(); em.emote = (int)N(q[1]); } else an = ITMAndar.De(rig, id);
            var folha = new Texture2D(W * 8, H * 2, TextureFormat.RGB24, false); var rt = new RenderTexture(W, H, 24, RenderTextureFormat.ARGB32); rt.antiAliasing = 4; Time.captureFramerate = 60; float t = 0f, aq = q[0] == "para" ? 0f : 0.6f;
            for (int k = 0; k < 16; k++)
            {
                float alvo = aq + dur * k / 16f; if (an == null) alvo = dur * k / 16f;
                do { yield return null; t += Time.deltaTime; if (an != null) { if (q[0] == "anda" || q[0] == "corre") an.Mover(q.Length > 1 ? N(q[1]) : 1.6f, true, 0f, Time.deltaTime); else if (q[0] == "para") an.Mover(0f, true, 0f, Time.deltaTime); else if (q[0] == "senta") an.Sentado(0.45f, Time.deltaTime); else an.Fazer(q[0] == "joga" ? 3 : 4, Time.deltaTime); } } while (t < alvo);
                yield return new WaitForEndOfFrame(); c.aspect = W / (float)H; c.targetTexture = rt; c.Render(); RenderTexture.active = rt; folha.ReadPixels(new Rect(0, 0, W, H), k % 8 * W, (1 - k / 8) * H); RenderTexture.active = null; c.targetTexture = null;
            }
            Time.captureFramerate = 0; folha.Apply(); File.WriteAllBytes(pasta + p[1] + ".jpg", folha.EncodeToJPG(88)); Destroy(folha); rt.Release(); Destroy(rt); Destroy(cg); Destroy(mesa.gameObject);
        }
    }
}
