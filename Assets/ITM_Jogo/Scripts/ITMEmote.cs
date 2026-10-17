using ITMPersonagens;
using UnityEngine;

namespace ITMJogo
{
    // Os 15 emotes do ITM Kart (mais a "derrota"), feitos mexendo nas articulações do ITMRig:
    // tronco, cabeça, braços + antebraços (cotovelos) e pernas + canelas (joelhos).
    //
    // Convenções (a personagem olha para +Z):
    //  braço  z: levantar para o lado (esquerdo negativo, direito positivo) · x negativo: levantar para a frente
    //  antebraço x negativo: dobrar o cotovelo para a frente · z: dobrar para cima quando o braço está aberto
    //  perna  x negativo: levantar para a frente · canela x positivo: dobrar o joelho
    //  tronco x positivo: inclinar para a frente · cabeça x positivo: baixar
    public class ITMEmote : MonoBehaviour
    {
        public const int Total = 15;
        public const int Triste = 99;

        static readonly string[] Nomes =
        {
            "ACENAR", "67", "PASSINHO DO JAMAL", "SALTINHOS", "RODOPIO",
            "PUNHO NO AR", "DANÇA DO KART", "FLEXÃO", "PALMAS", "DAB",
            "ROBÔ", "GALINHA", "GUITARRA NO AR", "VÉNIA", "CORAÇÃO",
        };

        public static string Nome(int i)
        {
            if (i == Triste) return "PAPEL CARTÃO...";
            return i >= 0 && i < Nomes.Length ? Nomes[i] : "?";
        }

        public int emote;
        public float velocidade = 1f;

        ITMRig rig;
        Transform raiz;
        Quaternion qTr, qCab, qBE, qBD, qAE, qAD, qPE, qPD, qCE, qCD, qRaiz;
        Vector3 pos0;
        float t;

        // pose de um instante
        struct Pose
        {
            public Vector3 tr, cab, bE, bD, aE, aD, pE, pD, cE, cD, raiz;
            public float salto;
            public Vector3 desloc;
        }

        void Start()
        {
            raiz = transform;
            rig = GetComponent<ITMRig>();
            if (rig != null && rig.sentado) rig.Sentar(false);
            if (rig != null)
            {
                qTr = Q(rig.tronco); qCab = Q(rig.cabeca);
                qBE = Q(rig.bracoE); qBD = Q(rig.bracoD); qAE = Q(rig.antebracoE); qAD = Q(rig.antebracoD);
                qPE = Q(rig.pernaE); qPD = Q(rig.pernaD); qCE = Q(rig.canelaE); qCD = Q(rig.canelaD);
            }
            qRaiz = raiz.localRotation;
            pos0 = raiz.localPosition;
        }

        public void Recomecar() { t = 0f; }

        static Quaternion Q(Transform o) { return o != null ? o.localRotation : Quaternion.identity; }
        static void Aplicar(Transform o, Quaternion b, Vector3 e) { if (o != null) o.localRotation = b * Quaternion.Euler(e); }

        void Update()
        {
            t += Time.deltaTime * velocidade;
            var p = Calcular(emote, t);
            if (rig != null && !rig.plano)
            {
                Aplicar(rig.tronco, qTr, p.tr);
                Aplicar(rig.cabeca, qCab, p.cab);
                Aplicar(rig.bracoE, qBE, p.bE);
                Aplicar(rig.bracoD, qBD, p.bD);
                Aplicar(rig.antebracoE, qAE, p.aE);
                Aplicar(rig.antebracoD, qAD, p.aD);
                Aplicar(rig.pernaE, qPE, p.pE);
                Aplicar(rig.pernaD, qPD, p.pD);
                Aplicar(rig.canelaE, qCE, p.cE);
                Aplicar(rig.canelaD, qCD, p.cD);
            }
            float esc = raiz.localScale.y;
            raiz.localRotation = qRaiz * Quaternion.Euler(p.raiz);
            raiz.localPosition = pos0 + (Vector3.up * p.salto + p.desloc) * esc;
        }

        static float S(float x) { return Mathf.Sin(x); }
        static float Pos(float x) { return Mathf.Max(0f, Mathf.Sin(x)); }
        static float Abs(float x) { return Mathf.Abs(Mathf.Sin(x)); }

        static Pose Calcular(int e, float t)
        {
            var p = new Pose();
            switch (e)
            {
                case 0: // ACENAR
                    p.bD = new Vector3(0, 0, 150);
                    p.aD = new Vector3(0, 0, 20 + 30 * S(t * 9f));
                    p.bE = new Vector3(0, 0, -8);
                    p.cab = new Vector3(0, 0, 8 * S(t * 2f));
                    p.tr = new Vector3(0, 0, -4 * S(t * 2f));
                    break;

                case 1: // 67 — mãos abertas a "pesar", uma sobe e a outra desce
                {
                    float a = S(t * 7f);
                    p.bE = new Vector3(-35 - 10 * a, 0, -12);
                    p.bD = new Vector3(-35 + 10 * a, 0, 12);
                    p.aE = new Vector3(-95 - 30 * a, 0, 0);
                    p.aD = new Vector3(-95 + 30 * a, 0, 0);
                    p.cab = new Vector3(6 * Abs(t * 7f), 14 * S(t * 3.5f), 6 * a);
                    p.tr = new Vector3(4, 8 * a, 0);
                    p.cE = p.cD = new Vector3(14 * Abs(t * 7f), 0, 0);
                    p.salto = -0.02f * Abs(t * 7f);
                    break;
                }

                case 2: // PASSINHO DO JAMAL — pés rápidos a cruzar, abre e fecha, ombros soltos
                {
                    float r = t * 11f;
                    p.pE = new Vector3(-35 * Pos(r), 0, -14 * S(t * 5.5f));
                    p.pD = new Vector3(-35 * Pos(r + Mathf.PI), 0, 14 * S(t * 5.5f));
                    p.cE = new Vector3(60 * Pos(r), 0, 0);
                    p.cD = new Vector3(60 * Pos(r + Mathf.PI), 0, 0);
                    p.desloc = new Vector3(0.1f * S(t * 5.5f), 0, 0);
                    p.salto = 0.05f * Abs(r);
                    p.tr = new Vector3(12, 10 * S(t * 5.5f), 6 * S(r));
                    p.bE = new Vector3(30 * S(r), 0, -20);
                    p.bD = new Vector3(-30 * S(r), 0, 20);
                    p.aE = new Vector3(-50, 0, 0);
                    p.aD = new Vector3(-50, 0, 0);
                    p.cab = new Vector3(8 * Abs(r), -10 * S(t * 5.5f), 0);
                    break;
                }

                case 3: // SALTINHOS
                    p.salto = Abs(t * 5f) * 0.35f;
                    p.bE = new Vector3(0, 0, -150 - 20 * S(t * 8f));
                    p.bD = new Vector3(0, 0, 150 + 20 * S(t * 8f));
                    p.pE = p.pD = new Vector3(-20 * Abs(t * 5f), 0, 0);
                    p.cE = p.cD = new Vector3(45 * Abs(t * 5f), 0, 0);
                    p.cab = new Vector3(-8, 0, 6 * S(t * 8f));
                    break;

                case 4: // RODOPIO
                {
                    float ciclo = t % 3f;
                    p.raiz = new Vector3(0, ciclo < 1f ? Mathf.SmoothStep(0f, 360f, ciclo) : 0f, 0);
                    p.salto = ciclo < 1f ? S(ciclo * Mathf.PI) * 0.25f : 0f;
                    p.bE = new Vector3(0, 0, -90 + 10 * S(t * 3f));
                    p.bD = new Vector3(0, 0, 90 - 10 * S(t * 3f));
                    p.pE = new Vector3(ciclo < 1f ? -30 : 0, 0, 0);
                    p.cE = new Vector3(ciclo < 1f ? 70 : 0, 0, 0);
                    break;
                }

                case 5: // PUNHO NO AR
                {
                    float soco = Abs(t * 6f);
                    p.bD = new Vector3(-10, 0, 150 + 15 * soco);
                    p.aD = new Vector3(0, 0, 30 * (1 - soco));
                    p.bE = new Vector3(10, 0, -35);
                    p.aE = new Vector3(-70, 0, 40); // mão na anca
                    p.cab = new Vector3(-12 - 6 * soco, 0, 0);
                    p.tr = new Vector3(-6, 0, -4);
                    p.salto = soco * 0.06f;
                    break;
                }

                case 6: // DANÇA DO KART — volante imaginário
                    p.bE = new Vector3(-60, 0, -10 + 25 * S(t * 3f));
                    p.bD = new Vector3(-60, 0, 10 + 25 * S(t * 3f));
                    p.aE = p.aD = new Vector3(-40, 0, 0);
                    p.raiz = new Vector3(0, 25 * S(t * 3f), 0);
                    p.tr = new Vector3(0, 0, -12 * S(t * 3f));
                    p.cab = new Vector3(0, 0, 12 * S(t * 6f));
                    p.cE = new Vector3(30 * Pos(t * 6f), 0, 0);
                    p.cD = new Vector3(30 * Pos(t * 6f + Mathf.PI), 0, 0);
                    break;

                case 7: // FLEXÃO — mostrar os bíceps
                {
                    float f = Abs(t * 3f);
                    p.bE = new Vector3(0, 0, -90);
                    p.bD = new Vector3(0, 0, 90);
                    p.aE = new Vector3(0, 0, -70 - 25 * f);
                    p.aD = new Vector3(0, 0, 70 + 25 * f);
                    p.tr = new Vector3(-8, 15 * S(t * 1.5f), 0);
                    p.cab = new Vector3(-10, -30 * S(t * 1.5f), 0);
                    p.pE = new Vector3(0, 0, -8); p.pD = new Vector3(0, 0, 8);
                    break;
                }

                case 8: // PALMAS
                {
                    float c = Abs(t * 7f);
                    p.bE = new Vector3(-65, 0, 18 * c);
                    p.bD = new Vector3(-65, 0, -18 * c);
                    p.aE = new Vector3(-45, 0, 25 * c);
                    p.aD = new Vector3(-45, 0, -25 * c);
                    p.cab = new Vector3(-6, 0, 8 * S(t * 3.5f));
                    p.salto = 0.03f * Abs(t * 3.5f);
                    break;
                }

                case 9: // DAB — repete de 2 em 2 segundos
                {
                    float c = t % 2f;
                    float k = c < 0.25f ? c / 0.25f : c < 1.4f ? 1f : Mathf.Max(0f, 1f - (c - 1.4f) / 0.3f);
                    k = Mathf.SmoothStep(0, 1, k);
                    p.bE = new Vector3(-75 * k, 0, 45 * k);       // braço dobrado à frente da cara
                    p.aE = new Vector3(-100 * k, 0, 0);
                    p.bD = new Vector3(-20 * k, 0, 125 * k);      // o outro esticado para cima e para o lado
                    p.cab = new Vector3(30 * k, -25 * k, 10 * k);
                    p.tr = new Vector3(10 * k, -10 * k, 8 * k);
                    p.cD = new Vector3(15 * k, 0, 0);
                    break;
                }

                case 10: // ROBÔ — movimentos aos "solavancos"
                {
                    float q = Mathf.Floor(t * 3f);
                    float a = (q % 4) < 2 ? 1 : -1;
                    float b = (q % 3) - 1;
                    p.bE = new Vector3(-90, 0, 0);
                    p.bD = new Vector3(-90 * (a > 0 ? 1 : 0.2f), 0, 0);
                    p.aE = new Vector3(a > 0 ? -90 : 0, 0, 0);
                    p.aD = new Vector3(a > 0 ? 0 : -90, 0, 0);
                    p.cab = new Vector3(0, 40 * b, 0);
                    p.tr = new Vector3(0, -20 * b, 0);
                    p.cE = new Vector3(a > 0 ? 25 : 0, 0, 0);
                    p.cD = new Vector3(a > 0 ? 0 : 25, 0, 0);
                    break;
                }

                case 11: // GALINHA
                {
                    float asa = Abs(t * 12f);
                    p.bE = new Vector3(10, 0, -25 - 30 * asa);
                    p.bD = new Vector3(10, 0, 25 + 30 * asa);
                    p.aE = new Vector3(0, 0, 90);
                    p.aD = new Vector3(0, 0, -90);
                    p.cab = new Vector3(25 * Pos(t * 6f), 0, 0);
                    p.tr = new Vector3(15 + 8 * Pos(t * 6f), 0, 0);
                    p.cE = p.cD = new Vector3(35, 0, 0);
                    p.pE = p.pD = new Vector3(-20, 0, 0);
                    p.salto = -0.06f;
                    break;
                }

                case 12: // GUITARRA NO AR
                    p.bE = new Vector3(-55, 0, -25);
                    p.aE = new Vector3(-25, 0, 0);
                    p.bD = new Vector3(-25, 0, 10);
                    p.aD = new Vector3(-70 + 35 * S(t * 14f), 0, 0);
                    p.tr = new Vector3(-12, 0, 6);
                    p.cab = new Vector3(25 * Abs(t * 7f), 0, 0);
                    p.pE = new Vector3(0, 0, -15); p.pD = new Vector3(0, 0, 15);
                    p.cE = p.cD = new Vector3(15, 0, 0);
                    break;

                case 13: // VÉNIA
                {
                    float c = t % 3f;
                    float k = c < 0.6f ? c / 0.6f : c < 1.8f ? 1f : Mathf.Max(0f, 1f - (c - 1.8f) / 0.6f);
                    k = Mathf.SmoothStep(0, 1, k);
                    p.tr = new Vector3(50 * k, 0, 0);
                    p.cab = new Vector3(15 * k, 0, 0);
                    p.bD = new Vector3(-45 * k, 0, -20 * k);
                    p.aD = new Vector3(-80 * k, 0, 0);
                    p.bE = new Vector3(0, 0, -40 * k);
                    break;
                }

                case 14: // CORAÇÃO — mãos em coração por cima da cabeça
                    p.bE = new Vector3(0, 0, -165);
                    p.bD = new Vector3(0, 0, 165);
                    p.aE = new Vector3(0, 0, 70);
                    p.aD = new Vector3(0, 0, -70);
                    p.tr = new Vector3(0, 0, 8 * S(t * 3f));
                    p.cab = new Vector3(0, 0, -10 * S(t * 3f));
                    p.salto = 0.08f * Abs(t * 3f);
                    break;

                default: // TRISTE (4.º lugar)
                    p.cab = new Vector3(28 + 3 * S(t * 1.2f), 15 * S(t * 0.7f), 0);
                    p.tr = new Vector3(15, 0, 0);
                    p.bE = new Vector3(5, 0, 6);
                    p.bD = new Vector3(5, 0, -6);
                    p.aE = p.aD = new Vector3(-10, 0, 0);
                    p.raiz = new Vector3(0, 6 * S(t * 0.8f), 0);
                    break;
            }
            return p;
        }
    }
}
