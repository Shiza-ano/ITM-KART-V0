using System.Collections;
using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // v0.9o DANO DOS KARTS: cada pancada forte (obstáculo, poder, TNT ou um muro a alta velocidade) arranca uma peça —
    // saltam bocados da cor do kart e sai mais fumo. À 5.ª pancada forte o kart PARTE-SE: rebenta em peças, fica parado
    // 3 segundos e volta inteiro. Os bots batem muito mais, por isso aguentam 8. Sem levar pancadas durante 25 s, uma peça
    // volta ao sítio (o mecânico invisível).
    public class ITMDano : MonoBehaviour
    {
        public const int PecasJogador = 7, PecasBot = 8;   // V2.1o: o jogador aguentava só 5 (partia-se 2 vezes numa descida)
        public const float TempoPartido = 3f, Recuperar = 25f;

        ArcadeKart kart;
        public int pecas, maximo;
        public bool partido;
        float ultimoGolpe = -10f, ultimoMuro = -10f, fumoT;
        bool bot;
        Color corKart = new Color(0.8f, 0.15f, 0.12f);

        // v0.9p: pancada há pouco tempo (o kart pode estar a ser atirado para trás: isso não é contramão)
        public static bool Abanado(ArcadeKart k, float s = 2.5f) { var d = k != null ? k.GetComponent<ITMDano>() : null; return d != null && (d.partido || Time.time - d.ultimoGolpe < s); }

        // v0.9q: só a pancada RECENTE (o 'partido' dura a corrida toda e desligava a contramão para sempre)
        public static bool GolpeRecente(ArcadeKart k, float s = 2.0f) { var d = k != null ? k.GetComponent<ITMDano>() : null; return d != null && Time.time - d.ultimoGolpe < s; }

        public static bool Partido(ArcadeKart k) { var d = k != null ? k.GetComponent<ITMDano>() : null; return d != null && d.partido; }

        // REMAKE (PIT STOP do Rui Turbo): volta a ter todas as peças (se não estiver partido)
        public static void Reparar(ArcadeKart k)
        {
            var d = De(k);
            if (d == null || d.partido) return;
            d.pecas = d.maximo;
        }

        public static ITMDano De(ArcadeKart k)
        {
            if (k == null) return null;
            var d = k.GetComponent<ITMDano>();
            if (d == null) { d = k.gameObject.AddComponent<ITMDano>(); d.Iniciar(k); }
            return d;
        }

        void Iniciar(ArcadeKart k)
        {
            kart = k;
            bot = !ITMPista.EJogador(k) && k.GetComponent<ITMJogador2>() == null;
            maximo = bot ? PecasBot : PecasJogador;
            pecas = maximo;
            // cor das peças que saltam: a do material da carroçaria do kart da garagem (se houver)
            foreach (var r in k.GetComponentsInChildren<Renderer>(true))
                if (r.enabled && r.transform.name.StartsWith("EstiloNovo_") && r.sharedMaterial != null && r.sharedMaterial.HasProperty("_BaseColor"))
                { corKart = r.sharedMaterial.GetColor("_BaseColor"); break; }
        }

        // pancada forte: tira uma peça (com um pequeno intervalo para a mesma pancada não contar duas vezes)
        public static void Golpe(ArcadeKart k, float forca = 1f)
        {
            if (k != null && k.GetComponent<ITMRemoto>() != null) return;   // V2.2: o kart de um amigo parte-se no PC dele (chega o aviso)
            var d = De(k);
            if (d == null || d.partido || Time.time - d.ultimoGolpe < 0.7f) return;
            var itn = k.GetComponent<ITMItens>();
            if (itn != null && itn.Protegido) return;   // v0.9p: a piscar/intangível não perde peças; v0.9s: nem em MODO LENDA nem com escudo
            if (ITMPista.Atual != null && !ITMPista.Atual.Comecou) return;
            d.ultimoGolpe = Time.time;
            d.pecas--;
            d.Estilhacos(3 + Mathf.RoundToInt(forca * 2f), 6f);
            if (ITMPista.EJogador(k)) { ITMCamaraColisao.Abanar(0.35f * forca); ITMSons.Impacto(); }   // V2.1q: som do impacto com dano
            if (d.pecas <= 0) d.StartCoroutine(d.Partir());
            else if (ITMPista.EJogador(k) && d.pecas <= 2) ITMPista.Mensagem(d.pecas == 1 ? "MAIS UMA E PARTE-SE!" : "O KART ESTÁ A DESFAZER-SE!");
        }

        IEnumerator Partir()
        {
            partido = true;
            bool jog = ITMPista.EJogador(kart);
            if (jog) ITMOnlineCorrida.Parti();   // V2.2: os amigos veem o meu kart a partir-se
            ITMSons.KartDestruido(jog);   // v0.9v: som do kart a partir-se
            if (jog) { ITMPista.Mensagem("KART PARTIDO!"); ITMCamaraColisao.Abanar(1f); }
            var ap = ITMAnimPiloto.De(kart); if (ap != null) ap.Tocar(ITMAnimPiloto.Tipo.Tonto, TempoPartido);
            Estilhacos(16, 11f);
            Bola(transform.position + Vector3.up * 0.8f);
            var kit = Kit();
            if (kit != null) kit.gameObject.SetActive(false);
            // v0.9o: fica MESMO parado os 3 s (antes só se tirava o acelerador e o kart continuava a deslizar pela descida)
            kart.SetCanMove(false);
            var rb = kart.Rigidbody;
            var restricoes = rb != null ? rb.constraints : RigidbodyConstraints.None;
            if (rb != null) { rb.linearVelocity = Vector3.zero; rb.angularVelocity = Vector3.zero; rb.constraints = RigidbodyConstraints.FreezeAll; }
            float t = 0f;
            while (t < TempoPartido)
            {
                t += Time.deltaTime;
                kart.SetCanMove(false);   // nenhum outro sistema (fim do pião, fim de um poder) o põe a andar antes do tempo
                if (rb != null) { rb.linearVelocity = Vector3.zero; rb.angularVelocity = Vector3.zero; }
                if (Random.value < 0.15f) Fumo(transform.position + Vector3.up * 0.3f, new Color(0.55f, 0.55f, 0.58f));
                yield return null;
            }
            ITMPista.ResgatarKart(kart, 20f);   // v0.9o: volta ao último checkpoint (20 m atrás, no meio da estrada)
            if (rb != null) { rb.constraints = restricoes; rb.linearVelocity = Vector3.zero; }
            if (kit != null) kit.gameObject.SetActive(true);
            pecas = maximo;
            partido = false;
            kart.SetCanMove(true);
            if (jog) ITMPista.Mensagem("COMO NOVO!");
            else ITMPowerups.Imunizar(kart, 4f);   // v0.9o: o bot não volta a partir-se logo no mesmo obstáculo
            // v0.9p como no Angry Birds Go: renasce a PISCAR e atravessa tudo durante 3 s (karts e obstáculos não lhe fazem nada)
            var itn = kart.GetComponent<ITMItens>();
            if (itn != null) ITMPoderesFX.Intangivel(itn, 3f);
            ultimoGolpe = Time.time + 2.5f;
        }

        // V2.2 ONLINE: o kart de um amigo partiu-se (no PC dele): estilhaços, a carroçaria some 3 s e volta
        public static void PartidoRemoto(ArcadeKart k)
        {
            var d = De(k);
            if (d == null || d.partido) return;
            d.StartCoroutine(d.PartirVisual());
        }

        IEnumerator PartirVisual()
        {
            partido = true;
            ITMSons.KartDestruido(false);
            var ap = ITMAnimPiloto.De(kart); if (ap != null) ap.Tocar(ITMAnimPiloto.Tipo.Tonto, TempoPartido);
            Estilhacos(16, 11f);
            Bola(transform.position + Vector3.up * 0.8f);
            var kit = Kit();
            if (kit != null) kit.gameObject.SetActive(false);
            yield return new WaitForSeconds(TempoPartido);
            if (kit != null) kit.gameObject.SetActive(true);
            partido = false;
        }

        Transform Kit()
        {
            foreach (var t in kart.GetComponentsInChildren<Transform>(true)) if (t.name == "ITM_Carenagem") return t;
            return null;
        }

        void Update()
        {
            if (kart == null || partido) return;
            // uma peça volta ao sítio depois de algum tempo sem pancadas
            if (pecas < maximo && Time.time - ultimoGolpe > Recuperar) { pecas++; ultimoGolpe = Time.time - Recuperar * 0.5f; }
            // fumo escuro quando está estragado (mais fumo com menos peças)
            if (pecas < maximo)
            {
                fumoT -= Time.deltaTime;
                if (fumoT <= 0f)
                {
                    float estrago = Mathf.Round((1f - pecas / (float)maximo) * 4f) / 4f;   // 5 tons (os materiais ficam em cache)
                    fumoT = Mathf.Lerp(0.6f, 0.2f, estrago);
                    // v0.9o: fumo pequeno e claro, atrás e por baixo do kart (antes era uma bola preta enorme que tapava o ecrã)
                    Fumo(transform.position + transform.up * 0.35f - transform.forward * 1.6f, Color.Lerp(new Color(0.85f, 0.85f, 0.87f), new Color(0.5f, 0.5f, 0.53f), estrago));
                }
            }
        }

        // muros e karts a alta velocidade também partem (só a pancada de frente/lado, não o chão)
        void OnCollisionEnter(Collision c)
        {
            if (kart == null || partido || c.contactCount == 0) return;
            var n = c.GetContact(0).normal;
            if (Mathf.Abs(n.y) > 0.55f) return;   // chão ou rampa
            float v = Vector3.Dot(c.relativeVelocity, n);
            if (Mathf.Abs(v) > 5f && Mathf.Abs(v) < 17f && !bot && ITMPista.EJogador(kart)) ITMSons.Toque();   // V2.1q: toque leve = som leve
            if (Mathf.Abs(v) < 17f || Time.time - ultimoMuro < 1.5f) return;   // V2.1o: ~61 km/h DE FRENTE (antes 47: raspar no muro a 140 numa curva já partia peças)
            ultimoMuro = Time.time;
            Golpe(kart, Mathf.Clamp01((Mathf.Abs(v) - 13f) / 10f) + 0.5f);
        }

        // ------------------------------------------------------------ efeitos
        void Estilhacos(int n, float forca)
        {
            for (int i = 0; i < n; i++)
            {
                var g = GameObject.CreatePrimitive(i % 3 == 0 ? PrimitiveType.Cylinder : PrimitiveType.Cube);
                g.name = "Estilhaco";
                float s = Random.Range(0.12f, 0.32f);
                g.transform.position = transform.position + Vector3.up * 0.7f + Random.insideUnitSphere * 0.5f;
                g.transform.localScale = new Vector3(s, s * Random.Range(0.3f, 1f), s * Random.Range(0.6f, 1.6f));
                g.transform.rotation = Random.rotation;
                var c = i % 4 == 0 ? new Color(0.2f, 0.2f, 0.22f) : (i % 4 == 1 ? new Color(0.7f, 0.72f, 0.75f) : corKart);
                g.GetComponent<Renderer>().sharedMaterial = ITMEstiloNovo.Toon(c, null, 0f, 0f, 0.3f);
                // V2.1o: SEM física. Antes cada estilhaço tinha Rigidbody e colisor (camada 2 colide com tudo): os karts
                // batiam nos bocados no ar ("bater em nada" nas curvas), o que até tirava mais peças, e pesava no CPU.
                Destroy(g.GetComponent<Collider>());
                g.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                var v = kart != null && kart.Rigidbody != null ? kart.Rigidbody.linearVelocity * 0.6f : Vector3.zero;
                var e = g.AddComponent<ITMEstilhaco>();
                e.vel = v + (Random.onUnitSphere + Vector3.up * 1.2f) * forca;
                e.rot = Random.onUnitSphere * 700f;
                e.chao = transform.position.y + 0.05f;
                Destroy(g, 2.5f);
            }
        }

        static void Bola(Vector3 p)
        {
            var g = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            Destroy(g.GetComponent<Collider>());
            g.transform.position = p;
            g.GetComponent<Renderer>().sharedMaterial = ITMEstiloNovo.Toon(new Color(1f, 0.55f, 0.1f), null, 1.2f, 0f, 0f);
            g.AddComponent<ITMCrescerSumir>().ate = 5f;
        }

        static void Fumo(Vector3 p, Color c)
        {
            var g = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            Destroy(g.GetComponent<Collider>());
            g.transform.position = p + Random.insideUnitSphere * 0.2f;
            g.transform.localScale = Vector3.one * 0.18f;
            g.GetComponent<Renderer>().sharedMaterial = ITMEstiloNovo.Toon(c, null, 0.5f, 0f, 0f);   // com brilho: a sombra do toon fazia-o preto
            g.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            var cs = g.AddComponent<ITMCrescerSumir>(); cs.ate = 0.55f; cs.dur = 0.7f; cs.subir = 0.8f;
        }
    }

    // V2.1o: estilhaço "de mentira" (sem física): voa, cai, ressalta no chão e encolhe no fim
    public class ITMEstilhaco : MonoBehaviour
    {
        public Vector3 vel, rot;
        public float chao;
        float t;
        void Update()
        {
            float dt = Time.deltaTime; t += dt;
            vel += Physics.gravity * dt;
            var p = transform.position + vel * dt;
            if (p.y < chao) { p.y = chao; vel = new Vector3(vel.x * 0.6f, -vel.y * 0.35f, vel.z * 0.6f); rot *= 0.6f; }
            transform.position = p;
            transform.Rotate(rot * dt, Space.World);
            if (t > 2f) transform.localScale *= 1f - Mathf.Clamp01(dt * 4f);
        }
    }

    // bola que cresce e desaparece (explosões, fumo)
    public class ITMCrescerSumir : MonoBehaviour
    {
        public float ate = 3f, dur = 0.45f, subir;
        float t; Vector3 e0;
        void Start() { e0 = transform.localScale; }
        void Update()
        {
            t += Time.deltaTime;
            float u = t / dur;
            if (u >= 1f) { Destroy(gameObject); return; }
            transform.localScale = Vector3.Lerp(e0, Vector3.one * ate, Mathf.Sqrt(u)) * (u > 0.7f ? (1f - u) / 0.3f : 1f);
            transform.position += Vector3.up * subir * Time.deltaTime;
        }
    }
}
