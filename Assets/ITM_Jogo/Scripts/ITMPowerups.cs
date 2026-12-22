using System.Collections.Generic;
using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // Power-ups novos (feitos com peças simples, sem modelos):
    //  BOLA · MURO · FUMO · BOLA DE PICOS · TROVOADA · MODO LENDA
    // O TRIPLO TURBO e o SUPER SACO estão no ITMItens.
    public static class ITMPowerups
    {
        static Material matTransp;

        public static Material Transp()
        {
            if (matTransp != null) return matTransp;
            var sh = Shader.Find("Sprites/Default");
            matTransp = new Material(sh) { name = "ITM_Transparente", renderQueue = 3100 };
            return matTransp;
        }

        public static GameObject Peca(PrimitiveType t, Transform pai, Vector3 pos, Vector3 esc, Color cor, bool transp = false)
        {
            var g = GameObject.CreatePrimitive(t);
            Object.Destroy(g.GetComponent<Collider>());
            g.layer = 2;
            if (pai != null) g.transform.SetParent(pai, false);
            g.transform.localPosition = pos;
            g.transform.localScale = esc;
            var r = g.GetComponent<Renderer>();
            if (transp)
            {
                r.sharedMaterial = Transp();
                var mpb = new MaterialPropertyBlock();
                mpb.SetColor("_Color", cor);
                r.SetPropertyBlock(mpb);
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            }
            else r.sharedMaterial = ITMKarts.Mat(cor, 0.5f);
            return g;
        }

        // 21/12 (noite): partícula de verdade (mancha macia virada para a câmara) em vez de bolas e cubos de cor lisa
        static Material matMancha;
        public static GameObject Mancha(Vector3 pos, float tam, Color cor)
        {
            if (matMancha == null) matMancha = new Material(Shader.Find("Sprites/Default")) { name = "ITM_Mancha", renderQueue = 3100, mainTexture = ITMTransparencia.TexFumo() };
            var g = Peca(PrimitiveType.Quad, null, pos, Vector3.one * tam, cor, true);
            var r = g.GetComponent<Renderer>(); r.sharedMaterial = matMancha; r.receiveShadows = false;
            g.AddComponent<ITMVirado>(); return g;
        }

        public static void CorTransp(Renderer r, Color c)
        {
            var mpb = new MaterialPropertyBlock();
            mpb.SetColor("_Color", c);
            r.SetPropertyBlock(mpb);
        }

        public static List<ArcadeKart> Karts()
        {
            if (ITMPista.Atual != null) return ITMPista.Atual.Classificacao();
            return new List<ArcadeKart>(Object.FindObjectsByType<ArcadeKart>(FindObjectsSortMode.InstanceID));
        }

        // v0.9o BOTS MAIS ESPERTOS nos obstáculos do mapa (esmagador, comboio, TNT, bola gigante, bombas): cada bot tem
        // uma hipótese de se desviar, maior quanto mais difícil (Fácil 35 % · Normal 55 % · Difícil 70 % · Insano 85 %);
        // o BOSS desvia-se sempre. Depois de se desviar (ou de voltar inteiro de um kart partido) fica uns segundos a
        // salvo — antes havia bots que se partiam vezes sem conta no mesmo sítio.
        static readonly Dictionary<ArcadeKart, float> imuneAte = new Dictionary<ArcadeKart, float>();
        static readonly float[] desvioBots = { 0.35f, 0.55f, 0.7f, 0.85f };
        public static void Imunizar(ArcadeKart k, float s) { if (k != null) imuneAte[k] = Time.time + s; }
        static bool BotDesvia(ArcadeKart k, ArcadeKart atacante)
        {
            if (atacante != null || ITMPista.EJogador(k) || k.GetComponent<ITMJogador2>() != null) return false;
            float ate;
            if (imuneAte.TryGetValue(k, out ate) && Time.time < ate) return true;
            if (ITMTacasAB.EmBoss || Random.value < desvioBots[Mathf.Clamp(ITMDificuldade.Atual, 0, 3)]) { imuneAte[k] = Time.time + 1.6f; return true; }
            return false;
        }

        public static void Atingir(ArcadeKart k, ArcadeKart atacante = null, string arma = null, float dur = 1.1f)
        {
            if (k == null) return;
            if (BotDesvia(k, atacante)) return;
            var it = k.GetComponent<ITMItens>();
            if (it != null) it.Atingido(atacante, arma, dur);
        }

        public static bool NoChao(Vector3 p, out Vector3 chao)
        {
            RaycastHit hit;
            if (Physics.Raycast(p + Vector3.up * 3f, Vector3.down, out hit, 12f, ~(1 << 2), QueryTriggerInteraction.Ignore)
                && hit.collider.GetComponentInParent<ArcadeKart>() == null)
            { chao = hit.point; return true; }
            chao = p; return false;
        }

        // Ecrã do jogador: um flash branco (trovoada) ou fumo cinzento que desaparece.
        public static void Ecra(Color cor, float dur)
        {
            if (ITMPista.Atual == null || ITMPista.Atual.Hud == null) return;
            var img = ITMUI.Img((RectTransform)ITMPista.Atual.Hud.transform, "Ecra", null, cor);
            var rt = img.rectTransform;
            rt.anchorMin = Vector2.zero; rt.anchorMax = Vector2.one; rt.offsetMin = Vector2.zero; rt.offsetMax = Vector2.zero;
            img.raycastTarget = false;
            img.transform.SetAsFirstSibling();
            var e = img.gameObject.AddComponent<ITMEcra>();
            e.cor = cor; e.dur = dur;
        }

        // ------------------------------------------------------------ BOLA
        // REMAKE: o próximo lançamento sai PARA TRÁS (o jogador largou o item a carregar em "trás")
        public static bool ParaTras;

        public static void Bola(ArcadeKart k)
        {
            var go = new GameObject("Bola");
            go.layer = 2;
            bool tras = ParaTras; ParaTras = false;
            Vector3 frente = k.transform.forward * (tras ? -1f : 1f); frente.y = 0f; frente.Normalize();
            Vector3 origem = k.transform.position + Vector3.up * 0.6f;
            float dist = 2.6f;
            RaycastHit hit;
            // se o kart estiver encostado a uma parede, a bola nasce mais perto (antes nascia dentro da parede)
            if (Physics.Raycast(origem, frente, out hit, 3.2f, ~(1 << 2), QueryTriggerInteraction.Ignore) && hit.collider.GetComponentInParent<ArcadeKart>() == null)
                dist = Mathf.Max(0.8f, hit.distance - 0.6f);
            go.transform.position = origem + frente * dist;
            Peca(PrimitiveType.Sphere, go.transform, Vector3.zero, Vector3.one * 1.0f, Color.white);
            for (int i = 0; i < 8; i++)
            {
                Vector3 d = Random.onUnitSphere * 0.47f;
                var m = Peca(PrimitiveType.Sphere, go.transform, d, new Vector3(0.28f, 0.28f, 0.28f), new Color(0.071f, 0.078f, 0.165f));
                m.transform.localRotation = Quaternion.LookRotation(d);
                m.transform.localScale = new Vector3(0.3f, 0.3f, 0.1f);
            }
            var b = go.AddComponent<ITMBola>();
            b.dono = k;
            b.dir = frente;
        }

        // ------------------------------------------------------------ MURO
        public static void Muro(ArcadeKart k)
        {
            Vector3 f = k.transform.forward; f.y = 0f; f.Normalize();
            Vector3 p = k.transform.position - f * 4f;
            Vector3 chao;
            NoChao(p, out chao);
            var go = new GameObject("Muro");
            go.layer = 2;
            go.transform.position = chao;
            go.transform.rotation = Quaternion.LookRotation(f, Vector3.up);
            var tijolos = new List<Transform>();
            for (int linha = 0; linha < 3; linha++)
                for (int i = 0; i < 5; i++)
                {
                    float x = -2f + i * 1.0f + (linha % 2 == 1 ? 0.5f : 0f);
                    if (linha % 2 == 1 && i == 4) continue;
                    var t = Peca(PrimitiveType.Cube, go.transform, new Vector3(x, 0.25f + linha * 0.48f, 0f), new Vector3(0.95f, 0.44f, 0.55f),
                        Color.Lerp(new Color(0.83f, 0.38f, 0.06f), new Color(0.7f, 0.25f, 0.05f), Random.value));
                    tijolos.Add(t.transform);
                }
            var col = go.AddComponent<BoxCollider>();
            col.isTrigger = true;
            col.center = new Vector3(0f, 0.75f, 0f);
            col.size = new Vector3(5.2f, 1.6f, 1f);
            var m = go.AddComponent<ITMMuro>();
            m.dono = k; m.tijolos = tijolos;
        }

        // ------------------------------------------------------------ FUMO
        public static void Fumo(ArcadeKart k)
        {
            Vector3 f = k.transform.forward; f.y = 0f; f.Normalize();
            Vector3 chao;
            NoChao(k.transform.position - f * 5f, out chao);
            var go = new GameObject("Fumo");
            go.layer = 2;
            go.transform.position = chao + Vector3.up * 1.0f;
            var bolas = new List<Renderer>();
            for (int i = 0; i < 16; i++)
            {
                Vector3 d = new Vector3(Random.Range(-3.6f, 3.6f), Random.Range(-0.6f, 1.6f), Random.Range(-2.4f, 2.4f));
                var s = GameObject.CreatePrimitive(PrimitiveType.Quad); s.name = "Nuvem"; s.layer = 2; Object.Destroy(s.GetComponent<Collider>());
                s.transform.SetParent(go.transform, false); s.transform.localPosition = d; s.transform.localScale = new Vector3(i % 2 == 0 ? 1f : -1f, 1f, 1f) * Random.Range(3f, 4.4f); s.AddComponent<ITMVirado>();
                var r = s.GetComponent<Renderer>(); r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                r.sharedMaterial = new Material(Shader.Find("Sprites/Default")) { mainTexture = ITMTransparencia.TexNuvem(), renderQueue = 3050 };
                bolas.Add(r);
            }
            var col = go.AddComponent<SphereCollider>();
            col.isTrigger = true;
            col.radius = 4.2f;
            var fu = go.AddComponent<ITMFumo>();
            fu.dono = k; fu.bolas = bolas;
        }

        // ------------------------------------------------------------ BOLA DE PICOS
        public static void Picos(ArcadeKart k)
        {
            var cl = Karts();
            ArcadeKart alvo = null;
            if (cl.Count > 0) alvo = cl[0] != k ? cl[0] : (cl.Count > 1 ? cl[1] : null);
            var go = new GameObject("Picos");
            go.layer = 2;
            go.transform.position = k.transform.position + Vector3.up * 3f;
            Peca(PrimitiveType.Sphere, go.transform, Vector3.zero, Vector3.one * 1.1f, new Color(0.48f, 0.12f, 0.82f));
            for (int i = 0; i < 14; i++)
            {
                Vector3 d = Random.onUnitSphere;
                var c = Peca(PrimitiveType.Capsule, go.transform, d * 0.6f, new Vector3(0.14f, 0.32f, 0.14f), new Color(0.65f, 0.3f, 1f));
                c.transform.localRotation = Quaternion.FromToRotation(Vector3.up, d);
            }
            for (int s = -1; s <= 1; s += 2)
            {
                var asa = Peca(PrimitiveType.Sphere, go.transform, new Vector3(s * 0.9f, 0.2f, 0f), new Vector3(1.1f, 0.12f, 0.5f), Color.white);
                asa.name = s < 0 ? "AsaE" : "AsaD";
            }
            var p = go.AddComponent<ITMPicos>();
            p.dono = k; p.alvo = alvo;
        }

        public static void Fogo(Vector3 p, float r)
        {
            for (int i = 0; i < 14; i++)
            {
                bool fumo = i >= 8; var c = fumo ? new Color(0.22f, 0.2f, 0.2f, 0.5f) : Color.Lerp(new Color(1f, 0.85f, 0.35f, 0.9f), new Color(1f, 0.35f, 0.08f, 0.85f), Random.value);
                var g = Mancha(p + Random.insideUnitSphere * r * 0.6f + Vector3.up * r * 0.3f, r * 0.4f, c); var cs = g.AddComponent<ITMCrescerSumir>();
                cs.ate = r * Random.Range(0.9f, 1.5f); cs.dur = fumo ? Random.Range(0.9f, 1.3f) : Random.Range(0.35f, 0.6f); cs.subir = fumo ? 2.2f : 1f;
            }
        }

        public static void Explosao(Vector3 p, float raio, ArcadeKart poupar, ArcadeKart alvo = null)
        {
            // 22/12: clarão macio + bolas de fogo e fumo (era uma bola amarela lisa que tapava o ecrã)
            var go = Mancha(p, 1f, new Color(1f, 0.72f, 0.3f, 0.85f)); Fogo(p, raio * 0.45f);
            go.name = "Explosao";
            go.AddComponent<ITMExplosao>().raio = raio;
            foreach (var k in Karts())
                if (k != null && k != poupar && (k.transform.position - p).sqrMagnitude < raio * raio)
                {
                    // o alvo fica ATORDOADO (mais tempo parado); quem estava ao lado só dá o pião normal
                    // v0.8: com escudo (ou lenda) não perde velocidade nenhuma (antes o escudo evitava o pião
                    // mas o salto da explosão punha a velocidade a zero: ficava lento na mesma)
                    var it = k.GetComponent<ITMItens>();
                    bool protegido = it != null && it.Protegido;
                    Atingir(k, poupar, "picos", k == alvo ? 1.8f : 1.0f);
                    if (k == alvo && !protegido && k.Rigidbody != null) k.Rigidbody.linearVelocity = Vector3.up * 6f;
                }
            if (ITMPista.Atual != null && ITMPista.Atual.KartJogador != null &&
                (ITMPista.Atual.KartJogador.transform.position - p).sqrMagnitude < 900f) ITMSons.Erro();
        }

        // ------------------------------------------------------------ TROVOADA
        public static void Trovoada(ArcadeKart k)
        {
            bool jogador = ITMPista.EJogador(k);
            foreach (var o in Karts())
            {
                if (o == null || o == k) continue;
                Raio(o.transform.position);
                Atingir(o, k, "trovoada");
            }
            if (jogador) ITMPista.Mensagem("TROVOADA!");
            else if (ITMPista.Atual != null && ITMPista.Atual.KartJogador != null) ITMPista.Mensagem("TROVOADA! (de outro kart)");
            Ecra(new Color(1f, 1f, 0.85f, 0.75f), 0.45f);
        }

        public static void Raio(Vector3 alvo)
        {
            var go = new GameObject("Raio");
            go.layer = 2;
            Vector3 a = alvo + Vector3.up * 14f;
            for (int i = 0; i < 4; i++)
            {
                Vector3 b = Vector3.Lerp(alvo + Vector3.up * 14f, alvo + Vector3.up * 0.5f, (i + 1) / 4f)
                            + (i < 3 ? new Vector3(Random.Range(-1.2f, 1.2f), 0f, Random.Range(-1.2f, 1.2f)) : Vector3.zero);
                var seg = Peca(PrimitiveType.Cube, go.transform, (a + b) * 0.5f, new Vector3(0.22f, (b - a).magnitude, 0.22f), new Color(1f, 0.93f, 0.4f, 1f), true);
                seg.transform.rotation = Quaternion.FromToRotation(Vector3.up, b - a);
                var halo = Peca(PrimitiveType.Cube, go.transform, (a + b) * 0.5f, new Vector3(0.7f, (b - a).magnitude, 0.7f), new Color(1f, 0.85f, 0.3f, 0.3f), true);
                halo.transform.rotation = seg.transform.rotation;
                a = b;
            }
            Object.Destroy(go, 0.35f);
        }

        // ------------------------------------------------------------ MODO LENDA
        public static void InicioLenda(ITMItens it)
        {
            ITMMoeda.Turbo(it.kart, 9f, 7f, "lenda");
            FimLenda(it);
            var go = new GameObject("Lenda");
            go.layer = 2;
            go.transform.SetParent(it.transform, false);
            go.transform.localPosition = new Vector3(0f, 0.8f, 0f);
            Peca(PrimitiveType.Sphere, go.transform, Vector3.zero, new Vector3(3.0f, 2.4f, 3.6f), new Color(1f, 0.85f, 0.2f, 0.25f), true).name = "Brilho";
            for (int i = 0; i < 6; i++)
                Peca(PrimitiveType.Sphere, go.transform, Vector3.zero, Vector3.one * 0.3f, new Color(1f, 1f, 0.8f, 0.95f), true).name = "Estrela";
        }

        public static void AtualizarLenda(ITMItens it)
        {
            var g = it.transform.Find("Lenda");
            if (g == null) return;
            float t = Time.time;
            int n = 0;
            foreach (Transform c in g)
            {
                var r = c.GetComponent<Renderer>();
                if (c.name == "Brilho")
                {
                    var cor = Color.HSVToRGB(Mathf.Repeat(t * 0.6f, 1f), 0.6f, 1f); cor.a = 0.22f + 0.08f * Mathf.Sin(t * 12f);
                    CorTransp(r, cor);
                }
                else
                {
                    float a = t * 5f + n * Mathf.PI / 3f;
                    c.localPosition = new Vector3(Mathf.Cos(a) * 1.7f, 0.4f + Mathf.Sin(t * 4f + n) * 0.4f, Mathf.Sin(a) * 2.0f);
                    n++;
                }
            }
            // quem toca num kart em modo lenda faz pião
            foreach (var o in Karts())
                if (o != null && o != it.kart && (o.transform.position - it.transform.position).sqrMagnitude < 2.6f * 2.6f) Atingir(o, it.kart, "lenda");
        }

        public static void FimLenda(ITMItens it)
        {
            var g = it.transform.Find("Lenda");
            if (g != null) Object.Destroy(g.gameObject);
        }
    }

    // Bola de futebol (corrigida): segue a pista para a frente (já não se perde nas curvas nem
    // volta para trás ao bater em lancis), persegue o kart mais próximo à frente e nunca acerta em quem a rematou.
    // Só ressalta em paredes a sério.
    public class ITMBola : MonoBehaviour
    {
        public ArcadeKart dono;
        public Vector3 dir;
        float vida = 7f;
        int ressaltos, idx = -1;

        void Start()
        {
            var pista = ITMPista.Atual;
            if (pista != null && pista.pontos != null && pista.pontos.Length > 1)
            {
                float d;
                idx = pista.MaisProximo(transform.position, -1, out d);
            }
        }

        void Update()
        {
            vida -= Time.deltaTime;
            if (vida <= 0f || ressaltos > 4) { Destroy(gameObject); return; }
            const float vel = 42f;
            Vector3 p = transform.position;
            Vector3 desejo = dir;

            // 1) seguir a linha da pista uns metros à frente
            var pista = ITMPista.Atual;
            if (pista != null && idx >= 0)
            {
                float dd;
                idx = pista.MaisProximo(p, idx, out dd);
                Vector3 alvoP = pista.PontoDaPista(idx + 4) - p;
                alvoP.y = 0f;
                if (alvoP.sqrMagnitude > 0.5f) desejo = alvoP.normalized;
            }

            // 2) se houver um kart à frente e perto, vai atrás dele
            ArcadeKart alvo = null;
            float melhor = 24f * 24f;
            foreach (var k in ITMPowerups.Karts())
            {
                if (k == null || k == dono) continue;
                Vector3 v = k.transform.position - p; v.y = 0f;
                float d2 = v.sqrMagnitude;
                if (d2 < melhor && d2 > 0.01f && Vector3.Dot(desejo, v.normalized) > 0.55f) { melhor = d2; alvo = k; }
            }
            if (alvo != null)
            {
                Vector3 v = alvo.transform.position - p; v.y = 0f;
                desejo = v.normalized;
            }
            dir = Vector3.RotateTowards(dir, desejo, 4f * Time.deltaTime, 0f);
            dir.y = 0f;
            if (dir.sqrMagnitude < 0.001f) dir = desejo;
            dir.Normalize();

            // 3) paredes a sério: ressalta (lancis e rampas já não contam)
            float passo = vel * Time.deltaTime;
            RaycastHit hit;
            if (Physics.SphereCast(p + Vector3.up * 0.2f, 0.4f, dir, out hit, passo + 0.2f, ~(1 << 2), QueryTriggerInteraction.Ignore)
                && hit.collider.GetComponentInParent<ArcadeKart>() == null && Mathf.Abs(hit.normal.y) < 0.35f)
            {
                var n = hit.normal; n.y = 0f; n.Normalize();
                dir = Vector3.Reflect(dir, n); dir.y = 0f; dir.Normalize();
                ressaltos++;
            }
            p += dir * passo;
            Vector3 chao;
            if (ITMPowerups.NoChao(p, out chao)) p.y = Mathf.Lerp(p.y, chao.y + 0.55f, Time.deltaTime * 14f);
            else p.y -= 8f * Time.deltaTime;
            transform.position = p;
            transform.Rotate(Vector3.Cross(Vector3.up, dir), 720f * Time.deltaTime, Space.World);

            // 4) acertou num kart?
            foreach (var k in ITMPowerups.Karts())
            {
                if (k == null || k == dono) continue;
                Vector3 d = k.transform.position + Vector3.up * 0.5f - p;
                if (Mathf.Abs(d.y) < 2.2f && new Vector2(d.x, d.z).sqrMagnitude < 2.0f * 2.0f)
                {
                    ITMPowerups.Atingir(k, dono, "bola");
                    Destroy(gameObject);
                    return;
                }
            }
        }
    }

    // Muro de tijolos largado atrás do kart. Quem bater faz pião e os tijolos voam.
    public class ITMMuro : MonoBehaviour
    {
        public ArcadeKart dono;
        public List<Transform> tijolos;
        float vida = 25f, criado, partido = -1f;
        readonly List<Vector3> vel = new List<Vector3>();

        void Start() { criado = Time.time; }

        void Update()
        {
            if (partido >= 0f)
            {
                partido += Time.deltaTime;
                for (int i = 0; i < tijolos.Count; i++)
                {
                    vel[i] += Vector3.down * 18f * Time.deltaTime;
                    tijolos[i].position += vel[i] * Time.deltaTime;
                    tijolos[i].Rotate(vel[i].z * 4f, 300f * Time.deltaTime, vel[i].x * 4f);
                }
                if (partido > 1.2f) Destroy(gameObject);
                return;
            }
            vida -= Time.deltaTime;
            if (vida <= 0f) Destroy(gameObject);
        }

        void OnTriggerEnter(Collider c)
        {
            if (partido >= 0f) return;
            var k = c.GetComponentInParent<ArcadeKart>();
            if (k == null || (k == dono && Time.time - criado < 1.5f)) return;
            ITMPowerups.Atingir(k, dono, "muro");
            partido = 0f;
            GetComponent<Collider>().enabled = false;
            foreach (var t in tijolos)
                vel.Add(new Vector3(Random.Range(-4f, 4f), Random.Range(4f, 8f), Random.Range(-4f, 4f)) + k.transform.forward * 6f);
        }
    }

    // Nuvem de fumo: quem passa fica às cegas e trava a fundo; os bots ficam a ziguezaguear.
    // (o grupo disse que o fumo "não fazia nada": agora verifica a distância a cada frame em vez de
    //  depender só do trigger, e o efeito é muito mais forte)
    public class ITMFumo : MonoBehaviour
    {
        public ArcadeKart dono;
        public List<Renderer> bolas;
        public float raio = 4.2f;
        float vida = 12f, criado;
        readonly HashSet<ArcadeKart> apanhados = new HashSet<ArcadeKart>();

        void Start() { criado = Time.time; }

        void Update()
        {
            vida -= Time.deltaTime;
            if (vida <= 0f) { Destroy(gameObject); return; }
            float a = Mathf.Clamp01(vida / 2f) * 0.94f; float cresce = Mathf.Clamp01((12f - vida) / 0.35f);
            for (int i = 0; i < bolas.Count; i++)
            {
                var t = bolas[i].transform;
                t.localPosition += new Vector3(Mathf.Sin(Time.time + i), 0.2f, Mathf.Cos(Time.time * 0.7f + i)) * 0.15f * Time.deltaTime;
                bolas[i].sharedMaterial.color = new Color(0.80f, 0.82f, 0.90f, a * cresce); float tom = 1f - 0.12f * (i % 3); bolas[i].sharedMaterial.color *= new Color(tom, tom, tom, 1f);
            }
            foreach (var k in ITMPowerups.Karts())
            {
                if (k == null) continue;
                Vector3 d = k.transform.position - transform.position;
                if (Mathf.Abs(d.y) < 4f && d.x * d.x + d.z * d.z < raio * raio) Apanhar(k);
            }
        }

        void OnTriggerEnter(Collider c)
        {
            var k = c.GetComponentInParent<ArcadeKart>();
            if (k != null) Apanhar(k);
        }

        void Apanhar(ArcadeKart k)
        {
            if ((k == dono && Time.time - criado < 2f) || apanhados.Contains(k)) return;
            apanhados.Add(k);
            var it = k.GetComponent<ITMItens>();
            if (it != null && it.Protegido) return;
            if (k.Rigidbody != null) k.Rigidbody.linearVelocity *= 0.45f;
            k.AddPowerup(new ArcadeKart.StatPowerup
            {
                PowerUpID = "fumo", MaxTime = 2.5f,
                modifiers = new ArcadeKart.Stats { TopSpeed = -9f, Acceleration = -1.5f }
            });
            var tonto = k.GetComponent<ITMTonto>();
            if (tonto == null) tonto = k.gameObject.AddComponent<ITMTonto>();
            tonto.Comecar(ITMPista.EJogador(k) ? 1.2f : 2.2f);
            if (ITMPista.EJogador(k))
            {
                ITMPowerups.Ecra(new Color(0.36f, 0.38f, 0.43f, 0.97f), 1.8f);   // V2.1r: o fumo dura menos (era 3,2 s)
                ITMPista.Mensagem("NÃO SE VÊ NADA!");
                ITMSons.Erro();
            }
        }
    }

    // Fica "tonto" uns segundos: o kart é empurrado para os lados (ziguezague) e perde aderência.
    public class ITMTonto : MonoBehaviour
    {
        float ate, fase;
        ArcadeKart k;

        public void Comecar(float dur) { ate = Time.time + dur; fase = Random.value * 6f; k = GetComponent<ArcadeKart>(); }

        void FixedUpdate()
        {
            if (k == null || Time.time > ate || k.Rigidbody == null) return;
            Vector3 lado = k.transform.right; lado.y = 0f;
            k.Rigidbody.AddForce(lado.normalized * Mathf.Sin(Time.time * 7f + fase) * 9f, ForceMode.Acceleration);
            k.Rigidbody.AddTorque(Vector3.up * Mathf.Sin(Time.time * 5f + fase) * 2.5f, ForceMode.Acceleration);
        }
    }

    // Bola de picos com asas: sai devagar e vai ACELERANDO até apanhar o 1.º lugar; quando chega,
    // pára por cima dele a crescer e a piscar a vermelho (aviso), depois cai e rebenta: o 1.º fica atordoado.
    public class ITMPicos : MonoBehaviour
    {
        public ArcadeKart dono, alvo;
        float vida = 22f, vel = 25f, pairar = -1f;
        bool aDescer, avisou;
        Renderer[] rends;
        MaterialPropertyBlock mpb;

        void Start() { rends = GetComponentsInChildren<Renderer>(); mpb = new MaterialPropertyBlock(); }

        void Update()
        {
            vida -= Time.deltaTime;
            if (vida <= 0f) { ITMPowerups.Explosao(transform.position, 4f, dono, alvo); Destroy(gameObject); return; }
            foreach (Transform c in transform)
                if (c.name.StartsWith("Asa")) c.localRotation = Quaternion.Euler(0f, 0f, Mathf.Sin(Time.time * 30f) * 30f * (c.name == "AsaE" ? 1f : -1f));
            transform.Rotate(0f, (200f + vel * 6f) * Time.deltaTime, 0f, Space.Self);
            if (alvo == null)
            {
                transform.position += (dono != null ? dono.transform.forward : Vector3.forward) * 40f * Time.deltaTime + Vector3.up * 2f * Time.deltaTime;
                if (vida < 18f) Destroy(gameObject);
                return;
            }
            // acelera aos poucos: 25 m/s -> 130 m/s (os karts andam a ~30)
            vel = Mathf.Min(130f, vel + 22f * Time.deltaTime);
            Vector3 p = transform.position, a = alvo.transform.position + Vector3.up * 0.6f;
            Vector3 plano = a - p; plano.y = 0f;
            if (!avisou && plano.magnitude < 70f)
            {
                avisou = true;
                if (ITMPista.EJogador(alvo)) { ITMPista.Mensagem("CUIDADO: BOLA DE PICOS!"); ITMSons.Erro(); }
            }
            if (pairar < 0f && !aDescer)
            {
                Vector3 ir = new Vector3(a.x, a.y + 7f, a.z);
                transform.position = Vector3.MoveTowards(p, ir, vel * Time.deltaTime);
                if (plano.magnitude < 3f) pairar = 0f;
            }
            else if (pairar >= 0f && !aDescer)
            {
                // aviso: segue o alvo por cima, cresce e pisca a vermelho
                pairar += Time.deltaTime;
                transform.position = Vector3.Lerp(transform.position, new Vector3(a.x, a.y + 6f, a.z), Time.deltaTime * 12f);
                float k = Mathf.Clamp01(pairar / 0.7f);
                transform.localScale = Vector3.one * (1f + k * 1.2f + Mathf.Sin(pairar * 40f) * 0.08f);
                Piscar(Mathf.Repeat(pairar * 8f, 1f) < 0.5f ? new Color(1f, 0.1f, 0.1f) : Color.white);
                if (pairar > 0.7f) aDescer = true;
            }
            else
            {
                transform.position = Vector3.MoveTowards(p, a, 45f * Time.deltaTime);
                if ((transform.position - a).magnitude < 1.2f)
                {
                    ITMPowerups.Explosao(a, 5f, dono, alvo);
                    if (ITMPista.EJogador(alvo)) { ITMPista.Mensagem("ATORDOADO PELA BOLA DE PICOS!"); ITMPowerups.Ecra(new Color(1f, 0.3f, 0.2f, 0.6f), 0.9f); }
                    Destroy(gameObject);
                }
            }
        }

        void Piscar(Color c)
        {
            if (rends == null) return;
            foreach (var r in rends)
            {
                if (r == null) continue;
                r.GetPropertyBlock(mpb);
                mpb.SetColor("_BaseColor", c); mpb.SetColor("_Color", c); mpb.SetColor("_EmissionColor", c * 1.5f);
                r.SetPropertyBlock(mpb);
            }
        }
    }

    public class ITMExplosao : MonoBehaviour
    {
        public float raio = 4f;
        float t;
        Renderer r;

        void Start() { r = GetComponent<Renderer>(); }

        void Update()
        {
            t += Time.deltaTime;
            float k = t / 0.5f;
            if (k >= 1f) { Destroy(gameObject); return; }
            transform.localScale = Vector3.one * raio * 2f * Mathf.Sqrt(k);
            ITMPowerups.CorTransp(r, Color.Lerp(new Color(1f, 0.9f, 0.4f, 0.9f), new Color(0.9f, 0.3f, 0.05f, 0f), k));
        }
    }

    // Camada de cor por cima do ecrã que desaparece (flash da trovoada, fumo).
    public class ITMEcra : MonoBehaviour
    {
        public Color cor;
        public float dur = 1f;
        float t;
        Image img;

        void Start() { img = GetComponent<Image>(); }

        void Update()
        {
            t += Time.unscaledDeltaTime;
            float k = t / dur;
            if (k >= 1f) { Destroy(gameObject); return; }
            var c = cor; c.a = cor.a * (1f - k * k);
            img.color = c;
        }
    }
}
