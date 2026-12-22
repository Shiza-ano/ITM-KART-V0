using ITMPersonagens;
using UnityEngine;

namespace ITMJogo
{
    // 22/12: PERSONAGEM GIGANTE no cenário (no mapa: tipo "gigante:<id>", s.x = altura em metros). É o modelo verdadeiro do elenco,
    // parado no sítio: respira, balança os braços e segue a câmara com a cabeça. Sem colisores.
    public class ITMGigante : MonoBehaviour
    {
        public int id;
        public float altura = 40f;
        Transform cabeca, corpo, bracoE, bracoD;
        Quaternion cab0, be0, bd0;
        float fase;

        void Start() { Montar(); }

        public void Montar()
        {
            if (corpo != null || transform.childCount > 0) return;
            GameObject m = null;
            try { m = ITMElenco.Criar(id); } catch { m = null; }
            if (m == null) return;
            foreach (var c in m.GetComponentsInChildren<Collider>()) { if (Application.isPlaying) Destroy(c); else DestroyImmediate(c); }
            var b = new Bounds(m.transform.position, Vector3.zero); bool tem = false;
            foreach (var r in m.GetComponentsInChildren<Renderer>()) { if (!tem) { b = r.bounds; tem = true; } else b.Encapsulate(r.bounds); }
            float e = altura / Mathf.Max(0.3f, b.size.y);
            corpo = new GameObject("Corpo").transform; corpo.SetParent(transform, false);
            Vector3 pe = m.transform.position; m.transform.SetParent(corpo, false);
            m.transform.localPosition = new Vector3(0f, pe.y - b.min.y, 0f); corpo.localScale = Vector3.one * e;
            var rig = m.GetComponent<ITMRig>();
            if (rig != null)
            {
                rig.enabled = false; cabeca = rig.cabeca; bracoE = rig.bracoE; bracoD = rig.bracoD;
                if (cabeca != null) cab0 = cabeca.localRotation;
                if (bracoE != null) be0 = bracoE.localRotation;
                if (bracoD != null) bd0 = bracoD.localRotation;
            }
            fase = id * 1.3f;
        }

        void Update()
        {
            if (corpo == null) return;
            float t = Time.time * 0.7f + fase, s = Mathf.Sin(t);
            if (bracoE != null) bracoE.localRotation = be0 * Quaternion.Euler(s * 9f, 0f, -4f);
            if (bracoD != null) bracoD.localRotation = bd0 * Quaternion.Euler(-s * 9f, 0f, 4f);
            var cam = Camera.main; if (cam == null || cabeca == null) return;
            Vector3 d = corpo.InverseTransformPoint(cam.transform.position) - corpo.InverseTransformPoint(cabeca.position);
            float yaw = Mathf.Clamp(Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg, -65f, 65f), pit = Mathf.Clamp(-Mathf.Atan2(d.y, new Vector2(d.x, d.z).magnitude) * Mathf.Rad2Deg, -20f, 35f);
            cabeca.localRotation = Quaternion.Slerp(cabeca.localRotation, Quaternion.Euler(pit, yaw, 0f) * cab0, Time.deltaTime * 1.5f);
        }
    }
}
