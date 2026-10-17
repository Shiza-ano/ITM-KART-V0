using System.Collections;
using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace ITMJogo
{
    // Ecrã de escolha (desenho do Canva), em dois passos:
    //  1. PILOTO: cartões das 15 personagens (5x3) e, à esquerda, a personagem em 3D de pé a rodar.
    //  2. KART:   grelha com os karts (ITM + os do Karting) e, à esquerda, o kart a rodar já com o piloto.
    public class ITMSelecaoPersonagem : MonoBehaviour
    {
        public const string Cena = "ITM_SelecaoPersonagem";
        [Tooltip("Pista que começa depois de escolher")]
        public string pista = "ITM_Favela";

        // grelha das personagens (cartões ao alto)
        const int ColsP = 5;
        const float CartaX0 = 669, CartaY0 = 38, CartaW = 209, CartaH = 255, CartaGapX = 24, CartaGapY = 15.5f;
        // grelha dos karts (retângulos do desenho original)
        const int PorPaginaK = 12, ColsK = 3;
        static readonly float[] ColX = { 669, 1068, 1467 };
        static readonly float[] RowY = { 38, 246, 455, 663 };
        const float TileW = 343, TileH = 171;

        public static readonly string[] Descricoes =
        {
            "O original. Bom em tudo e sempre com estilo.",
            "Faixa preta nas curvas. Não larga a pista.",
            "Versão robô: blindado, pesado e barulhento.",
            "Algo correu mal na oficina da escola...",
            "Brilha no escuro. Lenda da 6.ª noite.",
            "A mascote do ITM agarrada ao volante.",
            "O Dino com upgrade de metal.",
            "Orgulho, cor e muita velocidade.",
            "Membro fiel da Team Dino.",
            "Da Team Magma. Quente nas retas.",
            "Estiloso dentro e fora da pista.",
            "Cabelo ao vento, barba feita e pé no acelerador.",
            "Casaco de cabedal e zero medo das curvas.",
            "Um kaiju de lava. Ninguém o ultrapassa.",
            "Literalmente um PNG. Ainda tem o fundo transparente.",
        };

        public static bool Bloqueado(int id)
        {
            if (id == 3) return PlayerPrefs.GetInt("ITM_PauloAnimatronic", 0) == 0;
            if (id == 4) return PlayerPrefs.GetInt("ITM_GoldenPaulo", 0) == 0;
            return false;
        }

        enum Passo { Piloto, Kart }
        Passo passo = Passo.Piloto;

        int total, piloto, kart, paginaK;
        List<ITMKarts.Opcao> karts;

        RectTransform palco, grelhaP, grelhaK;
        Text nome, descricao, textoPagina, aviso, passos;
        float avisoT;
        Button principal, setaEsq, setaDir;
        readonly List<Button> cartas = new List<Button>();
        readonly List<Image> moldurasP = new List<Image>();
        readonly List<Button> tilesK = new List<Button>();
        readonly List<RawImage> fotosK = new List<RawImage>();
        readonly List<Image> moldurasK = new List<Image>();
        readonly List<Image> marcasITM = new List<Image>();

        // estúdio 3D
        Transform estudio, suporte, estudioMini;
        Camera camEstudio, camMini;
        RenderTexture rt;
        readonly List<RenderTexture> miniaturas = new List<RenderTexture>();
        Material silhueta;
        float rodar, arrasto;
        int geracao;
        bool miniaturasFeitas;

        void Start()
        {
            Time.timeScale = 1f;
            total = ITMElenco.Total;
            karts = ITMKarts.Opcoes;
            piloto = Mathf.Clamp(PlayerPrefs.GetInt("ITM_Piloto", 0), 0, total - 1);
            if (Bloqueado(piloto)) piloto = 0;
            kart = karts.Count > 0 ? ITMKarts.IndiceEscolhido() : 0;
            paginaK = kart / PorPaginaK;

            CriarEstudio();
            CriarUI();
            MudarPasso(Passo.Piloto);
        }

        // ------------------------------------------------------------ interface
        void CriarUI()
        {
            Canvas cv;
            palco = ITMUI.NovoCanvas("UI Selecao", 0, out cv);
            ITMUI.Fundo(cv.transform, "Fundos/fundo_selecao", Color.white);

            var pn = ITMUI.Img(palco, "PainelNome", "Sprites/painel", ITMUI.Laranja);
            ITMUI.Pos(pn.rectTransform, 75, 38, 578, 138);
            pn.pixelsPerUnitMultiplier = 1.4f;
            SombraPainel(pn);
            nome = ITMUI.Txt(pn.transform, "Nome", "", 50, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            ITMUI.Encher(nome.rectTransform);
            nome.rectTransform.offsetMin = new Vector2(20, 6); nome.rectTransform.offsetMax = new Vector2(-20, -6);
            nome.resizeTextForBestFit = true; nome.resizeTextMinSize = 24; nome.resizeTextMaxSize = 50;

            var pg = ITMUI.Img(palco, "PainelPreview", "Sprites/painel", ITMUI.Laranja);
            ITMUI.Pos(pg.rectTransform, 75, 180, 578, 835);
            pg.pixelsPerUnitMultiplier = 1.2f;
            SombraPainel(pg);
            // a personagem 3D aparece diretamente sobre o painel (sem fundo)
            var vista = ITMUI.Novo(palco, "Vista3D");
            ITMUI.Pos(vista, 85, 188, 568, 698);
            var raw = vista.gameObject.AddComponent<RawImage>();
            raw.texture = rt;
            raw.raycastTarget = true;
            vista.gameObject.AddComponent<ITMArrastar>().aoArrastar = d => { arrasto += d; };

            descricao = ITMUI.Txt(palco, "Descricao", "", 30, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            ITMUI.Pos(descricao.rectTransform, 100, 700, 553, 822);
            descricao.lineSpacing = 1f;

            // --- grelha das personagens
            grelhaP = ITMUI.Novo(palco, "GrelhaPilotos");
            ITMUI.Encher(grelhaP);
            for (int id = 0; id < total; id++)
            {
                int k = id;
                float x = CartaX0 + (id % ColsP) * (CartaW + CartaGapX), y = CartaY0 + (id / ColsP) * (CartaH + CartaGapY);
                var b = ITMUI.Botao(grelhaP, "Carta" + id, null, Color.white, null, 0, Color.white, () => CarregouPiloto(k));
                ITMUI.Pos((RectTransform)b.transform, x, y, x + CartaW, y + CartaH);
                var im = b.GetComponent<Image>();
                im.sprite = ITMUI.Spr("Cartas/" + id.ToString("00") + "_" + ITMElenco.Ficheiros[id]);
                im.preserveAspect = false;
                var sombra = b.GetComponent<Shadow>();
                if (sombra != null) { sombra.effectColor = new Color(0, 0, 0.15f, 0.55f); sombra.effectDistance = new Vector2(5, -7); }
                if (Bloqueado(id))
                {
                    im.color = new Color(0.12f, 0.12f, 0.22f, 1f);
                    var cad = ITMUI.Img(b.transform, "Cadeado", "Sprites/icone_cadeado", ITMUI.Branco);
                    ITMUI.Local(cad.rectTransform, 0, 20, 84, 84);
                    cad.preserveAspect = true;
                    var t = ITMUI.Txt(b.transform, "Bloq", "BLOQUEADO", 26, ITMUI.Vermelho, TextAnchor.MiddleCenter);
                    ITMUI.Local(t.rectTransform, 0, -50, 200, 40);
                    ITMUI.Contorno(t, ITMUI.AzulEscuro, 2);
                }
                var mold = Moldura(b.transform);
                cartas.Add(b); moldurasP.Add(mold);
            }

            // --- grelha dos karts
            grelhaK = ITMUI.Novo(palco, "GrelhaKarts");
            ITMUI.Encher(grelhaK);
            for (int i = 0; i < PorPaginaK; i++)
            {
                int k = i;
                float x = ColX[i % ColsK], y = RowY[i / ColsK];
                var b = ITMUI.Botao(grelhaK, "Kart" + i, "Sprites/painel", ITMUI.AzulCeu, null, 0, Color.white, () => CarregouKart(k));
                ITMUI.Pos((RectTransform)b.transform, x, y, x + TileW, y + TileH);
                b.GetComponent<Image>().pixelsPerUnitMultiplier = 2.5f;
                var foto = ITMUI.Novo(b.transform, "Foto");
                ITMUI.Encher(foto);
                foto.offsetMin = new Vector2(6, 6); foto.offsetMax = new Vector2(-6, -6);
                var raw2 = foto.gameObject.AddComponent<RawImage>();
                raw2.raycastTarget = false;
                var marca = ITMUI.Img(b.transform, "ITM", "Sprites/pilula", ITMUI.Azul);
                var mr = marca.rectTransform;
                mr.anchorMin = mr.anchorMax = new Vector2(0, 1); mr.pivot = new Vector2(0, 1);
                mr.sizeDelta = new Vector2(70, 34); mr.anchoredPosition = new Vector2(10, -10);
                marca.pixelsPerUnitMultiplier = 128f / 34f;
                var mt = ITMUI.Txt(marca.transform, "T", "ITM", 22, ITMUI.Amarelo, TextAnchor.MiddleCenter);
                ITMUI.Encher(mt.rectTransform);
                var mold = Moldura(b.transform);
                tilesK.Add(b); fotosK.Add(raw2); moldurasK.Add(mold); marcasITM.Add(marca);
            }

            setaEsq = Seta("SetaEsq", "Sprites/seta_esq", 1153, () => MudarPagina(-1));
            setaDir = Seta("SetaDir", "Sprites/seta_dir", 1326, () => MudarPagina(1));
            textoPagina = ITMUI.Txt(palco, "Pagina", "", 30, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(textoPagina.rectTransform, 1239.5f, 993, 80, 40);
            ITMUI.Contorno(textoPagina, ITMUI.AzulEscuro, 2);

            passos = ITMUI.Txt(palco, "Passos", "", 32, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(passos.rectTransform, 900, 972, 340, 50);
            ITMUI.Contorno(passos, ITMUI.AzulEscuro, 2);

            principal = ITMUI.Botao(palco, "Principal", "Sprites/hexagono", ITMUI.Laranja, "ESCOLHER\nKART", 42, ITMUI.AzulEscuro, Avancar);
            ITMUI.Pos((RectTransform)principal.transform, 75, 920, 568, 1025);
            principal.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 105f;
            var nav = principal.navigation; nav.mode = Navigation.Mode.None; principal.navigation = nav;

            var voltar = ITMUI.Botao(palco, "Voltar", "Sprites/pilula", ITMUI.Azul, null, 0, Color.white, Voltar);
            ITMUI.PosC((RectTransform)voltar.transform, 660, 972, 110, 70);
            voltar.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 70f;
            var iv = ITMUI.Img(voltar.transform, "Icone", "Sprites/icone_voltar", ITMUI.Laranja);
            ITMUI.Local(iv.rectTransform, 0, 0, 44, 44); iv.preserveAspect = true;

            var logo = ITMUI.Img(palco, "Logo", "logo_itm_kart", Color.white);
            ITMUI.Pos(logo.rectTransform, 1680, 940, 1900, 1050);
            logo.preserveAspect = true;

            aviso = ITMUI.Txt(palco, "Aviso", "", 38, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(aviso.rectTransform, 1239, 892, 1100, 60);
            ITMUI.Contorno(aviso, ITMUI.AzulEscuro, 3);
        }

        static void SombraPainel(Image im)
        {
            var s = im.gameObject.AddComponent<Shadow>();
            s.effectColor = ITMUI.LaranjaSombra;
            s.effectDistance = new Vector2(0, -8);
        }

        static Image Moldura(Transform pai)
        {
            var mold = ITMUI.Img(pai, "Moldura", "Sprites/moldura", ITMUI.Amarelo);
            ITMUI.Encher(mold.rectTransform);
            mold.rectTransform.offsetMin = new Vector2(-9, -9); mold.rectTransform.offsetMax = new Vector2(9, 9);
            mold.pixelsPerUnitMultiplier = 1.1f;
            mold.enabled = false;
            ITMUI.Contorno(mold, ITMUI.AzulEscuro, 2);
            return mold;
        }

        Button Seta(string n, string spr, float cx, System.Action a)
        {
            var b = ITMUI.Botao(palco, n, "Sprites/circulo", ITMUI.Azul, null, 0, Color.white, a);
            ITMUI.PosC((RectTransform)b.transform, cx, 993, 104, 104);
            var ic = ITMUI.Img(b.transform, "Seta", spr, ITMUI.Laranja);
            ITMUI.Local(ic.rectTransform, 0, 0, 62, 62);
            ic.preserveAspect = true;
            return b;
        }

        // ------------------------------------------------------------ passos
        void MudarPasso(Passo p)
        {
            passo = p;
            bool ehPiloto = p == Passo.Piloto;
            grelhaP.gameObject.SetActive(ehPiloto);
            grelhaK.gameObject.SetActive(!ehPiloto);
            var tp = ITMUI.TextoDe(principal);
            tp.text = ehPiloto ? "ESCOLHER\nKART" : "INICIAR\nPARTIDA";
            passos.text = ehPiloto ? "<color=#FFD23F>1. PILOTO</color>  ›  2. KART" : "1. PILOTO  ›  <color=#FFD23F>2. KART</color>";
            if (ehPiloto)
            {
                setaEsq.gameObject.SetActive(false); setaDir.gameObject.SetActive(false); textoPagina.text = "";
                EscolherPiloto(piloto, false);
            }
            else
            {
                if (!miniaturasFeitas) StartCoroutine(FazerMiniaturas());
                AtualizarPaginaK();
                EscolherKart(kart, false);
            }
        }

        void Avancar()
        {
            if (passo == Passo.Piloto)
            {
                if (Bloqueado(piloto)) { Avisar("ESTE PILOTO ESTÁ BLOQUEADO!"); return; }
                PlayerPrefs.SetInt("ITM_Piloto", piloto);
                if (karts.Count == 0) { Iniciar(); return; }
                MudarPasso(Passo.Kart);
            }
            else Iniciar();
        }

        void Iniciar()
        {
            PlayerPrefs.SetInt("ITM_Piloto", piloto);
            if (karts.Count > 0) ITMKarts.Guardar(kart);
            PlayerPrefs.Save();
            ITMCarregamento.Ir(pista);
        }

        void Voltar()
        {
            if (passo == Passo.Kart) { MudarPasso(Passo.Piloto); return; }
            SceneManager.LoadScene(ITMMenuPrincipal.Cena);
        }

        void Avisar(string t) { aviso.text = t; avisoT = 2f; }

        // ------------------------------------------------------------ pilotos
        void CarregouPiloto(int id)
        {
            if (id == piloto && !Bloqueado(id)) { Avancar(); return; }
            EscolherPiloto(id, true);
        }

        void EscolherPiloto(int id, bool som)
        {
            piloto = Mathf.Clamp(id, 0, total - 1);
            bool bloq = Bloqueado(piloto);
            nome.text = bloq ? "‹ ??? ›" : "‹ " + ITMElenco.Nomes[piloto].ToUpper() + " ›";
            descricao.text = bloq ? "BLOQUEADO\n<size=24>Sobrevive ao modo pesadelo para desbloquear.</size>" : Descricoes[Mathf.Min(piloto, Descricoes.Length - 1)];
            for (int i = 0; i < moldurasP.Count; i++) moldurasP[i].enabled = i == piloto;
            principal.interactable = !bloq;
            geracao++;
            MostrarPiloto(piloto, bloq);
            if (som) ITMSons.Passar();
        }

        // ------------------------------------------------------------ karts
        int PaginasK { get { return Mathf.Max(1, (karts.Count + PorPaginaK - 1) / PorPaginaK); } }

        void MudarPagina(int d)
        {
            if (passo != Passo.Kart) return;
            int n = PaginasK;
            paginaK = (paginaK + d + n) % n;
            AtualizarPaginaK();
            int pos = kart % PorPaginaK;
            EscolherKart(Mathf.Min(paginaK * PorPaginaK + pos, karts.Count - 1), true);
        }

        void AtualizarPaginaK()
        {
            for (int i = 0; i < PorPaginaK; i++)
            {
                int idx = paginaK * PorPaginaK + i;
                bool existe = idx < karts.Count;
                tilesK[i].gameObject.SetActive(existe);
                if (!existe) continue;
                fotosK[i].texture = idx < miniaturas.Count ? miniaturas[idx] : null;
                fotosK[i].color = fotosK[i].texture != null ? Color.white : new Color(1, 1, 1, 0);
                marcasITM[i].gameObject.SetActive(karts[idx].skin >= 0);
                moldurasK[i].enabled = idx == kart;
            }
            textoPagina.text = (paginaK + 1) + "/" + PaginasK;
            bool varias = PaginasK > 1;
            setaEsq.gameObject.SetActive(varias);
            setaDir.gameObject.SetActive(varias);
        }

        void CarregouKart(int i)
        {
            int idx = paginaK * PorPaginaK + i;
            if (idx == kart) { Iniciar(); return; }
            EscolherKart(idx, true);
        }

        void EscolherKart(int idx, bool som)
        {
            if (karts.Count == 0) return;
            kart = Mathf.Clamp(idx, 0, karts.Count - 1);
            if (kart / PorPaginaK != paginaK) { paginaK = kart / PorPaginaK; AtualizarPaginaK(); }
            for (int i = 0; i < PorPaginaK; i++) moldurasK[i].enabled = paginaK * PorPaginaK + i == kart;
            nome.text = "‹ KART " + (kart + 1) + " / " + karts.Count + " ›";
            descricao.text = (karts[kart].skin >= 0 ? "Kart ITM" : "Kart clássico do Karting") + "\n<size=24>Piloto: " + ITMElenco.Nomes[piloto] + "</size>";
            principal.interactable = true;
            geracao++;
            StartCoroutine(MostrarKart(kart, piloto, geracao));
            if (som) ITMSons.Passar();
        }

        // ------------------------------------------------------------ teclado
        void Update()
        {
            if (avisoT > 0f)
            {
                avisoT -= Time.unscaledDeltaTime;
                var c = aviso.color; c.a = Mathf.Clamp01(avisoT * 2f); aviso.color = c;
            }

            int cols = passo == Passo.Piloto ? ColsP : ColsK;
            int atual = passo == Passo.Piloto ? piloto : kart;
            int max = passo == Passo.Piloto ? total : karts.Count;
            int novo = atual;
            if (Input.GetKeyDown(KeyCode.RightArrow) || Input.GetKeyDown(KeyCode.D)) novo = atual + 1;
            if (Input.GetKeyDown(KeyCode.LeftArrow) || Input.GetKeyDown(KeyCode.A)) novo = atual - 1;
            if (Input.GetKeyDown(KeyCode.DownArrow) || Input.GetKeyDown(KeyCode.S)) novo = atual + cols;
            if (Input.GetKeyDown(KeyCode.UpArrow) || Input.GetKeyDown(KeyCode.W)) novo = atual - cols;
            if (novo != atual && novo >= 0 && novo < max)
            {
                if (passo == Passo.Piloto) EscolherPiloto(novo, true); else EscolherKart(novo, true);
            }
            if (Input.GetKeyDown(KeyCode.Q) || Input.GetKeyDown(KeyCode.PageUp)) MudarPagina(-1);
            if (Input.GetKeyDown(KeyCode.E) || Input.GetKeyDown(KeyCode.PageDown)) MudarPagina(1);
            if (Input.GetKeyDown(KeyCode.Escape)) Voltar();
            if (EventSystem.current != null && EventSystem.current.currentSelectedGameObject != principal.gameObject)
                EventSystem.current.SetSelectedGameObject(principal.gameObject);

            // rodar sozinho (e com o rato)
            rodar += Time.deltaTime * 32f + arrasto * 0.4f;
            arrasto = 0f;
            if (suporte != null) suporte.localRotation = Quaternion.Euler(0, 200f + rodar, 0);
        }

        // ------------------------------------------------------------ estúdio 3D
        void CriarEstudio()
        {
            estudio = new GameObject("Estudio3D").transform;
            estudio.position = new Vector3(0, -500, 0);

            rt = new RenderTexture(966, 1020, 24, RenderTextureFormat.ARGB32) { antiAliasing = 4, name = "ITM_Preview" };

            var cgo = new GameObject("CameraEstudio");
            cgo.transform.SetParent(estudio, false);
            camEstudio = cgo.AddComponent<Camera>();
            camEstudio.clearFlags = CameraClearFlags.SolidColor;
            // fundo transparente (se o URP ignorar a transparência, fica da cor do painel)
            var cf = ITMUI.Laranja; cf.a = 0f;
            camEstudio.backgroundColor = cf;
            camEstudio.fieldOfView = 28f;
            camEstudio.nearClipPlane = 0.1f; camEstudio.farClipPlane = 60f;
            camEstudio.targetTexture = rt;

            var lgo = new GameObject("LuzEstudio");
            lgo.transform.SetParent(estudio, false);
            lgo.transform.localRotation = Quaternion.Euler(35, -35, 0);
            var l = lgo.AddComponent<Light>();
            l.type = LightType.Directional;
            l.intensity = 1.25f;
            l.color = new Color(1f, 0.96f, 0.9f);
            l.shadows = LightShadows.Soft;
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
            RenderSettings.ambientLight = new Color(0.66f, 0.7f, 0.82f);

            suporte = new GameObject("Suporte").transform;
            suporte.SetParent(estudio, false);

            // estúdio das miniaturas dos karts (longe do outro)
            estudioMini = new GameObject("EstudioMiniaturas").transform;
            estudioMini.position = new Vector3(0, -1000, 0);
            var mgo = new GameObject("CameraMiniaturas");
            mgo.transform.SetParent(estudioMini, false);
            camMini = mgo.AddComponent<Camera>();
            camMini.clearFlags = CameraClearFlags.SolidColor;
            camMini.backgroundColor = ITMUI.AzulCeu;
            camMini.fieldOfView = 26f;
            camMini.nearClipPlane = 0.1f; camMini.farClipPlane = 40f;
            camMini.enabled = false;
        }

        void LimparSuporte()
        {
            for (int i = suporte.childCount - 1; i >= 0; i--) Destroy(suporte.GetChild(i).gameObject);
        }

        // Põe a câmara a ver todo o objeto (a rodar) com uma margem.
        void Enquadrar(Camera cam, Transform centro, Bounds b, float alturaVista, float margem)
        {
            float raio = Mathf.Max(new Vector2(b.extents.x, b.extents.z).magnitude, b.extents.y);
            float dist = raio / Mathf.Sin(cam.fieldOfView * 0.5f * Mathf.Deg2Rad) * margem;
            Vector3 alvo = b.center;
            Vector3 dir = Quaternion.Euler(alturaVista, 0, 0) * Vector3.back;
            cam.transform.position = alvo + dir * dist;
            cam.transform.LookAt(alvo);
        }

        void MostrarPiloto(int id, bool bloq)
        {
            LimparSuporte();
            var modelo = ITMElenco.Criar(id);
            if (modelo == null) return;
            var rig = modelo.GetComponent<ITMRig>();
            if (rig != null && rig.sentado) rig.Sentar(false);
            var t = modelo.transform;
            t.SetParent(suporte, false);
            t.localPosition = Vector3.zero; t.localRotation = Quaternion.identity; t.localScale = Vector3.one;
            Bounds b = Limites(modelo);
            t.localScale = Vector3.one * (2.1f / Mathf.Max(0.01f, b.size.y));
            b = Limites(modelo);
            Vector3 c = suporte.InverseTransformPoint(b.center);
            float baseY = suporte.InverseTransformPoint(b.min).y;
            t.localPosition -= new Vector3(c.x, baseY, c.z);
            if (bloq) Silhueta(modelo);
            // enquadramento fixo para uma pessoa de pé (2.1 de altura)
            var alvo = estudio.position + new Vector3(0, 1.05f, 0);
            camEstudio.transform.position = alvo + Quaternion.Euler(6, 0, 0) * Vector3.back * 5.4f;
            camEstudio.transform.LookAt(alvo);
        }

        IEnumerator MostrarKart(int idx, int idPiloto, int g)
        {
            LimparSuporte();
            var op = karts[idx];
            if (op.prefab == null) yield break;
            var k = ITMKarts.CriarVisual(op.prefab, suporte);
            k.transform.localPosition = Vector3.zero;
            k.transform.localRotation = Quaternion.identity;
            if (op.skin >= 0) ITMKarts.AplicarSkin(k, op.skin);
            yield return null;
            yield return null; // o Animator põe o piloto original sentado (para medir o lugar)
            if (g != geracao || k == null) yield break;
            var lugar = ITMSentar.Medir(k.transform);
            ITMSentar.Sentar(lugar, idPiloto);
            if (Bloqueado(idPiloto)) Silhueta(lugar.atual);
            // centra o kart no suporte e enquadra
            var b = Limites(k);
            Vector3 c = suporte.InverseTransformPoint(b.center);
            k.transform.localPosition -= new Vector3(c.x, 0, c.z);
            b = new Bounds(suporte.position + new Vector3(0, b.extents.y, 0), b.size);
            Enquadrar(camEstudio, suporte, b, 16f, 1.12f);
        }

        // Tira uma "fotografia" de cada kart para os retângulos da grelha.
        IEnumerator FazerMiniaturas()
        {
            miniaturasFeitas = true;
            for (int i = 0; i < karts.Count; i++)
            {
                var r = new RenderTexture(344, 172, 24, RenderTextureFormat.ARGB32) { antiAliasing = 2, name = "ITM_Kart" + i };
                miniaturas.Add(r);
            }
            for (int i = 0; i < karts.Count; i++)
            {
                var op = karts[i];
                if (op.prefab == null) continue;
                var k = ITMKarts.CriarVisual(op.prefab, estudioMini);
                k.transform.localPosition = Vector3.zero;
                k.transform.localRotation = Quaternion.Euler(0, 215, 0);
                if (op.skin >= 0) ITMKarts.AplicarSkin(k, op.skin);
                var piloto0 = ITMSentar.Procurar(k.transform, "PlayerIdle");
                if (piloto0 != null) piloto0.gameObject.SetActive(false);
                var b = Limites(k);
                camMini.aspect = 2f;
                float raio = b.extents.magnitude;
                float dist = raio / Mathf.Sin(camMini.fieldOfView * 0.5f * Mathf.Deg2Rad) * 0.82f;
                camMini.transform.position = b.center + Quaternion.Euler(14, 0, 0) * Vector3.back * dist;
                camMini.transform.LookAt(b.center);
                camMini.targetTexture = miniaturas[i];
                camMini.enabled = true;
                yield return new WaitForEndOfFrame();
                camMini.enabled = false;
                DestroyImmediate(k);
                if (passo == Passo.Kart) AtualizarPaginaK();
            }
        }

        void Silhueta(GameObject go)
        {
            if (go == null) return;
            if (silhueta == null)
            {
                var sh = Shader.Find("Universal Render Pipeline/Unlit");
                if (sh == null) sh = Shader.Find("Unlit/Color");
                silhueta = new Material(sh);
                var c = new Color(0.04f, 0.04f, 0.1f);
                silhueta.color = c;
                if (silhueta.HasProperty("_BaseColor")) silhueta.SetColor("_BaseColor", c);
            }
            foreach (var r in go.GetComponentsInChildren<Renderer>())
            {
                var ms = new Material[r.sharedMaterials.Length];
                for (int i = 0; i < ms.Length; i++) ms[i] = silhueta;
                r.sharedMaterials = ms;
            }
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
            if (camEstudio != null) camEstudio.targetTexture = null;
            if (camMini != null) camMini.targetTexture = null;
            if (rt != null) rt.Release();
            foreach (var m in miniaturas) if (m != null) m.Release();
        }
    }
}
