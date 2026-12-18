using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // v0.9o SONS POR SUPERFÍCIE + DIFERENÇA NA ESTRADA POR RARIDADE (só no kart do jogador, para não fazer barulho a dobrar):
    //  - rolar: asfalto (zumbido baixo), terra (estalidos de gravilha), calçada (trepidação ritmada) e relva/fora da
    //    estrada (chiado abafado). O som sobe de tom e de volume com a velocidade. Gerado aqui (sem ficheiros mp3).
    //  - motor: cada raridade tem o seu ronco (Comum grave e "cansado", Celestial agudo e limpo) e o seu rasto:
    //    Comum fumo cinzento · Raro fumo azul · Épico faíscas roxas · Lendário faíscas douradas · Celestial rasto de luz.
    public class ITMSomPiso : MonoBehaviour
    {
        public enum Piso { Asfalto, Terra, Calcada, Relva }

        ArcadeKart kart;
        AudioSource rolar, motor;
        Piso atual = (Piso)(-1);
        int raridade;
        float rastoT;
        static AudioClip[] clips = new AudioClip[4];
        static AudioClip[] motores = new AudioClip[5];

        public static void Ligar(ArcadeKart k, int raridade)
        {
            if (k == null || k.GetComponent<ITMSomPiso>() != null) return;
            var s = k.gameObject.AddComponent<ITMSomPiso>();
            s.kart = k; s.raridade = Mathf.Clamp(raridade, 0, 4);
        }

        // o piso da estrada de cada mapa (o mesmo que o construtor usa)
        static Piso PisoDoMapa(string cena)
        {
            switch (cena)
            {
                case "ITM_CanyonAB": case "ITM_Canyon": return Piso.Terra;
                case "ITM_PortoAB": case "ITM_Porto": case "ITM_Colgaia": return Piso.Calcada;
                case "ITM_CavesGaia": case "ITM_FugaAulas": case "ITM_Ponte25": return Piso.Calcada;   // REMAKE: mapas novos
                case "ITM_RioLava": case "ITM_TemploAura": case "ITM_Evereste": return Piso.Terra;
            }
            return Piso.Asfalto;
        }

        void Start()
        {
            rolar = gameObject.AddComponent<AudioSource>();
            rolar.loop = true; rolar.spatialBlend = 0f; rolar.volume = 0f; rolar.playOnAwake = false;
            motor = gameObject.AddComponent<AudioSource>();
            motor.loop = true; motor.spatialBlend = 0f; motor.volume = 0f; motor.playOnAwake = false;
            motor.clip = Motor(raridade); motor.Play();
            motor.mute = true;   // v0.9s: sem som de motor nas corridas (trata-se depois com as músicas)
        }

        bool ForaDaEstrada()
        {
            var p = ITMPista.Atual;
            if (p == null || p.pontos == null || p.larguras == null) return false;
            Vector3 k = kart.transform.position;
            float melhor = float.MaxValue; int mi = 0;
            for (int i = 0; i < p.pontos.Length; i += 4)
            {
                float d = (p.pontos[i] - k).sqrMagnitude;
                if (d < melhor) { melhor = d; mi = i; }
            }
            return Mathf.Sqrt(melhor) > (mi < p.larguras.Length ? p.larguras[mi] : 8f) + 1.5f;
        }

        float checarT;
        bool fora;
        void Update()
        {
            if (kart == null || kart.Rigidbody == null) return;
            float v = kart.Rigidbody.linearVelocity.magnitude;
            checarT -= Time.deltaTime;
            if (checarT <= 0f) { checarT = 0.25f; fora = ForaDaEstrada(); }
            bool noChao = kart.GroundPercent > 0.3f;
            var piso = fora ? Piso.Relva : PisoDoMapa(UnityEngine.SceneManagement.SceneManager.GetActiveScene().name);
            if (piso != atual) { atual = piso; rolar.clip = Clip(piso); rolar.Play(); }
            float f = Mathf.Clamp01(v / 38f);
            rolar.volume = Mathf.Lerp(rolar.volume, noChao ? (0.05f + 0.22f * f) * 0.45f : 0f, Time.deltaTime * 8f);
            rolar.pitch = 0.7f + 0.7f * f;
            motor.volume = Mathf.Lerp(motor.volume, (0.06f + 0.1f * f) * 0.45f, Time.deltaTime * 6f);
            motor.pitch = (0.6f + 0.15f * raridade) + (0.8f + 0.1f * raridade) * f;
            // rasto da raridade (só a andar depressa)
            if (v > 18f && noChao)
            {
                rastoT -= Time.deltaTime;
                if (rastoT <= 0f) { rastoT = raridade >= 2 ? 0.07f : 0.12f; Rasto(); }   // V2.1q: metade dos objetos (desempenho)
            }
        }

        static readonly Color[] CoresRasto =
        {
            new Color(0.9f, 0.9f, 0.92f), new Color(0.55f, 0.75f, 1f), new Color(0.72f, 0.35f, 1f), new Color(1f, 0.75f, 0.2f), new Color(0.5f, 0.95f, 1f)
        };

        void Rasto()
        {
            var g = GameObject.CreatePrimitive(raridade >= 2 && raridade < 4 ? PrimitiveType.Cube : PrimitiveType.Sphere);
            Destroy(g.GetComponent<Collider>());
            var t = kart.transform;
            float lado = Random.value < 0.5f ? -0.7f : 0.7f;
            g.transform.position = t.position - t.forward * 1.8f + t.right * lado + Vector3.up * 0.25f;
            float esc = raridade == 4 ? 0.3f : raridade >= 2 ? 0.1f : 0.15f;
            g.transform.localScale = Vector3.one * esc;
            var r = g.GetComponent<Renderer>();
            r.sharedMaterial = ITMEstiloNovo.Toon(CoresRasto[raridade], null, raridade >= 2 ? 1.6f : 0.5f, 0f, 0f);   // o fumo também "acende" um pouco (senão a sombra do toon fazia-o preto)
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            var cs = g.AddComponent<ITMCrescerSumir>();
            cs.ate = raridade == 4 ? 0.45f : raridade >= 2 ? 0.04f : 0.4f;
            cs.dur = raridade == 4 ? 0.35f : 0.5f;
            cs.subir = raridade >= 2 && raridade < 4 ? 2.5f : 0.6f;
        }

        // ------------------------------------------------------------ sons gerados
        static AudioClip Clip(Piso p)
        {
            int i = (int)p;
            if (clips[i] != null) return clips[i];
            const int sr = 22050; int n = sr;   // 1 s em ciclo
            var d = new float[n];
            var rnd = new System.Random(77 + i);
            float lp = 0f, lp2 = 0f;
            for (int k = 0; k < n; k++)
            {
                float w = (float)(rnd.NextDouble() * 2 - 1);
                float t = k / (float)sr;
                switch (p)
                {
                    case Piso.Asfalto:   // ruído castanho (zumbido de pneu)
                        lp += (w - lp) * 0.02f; d[k] = lp * 4f + Mathf.Sin(t * 2f * Mathf.PI * 70f) * 0.08f; break;
                    case Piso.Terra:     // gravilha: estalidos soltos sobre ruído grave
                        lp += (w - lp) * 0.05f; d[k] = lp * 2.5f + (rnd.NextDouble() < 0.004 ? (float)(rnd.NextDouble() - 0.5) * 1.6f : 0f); break;
                    case Piso.Calcada:   // pedras: pancadinhas ritmadas (12 por segundo) + ruído
                        lp += (w - lp) * 0.04f; float fase = t * 12f % 1f; d[k] = lp * 2f + (fase < 0.06f ? Mathf.Sin(fase / 0.06f * Mathf.PI) * 0.5f * (float)(0.6 + rnd.NextDouble() * 0.4) : 0f); break;
                    default:             // relva: chiado abafado
                        lp += (w - lp) * 0.3f; lp2 += (lp - lp2) * 0.3f; d[k] = (lp - lp2) * 1.2f; break;
                }
            }
            // emenda o fim ao início (sem estalo no ciclo)
            for (int k = 0; k < 400; k++) { float a = k / 400f; d[n - 400 + k] = d[n - 400 + k] * (1 - a) + d[k] * a; }
            var c = AudioClip.Create("piso_" + p, n, 1, sr, false);
            c.SetData(d, 0);
            clips[i] = c;
            return c;
        }

        static AudioClip Motor(int r)
        {
            if (motores[r] != null) return motores[r];
            const int sr = 22050; int n = sr / 2;
            var d = new float[n];
            float f0 = 50f + 20f * r;                     // ronco base (Hz): Comum 50 ... Celestial 130 (número inteiro de ciclos em 0,5 s: sem estalo)
            float aspero = 0.5f - 0.1f * r;              // os comuns são mais "sujos"
            var rnd = new System.Random(5 + r);
            for (int k = 0; k < n; k++)
            {
                float t = k / (float)sr;
                float s = Mathf.Sin(2f * Mathf.PI * f0 * t) * 0.5f + Mathf.Sin(2f * Mathf.PI * f0 * 2f * t) * 0.25f + Mathf.Sin(2f * Mathf.PI * f0 * 3f * t) * (0.1f + 0.05f * r);
                s = Mathf.Clamp(s * (1.4f + aspero), -0.8f, 0.8f) + (float)(rnd.NextDouble() - 0.5) * aspero * 0.3f;
                d[k] = s * 0.6f;
            }
            var c = AudioClip.Create("motor_" + r, n, 1, sr, false);
            c.SetData(d, 0);
            motores[r] = c;
            return c;
        }
    }
}
