using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // Mancha de óleo largada atrás do kart.
    public class ITMOleo : MonoBehaviour
    {
        public ArcadeKart dono;
        float vida = 30f, criado;
        Renderer borda;
        Transform aviso;   // losango amarelo a flutuar por cima (vê-se bem nos mapas escuros, ex.: pizzaria)
        readonly Renderer[] reflexos = new Renderer[3];
        static Material matBrilho;
        MaterialPropertyBlock mpb;

        static Material MatBrilho()
        {
            if (matBrilho != null) return matBrilho;
            var sh = Shader.Find("Sprites/Default");
            if (sh == null) sh = Shader.Find("Universal Render Pipeline/Unlit");
            matBrilho = new Material(sh) { name = "ITM_OleoBrilho" };
            return matBrilho;
        }

        public static void Largar(ArcadeKart k)
        {
            Vector3 p = k.transform.position - k.transform.forward * 2.6f + Vector3.up * 2f;
            RaycastHit hit;
            if (Physics.Raycast(p, Vector3.down, out hit, 6f, ~0, QueryTriggerInteraction.Ignore)) p = hit.point + hit.normal * 0.03f;
            else p.y -= 1.9f;
            var go = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            go.name = "Oleo";
            go.layer = 2;
            Destroy(go.GetComponent<Collider>());
            go.transform.position = p;
            go.transform.localScale = new Vector3(2.6f, 0.02f, 2.6f);
            go.GetComponent<Renderer>().sharedMaterial = ITMKarts.Mat(new Color(0.05f, 0.05f, 0.07f), 0.95f);
            var sc = go.AddComponent<SphereCollider>();
            sc.isTrigger = true;
            sc.radius = 0.5f;
            sc.center = Vector3.zero;
            // borda e reflexos coloridos sem sombra (unlit), para se ver bem mesmo em mapas escuros
            var mat = MatBrilho();
            var borda = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            borda.name = "BordaOleo";
            Destroy(borda.GetComponent<Collider>());
            borda.transform.SetParent(go.transform, false);
            borda.transform.localPosition = new Vector3(0f, -0.4f, 0f);
            borda.transform.localScale = new Vector3(1.14f, 1f, 1.14f);
            borda.GetComponent<Renderer>().sharedMaterial = mat;
            var o = go.AddComponent<ITMOleo>();
            o.borda = borda.GetComponent<Renderer>();
            for (int i = 0; i < 3; i++)
            {
                var b = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
                b.name = "Reflexo";
                Destroy(b.GetComponent<Collider>());
                b.transform.SetParent(go.transform, false);
                float a = i * 2.1f;
                b.transform.localPosition = new Vector3(Mathf.Cos(a) * 0.2f, 0.6f, Mathf.Sin(a) * 0.2f);
                b.transform.localScale = new Vector3(0.22f - i * 0.04f, 0.5f, 0.12f);
                b.transform.localRotation = Quaternion.Euler(0f, a * 57f, 0f);
                b.GetComponent<Renderer>().sharedMaterial = mat;
                o.reflexos[i] = b.GetComponent<Renderer>();
            }
            o.dono = k;
            o.criado = Time.time;
            var av = GameObject.CreatePrimitive(PrimitiveType.Cube);
            av.name = "AvisoOleo";
            av.layer = 2;
            Destroy(av.GetComponent<Collider>());
            av.transform.position = p + Vector3.up * 1.4f;
            av.transform.localScale = Vector3.one * 0.55f;
            av.GetComponent<Renderer>().sharedMaterial = mat;
            av.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            o.aviso = av.transform;
        }

        void Update()
        {
            vida -= Time.deltaTime;
            if (vida <= 0f) { Destroy(gameObject); return; }
            if (mpb == null) mpb = new MaterialPropertyBlock();
            float t = Time.time;
            if (aviso != null)
            {
                aviso.position = transform.position + Vector3.up * (1.4f + 0.2f * Mathf.Sin(t * 3f));
                aviso.rotation = Quaternion.Euler(45f, t * 120f, 45f);
                var ca = Color.Lerp(new Color(1f, 0.85f, 0.1f, 0.95f), new Color(1f, 0.35f, 0.1f, 0.95f), 0.5f + 0.5f * Mathf.Sin(t * 6f));
                mpb.SetColor("_Color", ca); mpb.SetColor("_BaseColor", ca);
                aviso.GetComponent<Renderer>().SetPropertyBlock(mpb);
            }
            if (borda != null)
            {
                // borda a mudar de cor como o arco-íris do óleo, a pulsar
                var c = Color.HSVToRGB(Mathf.Repeat(t * 0.25f, 1f), 0.75f, 1f);
                c.a = 0.75f + 0.25f * Mathf.Sin(t * 6f);
                mpb.SetColor("_Color", c); mpb.SetColor("_BaseColor", c);
                borda.SetPropertyBlock(mpb);
            }
            for (int i = 0; i < reflexos.Length; i++)
            {
                if (reflexos[i] == null) continue;
                var c = Color.HSVToRGB(Mathf.Repeat(t * 0.25f + 0.3f + i * 0.2f, 1f), 0.5f, 1f);
                c.a = 0.55f;
                mpb.SetColor("_Color", c); mpb.SetColor("_BaseColor", c);
                reflexos[i].SetPropertyBlock(mpb);
            }
        }

        void OnTriggerEnter(Collider c)
        {
            var k = c.GetComponentInParent<ArcadeKart>();
            if (k == null || (k == dono && Time.time - criado < 1.5f)) return;
            var it = k.GetComponent<ITMItens>();
            if (it != null) it.Atingido(dono, "oleo");
            Destroy(gameObject);
        }

        void OnDestroy() { if (aviso != null) Destroy(aviso.gameObject); }
    }
}
