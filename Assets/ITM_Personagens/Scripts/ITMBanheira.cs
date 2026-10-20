using UnityEngine;

namespace ITMPersonagens
{
    // Easter egg do carro Chuveiro (banheira):
    //  - toda a gente vai a esfregar as costas com uma escova de cabo comprido, com a outra mão na borda;
    //  - o João o Sujo não quer água: fica em cima, com as mãos e os pés nas bordas, a tremer como um gato.
    // Só mexe quando a personagem está sentada (os emotes continuam a funcionar).
    public class ITMBanheira : MonoBehaviour
    {
        public const int JoaoSujo = 17;
        public bool gato;

        ITMRig rig;
        Transform escova;
        Vector3 pos0, bE, bD, pE, pD;
        float altura, fase;

        void Start()
        {
            rig = GetComponent<ITMRig>();
            pos0 = transform.localPosition;
            fase = Random.value * 10f;
            // altura da personagem no espaço do pai (para subir e para o tamanho da escova)
            var b = new Bounds(); bool tem = false;
            foreach (var r in GetComponentsInChildren<Renderer>())
            {
                if (!tem) { b = r.bounds; tem = true; } else b.Encapsulate(r.bounds);
            }
            float esc = transform.parent != null ? Mathf.Max(0.0001f, transform.parent.lossyScale.y) : 1f;
            altura = tem ? b.size.y / esc : 1f;
            if (rig == null) return;
            if (rig.bracoE) bE = rig.bracoE.localEulerAngles;
            if (rig.bracoD) bD = rig.bracoD.localEulerAngles;
            if (rig.pernaE) pE = rig.pernaE.localEulerAngles;
            if (rig.pernaD) pD = rig.pernaD.localEulerAngles;
            if (!gato && !rig.plano) CriarEscova();
        }

        void CriarEscova()
        {
            var braco = rig.antebracoD != null ? rig.antebracoD : rig.bracoD;
            if (braco == null) return;
            // ponta da mão: o braço começa no pivô, por isso a ponta fica a ~2x o centro da malha
            var b = new Bounds(); bool tem = false;
            foreach (var r in braco.GetComponentsInChildren<Renderer>())
            {
                Vector3 mn = r.bounds.min, mx = r.bounds.max;
                for (int i = 0; i < 8; i++)
                {
                    var c = braco.InverseTransformPoint(new Vector3((i & 1) == 0 ? mn.x : mx.x, (i & 2) == 0 ? mn.y : mx.y, (i & 4) == 0 ? mn.z : mx.z));
                    if (!tem) { b = new Bounds(c, Vector3.zero); tem = true; } else b.Encapsulate(c);
                }
            }
            Vector3 ponta = tem && b.center.sqrMagnitude > 1e-6f ? b.center * 2f : Vector3.down * 0.3f;
            Vector3 dir = ponta.normalized;
            float L = ponta.magnitude * 1.3f;
            escova = new GameObject("Escova").transform;
            escova.SetParent(braco, false);
            escova.gameObject.layer = gameObject.layer;
            var rot = Quaternion.FromToRotation(Vector3.up, dir);
            Peca(PrimitiveType.Cylinder, ponta + dir * L * 0.5f, rot, new Vector3(0.1f * L, L * 0.5f, 0.1f * L), new Color(0.72f, 0.5f, 0.28f));
            Peca(PrimitiveType.Sphere, ponta + dir * L, rot, new Vector3(0.42f * L, 0.22f * L, 0.42f * L), new Color(0.98f, 0.86f, 0.45f));
            Peca(PrimitiveType.Sphere, ponta + dir * (L * 1.06f), rot, new Vector3(0.36f * L, 0.16f * L, 0.36f * L), new Color(1f, 1f, 1f));
        }

        void Peca(PrimitiveType tipo, Vector3 pos, Quaternion rot, Vector3 tam, Color cor)
        {
            var g = GameObject.CreatePrimitive(tipo);
            var col = g.GetComponent<Collider>();
            if (col != null) Destroy(col);
            g.layer = gameObject.layer;
            g.transform.SetParent(escova, false);
            g.transform.localPosition = pos;
            g.transform.localRotation = rot;
            g.transform.localScale = tam;
            var sh = Shader.Find("Universal Render Pipeline/Lit");
            if (sh == null) sh = Shader.Find("Standard");
            var m = new Material(sh) { color = cor };
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", cor);
            g.GetComponent<Renderer>().sharedMaterial = m;
        }

        void LateUpdate()
        {
            if (rig == null || rig.plano) return;
            bool sent = rig.sentado;
            if (escova != null && escova.gameObject.activeSelf != sent) escova.gameObject.SetActive(sent);
            if (!sent) return;
            float t = Time.time + fase;

            if (gato)
            {
                // em cima, agarrado às bordas, a tremer
                Vector3 tremer = new Vector3(Mathf.Sin(t * 47f), Mathf.Sin(t * 53f + 1f), Mathf.Sin(t * 41f + 2f)) * altura * 0.006f;
                transform.localPosition = pos0 + Vector3.up * altura * 0.24f + tremer;
                Rodar(rig.bracoE, bE, -25f, -78f);
                Rodar(rig.bracoD, bD, -25f, 78f);
                Rodar(rig.pernaE, pE, -62f, -42f);
                Rodar(rig.pernaD, pD, -62f, 42f);
                if (rig.cauda) rig.cauda.localRotation = Quaternion.Euler(-60f + Mathf.Sin(t * 30f) * 6f, 0f, 0f);
            }
            else
            {
                // a esfregar as costas: braço direito por cima do ombro, para cima e para baixo
                float vai = Mathf.Sin(t * 9f);
                Rodar(rig.bracoD, bD, -160f + vai * 24f, 12f + Mathf.Sin(t * 4.5f) * 8f);
                Rodar(rig.bracoE, bE, -35f, -55f);
                transform.localPosition = pos0 + Vector3.up * altura * 0.01f * vai;
            }
        }

        static void Rodar(Transform t, Vector3 base_, float x, float dz)
        {
            if (t == null) return;
            t.localRotation = Quaternion.Euler(x, base_.y, base_.z + dz);
        }
    }
}
