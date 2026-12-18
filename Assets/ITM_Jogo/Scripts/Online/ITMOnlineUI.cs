using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // V2.2 ONLINE — os ecrãs: (1) ENTRADA (nome, pela internet com código ou em rede local com IP, missão online);
    // (2) A LIGAR...; (3) a SALA: 5 lugares com a carta, o kart e o PRONTO de cada um, a tua escolha, as regras
    // (o anfitrião muda, os outros veem), frases rápidas, COMEÇAR / PRONTO e SAIR DA SALA.
    public class ITMOnlineUI : MonoBehaviour
    {
        static ITMOnlineUI atual;
        Canvas cv;
        RectTransform palco, conteudo;
        enum Ecra { Entrada, ALigar, Sala }
        Ecra ecra;
        bool sujo;
        string erro = "";
        Text tErro, tFeed;
        readonly List<string> feed = new List<string>();
        float feedT;
        readonly Dictionary<int, string> baloes = new Dictionary<int, string>();
        readonly Dictionary<int, float> baloesT = new Dictionary<int, float>();
        readonly Text[] tBaloes = new Text[ITMOnline.MaxJogadores];
        string campoCodigo = "", campoIp = "", assinatura = "";

        static string Assinatura()
        {
            var sb = new System.Text.StringBuilder();
            var r = ITMOnline.Regras;
            sb.Append(r.mapa).Append(r.tudoLiberado).Append(r.igualar).Append(r.itens).Append(r.poderes).Append(r.voltas).Append(ITMOnline.Codigo).Append('|');
            foreach (var j in ITMOnline.Jogadores)
                sb.Append(j.lugar).Append(j.nome).Append(j.piloto).Append(',').Append(j.variante).Append(',').Append(j.kart).Append(',').Append(j.nivel)
                  .Append(j.ouro).Append(j.pronto).Append(j.ping / 20).Append(',').Append(j.pontos).Append(';');
            return sb.ToString();
        }

        static readonly Color Roxo = new Color(0.69f, 0.25f, 1f);
        static readonly Color Painel = new Color(0.071f, 0.078f, 0.165f, 0.9f);

        public static void AbrirMenu() { Abrir().Mostrar(ITMOnline.Ativo ? Ecra.Sala : ITMOnline.ALigar ? Ecra.ALigar : Ecra.Entrada); }
        public static void AbrirSala() { Abrir().Mostrar(Ecra.Sala); }

        static ITMOnlineUI Abrir()
        {
            if (atual != null) return atual;
            var go = new GameObject("ITM Online UI");
            atual = go.AddComponent<ITMOnlineUI>();
            atual.Montar();
            return atual;
        }

        void Montar()
        {
            palco = ITMUI.NovoCanvas("UI Online Menu", 70, out cv);
            cv.transform.SetParent(transform, false);
            var fundo = ITMUI.Img(cv.transform, "Fundo", null, new Color(0.071f, 0.078f, 0.165f, 1f));
            ITMUI.Encher(fundo.rectTransform); fundo.rectTransform.SetAsFirstSibling(); fundo.raycastTarget = true;
            campoIp = PlayerPrefs.GetString("ITM_On_Ip", "192.168.1.");
            ITMOnline.Mudou += QuandoMuda;
            ITMOnline.Erro += QuandoErro;
            ITMOnline.Frase += QuandoFrase;
        }

        void OnDestroy()
        {
            ITMOnline.Mudou -= QuandoMuda;
            ITMOnline.Erro -= QuandoErro;
            ITMOnline.Frase -= QuandoFrase;
            if (atual == this) atual = null;
        }

        void QuandoMuda() { sujo = true; }
        void QuandoErro(string m) { erro = m; ITMSons.Erro(); Mostrar(Ecra.Entrada); }
        void QuandoFrase(int lugar, string t)
        {
            if (lugar >= 0) { baloes[lugar] = t; baloesT[lugar] = Time.unscaledTime + 3f; }
            else
            {
                feed.Add(t); while (feed.Count > 3) feed.RemoveAt(0);
                feedT = Time.unscaledTime + 6f;
                if (tFeed != null) tFeed.text = string.Join("\n", feed.ToArray());
            }
        }

        void Mostrar(Ecra e)
        {
            ecra = e;
            if (conteudo != null) Destroy(conteudo.gameObject);
            conteudo = ITMUI.Novo(palco, "Conteudo"); ITMUI.Encher(conteudo);
            for (int i = 0; i < tBaloes.Length; i++) tBaloes[i] = null;
            switch (e)
            {
                case Ecra.Entrada: Entrada(); break;
                case Ecra.ALigar: ALigar(); break;
                case Ecra.Sala: assinatura = Assinatura(); Sala(); break;
            }
            sujo = false;
        }

        void Update()
        {
            // estado da ligação mudou: troca de ecrã
            if (ecra == Ecra.ALigar && ITMOnline.Ativo) Mostrar(Ecra.Sala);
            else if (ecra == Ecra.Sala && !ITMOnline.Ativo && !ITMOnline.ALigar) Mostrar(Ecra.Entrada);
            else if (ecra == Ecra.Entrada && ITMOnline.ALigar) Mostrar(Ecra.ALigar);
            else if (sujo && ecra == Ecra.Sala)
            {
                sujo = false;
                string a = Assinatura();
                if (a != assinatura) { assinatura = a; Mostrar(Ecra.Sala); }   // só redesenha se mudou alguma coisa que se vê
            }
            for (int i = 0; i < tBaloes.Length; i++)
            {
                if (tBaloes[i] == null) continue;
                string s; float t;
                bool ver = baloes.TryGetValue(i, out s) && baloesT.TryGetValue(i, out t) && Time.unscaledTime < t;
                string alvo = ver ? s : "";
                if (tBaloes[i].text != alvo) tBaloes[i].text = alvo;
            }
            if (tFeed != null && feedT > 0f && Time.unscaledTime > feedT) { feedT = 0f; feed.Clear(); tFeed.text = ""; }
        }

        // ================================================================== 1. ENTRADA
        void Entrada()
        {
            Titulo("JOGAR COM AMIGOS", "2 a 5 jogadores · só amigos, sem bots · corrida normal em qualquer mapa");
            // nome
            var ln = ITMUI.Txt(conteudo, "LNome", "O TEU NOME", 30, ITMUI.Amarelo, TextAnchor.MiddleRight);
            ITMUI.PosC(ln.rectTransform, 700, 224, 300, 50); ITMUI.Contorno(ln, ITMUI.AzulEscuro, 3f);
            Campo(conteudo, ITMProgresso.Nome(1), 1060, 224, 400, 14, "o teu nome", s => ITMProgresso.MudarNome(1, s));

            Cartao(530, "PELA INTERNET", "cria uma sala e dá o CÓDIGO aos amigos\n(cada um no seu PC, em qualquer sítio)", Roxo,
                   "CRIAR SALA", () => { erro = ""; ITMOnline.CriarInternet(); Mostrar(Ecra.ALigar); },
                   "código da sala", campoCodigo, 8, s => campoCodigo = s,
                   "ENTRAR", () => { erro = ""; ITMOnline.EntrarInternet(campoCodigo); if (ITMOnline.ALigar) Mostrar(Ecra.ALigar); });
            // V2.2b MODO ESCOLA: liga ao Relay por WebSocket (passa nas firewalls que bloqueiam o UDP); liga-se sozinho se o normal falhar
            bool esc = ITMOnlineServicos.ModoEscola;
            BotaoSimples(conteudo, esc ? "LIGAÇÃO: MODO ESCOLA (WebSocket)" : "LIGAÇÃO: NORMAL  ·  rede da escola? carrega aqui",
                         esc ? ITMUI.Hex("3FE0D0") : new Color(1f, 1f, 1f, 0.14f), esc ? ITMUI.AzulEscuro : Color.white,
                         530, 812, 620, 46, 22, () => { ITMOnlineServicos.ModoEscola = !ITMOnlineServicos.ModoEscola; Mostrar(Ecra.Entrada); });
            Cartao(1390, "REDE LOCAL", "todos na MESMA rede (Wi-Fi de casa ou da escola)\nsem contas · o anfitrião diz o IP dele", ITMUI.Hex("2F6BEA"),
                   "CRIAR SALA", () => { erro = ""; ITMOnline.CriarLan(); if (ITMOnline.ALigar || ITMOnline.Ativo) Mostrar(ITMOnline.Ativo ? Ecra.Sala : Ecra.ALigar); },
                   "IP do anfitrião", campoIp, 15, s => { campoIp = s; PlayerPrefs.SetString("ITM_On_Ip", s); },
                   "ENTRAR", () => { erro = ""; ITMOnline.EntrarLan(campoIp); if (ITMOnline.ALigar) Mostrar(Ecra.ALigar); });

            // missão online
            var mi = ITMUI.Img(conteudo, "Missao", "Sprites/pilula", new Color(0.071f, 0.078f, 0.165f, 0.85f));
            ITMUI.PosC(mi.rectTransform, 960, 905, 1300, 70); ITMUI.Contorno(mi, Roxo, 3f);
            string tm = ITMMissaoOnline.Completa
                ? "<color=#7CFF8A>MISSÃO ONLINE COMPLETA</color> · título PILOTO ONLINE · vitórias online: " + ITMMissaoOnline.Vitorias
                : "MISSÃO ONLINE: acaba " + ITMMissaoOnline.Meta + " corridas com amigos (" + Mathf.Min(ITMMissaoOnline.Feitas, ITMMissaoOnline.Meta) + "/" + ITMMissaoOnline.Meta + ") → título <color=#C9A0FF>PILOTO ONLINE</color> + " + ITMMissaoOnline.PremioMoedas + " moedas";
            var tmi = ITMUI.Txt(mi.transform, "T", tm, 28, Color.white, TextAnchor.MiddleCenter); ITMUI.Encher(tmi.rectTransform);
            tmi.rectTransform.offsetMin = new Vector2(30, 4); tmi.rectTransform.offsetMax = new Vector2(-30, -4); ITMUI.UmaLinha(tmi, 28, 16);

            tErro = ITMUI.Txt(conteudo, "Erro", erro, 28, ITMUI.Hex("FF8080"), TextAnchor.MiddleCenter);
            ITMUI.PosC(tErro.rectTransform, 960, 975, 1500, 44); ITMUI.Contorno(tErro, ITMUI.AzulEscuro, 3f);
            BotaoSimples(conteudo, "◀ VOLTAR", ITMUI.Laranja, ITMUI.AzulEscuro, 170, 1030, 240, 76, 30, () => Destroy(gameObject));
            var dica = ITMUI.Txt(conteudo, "Dica", "dica: na REDE LOCAL o Windows pode perguntar pela firewall na 1.ª vez — carrega em PERMITIR", 22, new Color(1, 1, 1, 0.7f), TextAnchor.MiddleRight);
            ITMUI.PosC(dica.rectTransform, 1240, 1030, 1260, 40);
        }

        void Cartao(float cx, string titulo, string frase, Color cor, string tCriar, System.Action criar, string dicaCampo, string valor, int limite,
                    System.Action<string> mudou, string tEntrar, System.Action entrar)
        {
            var c = ITMUI.Img(conteudo, "Cartao" + titulo, "Sprites/painel", Painel);
            ITMUI.PosC(c.rectTransform, cx, 600, 780, 520); ITMUI.Contorno(c, cor, 5f);
            var faixa = ITMUI.Img(c.transform, "Faixa", "Sprites/pilula", cor); ITMUI.Local(faixa.rectTransform, 0, 260, 520, 90); ITMUI.Contorno(faixa, ITMUI.AzulEscuro, 4f);
            var tt = ITMUI.Txt(faixa.transform, "T", titulo, 48, Color.white, TextAnchor.MiddleCenter); ITMUI.Encher(tt.rectTransform); ITMUI.Contorno(tt, ITMUI.AzulEscuro, 3f);
            var fr = ITMUI.Txt(c.transform, "F", frase, 28, Color.white, TextAnchor.MiddleCenter); ITMUI.Local(fr.rectTransform, 0, 150, 720, 90); ITMUI.Contorno(fr, ITMUI.AzulEscuro, 2f);
            var bc = ITMUI.Botao(c.transform, "Criar", "Sprites/botao", ITMUI.Laranja, tCriar, 40, ITMUI.AzulEscuro, criar);
            ITMUI.Local((RectTransform)bc.transform, 0, 40, 420, 96);
            var ou = ITMUI.Txt(c.transform, "Ou", "— ou entra na de um amigo —", 26, new Color(1, 1, 1, 0.75f), TextAnchor.MiddleCenter); ITMUI.Local(ou.rectTransform, 0, -48, 600, 40);
            Campo(c.transform, valor, -90, -130, 420, limite, dicaCampo, mudou);
            var be = ITMUI.Botao(c.transform, "Entrar", "Sprites/botao", ITMUI.Hex("3cc43a"), tEntrar, 34, Color.white, entrar);
            ITMUI.Local((RectTransform)be.transform, 230, -130, 200, 80);
        }

        // ================================================================== 2. A LIGAR
        void ALigar()
        {
            Titulo("A LIGAR...", ITMOnline.PelaInternet ? "a falar com os serviços da Unity (pode demorar uns segundos)" : "à procura da sala na rede local");
            var t = ITMUI.Txt(conteudo, "Pontos", "· · ·", 80, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(t.rectTransform, 960, 500, 600, 120);
            t.gameObject.AddComponent<ITMPulsarTexto>();
            BotaoSimples(conteudo, "CANCELAR", ITMUI.Vermelho, Color.white, 960, 760, 360, 90, 36, () => { ITMOnline.Sair(); Mostrar(Ecra.Entrada); });
        }

        // ================================================================== 3. SALA
        void Sala()
        {
            bool anf = ITMOnline.EAnfitriao;
            var r = ITMOnline.Regras;
            bool tudo = r.tudoLiberado;
            // topo: código / IP
            string cod = ITMOnline.Codigo;
            var tt = ITMUI.Txt(conteudo, "Titulo", ITMOnline.PelaInternet ? "SALA  ·  CÓDIGO: <color=#FFD23F>" + cod + "</color>" : "SALA EM REDE LOCAL  ·  IP: <color=#FFD23F>" + cod + "</color>", 50, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(tt.rectTransform, 860, 46, 1500, 70); ITMUI.UmaLinha(tt, 50, 30); ITMUI.Contorno(tt, ITMUI.AzulEscuro, 4f);
            BotaoSimples(conteudo, "COPIAR", ITMUI.Hex("3FE0D0"), ITMUI.AzulEscuro, 1720, 50, 200, 60, 28, () => { GUIUtility.systemCopyBuffer = cod; QuandoFrase(-1, "COPIADO: " + cod); });
            var st = ITMUI.Txt(conteudo, "Sub", (anf ? "ÉS O ANFITRIÃO: escolhe o mapa e as regras e carrega em COMEÇAR" : "o anfitrião escolhe o mapa e as regras · escolhe o teu piloto e carrega em PRONTO") + "  ·  " + ITMOnline.Jogadores.Count + "/" + ITMOnline.MaxJogadores, 24, new Color(1, 1, 1, 0.8f), TextAnchor.MiddleCenter);
            ITMUI.PosC(st.rectTransform, 960, 98, 1700, 30); ITMUI.UmaLinha(st, 24, 14);

            // os 5 lugares
            for (int i = 0; i < ITMOnline.MaxJogadores; i++) Lugar(i, 960 + (i - 2) * 352, 322, anf);

            // frases rápidas
            for (int f = 0; f < ITMFrasesOnline.Lista.Length; f++)
            {
                int ff = f;
                BotaoSimples(conteudo, ITMFrasesOnline.Lista[f], new Color(1, 1, 1, 0.12f), Color.white, 960 + (f - 3.5f) * 214, 528, 204, 42, 22, () => ITMOnline.Dizer(ff));
            }

            // a minha escolha
            var e = ITMOnline.Eu;
            var pm = Caixa(330, 770, 600, 420, "A TUA ESCOLHA", ITMUI.Laranja);
            if (e != null)
            {
                Linha(pm, 130, "PILOTO", ITMPersonagens.ITMElenco.Nomes[Mathf.Clamp(e.piloto, 0, ITMPersonagens.ITMElenco.Total - 1)].ToUpperInvariant(), true,
                      d => { int p = Proximo(e.piloto, d, ITMPersonagens.ITMElenco.Total, id => ITMOnline.PilotoValido(id, tudo)); ITMOnline.MudarEscolha(p, ITMVariantes.Normal, e.kart, e.ouro); });
                Linha(pm, 60, "VERSÃO", ITMVariantes.Nome(e.piloto, e.variante), true,
                      d => { int v = Proximo(e.variante, d, ITMVariantes.Total, vv => ITMOnline.VarianteValida(e.piloto, vv, tudo)); ITMOnline.MudarEscolha(e.piloto, v, e.kart, e.ouro); });
                var ordem = ITMGaragemTeste.OrdemFree();
                Linha(pm, -10, "KART", ITMGaragemTeste.NomeKart(e.kart) + " · " + ITMGaragemTeste.NomesNivel[Mathf.Clamp(e.nivel - 1, 0, 4)], true,
                      d => { int p = System.Array.IndexOf(ordem, e.kart); if (p < 0) p = 0;
                             for (int t = 0; t < ordem.Length; t++) { p = (p + d + ordem.Length) % ordem.Length; if (ITMOnline.KartValido(ordem[p], tudo)) break; }
                             ITMOnline.MudarEscolha(e.piloto, e.variante, ordem[p], e.ouro); });
                bool podeOuro = e.nivel == 5 && (tudo || ITMGemas.DouradoComprado(ITMGaragemTeste.IdKart(e.kart)));
                Linha(pm, -80, "DOURADO", podeOuro ? (e.ouro ? "SIM" : "NÃO") : "—", podeOuro, d => ITMOnline.MudarEscolha(e.piloto, e.variante, e.kart, !e.ouro));
                string vel;
                if (r.igualar) vel = "VELOCIDADE IGUAL PARA TODOS (" + (ITMMapas.Lista[Mathf.Clamp(r.mapa, 0, ITMMapas.Lista.Length - 1)].ab ? "132" : "112") + " km/h)";
                else
                {
                    float k, a, v, f; bool ab = ITMMapas.Lista[Mathf.Clamp(r.mapa, 0, ITMMapas.Lista.Length - 1)].ab;
                    // (a corrida ainda não começou: as contas são as mesmas do StatsLocais)
                    StatsPrevisao(e, r, ab, out k, out a, out v, out f);
                    vel = "O TEU KART: " + Mathf.RoundToInt(k) + " km/h · aceleração " + a.ToString("0.0") + " · manobra " + v.ToString("0.00");
                }
                var tv = ITMUI.Txt(pm.transform, "Vel", vel, 22, ITMUI.Hex("7FE7FF"), TextAnchor.MiddleCenter); ITMUI.Local(tv.rectTransform, 0, -150, 560, 36); ITMUI.UmaLinha(tv, 22, 14);
            }

            // regras
            var pr = Caixa(960, 770, 600, 420, anf ? "REGRAS (MUDA À VONTADE)" : "REGRAS DO ANFITRIÃO", Roxo);
            var mapa = ITMMapas.Lista[Mathf.Clamp(r.mapa, 0, ITMMapas.Lista.Length - 1)];
            Linha(pr, 140, "MAPA", mapa.nome, anf, d => ITMOnline.MudarRegras(x => x.mapa = ProximoMapa(x.mapa, d)));
            Linha(pr, 82, "TIPO", mapa.ab ? "DESCIDA A-B (1 volta)" : "CIRCUITO", false, null);
            Linha(pr, 24, "REGRA", tudo ? "TUDO LIBERADO" : "O MEU JOGO", anf, d => ITMOnline.MudarRegras(x => x.tudoLiberado = !x.tudoLiberado));
            Linha(pr, -34, "VELOCIDADE IGUAL", r.igualar ? "SIM" : "NÃO", anf, d => ITMOnline.MudarRegras(x => x.igualar = !x.igualar));
            Linha(pr, -92, "ITENS", r.itens ? "SIM" : "NÃO", anf, d => ITMOnline.MudarRegras(x => x.itens = !x.itens));
            if (mapa.ab) Linha(pr, -150, "PODERES", r.poderes ? "SIM" : "NÃO", anf, d => ITMOnline.MudarRegras(x => x.poderes = !x.poderes));
            else Linha(pr, -150, "VOLTAS", r.voltas.ToString(), anf, d => ITMOnline.MudarRegras(x => x.voltas = Mathf.Clamp(x.voltas + d, 1, 5)));

            // mapa + começar / pronto
            var pc = Caixa(1590, 770, 600, 420, "PRONTOS?", ITMUI.Hex("3cc43a"));
            if (!string.IsNullOrEmpty(mapa.foto))
            {
                var mask = ITMUI.Img(pc.transform, "Mascara", "Sprites/painel", Color.white); ITMUI.Local(mask.rectTransform, 0, 52, 520, 176);
                mask.gameObject.AddComponent<Mask>().showMaskGraphic = false;
                var ft = ITMUI.Img(mask.transform, "Foto", mapa.foto, Color.white); ft.preserveAspect = false; ITMUI.Local(ft.rectTransform, 0, 0, 520, 260);
            }
            if (anf)
            {
                string motivo = ITMOnline.PodeComecar();
                var b = BotaoSimples(pc.transform, "COMEÇAR", motivo == null ? ITMUI.Laranja : new Color(0.4f, 0.4f, 0.45f), ITMUI.AzulEscuro, 0, -100, 420, 96, 44, () => ITMOnline.ComecarCorrida());
                b.interactable = motivo == null;
                var tm = ITMUI.Txt(pc.transform, "Motivo", motivo ?? "TUDO PRONTO!", 24, motivo == null ? ITMUI.Hex("7CFF8A") : ITMUI.Amarelo, TextAnchor.MiddleCenter);
                ITMUI.Local(tm.rectTransform, 0, -172, 560, 34); ITMUI.UmaLinha(tm, 24, 14);
            }
            else if (e != null)
            {
                BotaoSimples(pc.transform, e.pronto ? "PRONTO!" : "FICAR PRONTO", e.pronto ? ITMUI.Hex("3cc43a") : ITMUI.Laranja, e.pronto ? Color.white : ITMUI.AzulEscuro, 0, -100, 420, 96, 40, () => ITMOnline.Pronto(!e.pronto));
                var tm = ITMUI.Txt(pc.transform, "Motivo", e.pronto ? "à espera do anfitrião..." : "carrega quando estiveres pronto", 24, new Color(1, 1, 1, 0.8f), TextAnchor.MiddleCenter);
                ITMUI.Local(tm.rectTransform, 0, -172, 560, 34);
            }

            BotaoSimples(conteudo, "SAIR DA SALA", ITMUI.Vermelho, Color.white, 1740, 1035, 300, 64, 26, () => { ITMOnline.Sair(); Mostrar(Ecra.Entrada); });
            tFeed = ITMUI.Txt(conteudo, "Feed", string.Join("\n", feed.ToArray()), 24, ITMUI.Amarelo, TextAnchor.LowerLeft);
            ITMUI.Pos(tFeed.rectTransform, 40, 990, 1400, 1066); ITMUI.Contorno(tFeed, ITMUI.AzulEscuro, 2f);
        }

        // um dos 5 lugares da sala
        void Lugar(int i, float cx, float cy, bool anf)
        {
            var j = ITMOnline.De(i);
            var c = ITMUI.Img(conteudo, "Lugar" + i, "Sprites/painel", j != null ? Painel : new Color(1f, 1f, 1f, 0.06f));
            ITMUI.PosC(c.rectTransform, cx, cy, 330, 360);
            if (j == null)
            {
                var v = ITMUI.Txt(c.transform, "Vazio", "À ESPERA\nDE UM AMIGO...", 28, new Color(1, 1, 1, 0.45f), TextAnchor.MiddleCenter);
                ITMUI.Encher(v.rectTransform);
                return;
            }
            bool eu = j.lugar == ITMOnline.MeuLugar;
            ITMUI.Contorno(c, eu ? ITMUI.Amarelo : j.pronto || j.lugar == 0 ? ITMUI.Hex("3cc43a") : new Color(1, 1, 1, 0.25f), eu ? 5f : 3f);
            var carta = ITMUI.Img(c.transform, "Carta", ITMVariantes.Carta(Mathf.Clamp(j.piloto, 0, ITMPersonagens.ITMElenco.Total - 1), j.variante), Color.white);
            carta.preserveAspect = true; ITMUI.Local(carta.rectTransform, 0, 52, 190, 232);
            var nm = ITMUI.Txt(c.transform, "Nome", j.nome, 30, eu ? ITMUI.Amarelo : Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(nm.rectTransform, 0, -88, 310, 38); ITMUI.Contorno(nm, ITMUI.AzulEscuro, 3f); ITMUI.UmaLinha(nm, 30, 16);
            var kt = ITMUI.Txt(c.transform, "Kart", ITMGaragemTeste.NomeKart(j.kart) + (j.ouro ? " · DOURADO" : "") + "\n" + (string.IsNullOrEmpty(j.titulo) ? "" : "<color=#C9B8FF>" + j.titulo + "</color>"), 20, new Color(1, 1, 1, 0.85f), TextAnchor.UpperCenter);
            ITMUI.Local(kt.rectTransform, 0, -132, 310, 50);
            string estado = j.lugar == 0 ? "<color=#FFD23F>ANFITRIÃO</color>" : j.pronto ? "<color=#7CFF8A>PRONTO</color>" : "<color=#FF9F9F>A ESCOLHER</color>";
            var es = ITMUI.Txt(c.transform, "Estado", estado + (j.lugar != ITMOnline.MeuLugar && j.ping > 0 ? "  <size=18>" + j.ping + " ms</size>" : "") + (j.pontos > 0 ? "  <size=18>· " + j.pontos + " pts</size>" : ""), 24, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(es.rectTransform, 0, 160, 310, 34); ITMUI.Contorno(es, ITMUI.AzulEscuro, 2f);
            if (anf && j.lugar != 0) BotaoSimples(c.transform, "X", ITMUI.Vermelho, Color.white, 140, 160, 44, 40, 24, () => ITMOnline.Expulsar(j.lugar));
            var b = ITMUI.Txt(c.transform, "Balao", "", 28, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.Local(b.rectTransform, 0, 120, 320, 40); ITMUI.Contorno(b, ITMUI.AzulEscuro, 3f); ITMUI.UmaLinha(b, 28, 14);
            tBaloes[Mathf.Clamp(i, 0, tBaloes.Length - 1)] = b;
        }

        // previsão das stats para mostrar na sala (o mesmo cálculo do ITMOnline.StatsLocais, com as regras da sala)
        static void StatsPrevisao(ITMJogadorOnline e, ITMRegrasOnline r, bool ab, out float kmh, out float acel, out float vir, out float forca)
        {
            int k = Mathf.Clamp(e.kart, 0, ITMGaragemTeste.Total - 1);
            int[] g = { ITMGaragemTeste.Segmentos, ITMGaragemTeste.Segmentos, ITMGaragemTeste.Segmentos, ITMGaragemTeste.Segmentos };
            if (!r.tudoLiberado) { bool o; ITMGaragemTeste.ProgressoDe(k, out g, out o); }
            kmh = ITMGaragemTeste.Kmh(k, g[0], ab); acel = ITMGaragemTeste.Acel(k, g[1]); vir = ITMGaragemTeste.Viragem(k, g[2]); forca = ITMGaragemTeste.Forca(k, g[3]);
            if (!r.tudoLiberado && e.ouro && e.nivel == 5 && ITMGemas.DouradoComprado(ITMGaragemTeste.IdKart(k))) kmh += ITMVariantes.BonusDourado;
        }

        static int Proximo(int atual, int d, int total, System.Func<int, bool> valido)
        {
            int p = atual;
            for (int t = 0; t < total; t++) { p = (p + d + total) % total; if (valido(p)) return p; }
            return atual;
        }

        static int ProximoMapa(int atual, int d)
        {
            var l = ITMMapas.Lista;
            return Proximo(atual, d, l.Length, i => l[i].Existe);
        }

        // ================================================================== peças
        void Titulo(string t, string sub)
        {
            var tt = ITMUI.Txt(conteudo, "Titulo", t, 80, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(tt.rectTransform, 960, 92, 1600, 110); ITMUI.Contorno(tt, ITMUI.AzulEscuro, 5f);
            var s = ITMUI.Txt(conteudo, "Sub", sub, 30, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(s.rectTransform, 960, 166, 1600, 44); ITMUI.Contorno(s, ITMUI.AzulEscuro, 3f);
        }

        Image Caixa(float cx, float cy, float w, float h, string titulo, Color cor)
        {
            var p = ITMUI.Img(conteudo, "Caixa" + titulo, "Sprites/painel", Painel);
            ITMUI.PosC(p.rectTransform, cx, cy, w, h); ITMUI.Contorno(p, cor, 4f);
            var t = ITMUI.Txt(p.transform, "Titulo", titulo, 30, cor, TextAnchor.MiddleCenter);
            ITMUI.Local(t.rectTransform, 0, h * 0.5f - 30, w - 40, 44); ITMUI.Contorno(t, ITMUI.AzulEscuro, 3f);
            return p;
        }

        // linha "NOME   ◀ valor ▶" (sem setas se não der para mudar)
        void Linha(Image pai, float y, string nome, string valor, bool muda, System.Action<int> mudar)
        {
            var n = ITMUI.Txt(pai.transform, "N" + nome, nome, 22, new Color(0.75f, 0.8f, 1f), TextAnchor.MiddleLeft);
            ITMUI.Local(n.rectTransform, -190, y, 200, 40); ITMUI.UmaLinha(n, 22, 12);
            var v = ITMUI.Txt(pai.transform, "V" + nome, valor, 28, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Local(v.rectTransform, 90, y, muda && mudar != null ? 226 : 300, 44); ITMUI.Contorno(v, ITMUI.AzulEscuro, 2f); ITMUI.UmaLinha(v, 28, 12);
            if (!muda || mudar == null) return;
            BotaoSimples(pai.transform, "◀", ITMUI.Laranja, ITMUI.AzulEscuro, -70, y, 50, 44, 26, () => mudar(-1));
            BotaoSimples(pai.transform, "▶", ITMUI.Laranja, ITMUI.AzulEscuro, 250, y, 50, 44, 26, () => mudar(1));
        }

        // botão com coordenadas: no palco (pai = conteudo) são do ecrã 1920x1080; dentro de uma caixa são relativas ao centro
        Button BotaoSimples(Transform pai, string texto, Color cor, Color corTexto, float x, float y, float w, float h, int tam, System.Action acao)
        {
            var b = ITMUI.Botao(pai, "B_" + texto, "Sprites/painel", cor, texto, tam, corTexto, acao);
            var rt = (RectTransform)b.transform;
            if (pai == conteudo) ITMUI.PosC(rt, x, y, w, h); else ITMUI.Local(rt, x, y, w, h);
            var t = ITMUI.TextoDe(b); if (t != null) ITMUI.UmaLinha(t, tam, 12);
            return b;
        }

        void Campo(Transform pai, string valor, float x, float y, float w, int limite, string dica, System.Action<string> aoMudar)
        {
            var fundo = ITMUI.Img(pai, "Campo", "Sprites/pilula", Color.white);
            if (pai == conteudo) ITMUI.PosC(fundo.rectTransform, x, y, w, 64); else ITMUI.Local(fundo.rectTransform, x, y, w, 64);
            fundo.pixelsPerUnitMultiplier = 2f;
            fundo.raycastTarget = true;
            var t = ITMUI.Txt(fundo.transform, "Texto", "", 32, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            ITMUI.Encher(t.rectTransform);
            t.supportRichText = false;
            var ph = ITMUI.Txt(fundo.transform, "Dica", dica, 26, new Color(0.071f, 0.078f, 0.165f, 0.45f), TextAnchor.MiddleCenter);
            ITMUI.Encher(ph.rectTransform);
            var campo = fundo.gameObject.AddComponent<InputField>();
            campo.textComponent = t;
            campo.placeholder = ph;
            campo.characterLimit = limite;
            campo.targetGraphic = fundo;
            campo.text = valor ?? "";
            campo.onValueChanged.AddListener(s => aoMudar(s));
        }
    }

    // "· · ·" a pulsar enquanto liga
    public class ITMPulsarTexto : MonoBehaviour
    {
        Text t;
        void Awake() { t = GetComponent<Text>(); }
        void Update()
        {
            if (t == null) return;
            int n = (int)(Time.unscaledTime * 3f) % 4;
            t.text = n == 0 ? "·" : n == 1 ? "· ·" : n == 2 ? "· · ·" : "";
        }
    }
}
