using System.Collections;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace ITMJogo
{
    // Ecrã de carregamento (bandeira axadrezada azul com o logo dentro do anel).
    // Para usar: ITMCarregamento.Ir("ITM_Favela");
    public class ITMCarregamento : MonoBehaviour
    {
        public const string Cena = "ITM_Carregamento";
        public static string Destino = "ITM_Favela";

        [Tooltip("Tempo mínimo no ecrã, para se ver a animação")]
        public float tempoMinimo = 2.5f;

        static readonly string[] Dicas =
        {
            "Segura o SHIFT a virar para derrapar: quanto mais tempo, maior o mini-turbo!",
            "Larga o acelerador e acelera logo que as 5 luzes vermelhas APAGAREM: ARRANQUE PERFEITO.",
            "Cola-te atrás de outro kart uns segundos para apanhar o VÁCUO.",
            "Cada moeda apanhada vai para a carteira: compra pilotos, karts e versões prateadas.",
            "O item usa-se no E. SHIFT = derrapar, ESPAÇO = saltar (e truques no ar).",
            "Ficaste preso? Carrega em R para voltar à pista.",
            "BORA PRA VITÓRIA!",
            "Ganha OURO em 3 taças para desbloquear a pintura dourada dos karts.",
            "Maestria 5 com uma personagem = versão DOURADA com aura.",
            "Os desafios do dia mudam à meia-noite. Faz os 3 para um bónus!",
            "No contra-relógio corres contra o fantasma do recorde.",
            "Diz-se que há um Paulo dourado escondido no modo pesadelo...",
        };

        // Centro do anel no desenho (1920x1080) e raio
        const float CX = 959.4f, CY = 541.3f, RAIO = 155.5f;

        RectTransform pivoPonto, fundo, palcoFundo;
        Image progresso;
        Text texto;

        // v0.9o: frame em que se pediu a mudança de cena — os ecrãs de escolha (mapas, taças) ficam abertos até lá, para
        // não aparecer o menu antigo das pistas por um instante entre fechar a janela e o carregamento
        static int frameIr = -1;
        public static bool AMudar { get { return frameIr == Time.frameCount; } }

        public static void Ir(string cena)
        {
            frameIr = Time.frameCount;
            Destino = cena;
            if (Application.CanStreamedLevelBeLoaded(Cena)) SceneManager.LoadScene(Cena);
            else SceneManager.LoadScene(cena);
        }

        void Start()
        {
            Time.timeScale = 1f;
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Carregamento", 0, out cv);
            fundo = ITMUI.Fundo(cv.transform, "Fundos/fundo_carregamento", Color.white).rectTransform;
            // palco preso ao fundo: o anel acompanha a imagem em qualquer formato de ecrã
            palcoFundo = ITMUI.Novo(fundo, "PalcoFundo");
            ITMUI.Local(palcoFundo, 0, 0, 1920, 1080);

            // anel de progresso por cima do anel branco do desenho
            progresso = ITMUI.Img(palcoFundo, "Progresso", "Sprites/anel", ITMUI.Laranja);
            ITMUI.PosC(progresso.rectTransform, CX, CY, 344f, 344f);
            progresso.type = Image.Type.Filled;
            progresso.fillMethod = Image.FillMethod.Radial360;
            progresso.fillOrigin = (int)Image.Origin360.Top;
            progresso.fillClockwise = true;
            progresso.fillAmount = 0f;

            // a bolinha azul que dá voltas ao anel
            pivoPonto = ITMUI.PosC(ITMUI.Novo(palcoFundo, "Rodar"), CX, CY, 1, 1);
            var ponto = ITMUI.Img(pivoPonto, "Ponto", "Sprites/circulo", ITMUI.Hex("2F6BEA"));
            ITMUI.Local(ponto.rectTransform, 0, RAIO, 24, 24);
            for (int i = 1; i <= 3; i++)
            {
                var rasto = ITMUI.Img(pivoPonto, "Rasto" + i, "Sprites/circulo", new Color(0.18f, 0.42f, 0.92f, 0.5f - i * 0.13f));
                float a = i * 9f * Mathf.Deg2Rad;
                ITMUI.Local(rasto.rectTransform, -Mathf.Sin(a) * RAIO, Mathf.Cos(a) * RAIO, 22 - i * 3, 22 - i * 3);
            }

            texto = ITMUI.Txt(palco, "ACarregar", "A CARREGAR 0%", 48, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(texto.rectTransform, CX, CY + 250, 900, 60);
            ITMUI.Sombra(texto, new Color(0, 0, 0.2f, 0.8f), 3);

            var dica = ITMUI.Txt(palco, "Dica", Dicas[Random.Range(0, Dicas.Length)], 36, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(dica.rectTransform, CX, 990, 1400, 60);
            ITMUI.Sombra(dica, new Color(0, 0, 0.2f, 0.9f), 3);

            StartCoroutine(Carregar());
        }

        void Update()
        {
            if (palcoFundo != null && fundo.rect.width > 1f) palcoFundo.localScale = Vector3.one * (fundo.rect.width / 1920f);
            if (pivoPonto != null) pivoPonto.localRotation = Quaternion.Euler(0, 0, -Time.unscaledTime * 300f);
        }

        IEnumerator Carregar()
        {
            yield return null;
            string cena = Destino;
            if (!Application.CanStreamedLevelBeLoaded(cena))
            {
                Debug.LogWarning("ITM: a cena '" + cena + "' não está nas Build Settings. Corre o menu ITM > Jogo > 3. Configurar Build Settings.");
                cena = ITMMenuPrincipal.Cena;   // V2.1o: a MainScene do Karting saiu da build
            }
            float t0 = Time.unscaledTime;
            var op = SceneManager.LoadSceneAsync(cena);
            op.allowSceneActivation = false;
            float mostrado = 0f;
            while (true)
            {
                float real = Mathf.Clamp01(op.progress / 0.9f);
                float tempo = Mathf.Clamp01((Time.unscaledTime - t0) / tempoMinimo);
                float alvo = Mathf.Min(real, tempo);
                mostrado = Mathf.MoveTowards(mostrado, alvo, Time.unscaledDeltaTime * 1.5f);
                progresso.fillAmount = mostrado;
                texto.text = "A CARREGAR " + Mathf.RoundToInt(mostrado * 100f) + "%";
                if (mostrado >= 0.999f && op.progress >= 0.9f) break;
                yield return null;
            }
            texto.text = "BORA!";
            yield return new WaitForSecondsRealtime(0.25f);
            op.allowSceneActivation = true;
        }
    }
}
