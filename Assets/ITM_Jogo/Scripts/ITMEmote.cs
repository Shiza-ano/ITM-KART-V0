using ITMPersonagens;
using UnityEngine;

namespace ITMJogo
{
    // Animações de festa (ou de tristeza) no pódio, feitas mexendo nos "ossos" do ITMRig.
    public class ITMEmote : MonoBehaviour
    {
        public enum Tipo { Saltitar, Rodopio, PunhoNoAr, Danca, Triste }
        public Tipo tipo;

        ITMRig rig;
        Quaternion bE, bD, pE, pD, cab, raiz;
        Vector3 pos0;
        float t;

        public static Tipo Aleatorio()
        {
            return (Tipo)Random.Range(0, 4);
        }

        public static string Nome(Tipo t)
        {
            switch (t)
            {
                case Tipo.Saltitar: return "SALTINHOS DA VITÓRIA";
                case Tipo.Rodopio: return "RODOPIO";
                case Tipo.PunhoNoAr: return "PUNHO NO AR";
                case Tipo.Danca: return "DANÇA DO KART";
                default: return "PAPEL CARTÃO...";
            }
        }

        void Start()
        {
            rig = GetComponent<ITMRig>();
            if (rig != null && rig.sentado) rig.Sentar(false);
            if (rig != null)
            {
                if (rig.bracoE) bE = rig.bracoE.localRotation;
                if (rig.bracoD) bD = rig.bracoD.localRotation;
                if (rig.pernaE) pE = rig.pernaE.localRotation;
                if (rig.pernaD) pD = rig.pernaD.localRotation;
                if (rig.cabeca) cab = rig.cabeca.localRotation;
            }
            raiz = transform.localRotation;
            pos0 = transform.localPosition;
        }

        static void Rodar(Transform o, Quaternion base_, float x, float y, float z)
        {
            if (o != null) o.localRotation = base_ * Quaternion.Euler(x, y, z);
        }

        void Update()
        {
            t += Time.deltaTime;
            float s = Mathf.Sin(t * 8f);
            float salto = 0f, giro = 0f;
            float aE = 0, aD = 0, axE = 0, axD = 0, cx = 0, cy = 0, cz = 0, lE = 0, lD = 0;
            float escala = transform.localScale.y;

            switch (tipo)
            {
                case Tipo.Saltitar:
                    salto = Mathf.Abs(Mathf.Sin(t * 5f)) * 0.35f;
                    aE = -150f - s * 20f; aD = 150f + s * 20f;
                    lE = -Mathf.Abs(Mathf.Sin(t * 5f)) * 25f; lD = lE;
                    cz = s * 6f;
                    break;
                case Tipo.Rodopio:
                    float ciclo = t % 3f;
                    giro = ciclo < 1f ? Mathf.SmoothStep(0f, 360f, ciclo) : 0f;
                    salto = ciclo < 1f ? Mathf.Sin(ciclo * Mathf.PI) * 0.25f : 0f;
                    aE = -90f + Mathf.Sin(t * 3f) * 10f; aD = 90f - Mathf.Sin(t * 3f) * 10f;
                    break;
                case Tipo.PunhoNoAr:
                    float soco = Mathf.Abs(Mathf.Sin(t * 6f));
                    aD = 150f + soco * 20f; axD = -20f;
                    aE = -25f; axE = 25f;
                    cx = 10f + soco * 8f;
                    salto = soco * 0.08f;
                    break;
                case Tipo.Danca:
                    aE = -60f + Mathf.Sin(t * 6f) * 50f; aD = 60f + Mathf.Sin(t * 6f + Mathf.PI) * 50f;
                    axE = Mathf.Sin(t * 3f) * 30f; axD = -axE;
                    giro = Mathf.Sin(t * 3f) * 25f;
                    cz = Mathf.Sin(t * 6f) * 12f;
                    lE = Mathf.Max(0, Mathf.Sin(t * 6f)) * -30f; lD = Mathf.Max(0, -Mathf.Sin(t * 6f)) * -30f;
                    break;
                case Tipo.Triste:
                    cx = -25f + Mathf.Sin(t * 1.2f) * 3f;
                    cy = Mathf.Sin(t * 0.7f) * 15f;
                    aE = 4f; aD = -4f;
                    giro = Mathf.Sin(t * 0.8f) * 6f;
                    break;
            }

            if (rig != null && !rig.plano)
            {
                Rodar(rig.bracoE, bE, axE, 0, aE);
                Rodar(rig.bracoD, bD, axD, 0, aD);
                Rodar(rig.pernaE, pE, lE, 0, 0);
                Rodar(rig.pernaD, pD, lD, 0, 0);
            }
            if (rig != null) Rodar(rig.cabeca, cab, cx, cy, cz);
            transform.localRotation = raiz * Quaternion.Euler(0, giro, 0);
            transform.localPosition = pos0 + Vector3.up * salto * escala;
        }
    }
}
