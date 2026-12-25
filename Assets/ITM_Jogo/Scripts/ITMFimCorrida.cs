using System.Collections;
using System.Collections.Generic;
using ITMPersonagens;
using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace ITMJogo
{
    // Fim da corrida ITM:
    //  1. pop-up com a medalha (ouro, prata, bronze ou papel cartão) conforme a posição,
    //     o prémio em moedas e a XP da maestria;
    //  2. pódio no mapa com os 3 primeiros e o teu piloto a fazer um emote;
    //  3. conforme o modo: classificação da TAÇA (e troféu no fim), resultado da SÉRIE, ou
    //     (no CONTRA-RELÓGIO) o tempo, a medalha e os recordes.
    public partial class ITMFimCorrida : MonoBehaviour
    {
        public ITMPista pista;
        bool acabou;

        static readonly string[] Titulos = { "OURO!", "PRATA!", "BRONZE!", "PAPEL CARTÃO..." };
        static readonly string[] Cores = { "FFC93C", "D6DCE6", "D08A4A", "C49A6C" };
        static readonly string[] CoresEscuras = { "9A6A00", "6B7486", "7A4515", "6E4E2E" };

        RectTransform palco;
        Camera camPodio;
        Transform podio;
        float angCam;

        // V2.1r: o GameFlowManager do Karting tinha um som de vitória próprio (tocava de repente, sem fade, por cima do
        // jingle do ITM). Tira-se o som logo no arranque; o jingle com fade fica a cargo do ITMMusica.
        void Start()
        {
            foreach (var g in FindObjectsByType<GameFlowManager>(FindObjectsSortMode.InstanceID)) g.victorySound = null;
            if (!ITMOnline.EmCorrida) ITMReplay.Iniciar(pista);   // REMAKE: grava a corrida para a REPETIÇÃO
        }

        void Update()
        {
            if (!acabou && pista != null && pista.JogadorTerminou) StartCoroutine(Fim());
            if (camPodio != null && podio != null && !camLivre)
            {
                angCam += Time.deltaTime;
                float a = Mathf.Sin(angCam * 0.35f) * 28f;
                var alvo = podio.position + Vector3.up * 2.4f;
                var dir = Quaternion.Euler(0, a, 0) * podio.forward;
                camPodio.transform.position = alvo + dir * 9.5f + Vector3.up * 1.6f;
                camPodio.transform.LookAt(alvo);
            }
        }

        static int Piloto(int jogador)
        {
            return Mathf.Clamp(PlayerPrefs.GetInt(jogador == 2 ? ITMMultijogador.ChavePiloto2 : "ITM_Piloto", 0), 0, ITMElenco.Total - 1);
        }

        IEnumerator Fim()
        {
            acabou = true;
            foreach (var g in FindObjectsByType<GameFlowManager>(FindObjectsSortMode.InstanceID))
            {
                g.enabled = false;
                if (g.winDisplayMessage != null) g.winDisplayMessage.gameObject.SetActive(false);
            }

            var classif = pista.Classificacao();
            var kartJ = pista.KartJogador;
            var kartJ2 = pista.KartJogador2;
            int pos = Mathf.Clamp(classif.IndexOf(kartJ) + 1, 1, 99);
            int pos2 = kartJ2 != null ? Mathf.Clamp(classif.IndexOf(kartJ2) + 1, 1, 99) : 99;
            int melhor = Mathf.Min(pos, pos2);
            int medalha = Mathf.Min(melhor, 4) - 1;

            if (pos == 1) { var ap = ITMAnimPiloto.De(kartJ); if (ap != null) ap.Tocar(ITMAnimPiloto.Tipo.Vencer, 4f); }   // v0.9o
            if (kartJ != null && !ITMModo.ContraRelogio) ITMFogosMeta.Lancar(kartJ.transform, melhor);   // v0.9p fogos na meta
            if (ITMReplay.Atual != null) ITMReplay.Atual.PararDaquiA(4f);
            // REMAKE: câmara lenta na meta (fora do online)
            if (!ITMOnline.EmCorrida && kartJ != null) yield return StartCoroutine(CamaraMeta(kartJ, melhor));
            else yield return new WaitForSeconds(0.6f);
            if (kartJ != null) kartJ.SetCanMove(false);
            if (kartJ2 != null) kartJ2.SetCanMove(false);
            Cursor.lockState = CursorLockMode.None;
            Cursor.visible = true;

            yield return StartCoroutine(ITMCortina.Tapar());   // 25/12: da meta para o pódio sem corte
            // esconde os HUDs da corrida
            foreach (var c in FindObjectsByType<Canvas>(FindObjectsSortMode.InstanceID)) if (c.isRootCanvas && c.gameObject.name != "ITM Avisos") c.enabled = false;

            Canvas cv;
            palco = ITMUI.NovoCanvas("UI FimCorrida", 50, out cv);
            var escuro = ITMUI.Img(cv.transform, "Escurecer", null, new Color(0.03f, 0.04f, 0.15f, 0f));
            ITMUI.Encher(escuro.rectTransform);
            escuro.rectTransform.SetAsFirstSibling();

            if (ITMModo.ContraRelogio)
            {
                escuro.color = new Color(0.03f, 0.04f, 0.15f, 0.6f);
                yield return StartCoroutine(FimContraRelogio(kartJ));
                yield break;
            }
            if (ITMModo.Fruta)
            {
                escuro.color = new Color(0.03f, 0.04f, 0.15f, 0.6f);
                yield return StartCoroutine(FimFruta());
                yield break;
            }

            // prémios, XP, conquistas e desafios
            string resumo = Recompensas(kartJ, pos, kartJ2, pos2);

            // ------------------------------------------------ medalha
            var grupo = ITMUI.PosC(ITMUI.Novo(palco, "Medalha"), 960, 470, 10, 10);
            var corM = ITMUI.Hex(Cores[medalha]);
            var corE = ITMUI.Hex(CoresEscuras[medalha]);
            // v0.9o MEDALHA NOVA: raios a rodar por trás, fita em V com risca branca, aro de duas cores, centro com brilho,
            // "ITM KART" e o lugar ao meio (no estilo dos ecrãs novos: cores chapadas e contornos)
            string[] fitas = { "E63946", "2F6BEA", "2BA84A", "8B6B45" };
            var corFita = ITMUI.Hex(fitas[medalha]);
            var raios = ITMUI.Novo(grupo, "Raios"); ITMUI.Local(raios, 0, 0, 10, 10);
            for (int i = 0; i < 12; i++)
            {
                var r = ITMUI.Img(raios, "Raio", null, new Color(corM.r, corM.g, corM.b, medalha == 3 ? 0.12f : 0.3f));
                ITMUI.Local(r.rectTransform, 0, 0, 46, 720);
                r.rectTransform.localRotation = Quaternion.Euler(0, 0, i * 15f);
            }
            raios.gameObject.AddComponent<ITMGirarUI>().vel = 18f;
            foreach (float lado in new[] { -1f, 1f })
            {
                var fv = ITMUI.Img(grupo, "Fita", null, corFita);
                ITMUI.Local(fv.rectTransform, lado * 62f, 200, 104, 300);
                fv.rectTransform.localRotation = Quaternion.Euler(0, 0, -lado * 20f);
                ITMUI.Contorno(fv, ITMUI.AzulEscuro, 4f);
                var risca = ITMUI.Img(fv.transform, "Risca", null, new Color(1, 1, 1, 0.9f));
                ITMUI.Local(risca.rectTransform, 0, 0, 26, 300);
            }
            var argola = ITMUI.Img(grupo, "Argola", null, corE);
            ITMUI.Local(argola.rectTransform, 0, 168, 120, 36); ITMUI.Contorno(argola, ITMUI.AzulEscuro, 3f);
            var aroFora = ITMUI.Img(grupo, "AroFora", "Sprites/circulo", corE);
            ITMUI.Local(aroFora.rectTransform, 0, 0, 346, 346); ITMUI.Contorno(aroFora, ITMUI.AzulEscuro, 6f);
            var aro = ITMUI.Img(grupo, "Aro", "Sprites/circulo", corM);
            ITMUI.Local(aro.rectTransform, 0, 0, 318, 318);
            var aroDentro = ITMUI.Img(grupo, "AroDentro", "Sprites/circulo", corE);
            ITMUI.Local(aroDentro.rectTransform, 0, 0, 262, 262);
            var disco = ITMUI.Img(grupo, "Disco", "Sprites/circulo", Color.Lerp(corM, Color.white, 0.12f));
            ITMUI.Local(disco.rectTransform, 0, 0, 248, 248);
            disco.gameObject.AddComponent<Mask>().showMaskGraphic = true;
            for (int i = 0; i < 16; i++)   // pontinhos à volta, no aro
            {
                float ang = i * Mathf.PI * 2f / 16f;
                var pt = ITMUI.Img(grupo, "Ponto", "Sprites/circulo", corE);
                ITMUI.Local(pt.rectTransform, Mathf.Cos(ang) * 145f, Mathf.Sin(ang) * 145f, 12, 12);
            }
            var brilho = ITMUI.Img(disco.transform, "Brilho", "Sprites/brilho", new Color(1, 1, 1, medalha == 3 ? 0.15f : 0.7f));
            ITMUI.Local(brilho.rectTransform, -400, 0, 110, 520);
            brilho.rectTransform.localRotation = Quaternion.Euler(0, 0, -25);
            var marca = ITMUI.Txt(disco.transform, "Marca", "ITM KART", 26, corE, TextAnchor.MiddleCenter);
            ITMUI.Local(marca.rectTransform, 0, 74, 220, 36);
            var num = ITMUI.Txt(disco.transform, "Numero", melhor + ".º", 118, corE, TextAnchor.MiddleCenter);
            ITMUI.Local(num.rectTransform, 0, -14, 240, 160);
            ITMUI.Contorno(num, new Color(1, 1, 1, 0.85f), 4);

            string titTexto = Titulos[medalha];
            if (kartJ2 != null) titTexto = (pos < pos2 ? ITMProgresso.Nome(1) : ITMProgresso.Nome(2)) + " À FRENTE!";
            var titulo = ITMUI.Txt(palco, "Titulo", titTexto, 110, medalha == 3 ? ITMUI.Hex("E8D2B0") : ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(titulo.rectTransform, 960, 790, 1600, 140);
            ITMUI.Contorno(titulo, ITMUI.AzulEscuro, 6);
            titulo.resizeTextForBestFit = true; titulo.resizeTextMinSize = 50; titulo.resizeTextMaxSize = 110;
            var sub = ITMUI.Txt(palco, "Sub", resumo, 34, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(sub.rectTransform, 960, 900, 1700, 100);
            ITMUI.Contorno(sub, ITMUI.AzulEscuro, 3);

            ITMMusica.Fim(medalha < 3);
            if (medalha < 3) { ITMSons.Fanfarra(); StartCoroutine(Confetis(medalha == 0 ? 120 : 70)); ITMVozes.Jogador(1, "vit"); }   // v0.9v: grito de vitória
            else ITMSons.Triste();

            // aparecer: cresce com "salto" e gira como uma moeda
            float t = 0f;
            while (t < 1.1f)
            {
                t += Time.deltaTime;
                float u = Mathf.Clamp01(t / 0.55f);
                float e = 1f + 2.2f * Mathf.Pow(u - 1f, 3f) + 1.2f * Mathf.Pow(u - 1f, 2f);
                float giro = Mathf.Cos(Mathf.Clamp01(t / 1.1f) * Mathf.PI * 4f);
                grupo.localScale = new Vector3(e * giro, e, 1f);
                titulo.rectTransform.localScale = Vector3.one * Mathf.Clamp01((t - 0.3f) / 0.3f);
                escuro.color = new Color(0.03f, 0.04f, 0.15f, Mathf.Clamp01(t / 0.4f) * 0.55f);
                yield return null;
            }
            grupo.localScale = Vector3.one;

            // brilho a passar e baloiçar (o papel cartão "murcha")
            t = 0f;
            while (t < 2.4f)
            {
                t += Time.deltaTime;
                brilho.rectTransform.anchoredPosition = new Vector2(Mathf.Lerp(-400, 400, (t % 1.2f) / 1.2f), 0);
                grupo.localRotation = Quaternion.Euler(0, 0, medalha == 3 ? Mathf.Lerp(0, -14, t / 2.4f) + Mathf.Sin(t * 5f) * 2f : Mathf.Sin(t * 3f) * 4f);
                yield return null;
            }

            int idJ = Piloto(1);
            int emote = pos > 3 ? ITMEmote.Triste : ITMLoja.EmotePodio(idJ);

            // a medalha encolhe para o canto e aparecem os botões
            Vector2 p0 = grupo.anchoredPosition, p1 = new Vector2(215, -250);
            Vector2 t0 = titulo.rectTransform.anchoredPosition, t1 = new Vector2(960, -80);
            t = 0f;
            while (t < 0.6f)
            {
                t += Time.deltaTime;
                float u = Mathf.SmoothStep(0, 1, t / 0.6f);
                grupo.anchoredPosition = Vector2.Lerp(p0, p1, u);
                grupo.localScale = Vector3.one * Mathf.Lerp(1f, 0.55f, u);
                titulo.rectTransform.anchoredPosition = Vector2.Lerp(t0, t1, u);
                titulo.rectTransform.localScale = Vector3.one * Mathf.Lerp(1f, 0.7f, u);
                sub.rectTransform.anchoredPosition = Vector2.Lerp(new Vector2(960, -900), new Vector2(960, -175), u);
                escuro.color = new Color(0.03f, 0.04f, 0.15f, Mathf.Lerp(0.55f, 0f, u));
                yield return null;
            }

            // ------------------------------------------------ pódio — REMAKE: CERIMÓNIA (cada lugar é revelado com câmara e impacto)
            MontarPodio(classif, kartJ, pos, emote);
            titulo.gameObject.SetActive(false); sub.gameObject.SetActive(false); grupo.gameObject.SetActive(false);
            yield return StartCoroutine(Cerimonia(classif, kartJ, pos));
            titulo.gameObject.SetActive(true); sub.gameObject.SetActive(true); grupo.gameObject.SetActive(true);

            var tEmote = ITMUI.Txt(palco, "Emote", "EMOTE: " + ITMEmote.Nome(emote), 30, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(tEmote.rectTransform, 960, 905, 1000, 44);
            ITMUI.Contorno(tEmote, ITMUI.AzulEscuro, 3);

            // ------------------------------------------------ conforme o modo
            if (ITMModo.Atual == ITMModo.Modo.Serie && ITMModo.SerieAtiva && kartJ2 != null) FimSerie(pos, pos2);
            else
            {
                TabelaResultados(classif, kartJ, kartJ2);
                // v0.9p: o presente aparece no pódio (top 3) ou de 4 em 4 corridas (todas as corridas tirava-lhe a graça)
                if (melhor <= 3 || ITMProgresso.Contador("corridas") % 4 == 0) ITMPresente.Por(palco, melhor, 260, 690);
                if (ITMHistoria.Ativo) FaixaHistoria(ITMHistoria.Avaliar(pos, 0, 0));   // V2.1 modo história
                BotoesFim(SceneManager.GetActiveScene().name);
            }
        }

        // V2.1q: as taças antigas do free play saíram (o boss da história usa o ITMTacasAB por dentro)

        // ------------------------------------------------------------ V2.1: resultado no MODO HISTÓRIA
        void FaixaHistoria(ITMHistoria.Resultado r)
        {
            var f = ITMUI.Img(palco, "FaixaHistoria", "Sprites/pilula", r.passou ? ITMUI.Laranja : ITMUI.Vermelho);
            ITMUI.PosC(f.rectTransform, 960, 46, 1300, 72);
            ITMUI.Sombra(f, new Color(0, 0, 0, 0.4f), 5f);
            string est = ITMHistoria.E == ITMHistoria.EventoDesbloqueio ? "" : ITMHistoriaCorrida.Estrelas(r.estrelas) + "  ";
            var t = ITMUI.Txt(f.transform, "T", est + (r.texto ?? ""), 34, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Encher(t.rectTransform); ITMUI.Contorno(t, ITMUI.AzulEscuro, 3f); ITMUI.UmaLinha(t, 34, 16);
            if (!string.IsNullOrEmpty(r.premio))
            {
                var tp = ITMUI.Txt(palco, "PremioHistoria", r.premio, 26, ITMUI.Amarelo, TextAnchor.MiddleCenter);
                ITMUI.PosC(tp.rectTransform, 960, 104, 1300, 36); ITMUI.Contorno(tp, ITMUI.AzulEscuro, 3f);
            }
            if (r.passou) { ITMSons.Fanfarra(); StartCoroutine(Confetis(r.pistaFeita ? 180 : 60)); }
            if (r.pistaFeita) ITMCartaoBoss.Mostrar(true);
            if (r.pistaFeita && ITMVitoriaFinal.Pendente) StartCoroutine(VitoriaFinal());   // V2.1q: venceste o Espectro
        }

        System.Collections.IEnumerator VitoriaFinal()
        {
            yield return new WaitForSecondsRealtime(3.2f);
            ITMVitoriaFinal.Abrir();
        }

        void BotoesFim(string cena)
        {
            BotaoRepeticao();
            if (ITMHistoria.Ativo)
            {
                var r = ITMHistoria.Ultimo;
                bool proxRonda = ITMHistoria.E == ITMHistoria.EventoDesbloqueio && r.passou && !r.pistaFeita;
                var bh = Botao(proxRonda ? "RONDA " + (ITMHistoria.RondaAtual + 1) : "REPETIR", 560, () => ITMCarregamento.Ir(cena));
                Botao("MODOS", 960, () => { ITMHistoriaUI.AbrirNaPista = true; ITMSelecaoPersonagem.AbrirHistoriaAoEntrar = true; ITMCortina.Cena(ITMSelecaoPersonagem.Cena); });
                // V2.1j: CONCLUIR volta à GARAGEM DO BIOMA que se está a jogar (antes ia para a do free play)
                Botao("CONCLUIR", 1360, () => { ITMHistoria.Sair(); ITMHistoriaUI.AbrirGaragemAoEntrar = true; ITMSelecaoPersonagem.AbrirHistoriaAoEntrar = true; ITMGaragemTeste.EntrarComElevador = true; ITMModo.Terminar(); ITMCortina.Cena(ITMSelecaoPersonagem.Cena); });
                return;   // V2.1j: sem botão pré-escolhido (o ESPAÇO do acelerador/salto já não repete a corrida sem querer)
            }
            var b = Botao("REPETIR", 560, () => ITMCarregamento.Ir(cena));
            Botao("OUTRO MAPA", 960, () => { ITMEventoSemana.Ativo = false; ITMSelecaoPersonagem.ComecarNaPartida = true; ITMCortina.Cena(ITMSelecaoPersonagem.Cena); });
            Botao("CONCLUIR", 1360, Concluir);
        }

        // ------------------------------------------------------------ v0.9n: fim do APANHA-FRUTA
        IEnumerator FimFruta()
        {
            string cena = SceneManager.GetActiveScene().name;
            int n = ITMFruta.Apanhadas, total = ITMFruta.Total;
            int est = ITMFruta.Estrelas(n, total);
            int antes = ITMFruta.Melhor(cena);
            bool novo = ITMFruta.Guardar(cena, n);
            int moedas = est * 50;   // v0.9o: no apanha-fruta não se apanham moedas; o prémio vem das estrelas
            ITMLoja.Ganhar(moedas);
            int id = Piloto(1);
            ITMMaestria.Ganhar(id, 25 + est * 10);
            // v0.9o: o apanha-fruta também conta para os desafios e para a jornada (2 ou 3 estrelas = "vitória")
            var rf = new ITMResultado
            {
                jogador = 1, lugar = est >= 2 ? 1 : 4, total = 6, piloto = id, dificuldade = ITMDificuldade.Atual, mapa = cena,
                kart = PlayerPrefs.GetString(ITMKarts.Chave, ""), modo = ITMModo.Atual, stats = ITMEventos.De(1),
            };
            ITMDesafios.FimCorrida(rf); ITMGemas.VerDesafiosDoDia(); ITMMissoes.FimCorrida(rf); ITMEventoSemana.FimCorrida(rf);   // V2.1: 1 joia por dia com os 3 desafios feitos
            string jf = ITMJornada.FimCorrida(rf, moedas);
            if (jf.Length > 0) ITMAvisos.Mostrar("JORNADA", jf, ITMUI.Hex("B060FF"));
            PlayerPrefs.Save();

            var titulo = ITMUI.Txt(palco, "Titulo", est == 3 ? "FRUTA PERFEITA!" : est > 0 ? "BOA COLHEITA!" : "POUCA FRUTA...", 100, est > 0 ? ITMUI.Amarelo : Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(titulo.rectTransform, 960, 150, 1600, 130); ITMUI.Contorno(titulo, ITMUI.AzulEscuro, 6);
            var tn = ITMUI.Txt(palco, "N", n + " / " + total, 150, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(tn.rectTransform, 960, 340, 1000, 180); ITMUI.Contorno(tn, ITMUI.AzulEscuro, 6);
            var ests = new List<RectTransform>();
            for (int k = 0; k < 3; k++)
            {
                var e = ITMUI.Img(palco, "Estrela" + k, "Sprites/circulo", k < est ? ITMUI.Amarelo : ITMUI.Hex("3B4175"));
                ITMUI.PosC(e.rectTransform, 960 + (k - 1) * 170, 560 - (k == 1 ? 30 : 0), 140, 140);
                ITMUI.Contorno(e, ITMUI.AzulEscuro, 5f);
                var tt = ITMUI.Txt(e.transform, "T", (k == 0 ? 35 : k == 1 ? 55 : 75) + "%", 34, ITMUI.AzulEscuro, TextAnchor.MiddleCenter); ITMUI.Encher(tt.rectTransform);
                e.rectTransform.localScale = Vector3.zero;
                ests.Add(e.rectTransform);
            }
            var info = ITMUI.Txt(palco, "Info", "+" + moedas + " moedas" + (novo ? " · NOVO RECORDE!" : antes > 0 ? " · recorde: " + antes : ""), 34, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(info.rectTransform, 960, 720, 1200, 60); ITMUI.Contorno(info, ITMUI.AzulEscuro, 3);
            if (ITMHistoria.Ativo) FaixaHistoria(ITMHistoria.Avaliar(0, 0, est));
            else if (est > 0) { ITMSons.Fanfarra(); StartCoroutine(Confetis(40 + est * 30)); }
            float t = 0f;
            while (t < 1.2f)
            {
                t += Time.deltaTime;
                for (int k = 0; k < ests.Count; k++)
                {
                    float u = Mathf.Clamp01((t - k * 0.25f) / 0.35f);
                    float e = 1f + 2.2f * Mathf.Pow(u - 1f, 3f) + 1.2f * Mathf.Pow(u - 1f, 2f);
                    ests[k].localScale = Vector3.one * (u <= 0f ? 0f : e);
                }
                yield return null;
            }
            BotoesFim(cena);
        }

        // V2.1: CONCLUIR volta à GARAGEM (com o piloto e o kart da corrida; o kart sobe do chão como acabado de escolher)
        static void Concluir()
        {
            ITMEventoSemana.Ativo = false;
            ITMModo.Terminar();
            ITMSelecaoPersonagem.ComecarNaPartida = false;
            ITMGaragemTeste.EntrarComElevador = true;
            ITMCortina.Cena(ITMSelecaoPersonagem.Cena);
        }

        static void IrMenu()
        {
            ITMEventoSemana.Ativo = false;
            ITMModo.Terminar();
            ITMCortina.Cena(ITMMenuPrincipal.Cena);
        }

        Button Botao(string texto, float cx, System.Action acao)
        {
            var b = ITMUI.Botao(palco, texto, "Sprites/hexagono", ITMUI.Laranja, texto, 40, ITMUI.AzulEscuro, acao);
            ITMUI.PosC((RectTransform)b.transform, cx, 1000, 380, 90);
            b.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 90f;
            return b;
        }

        static void Selecionar(Button b) { if (EventSystem.current != null && b != null) EventSystem.current.SetSelectedGameObject(b.gameObject); }

        // ------------------------------------------------------------ prémios, XP, desafios e conquistas
        string Recompensas(ArcadeKart kartJ, int pos, ArcadeKart kartJ2, int pos2)
        {
            int dif = ITMDificuldade.Atual;
            string cena = SceneManager.GetActiveScene().name;
            int total = pista.TotalCorredores;
            int premio = ITMDificuldade.Premio(pos);
            ITMLoja.Ganhar(premio);
            string l1 = pos + ".º LUGAR (" + ITMDificuldade.Nomes[dif] + ")   ·   PRÉMIO +" + premio + "   ·   PISTA +" + ITMPista.Moedas;
            int premio2 = 0;
            if (kartJ2 != null)
            {
                premio2 = ITMDificuldade.Premio(pos2);
                ITMLoja.Ganhar(premio2);
                l1 = ITMProgresso.Nome(1) + " " + pos + ".º (+" + premio + ")   ·   " + ITMProgresso.Nome(2) + " " + pos2 + ".º (+" + premio2 + ")";
            }
            string l2 = "";
            ITMResultado r1 = null;
            for (int j = 1; j <= (kartJ2 != null ? 2 : 1); j++)
            {
                int p = j == 1 ? pos : pos2;
                int id = Piloto(j);
                int xp = ITMMaestria.XPCorrida(p, dif);
                ITMMaestria.Ganhar(id, xp);
                l2 += (l2.Length > 0 ? "   ·   " : "") + ITMElenco.Nomes[id] + " +" + xp + " XP (maestria " + ITMMaestria.Nivel(id) + ")";
                var r = new ITMResultado
                {
                    jogador = j, lugar = p, total = total, piloto = id, dificuldade = dif, mapa = cena,
                    kart = j == 1 ? PlayerPrefs.GetString(ITMKarts.Chave, "") : PlayerPrefs.GetString(ITMMultijogador.ChaveKart2, ""),
                    modo = ITMModo.Atual, stats = ITMEventos.De(j),
                };
                ITMConquistas.FimCorrida(r);
                ITMDesafios.FimCorrida(r); ITMGemas.VerDesafiosDoDia(); ITMMissoes.FimCorrida(r); ITMEventoSemana.FimCorrida(r);   // V2.1: 1 joia por dia com os 3 desafios feitos
                ITMProgresso.Somar("corridas");
                if (p == 1) ITMProgresso.Somar("vitorias");
                if (j == 1) r1 = r;
            }
            // v0.9o JORNADA: 1.ª vitória do dia, mapa da semana, iniciante, quilómetros e gomos grátis, passe
            string l3 = ITMJornada.FimCorrida(r1, premio);
            PlayerPrefs.Save();
            return l1 + "\n<size=26>" + l2 + "   ·   CARTEIRA: " + ITMLoja.Moedas + "</size>" + (l3.Length > 0 ? "\n<size=24><color=#C9A6FF>" + l3 + "</color></size>" : "");
        }

        // tabela final: lugar, piloto e tempo de todos (os bots que ainda não acabaram aparecem "a correr")
        // v0.9o: no estilo novo — fita amarela inclinada com faixa xadrez, uma pílula por corredor (como os retratos do
        // HUD: medalha com o lugar, cara do piloto, nome e tempo), a do jogador em laranja; entram uma a uma
        void TabelaResultados(List<ArcadeKart> classif, ArcadeKart kartJ, ArcadeKart kartJ2)
        {
            int n = Mathf.Min(classif.Count, 8);
            var raiz = ITMUI.PosC(ITMUI.Novo(palco, "Resultados"), 1600, 470, 560, 10);
            float topo = 32f * n + 70f;
            var fita = ITMUI.Img(raiz, "Fita", "Sprites/pilula", ITMUI.Amarelo);
            ITMUI.Local(fita.rectTransform, 0, topo, 440, 82);
            fita.pixelsPerUnitMultiplier = 128f / 82f;
            fita.rectTransform.localRotation = Quaternion.Euler(0, 0, 3f);
            ITMUI.Contorno(fita, ITMUI.AzulEscuro, 5f);
            var tf = ITMUI.Txt(fita.rectTransform, "T", "RESULTADOS", 46, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            ITMUI.Encher(tf.rectTransform);
            var xadrez = ITMUI.Novo(raiz, "Xadrez"); ITMUI.Local(xadrez, 0, topo - 58, 400, 20);
            xadrez.localRotation = Quaternion.Euler(0, 0, 3f);
            var rx = xadrez.gameObject.AddComponent<RawImage>(); rx.texture = XadrezPB(); rx.uvRect = new Rect(0, 0, 20, 1);
            string[] corLugar = { "FFC93C", "D6DCE6", "D08A4A" };
            for (int i = 0; i < n; i++)
            {
                var k = classif[i];
                bool j1 = k == kartJ, j2 = kartJ2 != null && k == kartJ2, eu = j1 || j2;
                int id = j1 ? Piloto(1) : j2 ? Piloto(2) : ITMPista.PilotoDe(k);
                string nome = j1 ? ITMProgresso.Nome(1) : j2 ? ITMProgresso.Nome(2) : id >= 0 ? ITMElenco.Nomes[id].ToUpperInvariant() : "BOT";
                float t = pista.TempoFinal(k);
                var linha = ITMUI.Img(raiz, "Linha" + i, "Sprites/pilula", eu ? new Color(1f, 0.62f, 0.11f, 0.95f) : new Color(0.071f, 0.078f, 0.165f, 0.9f));
                float y = topo - 110f - i * 64f;
                ITMUI.Local(linha.rectTransform, 0, y, 540, 58);
                linha.pixelsPerUnitMultiplier = 128f / 58f;
                ITMUI.Contorno(linha, ITMUI.AzulEscuro, 3f);
                var med = ITMUI.Img(linha.rectTransform, "Lugar", "Sprites/circulo", i < 3 ? ITMUI.Hex(corLugar[i]) : ITMUI.Linha);
                ITMUI.Local(med.rectTransform, -238, 0, 50, 50); ITMUI.Contorno(med, ITMUI.AzulEscuro, 3f);
                var tl = ITMUI.Txt(med.rectTransform, "N", (i + 1).ToString(), 30, i < 3 ? ITMUI.AzulEscuro : Color.white, TextAnchor.MiddleCenter);
                ITMUI.Encher(tl.rectTransform);
                var circ = ITMUI.Img(linha.rectTransform, "Cara", "Sprites/circulo", Color.white);
                ITMUI.Local(circ.rectTransform, -180, 0, 48, 48);
                circ.gameObject.AddComponent<Mask>().showMaskGraphic = true;
                if (id >= 0)
                {
                    var foto = ITMUI.Img(circ.transform, "Foto", "Retratos/" + id.ToString("00") + "_" + ITMElenco.Ficheiros[id], Color.white);
                    ITMUI.Local(foto.rectTransform, 0, -5, 100, 50);
                }
                var tn = ITMUI.Txt(linha.rectTransform, "Nome", nome, 28, eu ? ITMUI.AzulEscuro : Color.white, TextAnchor.MiddleLeft);
                ITMUI.Local(tn.rectTransform, -10, 0, 300, 50);
                tn.resizeTextForBestFit = true; tn.resizeTextMinSize = 16; tn.resizeTextMaxSize = 28;
                if (!eu) ITMUI.Contorno(tn, ITMUI.AzulEscuro, 2f);
                var tt = ITMUI.Txt(linha.rectTransform, "Tempo", t > 0f ? ITMProgresso.Tempo(t) : "a correr...", t > 0f ? 28 : 22,
                                   eu ? ITMUI.AzulEscuro : (t > 0f ? ITMUI.Amarelo : new Color(1, 1, 1, 0.6f)), TextAnchor.MiddleRight);
                ITMUI.Local(tt.rectTransform, 200, 0, 140, 50);
                var e = linha.gameObject.AddComponent<ITMEntrarUI>(); e.atraso = 0.08f * i;
            }
        }

        static Texture2D texPB;
        static Texture2D XadrezPB()
        {
            if (texPB != null) return texPB;
            texPB = new Texture2D(2, 2, TextureFormat.RGBA32, false);
            var p = new Color(0.08f, 0.08f, 0.1f); var b = new Color(0.96f, 0.96f, 0.95f);
            texPB.SetPixels(new[] { p, b, b, p });
            texPB.filterMode = FilterMode.Point; texPB.wrapMode = TextureWrapMode.Repeat; texPB.Apply();
            return texPB;
        }

        // ------------------------------------------------------------ taça
        RectTransform Painel(string titulo, float cx, float cy, float w, float h, Color cor)
        {
            var p = ITMUI.Img(palco, "Painel", "Sprites/painel", new Color(0.071f, 0.078f, 0.165f, 0.92f));
            ITMUI.PosC(p.rectTransform, cx, cy, w, h);
            p.pixelsPerUnitMultiplier = 1.5f;
            var mold = ITMUI.Img(p.transform, "Moldura", "Sprites/moldura", cor);
            ITMUI.Encher(mold.rectTransform);
            var t = ITMUI.Txt(p.transform, "Titulo", titulo, 40, cor, TextAnchor.MiddleCenter);
            ITMUI.Local(t.rectTransform, 0, h * 0.5f - 40, w - 40, 54);
            ITMUI.Contorno(t, ITMUI.AzulEscuro, 3);
            return p.rectTransform;
        }

        void FimSerie(int pos, int pos2)
        {
            BotaoRepeticao();
            int venc = pos < pos2 ? 1 : 2;
            ITMModo.SerieVitorias[venc]++;
            ITMModo.SerieCorrida++;
            ITMRivalidade.Corrida(venc);
            var cor = ITMUI.LaranjaClaro;
            bool acabou = ITMModo.SerieAcabou;
            var p = Painel(acabou ? "FIM DA SÉRIE" : "SÉRIE · MELHOR DE " + ITMModo.SerieMelhorDe, 1560, 470, 620, 520, cor);
            string s = "<size=64>" + ITMModo.SerieVitorias[1] + "  -  " + ITMModo.SerieVitorias[2] + "</size>\n" +
                       ITMProgresso.Nome(1) + "  vs  " + ITMProgresso.Nome(2) + "\n\n";
            if (acabou)
            {
                int vs = ITMModo.SerieVitorias[1] > ITMModo.SerieVitorias[2] ? 1 : 2;
                ITMRivalidade.Serie(vs);
                ITMConquistas.SerieGanha(ITMModo.SerieVitorias[vs == 1 ? 2 : 1]);
                s += "<color=#FFD23F>" + ITMProgresso.Nome(vs) + " GANHA A SÉRIE!</color>\n\n";
            }
            else s += "Primeiro a " + ITMModo.VitoriasParaGanhar + " vitórias ganha.\n\n";
            s += "<size=26>" + ITMRivalidade.Texto() + "</size>";
            var corpo = ITMUI.Txt(p, "Placar", s, 34, Color.white, TextAnchor.UpperCenter);
            ITMUI.Local(corpo.rectTransform, 0, -40, 560, 420);
            Button b;
            if (!acabou) b = Botao("PRÓXIMA CORRIDA", 760, () => ITMCarregamento.Ir(ITMModo.ProximoMapaSerie()));
            else b = Botao("NOVA SÉRIE", 760, () => { ITMModo.ComecarSerie(ITMModo.SerieMelhorDe, SceneManager.GetActiveScene().name); ITMCarregamento.Ir(ITMModo.ProximoMapaSerie()); });
            b.GetComponentInChildren<Text>().fontSize = 34;
            Botao("CONCLUIR", 1160, Concluir);
            Selecionar(b);
        }

        // ------------------------------------------------------------ contra-relógio
        IEnumerator FimContraRelogio(ArcadeKart kartJ)
        {
            string cena = SceneManager.GetActiveScene().name;
            float tempo = kartJ != null ? pista.TempoFinal(kartJ) : -1f;
            if (tempo <= 0f) tempo = ITMPista.TempoCorrida;
            var grav = kartJ != null ? kartJ.GetComponent<ITMGravador>() : null;
            if (grav != null) grav.Parar();
            float antes = ITMContraRelogio.Recorde(cena);
            bool novo = antes <= 0f || tempo < antes;
            if (novo && grav != null) { grav.gravacao.tempo = tempo; ITMContraRelogio.GuardarFantasma(cena, grav.gravacao); ITMContraRelogio.ExportarFantasma(cena, ITMProgresso.Nome(1)); }
            if (novo && antes > 0f) ITMProgresso.Somar("recordes_batidos");
            int id = Piloto(1);
            int lugar = ITMContraRelogio.Registar(cena, ITMProgresso.Nome(1), tempo, id);
            int medalha = ITMContraRelogio.MedalhaPara(pista, tempo);
            int moedas = ITMContraRelogio.EntregarMedalha(cena, medalha);
            ITMLoja.Ganhar(moedas);
            int xp = 30 + medalha * 10;
            ITMMaestria.Ganhar(id, xp);
            var r = new ITMResultado
            {
                jogador = 1, lugar = 1, total = 1, piloto = id, dificuldade = ITMDificuldade.Atual, mapa = cena,
                kart = PlayerPrefs.GetString(ITMKarts.Chave, ""), modo = ITMModo.Modo.ContraRelogio,
                stats = ITMEventos.De(1), recordeBatido = novo && antes > 0f,
            };
            ITMConquistas.FimCorrida(r);
            ITMDesafios.FimCorrida(r); ITMGemas.VerDesafiosDoDia(); ITMMissoes.FimCorrida(r); ITMEventoSemana.FimCorrida(r);   // V2.1: 1 joia por dia com os 3 desafios feitos
            ITMAvisos.Mostrar("DESAFIA UM AMIGO", ITMDesafioAmigo.Fim(cena, tempo, ITMProgresso.Nome(1)), ITMUI.Azul);
            string jr = ITMJornada.FimCorrida(r, moedas);
            if (jr.Length > 0) ITMAvisos.Mostrar("JORNADA", jr, ITMUI.Hex("B060FF"));
            PlayerPrefs.Save();

            var corM = ITMUI.Hex(ITMContraRelogio.CoresMedalha[medalha]);
            var titulo = ITMUI.Txt(palco, "Titulo", novo ? "NOVO RECORDE!" : "TEMPO FINAL", 100, novo ? ITMUI.Amarelo : Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(titulo.rectTransform, 960, 110, 1600, 130);
            ITMUI.Contorno(titulo, ITMUI.AzulEscuro, 6);
            var tTempo = ITMUI.Txt(palco, "Tempo", ITMProgresso.Tempo(tempo), 150, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(tTempo.rectTransform, 700, 300, 900, 180);
            ITMUI.Contorno(tTempo, ITMUI.AzulEscuro, 6);
            var disco = ITMUI.Img(palco, "Medalha", "Sprites/medalha", medalha > 0 ? corM : ITMUI.Linha);
            ITMUI.PosC(disco.rectTransform, 700, 560, 260, 260);
            var tm = ITMUI.Txt(disco.transform, "T", medalha > 0 ? ITMContraRelogio.NomesMedalha[medalha] : "SEM\nMEDALHA", medalha == 4 ? 70 : 46, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            ITMUI.Encher(tm.rectTransform);
            string voltas = "";
            var tv = kartJ != null ? pista.TemposVolta(kartJ) : new List<float>();
            for (int i = 0; i < tv.Count; i++) voltas += "VOLTA " + (i + 1) + ": " + ITMProgresso.Tempo(tv[i]) + "    ";
            var info = ITMUI.Txt(palco, "Info", voltas + "\n+" + moedas + " moedas · " + ITMElenco.Nomes[id] + " +" + xp + " XP" + (novo ? " · fantasma guardado!" : ""), 30, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(info.rectTransform, 700, 780, 1200, 90);
            ITMUI.Contorno(info, ITMUI.AzulEscuro, 3);

            var p = Painel("RECORDES · " + ITMMapas.Lista[ITMMapas.Indice(cena)].nome, 1500, 430, 680, 560, ITMUI.LaranjaClaro);
            var recs = ITMContraRelogio.Recordes(cena);
            string s = "";
            for (int i = 0; i < recs.Count; i++)
                s += (i == lugar ? "<color=#FFD23F>" : "") + (i + 1) + ".º  " + recs[i].nome + "  ·  " + ITMProgresso.Tempo(recs[i].tempo) + (i == lugar ? "</color>" : "") + "\n";
            s += "\n<size=24>";
            for (int m = 4; m >= 1; m--) s += "<color=#" + ITMContraRelogio.CoresMedalha[m] + ">" + ITMContraRelogio.NomesMedalha[m] + "</color> " + ITMProgresso.Tempo(ITMContraRelogio.TempoMedalha(pista, m)) + "   ";
            s += "</size>";
            var corpo = ITMUI.Txt(p, "Tabela", s, 34, Color.white, TextAnchor.UpperLeft);
            ITMUI.Local(corpo.rectTransform, 0, -40, 600, 440);
            corpo.lineSpacing = 1.15f;

            if (novo || medalha >= 3) { ITMSons.Fanfarra(); StartCoroutine(Confetis(novo ? 120 : 60)); } else ITMSons.Clique();
            if (ITMHistoria.Ativo) FaixaHistoria(ITMHistoria.Avaliar(0, medalha, 0));
            BotoesFim(cena);
            yield break;
        }

        // ------------------------------------------------------------ confetis no ecrã
        IEnumerator Confetis(int n)
        {
            string[] cores = { "FFD23F", "FF8A2B", "2F6BEA", "E63946", "FFFFFF", "40CCCC", "ED5C94" };
            var lista = new List<RectTransform>();
            var vel = new List<Vector3>();
            for (int i = 0; i < n; i++)
            {
                var c = ITMUI.Img(palco, "Confeti", "Sprites/confeti", ITMUI.Hex(cores[Random.Range(0, cores.Length)]));
                var r = c.rectTransform;
                r.anchorMin = r.anchorMax = new Vector2(0, 1);
                r.sizeDelta = new Vector2(Random.Range(12, 22), Random.Range(18, 32));
                r.anchoredPosition = new Vector2(Random.Range(0f, 1920f), Random.Range(40f, 500f));
                lista.Add(r);
                vel.Add(new Vector3(Random.Range(-60f, 60f), Random.Range(-120f, -40f), Random.Range(-360f, 360f)));
            }
            float t = 0f;
            while (t < 6f)
            {
                t += Time.deltaTime;
                for (int i = 0; i < lista.Count; i++)
                {
                    var v = vel[i];
                    v.y -= 260f * Time.deltaTime;
                    v.y = Mathf.Max(v.y, -420f);
                    vel[i] = v;
                    lista[i].anchoredPosition += new Vector2(v.x + Mathf.Sin(t * 3f + i) * 40f, v.y) * Time.deltaTime;
                    lista[i].localRotation = Quaternion.Euler(0, 0, t * v.z);
                    lista[i].localScale = new Vector3(Mathf.Cos(t * 6f + i), 1, 1);
                }
                yield return null;
            }
            foreach (var r in lista) if (r != null) Destroy(r.gameObject);
        }

        // ------------------------------------------------------------ pódio 3D
        static Material Mat(Color c, float brilho, float metal = 0f)
        {
            var m = ITMKarts.Mat(c, brilho);
            if (metal > 0f && m.HasProperty("_Metallic")) m.SetFloat("_Metallic", metal);
            return m;
        }

        void MontarPodio(List<ArcadeKart> classif, ArcadeKart kartJ, int pos, int emote)
        {
            // EM CIMA DA PISTA, um pouco antes da meta (v0.6): a estrada é o único sítio que de certeza não tem
            // cenário (o construtor tira tudo o que a invade até 4,5 m de altura). Antes ficava ao lado da partida
            // e em alguns mapas (Rio, Porto...) aparecia tapado por casas e paredes.
            // Escolhe o troço mais a direito entre 16 e 80 m antes da meta; a câmara fica mais à frente na pista.
            int n = Mathf.Max(1, pista.NumPontos);
            int melhorK = n - 15; float melhorCurva = float.MaxValue;
            for (int k = n - 8; k >= n - 40 && k > 10; k--)
            {
                Vector3 a = pista.PontoDaPista(k - 6), b = pista.PontoDaPista(k), c = pista.PontoDaPista(k + 6);
                Vector3 d1 = b - a, d2 = c - b; d1.y = 0; d2.y = 0;
                float curva = Vector3.Angle(d1, d2) + Mathf.Abs(c.y - a.y) * 2f;
                if (curva < melhorCurva - 0.5f) { melhorCurva = curva; melhorK = k; }
            }
            Vector3 centro = pista.PontoDaPista(melhorK);
            Vector3 frente = pista.PontoDaPista(melhorK + 4) - pista.PontoDaPista(melhorK - 4); frente.y = 0;
            if (frente.sqrMagnitude < 0.01f) frente = Vector3.forward;
            frente.Normalize();

            podio = new GameObject("ITM_Podio").transform;
            podio.position = centro + Vector3.up * 0.02f;
            podio.rotation = Quaternion.LookRotation(frente, Vector3.up); // a frente do pódio olha para a câmara (pista à frente)
            // os karts (que ainda podem estar a correr) ficam escondidos para não passarem por cima do pódio
            foreach (var k in FindObjectsByType<ArcadeKart>(FindObjectsSortMode.InstanceID))
                foreach (var r in k.GetComponentsInChildren<Renderer>()) r.enabled = false;
            // moedas e caixas de itens perto do pódio também desaparecem (havia uma moeda gigante à frente do 1.º lugar)
            foreach (var m in FindObjectsByType<ITMMoeda>(FindObjectsSortMode.InstanceID))
                if ((m.transform.position - centro).sqrMagnitude < 45f * 45f) m.gameObject.SetActive(false);
            foreach (var cx in FindObjectsByType<ITMCaixaSurpresa>(FindObjectsSortMode.InstanceID))
                if ((cx.transform.position - centro).sqrMagnitude < 45f * 45f) cx.gameObject.SetActive(false);
            foreach (var bg in FindObjectsByType<ITMBolaGigante>(FindObjectsSortMode.InstanceID))
                if ((bg.transform.position - centro).sqrMagnitude < 45f * 45f) bg.gameObject.SetActive(false);

            // v0.9o PÓDIO NO ESTILO NOVO: peças toon com contorno preto (como os karts, as personagens e os obstáculos),
            // degraus de ouro / prata / bronze com faixa xadrez de corrida, base azul-escura e um pórtico xadrez atrás
            System.Func<string, Material> T = hex => ITMEstiloNovo.Toon(ITMUI.Hex(hex), null, 0f, 0.012f, 0.35f);
            System.Action<Vector3, Vector3, Material, string> Bloco = (pos, esc, mat, nome) =>
            {
                var g = GameObject.CreatePrimitive(PrimitiveType.Cube);
                g.name = nome; Destroy(g.GetComponent<Collider>());
                g.transform.SetParent(podio, false);
                g.transform.localPosition = pos; g.transform.localScale = esc;
                var rr = g.GetComponent<Renderer>(); rr.sharedMaterial = mat;
            };
            // faixa xadrez (quadrados pretos e brancos) ao longo de x
            System.Action<Vector3, float, float, int> Xadrez = (centroX, largura, lado, filas) =>
            {
                int n = Mathf.Max(2, Mathf.RoundToInt(largura / lado));
                float l = largura / n;
                for (int fy = 0; fy < filas; fy++)
                    for (int i = 0; i < n; i++)
                        Bloco(centroX + new Vector3(-largura / 2 + l * (i + 0.5f), -fy * l, 0), new Vector3(l, l, 0.04f),
                              (i + fy) % 2 == 0 ? T("141418") : T("F4F4F2"), "Xadrez");
            };
            // base a descer até ao chão (se o terreno for irregular, o pódio não fica a flutuar)
            Bloco(new Vector3(0f, -3f, 0f), new Vector3(8.6f, 6f, 2.8f), T("1A2156"), "BasePodio");
            Bloco(new Vector3(0f, 0.02f, 1.41f), new Vector3(8.6f, 0.08f, 0.04f), T("FFC93C"), "Friso");
            string[] corpo = { "FFC93C", "C9D3E0", "D9894A" };   // ouro, prata, bronze
            string[] escuro = { "C8901A", "8E9AAD", "A35A26" };
            float[] alturas = { 1.8f, 1.25f, 0.8f };
            float[] xs = { 0f, 2.7f, -2.7f }; // visto da câmara: 2.º à esquerda, 3.º à direita
            var degraus = new Vector3[3];
            for (int i = 0; i < 3; i++)
            {
                Bloco(new Vector3(xs[i], alturas[i] * 0.5f, 0), new Vector3(2.6f, alturas[i], 2.4f), T(corpo[i]), "Degrau" + (i + 1));
                Bloco(new Vector3(xs[i], alturas[i] + 0.07f, 0), new Vector3(2.75f, 0.14f, 2.55f), T("F4F4F2"), "Tampo");
                Bloco(new Vector3(xs[i], 0.08f, 0), new Vector3(2.7f, 0.16f, 2.5f), T(escuro[i]), "Rodape");
                Xadrez(new Vector3(xs[i], alturas[i] - 0.11f, 1.22f), 2.6f, 0.2f, 2);
                // número na frente (num disco branco)
                var disco = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
                Destroy(disco.GetComponent<Collider>());
                disco.transform.SetParent(podio, false);
                disco.transform.localPosition = new Vector3(xs[i], Mathf.Max(0.45f, alturas[i] * 0.42f), 1.22f);
                disco.transform.localRotation = Quaternion.Euler(90, 0, 0);
                float dd = i == 0 ? 0.95f : 0.75f;
                disco.transform.localScale = new Vector3(dd, 0.03f, dd);
                disco.GetComponent<Renderer>().sharedMaterial = T("F4F4F2");
                var tx = new GameObject("Numero").AddComponent<TextMesh>();
                tx.transform.SetParent(podio, false);
                tx.transform.localPosition = disco.transform.localPosition + new Vector3(0, 0, 0.04f);
                tx.transform.localRotation = Quaternion.Euler(0, 180, 0);
                tx.font = ITMUI.Fonte;
                tx.GetComponent<MeshRenderer>().sharedMaterial = ITMUI.Fonte.material;
                tx.text = (i + 1).ToString();
                tx.fontSize = 120; tx.characterSize = i == 0 ? 0.06f : 0.048f;
                tx.anchor = TextAnchor.MiddleCenter; tx.alignment = TextAlignment.Center;
                tx.color = ITMUI.Hex(escuro[i]);
                degraus[i] = new Vector3(xs[i], alturas[i] + 0.14f, 0);
            }
            // pórtico atrás: dois postes vermelhos e uma trave xadrez (a "meta")
            foreach (float px in new[] { -4.6f, 4.6f })
            {
                Bloco(new Vector3(px, 2.2f, -1.6f), new Vector3(0.35f, 4.4f, 0.35f), T("E63946"), "Poste");
                Bloco(new Vector3(px, 0.15f, -1.6f), new Vector3(0.6f, 0.3f, 0.6f), T("1A2156"), "PePoste");
            }
            Bloco(new Vector3(0, 4.55f, -1.62f), new Vector3(9.6f, 0.95f, 0.12f), T("1A2156"), "Trave");
            Xadrez(new Vector3(0, 4.85f, -1.54f), 9.2f, 0.3f, 3);
            foreach (float bx in new[] { -2.4f, 2.4f })   // bandeirinhas
            {
                Bloco(new Vector3(bx, 5.5f, -1.62f), new Vector3(0.06f, 1f, 0.06f), T("2B2E36"), "Haste");
                Bloco(new Vector3(bx + 0.32f, 5.8f, -1.62f), new Vector3(0.6f, 0.4f, 0.03f), T(bx < 0 ? "FFC93C" : "E63946"), "Bandeira");
            }

            // os 3 primeiros sobem ao pódio
            var kartJ2 = pista.KartJogador2;
            for (int r = 0; r < 3 && r < classif.Count; r++)
            {
                var k = classif[r];
                bool eJogador = k == kartJ, eJ2 = kartJ2 != null && k == kartJ2;
                int id = eJogador ? Piloto(1) : eJ2 ? Piloto(2) : IdDoPiloto(k);
                if (id < 0) continue;
                int tipo = eJogador ? emote : eJ2 ? ITMLoja.EmotePodio(id) : Random.Range(0, ITMEmote.Total);
                int variante = eJogador || eJ2 ? ITMVariantes.Escolhida(id) : ITMVariantes.Normal;
                figuras[r] = Personagem(id, degraus[r], tipo, eJogador, variante);
            }
            degrausP = degraus;
            // REMAKE: do 4.º ao 8.º ficam no chão, dos dois lados do pódio, com o lugar por cima (o jogador fica com o emote triste)
            outros.Clear();
            var lugares = new List<int>();
            for (int r = 3; r < Mathf.Min(8, classif.Count); r++) lugares.Add(r);
            if (pos > 8 && pos <= classif.Count) lugares[lugares.Count - 1] = pos - 1;   // o jogador aparece sempre
            foreach (int r in lugares)
            {
                var k = classif[r];
                bool eJogador = k == kartJ, eJ2 = kartJ2 != null && k == kartJ2;
                int id = eJogador ? Piloto(1) : eJ2 ? Piloto(2) : IdDoPiloto(k);
                if (id < 0) continue;
                int ord = lugares.IndexOf(r), lado = ord % 2 == 0 ? 1 : -1, fila = ord / 2;
                var lp = new Vector3(lado * (5.6f + fila * 1.5f), 0f, 1.2f + fila * 0.9f);
                var f = Personagem(id, lp, eJogador ? emote : Random.Range(0, ITMEmote.Total), eJogador, eJogador || eJ2 ? ITMVariantes.Escolhida(id) : ITMVariantes.Normal);
                if (f == null) continue;
                Numero3D(f, (r + 1) + ".º", eJogador || eJ2);
                outros.Add(f);
            }

            // confetis 3D por cima do pódio
            if (pos <= 3) Confetis3D(podio.TransformPoint(new Vector3(0, 7f, 0)));

            // câmara do pódio
            var cg = new GameObject("CamaraPodio");
            camPodio = cg.AddComponent<Camera>();
            camPodio.depth = 50;
            camPodio.fieldOfView = 42f;
            camPodio.nearClipPlane = 0.2f;
            camPodio.farClipPlane = 1500f;
            var principal = Camera.main;
            if (principal != null) { camPodio.clearFlags = principal.clearFlags; camPodio.backgroundColor = principal.backgroundColor; principal.enabled = false; }
            else camPodio.clearFlags = CameraClearFlags.Skybox;
        }

        static int IdDoPiloto(ArcadeKart k)
        {
            int id = ITMPista.PilotoDe(k);
            if (id >= 0) return id; int r = Random.Range(5, ITMElenco.Total); return ITMSkins.Removido(r) ? 5 : r;
        }

        Transform Personagem(int id, Vector3 local, int tipo, bool jogador, int variante)
        {
            var go = ITMElenco.Criar(id);
            if (go == null) return null;
            var rig = go.GetComponent<ITMRig>();
            if (rig != null && rig.sentado) rig.Sentar(false);
            var t = go.transform;
            t.SetParent(podio, false);
            t.localRotation = Quaternion.identity; // a cara olha para a frente do pódio (para a câmara)
            t.localPosition = Vector3.zero;
            t.localScale = Vector3.one;
            Bounds b = Limites(go);
            float s = (jogador ? 2.0f : 1.8f) * ITMClasses.Altura(id) / 1.5f / Mathf.Max(0.01f, b.size.y);
            t.localScale = Vector3.one * s;
            b = Limites(go);
            float base_ = podio.InverseTransformPoint(b.min).y;
            Vector3 c = podio.InverseTransformPoint(b.center);
            t.localPosition = local - new Vector3(c.x, base_, c.z) + new Vector3(0, 0, 0);
            ITMVariantes.Aplicar(go, variante, id);
            go.AddComponent<ITMEmote>().emote = tipo;
            return t;
        }

        static Bounds Limites(GameObject go)
        {
            var rs = go.GetComponentsInChildren<Renderer>();
            if (rs.Length == 0) return new Bounds(go.transform.position, Vector3.one);
            Bounds b = rs[0].bounds;
            for (int i = 1; i < rs.Length; i++) b.Encapsulate(rs[i].bounds);
            return b;
        }

        static void Confetis3D(Vector3 p)
        {
            var go = new GameObject("Confetis");
            go.transform.position = p;
            var ps = go.AddComponent<ParticleSystem>();
            ps.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            var main = ps.main;
            main.duration = 4f;
            main.loop = true;
            main.startLifetime = 4f;
            main.startSpeed = new ParticleSystem.MinMaxCurve(1f, 4f);
            main.startSize = new ParticleSystem.MinMaxCurve(0.12f, 0.25f);
            main.gravityModifier = 0.25f;
            main.startRotation = new ParticleSystem.MinMaxCurve(0f, Mathf.PI * 2f);
            var g = new Gradient();
            g.SetKeys(new[] { new GradientColorKey(ITMUI.Amarelo, 0f), new GradientColorKey(ITMUI.AzulTurbo, 0.33f), new GradientColorKey(ITMUI.Vermelho, 0.66f), new GradientColorKey(Color.white, 1f) },
                      new[] { new GradientAlphaKey(1f, 0f), new GradientAlphaKey(1f, 1f) });
            main.startColor = new ParticleSystem.MinMaxGradient(g) { mode = ParticleSystemGradientMode.RandomColor };
            var em = ps.emission;
            em.rateOverTime = 60f;
            var sh = ps.shape;
            sh.shapeType = ParticleSystemShapeType.Box;
            sh.scale = new Vector3(8f, 0.5f, 4f);
            var rot = ps.rotationOverLifetime;
            rot.enabled = true;
            rot.z = new ParticleSystem.MinMaxCurve(-4f, 4f);
            var r = go.GetComponent<ParticleSystemRenderer>();
            var shd = Shader.Find("Sprites/Default");
            if (shd != null) r.sharedMaterial = new Material(shd);
            ps.Play();
        }
    }

    // v0.9o: peças de UI que rodam sem parar (raios da medalha)
    public class ITMGirarUI : MonoBehaviour
    {
        public float vel = 20f;
        void Update() { transform.localRotation = Quaternion.Euler(0, 0, transform.localEulerAngles.z + vel * Time.unscaledDeltaTime); }
    }

    // v0.9o: entra a deslizar da direita (linhas da tabela de resultados)
    public class ITMEntrarUI : MonoBehaviour
    {
        public float atraso, dur = 0.35f;
        RectTransform rt; Vector2 alvo; float t;
        void Start() { rt = (RectTransform)transform; alvo = rt.anchoredPosition; rt.anchoredPosition = alvo + new Vector2(700, 0); }
        void Update()
        {
            if (rt == null) return;
            t += Time.unscaledDeltaTime;
            float u = Mathf.Clamp01((t - atraso) / dur);
            float e = 1f - Mathf.Pow(1f - u, 3f);
            rt.anchoredPosition = alvo + new Vector2(700f * (1f - e), 0);
            if (u >= 1f) Destroy(this);
        }
    }
}
