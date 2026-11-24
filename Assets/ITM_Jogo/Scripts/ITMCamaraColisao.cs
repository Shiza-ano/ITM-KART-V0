using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.Rendering;

namespace ITMJogo
{
    // A câmara não entra dentro dos edifícios (ex.: Colégio, corredor do Setor D e pavilhão: a grande velocidade a câmara
    // ficava para trás, DENTRO da parede, e não se via nada). Se houver uma parede (camada "ambiente") entre o kart e a
    // câmara, a câmara chega-se à frente.
    // v0.6.6: a correção é feita mesmo antes de a câmara desenhar (RenderPipelineManager.beginCameraRendering), depois
    // de o Cinemachine já ter mexido na câmara. Na v0.6.4 era no LateUpdate e o Cinemachine podia correr depois e desfazer.
    public class ITMCamaraColisao : MonoBehaviour
    {
        public ArcadeKart kart;
        const int Mascara = 1 << 10;   // paredes e edifícios com colisor (camada Ambiente dos mapas)
        static readonly RaycastHit[] hits = new RaycastHit[8];
        Camera cam;

        public static void Ligar(Camera c, ArcadeKart k)
        {
            if (c == null || k == null) return;
            var cc = c.GetComponent<ITMCamaraColisao>();
            if (cc == null) cc = c.gameObject.AddComponent<ITMCamaraColisao>();
            cc.kart = k;
            cc.cam = c;
        }

        void OnEnable() { RenderPipelineManager.beginCameraRendering += AntesDeDesenhar; RenderPipelineManager.endCameraRendering += DepoisDeDesenhar; }
        void OnDisable() { RenderPipelineManager.beginCameraRendering -= AntesDeDesenhar; RenderPipelineManager.endCameraRendering -= DepoisDeDesenhar; }

        void AntesDeDesenhar(ScriptableRenderContext ctx, Camera c)
        {
            if (c == null || c != cam) return;
            Corrigir();
            Vida();
        }

        // ------------------------------------------------------------ v0.9o CÂMARA COM VIDA
        // inclina um pouco para dentro das curvas, treme nas pancadas e ao aterrar de um salto, e dá um "soco" no turbo.
        // A mexida é só para este desenho: depois de desenhar volta tudo onde o Cinemachine pôs (não se acumula).
        static float abanao;
        public static void Abanar(float forca) { abanao = Mathf.Max(abanao, Mathf.Clamp01(forca)); }
        Vector3 posGuardada; Quaternion rotGuardada; bool mexida;
        float inclina, yawAnt, vyAnt, noArT, olhaCurva, drift, turboK;

        void Vida()
        {
            if (kart == null || kart.Rigidbody == null) return;
            float dt = Mathf.Max(1e-4f, Time.deltaTime);
            posGuardada = transform.position; rotGuardada = transform.rotation; mexida = true;
            // inclinação nas curvas (pela rapidez a virar)
            float yaw = kart.transform.eulerAngles.y;
            float rodar = Mathf.DeltaAngle(yawAnt, yaw) / dt; yawAnt = yaw;
            float vel = kart.Rigidbody.linearVelocity.magnitude;
            inclina = Mathf.Lerp(inclina, Mathf.Clamp(-rodar * 0.05f, -6f, 6f) * Mathf.Clamp01(vel / 20f), 1f - Mathf.Exp(-5f * dt));
            // v0.9p MAIS VIDA: olha um pouco para dentro da curva, no drift abre para fora e roda para o lado do drift,
            // no turbo recua um bocadinho e vibra, e a alta velocidade a estrada faz a câmara tremer de leve
            float kv = Mathf.Clamp01(vel / 30f);
            olhaCurva = Mathf.Lerp(olhaCurva, Mathf.Clamp(rodar * 0.03f, -5f, 5f) * kv, 1f - Mathf.Exp(-4f * dt));
            float alvoDrift = kart.IsDrifting ? Mathf.Sign(rodar == 0f ? 1f : rodar) : 0f;
            drift = Mathf.Lerp(drift, alvoDrift, 1f - Mathf.Exp(-3f * dt));
            int jn = ITMPista.EJogador(kart) ? 1 : 2;
            float turbo = ITMConducao.FovExtra[Mathf.Clamp(jn, 0, ITMConducao.FovExtra.Length - 1)] > 0.5f ? 1f : 0f;
            turboK = Mathf.Lerp(turboK, turbo, 1f - Mathf.Exp(-6f * dt));
            // aterrar depois de estar no ar
            float vy = kart.Rigidbody.linearVelocity.y;
            if (vy < -6f) noArT += dt; else { if (noArT > 0.35f && vy > vyAnt + 4f) Abanar(Mathf.Clamp01(noArT * 0.6f)); noArT = 0f; }
            vyAnt = vy;
            abanao = Mathf.MoveTowards(abanao, 0f, dt * 2.2f);
            Vector3 tremor = abanao > 0.001f ? new Vector3(Mathf.PerlinNoise(Time.time * 30f, 0f) - 0.5f, Mathf.PerlinNoise(0f, Time.time * 30f) - 0.5f, 0f) * abanao * 0.5f : Vector3.zero;
            float t = Time.time;
            Vector3 estrada = new Vector3(0f, (Mathf.PerlinNoise(t * 13f, 7f) - 0.5f) * 0.05f * kv * kv, 0f);
            Vector3 turboV = new Vector3((Mathf.PerlinNoise(t * 22f, 3f) - 0.5f) * 0.06f, (Mathf.PerlinNoise(5f, t * 22f) - 0.5f) * 0.06f, -0.55f) * turboK;
            Vector3 lado = new Vector3(-drift * 0.9f, 0f, 0f);
            transform.position += transform.rotation * (tremor + estrada + turboV + lado);
            transform.rotation = transform.rotation * Quaternion.Euler(0f, olhaCurva + drift * 5f, inclina + tremor.x * 6f);
        }

        void DepoisDeDesenhar(ScriptableRenderContext ctx, Camera c)
        {
            if (c == null || c != cam || !mexida) return;
            transform.position = posGuardada; transform.rotation = rotGuardada; mexida = false;
        }

        void Corrigir()
        {
            if (kart == null) return;
            Vector3 alvo = kart.transform.position + Vector3.up * 1.4f;
            Vector3 pos = transform.position;
            Vector3 olhar = pos + transform.forward * Mathf.Max(4f, (pos - alvo).magnitude);   // ponto para onde a câmara olha
            bool mexeu = false;
            // v0.7.1 TETOS (corredores da Arena, Setor D...): em vez de a câmara se encostar ao kart (não se via nada) ou
            // de atravessar o teto com o turbo (via-se o lado de fora do mapa), DESCE para baixo do teto e continua atrás.
            float subir = pos.y - alvo.y + 0.6f;
            if (subir > 0f)
            {
                RaycastHit h;
                float teto = float.MaxValue;
                if (Physics.Raycast(alvo, Vector3.up, out h, subir, Mascara, QueryTriggerInteraction.Ignore)) teto = Mathf.Min(teto, h.point.y);
                Vector3 baixo = new Vector3(pos.x, alvo.y, pos.z);
                if (Physics.Raycast(baixo, Vector3.up, out h, subir, Mascara, QueryTriggerInteraction.Ignore)) teto = Mathf.Min(teto, h.point.y);
                if (teto < pos.y + 0.45f)
                {
                    pos.y = Mathf.Max(kart.transform.position.y + 0.9f, teto - 0.45f);
                    mexeu = true;
                }
            }
            Vector3 d = pos - alvo;
            float dist = d.magnitude;
            if (dist > 25f) return;   // V2.1: câmara ainda a chegar depois de um "FORA DA PISTA" -> não a encostar ao kart
            if (dist >= 0.5f)
            {
                d /= dist;
                int n = Physics.SphereCastNonAlloc(alvo, 0.3f, d, hits, dist + 0.4f, Mascara, QueryTriggerInteraction.Ignore);
                float perto = dist;
                for (int i = 0; i < n; i++)
                {
                    if (hits[i].collider == null || hits[i].distance <= 0f) continue;   // começou dentro: ignora
                    if (hits[i].collider.GetComponentInParent<ArcadeKart>() != null) continue;
                    perto = Mathf.Min(perto, hits[i].distance - 0.3f);
                }
                if (perto < dist) { pos = alvo + d * Mathf.Max(1.6f, perto); mexeu = true; }
            }
            if (!mexeu) return;
            transform.position = pos;
            Vector3 o = olhar - pos;
            if (o.sqrMagnitude > 0.01f) transform.rotation = Quaternion.LookRotation(o, Vector3.up);
        }
    }
}
