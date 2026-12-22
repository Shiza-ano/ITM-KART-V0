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
    public partial class ITMEmote : MonoBehaviour
    {
        public const int Total = 15;
        public const int Triste = 99;

        static readonly string[] Nomes =
        {
            "CHEGUEI", "67", "PASSINHO DO JAMAL", "TOP ROCK", "MOINHO",
            "VIRA DO MINHO", "SHUFFLE", "KRUMP", "VOGUE", "BOLA DE ESPELHOS",
            "AMAPIANO", "ONDA ELÉTRICA", "CAPOEIRA", "JERSEY", "GLITCH",
        };

        // emotes exclusivos (maestria nível 4): um por personagem, número 100 + id da personagem
        public const int BaseExclusivo = 100;
        public static int Exclusivo(int piloto) { return BaseExclusivo + piloto; }

        static readonly string[] NomesExclusivos =
        {
            "BAIANO DE GEMA", "IPPON", "MODO TURBO", "SUSTO DA 6.ª NOITE", "SPRINGLOCK",
            "RUGIDO", "LASER DO VISOR", "DANÇA BHANGRA", "DESFILE DINO", "PUNHO DE MAGMA",
            "ESTILO", "HEADBANG", "FIT CHECK", "ERUPÇÃO", "CTRL+Z",
            "FALTA DE MATERIAL", "PICANTE A SÉRIO", "NUVEM DE MOSCAS", "PÉ NA TÁBUA", "TREINO COMPLETO",
            "BRILHO DA CARECA", "LEVITAÇÃO", "PASSINHO DO FLUXO", "TÁS A OLHAR?", "BRILHO TOTAL",
            "POSE DE QUADRO", "SOPRO AZUL", "PICADO", "ACABADA DE FRITAR", "CARACÓIS AO VENTO",
            "AO VIVO", "VOLTA DE HONRA", "AO VIVO", "VOLTA DE HONRA",
        };

        public static string Nome(int i)
        {
            if (i == Triste) return "PAPEL CARTÃO...";
            if (i >= BaseExclusivo && i < BaseExclusivo + TotalExclusivos) return NomeExclusivo(i - BaseExclusivo);
            return i >= 0 && i < Nomes.Length ? Nomes[i] : "?";
        }

        public int emote;
        public float velocidade = 1f;

        ITMRig rig;
        Transform raiz;
        Quaternion qTr, qCab, qBE, qBD, qAE, qAD, qPE, qPD, qCE, qCD, qRaiz;
        Vector3 pos0;
        float t, altura = 1.6f;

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
            // altura da personagem nas unidades do "salto" (para o GLITCH ficar com metade do corpo dentro do chão)
            Bounds b = new Bounds(); bool tem = false;
            foreach (var r in GetComponentsInChildren<Renderer>())
            {
                if (r is ParticleSystemRenderer) continue;
                if (!tem) { b = r.bounds; tem = true; } else b.Encapsulate(r.bounds);
            }
            altura = tem ? b.size.y / Mathf.Max(0.0001f, raiz.lossyScale.y) : 1.6f;
            if (emote >= BaseExclusivo && emote < BaseExclusivo + TotalExclusivos)
                gameObject.AddComponent<ITMEmoteFX>().id = emote - BaseExclusivo;
            MedirCorpo();
        }

        // v0.9p: personagens de corpo largo/fundo (Coxinha, Francesinha, Dino, Dragão...) — as danças comuns metiam os braços
        // dentro do corpo. Mede o tronco (sem braços nem cabeça) e afasta os braços para fora/para a frente só o necessário.
        float abrir, avancar;
        void MedirCorpo()
        {
            abrir = avancar = 0f;
            if (rig == null || rig.plano || rig.bracoD == null || rig.antebracoD == null) return;
            Vector3 omb = raiz.InverseTransformPoint(rig.bracoD.position);
            float ombro = Mathf.Abs(omb.x), compBraco = Vector3.Distance(rig.bracoD.position, rig.antebracoD.position) * 2f / Mathf.Max(0.0001f, raiz.lossyScale.y);
            float yMin = rig.pernaD != null ? raiz.InverseTransformPoint(rig.pernaD.position).y : omb.y - compBraco;
            float meia = 0f, fundo = 0f; var pele = GetComponentInChildren<ITMPersonagens.ITMPele>(); if (pele != null) { meia = pele.meia; fundo = pele.fundo; }
            foreach (var mf in GetComponentsInChildren<MeshFilter>())
            {
                var tr = mf.transform;
                if (mf.sharedMesh == null || Debaixo(tr, rig.bracoE) || Debaixo(tr, rig.bracoD) || Debaixo(tr, rig.cabeca)) continue;
                var bb = mf.sharedMesh.bounds;
                for (int k = 0; k < 8; k++)
                {
                    var c = bb.center + Vector3.Scale(bb.extents, new Vector3((k & 1) == 0 ? -1 : 1, (k & 2) == 0 ? -1 : 1, (k & 4) == 0 ? -1 : 1));
                    var q = raiz.InverseTransformPoint(tr.TransformPoint(c));
                    if (q.y < yMin || q.y > omb.y) continue;
                    meia = Mathf.Max(meia, Mathf.Abs(q.x)); fundo = Mathf.Max(fundo, q.z);
                }
            }
            if (compBraco <= 0.0001f) return;
            // quanto o corpo passa para lá do ombro (em ângulo do braço)
            abrir = Mathf.Clamp(Mathf.Atan2(Mathf.Max(0f, meia - ombro * 0.85f), compBraco) * Mathf.Rad2Deg * 1.4f, 0f, 38f);
            avancar = Mathf.Clamp(Mathf.Atan2(Mathf.Max(0f, fundo - compBraco * 0.35f), compBraco) * Mathf.Rad2Deg * 1.2f, 0f, 30f);
        }

        static bool Debaixo(Transform t, Transform pai) { return pai != null && (t == pai || t.IsChildOf(pai)); }

        public void Recomecar() { t = 0f; }

        static Quaternion Q(Transform o) { return o != null ? o.localRotation : Quaternion.identity; }
        static void Aplicar(Transform o, Quaternion b, Vector3 e) { if (o != null) o.localRotation = b * Quaternion.Euler(e); }

        void Update()
        {
            t += Time.deltaTime * velocidade;
            if (!medido) MedirChao();
            if (AplicarDanca(emote, t)) { SubirAoChao(); return; }   // danças da loja (ITMDancas.cs)
            var p = Calcular(emote, t);
            if (emote == 14)
            {
                int q = Mathf.FloorToInt(t * 18f);
                bool solavanco = Ruido(q, 4) > 0.86f;
                float aos = solavanco ? 0.06f : 0.012f;
                p.salto = -0.5f * altura + altura * aos * Ruido(q, 5);
                p.desloc = new Vector3(Ruido(q, 6), 0, Ruido(q, 7)) * (altura * aos);
            }
            if (emote != 14 && (abrir > 0f || avancar > 0f))
            {
                // braços para fora (Z: esquerdo negativo, direito positivo) e, quando estão à frente do corpo, mais para a frente
                p.bE.z -= abrir; p.bD.z += abrir;
                if (p.bE.x < -15f) p.bE.x -= avancar;
                if (p.bD.x < -15f) p.bD.x -= avancar;
            }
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
            if (emote != 14 && emote != Triste) SubirAoChao();
        }

        // V2.1r MACARENA: 8 tempos de 0,42 s — braço direito à frente, o esquerdo, os dois a cruzar, mãos atrás da cabeça
        // (2 tempos), mãos na anca a abanar (2 tempos) e no fim um saltinho; as ancas abanam o tempo todo.
        static readonly Vector3[] MacD = { new Vector3(-90, 0, 0), new Vector3(-90, 0, 0), new Vector3(-95, 0, -20), new Vector3(-80, 0, -30), new Vector3(0, 0, 150), new Vector3(0, 0, 150), new Vector3(10, 0, 35), new Vector3(10, 0, 35) };
        static readonly Vector3[] MacDa = { Vector3.zero, Vector3.zero, Vector3.zero, new Vector3(0, 0, 60), new Vector3(0, 0, 110), new Vector3(0, 0, 110), new Vector3(-70, 0, -40), new Vector3(-70, 0, -40) };
        static readonly Vector3[] MacE = { new Vector3(10, 0, -8), new Vector3(-90, 0, 0), new Vector3(-95, 0, 20), new Vector3(-80, 0, 30), new Vector3(10, 0, -8), new Vector3(0, 0, -150), new Vector3(10, 0, -8), new Vector3(10, 0, -35) };
        static readonly Vector3[] MacEa = { Vector3.zero, Vector3.zero, Vector3.zero, new Vector3(0, 0, -60), Vector3.zero, new Vector3(0, 0, -110), Vector3.zero, new Vector3(-70, 0, 40) };
        static Pose Macarena(float t)
        {
            const float Tempo = 0.42f;
            float x = t / Tempo; int i = Mathf.FloorToInt(x) % 8, a = (i + 7) % 8;
            float u = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((x - Mathf.Floor(x)) / 0.35f));
            var p = new Pose();
            p.bD = Vector3.Lerp(MacD[a], MacD[i], u); p.aD = Vector3.Lerp(MacDa[a], MacDa[i], u);
            p.bE = Vector3.Lerp(MacE[a], MacE[i], u); p.aE = Vector3.Lerp(MacEa[a], MacEa[i], u);
            float anca = S(t * Mathf.PI / Tempo);
            p.tr = new Vector3(0, 6 * anca, 7 * anca);
            p.cab = new Vector3(-4, -6 * anca, -5 * anca);
            p.pE = new Vector3(-8 * Mathf.Max(0f, anca), 0, 0); p.pD = new Vector3(-8 * Mathf.Max(0f, -anca), 0, 0);
            if (i == 7) p.salto = Mathf.Sin(u * Mathf.PI) * 0.12f;
            return p;
        }

        static float S(float x) { return Mathf.Sin(x); }
        static float Ruido(int q, int canal) { float v = Mathf.Sin(q * 12.9898f + canal * 78.233f) * 43758.5453f; return (v - Mathf.Floor(v)) * 2f - 1f; }
        static float Pos(float x) { return Mathf.Max(0f, Mathf.Sin(x)); }
        static float Abs(float x) { return Mathf.Abs(Mathf.Sin(x)); }

        // v0.9o PASSINHO DO JAMAL (visto no vídeo do "Sintoniza"): passos de joelho a subir e cruzar para dentro, com a
        // contagem 1-2-121 · 2-1-212 (dois passos de um tempo e um triplo rápido de meio tempo cada), a ~84 BPM.
        // pe: +1 sobe o pé ESQUERDO · -1 sobe o DIREITO; dur em tempos.
        static readonly float[] PesJamal = { -1f, 1f, -1f, 1f, -1f, 1f, -1f, 1f, -1f, 1f };
        static readonly float[] DurJamal = { 1f, 1f, 0.5f, 0.5f, 1f, 1f, 1f, 0.5f, 0.5f, 1f };
        // devolve o pé do passo atual, o anterior e a fase (0..1) dentro do passo
        static void PassoJamal(float t, out float pe, out float antes, out float u, out float dur)
        {
            const float B = 60f / 84f;   // v0.9o: mais lento (era 140, depois 108 BPM)
            float ciclo = 0f; foreach (var d in DurJamal) ciclo += d * B;
            float x = t % ciclo;
            int n = PesJamal.Length;
            for (int i = 0; i < n; i++)
            {
                float d = DurJamal[i] * B;
                if (x < d || i == n - 1)
                {
                    pe = PesJamal[i]; antes = PesJamal[(i + n - 1) % n]; u = Mathf.Clamp01(x / d); dur = DurJamal[i];
                    return;
                }
                x -= d;
            }
            pe = 1f; antes = -1f; u = 0f; dur = 1f;
        }

        static Pose Calcular(int e, float t)
        {
            if (e >= BaseExclusivo && e < BaseExclusivo + TotalExclusivos) return e - BaseExclusivo >= PrimeiroRK ? ExclusivoRK(e - BaseExclusivo, t) : Exclusivo(e - BaseExclusivo, t);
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

                case 2: // PASSINHO DO JAMAL (v0.9o, como no vídeo) — ver PassoJamal
                {           // Joelhos fletidos; em cada passo o pé livre SOBE e cruza para dentro e o corpo dá um ressalto;
                            // tronco inclinado a rodar para o lado do pé que sobe. Braços: quando sobe o pé direito a mão
                            // direita vem ao peito/queixo (cotovelo para fora) e a esquerda fica em baixo a balançar para
                            // trás; no passo seguinte troca. Nos passos rápidos (o "121") tudo é mais curto e mais baixo.
                    float pe, antes, u, dur;
                    PassoJamal(t, out pe, out antes, out u, out dur);
                    float forca = dur < 0.75f ? 0.7f : 1f;
                    float sob = Mathf.Sin(u * Mathf.PI) * forca;                 // o joelho sobe e desce dentro do passo
                    float le = pe > 0 ? sob : 0f, ld = pe < 0 ? sob : 0f;
                    float res = 1f - Mathf.Abs(Mathf.Cos(u * Mathf.PI));         // 0 no apoio (início/fim), 1 a meio
                    float lado = Mathf.Lerp(antes, pe, Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(u * 2.2f)));
                    // pernas: a que sobe dobra o joelho e cruza para dentro; a de apoio fica fletida
                    p.pE = new Vector3(-48 * le - 12, 0, 16 * le);
                    p.pD = new Vector3(-48 * ld - 12, 0, -16 * ld);
                    p.cE = new Vector3(82 * le + 26, 0, 0);
                    p.cD = new Vector3(82 * ld + 26, 0, 0);
                    p.salto = -0.05f + 0.035f * res;                             // em baixo no apoio, sobe com o joelho
                    p.desloc = new Vector3(0.045f * lado, 0, 0);
                    p.tr = new Vector3(12 - 3 * res, 13 * lado, 5 * lado);
                    p.cab = new Vector3(4 * res - 3, -8 * lado, -3 * lado);
                    float sobe = Mathf.SmoothStep(0f, 1f, 0.5f - 0.5f * lado);   // 1 = mão direita no peito/queixo
                    float flick = 10 * Mathf.Sin(u * Mathf.PI * 2f);               // pulso solto
                    p.bD = new Vector3(Mathf.Lerp(-18, -74, sobe), Mathf.Lerp(-34, -16, sobe), Mathf.Lerp(8, 40, sobe));
                    p.aD = new Vector3(Mathf.Lerp(-70, -134, sobe) + flick, 0, 0);
                    p.bE = new Vector3(Mathf.Lerp(-74, -18, sobe), Mathf.Lerp(16, 34, sobe), Mathf.Lerp(-40, -8, sobe));
                    p.aE = new Vector3(Mathf.Lerp(-134, -70, sobe) - flick, 0, 0);
                    break;
                }

                case 3: return Moonwalk(t);          // v0.9x: MOONWALK (era SALTINHOS)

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

                case 5: return Macarena(t);          // V2.1r: MACARENA (era PUNHO NO AR, muito parecido com o ACENAR)

                case 6: return RunningMan(t);        // v0.9x: RUNNING MAN (era DANÇA DO KART)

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

                case 8: return Floss(t);             // v0.9x: FLOSS (era PALMAS)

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

                case 12: return Bateria(t);          // v0.9x: BATERIA NO AR (era GUITARRA NO AR)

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

                case 14: // GLITCH (v0.9o): T-POSE meio enterrado no chão, a tremer aos solavancos como um bug do jogo
                {           // (a descida para dentro do chão e os saltos de posição fazem-se no Update: precisam da altura)
                    int q = Mathf.FloorToInt(t * 18f);                              // muda de "frame" 18 vezes por segundo
                    float r1 = Ruido(q, 1), r2 = Ruido(q, 2), r3 = Ruido(q, 3);
                    bool solavanco = Ruido(q, 4) > 0.86f;                            // de vez em quando um tremor maior
                    float k = solavanco ? 3f : 1f;
                    p.bE = new Vector3(4 * r1 * k, 0, -90 + 5 * r2 * k);
                    p.bD = new Vector3(-4 * r2 * k, 0, 90 + 5 * r3 * k);
                    p.tr = new Vector3(2 * r3 * k, 3 * r1 * k, 2 * r2 * k);
                    p.cab = new Vector3(5 * r2 * k, (solavanco ? 40f : 6f) * r3, 4 * r1 * k);
                    p.raiz = new Vector3(0, (solavanco ? 25f : 3f) * r1, 1.5f * r2 * k);
                    break;
                }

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

        // v0.9u: emotes "com história" (várias fases) — cada fase é uma pose; na entrada de cada fase há uma transição
        // suave de 0,25 s a partir do fim da fase anterior (antes as poses saltavam de uma para a outra)
        static Pose Mistura(Pose a, Pose b, float k)
        {
            var p = new Pose();
            p.tr = Vector3.Lerp(a.tr, b.tr, k); p.cab = Vector3.Lerp(a.cab, b.cab, k);
            p.bE = Vector3.Lerp(a.bE, b.bE, k); p.bD = Vector3.Lerp(a.bD, b.bD, k);
            p.aE = Vector3.Lerp(a.aE, b.aE, k); p.aD = Vector3.Lerp(a.aD, b.aD, k);
            p.pE = Vector3.Lerp(a.pE, b.pE, k); p.pD = Vector3.Lerp(a.pD, b.pD, k);
            p.cE = Vector3.Lerp(a.cE, b.cE, k); p.cD = Vector3.Lerp(a.cD, b.cD, k);
            p.raiz = Vector3.Lerp(a.raiz, b.raiz, k); p.salto = Mathf.Lerp(a.salto, b.salto, k);
            p.desloc = Vector3.Lerp(a.desloc, b.desloc, k);
            return p;
        }

        static Pose Fases(float t, float[] fim, System.Func<int, float, Pose> fase, float trans = 0.25f)
        {
            int n = fim.Length;
            float c = t % fim[n - 1];
            int i = 0; while (i < n - 1 && c >= fim[i]) i++;
            float ini = i == 0 ? 0f : fim[i - 1], u = c - ini;
            var p = fase(i, u);
            if (u < trans)
            {
                int j = (i + n - 1) % n; float iniJ = j == 0 ? 0f : fim[j - 1];
                p = Mistura(fase(j, fim[j] - iniJ), p, Mathf.SmoothStep(0f, 1f, u / trans));
            }
            return p;
        }

        static readonly float[] FimDino = { 1.8f, 2.8f, 4.6f }, FimPunho = { 1.3f, 1.8f, 3.2f, 4.4f },
            FimErupcao = { 1.0f, 1.5f, 2.3f, 2.9f, 4.2f }, FimMJC = { 1.2f, 2.4f, 3.6f, 4.8f }, FimSujo = { 1.4f, 2.4f, 3.6f, 4.8f };

        static void BracosCruzados(ref Pose p)
        {
            p.bE = new Vector3(-45, 0, 28); p.aE = new Vector3(-105, 0, 25);
            p.bD = new Vector3(-45, 0, -28); p.aD = new Vector3(-105, 0, -25);
        }

        // DESFILE DINO (Team Dino Guy): marcha com a bandeira da equipa no ar, continência e rugido de T-rex com bracinhos
        static Pose DesfileDino(int f, float u)
        {
            var p = new Pose(); float PI = Mathf.PI;
            if (f == 0)
            {
                float r = u * 6f;
                p.bE = new Vector3(0, 0, -160); p.aE = new Vector3(0, 0, -10);
                p.bD = new Vector3(-35 * S(r), 0, 6); p.aD = new Vector3(-25, 0, 0);
                p.pE = new Vector3(-55 * Pos(r), 0, 0); p.pD = new Vector3(-55 * Pos(r + PI), 0, 0);
                p.cE = new Vector3(65 * Pos(r), 0, 0); p.cD = new Vector3(65 * Pos(r + PI), 0, 0);
                p.tr = new Vector3(0, 6 * S(r), 0); p.cab = new Vector3(-6, 0, 0); p.salto = 0.03f * Abs(r);
            }
            else if (f == 1)
            {
                p.bD = new Vector3(-70, 0, 60); p.aD = new Vector3(-110, 0, 0);
                p.bE = new Vector3(-10, 0, -15); p.aE = new Vector3(-100, 0, 0);
                p.cab = new Vector3(-12, 0, 0); p.tr = new Vector3(-4, 0, 0);
            }
            else
            {
                float r = u * 7f, ruge = Mathf.Clamp01((u - 0.3f) / 0.2f) * Mathf.Clamp01((1.5f - u) / 0.2f);
                p.bE = new Vector3(-75, 0, -12); p.bD = new Vector3(-75, 0, 12);
                p.aE = new Vector3(-95 + 15 * S(u * 14f), 0, 0); p.aD = new Vector3(-95 + 15 * S(u * 14f + 1f), 0, 0);
                p.pE = new Vector3(-20 - 25 * Pos(r), 0, -8); p.pD = new Vector3(-20 - 25 * Pos(r + PI), 0, 8);
                p.cE = new Vector3(35 + 30 * Pos(r), 0, 0); p.cD = new Vector3(35 + 30 * Pos(r + PI), 0, 0);
                p.tr = new Vector3(10 - 30 * ruge, 0, 0); p.cab = new Vector3(-45 * ruge + 6 * Ruido(u, 30f) * ruge, 0, 0);
                p.salto = -0.06f;
            }
            return p;
        }

        // PUNHO DE MAGMA (Team Magma Guy): carrega o punho em lava, esmurra o chão (onda de lava), bíceps duplo e punho no ar
        static Pose PunhoMagma(int f, float u)
        {
            var p = new Pose();
            if (f == 0)
            {
                float k = Mathf.SmoothStep(0, 1, u / 1.3f);
                p.bD = new Vector3(30 * k, 0, 20); p.aD = new Vector3(-120 * k, 0, 0);
                p.bE = new Vector3(-60, 0, -20); p.aE = new Vector3(-90, 0, 0);
                p.cE = p.cD = new Vector3(40 * k, 0, 0); p.pE = p.pD = new Vector3(-25 * k, 0, 0);
                p.tr = new Vector3(15 * k, -25 * k, 0); p.salto = -0.08f * k;
                p.raiz = new Vector3(0, 0, 2.5f * Ruido(u, 40f) * k * 2f);
            }
            else if (f == 1)
            {
                float v = Mathf.SmoothStep(0, 1, Mathf.Clamp01(u / 0.2f));
                p.bD = new Vector3(-60 * v, 0, 10); p.aD = new Vector3(-20 * (1 - v), 0, 0);
                p.bE = new Vector3(20, 0, -40); p.aE = new Vector3(-40, 0, 0);
                p.tr = new Vector3(45 * v, 0, 0); p.cE = p.cD = new Vector3(70 * v, 0, 0); p.pE = p.pD = new Vector3(-50 * v, 0, 0);
                p.salto = -0.25f * v; p.cab = new Vector3(-15 * v, 0, 0);
            }
            else if (f == 2)
            {
                float b = 8 * S(u * 10f);
                p.bE = new Vector3(0, 0, -90); p.aE = new Vector3(0, 0, -80 - b);
                p.bD = new Vector3(0, 0, 90); p.aD = new Vector3(0, 0, 80 + b);
                p.tr = new Vector3(-6, 0, 0); p.cab = new Vector3(-10, 0, 0); p.salto = 0.02f * Abs(u * 10f);
                p.pE = new Vector3(0, 0, -12); p.pD = new Vector3(0, 0, 12);
            }
            else
            {
                p.bD = new Vector3(0, 0, 165); p.aD = new Vector3(0, 0, 10);
                p.bE = new Vector3(10, 0, -35); p.aE = new Vector3(-70, 0, 40);
                p.cab = new Vector3(-12, 10, 0); p.salto = 0.05f * Abs(u * 6f);
            }
            return p;
        }

        // ERUPÇÃO (Magma): o chão treme e racha, agacha, sai disparado num géiser de lava, aterra em pose de herói e cruza os braços
        static Pose Erupcao(int f, float u)
        {
            var p = new Pose();
            switch (f)
            {
                case 0:
                    p.pE = new Vector3(0, 0, -12); p.pD = new Vector3(0, 0, 12);
                    p.bE = new Vector3(0, 0, -35); p.bD = new Vector3(0, 0, 35);
                    p.raiz = new Vector3(4 * Ruido(u, 35f), 0, 6 * Ruido(u, 41f)); p.cab = new Vector3(18, 0, 0);
                    break;
                case 1:
                {
                    float k = Mathf.SmoothStep(0, 1, u / 0.5f);
                    p.cE = p.cD = new Vector3(80 * k, 0, 0); p.pE = p.pD = new Vector3(-50 * k, 0, 0);
                    p.tr = new Vector3(30 * k, 0, 0); p.bE = new Vector3(30 * k, 0, -20); p.bD = new Vector3(30 * k, 0, 20);
                    p.salto = -0.2f * k; p.cab = new Vector3(-10 * k, 0, 0);
                    break;
                }
                case 2:
                {
                    float s = Mathf.Sin(Mathf.Clamp01(u / 0.8f) * Mathf.PI);
                    p.salto = 1.1f * s; p.bE = new Vector3(0, 0, -150); p.bD = new Vector3(0, 0, 150);
                    p.cE = p.cD = new Vector3(50 * s, 0, 0); p.pE = p.pD = new Vector3(-30 * s, 0, 0);
                    p.raiz = new Vector3(0, 360f * Mathf.SmoothStep(0, 1, u / 0.8f), 0); p.cab = new Vector3(-15, 0, 0);
                    break;
                }
                case 3:
                    p.pE = new Vector3(-70, 0, 0); p.cE = new Vector3(100, 0, 0);
                    p.pD = new Vector3(15, 0, 0); p.cD = new Vector3(105, 0, 0);
                    p.bD = new Vector3(-50, 0, 10); p.aD = Vector3.zero;
                    p.bE = new Vector3(40, 0, -40); p.aE = new Vector3(-20, 0, 0);
                    p.tr = new Vector3(35, 0, 0); p.cab = new Vector3(-25, 0, 0); p.salto = -0.35f;
                    break;
                default:
                    BracosCruzados(ref p);
                    p.cab = new Vector3(-8, 10 * S(u * 1.5f), 0); p.raiz = new Vector3(0, -15, 0); p.tr = new Vector3(-4, 0, 0);
                    p.pE = new Vector3(0, 0, -8); p.pD = new Vector3(0, 0, 8);
                    break;
            }
            return p;
        }

        // FALTA DE MATERIAL (MJC): consulta a prancheta, olha para ti e aponta a abanar a cabeça, escreve a falta (carimbo vermelho)
        // e fica de braços cruzados a bater o pé
        static Pose FaltaMaterial(int f, float u)
        {
            var p = new Pose();
            switch (f)
            {
                case 0:
                    p.bE = new Vector3(-55, 0, -15); p.aE = new Vector3(-75, 0, 15);
                    p.bD = new Vector3(-30, 0, 10); p.aD = new Vector3(-70, 0, 0);
                    p.cab = new Vector3(25 + 4 * S(u * 3f), 0, 0);
                    break;
                case 1:
                    p.bD = new Vector3(-85, 0, 10); p.aD = new Vector3(-5, 0, 0);
                    p.bE = new Vector3(-35, 0, -10); p.aE = new Vector3(-80, 0, 10);
                    p.cab = new Vector3(-5, 18 * S(u * 7f), 0); p.tr = new Vector3(-3, 0, 0);
                    break;
                case 2:
                    p.bE = new Vector3(-55, 0, -15); p.aE = new Vector3(-75, 0, 15);
                    p.bD = new Vector3(-45, 0, -5); p.aD = new Vector3(-95 + 10 * S(u * 25f), 12 * S(u * 18f), 0);
                    p.cab = new Vector3(25, 0, 0);
                    break;
                default:
                    BracosCruzados(ref p);
                    p.pD = new Vector3(-15 * Pos(u * 12f), 0, 8); p.cD = new Vector3(15 * Pos(u * 12f), 0, 0);
                    p.cab = new Vector3(-5, 0, 6 * S(u * 2f)); p.raiz = new Vector3(0, -10, 0);
                    break;
            }
            return p;
        }

        // NUVEM DE MOSCAS (João o Sujo): coça a cabeça, cheira o sovaco (e recua), enxota as moscas aos pulos e encolhe os ombros
        static Pose NuvemMoscas(int f, float u)
        {
            var p = new Pose();
            switch (f)
            {
                case 0:
                    p.bD = new Vector3(0, 0, 150); p.aD = new Vector3(0, 0, 90 + 25 * S(u * 16f));
                    p.bE = new Vector3(0, 0, -10); p.cab = new Vector3(10, 0, -12 + 6 * S(u * 8f));
                    p.tr = new Vector3(5, 0, 6); p.raiz = new Vector3(0, 8 * S(u * 2f), 0);
                    break;
                case 1:
                {
                    float recua = Mathf.SmoothStep(0, 1, (u - 0.6f) / 0.2f);
                    p.bE = new Vector3(0, 0, -150); p.aE = new Vector3(0, 0, -60);
                    p.bD = new Vector3(0, 0, 10);
                    p.cab = Vector3.Lerp(new Vector3(25, -40, -15), new Vector3(-20, 15, 5), recua);
                    p.tr = Vector3.Lerp(new Vector3(0, -10, -10), new Vector3(-12, 0, 0), recua);
                    p.desloc = new Vector3(0, 0, -0.08f * recua);
                    break;
                }
                case 2:
                {
                    float r = u * 14f;
                    p.bE = new Vector3(-60 + 50 * S(r), 0, -40); p.bD = new Vector3(-60 + 50 * S(r + Mathf.PI), 0, 40);
                    p.aE = p.aD = new Vector3(-40, 0, 0);
                    p.cab = new Vector3(0, 25 * S(u * 9f), 0); p.salto = 0.05f * Abs(r);
                    break;
                }
                default:
                    p.bE = new Vector3(5, 0, -25); p.aE = new Vector3(-85, 0, -30);
                    p.bD = new Vector3(5, 0, 25); p.aD = new Vector3(-85, 0, 30);
                    p.cab = new Vector3(0, 0, 12); p.salto = 0.03f * Pos(u * 4f);
                    break;
            }
            return p;
        }

        // ------------------------------------------------------------ os 30 emotes exclusivos
        static Pose Exclusivo(int id, float t)
        {
            var p = new Pose();
            float PI = Mathf.PI;
            switch (id)
            {
                case 0: return BaianoDeGema(t);   // v0.9x refeito
                case 1: return Ippon(t);   // v0.9x refeito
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
                case 4: return Springlock(t);   // v0.9x refeito
                case 5: return RugidoDino(t);   // v0.9x refeito
                case 6: return MechaDino(t);   // v0.9x refeito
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
                case 8: return Fases(t, FimDino, DesfileDino);      // v0.9u remodelado
                case 9: return Fases(t, FimPunho, PunhoMagma);      // v0.9u remodelado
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
                case 12: return FitCheck(t);   // v0.9x refeito
                case 13: return Fases(t, FimErupcao, Erupcao);      // v0.9u remodelado
                case 14: return CtrlZ(t);   // v0.9x refeito
                case 15: return Fases(t, FimMJC, FaltaMaterial);     // v0.9u remodelado
                case 16: // PICANTE A SÉRIO (Francesinha, v0.9r): trinca uma malagueta gigante, fica a fumegar e cospe fogo aos pulos
                {
                    float c = t % 4.6f;
                    if (c < 1.2f)
                    {   // leva a malagueta à boca e trinca (3 dentadas)
                        float d = Pos(c * 16f);
                        p.bD = new Vector3(-70, 0, 28); p.aD = new Vector3(-105 + 12 * d, 0, 0);
                        p.bE = new Vector3(0, 0, -25); p.aE = new Vector3(-30, 0, 0);
                        p.cab = new Vector3(6 * d, -6, 0); p.tr = new Vector3(4, 0, 0);
                    }
                    else if (c < 1.8f)
                    {   // "...espera" — fica rígida, a tremer, braços abertos
                        float u = (c - 1.2f) / 0.6f;
                        p.bE = new Vector3(0, 0, -40 - 45 * u); p.bD = new Vector3(0, 0, 40 + 45 * u);
                        p.raiz = new Vector3(0, 0, 3 * Ruido(t, 40f)); p.cab = new Vector3(-10 * u, 0, 0);
                        p.salto = 0.02f * u;
                    }
                    else if (c < 4.0f)
                    {   // FOGO! cospe fogo, abana a boca com a mão e salta de um pé para o outro
                        float r = (c - 1.8f) * 9f;
                        p.tr = new Vector3(18, 0, 6 * S(r * 0.5f)); p.cab = new Vector3(-8, 12 * S(r * 0.3f), 0);
                        p.bE = new Vector3(-85, 0, -25); p.aE = new Vector3(-70 + 35 * S(r * 2.2f), 0, 0);
                        p.bD = new Vector3(20, 0, 70 + 25 * S(r)); p.aD = new Vector3(0, 0, 30);
                        p.pE = new Vector3(-35 * Pos(r), 0, 0); p.pD = new Vector3(-35 * Pos(r + PI), 0, 0);
                        p.cE = new Vector3(60 * Pos(r), 0, 0); p.cD = new Vector3(60 * Pos(r + PI), 0, 0);
                        p.salto = 0.12f * Abs(r);
                    }
                    else
                    {   // recompõe-se: polegar para cima
                        p.bD = new Vector3(-50, 0, 35); p.aD = new Vector3(-80, 0, 0);
                        p.bE = new Vector3(5, 0, -45); p.aE = new Vector3(-95, 0, 50);
                        p.cab = new Vector3(-5, -10, 8);
                    }
                    break;
                }
                case 17: return Fases(t, FimSujo, NuvemMoscas);     // v0.9u remodelado
                case 18: // PÉ NA TÁBUA (Vicente): volante imaginário e pé a fundo
                    p.bE = new Vector3(-70, 0, -15 + 25 * S(t * 2.5f)); p.bD = new Vector3(-70, 0, 15 + 25 * S(t * 2.5f));
                    p.aE = p.aD = new Vector3(-30, 0, 0);
                    p.tr = new Vector3(-15, 0, -10 * S(t * 2.5f));
                    p.pD = new Vector3(-30 * Pos(t * 10f), 0, 0); p.cD = new Vector3(40 * Pos(t * 10f), 0, 0);
                    p.cab = new Vector3(-10, 0, 8 * S(t * 2.5f));
                    break;
                case 19: return TreinoGym(t);   // v0.9x refeito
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
                case 24: // BRILHO TOTAL (João o Limpo, v0.9r): esfrega o ar com a esponja, fica dentro de uma bolha gigante que
                         // flutua e rebenta, e acaba com um "TING" de dentes a brilhar
                {
                    float c = t % 4.8f;
                    if (c < 2.0f)
                    {   // a polir: a mão faz círculos à frente, a outra na anca
                        float w = c * 11f;
                        p.bD = new Vector3(-70 + 22 * Mathf.Cos(w), 0, 22 + 22 * Mathf.Sin(w)); p.aD = new Vector3(-35, 0, 0);
                        p.bE = new Vector3(5, 0, -45); p.aE = new Vector3(-95, 0, 50);
                        p.tr = new Vector3(8, 0, 4 * Mathf.Sin(w)); p.cab = new Vector3(5, 0, 6 * Mathf.Sin(w));
                    }
                    else if (c < 3.3f)
                    {   // dentro da bolha: flutua e roda devagar, braços abertos
                        float u = Mathf.SmoothStep(0, 1, (c - 2.0f) / 1.3f);
                        p.salto = 0.35f * u + 0.03f * S(t * 4f); p.raiz = new Vector3(0, 120f * u, 6 * S(t * 3f));
                        p.bE = new Vector3(0, 0, -110); p.bD = new Vector3(0, 0, 110); p.aE = new Vector3(0, 0, -25); p.aD = new Vector3(0, 0, 25);
                        p.pE = new Vector3(15, 0, 0); p.pD = new Vector3(-10, 0, 0); p.cE = new Vector3(40, 0, 0); p.cD = new Vector3(30, 0, 0);
                        p.cab = new Vector3(-10, 0, 0);
                    }
                    else if (c < 3.6f)
                    {   // POP! cai
                        float u = (c - 3.3f) / 0.3f;
                        p.salto = 0.35f * (1 - u * u); p.raiz = new Vector3(0, 120, 0);
                        p.bE = new Vector3(0, 0, -150); p.bD = new Vector3(0, 0, 150);
                    }
                    else
                    {   // pose: polegar para cima e sorriso a brilhar
                        float u = Mathf.SmoothStep(0, 1, (c - 3.6f) / 0.3f);
                        p.raiz = new Vector3(0, 120 + 240 * u, 0);
                        p.bD = new Vector3(-55, 0, 40); p.aD = new Vector3(-95, 0, 0);
                        p.bE = new Vector3(5, 0, -45); p.aE = new Vector3(-95, 0, 50);
                        p.cab = new Vector3(-6, -14, 10); p.tr = new Vector3(-4, 0, -4);
                    }
                    break;
                }
                case 25: // POSE DE QUADRO (Mentelisa): mãos cruzadas e sorriso enigmático
                    p.bE = new Vector3(-40, 0, 25); p.aE = new Vector3(-85, 0, 20);
                    p.bD = new Vector3(-40, 0, -25); p.aD = new Vector3(-85, 0, -20);
                    p.cab = new Vector3(3, -12 + 3 * S(t * 0.8f), 5); p.raiz = new Vector3(0, -12, 0);
                    break;
                case 26: return SoproAzul(t);   // v0.9x refeito
                case 27: // PICADO (Gavião, v0.9r): sobe a bater as asas, plana lá em cima, mergulha em picado e aterra
                         // de joelho no chão como um super-herói (onda de choque)
                {
                    float c = t % 4.6f;
                    if (c < 1.6f)
                    {   // sobe a bater as asas
                        float u = Mathf.SmoothStep(0, 1, c / 1.6f);
                        p.bE = new Vector3(0, 0, -80 - 50 * S(t * 11f)); p.bD = new Vector3(0, 0, 80 + 50 * S(t * 11f));
                        p.aE = new Vector3(0, 0, -15); p.aD = new Vector3(0, 0, 15);
                        p.tr = new Vector3(10, 0, 0); p.pE = p.pD = new Vector3(20, 0, 0); p.cE = p.cD = new Vector3(35, 0, 0);
                        p.salto = 0.95f * u;
                    }
                    else if (c < 2.2f)
                    {   // plana lá em cima, asas abertas, olha para baixo
                        p.bE = new Vector3(0, 0, -95 - 8 * S(t * 4f)); p.bD = new Vector3(0, 0, 95 + 8 * S(t * 4f));
                        p.tr = new Vector3(20, 0, 0); p.cab = new Vector3(25, 0, 0);
                        p.pE = p.pD = new Vector3(30, 0, 0); p.cE = p.cD = new Vector3(40, 0, 0);
                        p.salto = 0.95f + 0.05f * S(t * 4f);
                    }
                    else if (c < 2.65f)
                    {   // PICADO: asas para trás, corpo à frente, desce a pique
                        float u = (c - 2.2f) / 0.45f;
                        p.raiz = new Vector3(55 * Mathf.Sin(u * PI), 0, 0);
                        p.bE = new Vector3(45, 0, -25); p.bD = new Vector3(45, 0, 25);
                        p.pE = p.pD = new Vector3(25, 0, 0); p.cab = new Vector3(-30, 0, 0);
                        p.salto = 0.95f * (1 - u * u); p.desloc = new Vector3(0, 0, 0.35f * Mathf.Sin(u * PI));
                    }
                    else
                    {   // aterragem de super-herói: joelho no chão, punho no chão, asa esquerda aberta, levanta a cabeça
                        float u = Mathf.SmoothStep(0, 1, (c - 2.65f) / 1.6f);
                        p.pE = new Vector3(-95, 0, -8); p.cE = new Vector3(100, 0, 0);
                        p.pD = new Vector3(-10, 0, 8); p.cD = new Vector3(110, 0, 0);
                        p.bD = new Vector3(-40, 0, 12); p.aD = new Vector3(-10, 0, 0);
                        p.bE = new Vector3(20, 0, -100); p.aE = new Vector3(0, 0, -15);
                        p.tr = new Vector3(30 - 22 * u, 0, 0); p.cab = new Vector3(20 - 40 * u, 0, 0);
                        p.salto = -0.38f + 0.04f * u;
                    }
                    break;
                }
                case 28: // ACABADA DE FRITAR (Coxinha, v0.9r): salta para uma frigideira, frita aos saltinhos ("está quente!"),
                         // salta lá de dentro a rodopiar e cai dourada, a largar migalhas
                {
                    float c = t % 4.4f;
                    if (c < 0.5f)
                    {   // salta para a frigideira
                        float u = c / 0.5f;
                        p.salto = Mathf.Sin(u * PI) * 0.35f; p.bE = new Vector3(0, 0, -130); p.bD = new Vector3(0, 0, 130);
                        p.pE = p.pD = new Vector3(-30, 0, 0); p.cE = p.cD = new Vector3(60, 0, 0);
                    }
                    else if (c < 2.6f)
                    {   // a fritar: saltinhos rápidos de pé para pé e braços a abanar
                        float r = (c - 0.5f) * 14f;
                        p.raiz = new Vector3(0, 10 * S(r * 0.25f), 12 * S(r * 0.5f));
                        p.pE = new Vector3(-30 * Pos(r), 0, 0); p.pD = new Vector3(-30 * Pos(r + PI), 0, 0);
                        p.cE = new Vector3(55 * Pos(r), 0, 0); p.cD = new Vector3(55 * Pos(r + PI), 0, 0);
                        p.bE = new Vector3(0, 0, -100 - 40 * S(r)); p.bD = new Vector3(0, 0, 100 + 40 * S(r + PI));
                        p.aE = new Vector3(0, 0, -30); p.aD = new Vector3(0, 0, 30);
                        p.salto = 0.07f + 0.07f * Abs(r); p.cab = new Vector3(-10, 0, 8 * S(r * 0.5f));
                    }
                    else if (c < 3.3f)
                    {   // salta lá de dentro a rodopiar
                        float u = (c - 2.6f) / 0.7f;
                        p.salto = Mathf.Sin(u * PI) * 0.75f; p.raiz = new Vector3(0, 720f * Mathf.SmoothStep(0, 1, u), 0);
                        p.bE = new Vector3(0, 0, -160); p.bD = new Vector3(0, 0, 160);
                        p.pE = p.pD = new Vector3(-20, 0, 0); p.cE = p.cD = new Vector3(45, 0, 0);
                    }
                    else
                    {   // pose dourada: mão na anca, beijinho de chef
                        float k = c < 3.8f ? 1f : 0f;
                        p.bE = new Vector3(5, 0, -45); p.aE = new Vector3(-95, 0, 50);
                        p.bD = k > 0 ? new Vector3(-60, 0, 25) : new Vector3(-50, 0, 80); p.aD = k > 0 ? new Vector3(-115, 0, 0) : new Vector3(-20, 0, 20);
                        p.cab = new Vector3(-8, -8, 6); p.tr = new Vector3(-5, 0, 0);
                        p.salto = 0.03f * Abs((c - 3.3f) * 5f);
                    }
                    break;
                }
                case 29: return CaracoisAoVento(t);   // v0.9x refeito
                case 30: case 32: // AO VIVO (Mei Vox, v0.9r): canta ao microfone com o equalizador a pulsar atrás, aponta ao
                                  // público e acaba com um salto e confettis no "drop"
                {
                    float c = t % 4.8f;
                    float b = S(t * 6f);
                    if (c < 3.2f)
                    {
                        p.bD = new Vector3(-60, 0, 30); p.aD = new Vector3(-110, 0, 0);
                        bool aponta = c > 1.6f && c < 2.4f;
                        p.bE = aponta ? new Vector3(-80, 20 * S(t * 3f), -20) : new Vector3(0, 0, -150 + 20 * b);
                        p.aE = aponta ? new Vector3(0, 0, 0) : new Vector3(0, 0, -20);
                        p.raiz = new Vector3(0, 12 * S(t * 1.5f), 8 * b); p.cab = new Vector3(-8, 12 * S(t * 3f), 10 * b);
                        p.salto = 0.08f * Abs(t * 6f); p.pE = new Vector3(15 * b, 0, 0); p.pD = new Vector3(-15 * b, 0, 0);
                    }
                    else if (c < 3.8f)
                    {   // o DROP: agacha e salta com o braço no ar
                        float u = (c - 3.2f) / 0.6f;
                        float ag = u < 0.3f ? u / 0.3f : 0f;
                        p.salto = u < 0.3f ? -0.15f * ag : Mathf.Sin((u - 0.3f) / 0.7f * PI) * 0.6f;
                        p.bD = new Vector3(-60, 0, 30); p.aD = new Vector3(-110, 0, 0);
                        p.bE = new Vector3(0, 0, -165); p.aE = new Vector3(0, 0, -10);
                        p.pE = p.pD = new Vector3(-40 * ag, 0, 0); p.cE = p.cD = new Vector3(80 * ag, 0, 0);
                        p.cab = new Vector3(-20, 0, 0);
                    }
                    else
                    {   // pose final: microfone no ar
                        p.bD = new Vector3(0, 0, 160); p.aD = new Vector3(0, 0, 15);
                        p.bE = new Vector3(5, 0, -45); p.aE = new Vector3(-95, 0, 50);
                        p.cab = new Vector3(-12, -10, 8); p.pD = new Vector3(-10, 0, 12); p.cD = new Vector3(20, 0, 0);
                    }
                    break;
                }
                case 31: case 33: // VOLTA DE HONRA (Rui): agarra no volante e faz as curvas todo inclinado, salta e agita a bandeira de xadrez
                {
                    float c = t % 4f;
                    if (c < 2.2f)
                    {
                        float v = Mathf.Sin(c * 5.5f);                        // a virar o volante
                        p.bE = new Vector3(-70, 0, -12 + 22 * v); p.bD = new Vector3(-70, 0, 12 + 22 * v);
                        p.aE = new Vector3(-35, 0, 10); p.aD = new Vector3(-35, 0, -10);
                        p.tr = new Vector3(12, 0, -14 * v); p.raiz = new Vector3(0, 10 * v, -6 * v); p.cab = new Vector3(-5, 15 * v, 8 * v);
                        p.pE = new Vector3(-55, 0, 0); p.pD = new Vector3(-55, 0, 0); p.cE = new Vector3(70, 0, 0); p.cD = new Vector3(70, 0, 0);   // sentado no kart imaginário
                        p.salto = -0.25f + 0.03f * Abs(c * 18f);
                    }
                    else if (c < 2.6f)
                    {
                        float u = (c - 2.2f) / 0.4f;                           // salta do "kart"
                        p.salto = Mathf.Sin(u * PI) * 0.45f; p.raiz = new Vector3(0, u * 360f, 0);
                        p.bE = new Vector3(0, 0, -120); p.bD = new Vector3(0, 0, 120);
                    }
                    else
                    {
                        float w = Mathf.Sin((c - 2.6f) * 12f);                  // agita a bandeira por cima da cabeça
                        p.bD = new Vector3(0, 0, 160 + 15 * w); p.aD = new Vector3(0, 0, 20);
                        p.bE = new Vector3(-20, 0, -40); p.aE = new Vector3(-100, 0, 40);   // mão na anca
                        p.tr = new Vector3(-6, 0, 5 * w); p.cab = new Vector3(-15, 0, 0); p.salto = 0.05f * Abs((c - 2.6f) * 6f);
                    }
                    break;
                }
            }
            return p;
        }

        // ================================================================== v0.9x EMOTES NOVOS / REFEITOS
        static float Liso(float a, float b, float x) { return Mathf.SmoothStep(0f, 1f, Mathf.Clamp01((x - a) / Mathf.Max(0.0001f, b - a))); }
        static float Rd(float q, float canal) { return Ruido(Mathf.FloorToInt(q), Mathf.FloorToInt(canal)); }

        // MOONWALK (substitui os SALTINHOS): desliza para trás com os calcanhares a alternar, rodopia na ponta do pé e
        // acaba a segurar o chapéu
        static Pose Moonwalk(float t)
        {
            var p = new Pose(); float PI = Mathf.PI; float c = t % 3.4f;
            if (c < 2.4f)
            {
                float r = c * PI * 2f / 0.55f;
                p.pE = new Vector3(-12 * Pos(r), 0, -4); p.cE = new Vector3(48 * Pos(r), 0, 0);
                p.pD = new Vector3(-12 * Pos(r + PI), 0, 4); p.cD = new Vector3(48 * Pos(r + PI), 0, 0);
                p.desloc = new Vector3(0, 0, -0.55f * (c / 2.4f));
                p.bE = new Vector3(-15 + 10 * S(r * 0.5f), 0, -12); p.bD = new Vector3(-15 - 10 * S(r * 0.5f), 0, 12);
                p.aE = p.aD = new Vector3(-25, 0, 0);
                p.tr = new Vector3(6, 0, 3 * S(r * 0.5f)); p.cab = new Vector3(4 * Abs(r * 0.5f), 0, 6 * S(r * 0.5f));
            }
            else if (c < 3.0f)
            {
                float u = Liso(2.4f, 3.0f, c);
                p.raiz = new Vector3(0, 360f * u, 0); p.desloc = new Vector3(0, 0, -0.55f * (1f - u));
                p.pD = new Vector3(-25, 0, 10); p.cD = new Vector3(70, 0, 0);
                p.bE = new Vector3(0, 0, -70); p.bD = new Vector3(0, 0, 70); p.salto = 0.05f;
            }
            else
            {
                p.bD = new Vector3(-60, 0, 95); p.aD = new Vector3(0, 0, 105);            // mão no chapéu
                p.bE = new Vector3(15, 0, -30); p.aE = new Vector3(-30, 0, 15);
                p.pE = new Vector3(0, 0, -6); p.cE = new Vector3(20, 0, 0); p.cab = new Vector3(18, -10, 0); p.tr = new Vector3(8, 0, 0);
                p.salto = 0.03f;
            }
            return p;
        }

        // RUNNING MAN (substitui a DANÇA DO KART, que se parecia com o PÉ NA TÁBUA do Vicente)
        static Pose RunningMan(float t)
        {
            var p = new Pose(); float PI = Mathf.PI; float r = t * 7f;
            p.pE = new Vector3(-62 * Pos(r) + 18 * Pos(r + PI), 0, -4); p.cE = new Vector3(85 * Pos(r) + 10, 0, 0);
            p.pD = new Vector3(-62 * Pos(r + PI) + 18 * Pos(r), 0, 4); p.cD = new Vector3(85 * Pos(r + PI) + 10, 0, 0);
            p.bE = new Vector3(-55 * S(r), 0, -14); p.aE = new Vector3(-80, 0, 0);
            p.bD = new Vector3(55 * S(r), 0, 14); p.aD = new Vector3(-80, 0, 0);
            p.tr = new Vector3(10, 6 * S(r), 0); p.cab = new Vector3(6 * Abs(r), 0, 0);
            p.salto = 0.04f * Abs(r);
            return p;
        }

        // FLOSS (substitui as PALMAS): braços esticados a passar à frente e atrás do corpo, anca para o lado contrário
        static Pose Floss(float t)
        {
            var p = new Pose(); float k = S(t * 7.5f), k2 = S(t * 15f);
            p.bE = new Vector3(-28 * k2, 0, -14 + 26 * k); p.bD = new Vector3(-28 * k2, 0, 14 + 26 * k);
            p.aE = p.aD = new Vector3(-5, 0, 0);
            p.tr = new Vector3(0, 0, -10 * k); p.desloc = new Vector3(-0.045f * k, 0, 0);
            p.pE = new Vector3(0, 0, -6 + 8 * k); p.pD = new Vector3(0, 0, 6 + 8 * k);
            p.cab = new Vector3(0, 0, 8 * k); p.salto = 0.015f * Mathf.Abs(k2);
            return p;
        }

        // BATERIA NO AR (substitui a GUITARRA, que se parecia com o HEADBANG do Jhonny B.): baquetas a alternar, pedal do bombo
        // e de 1,2 em 1,2 s um golpe no prato lá em cima
        static Pose Bateria(float t)
        {
            var p = new Pose(); float PI = Mathf.PI; float c = t % 1.2f, r = t * 12f;
            p.bE = new Vector3(-50, 0, -28); p.bD = new Vector3(-50, 0, 28);
            p.aE = new Vector3(-55 - 35 * Pos(r), 0, 10); p.aD = new Vector3(-55 - 35 * Pos(r + PI), 0, -10);
            if (c > 0.95f) { float u = Mathf.Sin((c - 0.95f) / 0.25f * PI); p.bD = new Vector3(-80 - 30 * u, 0, 60 + 20 * u); p.aD = new Vector3(-30, 0, 0); }
            p.pD = new Vector3(-22, 0, 8); p.cD = new Vector3(40 + 18 * Pos(t * 6f * PI / 3f), 0, 0);
            p.pE = new Vector3(-22, 0, -8); p.cE = new Vector3(40, 0, 0);
            p.tr = new Vector3(8, 0, 0); p.cab = new Vector3(14 * Abs(t * 6f), 0, 0); p.salto = -0.12f;
            return p;
        }

        // BAIANO DE GEMA (Paulo): samba no pé a sério, rodopio e pose a apontar para o céu a sacudir os ombros
        static Pose BaianoDeGema(float t)
        {
            var p = new Pose(); float PI = Mathf.PI; float c = t % 4.4f;
            if (c < 2.4f)
            {
                float r = c * 9f;
                p.pE = new Vector3(-26 * Pos(r), 0, -5); p.cE = new Vector3(48 * Pos(r), 0, 0);
                p.pD = new Vector3(-26 * Pos(r + PI), 0, 5); p.cD = new Vector3(48 * Pos(r + PI), 0, 0);
                p.raiz = new Vector3(0, 14 * S(r * 0.5f), 0); p.tr = new Vector3(4, 0, 9 * S(r * 0.5f));
                p.bE = new Vector3(-40 + 30 * S(r * 0.5f), 0, -50); p.bD = new Vector3(-40 - 30 * S(r * 0.5f), 0, 50);
                p.aE = new Vector3(-60, 0, -20); p.aD = new Vector3(-60, 0, 20);
                p.cab = new Vector3(-4, 8 * S(r * 0.5f), 8 * S(r * 0.5f)); p.salto = 0.035f * Abs(r);
            }
            else if (c < 3.1f)
            {
                float u = Liso(2.4f, 3.1f, c);
                p.raiz = new Vector3(0, 360f * u, 0); p.salto = 0.12f * Mathf.Sin(u * PI);
                p.bE = new Vector3(0, 0, -100); p.bD = new Vector3(0, 0, 100);
                p.pD = new Vector3(-30, 0, 0); p.cD = new Vector3(60, 0, 0);
            }
            else
            {
                float sh = S(c * 22f);
                p.bD = new Vector3(-20, 0, 152); p.aD = new Vector3(0, 0, 10);
                p.bE = new Vector3(10, 0, -40); p.aE = new Vector3(-70, 0, 40);
                p.tr = new Vector3(-4, 7 * sh, 0); p.cab = new Vector3(-14, -10, 6);
                p.pE = new Vector3(0, 0, -10); p.cE = new Vector3(15, 0, 0);
            }
            return p;
        }

        // IPPON (Kuma, era do Paulo Judo): saudação, guarda com as mãos a agarrar o kimono, PROJEÇÃO pelo ombro (seoi-nage) e salto de vitória
        static Pose Ippon(float t)
        {
            var p = new Pose(); float PI = Mathf.PI; float c = t % 4.8f;
            if (c < 0.8f)
            {
                float k = Mathf.Sin(c / 0.8f * PI);
                p.tr = new Vector3(42 * k, 0, 0); p.cab = new Vector3(15 * k, 0, 0);
                p.bE = new Vector3(0, 0, -6); p.bD = new Vector3(0, 0, 6);
            }
            else if (c < 1.8f)
            {
                float s = S(c * 6f);
                p.pE = new Vector3(-18, 0, -14); p.pD = new Vector3(-14, 0, 14); p.cE = p.cD = new Vector3(34, 0, 0);
                p.bE = new Vector3(-70, 0, -16); p.aE = new Vector3(-62, 0, 0); p.bD = new Vector3(-70, 0, 16); p.aD = new Vector3(-62, 0, 0);
                p.tr = new Vector3(12, 8 * s, 0); p.desloc = new Vector3(0.03f * s, 0, 0); p.salto = -0.06f;
            }
            else if (c < 2.8f)
            {
                float vira = Liso(1.8f, 2.2f, c), puxa = Liso(2.2f, 2.8f, c);
                p.raiz = new Vector3(0, 180f * vira, 0);
                p.tr = new Vector3(12 + 55 * puxa, 0, 0); p.cab = new Vector3(10 * puxa, 0, 0);
                p.bD = new Vector3(Mathf.Lerp(-160, -15, puxa), 0, 18); p.aD = new Vector3(-45, 0, 0);
                p.bE = new Vector3(Mathf.Lerp(-120, -40, puxa), 0, -10); p.aE = new Vector3(-70, 0, 0);
                p.pE = new Vector3(-20, 0, -12); p.pD = new Vector3(-20, 0, 12); p.cE = p.cD = new Vector3(45, 0, 0);
                p.salto = -0.1f;
            }
            else if (c < 3.3f)
            {
                p.raiz = new Vector3(0, Mathf.Lerp(180f, 360f, Liso(2.8f, 3.3f, c)), 0);
                p.bE = new Vector3(-30, 0, -20); p.bD = new Vector3(-30, 0, 20); p.aE = p.aD = new Vector3(-60, 0, 0);
            }
            else
            {
                float j = Mathf.Sin(Mathf.Clamp01((c - 3.3f) / 0.5f) * PI);
                p.salto = 0.32f * j; p.pE = p.pD = new Vector3(-25 * j, 0, 0); p.cE = p.cD = new Vector3(60 * j, 0, 0);
                p.bD = new Vector3(-10, 0, 155); p.aD = new Vector3(0, 0, 20);
                p.bE = new Vector3(10, 0, -35); p.aE = new Vector3(-70, 0, 40); p.cab = new Vector3(-15, 0, 0);
            }
            return p;
        }

        // SPRINGLOCK (Paulo Golden Animatronic): anda aos solavancos para a frente, roda a cabeça 170° devagar e dá o susto
        static Pose Springlock(float t)
        {
            var p = new Pose(); float PI = Mathf.PI; float c = t % 4.2f;
            float q = Mathf.Floor(t * 5f);
            if (c < 2.2f)
            {
                bool par = Mathf.Repeat(q, 2f) < 1f;
                p.pE = new Vector3(par ? -22 : 6, 0, 0); p.pD = new Vector3(par ? 6 : -22, 0, 0);
                p.cE = new Vector3(par ? 20 : 0, 0, 0); p.cD = new Vector3(par ? 0 : 20, 0, 0);
                p.bE = new Vector3(-85, 0, -10); p.bD = new Vector3(-85, 0, 10); p.aE = p.aD = new Vector3(-8, 0, 0);
                p.cab = new Vector3(10 * Rd(q, 1), 28 * Rd(q, 3), 16 * Rd(q, 5)); p.tr = new Vector3(4, 8 * Rd(q, 2), 4 * Rd(q, 7));
                p.desloc = new Vector3(0, 0, 0.022f * Mathf.Floor(c * 5f));
            }
            else if (c < 2.9f)
            {
                float u = Liso(2.2f, 2.9f, c);
                p.cab = new Vector3(5 + 4 * Rd(q, 4), 170f * u + 6 * Rd(q, 6), 0);
                p.bE = new Vector3(-30, 0, -8); p.bD = new Vector3(-30, 0, 8); p.desloc = new Vector3(0, 0, 0.22f);
            }
            else if (c < 3.4f)
            {
                float k = Mathf.Sin((c - 2.9f) / 0.5f * PI);
                p.cab = new Vector3(-20 * k, 170f * (1f - k), 10 * Rd(t * 30f, 8));
                p.tr = new Vector3(30 * k, 0, 0); p.bE = new Vector3(-150 * k - 30, 0, -40); p.bD = new Vector3(-150 * k - 30, 0, 40);
                p.aE = p.aD = new Vector3(-20 * k, 0, 0);
                p.desloc = new Vector3(0, 0, 0.22f + 0.3f * k); p.salto = 0.12f * k;
            }
            else
            {
                float u = Liso(3.4f, 4.2f, c);
                p.cab = new Vector3(12 * Rd(q, 9), 15 * Rd(q, 10), 20 * Rd(q, 11)); p.desloc = new Vector3(0, 0, 0.22f * (1f - u));
                p.bE = new Vector3(-40 * Rd(q, 12), 0, -20); p.bD = new Vector3(-40 * Rd(q, 13), 0, 20);
            }
            return p;
        }

        // RUGIDO (Dino): passos de T-rex que fazem tremer o chão, bracinhos a abanar e cauda a dar a dar, inclina-se para trás e
        // RUGE para o céu a abanar a cabeça
        static Pose RugidoDino(float t)
        {
            var p = new Pose(); float PI = Mathf.PI; float c = t % 4.6f;
            p.aE = new Vector3(-80 + 25 * S(t * 14f), 0, 0); p.aD = new Vector3(-80 + 25 * S(t * 14f + PI), 0, 0);
            p.bE = new Vector3(-70, 0, -6); p.bD = new Vector3(-70, 0, 6);
            if (c < 2.4f)
            {
                float r = c * PI * 2f / 1.2f;
                p.pE = new Vector3(-42 * Pos(r), 0, -6); p.cE = new Vector3(55 * Pos(r), 0, 0);
                p.pD = new Vector3(-42 * Pos(r + PI), 0, 6); p.cD = new Vector3(55 * Pos(r + PI), 0, 0);
                p.raiz = new Vector3(0, 16 * S(r * 0.5f), 6 * S(r)); p.tr = new Vector3(16, 0, 0);
                p.cab = new Vector3(-4 + 8 * Abs(r), 10 * S(r * 0.5f), 0);
                float pancada = Mathf.Pow(Abs(r), 8f);
                p.salto = -0.04f + 0.04f * Abs(r) - 0.02f * pancada; p.desloc = new Vector3(0.01f * pancada * Rd(t * 30f, 2), 0, 0);
            }
            else if (c < 3.0f)
            {
                float u = Liso(2.4f, 3.0f, c);
                p.tr = new Vector3(Mathf.Lerp(16, -25, u), 0, 0); p.cab = new Vector3(Mathf.Lerp(0, -45, u), 0, 0);
                p.pE = new Vector3(-10, 0, -10); p.pD = new Vector3(5, 0, 10);
            }
            else if (c < 4.2f)
            {
                p.tr = new Vector3(-25, 0, 0); p.cab = new Vector3(-45 + 5 * S(c * 40f), 18 * S(c * 3f), 4 * S(c * 31f));
                p.aE = new Vector3(-90 + 40 * S(c * 22f), 0, 0); p.aD = new Vector3(-90 + 40 * S(c * 22f + PI), 0, 0);
                p.pE = new Vector3(-10, 0, -10); p.pD = new Vector3(5, 0, 10); p.desloc = new Vector3(0.01f * S(c * 50f), 0, 0);
            }
            else p.tr = new Vector3(Mathf.Lerp(-25, 16, Liso(4.2f, 4.6f, c)), 0, 0);
            return p;
        }

        // LASER DO VISOR (Mecha Dino): liga-se aos solavancos, dispara os canhões dos braços (com recuo), varre o chão com o
        // laser do visor e desliga-se
        static Pose MechaDino(float t)
        {
            var p = new Pose(); float c = t % 5f;
            if (c < 0.8f)
            {
                float v = Mathf.Floor(c / 0.8f * 3f) / 3f;
                p.tr = new Vector3(30 * (1 - v), 0, 0); p.cab = new Vector3(30 * (1 - v), 0, 0);
                p.pE = p.pD = new Vector3(-30 * (1 - v), 0, 0); p.cE = p.cD = new Vector3(55 * (1 - v), 0, 0); p.salto = -0.15f * (1 - v);
                p.bE = new Vector3(5, 0, -8); p.bD = new Vector3(5, 0, 8);
            }
            else if (c < 2.4f)
            {
                float q = Mathf.Floor((c - 0.8f) * 5f), f = (c - 0.8f) * 5f - q, rec = Mathf.Exp(-f * 6f);
                bool esq = Mathf.Repeat(q, 2f) < 1f;
                p.bE = new Vector3(-90 + (esq ? 18 * rec : 0), 0, -6); p.bD = new Vector3(-90 + (esq ? 0 : 18 * rec), 0, 6);
                p.aE = new Vector3(esq ? -10 * rec : 0, 0, 0); p.aD = new Vector3(esq ? 0 : -10 * rec, 0, 0);
                p.tr = new Vector3(4, esq ? -6 : 6, 0); p.cab = new Vector3(4, esq ? -8 : 8, 0);
                p.pE = new Vector3(-10, 0, -10); p.pD = new Vector3(10, 0, 10); p.desloc = new Vector3(0, 0, -0.02f * rec);
            }
            else if (c < 4.2f)
            {
                float s = S((c - 2.4f) * 2.6f);
                p.cab = new Vector3(14, 50 * s, 0); p.tr = new Vector3(8, 16 * s, 0);
                p.bE = new Vector3(-50, 0, -20); p.bD = new Vector3(-50, 0, 20); p.aE = p.aD = new Vector3(-70, 0, 0);
                p.pE = new Vector3(0, 0, -12); p.pD = new Vector3(0, 0, 12);
            }
            else
            {
                float u = Liso(4.2f, 4.6f, c);
                p.tr = new Vector3(25 * u, 0, 0); p.cab = new Vector3(35 * u, 0, 0); p.salto = -0.05f * u;
                p.bE = new Vector3(5, 0, -5); p.bD = new Vector3(5, 0, 5); p.cE = p.cD = new Vector3(20 * u, 0, 0);
            }
            return p;
        }

        // FIT CHECK (Santos): puxa as lapelas do casaco, sacode o pó dos ombros, dá uma volta a mostrar o casaco e "pistolas" com os dedos
        static Pose FitCheck(float t)
        {
            var p = new Pose(); float PI = Mathf.PI; float c = t % 5.2f;
            if (c < 1.2f)
            {
                float q = Abs(c * 6f);
                p.bE = new Vector3(-60, 0, -22); p.aE = new Vector3(-115, 0, 10); p.bD = new Vector3(-60, 0, 22); p.aD = new Vector3(-115, 0, -10);
                p.tr = new Vector3(-6 * q, 0, 0); p.cab = new Vector3(-10, 0, 0); p.salto = 0.02f * q;
            }
            else if (c < 2.4f)
            {
                bool dir = c < 1.8f; float f = 18 * S(c * 30f);
                if (dir) { p.bD = new Vector3(-70, 0, -32); p.aD = new Vector3(-125 + f, 0, 0); p.bE = new Vector3(5, 0, -12); p.cab = new Vector3(0, -28, 0); }
                else { p.bE = new Vector3(-70, 0, 32); p.aE = new Vector3(-125 + f, 0, 0); p.bD = new Vector3(5, 0, 12); p.cab = new Vector3(0, 28, 0); }
                p.tr = new Vector3(0, dir ? -8 : 8, 0);
            }
            else if (c < 3.6f)
            {
                float u = Liso(2.4f, 3.6f, c), r = (c - 2.4f) * 8f;
                p.raiz = new Vector3(0, 360f * u, 0);
                p.bE = new Vector3(10, 0, -10); p.aE = new Vector3(-30, 0, 18); p.bD = new Vector3(10, 0, 10); p.aD = new Vector3(-30, 0, -18);
                p.pE = new Vector3(-15 * Pos(r), 0, 0); p.pD = new Vector3(-15 * Pos(r + PI), 0, 0); p.cE = new Vector3(25 * Pos(r), 0, 0); p.cD = new Vector3(25 * Pos(r + PI), 0, 0);
            }
            else
            {
                float tiro = Mathf.Exp(-Mathf.Repeat(c - 3.6f, 0.4f) * 9f);
                p.bE = new Vector3(-85 - 12 * tiro, 0, -14); p.bD = new Vector3(-85 - 12 * tiro, 0, 14); p.aE = p.aD = new Vector3(-6 * tiro, 0, 0);
                p.cab = new Vector3(-6, 0, 10); p.tr = new Vector3(-5, 0, 0); p.pD = new Vector3(0, 0, 12);
            }
            return p;
        }

        // CTRL+Z (.PNG Guy, imagem plana: só mexe o corpo inteiro): esvoaça como uma folha, vira-se ao contrário duas vezes,
        // "desfaz" aos saltos para trás e para a frente e roda aos 90° como a ferramenta de rodar imagens
        static Pose CtrlZ(float t)
        {
            var p = new Pose(); float c = t % 4.8f;
            if (c < 1.6f)
            {
                p.raiz = new Vector3(15 * S(c * 6f), 25 * S(c * 2f), 20 * S(c * 4.3f));
                p.salto = 0.12f + 0.07f * S(c * 5f); p.desloc = new Vector3(0.08f * S(c * 3f), 0, 0);
            }
            else if (c < 2.4f) p.raiz = new Vector3(0, 720f * Liso(1.6f, 2.4f, c), 0);
            else if (c < 3.6f)
            {
                float q = Mathf.Floor((c - 2.4f) * 6f);
                p.desloc = new Vector3((Mathf.Repeat(q, 3f) - 1f) * 0.25f, 0, 0);
                p.raiz = new Vector3(0, 0, 8 * Rd(q, 3)); p.salto = 0.03f * Mathf.Abs(Rd(q, 5));
            }
            else
            {
                float q = Mathf.Min(4f, Mathf.Floor((c - 3.6f) / 0.24f));
                p.raiz = new Vector3(0, 0, 90f * q); p.salto = q > 0 && q < 4 ? 0.35f : 0.05f;
            }
            return p;
        }

        // TREINO COMPLETO (Santos Gym): flexões a sério, levanta-se, roscas de bíceps com halteres e pose de "duplo bíceps" a tremer
        static Pose TreinoGym(float t)
        {
            var p = new Pose(); float PI = Mathf.PI; float c = t % 6f;
            if (c < 2.4f)
            {
                float f = Abs(c * 2.6f);
                p.raiz = new Vector3(78, 0, 0); p.salto = 0.12f + 0.12f * f;
                p.bE = new Vector3(-80, 0, -25); p.bD = new Vector3(-80, 0, 25); p.aE = p.aD = new Vector3(-55 * (1 - f), 0, 0);
                p.cab = new Vector3(-50, 0, 0);
            }
            else if (c < 2.9f)
            {
                float u = Liso(2.4f, 2.9f, c);
                p.raiz = new Vector3(78 * (1 - u), 0, 0); p.salto = 0.2f * (1 - u); p.cab = new Vector3(-50 * (1 - u), 0, 0);
                p.cE = p.cD = new Vector3(60 * Mathf.Sin(u * PI), 0, 0); p.pE = p.pD = new Vector3(-40 * Mathf.Sin(u * PI), 0, 0);
            }
            else if (c < 4.6f)
            {
                float r = (c - 2.9f) * 5f;
                p.bE = new Vector3(-5, 0, -12); p.bD = new Vector3(-5, 0, 12);
                p.aE = new Vector3(-20 - 110 * Pos(r), 0, 0); p.aD = new Vector3(-20 - 110 * Pos(r + PI), 0, 0);
                p.tr = new Vector3(-4, 0, 3 * S(r)); p.cab = new Vector3(4 * Abs(r), 0, 0);
                p.pE = new Vector3(0, 0, -8); p.pD = new Vector3(0, 0, 8);
            }
            else
            {
                float tr = S(c * 40f);
                p.bE = new Vector3(0, 0, -90); p.bD = new Vector3(0, 0, 90); p.aE = new Vector3(0, 0, -112); p.aD = new Vector3(0, 0, 112);
                p.tr = new Vector3(-8 + 2 * tr, 0, 0); p.cab = new Vector3(-15, 0, 2 * tr);
                p.pE = new Vector3(0, 0, -12); p.pD = new Vector3(0, 0, 12); p.cE = p.cD = new Vector3(10, 0, 0);
            }
            return p;
        }

        // CARACÓIS AO VENTO (Paula): atira o cabelo, desfile de passerelle com a anca a balançar, rodopio, manda um beijinho
        // (corações) e pose final
        static Pose CaracoisAoVento(float t)
        {
            var p = new Pose(); float PI = Mathf.PI; float c = t % 5.6f;
            p.bE = new Vector3(5, 0, -48); p.aE = new Vector3(-95, 0, 50);          // mão na cintura (por cima da saia)
            if (c < 1.0f)
            {
                float u = c / 1.0f, flip = Mathf.Sin(Mathf.Min(1f, u * 1.6f) * PI);
                p.cab = new Vector3(Mathf.Lerp(30, -25, Liso(0f, 0.5f, c)) * flip, 25 * flip, 0);
                p.bD = new Vector3(-20, 0, 60 + 90 * flip); p.aD = new Vector3(0, 0, 60 * flip); p.tr = new Vector3(-10 * flip, 0, 0);
            }
            else if (c < 3.2f)
            {
                float r = (c - 1.0f) * 4.5f;
                p.pE = new Vector3(-25 * Pos(r), 0, -6 * Pos(r)); p.cE = new Vector3(35 * Pos(r), 0, 0);
                p.pD = new Vector3(-25 * Pos(r + PI), 0, 6 * Pos(r + PI)); p.cD = new Vector3(35 * Pos(r + PI), 0, 0);
                p.raiz = new Vector3(0, 0, 5 * S(r)); p.tr = new Vector3(-4, 8 * S(r), 0);
                p.bD = new Vector3(-15 * S(r), 0, 14); p.aD = new Vector3(-20, 0, 0);
                p.desloc = new Vector3(0, 0, 0.28f * Mathf.Sin(Liso(1.0f, 3.2f, c) * PI)); p.cab = new Vector3(-5, -6 * S(r), 0);
            }
            else if (c < 3.9f)
            {
                float u = Liso(3.2f, 3.9f, c);
                p.raiz = new Vector3(0, 360f * u, 0); p.bD = new Vector3(0, 0, 100); p.salto = 0.05f * Mathf.Sin(u * PI);
            }
            else if (c < 4.6f)
            {
                float k = Liso(4.15f, 4.4f, c);
                p.bD = new Vector3(Mathf.Lerp(-60, -85, k), 0, Mathf.Lerp(30, 45, k)); p.aD = new Vector3(Mathf.Lerp(-125, -10, k), 0, 0);
                p.cab = new Vector3(-5 + 10 * (1 - k), -10, 6);
            }
            else
            {
                p.bD = new Vector3(0, 0, 150); p.aD = new Vector3(0, 0, 40);
                p.cab = new Vector3(-8, -14, 10); p.pD = new Vector3(-10, 0, 10); p.cD = new Vector3(20, 0, 0);
            }
            return p;
        }

        // SOPRO AZUL (Dragão Azul): agacha-se, levanta voo a bater as asas, inspira fundo, sopra fogo azul a varrer da esquerda
        // para a direita, aterra e faz pose de dragão orgulhoso
        static Pose SoproAzul(float t)
        {
            var p = new Pose(); float PI = Mathf.PI; float c = t % 5f;
            if (c < 0.8f)
            {
                float u = Liso(0f, 0.6f, c);
                p.tr = new Vector3(25 * u, 0, 0); p.pE = p.pD = new Vector3(-40 * u, 0, 0); p.cE = p.cD = new Vector3(70 * u, 0, 0);
                p.salto = -0.12f * u; p.bE = new Vector3(20, 0, -30); p.bD = new Vector3(20, 0, 30);
            }
            else if (c < 3.9f)
            {
                float voo = Liso(0.8f, 1.4f, c), bate = S(c * 12f);
                p.salto = 0.45f * voo + 0.04f * bate;
                p.pE = p.pD = new Vector3(15, 0, 0); p.cE = p.cD = new Vector3(30, 0, 0);
                if (c < 1.8f) { p.bE = new Vector3(0, 0, -60 - 50 * bate); p.bD = new Vector3(0, 0, 60 + 50 * bate); p.aE = new Vector3(0, 0, -20); p.aD = new Vector3(0, 0, 20); p.tr = new Vector3(10, 0, 0); }
                else if (c < 2.4f)
                {
                    float v = Liso(1.8f, 2.4f, c);
                    p.tr = new Vector3(10 - 35 * v, 0, 0); p.cab = new Vector3(-35 * v, 0, 0);
                    p.bE = new Vector3(30 * v, 0, -50); p.bD = new Vector3(30 * v, 0, 50);
                }
                else
                {
                    float s = S((c - 2.4f) * 2.5f);
                    p.tr = new Vector3(20, 0, 0); p.cab = new Vector3(10, 45 * s, 0); p.raiz = new Vector3(0, 10 * s, 0);
                    p.bE = new Vector3(-60, 0, -20); p.bD = new Vector3(-60, 0, 20); p.aE = p.aD = new Vector3(-40, 0, 0);
                    p.desloc = new Vector3(0, 0, -0.02f * Mathf.Abs(S(c * 30f)));
                }
            }
            else if (c < 4.4f)
            {
                float u = Liso(3.9f, 4.3f, c);
                p.salto = 0.45f * (1 - u * u) - 0.08f * Mathf.Sin(Mathf.Clamp01((c - 4.1f) / 0.3f) * PI);
                p.cE = p.cD = new Vector3(50 * u, 0, 0); p.pE = p.pD = new Vector3(-25 * u, 0, 0);
                p.bE = new Vector3(0, 0, -70); p.bD = new Vector3(0, 0, 70);
            }
            else
            {
                p.tr = new Vector3(-10, 0, 0); p.cab = new Vector3(-15, -10, 0);
                BracosCruzados(ref p);
            }
            return p;
        }
    }
}
