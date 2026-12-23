using System.Collections.Generic;
using ITMPersonagens;
using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // HUD de corrida ao estilo SuperTuxKart:
    //  - retratos dos pilotos pela ordem da corrida (à esquerda);
    //  - minimapa com os karts (canto inferior esquerdo);
    //  - velocímetro (canto inferior direito);
    //  - caixa do power-up (em cima, ao centro);
    //  - aviso da música que está a tocar (em baixo, ao centro).
    public class ITMHud : MonoBehaviour
    {
        public ITMPista pista;
        // v0.9o: o mesmo HUD serve o jogador 2 (ecrã dividido): alvo = kart que este HUD mostra, jogadorN = 1 ou 2
        public ArcadeKart alvo;
        public int jogadorN = 1;
        ArcadeKart Eu { get { return alvo != null ? alvo : pista.KartJogador; } }
        int PilotoEu(ArcadeKart k)
        {
            if (k == pista.KartJogador) return PlayerPrefs.GetInt("ITM_Piloto", 0);
            if (k == pista.KartJogador2) return PlayerPrefs.GetInt(ITMMultijogador.ChavePiloto2, 0);
            return ITMPista.PilotoDe(k);
        }

        RectTransform raiz;
        // retratos
        class Linha { public RectTransform rt; public Image foto, fundo, circ; public Text num, nome; public ArcadeKart kart; public int id = -2; }
        readonly List<Linha> linhas = new List<Linha>();
        float proxRetratos;
        // minimapa
        RectTransform mapa;
        readonly Dictionary<ArcadeKart, RectTransform> pontosMapa = new Dictionary<ArcadeKart, RectTransform>();
        Vector2 mapaMin, mapaMax;
        const float TamMapa = 290f;
        // velocímetro
        Image arco; Text tVel;
        // item
        Image icoItem, caixaItem, enchItem; Text tItem, tPronto;
        ITMItens.Item itemMostrado = (ITMItens.Item)(-1);
        int cargasMostradas = -1;
        // música
        RectTransform toast; float toastT;
        // tempo de corrida (e recorde no contra-relógio)
        Text tTempo;
        float recorde;

        public void Montar(Canvas cv)
        {
            raiz = (RectTransform)cv.transform;
            if (pista.fimIdx <= 0) MontarMinimapa();   // v0.9m: nos mapas A-B não há minimapa (há a barra de progresso)
            MontarVelocimetro();
            MontarItem();
            if (jogadorN == 1) MontarMusica();
            MontarTempo();
            MontarVoltas();
            if (jogadorN <= 1 && !ITMMultijogador.Ativo) { var lv = gameObject.AddComponent<ITMLinhasVelocidade>(); lv.raiz = raiz; lv.hud = this; }   // v0.9o
        }
        public KartGame.KartSystems.ArcadeKart KartDoHud { get { return Eu; } }

        // ------------------------------------------------------------ voltas (indicador grande, v0.6.1)
        Text tVolta; Image fVolta; int voltaMostrada; float voltaPop;
        void MontarVoltas()
        {
            fVolta = ITMUI.Img(raiz, "Voltas", "Sprites/pilula", new Color(0.071f, 0.078f, 0.165f, 0.85f));
            Canto(fVolta.rectTransform, new Vector2(1, 0), new Vector2(-30, 428), new Vector2(240, 76));
            fVolta.pixelsPerUnitMultiplier = 128f / 84f;
            tVolta = ITMUI.Txt(fVolta.rectTransform, "T", "", 44, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Encher(tVolta.rectTransform);
            ITMUI.Contorno(tVolta, ITMUI.AzulEscuro, 3);
        }

        int voltaTexto = -99;
        static readonly Color corVoltaNormal = new Color(0.071f, 0.078f, 0.165f, 0.85f);
        void AtualizarVoltas()
        {
            if (tVolta == null || Eu == null) return;
            int total = pista.voltas, v = pista.Volta(Eu);
            bool acabou = jogadorN == 2 ? pista.Terminou(Eu) : pista.JogadorTerminou;
            if (v != voltaMostrada)
            {
                if (voltaMostrada > 0 && !acabou)
                {
                    voltaPop = 1f;
                    string msg = v >= total ? "VOLTA FINAL!" : "VOLTA " + v + "!";
                    if (jogadorN == 2) ITMMultijogador.Mensagem2(msg); else ITMPista.Mensagem(msg);
                    ITMSons.Passar();
                }
                voltaMostrada = v;
            }
            bool ultima = v >= total && !acabou;
            // v0.6.4: só mexe no texto / cor / tamanho quando mudam (cada mudança obriga o Canvas a refazer-se)
            int chave = acabou ? -1 : v;
            if (chave != voltaTexto) { voltaTexto = chave; tVolta.text = acabou ? "<color=#FFD23F>META!</color>" : "VOLTA <color=#FFD23F>" + v + "</color><size=30>/" + total + "</size>"; }
            if (ultima) fVolta.color = Color.Lerp(new Color(0.55f, 0.08f, 0.12f, 0.9f), new Color(0.85f, 0.15f, 0.2f, 0.9f), Mathf.PingPong(Time.time * 2f, 1f));
            else if (fVolta.color != corVoltaNormal) fVolta.color = corVoltaNormal;
            if (voltaPop > 0f || fVolta.rectTransform.localScale.x != 1f)
            {
                voltaPop = Mathf.MoveTowards(voltaPop, 0f, Time.deltaTime * 2.5f);
                fVolta.rectTransform.localScale = Vector3.one * (1f + 0.35f * voltaPop);
            }
        }

        void MontarTempo()
        {
            // nas corridas normais o Karting já mostra o tempo de cada volta (em cima à direita);
            // só no contra-relógio aparece a nossa caixa com o recorde, à esquerda, por baixo do retrato
            if (!ITMModo.ContraRelogio) return;
            var f = ITMUI.Img(raiz, "Tempo", "Sprites/pilula", new Color(0.071f, 0.078f, 0.165f, 0.75f));
            Canto(f.rectTransform, new Vector2(0, 1), new Vector2(24, -340), new Vector2(360, 150));
            f.pixelsPerUnitMultiplier = 128f / 66f;
            tTempo = ITMUI.Txt(f.rectTransform, "T", "", 34, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Encher(tTempo.rectTransform);
            tTempo.lineSpacing = 0.9f;
            if (ITMModo.ContraRelogio) recorde = ITMContraRelogio.Recorde(UnityEngine.SceneManagement.SceneManager.GetActiveScene().name);
        }

        void AtualizarTempo()
        {
            if (tTempo == null) return;
            string s = "<color=#FFD23F>TEMPO</color> " + ITMProgresso.Tempo(ITMPista.TempoCorrida);
            if (ITMModo.ContraRelogio) s += "\n<size=24>RECORDE " + ITMProgresso.Tempo(recorde) + "</size>";
            float alvoA; string quemA;   // v0.9o: tempo do amigo que te desafiou (código)
            if (ITMModo.ContraRelogio && ITMDesafioAmigo.Alvo(UnityEngine.SceneManagement.SceneManager.GetActiveScene().name, out alvoA, out quemA))
                s += "\n<size=24><color=#7FE7FF>ALVO " + quemA + " " + ITMProgresso.Tempo(alvoA) + "</color></size>";
            // v0.9o: diferença para o fantasma, em direto (verde = à frente do recorde, vermelho = atrás)
            float dif;
            if (ITMModo.ContraRelogio && ITMFantasma.Atual != null && Eu != null && ITMPista.TempoCorrida > 1f && ITMFantasma.Atual.Diferenca(Eu.transform.position, out dif))
                s += "\n<size=30><color=#" + (dif <= 0f ? "7CFF8A" : "FF5A5A") + ">FANTASMA " + (dif <= 0f ? "-" : "+") + Mathf.Abs(dif).ToString("0.00") + " s</color></size>";
            // v0.9o: o rival desta corrida (ver ITMRival)
            if (jogadorN <= 1) { ITMRival.Atualizar(); string rv = ITMRival.Linha(Eu); if (rv.Length > 0) s += "\n<size=24><color=#FF6A6A>" + rv + "</color></size>"; }
            tTempo.text = s;
        }

        static RectTransform Canto(RectTransform r, Vector2 ancora, Vector2 pos, Vector2 tam)
        {
            r.anchorMin = r.anchorMax = ancora; r.pivot = ancora;
            r.sizeDelta = tam; r.anchoredPosition = pos;
            return r;
        }

        // ------------------------------------------------------------ retratos
        void AtualizarRetratos()
        {
            var cl = pista.Classificacao();
            while (linhas.Count < cl.Count)
            {
                var l = new Linha();
                var fundo = ITMUI.Img(raiz, "Retrato", "Sprites/pilula", new Color(0.071f, 0.078f, 0.165f, 0.75f));
                l.fundo = fundo; l.rt = fundo.rectTransform;
                Canto(l.rt, new Vector2(0, 1), new Vector2(24, -235 - linhas.Count * 74), new Vector2(190, 66));
                fundo.pixelsPerUnitMultiplier = 128f / 66f;
                l.num = ITMUI.Txt(l.rt, "Num", "", 34, Color.white, TextAnchor.MiddleLeft);
                ITMUI.Local(l.num.rectTransform, 50, 0, 90, 60);
                ITMUI.Contorno(l.num, ITMUI.AzulEscuro, 2);
                var circ = ITMUI.Img(l.rt, "Circulo", "Sprites/circulo", Color.white);
                ITMUI.Local(circ.rectTransform, -62, 0, 60, 60); l.circ = circ;
                // 22/12 (noite): a fotografia (retangular) ficava descentrada com uma meia-lua branca; agora é a cabeça recortada, ao centro, sobre a cor da raridade
                l.foto = ITMUI.Img(l.rt, "Foto", null, Color.white); l.foto.preserveAspect = true;
                ITMUI.Local(l.foto.rectTransform, -62, 4, 68, 68);
                // 23/12 ONLINE: o nome de cada um ao lado da cara (sem isto não se sabia quem ia à frente)
                if (ITMOnline.EmCorrida)
                {
                    l.rt.sizeDelta = new Vector2(400, 66); ITMUI.Local(circ.rectTransform, -167, 0, 60, 60); ITMUI.Local(l.foto.rectTransform, -167, 4, 68, 68); ITMUI.Local(l.num.rectTransform, -88, 0, 80, 60);
                    l.nome = ITMUI.Txt(l.rt, "Nome", "", 30, Color.white, TextAnchor.MiddleLeft); ITMUI.Local(l.nome.rectTransform, 74, 0, 230, 56); ITMUI.UmaLinha(l.nome, 30, 15); ITMUI.Contorno(l.nome, ITMUI.AzulEscuro, 2f);
                }
                linhas.Add(l);
            }
            for (int i = 0; i < linhas.Count; i++)
            {
                var l = linhas[i];
                bool existe = i < cl.Count;
                l.rt.gameObject.SetActive(existe);
                if (!existe) continue;
                var k = cl[i];
                bool eu = k == Eu;
                int id = PilotoEu(k);
                if (id != l.id)
                {
                    l.id = id;
                    l.foto.sprite = id >= 0 ? ITMUI.Spr("Caras/" + id.ToString("00") + "_" + ITMElenco.Ficheiros[id]) : null;
                    if (l.circ != null) l.circ.color = id >= 0 ? Color.Lerp(ITMClasses.CorRaridade(id), Color.black, 0.18f) : ITMUI.Azul;
                    l.foto.color = id >= 0 ? Color.white : ITMUI.Azul;
                }
                l.num.text = (i + 1) + ".º";
                if (l.nome != null) { int lu = ITMOnlineCorrida.LugarDe(k); var jo = lu >= 0 ? ITMOnline.De(lu) : null; string nm = eu ? "TU" : jo != null ? jo.nome : id >= 0 && id < ITMElenco.Total ? ITMElenco.Nomes[id] : ""; if (l.nome.text != nm) l.nome.text = nm; }
                l.fundo.color = eu ? new Color(1f, 0.62f, 0.11f, 0.9f) : new Color(0.071f, 0.078f, 0.165f, 0.75f);
                l.num.color = Color.white;   // 21/12: azul-escuro com contorno azul-escuro não se lia
                l.rt.localScale = Vector3.one * (eu ? 1.08f : 1f);
            }
        }

        // ------------------------------------------------------------ minimapa
        void MontarMinimapa()
        {
            var pts = pista.pontos;
            mapaMin = new Vector2(float.MaxValue, float.MaxValue); mapaMax = new Vector2(float.MinValue, float.MinValue);
            foreach (var p in pts) { mapaMin = Vector2.Min(mapaMin, new Vector2(p.x, p.z)); mapaMax = Vector2.Max(mapaMax, new Vector2(p.x, p.z)); }
            float lado = Mathf.Max(mapaMax.x - mapaMin.x, mapaMax.y - mapaMin.y) * 1.12f;
            Vector2 c = (mapaMin + mapaMax) * 0.5f;
            mapaMin = c - Vector2.one * lado * 0.5f; mapaMax = c + Vector2.one * lado * 0.5f;

            const int N = 256;
            var tex = new Texture2D(N, N, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
            var cor = new Color32[N * N];
            Pintar(cor, N, pts, 7.5f, new Color32(18, 22, 74, 230));
            Pintar(cor, N, pts, 4.5f, new Color32(255, 255, 255, 255));
            tex.SetPixels32(cor); tex.Apply();

            var fundo = ITMUI.Img(raiz, "Minimapa", "Sprites/painel", new Color(0.071f, 0.078f, 0.165f, 0.45f));
            mapa = Canto(fundo.rectTransform, new Vector2(0, 0), new Vector2(24, 24), new Vector2(TamMapa, TamMapa));
            var img = ITMUI.Novo(mapa, "Pista");
            ITMUI.Encher(img);
            img.gameObject.AddComponent<RawImage>().texture = tex;
        }

        void Pintar(Color32[] cor, int N, Vector3[] pts, float raio, Color32 c)
        {
            int r = Mathf.CeilToInt(raio);
            for (int i = 0; i < pts.Length; i++)
            {
                var a = ParaMapa(pts[i]) * N; var b = ParaMapa(pts[(i + 1) % pts.Length]) * N;
                int passos = Mathf.Max(1, Mathf.CeilToInt(Vector2.Distance(a, b)));
                for (int s = 0; s <= passos; s++)
                {
                    var q = Vector2.Lerp(a, b, s / (float)passos);
                    for (int y = -r; y <= r; y++)
                        for (int x = -r; x <= r; x++)
                        {
                            if (x * x + y * y > raio * raio) continue;
                            int px = (int)q.x + x, py = (int)q.y + y;
                            if (px < 0 || py < 0 || px >= N || py >= N) continue;
                            cor[py * N + px] = c;
                        }
                }
            }
        }

        Vector2 ParaMapa(Vector3 p)
        {
            return new Vector2(Mathf.InverseLerp(mapaMin.x, mapaMax.x, p.x), Mathf.InverseLerp(mapaMin.y, mapaMax.y, p.z));
        }

        void AtualizarMinimapa()
        {
            if (mapa == null) return;
            foreach (var k in pista.Classificacao())
            {
                RectTransform d;
                if (!pontosMapa.TryGetValue(k, out d) || d == null)
                {
                    bool eu = k == Eu;
                    var im = ITMUI.Img(mapa, "Kart", "Sprites/circulo", eu ? ITMUI.Amarelo : ITMUI.Vermelho);
                    ITMUI.Contorno(im, ITMUI.AzulEscuro, 2);
                    d = im.rectTransform;
                    d.anchorMin = d.anchorMax = Vector2.zero;
                    d.sizeDelta = Vector2.one * (eu ? 22 : 16);
                    if (eu) d.SetAsLastSibling();
                    pontosMapa[k] = d;
                }
                d.anchoredPosition = ParaMapa(k.transform.position) * TamMapa;
            }
        }

        // ------------------------------------------------------------ velocímetro
        void MontarVelocimetro()
        {
            var fundo = ITMUI.Img(raiz, "Velocimetro", "Sprites/circulo", new Color(0.071f, 0.078f, 0.165f, 0.55f));
            var r = Canto(fundo.rectTransform, new Vector2(1, 0), new Vector2(-30, 24), new Vector2(230, 230));
            var trilho = ITMUI.Img(r, "Trilho", "Sprites/anel", new Color(1, 1, 1, 0.25f));
            ITMUI.Encher(trilho.rectTransform);
            Arco(trilho, 0.75f);
            arco = ITMUI.Img(r, "Arco", "Sprites/anel", ITMUI.Laranja);
            ITMUI.Encher(arco.rectTransform);
            Arco(arco, 0f);
            tVel = ITMUI.Txt(r, "Vel", "0", 72, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(tVel.rectTransform, 0, 8, 200, 90);
            ITMUI.Contorno(tVel, ITMUI.AzulEscuro, 3);
            var un = ITMUI.Txt(r, "Un", "km/h", 26, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.Local(un.rectTransform, 0, -48, 200, 40);
            // v0.6.4: nível do mini-turbo (3 bolas por cima do velocímetro: azul, laranja, roxo)
            pipsMT = new Image[3];
            for (int i = 0; i < 3; i++)
            {
                var fundoPip = ITMUI.Img(r, "MiniTurboFundo" + i, "Sprites/circulo", new Color(0.071f, 0.078f, 0.165f, 0.6f));
                ITMUI.Local(fundoPip.rectTransform, (i - 1) * 56f, 148f, 46f, 46f);
                pipsMT[i] = ITMUI.Img(r, "MiniTurbo" + i, "Sprites/circulo", ITMConducao.CoresMiniTurbo[i + 1]);
                ITMUI.Local(pipsMT[i].rectTransform, (i - 1) * 56f, 148f, 38f, 38f);
                pipsMT[i].enabled = false;
            }
        }

        Image[] pipsMT;
        ITMConducao condJ;
        int velMostrada = -1;
        void AtualizarMiniTurbo(ArcadeKart k)
        {
            if (pipsMT == null) return;
            if (condJ == null || condJ.kart != k) condJ = k != null ? k.GetComponent<ITMConducao>() : null;
            int n = condJ != null ? condJ.NivelMiniTurbo : 0;
            float prog = condJ != null ? condJ.ProgressoMiniTurbo : 0f;
            bool derrapa = condJ != null && k.IsDrifting;
            for (int i = 0; i < 3; i++)
            {
                var p = pipsMT[i];
                bool cheio = n > i, aCarregar = derrapa && n == i;
                bool ver = cheio || aCarregar;
                if (p.enabled != ver) p.enabled = ver;
                if (!ver) continue;
                float esc = cheio ? (n == 3 ? 1f + Mathf.PingPong(Time.time * 2f, 0.18f) : 1f) : Mathf.Lerp(0.25f, 0.85f, prog);
                p.rectTransform.localScale = new Vector3(esc, esc, 1f);
                var c = ITMConducao.CoresMiniTurbo[i + 1];
                c.a = cheio ? 1f : 0.55f;
                p.color = c;
            }
        }

        static void Arco(Image im, float f)
        {
            im.type = Image.Type.Filled;
            im.fillMethod = Image.FillMethod.Radial360;
            im.fillOrigin = (int)Image.Origin360.Bottom;
            im.fillClockwise = true;
            im.fillAmount = f;
            im.rectTransform.localRotation = Quaternion.Euler(0, 0, -45f);
        }

        void AtualizarVelocimetro()
        {
            var k = Eu;
            float v = k != null && k.Rigidbody != null ? k.Rigidbody.linearVelocity.magnitude * 3.6f : 0f;
            // só reescreve o texto quando o número muda (antes refazia o texto TODOS os frames)
            int vi = Mathf.RoundToInt(v);
            if (vi != velMostrada) { velMostrada = vi; tVel.text = vi.ToString(); }
            AtualizarMiniTurbo(k);
            float f = Mathf.Clamp01(v / (ITMDificuldade.KmhClasse * 1.15f));
            arco.fillAmount = Mathf.Lerp(arco.fillAmount, f * 0.75f, Time.deltaTime * 8f);
            arco.color = Color.Lerp(ITMUI.Amarelo, ITMUI.Vermelho, Mathf.InverseLerp(0.55f, 1f, f));
        }

        // ------------------------------------------------------------ power-up
        void MontarItem()
        {
            caixaItem = ITMUI.Img(raiz, "Item", "Sprites/painel", new Color(0.071f, 0.078f, 0.165f, 0.7f));
            var r = Canto(caixaItem.rectTransform, new Vector2(0.5f, 1), new Vector2(0, pista != null && pista.fimIdx > 0 ? -84 : -24), new Vector2(130, 130));
            // 21/12: nas A-B desce 60 px para a barra de progresso (com as caras) não lhe passar por cima
            var mold = ITMUI.Img(r, "Moldura", "Sprites/moldura", ITMUI.Laranja);
            ITMUI.Encher(mold.rectTransform);
            // v0.9n: a caixa enche-se (de baixo para cima) enquanto o poder único recarrega
            enchItem = ITMUI.Img(r, "Recarga", "Sprites/painel", new Color(1f, 0.82f, 0.25f, 0.35f));
            ITMUI.Local(enchItem.rectTransform, 0, 0, 118, 118);
            enchItem.type = Image.Type.Filled; enchItem.fillMethod = Image.FillMethod.Vertical; enchItem.fillAmount = 0f;
            enchItem.enabled = false;
            icoItem = ITMUI.Img(r, "Icone", null, Color.white);
            ITMUI.Local(icoItem.rectTransform, 0, 0, 96, 96);
            icoItem.preserveAspect = true;
            // v0.9p "PRONTO!" por baixo da caixa quando o poder do piloto está carregado
            tPronto = ITMUI.Txt(r, "Pronto", "PRONTO!", 30, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.Local(tPronto.rectTransform, 0, -132, 260, 44); ITMUI.Contorno(tPronto, ITMUI.AzulEscuro, 3);
            tPronto.enabled = false;
            tItem = ITMUI.Txt(r, "Tecla", "", 22, Color.white, TextAnchor.UpperCenter);
            ITMUI.Local(tItem.rectTransform, 0, -88, 300, 40);
            ITMUI.Contorno(tItem, ITMUI.AzulEscuro, 2);
        }

        static readonly ITMItens.Item[] Roleta = { ITMItens.Item.Turbo, ITMItens.Item.Nata, ITMItens.Item.Bola, ITMItens.Item.Escudo, ITMItens.Item.Oleo, ITMItens.Item.Picos, ITMItens.Item.Fumo, ITMItens.Item.Muro };

        void AtualizarItem()
        {
            var k = Eu;
            var it = k != null ? k.GetComponent<ITMItens>() : null;
            var atual = it != null ? it.item : ITMItens.Item.Nada;
            int cargas = it != null ? it.cargas : 0;
            // REMAKE: ROLETA — durante 1 s depois de apanhar a caixa os ícones giram (como nos jogos de karts)
            if (it != null && it.roletaT > 0f && it.poder == null)
            {
                int q = Mathf.FloorToInt(Time.time * 14f) % Roleta.Length;
                icoItem.sprite = ITMUI.Spr(ITMItens.Icone(Roleta[q])); icoItem.enabled = true;
                tItem.text = "...";
                itemMostrado = ITMItens.Item.Nada; cargasMostradas = -1;
                return;
            }
            if (atual != itemMostrado || cargas != cargasMostradas)
            {
                itemMostrado = atual;
                cargasMostradas = cargas;
                string ic = it != null && it.poder != null ? ITMPoderes.Icone(ITMPoderes.IdPara(it)) : ITMItens.Icone(atual);   // v0.9o: ícone do piloto
                icoItem.sprite = ic != null ? ITMUI.Spr(ic) : null;
                if (icoItem.sprite == null && atual != ITMItens.Item.Nada) { ic = ITMItens.Icone(atual); icoItem.sprite = ic != null ? ITMUI.Spr(ic) : null; }
                icoItem.enabled = ic != null;
                tItem.text = ic != null ? (it != null ? it.NomeAtual : ITMItens.Nome(atual)) + (cargas > 1 ? " x" + cargas : "") + "  ·  " + ITMConducao.TeclaItem(jogadorN) : "";
                caixaItem.rectTransform.localScale = Vector3.one * 1.25f;
            }
            caixaItem.rectTransform.localScale = Vector3.Lerp(caixaItem.rectTransform.localScale, Vector3.one, Time.deltaTime * 8f);
            if (enchItem != null)
            {
                bool mostra = it != null && ITMPoderes.Ativo && atual == ITMItens.Item.Nada;
                enchItem.enabled = mostra;
                if (mostra) enchItem.fillAmount = it.CargaPoder;
            }
            if (atual != ITMItens.Item.Nada) icoItem.rectTransform.localRotation = Quaternion.Euler(0, 0, Mathf.Sin(Time.time * 6f) * 8f);
            if (tPronto != null)
            {
                bool pronto = it != null && it.poder != null && atual != ITMItens.Item.Nada;
                tPronto.enabled = pronto;
                if (pronto) tPronto.rectTransform.localScale = Vector3.one * (1f + 0.12f * Mathf.Abs(Mathf.Sin(Time.time * 5f)));
            }
        }

        // ------------------------------------------------------------ música
        void MontarMusica()
        {
            string titulo = "Karting Theme", autor = "Unity Karting Microgame";
            string chave = ITMMusica.DoMapa(UnityEngine.SceneManagement.SceneManager.GetActiveScene().name);
            if (chave != null && ITMMusica.Clip(chave) != null) { var i0 = ITMMusicas.Info(chave); titulo = i0[0]; autor = i0[1]; }
            else foreach (var a in FindObjectsByType<AudioSource>(FindObjectsSortMode.InstanceID))
                if (a.clip != null && a.loop && a.gameObject.name.Contains("Music"))
                {
                    var info = ITMMusicas.Info(a.clip.name);
                    titulo = info[0]; autor = info[1];
                    break;
                }
            var f = ITMUI.Img(raiz, "Musica", "Sprites/pilula", new Color(0.071f, 0.078f, 0.165f, 0.8f));
            toast = Canto(f.rectTransform, new Vector2(0.5f, 0), new Vector2(0, -120), new Vector2(560, 92));
            f.pixelsPerUnitMultiplier = 128f / 92f;
            var nota = ITMUI.Img(toast, "Nota", "Itens/musica", ITMUI.Laranja);
            ITMUI.Local(nota.rectTransform, -220, 0, 60, 60); nota.preserveAspect = true;
            var t = ITMUI.Txt(toast, "Titulo", "\"" + titulo + "\"\n<size=24>por " + autor + "</size>", 32, Color.white, TextAnchor.MiddleLeft);
            ITMUI.Local(t.rectTransform, 40, 0, 440, 86);
            t.lineSpacing = 0.9f;
            toastT = 0f;
        }

        void AtualizarMusica()
        {
            if (toast == null) return;
            toastT += Time.deltaTime;
            // entra aos 1.5 s, fica 6 s, sai
            float y = toastT < 1.5f ? -120f : toastT < 2f ? Mathf.Lerp(-120f, 24f, (toastT - 1.5f) / 0.5f)
                    : toastT < 8f ? 24f : Mathf.Lerp(24f, -120f, (toastT - 8f) / 0.5f);
            toast.anchoredPosition = new Vector2(0, y);
            if (toastT > 9f) { Destroy(toast.gameObject); toast = null; }
        }

        void Update()
        {
            if (pista == null) return;
            if (Time.time > proxRetratos) { proxRetratos = Time.time + 0.25f; AtualizarRetratos(); }
            AtualizarMinimapa();
            AtualizarVelocimetro();
            AtualizarItem();
            AtualizarMusica();
            AtualizarTempo();
            AtualizarVoltas();
        }
    }

    // Nomes das músicas (o título aparece no HUD quando a corrida começa).
    public static class ITMMusicas
    {
        public static string[] Info(string clip)
        {
            switch (clip)
            {
                case "Music": return new[] { "Karting Theme", "Unity Karting Microgame" };
                // v0.9v: banda sonora do ITM Kart
                case "menu": return new[] { "ITM Kart (tema principal)", "Banda sonora ITM Kart" };
                case "geral_voltas_1": return new[] { "3 Voltas I", "Banda sonora ITM Kart" };
                case "geral_voltas_2": return new[] { "3 Voltas II", "Banda sonora ITM Kart" };
                case "geral_ab_1": return new[] { "Ponto A-B", "Banda sonora ITM Kart" };
                case "geral_todos_1": return new[] { "Pista I", "Banda sonora ITM Kart" };
                case "geral_todos_2": return new[] { "Pista II", "Banda sonora ITM Kart" };
                case "geral_todos_3": return new[] { "Pista III", "Banda sonora ITM Kart" };
                case "mapa_arena": return new[] { "Arena", "Banda sonora ITM Kart" };
                case "mapa_rio_1": return new[] { "Rio I", "Banda sonora ITM Kart" };
                case "mapa_rio_2": return new[] { "Rio II", "Banda sonora ITM Kart" };
                case "mapa_pizzaria_1": return new[] { "Pizzaria", "Banda sonora ITM Kart" };
                case "mapa_mecha_1": return new[] { "Base Mecha I", "Banda sonora ITM Kart" };
                case "mapa_mecha_2": return new[] { "Base Mecha II", "Banda sonora ITM Kart" };
                case "mapa_mecha_espectro_batalha": return new[] { "Mecha · Espectro · Dino", "Banda sonora ITM Kart" };
                case "mapa_canyon_1": return new[] { "Canyon", "Banda sonora ITM Kart" };
                case "boss_historia": return new[] { "Boss", "Banda sonora ITM Kart" };
                case "boss_final": return new[] { "Boss Final", "Banda sonora ITM Kart" };
                case "intro": return new[] { "Race Intro", "Banda sonora ITM Kart" };
            }
            return new[] { clip, "ITM Kart" };
        }
    }

    // v0.9o LINHAS DE VELOCIDADE (como no Angry Birds Go): riscos brancos que entram pelas bordas do ecrã quando o kart vai
    // muito depressa ou está num turbo; mais e mais fortes quanto maior a velocidade.
    public class ITMLinhasVelocidade : MonoBehaviour
    {
        public RectTransform raiz;
        public ITMHud hud;
        const int N = 28;
        readonly UnityEngine.UI.Image[] riscos = new UnityEngine.UI.Image[N];
        readonly float[] ang = new float[N], fase = new float[N], vel = new float[N];
        RectTransform pai;
        float apagado;

        void Start()
        {
            pai = ITMUI.Novo(raiz, "LinhasVelocidade");
            ITMUI.Encher(pai); pai.SetAsFirstSibling();
            // v0.9p lag: canvas próprio (antes mexer nos 28 riscos refazia o HUD inteiro todos os frames)
            pai.gameObject.AddComponent<Canvas>();
            for (int i = 0; i < N; i++)
            {
                var im = ITMUI.Img(pai, "Risco", null, new Color(1, 1, 1, 0));
                im.raycastTarget = false;
                var r = im.rectTransform; r.anchorMin = r.anchorMax = new Vector2(0.5f, 0.5f); r.pivot = new Vector2(0.5f, 0f);
                riscos[i] = im;
                Novo(i, Random.value);
            }
        }

        void Novo(int i, float f)
        {
            ang[i] = Random.Range(0f, 360f); fase[i] = f; vel[i] = Random.Range(1.6f, 2.6f);
            riscos[i].rectTransform.sizeDelta = new Vector2(Random.Range(2f, 4f), Random.Range(110f, 260f));
        }

        void Update()
        {
            var k = hud != null ? hud.KartDoHud : null;
            float v = k != null && k.Rigidbody != null ? k.Rigidbody.linearVelocity.magnitude : 0f;
            float turbo = ITMConducao.FovExtra[1] > 0.5f ? 0.6f : 0f;
            float forca = Mathf.Clamp01(Mathf.InverseLerp(36f, 46f, v) * 0.6f + turbo);   // 21/12: a 115 km/h já parecia chuva; agora só acima de 130 e nos turbos
            if (ITMPausa.Pausado) forca = 0f;
            // parado ou devagar: desliga tudo (não mexe em nada no ecrã)
            if (forca < 0.01f) { apagado += Time.deltaTime; if (apagado > 0.6f) { if (pai.gameObject.activeSelf) pai.gameObject.SetActive(false); return; } }
            else { apagado = 0f; if (!pai.gameObject.activeSelf) pai.gameObject.SetActive(true); }
            for (int i = 0; i < N; i++)
            {
                fase[i] += Time.deltaTime * vel[i] * (0.6f + forca);
                if (fase[i] > 1f) Novo(i, 0f);
                float a = ang[i] * Mathf.Deg2Rad;
                float dist = Mathf.Lerp(1150f, 520f, fase[i]);            // vem da borda para o centro
                var r = riscos[i].rectTransform;
                r.anchoredPosition = new Vector2(Mathf.Cos(a) * dist, Mathf.Sin(a) * dist * 0.62f);
                r.localRotation = Quaternion.Euler(0, 0, ang[i] + 90f);
                float alfa = forca * Mathf.Sin(fase[i] * Mathf.PI) * (i < N * forca ? 0.32f : 0f);
                riscos[i].color = new Color(1, 1, 1, alfa);
            }
        }
    }
}
