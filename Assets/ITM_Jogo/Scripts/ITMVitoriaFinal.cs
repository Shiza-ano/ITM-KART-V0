using System.Collections;
using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // V2.1q ECRÃ DA VITÓRIA FINAL: aparece UMA vez, quando se vence o ESPECTRO (o boss do último bioma).
    //  1) "VOLTA AO MUNDO COMPLETA!" com confetis;  2) as cartas dos 6 bosses vencidos a entrar uma a uma;
    //  3) os números da tua volta ao mundo (estrelas, personagens, karts);  4) CRÉDITOS ou CONTINUAR.
    // Para ver quando se quiser: comando de ADMIN CTRL+SHIFT+ALT+V no menu principal.
    public class ITMVitoriaFinal : MonoBehaviour
    {
        public static bool Pendente;   // posto pelo ITMHistoria quando o Espectro cai pela 1.ª vez
        public System.Action aoFechar;

        // os 6 bosses (personagem da última pista de cada bioma)
        static int[] Bosses()
        {
            var l = new int[ITMHistoria.Biomas.Length];
            for (int b = 0; b < l.Length; b++) l[b] = ITMHistoria.Biomas[b].pistas[ITMHistoria.PistaBoss].personagem;
            return l;
        }

        public static ITMVitoriaFinal Abrir()
        {
            Pendente = false;
            Canvas cv;
            ITMUI.NovoCanvas("UI Vitoria Final", 80, out cv);
            var v = cv.gameObject.AddComponent<ITMVitoriaFinal>();
            v.StartCoroutine(v.Montar(cv));
            return v;
        }

        readonly List<RectTransform> confetis = new List<RectTransform>();
        readonly List<Vector2> velConf = new List<Vector2>();
        RectTransform palco;

        IEnumerator Montar(Canvas cv)
        {
            palco = (RectTransform)cv.transform.Find("Palco");
            ITMEstiloUI.Fundo(cv.transform, ITMUI.Amarelo);
            ITMSons.Fanfarra();
            // 1) título
            var t = ITMUI.Txt(palco, "Titulo", "VOLTA AO MUNDO COMPLETA!", 96, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(t.rectTransform, 960, 120, 1800, 130); ITMUI.Contorno(t, ITMUI.AzulEscuro, 6f); ITMUI.UmaLinha(t, 96, 40);
            var st = ITMUI.Txt(palco, "Sub", "Venceste o ESPECTRO e a malta voltou a casa: o recreio do Colégio de Gaia.", 40, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(st.rectTransform, 960, 215, 1600, 56); ITMUI.Contorno(st, ITMUI.AzulEscuro, 3f);
            for (int i = 0; i < 90; i++) Confeti();
            StartCoroutine(Pulsar(t.rectTransform));
            yield return new WaitForSecondsRealtime(0.8f);
            // 2) as cartas dos bosses, em leque, a entrar uma a uma (com o símbolo do bioma por cima)
            var bosses = Bosses();
            for (int b = 0; b < bosses.Length; b++)
            {
                float x = 960 + (b - 2.5f) * 270f, y = 520 + Mathf.Abs(b - 2.5f) * 18f;
                var raiz = ITMUI.Novo(palco, "Boss" + b); ITMUI.PosC(raiz, x, y, 240, 300);
                raiz.localRotation = Quaternion.Euler(0, 0, (2.5f - b) * 4f);
                var carta = ITMUI.Img(raiz, "Carta", bosses[b] >= 0 ? ITMVariantes.Carta(bosses[b], 0) : null, Color.white); carta.preserveAspect = true;
                ITMUI.Encher(carta.rectTransform);
                var s = ITMUI.Img(raiz, "Simbolo", ITMHistoria.Simbolo(b), Color.white); s.preserveAspect = true;
                ITMUI.Local(s.rectTransform, 0, 170, 90, 90);
                var nb = ITMUI.Txt(raiz, "Bioma", ITMHistoria.Biomas[b].nome, 22, Color.white, TextAnchor.MiddleCenter);
                ITMUI.Local(nb.rectTransform, 0, -176, 260, 30); ITMUI.UmaLinha(nb, 22, 12); ITMUI.Contorno(nb, ITMUI.AzulEscuro, 3f);
                StartCoroutine(Entrar(raiz));
                ITMSons.Compra();
                yield return new WaitForSecondsRealtime(0.35f);
            }
            yield return new WaitForSecondsRealtime(0.5f);
            // 3) números da volta ao mundo
            int total = ITMHistoria.Biomas.Length * ITMHistoria.NPistas * 12, karts = 0;
            for (int k = 0; k < ITMGaragemTeste.Total; k++) if (ITMGaragemTeste.Aberto(k)) karts++;
            var caixa = ITMUI.Img(palco, "Numeros", "Sprites/pilula", new Color(0.071f, 0.078f, 0.165f, 0.85f)); ITMUI.PosC(caixa.rectTransform, 960, 820, 1500, 90);
            var tn = ITMUI.Txt(caixa.transform, "T", "<color=#FFD23F>★ " + ITMHistoria.EstrelasTotal() + " / " + total + "</color>     ·     PERSONAGENS " + ITMSkins.Tens + " / " + ITMSkins.Ativos +
                               "     ·     KARTS " + karts + " / " + ITMGaragemTeste.Total, 36, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Encher(tn.rectTransform); ITMUI.UmaLinha(tn, 36, 18);
            var dica = ITMUI.Txt(palco, "Dica", ITMHistoria.EstrelasTotal() < total ? "Ainda há estrelas por apanhar: volta aos biomas para o 100 %!" : "100 %! Ninguém te para.", 28, ITMUI.LaranjaClaro, TextAnchor.MiddleCenter);
            ITMUI.PosC(dica.rectTransform, 960, 885, 1500, 40); ITMUI.Contorno(dica, ITMUI.AzulEscuro, 3f);
            yield return new WaitForSecondsRealtime(0.4f);
            // 4) botões
            var cred = ITMUI.Botao(palco, "Creditos", "Sprites/hexagono", ITMUI.Hex("B040FF"), "VER CRÉDITOS", 40, Color.white, () =>
            {
                ITMSons.Clique();
                var c = ITMCreditos.Abrir(); c.aoFechar = Fechar;
                gameObject.SetActive(false);
            });
            ITMUI.PosC((RectTransform)cred.transform, 700, 990, 420, 100);
            var cont = ITMUI.Botao(palco, "Continuar", "Sprites/hexagono", ITMUI.Amarelo, "CONTINUAR", 40, ITMUI.AzulEscuro, () => { ITMSons.Clique(); Fechar(); });
            ITMUI.PosC((RectTransform)cont.transform, 1220, 990, 420, 100);
        }

        IEnumerator Entrar(RectTransform r)
        {
            float t = 0f; var alvo = r.localScale;
            while (t < 0.45f) { t += Time.unscaledDeltaTime; float u = Mathf.Clamp01(t / 0.45f); float e = 1f + 2.2f * Mathf.Pow(u - 1f, 3f) + 1.2f * Mathf.Pow(u - 1f, 2f); r.localScale = alvo * Mathf.Max(0.01f, e); yield return null; }
            r.localScale = alvo;
        }

        IEnumerator Pulsar(RectTransform r)
        {
            while (r != null) { r.localScale = Vector3.one * (1f + Mathf.Sin(Time.unscaledTime * 3f) * 0.03f); yield return null; }
        }

        static readonly string[] CoresConf = { "FFD23F", "FF4FA0", "2F6BEA", "3CC43A", "FF7A1A", "B040FF", "FFFFFF" };
        void Confeti()
        {
            var c = ITMUI.Img(palco, "Confeti", null, ITMUI.Hex(CoresConf[Random.Range(0, CoresConf.Length)]));
            c.raycastTarget = false;
            ITMUI.PosC(c.rectTransform, Random.Range(0f, 1920f), Random.Range(-600f, -20f), Random.Range(12f, 22f), Random.Range(18f, 32f));
            confetis.Add(c.rectTransform);
            velConf.Add(new Vector2(Random.Range(-60f, 60f), Random.Range(-260f, -140f)));
        }

        void Update()
        {
            float dt = Time.unscaledDeltaTime;
            for (int i = 0; i < confetis.Count; i++)
            {
                var r = confetis[i]; if (r == null) continue;
                var p = r.anchoredPosition + velConf[i] * dt;
                if (p.y < -1180f) p = new Vector2(Random.Range(0f, 1920f), 40f);   // volta a cair de cima
                r.anchoredPosition = p;
                r.localRotation = Quaternion.Euler(0, 0, Time.unscaledTime * 180f + i * 37f);
            }
            if (Input.GetKeyDown(KeyCode.Escape)) Fechar();
        }

        public void Fechar()
        {
            if (aoFechar != null) aoFechar();
            Destroy(gameObject);
        }
    }

    // V2.1q COMO JOGAR: os comandos em 3 cartões grandes (é o que aparece na 1.ª vez que se abre o jogo e na PAUSA).
    // O TUTORIAL COMPLETO (as páginas com tudo) continua no botão TUTORIAL do menu.
    public class ITMComoJogar : MonoBehaviour
    {
        public System.Action aoFechar;

        public static ITMComoJogar Abrir(int ordem = 75)
        {
            Canvas cv;
            ITMUI.NovoCanvas("UI Como Jogar", ordem, out cv);
            var c = cv.gameObject.AddComponent<ITMComoJogar>();
            c.Montar(cv);
            PlayerPrefs.SetInt(ITMTutorial.ChavePerguntado, 1); PlayerPrefs.Save();
            return c;
        }

        void Montar(Canvas cv)
        {
            var palco = (RectTransform)cv.transform.Find("Palco");
            var escuro = ITMUI.Img(cv.transform, "Escuro", null, new Color(0.03f, 0.04f, 0.15f, 0.9f));
            ITMUI.Encher(escuro.rectTransform); escuro.raycastTarget = true; escuro.rectTransform.SetAsFirstSibling();
            var t = ITMUI.Txt(palco, "Titulo", "COMO JOGAR", 84, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(t.rectTransform, 960, 110, 1400, 110); ITMUI.Contorno(t, ITMUI.AzulEscuro, 5f);
            Cartao(palco, 360, "CONDUZIR", ITMUI.Azul, new[] { "W", "A", "S", "D" }, true,
                   "<color=#FFD23F>W</color> acelera · <color=#FFD23F>S</color> trava\n<color=#FFD23F>A</color> e <color=#FFD23F>D</color> viram\n<size=24>(também dá com as SETAS)</size>");
            Cartao(palco, 960, "DRIFT E TURBO", ITMUI.AzulTurbo, new[] { "SHIFT", "ESPAÇO" }, false,
                   "Segura <color=#FFD23F>SHIFT</color> a virar e larga:\nTURBO! (azul › laranja › roxo)\n<color=#FFD23F>ESPAÇO</color> no ar = TRUQUE");
            Cartao(palco, 1560, "ITENS E PODER", ITMUI.Hex("B040FF"), new[] { "E", "R", "ESC" }, false,
                   "Passa pelas caixas e usa o item com <color=#FFD23F>E</color>\n(o PODER do piloto também)\n<color=#FFD23F>R</color> volta à pista · <color=#FFD23F>ESC</color> pausa");
            var ok = ITMUI.Botao(palco, "Bora", "Sprites/hexagono", ITMUI.Amarelo, "BORA!", 44, ITMUI.AzulEscuro, () => { ITMSons.Clique(); Fechar(); });
            ITMUI.PosC((RectTransform)ok.transform, 760, 990, 380, 100);
            var tut = ITMUI.Botao(palco, "Tutorial", "Sprites/hexagono", ITMUI.Azul, "TUTORIAL COMPLETO", 30, Color.white, () =>
            {
                ITMSons.Clique();
                var a = aoFechar; aoFechar = null; Destroy(gameObject);
                var tt = ITMTutorial.Abrir(); tt.aoFechar = a;
            });
            ITMUI.PosC((RectTransform)tut.transform, 1180, 990, 380, 100);
        }

        static void Cartao(RectTransform palco, float cx, string titulo, Color cor, string[] teclas, bool cruz, string texto)
        {
            var raiz = ITMUI.Novo(palco, "Cartao" + titulo); ITMUI.PosC(raiz, cx, 540, 540, 680);
            var sombra = ITMUI.Img(raiz, "Sombra", "Sprites/painel", new Color(0, 0, 0, 0.45f)); ITMUI.Local(sombra.rectTransform, 10, -14, 540, 680);
            var m = ITMUI.Img(raiz, "Moldura", "Sprites/painel", cor); ITMUI.Local(m.rectTransform, 0, 0, 540, 680); ITMUI.Contorno(m, ITMUI.AzulEscuro, 6f);
            var faixa = ITMUI.Img(raiz, "Faixa", "Sprites/pilula", Color.white); ITMUI.Local(faixa.rectTransform, 0, 340, 440, 90); ITMUI.Contorno(faixa, ITMUI.AzulEscuro, 5f);
            var tt = ITMUI.Txt(faixa.transform, "T", titulo, 44, cor, TextAnchor.MiddleCenter); ITMUI.Encher(tt.rectTransform); ITMUI.UmaLinha(tt, 44, 20); ITMUI.Contorno(tt, ITMUI.AzulEscuro, 3f);
            // teclas (WASD em cruz; as outras em fila)
            if (cruz)
            {
                Tecla(raiz, teclas[0], 0, 175);
                Tecla(raiz, teclas[1], -110, 65); Tecla(raiz, teclas[2], 0, 65); Tecla(raiz, teclas[3], 110, 65);
            }
            else
            {
                float tot = 0f; foreach (var k in teclas) tot += Largura(k) + 16f;
                float x = -tot * 0.5f;
                for (int i = 0; i < teclas.Length; i++) { float w = Largura(teclas[i]); Tecla(raiz, teclas[i], x + w * 0.5f, 120, w); x += w + 16f; }
            }
            var tx = ITMUI.Txt(raiz, "Texto", texto, 32, Color.white, TextAnchor.MiddleCenter); ITMUI.Local(tx.rectTransform, 0, -150, 500, 300);
            ITMUI.Contorno(tx, ITMUI.AzulEscuro, 3f); tx.lineSpacing = 1.1f;
        }

        static float Largura(string k) { return k.Length > 1 ? 60f + k.Length * 24f : 100f; }

        static void Tecla(Transform pai, string k, float x, float y, float w = 100f)
        {
            var c = ITMUI.Img(pai, "Tecla" + k, "Sprites/pilula", Color.white);
            ITMUI.Local(c.rectTransform, x, y, w, 100); c.pixelsPerUnitMultiplier = 1.28f;
            ITMUI.Sombra(c, ITMUI.AzulEscuro, 6);
            var t = ITMUI.Txt(c.transform, "T", k, k.Length > 1 ? 30 : 54, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            ITMUI.Encher(t.rectTransform);
        }

        void Update() { if (Input.GetKeyDown(KeyCode.Escape) || Input.GetKeyDown(KeyCode.Return)) Fechar(); }

        public void Fechar()
        {
            var a = aoFechar; aoFechar = null;
            Destroy(gameObject);
            if (a != null) a();
        }
    }
}
