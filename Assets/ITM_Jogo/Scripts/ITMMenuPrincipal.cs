using System.Collections;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace ITMJogo
{
    // Menu principal do ITM Kart (baseado no desenho do Canva).
    // Fundo = arte da corrida na favela, logo no canto superior direito,
    // 4 botões hexagonais à esquerda e 4 botões redondos em baixo.
    public class ITMMenuPrincipal : MonoBehaviour
    {
        public const string Cena = "ITM_Menu";
        public const string CenaSelecao = "ITM_SelecaoPersonagem";

        RectTransform palco, logo, painelAtual;
        Text aviso, legenda, tCarteira;
        float avisoT;
        Button primeiro;
        readonly RectTransform[] hex = new RectTransform[NHex];
        const int NHex = 5;
        readonly RectTransform[] pilulas = new RectTransform[4];

        void Start()
        {
            Time.timeScale = 1f;
            Canvas cv;
            palco = ITMUI.NovoCanvas("UI Menu", 0, out cv);
            ITMUI.Fundo(cv.transform, "Fundos/fundo_menu", Color.white);

            // xadrez a desvanecer do lado esquerdo (como no desenho)
            var xad = ITMUI.Img(cv.transform, "Xadrez", "Sprites/xadrez_menu", new Color(1, 1, 1, 0.95f));
            var xr = xad.rectTransform;
            xr.anchorMin = new Vector2(0, 0); xr.anchorMax = new Vector2(0, 1);
            xr.pivot = new Vector2(0, 0.5f);
            xr.sizeDelta = new Vector2(820, 0);
            xr.anchoredPosition = Vector2.zero;
            xr.SetSiblingIndex(1);

            var logoImg = ITMUI.Img(palco, "Logo", "logo_itm_kart", Color.white);
            logo = ITMUI.PosC(logoImg.rectTransform, 1672, 122, 480, 240);
            logoImg.preserveAspect = true;

            string[] nomes = { "SINGLE PLAYER", "MULTIPLAYER", "DESAFIOS", "PERFIL", "EMOTES" };
            float[] ys = { 340, 447, 554, 661, 768 };
            for (int i = 0; i < NHex; i++)
            {
                int k = i;
                var b = ITMUI.Botao(palco, "Botao_" + nomes[i], "Sprites/hexagono", ITMUI.Laranja, nomes[i], 44, ITMUI.AzulEscuro, () => CarregouHex(k));
                ITMUI.PosC((RectTransform)b.transform, 264, ys[i], 424, 90);
                b.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 90f;
                hex[i] = (RectTransform)b.transform;
                if (i == 0) primeiro = b;
            }

            string[] icones = { "icone_opcoes", "icone_controlos", "icone_creditos", "icone_sair" };
            string[] dicas = { "OPÇÕES", "CONTROLOS", "CRÉDITOS", "SAIR" };
            float[] xs = { 104, 237, 376, 511 };
            for (int i = 0; i < 4; i++)
            {
                int k = i;
                var b = ITMUI.Botao(palco, "Pilula_" + dicas[i], "Sprites/pilula", ITMUI.Laranja, null, 0, Color.white, () => CarregouPilula(k));
                ITMUI.PosC((RectTransform)b.transform, xs[i], 872, 118, 70);
                b.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 70f;
                var ic = ITMUI.Img(b.transform, "Icone", "Sprites/" + icones[i], ITMUI.AzulEscuro);
                ITMUI.Local(ic.rectTransform, 0, 0, 46, 46);
                ic.preserveAspect = true;
                var dica = b.gameObject.AddComponent<ITMDica>();
                dica.texto = dicas[i];
                dica.menu = this;
                pilulas[i] = (RectTransform)b.transform;
            }

            legenda = ITMUI.Txt(palco, "Legenda", "", 32, Color.white, TextAnchor.MiddleLeft);
            ITMUI.Pos(legenda.rectTransform, 46, 918, 700, 960);
            ITMUI.Sombra(legenda, new Color(0, 0, 0.25f, 0.9f), 2);

            aviso = ITMUI.Txt(palco, "Aviso", "", 54, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(aviso.rectTransform, 960, 980, 1200, 80);
            ITMUI.Contorno(aviso, ITMUI.AzulEscuro, 3);

            // carteira de moedas (debaixo do logo)
            var cart = ITMUI.Img(palco, "Carteira", "Sprites/pilula", ITMUI.AzulEscuro);
            ITMUI.PosC(cart.rectTransform, 1672, 282, 210, 70);
            cart.pixelsPerUnitMultiplier = 128f / 70f;
            var icMoeda = ITMUI.Img(cart.transform, "Moeda", "Sprites/moeda", Color.white);
            ITMUI.Local(icMoeda.rectTransform, -62, 0, 54, 54); icMoeda.preserveAspect = true;
            tCarteira = ITMUI.Txt(cart.transform, "Valor", "x " + ITMLoja.Moedas, 36, ITMUI.Amarelo, TextAnchor.MiddleLeft);
            ITMUI.Local(tCarteira.rectTransform, 30, 0, 130, 60);

            var versao = ITMUI.Txt(palco, "Versao", "ITM KART  v0.4   ·   Augusto · João · Mourão · Paulo", 24, new Color(1, 1, 1, 0.85f), TextAnchor.LowerRight);
            ITMUI.Pos(versao.rectTransform, 1100, 1030, 1900, 1070);
            ITMUI.Sombra(versao, new Color(0, 0, 0, 0.8f), 2);

            // aviso de desafios novos (um ponto em cima do botão DESAFIOS)
            int porFazer = 0;
            foreach (var d in ITMDesafios.DoDia()) if (!d.feito) porFazer++;
            if (porFazer > 0)
            {
                var ponto = ITMUI.Img(hex[2], "Novos", "Sprites/circulo", ITMUI.Vermelho);
                ITMUI.Local(ponto.rectTransform, 190, 30, 46, 46);
                var pt = ITMUI.Txt(ponto.transform, "N", porFazer.ToString(), 28, Color.white, TextAnchor.MiddleCenter);
                ITMUI.Encher(pt.rectTransform);
            }

            ITMModo.Terminar();
            StartCoroutine(Entrada());
            EventSystem.current.SetSelectedGameObject(primeiro.gameObject);
        }

        // os botões entram a deslizar da esquerda
        IEnumerator Entrada()
        {
            var finais = new Vector2[NHex + 4];
            for (int i = 0; i < NHex; i++) finais[i] = hex[i].anchoredPosition;
            for (int i = 0; i < 4; i++) finais[NHex + i] = pilulas[i].anchoredPosition;
            float t = 0;
            while (t < 1.2f)
            {
                t += Time.unscaledDeltaTime;
                for (int i = 0; i < NHex + 4; i++)
                {
                    var r = i < NHex ? hex[i] : pilulas[i - NHex];
                    float u = Mathf.Clamp01((t - i * 0.07f) / 0.45f);
                    float e = 1f - Mathf.Pow(1f - u, 3f);
                    r.anchoredPosition = finais[i] + (i < NHex ? new Vector2(-560f * (1f - e), 0) : new Vector2(0, -160f * (1f - e)));
                }
                yield return null;
            }
            for (int i = 0; i < NHex + 4; i++) (i < NHex ? hex[i] : pilulas[i - NHex]).anchoredPosition = finais[i];
        }

        void Update()
        {
            // logo a "respirar"
            if (logo != null) logo.localScale = Vector3.one * (1f + Mathf.Sin(Time.unscaledTime * 2.2f) * 0.025f);

            if (avisoT > 0f)
            {
                avisoT -= Time.unscaledDeltaTime;
                var c = aviso.color; c.a = Mathf.Clamp01(avisoT * 2f); aviso.color = c;
            }

            // comandos escondidos (ver ITMAdmin)
            if (painelAtual == null)
            {
                var adm = ITMAdmin.Verificar();
                if (adm != null)
                {
                    painelAtual = adm;
                    var loja = adm.GetComponent<ITMLojaEmotes>();
                    if (loja != null) loja.aoFechar = AoFecharEcra;
                    var pa = adm.GetComponent<ITMAdminPainel>();
                    if (pa != null) pa.aoFechar = AoFecharEcra;
                }
                if (tCarteira != null) tCarteira.text = "x " + ITMLoja.Moedas;
            }
            else if (painelAtual.name == "UI Admin") { if (tCarteira != null) tCarteira.text = "x " + ITMLoja.Moedas; }

            if (Input.GetKeyDown(KeyCode.Escape) && painelAtual != null && painelAtual.GetComponent<ITMLojaEmotes>() == null && painelAtual.GetComponent<ITMPerfil>() == null && painelAtual.GetComponent<ITMAdminPainel>() == null) FecharPainel();

            // se o rato clicar no vazio, devolve a seleção ao teclado
            if (EventSystem.current != null && EventSystem.current.currentSelectedGameObject == null && painelAtual == null &&
                (Input.GetAxisRaw("Vertical") != 0 || Input.GetAxisRaw("Horizontal") != 0))
                EventSystem.current.SetSelectedGameObject(primeiro.gameObject);
        }

        public void MostrarLegenda(string t) { if (legenda != null) legenda.text = t; }

        void Avisar(string t)
        {
            aviso.text = t;
            avisoT = 2.2f;
        }

        void CarregouHex(int i)
        {
            if (painelAtual != null) return;
            switch (i)
            {
                case 0: // sozinho (contra os bots)
                case 1: // 2 jogadores no mesmo PC (ecrã dividido)
                    PlayerPrefs.SetInt(ITMMultijogador.ChaveJogadores, i == 0 ? 1 : 2);
                    PlayerPrefs.Save();
                    SceneManager.LoadScene(CenaSelecao);
                    return;
                case 2: AbrirDesafios(); return;
                case 3:
                {
                    var perfil = ITMPerfil.Abrir();
                    painelAtual = (RectTransform)perfil.transform;
                    perfil.aoFechar = AoFecharEcra;
                    return;
                }
                case 4:
                {
                    var loja = ITMLojaEmotes.Abrir();
                    painelAtual = (RectTransform)loja.transform;
                    loja.aoFechar = AoFecharEcra;
                    return;
                }
            }
        }

        void AoFecharEcra()
        {
            painelAtual = null;
            if (tCarteira != null) tCarteira.text = "x " + ITMLoja.Moedas;
            EventSystem.current.SetSelectedGameObject(primeiro.gameObject);
        }

        // ------------------------------------------------------------ desafios do dia e da semana
        void AbrirDesafios()
        {
            var p = NovoPainel("DESAFIOS", 860);
            ((RectTransform)p).sizeDelta = new Vector2(1300, 860);
            var dia = ITMDesafios.DoDia();
            for (int i = 0; i < dia.Count; i++) LinhaDesafio(p, dia[i], 250 - i * 130, false);
            var b = ITMUI.Txt(p, "Bonus", ITMDesafios.BonusRecebido ? "BÓNUS DOS 3 DESAFIOS: RECEBIDO!" : "faz os 3 de hoje: bónus de +" + ITMDesafios.PremioBonus + " moedas",
                              28, ITMDesafios.BonusRecebido ? ITMUI.Hex("3CB44B") : ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.Local(b.rectTransform, 0, -120, 1100, 40);
            ITMUI.Contorno(b, ITMUI.AzulEscuro, 2);
            LinhaDesafio(p, ITMDesafios.DaSemana(), -210, true);
            var r = ITMUI.Txt(p, "Renova", "novos desafios daqui a " + ITMDesafios.TempoAteAmanha() + " · sem castigos se faltares um dia", 24, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(r.rectTransform, 0, -300, 1100, 36);
        }

        void LinhaDesafio(Transform p, ITMDesafios.Desafio d, float y, bool semanal)
        {
            var c = ITMUI.Img(p, "Desafio", "Sprites/painel", d.feito ? new Color(0.24f, 0.7f, 0.29f, 0.95f) : (semanal ? new Color(0.61f, 0.3f, 1f, 0.9f) : new Color(0.07f, 0.09f, 0.29f, 0.9f)));
            ITMUI.Local(c.rectTransform, 0, y, 1150, 112);
            c.pixelsPerUnitMultiplier = 2.5f;
            var t = ITMUI.Txt(c.transform, "Texto", (semanal ? "<color=#FFD23F>SEMANAL:</color> " : "") + ITMDesafios.Texto(d), 30, Color.white, TextAnchor.MiddleLeft);
            ITMUI.Local(t.rectTransform, -120, 18, 860, 50);
            var fundo = ITMUI.Img(c.transform, "Barra", "Sprites/pilula", new Color(0, 0, 0, 0.45f));
            ITMUI.Local(fundo.rectTransform, -120, -26, 860, 20);
            fundo.pixelsPerUnitMultiplier = 8f;
            var ench = ITMUI.Img(fundo.transform, "Enche", null, d.feito ? Color.white : ITMUI.Amarelo);
            var er = ench.rectTransform;
            er.anchorMin = Vector2.zero; er.anchorMax = new Vector2(Mathf.Clamp01(d.progresso / (float)Mathf.Max(1, d.meta)), 1);
            er.offsetMin = new Vector2(3, 3); er.offsetMax = new Vector2(-3, -3);
            var pr = ITMUI.Txt(c.transform, "Premio", d.feito ? "FEITO!" : d.progresso + "/" + d.meta + "\n<size=24>+" + d.premio + " moedas</size>", 30, d.feito ? Color.white : ITMUI.Amarelo, TextAnchor.MiddleRight);
            ITMUI.Local(pr.rectTransform, 440, 0, 230, 96);
            ITMUI.Contorno(pr, ITMUI.AzulEscuro, 2);
        }

        void CarregouPilula(int i)
        {
            if (painelAtual != null) return;
            switch (i)
            {
                case 0: AbrirOpcoes(); break;
                case 1: AbrirTexto("CONTROLOS",
                    "<color=#FFD23F>W / CIMA</color>   Acelerar  ·  <color=#FFD23F>S / BAIXO</color>   Travar\n" +
                    "<color=#FFD23F>A D / SETAS</color>   Virar\n" +
                    "<color=#FFD23F>ESPAÇO</color>   toque = saltinho · segurar a virar = DRIFT\n<size=26>(larga para o MINI-TURBO: claro > forte > ULTRA)</size>\n" +
                    "<color=#FFD23F>ESPAÇO no ar</color>   truque (turbo ao aterrar)\n" +
                    "<color=#FFD23F>E</color>   Usar item  ·  <color=#FFD23F>R</color>   Voltar à pista  ·  <color=#FFD23F>ESC</color>   Pausa\n" +
                    "<size=26>Arranque perfeito: acelera quando aparece o 2 · Vácuo: cola-te atrás de um kart</size>\n" +
                    "<size=24><color=#7FE7FF>2 JOGADORES</color>: J1 = WASD, ESPAÇO, E, R · J2 = SETAS, SHIFT dir., ENTER, BACKSPACE</size>"); break;
                case 2: AbrirTexto("CRÉDITOS",
                    "<color=#FFD23F>ITM KART</color>\nUm jogo da turma do ITM\n\n" +
                    "Augusto · João · Mourão · Paulo\n\n" +
                    "<size=24>Base: Unity Karting Microgame\nLetra: Archivo Black (SIL OFL)</size>"); break;
                case 3:
#if UNITY_EDITOR
                    UnityEditor.EditorApplication.isPlaying = false;
#else
                    Application.Quit();
#endif
                    break;
            }
        }

        // ------------------------------------------------------------ painéis
        RectTransform NovoPainel(string titulo, float h)
        {
            var escuro = ITMUI.Img(palco.parent, "Escurecer", null, new Color(0.03f, 0.04f, 0.15f, 0.65f));
            ITMUI.Encher(escuro.rectTransform);
            escuro.raycastTarget = true;
            var p = ITMUI.Img(escuro.transform, "Painel", "Sprites/painel", ITMUI.Azul);
            ITMUI.Local(p.rectTransform, 0, 0, 900, h);
            var mold = ITMUI.Img(p.transform, "Moldura", "Sprites/moldura", ITMUI.Laranja);
            ITMUI.Encher(mold.rectTransform);
            var t = ITMUI.Txt(p.transform, "Titulo", titulo, 64, ITMUI.Laranja, TextAnchor.MiddleCenter);
            ITMUI.Local(t.rectTransform, 0, h * 0.5f - 70, 800, 80);
            ITMUI.Sombra(t, ITMUI.AzulEscuro, 4);
            var voltar = ITMUI.Botao(p.transform, "Voltar", "Sprites/hexagono", ITMUI.Laranja, "VOLTAR", 38, ITMUI.AzulEscuro, FecharPainel);
            ITMUI.Local((RectTransform)voltar.transform, 0, -h * 0.5f + 70, 300, 76);
            voltar.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 76f;
            painelAtual = escuro.rectTransform;
            StartCoroutine(Abrir(p.rectTransform));
            EventSystem.current.SetSelectedGameObject(voltar.gameObject);
            return p.rectTransform;
        }

        IEnumerator Abrir(RectTransform r)
        {
            float t = 0;
            while (t < 0.25f && r != null)
            {
                t += Time.unscaledDeltaTime;
                float u = Mathf.Clamp01(t / 0.25f);
                float e = 1f + 2.2f * Mathf.Pow(u - 1f, 3f) + 1.2f * Mathf.Pow(u - 1f, 2f); // pequeno "salto"
                r.localScale = Vector3.one * e;
                yield return null;
            }
            if (r != null) r.localScale = Vector3.one;
        }

        void FecharPainel()
        {
            if (painelAtual != null) Destroy(painelAtual.gameObject);
            painelAtual = null;
            EventSystem.current.SetSelectedGameObject(primeiro.gameObject);
        }

        void AbrirTexto(string titulo, string corpo)
        {
            var p = NovoPainel(titulo, 640);
            var t = ITMUI.Txt(p, "Corpo", corpo, 36, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(t.rectTransform, 0, 10, 780, 380);
            t.lineSpacing = 1.1f;
        }

        void AbrirOpcoes()
        {
            var p = NovoPainel("OPÇÕES", 640);
            float vol = PlayerPrefs.GetFloat("ITM_Volume", 1f);

            Text tVol = null, tEcra = null, tQual = null;
            System.Action atualizar = () =>
            {
                tVol.text = "VOLUME:  " + Mathf.RoundToInt(AudioListener.volume * 100f) + "%";
                tEcra.text = "ECRÃ INTEIRO:  " + (Screen.fullScreen ? "SIM" : "NÃO");
                var q = QualitySettings.names;
                tQual.text = "GRÁFICOS:  " + (q.Length > 0 ? q[QualitySettings.GetQualityLevel()].ToUpper() : "-");
            };

            tVol = Linha(p, 120, null);
            var menos = ITMUI.Botao(p, "Menos", "Sprites/pilula", ITMUI.Laranja, "-", 50, ITMUI.AzulEscuro, () => { MudarVolume(-0.1f); atualizar(); });
            ITMUI.Local((RectTransform)menos.transform, -330, 120, 90, 62);
            var mais = ITMUI.Botao(p, "Mais", "Sprites/pilula", ITMUI.Laranja, "+", 50, ITMUI.AzulEscuro, () => { MudarVolume(0.1f); atualizar(); });
            ITMUI.Local((RectTransform)mais.transform, 330, 120, 90, 62);

            var ecra = ITMUI.Botao(p, "Ecra", "Sprites/painel", new Color(1, 1, 1, 0.08f), null, 0, Color.white, () => { Screen.fullScreen = !Screen.fullScreen; StartCoroutine(DepoisDeUmFrame(atualizar)); });
            ITMUI.Local((RectTransform)ecra.transform, 0, 20, 760, 70);
            tEcra = Linha(ecra.transform, 0, null);

            var qual = ITMUI.Botao(p, "Qualidade", "Sprites/painel", new Color(1, 1, 1, 0.08f), null, 0, Color.white, () =>
            {
                int n = QualitySettings.names.Length;
                if (n > 0) QualitySettings.SetQualityLevel((QualitySettings.GetQualityLevel() + 1) % n, true);
                atualizar();
            });
            ITMUI.Local((RectTransform)qual.transform, 0, -80, 760, 70);
            tQual = Linha(qual.transform, 0, null);

            // só para testes: volta a 0 moedas e bloqueia tudo outra vez
            var repor = ITMUI.Botao(p, "Repor", "Sprites/painel", new Color(0.9f, 0.22f, 0.27f, 0.9f), "REPOR PROGRESSO (TESTE)", 28, Color.white, () =>
            {
                ITMLoja.ReporProgresso();
                tCarteira.text = "x " + ITMLoja.Moedas;
                Avisar("PROGRESSO REPOSTO: 0 MOEDAS");
            });
            ITMUI.Local((RectTransform)repor.transform, 0, -170, 560, 58);

            AudioListener.volume = vol;
            atualizar();
        }

        IEnumerator DepoisDeUmFrame(System.Action a) { yield return null; yield return null; a(); }

        Text Linha(Transform pai, float y, string s)
        {
            var t = ITMUI.Txt(pai, "Linha", s ?? "", 40, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(t.rectTransform, 0, y, 560, 60);
            return t;
        }

        static void MudarVolume(float d)
        {
            float v = Mathf.Clamp01(Mathf.Round((AudioListener.volume + d) * 10f) / 10f);
            AudioListener.volume = v;
            PlayerPrefs.SetFloat("ITM_Volume", v);
        }
    }
}
