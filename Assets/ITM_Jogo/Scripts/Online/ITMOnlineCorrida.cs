using System.Collections;
using System.Collections.Generic;
using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // V2.2 ONLINE — a corrida: manda o estado do meu kart (20x por segundo), faz aparecer os itens/poderes dos amigos
    // nos karts deles, trata as pancadas (quem é atingido decide no SEU PC e avisa os outros), os choques entre karts,
    // os nomes por cima dos karts, as frases rápidas (teclas 1 a 4) e o fim da corrida.
    public class ITMOnlineCorrida : MonoBehaviour
    {
        public ITMPista pista;
        public static ITMOnlineCorrida Atual { get; private set; }

        readonly Dictionary<int, ITMRemoto> remotos = new Dictionary<int, ITMRemoto>();
        ArcadeKart eu;
        ITMConducao cond;
        bool pronto, prontoEnviado, fimEnviado;
        float envioT, fimT = -1f, iniciar;
        readonly Dictionary<int, float> ultimoChoque = new Dictionary<int, float>();
        readonly Dictionary<int, float> recebido = new Dictionary<int, float>();

        // HUD online: nomes por cima dos karts, linhas do chat e o ping
        Canvas cv;
        RectTransform raiz;
        Text tPing, tChat, tDica;
        class Etiqueta { public RectTransform r; public Text nome, balao, lugar; public Image cara, seta; public float balaoT; }
        readonly Dictionary<int, Etiqueta> etiquetas = new Dictionary<int, Etiqueta>();
        readonly List<string> linhasChat = new List<string>();
        float chatT, dicaT = 9f, pingT;

        void Awake() { Atual = this; }

        void OnDestroy()
        {
            ITMOnline.Frase -= QuandoFrase;
            if (Atual == this) Atual = null;
        }

        IEnumerator Start()
        {
            ITMOnline.Frase += QuandoFrase;
            // espera que os pilotos se sentem nos karts (ITMPilotos: 2 frames) e que os karts dos amigos estejam prontos
            for (int i = 0; i < 4; i++) yield return null;
            eu = pista != null ? pista.KartJogador : null;
            cond = eu != null ? eu.GetComponent<ITMConducao>() : null;
            foreach (var r in FindObjectsByType<ITMRemoto>(FindObjectsSortMode.None)) if (r != null && r.lugar >= 0) remotos[r.lugar] = r;
            var regras = ITMOnline.RegrasCorrida;
            if (!regras.itens) foreach (var c in FindObjectsByType<ITMCaixaSurpresa>(FindObjectsSortMode.None)) c.gameObject.SetActive(false);
            CriarHud();
            pronto = true;
            iniciar = Time.time;
            yield return new WaitForSeconds(0.4f);
            ITMOnline.CenaPronta();
            prontoEnviado = true;
        }

        // ================================================================== ENVIO DO MEU ESTADO
        // V2.2b: rede de segurança do som online — 4 s depois de a cena abrir confirma que há um AudioListener ligado e que o
        // volume geral não ficou a zero (se ficou, repõe o das opções)
        float somVistoT = -1f;
        void VerSom()
        {
            if (somVistoT < 0f) somVistoT = Time.realtimeSinceStartup + 4f;
            if (somVistoT == 0f || Time.realtimeSinceStartup < somVistoT) return;
            somVistoT = 0f;
            bool ha = false;
            foreach (var l in FindObjectsByType<AudioListener>(FindObjectsSortMode.None)) if (l.isActiveAndEnabled) { ha = true; break; }
            if (!ha && Camera.main != null) { Camera.main.gameObject.AddComponent<AudioListener>(); Debug.LogWarning("ITM online: não havia AudioListener; pus um na câmara"); }
            if (AudioListener.volume < 0.01f && !ITMPausa.Pausado) { AudioListener.volume = PlayerPrefs.GetFloat("ITM_Volume", 1f); Debug.LogWarning("ITM online: o som estava a zero; reposto"); }
            AudioListener.pause = false;
        }

        void Update()
        {
            VerSom();
            if (!pronto || !ITMOnline.EmCorrida) return;
            if (eu != null && Time.time >= envioT)
            {
                envioT = Time.time + 0.05f;
                var rb = eu.Rigidbody;
                byte fl = 0;
                if (eu.IsDrifting) fl |= 1;
                if (cond != null && cond.EmBoost) fl |= 2;
                if (eu.AirPercent >= 1f) fl |= 4;
                if (cond != null) fl |= (byte)((Mathf.Clamp(cond.NivelMiniTurbo, 0, 3) & 3) << 5);
                var w = new ITMEscritor(ITMMsg.Estado).I(ITMOnline.MeuLugar).D(ITMOnlineRede.Tempo)
                    .V(eu.transform.position).Q(eu.transform.rotation).V(rb != null ? rb.linearVelocity : Vector3.zero).Y(fl);
                ITMOnline.Mandar(w.Bytes(), false);
            }
            // frases rápidas: teclas 1 a 4
            for (int i = 0; i < 4; i++)
                if (Input.GetKeyDown(KeyCode.Alpha1 + i) || Input.GetKeyDown(KeyCode.Keypad1 + i)) { ITMOnline.Dizer(i); break; }
            // meta
            if (!fimEnviado && eu != null && pista != null && pista.Terminou(eu))
            {
                fimEnviado = true; fimT = Time.time;
                float tempo = pista.TempoFinal(eu);
                float melhor = -1f;
                foreach (var v in pista.TemposVolta(eu)) if (v > 0f && (melhor < 0f || v < melhor)) melhor = v;
                int pos = pista.Posicao(eu);
                ITMOnline.Terminei(tempo, melhor);
                ITMMusica.Fim(pos == 1);
                ITMFogosMeta.Lancar(eu.transform, pos);
                if (pos == 1) { var ap = ITMAnimPiloto.De(eu); if (ap != null) ap.Tocar(ITMAnimPiloto.Tipo.Vencer, 4f); }
                ITMPista.Mensagem(pos == 1 ? "CHEGASTE EM 1.º!" : "META! " + pos + ".º");
            }
            if (fimEnviado && eu != null && Time.time - fimT > 0.6f) eu.SetCanMove(false);
            AtualizarHud();
        }

        // ================================================================== CHOQUES ENTRE O MEU KART E OS DOS AMIGOS
        // (as mesmas contas do ITMConducao para os bots: separa os dois e troca velocidade na direção do choque).
        // Eu empurro o meu kart e mando ao outro o empurrão dele; se os dois PCs virem o choque, cada um só trata o seu.
        void FixedUpdate()
        {
            if (!pronto || eu == null || eu.Rigidbody == null || fimEnviado) return;
            var ra = eu.Rigidbody;
            foreach (var kv in remotos)
            {
                var o = kv.Value;
                if (o == null || o.terminou || !o.TemEstado) continue;
                Vector3 d = o.transform.position - eu.transform.position;
                if (Mathf.Abs(d.y) > 1.6f) continue;
                d.y = 0f;
                float dist = d.magnitude;
                if (dist > 1.9f || dist < 0.01f) continue;
                Vector3 n = d / dist;
                ra.position -= n * (1.9f - dist) * 0.5f;
                float va = Vector3.Dot(ra.linearVelocity, n), vb = Vector3.Dot(o.VelAlvo, n);
                float rel = va - vb;
                if (rel <= 0f) continue;
                float imp = (rel * 0.9f + 2.5f) * 1.2f * 0.5f;
                float agora = Time.time;
                float rec; recebido.TryGetValue(kv.Key, out rec);
                if (agora - rec < 0.35f) continue;   // o empurrão deste choque já veio do PC do outro
                ra.linearVelocity -= n * imp;
                if (ra.linearVelocity.y > 2f) ra.linearVelocity = new Vector3(ra.linearVelocity.x, 2f, ra.linearVelocity.z);
                float ult; ultimoChoque.TryGetValue(kv.Key, out ult);
                if (agora - ult > 0.35f)
                {
                    ultimoChoque[kv.Key] = agora;
                    ITMSons.Toque();
                    var w = new ITMEscritor(ITMMsg.Empurrao).I(ITMOnline.MeuLugar).I(kv.Key).V(n * imp);
                    ITMOnline.Mandar(w.Bytes(), true);
                }
            }
        }

        // ================================================================== RECEÇÃO (chamado pelo ITMOnline)
        static ITMRemoto R(int lugar)
        {
            if (Atual == null) return null;
            ITMRemoto r; return Atual.remotos.TryGetValue(lugar, out r) && r != null ? r : null;
        }

        public static void Estado(int lugar, double t, Vector3 p, Quaternion q, Vector3 v, byte f)
        {
            var r = R(lugar); if (r != null) r.Receber(t, p, q, v, f);
        }

        public static void Item(int lugar, int item, bool poder)
        {
            var r = R(lugar); if (r == null || r.kart == null) return;
            if (!System.Enum.IsDefined(typeof(ITMItens.Item), item)) return;
            var it = r.kart.GetComponent<ITMItens>();
            if (it != null) it.UsarRemoto((ITMItens.Item)item, poder);
        }

        public static void Atingido(int vitima, int atacante, string arma, float dur)
        {
            var r = R(vitima);
            if (r != null && r.kart != null)
            {
                var it = r.kart.GetComponent<ITMItens>();
                if (it != null) it.GiroRemoto(dur);
            }
            if (Atual == null) return;
            if (atacante == ITMOnline.MeuLugar && vitima != atacante)
            {
                var j = ITMOnline.De(vitima);
                string alvo = j != null ? " N" + (EFeminino(j.piloto) ? "A " : "O ") + j.nome : "";
                ITMPista.Mensagem("ACERTASTE" + alvo + "!");
                ITMVozes.Jogador(1, "vit", 0.8f);
                if (Atual.eu != null) { var ap = ITMAnimPiloto.De(Atual.eu); if (ap != null) ap.Tocar(ITMAnimPiloto.Tipo.Festejar, 1f); }
            }
            else
            {
                var ra = R(atacante);
                if (ra != null && ra.kart != null) { var ap = ITMAnimPiloto.De(ra.kart); if (ap != null) ap.Tocar(ITMAnimPiloto.Tipo.Festejar, 1f); }
            }
        }

        static bool EFeminino(int piloto) { return piloto == 15 || piloto == 25 || piloto == 29 || piloto == 30 || piloto == 32; }   // MJC, Mentelisa, Paula, Mei Vox, Mei Sakura

        public static void EscudoFim(int lugar)
        {
            var r = R(lugar); if (r == null || r.kart == null) return;
            var it = r.kart.GetComponent<ITMItens>(); if (it != null) it.FimEscudoRemoto();
        }

        public static void Partiu(int lugar)
        {
            var r = R(lugar); if (r != null && r.kart != null) ITMDano.PartidoRemoto(r.kart);
        }

        public static void Fim(int lugar)
        {
            var r = R(lugar); if (r != null) r.terminou = true;
        }

        public static void Empurrao(int origem, Vector3 imp)
        {
            if (Atual == null || Atual.eu == null || Atual.eu.Rigidbody == null || Atual.fimEnviado) return;
            float agora = Time.time, ult;
            Atual.ultimoChoque.TryGetValue(origem, out ult);
            if (agora - ult < 0.35f) return;   // eu já tratei este choque no meu PC
            Atual.recebido[origem] = agora;
            var rb = Atual.eu.Rigidbody;
            rb.linearVelocity += Vector3.ClampMagnitude(new Vector3(imp.x, 0f, imp.z), 25f);
            ITMSons.Toque();
        }

        public static void Saiu(int lugar, string nome)
        {
            if (Atual == null) return;
            var r = R(lugar);
            if (r != null) { r.gameObject.SetActive(false); Object.Destroy(r.gameObject); }
            Atual.remotos.Remove(lugar);
            Etiqueta e;
            if (Atual.etiquetas.TryGetValue(lugar, out e)) { if (e.r != null) Object.Destroy(e.r.gameObject); Atual.etiquetas.Remove(lugar); }
        }

        public static void Balao(int lugar, string texto)
        {
            if (Atual == null) return;
            Etiqueta e;
            if (Atual.etiquetas.TryGetValue(lugar, out e) && e.balao != null) { e.balao.text = texto; e.balaoT = 2.5f; }
        }

        // quanto já andou (para ordenar quem não acabou): posição atual na pista vista daqui
        public static float ProgressoDe(int lugar)
        {
            if (Atual == null || Atual.pista == null) return 0f;
            ArcadeKart k = lugar == ITMOnline.MeuLugar ? Atual.eu : (R(lugar) != null ? R(lugar).kart : null);
            if (k == null) return -1f;
            var cl = Atual.pista.Classificacao();
            int i = cl.IndexOf(k);
            return i < 0 ? -1f : cl.Count - i;
        }

        public static int LugarDe(ArcadeKart k)
        {
            if (k == null || Atual == null) return -1;
            if (k == Atual.eu) return ITMOnline.MeuLugar;
            var r = k.GetComponent<ITMRemoto>();
            return r != null ? r.lugar : -1;
        }

        // ================================================================== EVENTOS DO MEU KART (chamados pelo ITMItens / ITMDano)
        public static void ItemUsado(ITMItens.Item item, bool poder)
        {
            if (!ITMOnline.EmCorrida) return;
            ITMOnline.Mandar(new ITMEscritor(ITMMsg.Item).I(ITMOnline.MeuLugar).I((int)item).B(poder).Bytes(), true);
        }

        public static void FuiAtingido(ArcadeKart atacante, string arma, float dur)
        {
            if (!ITMOnline.EmCorrida) return;
            int a = LugarDe(atacante);
            var e = ITMOnline.Eu; if (e != null) e.atingido++;
            var aj = ITMOnline.De(a); if (aj != null && a != ITMOnline.MeuLugar) aj.acertos++;
            ITMOnline.Mandar(new ITMEscritor(ITMMsg.Atingido).I(ITMOnline.MeuLugar).I(a).S(arma ?? "").F(dur).Bytes(), true);
        }

        public static void EscudoPartiu()
        {
            if (!ITMOnline.EmCorrida) return;
            ITMOnline.Mandar(new ITMEscritor(ITMMsg.EscudoFim).I(ITMOnline.MeuLugar).Bytes(), true);
        }

        public static void Parti()
        {
            if (!ITMOnline.EmCorrida) return;
            ITMOnline.Mandar(new ITMEscritor(ITMMsg.Partiu).I(ITMOnline.MeuLugar).Bytes(), true);
        }

        // ================================================================== HUD
        void CriarHud()
        {
            raiz = ITMUI.NovoCanvas("UI Online", 6, out cv);
            var rr = (RectTransform)cv.transform;
            foreach (var kv in remotos)
            {
                var e = new Etiqueta();
                e.r = ITMUI.Novo(rr, "Nome_" + kv.Key);
                e.r.anchorMin = e.r.anchorMax = Vector2.zero; e.r.pivot = new Vector2(0.5f, 0f); e.r.sizeDelta = new Vector2(300, 90);
                // 23/12: placa com a cara, o lugar e o nome por cima da cabeça (e uma setinha a apontar para o kart)
                var pil = ITMUI.Img(e.r, "Placa", "Sprites/pilula", new Color(0.04f, 0.08f, 0.24f, 0.86f)); pil.raycastTarget = false; ITMUI.Local(pil.rectTransform, 0, -14, 300, 54); pil.pixelsPerUnitMultiplier = 128f / 54f; ITMUI.Contorno(pil, ITMUI.Laranja, 2f);
                int pid = kv.Value.piloto; e.cara = ITMUI.Img(pil.transform, "Cara", pid >= 0 && pid < ITMPersonagens.ITMElenco.Total ? "Caras/" + pid.ToString("00") + "_" + ITMPersonagens.ITMElenco.Ficheiros[pid] : null, Color.white); e.cara.preserveAspect = true; e.cara.raycastTarget = false; ITMUI.Local(e.cara.rectTransform, -122, 5, 66, 66);
                e.lugar = ITMUI.Txt(pil.transform, "Lugar", "", 32, ITMUI.Laranja, TextAnchor.MiddleCenter); e.lugar.font = ITMUI.FonteTitulo; e.lugar.raycastTarget = false; ITMUI.Local(e.lugar.rectTransform, -66, 0, 64, 50);
                e.nome = ITMUI.Txt(pil.transform, "Nome", kv.Value.nome, 30, Color.white, TextAnchor.MiddleLeft); ITMUI.UmaLinha(e.nome, 30, 14);
                ITMUI.Local(e.nome.rectTransform, 54, 0, 172, 48); ITMUI.Contorno(e.nome, ITMUI.AzulEscuro, 2f); e.nome.raycastTarget = false;
                e.seta = ITMUI.Img(e.r, "Seta", null, ITMUI.Laranja); e.seta.raycastTarget = false; ITMUI.Local(e.seta.rectTransform, 0, -44, 13, 13); e.seta.rectTransform.localRotation = Quaternion.Euler(0, 0, 45f);
                e.balao = ITMUI.Txt(e.r, "Balao", "", 28, ITMUI.Amarelo, TextAnchor.LowerCenter);
                ITMUI.Local(e.balao.rectTransform, 0, 40, 360, 40); ITMUI.Contorno(e.balao, ITMUI.AzulEscuro, 3f); e.balao.raycastTarget = false;
                etiquetas[kv.Key] = e;
            }
            tPing = ITMUI.Txt(raiz, "Ping", "", 22, new Color(1f, 1f, 1f, 0.8f), TextAnchor.MiddleCenter);
            ITMUI.PosC(tPing.rectTransform, 960, 1064, 900, 30); ITMUI.Contorno(tPing, ITMUI.AzulEscuro, 2f); tPing.raycastTarget = false;
            tChat = ITMUI.Txt(raiz, "Chat", "", 26, Color.white, TextAnchor.LowerLeft);
            ITMUI.Pos(tChat.rectTransform, 30, 520, 700, 700); ITMUI.Contorno(tChat, ITMUI.AzulEscuro, 3f); tChat.raycastTarget = false;
            tDica = ITMUI.Txt(raiz, "Dica", "TECLAS 1 a 4: " + ITMFrasesOnline.De(0) + " · " + ITMFrasesOnline.De(1) + " · " + ITMFrasesOnline.De(2) + " · " + ITMFrasesOnline.De(3), 24, ITMUI.Amarelo, TextAnchor.MiddleLeft);
            ITMUI.Pos(tDica.rectTransform, 30, 758, 1000, 790);   // V2.2b: por baixo da ajuda das teclas (estavam uma por cima da outra) ITMUI.Contorno(tDica, ITMUI.AzulEscuro, 3f); tDica.raycastTarget = false;
        }

        void QuandoFrase(int lugar, string texto)
        {
            string quem = lugar < 0 ? "" : lugar == ITMOnline.MeuLugar ? "TU: " : (ITMOnline.De(lugar) != null ? ITMOnline.De(lugar).nome + ": " : "");
            linhasChat.Add(quem + texto);
            while (linhasChat.Count > 4) linhasChat.RemoveAt(0);
            if (tChat != null) tChat.text = string.Join("\n", linhasChat.ToArray());
            chatT = 6f;
        }

        void AtualizarHud()
        {
            if (cv == null) return;
            var cam = Camera.main;
            float esc = cv.scaleFactor > 0f ? cv.scaleFactor : 1f;
            foreach (var kv in etiquetas)
            {
                var e = kv.Value; if (e.r == null) continue;
                var r = R(kv.Key);
                bool ver = r != null && cam != null;
                Vector3 sp = Vector3.zero;
                if (ver)
                {
                    Vector3 alvo = r.transform.position + Vector3.up * 2.3f;
                    sp = cam.WorldToScreenPoint(alvo);
                    float d = Vector3.Distance(cam.transform.position, alvo);
                    ver = sp.z > 0.5f && d < 170f;
                    if (ver)
                    {
                        e.r.anchoredPosition = new Vector2(sp.x / esc, sp.y / esc);
                        float s = Mathf.Clamp(16f / Mathf.Max(1f, d), 0.62f, 1.05f);
                        e.r.localScale = Vector3.one * s;
                        int pos = pista != null ? pista.Posicao(r.kart) : 0;
                        string lg = r.terminou ? "FIM" : pos > 0 ? pos + ".º" : ""; if (e.lugar.text != lg) e.lugar.text = lg; if (e.nome.text != r.nome) e.nome.text = r.nome;
                    }
                }
                if (e.r.gameObject.activeSelf != ver) e.r.gameObject.SetActive(ver);
                if (e.balaoT > 0f) { e.balaoT -= Time.deltaTime; if (e.balaoT <= 0f) e.balao.text = ""; }
            }
            if (chatT > 0f) { chatT -= Time.deltaTime; tChat.color = new Color(1f, 1f, 1f, Mathf.Clamp01(chatT)); }
            if (dicaT > 0f) { dicaT -= Time.deltaTime; tDica.color = new Color(1f, 0.82f, 0.25f, Mathf.Clamp01(dicaT)); }
            if (Time.time > pingT)
            {
                pingT = Time.time + 1f;
                int p = ITMOnline.EAnfitriao ? 0 : ITMOnlineRede.Ping(ITMOnlineRede.IdAnfitriao);
                tPing.text = "ONLINE · " + ITMOnline.Jogadores.Count + " JOGADORES" + (ITMOnline.EAnfitriao ? " · ÉS O ANFITRIÃO" : " · PING " + p + " ms");
            }
        }
    }
}
