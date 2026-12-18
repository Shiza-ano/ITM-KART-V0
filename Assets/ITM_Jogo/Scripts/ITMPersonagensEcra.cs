using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // v0.9o ECRÃ DE PERSONAGENS (abre no botão do piloto da GARAGEM), no estilo dos ecrãs novos:
    //  - à esquerda as cartas pela ordem de raridade, 15 por página (2 páginas), as fechadas com cadeado;
    //  - ao meio o piloto em 3D a rodar (faz o emote exclusivo quando carregas em VER EMOTE);
    //  - à direita a ficha: raridade, título, frase, PODER, maestria e fama, versões (normal / prateada / dourada),
    //    emote exclusivo; botões COMPRAR / ESCOLHER e VERSÃO.
    // Setas ou clique para mudar de piloto, ENTER escolhe, ESC volta.
    public class ITMPersonagensEcra : MonoBehaviour
    {
        public System.Action aoFechar;
        RectTransform palco, ficha;
        readonly List<Image> cartas = new List<Image>();
        readonly List<Outline> molduras = new List<Outline>();
        readonly List<GameObject> cadeados = new List<GameObject>();
        int[] ordem;
        int sel;   // posição na ordem
        Transform estudio, suporte;
        Camera cam;
        RenderTexture rt;
        float rodar;
        Text tAviso; float avisoT;
        GameObject btEmote;

        // aoEscolher: na garagem, ESCOLHER devolve o piloto e fecha (no 2 jogadores cada garagem guarda o seu)
        System.Action<int> aoEscolher;
        int escolhido;
        const int PorPagina = 12, Colunas = 4;   // v0.9p: 12 + 10 (22 personagens)
        int pagina;
        Text tPagina;

        public static ITMPersonagensEcra Abrir(int pilotoAtual = -1, System.Action<int> aoEscolher = null)
        {
            Canvas cv;
            ITMUI.NovoCanvas("UI Personagens", 60, out cv);
            var e = cv.gameObject.AddComponent<ITMPersonagensEcra>();
            e.aoEscolher = aoEscolher;
            e.escolhido = pilotoAtual >= 0 ? pilotoAtual : Mathf.Clamp(PlayerPrefs.GetInt("ITM_Piloto", 0), 0, ITMElenco.Total - 1);
            e.Montar(cv);
            return e;
        }

        int Id { get { return ITMSkins.Atual(ordem[sel]); } }   // a skin escolhida da base selecionada

        // v0.9o TRANSIÇÃO: o ecrã aparece a desvanecer, as cartas entram da esquerda (uma a uma), a ficha da direita e
        // o piloto sobe do chão; ao sair desvanece.
        CanvasGroup grupo;
        float tEntrada, tSaida = -1f;
        void Animar()
        {
            float dt = Time.unscaledDeltaTime;
            if (tSaida >= 0f)
            {
                tSaida += dt;
                grupo.alpha = 1f - Mathf.Clamp01(tSaida / 0.18f);
                if (tSaida >= 0.18f) Destroy(gameObject);
                return;
            }
            tEntrada += dt;
            grupo.alpha = Mathf.Clamp01(tEntrada / 0.2f);
            for (int i = 0; i < cartas.Count; i++)
            {
                if (!cartas[i].gameObject.activeSelf) continue;
                float u = Mathf.Clamp01((tEntrada - 0.04f * (i % PorPagina)) / 0.3f);
                float e = 1f - Mathf.Pow(1f - u, 3f);
                var rt = cartas[i].rectTransform;
                if (!posCartas.ContainsKey(i)) posCartas[i] = rt.anchoredPosition;
                rt.anchoredPosition = posCartas[i] + new Vector2(-260f * (1f - e), 0f);
            }
            if (ficha != null)
            {
                float u = Mathf.Clamp01((tEntrada - 0.1f) / 0.35f), e = 1f - Mathf.Pow(1f - u, 3f);
                if (!fichaPos0Feita) { fichaPos0 = ficha.anchoredPosition; fichaPos0Feita = true; }
                ficha.anchoredPosition = fichaPos0 + new Vector2(360f * (1f - e), 0f);
            }
            if (suporte != null) suporte.localPosition = new Vector3(0f, -1.5f * Mathf.Pow(1f - Mathf.Clamp01(tEntrada / 0.45f), 2f), 0f);
        }
        readonly Dictionary<int, Vector2> posCartas = new Dictionary<int, Vector2>();
        Vector2 fichaPos0; bool fichaPos0Feita;

        void Montar(Canvas cv)
        {
            palco = (RectTransform)cv.transform.Find("Palco");
            ITMEstiloUI.Fundo(cv.transform, ITMUI.Hex("B060FF"));
            grupo = cv.gameObject.AddComponent<CanvasGroup>(); grupo.alpha = 0f;   // v0.9o: entra com transição
            ITMEstiloUI.Titulo(palco, "PERSONAGENS", 960, 62, 64).color = ITMUI.Amarelo;
            ordem = ITMClasses.OrdemBases;   // v0.9o: só as 24 bases (as skins trocam-se no botão SKIN)
            if (!ITMSkins.EBase(escolhido)) ITMSkins.Escolher(escolhido);
            sel = Mathf.Max(0, System.Array.IndexOf(ordem, ITMSkins.Base(escolhido)));
            pagina = sel / PorPagina;

            // grelha de cartas: 5 colunas x 3 linhas por página (2 páginas), com setas por baixo
            ITMEstiloUI.Painel(palco, 40, 120, 800, 950, ITMUI.Hex("B060FF"));
            for (int i = 0; i < ordem.Length; i++)
            {
                int k = i, id = ordem[i], j = i % PorPagina;
                float x = 160 + (j % Colunas) * 170, y = 290 + (j / Colunas) * 210;
                int sk = ITMSkins.Atual(id);
                var b = ITMUI.Botao(palco, "Carta" + id, ITMVariantes.Carta(sk, ITMVariantes.Escolhida(sk)), Color.white, "", 0, Color.white, () => Escolher(k));
                ITMUI.PosC((RectTransform)b.transform, x, y, 148, 180);
                foreach (var sh in b.GetComponents<Shadow>()) if (!(sh is Outline)) Destroy(sh);
                var ol = b.gameObject.AddComponent<Outline>();
                ol.effectColor = ITMUI.Amarelo; ol.effectDistance = new Vector2(5f, -5f); ol.enabled = false;
                cartas.Add(b.GetComponent<Image>()); molduras.Add(ol);
                ITMBrilhoCarta.Por(b.GetComponent<Image>(), () => ITMVariantes.Escolhida(ITMSkins.Atual(id)) == ITMVariantes.Ouro);   // v0.9p
                var cad = ITMUI.Img(b.transform, "Cadeado", "Sprites/icone_cadeado", Color.white); cad.preserveAspect = true;
                ITMUI.Local(cad.rectTransform, 0, 8, 64, 64);
                cadeados.Add(cad.gameObject);
            }
            int nPag = (ordem.Length + PorPagina - 1) / PorPagina;
            var ant = ITMUI.Botao(palco, "PagAnt", "Sprites/hexagono", ITMUI.Amarelo, "‹", 54, ITMUI.AzulEscuro, () => MudarPagina(-1));
            ITMUI.PosC((RectTransform)ant.transform, 260, 895, 130, 76);
            var seg = ITMUI.Botao(palco, "PagSeg", "Sprites/hexagono", ITMUI.Amarelo, "›", 54, ITMUI.AzulEscuro, () => MudarPagina(1));
            ITMUI.PosC((RectTransform)seg.transform, 580, 895, 130, 76);
            tPagina = ITMUI.Txt(palco, "Pagina", "", 34, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(tPagina.rectTransform, 420, 895, 180, 50); ITMUI.Contorno(tPagina, ITMUI.AzulEscuro, 3f);
            if (nPag <= 1) { ant.gameObject.SetActive(false); seg.gameObject.SetActive(false); }

            // estúdio 3D (o piloto a rodar)
            CriarEstudio();
            var vista = ITMUI.Novo(palco, "Vista3D");
            ITMUI.PosC(vista, 1105, 540, 520, 780);
            var raw = vista.gameObject.AddComponent<RawImage>(); raw.texture = rt; raw.raycastTarget = false;

            ficha = ITMUI.Novo(palco, "Ficha");
            ITMUI.Pos(ficha, 1380, 120, 1890, 950);

            var voltar = ITMUI.Botao(palco, "Voltar", "Sprites/hexagono", ITMUI.Laranja, "VOLTAR", 34, ITMUI.AzulEscuro, Fechar);
            ITMUI.PosC((RectTransform)voltar.transform, 1105, 1010, 280, 80);
            tAviso = ITMUI.Txt(palco, "Aviso", "", 46, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(tAviso.rectTransform, 1105, 170, 700, 110); ITMUI.Contorno(tAviso, ITMUI.AzulEscuro, 4f);
            Atualizar(true);
        }

        void Avisar(string s) { tAviso.text = s; avisoT = 2.2f; }

        void MudarPagina(int d)
        {
            int nPag = (ordem.Length + PorPagina - 1) / PorPagina;
            pagina = (pagina + d + nPag) % nPag;
            sel = Mathf.Clamp(pagina * PorPagina + sel % PorPagina, 0, ordem.Length - 1);
            ITMSons.Passar();
            Atualizar(true);
        }

        void Escolher(int k)
        {
            if (k == sel) { Selecionar(); return; }
            sel = k; ITMSons.Clique(); Atualizar(true);
            ITMVozes.Tocar(Id, "esc", true);   // v0.9v: a personagem fala quando a escolhes
        }

        // ------------------------------------------------------------ ficha
        void Atualizar(bool trocouPiloto)
        {
            int id = Id;
            pagina = sel / PorPagina;
            if (tPagina != null) tPagina.text = (pagina + 1) + " / " + ((ordem.Length + PorPagina - 1) / PorPagina);
            for (int i = 0; i < ordem.Length; i++)
            {
                int pid = ITMSkins.Atual(ordem[i]);
                cartas[i].gameObject.SetActive(i / PorPagina == pagina);
                bool aberto = ITMLoja.PilotoDesbloqueado(pid);
                molduras[i].enabled = i == sel;
                cartas[i].transform.localScale = Vector3.one * (i == sel ? 1.08f : 1f);
                cartas[i].color = aberto ? Color.white : new Color(0.45f, 0.45f, 0.5f);
                cadeados[i].SetActive(!aberto);
                cartas[i].sprite = ITMUI.Spr(ITMVariantes.Carta(pid, ITMVariantes.Escolhida(pid)));
            }
            if (trocouPiloto) PorPiloto(id, -1);

            for (int i = ficha.childCount - 1; i >= 0; i--) Destroy(ficha.GetChild(i).gameObject);
            bool tem = ITMLoja.PilotoDesbloqueado(id);
            var cor = ITMClasses.CorRaridade(id);
            var fundo = ITMUI.Img(ficha, "Fundo", "Sprites/painel", new Color(0.071f, 0.078f, 0.165f, 0.92f));
            ITMUI.Encher(fundo.rectTransform); ITMUI.Contorno(fundo, cor, 4f);
            float y = 0f;
            System.Func<string, int, Color, float, Text> L = (s, tam, c, alt) =>
            {
                var t = ITMUI.Txt(ficha, "L", s, tam, c, TextAnchor.UpperLeft);
                var r = t.rectTransform; r.anchorMin = new Vector2(0, 1); r.anchorMax = new Vector2(1, 1); r.pivot = new Vector2(0.5f, 1);
                r.offsetMin = new Vector2(28, 0); r.offsetMax = new Vector2(-28, 0); r.sizeDelta = new Vector2(-56, alt); r.anchoredPosition = new Vector2(0, -24 - y);
                y += alt;
                return t;
            };
            var nome = L(ITMElenco.Nomes[id].ToUpperInvariant(), 52, Color.white, 64); ITMUI.UmaLinha(nome, 52, 26); ITMUI.Contorno(nome, ITMUI.AzulEscuro, 3f);
            var sub = L("<color=#" + ColorUtility.ToHtmlStringRGB(cor) + ">" + ITMClasses.NomeRaridade(id) + "</color>  ·  " + ITMMaestria.Titulo(id) +
              (ITMSkins.Quantas(id) > 1 ? "  ·  SKIN " + (ITMSkins.Indice(id) + 1) + "/" + ITMSkins.Quantas(id) : ""), 26, ITMUI.Amarelo, 40);
            ITMUI.UmaLinha(sub, 26, 14);   // v0.9q: numa linha só (no João o Limpo passava para baixo da descrição)
            var frase = L(id < ITMSelecaoPersonagem.Descricoes.Length ? ITMSelecaoPersonagem.Descricoes[id] : "", 24, new Color(1, 1, 1, 0.85f), 66);
            frase.fontStyle = FontStyle.Italic;
            y += 10;
            var pd = ITMPoderes.De(id);
            var tp = L("PODER", 24, ITMUI.Laranja, 32); ITMUI.Contorno(tp, ITMUI.AzulEscuro, 2f);
            var ico = ITMUI.Img(ficha, "IcPoder", ITMPoderes.Icone(id), Color.white); ico.preserveAspect = true;   // v0.9o: ícone do piloto
            if (ico.sprite == null) ico.sprite = ITMUI.Spr(ITMItens.Icone(pd.icone));
            var ir = ico.rectTransform; ir.anchorMin = ir.anchorMax = new Vector2(0, 1); ir.pivot = new Vector2(0, 1);
            ir.sizeDelta = new Vector2(64, 64); ir.anchoredPosition = new Vector2(28, -24 - y);
            var tpn = ITMUI.Txt(ficha, "Poder", pd.nome + "\n<size=22>" + pd.desc + "</size>", 30, Color.white, TextAnchor.MiddleLeft);
            var pr = tpn.rectTransform; pr.anchorMin = pr.anchorMax = new Vector2(0, 1); pr.pivot = new Vector2(0, 1);
            pr.sizeDelta = new Vector2(380, 70); pr.anchoredPosition = new Vector2(104, -21 - y);
            y += 82;

            int nv = ITMMaestria.Nivel(id), xp = ITMMaestria.XP(id);
            var tm = L("MAESTRIA " + nv + "/5" + (nv < 5 ? "  ·  " + xp + "/" + ITMMaestria.XPNivel[nv + 1] + " XP" : "  ·  MÁXIMA") +
                       (ITMFama.Nivel(id) > 0 ? "   <color=#" + ITMFama.Cores[ITMFama.Nivel(id)] + ">" + ITMFama.Nomes[ITMFama.Nivel(id)] + "</color>" : ""), 24, ITMUI.Laranja, 34);
            ITMUI.Contorno(tm, ITMUI.AzulEscuro, 2f);
            var barra = ITMUI.Img(ficha, "Barra", "Sprites/pilula", new Color(1, 1, 1, 0.15f));
            var br = barra.rectTransform; br.anchorMin = br.anchorMax = new Vector2(0, 1); br.pivot = new Vector2(0, 1);
            br.sizeDelta = new Vector2(454, 22); br.anchoredPosition = new Vector2(28, -24 - y);
            var enche = ITMUI.Img(barra.transform, "Enche", "Sprites/pilula", ITMUI.Amarelo);
            var er = enche.rectTransform; er.anchorMin = new Vector2(0, 0); er.anchorMax = new Vector2(nv >= 5 ? 1f : Mathf.Clamp01(ITMMaestria.Progresso(id)), 1); er.offsetMin = er.offsetMax = Vector2.zero;
            y += 30;
            L(nv < 5 ? "próximo: " + ITMMaestria.Recompensas[nv + 1] : "todas as recompensas de maestria", 20, new Color(1, 1, 1, 0.75f), 34);

            // versões
            var tv = L("VERSÕES", 24, ITMUI.Laranja, 32); ITMUI.Contorno(tv, ITMUI.AzulEscuro, 2f);
            int esc = ITMVariantes.Escolhida(id);
            int col = 0;
            for (int v = 0; v < ITMVariantes.Total; v++)   // v0.9p: as versões numa fila (normal, prata, ouro, possuído, equipa dino, equipa magma)
            {
                if (!ITMVariantes.Existe(id, v)) continue;
                bool ok = ITMVariantes.Desbloqueada(id, v);
                var c = ITMUI.Img(ficha, "Versao" + v, ITMVariantes.Carta(id, v), ok ? Color.white : new Color(0.35f, 0.35f, 0.4f));
                if (c.sprite == null) c.sprite = ITMUI.Spr(ITMVariantes.Carta(id, 0));
                var cr = c.rectTransform; cr.anchorMin = cr.anchorMax = new Vector2(0, 1); cr.pivot = new Vector2(0, 1);
                cr.sizeDelta = new Vector2(66, 80); cr.anchoredPosition = new Vector2(30 + (col++) * 78, -24 - y);
                if (v == ITMVariantes.Ouro && ok) ITMBrilhoCarta.Por(c);   // a carta dourada brilha
                if (v == esc) { var o = c.gameObject.AddComponent<Outline>(); o.effectColor = ITMUI.Amarelo; o.effectDistance = new Vector2(3f, -3f); }
                var tt = ITMUI.Txt(c.transform, "N", ITMVariantes.Nome(id, v).Replace(" ", "\n"), 12, ok ? Color.white : new Color(1, 1, 1, 0.55f), TextAnchor.UpperCenter);
                var trr = tt.rectTransform; trr.anchorMin = new Vector2(0.5f, 0); trr.anchorMax = new Vector2(0.5f, 0); trr.pivot = new Vector2(0.5f, 1);
                trr.sizeDelta = new Vector2(78, 32); trr.anchoredPosition = new Vector2(0, -2);
                ITMUI.Contorno(tt, ITMUI.AzulEscuro, 2f);
            }
            y += 122;
            for (int v = 1; v < ITMVariantes.Total; v++)
                if (ITMVariantes.Existe(id, v) && !ITMVariantes.Desbloqueada(id, v)) { var lt = L("<color=#C9A6FF>" + ITMVariantes.Nome(id, v) + ":</color> " + ITMVariantes.ComoDesbloquear(id, v), 16, new Color(1, 1, 1, 0.8f), 46); lt.resizeTextForBestFit = true; lt.resizeTextMinSize = 12; lt.resizeTextMaxSize = 16; break; }

            int ex = ITMEmote.Exclusivo(id);
            bool exOk = ITMMaestria.EmoteExclusivo(id);
            var tEx = L("EMOTE EXCLUSIVO: <color=#FFD23F>" + ITMEmote.Nome(ex) + "</color>" + (exOk ? "" : "  <size=20>(maestria 4)</size>"), 24, Color.white, 40);
            ITMUI.UmaLinha(tEx, 24, 12);   // V2.1r: no .exe partia em 2 linhas e ficava por cima do "ESPECIAL"

            // botões em baixo da ficha
            bool especial = !tem && ITMDesbloqueios.Especial(id);
            if (especial) { var tEsp = L("<color=#C9A6FF>ESPECIAL: " + ITMDesbloqueios.Texto(id) + "</color>", 22, Color.white, 52); tEsp.resizeTextForBestFit = true; tEsp.resizeTextMinSize = 13; tEsp.resizeTextMaxSize = 22; }   // V2.1r: cabe em 2 linhas
            string tPrincipal = tem ? (escolhido == id ? "ESCOLHIDO ✔" : "ESCOLHER") : especial ? "MODO HISTÓRIA" : !ITMSkins.EBase(id) ? "SKIN · " + ITMGemas.PrecoSkin(id) + " JOIAS" : "COMPRAR " + ITMLoja.PrecoDoPiloto(id);
            var bp = ITMUI.Botao(ficha, "Principal", "Sprites/hexagono", tem ? ITMUI.Hex("3cc43a") : ITMUI.Amarelo, tPrincipal, 32, tem ? Color.white : ITMUI.AzulEscuro, Selecionar);
            var bpr = (RectTransform)bp.transform; bpr.anchorMin = bpr.anchorMax = new Vector2(0.5f, 0); bpr.pivot = new Vector2(0.5f, 0);
            bpr.sizeDelta = new Vector2(300, 80); bpr.anchoredPosition = new Vector2(-95, 22);
            var bv = ITMUI.Botao(ficha, "Versao", "Sprites/hexagono", ITMUI.Hex("2F6BEA"), "VERSÃO ›", 26, Color.white, TrocarVersao);
            var bvr = (RectTransform)bv.transform; bvr.anchorMin = bvr.anchorMax = new Vector2(0.5f, 0); bvr.pivot = new Vector2(0.5f, 0);
            bvr.sizeDelta = new Vector2(180, 80); bvr.anchoredPosition = new Vector2(150, 22);
            var be = ITMUI.Botao(palco, "VerEmote", "Sprites/hexagono", ITMUI.Hex("B060FF"), "VER EMOTE", 26, Color.white, () => PorPiloto(Id, exOk ? ex : -2));
            ITMUI.PosC((RectTransform)be.transform, 1105, 935, 240, 70);
            if (btEmote != null) Destroy(btEmote);
            btEmote = be.gameObject;
            // v0.9o: botão SKIN (só nas personagens que têm skins)
            if (btSkin != null) Destroy(btSkin);
            if (ITMSkins.Quantas(id) > 1)
            {
                var proxima = ITMSkins.Seguinte(id);
                var bs = ITMUI.Botao(palco, "Skin", "Sprites/hexagono", ITMUI.Laranja, "SKIN › " + ITMElenco.Nomes[proxima].ToUpperInvariant(), 24, ITMUI.AzulEscuro, TrocarSkin);
                ITMUI.PosC((RectTransform)bs.transform, 1105, 862, 400, 64);
                btSkin = bs.gameObject;
            }
        }

        void Selecionar()
        {
            int id = Id;
            if (!ITMLoja.PilotoDesbloqueado(id) && ITMDesbloqueios.Especial(id)) { ITMSons.Erro(); Avisar(ITMDesbloqueios.Texto(id).ToUpperInvariant()); return; }
            if (!ITMLoja.PilotoDesbloqueado(id))
            {
                // V2.1r: confirmar antes de gastar
                bool skin = !ITMSkins.EBase(id);
                bool chega = skin ? ITMGemas.Joias >= ITMGemas.PrecoSkin(id) : ITMLoja.Moedas >= ITMLoja.PrecoDoPiloto(id);
                if (chega && (confirmarCompra != id || Time.unscaledTime > confirmarCompraAte))
                {
                    confirmarCompra = id; confirmarCompraAte = Time.unscaledTime + 5f; ITMSons.Passar();
                    Avisar("COMPRAR " + ITMElenco.Nomes[id].ToUpperInvariant() + " POR " + (skin ? ITMGemas.PrecoSkin(id) + " JOIAS" : ITMLoja.PrecoDoPiloto(id) + " MOEDAS") + "?\n<size=30>carrega outra vez para confirmar</size>");
                    return;
                }
                confirmarCompra = -1;
                if (!ITMLoja.ComprarPiloto(id)) { ITMSons.Erro(); Avisar(!ITMSkins.EBase(id) ? "FALTAM JOIAS (" + ITMGemas.PrecoSkin(id) + ")" : "FALTAM MOEDAS (" + ITMLoja.PrecoDoPiloto(id) + ")"); return; }
                ITMSons.Compra(); Avisar(ITMElenco.Nomes[id].ToUpperInvariant() + " É TEU!");
            }
            else ITMSons.Clique();
            escolhido = id;
            if (aoEscolher != null) { var a = aoEscolher; aoEscolher = null; a(id); Fechar(); return; }   // garagem: volta com este piloto
            Avisar("PILOTO ESCOLHIDO");
            ITMVozes.Tocar(id, "esc", true);
            PlayerPrefs.SetInt("ITM_Piloto", id); PlayerPrefs.Save();
            Atualizar(false);
        }

        GameObject btSkin;
        void TrocarSkin()
        {
            int nova = ITMSkins.Seguinte(Id);
            ITMSkins.Escolher(nova);
            ITMSons.Passar();
            if (!ITMVozes.Tocar(nova, "esc", true)) ITMVozes.Tocar(ITMSkins.Base(nova), "esc", true);   // V2.1r: fala ao trocar de skin
            Avisar(ITMElenco.Nomes[nova].ToUpperInvariant() + (ITMLoja.PilotoDesbloqueado(nova) ? "" : "\n<size=30>skin por desbloquear</size>"));
            PorPiloto(nova, -1);
            Atualizar(false);
        }

        int confirmarPrata = -1; float confirmarAte; int confirmarCompra = -1; float confirmarCompraAte;
        void TrocarVersao()
        {
            int id = Id, atual = ITMVariantes.Escolhida(id), v = (atual + 1) % ITMVariantes.Total;
            // V2.1r: o PRATEADO já não se compra sozinho — 1.º clique pergunta, 2.º clique (em 5 s) confirma a compra
            if (v == ITMVariantes.Prata && !ITMVariantes.Desbloqueada(id, v))
            {
                if (confirmarPrata != id || Time.unscaledTime > confirmarAte)
                {
                    confirmarPrata = id; confirmarAte = Time.unscaledTime + 5f; ITMSons.Passar();
                    Avisar("PRATEADO: " + ITMVariantes.ComoDesbloquear(id, v).ToUpperInvariant() + "\n<size=30>carrega outra vez em VERSÃO para comprar</size>");
                    return;
                }
                confirmarPrata = -1;
                if (ITMVariantes.ComprarPrata(id)) ITMSons.Compra();
            }
            // v0.9p: passa à próxima versão desbloqueada (as 6 em roda)
            int volta = 0;
            while (!ITMVariantes.Desbloqueada(id, v) && volta++ < ITMVariantes.Total) v = (v + 1) % ITMVariantes.Total;
            if (v == atual && atual == ITMVariantes.Normal && !ITMVariantes.Desbloqueada(id, ITMVariantes.Prata)) { ITMSons.Erro(); Avisar("PRATEADO: " + ITMVariantes.ComoDesbloquear(id, ITMVariantes.Prata).ToUpperInvariant()); return; }
            ITMVariantes.Escolher(id, v);
            Avisar(ITMVariantes.Nome(id, v));
            PorPiloto(id, -1);
            Atualizar(false);
        }

        // ------------------------------------------------------------ 3D
        void CriarEstudio()
        {
            estudio = new GameObject("EstudioPersonagens").transform;
            estudio.position = new Vector3(0, -900, 0);
            rt = new RenderTexture(520, 780, 24, RenderTextureFormat.ARGB32) { antiAliasing = 4, name = "ITM_Personagens" };
            var cgo = new GameObject("CamaraPersonagens");
            cgo.transform.SetParent(estudio, false);
            cam = cgo.AddComponent<Camera>();
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(0, 0, 0, 0);
            cam.fieldOfView = 30f; cam.nearClipPlane = 0.1f; cam.farClipPlane = 40f;
            cam.targetTexture = rt;
            var alvo = estudio.position + new Vector3(0, 1.1f, 0);
            cam.transform.position = alvo + Quaternion.Euler(6, 0, 0) * Vector3.back * 6.4f;
            cam.transform.LookAt(alvo);
            var lgo = new GameObject("Luz"); lgo.transform.SetParent(estudio, false);
            lgo.transform.localRotation = Quaternion.Euler(35, -35, 0);
            var l = lgo.AddComponent<Light>(); l.type = LightType.Directional; l.intensity = 1.25f;
            suporte = new GameObject("Suporte").transform; suporte.SetParent(estudio, false);
        }

        // emote: -1 = parado a rodar · -2 = emote fechado (abana a cabeça) · >= 0 = esse emote
        void PorPiloto(int id, int emote)
        {
            for (int k = suporte.childCount - 1; k >= 0; k--) Destroy(suporte.GetChild(k).gameObject);
            if (emote == -2) { ITMSons.Erro(); Avisar("EMOTE EXCLUSIVO: MAESTRIA NÍVEL 4"); emote = -1; }
            var go = ITMElenco.Criar(id);
            if (go == null) return;
            var rig = go.GetComponent<ITMRig>();
            if (rig != null && rig.sentado) rig.Sentar(false);
            var t = go.transform;
            t.SetParent(suporte, false);
            // v0.9q: o tamanho conta só o CORPO (antes auras, auréolas, molduras, asas da versão e partículas entravam na
            // altura e essas personagens ficavam mais pequenas do que as outras)
            var rs = Corpo(go);
            if (rs.Count > 0)
            {
                Bounds b = rs[0].bounds; foreach (var r in rs) b.Encapsulate(r.bounds);
                t.localScale = Vector3.one * (2.2f / Mathf.Max(0.01f, b.size.y));
                b = rs[0].bounds; foreach (var r in rs) b.Encapsulate(r.bounds);
                Vector3 c = suporte.InverseTransformPoint(b.center);
                float baseY = suporte.InverseTransformPoint(b.min).y;
                t.localPosition -= new Vector3(c.x, baseY, c.z);
            }
            ITMVariantes.Aplicar(go, ITMVariantes.Escolhida(id), id);
            if (emote >= 0) { go.AddComponent<ITMEmote>().emote = emote; rodar = 0f; }
        }

        static System.Collections.Generic.List<Renderer> Corpo(GameObject go)
        {
            var l = new System.Collections.Generic.List<Renderer>();
            string[] fora = { "moldura", "tela", "aureola", "auréola", "halo", "aura", "imp", "versao", "contorno_", "brilhofx", "asa" };
            foreach (var r in go.GetComponentsInChildren<Renderer>())
            {
                if (r is ParticleSystemRenderer || r is TrailRenderer) continue;
                string n = r.name.ToLowerInvariant(); bool ok = true;
                foreach (var f in fora) if (n.StartsWith(f) || n.Contains(f)) { ok = false; break; }
                if (ok) l.Add(r);
            }
            if (l.Count == 0) l.AddRange(go.GetComponentsInChildren<Renderer>());
            return l;
        }

        bool aRodar; float yawManual = 180f, soltouT = -10f;

        void Update()
        {
            Animar();
            if (tSaida >= 0f) return;
            rodar += Time.deltaTime;
            // v0.9q: arrasta com o rato por cima da personagem para a rodar 360°; largada, volta sozinha a virar de um lado ao outro
            bool sobre = Input.mousePosition.x > Screen.width * 0.44f && Input.mousePosition.x < Screen.width * 0.71f && Input.mousePosition.y > Screen.height * 0.15f && Input.mousePosition.y < Screen.height * 0.82f;
            if (Input.GetMouseButtonDown(0) && sobre) { aRodar = true; }
            if (!Input.GetMouseButton(0)) { if (aRodar) soltouT = Time.time; aRodar = false; }
            if (aRodar) { yawManual -= Input.GetAxis("Mouse X") * 9f; soltouT = Time.time; }
            float auto = 180f + Mathf.Sin(rodar * 0.6f) * 40f;
            if (!aRodar && Time.time - soltouT > 2.5f) yawManual = Mathf.LerpAngle(yawManual, auto, Time.deltaTime * 2f);
            if (suporte != null) suporte.localRotation = Quaternion.Euler(0, yawManual, 0);
            if (avisoT > 0f) { avisoT -= Time.deltaTime; if (avisoT <= 0f) tAviso.text = ""; }
            if (Input.GetKeyDown(KeyCode.Escape)) { Fechar(); return; }
            int d = 0;
            if (Input.GetKeyDown(KeyCode.RightArrow) || Input.GetKeyDown(KeyCode.D)) d = 1;
            if (Input.GetKeyDown(KeyCode.LeftArrow) || Input.GetKeyDown(KeyCode.A)) d = -1;
            if (Input.GetKeyDown(KeyCode.DownArrow) || Input.GetKeyDown(KeyCode.S)) d = Colunas;
            if (Input.GetKeyDown(KeyCode.UpArrow) || Input.GetKeyDown(KeyCode.W)) d = -Colunas;
            if (d != 0) { sel = Mathf.Clamp(sel + d, 0, ordem.Length - 1); ITMSons.Clique(); Atualizar(true); }
            if (Input.GetKeyDown(KeyCode.Return)) Selecionar();
            if (Input.GetKeyDown(KeyCode.K) && ITMSkins.Quantas(Id) > 1) TrocarSkin();
        }

        public void Fechar()
        {
            if (tSaida >= 0f) return;
            if (aoFechar != null) aoFechar();
            tSaida = 0f;   // desvanece e depois destrói-se (Animar)
        }

        void OnDestroy()
        {
            if (cam != null) cam.targetTexture = null;
            if (rt != null) rt.Release();
            if (estudio != null) Destroy(estudio.gameObject);
        }
    }
}
