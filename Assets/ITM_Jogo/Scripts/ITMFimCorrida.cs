using System.Collections;
using System.Collections.Generic;
using ITMPersonagens;
using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace ITMJogo
{
    // Fim da corrida ITM:
    //  1. pop-up com a medalha (ouro, prata, bronze ou papel cartão) conforme a posição;
    //  2. pódio no mapa com os 3 primeiros e o teu piloto a fazer um emote (ao calhas).
    public class ITMFimCorrida : MonoBehaviour
    {
        public ITMPista pista;
        bool acabou;

        static readonly string[] Titulos = { "OURO!", "PRATA!", "BRONZE!", "PAPEL CARTÃO..." };
        static readonly string[] Cores = { "FFC93C", "D6DCE6", "D08A4A", "C49A6C" };
        static readonly string[] CoresEscuras = { "9A6A00", "6B7486", "7A4515", "6E4E2E" };

        RectTransform palco;
        Camera camPodio;
        Transform podio;
        float angCam;

        void Update()
        {
            if (!acabou && pista != null && pista.JogadorTerminou) StartCoroutine(Fim());
            if (camPodio != null && podio != null)
            {
                angCam += Time.deltaTime;
                float a = Mathf.Sin(angCam * 0.35f) * 28f;
                var alvo = podio.position + Vector3.up * 2.4f;
                var dir = Quaternion.Euler(0, a, 0) * podio.forward;
                camPodio.transform.position = alvo + dir * 9.5f + Vector3.up * 1.6f;
                camPodio.transform.LookAt(alvo);
            }
        }

        IEnumerator Fim()
        {
            acabou = true;
            foreach (var g in FindObjectsOfType<GameFlowManager>())
            {
                g.enabled = false;
                if (g.winDisplayMessage != null) g.winDisplayMessage.gameObject.SetActive(false);
            }

            var classif = pista.Classificacao();
            var kartJ = pista.KartJogador;
            int pos = Mathf.Clamp(classif.IndexOf(kartJ) + 1, 1, 99);
            int medalha = Mathf.Min(pos, 4) - 1;

            yield return new WaitForSeconds(0.6f);
            if (kartJ != null) kartJ.SetCanMove(false);
            Cursor.lockState = CursorLockMode.None;
            Cursor.visible = true;

            // esconde os HUDs da corrida
            foreach (var c in FindObjectsOfType<Canvas>()) if (c.isRootCanvas) c.enabled = false;

            Canvas cv;
            palco = ITMUI.NovoCanvas("UI FimCorrida", 50, out cv);
            var escuro = ITMUI.Img(cv.transform, "Escurecer", null, new Color(0.03f, 0.04f, 0.15f, 0f));
            ITMUI.Encher(escuro.rectTransform);
            escuro.rectTransform.SetAsFirstSibling();

            // ------------------------------------------------ medalha
            var grupo = ITMUI.PosC(ITMUI.Novo(palco, "Medalha"), 960, 470, 10, 10);
            var corM = ITMUI.Hex(Cores[medalha]);
            var corE = ITMUI.Hex(CoresEscuras[medalha]);
            var fita = ITMUI.Img(grupo, "Fita", "Sprites/fita", medalha == 3 ? ITMUI.Hex("8B6B45") : (medalha == 0 ? ITMUI.Vermelho : ITMUI.Azul));
            ITMUI.Local(fita.rectTransform, 0, 190, 340, 340);
            var disco = ITMUI.Img(grupo, "Disco", "Sprites/medalha", corM);
            ITMUI.Local(disco.rectTransform, 0, 0, 330, 330);
            disco.gameObject.AddComponent<Mask>().showMaskGraphic = true;
            var brilho = ITMUI.Img(disco.transform, "Brilho", "Sprites/brilho", new Color(1, 1, 1, medalha == 3 ? 0.15f : 0.7f));
            ITMUI.Local(brilho.rectTransform, -400, 0, 110, 520);
            brilho.rectTransform.localRotation = Quaternion.Euler(0, 0, -25);
            var num = ITMUI.Txt(disco.transform, "Numero", pos + ".º", 130, corE, TextAnchor.MiddleCenter);
            ITMUI.Local(num.rectTransform, 0, -6, 300, 180);
            ITMUI.Sombra(num, new Color(1, 1, 1, 0.5f), 3);

            var titulo = ITMUI.Txt(palco, "Titulo", Titulos[medalha], 110, medalha == 3 ? ITMUI.Hex("E8D2B0") : ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(titulo.rectTransform, 960, 790, 1400, 140);
            ITMUI.Contorno(titulo, ITMUI.AzulEscuro, 6);
            var sub = ITMUI.Txt(palco, "Sub", pos + ".º LUGAR EM " + pista.TotalCorredores + "   ·   +" + ITMPista.Moedas + " MOEDAS   ·   CARTEIRA: " + ITMLoja.Moedas, 38, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(sub.rectTransform, 960, 880, 1600, 60);
            ITMUI.Contorno(sub, ITMUI.AzulEscuro, 3);

            if (medalha < 3) { ITMSons.Fanfarra(); StartCoroutine(Confetis(medalha == 0 ? 120 : 70)); }
            else ITMSons.Triste();

            // aparecer: cresce com "salto" e gira como uma moeda
            float t = 0f;
            while (t < 1.1f)
            {
                t += Time.deltaTime;
                float u = Mathf.Clamp01(t / 0.55f);
                float e = 1f + 2.2f * Mathf.Pow(u - 1f, 3f) + 1.2f * Mathf.Pow(u - 1f, 2f);
                float giro = Mathf.Cos(Mathf.Clamp01(t / 1.1f) * Mathf.PI * 4f);
                grupo.localScale = new Vector3(e * giro, e, 1f);
                titulo.rectTransform.localScale = Vector3.one * Mathf.Clamp01((t - 0.3f) / 0.3f);
                escuro.color = new Color(0.03f, 0.04f, 0.15f, Mathf.Clamp01(t / 0.4f) * 0.55f);
                yield return null;
            }
            grupo.localScale = Vector3.one;

            // brilho a passar e baloiçar (o papel cartão "murcha")
            t = 0f;
            while (t < 2.4f)
            {
                t += Time.deltaTime;
                brilho.rectTransform.anchoredPosition = new Vector2(Mathf.Lerp(-400, 400, (t % 1.2f) / 1.2f), 0);
                grupo.localRotation = Quaternion.Euler(0, 0, medalha == 3 ? Mathf.Lerp(0, -14, t / 2.4f) + Mathf.Sin(t * 5f) * 2f : Mathf.Sin(t * 3f) * 4f);
                yield return null;
            }

            // ------------------------------------------------ pódio
            var emote = medalha == 3 ? ITMEmote.Tipo.Triste : ITMEmote.Aleatorio();
            MontarPodio(classif, kartJ, pos, emote);

            // a medalha encolhe para o canto e aparecem os botões
            Vector2 p0 = grupo.anchoredPosition, p1 = new Vector2(215, -250);
            Vector2 t0 = titulo.rectTransform.anchoredPosition, t1 = new Vector2(960, -80);
            t = 0f;
            while (t < 0.6f)
            {
                t += Time.deltaTime;
                float u = Mathf.SmoothStep(0, 1, t / 0.6f);
                grupo.anchoredPosition = Vector2.Lerp(p0, p1, u);
                grupo.localScale = Vector3.one * Mathf.Lerp(1f, 0.55f, u);
                titulo.rectTransform.anchoredPosition = Vector2.Lerp(t0, t1, u);
                titulo.rectTransform.localScale = Vector3.one * Mathf.Lerp(1f, 0.7f, u);
                sub.rectTransform.anchoredPosition = Vector2.Lerp(new Vector2(960, -880), new Vector2(960, -160), u);
                escuro.color = new Color(0.03f, 0.04f, 0.15f, Mathf.Lerp(0.55f, 0f, u));
                yield return null;
            }

            var tEmote = ITMUI.Txt(palco, "Emote", "EMOTE: " + ITMEmote.Nome(emote), 34, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(tEmote.rectTransform, 960, 900, 1000, 50);
            ITMUI.Contorno(tEmote, ITMUI.AzulEscuro, 3);

            string cena = SceneManager.GetActiveScene().name;
            var repetir = ITMUI.Botao(palco, "Repetir", "Sprites/hexagono", ITMUI.Laranja, "REPETIR", 44, ITMUI.AzulEscuro, () => ITMCarregamento.Ir(cena));
            ITMUI.PosC((RectTransform)repetir.transform, 720, 990, 400, 96);
            repetir.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 96f;
            var menu = ITMUI.Botao(palco, "Menu", "Sprites/hexagono", ITMUI.Laranja, "MENU", 44, ITMUI.AzulEscuro, () => SceneManager.LoadScene(ITMMenuPrincipal.Cena));
            ITMUI.PosC((RectTransform)menu.transform, 1200, 990, 400, 96);
            menu.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 96f;
            if (EventSystem.current != null) EventSystem.current.SetSelectedGameObject(menu.gameObject);
        }

        // ------------------------------------------------------------ confetis no ecrã
        IEnumerator Confetis(int n)
        {
            string[] cores = { "FFD23F", "FF9F1C", "2F6BEA", "E63946", "FFFFFF", "40CCCC", "ED5C94" };
            var lista = new List<RectTransform>();
            var vel = new List<Vector3>();
            for (int i = 0; i < n; i++)
            {
                var c = ITMUI.Img(palco, "Confeti", "Sprites/confeti", ITMUI.Hex(cores[Random.Range(0, cores.Length)]));
                var r = c.rectTransform;
                r.anchorMin = r.anchorMax = new Vector2(0, 1);
                r.sizeDelta = new Vector2(Random.Range(12, 22), Random.Range(18, 32));
                r.anchoredPosition = new Vector2(Random.Range(0f, 1920f), Random.Range(40f, 500f));
                lista.Add(r);
                vel.Add(new Vector3(Random.Range(-60f, 60f), Random.Range(-120f, -40f), Random.Range(-360f, 360f)));
            }
            float t = 0f;
            while (t < 6f)
            {
                t += Time.deltaTime;
                for (int i = 0; i < lista.Count; i++)
                {
                    var v = vel[i];
                    v.y -= 260f * Time.deltaTime;
                    v.y = Mathf.Max(v.y, -420f);
                    vel[i] = v;
                    lista[i].anchoredPosition += new Vector2(v.x + Mathf.Sin(t * 3f + i) * 40f, v.y) * Time.deltaTime;
                    lista[i].localRotation = Quaternion.Euler(0, 0, t * v.z);
                    lista[i].localScale = new Vector3(Mathf.Cos(t * 6f + i), 1, 1);
                }
                yield return null;
            }
            foreach (var r in lista) if (r != null) Destroy(r.gameObject);
        }

        // ------------------------------------------------------------ pódio 3D
        static Material Mat(Color c, float brilho, float metal = 0f)
        {
            var m = ITMKarts.Mat(c, brilho);
            if (metal > 0f && m.HasProperty("_Metallic")) m.SetFloat("_Metallic", metal);
            return m;
        }

        void MontarPodio(List<ArcadeKart> classif, ArcadeKart kartJ, int pos, ITMEmote.Tipo emote)
        {
            // ao lado da linha de partida, virado para a pista
            Vector3 p0 = pista.PontoDaPista(0);
            Vector3 frente = (pista.PontoDaPista(4) - p0); frente.y = 0; frente.Normalize();
            Vector3 direita = Vector3.Cross(Vector3.up, frente);
            Vector3 centro = p0 - direita * 20f + frente * 6f;
            RaycastHit hit;
            if (Physics.Raycast(centro + Vector3.up * 60f, Vector3.down, out hit, 120f, ~0, QueryTriggerInteraction.Ignore)) centro.y = hit.point.y;

            podio = new GameObject("ITM_Podio").transform;
            podio.position = centro;
            podio.rotation = Quaternion.LookRotation(direita, Vector3.up); // a frente do pódio olha para a pista

            var branco = Mat(Color.white, 0.3f);
            Color[] topo = { ITMUI.Hex("FFC93C"), ITMUI.Hex("D6DCE6"), ITMUI.Hex("D08A4A") };
            float[] alturas = { 1.8f, 1.25f, 0.8f };
            float[] xs = { 0f, 2.7f, -2.7f }; // visto da câmara: 2.º à esquerda, 3.º à direita
            var degraus = new Vector3[3];
            for (int i = 0; i < 3; i++)
            {
                var d = GameObject.CreatePrimitive(PrimitiveType.Cube);
                d.name = "Degrau" + (i + 1);
                d.transform.SetParent(podio, false);
                d.transform.localPosition = new Vector3(xs[i], alturas[i] * 0.5f, 0);
                d.transform.localScale = new Vector3(2.6f, alturas[i], 2.4f);
                d.GetComponent<Renderer>().sharedMaterial = branco;
                var tp = GameObject.CreatePrimitive(PrimitiveType.Cube);
                Destroy(tp.GetComponent<Collider>());
                tp.transform.SetParent(podio, false);
                tp.transform.localPosition = new Vector3(xs[i], alturas[i] + 0.06f, 0);
                tp.transform.localScale = new Vector3(2.7f, 0.12f, 2.5f);
                tp.GetComponent<Renderer>().sharedMaterial = Mat(topo[i], 0.7f, 0.6f);
                // número na frente
                var tx = new GameObject("Numero").AddComponent<TextMesh>();
                tx.transform.SetParent(podio, false);
                tx.transform.localPosition = new Vector3(xs[i], alturas[i] * 0.5f, 1.21f);
                tx.transform.localRotation = Quaternion.Euler(0, 180, 0);
                tx.font = ITMUI.Fonte;
                tx.GetComponent<MeshRenderer>().sharedMaterial = ITMUI.Fonte.material;
                tx.text = (i + 1).ToString();
                tx.fontSize = 120; tx.characterSize = 0.07f;
                tx.anchor = TextAnchor.MiddleCenter; tx.alignment = TextAlignment.Center;
                tx.color = ITMUI.AzulEscuro;
                degraus[i] = new Vector3(xs[i], alturas[i] + 0.12f, 0);
            }

            // os 3 primeiros sobem ao pódio
            for (int r = 0; r < 3 && r < classif.Count; r++)
            {
                var k = classif[r];
                bool eJogador = k == kartJ;
                int id = eJogador ? PlayerPrefs.GetInt("ITM_Piloto", 0) : IdDoPiloto(k);
                if (id < 0) continue;
                var tipo = eJogador ? emote : (r == 0 ? ITMEmote.Tipo.Saltitar : ITMEmote.Tipo.PunhoNoAr);
                Personagem(id, degraus[r], tipo, eJogador);
            }
            // em 4.º (ou pior): fica no chão ao lado do pódio, triste
            if (pos > 3) Personagem(PlayerPrefs.GetInt("ITM_Piloto", 0), new Vector3(5.4f, 0f, 1.2f), emote, true);

            // confetis 3D por cima do pódio
            if (pos <= 3) Confetis3D(podio.TransformPoint(new Vector3(0, 7f, 0)));

            // câmara do pódio
            var cg = new GameObject("CamaraPodio");
            camPodio = cg.AddComponent<Camera>();
            camPodio.depth = 50;
            camPodio.fieldOfView = 42f;
            camPodio.nearClipPlane = 0.2f;
            camPodio.farClipPlane = 1500f;
            var principal = Camera.main;
            if (principal != null) { camPodio.clearFlags = principal.clearFlags; camPodio.backgroundColor = principal.backgroundColor; principal.enabled = false; }
            else camPodio.clearFlags = CameraClearFlags.Skybox;
        }

        // Descobre que personagem ITM está a conduzir um kart (pelo nome "Piloto ITM: ...").
        static int IdDoPiloto(ArcadeKart k)
        {
            foreach (var t in k.GetComponentsInChildren<Transform>(true))
            {
                if (!t.name.StartsWith("Piloto ITM: ")) continue;
                string n = t.name.Substring("Piloto ITM: ".Length);
                for (int i = 0; i < ITMElenco.Nomes.Length; i++) if (ITMElenco.Nomes[i] == n) return i;
            }
            return Random.Range(5, ITMElenco.Total);
        }

        void Personagem(int id, Vector3 local, ITMEmote.Tipo tipo, bool jogador)
        {
            var go = ITMElenco.Criar(id);
            if (go == null) return;
            var rig = go.GetComponent<ITMRig>();
            if (rig != null && rig.sentado) rig.Sentar(false);
            var t = go.transform;
            t.SetParent(podio, false);
            t.localRotation = Quaternion.identity; // a cara olha para a frente do pódio (para a câmara)
            t.localPosition = Vector3.zero;
            t.localScale = Vector3.one;
            Bounds b = Limites(go);
            float s = (jogador ? 2.0f : 1.8f) / Mathf.Max(0.01f, b.size.y);
            t.localScale = Vector3.one * s;
            b = Limites(go);
            float base_ = podio.InverseTransformPoint(b.min).y;
            Vector3 c = podio.InverseTransformPoint(b.center);
            t.localPosition = local - new Vector3(c.x, base_, c.z) + new Vector3(0, 0, 0);
            go.AddComponent<ITMEmote>().tipo = tipo;
        }

        static Bounds Limites(GameObject go)
        {
            var rs = go.GetComponentsInChildren<Renderer>();
            if (rs.Length == 0) return new Bounds(go.transform.position, Vector3.one);
            Bounds b = rs[0].bounds;
            for (int i = 1; i < rs.Length; i++) b.Encapsulate(rs[i].bounds);
            return b;
        }

        static void Confetis3D(Vector3 p)
        {
            var go = new GameObject("Confetis");
            go.transform.position = p;
            var ps = go.AddComponent<ParticleSystem>();
            ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            var main = ps.main;
            main.duration = 4f;
            main.loop = true;
            main.startLifetime = 4f;
            main.startSpeed = new ParticleSystem.MinMaxCurve(1f, 4f);
            main.startSize = new ParticleSystem.MinMaxCurve(0.12f, 0.25f);
            main.gravityModifier = 0.25f;
            main.startRotation = new ParticleSystem.MinMaxCurve(0f, Mathf.PI * 2f);
            var g = new Gradient();
            g.SetKeys(new[] { new GradientColorKey(ITMUI.Amarelo, 0f), new GradientColorKey(ITMUI.AzulTurbo, 0.33f), new GradientColorKey(ITMUI.Vermelho, 0.66f), new GradientColorKey(Color.white, 1f) },
                      new[] { new GradientAlphaKey(1f, 0f), new GradientAlphaKey(1f, 1f) });
            main.startColor = new ParticleSystem.MinMaxGradient(g) { mode = ParticleSystemGradientMode.RandomColor };
            var em = ps.emission;
            em.rateOverTime = 60f;
            var sh = ps.shape;
            sh.shapeType = ParticleSystemShapeType.Box;
            sh.scale = new Vector3(8f, 0.5f, 4f);
            var rot = ps.rotationOverLifetime;
            rot.enabled = true;
            rot.z = new ParticleSystem.MinMaxCurve(-4f, 4f);
            var r = go.GetComponent<ParticleSystemRenderer>();
            var shd = Shader.Find("Sprites/Default");
            if (shd != null) r.sharedMaterial = new Material(shd);
            ps.Play();
        }
    }
}
