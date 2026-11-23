using System.Collections;
using System.Collections.Generic;
using System.IO;
using ITMPersonagens;
using UnityEngine;

namespace ITMJogo
{
    // v0.9o FOTOS PARA A CAPA DO MENU: monta cada kart com o piloto SENTADO exatamente como na corrida (o mesmo caminho do
    // fantasma do contra-relógio: chassis + kart da garagem no LENDA + ITMSentar) e tira fotos com o fundo TRANSPARENTE
    // de vários ângulos, para pôr por cima do cenário. Também tira os vilões (de pé) para o céu.
    // A transparência sai de duas fotos iguais, uma com o fundo preto e outra com o fundo branco (o que muda é o fundo),
    // por isso funciona com qualquer shader. As fotos vão para a pasta "Capa" ao lado da pasta Assets.
    // Arranca pelo menu ITM > Jogo > 8 (entra em Play sozinho, tira tudo e sai).
    public class ITMFotosCapa : MonoBehaviour
    {
        public static bool Terminado;
        public static string Resumo = "";
        const int Tam = 1800;

        struct Par
        {
            public string nome, kart; public int piloto; public Vector3 pose;   // pose = (inclinar à frente, rumo, tombar) em graus
            public Par(string n, int p, string k, Vector3 po) { nome = n; piloto = p; kart = k; pose = po; }
        }

        // os cinco da capa + a Coxinha batida com a Banana (easter egg)
        static readonly Par[] Pares =
        {
            new Par("1_santos_coroa_salto", 12, "coroa", new Vector3(-12f, 0f, 0f)),
            new Par("2_paulo_ninja_derrapa", 0, "ninja", new Vector3(0f, 0f, -6f)),
            new Par("3_mechapaulo_pesadelo", 2, "pesadelo", Vector3.zero),
            new Par("4_dino_dragao", 5, "dragao", Vector3.zero),
            new Par("5_mechadino_tanque", 6, "tanque", Vector3.zero),
            new Par("6_coxinha_banana_batida", 28, "banana", new Vector3(6f, 0f, 26f)),
        };
        static readonly int[] Viloes = { 21, 13 };   // Espectro e Magma
        // ângulos da câmara à volta do kart (0 = de frente, 90 = do lado esquerdo do kart) e altura
        static readonly string[] NomesAng = { "frente", "frente34_esq", "frente34_dir", "lado", "tras34" };
        static readonly float[] Azimute = { 0f, 35f, -35f, 90f, 150f };
        static readonly float[] Elevacao = { 8f, 12f, 12f, 6f, 14f };

        public static string Pasta { get { return Path.GetFullPath(Path.Combine(Application.dataPath, "..", "Capa")); } }

        IEnumerator Start()
        {
            Terminado = false;
            Directory.CreateDirectory(Pasta);
            // estúdio longe de tudo, sem nevoeiro, com só a nossa luz
            RenderSettings.fog = false;
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
            RenderSettings.ambientLight = new Color(0.56f, 0.53f, 0.6f);
            foreach (var l in FindObjectsByType<Light>(FindObjectsSortMode.InstanceID)) l.enabled = false;
            var lg = new GameObject("Luz Capa");
            lg.transform.rotation = Quaternion.Euler(32f, 150f, 0f);
            var luz = lg.AddComponent<Light>();
            luz.type = LightType.Directional; luz.intensity = 1.25f; luz.color = new Color(1f, 0.9f, 0.78f); luz.shadows = LightShadows.Soft;
            var cg = new GameObject("Camara Capa");
            var cam = cg.AddComponent<Camera>();
            cam.enabled = false; cam.fieldOfView = 22f; cam.nearClipPlane = 0.05f; cam.farClipPlane = 80f;
            cam.clearFlags = CameraClearFlags.SolidColor; cam.allowHDR = false;
            var origem = new Vector3(0f, -2000f, 0f);
            int feitas = 0;

            foreach (var par in Pares)
            {
                var raiz = new GameObject("Capa " + par.nome).transform;
                raiz.position = origem;
                GameObject prefab = null; int skin = -1;
                foreach (var o in ITMKarts.Opcoes) if (o.chave == ITMLoja.KartGratis) { prefab = o.prefab; skin = ITMKarts.SkinDe(o, 1); break; }
                if (prefab == null) prefab = ITMKarts.Classico;
                if (prefab == null) { Debug.LogWarning("ITM capa: não há o chassis do kart"); break; }
                var k = ITMKarts.CriarVisual(prefab, raiz);
                k.transform.localPosition = Vector3.zero; k.transform.localRotation = Quaternion.identity;
                // v0.9o: a carenagem ITM tem de existir para o kart da garagem se montar por cima (sem ela ficava o kart vermelho)
                if (skin >= 0) ITMKarts.AplicarSkin(k, skin);
                yield return null;
                ITMGaragemTeste.NoFantasma(k, par.kart, 5, false);
                yield return null;
                yield return null;   // o Animator senta o piloto original (para medir o lugar)
                var lugar = ITMSentar.Medir(k.transform);
                ITMSentar.Sentar(lugar, par.piloto);
                yield return null;
                foreach (var inc in raiz.GetComponentsInChildren<ITMInclinar>(true)) inc.enabled = false;
                foreach (var c in raiz.GetComponentsInChildren<Collider>(true)) c.enabled = false;
                foreach (var rb in raiz.GetComponentsInChildren<Rigidbody>(true)) rb.isKinematic = true;
                k.transform.localRotation = Quaternion.Euler(par.pose.x, par.pose.y, par.pose.z);
                yield return null;
                for (int a = 0; a < NomesAng.Length; a++)
                    if (Foto(cam, raiz, Azimute[a], Elevacao[a], par.nome + "_" + NomesAng[a])) feitas++;
                Destroy(raiz.gameObject);
                yield return null;
            }

            foreach (int id in Viloes)
            {
                var raiz = new GameObject("Capa vilão " + id).transform;
                raiz.position = origem;
                var p = ITMElenco.Criar(id);
                if (p == null) continue;
                p.transform.SetParent(raiz, false);
                foreach (var c in p.GetComponentsInChildren<Collider>(true)) c.enabled = false;
                yield return null;
                string n = "7_vilao_" + ITMElenco.Ficheiros[id].ToLower();
                for (int a = 0; a < 3; a++)
                    if (Foto(cam, raiz, Azimute[a], 4f, n + "_" + NomesAng[a])) feitas++;
                Destroy(raiz.gameObject);
                yield return null;
            }
            Resumo = feitas + " fotos em " + Pasta;
            Debug.Log("ITM capa: " + Resumo);
            Terminado = true;
        }

        // enquadra tudo o que está debaixo de 'raiz' a partir do ângulo pedido e grava o PNG transparente (recortado)
        static bool Foto(Camera cam, Transform raiz, float azimute, float elevacao, string nome)
        {
            var rends = raiz.GetComponentsInChildren<Renderer>();
            if (rends.Length == 0) return false;
            Bounds b = new Bounds(); bool tem = false;
            foreach (var r in rends)
            {
                if (!r.enabled || !r.gameObject.activeInHierarchy || r is ParticleSystemRenderer) continue;
                if (!tem) { b = r.bounds; tem = true; } else b.Encapsulate(r.bounds);
            }
            if (!tem) return false;
            Vector3 frente = raiz.forward;
            Vector3 dir = Quaternion.AngleAxis(azimute, Vector3.up) * frente;
            dir = Quaternion.AngleAxis(-elevacao, Vector3.Cross(dir, Vector3.up)) * dir;   // sobe a câmara
            float raio = b.extents.magnitude;
            float dist = raio / Mathf.Sin(cam.fieldOfView * 0.5f * Mathf.Deg2Rad) * 1.05f;
            cam.transform.position = b.center + dir.normalized * dist;
            cam.transform.LookAt(b.center);
            var rt = new RenderTexture(Tam, Tam, 24, RenderTextureFormat.ARGB32);
            rt.antiAliasing = 8; rt.Create();
            cam.targetTexture = rt;
            var antes = RenderTexture.active;
            try
            {
                Color[] preto = Render(cam, rt, Color.black), branco = Render(cam, rt, Color.white);
                var px = new Color[preto.Length];
                int x0 = Tam, y0 = Tam, x1 = -1, y1 = -1;
                for (int i = 0; i < px.Length; i++)
                {
                    Color cp = preto[i], cb = branco[i];
                    float a = 1f - Mathf.Max(cb.r - cp.r, Mathf.Max(cb.g - cp.g, cb.b - cp.b));
                    a = Mathf.Clamp01(a);
                    px[i] = a > 0.004f ? new Color(Mathf.Clamp01(cp.r / a), Mathf.Clamp01(cp.g / a), Mathf.Clamp01(cp.b / a), a) : new Color(0, 0, 0, 0);
                    if (a > 0.02f)
                    {
                        int x = i % Tam, y = i / Tam;
                        if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
                    }
                }
                if (x1 < 0) return false;
                int m = 16;
                x0 = Mathf.Max(0, x0 - m); y0 = Mathf.Max(0, y0 - m); x1 = Mathf.Min(Tam - 1, x1 + m); y1 = Mathf.Min(Tam - 1, y1 + m);
                int w = x1 - x0 + 1, h = y1 - y0 + 1;
                var corte = new Color[w * h];
                for (int y = 0; y < h; y++) System.Array.Copy(px, (y + y0) * Tam + x0, corte, y * w, w);
                var tex = new Texture2D(w, h, TextureFormat.RGBA32, false);
                tex.SetPixels(corte); tex.Apply();
                File.WriteAllBytes(Path.Combine(Pasta, nome + ".png"), tex.EncodeToPNG());
                Destroy(tex);
                return true;
            }
            catch (System.Exception e) { Debug.LogWarning("ITM capa: " + nome + ": " + e.Message); return false; }
            finally
            {
                RenderTexture.active = antes;
                cam.targetTexture = null;
                rt.Release(); Destroy(rt);
            }
        }

        static Color[] Render(Camera cam, RenderTexture rt, Color fundo)
        {
            cam.backgroundColor = new Color(fundo.r, fundo.g, fundo.b, 0f);
            cam.Render();
            RenderTexture.active = rt;
            var t = new Texture2D(Tam, Tam, TextureFormat.RGBA32, false);
            t.ReadPixels(new Rect(0, 0, Tam, Tam), 0, 0);
            t.Apply();
            var c = t.GetPixels();
            Destroy(t);
            return c;
        }
    }
}
