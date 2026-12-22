using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // Multijogador local em ecrã dividido: jogador 1 à esquerda (WASD), jogador 2 à direita (setas).
    // A câmara do Karting (Cinemachine) fica com o jogador 1; o jogador 2 tem uma câmara própria que o segue.
    public class ITMMultijogador : MonoBehaviour
    {
        public const string ChaveJogadores = "ITM_Jogadores", ChavePiloto2 = "ITM_Piloto2", ChaveKart2 = "ITM_Kart2";

        public static bool Ativo { get { return PlayerPrefs.GetInt(ChaveJogadores, 1) == 2; } }

        public static int IndiceKart2()
        {
            string c = PlayerPrefs.GetString(ChaveKart2, PlayerPrefs.GetString(ITMKarts.Chave, "itm:5"));
            var o = ITMKarts.Opcoes;
            for (int i = 0; i < o.Count; i++) if (o[i].chave == c) return i;
            return Mathf.Clamp(ITMKarts.IndiceEscolhido(), 0, Mathf.Max(0, o.Count - 1));
        }

        public ITMPista pista;
        static ITMMultijogador atual;
        Camera principal, cam1, cam2;
        ArcadeKart k1, k2;
        Text tPos, tVolta, tMsg, tAjuda;
        float msgT, ajudaT = 7f;
        bool fim;
        Vector3 vel1, vel2, frente1, frente2;

        public static void Mensagem2(string t)
        {
            if (atual == null || atual.tMsg == null) return;
            atual.tMsg.text = t;
            atual.msgT = 1.6f;
        }

        void Start()
        {
            atual = this;
            k1 = pista != null ? pista.KartJogador : null;
            k2 = pista != null ? pista.KartJogador2 : null;
            if (k2 == null)
            {
                var m = FindFirstObjectByType<ITMJogador2>();
                if (m != null) k2 = m.GetComponent<ArcadeKart>();
            }
            if (k1 == null || k2 == null) { Debug.LogWarning("ITM: 2 jogadores, mas falta um dos karts"); enabled = false; return; }

            // duas câmaras nossas (uma por kart), lado a lado; a câmara original do Karting fica desligada
            principal = Camera.main;
            if (principal == null) principal = FindFirstObjectByType<Camera>();
            cam1 = NovaCamara("Camara Jogador 1", new Rect(0f, 0f, 0.5f, 1f), k1);
            cam1.gameObject.tag = "MainCamera";   // para o Camera.main continuar a funcionar
            cam2 = NovaCamara("Camara Jogador 2", new Rect(0.5f, 0f, 0.5f, 1f), k2);
            if (principal != null) principal.enabled = false;
            ITMCamaraColisao.Ligar(cam1, k1);
            ITMCamaraColisao.Ligar(cam2, k2);
            Debug.Log("ITM: ecrã dividido ligado (2 jogadores)");

            // HUD do jogador 1 passa a ocupar só a metade esquerda
            if (pista.Hud != null)
            {
                pista.Hud.renderMode = RenderMode.ScreenSpaceCamera;
                pista.Hud.worldCamera = cam1;
                pista.Hud.planeDistance = 1f;
            }
            CriarHud2();
            CriarDivisoria();
        }

        // v0.9o: linha a separar os dois ecrãs — fina, azul-escura com um fio amarelo e laranja ao meio (como as riscas
        // dos ecrãs novos), e um pequeno "VS" a meio
        void CriarDivisoria()
        {
            Canvas cv;
            ITMUI.NovoCanvas("Divisoria 2J", 8, out cv);
            var raiz = (RectTransform)cv.transform;
            System.Func<string, float, Color, Image> Faixa = (nome, larg, cor) =>
            {
                var im = ITMUI.Img(raiz, nome, null, cor);
                var r = im.rectTransform; r.anchorMin = new Vector2(0.5f, 0f); r.anchorMax = new Vector2(0.5f, 1f); r.pivot = new Vector2(0.5f, 0.5f);
                r.sizeDelta = new Vector2(larg, 0f); r.anchoredPosition = Vector2.zero;
                im.raycastTarget = false;
                return im;
            };
            Faixa("Fundo", 14f, ITMUI.Hex("12142A"));
            Faixa("Laranja", 6f, ITMUI.Laranja);
            Faixa("Amarelo", 2f, ITMUI.Amarelo);
            var vs = ITMUI.Img(raiz, "VS", "Sprites/circulo", ITMUI.Hex("12142A"));
            var vr = vs.rectTransform; vr.anchorMin = vr.anchorMax = new Vector2(0.5f, 0.5f); vr.sizeDelta = new Vector2(64, 64); vr.anchoredPosition = Vector2.zero;
            ITMUI.Contorno(vs, ITMUI.Laranja, 3f); vs.raycastTarget = false;
            var tv = ITMUI.Txt(vs.transform, "T", "VS", 28, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.Encher(tv.rectTransform);
            divisoria = cv;
        }
        Canvas divisoria;

        Camera NovaCamara(string nome, Rect r, ArcadeKart k)
        {
            var go = new GameObject(nome);
            var c = go.AddComponent<Camera>();
            if (principal != null) c.CopyFrom(principal);
            c.enabled = true;
            // 22/12: a câmara do jogador 2 não tinha o pós-processamento (metade do ecrã com outra cor)
            var dadosUrp = UnityEngine.Rendering.Universal.CameraExtensions.GetUniversalAdditionalCameraData(c); if (dadosUrp != null) dadosUrp.renderPostProcessing = true;
            c.rect = r;
            c.depth = (principal != null ? principal.depth : 0f) + 5f;
            c.fieldOfView = 64f;
            c.nearClipPlane = 0.2f;
            c.farClipPlane = ITMDesempenho.Distancia(Mathf.Max(c.farClipPlane, 1500f));
            go.transform.position = AlvoCamara(k);
            go.transform.rotation = Quaternion.LookRotation(k.transform.position + Vector3.up * 1.4f - go.transform.position);
            return c;
        }

        static Vector3 AlvoCamara(ArcadeKart k) { return AlvoCamara(k, Frente(k)); }

        static Vector3 Frente(ArcadeKart k)
        {
            Vector3 f = k.transform.forward; f.y = 0f;
            if (f.sqrMagnitude < 0.01f) f = Vector3.forward;
            return f.normalized;
        }

        static Vector3 AlvoCamara(ArcadeKart k, Vector3 f)
        {
            var off = ITMPista.OffsetCamara;
            return k.transform.position + Vector3.up * off.y + f * off.z;
        }

        // v0.6.5: a câmara do ecrã dividido comporta-se como a de 1 jogador (Cinemachine): o rumo da câmara segue o kart
        // com ATRASO (~0,3 s). Antes ia colada à traseira do kart: no drift a câmara rodava com ele, o que mudava a
        // sensação do jogo e fazia o drift parecer mais apertado.
        static void Seguir(Camera c, ArcadeKart k, ref Vector3 vel, ref Vector3 frente)
        {
            if (c == null || k == null) return;
            var ct = c.transform;
            Vector3 alvo = Frente(k);
            if (frente.sqrMagnitude < 0.01f) frente = alvo;
            frente = Vector3.Slerp(frente, alvo, 1f - Mathf.Exp(-Time.deltaTime * 3.2f)).normalized;
            ct.position = Vector3.SmoothDamp(ct.position, AlvoCamara(k, frente), ref vel, 0.16f);
            Quaternion olhar = Quaternion.LookRotation(k.transform.position + Vector3.up * 1.4f - ct.position);
            ct.rotation = Quaternion.Slerp(ct.rotation, olhar, 1f - Mathf.Exp(-Time.deltaTime * 8f));
        }

        // v0.9o: o jogador 2 tem o HUD NOVO, igual ao do jogador 1 (retratos, velocímetro com mini-turbo, caixa do poder,
        // pílula da volta, caixa da posição com moedas) — antes eram só textos soltos
        void CriarHud2()
        {
            Canvas cv;
            var palco = ITMUI.NovoCanvas("HUD Jogador 2", 5, out cv);
            cv.renderMode = RenderMode.ScreenSpaceCamera;
            cv.worldCamera = cam2;
            cv.planeDistance = 1f;
            var raiz = (RectTransform)cv.transform;

            var etiqueta = ITMUI.Txt(raiz, "J2", "JOGADOR 2", 34, ITMUI.Amarelo, TextAnchor.UpperRight);
            var er = etiqueta.rectTransform; er.anchorMin = er.anchorMax = new Vector2(1, 1); er.pivot = new Vector2(1, 1);
            er.sizeDelta = new Vector2(400, 50); er.anchoredPosition = new Vector2(-30, -20);
            ITMUI.Contorno(etiqueta, ITMUI.AzulEscuro, 3);

            // caixa da posição (a mesma do jogador 1)
            var caixa = ITMUI.Img(raiz, "CaixaPosicao", "Sprites/painel", new Color(0.118f, 0.133f, 0.250f, 0.8f));
            var cr = caixa.rectTransform;
            cr.anchorMin = cr.anchorMax = new Vector2(1, 0); cr.pivot = new Vector2(1, 0);
            cr.sizeDelta = new Vector2(260, 170); cr.anchoredPosition = new Vector2(-30, 270);
            var mold = ITMUI.Img(caixa.transform, "Moldura", "Sprites/moldura", ITMUI.Laranja);
            ITMUI.Encher(mold.rectTransform);
            tPos = ITMUI.Txt(caixa.transform, "Posicao", "1.º", 78, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.Local(tPos.rectTransform, 0, 30, 280, 100);
            ITMUI.Contorno(tPos, ITMUI.AzulEscuro, 3);
            var moeda = ITMUI.Img(caixa.transform, "IconeMoeda", "Sprites/circulo", ITMUI.Amarelo);
            ITMUI.Local(moeda.rectTransform, -70, -48, 40, 40);
            ITMUI.Contorno(moeda, ITMUI.Hex("B07A10"), 3);
            tVolta = ITMUI.Txt(caixa.transform, "Moedas", "x 0", 40, Color.white, TextAnchor.MiddleLeft);   // (moedas da corrida)
            ITMUI.Local(tVolta.rectTransform, 40, -48, 160, 50);

            tMsg = ITMUI.Txt(raiz, "Mensagem", "", 70, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            var mr = tMsg.rectTransform; mr.anchorMin = mr.anchorMax = new Vector2(0.5f, 0.62f); mr.sizeDelta = new Vector2(900, 160);
            ITMUI.Contorno(tMsg, ITMUI.AzulEscuro, 4);

            tAjuda = Canto(raiz, "Ajuda", 26, new Vector2(30, 330), TextAnchor.LowerLeft, new Vector2(0, 0));
            tAjuda.text = "SETAS · SHIFT dir. = derrapar · CTRL dir. = saltar · ENTER = item · BACKSPACE = voltar";

            var hud = cv.gameObject.AddComponent<ITMHud>();
            hud.pista = pista; hud.alvo = k2; hud.jogadorN = 2;
            hud.Montar(cv);
        }

        static Text Canto(RectTransform raiz, string nome, int tam, Vector2 pos, TextAnchor al, Vector2 ancora)
        {
            var t = ITMUI.Txt(raiz, nome, "", tam, Color.white, al);
            var r = t.rectTransform;
            r.anchorMin = r.anchorMax = ancora; r.pivot = ancora;
            r.sizeDelta = new Vector2(700, tam + 20); r.anchoredPosition = pos;
            ITMUI.Contorno(t, ITMUI.AzulEscuro, 3);
            return t;
        }

        void LateUpdate()
        {
            if (cam1 == null || cam2 == null) return;
            Seguir(cam1, k1, ref vel1, ref frente1);
            Seguir(cam2, k2, ref vel2, ref frente2);
            // lente mais aberta durante os turbos (ITMConducao)
            cam1.fieldOfView = 64f + ITMConducao.FovExtra[1];
            cam2.fieldOfView = 64f + ITMConducao.FovExtra[2];

            if (!fim && pista != null && pista.JogadorTerminou)
            {
                // fim da corrida: volta à câmara normal (o pódio é do jogador 1)
                fim = true;
                cam1.enabled = false;
                cam2.enabled = false;
                if (principal != null) principal.enabled = true;
                if (tPos != null) tPos.canvas.enabled = false;
                if (divisoria != null) divisoria.enabled = false;
                return;
            }
            AtualizarHud2();
        }

        void AtualizarHud2()
        {
            if (tPos == null || pista == null) return;
            tPos.text = pista.Terminou(k2) ? "<size=56>META!</size>" : pista.Posicao(k2) + ".º<size=40> / " + pista.TotalCorredores + "</size>";
            tVolta.text = "x " + ITMPista.Moedas;
            if (msgT > 0f)
            {
                msgT -= Time.deltaTime;
                var c = ITMUI.Amarelo; c.a = Mathf.Clamp01(msgT * 3f);
                tMsg.color = c;
            }
            else tMsg.text = "";
            if (ajudaT > 0f)
            {
                ajudaT -= Time.deltaTime;
                tAjuda.color = new Color(1, 1, 1, Mathf.Clamp01(ajudaT));
            }
        }

        void OnDestroy() { if (atual == this) atual = null; }
    }
}
