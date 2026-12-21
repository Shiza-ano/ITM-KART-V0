using ITMPersonagens;
using UnityEngine;

namespace ITMJogo
{
    // 21/12/2026 (noite): o ESPECTRO GIGANTE dos mapas do Espectro passa a ser o MODELO VERDADEIRO do Espectro (o do elenco,
    // o mesmo que se escolhe para correr), com "altura" metros. Anda devagar num círculo atrás da pista (nunca entra nela:
    // o centro do círculo é o sítio que o mapa lhe deu, longe da estrada) e a cabeça segue sempre a câmara do jogador.
    // O construtor do mapa deixa a silhueta antiga como reserva: se o modelo não carregar, fica a silhueta.
    public class ITMEspectroGigante : MonoBehaviour
    {
        public const int IdEspectro = 21;
        public float altura = 200f;
        public float raio = 45f;            // raio do passeio (m)
        public float voltaSegundos = 150f;  // uma volta ao círculo em 2,5 min

        Transform corpo, cabeca;
        ITMRig rig;
        Vector3 centro;
        float fase, passo;

        void Start()
        {
            centro = transform.position;
            GameObject m = null;
            try { m = ITMElenco.Criar(IdEspectro); } catch { m = null; }
            if (m == null) return;
            foreach (var c in m.GetComponentsInChildren<Collider>()) Destroy(c);
            foreach (var r in m.GetComponentsInChildren<Renderer>()) { r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off; r.receiveShadows = false; }
            // medir a altura do modelo (de pé) e escalar
            var b = new Bounds(m.transform.position, Vector3.zero); bool tem = false;
            foreach (var r in m.GetComponentsInChildren<Renderer>()) { if (!tem) { b = r.bounds; tem = true; } else b.Encapsulate(r.bounds); }
            float h0 = Mathf.Max(0.3f, b.size.y);
            float e = altura / h0;
            corpo = new GameObject("EspectroVerdadeiro").transform;
            corpo.SetParent(transform, false);
            m.transform.SetParent(corpo, false);
            m.transform.localPosition = new Vector3(0f, -(b.min.y - m.transform.position.y), 0f);
            corpo.localScale = Vector3.one * e;
            rig = m.GetComponent<ITMRig>();
            cabeca = rig != null ? rig.cabeca : null;
            if (rig != null) rig.enabled = false;
            // a silhueta de reserva (feita no construtor) sai; fica só o modelo verdadeiro
            for (int i = transform.childCount - 1; i >= 0; i--)
            {
                var f = transform.GetChild(i);
                if (f != corpo) f.gameObject.SetActive(false);
            }
            // luz roxa nos olhos
            var luz = new GameObject("LuzEspectro").AddComponent<Light>();
            luz.transform.SetParent(cabeca != null ? cabeca : corpo, false);
            luz.transform.localPosition = new Vector3(0f, 0f, 0.3f);
            luz.type = LightType.Point; luz.color = new Color(1f, 0.3f, 1f); luz.range = altura * 0.7f; luz.intensity = 4f; luz.shadows = LightShadows.None;
            fase = Random.value * Mathf.PI * 2f;
        }

        void Update()
        {
            if (corpo == null) return;
            // passeio: círculo à volta do centro, sempre a olhar em frente
            float w = Mathf.PI * 2f / Mathf.Max(20f, voltaSegundos);
            fase += w * Time.deltaTime;
            var p = centro + new Vector3(Mathf.Cos(fase), 0f, Mathf.Sin(fase)) * raio;
            var dir = new Vector3(-Mathf.Sin(fase), 0f, Mathf.Cos(fase));
            transform.position = p;
            transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(dir), Time.deltaTime * 0.5f);
            // passos lentos e pesados (pernas e braços ao contrário) + o corpo a subir e descer um bocadinho
            passo += Time.deltaTime * 1.1f;
            float a = Mathf.Sin(passo) * 18f;
            if (rig != null)
            {
                if (rig.pernaE) rig.pernaE.localRotation = Quaternion.Euler(a, 0, 0);
                if (rig.pernaD) rig.pernaD.localRotation = Quaternion.Euler(-a, 0, 0);
                if (rig.bracoE) rig.bracoE.localRotation = Quaternion.Euler(-a * 0.7f, 0, -6f);
                if (rig.bracoD) rig.bracoD.localRotation = Quaternion.Euler(a * 0.7f, 0, 6f);
            }
            corpo.localPosition = Vector3.up * Mathf.Abs(Mathf.Sin(passo)) * altura * 0.012f;
            // a cabeça segue a câmara (no máximo 70º para cada lado, para não partir o pescoço)
            var c = Camera.main;
            if (cabeca != null && c != null)
            {
                var d = c.transform.position - cabeca.position;
                if (d.sqrMagnitude > 1f)
                {
                    var alvo = Quaternion.LookRotation(d);
                    var rel = Quaternion.Inverse(transform.rotation) * alvo;
                    var ang = rel.eulerAngles;
                    float yaw = Mathf.Clamp(Mathf.DeltaAngle(0f, ang.y), -70f, 70f), pitch = Mathf.Clamp(Mathf.DeltaAngle(0f, ang.x), -35f, 35f);
                    var q = transform.rotation * Quaternion.Euler(pitch, yaw, 0f);
                    cabeca.rotation = Quaternion.Slerp(cabeca.rotation, q, Time.deltaTime * 1.5f);
                }
            }
        }
    }
}
