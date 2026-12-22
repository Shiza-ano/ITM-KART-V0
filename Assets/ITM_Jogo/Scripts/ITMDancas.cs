using UnityEngine;

namespace ITMJogo
{
    // 22/12: DANÇAS DA LOJA NOVAS. O Augusto ficou só com o 67, o PASSINHO DO JAMAL e o GLITCH; as outras 12 foram substituídas por danças
    // coreografadas em tempos (cada linha é a pose de um tempo; entre tempos o corpo passa com aceleração e travagem, e há sempre balanço).
    public partial class ITMEmote
    {
        // uma linha: braço E (x,z) antebraço E (x,z) · braço D (x,z) antebraço D (x,z) · perna E (x,z) canela E · perna D (x,z) canela D ·
        // tronco (x,y,z) · cabeça (x,y,z) · rumo · altura · lado · frente
        static Pose DeLinha(float[] a)
        {
            var p = new Pose();
            p.bE = new Vector3(a[0], 0, a[1]); p.aE = new Vector3(a[2], 0, a[3]); p.bD = new Vector3(a[4], 0, a[5]); p.aD = new Vector3(a[6], 0, a[7]);
            p.pE = new Vector3(a[8], 0, a[9]); p.cE = new Vector3(a[10], 0, 0); p.pD = new Vector3(a[11], 0, a[12]); p.cD = new Vector3(a[13], 0, 0);
            p.tr = new Vector3(a[14], a[15], a[16]); p.cab = new Vector3(a[17], a[18], a[19]); p.raiz = new Vector3(0, a[20], 0); p.salto = a[21]; p.desloc = new Vector3(a[22], 0, a[23]);
            return p;
        }

        // "ataque" = que parte do tempo dura o movimento (0,3 = seco e parado; 1 = sempre a mexer)
        static Pose Coreo(float[][] k, float t, float bpm, float ataque, float balanco)
        {
            float x = t * bpm / 60f; int n = k.Length, i = Mathf.FloorToInt(x) % n, j = (i + n - 1) % n; float u = Mathf.Clamp01((x - Mathf.Floor(x)) / ataque);
            u = 1f - (1f - u) * (1f - u) * (1f - u);
            Pose a = DeLinha(k[j]), b = DeLinha(k[i]);
            if (i == 0) a.raiz.y -= Mathf.Round((a.raiz.y - b.raiz.y) / 360f) * 360f;   // a volta acaba onde começa
            var p = Mistura(a, b, u);
            float bate = Mathf.Abs(Mathf.Sin(x * Mathf.PI));
            p.salto -= balanco * (1f - bate); p.cE.x += balanco * 260f * (1f - bate); p.cD.x += balanco * 260f * (1f - bate); p.pE.x -= balanco * 130f * (1f - bate); p.pD.x -= balanco * 130f * (1f - bate); p.cab.x += 60f * balanco * bate;
            return p;
        }

        static float[] L(params float[] a) { return a; }

        // CHEGUEI (grátis): dois passos com peso, bate no peito, abre os braços e aponta para ti
        static readonly float[][] DCheguei =
        {
            L(-20,-20,-60,0, 20,16,-40,0, -38,-4,60, 6,6,8, 6,14,0, 0,-10,0, 0, .02f, 0,0),
            L(20,-16,-40,0, -20,20,-60,0, 6,-6,8, -38,4,60, 6,-14,0, 0,10,0, 0, .02f, 0,.06f),
            L(-46,8,-118,0, 8,14,-20,0, -6,-10,14, -6,10,14, 10,-10,0, 12,0,0, 0, 0, 0,.06f),
            L(-10,-84,-10,-14, -10,84,-10,14, 0,-14,8, 0,14,8, -12,0,0, -16,0,0, 0, .05f, 0,.06f),
            L(-10,-92,-10,-22, -10,92,-10,22, 0,-14,8, 0,14,8, -14,0,6, -16,10,6, 0, 0, 0,.06f),
            L(6,-34,-90,40, -88,6,-4,0, -14,-10,26, 0,12,6, 8,-16,0, 4,8,0, 0, 0, 0,.06f),
            L(6,-34,-90,40, -92,10,-4,0, -14,-10,26, 0,12,6, 8,-16,0, 10,8,0, 0, .02f, 0,.06f),
            L(6,-14,-20,0, 6,14,-20,0, 0,-6,6, 0,6,6, 0,0,0, 0,0,0, 0, 0, 0,0),
        };
        // TOP ROCK (breakdance em pé): cruza a perna à frente, abre, troca
        static readonly float[][] DTopRock =
        {
            L(-40,-50,-70,-10, -30,40,-90,0, -50,18,36, 10,8,14, 10,24,0, 0,-16,0, 0, .03f, .06f,0),
            L(-10,-92,-10,0, -10,92,-10,0, 0,-16,8, 0,16,8, -6,0,0, -6,0,0, 0, .05f, 0,0),
            L(-30,-40,-90,0, -40,50,-70,10, 10,-8,14, -50,-18,36, 10,-24,0, 0,16,0, 0, .03f, -.06f,0),
            L(-10,-92,-10,0, -10,92,-10,0, 0,-16,8, 0,16,8, -6,0,0, -6,0,0, 0, .05f, 0,0),
            L(-50,10,-110,0, -50,-10,-110,0, -62,-6,70, 8,6,10, 14,10,0, 6,0,0, 0, .06f, 0,0),
            L(20,-50,-20,0, 20,50,-20,0, 14,-6,10, -62,6,70, 14,-10,0, 6,0,0, 0, .06f, 0,0),
            L(-20,-70,-40,0, -20,70,-40,0, -20,-10,40, -20,10,40, 4,0,0, 0,0,0, 180, .10f, 0,0),
            L(-46,14,-116,0, -46,-14,-116,0, 0,-16,10, 0,16,10, -8,0,0, -12,0,0, 360, 0, 0,0),
        };
        // SHUFFLE: corre no sítio com o calcanhar a deslizar e braços soltos
        static Pose Shuffle(float t)
        {
            var p = new Pose(); float PI = Mathf.PI, r = t * 2.15f * PI, a = Pos(r), b = Pos(r + PI), c = t % 5.6f;
            p.pE = new Vector3(-58 * a + 22 * b, 0, -5); p.cE = new Vector3(78 * a + 8, 0, 0); p.pD = new Vector3(-58 * b + 22 * a, 0, 5); p.cD = new Vector3(78 * b + 8, 0, 0);
            p.bE = new Vector3(-34 * S(r) - 14, 0, -26); p.bD = new Vector3(34 * S(r) - 14, 0, 26); p.aE = new Vector3(-62 - 20 * a, 0, 0); p.aD = new Vector3(-62 - 20 * b, 0, 0);
            p.tr = new Vector3(12, 12 * S(r), 4 * S(r)); p.cab = new Vector3(-6, -8 * S(r), 0); p.salto = 0.055f * Mathf.Abs(S(r)); p.desloc = new Vector3(0.16f * S(t * 0.55f * PI), 0, 0);
            if (c > 4.6f) { float u = Mathf.SmoothStep(0, 1, c - 4.6f); p.raiz.y = 360f * u; p.bE = new Vector3(-10, 0, -96); p.bD = new Vector3(-10, 0, 96); p.aE = p.aD = Vector3.zero; }
            return p;
        }
        // VIRA DO MINHO: braços ao alto a estalar os dedos, passo-salta-passo e voltas
        static Pose Vira(float t)
        {
            var p = new Pose(); float PI = Mathf.PI, r = t * 2.5f * PI, c = t % 6.4f; float h = S(r * 0.5f);
            p.bE = new Vector3(-18, 0, -126 - 8 * h); p.bD = new Vector3(-18, 0, 126 - 8 * h); p.aE = new Vector3(-26, 0, -14 * h); p.aD = new Vector3(-26, 0, -14 * h);
            p.pE = new Vector3(-46 * Pos(r * 0.5f), 0, -6); p.cE = new Vector3(66 * Pos(r * 0.5f) + 8, 0, 0); p.pD = new Vector3(-46 * Pos(r * 0.5f + PI), 0, 6); p.cD = new Vector3(66 * Pos(r * 0.5f + PI) + 8, 0, 0);
            p.tr = new Vector3(-4, 10 * h, 9 * h); p.cab = new Vector3(-6, 0, -9 * h); p.salto = 0.09f * Mathf.Abs(S(r)); p.desloc = new Vector3(0.12f * h, 0, 0);
            if (c > 3.2f && c < 4.8f) p.raiz.y = 720f * Mathf.SmoothStep(0, 1, (c - 3.2f) / 1.6f);
            return p;
        }
        // KRUMP: pisadas, peito a saltar e murros secos
        static readonly float[][] DKrump =
        {
            L(-60,-30,-96,0, 20,40,-60,0, -60,-10,72, 0,14,18, 18,16,0, 8,-10,0, 0, .05f, 0,0),
            L(-20,-60,-90,0, -20,60,-90,0, 0,-18,24, 0,18,24, -18,0,0, -14,0,0, 0, -.05f, 0,0),
            L(-96,-6,-8,0, 24,40,-90,0, -10,-14,26, 0,16,20, 16,24,0, 0,-16,0, 0, 0, .03f,.05f),
            L(24,-40,-90,0, -96,6,-8,0, 0,-16,20, -10,14,26, 16,-24,0, 0,16,0, 0, 0, -.03f,.05f),
            L(20,-40,-60,0, -60,30,-96,0, 0,-14,18, -60,10,72, 18,-16,0, 8,10,0, 0, .05f, 0,0),
            L(-20,-60,-90,0, -20,60,-90,0, 0,-18,24, 0,18,24, -20,0,0, -16,0,0, 0, -.05f, 0,0),
            L(-30,-120,-60,0, -30,120,-60,0, 0,-16,10, 0,16,10, -10,0,0, -14,0,0, 0, .10f, 0,0),
            L(-40,-24,-70,0, -40,24,-70,0, -26,-18,58, -26,18,58, 34,0,0, 14,0,0, 0, -.12f, 0,0),
        };
        // VOGUE: poses de revista, seco, com as mãos a enquadrar a cara
        static readonly float[][] DVogue =
        {
            L(-70,-44,-104,30, 0,86,0,86, 0,-10,4, -10,18,10, 0,-14,-8, 0,24,6, 0, 0, 0,0),
            L(0,-86,0,-86, -70,44,-104,-30, -10,-18,10, 0,10,4, 0,14,8, 0,-24,-6, 0, 0, 0,0),
            L(-76,-34,-112,20, -76,34,-112,-20, 0,-8,4, 0,8,4, -6,0,0, -12,0,0, 0, .02f, 0,0),
            L(-16,-128,-20,0, 10,44,-90,-40, 0,-14,4, -24,6,44, -6,10,12, -10,26,0, 0, 0, .03f,0),
            L(10,-44,-90,40, -16,128,-20,0, -24,-6,44, 0,14,4, -6,-10,-12, -10,-26,0, 0, 0, -.03f,0),
            L(0,-94,0,0, 0,94,0,0, 0,-6,4, 0,6,4, -8,0,0, -10,0,0, 180, .04f, 0,0),
            L(10,-40,-96,40, 10,40,-96,-40, 0,-16,4, -14,8,26, 0,-18,0, 0,34,8, 330, 0, 0,0),
            L(-30,-60,-40,0, 20,30,-30,0, -84,-8,96, -20,8,100, -20,0,0, -22,0,0, 360, -.30f, 0,0),
        };
        // TUTTING: braços em ângulos retos, como os desenhos do Antigo Egito
        static readonly float[][] DTut =
        {
            L(0,-88,0,-88, 0,88,0,-88, 0,-8,6, 0,8,6, 0,0,0, 0,-22,0, 0, 0, 0,0),
            L(0,-88,0,88, 0,88,0,88, 0,-8,6, 0,8,6, 0,0,0, 0,22,0, 0, 0, 0,0),
            L(-88,-6,-88,0, -88,6,-88,0, 0,-8,14, 0,8,14, 0,0,0, 0,0,0, 0, -.02f, 0,0),
            L(-88,-6,0,0, -88,6,-88,0, 0,-8,6, 0,8,6, 0,18,0, 0,-18,0, 0, 0, 0,0),
            L(-88,-6,-88,0, -88,6,0,0, 0,-8,6, 0,8,6, 0,-18,0, 0,18,0, 0, 0, 0,0),
            L(-84,-40,-96,60, -84,40,-96,-60, 0,-8,14, 0,8,14, 4,0,0, 6,0,0, 0, -.02f, 0,0),
            L(0,-88,0,-88, 0,88,0,88, 0,-10,6, 0,10,6, -4,0,0, -6,0,0, 0, .02f, 0,0),
            L(0,-88,0,88, 0,88,0,-88, 0,-10,6, 0,10,6, 4,0,0, 8,0,0, 0, 0, 0,0),
        };
        // ONDA ELÉTRICA: a onda entra por uma mão, passa pelos ombros e sai pela outra
        static Pose Onda(float t)
        {
            var p = new Pose(); float r = t * 5.2f; System.Func<float, float> w = f => S(r - f);
            p.bE = new Vector3(0, 0, -88 - 20 * w(1.3f)); p.aE = new Vector3(0, 0, -34 * w(0.4f)); p.bD = new Vector3(0, 0, 88 + 20 * w(3.3f)); p.aD = new Vector3(0, 0, 34 * w(4.2f));
            p.tr = new Vector3(6 * w(2.3f), 8 * w(2.3f), 9 * w(2.3f)); p.cab = new Vector3(4 * w(2f), 16 * w(2.6f), -10 * w(2.3f));
            p.pE = new Vector3(-10 - 10 * w(2.4f), 0, -9); p.cE = new Vector3(20 + 20 * w(2.4f), 0, 0); p.pD = new Vector3(-10 + 10 * w(2.4f), 0, 9); p.cD = new Vector3(20 - 20 * w(2.4f), 0, 0); p.salto = -0.03f + 0.02f * w(2.3f); p.desloc.x = 0.05f * w(2.3f);
            return p;
        }
        // CAPOEIRA: ginga de um lado ao outro e uma armada (rotação com a perna alta)
        static Pose Capoeira(float t)
        {
            float c = t % 6f; var p = new Pose();
            if (c < 4.2f)
            {
                float r = c * Mathf.PI / 1.05f, k = S(r); float a = Mathf.Max(0f, k), b = Mathf.Max(0f, -k);
                p.pE = new Vector3(34 * a - 26 * b, 0, -14 - 8 * a); p.cE = new Vector3(16 * a + 44 * b, 0, 0); p.pD = new Vector3(34 * b - 26 * a, 0, 14 + 8 * b); p.cD = new Vector3(16 * b + 44 * a, 0, 0);
                p.bE = new Vector3(-74 * b + 22 * a, 0, -20 - 34 * a); p.aE = new Vector3(-92 * b - 20 * a, 0, 0); p.bD = new Vector3(-74 * a + 22 * b, 0, 20 + 34 * b); p.aD = new Vector3(-92 * a - 20 * b, 0, 0);
                p.tr = new Vector3(22, 22 * k, 6 * k); p.cab = new Vector3(-14, -18 * k, 0); p.salto = -0.13f + 0.04f * Mathf.Abs(S(r * 2f)); p.desloc = new Vector3(0.20f * k, 0, 0);
            }
            else
            {
                float u = (c - 4.2f) / 1.8f, g = Mathf.SmoothStep(0, 1, Mathf.Clamp01(u * 1.25f)), al = Mathf.Sin(Mathf.Clamp01((u - 0.15f) / 0.6f) * Mathf.PI);
                p.raiz.y = 360f * g; p.pD = new Vector3(-20 * al, 0, 14 + 78 * al); p.cD = new Vector3(8, 0, 0); p.pE = new Vector3(-6, 0, -6); p.cE = new Vector3(16 * (1 - al), 0, 0);
                p.tr = new Vector3(14, 0, 26 * al); p.cab = new Vector3(-8, 0, -14 * al); p.bE = new Vector3(-20, 0, -70); p.bD = new Vector3(-20, 0, 50); p.aE = p.aD = new Vector3(-24, 0, 0); p.salto = 0.05f * al - 0.05f * (1 - al);
            }
            return p;
        }
        // MOINHO: entra no chão e roda de pernas abertas (windmill), acaba em pé de braços cruzados
        static Pose Moinho(float t)
        {
            float c = t % 5f; var p = new Pose();
            if (c < 3.6f)
            {
                float e = Mathf.SmoothStep(0, 1, Mathf.Min(1f, Mathf.Min(c / 0.5f, (3.6f - c) / 0.5f))), r = c * 400f;
                p.raiz = new Vector3(-78 * e, r * e, 0); p.salto = -0.42f * e; p.pE = new Vector3(-30 * e, 0, -58 * e); p.pD = new Vector3(-30 * e, 0, 58 * e); p.cE = new Vector3(12 + 14 * S(c * 9f), 0, 0); p.cD = new Vector3(12 - 14 * S(c * 9f), 0, 0);
                p.bE = new Vector3(-50 * e, 0, -24); p.bD = new Vector3(-50 * e, 0, 24); p.aE = p.aD = new Vector3(-100 * e, 0, 0); p.tr = new Vector3(16 * e, 0, 0); p.cab = new Vector3(20 * e, 0, 0);
            }
            else { BracosCruzados(ref p); float u = (c - 3.6f) / 1.4f; p.tr = new Vector3(-8, 12 * S(u * 6f), 0); p.cab = new Vector3(10 * Mathf.Abs(S(u * 9f)) - 6, 0, 6); p.pE = new Vector3(0, 0, -12); p.pD = new Vector3(-10, 0, 14); p.cD = new Vector3(18, 0, 0); }
            return p;
        }
        // SAPATEADO: pés rápidos, braços soltos ao lado e bengala imaginária
        static Pose Sapateado(float t)
        {
            var p = new Pose(); float r = t * 13f, c = t % 4f; float k = S(t * 3.25f);
            p.pE = new Vector3(-22 * Pos(r) - 6, 0, -5 - 7 * Pos(r * 0.5f)); p.cE = new Vector3(40 * Pos(r) + 8, 0, 0); p.pD = new Vector3(-22 * Pos(r + Mathf.PI) - 6, 0, 5 + 7 * Pos(r * 0.5f + 2f)); p.cD = new Vector3(40 * Pos(r + Mathf.PI) + 8, 0, 0);
            p.bE = new Vector3(-16, 0, -44 - 14 * k); p.bD = new Vector3(-16, 0, 44 - 14 * k); p.aE = new Vector3(-40, 0, -10); p.aD = new Vector3(-40, 0, 10); p.tr = new Vector3(7, 10 * k, 6 * k); p.cab = new Vector3(-4, -8 * k, -6 * k); p.salto = 0.035f * Mathf.Abs(S(r)); p.desloc.x = 0.10f * k;
            if (c > 3f) { float u = Mathf.SmoothStep(0, 1, c - 3f); p.raiz.y = 360f * u; p.bD = new Vector3(-20, 0, 124); p.bE = new Vector3(0, 0, -70); p.aD = p.aE = Vector3.zero; }
            return p;
        }
        // PISTA DE DANÇA (anos 70): aponta ao teto, aponta ao chão, rola as mãos
        static readonly float[][] DDisco =
        {
            L(10,-34,-92,40, -20,130,0,0, -8,-8,14, 0,16,4, 0,-12,-8, -14,20,0, 0, .02f, .05f,0),
            L(10,-34,-92,40, -44,-24,-6,0, -20,-8,34, 0,12,6, 14,16,6, 12,-16,0, 0, -.03f, -.03f,0),
            L(10,-34,-92,40, -20,130,0,0, -8,-8,14, 0,16,4, 0,-12,-8, -14,20,0, 0, .02f, .05f,0),
            L(10,-34,-92,40, -44,-24,-6,0, -20,-8,34, 0,12,6, 14,16,6, 12,-16,0, 0, -.03f, -.03f,0),
            L(-56,-10,-92,30, -40,10,-116,-30, -20,-10,36, -6,10,14, 8,10,4, 6,0,0, 0, 0, .04f,0),
            L(-40,-10,-116,30, -56,10,-92,-30, -6,-10,14, -20,10,36, 8,-10,-4, 6,0,0, 0, 0, -.04f,0),
            L(-56,-10,-92,30, -40,10,-116,-30, -20,-10,36, -6,10,14, 8,10,4, 6,0,0, 0, 0, .04f,0),
            L(-10,-94,0,0, -10,94,0,0, 0,-10,6, 0,10,6, -6,0,0, -8,0,0, 360, .05f, 0,0),
        };

        static bool Danca(int e, float t, ref Pose p)
        {
            switch (e)
            {
                case 0: p = Coreo(DCheguei, t, 108f, 0.45f, 0.02f); return true;
                case 3: p = Coreo(DTopRock, t, 150f, 0.75f, 0.03f); return true;
                case 4: p = Moinho(t); return true;
                case 5: p = Vira(t); return true;
                case 6: p = Shuffle(t); return true;
                case 7: p = Coreo(DKrump, t, 124f, 0.35f, 0.035f); return true;
                case 8: p = Coreo(DVogue, t, 112f, 0.32f, 0.012f); return true;
                case 9: p = Coreo(DDisco, t, 118f, 0.6f, 0.03f); return true;
                case 10: p = Coreo(DTut, t, 132f, 0.28f, 0.012f); return true;
                case 11: p = Onda(t); return true;
                case 12: p = Capoeira(t); return true;
                case 13: p = Sapateado(t); return true;
            }
            return false;
        }
    }
}
