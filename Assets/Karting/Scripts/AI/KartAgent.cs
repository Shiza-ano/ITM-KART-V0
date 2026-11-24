using KartGame.KartSystems;
using UnityEngine;

namespace KartGame.AI
{
    // V2 (Unity 6.3): o KartAgent deixou de ser uma rede neuronal do ML-Agents (o pacote ML-Agents 2.0 e o Barracuda não
    // funcionam no Unity 6). Agora é um piloto "clássico" que segue a linha da pista (os pontos do ITMPista):
    //  - olha para um ponto à frente (mais longe quanto mais depressa vai) e vira para lá;
    //  - mede quanto a pista curva mais à frente e trava/levanta o pé antes das curvas apertadas;
    //  - cada bot tem a sua "personalidade" (linha mais por dentro ou por fora, travagem mais ou menos tardia);
    //  - desvia-se de muros e karts com 3 raios à frente e faz marcha-atrás se ficar encravado.
    // O ficheiro e o .meta são os mesmos (mesmo GUID), por isso os prefabs e as cenas continuam a apontar para ele.
    // Os campos antigos (Colliders, Mode, InitCheckpointIndex, m_CheckpointIndex...) ficam: o ITMPista e o construtor
    // dos mapas usam-nos por reflexão, e sem pontos de pista o bot segue os checkpoints (Colliders).
    [System.Serializable]
    public struct Sensor
    {
        public Transform Transform;
        public float RayDistance;
        public float HitValidationDistance;
    }

    public enum AgentMode
    {
        Training,
        Inferencing
    }

    public class KartAgent : MonoBehaviour, IInput
    {
        // ------------------------------------------------------------ campos antigos (mantidos para os prefabs)
        public AgentMode Mode = AgentMode.Inferencing;
        public ushort InitCheckpointIndex;
        public LayerMask Mask = Physics.DefaultRaycastLayers;
        public Sensor[] Sensors;
        public Collider[] Colliders;
        public LayerMask CheckpointMask;
        public Transform AgentSensorTransform;
        public float HitPenalty = -1f;
        public float PassCheckpointReward;
        public float TowardsCheckpointReward;
        public float SpeedReward;
        public float AccelerationReward;
        public LayerMask OutOfBoundsMask;
        public LayerMask TrackMask = Physics.DefaultRaycastLayers;
        public float GroundCastDistance = 2f;
        public bool ShowRaycasts;

        // ------------------------------------------------------------ afinação do piloto
        [Header("Piloto (V2)")]
        [Tooltip("Distância mínima (m) do ponto para onde o bot aponta")] public float OlharMin = 7f;
        [Tooltip("Metros extra de antecipação por cada m/s")] public float OlharPorVel = 0.45f;
        [Tooltip("Graus de diferença que dão viragem máxima")] public float GrausViragemMax = 28f;
        [Tooltip("Velocidade nas curvas mais apertadas, em fração da máxima")] public float VelCurvaFechada = 0.5f;
        [Tooltip("Curva (graus somados à frente) considerada fechadíssima")] public float GrausCurvaFechada = 75f;

        // a pista é dada pelo jogo (ITMPista): pontos do meio da estrada, meia-largura em cada ponto e se dá a volta
        static Vector3[] s_Pontos;
        static float[] s_Larguras;
        static bool s_Circuito = true;

        // V2: habilidade dos bots (0 = Fácil, 1 = Insano), dada pelo jogo conforme a dificuldade.
        // Mexe na travagem antes das curvas, na precisão da linha, nos reflexos e nos erros de vez em quando.
        public static float Habilidade = 0.6f;

        public static void DefinirPista(Vector3[] pontos, float[] larguras, bool circuito)
        {
            s_Pontos = pontos; s_Larguras = larguras; s_Circuito = circuito;
        }

        ArcadeKart m_Kart;
        bool m_Acceleration;
        bool m_Brake;
        float m_Steering;
        int m_CheckpointIndex;

        int m_Idx = -1;              // ponto da pista onde o bot está
        Vector3 m_PosAnterior;
        float m_Linha;               // -1 (esquerda) .. 1 (direita): linha preferida deste bot
        float m_Ousadia;             // 0.92 .. 1.06: quão tarde trava
        float m_Semente;
        float m_ViragemSuave;
        float m_ParadoT, m_MarchaAtrasT;
        bool m_JaAndou;
        float m_ErroT;

        void Awake()
        {
            m_Kart = GetComponent<ArcadeKart>();
            if (AgentSensorTransform == null) AgentSensorTransform = transform;
            var r = new System.Random(GetInstanceID());
            m_Linha = (float)(r.NextDouble() * 2.0 - 1.0) * 0.35f;
            m_Ousadia = 0.86f + 0.14f * Habilidade + (float)r.NextDouble() * 0.08f;
            m_Semente = (float)r.NextDouble() * 100f;
        }

        void Start()
        {
            m_CheckpointIndex = InitCheckpointIndex;
            m_PosAnterior = transform.position;
        }

        // ------------------------------------------------------------ caminho a seguir
        static int Contar() { return s_Pontos != null && s_Pontos.Length >= 4 ? s_Pontos.Length : 0; }

        static Vector3 Ponto(int i)
        {
            int n = s_Pontos.Length;
            if (s_Circuito) i = ((i % n) + n) % n; else i = Mathf.Clamp(i, 0, n - 1);
            return s_Pontos[i];
        }

        static float Largura(int i)
        {
            if (s_Larguras == null || s_Larguras.Length != s_Pontos.Length) return 4f;
            int n = s_Larguras.Length;
            if (s_Circuito) i = ((i % n) + n) % n; else i = Mathf.Clamp(i, 0, n - 1);
            return s_Larguras[i];
        }

        void AtualizarIndice(Vector3 pos)
        {
            int n = Contar();
            bool saltou = (pos - m_PosAnterior).sqrMagnitude > 100f;   // foi reposto na pista (respawn)
            m_PosAnterior = pos;
            if (m_Idx < 0 || m_Idx >= n || saltou)
            {
                // V2.1: no Rio A-B (ganchos na encosta) o ponto MAIS PERTO da grelha podia ser de outro troço da estrada
                // (a de baixo, depois do gancho): o bot apontava para lá, saía da estrada para o lado e ficava preso na
                // partida. Agora: (1) a altura conta 4x (troços por cima/por baixo deixam de parecer perto); (2) o troço
                // tem de ir no sentido para onde o kart aponta; (3) depois de reposto procura perto do índice que tinha;
                // (4) na partida de um A-B só procura no princípio da pista.
                int de = 0, ate = n - 1;
                if (saltou && m_Idx >= 0 && m_Idx < n) { de = m_Idx - 80; ate = m_Idx + 80; }
                else if (!s_Circuito && m_Idx < 0) { ate = Mathf.Min(n - 1, 150); }
                if (!s_Circuito) { de = Mathf.Max(0, de); ate = Mathf.Min(n - 1, ate); }
                Vector3 fr = transform.forward; fr.y = 0f;
                float md = float.MaxValue; int melhorI = Mathf.Clamp(m_Idx, 0, n - 1);
                for (int j = de; j <= ate; j++)
                {
                    int i = ((j % n) + n) % n;
                    Vector3 dd = s_Pontos[i] - pos;
                    float d = dd.x * dd.x + dd.z * dd.z + dd.y * dd.y * 16f;
                    Vector3 seg = Ponto(i + 1) - s_Pontos[i]; seg.y = 0f;
                    if (seg.sqrMagnitude > 1e-4f && fr.sqrMagnitude > 1e-4f && Vector3.Dot(seg.normalized, fr.normalized) < -0.2f) d *= 9f;
                    if (d < md) { md = d; melhorI = i; }
                }
                m_Idx = melhorI;
                m_JaAndou = false;
                return;
            }
            float melhor = (Ponto(m_Idx) - pos).sqrMagnitude;
            int achado = m_Idx;
            Vector3 d0 = Ponto(m_Idx) - pos; melhor = d0.x * d0.x + d0.z * d0.z + d0.y * d0.y * 16f;
            for (int k = -4; k <= 40; k++)
            {
                int i = m_Idx + k;
                if (!s_Circuito && (i < 0 || i >= n)) continue;
                Vector3 dk = Ponto(i) - pos;
                float d = dk.x * dk.x + dk.z * dk.z + dk.y * dk.y * 16f;
                if (d < melhor) { melhor = d; achado = i; }
            }
            m_Idx = s_Circuito ? ((achado % n) + n) % n : achado;
        }

        // ponto a "dist" metros à frente ao longo da pista, já com a linha do bot aplicada
        Vector3 Alvo(float dist, float curva)
        {
            int i = m_Idx; float acc = 0f; Vector3 a = Ponto(i);
            int n = Contar();
            for (int passos = 0; passos < n && acc < dist; passos++)
            {
                Vector3 b = Ponto(i + 1);
                float s = Vector3.Distance(a, b);
                if (acc + s >= dist && s > 0.001f)
                {
                    Vector3 p = Vector3.Lerp(a, b, (dist - acc) / s);
                    Vector3 f = b - a; f.y = 0f;
                    Vector3 lado = f.sqrMagnitude > 0.0001f ? Vector3.Cross(Vector3.up, f.normalized) : Vector3.zero;
                    // linha: a preferida do bot + uma ondulação lenta + um pouco por dentro nas curvas
                    // bots fracos ondulam mais (linha menos limpa): Fácil ±0,32, Insano ±0,15 da meia-largura
                    float onda = (Mathf.PerlinNoise(m_Semente, Time.time * 0.07f) - 0.5f) * (0.3f + 0.35f * (1f - Habilidade));
                    float l = Mathf.Clamp(m_Linha + onda - curva * 0.35f, -0.6f, 0.6f);
                    return p + lado * l * Largura(i);
                }
                acc += s; a = b; i++;
            }
            return a;
        }

        // soma (com sinal) das mudanças de direção da pista nos próximos "dist" metros, em graus
        float CurvaAFrente(float dist, out float maxAbs)
        {
            float soma = 0f, acc = 0f; maxAbs = 0f;
            int n = Contar(), i = m_Idx;
            Vector3 dirAnt = Ponto(i + 1) - Ponto(i); dirAnt.y = 0f;
            for (int passos = 0; passos < n && acc < dist; passos++, i++)
            {
                Vector3 d = Ponto(i + 2) - Ponto(i + 1); d.y = 0f;
                if (d.sqrMagnitude < 0.0001f || dirAnt.sqrMagnitude < 0.0001f) { acc += 1f; continue; }
                soma += Vector3.SignedAngle(dirAnt, d, Vector3.up);
                maxAbs = Mathf.Max(maxAbs, Mathf.Abs(soma));
                acc += d.magnitude;
                dirAnt = d;
            }
            return soma;
        }

        // ------------------------------------------------------------ condução
        void Update()
        {
            if (m_Kart == null || m_Kart.Rigidbody == null) return;
            Vector3 pos = transform.position;
            Vector3 vel = m_Kart.Rigidbody.linearVelocity;
            float rapidez = new Vector2(vel.x, vel.z).magnitude;
            float maxV = Mathf.Max(1f, m_Kart.GetMaxSpeed());
            if (rapidez > 3f) m_JaAndou = true;

            Vector3 alvo; float curvaMax = 0f;
            if (Contar() > 0)
            {
                AtualizarIndice(pos);
                float olhar = OlharMin + rapidez * OlharPorVel;
                float soma = CurvaAFrente(12f + rapidez * 1.2f, out curvaMax);
                float curvaSinal = Mathf.Clamp(soma / GrausCurvaFechada, -1f, 1f);
                alvo = Alvo(olhar, curvaSinal);
            }
            else if (Colliders != null && Colliders.Length > 0)
            {
                int i = (Mathf.Max(0, m_CheckpointIndex) + 1) % Colliders.Length;
                alvo = Colliders[i] != null ? Colliders[i].transform.position : pos + transform.forward * 10f;
            }
            else alvo = pos + transform.forward * 10f;

            // virar para o alvo
            Vector3 para = alvo - pos; para.y = 0f;
            Vector3 frente = transform.forward; frente.y = 0f;
            float ang = para.sqrMagnitude > 0.01f && frente.sqrMagnitude > 0.01f ? Vector3.SignedAngle(frente, para, Vector3.up) : 0f;
            float vir = Mathf.Clamp(ang / GrausViragemMax, -1f, 1f);

            // desviar de muros e karts à frente
            vir = Mathf.Clamp(vir + Desvio(rapidez), -1f, 1f);
            m_ViragemSuave = Mathf.MoveTowards(m_ViragemSuave, vir, Time.deltaTime * (3.5f + 4f * Habilidade));   // reflexos
            // erro de vez em quando (só nos fáceis): levanta o pé ~0,6 s, mais ou menos de 25 em 25 s no Fácil
            if (m_ErroT > 0f) m_ErroT -= Time.deltaTime;
            else if (Habilidade < 0.75f && Random.value < Time.deltaTime * (0.75f - Habilidade) * 0.11f) m_ErroT = 0.6f;

            // velocidade: mais devagar antes das curvas apertadas (e se estiver muito torto em relação ao alvo)
            float fechada = Mathf.Clamp01(curvaMax / GrausCurvaFechada);
            float desejada = maxV * Mathf.Lerp(1f, VelCurvaFechada, fechada * fechada) * m_Ousadia;
            if (Mathf.Abs(ang) > 70f) desejada = Mathf.Min(desejada, maxV * 0.45f);
            if (m_ErroT > 0f) desejada *= 0.8f;
            bool acelera = rapidez < desejada + 0.5f;
            bool trava = rapidez > desejada + maxV * 0.12f;

            // encravado contra alguma coisa: marcha-atrás com a direção ao contrário
            if (m_MarchaAtrasT > 0f)
            {
                m_MarchaAtrasT -= Time.deltaTime;
                m_Acceleration = false; m_Brake = true; m_Steering = ang >= 0f ? -1f : 1f;
                return;
            }
            if (m_JaAndou && acelera && rapidez < 1.2f) m_ParadoT += Time.deltaTime; else m_ParadoT = 0f;
            if (m_ParadoT > 1.3f) { m_ParadoT = 0f; m_MarchaAtrasT = 0.9f; }

            m_Acceleration = acelera && !trava;
            m_Brake = trava;
            m_Steering = m_ViragemSuave;
        }

        static readonly RaycastHit[] s_Hits = new RaycastHit[6];
        Vector3 m_VelDesvio;
        float m_TempoAndar;

        float Desvio(float rapidez)
        {
            if (AgentSensorTransform == null) return 0f;
            m_VelDesvio = m_Kart != null && m_Kart.Rigidbody != null ? m_Kart.Rigidbody.linearVelocity : Vector3.zero;
            // V2.1: nos primeiros 3 s a andar os karts da grelha estão todos colados: ignorá-los (no vídeo do Rio A-B os
            // bots desviavam-se uns dos outros contra os pilares do pórtico e ficavam ~10 s às voltas na partida)
            if (rapidez > 1f) m_TempoAndar += Time.deltaTime;
            Vector3 o = AgentSensorTransform.position + Vector3.up * 0.3f;
            float alcance = 5f + rapidez * 0.35f;
            float e = Raio(o, Quaternion.Euler(0f, -22f, 0f) * transform.forward, alcance);
            float d = Raio(o, Quaternion.Euler(0f, 22f, 0f) * transform.forward, alcance);
            float f = Raio(o, transform.forward, alcance);
            float desvio = 0f;
            if (e < 1f || d < 1f) desvio += (e - d) * 0.6f;          // mais perto à esquerda → vira à direita
            if (f < 0.5f) desvio += (e >= d ? -1f : 1f) * (0.5f - f); // muro mesmo em frente
            return desvio;
        }

        // 0 = obstáculo colado, 1 = nada no alcance
        float Raio(Vector3 o, Vector3 dir, float alcance)
        {
            int n = Physics.RaycastNonAlloc(o, dir, s_Hits, alcance, Mask, QueryTriggerInteraction.Ignore);
            float melhor = alcance;
            for (int i = 0; i < n; i++)
            {
                var h = s_Hits[i];
                if (h.collider == null || h.collider.transform.IsChildOf(transform)) continue;
                if (h.normal.y > 0.6f) continue;   // chão e rampas não contam
                if (h.collider.isTrigger) continue;
                var outro = h.collider.GetComponentInParent<ArcadeKart>();
                if (outro != null)
                {
                    // outro kart: só conta se o estou a apanhar (aproximo-me a mais de 4 m/s) e já saí da grelha
                    if (m_TempoAndar < 3f) continue;
                    Vector3 vo = outro.Rigidbody != null ? outro.Rigidbody.linearVelocity : Vector3.zero;
                    if (Vector3.Dot(m_VelDesvio - vo, dir) < 4f) continue;
                }
                if (h.distance < melhor) melhor = h.distance;
            }
            if (ShowRaycasts) Debug.DrawRay(o, dir * melhor, melhor < alcance ? Color.red : Color.green);
            return melhor / alcance;
        }

        void LateUpdate()
        {
            if (Mode != AgentMode.Inferencing || OutOfBoundsMask.value == 0 || Colliders == null || Colliders.Length == 0) return;
            // caiu numa zona "fora da pista" do microgame: volta ao último checkpoint
            RaycastHit hit;
            if (Physics.Raycast(transform.position + Vector3.up, Vector3.down, out hit, GroundCastDistance, TrackMask)
                && ((1 << hit.collider.gameObject.layer) & OutOfBoundsMask.value) > 0)
            {
                var cp = Colliders[Mathf.Clamp(m_CheckpointIndex, 0, Colliders.Length - 1)];
                if (cp == null) return;
                transform.SetPositionAndRotation(cp.transform.position, cp.transform.rotation);
                if (m_Kart != null && m_Kart.Rigidbody != null) m_Kart.Rigidbody.linearVelocity = Vector3.zero;
                m_Steering = 0f; m_Acceleration = m_Brake = false;
                m_Idx = -1;
            }
        }

        void OnTriggerEnter(Collider other)
        {
            if (Colliders == null) return;
            if (((1 << other.gameObject.layer) & CheckpointMask.value) == 0) return;
            int index = System.Array.IndexOf(Colliders, other);
            if (index < 0) return;
            if (index > m_CheckpointIndex || (index == 0 && m_CheckpointIndex == Colliders.Length - 1))
                m_CheckpointIndex = index;
        }

        public InputData GenerateInput()
        {
            return new InputData
            {
                Accelerate = m_Acceleration,
                Brake = m_Brake,
                TurnInput = m_Steering
            };
        }
    }
}
