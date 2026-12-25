using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // v0.9m FASE DE TESTE: ecrã novo de escolha de mapa (depois da garagem, no singleplayer).
    // Em cima o MODO DE JOGO (v0.9n: CORRIDA A-B, 3 VOLTAS, CONTRA-RELÓGIO, APANHA-FRUTA, TAÇAS), ao centro um carrossel
    // de cartões com a foto do mapa que desliza de lado, por baixo o nome com setas e uma fita de miniaturas.
    // Cada modo só mostra os mapas que lhe servem (A-B ou circuitos). JOGAR em baixo à direita.
    public class ITMEscolhaMapa : MonoBehaviour
    {
        public static bool Aberta;

        public static readonly string[] NomesModo = { "CORRIDA", "3 VOLTAS", "CONTRA-RELÓGIO", "APANHA-FRUTA", "TAÇAS" };   // v0.9u: o modo ELIMINAÇÃO saiu do jogo
        static readonly string[] DicasModo =
        {
            "todos os mapas, pela ordem da história · 4 bots",
            "os circuitos de sempre · 4 bots · caixas de poder",
            "sozinho contra o relógio e o teu fantasma · medalhas",
            "sozinho · apanha o máximo de fruta até à meta · estrelas",
            "um evento de cada modo e um BOSS no fim de cada taça",
            "descida A-B · em cada um dos 4 portões sai o último · só 2 chegam à meta",
        };
        static readonly string[] CoresModo = { "E63946", "2F6BEA", "7FE7FF", "7CC44A", "FFC93C", "FF7A1A" };
        public static bool ModoAB(int m) { return m != 1; }
        public const int NModosFree = 4;   // V2.1: CORRIDA A-B, 3 VOLTAS, CONTRA-RELÓGIO, APANHA-FRUTA (as TAÇAS são agora o MODO HISTÓRIA)
        public static int ModoEscolhido
        {
            get { return Mathf.Clamp(PlayerPrefs.GetInt("ITM_ModoMenu", 0), 0, NModosFree - 1) == 1 ? 0 : Mathf.Clamp(PlayerPrefs.GetInt("ITM_ModoMenu", 0), 0, NModosFree - 1); }   // V2.1: sem o modo TAÇAS
            set { PlayerPrefs.SetInt("ITM_ModoMenu", Mathf.Clamp(value, 0, NomesModo.Length - 1)); PlayerPrefs.Save(); }
        }
        int modo;
        List<int> idx = new List<int>();     // índices em ITMMapas.Lista dos mapas deste modo
        Text tDicaModo, tDif;
        Image icModo;
        static readonly string[] IconesModo = { "icone_modo_ab", "icone_modo_voltas", "icone_modo_relogio", "icone_modo_fruta", "icone_modo_taca", "icone_modo_ab" };
        Image pilulaCor;
        RectTransform caixaDif;

        System.Action<int> aoJogar;
        System.Action aoVoltar;
        readonly List<Canvas> escondidos = new List<Canvas>();

        class Cartao { public RectTransform rt; public Image moldura, foto, flash; public CanvasGroup cg; }
        class Mini { public RectTransform rt; public Image moldura, foto; public CanvasGroup cg; }
        readonly List<Cartao> cartoes = new List<Cartao>();
        readonly List<Mini> minis = new List<Mini>();

        RectTransform palco, carrossel, fita, faixaNome, pilulaModo, chip, jogar;
        RawImage xadrez;
        Text tNome, tDesc, tChip, tModo, tAviso, tContador;
        int sel;
        bool[] disp;
        float pos;          // posição "contínua" do carrossel (vai atrás de sel)
        float fitaX;        // deslocamento da fita de miniaturas
        float tempo, pulso, abanoModo, avisoT;
        CanvasGroup cgTudo;

        const float CX = 960f, CY = 455f, LargC = 940f, AltC = 470f, Passo = 720f;
        const float LargM = 176f, AltM = 88f, PassoM = 196f, FitaLarg = 1300f;

        static readonly Color Noite = ITMUI.Hex("12142A");
        static readonly Color NoiteClara = ITMUI.Hex("232842");

        public static void Abrir(int mapaInicial, System.Action<int> aoJogar, System.Action aoVoltar)
        {
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Escolha Mapa", 38, out cv);
            var e = cv.gameObject.AddComponent<ITMEscolhaMapa>();
            e.aoJogar = aoJogar; e.aoVoltar = aoVoltar;
            e.Montar(cv, palco, mapaInicial);
        }

        void OnDestroy()
        {
            Aberta = false;
            foreach (var c in escondidos) if (c != null) c.enabled = true;
        }

        // ------------------------------------------------------------ montagem
        void Montar(Canvas cv, RectTransform p, int inicial)
        {
            Aberta = true;
            palco = p;
            foreach (var c in FindObjectsByType<Canvas>(FindObjectsSortMode.InstanceID))
                if (c != cv && c.enabled && c.isRootCanvas) { c.enabled = false; escondidos.Add(c); }
            cgTudo = palco.gameObject.AddComponent<CanvasGroup>();

            // fundo: azul noite + xadrez de bandeira de corrida a deslizar na diagonal + clarão atrás do cartão
            var fundo = ITMUI.Novo(cv.transform, "Fundo"); ITMUI.Encher(fundo); fundo.SetAsFirstSibling();
            var fi = fundo.gameObject.AddComponent<Image>(); fi.color = Noite; fi.raycastTarget = true;
            var xr = ITMUI.Novo(fundo, "Xadrez");
            xr.anchorMin = xr.anchorMax = new Vector2(0.5f, 0.5f); xr.sizeDelta = new Vector2(3200, 3200);
            xr.localRotation = Quaternion.Euler(0, 0, 14f);
            xadrez = xr.gameObject.AddComponent<RawImage>();
            xadrez.texture = TexturaXadrez(); xadrez.color = Color.white; xadrez.raycastTarget = false;
            xadrez.uvRect = new Rect(0, 0, 3200f / 120f, 3200f / 120f);   // quadrados de 60 px
            var vr = ITMUI.Novo(fundo, "Clarao"); ITMUI.Local(vr, 0, 70, 2000, 1300);
            var vinheta = vr.gameObject.AddComponent<RawImage>(); vinheta.texture = TexturaClarao();
            vinheta.color = new Color(0.4f, 0.6f, 1f, 0.35f); vinheta.raycastTarget = false;
            // duas faixas de pintura de kart a atravessar o fundo (laranja e amarelo)
            for (int k = 0; k < 2; k++)
            {
                var fx = ITMUI.Img(fundo, "Faixa" + k, null, k == 0 ? ITMUI.Laranja : ITMUI.Amarelo);
                ITMUI.Local(fx.rectTransform, -260 + k * 70, -470, 3000, k == 0 ? 46 : 18);
                fx.rectTransform.localRotation = Quaternion.Euler(0, 0, 9f);
                fx.color = new Color(fx.color.r, fx.color.g, fx.color.b, 0.9f);
            }

            // ---- topo: voltar + modo de jogo
            var bv = ITMUI.Botao(palco, "Voltar", "Sprites/hexagono", NoiteClara, "", 0, Color.white, Voltar);
            ITMUI.PosC(bv.GetComponent<RectTransform>(), 130, 80, 170, 84);
            var iv = ITMUI.Img(bv.transform, "Icone", "Sprites/icone_voltar", Color.white); iv.preserveAspect = true;
            ITMUI.Local(iv.rectTransform, 0, 0, 56, 56);

            var lm = ITMUI.Txt(palco, "RotuloModo", "MODO DE JOGO", 26, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(lm.rectTransform, CX, 44, 500, 34);
            ITMUI.Sombra(lm, new Color(0, 0, 0, 0.5f), 2f);
            var pm = ITMUI.Img(palco, "PilulaModo", "Sprites/pilula", ITMUI.AzulEscuro);
            pilulaModo = pm.rectTransform; ITMUI.PosC(pilulaModo, CX, 106, 640, 82);
            ITMUI.Contorno(pm, new Color(1f, 1f, 1f, 0.18f), 3f);
            pilulaCor = ITMUI.Img(pilulaModo, "Cor", "Sprites/pilula", ITMUI.Vermelho);
            ITMUI.Local(pilulaCor.rectTransform, 0, -30, 300, 10);
            icModo = ITMUI.Img(pilulaModo, "IconeModo", null, Color.white); icModo.preserveAspect = true;
            ITMUI.Local(icModo.rectTransform, -205, 2, 66, 66);
            tModo = ITMUI.Txt(pilulaModo, "Modo", "", 44, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(tModo.rectTransform, 30, 0, 440, 82);
            ITMUI.Contorno(tModo, ITMUI.AzulEscuro, 3f);
            tDicaModo = ITMUI.Txt(palco, "DicaModo", "", 22, new Color(1, 1, 1, 0.8f), TextAnchor.MiddleCenter);
            ITMUI.PosC(tDicaModo.rectTransform, CX, 162, 900, 30);

            // v0.9o DIFICULDADE (só nos modos com bots: CORRIDA A-B e 3 VOLTAS; nas taças é fixa). Teclas Q / E.
            caixaDif = ITMUI.Novo(palco, "Dificuldade"); ITMUI.PosC(caixaDif, 1660, 96, 420, 110);
            var ld = ITMUI.Txt(caixaDif, "Rotulo", "DIFICULDADE", 22, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.Local(ld.rectTransform, 0, 36, 400, 30); ITMUI.Sombra(ld, new Color(0, 0, 0, 0.5f), 2f);
            var pd = ITMUI.Img(caixaDif, "Pilula", "Sprites/pilula", ITMUI.AzulEscuro);
            ITMUI.Local(pd.rectTransform, 0, -12, 380, 64); ITMUI.Contorno(pd, new Color(1, 1, 1, 0.18f), 3f);
            tDif = ITMUI.Txt(pd.transform, "T", "", 30, Color.white, TextAnchor.MiddleCenter); ITMUI.Encher(tDif.rectTransform);
            ITMUI.Contorno(tDif, ITMUI.AzulEscuro, 2f);
            for (int s2 = -1; s2 <= 1; s2 += 2)
            {
                int ss = s2;
                var b = ITMUI.Botao(pd.transform, "SetaDif" + s2, "Sprites/circulo", ITMUI.Amarelo, "", 0, Color.white, () => MudarDif(ss));
                ITMUI.Local(b.GetComponent<RectTransform>(), s2 * 160, 0, 48, 48);
                var si = ITMUI.Img(b.transform, "Seta", s2 < 0 ? "Sprites/seta_esq" : "Sprites/seta_dir", ITMUI.AzulEscuro); si.preserveAspect = true;
                ITMUI.Local(si.rectTransform, 0, 0, 28, 28);
            }
            // REMAKE: CONDIÇÕES (clima com aderência, hora do dia, espelho) — à esquerda, por baixo do botão de voltar
            tCond = new Text[3];
            string[] rotulos = { "CLIMA", "HORA", "ESPELHO" };
            for (int c = 0; c < 3; c++)
            {
                int cc = c;
                var pc = ITMUI.Img(palco, "Cond" + c, "Sprites/pilula", ITMUI.AzulEscuro);
                ITMUI.PosC(pc.rectTransform, 250, 168 + c * 54, 400, 46); ITMUI.Contorno(pc, new Color(1, 1, 1, 0.18f), 2f);   // 21/12: por baixo do botão de voltar (não tapa o modo de jogo)
                var rot = ITMUI.Txt(pc.transform, "R", rotulos[c], 18, ITMUI.Amarelo, TextAnchor.MiddleLeft);
                ITMUI.Local(rot.rectTransform, -96, 0, 140, 40);
                tCond[c] = ITMUI.Txt(pc.transform, "T", "", 22, Color.white, TextAnchor.MiddleCenter);
                ITMUI.Local(tCond[c].rectTransform, 58, 0, 200, 40); ITMUI.Contorno(tCond[c], ITMUI.AzulEscuro, 2f);
                for (int s3 = -1; s3 <= 1; s3 += 2)
                {
                    int ss3 = s3;
                    var b3 = ITMUI.Botao(pc.transform, "SetaCond" + s3, "Sprites/circulo", ITMUI.Amarelo, "", 0, Color.white, () => MudarCond(cc, ss3));
                    ITMUI.Local(b3.GetComponent<RectTransform>(), s3 < 0 ? -30 : 176, 0, 36, 36);
                    var si3 = ITMUI.Img(b3.transform, "Seta", s3 < 0 ? "Sprites/seta_esq" : "Sprites/seta_dir", ITMUI.AzulEscuro); si3.preserveAspect = true;
                    ITMUI.Local(si3.rectTransform, 0, 0, 20, 20);
                }
            }
            MostrarCond();
            for (int s = -1; s <= 1; s += 2)
            {
                int ss = s;
                var b = ITMUI.Botao(pilulaModo, "SetaModo" + s, "Sprites/circulo", ITMUI.Amarelo, "", 0, Color.white, () => MudarModo(ss));
                ITMUI.Local(b.GetComponent<RectTransform>(), s * 286, 0, 62, 62);
                var si = ITMUI.Img(b.transform, "Seta", s < 0 ? "Sprites/seta_esq" : "Sprites/seta_dir", ITMUI.AzulEscuro); si.preserveAspect = true;
                ITMUI.Local(si.rectTransform, 0, 0, 36, 36);
            }

            // ---- carrossel de cartões
            carrossel = ITMUI.Novo(palco, "Carrossel"); ITMUI.Encher(carrossel);
            var lista = ITMMapas.Lista;

            // chip no canto do cartão central (tipo de corrida: "1 VOLTA · META LÁ EM BAIXO", "3 VOLTAS"...)
            var ch = ITMUI.Img(palco, "Chip", "Sprites/pilula", ITMUI.Vermelho);
            chip = ch.rectTransform; ITMUI.PosC(chip, CX - LargC * 0.5f + 190, CY - AltC * 0.5f + 8, 340, 50);
            ITMUI.Sombra(ch, new Color(0, 0, 0, 0.4f), 3f);
            tChip = ITMUI.Txt(chip, "Texto", "", 24, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Encher(tChip.rectTransform); ITMUI.UmaLinha(tChip, 24, 14);
            tContador = ITMUI.Txt(palco, "Contador", "", 24, new Color(1, 1, 1, 0.85f), TextAnchor.MiddleRight);
            ITMUI.PosC(tContador.rectTransform, CX + LargC * 0.5f - 90, CY - AltC * 0.5f + 34, 160, 40);
            ITMUI.Contorno(tContador, new Color(0, 0, 0, 0.7f), 2f);

            // capítulo da história a que o mapa pertence
            pilCap = ITMUI.Img(palco, "Capitulo", "Sprites/pilula", ITMUI.Azul); ITMUI.PosC(pilCap.rectTransform, CX, CY + AltC * 0.5f - 28, 560, 46); ITMUI.Sombra(pilCap, new Color(0, 0, 0, 0.45f), 3f);
            tCap = ITMUI.Txt(pilCap.transform, "T", "", 26, Color.white, TextAnchor.MiddleCenter); ITMUI.Encher(tCap.rectTransform); ITMUI.UmaLinha(tCap, 26, 14); ITMUI.Contorno(tCap, ITMUI.AzulEscuro, 2f);

            // ---- nome do mapa com setas (faixa laranja em hexágono)
            var fn = ITMUI.Img(palco, "FaixaNome", "Sprites/hexagono", ITMUI.Laranja);
            faixaNome = fn.rectTransform; ITMUI.PosC(faixaNome, CX, CY + AltC * 0.5f + 52, 700, 104);
            var sb = fn.gameObject.AddComponent<Shadow>(); sb.effectColor = ITMUI.LaranjaSombra; sb.effectDistance = new Vector2(0, -8);
            tNome = ITMUI.Txt(faixaNome, "Nome", "", 54, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(tNome.rectTransform, 0, 2, 560, 90); ITMUI.UmaLinha(tNome, 54, 26);
            ITMUI.Contorno(tNome, ITMUI.AzulEscuro, 4f);
            for (int s = -1; s <= 1; s += 2)
            {
                int ss = s;
                var b = ITMUI.Botao(palco, "Seta" + s, "Sprites/hexagono", ITMUI.Amarelo, "", 0, Color.white, () => Mudar(sel + ss, true));
                ITMUI.PosC(b.GetComponent<RectTransform>(), CX + s * 440, CY + AltC * 0.5f + 52, 120, 92);
                var si = ITMUI.Img(b.transform, "Seta", s < 0 ? "Sprites/seta_esq" : "Sprites/seta_dir", ITMUI.AzulEscuro); si.preserveAspect = true;
                ITMUI.Local(si.rectTransform, 0, 0, 52, 52);
            }
            tDesc = ITMUI.Txt(palco, "Descricao", "", 26, ITMUI.AzulCeu, TextAnchor.UpperCenter);
            ITMUI.PosC(tDesc.rectTransform, CX, CY + AltC * 0.5f + 140, 1000, 40);
            ITMUI.Sombra(tDesc, new Color(0, 0, 0, 0.5f), 2f);

            // ---- fita de miniaturas (com máscara) em baixo
            var caixa = ITMUI.Img(palco, "CaixaFita", "Sprites/pilula", new Color(0.02f, 0.03f, 0.15f, 0.75f));
            ITMUI.PosC(caixa.rectTransform, 760, 990, FitaLarg + 60, 128);
            var vis = ITMUI.Novo(caixa.transform, "Janela"); ITMUI.Local(vis, 0, 0, FitaLarg, 128);
            vis.gameObject.AddComponent<RectMask2D>();
            fita = ITMUI.Novo(vis, "Fita"); ITMUI.Local(fita, 0, 0, 10, 10);

            // ---- JOGAR
            var bj = ITMUI.Botao(palco, "Jogar", "Sprites/hexagono", ITMUI.Laranja, "JOGAR", 60, ITMUI.AzulEscuro, Jogar);
            jogar = bj.GetComponent<RectTransform>(); ITMUI.PosC(jogar, 1680, 990, 400, 122);

            // v0.9o: MAPA AO CALHAS (roda pelos mapas e para num ao acaso)
            var bc = ITMUI.Botao(palco, "AoCalhas", "Sprites/hexagono", ITMUI.Azul, "AO CALHAS", 32, Color.white, () => { if (!aRodar) StartCoroutine(AoCalhas()); });
            ITMUI.PosC(bc.GetComponent<RectTransform>(), 1680, 880, 300, 76);
            ITMUI.Contorno(ITMUI.TextoDe(bc), ITMUI.AzulEscuro, 3f);

            tAviso = ITMUI.Txt(palco, "Aviso", "", 34, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(tAviso.rectTransform, CX, 186, 1000, 50);
            ITMUI.Contorno(tAviso, ITMUI.AzulEscuro, 3f);
            tAviso.color = new Color(1, 1, 1, 0);

            modo = ModoEscolhido;
            if (ITMMultijogador.Ativo) modo = 0;   // v0.9o: 2 jogadores só tem corrida A-B e 3 voltas
            Reconstruir(inicial);
            cgTudo.alpha = 0f;
        }

        // (re)faz os cartões e as miniaturas com os mapas do modo escolhido
        void Reconstruir(int mapaPreferido)
        {
            foreach (var c in cartoes) if (c.rt != null) Destroy(c.rt.gameObject);
            foreach (var n in minis) if (n.rt != null) Destroy(n.rt.gameObject);
            cartoes.Clear(); minis.Clear();
            idx = modo == 0 ? ITMMapas.Todos() : ITMMapas.DoModo(ModoAB(modo));   // 25/12: a CORRIDA junta as A-B e as 3 voltas numa só lista
            if (modo == 4) idx.RemoveAll(i => ITMTacasAB.IndiceDe(ITMMapas.Lista[i].cena) < 0);   // v0.9q: só as descidas que são taças
            var lista = ITMMapas.Lista;
            disp = new bool[idx.Count];
            for (int k = 0; k < idx.Count; k++)
            {
                disp[k] = lista[idx[k]].Disponivel;
                cartoes.Add(NovoCartao(k, lista[idx[k]]));
                minis.Add(NovaMini(k, lista[idx[k]]));
            }
            sel = Mathf.Max(0, idx.IndexOf(mapaPreferido));
            pos = sel - 1.6f;     // entrada: o carrossel chega a deslizar
            fitaX = -sel * PassoM;
            tModo.text = NomesModo[modo];
            icModo.sprite = ITMUI.Spr("Sprites/" + IconesModo[modo]);
            caixaDif.gameObject.SetActive(modo == 0 || modo == 1);
            MostrarDif();
            tDicaModo.text = DicasModo[modo];
            pilulaCor.color = ITMUI.Hex(CoresModo[modo]);
            Mudar(sel, false);
        }

        static Color CorCap(int c) { return c < 0 ? ITMUI.Hex("6A7288") : ITMUI.Hex(ITMHistoria.Plano[c].cor); }
        Text tCap; Image pilCap;

        Cartao NovoCartao(int i, ITMMapas.Mapa m)
        {
            var c = new Cartao();
            c.rt = ITMUI.Novo(carrossel, "Cartao" + i);
            ITMUI.Local(c.rt, 0, 0, LargC, AltC);
            c.rt.anchorMin = c.rt.anchorMax = new Vector2(0, 1);
            c.cg = c.rt.gameObject.AddComponent<CanvasGroup>();
            var sombra = ITMUI.Img(c.rt, "Sombra", "Sprites/painel", new Color(0, 0, 0, 0.45f));
            ITMUI.Local(sombra.rectTransform, 10, -16, LargC + 8, AltC + 8);
            c.moldura = ITMUI.Img(c.rt, "Moldura", "Sprites/painel", Color.white);
            ITMUI.Local(c.moldura.rectTransform, 0, 0, LargC + 20, AltC + 20);
            c.moldura.raycastTarget = true;
            int ii = i;
            var bt = c.moldura.gameObject.AddComponent<Button>(); bt.transition = Selectable.Transition.None;
            var nav = bt.navigation; nav.mode = Navigation.Mode.None; bt.navigation = nav;
            bt.onClick.AddListener(() => { if (ii == sel) Jogar(); else Mudar(ii, true); });
            var mask = ITMUI.Img(c.rt, "Mascara", "Sprites/painel", Color.white);
            ITMUI.Local(mask.rectTransform, 0, 0, LargC - 4, AltC - 4);
            mask.gameObject.AddComponent<Mask>().showMaskGraphic = false;
            c.foto = ITMUI.Img(mask.transform, "Foto", m.foto, Color.white);
            ITMUI.Encher(c.foto.rectTransform);
            c.flash = ITMUI.Img(mask.transform, "Flash", null, new Color(1, 1, 1, 0));
            ITMUI.Encher(c.flash.rectTransform);
            if (modo == 4)
            {
                // TAÇAS: cada mapa A-B é uma taça (5 eventos); fechada até venceres o boss da anterior
                int tc = ITMTacasAB.IndiceDe(m.cena);
                var faixa = ITMUI.Img(mask.transform, "FaixaTaca", null, new Color(0.071f, 0.078f, 0.165f, 0.78f));
                ITMUI.Local(faixa.rectTransform, 0, -AltC * 0.5f + 40, LargC, 80);
                var tt = ITMUI.Txt(faixa.transform, "T", tc >= 0 ? ITMTacasAB.Lista[tc].nome + "   <color=#FFD23F>" + ITMTacasAB.Feitos(tc) + "/5 ★</color>" : "", 38, Color.white, TextAnchor.MiddleCenter);
                ITMUI.Encher(tt.rectTransform);
                if (tc >= 0 && !ITMTacasAB.Aberta(tc))
                {
                    var tapa2 = ITMUI.Img(mask.transform, "Fechada", null, new Color(0.071f, 0.078f, 0.165f, 0.6f));
                    ITMUI.Encher(tapa2.rectTransform);
                    var cad2 = ITMUI.Img(mask.transform, "Cadeado", "Sprites/icone_cadeado", Color.white); cad2.preserveAspect = true;
                    ITMUI.Local(cad2.rectTransform, 0, 40, 120, 120);
                    var tf = ITMUI.Txt(mask.transform, "Req", "VENCE O BOSS DA TAÇA ANTERIOR", 30, ITMUI.Amarelo, TextAnchor.MiddleCenter);
                    ITMUI.Local(tf.rectTransform, 0, -40, 800, 50); ITMUI.Contorno(tf, ITMUI.AzulEscuro, 3f);
                }
            }
            if (!m.Disponivel)
            {
                var tapa = ITMUI.Img(mask.transform, "Bloqueado", null, new Color(0.071f, 0.078f, 0.165f, 0.72f));
                ITMUI.Encher(tapa.rectTransform);
                var cad = ITMUI.Img(mask.transform, "Cadeado", "Sprites/icone_cadeado", Color.white); cad.preserveAspect = true;
                ITMUI.Local(cad.rectTransform, 0, 30, 130, 130);
                var eb = ITMUI.Txt(mask.transform, "EmBreve", m.Existe ? "JOGA O MODO HISTÓRIA PARA ABRIR" : "EM BREVE", m.Existe ? 34 : 44, ITMUI.Amarelo, TextAnchor.MiddleCenter);
                ITMUI.Local(eb.rectTransform, 0, -70, 500, 60);
                ITMUI.Contorno(eb, ITMUI.AzulEscuro, 3f);
            }
            return c;
        }

        Mini NovaMini(int i, ITMMapas.Mapa m)
        {
            var n = new Mini();
            n.rt = ITMUI.Novo(fita, "Mini" + i);
            ITMUI.Local(n.rt, i * PassoM, 0, LargM, AltM);
            n.cg = n.rt.gameObject.AddComponent<CanvasGroup>();
            n.moldura = ITMUI.Img(n.rt, "Moldura", "Sprites/painel", Color.white);
            ITMUI.Local(n.moldura.rectTransform, 0, 0, LargM + 10, AltM + 10);
            n.moldura.raycastTarget = true;
            int ii = i;
            var bt = n.moldura.gameObject.AddComponent<Button>(); bt.transition = Selectable.Transition.None;
            var nav = bt.navigation; nav.mode = Navigation.Mode.None; bt.navigation = nav;
            bt.onClick.AddListener(() => { ITMSons.Clique(); Mudar(ii, true); });
            var mask = ITMUI.Img(n.rt, "Mascara", "Sprites/painel", Color.white);
            ITMUI.Local(mask.rectTransform, 0, 0, LargM - 2, AltM - 2);
            mask.gameObject.AddComponent<Mask>().showMaskGraphic = false;
            n.foto = ITMUI.Img(mask.transform, "Foto", m.foto, Color.white);
            ITMUI.Encher(n.foto.rectTransform);
            int l1, t1; var risca = ITMUI.Img(mask.transform, "Capitulo", null, CorCap(ITMMapas.Capitulo(m.cena, out l1, out t1))); ITMUI.Local(risca.rectTransform, 0, -AltM * 0.5f + 6, LargM, 12);
            if (!m.Disponivel)
            {
                var cad = ITMUI.Img(mask.transform, "Cadeado", "Sprites/icone_cadeado", Color.white); cad.preserveAspect = true;
                ITMUI.Local(cad.rectTransform, 0, 0, 44, 44);
                n.foto.color = new Color(0.35f, 0.35f, 0.45f);
            }
            return n;
        }

        static Texture2D texClarao;
        static Texture2D TexturaClarao()
        {
            if (texClarao != null) return texClarao;
            const int N = 128;
            texClarao = new Texture2D(N, N, TextureFormat.RGBA32, false);
            var px = new Color[N * N];
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N; x++)
                {
                    float dx = (x + 0.5f) / N * 2f - 1f, dy = (y + 0.5f) / N * 2f - 1f;
                    float a = Mathf.Clamp01(1f - Mathf.Sqrt(dx * dx + dy * dy));
                    px[y * N + x] = new Color(1, 1, 1, a * a);
                }
            texClarao.SetPixels(px); texClarao.wrapMode = TextureWrapMode.Clamp; texClarao.Apply();
            return texClarao;
        }

        static Texture2D texXadrez;
        static Texture2D TexturaXadrez()
        {
            if (texXadrez != null) return texXadrez;
            texXadrez = new Texture2D(2, 2, TextureFormat.RGBA32, false);
            var a = new Color(0.118f, 0.133f, 0.250f, 1f); var b = new Color(0.118f, 0.133f, 0.250f, 1f);
            texXadrez.SetPixels(new[] { a, b, b, a });
            texXadrez.filterMode = FilterMode.Point; texXadrez.wrapMode = TextureWrapMode.Repeat;
            texXadrez.Apply();
            return texXadrez;
        }

        // ------------------------------------------------------------ ações
        void Mudar(int i, bool som)
        {
            var lista = ITMMapas.Lista;
            int n = idx.Count;
            if (n == 0) return;
            i = (i % n + n) % n;
            // dá a volta: se saltar do último para o primeiro, o carrossel continua no mesmo sentido
            if (som && Mathf.Abs(i - sel) > n / 2) pos += i > sel ? n : -n;
            bool mudou = i != sel;
            sel = i;
            var m = lista[idx[sel]];
            tNome.text = m.nome;
            string d = m.descricao ?? "", extra = "";
            int k = d.IndexOf("<size=");
            if (k >= 0)
            {
                extra = System.Text.RegularExpressions.Regex.Replace(d.Substring(k), "<[^>]+>", "").Trim();
                d = d.Substring(0, k).Trim();
            }
            tDesc.text = d.Replace("\n", " ");
            tChip.text = string.IsNullOrEmpty(extra) ? "CORRIDA" : extra.ToUpper();
            tChip.transform.parent.GetComponent<Image>().color = m.ab ? ITMUI.Vermelho : ITMUI.AzulTurbo;
            int lug, tot; int cap = ITMMapas.Capitulo(m.cena, out lug, out tot);
            tCap.text = cap < 0 ? "EXTRA · " + lug + " DE " + tot : "CAPÍTULO " + (cap + 1) + " · " + ITMHistoria.Plano[cap].nome + " · " + lug + " DE " + tot;
            pilCap.color = CorCap(cap);
            tContador.text = (sel + 1) + " / " + n;
            if (som && mudou && sel < cartoes.Count)
            {
                ITMSons.Passar();
                pulso = 1f;
                cartoes[sel].flash.color = new Color(1, 1, 1, 0.55f);
            }
        }

        void MudarModo(int d)
        {
            int atualMapa = idx.Count > 0 ? idx[sel] : 0;
            if (ITMMultijogador.Ativo) return;
            do modo = (modo + d + NModosFree) % NModosFree; while (modo == 1);
            ModoEscolhido = modo;
            abanoModo = 0.6f;
            ITMSons.Passar();
            Reconstruir(atualMapa);
        }

        Text[] tCond;
        void MudarCond(int c, int d)
        {
            if (c == 0) ITMCondicoes.Escolhido = (ITMCondicoes.Clima)(((int)ITMCondicoes.Escolhido + d + ITMCondicoes.NomesClima.Length) % ITMCondicoes.NomesClima.Length);
            else if (c == 1) ITMCondicoes.HoraEscolhida = (ITMCondicoes.Hora)(((int)ITMCondicoes.HoraEscolhida + d + ITMCondicoes.NomesHora.Length) % ITMCondicoes.NomesHora.Length);
            else ITMCondicoes.EspelhoEscolhido = !ITMCondicoes.EspelhoEscolhido;
            ITMSons.Passar();
            MostrarCond();
        }
        void MostrarCond()
        {
            if (tCond == null) return;
            tCond[0].text = ITMCondicoes.NomesClima[(int)ITMCondicoes.Escolhido];
            tCond[1].text = ITMCondicoes.NomesHora[(int)ITMCondicoes.HoraEscolhida];
            tCond[2].text = ITMCondicoes.EspelhoEscolhido ? "<color=#FFD23F>LIGADO</color>" : "DESLIGADO";
        }

        static readonly string[] CoresDif = { "7CC44A", "FFD23F", "FF8A2B", "E63946" };
        void MudarDif(int d)
        {
            ITMTacasAB.EventoAtivo = -1;
            ITMDificuldade.Atual = Mathf.Clamp(ITMDificuldade.Atual + d, 0, ITMDificuldade.Nomes.Length - 1);
            ITMSons.Passar();
            MostrarDif();
            caixaDif.localScale = Vector3.one * 1.12f;
        }
        void MostrarDif()
        {
            int d = ITMDificuldade.Atual;
            tDif.text = "<color=#" + CoresDif[d] + ">" + ITMDificuldade.Nomes[d] + "</color>";
        }

        void Avisar(string s) { tAviso.text = s; avisoT = 1.8f; }

        bool aRodar;
        System.Collections.IEnumerator AoCalhas()
        {
            int n = idx.Count;
            if (n < 2) yield break;
            aRodar = true;
            var lista = new List<int>();
            for (int i = 0; i < n; i++) if (i != sel && ITMMapas.Lista[idx[i]].Disponivel && (modo != 4 || ITMTacasAB.Aberta(ITMTacasAB.IndiceDe(ITMMapas.Lista[idx[i]].cena)))) lista.Add(i);
            if (lista.Count == 0) { aRodar = false; yield break; }
            int alvo = lista[Random.Range(0, lista.Count)];
            int passos = n * 2 + ((alvo - sel + n) % n);   // duas voltas e para no escolhido
            for (int k = 1; k <= passos; k++)
            {
                Mudar(sel + 1, true);
                yield return new WaitForSecondsRealtime(Mathf.Lerp(0.04f, 0.22f, k / (float)passos));
            }
            ITMSons.Fanfarra();
            Avisar("AO CALHAS: " + ITMMapas.Lista[idx[sel]].nome);
            aRodar = false;
        }

        void Jogar()
        {
            if (idx.Count == 0) return;
            var m = ITMMapas.Lista[idx[sel]];
            if (modo == 4 && !ITMTacasAB.Aberta(ITMTacasAB.IndiceDe(m.cena)))
            {
                ITMSons.Erro(); Avisar("ESTA TAÇA AINDA ESTÁ FECHADA!"); pulso = -1f; return;
            }
            if (!m.Disponivel)
            {
                ITMSons.Erro();
                Avisar(m.emBreve ? "ESTE MAPA AINDA NÃO ESTÁ PRONTO!" : "ESTE MAPA NÃO ESTÁ NAS BUILD SETTINGS");
                pulso = -1f;
                return;
            }
            var a = aoJogar; aoJogar = null;
            if (a != null) a(idx[sel]);
            if (!ITMCarregamento.AMudar) Destroy(gameObject);   // a ir para a corrida: fica à vista até a cena mudar
        }

        void Voltar()
        {
            var v = aoVoltar; aoVoltar = null; ITMCortina.Fazer(() => { Destroy(gameObject); if (v != null) v(); });
        }

        // ------------------------------------------------------------ animação
        void Update()
        {
            float dt = Time.unscaledDeltaTime;
            tempo += dt;
            cgTudo.alpha = Mathf.MoveTowards(cgTudo.alpha, 1f, dt * 4f);
            float ent = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(tempo * 2.2f));   // 0 → 1 na entrada

            var r = xadrez.uvRect; r.x = Mathf.Repeat(tempo * 0.35f, 2f); r.y = Mathf.Repeat(tempo * 0.18f, 2f); xadrez.uvRect = r;

            int n = cartoes.Count;
            pos = Mathf.Lerp(pos, sel, 1f - Mathf.Exp(-9f * dt));
            if (Mathf.Abs(pos - sel) < 0.0005f) pos = sel;

            // cartões: o do meio inteiro, os vizinhos mais pequenos, inclinados e escurecidos
            var ordem = new List<KeyValuePair<float, Cartao>>();
            for (int i = 0; i < n; i++)
            {
                float off = i - pos;
                if (off > n * 0.5f) off -= n; else if (off < -n * 0.5f) off += n;
                float a = Mathf.Abs(off);
                var c = cartoes[i];
                bool ver = a < 2.3f;
                if (c.rt.gameObject.activeSelf != ver) c.rt.gameObject.SetActive(ver);
                if (!ver) continue;
                float esc = Mathf.Lerp(1f, 0.6f, Mathf.Clamp01(a)) - Mathf.Clamp01(a - 1f) * 0.12f;
                float x = CX + Mathf.Sign(off) * (Mathf.Min(a, 1f) * Passo + Mathf.Max(0f, a - 1f) * 360f);
                float y = -(CY + Mathf.Clamp01(a) * 40f) - (1f - ent) * 60f;
                c.rt.anchoredPosition = new Vector2(x, y);
                float bob = i == sel ? Mathf.Sin(tempo * 1.6f) * 0.006f : 0f;
                float p = i == sel ? Mathf.Max(0f, pulso) * 0.05f : 0f;
                c.rt.localScale = Vector3.one * (esc * (0.92f + 0.08f * ent) + bob + p);
                c.rt.localRotation = Quaternion.Euler(0, 0, -off * 4f);
                c.cg.alpha = Mathf.Lerp(1f, 0.35f, Mathf.Clamp01(a - 0.1f)) * Mathf.Clamp01(2.3f - a);
                c.foto.color = disp[i] ? Color.Lerp(Color.white, new Color(0.45f, 0.5f, 0.75f), Mathf.Clamp01(a)) : new Color(0.35f, 0.35f, 0.45f);
                c.moldura.color = i == sel ? Color.Lerp(ITMUI.Amarelo, Color.white, 0.5f + 0.5f * Mathf.Sin(tempo * 5f)) * 1f : new Color(0.75f, 0.8f, 1f);
                if (c.flash.color.a > 0f) c.flash.color = new Color(1, 1, 1, Mathf.MoveTowards(c.flash.color.a, 0f, dt * 2.2f));
                ordem.Add(new KeyValuePair<float, Cartao>(a, c));
            }
            ordem.Sort((u, v) => v.Key.CompareTo(u.Key));
            for (int k = 0; k < ordem.Count; k++) ordem[k].Value.rt.SetSiblingIndex(k);

            // nome e chip "saltam" ao trocar; JOGAR respira
            pulso = Mathf.MoveTowards(pulso, 0f, dt * 3.5f);
            float pn = pulso > 0f ? Mathf.Sin(pulso * Mathf.PI) * 0.12f : 0f;
            faixaNome.localScale = Vector3.one * (1f + pn) * ent;
            float tr = pulso < 0f ? Mathf.Sin(tempo * 60f) * 10f * -pulso : 0f;   // abana quando o mapa está fechado
            faixaNome.anchoredPosition = new Vector2(CX + tr, -(CY + AltC * 0.5f + 52));
            chip.localScale = Vector3.one * (1f + pn * 0.8f) * ent;
            chip.localRotation = Quaternion.Euler(0, 0, 3f);
            jogar.localScale = Vector3.one * (1f + Mathf.Sin(tempo * 3.2f) * 0.03f) * ent;

            abanoModo = Mathf.MoveTowards(abanoModo, 0f, dt * 2.5f);
            pilulaModo.anchoredPosition = new Vector2(CX + Mathf.Sin(tempo * 45f) * 12f * abanoModo, -106f + (1f - ent) * 140f);

            // fita de miniaturas: segue a seleção; a escolhida cresce com moldura amarela
            float alvoX = -sel * PassoM, total = (n - 1) * PassoM, borda = FitaLarg * 0.5f - LargM * 0.5f - 14f;
            alvoX = total <= 2f * borda ? -total * 0.5f : Mathf.Clamp(alvoX, borda - total, -borda);
            fitaX = Mathf.Lerp(fitaX, alvoX, 1f - Mathf.Exp(-10f * dt));
            fita.anchoredPosition = new Vector2(fitaX, -(1f - ent) * 160f);
            for (int i = 0; i < minis.Count; i++)
            {
                var mi = minis[i];
                bool e = i == sel;
                float alvo = e ? 1.16f : 0.92f;
                mi.rt.localScale = Vector3.Lerp(mi.rt.localScale, Vector3.one * alvo, 1f - Mathf.Exp(-14f * dt));
                mi.moldura.color = e ? ITMUI.Amarelo : new Color(1f, 1f, 1f, 0.25f);
                mi.cg.alpha = e ? 1f : 0.7f;
            }

            if (avisoT > 0f) { avisoT -= dt; tAviso.color = new Color(ITMUI.Amarelo.r, ITMUI.Amarelo.g, ITMUI.Amarelo.b, Mathf.Clamp01(avisoT * 2f)); }

            // teclado
            if (Input.GetKeyDown(KeyCode.RightArrow) || Input.GetKeyDown(KeyCode.D)) Mudar(sel + 1, true);
            if (Input.GetKeyDown(KeyCode.LeftArrow) || Input.GetKeyDown(KeyCode.A)) Mudar(sel - 1, true);
            if ((modo == 0 || modo == 1) && Input.GetKeyDown(KeyCode.Q)) MudarDif(-1);
            if ((modo == 0 || modo == 1) && Input.GetKeyDown(KeyCode.E)) MudarDif(1);
            if (caixaDif != null) caixaDif.localScale = Vector3.Lerp(caixaDif.localScale, Vector3.one, 1f - Mathf.Exp(-12f * dt));
            if (Input.GetKeyDown(KeyCode.UpArrow) || Input.GetKeyDown(KeyCode.W)) MudarModo(-1);
            if (Input.GetKeyDown(KeyCode.DownArrow) || Input.GetKeyDown(KeyCode.S)) MudarModo(1);
            if (Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.KeypadEnter) || Input.GetKeyDown(KeyCode.Space)) Jogar();
            else if (Input.GetKeyDown(KeyCode.Escape)) Voltar();
        }

    }
}
