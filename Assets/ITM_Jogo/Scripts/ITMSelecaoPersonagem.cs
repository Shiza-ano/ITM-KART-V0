using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

namespace ITMJogo
{
    // Ecrã de escolha do piloto (desenho do Canva):
    // painel do NOME, painel grande com a personagem em 3D, grelha 3x4 com as fotos,
    // setas para mudar de página e o botão INICIAR PARTIDA.
    public class ITMSelecaoPersonagem : MonoBehaviour
    {
        public const string Cena = "ITM_SelecaoPersonagem";
        [Tooltip("Pista que começa depois de escolher o piloto")]
        public string pista = "ITM_Favela";

        const int PorPagina = 12;
        static readonly float[] ColX = { 669, 1068, 1467 };
        const float TileW = 343;
        static readonly float[] RowY = { 38, 246, 455, 663 };
        const float TileH = 171;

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
            "Cabelo ao vento, pé no acelerador.",
            "Casaco de cabedal e zero medo das curvas.",
            "Um kaiju de lava. Ninguém o ultrapassa.",
            "Literalmente um PNG. Ainda tem o fundo transparente.",
        };

        // Personagens que só se desbloqueiam no modo pesadelo (chave no PlayerPrefs)
        public static bool Bloqueado(int id)
        {
            if (id == 3) return PlayerPrefs.GetInt("ITM_PauloAnimatronic", 0) == 0;
            if (id == 4) return PlayerPrefs.GetInt("ITM_GoldenPaulo", 0) == 0;
            return false;
        }

        int total, pagina, selecionado;
        Text nome, descricao, textoPagina, aviso;
        float avisoT;
        Button iniciar, setaEsq, setaDir;
        readonly List<Button> tiles = new List<Button>();
        readonly List<Image> fotos = new List<Image>();
        readonly List<Image> cadeados = new List<Image>();
        readonly List<Text> nomesTile = new List<Text>();
        readonly List<Image> molduras = new List<Image>();

        // estúdio 3D para a pré-visualização
        Transform estudio, suporte;
        GameObject modelo;
        Camera camEstudio;
        RenderTexture rt;
        Material silhueta;
        float rodar, arrasto;
        bool aArrastar;
        Vector3 ultimoRato;

        void Start()
        {
            Time.timeScale = 1f;
            total = ITMElenco.Total;
            selecionado = Mathf.Clamp(PlayerPrefs.GetInt("ITM_Piloto", 0), 0, total - 1);
            if (Bloqueado(selecionado)) selecionado = 0;
            pagina = selecionado / PorPagina;

            CriarEstudio();

            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Selecao", 0, out cv);
            ITMUI.Fundo(cv.transform, "Fundos/fundo_selecao", Color.white);

            // painel do nome
            var pn = ITMUI.Img(palco, "PainelNome", "Sprites/painel", ITMUI.Laranja);
            ITMUI.Pos(pn.rectTransform, 75, 38, 578, 138);
            pn.pixelsPerUnitMultiplier = 1.4f;
            nome = ITMUI.Txt(pn.transform, "Nome", "", 40, ITMUI.Azul, TextAnchor.MiddleCenter);
            ITMUI.Encher(nome.rectTransform);
            nome.resizeTextMaxSize = 40; nome.resizeTextMinSize = 20; nome.resizeTextForBestFit = true;
            nome.horizontalOverflow = HorizontalWrapMode.Wrap;
            ((RectTransform)nome.transform).offsetMin = new Vector2(24, 8); ((RectTransform)nome.transform).offsetMax = new Vector2(-24, -8);

            // painel grande com a pré-visualização
            var pg = ITMUI.Img(palco, "PainelPersonagem", "Sprites/painel", ITMUI.Laranja);
            ITMUI.Pos(pg.rectTransform, 75, 180, 578, 835);
            pg.pixelsPerUnitMultiplier = 1.2f;
            var vista = ITMUI.Novo(palco, "Vista3D");
            ITMUI.Pos(vista, 110, 210, 541, 662);
            var raw = vista.gameObject.AddComponent<RawImage>();
            raw.texture = rt;
            raw.raycastTarget = true;
            vista.gameObject.AddComponent<ITMArrastar>().aoArrastar = d => { arrasto += d; };

            descricao = ITMUI.Txt(palco, "Descricao", "", 28, ITMUI.Azul, TextAnchor.MiddleCenter);
            ITMUI.Pos(descricao.rectTransform, 105, 675, 548, 820);
            descricao.lineSpacing = 1.05f;

            // grelha de fotos 3x4
            for (int i = 0; i < PorPagina; i++)
            {
                int k = i;
                float x = ColX[i % 3], y = RowY[i / 3];
                var b = ITMUI.Botao(palco, "Tile" + i, null, Color.white, null, 0, Color.white, () => CarregouTile(k));
                ITMUI.Pos((RectTransform)b.transform, x, y, x + TileW, y + TileH);
                var fundoTile = b.GetComponent<Image>();
                fundoTile.color = ITMUI.AzulCeu;
                var foto = ITMUI.Img(b.transform, "Foto", null, Color.white);
                ITMUI.Encher(foto.rectTransform);
                foto.preserveAspect = false;
                var barra = ITMUI.Img(b.transform, "Barra", null, new Color(0.09f, 0.1f, 0.34f, 0.78f));
                var br = barra.rectTransform;
                br.anchorMin = new Vector2(0, 0); br.anchorMax = new Vector2(1, 0); br.pivot = new Vector2(0.5f, 0);
                br.sizeDelta = new Vector2(0, 38); br.anchoredPosition = Vector2.zero;
                var tn = ITMUI.Txt(barra.transform, "Nome", "", 22, Color.white, TextAnchor.MiddleCenter);
                ITMUI.Encher(tn.rectTransform);
                var cad = ITMUI.Img(b.transform, "Cadeado", "Sprites/icone_cadeado", Color.white);
                ITMUI.Local(cad.rectTransform, 0, 14, 74, 74);
                cad.preserveAspect = true;
                ITMUI.Sombra(cad, new Color(0, 0, 0, 0.6f), 3);
                var mold = ITMUI.Img(b.transform, "Moldura", "Sprites/moldura", ITMUI.Amarelo);
                ITMUI.Encher(mold.rectTransform);
                mold.rectTransform.offsetMin = new Vector2(-8, -8); mold.rectTransform.offsetMax = new Vector2(8, 8);
                mold.pixelsPerUnitMultiplier = 1.2f;
                tiles.Add(b); fotos.Add(foto); nomesTile.Add(tn); cadeados.Add(cad); molduras.Add(mold);
            }

            // setas de página
            setaEsq = Seta(palco, "SetaEsq", "Sprites/seta_esq", 1153, () => MudarPagina(-1));
            setaDir = Seta(palco, "SetaDir", "Sprites/seta_dir", 1326, () => MudarPagina(1));
            textoPagina = ITMUI.Txt(palco, "Pagina", "", 26, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(textoPagina.rectTransform, 1239.5f, 993, 80, 40);
            ITMUI.Sombra(textoPagina, ITMUI.AzulEscuro, 2);

            // botão iniciar
            iniciar = ITMUI.Botao(palco, "Iniciar", "Sprites/hexagono", ITMUI.Laranja, "INICIAR\nPARTIDA", 36, ITMUI.Azul, Iniciar);
            ITMUI.Pos((RectTransform)iniciar.transform, 75, 920, 568, 1025);
            iniciar.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 105f;
            var navI = iniciar.navigation; navI.mode = Navigation.Mode.None; iniciar.navigation = navI;

            // voltar ao menu
            var voltar = ITMUI.Botao(palco, "Voltar", "Sprites/pilula", ITMUI.Azul, null, 0, Color.white, Voltar);
            ITMUI.PosC((RectTransform)voltar.transform, 660, 972, 110, 70);
            voltar.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 70f;
            var iv = ITMUI.Img(voltar.transform, "Icone", "Sprites/icone_voltar", ITMUI.Laranja);
            ITMUI.Local(iv.rectTransform, 0, 0, 44, 44); iv.preserveAspect = true;

            var logo = ITMUI.Img(palco, "Logo", "logo_itm_kart", Color.white);
            ITMUI.Pos(logo.rectTransform, 1680, 940, 1900, 1050);
            logo.preserveAspect = true;

            aviso = ITMUI.Txt(palco, "Aviso", "", 34, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(aviso.rectTransform, 1239, 900, 1100, 60);
            ITMUI.Contorno(aviso, ITMUI.AzulEscuro, 3);

            AtualizarPagina();
            Escolher(selecionado, false);
            EventSystem.current.SetSelectedGameObject(iniciar.gameObject);
        }

        Button Seta(Transform palco, string n, string spr, float cx, System.Action a)
        {
            var b = ITMUI.Botao(palco, n, "Sprites/circulo", ITMUI.Azul, null, 0, Color.white, a);
            ITMUI.PosC((RectTransform)b.transform, cx, 993, 104, 104);
            var ic = ITMUI.Img(b.transform, "Seta", spr, ITMUI.Hex("5A63D8"));
            ITMUI.Local(ic.rectTransform, 0, 0, 62, 62);
            ic.preserveAspect = true;
            return b;
        }

        // ------------------------------------------------------------ lógica
        int Paginas { get { return (total + PorPagina - 1) / PorPagina; } }

        void MudarPagina(int d)
        {
            int n = Paginas;
            pagina = (pagina + d + n) % n;
            AtualizarPagina();
            // mantém a mesma posição na grelha, se existir
            int pos = selecionado % PorPagina;
            int id = Mathf.Min(pagina * PorPagina + pos, total - 1);
            Escolher(id, false);
        }

        void AtualizarPagina()
        {
            for (int i = 0; i < PorPagina; i++)
            {
                int id = pagina * PorPagina + i;
                bool existe = id < total;
                tiles[i].gameObject.SetActive(existe);
                if (!existe) continue;
                fotos[i].sprite = ITMUI.Spr("Retratos/" + id.ToString("00") + "_" + ITMElenco.Ficheiros[id]);
                bool bloq = Bloqueado(id);
                fotos[i].color = bloq ? new Color(0.05f, 0.05f, 0.12f, 1f) : Color.white;
                cadeados[i].gameObject.SetActive(bloq);
                nomesTile[i].text = bloq ? "???" : ITMElenco.Nomes[id].ToUpper();
            }
            textoPagina.text = (pagina + 1) + "/" + Paginas;
            bool varias = Paginas > 1;
            setaEsq.gameObject.SetActive(varias);
            setaDir.gameObject.SetActive(varias);
        }

        void CarregouTile(int i)
        {
            int id = pagina * PorPagina + i;
            if (id == selecionado) { Iniciar(); return; } // segundo clique na mesma = começar
            Escolher(id, true);
        }

        void Escolher(int id, bool som)
        {
            selecionado = Mathf.Clamp(id, 0, total - 1);
            if (selecionado / PorPagina != pagina) { pagina = selecionado / PorPagina; AtualizarPagina(); }
            bool bloq = Bloqueado(selecionado);
            nome.text = bloq ? "‹ ??? ›" : "‹ " + ITMElenco.Nomes[selecionado].ToUpper() + " ›";
            descricao.text = bloq ? "BLOQUEADO\n<size=22>Sobrevive ao modo pesadelo para desbloquear.</size>" : Descricoes[Mathf.Min(selecionado, Descricoes.Length - 1)];
            for (int i = 0; i < PorPagina; i++)
            {
                bool s = pagina * PorPagina + i == selecionado;
                molduras[i].enabled = s;
            }
            iniciar.interactable = !bloq;
            MostrarModelo(selecionado, bloq);
            if (som) ITMSons.Passar();
        }

        void Iniciar()
        {
            if (Bloqueado(selecionado)) { Avisar("ESTE PILOTO ESTÁ BLOQUEADO!"); return; }
            PlayerPrefs.SetInt("ITM_Piloto", selecionado);
            PlayerPrefs.Save();
            ITMCarregamento.Ir(pista);
        }

        void Voltar() { SceneManager.LoadScene(ITMMenuPrincipal.Cena); }

        void Avisar(string t) { aviso.text = t; avisoT = 2f; }

        void Update()
        {
            if (avisoT > 0f)
            {
                avisoT -= Time.unscaledDeltaTime;
                var c = aviso.color; c.a = Mathf.Clamp01(avisoT * 2f); aviso.color = c;
            }

            // teclado: setas mexem na grelha, Enter começa, Esc volta, Q/E mudam de página
            int col = (selecionado % PorPagina) % 3, lin = (selecionado % PorPagina) / 3;
            int novo = -1;
            if (Input.GetKeyDown(KeyCode.RightArrow) || Input.GetKeyDown(KeyCode.D)) novo = col < 2 ? selecionado + 1 : -2;
            if (Input.GetKeyDown(KeyCode.LeftArrow) || Input.GetKeyDown(KeyCode.A)) novo = col > 0 ? selecionado - 1 : -3;
            if (Input.GetKeyDown(KeyCode.DownArrow) || Input.GetKeyDown(KeyCode.S)) novo = lin < 3 ? selecionado + 3 : selecionado;
            if (Input.GetKeyDown(KeyCode.UpArrow) || Input.GetKeyDown(KeyCode.W)) novo = lin > 0 ? selecionado - 3 : selecionado;
            if (novo == -2) { MudarPagina(1); novo = -1; }
            else if (novo == -3) { MudarPagina(-1); novo = -1; }
            if (novo >= 0 && novo < total && novo != selecionado) Escolher(novo, true);
            if (Input.GetKeyDown(KeyCode.Q) || Input.GetKeyDown(KeyCode.PageUp)) MudarPagina(-1);
            if (Input.GetKeyDown(KeyCode.E) || Input.GetKeyDown(KeyCode.PageDown)) MudarPagina(1);
            if (Input.GetKeyDown(KeyCode.Escape)) Voltar();
            // o EventSystem não deve "roubar" as setas
            if (EventSystem.current != null && EventSystem.current.currentSelectedGameObject != iniciar.gameObject)
                EventSystem.current.SetSelectedGameObject(iniciar.gameObject);

            // rodar a personagem (sozinha ou a arrastar com o rato)
            rodar += Time.deltaTime * 30f + arrasto * 0.4f;
            arrasto = 0f;
            if (suporte != null) suporte.localRotation = Quaternion.Euler(0, 180f + rodar, 0);
        }

        // ------------------------------------------------------------ estúdio 3D
        void CriarEstudio()
        {
            estudio = new GameObject("Estudio3D").transform;
            estudio.position = new Vector3(0, -500, 0);

            rt = new RenderTexture(862, 904, 24, RenderTextureFormat.ARGB32);
            rt.antiAliasing = 4;
            rt.name = "ITM_Preview";

            var cgo = new GameObject("CameraEstudio");
            cgo.transform.SetParent(estudio, false);
            cgo.transform.localPosition = new Vector3(0, 1.25f, -4.6f);
            cgo.transform.LookAt(estudio.position + new Vector3(0, 1.0f, 0));
            camEstudio = cgo.AddComponent<Camera>();
            camEstudio.clearFlags = CameraClearFlags.SolidColor;
            camEstudio.backgroundColor = ITMUI.AzulCeu;
            camEstudio.fieldOfView = 30f;
            camEstudio.nearClipPlane = 0.1f; camEstudio.farClipPlane = 60f;
            camEstudio.targetTexture = rt;

            // luz própria
            var lgo = new GameObject("LuzEstudio");
            lgo.transform.SetParent(estudio, false);
            lgo.transform.localRotation = Quaternion.Euler(35, -35, 0);
            var l = lgo.AddComponent<Light>();
            l.type = LightType.Directional;
            l.intensity = 1.2f;
            l.color = new Color(1f, 0.96f, 0.9f);
            l.shadows = LightShadows.Soft;
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
            RenderSettings.ambientLight = new Color(0.62f, 0.68f, 0.8f);

            // relva + colinas como no desenho
            var chao = GameObject.CreatePrimitive(PrimitiveType.Cylinder);
            chao.name = "Relva";
            Destroy(chao.GetComponent<Collider>());
            chao.transform.SetParent(estudio, false);
            chao.transform.localScale = new Vector3(5.5f, 0.05f, 5.5f);
            chao.transform.localPosition = new Vector3(0, -0.05f, 0);
            chao.GetComponent<Renderer>().sharedMaterial = Mat(ITMUI.Hex("7DA61F"));
            for (int i = 0; i < 3; i++)
            {
                var col = GameObject.CreatePrimitive(PrimitiveType.Sphere);
                Destroy(col.GetComponent<Collider>());
                col.transform.SetParent(estudio, false);
                col.transform.localScale = new Vector3(9f + i * 3, 3f + i, 4f);
                col.transform.localPosition = new Vector3(-5f + i * 5.5f, -1.2f, 9f + i * 2.5f);
                col.GetComponent<Renderer>().sharedMaterial = Mat(i == 1 ? ITMUI.Hex("A9C94A") : ITMUI.Hex("8DB532"));
            }

            suporte = new GameObject("Suporte").transform;
            suporte.SetParent(estudio, false);
        }

        static Material Mat(Color c)
        {
            var sh = Shader.Find("Universal Render Pipeline/Lit");
            if (sh == null) sh = Shader.Find("Standard");
            var m = new Material(sh);
            m.color = c;
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", c);
            if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", 0.1f);
            return m;
        }

        void MostrarModelo(int id, bool bloq)
        {
            if (modelo != null) Destroy(modelo);
            modelo = ITMElenco.Criar(id);
            if (modelo == null) return;
            var rig = modelo.GetComponent<ITMRig>();
            if (rig != null && rig.sentado) rig.Sentar(false);

            var t = modelo.transform;
            t.SetParent(suporte, false);
            t.localPosition = Vector3.zero;
            t.localRotation = Quaternion.identity;
            t.localScale = Vector3.one;

            // normaliza: ~2.1 de altura, pés no chão, centrado
            Bounds b = Limites(modelo);
            float s = 2.1f / Mathf.Max(0.01f, b.size.y);
            t.localScale = Vector3.one * s;
            b = Limites(modelo);
            Vector3 c = suporte.InverseTransformPoint(b.center);
            float baseY = suporte.InverseTransformPoint(b.min).y;
            t.localPosition -= new Vector3(c.x, baseY, c.z);

            if (bloq)
            {
                if (silhueta == null)
                {
                    var sh = Shader.Find("Universal Render Pipeline/Unlit");
                    if (sh == null) sh = Shader.Find("Unlit/Color");
                    silhueta = new Material(sh);
                    silhueta.color = new Color(0.04f, 0.04f, 0.1f);
                    if (silhueta.HasProperty("_BaseColor")) silhueta.SetColor("_BaseColor", new Color(0.04f, 0.04f, 0.1f));
                }
                foreach (var r in modelo.GetComponentsInChildren<Renderer>())
                {
                    var ms = new Material[r.sharedMaterials.Length];
                    for (int i = 0; i < ms.Length; i++) ms[i] = silhueta;
                    r.sharedMaterials = ms;
                }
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
            if (rt != null) rt.Release();
        }
    }
}
