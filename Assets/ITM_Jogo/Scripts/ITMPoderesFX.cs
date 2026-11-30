using System.Collections;
using System.Collections.Generic;
using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // v0.9o MECÂNICAS NOVAS DOS PODERES (inspiradas no Angry Birds Go, uma por personagem a partir do Super Raro):
    //  ONDA (rebenta à volta) · INTANGÍVEL (atravessa tudo) · BOLHA ÍMAN (protege e puxa as moedas) · BOMBA (rebenta numa
    //  área à frente) · TORNADO (em linha pela estrada) · BOLA ROLANTE (empurra para os lados) · ÓRBITA (ovos à volta) ·
    //  LASER (acerta em todos à frente) · LAVA (rasto atrás) · HIPNOSE (os da frente aos ziguezagues) · NUVEM (trovoada
    //  por cima de si) · TEMPO PARADO (os outros em câmara lenta) · VOO (por cima da pista) · MERGULHO (para a frente do
    //  kart da frente). Tudo feito com peças simples, como os outros power-ups.
    public static class ITMPoderesFX
    {
        // ------------------------------------------------------------ ajudas
        static readonly Dictionary<ArcadeKart, float> isentoAte = new Dictionary<ArcadeKart, float>();
        // a voar / a mergulhar: a pista não conta como "fora da pista" nem "preso"
        public static bool Isento(ArcadeKart k) { float t; return k != null && isentoAte.TryGetValue(k, out t) && Time.time < t; }

        static IEnumerable<ArcadeKart> Outros(ArcadeKart k)
        {
            foreach (var o in ITMPowerups.Karts()) if (o != null && o != k) yield return o;
        }

        static GameObject Raiz(string nome, Transform pai)
        {
            var g = new GameObject(nome);
            g.layer = 2;
            if (pai != null) { g.transform.SetParent(pai, false); g.transform.localPosition = Vector3.zero; }
            return g;
        }

        static GameObject P(PrimitiveType t, Transform pai, Vector3 pos, Vector3 esc, Color c, bool transp = false)
        {
            return ITMPowerups.Peca(t, pai, pos, esc, c, transp);
        }

        // velocidade extra sem chama nem empurrão (para os poderes que duram muito)
        static void MaisVelocidade(ArcadeKart k, float extra, float dur, string id)
        {
            k.AddPowerup(new ArcadeKart.StatPowerup
            {
                PowerUpID = id, MaxTime = dur,
                modifiers = new ArcadeKart.Stats { TopSpeed = extra, Acceleration = extra }
            });
        }

        static bool EJogador(ArcadeKart k) { return ITMPista.EJogador(k) || (k != null && k.GetComponent<ITMJogador2>() != null); }

        // anda 'metros' pela estrada a partir do ponto i (para a frente)
        static int AndarPista(ITMPista p, int i, float metros)
        {
            int n = p.pontos.Length;
            float d = 0f;
            for (int k = 0; k < n && d < metros; k++)
            {
                int j = (i + 1) % n;
                if (p.fimIdx > 0 && j > p.fimIdx) break;
                d += Vector3.Distance(p.pontos[i], p.pontos[j]);
                i = j;
            }
            return i;
        }

        // distância pela estrada de a até b (só para a frente; -1 se b está atrás ou longe demais)
        static float DistanciaFrente(ITMPista p, int a, int b, float max)
        {
            int n = p.pontos.Length;
            float d = 0f;
            int i = a;
            for (int k = 0; k < n && d <= max; k++)
            {
                if (i == b) return d;
                int j = (i + 1) % n;
                d += Vector3.Distance(p.pontos[i], p.pontos[j]);
                i = j;
            }
            return -1f;
        }

        static int Idx(ITMPista p, Vector3 pos) { float d; return p.MaisProximo(pos, -1, out d); }

        // ------------------------------------------------------------ 1. ONDA (Bomb): rebenta à volta + turbo pequeno
        public static void Onda(ITMItens it, float raio, float turbo)
        {
            var k = it.kart;
            ITMPowerups.Explosao(k.transform.position + Vector3.up * 0.6f, raio, k);
            if (turbo > 0f) ITMMoeda.Turbo(k, turbo, 1.2f, "item");
        }

        // ------------------------------------------------------------ 2. INTANGÍVEL (.PNG Guy): atravessa karts e não leva com nada
        public static void Intangivel(ITMItens it, float dur)
        {
            var k = it.kart;
            it.imuneT = Mathf.Max(it.imuneT, dur);
            var meus = k.GetComponentsInChildren<Collider>();
            var pares = new List<KeyValuePair<Collider, Collider>>();
            foreach (var o in Outros(k))
                foreach (var a in meus)
                    foreach (var b in o.GetComponentsInChildren<Collider>())
                        if (a != null && b != null && !a.isTrigger && !b.isTrigger) { Physics.IgnoreCollision(a, b, true); pares.Add(new KeyValuePair<Collider, Collider>(a, b)); }
            // pisca (meio transparente) enquanto dura
            var rends = new List<Renderer>();
            foreach (var r in k.GetComponentsInChildren<Renderer>()) if (r.enabled && !(r is ParticleSystemRenderer) && !(r is TrailRenderer)) rends.Add(r);
            var g = Raiz("Poder_Intangivel", k.transform);
            ITMDurante.Correr(g, dur, t =>
            {
                bool ver = Mathf.Repeat(t * 14f, 1f) < 0.55f || t > dur - 0.05f;
                foreach (var r in rends) if (r != null) r.enabled = ver;
            }, () =>
            {
                foreach (var r in rends) if (r != null) r.enabled = true;
                foreach (var pr in pares) if (pr.Key != null && pr.Value != null) Physics.IgnoreCollision(pr.Key, pr.Value, false);
            });
        }

        // ------------------------------------------------------------ 3. BOLHA ÍMAN (Stella): protege de tudo e puxa as moedas
        public static void BolhaIma(ITMItens it, float dur, float raio)
        {
            var k = it.kart;
            it.imuneT = Mathf.Max(it.imuneT, dur);
            var moedas = Object.FindObjectsByType<ITMMoeda>(FindObjectsSortMode.InstanceID);
            var g = Raiz("Poder_Bolha", k.transform);
            var b = P(PrimitiveType.Sphere, g.transform, new Vector3(0, 0.7f, 0), new Vector3(3.2f, 2.8f, 3.6f), new Color(1f, 0.6f, 0.95f, 0.3f), true);
            ITMDurante.Correr(g, dur, t =>
            {
                float s = 1f + 0.05f * Mathf.Sin(t * 9f);
                b.transform.localScale = new Vector3(3.2f, 2.8f, 3.6f) * s;
                foreach (var m in moedas)
                    if (m != null && (m.transform.position - k.transform.position).sqrMagnitude < raio * raio) m.Apanhar(k);
            });
        }

        // ------------------------------------------------------------ 4. BOMBA (Matilda): voa pela estrada e rebenta numa área
        public static void Bomba(ITMItens it, float raio, Color cor)
        {
            var k = it.kart;
            var g = Raiz("Poder_Bomba", null);
            g.transform.position = k.transform.position + Vector3.up * 1.2f + k.transform.forward * 2.5f;
            var corpo = P(PrimitiveType.Cube, g.transform, Vector3.zero, new Vector3(1.4f, 2.0f, 0.12f), cor);
            P(PrimitiveType.Sphere, g.transform, Vector3.zero, Vector3.one * 2.6f, new Color(cor.r, cor.g, cor.b, 0.25f), true);
            var bm = g.AddComponent<ITMProjetilPista>();
            bm.dono = k; bm.vel = 36f; bm.vida = 1.6f; bm.raioToque = 3.5f; bm.altura = 1.4f; bm.arco = 3f;
            bm.aoAcabar = p => ITMPowerups.Explosao(p, raio, k);
            bm.aoAndar = t => corpo.transform.localRotation = Quaternion.Euler(0, t * 720f, 0);
        }

        // ------------------------------------------------------------ 5. TORNADO (Hal): segue a estrada e faz rodar quem apanha
        public static void Tornado(ITMItens it, float metros, Color cor, bool atravessa = true)
        {
            var k = it.kart;
            var g = Raiz("Poder_Tornado", null);
            g.transform.position = k.transform.position + k.transform.forward * 3f;
            var anel = new List<Transform>();
            for (int i = 0; i < 6; i++)
            {
                float s = 1.2f + i * 0.55f;
                var a = P(PrimitiveType.Cylinder, g.transform, new Vector3(0, 0.4f + i * 0.75f, 0), new Vector3(s, 0.35f, s), new Color(cor.r, cor.g, cor.b, 0.45f - i * 0.04f), true);
                anel.Add(a.transform);
            }
            var tp = g.AddComponent<ITMProjetilPista>();
            tp.dono = k; tp.vel = 30f; tp.vida = metros / 30f; tp.raioToque = 3f; tp.atravessa = atravessa; tp.altura = 0.1f;
            tp.aoAndar = t =>
            {
                for (int i = 0; i < anel.Count; i++)
                    if (anel[i] != null) anel[i].localPosition = new Vector3(Mathf.Sin(t * 9f + i) * 0.25f * i, 0.4f + i * 0.75f, Mathf.Cos(t * 9f + i) * 0.25f * i);
                g.transform.Rotate(0, 900f * Time.deltaTime, 0);
            };
        }

        // ------------------------------------------------------------ 6. BOLA ROLANTE (Bubbles): coxinha gigante que empurra
        public static void BolaRolante(ITMItens it, float dur)
        {
            var k = it.kart;
            it.imuneT = Mathf.Max(it.imuneT, dur);
            MaisVelocidade(k, 3f, dur, "bola_rolante");
            var g = Raiz("Poder_BolaRolante", k.transform);
            var rolo = Raiz("Rolo", g.transform); rolo.transform.localPosition = new Vector3(0, 1.4f, 0);
            P(PrimitiveType.Sphere, rolo.transform, Vector3.zero, new Vector3(3.4f, 3.4f, 3.4f), new Color(0.86f, 0.55f, 0.2f, 0.85f), true);
            for (int i = 0; i < 10; i++)   // migalhas da crosta
                P(PrimitiveType.Cube, rolo.transform, Random.onUnitSphere * 1.6f, Vector3.one * 0.35f, new Color(0.7f, 0.4f, 0.12f));
            var jaAtingidos = new HashSet<ArcadeKart>();
            ITMDurante.Correr(g, dur, t =>
            {
                float v = k.Rigidbody != null ? k.Rigidbody.linearVelocity.magnitude : 10f;
                rolo.transform.Rotate(Vector3.right, v * 40f * Time.deltaTime, Space.Self);
                foreach (var o in Outros(k))
                {
                    Vector3 d = o.transform.position - k.transform.position; d.y = 0f;
                    if (d.sqrMagnitude > 3.4f * 3.4f || jaAtingidos.Contains(o)) continue;
                    jaAtingidos.Add(o);
                    var lado = Vector3.Dot(d, k.transform.right) >= 0f ? k.transform.right : -k.transform.right;
                    if (o.Rigidbody != null) o.Rigidbody.linearVelocity += lado * 9f + Vector3.up * 3f;
                    ITMPowerups.Atingir(o, k, "bola_rolante", 1.1f);
                }
            });
        }

        // ------------------------------------------------------------ 7. ÓRBITA (Corporal Pig): ovos a girar à volta
        public static void Orbita(ITMItens it, float dur)
        {
            var k = it.kart;
            MaisVelocidade(k, 2.5f, dur, "orbita");   // ~ +10 %
            var g = Raiz("Poder_Orbita", k.transform);
            var ovos = new List<Transform>();
            for (int i = 0; i < 3; i++)
            {
                var o = P(PrimitiveType.Sphere, g.transform, Vector3.zero, new Vector3(0.75f, 0.95f, 0.75f), new Color(0.95f, 0.92f, 0.8f));
                for (int m = 0; m < 3; m++) P(PrimitiveType.Sphere, o.transform, Random.onUnitSphere * 0.42f, Vector3.one * 0.25f, new Color(0.3f, 0.6f, 0.25f));
                ovos.Add(o.transform);
            }
            var proximo = new Dictionary<ArcadeKart, float>();
            ITMDurante.Correr(g, dur, t =>
            {
                for (int i = 0; i < ovos.Count; i++)
                {
                    float a = t * 6f + i * Mathf.PI * 2f / 3f;
                    ovos[i].localPosition = new Vector3(Mathf.Cos(a) * 2.6f, 0.7f + 0.15f * Mathf.Sin(t * 8f + i), Mathf.Sin(a) * 2.6f);
                }
                foreach (var o in Outros(k))
                {
                    float ate;
                    if (proximo.TryGetValue(o, out ate) && Time.time < ate) continue;
                    if ((o.transform.position - k.transform.position).sqrMagnitude < 3.2f * 3.2f)
                    {
                        proximo[o] = Time.time + 2f;
                        ITMPowerups.Atingir(o, k, "orbita", 1.1f);
                    }
                }
            });
        }

        // ------------------------------------------------------------ 8. LASER (Mecha Dino): todos os que estão até X m à frente
        public static void Laser(ITMItens it, float metros)
        {
            var k = it.kart;
            var p = ITMPista.Atual;
            if (p == null || p.pontos == null || p.pontos.Length < 2) return;
            int a = Idx(p, k.transform.position), b = AndarPista(p, a, metros);
            var g = Raiz("Poder_Laser", null);
            var lr = g.AddComponent<LineRenderer>();
            var pts = new List<Vector3> { k.transform.position + Vector3.up * 1f };
            for (int i = a, c = 0; c < p.pontos.Length; c++) { pts.Add(p.pontos[i] + Vector3.up * 1f); if (i == b) break; i = (i + 1) % p.pontos.Length; }
            lr.positionCount = pts.Count; lr.SetPositions(pts.ToArray());
            lr.startWidth = 1.1f; lr.endWidth = 0.6f;
            lr.sharedMaterial = ITMPowerups.Transp();
            lr.startColor = new Color(1f, 0.25f, 0.2f, 0.95f); lr.endColor = new Color(1f, 0.6f, 0.3f, 0.6f);
            lr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            ITMDurante.Correr(g, 0.45f, t => { float f = 1f - t / 0.45f; lr.widthMultiplier = f; });
            foreach (var o in Outros(k))
            {
                int io = Idx(p, o.transform.position);
                if (DistanciaFrente(p, a, io, metros) >= 0f) ITMPowerups.Atingir(o, k, "laser", 1.4f);
            }
            if (EJogador(k)) ITMPowerups.Ecra(new Color(1f, 0.3f, 0.2f, 0.35f), 0.25f);
        }

        // ------------------------------------------------------------ 9. RASTO DE LAVA (Red): turbo que deixa lava atrás
        public static void Lava(ITMItens it, float forca, float dur, float vidaLava)
        {
            var k = it.kart;
            ITMMoeda.Turbo(k, forca, dur, "item");
            var g = Raiz("Poder_Lava", k.transform);
            float proxima = 0f;
            ITMDurante.Correr(g, dur, t =>
            {
                if (t < proxima) return;
                proxima = t + 0.12f;
                Vector3 chao;
                ITMPowerups.NoChao(k.transform.position - k.transform.forward * 1.6f, out chao);
                var poca = Raiz("Lava", null);
                poca.transform.position = chao + Vector3.up * 0.05f;
                var disco = P(PrimitiveType.Cylinder, poca.transform, Vector3.zero, new Vector3(2.2f, 0.04f, 2.2f), new Color(1f, 0.38f, 0.05f, 0.9f), true);
                P(PrimitiveType.Sphere, poca.transform, new Vector3(0, 0.2f, 0), new Vector3(1.4f, 0.35f, 1.4f), new Color(1f, 0.8f, 0.2f, 0.6f), true);
                var ja = new HashSet<ArcadeKart>();
                ITMDurante.Correr(poca, vidaLava, u =>
                {
                    float f = Mathf.Clamp01((vidaLava - u) / 0.6f);
                    poca.transform.localScale = Vector3.one * (0.6f + 0.4f * f);
                    foreach (var o in Outros(k))
                    {
                        if (ja.Contains(o)) continue;
                        Vector3 d = o.transform.position - poca.transform.position; d.y = 0f;
                        if (d.sqrMagnitude < 1.8f * 1.8f) { ja.Add(o); ITMPowerups.Atingir(o, k, "lava", 1.2f); }
                    }
                }, null, true);
            });
        }

        // ------------------------------------------------------------ 10. HIPNOSE (Mentelisa): os 3 da frente aos ziguezagues
        public static void Hipnose(ITMItens it, int quantos, float dur)
        {
            var k = it.kart;
            var cl = ITMPowerups.Karts();
            int eu = cl.IndexOf(k);
            int feitos = 0;
            // V2.1j: apanha os da FRENTE; se fores em 1.º (ou não houver ninguém à frente), apanha os de TRÁS mais perto
            var alvos = new List<ArcadeKart>();
            for (int i = eu - 1; i >= 0 && alvos.Count < quantos; i--) if (cl[i] != null && cl[i] != k) alvos.Add(cl[i]);
            for (int i = eu + 1; i < cl.Count && alvos.Count < quantos; i++) if (i >= 0 && cl[i] != null && cl[i] != k) alvos.Add(cl[i]);
            if (eu < 0) foreach (var o2 in Outros(k)) if (alvos.Count < quantos) alvos.Add(o2);
            foreach (var o in alvos)
            {
                feitos++;
                var io = o.GetComponent<ITMItens>();
                if (io != null && io.Protegido) continue;
                var g = Raiz("Hipnose", o.transform);
                var espiral = Raiz("Espiral", g.transform); espiral.transform.localPosition = new Vector3(0, 2.6f, 0);
                P(PrimitiveType.Cylinder, espiral.transform, Vector3.zero, new Vector3(1.4f, 0.03f, 1.4f), new Color(0.65f, 0.25f, 1f, 0.85f), true);
                P(PrimitiveType.Cube, espiral.transform, new Vector3(0, 0.05f, 0), new Vector3(1.3f, 0.02f, 0.18f), Color.white, true);
                P(PrimitiveType.Cube, espiral.transform, new Vector3(0, 0.05f, 0), new Vector3(0.18f, 0.02f, 1.3f), Color.white, true);
                // V2.1j: a hipnose fazia quase nada (-4 e um empurrão minúsculo). Agora: perde 35 % da velocidade máxima,
                // anda aos ZIGUEZAGUES a sério (empurrão lateral forte + o kart abana o nariz) e o ecrã do jogador roda a roxo
                MaisVelocidade(o, -o.baseStats.TopSpeed * 0.35f, dur, "hipnose");
                float fase = Random.value * 6f;
                bool jog = EJogador(o);
                if (jog) ITMPowerups.Ecra(new Color(0.65f, 0.25f, 1f, 0.45f), 1.2f);
                ITMDurante.Correr(g, dur, t =>
                {
                    espiral.transform.Rotate(0, 400f * Time.deltaTime, 0);
                    var rb = o.Rigidbody;
                    if (rb == null) return;
                    float s = Mathf.Sin(t * 3.2f + fase);
                    rb.linearVelocity += o.transform.right * (s * 34f * Time.deltaTime);
                    rb.MoveRotation(rb.rotation * Quaternion.Euler(0, Mathf.Cos(t * 3.2f + fase) * 90f * Time.deltaTime, 0));
                });
            }
            if (EJogador(k)) ITMPista.Mensagem(feitos > 0 ? "HIPNOSE!" : "NINGUÉM À FRENTE");
        }

        // ------------------------------------------------------------ 11. NUVEM (Terence): trovoada por cima de si
        public static void Nuvem(ITMItens it, float dur, float raio)
        {
            var k = it.kart;
            ITMMoeda.Turbo(k, 11f, 2f, "item");
            var g = Raiz("Poder_Nuvem", k.transform);
            var nuvem = Raiz("Nuvem", g.transform); nuvem.transform.localPosition = new Vector3(0, 5f, 0);
            for (int i = 0; i < 7; i++)
                P(PrimitiveType.Sphere, nuvem.transform, new Vector3(Random.Range(-1.8f, 1.8f), Random.Range(-0.3f, 0.5f), Random.Range(-1.4f, 1.4f)),
                  Vector3.one * Random.Range(1.4f, 2.2f), new Color(0.32f, 0.33f, 0.4f, 0.85f), true);
            for (int i = 0; i < 8; i++)   // moscas (é o João o Sujo)
                P(PrimitiveType.Sphere, nuvem.transform, Random.insideUnitSphere * 2.2f, Vector3.one * 0.14f, new Color(0.08f, 0.08f, 0.08f)).name = "Mosca";
            float proximo = 0.3f;
            ITMDurante.Correr(g, dur, t =>
            {
                nuvem.transform.localPosition = new Vector3(0, 5f + 0.25f * Mathf.Sin(t * 3f), 0);
                foreach (Transform m in nuvem.transform)
                    if (m.name == "Mosca") m.localPosition += Random.insideUnitSphere * 6f * Time.deltaTime;
                if (t < proximo) return;
                proximo = t + 0.7f;
                foreach (var o in Outros(k))
                    if ((o.transform.position - k.transform.position).sqrMagnitude < raio * raio)
                    {
                        ITMPowerups.Raio(o.transform.position);
                        ITMPowerups.Atingir(o, k, "trovoada", 1.1f);
                    }
            });
        }

        // ------------------------------------------------------------ 12. TEMPO PARADO (Chuck): os outros em câmara lenta
        public static void TempoParado(ITMItens it, float dur)
        {
            var k = it.kart;
            it.lendaT = Mathf.Max(it.lendaT, dur); ITMPowerups.InicioLenda(it);
            var lentos = new List<ArcadeKart>();
            foreach (var o in Outros(k))
            {
                var io = o.GetComponent<ITMItens>();
                if (io != null && io.Protegido) continue;
                lentos.Add(o);
                MaisVelocidade(o, -12f, dur, "tempo_parado");
            }
            bool vitimaJogador = false;
            foreach (var o in lentos) if (EJogador(o)) vitimaJogador = true;
            if (EJogador(k)) ITMPowerups.Ecra(new Color(0.55f, 0.35f, 1f, 0.22f), dur);
            else if (vitimaJogador) ITMPowerups.Ecra(new Color(0.3f, 0.2f, 0.6f, 0.45f), dur);
            var g = Raiz("Poder_TempoParado", null);
            ITMDurante.Correr(g, dur, t =>
            {
                foreach (var o in lentos)
                {
                    if (o == null || o.Rigidbody == null) continue;
                    var v = o.Rigidbody.linearVelocity;
                    var plano = new Vector3(v.x, 0f, v.z);
                    if (plano.magnitude > 7f) o.Rigidbody.linearVelocity = plano.normalized * 7f + Vector3.up * v.y;
                }
            });
        }

        // ------------------------------------------------------------ 13. VOO (King Pig): por cima da pista, piloto automático
        public static void Voo(ITMItens it, float dur)
        {
            var p = ITMPista.Atual;
            if (p == null || p.pontos == null || p.pontos.Length < 2) { ITMMoeda.Turbo(it.kart, 14f, 3f, "item"); return; }
            it.imuneT = Mathf.Max(it.imuneT, dur + 0.6f);
            var k = it.kart;
            var g = Raiz("Poder_Voo", k.transform);
            foreach (float s in new[] { -1f, 1f })   // asas de chama azul
            {
                var asa = P(PrimitiveType.Sphere, g.transform, new Vector3(s * 1.9f, 1.2f, -0.3f), new Vector3(2.6f, 0.15f, 1.2f), new Color(0.35f, 0.7f, 1f, 0.7f), true);
                asa.name = "Asa";
            }
            float v0 = k.Rigidbody != null ? k.Rigidbody.linearVelocity.magnitude : 20f;
            it.StartCoroutine(PeloAr(k, p, Mathf.Max(v0 * 1.35f, 42f), dur, 4.5f, -1, null, g));   // V2.1r: voar passa a ser 35 % mais rápido (testers: era mais lento que conduzir)
        }

        // ------------------------------------------------------------ 14. MERGULHO (Gavião): para a frente do kart da frente
        public static void Mergulho(ITMItens it)
        {
            var k = it.kart;
            var p = ITMPista.Atual;
            var cl = ITMPowerups.Karts();
            int eu = cl.IndexOf(k);
            if (p == null || p.pontos == null || eu <= 0) { ITMMoeda.Turbo(k, 15f, 3f, "item"); if (EJogador(k)) ITMPista.Mensagem("JÁ VAIS EM 1.º: TURBO!"); return; }
            var alvo = cl[eu - 1];
            int destino = AndarPista(p, Idx(p, alvo.transform.position), 8f);
            it.imuneT = Mathf.Max(it.imuneT, 1.4f);
            float v0 = k.Rigidbody != null ? k.Rigidbody.linearVelocity.magnitude : 20f;
            it.StartCoroutine(PeloAr(k, p, Mathf.Max(v0, 28f), 0.7f, 6f, destino, alvo, null));
        }

        // ------------------------------------------------------------ 15. IPPON (Kuma, V2.1p): agarra o kart da frente e
        // atira-o POR CIMA DE SI, em arco com uma cambalhota, para 7 m atrás de si (o Kuma não voa: fica no chão e ganha um turbo)
        public static void Ippon(ITMItens it)
        {
            var k = it.kart;
            var p = ITMPista.Atual;
            var cl = ITMPowerups.Karts();
            int eu = cl.IndexOf(k);
            if (p == null || p.pontos == null || eu <= 0) { ITMMoeda.Turbo(k, 13f, 2f, "item"); if (EJogador(k)) ITMPista.Mensagem("JÁ VAIS EM 1.º: TURBO!"); return; }
            var alvo = cl[eu - 1];
            if (alvo == null || (alvo.transform.position - k.transform.position).sqrMagnitude > 40f * 40f)
            { ITMMoeda.Turbo(k, 13f, 2f, "item"); if (EJogador(k)) ITMPista.Mensagem("NINGUÉM A 40 m: TURBO!"); return; }
            var ita = alvo.GetComponent<ITMItens>();
            if (ita != null && ita.Protegido) { if (EJogador(k)) ITMPista.Mensagem("DEFENDEU O IPPON!"); return; }
            if (EJogador(k)) ITMPista.Mensagem("IPPON!");
            it.StartCoroutine(Projetar(k, alvo, p));
        }

        static int AndarPistaTras(ITMPista p, int i, float metros)
        {
            int n = p.pontos.Length; float d = 0f;
            for (int k = 0; k < n && d < metros; k++)
            {
                int j = i - 1; if (j < 0) { if (p.fimIdx > 0) break; j = n - 1; }
                d += Vector3.Distance(p.pontos[i], p.pontos[j]); i = j;
            }
            return i;
        }

        static IEnumerator Projetar(ArcadeKart k, ArcadeKart alvo, ITMPista p)
        {
            var rb = alvo.Rigidbody;
            if (rb == null) yield break;
            const float dur = 0.65f;
            isentoAte[alvo] = Time.time + dur + 1f;
            var restricoes = rb.constraints;
            rb.linearVelocity = Vector3.zero; rb.angularVelocity = Vector3.zero;
            rb.constraints = RigidbodyConstraints.FreezeAll;
            Vector3 a0 = alvo.transform.position; Quaternion r0 = alvo.transform.rotation;
            int n = p.pontos.Length;
            float t = 0f; Vector3 fim = a0; Vector3 dir = alvo.transform.forward;
            while (t < dur && alvo != null && k != null)
            {
                t += Time.deltaTime;
                float u = Mathf.Clamp01(t / dur);
                int iDest = AndarPistaTras(p, Idx(p, k.transform.position), 7f);   // segue o Kuma (ele continua a andar)
                fim = p.pontos[iDest] + Vector3.up * 0.6f;
                Vector3 d = p.pontos[(iDest + 2) % n] - p.pontos[iDest]; d.y = 0f;
                if (d.sqrMagnitude > 0.0001f) dir = d.normalized;
                Vector3 pos = Vector3.Lerp(a0, fim, u) + Vector3.up * (Mathf.Sin(u * Mathf.PI) * 4.5f);
                var rot = Quaternion.Slerp(r0, Quaternion.LookRotation(dir, Vector3.up), u) * Quaternion.Euler(u * 360f, 0f, 0f);   // cambalhota
                alvo.transform.SetPositionAndRotation(pos, rot);
                rb.position = pos; rb.rotation = rot;
                yield return null;
            }
            if (alvo == null) yield break;
            alvo.transform.rotation = Quaternion.LookRotation(dir, Vector3.up); rb.rotation = alvo.transform.rotation;
            rb.constraints = restricoes;
            rb.linearVelocity = dir * 4f;
            ITMPowerups.Atingir(alvo, k, "ippon", 1.4f);
            ITMPista.AcertarAgente(alvo, alvo.transform.position, dir);
            if (k != null) ITMMoeda.Turbo(k, 9f, 1f, "item");
        }

        // anda pelo ar ao longo da estrada (VOO: 'dur' segundos à velocidade v; MERGULHO: em 'dur' segundos até ao ponto
        // 'destino', em arco) e no fim volta ao chão com a velocidade para a frente
        static IEnumerator PeloAr(ArcadeKart k, ITMPista p, float v, float dur, float alto, int destino, ArcadeKart alvo, GameObject visual)
        {
            var rb = k.Rigidbody;
            if (rb == null) yield break;
            var restricoes = rb.constraints;
            isentoAte[k] = Time.time + dur + 1f;
            rb.linearVelocity = Vector3.zero; rb.angularVelocity = Vector3.zero;
            rb.constraints = RigidbodyConstraints.FreezeAll;
            int n = p.pontos.Length;
            int i = Idx(p, k.transform.position);
            Vector3 inicio = k.transform.position;
            Vector3 fimP = destino >= 0 ? p.pontos[destino] : Vector3.zero;
            float andado = 0f, t = 0f;
            Vector3 pos = inicio, dir = k.transform.forward;
            while (t < dur && k != null)
            {
                t += Time.deltaTime;
                float u = Mathf.Clamp01(t / dur);
                if (destino >= 0)
                {
                    // mergulho: arco direto até à frente do outro kart
                    Vector3 novo = Vector3.Lerp(inicio, fimP + Vector3.up * 0.6f, u) + Vector3.up * (Mathf.Sin(u * Mathf.PI) * alto);
                    Vector3 d = novo - pos; d.y = 0f;
                    if (d.sqrMagnitude > 0.0001f) dir = d.normalized;
                    pos = novo;
                }
                else
                {
                    // voo: segue a linha da estrada, sobe no início e desce no fim
                    andado += v * Time.deltaTime;
                    while (andado > 0f)
                    {
                        int j = (i + 1) % n;
                        if (p.fimIdx > 0 && j > p.fimIdx) { andado = 0f; break; }
                        float seg = Vector3.Distance(p.pontos[i], p.pontos[j]);
                        if (andado < seg) break;
                        andado -= seg; i = j;
                    }
                    int jn = (i + 1) % n;
                    float segN = Mathf.Max(0.01f, Vector3.Distance(p.pontos[i], p.pontos[jn]));
                    Vector3 naPista = Vector3.Lerp(p.pontos[i], p.pontos[jn], Mathf.Clamp01(andado / segN));
                    float h = alto * Mathf.SmoothStep(0f, 1f, Mathf.Min(t / 0.5f, (dur - t) / 0.6f));
                    Vector3 alvoPos = naPista + Vector3.up * (0.6f + h);
                    if (t < 0.5f) alvoPos = Vector3.Lerp(inicio, alvoPos, t / 0.5f);
                    Vector3 d = p.pontos[(i + 3) % n] - p.pontos[i]; d.y = 0f;
                    if (d.sqrMagnitude > 0.0001f) dir = Vector3.Slerp(dir, d.normalized, 8f * Time.deltaTime);
                    pos = alvoPos;
                    if (visual != null)
                        foreach (Transform a in visual.transform)
                            if (a.name == "Asa") a.localRotation = Quaternion.Euler(0, 0, Mathf.Sin(t * 14f) * 18f * Mathf.Sign(a.localPosition.x));
                }
                k.transform.SetPositionAndRotation(pos, Quaternion.LookRotation(dir, Vector3.up));
                rb.position = pos; rb.rotation = k.transform.rotation;
                yield return null;
            }
            if (k == null) yield break;
            rb.constraints = restricoes;
            rb.linearVelocity = dir * v;
            if (visual != null) Object.Destroy(visual);
            if (alvo != null) ITMPowerups.Atingir(alvo, k, "mergulho", 1.6f);
            // o bot tem de saber qual é o próximo checkpoint (senão dá meia-volta)
            ITMPista.AcertarAgente(k, k.transform.position, dir);
        }
    }

    // corre uma função todos os frames durante 'dur' segundos e depois destrói o objeto (ou só o componente)
    public class ITMDurante : MonoBehaviour
    {
        public float dur, t;
        public System.Action<float> cadaFrame;
        public System.Action fim;
        public bool destruirObjeto = true;

        public static ITMDurante Correr(GameObject g, float dur, System.Action<float> cadaFrame, System.Action fim = null, bool destruirObjeto = true)
        {
            var d = g.AddComponent<ITMDurante>();
            d.dur = dur; d.cadaFrame = cadaFrame; d.fim = fim; d.destruirObjeto = destruirObjeto;
            return d;
        }

        void Update()
        {
            t += Time.deltaTime;
            try { if (cadaFrame != null) cadaFrame(Mathf.Min(t, dur)); }
            catch (System.Exception e) { Debug.LogWarning("ITM poder: " + e.Message); t = dur; }
            if (t < dur) return;
            if (fim != null) { var f = fim; fim = null; f(); }
            if (destruirObjeto) Destroy(gameObject); else Destroy(this);
        }

        void OnDestroy() { if (fim != null) { var f = fim; fim = null; f(); } }
    }

    // projétil que segue a estrada para a frente (bomba, tornado): acerta no 1.º kart perto (ou em todos, se atravessa)
    public class ITMProjetilPista : MonoBehaviour
    {
        public ArcadeKart dono;
        public float vel = 30f, vida = 2f, raioToque = 3f, altura = 0.5f, arco;
        public bool atravessa;
        public System.Action<Vector3> aoAcabar;
        public System.Action<float> aoAndar;
        float t; int idx = -1;
        Vector3 dir;
        readonly HashSet<ArcadeKart> atingidos = new HashSet<ArcadeKart>();

        void Start()
        {
            dir = dono != null ? dono.transform.forward : transform.forward; dir.y = 0f; dir.Normalize();
            var p = ITMPista.Atual;
            if (p != null && p.pontos != null && p.pontos.Length > 1) { float d; idx = p.MaisProximo(transform.position, -1, out d); }
        }

        void Acabar()
        {
            if (aoAcabar != null) { var a = aoAcabar; aoAcabar = null; a(transform.position); }
            Destroy(gameObject);
        }

        void Update()
        {
            t += Time.deltaTime;
            if (aoAndar != null) aoAndar(t);
            if (t >= vida) { Acabar(); return; }
            var p = ITMPista.Atual;
            Vector3 pos = transform.position;
            if (p != null && idx >= 0)
            {
                float d;
                idx = p.MaisProximo(pos, idx, out d);
                Vector3 alvo = p.PontoDaPista(idx + 4) - pos; alvo.y = 0f;
                if (alvo.sqrMagnitude > 0.5f) dir = Vector3.RotateTowards(dir, alvo.normalized, 5f * Time.deltaTime, 0f);
            }
            pos += dir * vel * Time.deltaTime;
            Vector3 chao;
            float h = altura + arco * Mathf.Sin(Mathf.Clamp01(t / vida) * Mathf.PI);
            if (ITMPowerups.NoChao(pos, out chao)) pos.y = Mathf.Lerp(pos.y, chao.y + h, Time.deltaTime * 10f);
            transform.position = pos;
            foreach (var k in ITMPowerups.Karts())
            {
                if (k == null || k == dono || atingidos.Contains(k)) continue;
                Vector3 dd = k.transform.position - pos; dd.y = 0f;
                if (dd.sqrMagnitude > raioToque * raioToque) continue;
                if (!atravessa) { Acabar(); return; }
                atingidos.Add(k);
                ITMPowerups.Atingir(k, dono, "tornado", 1.3f);
            }
        }
    }
}
