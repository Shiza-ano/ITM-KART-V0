using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace ITMJogo
{
    // V2.1 MODO HISTÓRIA dentro da corrida:
    //  - META do troço curto (pista 1 de cada bioma): pórtico axadrezado a ~1,5 km;
    //  - CRONÓMETRO: relógio a descer até ao tempo de bronze × 1,12; se chegar a zero antes da meta o kart REBENTA;
    //  - CAÇADA: contador de acertos (★ 1 · ★★ 3 · ★★★ 5);
    //  - DESBLOQUEIO: etiqueta da ronda; na pista do boss, ambiente de tempestade na cor do bioma.
    public class ITMHistoriaCorrida : MonoBehaviour
    {
        ITMPista pista;
        Text tTopo, tSub;
        Image fundo, clarao;
        float limite, claraoT, proxRelampago;
        bool rebentou;
        Light sol; float solBase;

        public static void Criar(ITMPista p)
        {
            if (p == null || !ITMHistoria.Ativo || FindFirstObjectByType<ITMHistoriaCorrida>() != null) return;
            var g = new GameObject("ITM Historia");
            var h = g.AddComponent<ITMHistoriaCorrida>();
            h.pista = p; ITMAtaque.Criar(p);   // 25/12: o Desfiladeiro é atacado a meio (só na história)
        }

        void Start()
        {
            if (pista == null) { Destroy(gameObject); return; }
            if (ITMHistoria.PistaAtual.troco && pista.fimIdx > 0) Meta();
            if (ITMHistoria.EmCacada && FindObjectsByType<ITMCaixaSurpresa>(FindObjectsSortMode.None).Length < 6) Caixas();
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Historia", 24, out cv);
            var cor = ITMUI.Hex(ITMHistoria.BiomaAtual.cor);
            fundo = ITMUI.Img(palco, "Etiqueta", "Sprites/pilula", new Color(0.071f, 0.078f, 0.165f, 0.88f));
            ITMUI.PosC(fundo.rectTransform, 960, 214, 560, 92);   // V2.1s: por baixo da caixa do item (antes ficavam uma por cima da outra)
            ITMUI.Contorno(fundo, cor, 4f);
            tTopo = ITMUI.Txt(fundo.transform, "T", "", 34, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(tTopo.rectTransform, 0, 14, 540, 44); ITMUI.Contorno(tTopo, ITMUI.AzulEscuro, 3f); ITMUI.UmaLinha(tTopo, 34, 14);
            tSub = ITMUI.Txt(fundo.transform, "S", "", 20, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.Local(tSub.rectTransform, 0, -24, 540, 28); ITMUI.UmaLinha(tSub, 20, 10);
            clarao = ITMUI.Img(palco, "Clarao", null, new Color(1f, 0.55f, 0.15f, 0f));
            ITMUI.Encher(clarao.rectTransform); clarao.raycastTarget = false;
            if (ITMHistoria.EmCronometro) limite = Mathf.Max(20f, ITMContraRelogio.TempoMedalha(pista, 1) * 1.12f);
            if (ITMHistoria.EmDesbloqueio && ITMHistoria.EmPistaBoss && ITMHistoria.Rival(ITMHistoria.B, ITMHistoria.P) != 21) Tempestade(cor);
            Atualizar();
        }

        // pórtico axadrezado na meta do troço (sem colisores)
        void Meta()
        {
            int i = Mathf.Clamp(pista.fimIdx, 1, pista.pontos.Length - 2);
            Vector3 c = pista.pontos[i];
            Vector3 f = pista.pontos[i + 1] - pista.pontos[i - 1]; f.y = 0f;
            if (f.sqrMagnitude < 1e-4f) f = Vector3.forward;
            f.Normalize();
            Vector3 lado = Vector3.Cross(Vector3.up, f);
            float w = (pista.larguras != null && i < pista.larguras.Length ? pista.larguras[i] : 7f) + 1.6f;
            var raiz = new GameObject("MetaTroco").transform;
            raiz.position = c; raiz.rotation = Quaternion.LookRotation(f, Vector3.up);
            var corB = ITMUI.Hex(ITMHistoria.BiomaAtual.cor);
            for (int s = -1; s <= 1; s += 2)
            {
                Peca(PrimitiveType.Cube, raiz, new Vector3(s * w, 3.2f, 0f), new Vector3(0.7f, 6.6f, 0.7f), corB, 0.2f);
                Peca(PrimitiveType.Cube, raiz, new Vector3(s * w, 0.2f, 0f), new Vector3(1.2f, 0.4f, 1.2f), new Color(0.1f, 0.1f, 0.12f), 0f);
            }
            int n = Mathf.Max(8, Mathf.RoundToInt(w * 2f / 0.9f));
            float passo = w * 2f / n;
            for (int k = 0; k < n; k++)
                for (int j = 0; j < 2; j++)
                    Peca(PrimitiveType.Cube, raiz, new Vector3(-w + passo * (k + 0.5f), 6.0f + j * passo, 0f), new Vector3(passo, passo, 0.2f), (k + j) % 2 == 0 ? Color.white : new Color(0.06f, 0.06f, 0.08f), 0f);
            Peca(PrimitiveType.Cube, raiz, new Vector3(0f, 0.03f, 0f), new Vector3(w * 2f, 0.04f, 0.8f), Color.white, 0.3f);
        }

        // CAÇADA nos mapas A-B (que não têm caixas): filas de 3 caixas de 120 em 120 m
        void Caixas()
        {
            var P = pista.pontos; if (P == null || P.Length < 10) return;
            int fim = pista.fimIdx > 0 ? Mathf.Min(pista.fimIdx, P.Length - 2) : P.Length - 2;
            var raiz = new GameObject("CaixasCacada").transform;
            var mat = ITMEstiloNovo.Toon(ITMUI.Hex("FFC93C"), null, 0.35f, 0.012f, 0.4f);
            var matQ = ITMEstiloNovo.Toon(ITMUI.Hex("2F6BEA"), null, 0.2f, 0f, 0.4f);
            for (int i = 70; i < fim - 30; i += 60)
            {
                Vector3 f = P[i + 1] - P[i]; f.y = 0f; if (f.sqrMagnitude < 1e-4f) continue; f.Normalize();
                Vector3 lado = Vector3.Cross(Vector3.up, f);
                float w = pista.larguras != null && i < pista.larguras.Length ? pista.larguras[i] : 6f;
                for (int k = -1; k <= 1; k++)
                {
                    var g = new GameObject("CaixaSurpresa"); g.layer = 2;
                    g.transform.SetParent(raiz, false);
                    g.transform.position = P[i] + lado * (k * w * 0.45f) + Vector3.up * 1.4f;
                    var cubo = GameObject.CreatePrimitive(PrimitiveType.Cube); var cc = cubo.GetComponent<Collider>(); if (cc != null) Destroy(cc);
                    cubo.layer = 2; cubo.transform.SetParent(g.transform, false); cubo.transform.localScale = Vector3.one * 1.5f;
                    cubo.GetComponent<Renderer>().sharedMaterial = mat;
                    var faixa = GameObject.CreatePrimitive(PrimitiveType.Cube); var fc = faixa.GetComponent<Collider>(); if (fc != null) Destroy(fc);
                    faixa.layer = 2; faixa.transform.SetParent(g.transform, false); faixa.transform.localScale = new Vector3(1.56f, 0.3f, 1.56f);
                    faixa.GetComponent<Renderer>().sharedMaterial = matQ;
                    var bc = g.AddComponent<BoxCollider>(); bc.isTrigger = true; bc.size = Vector3.one * 1.8f;
                    g.AddComponent<ITMCaixaSurpresa>();
                }
            }
        }

        static void Peca(PrimitiveType t, Transform pai, Vector3 pos, Vector3 esc, Color cor, float emis)
        {
            var g = GameObject.CreatePrimitive(t);
            var col = g.GetComponent<Collider>(); if (col != null) Destroy(col);
            g.transform.SetParent(pai, false); g.transform.localPosition = pos; g.transform.localScale = esc;
            var r = g.GetComponent<Renderer>();
            r.sharedMaterial = ITMEstiloNovo.Toon(cor, null, emis, emis > 0f ? 0f : 0.01f, 0.25f);
        }

        // boss do bioma: céu e nevoeiro na cor do bioma e relâmpagos de vez em quando
        void Tempestade(Color cor)
        {
            RenderSettings.fog = true;
            RenderSettings.fogColor = Color.Lerp(RenderSettings.fogColor, cor * 0.45f, 0.6f);
            RenderSettings.ambientLight = Color.Lerp(RenderSettings.ambientLight, cor * 0.6f, 0.35f);
            sol = RenderSettings.sun;
            if (sol != null) { solBase = sol.intensity; sol.color = Color.Lerp(sol.color, cor, 0.35f); }
            proxRelampago = Time.time + 4f;
        }

        void Update()
        {
            if (pista == null) return;
            Atualizar();
            if (claraoT > 0f) { claraoT -= Time.unscaledDeltaTime; clarao.color = new Color(clarao.color.r, clarao.color.g, clarao.color.b, Mathf.Clamp01(claraoT) * 0.6f); }
            if (sol != null && proxRelampago > 0f && Time.time > proxRelampago)
            {
                proxRelampago = Time.time + Random.Range(5f, 10f);
                clarao.color = new Color(0.85f, 0.85f, 1f, 0.5f); claraoT = 0.35f;
                sol.intensity = solBase * 2.2f;
            }
            if (sol != null && sol.intensity > solBase) sol.intensity = Mathf.MoveTowards(sol.intensity, solBase, Time.deltaTime * solBase * 4f);
        }

        void Atualizar()
        {
            if (tTopo == null) return;
            var k = pista.KartJogador;
            bool acabou = k != null && pista.TempoFinal(k) >= 0f;
            switch (ITMHistoria.E)
            {
                case 2:
                {
                    float resta = limite - ITMPista.TempoCorrida;
                    if (!pista.Comecou) resta = limite;
                    tTopo.text = rebentou ? "BUUUM!" : acabou ? "A TEMPO!" : "TEMPO " + Mathf.Max(0f, resta).ToString("0.0") + " s";
                    tTopo.color = resta < 10f && !acabou ? ITMUI.Vermelho : Color.white;
                    tSub.text = "OURO " + ITMContraRelogio.TempoMedalha(pista, 3).ToString("0.0") + " s · PRATA " + ITMContraRelogio.TempoMedalha(pista, 2).ToString("0.0") + " s · BRONZE " + ITMContraRelogio.TempoMedalha(pista, 1).ToString("0.0") + " s";
                    if (pista.Comecou && !acabou && !rebentou && resta <= 0f) Rebentar(k);
                    break;
                }
                case 3:
                {
                    int a = ITMEventos.De(1).acertos;
                    int est = a >= 5 ? 3 : a >= 3 ? 2 : a >= 1 ? 1 : 0;
                    tTopo.text = "ACERTOS " + a + " / 5";
                    tSub.text = Estrelas(est) + "   · ★ 1 · ★★ 3 · ★★★ 5";
                    break;
                }
                case 4:
                    tTopo.text = ITMHistoria.EmPistaBoss ? "BOSS · RONDA " + (ITMHistoria.RondaAtual + 1) + "/3" : "DUELO";
                    tSub.text = "GANHA A " + ITMPersonagens.ITMElenco.Nomes[ITMHistoria.Rival(ITMHistoria.B, ITMHistoria.P)].ToUpperInvariant() + (ITMHistoria.BossComEscolta ? " · OS OUTROS PROTEGEM-NO!" : "");
                    break;
                case 1:
                    tTopo.text = "APANHA-FRUTA";
                    tSub.text = ITMHistoria.PistaAtual.nome;
                    break;
                default:
                    tTopo.text = "CORRIDA · " + ITMHistoria.PistaAtual.nome;
                    tSub.text = "★ 3.º · ★★ 2.º · ★★★ 1.º";
                    break;
            }
        }

        public static string Estrelas(int n)
        {
            n = Mathf.Clamp(n, 0, 3);
            return "<color=#FFD23F>" + new string('★', n) + "</color><color=#5A5F86>" + new string('★', 3 - n) + "</color>";
        }

        void Rebentar(ArcadeKart k)
        {
            rebentou = true;
            clarao.color = new Color(1f, 0.55f, 0.15f, 0.8f); claraoT = 1.4f;
            ITMSons.Erro();
            if (k != null)
            {
                k.SetCanMove(false);
                if (k.Rigidbody != null) k.Rigidbody.AddForce(Vector3.up * 9f + k.transform.forward * -3f, ForceMode.VelocityChange);
            }
            ITMHistoria.Avaliar(0, 0, 0);
            Invoke(nameof(VoltarHistoria), 2.6f);
        }

        void VoltarHistoria()
        {
            ITMSelecaoPersonagem.AbrirHistoriaAoEntrar = true;
            ITMCortina.Cena(ITMSelecaoPersonagem.Cena);
        }
    }
}
