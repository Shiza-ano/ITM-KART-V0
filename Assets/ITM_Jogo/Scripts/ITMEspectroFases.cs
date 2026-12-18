using System.Collections;
using System.Collections.Generic;
using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace ITMJogo
{
    // REMAKE: o REINO DO ESPECTRO muda a cada volta (o melhor mapa do jogo)
    //  volta 1: o castelo sombrio, como sempre
    //  volta 2: o mundo vira do avesso — o céu fica vermelho e o reino inteiro aparece de cabeça para baixo lá em cima
    //  volta 3: o reino desaba — pedras a cair à frente, a pista a partir-se atrás e o Espectro gigante a lançar raios
    //           (aviso vermelho no chão durante 1,2 s; quem lá estiver quando o raio cai perde 40 % da velocidade)
    public class ITMEspectroFases : MonoBehaviour
    {
        const string Cena = "ITM_Espectro";

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Iniciar()
        {
            SceneManager.sceneLoaded += (s, m) => Talvez(s);
            Talvez(SceneManager.GetActiveScene());
        }

        static void Talvez(Scene s)
        {
            if (s.name != Cena) return;
            new GameObject("ITM_EspectroFases").AddComponent<ITMEspectroFases>();
        }

        int fase = 1;
        ArcadeKart jogador;
        float proxRaio, proxPedra, proxRasto;
        GameObject avesso, gigante;
        Material matRaio, matAviso, matPedra, matChao;
        readonly List<Transform> caindo = new List<Transform>();
        readonly List<float> velQueda = new List<float>();

        void Start()
        {
            if (GameObject.Find("ITM_Pista") == null) { Destroy(gameObject); return; }
            matRaio = Mat(new Color(0.8f, 0.45f, 1f), true);
            matAviso = Mat(new Color(1f, 0.1f, 0.15f, 0.6f), true);
            matPedra = Mat(new Color(0.16f, 0.13f, 0.2f), false);
            matChao = Mat(new Color(0.28f, 0.26f, 0.3f), false);
        }

        static Material Mat(Color c, bool brilha)
        {
            var m = new Material(Shader.Find("Universal Render Pipeline/Lit") ?? Shader.Find("Standard"));
            m.color = c;
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", c);
            if (brilha) { m.EnableKeyword("_EMISSION"); m.SetColor("_EmissionColor", c * 2.5f); }
            return m;
        }

        void Update()
        {
            var pista = ITMPista.Atual;
            if (pista == null) return;
            if (jogador == null)
            {
                foreach (var k in FindObjectsByType<ArcadeKart>(FindObjectsSortMode.None)) if (ITMPista.EJogador(k)) { jogador = k; break; }
                if (jogador == null) return;
            }
            int v = pista.Volta(jogador);
            if (v > fase)
            {
                fase = v;
                if (fase == 2) StartCoroutine(Avesso());
                if (fase >= 3) StartCoroutine(Desaba());
            }
            if (fase >= 3) Fase3(pista);
            for (int i = caindo.Count - 1; i >= 0; i--)
            {
                var t = caindo[i];
                if (t == null) { caindo.RemoveAt(i); velQueda.RemoveAt(i); continue; }
                velQueda[i] += 22f * Time.deltaTime;
                t.position += Vector3.down * velQueda[i] * Time.deltaTime;
                t.Rotate(40f * Time.deltaTime, 25f * Time.deltaTime, 0f);
                if (t.position.y < -60f) { Destroy(t.gameObject); caindo.RemoveAt(i); velQueda.RemoveAt(i); }
            }
        }

        // ---------------------------------------------------------------- volta 2: o mundo do avesso
        IEnumerator Avesso()
        {
            ITMPista.Mensagem("O REINO VIROU DO AVESSO!");
            var cen = GameObject.Find("ITM_Cenario");
            if (cen != null && avesso == null)
            {
                avesso = Instantiate(cen);
                avesso.name = "ITM_ReinoAvesso";
                foreach (var c in avesso.GetComponentsInChildren<Collider>(true)) Destroy(c);
                foreach (var l in avesso.GetComponentsInChildren<Light>(true)) l.enabled = false;
                avesso.transform.position = new Vector3(0f, 150f, 0f);
                avesso.transform.localScale = new Vector3(1f, -1f, 1f);
            }
            Color f0 = RenderSettings.fogColor, a0 = RenderSettings.ambientLight;
            for (float t = 0; t < 1f; t += Time.deltaTime / 2.5f)
            {
                RenderSettings.fogColor = Color.Lerp(f0, new Color(0.45f, 0.05f, 0.12f), t);
                RenderSettings.ambientLight = Color.Lerp(a0, new Color(0.5f, 0.12f, 0.2f), t);
                yield return null;
            }
        }

        // ---------------------------------------------------------------- volta 3: o reino desaba
        IEnumerator Desaba()
        {
            ITMPista.Mensagem("ÚLTIMA VOLTA: O REINO ESTÁ A DESABAR!");
            if (gigante == null)
            {
                // o Espectro gigante no céu, à frente do centro da pista
                var p = ITMPista.Atual;
                Vector3 c = Vector3.zero;
                for (int i = 0; i < p.NumPontos; i += 10) c += p.PontoDaPista(i);
                c /= Mathf.Max(1, (p.NumPontos + 9) / 10);
                gigante = new GameObject("ITM_EspectroGigante");
                gigante.transform.position = c + new Vector3(0, 90, 260);
                Parte(PrimitiveType.Sphere, gigante.transform, Vector3.zero, new Vector3(70, 64, 60), matPedra);
                Parte(PrimitiveType.Capsule, gigante.transform, new Vector3(0, -80, 0), new Vector3(80, 60, 50), matPedra);
                foreach (int s in new[] { -1, 1 })
                {
                    Parte(PrimitiveType.Capsule, gigante.transform, new Vector3(s * 34, 32, 0), new Vector3(10, 34, 10), matPedra).transform.localRotation = Quaternion.Euler(0, 0, -s * 30);
                    Parte(PrimitiveType.Sphere, gigante.transform, new Vector3(s * 14, 4, -28), new Vector3(16, 6, 4), matRaio);
                }
                var l = gigante.AddComponent<Light>(); l.type = LightType.Point; l.range = 400; l.intensity = 3f; l.color = new Color(0.75f, 0.3f, 1f);
            }
            Color f0 = RenderSettings.fogColor;
            for (float t = 0; t < 1f; t += Time.deltaTime / 2f)
            {
                RenderSettings.fogColor = Color.Lerp(f0, new Color(0.25f, 0.05f, 0.3f), t);
                yield return null;
            }
        }

        static GameObject Parte(PrimitiveType tipo, Transform pai, Vector3 pos, Vector3 esc, Material mat)
        {
            var g = GameObject.CreatePrimitive(tipo);
            Destroy(g.GetComponent<Collider>());
            g.transform.SetParent(pai, false); g.transform.localPosition = pos; g.transform.localScale = esc;
            g.GetComponent<MeshRenderer>().sharedMaterial = mat;
            return g;
        }

        void Fase3(ITMPista pista)
        {
            float dist;
            int ij = pista.MaisProximo(jogador.transform.position, -1, out dist);
            if (Time.time > proxPedra)   // pedras a cair do céu ao lado da estrada, à frente do jogador
            {
                proxPedra = Time.time + 0.5f;
                var q = pista.PontoDaPista(ij + Random.Range(25, 60)) + new Vector3(Random.Range(-14f, 14f), 70f, Random.Range(-14f, 14f));
                var g = Parte(PrimitiveType.Cube, null, q, Vector3.one * Random.Range(2f, 5f), matPedra);
                caindo.Add(g.transform); velQueda.Add(0f);
            }
            if (Time.time > proxRasto)   // a pista a partir-se atrás (pedaços de chão a cair)
            {
                proxRasto = Time.time + 0.35f;
                var q = pista.PontoDaPista(ij - Random.Range(15, 30)) + new Vector3(Random.Range(-5f, 5f), -0.5f, Random.Range(-5f, 5f));
                var g = Parte(PrimitiveType.Cube, null, q, new Vector3(Random.Range(2f, 4f), 0.6f, Random.Range(2f, 4f)), matChao);
                caindo.Add(g.transform); velQueda.Add(2f);
            }
            if (Time.time > proxRaio)
            {
                proxRaio = Time.time + Random.Range(3.0f, 4.5f);
                StartCoroutine(Raio(pista.PontoDaPista(ij + Random.Range(18, 40)) + new Vector3(Random.Range(-3f, 3f), 0.05f, Random.Range(-3f, 3f))));
            }
        }

        IEnumerator Raio(Vector3 p)
        {
            var aviso = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            Destroy(aviso.GetComponent<Collider>());
            aviso.transform.position = p; aviso.transform.localScale = new Vector3(8f, 0.02f, 8f);
            aviso.GetComponent<MeshRenderer>().sharedMaterial = matAviso;
            yield return new WaitForSeconds(1.2f);
            Destroy(aviso);
            var raio = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            Destroy(raio.GetComponent<Collider>());
            raio.transform.position = p + Vector3.up * 60f; raio.transform.localScale = new Vector3(1.6f, 60f, 1.6f);
            raio.GetComponent<MeshRenderer>().sharedMaterial = matRaio;
            var l = raio.AddComponent<Light>(); l.type = LightType.Point; l.range = 40f; l.intensity = 8f; l.color = new Color(0.8f, 0.45f, 1f);
            foreach (var k in FindObjectsByType<ArcadeKart>(FindObjectsSortMode.None))
            {
                var d = k.transform.position - p; d.y = 0f;
                if (d.sqrMagnitude > 16f) continue;
                var rb = k.GetComponent<Rigidbody>();
                if (rb != null) rb.linearVelocity = rb.linearVelocity * 0.6f + Vector3.up * 4f;
            }
            yield return new WaitForSeconds(0.25f);
            Destroy(raio);
        }
    }
}
