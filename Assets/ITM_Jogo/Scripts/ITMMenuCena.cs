using System.Collections;
using UnityEngine;
using ITMPersonagens;

namespace ITMJogo
{
    // 22/12: o fundo do menu é uma cena 3D a sério: o elenco em pose num promontório de rocha, dois karts LENDA à frente e o
    // céu estrelado. As personagens entram uma por fotograma (o menu não fica parado) e ficam a respirar.
    public class ITMMenuCena : MonoBehaviour
    {
        // id, x, z, rumo, altura, pose (0 mãos na cinta, 1 punho no ar, 2 braços cruzados, 3 aponta, 4 dois braços no ar, 5 descontraído, 6 aceno)
        static readonly float[][] Elenco =
        {
            F(12, 0f, -2.6f, 180, 1.95f, 1), F(0, -1.55f, -1.2f, 172, 1.8f, 0), F(13, 1.6f, -1.4f, 188, 1.95f, 2), F(21, 0.95f, -4.6f, 180, 2.3f, 4),
            F(1, -3.1f, -2.6f, 168, 2.1f, 4), F(5, 3.2f, -2.8f, 194, 2.0f, 1), F(16, -0.6f, 0.9f, 176, 1.7f, 6), F(17, 0.85f, 1.0f, 186, 1.7f, 5),
            F(10, -4.4f, -1.0f, 162, 1.8f, 2), F(11, 4.4f, -1.2f, 198, 1.8f, 0), F(2, -5.8f, -2.8f, 160, 2.2f, 1), F(26, 5.9f, -3.0f, 200, 2.1f, 1),
            F(22, -2.9f, 0.7f, 166, 1.7f, 3), F(28, 3.0f, 0.8f, 194, 1.6f, 6), F(27, -7.4f, -1.4f, 155, 1.9f, 0), F(29, 7.4f, -1.5f, 205, 1.75f, 2),
            F(18, -2.1f, 2.0f, 170, 1.7f, 5), F(38, 2.2f, 2.0f, 190, 1.65f, 6), F(20, -9.0f, -2.6f, 150, 1.8f, 1), F(25, 9.0f, -2.7f, 210, 1.85f, 0),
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
            cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = ITMUI.Hex("081034"); cam.cullingMask = ~0; cam.orthographic = false;
            cam.fieldOfView = 27f; cam.nearClipPlane = 0.3f; cam.farClipPlane = 200f;
            cam.transform.position = new Vector3(0f, 2.9f, 17.5f); cam.transform.rotation = Quaternion.LookRotation(new Vector3(0f, -0.125f, -1f));
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat; RenderSettings.ambientLight = new Color(0.40f, 0.45f, 0.66f); RenderSettings.fog = false;
            foreach (var l in FindObjectsByType<Light>(FindObjectsSortMode.InstanceID)) l.enabled = false;
            Sol(new Vector3(24f, 205f, 0f), new Color(1f, 0.93f, 0.82f), 1.5f, true);
            Sol(new Vector3(18f, 20f, 0f), new Color(0.35f, 0.6f, 1f), 0.9f, false);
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
        public ITMRig rig; public int pose; public Transform corpo; float fase; Vector3 escala;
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
                default: R(rig.bracoE, 18f, 0f, -34f + s); R(rig.bracoD, 18f, 0f, 34f - s); R(rig.antebracoE, -30f, 0f, 48f); R(rig.antebracoD, -30f, 0f, -48f); break;
            }
        }
    }
}
