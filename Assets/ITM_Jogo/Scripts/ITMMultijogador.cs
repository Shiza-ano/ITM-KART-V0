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
        Text tPos, tVolta, tItem, tVel, tMsg, tAjuda;
        Image iItem;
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
                var m = FindObjectOfType<ITMJogador2>();
                if (m != null) k2 = m.GetComponent<ArcadeKart>();
            }
            if (k1 == null || k2 == null) { Debug.LogWarning("ITM: 2 jogadores, mas falta um dos karts"); enabled = false; return; }

            // duas câmaras nossas (uma por kart), lado a lado; a câmara original do Karting fica desligada
            principal = Camera.main;
            if (principal == null) principal = FindObjectOfType<Camera>();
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
        }

        Camera NovaCamara(string nome, Rect r, ArcadeKart k)
        {
            var go = new GameObject(nome);
            var c = go.AddComponent<Camera>();
            if (principal != null) c.CopyFrom(principal);
            c.enabled = true;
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

            tPos = Canto(raiz, "Posicao", 96, new Vector2(30, -20), TextAnchor.UpperLeft, new Vector2(0, 1));
            tVolta = Canto(raiz, "Volta", 36, new Vector2(30, -130), TextAnchor.UpperLeft, new Vector2(0, 1));
            tVel = Canto(raiz, "Velocidade", 60, new Vector2(-30, 30), TextAnchor.LowerRight, new Vector2(1, 0));
            tItem = Canto(raiz, "Item", 32, new Vector2(0, -150), TextAnchor.UpperCenter, new Vector2(0.5f, 1));

            var caixa = ITMUI.Img(raiz, "CaixaItem", "Sprites/painel", new Color(0.07f, 0.09f, 0.29f, 0.7f));
            var cr = caixa.rectTransform; cr.anchorMin = cr.anchorMax = new Vector2(0.5f, 1); cr.pivot = new Vector2(0.5f, 1);
            cr.sizeDelta = new Vector2(120, 120); cr.anchoredPosition = new Vector2(0, -20);
            iItem = ITMUI.Img(caixa.transform, "Icone", null, Color.white);
            ITMUI.Encher(iItem.rectTransform);
            iItem.rectTransform.offsetMin = new Vector2(12, 12); iItem.rectTransform.offsetMax = new Vector2(-12, -12);
            iItem.preserveAspect = true;

            tMsg = ITMUI.Txt(raiz, "Mensagem", "", 70, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            var mr = tMsg.rectTransform; mr.anchorMin = mr.anchorMax = new Vector2(0.5f, 0.62f); mr.sizeDelta = new Vector2(900, 160);
            ITMUI.Contorno(tMsg, ITMUI.AzulEscuro, 4);

            tAjuda = Canto(raiz, "Ajuda", 26, new Vector2(30, 30), TextAnchor.LowerLeft, new Vector2(0, 0));
            tAjuda.text = "SETAS · SHIFT dir. = derrapar · CTRL dir. = saltar · ENTER = item · BACKSPACE = voltar";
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
                return;
            }
            AtualizarHud2();
        }

        void AtualizarHud2()
        {
            if (tPos == null || pista == null) return;
            int total = pista.TotalCorredores;
            tPos.text = pista.Posicao(k2) + ".º<size=40> / " + total + "</size>";
            tVolta.text = pista.Terminou(k2) ? "TERMINASTE!" : "VOLTA " + pista.Volta(k2) + " / " + pista.voltas;
            var rb = k2.Rigidbody;
            tVel.text = (rb != null ? Mathf.RoundToInt(rb.velocity.magnitude * 3.6f) : 0) + "<size=30> km/h</size>";
            var it = k2.GetComponent<ITMItens>();
            if (it != null && it.item != ITMItens.Item.Nada)
            {
                iItem.sprite = ITMUI.Spr(ITMItens.Icone(it.item));
                iItem.color = iItem.sprite != null ? Color.white : new Color(1, 1, 1, 0);
                tItem.text = ITMItens.Nome(it.item) + (it.cargas > 1 ? " x" + it.cargas : "") + " · ENTER";
            }
            else { iItem.sprite = null; iItem.color = new Color(1, 1, 1, 0); tItem.text = ""; }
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
