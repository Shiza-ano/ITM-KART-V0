using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // AS FALAS DA HISTÓRIA (23/12/2026). Tudo o que as personagens dizem está AQUI: para mudar uma fala basta mudar a linha.
    // Cada linha é "número da personagem|o que diz". momento 0 = início do capítulo · 1 = antes da batalha final · 2 = fim do capítulo · 3 = o Magma cai.
    // 0 Paulo · 3 Animatronic · 5 Dino · 8 Team Dino Guy · 10 Mourão · 11 Jhonny B. · 12 Santos · 13 Magma · 14 .PNG · 15 MJC · 16 Francesinha
    // 20 Hélder · 21 Espectro · 22 Cria · 23 Guna · 25 Mentelisa · 27 Gavião · 28 Coxinha · 31 Rui Turbo
    // 34 Doutor · 35 Prepúcio · 36 Aurélio · 37 Francisco
    public class ITMHistoriaCenas : MonoBehaviour
    {
        static readonly string[][] Inicio =
        {
            new[] {   // 1 PORTO
                "15|Chegou isto à sala dos professores: um convite para um torneio de karts. Team Dino contra Team Magma.",
                "0|Quem é que o enviou?",
                "15|Não está assinado. Eu dava-lhe zero.",
                "5|Somos 17 contra 17. Quem perder um duelo contigo muda de equipa. RAWR.",
                "0|Isto é um jogo, não é? Há estrelas a contar ali em cima.",
                "15|É. E as faltas contam na mesma." },
            new[] {   // 2 BRASIL
                "22|Qual foi, turista! Aqui quem perde paga o açaí.",
                "0|O público está sempre a dar o mesmo salto.",
                "11|É que só fizeram um. O resto é copiar e colar.",
                "28|Eu sou da Team Dino, mas corro contra ti na mesma. Não perguntes, está no código." },
            new[] {   // 3 GELO
                "10|Quem é que marcou uma corrida na Lapónia? Em dezembro?",
                "0|O convite. Outra vez sem assinatura.",
                "14|Alguém reparou que o gelo está quente?",
                "10|E o fumo roxo ali ao fundo, também é do gelo?",
                "20|Não. Isso cheira a queimado." },
            new[] {   // 4 DESTRUIÇÃO
                "0|Espera... isto é o Porto?",
                "29|Era.",
                "0|Quem é que fez isto?",
                "11|Olha para o chão. Isto não é água, é lava.",
                "5|Magma. RAWR.",
                "0|Vamos embora daqui. Já!" },
            new[] {   // 5 CIDADE MALUCA
                "34|Próximo! O que sente?",
                "0|Sinto que estamos a perder tempo.",
                "34|Grave. Receito três voltas e um turbo depois das refeições.",
                "37|E eu vendo-lhe o turbo. Em criptomoeda. Está a subir. Estava." },
            new[] {   // 6 GUERRA NO ESPAÇO
                "3|BOM... DIA... DORMISTE... BEM?",
                "0|TU?! Tu mataste-me!",
                "3|ISSO... FOI... UM... SONHO. EU... FIZ... O... PEQUENO-ALMOÇO.",
                "15|Desmaiaste no Canyon. A nave trouxe-te. Estás em porto seguro.",
                "0|Então a cidade, o hospital, a pizzaria...",
                "34|Tudo na sua cabeça. Quer uma receita?",
                "8|TEAM DINO! Anda ver a janela! HÁ GUERRA LÁ FORA!" },
            new[] {   // 7 ESPECTRO
                "13|Dino. Há milhões de anos que espero por isto.",
                "5|Almoçámos ontem.",
                "13|Não estragues o momento.",
                "5|Paulo, estou cansado. Ganha tu ao Magma por mim." },
        };
        // depois de ganhares ao Magma, a meio do último capítulo
        static readonly string[] MagmaCai =
        {
            "13|Perdi. Fico na vossa equipa.",
            "0|Então acabou? Podemos ir para casa?",
            "13|Podemos. Mas porque é que me enviaste um convite?",
            "0|Eu? Pensei que tinhas sido tu.",
            "5|Magma... quem é aquele teu piloto que nunca fala?",
            "13|Aquele? Pensei que era tímido.",
            "21|OBRIGADO POR ME JUNTAREM TODOS NO MESMO SÍTIO.",
            "5|Gastei as forças todas. Não consigo correr.",
            "0|Eu trato dele sozinho. Só preciso do fato Mecha." };
        static readonly string[] AntesDoFim =
        {
            "0|Já tentei com o fato Mecha. Sozinho não chega.",
            "5|Pois não. Por isso é que viemos todos.",
            "13|Até eu. Mas não uso azul.",
            "15|Faltas justificadas. Aos karts!",
            "21|TODOS JUNTOS. ASSIM SÓ TENHO DE VOS ACABAR UMA VEZ." };
        static readonly string[][] Fim =
        {
            new[] {
                "93|Perdi. Pronto, passo para a vossa equipa. Mas eu é que marco os livres.",
                "23|Mano, eu só vim porque o convite dizia que havia lanche.",
                "0|O vosso convite também não estava assinado?",
                "23|Não. E deitava fumo roxo.",
                "15|Próxima paragem: Brasil. Tragam a autorização assinada pelos pais." },
            new[] {
                "12|Boa corrida. O fato aguentou. A gravata não.",
                "27|Eu vi lá do alto: na partida tinha um piloto a mais.",
                "0|A mais como?",
                "27|Uma sombra. Contei duas vezes.",
                "12|Agora vamos para o frio. Levem casaco." },
            new[] {
                "26|Perdi, mas com elegância. Guardo este gelo há 900 anos.",
                "0|Foste tu que enviaste os convites?",
                "26|Não. Quem os levava passou por aqui. Não deixou pegadas.",
                "26|E atrás dele vinha outro, a arder. O gelo não aguenta mais.",
                "10|Há um túnel! Corram!" },
            new[] {
                "0|...",
                "0|Está tudo preto.",
                "0|Porque é que cheira a desinfetante?" },   // 25/12: o que vem antes (a nave, o Magma) passa-se DENTRO da corrida (ITMAtaque)
            new[] {
                "31|Malta, há uma sombra ao volante nas câmaras da pizzaria. Em todas. Ao mesmo tempo.",
                "0|Isto não faz sentido. Nada disto faz sentido.",
                "3|POIS... NÃO. ACORDA." },
            new[] {
                "36|O sábio aceita a derrota. Eu aceito-a, mas com dificuldade.",
                "25|Li a mente de quem enviou os convites.",
                "0|E então?",
                "25|Só tinha uma frase: FALTAM POUCOS.",
                "5|Chega. Vamos ter com o Magma. RAWR." },
            new[] {
                "21|HÁ OUTROS MUNDOS. EU VOLTO.",
                "0|Não voltas. Alguém já fechou a porta.",
                "13|E agora? Team Dino? Team Magma?",
                "0|Agora, recreio do Colégio de Gaia. O último a chegar paga o lanche.",
                "23|Mano! Finalmente, o lanche!" },
        };

        static string Chave(int b, int momento) { return "ITM_H2_Cena_" + ITMHistoria.IdsBioma[b] + "_" + momento; }
        static string[] Falas(int b, int momento) { return momento == 1 ? AntesDoFim : momento == 3 ? MagmaCai : (momento == 0 ? Inicio : Fim)[Mathf.Clamp(b, 0, Inicio.Length - 1)]; }
        static int fechouEm = -1;
        public static bool Aberta { get { return atual != null; } }
        public static bool Ocupada { get { return atual != null || Time.frameCount == fechouEm; } }   // a tecla que fecha a cena não mexe no ecrã de baixo
        static ITMHistoriaCenas atual;

        // as cenas que ainda não foram vistas, por ordem; depois da última chama "depois" (só se mostrou alguma de FIM de capítulo)
        public static void Pendentes(System.Action depois)
        {
            if (Aberta) return;
            for (int b = 0; b < ITMHistoria.Biomas.Length; b++)
            {
                if (!ITMHistoria.BiomaAberto(b)) return;
                bool feito = ITMHistoria.BiomaFeito(b);
                if (PlayerPrefs.GetInt(Chave(b, 0), 0) == 0)
                {
                    if (feito) PlayerPrefs.SetInt(Chave(b, 0), 1);   // já passou este capítulo: não se volta atrás
                    else if (ITMProgresso.Flag("adm_historia") && b > 0 && !ITMHistoria.BiomaFeito(b - 1)) return;   // tudo aberto pelo admin: não despeja as cenas todas
                    else { Mostrar(b, 0, null); return; }
                }
                if (b == ITMHistoria.Biomas.Length - 1 && ITMHistoria.MagmaCaiu && PlayerPrefs.GetInt(Chave(b, 3), 0) == 0) { Mostrar(b, 3, depois); return; }
                if (feito && PlayerPrefs.GetInt(Chave(b, 2), 0) == 0) { Mostrar(b, 2, depois); return; }
            }
        }

        public static void Mostrar(int b, int momento, System.Action aoFim)
        {
            if (atual != null) Destroy(atual.gameObject);
            Canvas cv; var palco = ITMUI.NovoCanvas("UI Cena", 60, out cv);
            var c = cv.gameObject.AddComponent<ITMHistoriaCenas>();
            atual = c; c.palco = palco; c.falas = Falas(b, momento); c.aoFim = aoFim; c.nasceu = Time.frameCount;
            PlayerPrefs.SetInt(Chave(b, momento), 1); PlayerPrefs.Save();
            c.susto = b == 4 && momento == 2; c.Montar(b, momento);
        }

        RectTransform palco; string[] falas; System.Action aoFim; int i = -1, nasceu; Text tNome, tFala, tConta; Image cara, placa; float t, letras; string cheia = "";

        void Montar(int b, int momento)
        {
            var bi = ITMHistoria.Biomas[b]; var raiz = palco.parent;
            var fundo = ITMUI.Img(raiz, "Fundo", ITMHistoria.Fundo(b), Color.white); fundo.preserveAspect = false; ITMUI.Encher(fundo.rectTransform); fundo.rectTransform.SetAsFirstSibling(); fundo.raycastTarget = true;
            var arf = fundo.gameObject.AddComponent<AspectRatioFitter>(); arf.aspectMode = AspectRatioFitter.AspectMode.EnvelopeParent; arf.aspectRatio = 16f / 9f;
            var esc = ITMUI.Img(raiz, "Escuro", null, new Color(0.02f, 0.04f, 0.16f, 0.25f)); ITMUI.Encher(esc.rectTransform); esc.rectTransform.SetSiblingIndex(1); esc.raycastTarget = false;
            string tit = momento == 1 ? "TODOS CONTRA UM" : momento == 3 ? "O MAGMA CAIU" : "CAPÍTULO " + (b + 1) + " · " + bi.nome + (momento == 2 ? " · FIM" : "");
            ITMEstiloUI.Titulo(palco, tit, 960, 80, 60);
            var cx = ITMUI.Img(palco, "Caixa", "Sprites/painel", new Color(0.05f, 0.1f, 0.28f, 0.96f)); ITMUI.PosC(cx.rectTransform, 1060, 850, 1360, 270); ITMUI.Contorno(cx, ITMUI.Amarelo, 5f); cx.raycastTarget = false;
            tFala = ITMUI.Txt(cx.transform, "Fala", "", 44, Color.white, TextAnchor.UpperLeft); ITMUI.Local(tFala.rectTransform, 90, -24, 1100, 170); tFala.raycastTarget = false;
            placa = ITMUI.Img(palco, "Placa", "Sprites/pilula", ITMUI.Azul); ITMUI.PosC(placa.rectTransform, 740, 716, 440, 66); ITMUI.Contorno(placa, ITMUI.AzulEscuro, 4f); placa.raycastTarget = false;
            tNome = ITMUI.Txt(placa.transform, "Nome", "", 34, Color.white, TextAnchor.MiddleCenter); ITMUI.Encher(tNome.rectTransform); ITMUI.Contorno(tNome, ITMUI.AzulEscuro, 3f); tNome.raycastTarget = false;
            cara = ITMUI.Img(palco, "Cara", null, Color.white); cara.preserveAspect = true; ITMUI.PosC(cara.rectTransform, 300, 790, 430, 430); cara.raycastTarget = false;
            tConta = ITMUI.Txt(palco, "Conta", "", 24, ITMUI.AzulCeu, TextAnchor.MiddleRight); ITMUI.PosC(tConta.rectTransform, 1560, 1018, 340, 36); tConta.raycastTarget = false;
            var bt = ITMUI.Botao(palco, "Saltar", "Sprites/painel", ITMUI.Laranja, "SALTAR", 28, ITMUI.AzulEscuro, Fechar); ITMUI.PosC((RectTransform)bt.transform, 1800, 80, 180, 70); ITMUI.Contorno(bt.GetComponent<Image>(), ITMUI.AzulEscuro, 4f);
            Seguinte();
        }

        void Seguinte()
        {
            i++;
            if (i >= falas.Length) { if (susto) { susto = false; StartCoroutine(Susto()); } else Fechar(); return; }
            int k = falas[i].IndexOf('|'); int id = int.Parse(falas[i].Substring(0, k)); cheia = falas[i].Substring(k + 1);
            var sp = ITMUI.Spr(ITMVariantes.Cabeca(id, 0)); cara.sprite = sp; cara.enabled = sp != null;
            tNome.text = ITMPersonagens.ITMElenco.Nomes[id].ToUpperInvariant(); ITMUI.UmaLinha(tNome, 34, 16);
            placa.color = id == 21 ? ITMUI.Hex("8A2BE2") : ITMUI.Hex(ITMEquipas.Casa(id) == 2 ? "FF6A1A" : "2F7BFF");
            tConta.text = (i + 1) + " / " + falas.Length + "   ·   carrega para continuar"; tFala.text = ""; letras = 0f; t = 0f;
            ITMSons.Passar();
        }

        // 25/12: O SUSTO da Pizzaria: ao acordar, o Animatronic salta para o ecrã (0,9 s) e fica tudo preto
        bool susto, aAssustar;
        System.Collections.IEnumerator Susto()
        {
            aAssustar = true; var raiz = palco.parent;
            var preto = ITMUI.Img(raiz, "Preto", null, Color.black); ITMUI.Encher(preto.rectTransform); preto.rectTransform.SetAsLastSibling();
            yield return new WaitForSecondsRealtime(0.7f);
            var f = ITMUI.Img(preto.transform, "Cara", null, Color.white); f.sprite = ITMUI.Spr(ITMVariantes.Cabeca(3, 0)); f.preserveAspect = true; f.raycastTarget = false;
            var rt = f.rectTransform; rt.anchorMin = rt.anchorMax = rt.pivot = new Vector2(0.5f, 0.5f); rt.sizeDelta = new Vector2(900f, 900f);
            ITMSons.Explosao(1f); ITMSons.Erro();
            for (float k = 0f; k < 0.9f; k += Time.unscaledDeltaTime)
            {
                float e = Mathf.Lerp(0.35f, 2.5f, 1f - Mathf.Pow(1f - Mathf.Clamp01(k / 0.22f), 3f)); rt.localScale = Vector3.one * e;
                rt.anchoredPosition = Random.insideUnitCircle * 34f; rt.localRotation = Quaternion.Euler(0f, 0f, Random.Range(-5f, 5f)); preto.color = new Color(0.3f * (1f - k), 0f, 0f, 1f);
                yield return null;
            }
            f.enabled = false; preto.color = Color.black; yield return new WaitForSecondsRealtime(0.8f);
            aAssustar = false; Fechar();
        }

        void Fechar()
        {
            if (atual != this || aAssustar) return;
            fechouEm = Time.frameCount; atual = null; var a = aoFim; Destroy(gameObject);
            if (a != null) a();
        }

        void Update()
        {
            if (atual != this || aAssustar) return;
            float dt = Time.unscaledDeltaTime; t += dt;
            if (letras < cheia.Length) { letras += dt * 55f; tFala.text = cheia.Substring(0, Mathf.Min(cheia.Length, (int)letras)); }
            bool aFalar = letras < cheia.Length;
            cara.rectTransform.localScale = Vector3.one * (Mathf.Min(1f, 0.8f + t * 1.6f) + (aFalar ? Mathf.Abs(Mathf.Sin(t * 14f)) * 0.03f : 0f));   // "salta" enquanto fala
            if (Time.frameCount <= nasceu + 1) return;
            if (Input.GetKeyDown(KeyCode.Escape)) { Fechar(); return; }
            bool clique = Input.GetMouseButtonDown(0) && Input.mousePosition.y < Screen.height * 0.85f;   // em cima está o botão SALTAR
            if (clique || Input.GetKeyDown(KeyCode.Space) || Input.GetKeyDown(KeyCode.Return))
            {
                if (aFalar) letras = cheia.Length; else { Seguinte(); return; }
                tFala.text = cheia;
            }
        }
    }
}
