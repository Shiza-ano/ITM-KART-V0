using System.Collections.Generic;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace ITMJogo
{
    // ECRÃS DO MODO HISTÓRIA: a escolha HISTÓRIA / FREE PLAY e, desde 23/12/2026, UM só ecrã por capítulo (o mapa com a estrada,
    // o marcador das equipas e o painel do mapa escolhido). Os dados estão em ITMHistoria; as falas em ITMHistoriaCenas.
    public class ITMHistoriaUI : MonoBehaviour
    {
        static System.Action freePlay;
        RectTransform palco;
        int b, p, e;
        bool emPista, naEscolha;
        Text tAviso; float avisoT;
        readonly List<RectTransform> pulsar = new List<RectTransform>();

        // V2.1j: o JOGAR do menu abre SEMPRE o mundo; só o botão MODOS do fim da corrida volta à pista e o CONCLUIR à
        // garagem do bioma que se estava a jogar
        public static bool AbrirNaPista, AbrirGaragemAoEntrar, AbrirNoMundo;

        public static void Abrir(System.Action aoFreePlay)
        {
            freePlay = aoFreePlay;
            var ui = Criar();
            int fb = ITMHistoria.FocoBioma, fp = ITMHistoria.FocoPista;
            bool naPista = AbrirNaPista, naGaragem = AbrirGaragemAoEntrar, noMundo = AbrirNoMundo;
            AbrirNaPista = AbrirGaragemAoEntrar = AbrirNoMundo = false;
            bool valido = fb >= 0 && fp >= 0 && ITMHistoria.PistaAberta(fb, fp);
            if (valido && naGaragem) { ui.b = fb; ui.p = fp; ui.e = -1; ui.AbrirGaragem(true); }
            else if (valido && naPista) ui.MostrarMapa(fb, fp, -1);
            else if (noMundo) ui.MostrarProximo();
            else ui.MostrarEscolha();   // V2.1l: o JOGAR abre primeiro a escolha HISTÓRIA / FREE PLAY
        }

        static ITMHistoriaUI Criar()
        {
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Historia", 20, out cv);
            var ui = cv.gameObject.AddComponent<ITMHistoriaUI>();
            ui.palco = palco;
            atual = ui;
            return ui;
        }

        // V2.1j: depois de um comando de admin (abrir tudo / zerar) o ecrã aberto volta a desenhar-se
        static ITMHistoriaUI atual;
        public static void Refrescar()
        {
            if (atual == null || atual.palco == null) return;
            if (atual.naEscolha) atual.MostrarEscolha();
            else if (ITMHistoria.BiomaAberto(atual.b)) atual.MostrarMapa(atual.b, atual.p, atual.e);
            else atual.MostrarProximo();
        }

        void Limpar()
        {
            pulsar.Clear(); zonas.Clear(); zonasAcao.Clear();
            for (int i = palco.childCount - 1; i >= 0; i--) Destroy(palco.GetChild(i).gameObject);
            var cv = palco.parent;
            for (int i = cv.childCount - 1; i >= 0; i--) { var c = cv.GetChild(i); if (c != palco) Destroy(c.gameObject); }
        }

        void Avisar(string s) { if (tAviso == null) return; tAviso.text = s; avisoT = 2.6f; }

        void Aviso()
        {
            tAviso = ITMUI.Txt(palco, "Aviso", "", 40, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(tAviso.rectTransform, 960, 760, 1500, 120); ITMUI.Contorno(tAviso, ITMUI.AzulEscuro, 4f);
            tAviso.color = new Color(1, 1, 1, 0); tAviso.raycastTarget = false;
        }

        static Button Botao(Transform pai, string nome, Color cor, string texto, int tam, Color corTexto, float cx, float cy, float w, float h, System.Action acao)
        {
            var bt = ITMUI.Botao(pai, nome, "Sprites/painel", cor, texto, tam, corTexto, acao);
            ITMUI.PosC((RectTransform)bt.transform, cx, cy, w, h);
            var im = bt.GetComponent<Image>();
            ITMUI.Contorno(im, ITMUI.AzulEscuro, 4f); ITMUI.Sombra(im, new Color(0, 0, 0.1f, 0.5f), 6f);
            var t = ITMUI.TextoDe(bt);
            if (t != null)
            {
                // V2.1g: texto escuro sem contorno (contorno azul-escuro em letras azul-escuras borrava as letras todas)
                if (corTexto.grayscale > 0.5f) ITMUI.Contorno(t, ITMUI.AzulEscuro, 3f);
                ITMUI.UmaLinha(t, tam, 14);
                t.rectTransform.offsetMin = new Vector2(12, 6); t.rectTransform.offsetMax = new Vector2(-12, -6);
            }
            return bt;
        }

        // ================================================================== 0. ESCOLHA: HISTÓRIA ou FREE PLAY
        // V2.1m (o Augusto: "tá muito ruim"): refeito ao estilo dos episódios do Angry Birds Go — dois cartões grandes e
        // limpos, cada um com a faixa do nome por cima, UMA imagem grande (os biomas em leque / a foto de um mapa), uma
        // frase, uma pílula de progresso e o botão JOGAR dentro do cartão. Sem linhas apertadas e sem pulsar.
        void MostrarEscolha()
        {
            emPista = false; naEscolha = true;
            Limpar();
            ITMEstiloUI.Fundo(palco.parent, ITMUI.Amarelo);
            ITMEstiloUI.Titulo(palco, "COMO QUERES JOGAR?", 960, 64, 64);
            var j = ITMUI.Txt(palco, "Joias", ITMGemas.Joias + " JOIAS   ·   " + ITMLoja.Moedas.ToString("#,0").Replace(",", " ") + " MOEDAS", 28, ITMUI.LaranjaClaro, TextAnchor.MiddleCenter);
            ITMUI.PosC(j.rectTransform, 960, 122, 900, 36); ITMUI.Contorno(j, ITMUI.AzulEscuro, 3f);

            int total = ITMHistoria.EstrelasMaxTotal, mapas = 0, nm = 0;
            foreach (var m in ITMMapas.Lista) if (m.Existe) { nm++; if (m.Disponivel) mapas++; }
            System.Action irFree = () =>
            {
                ITMSons.Clique();
                var a = freePlay; ITMCortina.Fazer(() => { Destroy(palco.parent.gameObject); if (a != null) a(); });
            };
            Cartao(530, "MODO HISTÓRIA", "Team Dino contra Team Magma: " + ITMHistoria.Biomas.Length + " capítulos, " + ITMHistoria.MapasTotal + " mapas\nganha personagens, karts e joias",
                   "★ " + ITMHistoria.EstrelasTotal() + " / " + total + "    ·    PERSONAGENS " + ITMSkins.Tens + " / " + ITMSkins.Ativos,
                   ITMUI.Azul, true, () => { ITMSons.Clique(); MostrarProximo(); });
            Cartao(1390, "FREE PLAY", "qualquer mapa, modo e kart que já abriste\n(também a 2 jogadores)",
                   "MAPAS ABERTOS " + mapas + " / " + nm, ITMUI.Laranja, false, irFree);

            Botao(palco, "Voltar", ITMUI.Laranja, ITMGalpao.Origem ? "◀ GALPÃO" : "◀ MENU", 34, ITMUI.AzulEscuro, 170, 1010, 240, 90, ITMGalpao.VoltarOuMenu);
            Botao(palco, "Missoes", ITMUI.LaranjaClaro, "MISSÕES  " + ITMMissoes.FeitasTotal() + "/" + ITMMissoes.MaxTotal, 28, ITMUI.AzulEscuro, 1340, 1010, 340, 84, ITMMissoes.Abrir);
            // V2.2: modo online com amigos (2 a 5 jogadores)
            Botao(palco, "Online", ITMUI.Hex("B040FF"), "JOGAR COM AMIGOS (ONLINE)", 30, Color.white, 735, 1010, 560, 84, ITMOnlineUI.AbrirMenu);
            Botao(palco, "Evento", ITMUI.AzulTurbo, ITMEventoSemana.Feito ? "EVENTO · FEITO" : "EVENTO DA SEMANA", 28, Color.white, 1720, 1010, 340, 84, ITMEventoSemana.AbrirJanela);
            Aviso();
        }

        // bioma mais avançado que já está aberto (é o que aparece em destaque no cartão)
        static int BiomaAtual() { int r = 0; for (int i = 0; i < ITMHistoria.Biomas.Length; i++) if (ITMHistoria.BiomaAberto(i)) r = i; return r; }

        void Cartao(float cx, string titulo, string frase, string info, Color cor, bool historia, System.Action acao)
        {
            const float W = 760, H = 720;
            var raiz = ITMUI.Novo(palco, "Cartao" + titulo); ITMUI.PosC(raiz, cx, 560, W, H);
            var sombra = ITMUI.Img(raiz, "Sombra", "Sprites/painel", new Color(0, 0, 0, 0.45f)); ITMUI.Local(sombra.rectTransform, 12, -16, W, H);
            var mold = ITMUI.Img(raiz, "Moldura", "Sprites/painel", cor); ITMUI.Local(mold.rectTransform, 0, 0, W, H); ITMUI.Contorno(mold, ITMUI.AzulEscuro, 6f);
            // camada de clique do cartão inteiro (fica por baixo do botão JOGAR)
            var clique = ITMUI.Img(raiz, "Clique", null, new Color(1, 1, 1, 0)); ITMUI.Local(clique.rectTransform, 0, 0, W, H); clique.raycastTarget = true;
            var bt = clique.gameObject.AddComponent<Button>(); bt.transition = Selectable.Transition.None; bt.targetGraphic = clique;
            Zona(clique.rectTransform, acao); var z = zonasAcao[zonasAcao.Count - 1];
            bt.onClick.AddListener(() => z());

            // imagem grande
            var mask = ITMUI.Img(raiz, "Mascara", "Sprites/painel", Color.white); ITMUI.Local(mask.rectTransform, 0, 128, W - 40, 392);
            mask.gameObject.AddComponent<Mask>().showMaskGraphic = false; mask.raycastTarget = false;
            if (historia)
            {
                int cur = BiomaAtual();
                var fundo = ITMUI.Img(mask.transform, "Fundo", null, Color.Lerp(ITMUI.Hex(ITMHistoria.Biomas[cur].cor), ITMUI.AzulEscuro, 0.55f)); ITMUI.Encher(fundo.rectTransform); fundo.raycastTarget = false;
                // os biomas em leque, como as cartas dos episódios: o atual ao centro e maior
                int k0 = Mathf.Clamp(cur - 1, 0, ITMHistoria.Biomas.Length - 3);
                for (int pass = 0; pass < 2; pass++)
                    for (int k = k0; k < k0 + 3; k++)
                    {
                        bool foco = k == cur;
                        if ((pass == 1) != foco) continue;   // o do centro desenha-se por último (por cima)
                        float dx = (k - cur) * 210f, rot = (cur - k) * 9f;
                        float w = foco ? 210 : 168, h = w * 2.08f;
                        var a = ITMUI.Img(mask.transform, "Arte" + k, ITMHistoria.Arte(k), ITMHistoria.BiomaAberto(k) ? Color.white : new Color(0.32f, 0.32f, 0.42f));
                        a.preserveAspect = false; a.raycastTarget = false;
                        ITMUI.Local(a.rectTransform, dx, foco ? -70 : -90, w, h); a.rectTransform.localRotation = Quaternion.Euler(0, 0, rot);
                        ITMUI.Contorno(a, Color.white, foco ? 5f : 3f);
                        var sb = ITMUI.Img(a.transform, "S", ITMHistoria.Simbolo(k), Color.white); sb.preserveAspect = true; sb.raycastTarget = false;
                        ITMUI.Local(sb.rectTransform, 0, h * 0.5f - (foco ? 120 : 100), foco ? 110 : 84, foco ? 110 : 84);
                    }
                var nb = ITMUI.Txt(mask.transform, "Bioma", (cur + 1) + ". " + ITMHistoria.Biomas[cur].nome, 30, Color.white, TextAnchor.MiddleCenter);
                ITMUI.Local(nb.rectTransform, 0, -168, 700, 44); ITMUI.Contorno(nb, ITMUI.AzulEscuro, 4f); nb.raycastTarget = false;
            }
            else
            {
                var fundo = ITMUI.Img(mask.transform, "Fundo", null, ITMUI.Hex("123a1a")); ITMUI.Encher(fundo.rectTransform); fundo.raycastTarget = false;
                var lista = ITMMapas.Lista; int fi = -1;   // o último mapa jogado (se estiver aberto), senão o 1.º aberto
                int ult = ITMMapas.Indice(PlayerPrefs.GetString("ITM_Mapa", ""));
                if (ult >= 0 && lista[ult].Disponivel && !string.IsNullOrEmpty(lista[ult].foto)) fi = ult;
                for (int q = 0; q < lista.Length && fi < 0; q++) if (lista[q].Disponivel && !string.IsNullOrEmpty(lista[q].foto)) fi = q;
                if (fi >= 0)
                {
                    var foto = lista[fi];
                    var ft = ITMUI.Img(mask.transform, "Foto", foto.foto, Color.white); ft.preserveAspect = false; ft.raycastTarget = false;
                    ITMUI.Local(ft.rectTransform, 0, 0, 784, 392);   // as fotos são 2:1
                    var nm = ITMUI.Txt(mask.transform, "Mapa", foto.nome, 30, Color.white, TextAnchor.MiddleCenter);
                    ITMUI.Local(nm.rectTransform, 0, -168, 700, 44); ITMUI.Contorno(nm, ITMUI.AzulEscuro, 4f); nm.raycastTarget = false;
                }
            }
            // faixa com o nome, por cima da borda do cartão
            var faixa = ITMUI.Img(raiz, "Faixa", "Sprites/pilula", Color.white); ITMUI.Local(faixa.rectTransform, 0, H * 0.5f, 600, 104);
            ITMUI.Contorno(faixa, ITMUI.AzulEscuro, 5f); ITMUI.Sombra(faixa, new Color(0, 0, 0.1f, 0.5f), 6f); faixa.raycastTarget = false;
            var tt = ITMUI.Txt(faixa.transform, "T", titulo, 58, cor, TextAnchor.MiddleCenter); ITMUI.Encher(tt.rectTransform);
            tt.rectTransform.offsetMin = new Vector2(24, 8); tt.rectTransform.offsetMax = new Vector2(-24, -8); ITMUI.UmaLinha(tt, 58, 24);
            ITMUI.Contorno(tt, ITMUI.AzulEscuro, 3f); tt.raycastTarget = false;
            // frase
            var fr = ITMUI.Txt(raiz, "F", frase, 30, Color.white, TextAnchor.MiddleCenter); ITMUI.Local(fr.rectTransform, 0, -112, W - 60, 80);
            ITMUI.Contorno(fr, ITMUI.AzulEscuro, 3f); fr.raycastTarget = false;
            // pílula de progresso
            var pil = ITMUI.Img(raiz, "Progresso", "Sprites/pilula", new Color(0.071f, 0.078f, 0.165f, 0.75f)); ITMUI.Local(pil.rectTransform, 0, -192, 620, 56); pil.raycastTarget = false;
            var inf = ITMUI.Txt(pil.transform, "I", info, 26, ITMUI.Amarelo, TextAnchor.MiddleCenter); ITMUI.Encher(inf.rectTransform);
            inf.rectTransform.offsetMin = new Vector2(20, 4); inf.rectTransform.offsetMax = new Vector2(-20, -4); ITMUI.UmaLinha(inf, 26, 14); inf.raycastTarget = false;
            // botão JOGAR dentro do cartão
            var jogar = ITMUI.Botao(raiz, "Jogar", "Sprites/painel", ITMUI.Amarelo, "JOGAR ▶", 52, ITMUI.AzulEscuro, () => z());
            ITMUI.Local((RectTransform)jogar.transform, 0, -284, 420, 100);
            var ij = jogar.GetComponent<Image>(); ITMUI.Contorno(ij, ITMUI.AzulEscuro, 5f); ITMUI.Sombra(ij, new Color(0, 0, 0.1f, 0.5f), 6f);
            var tj = ITMUI.TextoDe(jogar); if (tj != null) ITMUI.UmaLinha(tj, 52, 20);
        }

        // ================================================================== 1. O MAPA DO CAPÍTULO (23/12/2026)
        // UM só ecrã (substitui o "Volta ao Mundo" e o ecrã da pista): em cima os capítulos e o marcador TEAM DINO × TEAM MAGMA,
        // ao meio a estrada com os mapas do capítulo e à direita o que há para fazer no mapa escolhido.
        // V2.1i: zonas clicáveis verificadas também à mão no Update (plano B se algum gráfico apanhar o rato)
        readonly List<RectTransform> zonas = new List<RectTransform>();
        readonly List<System.Action> zonasAcao = new List<System.Action>();
        int frameZona = -1;
        void Zona(RectTransform rt, System.Action a) { zonas.Add(rt); zonasAcao.Add(() => { if (frameZona == Time.frameCount) return; frameZona = Time.frameCount; a(); }); }
        void Clicavel(Image im, System.Action a)
        {
            im.raycastTarget = true;
            var bt = im.gameObject.AddComponent<Button>(); bt.transition = Selectable.Transition.None; bt.targetGraphic = im;
            Zona(im.rectTransform, a); var z = zonasAcao[zonasAcao.Count - 1];
            bt.onClick.AddListener(() => z());
        }

        static readonly Color Noite = new Color(0.039f, 0.075f, 0.22f, 0.94f), Cinza = new Color(0.30f, 0.30f, 0.36f);
        static Color CorEquipa(bool dino) { return ITMUI.Hex(dino ? "2F7BFF" : "FF6A1A"); }
        static bool NaDino(int bb, int pp) { return ITMHistoria.PistaFeita(bb, pp) || ITMEquipas.Casa(ITMHistoria.Rival(bb, pp)) == 1; }
        static string FotoDe(string cena) { int m = ITMMapas.Indice(cena); return m >= 0 ? ITMMapas.Lista[m].foto : null; }
        static string Est(int n, int max)
        {
            string t = ""; for (int k = 0; k < max; k++) t += k < n ? "<color=#FFD23F>★</color>" : "<color=#5A6CA8>★</color>"; return t;
        }
        Text T(Transform pai, string s, int tam, Color c, TextAnchor al, float x, float y, float w, float h, float cont = 3f)
        {
            var t = ITMUI.Txt(pai, "T", s, tam, c, al); ITMUI.Local(t.rectTransform, x, y, w, h);
            if (cont > 0f) ITMUI.Contorno(t, ITMUI.AzulEscuro, cont); t.raycastTarget = false; return t;
        }

        // abre no mapa por fazer mais adiantado
        void MostrarProximo()
        {
            int bb, pp; ITMHistoria.Proxima(out bb, out pp); MostrarMapa(bb, pp, -1);
        }

        void MostrarMapa(int bb, int pp, int ee)
        {
            emPista = true; naEscolha = false;
            b = Mathf.Clamp(bb, 0, ITMHistoria.Biomas.Length - 1); p = Mathf.Clamp(pp, 0, ITMHistoria.NPistas(b) - 1);
            ITMHistoria.FocoBioma = b; ITMHistoria.FocoPista = p;
            if (ee < 0 || !ITMHistoria.TemEvento(b, p, ee))   // a 1.ª coisa por fazer fica escolhida
            {
                int d = ITMHistoria.Desafio(b, p); bool duelo = ITMHistoria.DesbloqueioAberto(b, p) && !ITMHistoria.PistaFeita(b, p);
                ee = duelo ? ITMHistoria.EventoDesbloqueio : ITMHistoria.Estrelas(b, p, 0) == 0 || ITMHistoria.Estrelas(b, p, d) >= 3 ? 0 : d;
            }
            e = ee;
            Limpar();
            var bi = ITMHistoria.Biomas[b];

            // fundo próprio de cada capítulo
            var cv = palco.parent;
            var fundo = ITMUI.Img(cv, "Fundo", ITMHistoria.Fundo(b), Color.white); ITMUI.Encher(fundo.rectTransform); fundo.rectTransform.SetAsFirstSibling();
            fundo.preserveAspect = false; fundo.raycastTarget = false;
            var arf = fundo.gameObject.AddComponent<AspectRatioFitter>(); arf.aspectMode = AspectRatioFitter.AspectMode.EnvelopeParent; arf.aspectRatio = 16f / 9f;
            var escuro = ITMUI.Img(cv, "Escuro", null, new Color(0.02f, 0.05f, 0.2f, 0.34f)); ITMUI.Encher(escuro.rectTransform); escuro.rectTransform.SetSiblingIndex(1); escuro.raycastTarget = false;

            for (int i = 0; i < ITMHistoria.Biomas.Length; i++) Capitulo(i);
            var mo = ITMUI.Img(palco, "Moeda", "Sprites/moeda", Color.white); mo.preserveAspect = true; ITMUI.PosC(mo.rectTransform, 1548, 80, 46, 46);
            var tm = ITMUI.Txt(palco, "Moedas", ITMLoja.Moedas.ToString("#,0").Replace(",", " "), 32, Color.white, TextAnchor.MiddleLeft); ITMUI.PosC(tm.rectTransform, 1676, 80, 200, 44); ITMUI.Contorno(tm, ITMUI.AzulEscuro, 3f); ITMUI.UmaLinha(tm, 32, 16);
            var jo = ITMUI.Img(palco, "Joia", "Sprites/joia", Color.white); jo.preserveAspect = true; ITMUI.PosC(jo.rectTransform, 1802, 80, 42, 42);
            var tj = ITMUI.Txt(palco, "Joias", ITMGemas.Joias.ToString(), 32, Color.white, TextAnchor.MiddleLeft); ITMUI.PosC(tj.rectTransform, 1868, 80, 80, 44); ITMUI.Contorno(tj, ITMUI.AzulEscuro, 3f); ITMUI.UmaLinha(tj, 32, 14);

            Marcador();
            Estrada();
            for (int q = 0; q < ITMHistoria.NPistas(b); q++) No(q);
            PainelMapa();

            // rodapé
            Botao(palco, "Voltar", ITMUI.Laranja, ITMGalpao.Origem ? "◀ GALPÃO" : "◀ VOLTAR", 30, ITMUI.AzulEscuro, 140, 1010, 220, 80, Sair);
            var tc = ITMUI.Txt(palco, "Cap", "CAPÍTULO " + (b + 1) + " · " + bi.nome + "   <color=#FFD23F>" + ITMHistoria.EstrelasBioma(b) + " / " + ITMHistoria.EstrelasMax(b) + " ★</color>", 32, Color.white, TextAnchor.MiddleLeft);
            ITMUI.PosC(tc.rectTransform, 640, 990, 740, 42); ITMUI.Contorno(tc, ITMUI.AzulEscuro, 3f); ITMUI.UmaLinha(tc, 32, 18);
            string ks = "";
            foreach (var id in bi.karts) { int k = ITMGaragemTeste.IndiceKart(id); if (k >= 0) ks += (ks.Length > 0 ? "  ·  " : "") + (ITMHistoria.Tem(id) ? "<color=#7CFFA0>" : "<color=#AAB6E0>") + ITMGaragemTeste.NomeKart(k) + "</color>"; }
            var tk = ITMUI.Txt(palco, "Karts", "Karts: " + ks, 24, Color.white, TextAnchor.MiddleLeft);
            ITMUI.PosC(tk.rectTransform, 640, 1032, 740, 34); ITMUI.Contorno(tk, ITMUI.AzulEscuro, 2f); ITMUI.UmaLinha(tk, 24, 14);
            Botao(palco, "Cenas", ITMUI.Azul, "VER HISTÓRIA", 24, Color.white, 1120, 1010, 200, 66, () => { ITMSons.Clique(); if (ITMHistoria.BiomaAberto(b)) ITMHistoriaCenas.Mostrar(b, 0, ITMHistoria.BiomaFeito(b) ? (System.Action)(() => ITMHistoriaCenas.Mostrar(b, 2, null)) : null); else ITMSons.Erro(); });
            Botao(palco, "FreePlay", ITMUI.Azul, "CORRIDA LIVRE", 24, Color.white, 1360, 1010, 230, 66, () => { ITMSons.Clique(); var a = freePlay; ITMCortina.Fazer(() => { Destroy(palco.parent.gameObject); if (a != null) a(); }); });
            Aviso();
            ITMHistoriaCenas.Pendentes(() => MostrarProximo());   // cenas do início e do fim dos capítulos (uma vez cada)
        }

        void Sair() { ITMSons.Clique(); if (ITMGalpao.Origem) ITMGalpao.Comecar(); else MostrarEscolha(); }

        void Capitulo(int i)
        {
            var bi = ITMHistoria.Biomas[i]; bool ab = ITMHistoria.BiomaAberto(i), sel = i == b;
            float cx = 128 + i * 204, cy = sel ? 87 : 78, w = 190, h = sel ? 122 : 104;
            var mold = ITMUI.Img(palco, "Cap" + i, "Sprites/painel", sel ? ITMUI.Amarelo : ab ? ITMUI.Hex(bi.cor) : ITMUI.Hex("3A3D4C")); ITMUI.PosC(mold.rectTransform, cx, cy, w, h);
            var mask = ITMUI.Img(mold.transform, "M", "Sprites/painel", Color.white); ITMUI.Local(mask.rectTransform, 0, 0, w - 10, h - 10); mask.gameObject.AddComponent<Mask>().showMaskGraphic = false; mask.raycastTarget = false;
            var ft = ITMUI.Img(mask.transform, "F", ITMHistoria.Fundo(i), ab ? Color.white : Cinza); ft.preserveAspect = false; ft.raycastTarget = false; ITMUI.Local(ft.rectTransform, 0, 8, 214, 120);
            var fx = ITMUI.Img(mask.transform, "B", null, new Color(0.04f, 0.08f, 0.24f, 0.9f)); fx.raycastTarget = false; ITMUI.Local(fx.rectTransform, 0, -h * 0.5f + 22, w, 34);
            var tn = T(fx.transform, bi.nome, 20, ab ? Color.white : ITMUI.Hex("9AA0B8"), TextAnchor.MiddleCenter, 0, 0, w - 22, 30, 2f); ITMUI.UmaLinha(tn, 20, 11);
            if (!ab) { var c = ITMUI.Img(mask.transform, "C", "Sprites/icone_cadeado", Color.white); c.preserveAspect = true; c.raycastTarget = false; ITMUI.Local(c.rectTransform, 0, 14, 40, 40); }
            else if (ITMHistoria.BiomaFeito(i)) { var m = ITMUI.Img(mold.transform, "V", "Sprites/medalha", Color.white); m.preserveAspect = true; m.raycastTarget = false; ITMUI.Local(m.rectTransform, w * 0.5f - 20, h * 0.5f - 18, 42, 42); }
            int ii = i;
            Clicavel(mold, () => IrCapitulo(ii));
        }
        void IrCapitulo(int i)
        {
            if (i < 0 || i >= ITMHistoria.Biomas.Length || i == b) return;
            if (!ITMHistoria.BiomaAberto(i)) { ITMSons.Erro(); Avisar("FECHADO: VENCE O BOSS DO CAPÍTULO " + i + " (" + ITMHistoria.Biomas[i - 1].nome + ")"); return; }
            ITMSons.Passar();
            int q = 0; while (q < ITMHistoria.PistaBoss(i) && (ITMHistoria.PistaFeita(i, q) || !ITMHistoria.PistaAberta(i, q))) q++;
            MostrarMapa(i, ITMHistoria.PistaAberta(i, q) ? q : 0, -1);
        }

        // o marcador das equipas: 15 contra 15 no início
        void Marcador()
        {
            int d = ITMHistoria.NaTeamDino(), m = 30 - d;
            const float x0 = 82, x1 = 1418; float w = x1 - x0, wd = Mathf.Clamp(w * d / 30f, 220f, m > 0 ? w - 220f : w);
            var br = ITMUI.Img(palco, "Barra", "Sprites/painel", Color.white); ITMUI.PosC(br.rectTransform, (x0 + x1) * 0.5f, 226, w + 8, 56); br.raycastTarget = false;
            var mg = ITMUI.Img(palco, "Magma", "Sprites/painel", CorEquipa(false)); ITMUI.PosC(mg.rectTransform, (x0 + x1) * 0.5f, 226, w, 48); mg.raycastTarget = false;
            var dn = ITMUI.Img(palco, "Dino", "Sprites/painel", CorEquipa(true)); ITMUI.PosC(dn.rectTransform, x0 + wd * 0.5f, 226, wd, 48); dn.raycastTarget = false;
            var td = ITMUI.Txt(palco, "TD", "TEAM DINO  " + d, 28, Color.white, TextAnchor.MiddleLeft); ITMUI.PosC(td.rectTransform, x0 + 58 + 150, 226, 300, 40); ITMUI.Contorno(td, ITMUI.AzulEscuro, 3f); td.raycastTarget = false;
            var tg = ITMUI.Txt(palco, "TM", m > 0 ? m + "  TEAM MAGMA" : "", 28, Color.white, TextAnchor.MiddleRight); ITMUI.PosC(tg.rectTransform, x1 - 58 - 150, 226, 300, 40); ITMUI.Contorno(tg, ITMUI.AzulEscuro, 3f); tg.raycastTarget = false;
            var cd = ITMUI.Img(palco, "CD", ITMVariantes.Cabeca(5, 0), Color.white); cd.preserveAspect = true; ITMUI.PosC(cd.rectTransform, x0, 224, 96, 96); cd.raycastTarget = false;
            // depois de o Magma cair quem manda do outro lado é o Espectro
            var cm = ITMUI.Img(palco, "CM", ITMVariantes.Cabeca(ITMHistoria.MagmaCaiu ? 21 : 13, 0), Color.white); cm.preserveAspect = true; ITMUI.PosC(cm.rectTransform, x1, 224, 96, 96); cm.raycastTarget = false;
        }

        Vector2 PosNo(int q)
        {
            int n = ITMHistoria.NPistas(b); float x = Mathf.Lerp(n <= 4 ? 250f : 170f, n <= 4 ? 1250f : 1330f, q / (float)Mathf.Max(1, n - 1));
            return new Vector2(x, q % 2 == 0 ? 660f : 435f);
        }
        void Troco(string nome, Vector2 a, Vector2 c, float larg, Color cor)
        {
            var im = ITMUI.Img(palco, nome, null, cor); im.raycastTarget = false; Vector2 d = c - a;
            ITMUI.PosC(im.rectTransform, (a.x + c.x) * 0.5f, (a.y + c.y) * 0.5f, d.magnitude + larg * 0.22f, larg);
            im.rectTransform.localRotation = Quaternion.Euler(0, 0, -Mathf.Atan2(d.y, d.x) * Mathf.Rad2Deg);   // no palco o y cresce para baixo
        }
        void Estrada()
        {
            var pts = new List<Vector2>(); int n = ITMHistoria.NPistas(b); const int K = 16;
            pts.Add(new Vector2(-40, 735)); pts.Add(new Vector2(40, 722)); pts.Add(new Vector2(110, 700));
            for (int q = 0; q < n - 1; q++)
            {
                Vector2 a = PosNo(q), c = PosNo(q + 1);
                for (int k = 0; k < K; k++) { float t = k / (float)K; pts.Add(new Vector2(Mathf.Lerp(a.x, c.x, t), Mathf.Lerp(a.y, c.y, 0.5f - 0.5f * Mathf.Cos(t * Mathf.PI)))); }
            }
            pts.Add(PosNo(n - 1));
            for (int i = 0; i + 1 < pts.Count; i++) Troco("E", pts[i], pts[i + 1], 48, ITMUI.AzulEscuro);
            for (int i = 0; i + 1 < pts.Count; i++) Troco("E", pts[i], pts[i + 1], 36, ITMUI.Hex("3C4260"));
            for (int i = 0; i + 1 < pts.Count; i++) if (i % 2 == 0) Troco("L", Vector2.Lerp(pts[i], pts[i + 1], 0.15f), Vector2.Lerp(pts[i], pts[i + 1], 0.8f), 5, Color.white);
        }

        void No(int q)
        {
            var pi = ITMHistoria.Biomas[b].pistas[q]; bool ab = ITMHistoria.PistaAberta(b, q), feita = ITMHistoria.PistaFeita(b, q), sel = q == p, boss = ITMHistoria.DueloBoss(b, q);
            var pos = PosNo(q); float d = boss ? 176 : 156;
            var raiz = ITMUI.Novo(palco, "No" + q); ITMUI.PosC(raiz, pos.x, pos.y, 230, 300);
            var sb = ITMUI.Img(raiz, "S", "Sprites/circulo", ITMUI.AzulEscuro); sb.raycastTarget = false; ITMUI.Local(sb.rectTransform, 0, -8, d + 8, d + 8);
            var anel = ITMUI.Img(raiz, "Anel", "Sprites/circulo", sel ? ITMUI.Amarelo : !ab ? ITMUI.Hex("3A3D4C") : feita ? CorEquipa(true) : Color.white); ITMUI.Local(anel.rectTransform, 0, 0, d, d);
            var mask = ITMUI.Img(raiz, "M", "Sprites/circulo", Color.white); mask.raycastTarget = false; ITMUI.Local(mask.rectTransform, 0, 0, d - 14, d - 14); mask.gameObject.AddComponent<Mask>().showMaskGraphic = false;
            var ft = ITMUI.Img(mask.transform, "F", FotoDe(pi.cena), ab ? Color.white : Cinza); ft.preserveAspect = false; ft.raycastTarget = false; ITMUI.Local(ft.rectTransform, 0, 0, (d - 14) * 2f, d - 14);
            if (!ab) { var c = ITMUI.Img(raiz, "C", "Sprites/icone_cadeado", Color.white); c.preserveAspect = true; c.raycastTarget = false; ITMUI.Local(c.rectTransform, 0, boss ? 18 : 0, 54, 54); }
            if (boss) T(raiz, "BOSS", 32, Color.white, TextAnchor.MiddleCenter, 0, -38, 160, 40, 4f);
            // quem se ganha aqui, na cor da equipa em que está agora
            var pc = ITMUI.Img(raiz, "Eq", "Sprites/circulo", CorEquipa(NaDino(b, q))); pc.raycastTarget = false; ITMUI.Local(pc.rectTransform, d * 0.42f, d * 0.42f, 84, 84); ITMUI.Contorno(pc, ITMUI.AzulEscuro, 3f);
            var cab = ITMUI.Img(pc.transform, "Cab", ITMVariantes.Cabeca(ITMHistoria.Rival(b, q), 0), ab || feita ? Color.white : new Color(0.62f, 0.62f, 0.7f)); cab.preserveAspect = true; cab.raycastTarget = false; ITMUI.Local(cab.rectTransform, 0, 0, 74, 74);
            string nome = pi.nome; int cor = nome.LastIndexOf('·'); if (cor > 0) nome = nome.Substring(cor + 1).Trim();
            var tn = T(raiz, nome, 28, ab ? Color.white : ITMUI.Hex("B4BAD0"), TextAnchor.MiddleCenter, 0, -d * 0.5f - 26, 214, 36); ITMUI.UmaLinha(tn, 28, 14);
            if (ab) T(raiz, Est(ITMHistoria.EstrelasPista(b, q), 6), 24, Color.white, TextAnchor.MiddleCenter, 0, -d * 0.5f - 56, 214, 30, 2f);
            else { var tf = T(raiz, ITMHistoria.FaltaPista(b, q), 20, ITMUI.Amarelo, TextAnchor.UpperCenter, 0, -d * 0.5f - 70, 214, 56, 2f); ITMUI.Caber(tf, tf.text, 20, 12); }
            int qq = q;
            Clicavel(anel, () => { ITMSons.Clique(); MostrarMapa(b, qq, -1); });
            if (sel) pulsar.Add(raiz);
        }

        // painel da direita: o mapa escolhido
        void PainelMapa()
        {
            const float X = 1694, W = 392; var pi = ITMHistoria.Biomas[b].pistas[p]; bool ab = ITMHistoria.PistaAberta(b, p);
            var mold = ITMUI.Img(palco, "PainelBorda", "Sprites/painel", ITMUI.Amarelo); ITMUI.PosC(mold.rectTransform, X, 598, W, 876);
            var pn = ITMUI.Img(mold.transform, "Painel", "Sprites/painel", new Color(Noite.r, Noite.g, Noite.b, 1f)); ITMUI.Local(pn.rectTransform, 0, 0, W - 10, 866);
            var mask = ITMUI.Img(pn.transform, "M", "Sprites/painel", Color.white); mask.raycastTarget = false; ITMUI.Local(mask.rectTransform, 0, 333, W - 26, 184); mask.gameObject.AddComponent<Mask>().showMaskGraphic = false;
            var ft = ITMUI.Img(mask.transform, "F", FotoDe(pi.cena), ab ? Color.white : Cinza); ft.preserveAspect = false; ft.raycastTarget = false; ITMUI.Local(ft.rectTransform, 0, 0, 368, 184);
            var tn = T(pn.transform, pi.nome, 34, Color.white, TextAnchor.MiddleLeft, 0, 212, W - 40, 44); ITMUI.UmaLinha(tn, 34, 16);
            var tf = T(pn.transform, "", 21, ITMUI.AzulCeu, TextAnchor.UpperLeft, 0, 160, W - 40, 56, 0f); ITMUI.Caber(tf, "\"" + pi.frase + "\"", 21, 14);
            if (!ab)
            {
                var c = ITMUI.Img(pn.transform, "C", "Sprites/icone_cadeado", Color.white); c.preserveAspect = true; c.raycastTarget = false; ITMUI.Local(c.rectTransform, 0, 10, 130, 130);
                var tx = T(pn.transform, "", 28, ITMUI.Amarelo, TextAnchor.MiddleCenter, 0, -120, W - 50, 90); ITMUI.Caber(tx, ITMHistoria.FaltaPista(b, p).ToUpperInvariant(), 28, 16);
                return;
            }
            int d = ITMHistoria.Desafio(b, p);
            Linha(pn.transform, 0, 88, "CORRIDA", "com 4 bots", W);
            Linha(pn.transform, d, -8, ITMHistoria.NomesEvento[d], new[] { "", "apanha 60 % da fruta", "chega antes do tempo", "acerta 5 vezes nos rivais" }[d], W);
            Duelo(pn.transform, -128, W);
            // o que é preciso para as 3 estrelas do evento escolhido
            bool dueloFechado = e == ITMHistoria.EventoDesbloqueio && !ITMHistoria.DesbloqueioAberto(b, p);
            var to = T(pn.transform, "", 18, ITMUI.AzulCeu, TextAnchor.MiddleCenter, 0, -240, W - 40, 72, 0f); ITMUI.Caber(to, ITMHistoria.Objetivo(e), 18, 11);
            var jg = Botao(pn.transform, "Jogar", dueloFechado ? ITMUI.Hex("5A6078") : ITMUI.Amarelo, dueloFechado ? "FECHADO" : "JOGAR", 48, ITMUI.AzulEscuro, 0, 0, 10, 10, Ir);
            ITMUI.Local((RectTransform)jg.transform, 0, -322, W - 40, 82);
            var gr = Botao(pn.transform, "Garagem", ITMUI.Azul, "GARAGEM  <size=17>" + KartNome() + "</size>", 24, Color.white, 0, 0, 10, 10, AbrirGaragem);
            ITMUI.Local((RectTransform)gr.transform, 0, -396, W - 40, 52);
        }
        Image Escolha(Transform pai, int k, float y, float h, Color cor, float W)
        {
            var bd = ITMUI.Img(pai, "Ev" + k, "Sprites/painel", e == k ? ITMUI.Amarelo : new Color(0, 0, 0, 0.01f)); ITMUI.Local(bd.rectTransform, 0, y, W - 28, h + 10);
            var im = ITMUI.Img(bd.transform, "In", "Sprites/painel", cor); im.raycastTarget = false; ITMUI.Local(im.rectTransform, 0, 0, W - 38, h);
            Clicavel(bd, () => { if (e == k) return; ITMSons.Clique(); MostrarMapa(b, p, k); });
            return im;
        }
        void Linha(Transform pai, int k, float y, string nome, string sub, float W)
        {
            var im = Escolha(pai, k, y, 78, ITMUI.Hex("1F3FA0"), W);
            var ic = ITMUI.Img(im.transform, "I", ITMHistoria.IconesEvento[k], Color.white); ic.preserveAspect = true; ic.raycastTarget = false; ITMUI.Local(ic.rectTransform, -146, 0, 46, 46);
            var tn = T(im.transform, nome, 25, Color.white, TextAnchor.MiddleLeft, -28, 14, 176, 32, 2f); ITMUI.UmaLinha(tn, 25, 14);
            var ts = T(im.transform, sub, 17, ITMUI.AzulCeu, TextAnchor.MiddleLeft, -18, -16, 196, 24, 0f); ITMUI.UmaLinha(ts, 17, 10);
            T(im.transform, Est(ITMHistoria.Estrelas(b, p, k), 3), 30, Color.white, TextAnchor.MiddleRight, 118, 0, 104, 40, 2f);
        }
        void Duelo(Transform pai, float y, float W)
        {
            int id = ITMHistoria.Rival(b, p), nr = ITMHistoria.RondasPara(b, p); bool feita = ITMHistoria.PistaFeita(b, p), ab = ITMHistoria.DesbloqueioAberto(b, p), magma = ITMEquipas.Casa(id) == 2;
            var im = Escolha(pai, ITMHistoria.EventoDesbloqueio, y, 122, feita ? CorEquipa(true) : CorEquipa(!magma), W);
            var cab = ITMUI.Img(im.transform, "Cab", ITMVariantes.Cabeca(id, 0), ab ? Color.white : new Color(0.65f, 0.65f, 0.72f)); cab.preserveAspect = true; cab.raycastTarget = false; ITMUI.Local(cab.rectTransform, -122, 0, 104, 104);
            var tn = T(im.transform, (nr > 1 ? "BOSS: " : "DUELO: ") + ITMPersonagens.ITMElenco.Nomes[id].ToUpperInvariant(), 25, Color.white, TextAnchor.MiddleLeft, 58, 34, 224, 34, 3f); ITMUI.UmaLinha(tn, 25, 12);
            string s = feita ? "Já corre contigo. Podes repetir." : !ab ? "Ainda fechado: " + ITMHistoria.FaltaDesbloqueio(b, p) + "." : id == 2 ? "Ganha e o fato Mecha é teu." : magma ? "Ganha e passa para a Team Dino." : "Ganha e junta-se a ti.";
            var ts = T(im.transform, "", 19, Color.white, TextAnchor.UpperLeft, 58, -8, 224, 48, 2f); ITMUI.Caber(ts, s, 19, 12);
            if (nr > 1) { int r = ITMHistoria.Rondas(b, p); T(im.transform, "RONDAS " + Est(Mathf.Min(r, nr), nr), 20, Color.white, TextAnchor.MiddleLeft, 58, -44, 224, 28, 2f); }
        }

        string KartNome()
        {
            ITMHistoria.B = b;
            string atual = ITMGaragemTeste.IdKart(ITMGaragemTeste.KartAtual());
            var ks = ITMHistoria.Biomas[b].karts;
            foreach (var id in ks) if (id == atual && ITMHistoria.Tem(id)) return ITMGaragemTeste.NomeKart(ITMGaragemTeste.KartAtual());
            for (int i = ks.Length - 1; i >= 0; i--) if (ITMHistoria.Tem(ks[i])) { int k = ITMGaragemTeste.IndiceKart(ks[i]); return k >= 0 ? ITMGaragemTeste.NomeKart(k) : ks[i]; }
            return "kart do capítulo";
        }

        void Ir()
        {
            if (!ITMHistoria.PistaAberta(b, p)) { ITMSons.Erro(); return; }
            if (e == ITMHistoria.EventoDesbloqueio && !ITMHistoria.DesbloqueioAberto(b, p))
            {
                ITMSons.Erro(); Avisar(ITMHistoria.FaltaDesbloqueio(b, p).ToUpperInvariant()); return;
            }
            var m = ITMMapas.Indice(ITMHistoria.Biomas[b].pistas[p].cena);
            if (m < 0 || !ITMMapas.Lista[m].Existe) { ITMSons.Erro(); Avisar("ESTE MAPA AINDA NÃO FOI CRIADO NO UNITY (ITM > JOGO > 2b)"); return; }
            if (e == ITMHistoria.EventoDesbloqueio && b == ITMHistoria.Biomas.Length - 1 && ITMHistoria.EBoss(b, p) && ITMHistoria.Rondas(b, p) == 0)
            {   // antes da última batalha: a malta toda junta-se
                ITMHistoriaCenas.Mostrar(b, 1, () => { ITMSons.Fanfarra(); ITMHistoria.Comecar(b, p, ITMHistoria.EventoDesbloqueio); });
                return;
            }
            ITMSons.Fanfarra();
            ITMHistoria.Comecar(b, p, e);
        }

        void AbrirGaragem() { ITMSons.Clique(); AbrirGaragem(true); }

        void AbrirGaragem(bool _)
        {
            int bb = b, pp = p, ee = e;
            ITMGaragemTeste.FiltroKarts = ITMHistoria.Biomas[b].karts;
            ITMGaragemTeste.TemaBioma = b;
            ITMHistoria.B = b;
            ITMHistoria.KartDoBioma();   // garante que o kart escolhido é deste bioma (e que tens pelo menos um)
            Destroy(palco.parent.gameObject); ITMCortina.Abrir();
            System.Action irPista = () =>
            {
                ITMGaragemTeste.FiltroKarts = null; ITMGaragemTeste.TemaBioma = -1;
                var ui = Criar(); ui.MostrarMapa(bb, pp, ee);
            };
            ITMGaragemTeste.Abrir(id => irPista());   // JOGAR na garagem → os modos da pista
            ITMGaragemTeste.AoVoltar = irPista;
        }

        // V2.1m: o plano B só atua se o rato estiver em cima DESTE ecrã e não num botão (que já trata do clique sozinho).
        // Antes disparava através das janelas por cima: o JOGAR do EVENTO DA SEMANA também "carregava" no cartão de baixo
        // e abria o mundo da história ao mesmo tempo que a garagem do evento.
        readonly List<UnityEngine.EventSystems.RaycastResult> toques = new List<UnityEngine.EventSystems.RaycastResult>();
        bool RatoLivre()
        {
            var es = UnityEngine.EventSystems.EventSystem.current;
            if (es == null) return true;
            toques.Clear();
            es.RaycastAll(new UnityEngine.EventSystems.PointerEventData(es) { position = Input.mousePosition }, toques);
            if (toques.Count == 0) return true;
            var topo = toques[0].gameObject;
            if (topo == null) return true;
            if (!topo.transform.IsChildOf(palco.parent)) return false;          // janela de outro canvas por cima
            return topo.GetComponentInParent<Selectable>() == null;              // um botão nosso: ele próprio trata do clique
        }

        void Update()
        {
            float t = Time.unscaledTime;
            for (int i = 0; i < pulsar.Count; i++) if (pulsar[i] != null) pulsar[i].localScale = Vector3.one * (1f + Mathf.Sin(t * 3.2f + i) * 0.025f);
            if (tAviso != null)
            {
                avisoT -= Time.unscaledDeltaTime;
                tAviso.color = new Color(1, 1, 1, Mathf.Clamp01(avisoT * 2f));
            }
            if (ITMHistoriaCenas.Ocupada) return;   // a cena por cima trata das teclas e do rato
            // V2.1i: plano B para o clique nos cartões (mesmo que algum gráfico por cima apanhe o rato)
            if (Input.GetMouseButtonDown(0) && RatoLivre())
                for (int i = zonas.Count - 1; i >= 0; i--)
                    if (zonas[i] != null && RectTransformUtility.RectangleContainsScreenPoint(zonas[i], Input.mousePosition, null)) { zonasAcao[i](); return; }
            if (!ITMCarreiraUI.Bloqueia && Input.GetKeyDown(KeyCode.Escape)) { if (emPista) Sair(); else if (ITMGalpao.Origem) ITMGalpao.Comecar(); else if (!naEscolha) MostrarEscolha(); else ITMGalpao.VoltarOuMenu(); return; }
            if (emPista)
            {
                if ((Input.GetKeyDown(KeyCode.RightArrow) || Input.GetKeyDown(KeyCode.D)) && p < ITMHistoria.NPistas(b) - 1) { ITMSons.Passar(); MostrarMapa(b, p + 1, -1); }
                else if ((Input.GetKeyDown(KeyCode.LeftArrow) || Input.GetKeyDown(KeyCode.A)) && p > 0) { ITMSons.Passar(); MostrarMapa(b, p - 1, -1); }
                else if (Input.GetKeyDown(KeyCode.E)) IrCapitulo(b + 1);
                else if (Input.GetKeyDown(KeyCode.Q)) IrCapitulo(b - 1);
                else if (Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.KeypadEnter)) Ir();
                else if (Input.GetKeyDown(KeyCode.Tab)) MostrarMapa(b, p, e == 0 ? ITMHistoria.Desafio(b, p) : e == ITMHistoria.EventoDesbloqueio ? 0 : ITMHistoria.EventoDesbloqueio);
            }
        }
    }
}
