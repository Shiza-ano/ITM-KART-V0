using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // v0.9n: janela de uma TAÇA (ao estilo do ecrã de eventos do Angry Birds Go): cinco medalhões em fila —
    // CORRIDA A-B, 3 VOLTAS, CONTRA-RELÓGIO, APANHA-FRUTA e o BOSS (com a cara dele). Por baixo, a placa do evento
    // escolhido (objetivo, mapa e prémio) e o botão JOGAR. Os feitos ficam com um visto verde; o boss só abre com os
    // outros quatro feitos e pede um kart LENDA da raridade da taça.
    public class ITMJanelaTaca : MonoBehaviour
    {
        public static bool Aberta;

        System.Action<string, ITMModo.Modo> aoJogar;
        System.Action aoVoltar;
        readonly List<Canvas> escondidos = new List<Canvas>();
        int taca, sel;
        RectTransform palco, placa;
        readonly List<RectTransform> medalhoes = new List<RectTransform>();
        Text tNomeEv, tObj, tMapa, tPremio, tReq, tAviso;
        Button bJogar;
        RawImage xadrez;
        float tempo, avisoT, pulso;

        static readonly string[] CoresEv = { "E63946", "2F6BEA", "29B6D6", "5BBF3A", "7A2AD8" };

        public static void Abrir(int taca, System.Action<string, ITMModo.Modo> aoJogar, System.Action aoVoltar)
        {
            Canvas cv;
            var p = ITMUI.NovoCanvas("UI Taca", 39, out cv);
            var j = cv.gameObject.AddComponent<ITMJanelaTaca>();
            j.taca = Mathf.Clamp(taca, 0, ITMTacasAB.Lista.Length - 1);
            j.aoJogar = aoJogar; j.aoVoltar = aoVoltar;
            j.Montar(cv, p);
        }

        void OnDestroy()
        {
            Aberta = false;
            foreach (var c in escondidos) if (c != null) c.enabled = true;
        }

        void Montar(Canvas cv, RectTransform p)
        {
            Aberta = true;
            palco = p;
            foreach (var c in FindObjectsOfType<Canvas>())
                if (c != cv && c.enabled && c.isRootCanvas) { c.enabled = false; escondidos.Add(c); }
            var tc = ITMTacasAB.Lista[taca];
            var corT = ITMUI.Hex(tc.cor);

            // fundo: azul noite com o xadrez a deslizar e um clarão da cor da taça
            var fundo = ITMUI.Novo(cv.transform, "Fundo"); ITMUI.Encher(fundo); fundo.SetAsFirstSibling();
            var fi = fundo.gameObject.AddComponent<Image>(); fi.color = ITMUI.Hex("0d1140"); fi.raycastTarget = true;
            var xr = ITMUI.Novo(fundo, "Xadrez"); xr.anchorMin = xr.anchorMax = new Vector2(0.5f, 0.5f); xr.sizeDelta = new Vector2(3200, 3200);
            xr.localRotation = Quaternion.Euler(0, 0, -12f);
            xadrez = xr.gameObject.AddComponent<RawImage>(); xadrez.raycastTarget = false;
            var tx = new Texture2D(2, 2, TextureFormat.RGBA32, false);
            var a = new Color(0.10f, 0.13f, 0.40f, 1f); var b = new Color(0.07f, 0.09f, 0.31f, 1f);
            tx.SetPixels(new[] { a, b, b, a }); tx.filterMode = FilterMode.Point; tx.wrapMode = TextureWrapMode.Repeat; tx.Apply();
            xadrez.texture = tx; xadrez.uvRect = new Rect(0, 0, 3200f / 120f, 3200f / 120f);
            var faixa = ITMUI.Img(fundo, "Faixa", null, new Color(corT.r, corT.g, corT.b, 0.85f));
            ITMUI.Local(faixa.rectTransform, 0, 330, 3000, 150); faixa.rectTransform.localRotation = Quaternion.Euler(0, 0, -3f);

            // título
            var tit = ITMUI.Txt(palco, "Titulo", tc.nome, 72, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(tit.rectTransform, 960, 210, 1400, 100); ITMUI.Contorno(tit, ITMUI.AzulEscuro, 5f);
            var sub = ITMUI.Txt(palco, "Sub", ITMTacasAB.Feitos(taca) + " DE 5 EVENTOS FEITOS", 30, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(sub.rectTransform, 960, 275, 900, 40); ITMUI.Contorno(sub, ITMUI.AzulEscuro, 3f);

            var bv = ITMUI.Botao(palco, "Voltar", "Sprites/hexagono", ITMUI.Hex("1a2170"), "", 0, Color.white, Voltar);
            ITMUI.PosC(bv.GetComponent<RectTransform>(), 130, 80, 170, 84);
            var iv = ITMUI.Img(bv.transform, "Icone", "Sprites/icone_voltar", Color.white); iv.preserveAspect = true;
            ITMUI.Local(iv.rectTransform, 0, 0, 56, 56);

            // os 5 medalhões
            for (int e = 0; e < 5; e++) medalhoes.Add(NovoMedalhao(e));

            // placa do evento
            var pl = ITMUI.Img(palco, "Placa", "Sprites/painel", ITMUI.Hex("f3f2ec"));
            placa = pl.rectTransform; ITMUI.PosC(placa, 900, 840, 1180, 230);
            ITMUI.Sombra(pl, ITMUI.Hex("2a2c33"), 10f);
            var aba = ITMUI.Img(placa, "Aba", "Sprites/painel", ITMUI.Laranja);
            ITMUI.Local(aba.rectTransform, -330, 118, 380, 64); ITMUI.Sombra(aba, ITMUI.LaranjaSombra, 5f);
            tNomeEv = ITMUI.Txt(aba.transform, "Nome", "", 34, Color.white, TextAnchor.MiddleCenter); ITMUI.Encher(tNomeEv.rectTransform);
            ITMUI.Contorno(tNomeEv, ITMUI.Hex("8a3a06"), 2f);
            tObj = ITMUI.Txt(placa, "Objetivo", "", 44, ITMUI.Hex("2a2c33"), TextAnchor.MiddleLeft);
            ITMUI.Local(tObj.rectTransform, -150, 30, 800, 60);
            tMapa = ITMUI.Txt(placa, "Mapa", "", 26, ITMUI.Hex("6a6a72"), TextAnchor.MiddleLeft);
            ITMUI.Local(tMapa.rectTransform, -150, -22, 800, 36);
            tReq = ITMUI.Txt(placa, "Req", "", 24, ITMUI.Vermelho, TextAnchor.MiddleLeft);
            ITMUI.Local(tReq.rectTransform, -150, -66, 800, 40);
            var caixaP = ITMUI.Img(placa, "Premio", "Sprites/painel", ITMUI.Hex("e3ded2"));
            ITMUI.Local(caixaP.rectTransform, 420, 0, 230, 170);
            var moeda = ITMUI.Img(caixaP.transform, "Moeda", "Sprites/moeda", Color.white); moeda.preserveAspect = true;
            ITMUI.Local(moeda.rectTransform, -60, -30, 64, 64);
            tPremio = ITMUI.Txt(caixaP.transform, "Valor", "", 42, ITMUI.Hex("2a2c33"), TextAnchor.MiddleCenter);
            ITMUI.Local(tPremio.rectTransform, 30, -30, 140, 60);
            var tp = ITMUI.Txt(caixaP.transform, "Rot", "PRÉMIO", 26, ITMUI.Hex("8a8a90"), TextAnchor.MiddleCenter);
            ITMUI.Local(tp.rectTransform, 0, 42, 200, 36);

            bJogar = ITMUI.Botao(palco, "Jogar", "Sprites/hexagono", ITMUI.Hex("3cc43a"), "JOGAR!", 60, Color.white, Jogar);
            ITMUI.PosC(bJogar.GetComponent<RectTransform>(), 1690, 840, 360, 140);
            ITMUI.Contorno(ITMUI.TextoDe(bJogar), ITMUI.Hex("1d6a1c"), 4f);

            tAviso = ITMUI.Txt(palco, "Aviso", "", 40, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(tAviso.rectTransform, 960, 690, 1400, 60); ITMUI.Contorno(tAviso, ITMUI.AzulEscuro, 4f);
            tAviso.color = new Color(1, 1, 1, 0);

            // começa no primeiro evento por fazer
            sel = 0;
            for (int e = 0; e < 5; e++) if (!ITMTacasAB.Feito(taca, e)) { sel = e; break; }
            Escolher(sel, false);
        }

        RectTransform NovoMedalhao(int e)
        {
            var tc = ITMTacasAB.Lista[taca];
            bool feito = ITMTacasAB.Feito(taca, e);
            bool fechado = e == 4 && !ITMTacasAB.BossAberto(taca);
            float x = 960 + (e - 2) * 300, y = 500;
            var raiz = ITMUI.PosC(ITMUI.Novo(palco, "Evento" + e), x, y, 260, 300);
            var anel = ITMUI.Img(raiz, "Anel", "Sprites/circulo", ITMUI.Hex("f3f2ec"));
            ITMUI.Local(anel.rectTransform, 0, 20, 240, 240); ITMUI.Sombra(anel, new Color(0, 0, 0, 0.45f), 8f);
            anel.raycastTarget = true;
            int ee = e;
            var bt = anel.gameObject.AddComponent<Button>(); bt.transition = Selectable.Transition.None;
            bt.onClick.AddListener(() => { ITMSons.Clique(); Escolher(ee, true); });
            var disco = ITMUI.Img(raiz, "Disco", "Sprites/circulo", ITMUI.Hex(CoresEv[e]));
            ITMUI.Local(disco.rectTransform, 0, 20, 204, 204);
            // ícone de cada evento
            switch (e)
            {
                case 0:
                {
                    var t = ITMUI.Txt(disco.transform, "AB", "A-B", 70, Color.white, TextAnchor.MiddleCenter); ITMUI.Encher(t.rectTransform);
                    ITMUI.Contorno(t, ITMUI.AzulEscuro, 4f);
                    break;
                }
                case 1:
                {
                    var t = ITMUI.Txt(disco.transform, "3X", "3X", 84, Color.white, TextAnchor.MiddleCenter); ITMUI.Encher(t.rectTransform);
                    ITMUI.Contorno(t, ITMUI.AzulEscuro, 4f);
                    break;
                }
                case 2:
                {
                    // cronómetro: mostrador branco com dois ponteiros e o botão em cima
                    var bot = ITMUI.Img(disco.transform, "Botao", null, ITMUI.Hex("ffd23f")); ITMUI.Local(bot.rectTransform, 0, 72, 30, 22);
                    var mostr = ITMUI.Img(disco.transform, "Mostrador", "Sprites/circulo", Color.white); ITMUI.Local(mostr.rectTransform, 0, -4, 130, 130);
                    var p1 = ITMUI.Img(mostr.transform, "P1", null, ITMUI.AzulEscuro); ITMUI.Local(p1.rectTransform, 0, 22, 10, 50);
                    var p2 = ITMUI.Img(mostr.transform, "P2", null, ITMUI.Vermelho); ITMUI.Local(p2.rectTransform, 18, 0, 44, 8);
                    p2.rectTransform.localRotation = Quaternion.Euler(0, 0, 30f);
                    break;
                }
                case 3:
                {
                    // fatia de melancia + maçã
                    var mel = ITMUI.Img(disco.transform, "Melancia", "Sprites/circulo", ITMUI.Hex("2e8b3a")); ITMUI.Local(mel.rectTransform, -22, -8, 110, 110);
                    var pol = ITMUI.Img(mel.transform, "Polpa", "Sprites/circulo", ITMUI.Hex("ff4a5a")); ITMUI.Local(pol.rectTransform, 0, 0, 88, 88);
                    for (int k = 0; k < 5; k++)
                    {
                        var sm = ITMUI.Img(pol.transform, "Semente", "Sprites/circulo", ITMUI.Hex("1a1a1a"));
                        ITMUI.Local(sm.rectTransform, Mathf.Cos(k * 1.25f) * 24f, Mathf.Sin(k * 1.25f) * 24f, 10, 14);
                    }
                    var mac = ITMUI.Img(disco.transform, "Maca", "Sprites/circulo", ITMUI.Hex("e8202a")); ITMUI.Local(mac.rectTransform, 46, 20, 70, 66);
                    var fo = ITMUI.Img(mac.transform, "Folha", "Sprites/circulo", ITMUI.Hex("5bbf3a")); ITMUI.Local(fo.rectTransform, 12, 34, 26, 14);
                    break;
                }
                default:
                {
                    var cara = ITMUI.Img(disco.transform, "Cara", null, Color.white); cara.preserveAspect = true;
                    cara.sprite = ITMUI.Spr("Caras/" + tc.piloto.ToString("00") + "_" + ITMElenco.Ficheiros[tc.piloto]);
                    ITMUI.Local(cara.rectTransform, 0, -6, 190, 190);
                    break;
                }
            }
            if (fechado)
            {
                var tapa = ITMUI.Img(disco.transform, "Fechado", "Sprites/circulo", new Color(0.05f, 0.06f, 0.2f, 0.7f)); ITMUI.Encher(tapa.rectTransform);
                var cad = ITMUI.Img(disco.transform, "Cadeado", "Sprites/icone_cadeado", Color.white); cad.preserveAspect = true;
                ITMUI.Local(cad.rectTransform, 0, 0, 90, 90);
            }
            if (feito)
            {
                var ok = ITMUI.Img(raiz, "Feito", "Sprites/circulo", ITMUI.Hex("3cc43a")); ITMUI.Local(ok.rectTransform, 84, 104, 66, 66);
                ITMUI.Contorno(ok, Color.white, 4f);
                var v = ITMUI.Txt(ok.transform, "V", "OK", 30, Color.white, TextAnchor.MiddleCenter); ITMUI.Encher(v.rectTransform);
            }
            var nome = ITMUI.Txt(raiz, "Nome", e == 4 ? "BOSS" : ITMTacasAB.NomesEvento[e], 30, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(nome.rectTransform, 0, -130, 300, 40); ITMUI.Contorno(nome, ITMUI.AzulEscuro, 3f);
            var num = ITMUI.Txt(raiz, "Num", (e + 1) + "/5", 22, ITMUI.AzulCeu, TextAnchor.MiddleCenter);
            ITMUI.Local(num.rectTransform, 0, -162, 200, 30);
            return raiz;
        }

        void Escolher(int e, bool som)
        {
            sel = Mathf.Clamp(e, 0, 4);
            pulso = 1f;
            var tc = ITMTacasAB.Lista[taca];
            tNomeEv.text = sel == 4 ? "BOSS: " + tc.boss : ITMTacasAB.NomesEvento[sel];
            tObj.text = ITMTacasAB.Objetivos[sel];
            string cena = ITMTacasAB.MapaDe(taca, sel);
            var m = ITMMapas.Lista[ITMMapas.Indice(cena)];
            tMapa.text = m.nome + (sel == 1 ? " · 3 VOLTAS" : " · A-B 3,5 KM") + (sel == 4 ? " · 1 CONTRA 1" : sel == 2 || sel == 3 ? " · SOZINHO" : " · 4 BOTS");
            tPremio.text = ITMTacasAB.Feito(taca, sel) ? "FEITO" : ITMTacasAB.Premios[sel].ToString();
            tReq.text = "";
            if (sel == 4)
            {
                if (!ITMTacasAB.BossAberto(taca)) tReq.text = "FAZ OS OUTROS 4 EVENTOS PRIMEIRO";
                else tReq.text = (ITMTacasAB.KartServe(taca) ? "<color=#2E9E4A>O TEU KART SERVE!</color> " : "") + ITMTacasAB.Requisito(taca);
            }
        }

        void Avisar(string s) { tAviso.text = s; avisoT = 2.2f; }

        void Jogar()
        {
            if (sel == 4)
            {
                if (!ITMTacasAB.BossAberto(taca)) { ITMSons.Erro(); Avisar("O BOSS SÓ APARECE COM OS OUTROS 4 EVENTOS FEITOS!"); return; }
                if (!ITMTacasAB.KartServe(taca)) { ITMSons.Erro(); Avisar("MELHORA UM KART NA GARAGEM: " + ITMGaragemTeste.NomesRaridade[ITMTacasAB.Lista[taca].raridade] + " OU MELHOR, NÍVEL LENDA"); return; }
            }
            string cena = ITMTacasAB.MapaDe(taca, sel);
            var m = ITMMapas.Lista[ITMMapas.Indice(cena)];
            if (!m.Disponivel) { ITMSons.Erro(); Avisar("ESTE MAPA AINDA NÃO FOI CRIADO NO UNITY (ITM > JOGO > 2b)"); return; }
            ITMTacasAB.EventoAtivo = taca * 10 + sel;
            var a = aoJogar; aoJogar = null;
            Destroy(gameObject);
            if (a != null) a(cena, ITMTacasAB.ModoDe(sel));
        }

        void Voltar()
        {
            ITMTacasAB.EventoAtivo = -1;
            var v = aoVoltar; aoVoltar = null;
            Destroy(gameObject);
            if (v != null) v();
        }

        void Update()
        {
            float dt = Time.unscaledDeltaTime;
            tempo += dt;
            var r = xadrez.uvRect; r.x = Mathf.Repeat(tempo * 0.3f, 2f); r.y = Mathf.Repeat(-tempo * 0.15f, 2f); xadrez.uvRect = r;
            float ent = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(tempo * 2.2f));
            pulso = Mathf.MoveTowards(pulso, 0f, dt * 3f);
            for (int e = 0; e < medalhoes.Count; e++)
            {
                var m = medalhoes[e];
                float entE = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(tempo * 2.5f - e * 0.15f));
                float alvo = e == sel ? 1.12f + Mathf.Sin(pulso * Mathf.PI) * 0.08f : 0.88f;
                float bob = e == sel ? Mathf.Sin(tempo * 2.4f) * 6f : 0f;
                m.localScale = Vector3.Lerp(m.localScale, Vector3.one * alvo * entE, 1f - Mathf.Exp(-12f * dt));
                m.anchoredPosition = new Vector2(960 + (e - 2) * 300, -(500 + bob) - (1f - entE) * 80f);
            }
            placa.localScale = Vector3.one * (0.9f + 0.1f * ent);
            bJogar.transform.localScale = Vector3.one * (1f + Mathf.Sin(tempo * 3.2f) * 0.03f) * ent;
            if (avisoT > 0f) { avisoT -= dt; tAviso.color = new Color(ITMUI.Amarelo.r, ITMUI.Amarelo.g, ITMUI.Amarelo.b, Mathf.Clamp01(avisoT * 2f)); }

            if (Input.GetKeyDown(KeyCode.RightArrow) || Input.GetKeyDown(KeyCode.D)) { ITMSons.Passar(); Escolher((sel + 1) % 5, true); }
            if (Input.GetKeyDown(KeyCode.LeftArrow) || Input.GetKeyDown(KeyCode.A)) { ITMSons.Passar(); Escolher((sel + 4) % 5, true); }
            if (Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.KeypadEnter) || Input.GetKeyDown(KeyCode.Space)) Jogar();
            else if (Input.GetKeyDown(KeyCode.Escape)) Voltar();
        }
    }
}
