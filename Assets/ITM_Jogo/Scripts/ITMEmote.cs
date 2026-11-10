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

        // emotes exclusivos (maestria nível 4): um por personagem, número 100 + id da personagem
        public const int BaseExclusivo = 100;
        public static int Exclusivo(int piloto) { return BaseExclusivo + piloto; }

        static readonly string[] NomesExclusivos =
        {
            "BAIANO DE GEMA", "IPPON", "MODO TURBO", "SUSTO DA 6.ª NOITE", "SPRINGLOCK",
            "RUGIDO", "LASER DO VISOR", "DANÇA BHANGRA", "CONTINÊNCIA DINO", "PUNHO DE MAGMA",
            "ESTILO", "HEADBANG", "AJEITAR O CASACO", "ERUPÇÃO", "CTRL+Z",
            "FALTA DE MATERIAL", "MOLHO PICANTE", "NUVEM DE MOSCAS", "PÉ NA TÁBUA", "FLEXÕES",
            "BRILHO DA CARECA", "LEVITAÇÃO", "PASSINHO DO FLUXO", "TÁS A OLHAR?", "BOLHAS DE SABÃO",
            "POSE DE QUADRO", "SOPRO AZUL", "VOO RASANTE", "CROCÂNCIA", "CARACÓIS AO VENTO",
        };

        public static string Nome(int i)
        {
            if (i == Triste) return "PAPEL CARTÃO...";
            if (i >= BaseExclusivo && i < BaseExclusivo + NomesExclusivos.Length) return NomesExclusivos[i - BaseExclusivo];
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
            if (emote >= BaseExclusivo && emote < BaseExclusivo + NomesExclusivos.Length)
                gameObject.AddComponent<ITMEmoteFX>().id = emote - BaseExclusivo;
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

        // v0.9o PASSINHO DO JAMAL: loop alternado de 8 tempos a ~140 BPM (1 tempo = 0,43 s):
        //   1 DIREITA · 2 ESQUERDA · 3 DIREITA · 4 centro (transição rápida) · 5 ESQUERDA · 6 DIREITA · 7 ESQUERDA · 8 centro
        // Devolve o "lado" (+1 direita, -1 esquerda, 0 centro), já com a interpolação entre tempos: a remada chega
        // depressa à pose (ataque rápido) e a transição para o centro é ainda mais rápida (0,6 de um tempo).
        static readonly float[] LadosJamal = { 1f, -1f, 1f, 0f, -1f, 1f, -1f, 0f };
        static readonly float[] TemposJamal = { 1f, 1f, 1f, 0.6f, 1f, 1f, 1f, 0.6f };
        static float LadoJamal(float t)
        {
            const float B = 60f / 140f;
            float ciclo = 0f; foreach (var d in TemposJamal) ciclo += d * B;
            float x = t % ciclo;
            for (int i = 0; i < LadosJamal.Length; i++)
            {
                float d = TemposJamal[i] * B;
                if (x < d || i == LadosJamal.Length - 1)
                {
                    float de = LadosJamal[(i + LadosJamal.Length - 1) % LadosJamal.Length], para = LadosJamal[i];
                    float u = Mathf.Clamp01(x / (d * 0.75f));                // chega à pose a 3/4 do tempo e segura
                    u = 1f - (1f - u) * (1f - u);                             // ataque rápido (remada)
                    return Mathf.Lerp(de, para, u);
                }
                x -= d;
            }
            return 0f;
        }

        static Pose Calcular(int e, float t)
        {
            if (e >= BaseExclusivo && e < BaseExclusivo + NomesExclusivos.Length) return Exclusivo(e - BaseExclusivo, t);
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

                case 2: // PASSINHO DO JAMAL (v0.9o): 3 remadas + transição, espelhado (ver LadoJamal)
                {           // Braço da frente estendido e o outro recolhido atrás (remada); o quadril vai para o mesmo
                            // lado do braço da frente; o pé do lado contrário levanta o calcanhar (fica na ponta);
                            // o corpo desce quando os braços se cruzam ao meio e sobe no ápice da remada.
                    float l = LadoJamal(t);                        // +1 direita · -1 esquerda · 0 centro
                    float fD = (l + 1f) * 0.5f, fE = 1f - fD;      // quanto cada braço está à frente
                    float baixo = 1f - Mathf.Abs(l);               // 1 no meio (braços cruzados) = mais em baixo
                    float calcE = Mathf.Max(0f, l), calcD = Mathf.Max(0f, -l);
                    // braços (remada): à frente estendido, atrás recolhido
                    p.bD = Vector3.Lerp(new Vector3(38, 0, 8), new Vector3(-68, -12, 14), fD);
                    p.aD = new Vector3(Mathf.Lerp(-22, -58, fD) - 10 * baixo, 0, 0);
                    p.bE = Vector3.Lerp(new Vector3(38, 0, -8), new Vector3(-68, 12, -14), fE);
                    p.aE = new Vector3(Mathf.Lerp(-22, -58, fE) - 10 * baixo, 0, 0);
                    // quadril para o lado do braço da frente + ligeira inclinação; ressalto (desce no cruzamento)
                    p.desloc = new Vector3(0.075f * l, 0, 0);
                    p.raiz = new Vector3(0, 0, -4f * l);
                    p.salto = -0.055f * baixo;
                    // pés: o do lado contrário fica na ponta (joelho à frente, calcanhar no ar); joelhos fletem no ressalto
                    p.pE = new Vector3(-10 - 16 * calcE - 10 * baixo, 0, 3 * calcE);
                    p.cE = new Vector3(22 + 34 * calcE + 16 * baixo, 0, 0);
                    p.pD = new Vector3(-10 - 16 * calcD - 10 * baixo, 0, -3 * calcD);
                    p.cD = new Vector3(22 + 34 * calcD + 16 * baixo, 0, 0);
                    // tronco inclinado para a frente com o "suingue" dos ombros; cabeça acompanha ao contrário
                    p.tr = new Vector3(11 + 5 * baixo, -13 * l, 4 * l);
                    p.cab = new Vector3(5 * baixo - 2, 7 * l, -3 * l);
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

        static float Ruido(float t, float s) { return Mathf.PerlinNoise(t * s, s * 3.1f) - 0.5f; }

        // ------------------------------------------------------------ os 30 emotes exclusivos
        static Pose Exclusivo(int id, float t)
        {
            var p = new Pose();
            float PI = Mathf.PI;
            switch (id)
            {
                case 0: // BAIANO DE GEMA (Paulo): samba, anca a balançar e braços alternados
                {
                    float r = t * 8f;
                    p.raiz = new Vector3(0, 15 * S(t * 4f), 0);
                    p.bE = new Vector3(0, 0, -60 - 40 * Pos(r)); p.bD = new Vector3(0, 0, 60 + 40 * Pos(r + PI));
                    p.aE = new Vector3(0, 0, -40); p.aD = new Vector3(0, 0, 40);
                    p.pE = new Vector3(-20 * Pos(r), 0, 0); p.pD = new Vector3(-20 * Pos(r + PI), 0, 0);
                    p.cE = new Vector3(40 * Pos(r), 0, 0); p.cD = new Vector3(40 * Pos(r + PI), 0, 0);
                    p.cab = new Vector3(0, 0, 8 * S(t * 4f)); p.salto = 0.04f * Abs(r);
                    break;
                }
                case 1: // IPPON (Paulo Judo): vénia e socos
                {
                    float c = t % 2.4f;
                    if (c < 0.7f)
                    {
                        float k = Mathf.SmoothStep(0, 1, Mathf.Sin(c / 0.7f * PI));
                        p.tr = new Vector3(40 * k, 0, 0); p.cab = new Vector3(12 * k, 0, 0);
                        p.bE = new Vector3(0, 0, -8); p.bD = new Vector3(0, 0, 8);
                    }
                    else
                    {
                        float q = Abs((c - 0.7f) * 7f);
                        p.bD = new Vector3(-90 * q, 0, 5); p.aD = new Vector3(-90 * (1 - q), 0, 0);
                        p.bE = new Vector3(-60, 0, -20); p.aE = new Vector3(-100, 0, 0);
                        p.pE = new Vector3(-25, 0, -15); p.pD = new Vector3(15, 0, 15);
                        p.cE = new Vector3(30, 0, 0); p.tr = new Vector3(5, -18 * q, 0); p.salto = -0.05f;
                    }
                    break;
                }
                case 2: // MODO TURBO (Mecha Paulo): a pairar com os propulsores
                    p.salto = 0.32f + 0.05f * S(t * 6f);
                    p.bE = new Vector3(25, 0, -25); p.bD = new Vector3(25, 0, 25);
                    p.aE = new Vector3(0, 0, -15); p.aD = new Vector3(0, 0, 15);
                    p.pE = new Vector3(8, 0, -4); p.pD = new Vector3(8, 0, 4);
                    p.cab = new Vector3(-10 + 5 * S(t * 3f), 10 * S(t * 1.5f), 0);
                    p.raiz = new Vector3(0, 20 * S(t * 1.2f), 4 * S(t * 3f));
                    break;
                case 3: // SUSTO DA 6.ª NOITE (Animatronic): treme e salta para a frente
                {
                    float c = t % 2.5f;
                    float susto = c > 2f ? Mathf.Sin((c - 2f) / 0.5f * PI) : 0f;
                    p.cab = new Vector3(40 * Ruido(t, 17f), 60 * Ruido(t, 13f), 30 * Ruido(t, 11f));
                    p.bE = new Vector3(-100 - 40 * susto, 0, -30); p.bD = new Vector3(-100 - 40 * susto, 0, 30);
                    p.aE = p.aD = new Vector3(-40, 0, 0);
                    p.tr = new Vector3(10 + 25 * susto, 8 * Ruido(t, 9f), 0);
                    p.desloc = new Vector3(0, 0, 0.35f * susto); p.salto = 0.1f * susto;
                    break;
                }
                case 4: // SPRINGLOCK (Golden): movimentos aos solavancos e faíscas
                {
                    float q = Mathf.Floor(t * 4f);
                    float a = Mathf.Sin(q * 12.9898f) * 43758.5453f; a -= Mathf.Floor(a);
                    float b = Mathf.Sin(q * 78.233f) * 12345.678f; b -= Mathf.Floor(b);
                    p.cab = new Vector3(30 * (a - 0.5f), 70 * (b - 0.5f), 25 * (a - 0.5f));
                    p.bE = new Vector3(-80 * a, 0, -20 - 60 * b); p.bD = new Vector3(-80 * b, 0, 20 + 60 * a);
                    p.aE = new Vector3(-60 * b, 0, 0); p.aD = new Vector3(-60 * a, 0, 0);
                    p.tr = new Vector3(15 * (b - 0.5f), 20 * (a - 0.5f), 0);
                    break;
                }
                case 5: // RUGIDO (Dino): inclina-se, bracinhos e rugido para o céu
                {
                    float c = t % 2.2f;
                    float k = c < 0.5f ? c / 0.5f : c < 1.6f ? 1f : 1f - (c - 1.6f) / 0.6f;
                    k = Mathf.SmoothStep(0, 1, k);
                    p.tr = new Vector3(-15 * k, 0, 0); p.cab = new Vector3(-35 * k + 4 * Ruido(t, 30f) * k, 0, 0);
                    p.bE = new Vector3(-80, 0, -10); p.bD = new Vector3(-80, 0, 10);
                    p.aE = new Vector3(-60 - 20 * k, 0, 0); p.aD = new Vector3(-60 - 20 * k, 0, 0);
                    p.pE = new Vector3(-30 * Pos(t * 6f) * (1 - k), 0, -10); p.pD = new Vector3(0, 0, 10);
                    p.salto = 0.02f * k * Abs(t * 30f);
                    break;
                }
                case 6: // LASER DO VISOR (Mecha Dino): varre com a cabeça
                    p.cab = new Vector3(5, 45 * S(t * 1.6f), 0);
                    p.tr = new Vector3(5, 15 * S(t * 1.6f), 0);
                    p.bE = new Vector3(-50, 0, -20); p.bD = new Vector3(-50, 0, 20);
                    p.aE = new Vector3(-70, 0, 0); p.aD = new Vector3(-70, 0, 0);
                    p.pE = new Vector3(0, 0, -10); p.pD = new Vector3(0, 0, 10);
                    break;
                case 7: // DANÇA BHANGRA (Indian Pride): braços no ar, ombros e pontapés
                {
                    float r = t * 7f;
                    p.bE = new Vector3(0, 0, -150 + 15 * S(r)); p.bD = new Vector3(0, 0, 150 - 15 * S(r));
                    p.aE = new Vector3(0, 0, -20); p.aD = new Vector3(0, 0, 20);
                    p.tr = new Vector3(0, 0, 10 * S(r)); p.cab = new Vector3(-5, 0, -10 * S(r));
                    p.pE = new Vector3(-45 * Pos(r * 0.5f), 0, 0); p.cE = new Vector3(70 * Pos(r * 0.5f), 0, 0);
                    p.salto = 0.06f * Abs(r);
                    break;
                }
                case 8: // CONTINÊNCIA DINO (Team Dino Guy): continência e marcha no lugar
                {
                    float r = t * 6f;
                    p.bD = new Vector3(-70, 0, 60); p.aD = new Vector3(-110, 0, 0);
                    p.bE = new Vector3(0, 0, -6);
                    p.pE = new Vector3(-50 * Pos(r), 0, 0); p.pD = new Vector3(-50 * Pos(r + PI), 0, 0);
                    p.cE = new Vector3(60 * Pos(r), 0, 0); p.cD = new Vector3(60 * Pos(r + PI), 0, 0);
                    p.cab = new Vector3(-8, 0, 0); p.salto = 0.03f * Abs(r);
                    break;
                }
                case 9: // PUNHO DE MAGMA (Team Magma Guy): socos para o ar, um de cada vez
                {
                    float r = t * 5f;
                    p.bE = new Vector3(0, 0, -100 - 60 * Pos(r)); p.bD = new Vector3(0, 0, 100 + 60 * Pos(r + PI));
                    p.aE = new Vector3(0, 0, -30 * (1 - Pos(r))); p.aD = new Vector3(0, 0, 30 * (1 - Pos(r + PI)));
                    p.cab = new Vector3(-15, 0, 0); p.salto = 0.08f * Abs(r);
                    break;
                }
                case 10: // ESTILO (Mourão): encostado, ajeita a gola e acena com a cabeça
                    p.raiz = new Vector3(0, -15, 4); p.tr = new Vector3(-8, 10, 0);
                    p.bE = new Vector3(10, 0, -12); p.aE = new Vector3(-25, 0, 0);
                    p.bD = new Vector3(-70, 0, 30 + 5 * S(t * 4f)); p.aD = new Vector3(-125, 0, 0);
                    p.cab = new Vector3(10 * Abs(t * 2.5f), -15, 0);
                    p.pD = new Vector3(0, 0, 15); p.cD = new Vector3(10, 0, 0);
                    break;
                case 11: // HEADBANG (Jhonny B.)
                {
                    float r = t * 9f;
                    p.cab = new Vector3(40 * Abs(r), 0, 0); p.tr = new Vector3(20 * Abs(r), 0, 0);
                    p.bE = new Vector3(-55, 0, -25); p.aE = new Vector3(-25, 0, 0);
                    p.bD = new Vector3(-25, 0, 10); p.aD = new Vector3(-70 + 35 * S(r * 2f), 0, 0);
                    p.pE = new Vector3(0, 0, -15); p.pD = new Vector3(0, 0, 15); p.cE = p.cD = new Vector3(20, 0, 0);
                    break;
                }
                case 12: // AJEITAR O CASACO (Santos): puxa o casaco e aponta
                {
                    float c = t % 2.6f;
                    if (c < 1.3f)
                    {
                        float q = Abs(c * 7f);
                        p.bE = new Vector3(-70, 0, -15); p.bD = new Vector3(-70, 0, 15);
                        p.aE = new Vector3(-110, 0, 0); p.aD = new Vector3(-110, 0, 0);
                        p.tr = new Vector3(-6 * q, 0, 0); p.cab = new Vector3(-10, 0, 0); p.salto = 0.03f * q;
                    }
                    else
                    {
                        p.bD = new Vector3(-90, 0, 0); p.aD = new Vector3(-5, 0, 0);
                        p.bE = new Vector3(10, 0, -30); p.aE = new Vector3(-70, 0, 40);
                        p.cab = new Vector3(-5, 0, 10);
                    }
                    break;
                }
                case 13: // ERUPÇÃO (Magma): agacha e salta com lava
                {
                    float c = t % 2f;
                    float agacha = c < 0.7f ? Mathf.SmoothStep(0, 1, c / 0.7f) : 0f;
                    float salto = c >= 0.7f && c < 1.4f ? Mathf.Sin((c - 0.7f) / 0.7f * PI) : 0f;
                    p.cE = p.cD = new Vector3(70 * agacha, 0, 0); p.pE = p.pD = new Vector3(-40 * agacha, 0, 0);
                    p.tr = new Vector3(25 * agacha - 10 * salto, 0, 0);
                    p.bE = new Vector3(0, 0, -30 - 130 * salto); p.bD = new Vector3(0, 0, 30 + 130 * salto);
                    p.salto = 0.7f * salto - 0.15f * agacha;
                    break;
                }
                case 14: // CTRL+Z (.PNG Guy): vira de lado como uma imagem e "teletransporta-se"
                {
                    float q = Mathf.Floor(t * 1.6f);
                    float x = ((q % 3) - 1) * 0.35f;
                    float fr = t * 1.6f - q;
                    p.raiz = new Vector3(0, fr < 0.25f ? fr / 0.25f * 180f : 180f + Mathf.Min(1f, (fr - 0.25f) / 0.25f) * 180f, 0);
                    p.desloc = new Vector3(x, 0, 0);
                    p.bD = new Vector3(0, 0, 40 + 20 * S(t * 8f));
                    break;
                }
                case 15: // FALTA DE MATERIAL (MJC): mão na anca e dedo a abanar
                    p.bE = new Vector3(10, 0, -35); p.aE = new Vector3(-70, 0, 40);
                    p.bD = new Vector3(-80, 0, 15); p.aD = new Vector3(-60 + 25 * S(t * 12f), 0, 0);
                    p.cab = new Vector3(-5, 14 * S(t * 6f), 0); p.tr = new Vector3(0, 0, -5);
                    break;
                case 16: // MOLHO PICANTE (Francesinha): treme toda e pinga molho
                    p.raiz = new Vector3(0, 0, 10 * S(t * 7f));
                    p.salto = 0.05f * Abs(t * 7f);
                    p.bE = new Vector3(0, 0, -70 - 20 * S(t * 7f)); p.bD = new Vector3(0, 0, 70 + 20 * S(t * 7f));
                    p.cab = new Vector3(0, 0, -6 * S(t * 7f));
                    break;
                case 17: // NUVEM DE MOSCAS (João o Sujo): coça a cabeça
                    p.bD = new Vector3(0, 0, 150); p.aD = new Vector3(0, 0, 90 + 25 * S(t * 16f));
                    p.bE = new Vector3(0, 0, -10); p.cab = new Vector3(10, 0, -12 + 6 * S(t * 8f));
                    p.tr = new Vector3(5, 0, 6); p.raiz = new Vector3(0, 8 * S(t * 2f), 0);
                    break;
                case 18: // PÉ NA TÁBUA (Vicente): volante imaginário e pé a fundo
                    p.bE = new Vector3(-70, 0, -15 + 25 * S(t * 2.5f)); p.bD = new Vector3(-70, 0, 15 + 25 * S(t * 2.5f));
                    p.aE = p.aD = new Vector3(-30, 0, 0);
                    p.tr = new Vector3(-15, 0, -10 * S(t * 2.5f));
                    p.pD = new Vector3(-30 * Pos(t * 10f), 0, 0); p.cD = new Vector3(40 * Pos(t * 10f), 0, 0);
                    p.cab = new Vector3(-10, 0, 8 * S(t * 2.5f));
                    break;
                case 19: // FLEXÕES (Santos Gym)
                {
                    float f = Abs(t * 3f);
                    p.raiz = new Vector3(78, 0, 0);
                    p.salto = 0.12f + 0.12f * f;
                    p.bE = new Vector3(-80, 0, -25); p.bD = new Vector3(-80, 0, 25);
                    p.aE = new Vector3(-50 * (1 - f), 0, 0); p.aD = new Vector3(-50 * (1 - f), 0, 0);
                    p.cab = new Vector3(-50, 0, 0);
                    break;
                }
                case 20: // BRILHO DA CARECA (Hélder): esfrega a careca, que brilha
                    // v0.7.1: a mão fica POR CIMA da careca (antes o braço ia para trás e a mão entrava na cabeça)
                    p.bD = new Vector3(-35, 0, 152); p.aD = new Vector3(-5, 25 * S(t * 10f), 48 + 8 * S(t * 10f));
                    p.bE = new Vector3(10, 0, -35); p.aE = new Vector3(-70, 0, 40);
                    p.cab = new Vector3(8, 10 * S(t * 5f), -8); p.tr = new Vector3(0, 0, 5);
                    break;
                case 21: // LEVITAÇÃO (Espectro)
                    p.salto = 0.45f + 0.12f * S(t * 2f);
                    p.raiz = new Vector3(0, t * 40f % 360f, 0);
                    p.bE = new Vector3(0, 0, -75 + 10 * S(t * 2f)); p.bD = new Vector3(0, 0, 75 - 10 * S(t * 2f));
                    p.aE = new Vector3(0, 0, -20); p.aD = new Vector3(0, 0, 20);
                    p.pE = p.pD = new Vector3(15, 0, 0); p.cE = p.cD = new Vector3(25, 0, 0);
                    p.cab = new Vector3(-15, 0, 0);
                    break;
                case 22: // PASSINHO DO FLUXO (Cria do Rio): joelhos para dentro e para fora
                {
                    float r = t * 10f;
                    p.pE = new Vector3(-15 * Pos(r), 0, -22 * S(r)); p.pD = new Vector3(-15 * Pos(r + PI), 0, 22 * S(r));
                    p.cE = new Vector3(45 * Abs(r), 0, 0); p.cD = new Vector3(45 * Abs(r), 0, 0);
                    p.bE = new Vector3(-30 * S(r), 0, -25); p.bD = new Vector3(30 * S(r), 0, 25);
                    p.aE = p.aD = new Vector3(-60, 0, 0);
                    p.desloc = new Vector3(0.08f * S(t * 2.5f), 0, 0); p.salto = -0.05f * Abs(r);
                    p.tr = new Vector3(10, 12 * S(t * 5f), 0); p.cab = new Vector3(10 * Abs(r), 0, 0);
                    break;
                }
                case 23: // TÁS A OLHAR? (Guna do Porto): encolhe os ombros e avança
                {
                    float k = Abs(t * 2.2f);
                    p.bE = new Vector3(-20, 0, -45 - 15 * k); p.bD = new Vector3(-20, 0, 45 + 15 * k);
                    p.aE = new Vector3(-30, 0, -60); p.aD = new Vector3(-30, 0, 60);
                    p.tr = new Vector3(10 * k, 0, 0); p.cab = new Vector3(-12 * k, 0, 15);
                    p.desloc = new Vector3(0, 0, 0.12f * k);
                    break;
                }
                case 24: // BOLHAS DE SABÃO (João o Limpo): rodopia de braços no ar
                    p.raiz = new Vector3(0, t * 90f % 360f, 0);
                    p.bE = new Vector3(0, 0, -140 + 10 * S(t * 3f)); p.bD = new Vector3(0, 0, 140 - 10 * S(t * 3f));
                    p.aE = new Vector3(0, 0, -30); p.aD = new Vector3(0, 0, 30);
                    p.salto = 0.12f + 0.06f * S(t * 3f); p.cab = new Vector3(-15, 0, 0);
                    break;
                case 25: // POSE DE QUADRO (Mentelisa): mãos cruzadas e sorriso enigmático
                    p.bE = new Vector3(-40, 0, 25); p.aE = new Vector3(-85, 0, 20);
                    p.bD = new Vector3(-40, 0, -25); p.aD = new Vector3(-85, 0, -20);
                    p.cab = new Vector3(3, -12 + 3 * S(t * 0.8f), 5); p.raiz = new Vector3(0, -12, 0);
                    break;
                case 26: // SOPRO AZUL (Dragão): inspira e sopra fogo azul
                {
                    float c = t % 2.4f;
                    float inspira = c < 0.9f ? Mathf.SmoothStep(0, 1, c / 0.9f) : 0f;
                    float sopra = c >= 0.9f && c < 2.1f ? 1f : 0f;
                    p.tr = new Vector3(-20 * inspira + 25 * sopra, 0, 0);
                    p.cab = new Vector3(-25 * inspira + 10 * sopra, 0, 0);
                    p.bE = new Vector3(-30 * inspira, 0, -40); p.bD = new Vector3(-30 * inspira, 0, 40);
                    p.desloc = new Vector3(0, 0, 0.03f * Ruido(t, 25f) * sopra);
                    break;
                }
                case 27: // VOO RASANTE (Gavião): bate as asas
                    p.bE = new Vector3(0, 0, -80 - 45 * S(t * 10f)); p.bD = new Vector3(0, 0, 80 + 45 * S(t * 10f));
                    p.aE = new Vector3(0, 0, -15); p.aD = new Vector3(0, 0, 15);
                    p.tr = new Vector3(25, 0, 0); p.cab = new Vector3(-25, 0, 0);
                    p.pE = p.pD = new Vector3(30, 0, 0); p.salto = 0.25f + 0.1f * S(t * 5f);
                    break;
                case 28: // CROCÂNCIA (Coxinha): abana e larga migalhas
                    p.raiz = new Vector3(0, 0, 15 * S(t * 5f));
                    p.salto = 0.08f * Abs(t * 5f);
                    p.bE = new Vector3(0, 0, -50 - 30 * Pos(t * 10f)); p.bD = new Vector3(0, 0, 50 + 30 * Pos(t * 10f + PI));
                    p.cab = new Vector3(0, 0, -8 * S(t * 5f));
                    break;
                case 29: // CARACÓIS AO VENTO (Paula): atira o cabelo, roda e faz pose
                {
                    float c = t % 3f;
                    float flip = c < 0.5f ? Mathf.Sin(c / 0.5f * PI) : 0f;
                    p.cab = new Vector3(-35 * flip, 25 * flip, 0);
                    p.raiz = new Vector3(0, c >= 0.6f && c < 1.4f ? Mathf.SmoothStep(0, 360, (c - 0.6f) / 0.8f) : 0f, 0);
                    // v0.7.1: mão na cintura POR CIMA da saia (antes a mão atravessava a saia)
                    p.bE = new Vector3(5, 0, -48); p.aE = new Vector3(-95, 0, 50);
                    p.bD = c > 1.4f ? new Vector3(0, 0, 150) : new Vector3(-20, 0, 60);
                    p.aD = c > 1.4f ? new Vector3(0, 0, 40) : new Vector3(-40, 0, 0);
                    p.pD = new Vector3(-10, 0, 10); p.cD = new Vector3(20, 0, 0);
                    break;
                }
            }
            return p;
        }
    }
}
