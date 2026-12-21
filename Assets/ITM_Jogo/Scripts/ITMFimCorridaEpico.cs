using System.Collections;
using System.Collections.Generic;
using ITMPersonagens;
using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // REMAKE (18/12/2026): FIM DE CORRIDA ÉPICO ("o pódio é simples").
    //  1) CÂMARA LENTA NA META: o tempo abranda para 30 % durante 1,6 s e uma câmara de cinema roda à volta do kart
    //     do jogador a cortar a meta, com o lugar a "bater" no ecrã.
    //  2) CERIMÓNIA no pódio: do 4.º ao 8.º caem do céu dos dois lados (com o lugar por cima da cabeça); depois o 3.º,
    //     o 2.º e o 1.º são revelados um a um — corte de câmara para o degrau, o piloto cai do céu, o chão treme,
    //     colunas de fogo dos lados e o cartão do lugar (foto de ação, nome e tempo) entra no ecrã. O 1.º tem fanfarra,
    //     fogo-de-artifício e confetis. No fim a câmara abre e volta a rodar à volta do pódio.
    // Carregar em ESPAÇO / ENTER / clicar salta a cerimónia.
    public partial class ITMFimCorrida
    {
        bool camLivre;
        readonly Transform[] figuras = new Transform[3];
        Vector3[] degrausP;
        readonly List<Transform> outros = new List<Transform>();
        static readonly string[] CoresLugar = { "FFE14D", "C9CCF2", "E0884A" };

        IEnumerator CamaraMeta(ArcadeKart k, int lugar)
        {
            var cg = new GameObject("CamaraMeta"); var c = cg.AddComponent<Camera>();
            c.depth = 55; c.fieldOfView = 40f; c.nearClipPlane = 0.2f; c.farClipPlane = 1500f;
            var m = Camera.main; if (m != null) { c.clearFlags = m.clearFlags; c.backgroundColor = m.backgroundColor; }
            Canvas cv; var p = ITMUI.NovoCanvas("UI Meta", 49, out cv);
            var faixaC = ITMUI.Img(p, "Cinema1", null, Color.black); ITMUI.Pos(faixaC.rectTransform, 0, 0, 1920, 0);
            var faixaB = ITMUI.Img(p, "Cinema2", null, Color.black); ITMUI.Pos(faixaB.rectTransform, 0, 1080, 1920, 1080);
            var tl = ITMUI.Txt(p, "Lugar", ITMModo.ContraRelogio ? "META!" : lugar + ".º", 220, lugar == 1 ? ITMUI.Amarelo : ITMUI.Branco, TextAnchor.MiddleCenter);
            tl.font = ITMUI.FonteTitulo; ITMUI.PosC(tl.rectTransform, 960, 520, 1200, 300); ITMUI.Sombra(tl, ITMUI.AzulEscuro, 12f);
            Time.timeScale = 0.3f;
            float t = 0f, ang0 = Random.value < 0.5f ? -60f : 60f;
            while (t < 1.6f)
            {
                t += Time.unscaledDeltaTime;
                float u = Mathf.Clamp01(t / 1.6f);
                if (k != null)
                {
                    Vector3 f = k.transform.forward; f.y = 0; f.Normalize();
                    var dir = Quaternion.Euler(0, Mathf.Lerp(ang0, -ang0 * 0.4f, u), 0) * f;
                    c.transform.position = k.transform.position + dir * Mathf.Lerp(6f, 9f, u) + Vector3.up * Mathf.Lerp(0.8f, 2.2f, u);
                    c.transform.LookAt(k.transform.position + Vector3.up * 0.7f);
                }
                float barra = Mathf.SmoothStep(0, 1, Mathf.Clamp01(t / 0.3f)) * 110f;
                faixaC.rectTransform.sizeDelta = new Vector2(faixaC.rectTransform.sizeDelta.x, barra);
                faixaB.rectTransform.offsetMax = new Vector2(faixaB.rectTransform.offsetMax.x, 0); faixaB.rectTransform.offsetMin = new Vector2(0, 0);
                faixaB.rectTransform.anchorMin = new Vector2(0, 0); faixaB.rectTransform.anchorMax = new Vector2(1, 0); faixaB.rectTransform.pivot = new Vector2(0.5f, 0);
                faixaB.rectTransform.sizeDelta = new Vector2(0, barra);
                float e = t < 0.25f ? Mathf.Lerp(2.4f, 1f, t / 0.25f) : 1f + 0.04f * Mathf.Sin(t * 8f);
                tl.rectTransform.localScale = Vector3.one * e;
                tl.color = new Color(tl.color.r, tl.color.g, tl.color.b, Mathf.Clamp01(t / 0.15f) * Mathf.Clamp01((1.6f - t) / 0.3f));
                if (Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.Space)) break;
                yield return null;
            }
            Time.timeScale = 1f;
            Destroy(cg); Destroy(cv.gameObject);
        }

        bool Saltar() { return Input.GetKeyDown(KeyCode.Space) || Input.GetKeyDown(KeyCode.Return) || Input.GetMouseButtonDown(0) || Input.GetKeyDown(KeyCode.JoystickButton0); }

        IEnumerator Esperar(float s, bool[] saltar)
        {
            float t = 0f;
            while (t < s && !saltar[0]) { t += Time.deltaTime; if (Saltar()) saltar[0] = true; yield return null; }
        }

        IEnumerator Cerimonia(List<ArcadeKart> classif, ArcadeKart kartJ, int pos)
        {
            if (podio == null || camPodio == null || degrausP == null) yield break;
            camLivre = true;
            var saltar = new bool[1];
            foreach (var f in figuras) if (f != null) f.gameObject.SetActive(false);
            foreach (var f in outros) if (f != null) f.gameObject.SetActive(false);
            Vector3 fr = podio.forward;

            // 1) plano geral a aproximar e os de trás a cair do céu
            float t = 0f;
            int caidos = 0;
            while (t < 1.6f && !saltar[0])
            {
                t += Time.deltaTime; if (Saltar()) saltar[0] = true;
                float u = Mathf.SmoothStep(0, 1, t / 1.6f);
                camPodio.transform.position = podio.position + fr * Mathf.Lerp(26f, 13f, u) + Vector3.up * Mathf.Lerp(9f, 3.4f, u);
                camPodio.transform.LookAt(podio.position + Vector3.up * 2f);
                while (caidos < outros.Count && t > 0.2f + caidos * 0.18f) { if (outros[caidos] != null) StartCoroutine(Cair(outros[caidos], 0.25f, false)); caidos++; }
                yield return null;
            }
            for (; caidos < outros.Count; caidos++) if (outros[caidos] != null) StartCoroutine(Cair(outros[caidos], 0f, false));

            // 2) 3.º, 2.º e 1.º
            for (int r = 2; r >= 0; r--)
            {
                if (figuras[r] == null) continue;
                var d = degrausP[r];
                Vector3 alvo = podio.TransformPoint(d + Vector3.up * 1.1f);
                if (!saltar[0])
                {
                    camPodio.transform.position = podio.TransformPoint(d + new Vector3(r == 0 ? 0f : d.x * 0.25f, 1.4f, 5.2f));
                    camPodio.transform.LookAt(alvo);
                    camPodio.fieldOfView = r == 0 ? 38f : 34f;
                }
                yield return StartCoroutine(Cair(figuras[r], saltar[0] ? 0f : 0.35f, true));
                if (!saltar[0])
                {
                    Chamas(podio.TransformPoint(d + new Vector3(-1.5f, 0f, 1.2f)), r == 0 ? 2f : 1.2f);
                    Chamas(podio.TransformPoint(d + new Vector3(1.5f, 0f, 1.2f)), r == 0 ? 2f : 1.2f);
                    StartCoroutine(Tremer(r == 0 ? 0.45f : 0.25f, r == 0 ? 0.35f : 0.18f));
                    var cartao = CartaoLugar(classif, kartJ, r);
                    if (r == 0) { ITMSons.Fanfarra(); Confetis3D(podio.TransformPoint(new Vector3(0, 7f, 0))); if (kartJ != null) ITMFogosMeta.Lancar(figuras[0], 1); }
                    yield return StartCoroutine(Esperar(r == 0 ? 2.0f : 1.2f, saltar));
                    if (cartao != null) Destroy(cartao.gameObject);
                }
            }
            foreach (var f in figuras) if (f != null && !f.gameObject.activeSelf) StartCoroutine(Cair(f, 0f, false));
            foreach (var f in outros) if (f != null && !f.gameObject.activeSelf) StartCoroutine(Cair(f, 0f, false));

            // 3) abre o plano e volta a rodar; colunas de fogo nos postes de 2 em 2 s
            camPodio.fieldOfView = 42f;
            camLivre = false;
            StartCoroutine(ColunasFogo());
        }

        IEnumerator Cair(Transform f, float dur, bool grande)
        {
            // 21/12: o emote guarda a posição de partida no Start (quando a personagem é ligada); se a personagem fosse ligada
            // já no ar, ficava lá em cima para sempre (era o bug do pódio vazio). O emote só liga quando ela aterra.
            var em = f.GetComponent<ITMEmote>();
            if (em != null) em.enabled = false;
            Vector3 fim = f.localPosition, ini = fim + Vector3.up * (grande ? 7f : 5f);
            f.localPosition = ini;
            f.gameObject.SetActive(true);
            float t = 0f;
            while (t < dur) { t += Time.deltaTime; float u = Mathf.Clamp01(t / dur); f.localPosition = Vector3.Lerp(ini, fim, u * u); yield return null; }
            f.localPosition = fim;
            if (em != null) em.enabled = true;
            if (dur > 0f) { ITMSons.Impacto(); Poeira(f.position, grande ? 1.4f : 0.8f); }
            // "esmaga" ao aterrar
            Vector3 e0 = f.localScale; t = 0f;
            while (t < 0.22f && dur > 0f) { t += Time.deltaTime; float u = t / 0.22f; float k = Mathf.Sin(u * Mathf.PI) * 0.18f; f.localScale = new Vector3(e0.x * (1 + k), e0.y * (1 - k), e0.z * (1 + k)); yield return null; }
            f.localScale = e0;
        }

        IEnumerator Tremer(float dur, float forca)
        {
            float t = 0f;
            while (t < dur && camPodio != null)
            {
                t += Time.deltaTime;
                camPodio.transform.position += Random.insideUnitSphere * forca * (1f - t / dur);
                yield return null;
            }
        }

        IEnumerator ColunasFogo()
        {
            while (podio != null)
            {
                foreach (float px in new[] { -4.6f, 4.6f }) Chamas(podio.TransformPoint(new Vector3(px, 4.6f, -1.6f)), 0.9f);
                yield return new WaitForSeconds(2.2f);
            }
        }

        static void Chamas(Vector3 p, float forca)
        {
            var go = new GameObject("Chamas"); go.transform.position = p;
            var ps = go.AddComponent<ParticleSystem>();
            ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            var main = ps.main; main.duration = 0.4f; main.loop = false;
            main.startLifetime = new ParticleSystem.MinMaxCurve(0.35f, 0.7f);
            main.startSpeed = new ParticleSystem.MinMaxCurve(5f * forca, 9f * forca);
            main.startSize = new ParticleSystem.MinMaxCurve(0.12f, 0.3f);
            main.gravityModifier = -0.2f;
            var g = new Gradient();
            g.SetKeys(new[] { new GradientColorKey(new Color(1f, 0.95f, 0.5f), 0f), new GradientColorKey(new Color(1f, 0.45f, 0.1f), 0.5f), new GradientColorKey(new Color(0.6f, 0.1f, 0.05f), 1f) },
                      new[] { new GradientAlphaKey(1f, 0f), new GradientAlphaKey(0f, 1f) });
            main.startColor = new ParticleSystem.MinMaxGradient(g) { mode = ParticleSystemGradientMode.RandomColor };
            var col = ps.colorOverLifetime; col.enabled = true; col.color = new ParticleSystem.MinMaxGradient(g);
            var em = ps.emission; em.rateOverTime = 0f; em.SetBursts(new[] { new ParticleSystem.Burst(0f, (short)(50 * forca)) });
            var sh = ps.shape; sh.shapeType = ParticleSystemShapeType.Cone; sh.angle = 8f; sh.radius = 0.25f;
            go.transform.rotation = Quaternion.Euler(-90, 0, 0);
            go.GetComponent<ParticleSystemRenderer>().sharedMaterial = MatParticula();
            ps.Play(); Destroy(go, 2f);
        }

        // partícula redonda e suave (antes eram quadrados grandes)
        static Material matPart;
        internal static Material MatParticula()
        {
            if (matPart != null) return matPart;
            const int n = 64; var tx = new Texture2D(n, n, TextureFormat.RGBA32, false);
            for (int y = 0; y < n; y++) for (int x = 0; x < n; x++)
            {
                float d = Vector2.Distance(new Vector2(x + 0.5f, y + 0.5f), new Vector2(n / 2f, n / 2f)) / (n / 2f);
                tx.SetPixel(x, y, new Color(1, 1, 1, Mathf.Clamp01(1f - d) * Mathf.Clamp01(1f - d)));
            }
            tx.Apply();
            var shd = Shader.Find("Universal Render Pipeline/Particles/Unlit") ?? Shader.Find("Sprites/Default");
            matPart = new Material(shd);
            matPart.mainTexture = tx;
            if (matPart.HasProperty("_BaseMap")) matPart.SetTexture("_BaseMap", tx);
            if (matPart.HasProperty("_Surface")) { matPart.SetFloat("_Surface", 1f); matPart.SetFloat("_Blend", 2f); matPart.EnableKeyword("_SURFACE_TYPE_TRANSPARENT"); matPart.renderQueue = 3000; }
            return matPart;
        }

        static void Poeira(Vector3 p, float tam)
        {
            var go = new GameObject("Poeira"); go.transform.position = p + Vector3.up * 0.1f;
            var ps = go.AddComponent<ParticleSystem>();
            ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            var main = ps.main; main.duration = 0.3f; main.loop = false; main.startLifetime = 0.6f;
            main.startSpeed = new ParticleSystem.MinMaxCurve(2f * tam, 4f * tam); main.startSize = new ParticleSystem.MinMaxCurve(0.15f * tam, 0.3f * tam);
            main.startColor = new Color(1f, 1f, 1f, 0.7f);
            var em = ps.emission; em.rateOverTime = 0f; em.SetBursts(new[] { new ParticleSystem.Burst(0f, 24) });
            var sh = ps.shape; sh.shapeType = ParticleSystemShapeType.Circle; sh.radius = 0.4f * tam;
            go.transform.rotation = Quaternion.Euler(-90, 0, 0);
            go.GetComponent<ParticleSystemRenderer>().sharedMaterial = MatParticula();
            ps.Play(); Destroy(go, 1.5f);
        }

        void Numero3D(Transform f, string s, bool jogador)
        {
            var tx = new GameObject("Lugar").AddComponent<TextMesh>();
            tx.transform.SetParent(podio, false);
            tx.transform.position = f.position + Vector3.up * 2.4f;
            tx.transform.localRotation = Quaternion.Euler(0, 180, 0);
            tx.font = ITMUI.FonteTitulo != null ? ITMUI.FonteTitulo : ITMUI.Fonte;
            tx.GetComponent<MeshRenderer>().sharedMaterial = tx.font.material;
            tx.text = s; tx.fontSize = 100; tx.characterSize = 0.05f;
            tx.anchor = TextAnchor.MiddleCenter; tx.alignment = TextAlignment.Center;
            tx.color = jogador ? ITMUI.Laranja : ITMUI.Branco;
            tx.transform.SetParent(f, true);
        }

        // cartão que entra pela esquerda: lugar gigante + foto de ação + nome + tempo
        RectTransform CartaoLugar(List<ArcadeKart> classif, ArcadeKart kartJ, int r)
        {
            if (r >= classif.Count) return null;
            var k = classif[r]; var kartJ2 = pista.KartJogador2;
            bool j1 = k == kartJ, j2 = kartJ2 != null && k == kartJ2;
            int id = j1 ? Piloto(1) : j2 ? Piloto(2) : ITMPista.PilotoDe(k);
            if (id < 0) id = 0;
            string nome = j1 ? ITMProgresso.Nome(1) : j2 ? ITMProgresso.Nome(2) : ITMElenco.Nomes[id].ToUpperInvariant();
            float tf = pista.TempoFinal(k);
            var g = ITMUI.Novo(palco, "CartaoLugar"); ITMUI.PosC(g, 420, 560, 10, 10);
            var cor = ITMUI.Hex(CoresLugar[r]);
            var faixa = ITMUI.Img(g, "Faixa", null, new Color(0.07f, 0.08f, 0.16f, 0.9f));
            ITMUI.Local(faixa.rectTransform, 140, -150, 900, 150); faixa.rectTransform.localRotation = Quaternion.Euler(0, 0, 4f);
            ITMUI.Contorno(faixa, cor, 5f);
            var foto = ITMUI.Img(g, "Foto", ITMCartaoBatalha.Foto(id), Color.white);
            if (foto.sprite == null) foto.sprite = ITMUI.Spr(ITMVariantes.Carta(id, 0));
            foto.preserveAspect = true; ITMUI.Local(foto.rectTransform, -120, 60, 360, 456);
            foto.rectTransform.localRotation = Quaternion.Euler(0, 0, -4f);
            var lugar = ITMUI.Txt(g, "Lugar", (r + 1) + ".º", 200, cor, TextAnchor.MiddleLeft);
            lugar.font = ITMUI.FonteTitulo; ITMUI.Local(lugar.rectTransform, 260, 120, 400, 240); ITMUI.Sombra(lugar, ITMUI.AzulEscuro, 10f);
            var tn = ITMUI.Txt(faixa.transform, "Nome", nome, 54, ITMUI.Branco, TextAnchor.MiddleLeft);
            tn.font = ITMUI.FonteTitulo; ITMUI.Local(tn.rectTransform, 120, 22, 560, 70); ITMUI.UmaLinha(tn, 54, 20);
            var tt = ITMUI.Txt(faixa.transform, "Tempo", tf > 0f ? ITMProgresso.Tempo(tf) : "", 34, cor, TextAnchor.MiddleLeft);
            ITMUI.Local(tt.rectTransform, 120, -36, 560, 44);
            g.gameObject.AddComponent<ITMEntrarUI>();
            return g;
        }

        // ------------------------------------------------------------ REPETIÇÃO
        void BotaoRepeticao()
        {
            if (ITMReplay.Atual == null || !ITMReplay.Atual.TemGravacao) return;
            var b = ITMUI.Botao(palco, "Repeticao", "Sprites/pilula", ITMUI.AzulTurbo, "▶ VER REPETIÇÃO", 30, ITMUI.Branco, () => { ITMSons.Clique(); VerRepeticao(); });
            ITMUI.PosC((RectTransform)b.transform, 1690, 70, 400, 74);
        }

        void VerRepeticao()
        {
            if (ITMReplay.Atual == null || !ITMReplay.Atual.TemGravacao) { ITMSons.Erro(); return; }
            var cv = palco != null ? palco.GetComponentInParent<Canvas>() : null;
            if (cv != null) cv.enabled = false;
            if (camPodio != null) camPodio.enabled = false;
            ITMReplay.Atual.Ver(() => { if (cv != null) cv.enabled = true; if (camPodio != null) camPodio.enabled = true; });
        }
    }
}
