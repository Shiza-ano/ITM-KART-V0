using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // v0.9p ESPETÁCULO DA META (como no Angry Birds Go): ao cortar a meta saem FONTES DE FOGO DE ARTIFÍCIO dos dois lados
    // da estrada e rebentam fogos no céu (mais com melhor lugar). Feito com peças simples (sem sistemas de partículas).
    public class ITMFogosMeta : MonoBehaviour
    {
        class Faisca { public Transform t; public Vector3 v; public float vida, max, tam; }
        readonly List<Faisca> faiscas = new List<Faisca>();
        readonly List<Vector3> fontes = new List<Vector3>();
        static readonly Color[] Cores = { new Color(1f, 0.82f, 0.25f), new Color(1f, 0.5f, 0.15f), new Color(1f, 1f, 0.85f), new Color(1f, 0.3f, 0.35f), new Color(0.45f, 0.85f, 1f) };
        float t, dur = 4f, proxFonte, proxCeu;
        int fogosCeu;
        Vector3 frente, direita, origem;

        public static void Lancar(Transform kart, int lugar)
        {
            if (kart == null) return;
            var g = new GameObject("ITM Fogos da Meta");
            var f = g.AddComponent<ITMFogosMeta>();
            f.origem = kart.position;
            f.frente = Vector3.ProjectOnPlane(kart.forward, Vector3.up).normalized;
            f.direita = Vector3.Cross(Vector3.up, f.frente);
            f.fogosCeu = lugar <= 1 ? 7 : lugar <= 3 ? 4 : 1;
            for (int k = 0; k < 4; k++)
                foreach (float ld in new[] { -1f, 1f })
                    f.fontes.Add(f.origem + f.frente * (6f + k * 9f) + f.direita * ld * 10f);
        }

        void Faz(Vector3 p, Vector3 v, Color c, float vida, float tam)
        {
            var g = ITMPowerups.Peca(PrimitiveType.Cube, null, p, Vector3.one * tam, c, true);
            g.transform.rotation = Random.rotation;
            faiscas.Add(new Faisca { t = g.transform, v = v, vida = vida, max = vida, tam = tam });
        }

        void Update()
        {
            float dt = Time.deltaTime;
            t += dt;
            if (t < dur)
            {
                proxFonte -= dt;
                if (proxFonte <= 0f)
                {
                    proxFonte = 0.05f;
                    foreach (var p in fontes)
                        Faz(p, new Vector3(Random.Range(-1.5f, 1.5f), Random.Range(11f, 16f), Random.Range(-1.5f, 1.5f)), Cores[Random.Range(0, 3)], Random.Range(0.9f, 1.3f), 0.22f);
                }
                proxCeu -= dt;
                if (fogosCeu > 0 && proxCeu <= 0f)
                {
                    proxCeu = 0.45f; fogosCeu--;
                    var c = origem + frente * Random.Range(25f, 45f) + direita * Random.Range(-18f, 18f) + Vector3.up * Random.Range(20f, 30f);
                    var cor = Cores[Random.Range(0, Cores.Length)];
                    for (int i = 0; i < 28; i++) Faz(c, Random.onUnitSphere * Random.Range(9f, 13f), Color.Lerp(cor, Color.white, Random.value * 0.4f), Random.Range(1f, 1.5f), 0.35f);
                    ITMSons.Moeda();
                }
            }
            for (int i = faiscas.Count - 1; i >= 0; i--)
            {
                var f = faiscas[i];
                f.vida -= dt;
                if (f.vida <= 0f || f.t == null) { if (f.t != null) Destroy(f.t.gameObject); faiscas.RemoveAt(i); continue; }
                f.v += Vector3.down * 9f * dt; f.v *= 1f - 0.8f * dt;
                f.t.position += f.v * dt;
                f.t.localScale = Vector3.one * f.tam * Mathf.Clamp01(f.vida / f.max * 1.5f);
            }
            if (t > dur && faiscas.Count == 0) Destroy(gameObject);
        }

        void OnDestroy() { foreach (var f in faiscas) if (f.t != null) Destroy(f.t.gameObject); }
    }

    // v0.9p PRESENTE no fim de cada corrida (como no Angry Birds Go): uma caixa "TOCA PARA ABRIR!" que treme, rebenta e dá
    // moedas (mais com melhor lugar; às vezes sai DOURADO, que dá o triplo). G no teclado também abre.
    public class ITMPresente : MonoBehaviour
    {
        public static void Por(RectTransform palco, int lugar, float x, float y)
        {
            var b = ITMUI.Botao(palco, "Presente", null, new Color(0, 0, 0, 0), "", 0, Color.white, null);
            ITMUI.PosC((RectTransform)b.transform, x, y, 240, 260);
            var p = b.gameObject.AddComponent<ITMPresente>();
            p.lugar = lugar;
            b.onClick.AddListener(p.Abrir);
        }

        int lugar; bool aberto, dourado; float t;
        RectTransform caixa; Text balao;

        void Start()
        {
            dourado = Random.value < 0.08f;
            var rt = (RectTransform)transform;
            caixa = ITMUI.Novo(rt, "Caixa"); ITMUI.Local(caixa, 0, 20, 10, 10);
            Color c1 = dourado ? ITMUI.Hex("FFC93C") : ITMUI.Hex("E63946"), c2 = dourado ? ITMUI.Hex("FFF1B0") : ITMUI.Hex("3CC43A");
            var corpo = ITMUI.Img(caixa, "Corpo", null, c1); ITMUI.Local(corpo.rectTransform, 0, -20, 150, 120); ITMUI.Contorno(corpo, ITMUI.AzulEscuro, 4f);
            var tampa = ITMUI.Img(caixa, "Tampa", null, Color.Lerp(c1, Color.white, 0.15f)); ITMUI.Local(tampa.rectTransform, 0, 50, 172, 40); ITMUI.Contorno(tampa, ITMUI.AzulEscuro, 4f);
            var fv = ITMUI.Img(caixa, "FitaV", null, c2); ITMUI.Local(fv.rectTransform, 0, 0, 30, 160);
            var fh = ITMUI.Img(caixa, "FitaH", null, c2); ITMUI.Local(fh.rectTransform, 0, -20, 150, 26);
            foreach (float ld in new[] { -1f, 1f }) { var l = ITMUI.Img(caixa, "Laco", "Sprites/circulo", c2); ITMUI.Local(l.rectTransform, ld * 26, 84, 50, 36); ITMUI.Contorno(l, ITMUI.AzulEscuro, 3f); }
            balao = ITMUI.Txt(rt, "Balao", dourado ? "PRESENTE DOURADO!\nTOCA PARA ABRIR!" : "TOCA PARA ABRIR!", 26, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.Local(balao.rectTransform, 0, -110, 320, 70); ITMUI.Contorno(balao, ITMUI.AzulEscuro, 3f);
            rt.localScale = Vector3.zero;
        }

        public void Abrir() { if (!aberto) { aberto = true; t = 0f; ITMSons.Compra(); } }

        void Update()
        {
            t += Time.unscaledDeltaTime;
            var rt = (RectTransform)transform;
            if (!aberto)
            {
                rt.localScale = Vector3.one * Mathf.Min(1f, t / 0.35f) * (1f + 0.04f * Mathf.Sin(t * 5f));
                float treme = Mathf.Repeat(t, 2f) < 0.3f ? Mathf.Sin(t * 60f) * 8f : 0f;   // de 2 em 2 s dá um abanão a chamar
                caixa.localRotation = Quaternion.Euler(0, 0, treme);
                if (Input.GetKeyDown(KeyCode.G)) Abrir();
                return;
            }
            if (caixa != null)
            {
                if (t < 0.6f) { caixa.localRotation = Quaternion.Euler(0, 0, Mathf.Sin(t * 70f) * 14f * t / 0.6f); caixa.localScale = Vector3.one * (1f + t * 0.4f); return; }
                Destroy(caixa.gameObject); caixa = null;
                int n = lugar <= 1 ? Random.Range(40, 91) : lugar <= 3 ? Random.Range(25, 61) : Random.Range(10, 31);
                if (dourado) n *= 3;
                ITMSons.Fanfarra();
                // v0.9p: às vezes sai um gomo grátis (15 %) ou um emote que ainda não tens (5 %)
                float sorte = Random.value; string premio = null;
                if (sorte < 0.05f)
                {
                    var falta = new List<int>();
                    for (int e = 0; e < ITMEmote.Total; e++) if (!ITMLoja.EmoteDesbloqueado(e)) falta.Add(e);
                    if (falta.Count > 0) { int esc = falta[Random.Range(0, falta.Count)]; ITMLoja.DarEmote(esc); premio = "EMOTE " + ITMEmote.Nome(esc) + "!"; }
                }
                else if (sorte < 0.20f) { ITMJornada.GomosGratis = ITMJornada.GomosGratis + 1; premio = "+1 MELHORIA GRÁTIS!"; }
                if (premio == null) ITMLoja.Ganhar(n);
                balao.text = premio ?? "+" + n + " MOEDAS!"; balao.fontSize = premio != null && premio.Length > 16 ? 34 : 46;
                ITMUI.Local(balao.rectTransform, 0, 20, 360, 90);
                for (int i = 0; i < 14; i++)
                {
                    var m = ITMUI.Img(rt, "Moeda", "Sprites/circulo", ITMUI.Amarelo); ITMUI.Local(m.rectTransform, 0, 20, 34, 34);
                    m.gameObject.AddComponent<ITMVoarUI>().vel = new Vector2(Random.Range(-420f, 420f), Random.Range(300f, 700f));
                }
            }
            balao.rectTransform.localScale = Vector3.one * (1f + 0.25f * Mathf.Max(0f, 1f - (t - 0.6f) * 3f));
        }
    }

    // pecinha de UI que salta e cai (moedas do presente)
    public class ITMVoarUI : MonoBehaviour
    {
        public Vector2 vel; float vida = 1.2f;
        void Update()
        {
            float dt = Time.unscaledDeltaTime;
            vel += Vector2.down * 1500f * dt;
            var r = (RectTransform)transform; r.anchoredPosition += vel * dt;
            vida -= dt; if (vida <= 0f) Destroy(gameObject);
        }
    }

    // v0.9p ANÚNCIO DO PODER (como no Angry Birds Go): ao usar o poder, o ícone do piloto entra em grande com o nome do
    // poder, sai uma onda de choque à volta do kart e a câmara dá um abanão
    public class ITMPoderAnuncio : MonoBehaviour
    {
        RectTransform grupo; Transform onda; Renderer ondaR; Color cor; float t;

        // v0.9q: ao usar o poder é usar e pronto — só a onda no chão e o abanão, sem cartão a explicar
        public static void Onda(Transform kart, Color cor)
        {
            if (kart == null) return;
            var a = new GameObject("Onda do poder").AddComponent<ITMPoderAnuncio>();
            a.cor = cor;
            var g = ITMPowerups.Peca(PrimitiveType.Cylinder, null, kart.position + Vector3.up * 0.3f, new Vector3(1f, 0.02f, 1f), new Color(cor.r, cor.g, cor.b, 0.6f), true);
            a.onda = g.transform; a.ondaR = g.GetComponent<Renderer>();
            ITMCamaraColisao.Abanar(0.25f);
        }

        public static void Mostrar(string icone, string nome, Transform kart, Color cor, string desc = null)
        {
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Poder", 40, out cv);
            var a = cv.gameObject.AddComponent<ITMPoderAnuncio>();
            a.cor = cor;
            a.grupo = ITMUI.PosC(ITMUI.Novo(palco, "Grupo"), 560, 330, 10, 10);
            var fita = ITMUI.Img(a.grupo, "Fita", "Sprites/pilula", new Color(0.071f, 0.078f, 0.165f, 0.85f));
            ITMUI.Local(fita.rectTransform, 190, 0, 560, 110);
            var ic = ITMUI.Img(a.grupo, "Icone", icone, Color.white); ic.preserveAspect = true;
            if (ic.sprite == null) ic.enabled = false;
            ITMUI.Local(ic.rectTransform, -60, 0, 200, 200);
            var tx = ITMUI.Txt(a.grupo, "Nome", nome + "!", 54, ITMUI.Amarelo, TextAnchor.MiddleLeft);
            ITMUI.Local(tx.rectTransform, 250, 0, 520, 100); ITMUI.Contorno(tx, ITMUI.AzulEscuro, 4f);
            tx.resizeTextForBestFit = true; tx.resizeTextMinSize = 26; tx.resizeTextMaxSize = 54;
            if (!string.IsNullOrEmpty(desc))   // v0.9p: o que o poder faz, numa frase curta
            {
                ITMUI.Local(tx.rectTransform, 250, 16, 520, 64);
                var dd = ITMUI.Txt(a.grupo, "Desc", desc, 22, Color.white, TextAnchor.MiddleLeft);
                ITMUI.Local(dd.rectTransform, 250, -30, 520, 34); ITMUI.Contorno(dd, ITMUI.AzulEscuro, 2f);
                dd.resizeTextForBestFit = true; dd.resizeTextMinSize = 14; dd.resizeTextMaxSize = 22;
            }
            if (kart != null)
            {
                var g = ITMPowerups.Peca(PrimitiveType.Cylinder, null, kart.position + Vector3.up * 0.3f, new Vector3(1f, 0.02f, 1f), new Color(cor.r, cor.g, cor.b, 0.6f), true);
                a.onda = g.transform; a.ondaR = g.GetComponent<Renderer>();
            }
            ITMCamaraColisao.Abanar(0.3f);
        }

        void Update()
        {
            t += Time.deltaTime;
            float u = Mathf.Clamp01(t / 0.25f);
            float e = 1f + 2.2f * Mathf.Pow(u - 1f, 3f) + 1.2f * Mathf.Pow(u - 1f, 2f);
            float sai = Mathf.Clamp01((t - 1.0f) / 0.25f);
            if (grupo != null)
            {
                grupo.localScale = Vector3.one * e * (1f - sai);
                grupo.localRotation = Quaternion.Euler(0, 0, Mathf.Lerp(-8f, 0f, u));
            }
            if (onda != null)
            {
                float k = Mathf.Clamp01(t / 0.55f);
                onda.localScale = new Vector3(2f + 22f * k, 0.02f, 2f + 22f * k);
                ITMPowerups.CorTransp(ondaR, new Color(cor.r, cor.g, cor.b, 0.6f * (1f - k)));
                if (k >= 1f) { Destroy(onda.gameObject); onda = null; }
            }
            if (t > 1.3f) { if (onda != null) Destroy(onda.gameObject); Destroy(gameObject); }
        }
    }
}

namespace ITMJogo
{
    // v0.9p BOSS COM MAIS PRESENÇA (inspirado no "Champion Chase" do Angry Birds Go):
    //  - o kart do boss brilha na cor da taça e deixa um rasto;
    //  - painel com a carta do boss e a distância ("BOSS 85 m À FRENTE" / "ESTÁS 40 m À FRENTE");
    //  - o boss fala: quando o passas, quando te passa e perto do fim;
    //  - MODO FÚRIA: no último quarto, se fores à frente, o boss dá um turbo forte (uma vez) — a perseguição aperta.
    public class ITMBossCorrida : MonoBehaviour
    {
        ITMPista pista; KartGame.KartSystems.ArcadeKart boss, eu;
        Text tDist, tFala; Image fundoFala; float falaT, proxAtual; int lider = 0; bool furia, furia2, ultimaFrase;
        Color cor;
        // v0.9q: BOSS MAIS DIFÍCIL — se ficar para trás, dá turbos de perseguição (não te deixa fugir só por teres o kart certo).
        // O ESPECTRO é o pior de todos: quando o deixas longe, TELETRANSPORTA-SE para mesmo atrás (ou ao lado) de ti, com um
        // clarão roxo. Faz isto no máximo 5 vezes por corrida, por isso continua a dar para ganhar.
        float proxPerseguir, proxTele; int teles; Image clarao; float claraoT;
        bool Espectro { get { return ITMTacasAB.Ativa.piloto == 21; } }
        static readonly string[] FalasTele = { "...NÃO ME ESCAPAS.", "ESTOU MESMO ATRÁS DE TI.", "A SOMBRA NÃO FICA PARA TRÁS.", "OLHA PARA O ESPELHO...", "AINDA AQUI ESTOU." };

        static readonly string[][] Falas =
        {
            new[] { "EI! ESSA FOI SÓ SORTE!", "TCHAU, LENTINHO! VAI COMER POEIRA DE PÃO RALADO!", "A META JÁ CHEIRA A COXINHA... MINHA!", "MODO FÚRIA: FRITURA MÁXIMA!" },
            new[] { "CARAGO! ISSO NÃO SE FAZ!", "LEVA COM O MOLHO, QUE EU VOU À FRENTE!", "JÁ VEJO A RIBEIRA... É MINHA!", "MODO FÚRIA: MOLHO A FERVER!" },
            new[] { "RRRAWR?! QUEM É ESTE?", "VOLTA PARA O JURÁSSICO, PEQUENINO!", "A CRATERA É MINHA DESDE SEMPRE!", "MODO FÚRIA: METEORITO!" },
            new[] { "AI! QUEIMEI-ME COM ESSA!", "DERRETE AÍ ATRÁS!", "SENTE O CALOR DA META!", "MODO FÚRIA: ERUPÇÃO!" },
            new[] { "...COMO ME VISTE?", "NEM ME VISTE PASSAR.", "A SOMBRA CHEGA SEMPRE PRIMEIRO.", "MODO FÚRIA: ESCURIDÃO TOTAL!" },
        };

        public static void Criar(ITMPista p)
        {
            if (p == null || FindFirstObjectByType<ITMBossCorrida>() != null) return;
            var g = new GameObject("ITM Boss");
            var b = g.AddComponent<ITMBossCorrida>();
            b.pista = p;
        }

        int Taca { get { return Mathf.Clamp(ITMTacasAB.TacaAtiva, 0, Falas.Length - 1); } }

        void Start()
        {
            eu = pista.KartJogador;
            // V2.1r: o boss é o kart com o PILOTO do boss (na ronda com escolta ia o 1.º da classificação, que não era o Espectro)
            int idBoss = ITMTacasAB.Ativa.piloto;
            foreach (var k in pista.Classificacao()) if (k != null && k != eu && ITMPista.PilotoDe(k) == idBoss) { boss = k; break; }
            if (boss == null) foreach (var k in pista.Classificacao()) if (k != null && k != eu) { boss = k; break; }
            if (boss == null || eu == null) { Destroy(gameObject); return; }
            cor = ITMUI.Hex(ITMTacasAB.Ativa.cor);
            var au = boss.gameObject.AddComponent<ITMAuraDourada>(); au.cor = Color.Lerp(cor, Color.white, 0.2f);
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Boss", 30, out cv);
            var painel = ITMUI.Img(palco, "Painel", "Sprites/pilula", new Color(0.071f, 0.078f, 0.165f, 0.85f));
            ITMUI.PosC(painel.rectTransform, 1640, 300, 470, 96);   // V2.1s: mais abaixo (tapava os tempos)
            var carta = ITMUI.Img(painel.transform, "Carta", ITMVariantes.Carta(ITMTacasAB.Ativa.piloto, 0), Color.white); carta.preserveAspect = true;
            ITMUI.Local(carta.rectTransform, -180, 4, 84, 104);
            var nome = ITMUI.Txt(painel.transform, "Nome", "BOSS · " + ITMTacasAB.Ativa.boss, 22, cor, TextAnchor.MiddleLeft);
            ITMUI.Local(nome.rectTransform, 50, 22, 340, 30); ITMUI.Contorno(nome, ITMUI.AzulEscuro, 2f);
            tDist = ITMUI.Txt(painel.transform, "Dist", "", 30, Color.white, TextAnchor.MiddleLeft);
            ITMUI.Local(tDist.rectTransform, 50, -16, 340, 40); ITMUI.Contorno(tDist, ITMUI.AzulEscuro, 3f);
            fundoFala = ITMUI.Img(palco, "Fala", "Sprites/pilula", Color.white);
            ITMUI.PosC(fundoFala.rectTransform, 1560, 390, 640, 70);
            tFala = ITMUI.Txt(fundoFala.transform, "T", "", 26, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            ITMUI.Encher(tFala.rectTransform); tFala.resizeTextForBestFit = true; tFala.resizeTextMinSize = 16; tFala.resizeTextMaxSize = 26;
            fundoFala.gameObject.SetActive(false);
            clarao = ITMUI.Img(palco, "Clarao", null, new Color(0.55f, 0.1f, 0.9f, 0f)); ITMUI.Encher(clarao.rectTransform); clarao.raycastTarget = false;
            if (ITMHistoria.EmFinal) ITMEspectroFinal.Criar(pista, boss);   // a última batalha tem regras próprias por ronda
            if (Espectro) ITMMundoEspectro.Atmosfera(boss.transform, eu.transform);   // céu escuro, nevoeiro roxo, relâmpagos e brasas
        }

        void Falar(string s)
        {
            if (fundoFala == null) return;
            fundoFala.gameObject.SetActive(true); tFala.text = s; falaT = 2.6f;
            fundoFala.rectTransform.localScale = Vector3.one * 0.3f;
        }

        void Update()
        {
            if (boss == null || eu == null || tDist == null) return;
            // os pilotos sentam-se uns frames depois do Start: confirma de vez em quando que seguimos o boss certo
            if (Time.frameCount % 20 == 0 && ITMPista.PilotoDe(boss) != ITMTacasAB.Ativa.piloto)
                foreach (var k in pista.Classificacao())
                    if (k != null && k != eu && ITMPista.PilotoDe(k) == ITMTacasAB.Ativa.piloto)
                    {
                        var velha = boss.GetComponent<ITMAuraDourada>(); if (velha != null) Destroy(velha);
                        boss = k; var au2 = boss.gameObject.AddComponent<ITMAuraDourada>(); au2.cor = Color.Lerp(cor, Color.white, 0.2f);
                        break;
                    }
            if (pista.JogadorTerminou) { if (tDist.transform.parent != null) tDist.transform.parent.gameObject.SetActive(false); fundoFala.gameObject.SetActive(false); return; }
            float dt = Time.deltaTime;
            if (falaT > 0f)
            {
                falaT -= dt;
                fundoFala.rectTransform.localScale = Vector3.Lerp(fundoFala.rectTransform.localScale, Vector3.one, dt * 10f);
                if (falaT <= 0f) fundoFala.gameObject.SetActive(false);
            }
            if (claraoT > 0f) { claraoT -= dt; var cc = clarao.color; cc.a = Mathf.Clamp01(claraoT / 0.5f) * 0.55f; clarao.color = cc; }
            proxAtual -= dt;
            if (proxAtual > 0f) return;
            proxAtual = 0.2f;
            if (!pista.Comecou || ITMHistoria.FinalVencido) return;   // sem vida, o Espectro já não persegue ninguém
            float dif = pista.MetrosDe(boss) - pista.MetrosDe(eu);     // > 0: o boss vai à frente
            int m = Mathf.RoundToInt(Mathf.Abs(dif));
            if (pista.Terminou(boss)) { tDist.text = "<color=#FF6B6B>CHEGOU À META</color>"; return; }   // V2.1s
            tDist.text = dif > 0f ? "<color=#FF6B6B>" + m + " m À FRENTE</color>" : "<color=#6BFF8A>ESTÁS " + m + " m À FRENTE</color>";
            int agora = dif > 3f ? 1 : dif < -3f ? -1 : lider;
            var f = ITMHistoria.EmDesbloqueio ? ITMHistoria.FalasRival : Falas[Taca];   // V2.1: falas do rival da história
            if (agora != lider && lider != 0) Falar(agora < 0 ? f[0] : f[1]);
            lider = agora;
            float prog = pista.Avanco(eu);   // 23/12: também conta nos circuitos (o boss final são 3 voltas)
            // perseguição: atrás de ti mais de 25 m -> turbo curto a cada 3,5 s
            if (dif < -25f && Time.time >= proxPerseguir) { proxPerseguir = Time.time + 3.5f; ITMMoeda.Turbo(boss, 6f, 1.4f, "boss"); }
            // ESPECTRO: teletransporte quando fica longe (mais de 30 m atrás), de 9 em 9 s, até 5 vezes
            if (Espectro && dif < -30f && teles < 5 && Time.time >= proxTele && prog < 0.97f)
            {
                bool lado = teles % 2 == 1;
                if (pista.Teletransportar(boss, eu, lado ? 0f : 6f, lado ? (teles % 4 == 1 ? 3f : -3f) : 0f))
                {
                    teles++; proxTele = Time.time + 9f;
                    claraoT = 0.6f; ITMCamaraColisao.Abanar(0.55f);
                    ITMSons.Poder(ITMItens.Item.Intangivel, false);
                    ITMMoeda.Turbo(boss, 5f, 1.2f, "boss");
                    Falar(FalasTele[(teles - 1) % FalasTele.Length]);
                }
            }
            // MODO FÚRIA: aos 60% e aos 88%, se fores à frente
            if ((!furia && prog > 0.6f && dif < -5f) || (furia && !furia2 && prog > 0.88f && dif < -3f))
            {
                if (furia) furia2 = true; furia = true;
                ITMMoeda.Turbo(boss, 9f, 2.5f, "boss");
                Falar(f[3]);
                ITMCamaraColisao.Abanar(0.4f);
            }
            if (!ultimaFrase && prog > 0.85f && dif > 0f) { ultimaFrase = true; Falar(f[2]); }
        }
    }
}
