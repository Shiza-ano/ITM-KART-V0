using System.Collections.Generic;
using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // REMAKE (18/12/2026): os karts LENDA passam a ser mesmo especiais —
    //  1) PEÇAS PRÓPRIAS de cada kart por cima do modelo (coroa a flutuar no Trono, asas no Dragão, anéis na Nave,
    //     vela no Rabelo, prancha na Kombi...), néon por baixo da cor do kart e rasto + chamas nos escapes;
    //  2) um TRAÇO DE CONDUÇÃO só dele (ex.: o Tanque não perde velocidade nas paredes, o JDM carrega o mini-turbo mais
    //     depressa, o Trenó não perde aderência na chuva nem na neve).
    // As peças são postas a partir da CAIXA do modelo (tamanho real do kart), por isso servem para qualquer escala.
    public static class ITMLendaRK
    {
        public struct Traco
        {
            public string nome, desc;
            public float miniTurbo, parede, ar, salto, drift, forca, escudoInicio;
            public bool semClima;
        }

        static Traco T(string n, string d) { return new Traco { nome = n, desc = d, miniTurbo = 1f, parede = -1f, ar = -1f, salto = 0f, drift = 1f, forca = 1f }; }

        public static Traco TracoDe(string id)
        {
            var t = T("", "");
            switch (id)
            {
                case "colegio": t = T("CÁBULA", "mini-turbo 15 % mais rápido a carregar"); t.miniTurbo = 1.15f; break;
                case "rabelo": t = T("CASCO DO DOURO", "chuva e neve não lhe tiram aderência"); t.semClima = true; break;
                case "eletrico": t = T("PANTÓGRAFO", "salto carregado +2 m/s mais alto"); t.salto = 2f; break;
                case "trono": t = T("PESO DA COROA", "empurra 30 % mais nos choques"); t.forca = 1.3f; break;
                case "chuveiro": t = T("DUCHE FRIO", "drift 8 % mais apertado"); t.drift = 1.08f; break;
                case "treno": t = T("PATINS", "chuva e neve sem perder aderência e +10 % de mini-turbo"); t.semClima = true; t.miniTurbo = 1.1f; break;
                case "vulcao": t = T("CASCA DE LAVA", "começa a corrida com um escudo de 4 s"); t.escudoInicio = 4f; break;
                case "tanque": t = T("BLINDADO", "nas paredes não perde velocidade e empurra +40 %"); t.parede = 1f; t.forca = 1.4f; break;
                case "banana": t = T("ESCORREGADIA", "drift 12 % mais apertado"); t.drift = 1.12f; break;
                case "taco": t = T("PICANTE", "mini-turbo 12 % mais rápido e salto +1 m/s"); t.miniTurbo = 1.12f; t.salto = 1f; break;
                case "fusca": t = T("SAMBA", "no ar vira o dobro (70 %)"); t.ar = 0.7f; break;
                case "kombi": t = T("PRANCHA", "paredes de raspão guardam 99 % da velocidade"); t.parede = 0.99f; break;
                case "broca": t = T("TUNELADORA", "empurra 50 % mais nos choques"); t.forca = 1.5f; break;
                case "diligencia": t = T("CAVALOS", "começa com escudo de 3 s e +8 % de mini-turbo"); t.escudoInicio = 3f; t.miniTurbo = 1.08f; break;
                case "trex": t = T("RUGIDO", "empurra 25 % mais e drift 5 % mais apertado"); t.forca = 1.25f; t.drift = 1.05f; break;
                case "dragao": t = T("ASAS", "no ar vira 80 % e salto +1,5 m/s"); t.ar = 0.8f; t.salto = 1.5f; break;
                case "jdm": t = T("BOOST", "mini-turbo 25 % mais rápido a carregar"); t.miniTurbo = 1.25f; break;
                case "formula": t = T("DRS", "paredes guardam 98 % e drift 6 % mais apertado"); t.parede = 0.98f; t.drift = 1.06f; break;
                case "nave": t = T("ANTIGRAVIDADE", "no ar vira como no chão (100 %)"); t.ar = 1f; break;
                case "ninja": t = T("SOMBRA", "drift 10 % mais apertado e +10 % de mini-turbo"); t.drift = 1.1f; t.miniTurbo = 1.1f; break;
                case "pizza": t = T("FORNO", "começa com escudo de 5 s"); t.escudoInicio = 5f; break;
                case "abobora": t = T("ASSOMBRAÇÃO", "salto carregado +2,5 m/s"); t.salto = 2.5f; break;
                case "pesadelo": t = T("PESADELO", "paredes guardam 98 %, +15 % mini-turbo e empurra +20 %"); t.parede = 0.98f; t.miniTurbo = 1.15f; t.forca = 1.2f; break;
                case "coroa": t = T("REI DA PISTA", "+15 % mini-turbo, drift 8 % mais apertado, sem perder aderência"); t.miniTurbo = 1.15f; t.drift = 1.08f; t.semClima = true; break;
            }
            return t;
        }

        public static string Texto(string id) { var t = TracoDe(id); return t.nome.Length > 0 ? "TRAÇO LENDA: " + t.nome + " · " + t.desc : ""; }

        // aplica o traço ao kart que vai correr (chamado pelo ITMConducao.Aplicar, só no nível LENDA)
        public static void Aplicar(ArcadeKart k, ITMConducao c, string id)
        {
            var t = TracoDe(id);
            if (t.nome.Length == 0 || k == null) return;
            if (t.parede > 0f) k.GuardaParede = t.parede;
            if (t.ar > 0f) k.ControloAr = t.ar;
            k.SaltoExtra = t.salto;
            k.DriftExtra = t.drift;
            if (t.semClima) k.baseStats.Grip = Mathf.Max(k.baseStats.Grip, k.baseStats.Grip / Mathf.Max(0.4f, ITMCondicoes.FatorAderencia));
            if (c != null) { c.taxaMiniTurbo *= t.miniTurbo; c.forcaKart *= t.forca; }
            if (t.escudoInicio > 0f) { var it = k.GetComponent<ITMItens>(); if (it != null) it.EscudoInicio = t.escudoInicio; }
        }

        // ------------------------------------------------------------ peças
        static GameObject P(PrimitiveType tp, Transform pai, Vector3 posMundo, Vector3 esc, Color cor, int camada, bool brilha = false)
        {
            var g = ITMPowerups.Peca(tp, pai, Vector3.zero, Vector3.one, cor, cor.a < 0.99f);
            g.transform.position = posMundo; g.transform.rotation = pai.rotation;
            var ls = pai.lossyScale; g.transform.localScale = new Vector3(esc.x / Mathf.Max(1e-4f, ls.x), esc.y / Mathf.Max(1e-4f, ls.y), esc.z / Mathf.Max(1e-4f, ls.z));
            g.layer = camada;
            if (brilha) { var r = g.GetComponent<Renderer>(); if (r != null) { r.material.EnableKeyword("_EMISSION"); r.material.SetColor("_EmissionColor", cor * 2.2f); } }
            return g;
        }

        public static void Visual(Transform kit, string id, Color c1, Color c2, int camada)
        {
            if (kit == null) return;
            var velho = kit.Find("ITM_LendaRK"); if (velho != null) Object.Destroy(velho.gameObject);
            var rends = kit.GetComponentsInChildren<Renderer>();
            if (rends.Length == 0) return;
            Bounds b = rends[0].bounds; foreach (var r in rends) b.Encapsulate(r.bounds);
            var raiz = new GameObject("ITM_LendaRK").transform; raiz.SetParent(kit, false); raiz.gameObject.layer = camada;
            Vector3 f = kit.forward, u = kit.up, d = kit.right;
            float L = Vector3.Dot(b.size, new Vector3(Mathf.Abs(f.x), Mathf.Abs(f.y), Mathf.Abs(f.z)));   // comprimento
            float W = Vector3.Dot(b.size, new Vector3(Mathf.Abs(d.x), Mathf.Abs(d.y), Mathf.Abs(d.z)));   // largura
            float H = b.size.y;
            Vector3 baixo = b.center - u * (H * 0.5f - 0.06f), topo = b.center + u * (H * 0.5f), tras = b.center - f * (L * 0.5f), frente = b.center + f * (L * 0.5f);

            // ---- néon por baixo, luz e rasto
            P(PrimitiveType.Cube, raiz, baixo, new Vector3(W * 0.85f, 0.03f, L * 0.8f), new Color(c2.r, c2.g, c2.b, 0.85f), camada, true);
            var lg = new GameObject("NeonLuz"); lg.transform.SetParent(raiz, false); lg.transform.position = baixo; lg.layer = camada;
            var luz = lg.AddComponent<Light>(); luz.type = LightType.Point; luz.color = c2; luz.range = L * 1.2f; luz.intensity = 2.5f;
            var fx = raiz.gameObject.AddComponent<ITMLendaFX>();
            fx.cor = c2;
            for (int s = -1; s <= 1; s += 2)
            {
                var ch = P(PrimitiveType.Sphere, raiz, tras + d * (W * 0.22f * s) + u * (H * 0.25f), new Vector3(0.22f, 0.22f, 0.5f), new Color(1f, 0.6f, 0.15f, 0.9f), camada, true);
                fx.chamas.Add(ch.transform);
            }
            var tr = new GameObject("Rasto"); tr.transform.SetParent(raiz, false); tr.transform.position = tras + u * (H * 0.2f); tr.layer = camada;
            var trail = tr.AddComponent<TrailRenderer>(); trail.time = 0.35f; trail.startWidth = W * 0.5f; trail.endWidth = 0f;
            trail.material = new Material(Shader.Find("Sprites/Default")); trail.startColor = new Color(c2.r, c2.g, c2.b, 0.55f); trail.endColor = new Color(c2.r, c2.g, c2.b, 0f);
            fx.rasto = trail;

            // ---- a peça própria de cada kart
            Color ouro = new Color(1f, 0.8f, 0.25f), branco = new Color(0.96f, 0.96f, 0.98f), preto = new Color(0.08f, 0.08f, 0.1f);
            switch (id)
            {
                case "trono": case "coroa":
                {
                    var cor = id == "trono" ? ouro : new Color(1f, 0.88f, 0.4f);
                    var c = new GameObject("Coroa").transform; c.SetParent(raiz, false); c.position = topo + u * 0.55f; c.gameObject.layer = camada;
                    P(PrimitiveType.Cylinder, c, c.position, new Vector3(0.7f, 0.12f, 0.7f), cor, camada, true);
                    for (int k = 0; k < 5; k++) { float a = k * 72f * Mathf.Deg2Rad; P(PrimitiveType.Cube, c, c.position + (d * Mathf.Cos(a) + f * Mathf.Sin(a)) * 0.3f + u * 0.18f, new Vector3(0.12f, 0.28f, 0.12f), cor, camada, true); }
                    fx.flutua = c; break;
                }
                case "dragao":
                    for (int s = -1; s <= 1; s += 2)
                    {
                        var asa = P(PrimitiveType.Cube, raiz, b.center + d * (W * 0.5f + 0.5f) * s + u * (H * 0.25f), new Vector3(1.1f, 0.05f, L * 0.45f), new Color(c1.r, c1.g, c1.b, 0.95f), camada);
                        fx.asas.Add(asa.transform);
                    }
                    break;
                case "nave":
                    for (int k = 0; k < 2; k++) { var an = P(PrimitiveType.Cylinder, raiz, baixo + f * (L * (k == 0 ? 0.25f : -0.25f)) - u * 0.05f, new Vector3(W * 0.7f, 0.02f, W * 0.7f), new Color(0.3f, 0.65f, 1f, 0.6f), camada, true); fx.aneis.Add(an.transform); }
                    break;
                case "rabelo":
                    P(PrimitiveType.Cylinder, raiz, b.center + u * (H * 0.5f + 0.8f), new Vector3(0.06f, 0.8f, 0.06f), new Color(0.4f, 0.25f, 0.12f), camada);
                    P(PrimitiveType.Cube, raiz, b.center + u * (H * 0.5f + 0.9f) + f * 0.25f, new Vector3(0.03f, 1.1f, 0.6f), new Color(0.95f, 0.9f, 0.78f), camada);
                    break;
                case "kombi":
                    P(PrimitiveType.Sphere, raiz, topo + u * 0.08f, new Vector3(W * 0.3f, 0.06f, L * 0.9f), new Color(1f, 0.55f, 0.2f), camada);
                    break;
                case "eletrico":
                    P(PrimitiveType.Cube, raiz, topo + u * 0.35f, new Vector3(0.05f, 0.7f, 0.05f), preto, camada);
                    P(PrimitiveType.Cube, raiz, topo + u * 0.7f, new Vector3(0.7f, 0.04f, 0.08f), preto, camada);
                    fx.faiscas = topo + u * 0.75f; break;
                case "jdm": case "formula":
                    P(PrimitiveType.Cube, raiz, tras + u * (H * 0.55f), new Vector3(W * 0.95f, 0.05f, 0.35f), id == "jdm" ? preto : c1, camada);
                    for (int s = -1; s <= 1; s += 2) P(PrimitiveType.Cube, raiz, tras + u * (H * 0.35f) + d * (W * 0.38f * s), new Vector3(0.05f, H * 0.4f, 0.2f), preto, camada);
                    break;
                case "ninja":
                {
                    var sh = new GameObject("Shuriken").transform; sh.SetParent(raiz, false); sh.position = topo + u * 0.35f; sh.gameObject.layer = camada;
                    for (int k = 0; k < 2; k++) P(PrimitiveType.Cube, sh, sh.position, new Vector3(0.6f, 0.03f, 0.6f), new Color(0.75f, 0.6f, 1f), camada, true).transform.localRotation = Quaternion.Euler(0, k * 45f, 0);
                    fx.gira = sh; break;
                }
                case "pesadelo":
                    for (int s = -1; s <= 1; s += 2) P(PrimitiveType.Sphere, raiz, frente + u * (H * 0.2f) + d * (W * 0.25f * s), Vector3.one * 0.16f, new Color(1f, 0.1f, 0.1f), camada, true);
                    fx.fumo = true; break;
                case "abobora":
                    fx.chamaRoxa = true; break;
                case "vulcao":
                    fx.lava = true; break;
                case "treno": case "chuveiro":
                    fx.gotas = id == "chuveiro" ? new Color(0.5f, 0.8f, 1f, 0.8f) : new Color(1f, 1f, 1f, 0.85f); break;
                case "fusca":
                    for (int k = 0; k < 5; k++) P(PrimitiveType.Sphere, raiz, tras + u * (H * 0.6f + 0.25f) + d * ((k - 2) * 0.16f), new Vector3(0.06f, 0.5f, 0.06f), Color.HSVToRGB(k / 5f, 0.8f, 1f), camada);
                    break;
                case "trex":
                    for (int k = 0; k < 5; k++) P(PrimitiveType.Cube, raiz, topo + f * (L * 0.3f - k * L * 0.15f) + u * 0.12f, new Vector3(0.08f, 0.3f - k * 0.03f, 0.12f), branco, camada).transform.localRotation = Quaternion.Euler(-30, 0, 0);
                    break;
                case "diligencia":
                    for (int s = -1; s <= 1; s += 2) P(PrimitiveType.Cylinder, raiz, frente + u * (H * 0.4f) + d * (W * 0.42f * s), new Vector3(0.14f, 0.12f, 0.14f), new Color(1f, 0.75f, 0.3f), camada, true);
                    break;
                case "tanque":
                    P(PrimitiveType.Cylinder, raiz, tras + u * (H * 0.5f + 0.5f) + d * (W * 0.3f), new Vector3(0.03f, 0.6f, 0.03f), preto, camada);
                    P(PrimitiveType.Cube, raiz, tras + u * (H * 0.5f + 0.95f) + d * (W * 0.3f + 0.15f), new Vector3(0.3f, 0.18f, 0.02f), ouro, camada);
                    break;
                case "colegio":
                    P(PrimitiveType.Cylinder, raiz, tras + u * (H * 0.5f + 0.4f), new Vector3(0.03f, 0.5f, 0.03f), branco, camada);
                    P(PrimitiveType.Cube, raiz, tras + u * (H * 0.5f + 0.75f) + d * 0.18f, new Vector3(0.36f, 0.22f, 0.02f), new Color(0.18f, 0.9f, 0.65f), camada);
                    break;
                case "banana": case "taco": case "pizza": case "broca":
                    fx.confetes = id == "pizza" ? new Color(1f, 0.8f, 0.2f) : id == "taco" ? new Color(1f, 0.3f, 0.1f) : id == "banana" ? new Color(1f, 0.92f, 0.3f) : new Color(1f, 0.55f, 0.2f);
                    break;
            }
            foreach (var t in raiz.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = camada;
        }
    }

    // animações das peças LENDA (flutuar, girar, asas a bater, chamas dos escapes com a velocidade, partículas simples)
    public class ITMLendaFX : MonoBehaviour
    {
        public Color cor;
        public Transform flutua, gira;
        public readonly List<Transform> chamas = new List<Transform>(), asas = new List<Transform>(), aneis = new List<Transform>();
        public TrailRenderer rasto;
        public Vector3 faiscas;
        public bool fumo, chamaRoxa, lava;
        public Color gotas, confetes;
        Rigidbody rb; Vector3 flut0; float prox;
        readonly List<Transform> part = new List<Transform>(); readonly List<float> vidas = new List<float>(); readonly List<Vector3> vels = new List<Vector3>();

        void Start() { rb = GetComponentInParent<Rigidbody>(); if (flutua != null) flut0 = flutua.localPosition; }

        void Update()
        {
            float v = rb != null ? rb.linearVelocity.magnitude : 0f, t = Time.time;
            if (flutua != null) { flutua.localPosition = flut0 + Vector3.up * 0.06f * Mathf.Sin(t * 2.5f); flutua.Rotate(0, 60f * Time.deltaTime, 0, Space.Self); }
            if (gira != null) gira.Rotate(0, 720f * Time.deltaTime, 0, Space.Self);
            foreach (var a in aneis) if (a != null) a.Rotate(0, 200f * Time.deltaTime, 0, Space.Self);
            for (int i = 0; i < asas.Count; i++) if (asas[i] != null) asas[i].localRotation = Quaternion.Euler(0, 0, (i == 0 ? 1 : -1) * 18f * Mathf.Sin(t * 6f));
            float k = Mathf.Clamp01(v / 30f);
            foreach (var c in chamas) if (c != null) c.localScale = new Vector3(c.localScale.x, c.localScale.y, Mathf.Lerp(0.2f, 1.6f, k) * (0.8f + 0.2f * Mathf.Sin(t * 40f)) * c.localScale.x);
            if (rasto != null) rasto.emitting = v > 12f;
            if (Time.time > prox && v > 6f)
            {
                prox = Time.time + 0.08f;
                Vector3 p = transform.position;
                if (fumo) Emitir(p + Vector3.up * 0.4f, Vector3.up * 1.2f, new Color(0.15f, 0.15f, 0.17f, 0.6f), 0.5f);
                if (chamaRoxa) Emitir(p + Vector3.up * 0.6f, Vector3.up * 2f, new Color(0.6f, 0.2f, 1f, 0.8f), 0.3f);
                if (lava) Emitir(p + Vector3.up * 0.2f, Vector3.up * 1.5f + Random.insideUnitSphere, new Color(1f, 0.35f, 0.05f, 0.9f), 0.15f);
                if (gotas.a > 0f) Emitir(p + Vector3.up * 0.3f, -transform.forward * 3f + Vector3.up * 1.5f, gotas, 0.1f);
                if (confetes.a > 0f && Random.value < 0.5f) Emitir(p + Vector3.up * 0.8f, Random.insideUnitSphere * 2f + Vector3.up * 2f, confetes, 0.12f);
                if (faiscas != Vector3.zero && Random.value < 0.4f) Emitir(transform.TransformPoint(transform.InverseTransformPoint(faiscas)), Random.insideUnitSphere * 2f, new Color(0.6f, 0.85f, 1f, 1f), 0.06f);
            }
            for (int i = part.Count - 1; i >= 0; i--)
            {
                vidas[i] -= Time.deltaTime;
                if (part[i] == null || vidas[i] <= 0f) { if (part[i] != null) part[i].gameObject.SetActive(false); continue; }
                part[i].position += vels[i] * Time.deltaTime;
            }
        }

        void Emitir(Vector3 p, Vector3 vel, Color c, float tam)
        {
            int i = vidas.FindIndex(x => x <= 0f);
            if (i < 0)
            {
                if (part.Count >= 24) return;
                var g = ITMPowerups.Peca(PrimitiveType.Sphere, null, p, Vector3.one * tam, c, true); g.layer = 2;
                part.Add(g.transform); vidas.Add(0f); vels.Add(Vector3.zero); i = part.Count - 1;
            }
            part[i].gameObject.SetActive(true); part[i].position = p; part[i].localScale = Vector3.one * tam;
            var r = part[i].GetComponent<Renderer>(); if (r != null) ITMPowerups.CorTransp(r, c);
            vidas[i] = 0.6f; vels[i] = vel;
        }

        void OnDestroy() { foreach (var p in part) if (p != null) Destroy(p.gameObject); }
    }
}
