using System.Collections;
using UnityEngine;
using ITMPersonagens;

namespace ITMJogo
{
    // 22/12: o fundo do menu é uma cena 3D a sério: o elenco em pose num promontório de rocha, dois karts LENDA à frente e o
    // céu do reino do Espectro. No meio o Dino luta com o Magma (ITMMenuLuta), o Paulo torce pelo Dino e o Espectro, gigante, observa
    // tudo lá de trás (ITMMenuGigante). As personagens entram uma por fotograma (o menu não fica parado) e ficam a respirar.
    public class ITMMenuCena : MonoBehaviour
    {
        // id, x, z, rumo, altura, pose (0 mãos na cinta, 1 punho no ar, 2 braços cruzados, 3 aponta, 4 dois braços no ar, 5 descontraído, 6 aceno)
        static readonly float[][] Elenco =
        {
            F(12, 0f, -3.3f, 180, 1.95f, 2), F(0, 2.75f, 1.35f, 105, 1.75f, 7), F(11, 1.9f, -2.3f, 192, 1.85f, 0), F(10, -1.9f, -2.3f, 168, 1.85f, 2),
            F(1, -3.4f, -2.8f, 168, 2.1f, 0), F(16, 3.5f, -2.9f, 194, 1.8f, 6), F(17, 3.75f, 0.1f, 170, 1.7f, 5), F(28, 4.6f, -1.1f, 196, 1.65f, 6),
            F(22, -4.6f, -1.1f, 164, 1.75f, 3), F(18, -3.75f, 0.2f, 190, 1.7f, 5), F(38, -2.75f, 1.5f, 230, 1.65f, 8), F(2, -5.8f, -2.8f, 160, 2.2f, 1),
            F(26, 5.9f, -3.0f, 200, 2.1f, 1), F(27, -7.4f, -1.4f, 155, 1.9f, 0), F(29, 7.4f, -1.5f, 205, 1.75f, 2), F(20, -9.0f, -2.6f, 150, 1.8f, 1), F(25, 9.0f, -2.7f, 210, 1.85f, 0),
        };
        static float[] F(float id, float x, float z, float rumo, float alt, float pose) { return new[] { id, x, z, rumo, alt, pose }; }

        Transform rocha; Collider chao;

        public static ITMMenuCena Criar()
        {
            var g = new GameObject("MenuCena"); return g.AddComponent<ITMMenuCena>();
        }

        void Awake()
        {
            var cam = Camera.main; if (cam == null) { cam = new GameObject("Main Camera").AddComponent<Camera>(); cam.tag = "MainCamera"; }
            cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = ITMUI.Hex("12062c"); cam.cullingMask = ~0; cam.orthographic = false;
            cam.fieldOfView = 27f; cam.nearClipPlane = 0.3f; cam.farClipPlane = 200f;
            cam.transform.position = new Vector3(0f, 2.9f, 17.5f); cam.transform.rotation = Quaternion.LookRotation(new Vector3(0f, -0.125f, -1f));
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat; RenderSettings.ambientLight = new Color(0.50f, 0.42f, 0.70f); RenderSettings.fog = false;
            foreach (var l in FindObjectsByType<Light>(FindObjectsSortMode.InstanceID)) l.enabled = false;
            Sol(new Vector3(24f, 205f, 0f), new Color(1f, 0.93f, 0.82f), 1.5f, true);
            Sol(new Vector3(18f, 20f, 0f), new Color(0.85f, 0.35f, 1f), 1.1f, false);
            var ceu = Resources.Load<Texture2D>("ITM_UI/Fundos/menu_ceu");
            if (ceu != null) ITMGalpaoMoveis.Imagem(transform, ceu, new Vector3(0f, 1.5f, -40f), 66f, 37f, 180f);
            rocha = ITMKitModelo.Criar("gal_rocha_menu", transform);
            if (rocha != null) { rocha.localPosition = new Vector3(0f, -0.4f, 0f); var mc = rocha.gameObject.AddComponent<MeshCollider>(); mc.sharedMesh = rocha.GetComponent<MeshFilter>().sharedMesh; chao = mc; Physics.SyncTransforms(); }
            StartCoroutine(Montar());
        }

        void Sol(Vector3 rumo, Color cor, float forca, bool sombra)
        {
            var l = new GameObject("Luz").AddComponent<Light>(); l.transform.SetParent(transform, false); l.type = LightType.Directional; l.color = cor; l.intensity = forca;
            l.transform.rotation = Quaternion.Euler(rumo); l.shadows = sombra ? LightShadows.Soft : LightShadows.None;
        }

        float Chao(float x, float z)
        {
            RaycastHit h; if (chao != null && chao.Raycast(new Ray(new Vector3(x, 20f, z), Vector3.down), out h, 40f)) return h.point.y;
            return -1.6f;
        }

        IEnumerator Montar()
        {
            Kart("pesadelo", -5.9f, 1.5f, 38f); yield return null; Kart("jdm", 5.9f, 1.5f, -38f); yield return null;
            var dino = Por(5, -0.95f, 0.75f, 90f, 2.05f, out var rd); yield return null; var magma = Por(13, 0.95f, 0.75f, -90f, 2.05f, out var rm);
            if (dino != null && magma != null) { var lu = gameObject.AddComponent<ITMMenuLuta>(); lu.dino = dino; lu.magma = magma; lu.rd = rd; lu.rm = rm; }
            yield return null;
            // o Espectro gigante por trás da rocha (à direita do logótipo), a olhar para todos
            var gig = Por(21, -9.6f, -24f, 22f, 17f, out var rg); if (gig != null) { gig.localPosition = new Vector3(-9.6f, -11.2f, -24f); var v = gig.gameObject.AddComponent<ITMMenuGigante>(); v.rig = rg; }
            yield return null;
            foreach (var e in Elenco)
            {
                GameObject p = null;
                try { p = ITMElenco.Criar((int)e[0]); } catch (System.Exception x) { Debug.LogWarning("ITM menu: " + x.Message); }
                if (p == null) continue;
                foreach (var c in p.GetComponentsInChildren<Collider>()) Destroy(c);
                var pe = new GameObject("Pose_" + e[0]).transform; pe.SetParent(transform, false); pe.localPosition = new Vector3(e[1], Chao(e[1], e[2]) - 0.03f, e[2]);
                p.transform.SetParent(pe, false); ITMGalpaoJogo.Ajustar(p.transform, e[4]);
                pe.localRotation = Quaternion.Euler(0f, e[3] - 180f, 0f);   // as personagens olham para +z, que é onde está a câmara
                var v = pe.gameObject.AddComponent<ITMMenuPose>(); v.rig = p.GetComponent<ITMRig>(); v.pose = (int)e[5]; v.corpo = p.transform;
                yield return null;
            }
        }

        Transform Por(int id, float x, float z, float yaw, float alt, out ITMRig rig)
        {
            rig = null; GameObject p = null; try { p = ITMElenco.Criar(id); } catch (System.Exception e) { Debug.LogWarning("ITM menu: " + e.Message); }
            if (p == null) return null;
            foreach (var c in p.GetComponentsInChildren<Collider>()) Destroy(c);
            var pe = new GameObject("Menu_" + id).transform; pe.SetParent(transform, false); pe.localPosition = new Vector3(x, Chao(x, z) - 0.03f, z);
            p.transform.SetParent(pe, false); ITMGalpaoJogo.Ajustar(p.transform, alt); pe.localRotation = Quaternion.Euler(0f, yaw, 0f); rig = p.GetComponent<ITMRig>(); return pe;
        }

        void Kart(string id, float x, float z, float rumo)
        {
            int k = ITMGaragemTeste.IndiceKart(id); if (k < 0) return;
            var g = new GameObject("Kart_" + id).transform; g.SetParent(transform, false);
            g.localPosition = new Vector3(x, Chao(x, z) + 0.02f, z); g.localRotation = Quaternion.Euler(0f, rumo, 0f); g.localScale = Vector3.one * 0.01f * ITMGaragemTeste.EscalaKart * 1.25f;
            ITMGaragemTeste.Vitrine(g, k, 5);
        }
    }

    // pose parada com respiração (menu)
    public class ITMMenuPose : MonoBehaviour
    {
        public ITMRig rig; public int pose; public Transform corpo; float fase, y0; bool temY; Vector3 escala;
        void Start() { fase = transform.position.x * 1.7f + transform.position.z; if (corpo != null) escala = corpo.localScale; }
        static void R(Transform t, float x, float y, float z) { if (t != null) t.localRotation = Quaternion.Euler(x, y, z); }
        void LateUpdate()
        {
            if (rig == null) return;
            float s = Mathf.Sin(Time.time * 1.9f + fase), q = Mathf.Sin(Time.time * 0.6f + fase);
            if (corpo != null && escala.y > 0f) corpo.localScale = new Vector3(escala.x, escala.y * (1f + 0.008f * s), escala.z);
            R(rig.cabeca, s * 1.5f, q * 14f, 0f); R(rig.pernaE, 0f, 0f, -5f); R(rig.pernaD, 0f, 0f, 5f);
            switch (pose)
            {
                case 1: R(rig.bracoE, 8f, 0f, -14f + s); R(rig.bracoD, -165f + s * 3f, 0f, 14f); break;
                case 2: R(rig.bracoE, -48f, 28f, -6f + s); R(rig.bracoD, -56f, -28f, 6f - s); R(rig.antebracoE, -62f, 30f, 0f); R(rig.antebracoD, -62f, -30f, 0f); break;
                case 3: R(rig.bracoE, 6f, 0f, -14f + s); R(rig.bracoD, -88f + s * 2f, 0f, 8f); break;
                case 4: R(rig.bracoE, -145f + s * 4f, 0f, -26f); R(rig.bracoD, -145f - s * 4f, 0f, 26f); break;
                case 5: R(rig.bracoE, 4f + s, 0f, -10f); R(rig.bracoD, -4f - s, 0f, 10f); break;
                case 6: R(rig.bracoE, 6f, 0f, -12f + s); R(rig.bracoD, -160f, 0f, 24f + Mathf.Sin(Time.time * 5f + fase) * 16f); break;
                case 7:   // o Paulo aos saltos com os dois punhos no ar, a torcer pelo Dino
                {
                    float k = Time.time * 7f, salto = Mathf.Abs(Mathf.Sin(k * 0.5f)); if (corpo != null) { if (!temY) { y0 = corpo.localPosition.y; temY = true; } var lp = corpo.localPosition; lp.y = y0 + salto * 0.22f; corpo.localPosition = lp; }
                    R(rig.bracoE, -150f + Mathf.Sin(k) * 26f, 0f, -18f); R(rig.bracoD, -150f - Mathf.Sin(k) * 26f, 0f, 18f); R(rig.cabeca, -6f + s * 4f, q * 8f, 0f); break;
                }
                case 8:   // bate palmas
                {
                    float k = Mathf.Abs(Mathf.Sin(Time.time * 5f)); R(rig.bracoE, -62f, 8f + 16f * k, 0f); R(rig.bracoD, -62f, -8f - 16f * k, 0f); break;
                }
                default: R(rig.bracoE, 18f, 0f, -34f + s); R(rig.bracoD, 18f, 0f, 34f - s); R(rig.antebracoE, -30f, 0f, 48f); R(rig.antebracoD, -30f, 0f, -48f); break;
            }
        }
    }

    // o Espectro gigante: respira devagar, flutua e vai olhando para a esquerda e para a direita
    public class ITMMenuGigante : MonoBehaviour
    {
        public ITMRig rig; Vector3 p0; Quaternion r0; Light luz;
        void Start() { p0 = transform.localPosition; r0 = transform.localRotation; luz = new GameObject("LuzGigante").AddComponent<Light>(); luz.transform.SetParent(transform, false); luz.transform.localPosition = new Vector3(0f, 11f, 11f); luz.type = LightType.Point; luz.range = 24f; luz.color = new Color(0.85f, 0.45f, 1f); }
        void LateUpdate()
        {
            float t = Time.time; transform.localPosition = p0 + Vector3.up * (Mathf.Sin(t * 0.7f) * 0.35f); transform.localRotation = r0 * Quaternion.Euler(4f, Mathf.Sin(t * 0.25f) * 5f, 0f);
            luz.intensity = 26f + 8f * Mathf.Sin(t * 1.7f) + (Mathf.PerlinNoise(t * 3f, 0f) > 0.78f ? 22f : 0f);   // relâmpagos
            if (rig == null) return;
            if (rig.cabeca) rig.cabeca.localRotation = Quaternion.Euler(12f + Mathf.Sin(t * 0.4f) * 4f, Mathf.Sin(t * 0.33f) * 20f, Mathf.Sin(t * 0.21f) * 4f);
            float a = Mathf.Sin(t * 0.6f) * 5f; if (rig.bracoE) rig.bracoE.localRotation = Quaternion.Euler(-34f + a, 0f, -20f); if (rig.bracoD) rig.bracoD.localRotation = Quaternion.Euler(-34f - a, 0f, 20f);
            if (rig.antebracoE) rig.antebracoE.localRotation = Quaternion.Euler(-48f + a, 0f, 0f); if (rig.antebracoD) rig.antebracoD.localRotation = Quaternion.Euler(-48f - a, 0f, 0f);
        }
    }

    // luta do menu em ciclo de 9,2 s: guarda, soco do Dino, dois murros do Magma, rabanada, choque de forças e recuo
    public class ITMMenuLuta : MonoBehaviour
    {
        public Transform dino, magma; public ITMRig rd, rm; Vector3 d0, m0; const float C = 9.2f; float ant;
        struct F { public Transform t; public Vector3 v; public float vida; }
        readonly System.Collections.Generic.List<F> fs = new System.Collections.Generic.List<F>();
        static float Imp(float t, float a, float b, float c) { return t < a || t > c ? 0f : t < b ? Mathf.SmoothStep(0f, 1f, (t - a) / (b - a)) : Mathf.SmoothStep(1f, 0f, (t - b) / (c - b)); }
        void Start() { d0 = dino.localPosition; m0 = magma.localPosition; }
        static void R(Transform t, float x, float y = 0f, float z = 0f) { if (t != null) t.localRotation = Quaternion.Euler(x, y, z); }
        static void Corpo(ITMRig r, float bE, float bD, float aE, float aD, float cab, float pE, float pD)
        {
            if (r == null) return;
            R(r.bracoE, bE, 0f, -12f); R(r.bracoD, bD, 0f, 12f); R(r.antebracoE, aE); R(r.antebracoD, aD); R(r.cabeca, cab); R(r.pernaE, pE, 0f, -7f); R(r.pernaD, pD, 0f, 7f);
        }
        void LateUpdate()
        {
            float t = Time.time % C, g = Mathf.Sin(Time.time * 7f), h = Mathf.Abs(g) * 0.04f;
            float s1 = Imp(t, 1.1f, 1.45f, 1.95f), m1 = Imp(t, 2.3f, 2.6f, 2.95f), m2 = Imp(t, 2.9f, 3.2f, 3.6f), ro = Mathf.Clamp01((t - 4.0f) / 0.75f), sa = Imp(t, 4.0f, 4.45f, 4.9f);
            float ch = Imp(t, 5.1f, 5.5f, 7.0f), re = Imp(t, 6.7f, 7.0f, 8.6f), dor = Imp(t, 1.4f, 1.55f, 2.2f), dorD = Imp(t, 3.15f, 3.3f, 3.9f), tr = ch > 0.6f ? Mathf.Sin(Time.time * 46f) * 0.02f : 0f;
            // Dino (do lado -x, vira-se para +x)
            dino.localPosition = d0 + new Vector3(0.42f * s1 + 0.26f * ch - 0.5f * re - 0.3f * dorD + 0.3f * sa + tr, h + 0.16f * sa, 0f);
            dino.localRotation = Quaternion.Euler(12f * s1 + 16f * ch - 14f * dorD - 10f * re, 90f + (ro > 0f && ro < 1f ? 360f * Mathf.SmoothStep(0f, 1f, ro) : 0f), 0f); dino.localScale = new Vector3(1f, 1f - 0.2f * m1, 1f);
            Corpo(rd, -62f - 10f * g - 40f * ch - 80f * re * (t > 7.4f ? 1f : 0f), -62f + 10f * g - 34f * s1 - 40f * ch, -70f + 60f * ch, -70f + 66f * s1 + 60f * ch, 6f - 26f * re, -16f - 14f * s1, 14f + 10f * s1);
            // Magma (do lado +x)
            magma.localPosition = m0 + new Vector3(0.38f * dor - 0.34f * m1 - 0.40f * m2 - 0.26f * ch + 0.5f * re + tr, h + 0.62f * sa, 0f);
            magma.localRotation = Quaternion.Euler(-18f * dor + 12f * (m1 + m2) + 16f * ch - 10f * re, -90f, 0f); magma.localScale = Vector3.one;
            Corpo(rm, -58f + 10f * g - 40f * m1 - 44f * ch - 85f * re, -58f - 10f * g - 40f * m2 - 44f * ch - 85f * re, -66f + 62f * m1 + 60f * ch + 40f * re, -66f + 62f * m2 + 60f * ch + 40f * re, 4f - 20f * dor, 14f - 24f * sa, -14f - 24f * sa);
            if (Passou(t, 1.45f)) Faiscas(new Vector3(0.75f, 1.35f, 0f), "ffd84a", 12); if (Passou(t, 3.2f)) Faiscas(new Vector3(-0.7f, 1.35f, 0f), "ff6a2a", 12);
            if (Passou(t, 5.5f)) Faiscas(new Vector3(0f, 1.3f, 0f), "ffffff", 18); if (ch > 0.7f && Time.frameCount % 7 == 0) Faiscas(new Vector3(0f, 1.25f, 0f), g > 0f ? "6ab8ff" : "ff8a3a", 2);
            ant = t;
            for (int i = fs.Count - 1; i >= 0; i--)
            {
                var f = fs[i]; f.vida -= Time.deltaTime * 1.9f; if (f.vida <= 0f || f.t == null) { if (f.t != null) Destroy(f.t.gameObject); fs.RemoveAt(i); continue; }
                f.v += Vector3.down * 6f * Time.deltaTime; f.t.localPosition += f.v * Time.deltaTime; f.t.localScale = Vector3.one * 0.11f * f.vida; f.t.Rotate(420f * Time.deltaTime, 300f * Time.deltaTime, 0f); fs[i] = f;
            }
        }
        bool Passou(float t, float q) { return ant < q && t >= q && t - ant < 1f; }
        void Faiscas(Vector3 p, string cor, int n)
        {
            var c = (d0 + m0) * 0.5f;
            for (int i = 0; i < n; i++)
            {
                var q = GameObject.CreatePrimitive(PrimitiveType.Cube); Destroy(q.GetComponent<Collider>()); q.transform.SetParent(transform, false); q.transform.localPosition = c + p; q.transform.localScale = Vector3.one * 0.1f;
                var r = q.GetComponent<Renderer>(); r.sharedMaterial = ITMKitModelo.Mat("e_" + cor); r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                fs.Add(new F { t = q.transform, vida = Random.Range(0.6f, 1.1f), v = new Vector3(Random.Range(-2.4f, 2.4f), Random.Range(0.6f, 3.4f), Random.Range(-1f, 2.4f)) });
            }
        }
    }
}
