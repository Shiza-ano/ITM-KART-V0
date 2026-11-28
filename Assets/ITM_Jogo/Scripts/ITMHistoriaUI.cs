using System.Collections.Generic;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace ITMJogo
{
    // V2.1 ECRÃS DO MODO HISTÓRIA (ao estilo do Angry Birds Go):
    //  1. VOLTA AO MUNDO: os 6 biomas em cartões em arco, cada um com a foto, o nome, as estrelas e o progresso; em baixo
    //     o botão FREE PLAY (o jogo de sempre: garagem → mapas) e a troca de joias por moedas.
    //  2. PISTA: o personagem a desbloquear em grande ao centro (com as 3 rondas) e os 4 modos à volta dele (CORRIDA,
    //     APANHA-FRUTA, CRONÓMETRO, CAÇADA) com as estrelas de cada um; setas para as 4 pistas do bioma; GARAGEM (só os
    //     karts do bioma) e GO!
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
            else if (valido && naPista) ui.MostrarPista(fb, fp, -1);
            else if (noMundo) ui.MostrarMundo();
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
            if (atual.emPista && ITMHistoria.PistaAberta(atual.b, atual.p)) atual.MostrarPista(atual.b, atual.p, atual.e);
            else if (atual.naEscolha) atual.MostrarEscolha();
            else atual.MostrarMundo();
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

        static string Cara(int id) { return "Caras/" + id.ToString("00") + "_" + ITMPersonagens.ITMElenco.Ficheiros[Mathf.Clamp(id, 0, ITMPersonagens.ITMElenco.Ficheiros.Length - 1)]; }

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
            var j = ITMUI.Txt(palco, "Joias", ITMGemas.Joias + " JOIAS   ·   " + ITMLoja.Moedas.ToString("#,0").Replace(",", " ") + " MOEDAS", 28, ITMUI.Hex("7FFFF0"), TextAnchor.MiddleCenter);
            ITMUI.PosC(j.rectTransform, 960, 122, 900, 36); ITMUI.Contorno(j, ITMUI.AzulEscuro, 3f);

            int total = ITMHistoria.Biomas.Length * ITMHistoria.NPistas * 12, mapas = 0, nm = 0;
            foreach (var m in ITMMapas.Lista) if (m.Existe) { nm++; if (m.Disponivel) mapas++; }
            System.Action irFree = () =>
            {
                ITMSons.Clique();
                var a = freePlay; Destroy(palco.parent.gameObject);
                if (a != null) a();
            };
            Cartao(530, "MODO HISTÓRIA", "6 biomas · 24 pistas\nganha personagens, karts e joias",
                   "★ " + ITMHistoria.EstrelasTotal() + " / " + total + "    ·    PERSONAGENS " + ITMSkins.Tens + " / " + ITMSkins.Ativos,
                   ITMUI.Hex("2F6BEA"), true, () => { ITMSons.Clique(); MostrarMundo(); });
            Cartao(1390, "FREE PLAY", "qualquer mapa, modo e kart que já abriste\n(também a 2 jogadores)",
                   "MAPAS ABERTOS " + mapas + " / " + nm, ITMUI.Hex("3cc43a"), false, irFree);

            Botao(palco, "Voltar", ITMUI.Laranja, "◀ MENU", 34, ITMUI.AzulEscuro, 170, 1010, 240, 90, () => SceneManager.LoadScene(ITMMenuPrincipal.Cena));
            Botao(palco, "Missoes", ITMUI.Hex("3FE0D0"), "MISSÕES  " + ITMMissoes.FeitasTotal() + "/" + ITMMissoes.MaxTotal, 28, ITMUI.AzulEscuro, 1340, 1010, 340, 84, ITMMissoes.Abrir);
            Botao(palco, "Evento", ITMUI.Hex("FF7A1A"), ITMEventoSemana.Feito ? "EVENTO · FEITO" : "EVENTO DA SEMANA", 28, Color.white, 1720, 1010, 340, 84, ITMEventoSemana.AbrirJanela);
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
            var pil = ITMUI.Img(raiz, "Progresso", "Sprites/pilula", new Color(0.03f, 0.04f, 0.18f, 0.75f)); ITMUI.Local(pil.rectTransform, 0, -192, 620, 56); pil.raycastTarget = false;
            var inf = ITMUI.Txt(pil.transform, "I", info, 26, ITMUI.Amarelo, TextAnchor.MiddleCenter); ITMUI.Encher(inf.rectTransform);
            inf.rectTransform.offsetMin = new Vector2(20, 4); inf.rectTransform.offsetMax = new Vector2(-20, -4); ITMUI.UmaLinha(inf, 26, 14); inf.raycastTarget = false;
            // botão JOGAR dentro do cartão
            var jogar = ITMUI.Botao(raiz, "Jogar", "Sprites/painel", ITMUI.Amarelo, "JOGAR ▶", 52, ITMUI.AzulEscuro, () => z());
            ITMUI.Local((RectTransform)jogar.transform, 0, -284, 420, 100);
            var ij = jogar.GetComponent<Image>(); ITMUI.Contorno(ij, ITMUI.AzulEscuro, 5f); ITMUI.Sombra(ij, new Color(0, 0, 0.1f, 0.5f), 6f);
            var tj = ITMUI.TextoDe(jogar); if (tj != null) ITMUI.UmaLinha(tj, 52, 20);
        }

        // ================================================================== 1. VOLTA AO MUNDO
        void MostrarMundo()
        {
            emPista = false; naEscolha = false;
            Limpar();
            ITMEstiloUI.Fundo(palco.parent, ITMUI.Amarelo);
            ITMEstiloUI.Titulo(palco, "VOLTA AO MUNDO ITM", 960, 64, 64);
            int total = ITMHistoria.Biomas.Length * ITMHistoria.NPistas * 12;
            var sub = ITMUI.Txt(palco, "Sub", "★ " + ITMHistoria.EstrelasTotal() + " / " + total + "   ·   " + ITMGemas.Joias + " JOIAS   ·   escolhe um bioma", 30, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(sub.rectTransform, 960, 128, 1400, 40); ITMUI.Contorno(sub, ITMUI.AzulEscuro, 3f);
            for (int i = 0; i < ITMHistoria.Biomas.Length; i++) CartaoBioma(i, 210 + i * 300, 520);
            Botao(palco, "Voltar", ITMUI.Laranja, "◀ VOLTAR", 34, ITMUI.AzulEscuro, 170, 990, 240, 96, () => { ITMSons.Clique(); MostrarEscolha(); });
            var fp = Botao(palco, "FreePlay", ITMUI.Hex("3cc43a"), "FREE PLAY", 52, Color.white, 960, 980, 520, 120, () =>
            {
                ITMSons.Clique();
                var a = freePlay; Destroy(palco.parent.gameObject);
                if (a != null) a();
            });
            var sfp = ITMUI.Txt(fp.transform, "Sub", "todos os mapas, modos e karts que já abriste", 18, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(sfp.rectTransform, 0, -40, 480, 24); ITMUI.UmaLinha(sfp, 18, 10);
            ITMUI.TextoDe(fp).rectTransform.offsetMin = new Vector2(10, 22);
            Botao(palco, "Trocar", ITMUI.Hex("3FE0D0"), ITMGemas.TrocaJoias + " JOIAS = " + ITMGemas.TrocaMoedas + " MOEDAS", 24, ITMUI.AzulEscuro, 1690, 990, 380, 80, () =>
            {
                if (!ITMGemas.Trocar()) { ITMSons.Erro(); Avisar("PRECISAS DE " + ITMGemas.TrocaJoias + " JOIAS (TENS " + ITMGemas.Joias + ")"); return; }
                ITMSons.Compra(); MostrarMundo(); Avisar("+" + ITMGemas.TrocaMoedas + " MOEDAS · TENS " + ITMLoja.Moedas);
            });
            Aviso();
        }

        void CartaoBioma(int i, float cx, float cy)
        {
            var bi = ITMHistoria.Biomas[i];
            bool aberto = ITMHistoria.BiomaAberto(i);
            var cor = ITMUI.Hex(bi.cor);
            var raiz = ITMUI.Novo(palco, "Bioma" + i); ITMUI.PosC(raiz, cx, cy, 280, 600);
            var sombra = ITMUI.Img(raiz, "Sombra", "Sprites/painel", new Color(0, 0, 0, 0.45f)); ITMUI.Local(sombra.rectTransform, 8, -12, 280, 600);
            var mold = ITMUI.Img(raiz, "Moldura", "Sprites/painel", aberto ? cor : ITMUI.Hex("4a4d60"));
            ITMUI.Local(mold.rectTransform, 0, 0, 280, 600); ITMUI.Contorno(mold, ITMUI.AzulEscuro, 5f);
            var mask = ITMUI.Img(raiz, "Mascara", "Sprites/painel", Color.white); ITMUI.Local(mask.rectTransform, 0, -20, 250, 520);
            mask.gameObject.AddComponent<Mask>().showMaskGraphic = false; mask.raycastTarget = false;   // V2.1g: a máscara tapava o clique no cartão
            var foto = ITMUI.Img(mask.transform, "Arte", ITMHistoria.Arte(i), aberto ? Color.white : new Color(0.28f, 0.28f, 0.36f)); foto.preserveAspect = false;
            ITMUI.Local(foto.rectTransform, 0, 0, 250, 520); foto.raycastTarget = false;   // V2.1g: arte desenhada do bioma (já não é a foto de um mapa)
            // nome no topo, em faixa (como as placas dos episódios do AB Go)
            var placa = ITMUI.Img(raiz, "Placa", "Sprites/pilula", Color.white); ITMUI.Local(placa.rectTransform, 0, 262, 290, 92);
            ITMUI.Contorno(placa, aberto ? cor : ITMUI.Hex("4a4d60"), 5f); placa.raycastTarget = false;
            var tn = ITMUI.Txt(placa.transform, "Nome", bi.nome, 32, ITMUI.AzulEscuro, TextAnchor.MiddleCenter); ITMUI.Encher(tn.rectTransform);
            tn.rectTransform.offsetMin = new Vector2(16, 6); tn.rectTransform.offsetMax = new Vector2(-16, -6);
            tn.resizeTextForBestFit = true; tn.resizeTextMinSize = 14; tn.resizeTextMaxSize = 32; tn.raycastTarget = false;
            var simb = ITMUI.Img(raiz, "Simbolo", ITMHistoria.Simbolo(i), aberto ? Color.white : new Color(0.45f, 0.45f, 0.55f)); simb.preserveAspect = true;
            ITMUI.Local(simb.rectTransform, 0, 178, 112, 112); simb.raycastTarget = false;
            ITMUI.Sombra(simb, new Color(0, 0, 0.1f, 0.5f), 5f);
            var num = ITMUI.Txt(raiz, "Num", (i + 1).ToString(), 30, Color.white, TextAnchor.MiddleCenter); ITMUI.Local(num.rectTransform, -112, 300, 50, 50); ITMUI.Contorno(num, ITMUI.AzulEscuro, 3f); num.raycastTarget = false;
            // em baixo: estrelas e pistas feitas
            var baixo = ITMUI.Img(mask.transform, "Baixo", null, new Color(0.03f, 0.04f, 0.18f, 0.82f)); ITMUI.Local(baixo.rectTransform, 0, -215, 250, 90); baixo.raycastTarget = false;
            int feitas = 0; for (int q = 0; q < ITMHistoria.NPistas; q++) if (ITMHistoria.PistaFeita(i, q)) feitas++;
            var te = ITMUI.Txt(baixo.transform, "Est", aberto ? "<color=#FFD23F>★ " + ITMHistoria.EstrelasBioma(i) + "</color> / 48\n<size=20>PISTAS " + feitas + "/4</size>" : "<size=22>VENCE O BOSS DO\n" + ITMHistoria.Biomas[Mathf.Max(0, i - 1)].nome + "</size>", 32, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Encher(te.rectTransform); ITMUI.Contorno(te, ITMUI.AzulEscuro, 2f); te.raycastTarget = false;
            if (!aberto)
            {
                var cad = ITMUI.Img(mask.transform, "Cadeado", "Sprites/icone_cadeado", Color.white); cad.preserveAspect = true; cad.raycastTarget = false;
                ITMUI.Local(cad.rectTransform, 0, 30, 130, 130);
            }
            else if (ITMHistoria.BiomaFeito(i))
            {
                var ok = ITMUI.Img(raiz, "Feito", "Sprites/circulo", ITMUI.Hex("3cc43a")); ITMUI.Local(ok.rectTransform, 110, 300, 64, 64); ITMUI.Contorno(ok, ITMUI.AzulEscuro, 4f); ok.raycastTarget = false;
                var tk = ITMUI.Txt(ok.transform, "T", "OK", 26, Color.white, TextAnchor.MiddleCenter); ITMUI.Encher(tk.rectTransform); tk.raycastTarget = false;
            }
            else pulsar.Add(raiz);
            // a frase do bioma aparece por baixo
            var fr = ITMUI.Txt(raiz, "Frase", aberto ? bi.frase : "", 18, new Color(1, 1, 1, 0.85f), TextAnchor.UpperCenter);
            ITMUI.Local(fr.rectTransform, 0, -340, 290, 70); fr.raycastTarget = false;
            // V2.1i: o cartão INTEIRO é um botão gigante — uma camada invisível por cima de tudo (foto, nome, símbolo)
            var clique = ITMUI.Img(raiz, "Clique", null, new Color(1, 1, 1, 0)); ITMUI.Local(clique.rectTransform, 0, 0, 300, 700);
            clique.raycastTarget = true; clique.transform.SetAsLastSibling();
            var bt = clique.gameObject.AddComponent<Button>(); bt.transition = Selectable.Transition.None; bt.targetGraphic = clique;
            int ii = i;
            Zona(clique.rectTransform, () => EscolherBioma(ii)); var zB = zonasAcao[zonasAcao.Count - 1];
            bt.onClick.AddListener(() => zB());
        }

        // escolher um bioma: abre a GARAGEM do bioma (só os karts dele) e o JOGAR da garagem leva aos modos da pista
        // V2.1i: zonas clicáveis verificadas também à mão no Update (plano B se algum gráfico apanhar o rato)
        readonly List<RectTransform> zonas = new List<RectTransform>();
        readonly List<System.Action> zonasAcao = new List<System.Action>();
        int frameEscolha = -1, frameZona = -1;
        void Zona(RectTransform rt, System.Action a) { zonas.Add(rt); zonasAcao.Add(() => { if (frameZona == Time.frameCount) return; frameZona = Time.frameCount; a(); }); }
        void EscolherBioma(int ii)
        {
            if (frameEscolha == Time.frameCount) return;   // o botão e a verificação do Update no mesmo clique
            frameEscolha = Time.frameCount;
            if (!ITMHistoria.BiomaAberto(ii)) { ITMSons.Erro(); Avisar("FECHADO: VENCE O BOSS DO " + ITMHistoria.Biomas[Mathf.Max(0, ii - 1)].nome); return; }
            ITMSons.Clique();
            int pp = 0; while (pp < ITMHistoria.PistaBoss && ITMHistoria.PistaFeita(ii, pp)) pp++;
            b = ii; p = pp; e = -1;
            try { AbrirGaragem(true); }
            catch (System.Exception ex) { Debug.LogException(ex); MostrarPista(ii, pp, -1); }   // se a garagem falhar, vai direto aos modos
        }

        // ================================================================== 2. PISTA
        void MostrarPista(int bb, int pp, int ee)
        {
            emPista = true; naEscolha = false;
            b = Mathf.Clamp(bb, 0, ITMHistoria.Biomas.Length - 1); p = Mathf.Clamp(pp, 0, ITMHistoria.NPistas - 1);
            ITMHistoria.FocoBioma = b; ITMHistoria.FocoPista = p;
            Limpar();
            var bi = ITMHistoria.Biomas[b];
            var pi = bi.pistas[p];
            var cor = ITMUI.Hex(bi.cor);
            bool aberta = ITMHistoria.PistaAberta(b, p);
            // a 1.ª coisa por fazer fica escolhida
            if (ee < 0)
            {
                ee = 0;
                for (int k = 0; k < 4; k++) if (ITMHistoria.Estrelas(b, p, k) < 3) { ee = k; break; }
                if (ITMHistoria.DesbloqueioAberto(b, p) && !ITMHistoria.PistaFeita(b, p)) ee = ITMHistoria.EventoDesbloqueio;
            }
            e = ee;

            // fundo: a foto do bioma, escurecida
            var cv = palco.parent;
            var fundo = ITMUI.Img(cv, "FundoFoto", bi.foto, Color.white); ITMUI.Encher(fundo.rectTransform); fundo.rectTransform.SetAsFirstSibling();
            fundo.preserveAspect = false;
            var arf = fundo.gameObject.AddComponent<AspectRatioFitter>(); arf.aspectMode = AspectRatioFitter.AspectMode.EnvelopeParent; arf.aspectRatio = 16f / 9f;
            var escuro = ITMUI.Img(cv, "Escuro", null, new Color(0.02f, 0.03f, 0.12f, 0.55f)); ITMUI.Encher(escuro.rectTransform); escuro.rectTransform.SetSiblingIndex(1);

            // topo: bioma e pista
            var chip = ITMUI.Img(palco, "Bioma", "Sprites/pilula", cor); ITMUI.PosC(chip.rectTransform, 960, 52, 520, 64); ITMUI.Contorno(chip, ITMUI.AzulEscuro, 4f);
            var sbc = ITMUI.Img(palco, "Simbolo", ITMHistoria.Simbolo(b), Color.white); sbc.preserveAspect = true; ITMUI.PosC(sbc.rectTransform, 680, 60, 110, 110);
            var tc = ITMUI.Txt(chip.transform, "T", bi.nome, 34, Color.white, TextAnchor.MiddleCenter); ITMUI.Encher(tc.rectTransform); ITMUI.Contorno(tc, ITMUI.AzulEscuro, 3f); ITMUI.UmaLinha(tc, 34, 14);
            var tp = ITMUI.Txt(palco, "Pista", (p == ITMHistoria.PistaBoss ? "BOSS · " : "PISTA " + (p + 1) + "/4 · ") + pi.nome, 34, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(tp.rectTransform, 960, 116, 1400, 44); ITMUI.Contorno(tp, ITMUI.AzulEscuro, 3f);
            // as 4 pistas (pontos)
            for (int q = 0; q < ITMHistoria.NPistas; q++)
            {
                bool feita = ITMHistoria.PistaFeita(b, q), ab = ITMHistoria.PistaAberta(b, q);
                var d = ITMUI.Img(palco, "Ponto" + q, "Sprites/circulo", q == p ? ITMUI.Amarelo : feita ? ITMUI.Hex("3cc43a") : ab ? Color.white : ITMUI.Hex("4a4d60"));
                ITMUI.PosC(d.rectTransform, 960 + (q - 1.5f) * 46, 158, q == p ? 30 : 22, q == p ? 30 : 22); ITMUI.Contorno(d, ITMUI.AzulEscuro, 3f);
            }
            int ec = ITMHistoria.EstrelasPista(b, p);
            var tEst = ITMUI.Txt(palco, "EstPista", "<color=#FFD23F>★ " + ec + "</color> / 12", 30, Color.white, TextAnchor.MiddleLeft);
            ITMUI.PosC(tEst.rectTransform, 1660, 52, 300, 44); ITMUI.Contorno(tEst, ITMUI.AzulEscuro, 3f);
            var tJ = ITMUI.Txt(palco, "Joias", ITMGemas.Joias + " JOIAS · " + ITMLoja.Moedas + " MOEDAS", 22, ITMUI.Hex("7FFFF0"), TextAnchor.MiddleLeft);
            ITMUI.PosC(tJ.rectTransform, 1660, 92, 400, 30); ITMUI.Contorno(tJ, ITMUI.AzulEscuro, 2f);

            if (!aberta)
            {
                var cad = ITMUI.Img(palco, "Cadeado", "Sprites/icone_cadeado", Color.white); cad.preserveAspect = true; ITMUI.PosC(cad.rectTransform, 960, 470, 220, 220);
                var tf = ITMUI.Txt(palco, "Fechada", "PISTA FECHADA\n<size=30>acaba a pista anterior (ganha as 3 rondas do desbloqueio)</size>", 56, ITMUI.Amarelo, TextAnchor.MiddleCenter);
                ITMUI.PosC(tf.rectTransform, 960, 700, 1400, 160); ITMUI.Contorno(tf, ITMUI.AzulEscuro, 4f);
            }
            else
            {
                Centro(bi, pi, cor);
                for (int k = 0; k < 4; k++) BotaoModo(k);
                // objetivo do evento escolhido
                var pn = ITMUI.Img(palco, "Objetivo", "Sprites/painel", new Color(0.04f, 0.06f, 0.22f, 0.92f)); ITMUI.PosC(pn.rectTransform, 960, 905, 960, 150); ITMUI.Contorno(pn, ITMUI.Hex(ITMHistoria.CoresEvento[e]), 4f);
                var tt = ITMUI.Txt(pn.transform, "Nome", ITMHistoria.NomesEvento[e], 30, ITMUI.Hex(ITMHistoria.CoresEvento[e]), TextAnchor.MiddleCenter);
                ITMUI.Local(tt.rectTransform, 0, 48, 900, 40); ITMUI.Contorno(tt, ITMUI.AzulEscuro, 3f);
                string obj = ITMHistoria.Objetivo(e);
                if (e == ITMHistoria.EventoDesbloqueio && !ITMHistoria.DesbloqueioAberto(b, p))
                    obj = "FECHADO: " + ITMHistoria.FaltaDesbloqueio(b, p) + ". Faz os outros 4 eventos!";
                else if (e == ITMHistoria.EventoDesbloqueio && ITMHistoria.PistaFeita(b, p))
                    obj = "Já ganhaste as 3 rondas! Podes repetir a última por diversão.";
                var to = ITMUI.Txt(pn.transform, "Obj", obj, 24, Color.white, TextAnchor.MiddleCenter);
                ITMUI.Local(to.rectTransform, 0, -16, 900, 84); ITMUI.Caber(to, obj, 24, 14);
                // V2.1r: com o rival/boss FECHADO (cadeado) o botão GO! nem aparece
                if (!(e == ITMHistoria.EventoDesbloqueio && !ITMHistoria.DesbloqueioAberto(b, p)))
                {
                    var go = Botao(palco, "GO", ITMUI.Hex("FF7A1A"), "GO!", 70, Color.white, 1700, 960, 300, 140, Ir);
                    pulsar.Add((RectTransform)go.transform);
                }
                string kartNome = KartNome();
                Botao(palco, "Garagem", ITMUI.Amarelo, "GARAGEM\n<size=20>" + kartNome + "</size>", 30, ITMUI.AzulEscuro, 1700, 815, 300, 96, AbrirGaragem);
            }
            // setas das pistas
            if (p > 0) Botao(palco, "Anterior", ITMUI.Amarelo, "◀", 64, ITMUI.AzulEscuro, 90, 470, 120, 160, () => { ITMSons.Passar(); MostrarPista(b, p - 1, -1); });
            if (p < ITMHistoria.NPistas - 1) Botao(palco, "Seguinte", ITMUI.Amarelo, "▶", 64, ITMUI.AzulEscuro, 1830, 470, 120, 160, () => { ITMSons.Passar(); MostrarPista(b, p + 1, -1); });
            Botao(palco, "Voltar", ITMUI.Laranja, "◀ BIOMAS", 30, ITMUI.AzulEscuro, 170, 990, 260, 96, () => { ITMSons.Clique(); MostrarMundo(); });
            Aviso();
        }

        string KartNome()
        {
            ITMHistoria.B = b;
            string atual = ITMGaragemTeste.IdKart(ITMGaragemTeste.KartAtual());
            var ks = ITMHistoria.Biomas[b].karts;
            foreach (var id in ks) if (id == atual && ITMHistoria.Tem(id)) return ITMGaragemTeste.NomeKart(ITMGaragemTeste.KartAtual());
            for (int i = ks.Length - 1; i >= 0; i--) if (ITMHistoria.Tem(ks[i])) { int k = ITMGaragemTeste.IndiceKart(ks[i]); return k >= 0 ? ITMGaragemTeste.NomeKart(k) : ks[i]; }
            return "kart do bioma";
        }

        // o personagem em grande no meio, com as 3 rondas por baixo (carregar = DESBLOQUEIO)
        void Centro(ITMHistoria.Bioma bi, ITMHistoria.Pista pi, Color cor)
        {
            int id = ITMHistoria.Rival(b, p);
            bool tem = pi.personagem >= 0 && ITMLoja.PilotoDesbloqueado(id) && ITMHistoria.PistaFeita(b, p);
            bool sel = e == ITMHistoria.EventoDesbloqueio;
            var raiz = ITMUI.Novo(palco, "Centro"); ITMUI.PosC(raiz, 960, 450, 420, 420);
            var anel = ITMUI.Img(raiz, "Anel", "Sprites/circulo", sel ? ITMUI.Amarelo : cor); ITMUI.Local(anel.rectTransform, 0, 0, 400, 400); ITMUI.Contorno(anel, ITMUI.AzulEscuro, 6f);
            var disco = ITMUI.Img(raiz, "Disco", "Sprites/circulo", ITMUI.Hex("1a2170")); ITMUI.Local(disco.rectTransform, 0, 0, 360, 360); disco.raycastTarget = false;
            var mask = ITMUI.Img(raiz, "Mascara", "Sprites/circulo", Color.white); ITMUI.Local(mask.rectTransform, 0, 0, 356, 356);
            mask.gameObject.AddComponent<Mask>().showMaskGraphic = false; mask.raycastTarget = false;
            var cara = ITMUI.Img(mask.transform, "Cara", Cara(id), tem || pi.personagem < 0 ? Color.white : new Color(0.12f, 0.12f, 0.2f)); cara.preserveAspect = true;
            ITMUI.Local(cara.rectTransform, 0, -10, 340, 340); cara.raycastTarget = false;
            if (!tem && pi.personagem >= 0)
            {
                var q = ITMUI.Txt(mask.transform, "Q", "?", 160, new Color(1, 1, 1, 0.85f), TextAnchor.MiddleCenter); ITMUI.Encher(q.rectTransform); ITMUI.Contorno(q, ITMUI.AzulEscuro, 5f); q.raycastTarget = false;
            }
            // fita com o nome e a raridade
            var rar = ITMClasses.RaridadeDe(id);
            var fita = ITMUI.Img(raiz, "Fita", "Sprites/pilula", ITMClasses.CorRaridade(id)); ITMUI.Local(fita.rectTransform, 0, -200, 400, 70); ITMUI.Contorno(fita, ITMUI.AzulEscuro, 4f); fita.raycastTarget = false;
            string nome = pi.personagem < 0 ? "RIVAL: " + ITMPersonagens.ITMElenco.Nomes[id].ToUpperInvariant() : ITMPersonagens.ITMElenco.Nomes[id].ToUpperInvariant() + "<size=20>\n" + ITMClasses.NomeRaridade(id) + "</size>";
            var tn = ITMUI.Txt(fita.transform, "T", nome, 30, Color.white, TextAnchor.MiddleCenter); ITMUI.Encher(tn.rectTransform); ITMUI.Contorno(tn, ITMUI.AzulEscuro, 3f); tn.raycastTarget = false;
            tn.lineSpacing = 0.85f;
            if (rar == ITMClasses.Raridade.Celestial || p == ITMHistoria.PistaBoss)
            {
                var coroa = ITMUI.Txt(raiz, "Boss", p == ITMHistoria.PistaBoss ? "BOSS" : "", 30, ITMUI.Amarelo, TextAnchor.MiddleCenter);
                ITMUI.Local(coroa.rectTransform, 0, 214, 200, 40); ITMUI.Contorno(coroa, ITMUI.AzulEscuro, 3f); coroa.raycastTarget = false;
            }
            // as 3 rondas
            int rondas = ITMHistoria.Rondas(b, p);
            for (int k = 0; k < 3; k++)
            {
                var r = ITMUI.Img(raiz, "Ronda" + k, "Sprites/circulo", k < rondas ? ITMUI.Hex("3cc43a") : ITMUI.Hex("2a2f6a")); ITMUI.Local(r.rectTransform, (k - 1) * 70, -268, 54, 54); ITMUI.Contorno(r, ITMUI.AzulEscuro, 3f); r.raycastTarget = false;
                var tr = ITMUI.Txt(r.transform, "T", (k + 1).ToString(), 26, Color.white, TextAnchor.MiddleCenter); ITMUI.Encher(tr.rectTransform); tr.raycastTarget = false;
            }
            if (!ITMHistoria.DesbloqueioAberto(b, p))
            {
                var tl = ITMUI.Img(raiz, "Fechado", "Sprites/pilula", new Color(0.03f, 0.04f, 0.18f, 0.88f)); ITMUI.Local(tl.rectTransform, 0, 120, 260, 60); tl.raycastTarget = false;
                var tlt = ITMUI.Txt(tl.transform, "T", "<color=#FFD23F>★</color> " + ITMHistoria.EstrelasPista(b, p) + " / " + ITMHistoria.EstrelasParaDesbloqueio(b, p) + (p == ITMHistoria.PistaBoss ? "<size=20>  · bioma " + ITMHistoria.EstrelasBioma(b) + "/" + ITMHistoria.EstrelasBiomaParaBoss(b) + "</size>" : ""), 30, Color.white, TextAnchor.MiddleCenter); ITMUI.Encher(tlt.rectTransform); tlt.raycastTarget = false;
            }
            anel.raycastTarget = true; var bt = anel.gameObject.AddComponent<Button>(); bt.transition = Selectable.Transition.None;
            System.Action aC = () => { ITMSons.Clique(); MostrarPista(b, p, ITMHistoria.EventoDesbloqueio); };
            Zona(anel.rectTransform, aC); var zC = zonasAcao[zonasAcao.Count - 1];
            bt.onClick.AddListener(() => zC());
            if (sel) pulsar.Add(raiz);
        }

        // um dos 4 modos à volta do personagem
        void BotaoModo(int k)
        {
            float[] xs = { 560, 560, 1360, 1360 }, ys = { 300, 610, 300, 610 };
            bool sel = e == k;
            var cor = ITMUI.Hex(ITMHistoria.CoresEvento[k]);
            var raiz = ITMUI.Novo(palco, "Modo" + k); ITMUI.PosC(raiz, xs[k], ys[k], 240, 260);
            float d = sel ? 210 : 180;
            var anel = ITMUI.Img(raiz, "Anel", "Sprites/circulo", sel ? ITMUI.Amarelo : Color.white); ITMUI.Local(anel.rectTransform, 0, 30, d, d); ITMUI.Contorno(anel, ITMUI.AzulEscuro, 5f);
            var disco = ITMUI.Img(raiz, "Disco", "Sprites/circulo", cor); ITMUI.Local(disco.rectTransform, 0, 30, d - 22, d - 22); disco.raycastTarget = false;
            var ic = ITMUI.Img(raiz, "Icone", ITMHistoria.IconesEvento[k], Color.white); ic.preserveAspect = true; ITMUI.Local(ic.rectTransform, 0, 30, d * 0.55f, d * 0.55f); ic.raycastTarget = false;
            var tn = ITMUI.Txt(raiz, "Nome", ITMHistoria.NomesEvento[k], 24, Color.white, TextAnchor.MiddleCenter); ITMUI.Local(tn.rectTransform, 0, -88, 240, 30); ITMUI.Contorno(tn, ITMUI.AzulEscuro, 3f); ITMUI.UmaLinha(tn, 24, 12); tn.raycastTarget = false;
            var te = ITMUI.Txt(raiz, "Estrelas", ITMHistoriaCorrida.Estrelas(ITMHistoria.Estrelas(b, p, k)), 40, Color.white, TextAnchor.MiddleCenter); ITMUI.Local(te.rectTransform, 0, -122, 240, 44); ITMUI.Contorno(te, ITMUI.AzulEscuro, 3f); te.raycastTarget = false;
            anel.raycastTarget = true; var bt = anel.gameObject.AddComponent<Button>(); bt.transition = Selectable.Transition.None;
            int kk = k;
            System.Action aM = () => { ITMSons.Clique(); MostrarPista(b, p, kk); };
            Zona(anel.rectTransform, aM); var zM = zonasAcao[zonasAcao.Count - 1];
            bt.onClick.AddListener(() => zM());
            if (sel) pulsar.Add(raiz);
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
            ITMSons.Fanfarra();
            ITMHistoria.Comecar(b, p, e);
        }

        void AbrirGaragem() { ITMSons.Clique(); AbrirGaragem(false); }

        void AbrirGaragem(bool doMundo)
        {
            int bb = b, pp = p, ee = e;
            ITMGaragemTeste.FiltroKarts = ITMHistoria.Biomas[b].karts;
            ITMGaragemTeste.TemaBioma = b;
            ITMHistoria.B = b;
            ITMHistoria.KartDoBioma();   // garante que o kart escolhido é deste bioma (e que tens pelo menos um)
            Destroy(palco.parent.gameObject);
            System.Action irPista = () =>
            {
                ITMGaragemTeste.FiltroKarts = null; ITMGaragemTeste.TemaBioma = -1;
                var ui = Criar(); ui.MostrarPista(bb, pp, ee);
            };
            System.Action voltar = doMundo ? (System.Action)(() =>
            {
                ITMGaragemTeste.FiltroKarts = null; ITMGaragemTeste.TemaBioma = -1;
                var ui = Criar(); ui.MostrarMundo();
            }) : irPista;
            ITMGaragemTeste.Abrir(id => irPista());   // JOGAR na garagem → os modos da pista
            ITMGaragemTeste.AoVoltar = voltar;        // voltar → de onde se veio (mundo ou pista)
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
            // V2.1i: plano B para o clique nos cartões (mesmo que algum gráfico por cima apanhe o rato)
            if (Input.GetMouseButtonDown(0) && RatoLivre())
                for (int i = zonas.Count - 1; i >= 0; i--)
                    if (zonas[i] != null && RectTransformUtility.RectangleContainsScreenPoint(zonas[i], Input.mousePosition, null)) { zonasAcao[i](); return; }
            if (Input.GetKeyDown(KeyCode.Escape)) { if (emPista) MostrarMundo(); else if (!naEscolha) MostrarEscolha(); else SceneManager.LoadScene(ITMMenuPrincipal.Cena); return; }
            if (emPista)
            {
                if ((Input.GetKeyDown(KeyCode.RightArrow) || Input.GetKeyDown(KeyCode.D)) && p < ITMHistoria.NPistas - 1) MostrarPista(b, p + 1, -1);
                else if ((Input.GetKeyDown(KeyCode.LeftArrow) || Input.GetKeyDown(KeyCode.A)) && p > 0) MostrarPista(b, p - 1, -1);
                else if (Input.GetKeyDown(KeyCode.Return) || Input.GetKeyDown(KeyCode.KeypadEnter)) Ir();
                else if (Input.GetKeyDown(KeyCode.Tab)) MostrarPista(b, p, (e + 1) % ITMHistoria.NEventos);
            }
        }
    }
}
