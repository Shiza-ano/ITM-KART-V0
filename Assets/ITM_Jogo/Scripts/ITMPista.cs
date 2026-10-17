using System.Collections;
using System.Collections.Generic;
using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // Gere a corrida na pista ITM:
    //  - sabe por onde passa a pista (linha central, já na ordem da corrida);
    //  - calcula a posição do jogador (1.º, 2.º...);
    //  - R = voltar à pista; os bots perdidos/presos voltam sozinhos;
    //  - mostra as moedas apanhadas e mensagens ("TURBO!").
    public class ITMPista : MonoBehaviour
    {
        [Tooltip("Linha central da pista, a começar na linha de partida")]
        public Vector3[] pontos;
        [Tooltip("Distância ao centro a partir da qual um bot é considerado fora da pista")]
        public float foraDaPista = 15f;
        public int voltas = 3;

        public static ITMPista Atual { get; private set; }
        public static int Moedas { get; private set; }

        class Corredor
        {
            public ArcadeKart kart;
            public bool bot;
            public int idx, voltas;
            public float presoT, foraT;
            public float Progresso(int n) { return voltas * n + idx; }
        }

        readonly List<Corredor> corredores = new List<Corredor>();
        Corredor jogador;
        Text tPosicao, tMoedas, tMensagem, tAjuda;
        float mensagemT, ajudaT = 7f;

        void Awake()
        {
            Atual = this;
            Moedas = 0;
        }

        IEnumerator Start()
        {
            foreach (var k in FindObjectsOfType<ArcadeKart>())
            {
                var c = new Corredor { kart = k, bot = TemComponente(k.gameObject, "KartAgent") };
                c.idx = MaisProximo(k.transform.position, -1, out _);
                // quem começa atrás da linha conta como volta -1 até a cruzar
                if (c.idx > pontos.Length / 2) c.voltas = -1;
                corredores.Add(c);
                if (!c.bot && jogador == null) jogador = c;
            }
            CriarHud();
            gameObject.AddComponent<ITMFimCorrida>().pista = this;
            // o fim da corrida passa a ser nosso (pódio + medalha): desliga o fim do Karting
            // depois de ele ter feito a contagem decrescente
            yield return null;
            foreach (var g in FindObjectsOfType<GameFlowManager>()) g.enabled = false;
        }

        // ------------------------------------------------------------ posição / fim
        public int TotalCorredores { get { return corredores.Count; } }
        public bool JogadorTerminou { get { return jogador != null && jogador.voltas >= voltas; } }
        public ArcadeKart KartJogador { get { return jogador != null ? jogador.kart : null; } }
        public Canvas Hud { get; private set; }

        public int PosicaoJogador()
        {
            if (jogador == null) return 1;
            int n = pontos.Length, pos = 1;
            float pj = jogador.Progresso(n);
            foreach (var c in corredores) if (c != jogador && c.kart != null && c.Progresso(n) > pj) pos++;
            return pos;
        }

        // Karts ordenados do 1.º ao último
        public List<ArcadeKart> Classificacao()
        {
            int n = pontos.Length;
            var l = new List<Corredor>();
            foreach (var c in corredores) if (c.kart != null) l.Add(c);
            l.Sort((a, b) => b.Progresso(n).CompareTo(a.Progresso(n)));
            var r = new List<ArcadeKart>();
            foreach (var c in l) r.Add(c.kart);
            return r;
        }

        public Vector3 PontoDaPista(int i) { return pontos[((i % pontos.Length) + pontos.Length) % pontos.Length]; }

        static bool TemComponente(GameObject g, string tipo)
        {
            foreach (var c in g.GetComponents<MonoBehaviour>()) if (c != null && c.GetType().Name == tipo) return true;
            return false;
        }

        // Ponto da linha central mais perto. Se "perto" >= 0, procura só à volta desse índice.
        public int MaisProximo(Vector3 p, int perto, out float dist)
        {
            int n = pontos.Length, melhor = 0;
            float md = float.MaxValue;
            int a = 0, b = n;
            if (perto >= 0) { a = perto - 25; b = perto + 25; }
            for (int j = a; j < b; j++)
            {
                int i = ((j % n) + n) % n;
                float dx = pontos[i].x - p.x, dz = pontos[i].z - p.z;
                float d = dx * dx + dz * dz;
                if (d < md) { md = d; melhor = i; }
            }
            dist = Mathf.Sqrt(md);
            return melhor;
        }

        void Update()
        {
            if (pontos == null || pontos.Length < 2) return;
            int n = pontos.Length;
            float t = Time.timeSinceLevelLoad;

            foreach (var c in corredores)
            {
                if (c.kart == null) continue;
                Vector3 pos = c.kart.transform.position;
                float dist;
                int novo = MaisProximo(pos, c.idx, out dist);
                if (dist > 30f) novo = MaisProximo(pos, -1, out dist);
                if (c.idx > n * 3 / 4 && novo < n / 4) c.voltas++;
                else if (c.idx < n / 4 && novo > n * 3 / 4) c.voltas--;
                c.idx = novo;

                if (c.bot && t > 7f)
                {
                    float vel = c.kart.Rigidbody != null ? c.kart.Rigidbody.velocity.magnitude : 1f;
                    c.presoT = vel < 1.5f ? c.presoT + Time.deltaTime : 0f;
                    c.foraT = dist > foraDaPista ? c.foraT + Time.deltaTime : 0f;
                    if (pos.y < -5f || c.presoT > 3.5f || c.foraT > 2.5f) Resgatar(c);
                }
                else if (!c.bot && pos.y < -8f) Resgatar(c);
            }

            if (jogador != null && Input.GetKeyDown(KeyCode.R)) Resgatar(jogador);

            AtualizarHud();
        }

        // Põe o kart de volta no centro da pista, virado para a frente.
        void Resgatar(Corredor c)
        {
            int n = pontos.Length;
            int i = ((c.idx - 2) % n + n) % n;
            Vector3 p = pontos[i];
            Vector3 dir = pontos[(i + 3) % n] - p; dir.y = 0;
            if (dir.sqrMagnitude < 0.001f) dir = Vector3.forward;
            var rb = c.kart.Rigidbody;
            if (rb != null) { rb.velocity = Vector3.zero; rb.angularVelocity = Vector3.zero; }
            c.kart.transform.SetPositionAndRotation(p + Vector3.up * 0.6f, Quaternion.LookRotation(dir.normalized, Vector3.up));
            if (rb != null) { rb.position = c.kart.transform.position; rb.rotation = c.kart.transform.rotation; }
            c.presoT = c.foraT = 0f;
        }

        // ------------------------------------------------------------ moedas e mensagens
        public static void ApanhouMoeda(ArcadeKart k, int quantas)
        {
            if (Atual == null || Atual.jogador == null || Atual.jogador.kart != k) return;
            Moedas += quantas;
            ITMLoja.Ganhar(quantas); // fica guardada na carteira para comprar pilotos e karts
            ITMSons.Moeda();
        }

        public static bool EJogador(ArcadeKart k)
        {
            return Atual != null && Atual.jogador != null && Atual.jogador.kart == k;
        }

        public static void Mensagem(string t)
        {
            if (Atual == null || Atual.tMensagem == null) return;
            Atual.tMensagem.text = t;
            Atual.mensagemT = 1.6f;
        }

        // ------------------------------------------------------------ HUD
        void CriarHud()
        {
            Canvas cv;
            var palco = ITMUI.NovoCanvas("HUD ITM", 5, out cv);
            Hud = cv;
            // HUD agarrado aos cantos do ecrã (não ao palco)
            var raiz = (RectTransform)cv.transform;

            var caixa = ITMUI.Img(raiz, "CaixaPosicao", "Sprites/painel", new Color(0.09f, 0.1f, 0.34f, 0.8f));
            var cr = caixa.rectTransform;
            cr.anchorMin = cr.anchorMax = new Vector2(1, 0); cr.pivot = new Vector2(1, 0);
            cr.sizeDelta = new Vector2(300, 190); cr.anchoredPosition = new Vector2(-30, 30);
            var mold = ITMUI.Img(caixa.transform, "Moldura", "Sprites/moldura", ITMUI.Laranja);
            ITMUI.Encher(mold.rectTransform);

            tPosicao = ITMUI.Txt(caixa.transform, "Posicao", "1.º", 78, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.Local(tPosicao.rectTransform, 0, 30, 280, 100);
            ITMUI.Contorno(tPosicao, ITMUI.AzulEscuro, 3);

            var moeda = ITMUI.Img(caixa.transform, "IconeMoeda", "Sprites/circulo", ITMUI.Amarelo);
            ITMUI.Local(moeda.rectTransform, -70, -48, 40, 40);
            ITMUI.Contorno(moeda, ITMUI.Hex("B07A10"), 3);
            tMoedas = ITMUI.Txt(caixa.transform, "Moedas", "x 0", 40, Color.white, TextAnchor.MiddleLeft);
            ITMUI.Local(tMoedas.rectTransform, 40, -48, 160, 50);

            tMensagem = ITMUI.Txt(palco, "Mensagem", "", 84, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(tMensagem.rectTransform, 960, 300, 1400, 120);
            ITMUI.Contorno(tMensagem, ITMUI.AzulEscuro, 5);

            tAjuda = ITMUI.Txt(raiz, "Ajuda", "R = voltar à pista", 26, Color.white, TextAnchor.LowerLeft);
            var ar = tAjuda.rectTransform;
            ar.anchorMin = ar.anchorMax = new Vector2(0, 0); ar.pivot = new Vector2(0, 0);
            ar.sizeDelta = new Vector2(600, 40); ar.anchoredPosition = new Vector2(30, 24);
            ITMUI.Sombra(tAjuda, Color.black, 2);
        }

        void AtualizarHud()
        {
            if (tPosicao == null) return;
            int n = pontos.Length;
            if (jogador != null && jogador.kart != null)
            {
                int pos = PosicaoJogador();
                tPosicao.text = pos + ".º<size=40> / " + corredores.Count + "</size>";
            }
            tMoedas.text = "x " + Moedas;

            if (mensagemT > 0f)
            {
                mensagemT -= Time.deltaTime;
                float a = Mathf.Clamp01(mensagemT * 3f);
                tMensagem.color = new Color(ITMUI.Amarelo.r, ITMUI.Amarelo.g, ITMUI.Amarelo.b, a);
                tMensagem.rectTransform.localScale = Vector3.one * (1f + Mathf.Max(0f, mensagemT - 1.3f) * 1.5f);
            }
            else tMensagem.text = "";

            if (ajudaT > 0f)
            {
                ajudaT -= Time.deltaTime;
                tAjuda.color = new Color(1, 1, 1, Mathf.Clamp01(ajudaT));
            }
        }

        void OnDestroy() { if (Atual == this) Atual = null; }

        void OnDrawGizmos()
        {
            if (pontos == null) return;
            Gizmos.color = Color.yellow;
            for (int i = 0; i < pontos.Length; i++) Gizmos.DrawLine(pontos[i] + Vector3.up, pontos[(i + 1) % pontos.Length] + Vector3.up);
        }
    }
}
