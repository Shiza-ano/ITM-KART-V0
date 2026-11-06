using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace ITMJogo
{
    // v0.8 TESTE · GARAGEM (CTRL+SHIFT+ALT+K no menu principal). Não se corre: só se vê o kart a evoluir.
    // Ecrã ao estilo dos jogos de karts: tábua de madeira com 4 colunas de melhoria (velocidade máxima, aceleração,
    // manobra e força), o KART ITM novo numa plataforma giratória de madeira (arrasta para rodar) e o Paulo novo atrás.
    // Cada vez que uma coluna chega ao fim (10/10) o kart SOBE DE NÍVEL e muda de modelo: L1 SUCATA -> L2 REMENDOS ->
    // L3 PINTADO -> L4 TURBO -> L5 LENDA (4 melhorias). Modelos: Ferramentas/estilo_novo/kart_niveis.py.
    // O 3D tem câmara própria (longe de tudo, a 1 km abaixo) que desenha por cima do menu enquanto a garagem está aberta.
    public class ITMGaragemTeste : MonoBehaviour
    {
        public static readonly string[] NomesNivel = { "SUCATA", "REMENDOS", "PINTADO", "TURBO", "LENDA" };
        static readonly string[] Stats = { "VELOCIDADE", "ACELERAÇÃO", "MANOBRA", "FORÇA" };
        const int Segmentos = 10;
        static readonly Vector3 Origem = new Vector3(0f, -1000f, 0f);

        GameObject estudio;
        Camera cam;
        readonly List<Canvas> escondidos = new List<Canvas>();
        Transform prato, kartRaiz, paulo;
        readonly int[] valor = new int[4];
        readonly List<Image>[] barras = { new List<Image>(), new List<Image>(), new List<Image>(), new List<Image>() };
        Text tNome, tCC, tNivel, tAviso;
        readonly List<Image> estrelas = new List<Image>();
        int nivel = 1, pintura = 5;
        float rodar = 18f, ultimoToque = -10f, pulo, avisoT;
        Color ambAntes; UnityEngine.Rendering.AmbientMode modoAntes; bool fogAntes;

        public static RectTransform Abrir()
        {
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Garagem Teste", 40, out cv);
            var g = cv.gameObject.AddComponent<ITMGaragemTeste>();
            g.Montar(cv, palco);
            return (RectTransform)cv.transform;
        }

        // ------------------------------------------------------------ cena 3D
        void Montar(Canvas cv, RectTransform palco)
        {
            ambAntes = RenderSettings.ambientLight; modoAntes = RenderSettings.ambientMode; fogAntes = RenderSettings.fog;
            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Flat;
            RenderSettings.ambientLight = new Color(0.62f, 0.66f, 0.74f);
            RenderSettings.fog = false;

            estudio = new GameObject("Garagem Teste (3D)");
            estudio.transform.position = Origem;
            var t = estudio.transform;
            // chão de relva, colinas ao fundo e a plataforma giratória de madeira
            Forma(PrimitiveType.Cylinder, t, new Vector3(0, -0.05f, 0), new Vector3(40, 0.05f, 40), ITMUI.Hex("7cc44a"), 0f);
            for (int k = 0; k < 7; k++)
            {
                float a = (k - 3) * 0.32f;
                Forma(PrimitiveType.Sphere, t, new Vector3(Mathf.Sin(a) * 26f, -3f, Mathf.Cos(a) * -26f), new Vector3(14 + k % 3 * 4, 10 + k % 2 * 4, 10), ITMUI.Hex(k % 2 == 0 ? "5fae3a" : "4f9a30"), 0.04f);
            }
            prato = new GameObject("Prato").transform; prato.SetParent(t, false);
            Forma(PrimitiveType.Cylinder, prato, new Vector3(0, 0.06f, 0), new Vector3(3.4f, 0.06f, 3.4f), ITMUI.Hex("c08a52"), 0.02f);
            Forma(PrimitiveType.Cylinder, prato, new Vector3(0, 0.1f, 0), new Vector3(3.0f, 0.04f, 3.0f), ITMUI.Hex("d9a564"), 0.01f);
            for (int k = 0; k < 6; k++)   // tábuas do prato
                Forma(PrimitiveType.Cube, prato, new Vector3(0, 0.145f, -1.25f + k * 0.5f), new Vector3(2.9f - Mathf.Abs(k - 2.5f) * 0.35f, 0.012f, 0.035f), ITMUI.Hex("8a5a34"), 0f);
            kartRaiz = new GameObject("Kart").transform; kartRaiz.SetParent(prato, false);
            kartRaiz.localPosition = new Vector3(0, 0.16f, 0);
            kartRaiz.localScale = Vector3.one * 0.01f;      // modelos em cm
            // cenário de oficina (peças do Blender do mapa de teste)
            Peca(t, "arvore_toon", new Vector3(-6.5f, 0, -5f), 30f, 1.2f);
            Peca(t, "arvore_toon2", new Vector3(5.5f, 0, -6.5f), 80f, 1.1f);
            Peca(t, "pneus", new Vector3(2.6f, 0, -1.8f), 0f, 0.9f);
            Peca(t, "pneus", new Vector3(3.3f, 0, -1.2f), 40f, 0.8f);
            Peca(t, "barril", new Vector3(-2.7f, 0, -2.0f), 15f, 0.9f);
            Peca(t, "caixote", new Vector3(-3.3f, 0, -1.2f), 25f, 0.9f);
            Peca(t, "caixote", new Vector3(-3.1f, 0.9f, -1.3f), 60f, 0.7f);
            Peca(t, "vedacao", new Vector3(-1.5f, 0, -4.2f), 0f, 1f);
            Peca(t, "vedacao", new Vector3(2.7f, 0, -4.2f), 0f, 1f);
            Peca(t, "torre", new Vector3(9f, 0, -12f), -20f, 1f);
            // o Paulo novo, de pé atrás do kart, virado para a câmara
            var p = ITMElenco.Criar(0);
            ITMEstiloNovo.DepoisDeCriar(p, 0, true);
            p.transform.SetParent(t, false);
            p.transform.localPosition = new Vector3(-0.35f, 0f, -1.75f);
            p.transform.localRotation = Quaternion.Euler(0, 12f, 0);   // de frente para a câmara (que está em +z)
            p.transform.localScale = Vector3.one * 1.15f;
            paulo = p.transform;
            // luz e câmara
            var lg = new GameObject("Sol"); lg.transform.SetParent(t, false);
            lg.transform.rotation = Quaternion.Euler(48f, 150f, 0f);   // sol vindo de trás da câmara: ilumina a frente do Paulo e do kart
            var luz = lg.AddComponent<Light>(); luz.type = LightType.Directional; luz.intensity = 1.25f; luz.color = ITMUI.Hex("fff2d6"); luz.shadows = LightShadows.Soft;
            var cg = new GameObject("Camara Garagem"); cg.transform.SetParent(t, false);
            cg.transform.localPosition = new Vector3(1.3f, 2.6f, 7.4f);
            cg.transform.LookAt(t.position + new Vector3(1.8f, 0.6f, -0.3f));   // no ecrã, +x do mundo fica à esquerda: o prato aparece à direita da tábua
            cam = cg.AddComponent<Camera>();
            cam.fieldOfView = 30f; cam.nearClipPlane = 0.1f; cam.farClipPlane = 120f;
            cam.clearFlags = CameraClearFlags.SolidColor; cam.backgroundColor = ITMUI.Hex("8fd3ff");
            // v0.8b: desenha DIRETAMENTE no ecrã, por cima da câmara do menu (antes ia para uma textura com antialiasing
            // e no URP os objetos perto da câmara ficavam só com a silhueta da cor do céu)
            cam.depth = 100f;
            foreach (var c in FindObjectsOfType<Canvas>())
                if (c != cv && c.enabled && c.isRootCanvas) { c.enabled = false; escondidos.Add(c); }

            // ------------------------------------------------------------ interface
            // área invisível por trás da interface que recebe o arrastar (para rodar o kart)
            var fundo = ITMUI.Novo(cv.transform, "Arrastar"); ITMUI.Encher(fundo); fundo.SetAsFirstSibling();
            var img = fundo.gameObject.AddComponent<Image>(); img.color = new Color(0, 0, 0, 0); img.raycastTarget = true;
            var arr = fundo.gameObject.AddComponent<ITMGaragemArrastar>(); arr.garagem = this;

            // tábua de madeira com as 4 colunas
            var tabua = ITMUI.Img(palco, "Tabua", "Sprites/painel", ITMUI.Hex("d9a564"));
            ITMUI.PosC(tabua.rectTransform, 400, 520, 640, 640);
            ITMUI.Sombra(tabua, ITMUI.Hex("7a4a26"), 10f);
            var moldura = ITMUI.Img(tabua.transform, "Moldura", "Sprites/moldura", ITMUI.Hex("8a5a34"));
            ITMUI.Encher(moldura.rectTransform);
            var tit = ITMUI.Txt(tabua.transform, "T", "MELHORIAS", 44, ITMUI.Hex("5a3418"), TextAnchor.MiddleCenter);
            ITMUI.Local(tit.rectTransform, 0, 262, 560, 60);
            for (int s = 0; s < 4; s++)
            {
                int ss = s;
                float y = 160 - s * 120;
                var ic = ITMUI.Img(tabua.transform, "Ic" + s, "Sprites/circulo", ITMUI.Hex("8a5a34"));
                ITMUI.Local(ic.rectTransform, -262, y, 56, 56);
                var icT = ITMUI.Txt(ic.transform, "N", (s + 1).ToString(), 34, Color.white, TextAnchor.MiddleCenter); ITMUI.Encher(icT.rectTransform);
                var nm = ITMUI.Txt(tabua.transform, "Nome" + s, Stats[s], 34, ITMUI.Hex("3a2210"), TextAnchor.MiddleLeft);
                ITMUI.Local(nm.rectTransform, -50, y + 26, 380, 44);
                for (int k = 0; k < Segmentos; k++)
                {
                    var seg = ITMUI.Img(tabua.transform, "Seg" + s + "_" + k, "Sprites/pilula", ITMUI.Hex("6b4a2b"));
                    ITMUI.Local(seg.rectTransform, -205 + k * 34, y - 22, 26, 40);
                    barras[s].Add(seg);
                }
                var b = ITMUI.Botao(tabua.transform, "Mais" + s, "Sprites/hexagono", ITMUI.Laranja, "+", 54, ITMUI.AzulEscuro, () => Melhorar(ss));
                ITMUI.Local((RectTransform)b.transform, 240, y - 6, 96, 86);
            }
            var nota = ITMUI.Txt(tabua.transform, "Nota", "TESTE · sem custo · coluna cheia = kart melhorado", 22, ITMUI.Hex("5a3418"), TextAnchor.MiddleCenter);
            ITMUI.Local(nota.rectTransform, 0, -280, 600, 34);

            // placa do nome e da cilindrada (em cima)
            var placa = ITMUI.Img(palco, "Placa", "Sprites/pilula", ITMUI.Hex("2a2c33"));
            ITMUI.PosC(placa.rectTransform, 1180, 70, 560, 110);
            tNome = ITMUI.Txt(placa.transform, "Nome", "", 34, Color.white, TextAnchor.MiddleCenter); ITMUI.Local(tNome.rectTransform, 0, 22, 520, 44);
            tCC = ITMUI.Txt(placa.transform, "CC", "", 46, ITMUI.Amarelo, TextAnchor.MiddleCenter); ITMUI.Local(tCC.rectTransform, 0, -22, 520, 56);
            for (int k = 0; k < 5; k++)
            {
                var e = ITMUI.Img(palco, "Nivel" + k, "Sprites/circulo", ITMUI.Hex("3a3d44"));
                ITMUI.PosC(e.rectTransform, 1060 + k * 60, 160, 44, 44);
                estrelas.Add(e);
            }
            tNivel = ITMUI.Txt(palco, "TNivel", "", 30, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(tNivel.rectTransform, 1180, 210, 600, 44);
            ITMUI.Contorno(tNivel, ITMUI.AzulEscuro, 2f);
            tAviso = ITMUI.Txt(palco, "Aviso", "", 72, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(tAviso.rectTransform, 1180, 760, 1100, 120);
            ITMUI.Contorno(tAviso, ITMUI.AzulEscuro, 4f);
            var dica = ITMUI.Txt(palco, "Dica", "arrasta para rodar o kart", 26, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(dica.rectTransform, 1180, 905, 700, 40); ITMUI.Contorno(dica, ITMUI.AzulEscuro, 2f);

            // botões de baixo: voltar, cor, repor
            var raiz = cv.gameObject;
            var voltar = ITMUI.Botao(palco, "Voltar", "Sprites/hexagono", ITMUI.Laranja, "VOLTAR", 34, ITMUI.AzulEscuro, () => Destroy(raiz));
            ITMUI.PosC((RectTransform)voltar.transform, 190, 990, 300, 100);
            var corB = ITMUI.Botao(palco, "Cor", "Sprites/hexagono", ITMUI.Azul, "COR", 34, Color.white, () => { pintura = (pintura + 1) % ITMEstiloNovo.Pinturas.Length; PorKart(false); });
            ITMUI.PosC((RectTransform)corB.transform, 960, 990, 240, 100);
            var repor = ITMUI.Botao(palco, "Repor", "Sprites/hexagono", ITMUI.Azul, "REPOR", 34, Color.white, Repor);
            ITMUI.PosC((RectTransform)repor.transform, 1730, 990, 260, 100);
            if (EventSystem.current != null) EventSystem.current.SetSelectedGameObject(null);

            PorKart(false);
            AtualizarUI();
        }

        static GameObject Forma(PrimitiveType tipo, Transform pai, Vector3 pos, Vector3 esc, Color cor, float contorno)
        {
            var g = GameObject.CreatePrimitive(tipo);
            var c = g.GetComponent<Collider>(); if (c != null) Destroy(c);
            g.transform.SetParent(pai, false); g.transform.localPosition = pos; g.transform.localScale = esc;
            g.GetComponent<Renderer>().sharedMaterial = ITMEstiloNovo.Toon(cor, null, 0f, contorno, 0.05f);
            return g;
        }

        static void Peca(Transform pai, string nome, Vector3 pos, float yaw, float esc)
        {
            var g = new GameObject("Peca_" + nome);
            g.transform.SetParent(pai, false); g.transform.localPosition = pos; g.transform.localRotation = Quaternion.Euler(0, yaw, 0);
            g.transform.localScale = Vector3.one * esc;
            var mt = g.AddComponent<ITMMalhaTeste>(); mt.nome = nome;   // carrega no Awake
        }

        // ------------------------------------------------------------ kart do nível atual
        void PorKart(bool festa)
        {
            for (int i = kartRaiz.childCount - 1; i >= 0; i--) Destroy(kartRaiz.GetChild(i).gameObject);
            var cor = ITMEstiloNovo.CoresKart(pintura);
            if (nivel == 5)
            {
                // LENDA: jantes douradas da cor de detalhe
                var baseCor = cor; var det = ITMUI.Hex(ITMEstiloNovo.Pinturas[pintura][1]);
                cor = n => n == "jante" ? ITMEstiloNovo.Toon(det, null, 0f, 0.008f, 0.9f) : baseCor(n);
            }
            ITMEstiloNovo.Por(kartRaiz, "kart_L" + nivel, cor, 0);
            string roda = nivel == 1 ? "velha" : nivel == 2 ? "media" : "gorda";
            // pivôs das rodas (cm): frente z 58,6 · trás z -68,1
            foreach (var r in new[] { new Vector4(40.4f, 13.35f, 58.6f, 1), new Vector4(40.35f, 15.9f, -68.1f, 0) })
                foreach (float s in new[] { 1f, -1f })
                {
                    var go = ITMEstiloNovo.Por(kartRaiz, "roda_" + roda + "_" + (r.w > 0 ? "f" : "t"), cor, 0);
                    if (go == null) continue;
                    go.transform.localPosition = new Vector3(s * r.x, r.y, r.z);
                    if (s < 0) go.transform.localScale = new Vector3(-1, 1, 1);
                }
            if (festa) { pulo = 1f; Confetis(); }
        }

        void Melhorar(int s)
        {
            if (valor[s] >= Segmentos) { ITMSons.Erro(); return; }
            valor[s]++;
            var seg = barras[s][valor[s] - 1];
            seg.rectTransform.localScale = Vector3.one * 1.5f;
            if (valor[s] == Segmentos && nivel < 5)
            {
                nivel++;
                ITMSons.Fanfarra();
                PorKart(true);
                Aviso("KART MELHORADO!\n<size=44>NÍVEL " + nivel + " · " + NomesNivel[nivel - 1] + "</size>");
            }
            AtualizarUI();
        }

        void Repor()
        {
            for (int s = 0; s < 4; s++) valor[s] = 0;
            nivel = 1; PorKart(false); AtualizarUI();
        }

        void AtualizarUI()
        {
            int total = 0;
            for (int s = 0; s < 4; s++)
            {
                total += valor[s];
                for (int k = 0; k < Segmentos; k++)
                    barras[s][k].color = k < valor[s] ? (valor[s] == Segmentos ? ITMUI.Hex("ffd23f") : ITMUI.Hex("ffe680")) : ITMUI.Hex("6b4a2b");
            }
            tNome.text = "KART ITM  L" + nivel;
            tCC.text = (100 + total * 20) + " cc";
            tNivel.text = "NÍVEL " + nivel + " · " + NomesNivel[nivel - 1];
            for (int k = 0; k < estrelas.Count; k++) estrelas[k].color = k < nivel ? ITMUI.Amarelo : ITMUI.Hex("3a3d44");
        }

        void Aviso(string txt) { tAviso.text = txt; avisoT = 2.6f; tAviso.rectTransform.localScale = Vector3.one * 0.3f; }

        // ------------------------------------------------------------ confetis 3D (cubinhos coloridos)
        readonly List<Transform> conf = new List<Transform>();
        readonly List<Vector3> confV = new List<Vector3>();
        void Confetis()
        {
            Color[] cs = { ITMUI.Amarelo, ITMUI.Laranja, ITMUI.AzulTurbo, ITMUI.Vermelho, ITMUI.Hex("7cc44a"), Color.white };
            for (int i = 0; i < 70; i++)
            {
                var g = Forma(PrimitiveType.Cube, estudio.transform, new Vector3(Random.Range(-0.8f, 0.8f), 1.2f, Random.Range(-0.8f, 0.8f)), new Vector3(0.07f, 0.012f, 0.05f), cs[i % cs.Length], 0f);
                g.transform.rotation = Random.rotation;
                conf.Add(g.transform);
                confV.Add(new Vector3(Random.Range(-1.2f, 1.2f), Random.Range(2.5f, 4.2f), Random.Range(-1.2f, 0.6f)));
            }
        }

        // ------------------------------------------------------------ rodar e animar
        public void Arrastar(float dx) { ultimoToque = Time.unscaledTime; prato.Rotate(0f, -dx * 0.35f, 0f, Space.Self); }

        void Update()
        {
            if (prato == null) return;
            float dt = Time.unscaledDeltaTime;
            if (Time.unscaledTime - ultimoToque > 2f) prato.Rotate(0f, rodar * dt, 0f, Space.Self);
            // salto do kart quando sobe de nível
            if (pulo > 0f)
            {
                pulo = Mathf.Max(0f, pulo - dt * 1.4f);
                float k = Mathf.Sin((1f - pulo) * Mathf.PI);
                kartRaiz.localPosition = new Vector3(0, 0.16f + k * 0.35f, 0);
                kartRaiz.localScale = Vector3.one * 0.01f * (1f + Mathf.Sin((1f - pulo) * Mathf.PI * 3f) * 0.08f * pulo);
            }
            // o Paulo respira e salta de alegria nas melhorias
            if (paulo != null)
                paulo.localPosition = new Vector3(-0.35f, Mathf.Abs(Mathf.Sin(Time.unscaledTime * 2.2f)) * 0.02f + (pulo > 0f ? Mathf.Sin((1f - pulo) * Mathf.PI * 2f) * 0.18f * pulo : 0f), -1.75f);
            for (int i = conf.Count - 1; i >= 0; i--)
            {
                var v = confV[i]; v.y = Mathf.Max(v.y - 7f * dt, -1.2f); v.x *= 1f - dt * 0.8f; v.z *= 1f - dt * 0.8f; confV[i] = v;   // caem devagar, como papelinhos
                conf[i].position += v * dt; conf[i].Rotate(300f * dt, 200f * dt, 0f);
                if (conf[i].position.y < Origem.y + 0.02f) { Destroy(conf[i].gameObject); conf.RemoveAt(i); confV.RemoveAt(i); }
            }
            // barras a voltar ao tamanho e o aviso a crescer/desaparecer
            for (int s = 0; s < 4; s++) foreach (var b in barras[s]) b.rectTransform.localScale = Vector3.Lerp(b.rectTransform.localScale, Vector3.one, dt * 10f);
            if (avisoT > 0f)
            {
                avisoT -= dt;
                tAviso.rectTransform.localScale = Vector3.Lerp(tAviso.rectTransform.localScale, Vector3.one, dt * 9f);
                if (avisoT <= 0f) tAviso.text = "";
            }
        }

        void OnDestroy()
        {
            if (estudio != null) Destroy(estudio);
            foreach (var c in escondidos) if (c != null) c.enabled = true;
            RenderSettings.ambientLight = ambAntes; RenderSettings.ambientMode = modoAntes; RenderSettings.fog = fogAntes;
        }
    }

    // recebe o arrastar no fundo 3D e passa à garagem
    public class ITMGaragemArrastar : MonoBehaviour, IDragHandler
    {
        public ITMGaragemTeste garagem;
        public void OnDrag(PointerEventData e) { if (garagem != null) garagem.Arrastar(e.delta.x); }
    }
}
