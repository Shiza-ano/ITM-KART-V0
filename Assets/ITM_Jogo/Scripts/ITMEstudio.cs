using System.Collections;
using System.Collections.Generic;
using System.IO;
using ITMPersonagens;
using UnityEngine;

namespace ITMJogo
{
    // 22/12: ESTÚDIO — fotografa com fundo transparente todas as personagens (e versões), os karts LENDA e a decoração do galpão, tal
    // como aparecem no jogo. As cartas, cabeças, retratos e ícones são montados depois por Ferramentas/remake/retratos56.py.
    // Corre com a ordem "estudio" (teste/ordem.txt). Saída: Assets/_Recursos/Extra~/teste/estudio/
    public class ITMEstudio : MonoBehaviour
    {
        public const string Chave = "ITM_Estudio"; public static bool Acabou;
        Camera cam; string pasta; readonly List<string> linhas = new List<string>(); Transform mesa;

        IEnumerator Start()
        {
            DontDestroyOnLoad(gameObject);
            pasta = Application.dataPath + "/_Recursos/Extra~/teste/estudio/"; Directory.CreateDirectory(pasta);
            yield return new WaitForSecondsRealtime(2f);
            foreach (var g in FindObjectsByType<Canvas>(FindObjectsSortMode.InstanceID)) g.enabled = false;
            foreach (var l in FindObjectsByType<Light>(FindObjectsSortMode.InstanceID)) l.enabled = false;
            var mc = FindFirstObjectByType<ITMMenuCena>(); if (mc != null) Destroy(mc.gameObject);
            mesa = new GameObject("Mesa").transform; mesa.position = new Vector3(0f, 500f, 0f);
            Luz(new Vector3(32f, 208f, 0f), new Color(1f, 0.96f, 0.9f), 1.5f); Luz(new Vector3(15f, 20f, 0f), new Color(0.55f, 0.72f, 1f), 0.7f);
            cam = new GameObject("Camara Estudio").AddComponent<Camera>(); cam.enabled = false; cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = new Color(0f, 0f, 0f, 0f);
            cam.allowHDR = false; cam.nearClipPlane = 0.05f; cam.farClipPlane = 60f;
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat; RenderSettings.ambientLight = new Color(0.62f, 0.64f, 0.72f); RenderSettings.fog = false;
            // teste/estudio_ids.txt: só estas personagens (ids separados por espaços), sem karts nem decoração
            string fi = Application.dataPath + "/_Recursos/Extra~/teste/estudio_ids.txt"; var so = File.Exists(fi) ? new HashSet<string>(File.ReadAllText(fi).Split(' ', '\n', '\r')) : null;
            for (int id = 0; id < ITMElenco.Total; id++)
            {
                if (so != null && !so.Contains(id.ToString())) continue;
                for (int v = 0; v < 6; v++)
                {
                    if (v > 0 && (!ITMSkins.EBase(id) || !ITMVariantes.Existe(id, v))) continue;
                    GameObject p = null; try { p = ITMElenco.Criar(id); } catch (System.Exception e) { linhas.Add("ERRO " + id + " " + v + " " + e.Message); }
                    if (p == null) continue;
                    p.transform.SetParent(mesa, false); yield return null;
                    p.transform.localRotation = Quaternion.Euler(0f, 22f, 0f); caixa = null;
                    if (v > 0) { caixa = Caixa(p); try { ITMVariantes.Aplicar(p, v, id); } catch (System.Exception e) { linhas.Add("ERRO versao " + id + " " + v + " " + e.Message); } yield return null; }   // enquadra pelo corpo, sem contar com as auras
                    var rig = p.GetComponent<ITMRig>(); float y = Foto(p, 1200, 1300, 30f, 6f, "c_" + id + "_" + v, rig != null ? rig.cabeca : null); linhas.Add("c " + id + " " + v + " " + y.ToString("0.000", System.Globalization.CultureInfo.InvariantCulture));
                    if (v == 0)
                    {
                        var ps = p.AddComponent<ITMMenuPose>(); ps.rig = rig; ps.pose = new[] { 1, 4, 3, 6, 1, 2, 0 }[id % 7]; ps.corpo = p.transform;
                        p.transform.localRotation = Quaternion.Euler(0f, 30f, 0f); yield return null; yield return null;
                        Foto(p, 900, 1050, 34f, -7f, "f_" + id, null);
                    }
                    Destroy(p); yield return null;
                }
            }
            for (int k = 0; so == null && k < ITMGaragemTeste.Total; k++)
            {
                var g = new GameObject("K").transform; g.SetParent(mesa, false); g.localScale = Vector3.one * 0.01f; g.localRotation = Quaternion.Euler(0f, 38f, 0f);
                try { ITMGaragemTeste.Vitrine(g, k, 5); } catch (System.Exception e) { linhas.Add("ERRO kart " + k + " " + e.Message); }
                yield return null; Foto(g.gameObject, 640, 480, 26f, 18f, "k_" + ITMGaragemTeste.IdKart(k), null); Destroy(g.gameObject); yield return null;
            }
            foreach (var d in ITMGalpao.Decos)
            {
                if (so != null) break;
                var g = new GameObject("D").transform; g.SetParent(mesa, false); bool ok = false;
                try { ok = ITMGalpaoMoveis.Por(d.id, g, 9f); } catch (System.Exception e) { linhas.Add("ERRO deco " + d.id + " " + e.Message); }
                yield return null; if (ok) { g.localRotation = Quaternion.Euler(0f, 30f, 0f); Foto(g.gameObject, 480, 480, 28f, 20f, "d_" + d.id, null); }
                Destroy(g.gameObject); yield return null;
            }
            linhas.Add("FIM"); File.WriteAllLines(pasta + "lista.txt", linhas.ToArray()); Acabou = true;
        }

        void Luz(Vector3 r, Color c, float f) { var l = new GameObject("L").AddComponent<Light>(); l.type = LightType.Directional; l.transform.rotation = Quaternion.Euler(r); l.color = c; l.intensity = f; l.shadows = LightShadows.None; }

        Bounds? caixa;
        static Bounds Caixa(GameObject g)
        {
            var b = new Bounds(); bool tem = false;
            foreach (var r in g.GetComponentsInChildren<Renderer>()) { if (!r.enabled || r is ParticleSystemRenderer || r is TrailRenderer) continue; if (!tem) { b = r.bounds; tem = true; } else b.Encapsulate(r.bounds); }
            return b;
        }

        // enquadra pela caixa das peças e devolve a altura (0 = baixo, 1 = cima) do pescoço na imagem
        float Foto(GameObject g, int w, int h, float fov, float el, string nome, Transform pescoco)
        {
            var rs = g.GetComponentsInChildren<Renderer>(); var b = new Bounds(); bool tem = false;
            foreach (var r in rs) { if (!r.enabled || r is ParticleSystemRenderer || r is TrailRenderer) continue; if (!tem) { b = r.bounds; tem = true; } else b.Encapsulate(r.bounds); }
            if (!tem) return 0f; if (caixa.HasValue) { b = caixa.Value; caixa = null; }
            cam.fieldOfView = fov; cam.aspect = w / (float)h;
            float t = Mathf.Tan(fov * 0.5f * Mathf.Deg2Rad), dist = Mathf.Max(b.size.y * 0.5f / t, Mathf.Max(b.size.x, b.size.z) * 0.5f / (t * cam.aspect)) * 1.12f + Mathf.Max(b.size.x, b.size.z) * 0.35f;
            var dir = Quaternion.Euler(-el, 0f, 0f) * Vector3.forward; cam.transform.position = b.center + dir * dist; cam.transform.rotation = Quaternion.LookRotation(b.center - cam.transform.position, Vector3.up);
            cam.farClipPlane = dist + 40f;
            var rt = new RenderTexture(w, h, 24, RenderTextureFormat.ARGB32); rt.antiAliasing = 8; cam.targetTexture = rt; cam.Render();
            float y = pescoco != null ? cam.WorldToViewportPoint(pescoco.position).y : 0f;
            RenderTexture.active = rt; var tx = new Texture2D(w, h, TextureFormat.RGBA32, false); tx.ReadPixels(new Rect(0, 0, w, h), 0, 0); tx.Apply(); RenderTexture.active = null; cam.targetTexture = null;
            File.WriteAllBytes(pasta + nome + ".png", tx.EncodeToPNG()); Destroy(tx); rt.Release(); Destroy(rt); return y;
        }
    }
}
