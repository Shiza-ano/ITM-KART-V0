using System.Collections.Generic;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace ITMJogo
{
    // Peças para montar a interface por código (menus do ITM Kart).
    // Todas as imagens estão em Assets/ITM_Jogo/Resources/ITM_UI.
    // As coordenadas usam o "palco" de 1920x1080 dos desenhos do Canva (x, y a partir do canto superior esquerdo).
    public static class ITMUI
    {
        // REMAKE (18/12/2026) PALETA "RETA" (interface nova): azul-noite de asfalto, menta de bandeira verde (ação principal),
        // coral de sinal (destaques e avisos), amarelo de faixa (seleção). Os NOMES ficam (há ~430 usos no jogo); as cores mudam.
        public static readonly Color Laranja = Hex("FFC23D");       // 21/12: AMARELO ITM — botões principais e acento (texto escuro por cima)
        public static readonly Color LaranjaClaro = Hex("FFE08A");
        public static readonly Color LaranjaSombra = Hex("0A1430"); // sombra dura dos botões (azul-noite)
        public static readonly Color Azul = Hex("2563EB");          // 21/12: AZUL principal (botões secundários, faixas)
        public static readonly Color AzulEscuro = Hex("0A1430");    // Noite: texto dos botões, contornos
        public static readonly Color AzulTurbo = Hex("FF8A2B");     // 21/12: LARANJA de apoio (destaques)
        public static readonly Color AzulCeu = Hex("BFD3FF");       // texto secundário
        public static readonly Color Amarelo = Hex("FFD84A");       // seleção, números e avisos
        public static readonly Color Vermelho = Hex("FF4D5E");      // bloqueado / alertas
        public static readonly Color Branco = Hex("F2F3FF");
        public static readonly Color Painel = Hex("12224F");        // REMAKE: fundo dos painéis
        public static readonly Color Linha = Hex("2F4C8F");         // REMAKE: contornos finos e separadores

        public static Color Hex(string h)
        {
            Color c;
            return ColorUtility.TryParseHtmlString("#" + h, out c) ? c : Color.magenta;
        }

        // ------------------------------------------------------------ recursos
        // REMAKE: duas letras — BARLOW CONDENSED (texto, estreita e legível) e BUNGEE (títulos grandes, letreiro de estrada)
        static Font fonte, fonteTitulo;
        public static Font Fonte
        {
            get
            {
                if (fonte == null) fonte = Resources.Load<Font>("ITM_Fonte/BarlowCondensed-Bold");
                if (fonte == null) fonte = Resources.Load<Font>("ITM_Fonte/LilitaOne-Regular");
                if (fonte == null) fonte = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
                return fonte;
            }
        }
        public static Font FonteTitulo
        {
            get
            {
                if (fonteTitulo == null) fonteTitulo = Resources.Load<Font>("ITM_Fonte/Bungee");
                return fonteTitulo != null ? fonteTitulo : Fonte;
            }
        }
        public const int TamanhoTitulo = 50;   // a partir deste tamanho o texto usa a letra dos títulos

        // bordas para esticar sem deformar (esquerda, baixo, direita, cima) em píxeis
        public static Vector4 Borda(string nome)
        {
            switch (nome)
            {
                case "hexagono": return new Vector4(64, 0, 64, 0);
                case "pilula": return new Vector4(64, 0, 64, 0);
                case "painel": return new Vector4(48, 48, 48, 48);
                case "moldura": return new Vector4(48, 48, 48, 48);
            }
            return Vector4.zero;
        }

        static readonly Dictionary<string, Sprite> cache = new Dictionary<string, Sprite>();

        // caminho dentro de Resources/ITM_UI, sem extensão. Ex.: "Sprites/hexagono"
        public static Sprite Spr(string caminho)
        {
            Sprite s;
            if (cache.TryGetValue(caminho, out s) && s != null) return s;
            // 21/12: as caras das personagens novas (34–90) só existem em Cabecas/Normal (eram quadrados brancos na barra A-B)
            if (caminho.StartsWith("Caras/") && Resources.Load<Texture2D>("ITM_UI/Cabecas/Normal/" + caminho.Substring(6)) != null)   // 22/12: sempre a cara do modelo novo
            {
                s = Spr("Cabecas/Normal/" + caminho.Substring(6));
                if (s != null) { cache[caminho] = s; return s; }
            }
            string nome = caminho.Substring(caminho.LastIndexOf('/') + 1);
            Vector4 b = Borda(nome);
            s = Resources.Load<Sprite>("ITM_UI/" + caminho);
            if (s == null || (b != Vector4.zero && s.border == Vector4.zero))
            {
                // a textura não foi importada como Sprite: cria-se aqui
                var t = Resources.Load<Texture2D>("ITM_UI/" + caminho);
                if (t != null) s = Sprite.Create(t, new Rect(0, 0, t.width, t.height), new Vector2(0.5f, 0.5f), 100f, 0, SpriteMeshType.FullRect, b);
            }
            if (s == null) Debug.LogWarning("ITM: falta a imagem ITM_UI/" + caminho);
            cache[caminho] = s;
            return s;
        }

        // ------------------------------------------------------------ estrutura
        // Canvas que escala a partir de 1920x1080 e devolve o "palco" (1920x1080 sempre visível e centrado).
        public static RectTransform NovoCanvas(string nome, int ordem, out Canvas canvas)
        {
            var go = new GameObject(nome, typeof(RectTransform));
            canvas = go.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = ordem;
            var cs = go.AddComponent<CanvasScaler>();
            cs.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            cs.referenceResolution = new Vector2(1920, 1080);
            cs.screenMatchMode = CanvasScaler.ScreenMatchMode.Expand;
            go.AddComponent<GraphicRaycaster>();
            GarantirEventSystem();

            var palco = Novo(go.transform, "Palco");
            palco.anchorMin = palco.anchorMax = new Vector2(0.5f, 0.5f);
            palco.pivot = new Vector2(0.5f, 0.5f);
            palco.sizeDelta = new Vector2(1920, 1080);
            palco.anchoredPosition = Vector2.zero;
            return palco;
        }

        public static void GarantirEventSystem()
        {
            if (Object.FindFirstObjectByType<EventSystem>() != null) return;
            var es = new GameObject("EventSystem");
            es.AddComponent<EventSystem>();
            es.AddComponent<StandaloneInputModule>();
        }

        public static RectTransform Novo(Transform pai, string nome)
        {
            var go = new GameObject(nome, typeof(RectTransform));
            go.layer = 5; // UI
            var r = (RectTransform)go.transform;
            r.SetParent(pai, false);
            return r;
        }

        // Ocupa todo o pai.
        public static RectTransform Encher(RectTransform r)
        {
            r.anchorMin = Vector2.zero; r.anchorMax = Vector2.one;
            r.offsetMin = r.offsetMax = Vector2.zero;
            r.pivot = new Vector2(0.5f, 0.5f);
            return r;
        }

        // Retângulo do palco: (x0,y0) canto superior esquerdo, (x1,y1) canto inferior direito, em píxeis do desenho.
        public static RectTransform Pos(RectTransform r, float x0, float y0, float x1, float y1)
        {
            r.anchorMin = r.anchorMax = new Vector2(0, 1);
            r.pivot = new Vector2(0.5f, 0.5f);
            r.sizeDelta = new Vector2(x1 - x0, y1 - y0);
            r.anchoredPosition = new Vector2((x0 + x1) * 0.5f, -(y0 + y1) * 0.5f);
            return r;
        }

        // Centro (cx, cy) e tamanho (w, h) no palco.
        public static RectTransform PosC(RectTransform r, float cx, float cy, float w, float h)
        {
            return Pos(r, cx - w * 0.5f, cy - h * 0.5f, cx + w * 0.5f, cy + h * 0.5f);
        }

        // Dentro de outro elemento (coordenadas relativas ao centro do pai, y para cima).
        public static RectTransform Local(RectTransform r, float x, float y, float w, float h)
        {
            r.anchorMin = r.anchorMax = new Vector2(0.5f, 0.5f);
            r.pivot = new Vector2(0.5f, 0.5f);
            r.sizeDelta = new Vector2(w, h);
            r.anchoredPosition = new Vector2(x, y);
            return r;
        }

        public static Image Img(Transform pai, string nome, string sprite, Color cor)
        {
            var r = Novo(pai, nome);
            var im = r.gameObject.AddComponent<Image>();
            if (sprite == "Sprites/hexagono") sprite = "Sprites/botao";   // v0.9p: botões novos em todo o lado
            if (!string.IsNullOrEmpty(sprite)) im.sprite = Spr(sprite);
            if (sprite == "Sprites/botao") im.pixelsPerUnitMultiplier = 1.6f;
            im.color = cor;
            if (im.sprite != null && im.sprite.border != Vector4.zero) im.type = Image.Type.Sliced;
            im.raycastTarget = false;
            return im;
        }

        // Imagem de fundo que cobre o ecrã todo sem deformar (corta o que sobra).
        public static Image Fundo(Transform canvas, string sprite, Color cor)
        {
            var im = Img(canvas, "Fundo", sprite, cor);
            var r = im.rectTransform;
            r.anchorMin = r.anchorMax = new Vector2(0.5f, 0.5f);
            r.pivot = new Vector2(0.5f, 0.5f);
            r.anchoredPosition = Vector2.zero;
            var arf = im.gameObject.AddComponent<AspectRatioFitter>();
            arf.aspectMode = AspectRatioFitter.AspectMode.EnvelopeParent;
            arf.aspectRatio = im.sprite != null ? im.sprite.rect.width / im.sprite.rect.height : 16f / 9f;
            r.SetAsFirstSibling();
            return im;
        }

        public static Text Txt(Transform pai, string nome, string texto, int tamanho, Color cor, TextAnchor alinhamento)
        {
            var r = Novo(pai, nome);
            var t = r.gameObject.AddComponent<Text>();
            bool titulo = tamanho >= TamanhoTitulo;
            t.font = titulo ? FonteTitulo : Fonte;
            t.text = texto;
            t.fontSize = titulo ? Mathf.RoundToInt(tamanho * 0.84f) : Mathf.RoundToInt(tamanho * 1.06f);   // a Bungee é larga; a Barlow é estreita
            t.color = cor;
            t.alignment = alinhamento;
            t.horizontalOverflow = HorizontalWrapMode.Wrap;
            t.verticalOverflow = VerticalWrapMode.Overflow;
            t.raycastTarget = false;
            t.supportRichText = true;
            return t;
        }

        public static T Sombra<T>(T g, Color cor, float dist) where T : Graphic
        {
            var s = g.gameObject.AddComponent<Shadow>();
            s.effectColor = cor;
            s.effectDistance = new Vector2(dist, -dist);
            return g;
        }

        public static T Contorno<T>(T g, Color cor, float dist) where T : Graphic
        {
            // 22/12: o contorno é uma cópia por trás; com o fundo meio transparente a cor passava e o painel azul ficava castanho
            if (g is Image && g.color.a >= 0.75f && g.color.a < 1f) { var c0 = g.color; c0.a = 1f; g.color = c0; }
            var s = g.gameObject.AddComponent<Outline>();
            s.effectColor = cor;
            s.effectDistance = new Vector2(dist, -dist);
            return g;
        }

        // Botão com imagem + texto + animação ao passar o rato.
        public static Button Botao(Transform pai, string nome, string sprite, Color cor, string texto, int tamanho, Color corTexto, System.Action aoCarregar)
        {
            // v0.9p BOTÕES NOVOS: os hexágonos passaram a botões "gordos" arredondados, com lábio, contorno e brilho
            if (sprite == "Sprites/hexagono") sprite = "Sprites/botao";
            var im = Img(pai, nome, sprite, cor);
            im.raycastTarget = true;
            if (sprite == "Sprites/botao") { im.pixelsPerUnitMultiplier = 1.6f; im.gameObject.AddComponent<ITMBotaoVivo>(); }
            var b = im.gameObject.AddComponent<Button>();
            b.targetGraphic = im;
            var cb = b.colors;
            cb.normalColor = Color.white;
            cb.highlightedColor = new Color(1.08f, 1.08f, 1.08f, 1f);
            cb.pressedColor = new Color(0.85f, 0.85f, 0.85f, 1f);
            cb.selectedColor = new Color(1.08f, 1.08f, 1.08f, 1f);
            cb.colorMultiplier = 1.15f;
            b.colors = cb;
            var nav = b.navigation; nav.mode = Navigation.Mode.Automatic; b.navigation = nav;
            if (aoCarregar != null) b.onClick.AddListener(() => { ITMSons.Clique(); aoCarregar(); });
            if (!string.IsNullOrEmpty(texto))
            {
                var t = Txt(im.transform, "Texto", texto, tamanho, corTexto, TextAnchor.MiddleCenter);
                Encher(t.rectTransform);
                t.lineSpacing = 0.85f;
            }
            // borda de baixo mais escura: botão "3D" ao estilo dos jogos de karts
            // REMAKE: sombra DURA na diagonal (azul-noite), como um autocolante colado na estrada
            if (cor.a > 0.5f)
            {
                var sombra = im.gameObject.AddComponent<Shadow>();
                sombra.effectColor = new Color(0.03f, 0.035f, 0.09f, 0.9f);
                sombra.effectDistance = new Vector2(7, -7);
            }
            im.gameObject.AddComponent<ITMBotaoAnimado>();
            return b;
        }

        // Escreve o texto e encolhe-o (a fonte e as tags <size=..>) até caber na caixa: assim nada sai para fora.
        public static void Caber(Text t, string texto, int tamanho, int minimo = 12)
        {
            if (t == null) return;
            texto = texto ?? "";
            float h = t.rectTransform.rect.height;
            for (float k = 1f; ; k -= 0.06f)
            {
                t.fontSize = Mathf.Max(minimo, Mathf.RoundToInt(tamanho * k));
                t.text = k > 0.999f ? texto : EscalarTamanhos(texto, k);
                if (h <= 1f || t.preferredHeight <= h + 0.5f || t.fontSize <= minimo) break;
            }
        }

        static string EscalarTamanhos(string s, float k)
        {
            return System.Text.RegularExpressions.Regex.Replace(s, "<size=(\\d+)>",
                m => "<size=" + Mathf.Max(10, Mathf.RoundToInt(int.Parse(m.Groups[1].Value) * k)) + ">");
        }

        // texto de uma linha que encolhe para caber na largura (botões)
        public static void UmaLinha(Text t, int maximo, int minimo = 12)
        {
            if (t == null) return;
            t.horizontalOverflow = HorizontalWrapMode.Wrap;
            t.verticalOverflow = VerticalWrapMode.Truncate;
            t.resizeTextForBestFit = true;
            t.resizeTextMaxSize = maximo;
            t.resizeTextMinSize = minimo;
        }

        public static Text TextoDe(Button b)
        {
            return b.GetComponentInChildren<Text>(true);
        }
    }

    // v0.9p: o botão cresce um pouco com o rato por cima e "afunda" ao carregar
    public class ITMBotaoVivo : MonoBehaviour, UnityEngine.EventSystems.IPointerEnterHandler, UnityEngine.EventSystems.IPointerExitHandler, UnityEngine.EventSystems.IPointerDownHandler, UnityEngine.EventSystems.IPointerUpHandler
    {
        // v0.9q: não briga com outros scripts que também mexem na escala (ITMPulsar, a entrada do ecrã dos mapas...):
        // antes guardava a escala só uma vez e as duas escalas alternavam (o botão JOGAR "piscava" e ficava pequeno).
        // Agora, se outro script mudou a escala neste frame, essa passa a ser a base; o efeito é aplicado por cima.
        float alvo = 1f, atual = 1f; Vector3 base0, escrita; bool tem;
        void Start() { if (GetComponent<ITMBotaoAnimado>() != null) Destroy(this); }   // v0.9u: só um efeito por botão
        public void OnPointerEnter(UnityEngine.EventSystems.PointerEventData e) { alvo = 1.06f; }
        public void OnPointerExit(UnityEngine.EventSystems.PointerEventData e) { alvo = 1f; }
        public void OnPointerDown(UnityEngine.EventSystems.PointerEventData e) { alvo = 0.94f; }
        public void OnPointerUp(UnityEngine.EventSystems.PointerEventData e) { alvo = 1.06f; }
        void LateUpdate()
        {
            var agora = transform.localScale;
            if (!tem || (agora - escrita).sqrMagnitude > 1e-8f) { base0 = agora; tem = true; }
            atual = Mathf.Abs(atual - alvo) < 0.002f ? alvo : Mathf.Lerp(atual, alvo, Time.unscaledDeltaTime * 14f);
            escrita = base0 * atual;
            transform.localScale = escrita;
        }
        void OnDisable() { if (tem) transform.localScale = base0; atual = alvo = 1f; tem = false; }
    }
}
