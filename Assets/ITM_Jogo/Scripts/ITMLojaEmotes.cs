using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace ITMJogo
{
    // Secção EMOTES do menu: 15 emotes (1 grátis, os outros a ITMLoja.PrecoEmote moedas).
    // À esquerda o teu piloto faz o emote escolhido; o emote equipado é o que fazes no pódio.
    public class ITMLojaEmotes : MonoBehaviour
    {
        static readonly float[] ColX = { 669, 1068, 1467 };
        const float TileW = 343, TileH = 140, Y0 = 38, PassoY = 162;

        public System.Action aoFechar;

        int sel;
        Text nome, descricao, tCarteira, aviso;
        float avisoT;
        Button principal;
        readonly List<GameObject> bloqueios = new List<GameObject>();
        readonly List<Image> molduras = new List<Image>();
        readonly List<GameObject> equipados = new List<GameObject>();

        Transform estudio, suporte;
        Camera cam;
        RenderTexture rt;
        ITMEmote emoteAtivo;
        float rodar;

        // exclusivos = ver os 30 emotes exclusivos (maestria nível 4), cada um com a sua personagem
        bool admin;
        int paginaAdmin;
        readonly List<Text> nomesTiles = new List<Text>(), numsTiles = new List<Text>();

        public static ITMLojaEmotes Abrir() { return Abrir(false); }

        public static ITMLojaEmotes Abrir(bool admin)
        {
            Canvas cv;
            ITMUI.NovoCanvas("UI Emotes", 20, out cv);
            var l = cv.gameObject.AddComponent<ITMLojaEmotes>();
            l.admin = admin;
            l.Montar(cv);
            return l;
        }

        void Montar(Canvas cv)
        {
            var palco = (RectTransform)cv.transform.Find("Palco");
            ITMUI.Fundo(cv.transform, "Fundos/fundo_selecao", Color.white);
            var bloq = ITMUI.Img(cv.transform, "Bloquear", null, new Color(0, 0, 0, 0.01f));
            ITMUI.Encher(bloq.rectTransform); bloq.raycastTarget = true; bloq.rectTransform.SetSiblingIndex(1);
            CriarEstudio();

            var pn = ITMUI.Img(palco, "PainelNome", "Sprites/painel", ITMUI.Laranja);
            ITMUI.Pos(pn.rectTransform, 75, 38, 578, 138);
            pn.pixelsPerUnitMultiplier = 1.4f;
            Sombra(pn);
            nome = ITMUI.Txt(pn.transform, "Nome", "", 50, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            ITMUI.Encher(nome.rectTransform);
            nome.resizeTextForBestFit = true; nome.resizeTextMinSize = 24; nome.resizeTextMaxSize = 50;

            var pg = ITMUI.Img(palco, "PainelPreview", "Sprites/painel", ITMUI.Laranja);
            ITMUI.Pos(pg.rectTransform, 75, 180, 578, 835);
            pg.pixelsPerUnitMultiplier = 1.2f;
            Sombra(pg);
            var vista = ITMUI.Novo(palco, "Vista3D");
            ITMUI.Pos(vista, 85, 188, 568, 698);
            vista.gameObject.AddComponent<RawImage>().texture = rt;

            descricao = ITMUI.Txt(palco, "Descricao", "", 30, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            ITMUI.Pos(descricao.rectTransform, 100, 700, 553, 822);

            for (int i = 0; i < ITMEmote.Total; i++)
            {
                int k = i;
                float x = ColX[i % 3], y = Y0 + (i / 3) * PassoY;
                var b = ITMUI.Botao(palco, "Emote" + i, "Sprites/painel", ITMUI.Azul, null, 0, Color.white, () => Carregou(k));
                ITMUI.Pos((RectTransform)b.transform, x, y, x + TileW, y + TileH);
                b.GetComponent<Image>().pixelsPerUnitMultiplier = 2.2f;
                var num = ITMUI.Txt(b.transform, "Num", (i + 1).ToString(), 26, ITMUI.Laranja, TextAnchor.UpperLeft);
                ITMUI.Encher(num.rectTransform); num.rectTransform.offsetMin = new Vector2(16, 10); num.rectTransform.offsetMax = new Vector2(-10, -10);
                numsTiles.Add(num);
                var t = ITMUI.Txt(b.transform, "Nome", ITMEmote.Nome(i), 36, Color.white, TextAnchor.MiddleCenter);
                nomesTiles.Add(t);
                t.resizeTextForBestFit = true; t.resizeTextMinSize = 16; t.resizeTextMaxSize = 36;
                ITMUI.Encher(t.rectTransform);
                t.rectTransform.offsetMin = new Vector2(10, 10); t.rectTransform.offsetMax = new Vector2(-10, -10);
                ITMUI.Contorno(t, ITMUI.AzulEscuro, 2);
                if (i == ITMLoja.EmoteGratis)
                {
                    var g = ITMUI.Txt(b.transform, "Gratis", "GRÁTIS", 22, ITMUI.Amarelo, TextAnchor.LowerRight);
                    ITMUI.Encher(g.rectTransform); g.rectTransform.offsetMin = new Vector2(10, 10); g.rectTransform.offsetMax = new Vector2(-14, -8);
                }
                var eq = ITMUI.Txt(b.transform, "Equipado", "EQUIPADO", 22, ITMUI.Amarelo, TextAnchor.UpperRight);
                ITMUI.Encher(eq.rectTransform); eq.rectTransform.offsetMin = new Vector2(10, 10); eq.rectTransform.offsetMax = new Vector2(-14, -10);
                equipados.Add(eq.gameObject);
                bloqueios.Add(Bloqueio(b.transform, ITMLoja.PrecoEmote));
                var mold = ITMUI.Img(b.transform, "Moldura", "Sprites/moldura", ITMUI.Amarelo);
                ITMUI.Encher(mold.rectTransform);
                mold.rectTransform.offsetMin = new Vector2(-9, -9); mold.rectTransform.offsetMax = new Vector2(9, 9);
                mold.pixelsPerUnitMultiplier = 1.1f; mold.enabled = false;
                molduras.Add(mold);
            }

            // botão para ver os emotes exclusivos das personagens (o que se pode ganhar com a maestria)
            var bEx = ITMUI.Botao(palco, "Exclusivos", "Sprites/pilula", ITMUI.Amarelo, admin ? "VER NORMAIS" : "VER EXCLUSIVOS", 26, ITMUI.AzulEscuro, null);
            ITMUI.PosC((RectTransform)bEx.transform, 920, 1040, 300, 46);
            bEx.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 46f;
            var nEx = bEx.navigation; nEx.mode = Navigation.Mode.None; bEx.navigation = nEx;
            var tEx = ITMUI.TextoDe(bEx);
            bEx.onClick.AddListener(() =>
            {
                ITMSons.Clique();
                admin = !admin;
                tEx.text = admin ? "VER NORMAIS" : "VER EXCLUSIVOS";
                paginaAdmin = 0;
                if (admin) Escolher(0);
                else
                {
                    int id0 = Mathf.Clamp(PlayerPrefs.GetInt("ITM_Piloto", 0), 0, ITMElenco.Total - 1);
                    TrocarPersonagem(id0, ITMLoja.EmoteEquipado);
                    Escolher(ITMLoja.EmoteEquipado);
                }
            });

            principal = ITMUI.Botao(palco, "Principal", "Sprites/hexagono", ITMUI.Laranja, "EQUIPAR", 42, ITMUI.AzulEscuro, Acao);
            ITMUI.Pos((RectTransform)principal.transform, 75, 920, 568, 1025);
            principal.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 105f;
            var nav = principal.navigation; nav.mode = Navigation.Mode.None; principal.navigation = nav;

            var voltar = ITMUI.Botao(palco, "Voltar", "Sprites/pilula", ITMUI.Azul, null, 0, Color.white, Fechar);
            ITMUI.PosC((RectTransform)voltar.transform, 660, 972, 110, 70);
            voltar.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 70f;
            var iv = ITMUI.Img(voltar.transform, "Icone", "Sprites/icone_voltar", ITMUI.Laranja);
            ITMUI.Local(iv.rectTransform, 0, 0, 44, 44); iv.preserveAspect = true;

            var titulo = ITMUI.Txt(palco, "Titulo", "EMOTES", 60, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(titulo.rectTransform, 920, 972, 360, 80);
            ITMUI.Contorno(titulo, ITMUI.AzulEscuro, 3);

            var cart = ITMUI.Img(palco, "Carteira", "Sprites/pilula", ITMUI.AzulEscuro);
            ITMUI.PosC(cart.rectTransform, 1300, 972, 190, 70);
            cart.pixelsPerUnitMultiplier = 128f / 70f;
            var icM = ITMUI.Img(cart.transform, "Moeda", "Sprites/moeda", Color.white);
            ITMUI.Local(icM.rectTransform, -55, 0, 54, 54); icM.preserveAspect = true;
            tCarteira = ITMUI.Txt(cart.transform, "Valor", "", 36, ITMUI.Amarelo, TextAnchor.MiddleLeft);
            ITMUI.Local(tCarteira.rectTransform, 30, 0, 110, 60);

            var logo = ITMUI.Img(palco, "Logo", "logo_itm_kart", Color.white);
            ITMUI.Pos(logo.rectTransform, 1690, 945, 1900, 1050);
            logo.preserveAspect = true;

            aviso = ITMUI.Txt(palco, "Aviso", "", 38, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(aviso.rectTransform, 1239, 892, 1100, 60);
            ITMUI.Contorno(aviso, ITMUI.AzulEscuro, 3);

            Escolher(admin ? 0 : ITMLoja.EmoteEquipado);
        }

        static void Sombra(Image im)
        {
            var s = im.gameObject.AddComponent<Shadow>();
            s.effectColor = ITMUI.LaranjaSombra;
            s.effectDistance = new Vector2(0, -8);
        }

        static GameObject Bloqueio(Transform pai, int preco)
        {
            var esc = ITMUI.Img(pai, "Bloqueado", null, new Color(0.071f, 0.078f, 0.165f, 0.55f));
            ITMUI.Encher(esc.rectTransform);
            var etiqueta = ITMUI.Img(esc.transform, "Preco", "Sprites/pilula", ITMUI.Laranja);
            var r = etiqueta.rectTransform;
            r.anchorMin = r.anchorMax = new Vector2(1, 0); r.pivot = new Vector2(1, 0);
            // (o preço de 3 algarismos partia em duas linhas: etiqueta mais larga e texto numa linha só)
            r.sizeDelta = new Vector2(132, 44); r.anchoredPosition = new Vector2(-10, 10);
            etiqueta.pixelsPerUnitMultiplier = 128f / 44f;
            var m = ITMUI.Img(etiqueta.transform, "Moeda", "Sprites/moeda", Color.white);
            ITMUI.Local(m.rectTransform, -40, 0, 34, 34); m.preserveAspect = true;
            var t = ITMUI.Txt(etiqueta.transform, "Valor", preco.ToString(), 30, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            ITMUI.Local(t.rectTransform, 16, 0, 76, 44);
            ITMUI.UmaLinha(t, 30, 14);
            var cad = ITMUI.Img(esc.transform, "Cadeado", "Sprites/icone_cadeado", ITMUI.Branco);
            var cr = cad.rectTransform;
            cr.anchorMin = cr.anchorMax = new Vector2(0, 0); cr.pivot = new Vector2(0, 0);
            cr.sizeDelta = new Vector2(40, 40); cr.anchoredPosition = new Vector2(14, 12);
            cad.preserveAspect = true;
            return esc.gameObject;
        }

        void Atualizar()
        {
            if (admin) { AtualizarAdmin(); return; }
            int eq = ITMLoja.EmoteEquipado;
            for (int i = 0; i < ITMEmote.Total; i++)
            {
                nomesTiles[i].text = ITMEmote.Nome(i);
                numsTiles[i].text = (i + 1).ToString();
                var preco = bloqueios[i].transform.Find("Preco");
                if (preco != null) preco.gameObject.SetActive(true);
                bloqueios[i].SetActive(!ITMLoja.EmoteDesbloqueado(i));
                equipados[i].SetActive(i == eq);
                molduras[i].enabled = i == sel;
            }
            tCarteira.text = "x " + ITMLoja.Moedas;
            bool livre = ITMLoja.EmoteDesbloqueado(sel);
            nome.text = "‹ " + ITMEmote.Nome(sel) + " ›";
            int piloto = Mathf.Clamp(PlayerPrefs.GetInt("ITM_Piloto", 0), 0, ITMElenco.Total - 1);
            string excl = "\n<size=20>Exclusivo de " + ITMElenco.Nomes[piloto] + ": " + ITMEmote.Nome(ITMEmote.Exclusivo(piloto)) +
                          (ITMMaestria.EmoteExclusivo(piloto) ? " (usa-se sozinho no pódio)" : " (maestria nível 4)") + "</size>";
            descricao.text = (!livre ? "<color=#E63946>BLOQUEADO</color>\n<size=24>custa " + ITMLoja.PrecoEmote + " moedas</size>"
                           : sel == eq ? "EQUIPADO\n<size=24>É este que fazes no pódio</size>"
                           : "Desbloqueado\n<size=24>Equipa-o para o usares no pódio</size>") + excl;
            ITMUI.TextoDe(principal).text = !livre ? "COMPRAR\n" + ITMLoja.PrecoEmote + " MOEDAS" : sel == eq ? "EQUIPADO" : "EQUIPAR";
        }

        int IdAdmin(int i) { return Mathf.Clamp(paginaAdmin * ITMEmote.Total + i, 0, ITMElenco.Total - 1); }

        void AtualizarAdmin()
        {
            for (int i = 0; i < ITMEmote.Total; i++)
            {
                int id = paginaAdmin * ITMEmote.Total + i;
                bool existe = id < ITMElenco.Total;
                // cadeado (sem preço) enquanto a personagem não chega à maestria 4
                var preco = bloqueios[i].transform.Find("Preco");
                if (preco != null) preco.gameObject.SetActive(false);
                bloqueios[i].SetActive(existe && !ITMMaestria.EmoteExclusivo(id) && !ITMProgresso.Flag("adm_excl_" + id));
                equipados[i].SetActive(false);
                molduras[i].enabled = i == sel;
                nomesTiles[i].text = existe ? ITMEmote.Nome(ITMEmote.Exclusivo(id)) : "";
                numsTiles[i].text = existe ? ITMElenco.Nomes[id] : "";
            }
            int idS = IdAdmin(sel);
            nome.text = "‹ " + ITMEmote.Nome(ITMEmote.Exclusivo(idS)) + " ›";
            bool tem = ITMMaestria.EmoteExclusivo(idS) || ITMProgresso.Flag("adm_excl_" + idS);
            descricao.text = "EMOTE EXCLUSIVO DE " + ITMElenco.Nomes[idS].ToUpperInvariant() +
                             (tem ? "\n<size=24><color=#3CB44B>DESBLOQUEADO</color> · faz-se sozinho no pódio</size>"
                                  : "\n<size=24><color=#E63946>BLOQUEADO</color> · maestria nível 4 (agora: nível " + ITMMaestria.Nivel(idS) + ")</size>");
            tCarteira.text = "x " + ITMLoja.Moedas;
            ITMUI.TextoDe(principal).text = "PÁGINA " + (paginaAdmin + 1) + "/2\n(MUDAR)";
        }

        void TrocarPersonagem(int id, int emote)
        {
            for (int k = suporte.childCount - 1; k >= 0; k--) Destroy(suporte.GetChild(k).gameObject);
            var go = ITMElenco.Criar(id);
            if (go == null) return;
            var rig = go.GetComponent<ITMRig>();
            if (rig != null && rig.sentado) rig.Sentar(false);
            var t = go.transform;
            t.SetParent(suporte, false);
            ITMVariantes.Aplicar(go, ITMVariantes.Escolhida(id), id);
            Bounds b = Limites(go);
            t.localScale = Vector3.one * (2.1f / Mathf.Max(0.01f, b.size.y));
            b = Limites(go);
            Vector3 c = suporte.InverseTransformPoint(b.center);
            float baseY = suporte.InverseTransformPoint(b.min).y;
            t.localPosition -= new Vector3(c.x, baseY, c.z);
            emoteAtivo = go.AddComponent<ITMEmote>();
            emoteAtivo.emote = emote;
        }

        void Escolher(int i)
        {
            if (admin)
            {
                sel = Mathf.Clamp(i, 0, ITMEmote.Total - 1);
                if (paginaAdmin * ITMEmote.Total + sel >= ITMElenco.Total) sel = ITMElenco.Total - 1 - paginaAdmin * ITMEmote.Total;
                int id = IdAdmin(sel);
                TrocarPersonagem(id, ITMEmote.Exclusivo(id));
                Atualizar();
                return;
            }
            sel = Mathf.Clamp(i, 0, ITMEmote.Total - 1);
            if (emoteAtivo != null) { emoteAtivo.emote = sel; emoteAtivo.Recomecar(); }
            Atualizar();
        }

        void Carregou(int i)
        {
            if (i == sel) { Acao(); return; }
            ITMSons.Passar();
            Escolher(i);
        }

        void Acao()
        {
            if (admin)
            {
                paginaAdmin = 1 - paginaAdmin;
                ITMSons.Passar();
                Escolher(sel);
                return;
            }
            if (!ITMLoja.EmoteDesbloqueado(sel))
            {
                if (ITMLoja.ComprarEmote(sel)) { ITMSons.Compra(); Avisar("DESBLOQUEADO!"); ITMLoja.EmoteEquipado = sel; }
                else { ITMSons.Erro(); Avisar("FALTAM MOEDAS! APANHA-AS NA PISTA."); }
            }
            else if (ITMLoja.EmoteEquipado != sel) { ITMLoja.EmoteEquipado = sel; ITMSons.Compra(); Avisar("EQUIPADO!"); }
            Atualizar();
        }

        void Avisar(string t) { aviso.text = t; avisoT = 2f; }

        public void Fechar()
        {
            if (aoFechar != null) aoFechar();
            Destroy(gameObject);
        }

        void Update()
        {
            if (avisoT > 0f)
            {
                avisoT -= Time.unscaledDeltaTime;
                var c = aviso.color; c.a = Mathf.Clamp01(avisoT * 2f); aviso.color = c;
            }
            int novo = sel;
            if (Input.GetKeyDown(KeyCode.RightArrow) || Input.GetKeyDown(KeyCode.D)) novo = sel + 1;
            if (Input.GetKeyDown(KeyCode.LeftArrow) || Input.GetKeyDown(KeyCode.A)) novo = sel - 1;
            if (Input.GetKeyDown(KeyCode.DownArrow) || Input.GetKeyDown(KeyCode.S)) novo = sel + 3;
            if (Input.GetKeyDown(KeyCode.UpArrow) || Input.GetKeyDown(KeyCode.W)) novo = sel - 3;
            if (novo != sel && novo >= 0 && novo < ITMEmote.Total) { ITMSons.Passar(); Escolher(novo); }
            if (Input.GetKeyDown(KeyCode.Escape)) Fechar();
            if (EventSystem.current != null && EventSystem.current.currentSelectedGameObject != principal.gameObject)
                EventSystem.current.SetSelectedGameObject(principal.gameObject);
            // o piloto vira-se devagar de um lado para o outro para se ver bem
            rodar += Time.deltaTime;
            if (suporte != null) suporte.localRotation = Quaternion.Euler(0, 180f + Mathf.Sin(rodar * 0.5f) * 35f, 0);
        }

        // ------------------------------------------------------------ estúdio 3D
        void CriarEstudio()
        {
            estudio = new GameObject("EstudioEmotes").transform;
            estudio.position = new Vector3(0, -700, 0);
            rt = new RenderTexture(966, 1020, 24, RenderTextureFormat.ARGB32) { antiAliasing = 4, name = "ITM_Emotes" };
            var cgo = new GameObject("CameraEmotes");
            cgo.transform.SetParent(estudio, false);
            cam = cgo.AddComponent<Camera>();
            cam.clearFlags = CameraClearFlags.SolidColor;
            var cf = ITMUI.Laranja; cf.a = 0f;
            cam.backgroundColor = cf;
            cam.fieldOfView = 30f;
            cam.nearClipPlane = 0.1f; cam.farClipPlane = 40f;
            cam.targetTexture = rt;
            var alvo = estudio.position + new Vector3(0, 1.15f, 0);
            cam.transform.position = alvo + Quaternion.Euler(6, 0, 0) * Vector3.back * 5.6f;
            cam.transform.LookAt(alvo);
            var lgo = new GameObject("Luz");
            lgo.transform.SetParent(estudio, false);
            lgo.transform.localRotation = Quaternion.Euler(35, -35, 0);
            var l = lgo.AddComponent<Light>();
            l.type = LightType.Directional; l.intensity = 1.25f; l.shadows = LightShadows.Soft;

            suporte = new GameObject("Suporte").transform;
            suporte.SetParent(estudio, false);
            int id = Mathf.Clamp(PlayerPrefs.GetInt("ITM_Piloto", 0), 0, ITMElenco.Total - 1);
            var go = ITMElenco.Criar(id);
            if (go == null) return;
            var rig = go.GetComponent<ITMRig>();
            if (rig != null && rig.sentado) rig.Sentar(false);
            var t = go.transform;
            t.SetParent(suporte, false);
            ITMVariantes.Aplicar(go, ITMVariantes.Escolhida(id), id);
            Bounds b = Limites(go);
            t.localScale = Vector3.one * (2.1f / Mathf.Max(0.01f, b.size.y));
            b = Limites(go);
            Vector3 c = suporte.InverseTransformPoint(b.center);
            float baseY = suporte.InverseTransformPoint(b.min).y;
            t.localPosition -= new Vector3(c.x, baseY, c.z);
            emoteAtivo = go.AddComponent<ITMEmote>();
        }

        static Bounds Limites(GameObject go)
        {
            var rs = go.GetComponentsInChildren<Renderer>();
            if (rs.Length == 0) return new Bounds(go.transform.position, Vector3.one);
            Bounds b = rs[0].bounds;
            for (int i = 1; i < rs.Length; i++) b.Encapsulate(rs[i].bounds);
            return b;
        }

        void OnDestroy()
        {
            if (cam != null) cam.targetTexture = null;
            if (rt != null) rt.Release();
            if (estudio != null) Destroy(estudio.gameObject);
        }
    }
}
