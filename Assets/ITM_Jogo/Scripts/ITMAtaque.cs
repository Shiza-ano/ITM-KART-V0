using System.Collections;
using System.Collections.Generic;
using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // O ATAQUE AO DESFILADEIRO (25/12/2026): só no MODO HISTÓRIA, na última ronda do boss do capítulo 4.
    //  42 % da pista  o Magma ataca: o céu fica cor de fogo e caem bolas de lava (aviso no chão 1,3 s antes) até ao fim;
    //  84 %           vê-se a nave lá ao fundo, com a malta à espera ao lado;
    //  95 %           uma bola gigante cai em cima do kart, SEMPRE antes da meta: ecrã preto. Ir à frente ou atrás dá o mesmo.
    // Na corrida livre o Desfiladeiro é a corrida normal.
    public class ITMAtaque : MonoBehaviour
    {
        const float Comeca = 0.42f, VeNave = 0.84f, Bate = 0.95f;
        public static bool Hoje { get { return Teste || !ITMOnline.EmCorrida && ITMHistoria.EmDesbloqueio && ITMHistoria.PistaAtual.cena == "ITM_CanyonAB" && ITMHistoria.RondaAtual >= ITMHistoria.RondasPara(ITMHistoria.B, ITMHistoria.P) - 1; } }

        // só no Editor: experimentar o ataque na corrida livre (guião: pref ITM_TesteAtaque 1)
        static bool Teste { get { return Application.isEditor && PlayerPrefs.GetInt("ITM_TesteAtaque", 0) == 1 && UnityEngine.SceneManagement.SceneManager.GetActiveScene().name == "ITM_CanyonAB"; } }

        ITMPista pista; int fase; float proxima, calor, avisoT; bool fimDado, arrancou;
        Color nevoa0, amb0, sol0; float ini0, fim0; Light sol; Material ceu;
        RectTransform raiz, palco; Text tAviso; Image cara, tapa; Transform nave;
        static readonly Color Brasa = new Color(0.62f, 0.2f, 0.07f);

        public static void Criar(ITMPista p)
        {
            if (p == null || !Hoje) return;
            new GameObject("ITM Ataque").AddComponent<ITMAtaque>().pista = p;
        }

        void Start()
        {
            Canvas cv; palco = ITMUI.NovoCanvas("UI Ataque", 33, out cv); cv.transform.SetParent(transform, false);
            tapa = ITMUI.Img(cv.transform, "Tapa", null, new Color(0f, 0f, 0f, 0f)); ITMUI.Encher(tapa.rectTransform); tapa.raycastTarget = false; tapa.rectTransform.SetAsFirstSibling();
            raiz = ITMUI.Novo(palco, "Aviso"); ITMUI.PosC(raiz, 960, 330, 900, 120);
            cara = ITMUI.Img(raiz, "Cara", null, Color.white); cara.preserveAspect = true; cara.raycastTarget = false; ITMUI.Local(cara.rectTransform, -400, 0, 130, 130);
            tAviso = ITMUI.Txt(raiz, "T", "", 42, ITMUI.Amarelo, TextAnchor.MiddleLeft); ITMUI.Local(tAviso.rectTransform, 80, 0, 800, 60); ITMUI.Contorno(tAviso, ITMUI.AzulEscuro, 4f); ITMUI.UmaLinha(tAviso, 42, 20); tAviso.raycastTarget = false;
            raiz.gameObject.SetActive(false);
        }

        void Falar(int id, string s, float dur)
        {
            cara.sprite = ITMUI.Spr(ITMVariantes.Cabeca(id, 0)); cara.enabled = cara.sprite != null;
            tAviso.text = s; avisoT = dur; raiz.gameObject.SetActive(true); raiz.localScale = Vector3.one * 0.4f;
        }

        void Update()
        {
            var eu = pista != null ? pista.KartJogador : null; if (eu == null || !pista.Comecou || fimDado) return;
            float dt = Time.deltaTime, a = pista.Avanco(eu);
            if (!arrancou) { arrancou = a < 0.3f; if (!arrancou) return; }   // 28/12: a grelha das A-B fica antes da linha 0 e contava como 100 % da pista
            if (avisoT > 0f) { avisoT -= dt; raiz.localScale = Vector3.Lerp(raiz.localScale, Vector3.one, dt * 10f); if (avisoT <= 0f) raiz.gameObject.SetActive(false); }
            if (fase == 0 && a >= Comeca) Atacar(eu);
            if (fase >= 1)
            {
                calor = Mathf.MoveTowards(calor, 1f, dt / 5f); Ceu(calor);
                if (Time.time >= proxima && a < Bate - 0.02f) { proxima = Time.time + Mathf.Lerp(1.7f, 0.85f, (a - Comeca) / (Bate - Comeca)); StartCoroutine(Bola(eu)); }
            }
            if (fase == 1 && a >= VeNave) { fase = 2; Falar(35, "A NAVE! ESTÁ MESMO ALI!", 3f); }
            if (fase == 2 && a >= Bate) { fase = 3; fimDado = true; StartCoroutine(Fim(eu)); }
        }

        void Atacar(ArcadeKart eu)
        {
            fase = 1; proxima = Time.time + 1f;
            nevoa0 = RenderSettings.fogColor; amb0 = RenderSettings.ambientLight; ini0 = RenderSettings.fogStartDistance; fim0 = RenderSettings.fogEndDistance;
            sol = RenderSettings.sun; if (sol != null) sol0 = sol.color;
            if (RenderSettings.skybox != null) { ceu = new Material(RenderSettings.skybox); RenderSettings.skybox = ceu; }   // cópia: não mexe no ficheiro
            ITMCamaraColisao.Abanar(0.7f); ITMSons.Explosao(); Falar(13, "DAQUI NÃO SAI NINGUÉM.", 3.4f);
            Nave();
            int i0 = Mathf.RoundToInt(pista.fimIdx * Comeca);   // o chão a arder dos dois lados, daqui até à meta
            for (int i = i0; i < pista.fimIdx; i += 26) for (int l = -1; l <= 1; l += 2) Fogueira(i + (l > 0 ? 13 : 0), l * (Largura(i) + Random.Range(2.5f, 7f)));
        }

        float Largura(int i) { return pista.larguras != null && i < pista.larguras.Length ? pista.larguras[i] : 6f; }
        Vector3 Sitio(int i, float lado, out Vector3 frente)
        {
            i = Mathf.Clamp(i, 1, pista.pontos.Length - 2); frente = pista.pontos[i + 1] - pista.pontos[i - 1]; frente.y = 0f;
            if (frente.sqrMagnitude < 1e-4f) frente = Vector3.forward;
            frente.Normalize(); return pista.pontos[i] + Vector3.Cross(Vector3.up, frente) * lado;
        }
        static Vector3 Chao(Vector3 p)
        {
            RaycastHit h; return Physics.Raycast(p + Vector3.up * 30f, Vector3.down, out h, 80f, ~(1 << 2), QueryTriggerInteraction.Ignore) ? h.point : p;
        }

        void Fogueira(int i, float lado)
        {
            Vector3 f; var p = Chao(Sitio(i, lado, out f)); if (Mathf.Abs(p.y - pista.pontos[Mathf.Clamp(i, 1, pista.pontos.Length - 2)].y) > 9f) return;
            var g = new GameObject("Fogueira"); g.transform.SetParent(transform, false); g.transform.position = p;
            g.AddComponent<ITMChamas>().tam = Random.Range(1.6f, 3.2f);
        }

        void Ceu(float k)
        {
            RenderSettings.fogColor = Color.Lerp(nevoa0, Brasa, k * 0.85f); RenderSettings.ambientLight = Color.Lerp(amb0, new Color(0.62f, 0.34f, 0.24f), k * 0.8f);
            RenderSettings.fogStartDistance = Mathf.Lerp(ini0, 30f, k); RenderSettings.fogEndDistance = Mathf.Lerp(fim0, Mathf.Min(fim0, 420f), k);
            if (sol != null) sol.color = Color.Lerp(sol0, new Color(1f, 0.5f, 0.24f), k);
            if (ceu == null) return;
            var c = Color.Lerp(Color.white, new Color(1f, 0.42f, 0.22f), k);
            if (ceu.HasProperty("_Tint")) ceu.SetColor("_Tint", c * 0.5f); if (ceu.HasProperty("_Color")) ceu.SetColor("_Color", c);
        }

        void Nave()
        {
            Vector3 f; int i = pista.fimIdx; var p = Chao(Sitio(i + 9, Largura(i) + 13f, out f));
            var g = new GameObject("NaveEspera").transform; g.SetParent(transform, false); g.position = p + Vector3.up * 3.4f; g.rotation = Quaternion.LookRotation(Quaternion.Euler(0f, -120f, 0f) * f);
            nave = ITMKitModelo.Criar("kr_g_nave_c", g);
            if (nave != null)
            {
                var b = nave.GetComponent<MeshFilter>().sharedMesh.bounds; float e = 17f / Mathf.Max(0.5f, Mathf.Max(b.size.x, b.size.z));
                nave.localScale = Vector3.one * e; nave.localPosition = new Vector3(0f, -b.min.y * e, 0f);
            }
            var luz = new GameObject("Luz").AddComponent<Light>(); luz.transform.SetParent(g, false); luz.transform.localPosition = new Vector3(0f, -0.4f, 0f); luz.type = LightType.Point; luz.color = new Color(0.45f, 0.9f, 1f); luz.range = 26f; luz.intensity = 5f;
            int[] malta = { 8, 15, 5, 0 }; int eu = Mathf.Max(0, ITMPista.PilotoDe(pista.KartJogador));
            for (int k = 0; k < malta.Length; k++)
            {
                if (malta[k] == eu) continue;
                Vector3 f2; var q = Chao(Sitio(i + 1 + k * 2, Largura(i) + 3.2f + (k % 2) * 1.4f, out f2));
                var m = new GameObject("Espera " + malta[k]); m.transform.SetParent(transform, false); m.transform.position = q; m.transform.rotation = Quaternion.LookRotation(-f2);
                var gi = m.AddComponent<ITMGigante>(); gi.id = malta[k]; gi.altura = 2.3f;
            }
        }

        // bola de lava: anel de aviso no chão, 1,3 s a cair, rebenta (só apanha quem lá estiver a menos de 3,4 m)
        IEnumerator Bola(ArcadeKart eu)
        {
            float v = eu.Rigidbody != null ? eu.Rigidbody.linearVelocity.magnitude : 20f; float dist; int i = pista.MaisProximo(eu.transform.position, -1, out dist);
            i += Mathf.RoundToInt((v * 1.3f + Random.Range(10f, 34f)) / 2f); if (i >= pista.fimIdx - 6) yield break;
            Vector3 f; var alvo = Chao(Sitio(i, Random.Range(-0.85f, 0.85f) * Largura(i), out f)) + Vector3.up * 0.1f;
            var aviso = GameObject.CreatePrimitive(PrimitiveType.Cylinder); Destroy(aviso.GetComponent<Collider>()); aviso.transform.SetParent(transform, false); aviso.transform.position = alvo; aviso.transform.localScale = new Vector3(1f, 0.02f, 1f);
            aviso.GetComponent<Renderer>().sharedMaterial = ITMKitModelo.Mat("e_FF5A1A");
            var bola = Rocha(1.5f); Vector3 de = alvo + Vector3.up * 62f - f * -26f; float t = 0f;
            while (t < 1f)
            {
                t += Time.deltaTime / 1.3f; bola.position = Vector3.Lerp(de, alvo, t * t); bola.Rotate(260f * Time.deltaTime, 190f * Time.deltaTime, 0f);
                float r = Mathf.Lerp(1f, 6.6f, t); aviso.transform.localScale = new Vector3(r, 0.02f, r);
                if (Random.value < Time.deltaTime * 40f) Rasto(bola.position, 1.8f);
                yield return null;
            }
            Destroy(bola.gameObject); Destroy(aviso);
            ITMPowerups.Explosao(alvo, 3.4f, null);
            float d = Vector3.Distance(eu.transform.position, alvo); ITMCamaraColisao.Abanar(Mathf.Clamp01(1f - d / 45f) * 0.5f); if (d < 55f) ITMSons.Explosao(Mathf.Clamp01(1f - d / 60f) * 0.7f);
            var resto = new GameObject("Resto"); resto.transform.SetParent(transform, false); resto.transform.position = alvo; resto.AddComponent<ITMChamas>().tam = 1.1f; Destroy(resto, 7f);
        }

        Transform Rocha(float raio)
        {
            var g = GameObject.CreatePrimitive(PrimitiveType.Sphere); Destroy(g.GetComponent<Collider>()); g.transform.SetParent(transform, false); g.transform.localScale = Vector3.one * raio * 2f; g.GetComponent<Renderer>().sharedMaterial = ITMKitModelo.Mat("e_FF7A2A");
            for (int k = 0; k < 9; k++)
            {
                var c = GameObject.CreatePrimitive(PrimitiveType.Cube); Destroy(c.GetComponent<Collider>()); c.transform.SetParent(g.transform, false);
                c.transform.localPosition = Random.onUnitSphere * 0.42f; c.transform.localRotation = Random.rotation; c.transform.localScale = Vector3.one * Random.Range(0.28f, 0.5f); c.GetComponent<Renderer>().sharedMaterial = ITMKitModelo.Mat("c_3A2420");
            }
            return g.transform;
        }
        static void Rasto(Vector3 p, float r)
        {
            var g = ITMPowerups.Mancha(p, r * 0.6f, Color.Lerp(new Color(1f, 0.75f, 0.3f, 0.8f), new Color(0.9f, 0.3f, 0.08f, 0.7f), Random.value)); var c = g.AddComponent<ITMCrescerSumir>(); c.ate = r * 1.6f; c.dur = 0.55f; c.subir = 1f;
        }

        IEnumerator Fim(ArcadeKart eu)
        {
            Falar(13, "EU DISSE QUE NÃO.", 5f);
            var bola = Rocha(5f); float t = 0f;
            while (t < 1f)
            {
                t += Time.deltaTime / 0.9f; var alvo = eu.transform.position + eu.transform.forward * 5f;
                bola.position = Vector3.Lerp(alvo + Vector3.up * 70f + eu.transform.forward * 40f, alvo, t * t); bola.Rotate(120f * Time.deltaTime, 60f * Time.deltaTime, 0f);
                if (Random.value < Time.deltaTime * 50f) Rasto(bola.position, 5f);
                yield return null;
            }
            Destroy(bola.gameObject); ITMPowerups.Fogo(eu.transform.position, 6f); ITMSons.Explosao(); ITMCamaraColisao.Abanar(1f);
            eu.SetCanMove(false); if (eu.Rigidbody != null) eu.Rigidbody.AddForce(Vector3.up * 8f - eu.transform.forward * 6f, ForceMode.VelocityChange);
            raiz.gameObject.SetActive(false); tapa.color = new Color(1f, 0.8f, 0.55f, 1f); float esc = Time.timeScale; Time.timeScale = 0.35f;
            float v0 = AudioListener.volume;
            for (float k = 0f; k < 1f; k += Time.unscaledDeltaTime / 1.6f) { tapa.color = Color.Lerp(new Color(1f, 0.8f, 0.55f, 1f), new Color(0.25f, 0.03f, 0f, 0.35f), k); yield return null; }
            for (float k = 0f; k < 1f; k += Time.unscaledDeltaTime / 1.4f) { tapa.color = Color.Lerp(new Color(0.25f, 0.03f, 0f, 0.35f), Color.black, k); AudioListener.volume = Mathf.Lerp(v0, 0f, k); yield return null; }
            tapa.color = Color.black; Time.timeScale = esc <= 0f ? 1f : esc;
            yield return new WaitForSecondsRealtime(1.2f);
            AudioListener.volume = v0;
            ITMHistoria.Avaliar(1, 0, 0);   // perder ou ganhar dá o mesmo: a história continua
            ITMHistoriaUI.AbrirNaPista = false; ITMModo.Terminar(); ITMSelecaoPersonagem.AbrirHistoriaAoEntrar = true; ITMCortina.Cena(ITMSelecaoPersonagem.Cena);
        }

        void OnDestroy() { if (Time.timeScale < 0.9f && fimDado) Time.timeScale = 1f; }
    }

    // chamas no chão: 7 manchas por segundo perto da câmara (longe não gasta nada)
    public class ITMChamas : MonoBehaviour
    {
        public float tam = 2f; float prox;
        void Update()
        {
            if (Time.time < prox) return;
            prox = Time.time + 0.14f; var cam = Camera.main; if (cam == null || (cam.transform.position - transform.position).sqrMagnitude > 90f * 90f) { prox += 0.5f; return; }
            var g = ITMPowerups.Mancha(transform.position + new Vector3(Random.Range(-0.4f, 0.4f) * tam, tam * 0.35f, Random.Range(-0.4f, 0.4f) * tam), tam * 0.7f, Color.Lerp(new Color(1f, 0.8f, 0.3f, 0.85f), new Color(1f, 0.32f, 0.06f, 0.8f), Random.value));
            var c = g.AddComponent<ITMCrescerSumir>(); c.ate = tam * 0.3f; c.dur = 0.6f; c.subir = tam * 1.6f;
        }
    }
}
