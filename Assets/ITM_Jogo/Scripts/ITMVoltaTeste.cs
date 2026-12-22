using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace ITMJogo
{
    // 21/12 (noite): PILOTO DE TESTES (só o menu do Editor o liga; no .exe nunca é criado). Menu ITM > Remake > Volta de teste.
    // Entra em cada mapa do plano, conduz UMA volta com a física e os comandos do jogador, tira fotos do ecrã do jogo ao longo
    // da pista e escreve um relatório: fps, erros da consola, sítios onde encravou (e fez o resgate, como a tecla R) e
    // sítios onde saiu da estrada. Plano: Assets/_Recursos/Extra~/teste/plano.txt, uma linha por corrida:
    //   cena clima hora fotos      ex.: ITM_Favela 2 1 14   (clima e hora = números de ITMCondicoes; 0 = do mapa)
    public class ITMVoltaTeste : MonoBehaviour
    {
        public const string Chave = "ITM_VoltaTeste";
        public static string Pasta { get { return Application.dataPath + "/_Recursos/Extra~/teste"; } }
        public static bool Acabou;

        struct Linha { public string cena; public int clima, hora, fotos, modo; }
        readonly List<string> erros = new List<string>();
        ArcadeKart kart; ITMPista pista; int idx; float dist, encravado; bool conduzir;
        System.Func<KeyboardInput, InputData, InputData> antes;

        IEnumerator Start()
        {
            DontDestroyOnLoad(gameObject); Acabou = false; Application.runInBackground = true;
            Directory.CreateDirectory(Pasta);
            var plano = new List<Linha>(); string fp = Pasta + "/plano.txt";
            if (File.Exists(fp))
                foreach (var l in File.ReadAllLines(fp))
                {
                    var p = l.Trim().Split(' '); if (p.Length < 1 || p[0].Length < 4 || p[0][0] == '#') continue;
                    var x = new Linha { cena = p[0], fotos = 14 };
                    if (p.Length > 1) int.TryParse(p[1], out x.clima); if (p.Length > 2) int.TryParse(p[2], out x.hora); if (p.Length > 3) int.TryParse(p[3], out x.fotos); if (p.Length > 4) int.TryParse(p[4], out x.modo);   // 5.º número = modo (0 corrida, 1 taça, 2 contra-relógio, 3 série, 4 fruta)
                    plano.Add(x);
                }
            else foreach (var m in ITMMapas.Lista) if (!string.IsNullOrEmpty(m.cena)) plano.Add(new Linha { cena = m.cena, fotos = m.ab ? 24 : 14 });
            // as escolhas do jogador voltam ao que eram no fim
            var clima0 = ITMCondicoes.Escolhido; var hora0 = ITMCondicoes.HoraEscolhida; var modo0 = ITMModo.Atual;
            Application.logMessageReceived += Registo;
            antes = KeyboardInput.Assistencia; KeyboardInput.Assistencia = Conduzir;
            File.WriteAllText(Pasta + "/relatorio.txt", "");
            foreach (var l in plano)
            {
                ITMCondicoes.Escolhido = (ITMCondicoes.Clima)l.clima; ITMCondicoes.HoraEscolhida = (ITMCondicoes.Hora)l.hora; ITMModo.Atual = (ITMModo.Modo)l.modo;
                yield return Corrida(l);
            }
            ITMCondicoes.Escolhido = clima0; ITMCondicoes.HoraEscolhida = hora0; ITMModo.Atual = modo0;
            Application.logMessageReceived -= Registo; KeyboardInput.Assistencia = antes; Time.timeScale = 1f;
            Escrever("FIM");
            Acabou = true;
        }

        void Registo(string msg, string pilha, LogType t)
        {
            if (t == LogType.Log || t == LogType.Warning) return;
            string s = t + ": " + msg.Split('\n')[0] + " @ " + (pilha ?? "").Split('\n')[0];
            if (erros.Count < 12 && !erros.Contains(s)) erros.Add(s);
        }

        static void Escrever(string s) { File.AppendAllText(Pasta + "/relatorio.txt", s + "\n"); }
        static string N(float f) { return f.ToString("0.0", CultureInfo.InvariantCulture); }
        static string N(Vector3 v) { return "(" + N(v.x) + " " + N(v.y) + " " + N(v.z) + ")"; }

        IEnumerator Corrida(Linha l)
        {
            erros.Clear(); conduzir = false; kart = null; pista = null;
            string nome = l.cena.Replace("ITM_", "") + (l.clima > 0 ? "_c" + l.clima : "") + (l.hora > 0 ? "_h" + l.hora : "") + (l.modo > 0 ? "_m" + l.modo : "");
            if (!Application.CanStreamedLevelBeLoaded(l.cena)) { Escrever("== " + nome + "  A CENA NÃO EXISTE"); yield break; }
            float t0 = Time.realtimeSinceStartup;
            SceneManager.LoadScene(l.cena);
            yield return null; yield return null;
            while ((ITMPista.Atual == null || !ITMPista.Atual.Comecou) && Time.realtimeSinceStartup - t0 < 75f) yield return null;
            pista = ITMPista.Atual;
            if (pista == null || !pista.Comecou) { yield return Foto(nome + "_00_nao_comecou"); Escrever("== " + nome + "  A CORRIDA NÃO COMEÇOU em 75 s · erros: " + string.Join(" | ", erros)); yield break; }
            foreach (var k in FindObjectsByType<ArcadeKart>(FindObjectsSortMode.None)) if (ITMPista.EJogador(k)) kart = k;
            if (kart == null) { Escrever("== " + nome + "  SEM KART DO JOGADOR"); yield break; }
            float arranque = Time.realtimeSinceStartup - t0;
            int n = pista.pontos.Length; idx = pista.MaisProximo(kart.transform.position, -1, out dist);
            int fim = pista.fimIdx, idx0 = fim > 0 && idx > fim + 60 ? idx - n : idx; int total = fim > 0 ? fim - idx0 - 2 : n;   // a grelha das A-B fica ANTES da amostra 0 (= fim da lista) if (total < 20) total = n;
            maxLotes = maxTri = 0; var notas = new List<string>(); conduzir = true; encravado = 0f;
            float feito = 0f, tMax = Time.time + (pista.fimIdx > 0 ? 330f : 200f), fpsMin = 999f, somaT = 0f, fora = 0f, ini = Time.time; int quadros = 0, lentos = 0, foto = 0, resgates = 0;
            float proxResg = 0f; int ultimoPreso = -999;
            while (feito < total && Time.time < tMax && kart != null && pista != null)
            {
                yield return null;
                int novo = pista.MaisProximo(kart.transform.position, idx, out dist); if (dist > 30f) novo = pista.MaisProximo(kart.transform.position, -1, out dist);
                int dif = novo - idx; if (dif > n / 2) dif -= n; else if (dif < -n / 2) dif += n;
                int real = fim > 0 && novo > fim + 60 ? novo - n : novo; if (fim > 0) feito = Mathf.Max(feito, real - idx0); else if (Mathf.Abs(dif) < 60) feito += dif; idx = novo;
                if (pista.fimIdx > 0 && (pista.JogadorTerminou || real >= fim - 3)) { feito = total; break; }
                float dt = Time.unscaledDeltaTime;
                if (Time.time - ini > 3f) { quadros++; somaT += dt; if (dt > 0.05f) lentos++; fpsMin = Mathf.Min(fpsMin, 1f / Mathf.Max(0.0001f, dt)); }
                if (dist > pista.larguras[idx] + 1.5f) { fora += dt; if (fora > 1f && notas.Count < 12) { notas.Add("fora da estrada na amostra " + idx + " " + N(kart.transform.position)); fora = -6f; } } else if (fora > 0f) fora = 0f;
                float vel = kart.Rigidbody != null ? kart.Rigidbody.linearVelocity.magnitude : 0f;
                encravado = vel < 1.5f ? encravado + dt : 0f;
                if (encravado > 2.5f && Time.time > proxResg)
                {
                    if (notas.Count < 12) notas.Add("ENCRAVOU na amostra " + idx + " " + N(kart.transform.position));
                    yield return Foto(nome + "_encravou_" + idx);
                    // primeiro como a tecla R; se voltar a encravar no mesmo sítio, passa 6 m à frente
                    if (Mathf.Abs(idx - ultimoPreso) > 12) { ultimoPreso = idx; ITMPista.ResgatarKart(kart, 0f); resgates++; encravado = 0f; proxResg = Time.time + 3f; continue; }
                    int j = (idx + 3) % n; var p = pista.pontos[j]; var d = pista.PontoDaPista(j + 3) - p; d.y = 0f;
                    kart.Rigidbody.linearVelocity = Vector3.zero; kart.Rigidbody.angularVelocity = Vector3.zero;
                    kart.transform.SetPositionAndRotation(p + Vector3.up * 0.8f, Quaternion.LookRotation(d.sqrMagnitude > 0.01f ? d : Vector3.forward));
                    resgates++; encravado = 0f; proxResg = Time.time + 3f;
                }
                if (feito >= (foto + 0.35f) * total / l.fotos && foto < l.fotos) { foto++; Contas(); yield return Foto(nome + "_" + foto.ToString("00")); }
            }
            conduzir = false;
            Escrever("== " + nome + "  " + (feito >= total ? "volta completa" : "NÃO ACABOU (" + N(100f * feito / total) + " %)") + " em " + N(Time.time - ini) + " s · carregou+partida " + N(arranque) + " s · fps médio " + N(quadros / Mathf.Max(0.01f, somaT)) +
                     " · fps pior " + N(fpsMin) + " · quadros > 50 ms: " + lentos + " · resgates " + resgates + " · até " + maxLotes + " lotes e " + N(maxTri / 1e6f) + " M triângulos" + (Camera.main == null ? " · SEM MainCamera" : ""));
            if (File.Exists(Pasta + "/sonda.txt")) yield return Sonda();
            var cont = new Dictionary<string, int>(); int tot = 0;
            foreach (var r in FindObjectsByType<Renderer>(FindObjectsSortMode.None))
            {
                if (!r.isVisible) continue; tot++;
                var k = r.GetComponentInParent<ArcadeKart>(); string g = k != null ? "karts" : r.transform.root.name + (r.transform.root.name == "ITM_Cenario" && r.transform.parent != null ? "/" + r.transform.parent.name : "");
                int q; cont.TryGetValue(g, out q); cont[g] = q + 1;
            }
            var ord = new List<KeyValuePair<string, int>>(cont); ord.Sort((a, b) => b.Value - a.Value); string top = "";
            for (int i = 0; i < ord.Count && i < 7; i++) top += (i > 0 ? ", " : "") + ord[i].Key + " " + ord[i].Value;
            Escrever("   peças à vista no fim: " + tot + " (" + top + ")");
            foreach (var s in notas) Escrever("   - " + s);
            foreach (var s in erros) Escrever("   ! " + s);
        }

        // 22/12 SONDA (se existir teste/sonda.txt): desliga uma coisa de cada vez durante 40 quadros e mede os milissegundos por quadro
        IEnumerator Medir(string nome, System.Action liga, System.Action desliga)
        {
            if (liga != null) liga();
            for (int i = 0; i < 12; i++) yield return null;
            float t = 0f; for (int i = 0; i < 40; i++) { yield return null; t += Time.unscaledDeltaTime; }
            if (desliga != null) desliga();
            sonda += (sonda.Length > 0 ? " · " : "") + nome + " " + N(t / 40f * 1000f);
        }
        string sonda;
        IEnumerator Sonda()
        {
            sonda = ""; var cam = Camera.main; if (cam == null) yield break;
            var urp = UnityEngine.Rendering.GraphicsSettings.currentRenderPipeline as UnityEngine.Rendering.Universal.UniversalRenderPipelineAsset;
            var luzes = new List<Light>(); foreach (var l in FindObjectsByType<Light>(FindObjectsSortMode.None)) if (l.enabled && l.type != LightType.Directional) luzes.Add(l);
            var cen = GameObject.Find("ITM_Cenario"); var karts = new List<Renderer>(); foreach (var k in FindObjectsByType<ArcadeKart>(FindObjectsSortMode.None)) karts.AddRange(k.GetComponentsInChildren<Renderer>());
            var telas = new List<Canvas>(); foreach (var c in FindObjectsByType<Canvas>(FindObjectsSortMode.None)) if (c.enabled) telas.Add(c);
            var feats = Resources.FindObjectsOfTypeAll<UnityEngine.Rendering.Universal.ScriptableRendererFeature>(); var ucd = UnityEngine.Rendering.Universal.CameraExtensions.GetUniversalAdditionalCameraData(cam);
            float sd = urp.shadowDistance, rs = urp.renderScale; int ms = urp.msaaSampleCount, cc = urp.shadowCascadeCount; float ft = Time.fixedDeltaTime;
            var juntos = new List<Renderer>(); var soltos = new List<Renderer>(); var longe = new List<Renderer>();
            if (cen) foreach (var r in cen.GetComponentsInChildren<Renderer>()) { if (!r.enabled) continue; (r.name.StartsWith("Cenario") ? juntos : soltos).Add(r); if ((r.bounds.ClosestPoint(cam.transform.position) - cam.transform.position).magnitude > 180f) longe.Add(r); }
            yield return Medir("aquecer", null, null);
            for (int volta = 0; volta < 2; volta++)   // duas vezes, com um "normal" entre medidas: o relógio da placa gráfica muda e engana
            {
                yield return Medir("NORMAL", null, null);
                yield return Medir("sem sombras", () => urp.shadowDistance = 0f, () => urp.shadowDistance = sd);
                yield return Medir("2 cascatas", () => urp.shadowCascadeCount = 2, () => urp.shadowCascadeCount = cc);
                yield return Medir("sem SSAO", () => { foreach (var f in feats) f.SetActive(false); }, () => { foreach (var f in feats) f.SetActive(true); });
                yield return Medir("NORMAL", null, null);
                yield return Medir("sem pós", () => ucd.renderPostProcessing = false, () => ucd.renderPostProcessing = true);
                yield return Medir("meia resolução", () => urp.renderScale = 0.5f, () => urp.renderScale = rs);
                yield return Medir("sem MSAA", () => urp.msaaSampleCount = 1, () => urp.msaaSampleCount = ms);
                yield return Medir("NORMAL", null, null);
                yield return Medir("sem juntos (" + juntos.Count + ")", () => { foreach (var r in juntos) if (r) r.enabled = false; }, () => { foreach (var r in juntos) if (r) r.enabled = true; });
                yield return Medir("sem soltos (" + soltos.Count + ")", () => { foreach (var r in soltos) if (r) r.enabled = false; }, () => { foreach (var r in soltos) if (r) r.enabled = true; });
                yield return Medir("sem >180 m (" + longe.Count + ")", () => { foreach (var r in longe) if (r) r.enabled = false; }, () => { foreach (var r in longe) if (r) r.enabled = true; });
                yield return Medir("sem karts", () => { foreach (var r in karts) if (r) r.enabled = false; }, () => { foreach (var r in karts) if (r) r.enabled = true; });
                yield return Medir("câmara vazia", () => cam.cullingMask = 0, () => cam.cullingMask = ~0);
            }
            sonda = SystemInfo.graphicsDeviceName + " / " + SystemInfo.processorType + ": " + sonda;
            Escrever("   SONDA (ms por quadro): " + sonda);
        }

        // lotes e triângulos do Editor (janela Stats), por reflexão para o jogo não depender do UnityEditor
        int maxLotes, maxTri; static System.Type st;
        void Contas()
        {
            if (st == null) st = System.Type.GetType("UnityEditor.UnityStats, UnityEditor") ?? System.Type.GetType("UnityEditor.UnityStats, UnityEditor.CoreModule");
            if (st == null) return;
            try { maxLotes = Mathf.Max(maxLotes, System.Convert.ToInt32(st.GetProperty("batches").GetValue(null, null))); maxTri = Mathf.Max(maxTri, System.Convert.ToInt32(st.GetProperty("triangles").GetValue(null, null))); } catch { }
        }

        IEnumerator Foto(string nome)
        {
            yield return new WaitForEndOfFrame();
            var tx = ScreenCapture.CaptureScreenshotAsTexture();
            if (tx != null) { File.WriteAllBytes(Pasta + "/" + nome + ".jpg", tx.EncodeToJPG(82)); Destroy(tx); }
        }

        float proxFaixa, faixa;
        InputData Conduzir(KeyboardInput ki, InputData d)
        {
            if (!conduzir || kart == null || pista == null || ki == null || ki.gameObject != kart.gameObject && ki.GetComponentInParent<ArcadeKart>() != kart) return d;
            float vel = kart.Rigidbody != null ? kart.Rigidbody.linearVelocity.magnitude : 0f;
            // olha 8 m + 0,55 s à frente (amostras de 2 m) e vira para lá; na reta segue o meio da estrada
            var alvo = pista.PontoDaPista(idx + 4 + Mathf.RoundToInt(vel * 0.55f * 0.5f)); var fd = pista.PontoDaPista(idx + 3) - pista.PontoDaPista(idx); fd.y = 0f; var rt = Vector3.Cross(Vector3.up, fd).normalized; float latAgora = Vector3.Dot(ki.transform.position - pista.PontoDaPista(idx), rt);
            if (Time.time > proxFaixa) { proxFaixa = Time.time + 0.15f; faixa = pista.FaixaMaisPerto(idx + 2, faixa, 12f + vel * 0.8f); if (faixa > 900f) faixa = latAgora; }
            alvo += rt * faixa; var v = alvo - ki.transform.position; v.y = 0f;
            var f = ki.transform.forward; f.y = 0f;
            float ang = Vector3.SignedAngle(f, v, Vector3.up);
            d.TurnInput = Mathf.Clamp(ang / 22f, -1f, 1f);
            var longe = pista.PontoDaPista(idx + 10 + Mathf.RoundToInt(vel * 0.6f)) - pista.PontoDaPista(idx + 6 + Mathf.RoundToInt(vel * 0.6f)); longe.y = 0f;
            float curva = Mathf.Abs(Vector3.SignedAngle(f, longe, Vector3.up));
            d.Accelerate = !(curva > 60f && vel > 17f || Mathf.Abs(ang) > 50f && vel > 10f);
            d.Brake = curva > 85f && vel > 20f;
            return d;
        }
    }
}
