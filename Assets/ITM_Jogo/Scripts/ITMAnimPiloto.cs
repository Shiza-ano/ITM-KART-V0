using ITMPersonagens;
using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // Animações do piloto DENTRO do kart (v0.6.2), por cima da pose sentada:
    //  - TONTO: levou com um item -> a cabeça abana e andam estrelinhas à volta dela (enquanto está atordoado)
    //  - FESTEJAR: acertou num adversário ou fez um ULTRA mini-turbo -> punho no ar
    //  - SALTO: salto / truque -> braços para cima enquanto está no ar
    // Uso: ITMAnimPiloto.De(kart)?.Tocar(ITMAnimPiloto.Tipo.Tonto, 1.6f);
    public class ITMAnimPiloto : MonoBehaviour
    {
        public enum Tipo { Nenhuma, Tonto, Festejar, Salto }

        ITMRig rig;
        Quaternion qCab, qBE, qBD, qAE, qAD, qTr;
        Tipo tipo; float t, dur;
        Transform[] estrelas;
        float alturaCabeca = 1f;

        public static ITMAnimPiloto De(ArcadeKart k)
        {
            if (k == null) return null;
            foreach (var tr in k.GetComponentsInChildren<Transform>(true))
            {
                if (!tr.name.StartsWith("Piloto ITM: ")) continue;
                var a = tr.GetComponent<ITMAnimPiloto>();
                if (a == null) a = tr.gameObject.AddComponent<ITMAnimPiloto>();
                return a;
            }
            return null;
        }

        void Start()
        {
            rig = GetComponent<ITMRig>();
            if (rig == null) { enabled = false; return; }
            qCab = Q(rig.cabeca); qBE = Q(rig.bracoE); qBD = Q(rig.bracoD);
            qAE = Q(rig.antebracoE); qAD = Q(rig.antebracoD); qTr = Q(rig.tronco);
            var rs = GetComponentsInChildren<Renderer>();
            if (rs.Length > 0)
            {
                Bounds b = rs[0].bounds;
                foreach (var r in rs) b.Encapsulate(r.bounds);
                alturaCabeca = b.size.y;
            }
        }

        static Quaternion Q(Transform o) { return o != null ? o.localRotation : Quaternion.identity; }
        static void A(Transform o, Quaternion b, Vector3 e) { if (o != null) o.localRotation = b * Quaternion.Euler(e); }

        public void Tocar(Tipo novo, float duracao)
        {
            // o tonto tem prioridade: não se festeja a meio de um pião
            if (tipo == Tipo.Tonto && t < dur && novo != Tipo.Tonto) return;
            tipo = novo; t = 0f; dur = Mathf.Max(0.2f, duracao);
            MostrarEstrelas(novo == Tipo.Tonto);
        }

        void MostrarEstrelas(bool sim)
        {
            if (sim && estrelas == null && rig != null && rig.cabeca != null)
            {
                estrelas = new Transform[3];
                for (int i = 0; i < 3; i++)
                {
                    var g = ITMPowerups.Peca(PrimitiveType.Sphere, null, Vector3.zero, Vector3.one, new Color(1f, 0.85f, 0.2f, 1f));
                    g.name = "Estrela";
                    g.layer = gameObject.layer;
                    estrelas[i] = g.transform;
                }
            }
            if (estrelas != null) foreach (var e in estrelas) if (e != null) e.gameObject.SetActive(sim);
        }

        void LateUpdate()
        {
            if (rig == null || rig.plano || tipo == Tipo.Nenhuma) return;
            t += Time.deltaTime;
            float k = Mathf.Clamp01(t / dur);
            // entra e sai suave (0 -> 1 -> 0)
            float peso = Mathf.Min(1f, Mathf.Min(t / 0.15f, (dur - t) / 0.2f));
            peso = Mathf.Clamp01(peso);
            switch (tipo)
            {
                case Tipo.Tonto:
                    A(rig.cabeca, qCab, new Vector3(10f * Mathf.Sin(t * 9f), 25f * Mathf.Sin(t * 6f), 18f * Mathf.Sin(t * 7.3f)) * peso);
                    A(rig.tronco, qTr, new Vector3(0f, 0f, 8f * Mathf.Sin(t * 5f)) * peso);
                    if (estrelas != null && rig.cabeca != null)
                    {
                        float esc = transform.lossyScale.y;
                        Vector3 c = rig.cabeca.position + Vector3.up * alturaCabeca * 0.35f;
                        for (int i = 0; i < estrelas.Length; i++)
                        {
                            if (estrelas[i] == null) continue;
                            float a = t * 7f + i * 2.094f;
                            estrelas[i].position = c + new Vector3(Mathf.Cos(a), 0.15f * Mathf.Sin(a * 2f), Mathf.Sin(a)) * alturaCabeca * 0.32f;
                            estrelas[i].localScale = Vector3.one * alturaCabeca * 0.09f;
                        }
                    }
                    break;
                case Tipo.Festejar:
                {
                    // braço direito no ar com o punho a abanar, cabeça a acenar
                    float s = Mathf.Sin(t * 14f);
                    A(rig.bracoD, qBD, new Vector3(-150f + 15f * s, 0f, 20f) * peso);
                    A(rig.antebracoD, qAD, new Vector3(-20f, 0f, 0f) * peso);
                    A(rig.cabeca, qCab, new Vector3(-10f * Mathf.Abs(s), 0f, 0f) * peso);
                    break;
                }
                case Tipo.Salto:
                    A(rig.bracoE, qBE, new Vector3(-160f, 0f, -25f) * peso);
                    A(rig.bracoD, qBD, new Vector3(-160f, 0f, 25f) * peso);
                    A(rig.cabeca, qCab, new Vector3(-12f, 0f, 0f) * peso);
                    break;
            }
            if (k >= 1f)
            {
                // volta à pose sentada
                A(rig.cabeca, qCab, Vector3.zero); A(rig.bracoE, qBE, Vector3.zero); A(rig.bracoD, qBD, Vector3.zero);
                A(rig.antebracoE, qAE, Vector3.zero); A(rig.antebracoD, qAD, Vector3.zero); A(rig.tronco, qTr, Vector3.zero);
                tipo = Tipo.Nenhuma;
                MostrarEstrelas(false);
            }
        }

        void OnDestroy()
        {
            if (estrelas != null) foreach (var e in estrelas) if (e != null) Destroy(e.gameObject);
        }
    }
}
