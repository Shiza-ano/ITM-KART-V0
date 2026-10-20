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
        Transform escova, kit;
        Vector3 pos0, posOrig, bE, bD, pE, pD;
        Quaternion rot0, rotS;
        float altura, fase;
        bool estava = true;

        // onde fica, em cm na banheira (água a 60, borda a 75, frente da banheira em z +62)
        const float FundoDeitado = 33f, CentroDeitado = -24f;   // deitado, encostado atrás, só a cabeça e os pés de fora
        const float FundoGato = 63f, CentroGato = 30f;          // por cima da água, agarrado à borda da frente

        void Start()
        {
            rig = GetComponent<ITMRig>();
            fase = Random.value * 10f;
            rot0 = transform.localRotation;
            posOrig = transform.localPosition;
            var inc = GetComponent<ITMInclinar>();
            if (inc != null) inc.enabled = false;   // na banheira não se inclina (mexemos nós na rotação)
            kit = ProcurarKit();
            if (rig != null)
            {
                if (rig.bracoE) bE = rig.bracoE.localEulerAngles;
                if (rig.bracoD) bD = rig.bracoD.localEulerAngles;
                if (rig.pernaE) pE = rig.pernaE.localEulerAngles;
                if (rig.pernaD) pD = rig.pernaD.localEulerAngles;
                if (!rig.plano) Pose(0f);
            }
            rotS = gato ? rot0 : rot0 * Quaternion.Euler(-28f, 0f, 0f);   // deitado para trás, como num banho a sério
            transform.localRotation = rotS;
            if (kit != null) Encaixar(gato ? FundoGato : FundoDeitado, gato ? CentroGato : CentroDeitado);
            pos0 = transform.localPosition;
            var b = Limites(null);
            float esc = transform.parent != null ? Mathf.Max(0.0001f, transform.parent.lossyScale.y) : 1f;
            altura = b.size.y > 0f ? b.size.y / esc : 1f;
            if (!gato && rig != null && !rig.plano) CriarEscova();
        }

        // a carroçaria do Chuveiro (pai do marcador ITM_LugarA_banheira): o espaço em cm do modelo
        Transform ProcurarKit()
        {
            for (var t = transform.parent; t != null; t = t.parent)
                foreach (var c in t.GetComponentsInChildren<Transform>(true))
                    if (c.name.StartsWith("ITM_Lugar") && c.name.EndsWith("banheira")) return c.parent;
            return null;
        }

        Bounds Limites(Transform espaco)
        {
            var b = new Bounds(); bool tem = false;
            foreach (var r in GetComponentsInChildren<Renderer>())
            {
                if (escova != null && r.transform.IsChildOf(escova)) continue;
                Vector3 mn = r.bounds.min, mx = r.bounds.max;
                for (int i = 0; i < 8; i++)
                {
                    var c = new Vector3((i & 1) == 0 ? mn.x : mx.x, (i & 2) == 0 ? mn.y : mx.y, (i & 4) == 0 ? mn.z : mx.z);
                    if (espaco != null) c = espaco.InverseTransformPoint(c);
                    if (!tem) { b = new Bounds(c, Vector3.zero); tem = true; } else b.Encapsulate(c);
                }
            }
            return b;
        }

        // põe o fundo da personagem à altura "fundo" e o centro em z = "centro" (cm da banheira), ao meio
        void Encaixar(float fundo, float centro)
        {
            var b = Limites(kit);
            var d = new Vector3(-b.center.x, fundo - b.min.y, centro - b.center.z);
            transform.position += kit.TransformVector(d);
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
            if (!sent)
            {
                // emote: volta ao normal enquanto dura
                if (estava) { transform.localRotation = rot0; transform.localPosition = posOrig; estava = false; }
                return;
            }
            estava = true;
            float t = Time.time + fase;
            Pose(t);
            if (gato)
            {
                // a tremer por cima da água, sem lhe tocar
                Vector3 tremer = new Vector3(Mathf.Sin(t * 47f), Mathf.Sin(t * 53f + 1f), Mathf.Sin(t * 41f + 2f)) * altura * 0.008f;
                transform.localPosition = pos0 + tremer;
                transform.localRotation = rotS * Quaternion.Euler(Mathf.Sin(t * 37f) * 1.5f, 0f, Mathf.Sin(t * 43f) * 2f);
            }
            else
            {
                float vai = Mathf.Sin(t * 9f);
                transform.localPosition = pos0 + Vector3.up * altura * 0.008f * vai;
                transform.localRotation = rotS * Quaternion.Euler(vai * 1.5f, 0f, 0f);
            }
        }

        void Pose(float t)
        {
            if (gato)
            {
                // mãos para a frente, agarradas à borda; pernas abertas para os lados, pés nas bordas
                float tr = Mathf.Sin(t * 50f) * 2f;
                Rodar(rig.bracoE, bE, -72f + tr, -18f);
                Rodar(rig.bracoD, bD, -72f - tr, 18f);
                Rodar(rig.pernaE, pE, -25f, -62f + tr);
                Rodar(rig.pernaD, pD, -25f, 62f - tr);
                if (rig.cauda) rig.cauda.localRotation = Quaternion.Euler(-70f + Mathf.Sin(t * 30f) * 6f, 0f, 0f);
            }
            else
            {
                // deitado: braço direito por cima do ombro a esfregar as costas, o esquerdo na borda, pés fora de água
                float vai = Mathf.Sin(t * 9f);
                Rodar(rig.bracoD, bD, -160f + vai * 24f, 12f + Mathf.Sin(t * 4.5f) * 8f);
                Rodar(rig.bracoE, bE, -30f, -70f);
                Rodar(rig.pernaE, pE, -95f, -6f);
                Rodar(rig.pernaD, pD, -95f, 6f);
            }
        }

        static void Rodar(Transform t, Vector3 base_, float x, float dz)
        {
            if (t == null) return;
            t.localRotation = Quaternion.Euler(x, base_.y, base_.z + dz);
        }
    }
}
