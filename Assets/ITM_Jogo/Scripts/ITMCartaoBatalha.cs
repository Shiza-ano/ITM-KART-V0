using ITMPersonagens;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // REMAKE (18/12/2026): CARTÃO DE BATALHA novo ("muito simples e sem alma"). Em vez da carta com o modelo parado,
    // é um POSTER: a FOTO DE AÇÃO do piloto (Fotos/NN_*.png, feita pelo Ferramentas/remake/fotos_rk.py — o piloto a meio
    // do emote exclusivo, câmara de baixo, nome gigante por trás), com:
    //  - o NOME do jogador numa placa inclinada grande (Bungee) e o TÍTULO numa placa da cor da RARIDADE do título;
    //  - o NÍVEL DE CARREIRA num hexágono no canto e as vitórias;
    //  - a fita da VERSÃO (dourada, prateada...) e um brilho a passar por cima.
    // Usado na apresentação da corrida (ITMIntroCorrida) e no perfil.
    public static class ITMCartaoBatalha
    {
        public const float W = 600f, H = 760f;

        public static string Foto(int id) { return "Fotos/" + id.ToString("00") + "_" + ITMElenco.Ficheiros[Mathf.Clamp(id, 0, ITMElenco.Total - 1)]; }

        public static RectTransform Criar(Transform pai, int jogador, int id, int variante, float esc, string nomeJogador = null, string tituloId = null)
        {
            id = Mathf.Clamp(id, 0, ITMElenco.Total - 1);
            var g = ITMUI.Novo(pai, "CartaoBatalha J" + jogador);
            g.sizeDelta = new Vector2(W, H) * esc;
            float w = W * esc, h = H * esc;
            Color corJ = jogador == 2 ? ITMUI.AzulTurbo : ITMUI.Laranja;
            // brilho atrás
            var halo = ITMUI.Img(g, "Halo", "Sprites/circulo", new Color(corJ.r, corJ.g, corJ.b, 0.22f));
            ITMUI.Local(halo.rectTransform, 0, 40 * esc, w * 1.5f, w * 1.5f);
            // a foto (ou a carta antiga, se ainda não houver foto)
            var foto = ITMUI.Img(g, "Foto", Foto(id), Color.white);
            if (foto.sprite == null) { foto.sprite = ITMUI.Spr(ITMVariantes.Carta(id, variante)) ?? ITMUI.Spr(ITMVariantes.Carta(id, 0)); foto.preserveAspect = true; }
            ITMUI.Local(foto.rectTransform, 0, 0, w, h);
            ITMUI.Sombra(foto, new Color(0.02f, 0.02f, 0.07f, 0.85f), 12 * esc);
            if (variante != ITMVariantes.Normal)
            {
                // tinta da versão por cima da foto + fita
                Color cv = variante == ITMVariantes.Ouro ? new Color(1f, 0.8f, 0.25f) : new Color(0.85f, 0.88f, 0.95f);
                var tinta = ITMUI.Img(g, "Tinta", Foto(id), new Color(cv.r, cv.g, cv.b, 0.18f)); tinta.sprite = foto.sprite;
                ITMUI.Local(tinta.rectTransform, 0, 0, w, h); tinta.raycastTarget = false;
                if (variante == ITMVariantes.Ouro) ITMBrilhoCarta.Por(foto);
                var fita = ITMUI.Img(g, "Fita", "Sprites/pilula", cv);
                ITMUI.Local(fita.rectTransform, w * 0.12f, h * 0.5f - 34 * esc, w * 0.62f, 46 * esc);
                fita.rectTransform.localRotation = Quaternion.Euler(0, 0, -4f);
                var tf = ITMUI.Txt(fita.transform, "T", ITMVariantes.Nome(id, variante), Mathf.RoundToInt(24 * esc), ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
                ITMUI.Encher(tf.rectTransform); ITMUI.UmaLinha(tf, Mathf.RoundToInt(24 * esc), 10);
            }
            g.gameObject.AddComponent<ITMBrilhoPassa>().Por(g, w, h);

            // nível de carreira (hexágono) e vitórias
            var hx = ITMUI.Img(g, "Nivel", "Sprites/hexagono", ITMUI.Amarelo);
            ITMUI.Local(hx.rectTransform, -w * 0.5f + 62 * esc, h * 0.5f - 66 * esc, 104 * esc, 104 * esc); hx.preserveAspect = true;
            ITMUI.Contorno(hx, ITMUI.AzulEscuro, 4 * esc);
            var tn = ITMUI.Txt(hx.transform, "N", "<size=" + Mathf.RoundToInt(16 * esc) + ">NV</size>\n" + ITMCarreira.Nivel, Mathf.RoundToInt(34 * esc), ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            tn.font = ITMUI.FonteTitulo; tn.lineSpacing = 0.8f; ITMUI.Encher(tn.rectTransform);
            var tv = ITMUI.Txt(g, "Vitorias", ITMProgresso.Contador("vitorias") + " VITÓRIAS", Mathf.RoundToInt(22 * esc), ITMUI.Branco, TextAnchor.MiddleLeft);
            ITMUI.Local(tv.rectTransform, -w * 0.5f + 210 * esc, h * 0.5f - 66 * esc, 220 * esc, 34 * esc); ITMUI.Sombra(tv, ITMUI.AzulEscuro, 3 * esc);

            // placa do nome (inclinada) e placa do título
            string nome = nomeJogador ?? ITMProgresso.Nome(jogador);
            var pn = ITMUI.Img(g, "PlacaNome", "Sprites/botao", corJ);
            ITMUI.Local(pn.rectTransform, -10 * esc, -h * 0.5f + 118 * esc, w + 40 * esc, 96 * esc);
            pn.rectTransform.localRotation = Quaternion.Euler(0, 0, 3f);
            ITMUI.Sombra(pn, ITMUI.AzulEscuro, 8 * esc);
            var tNome = ITMUI.Txt(pn.transform, "Nome", nome.ToUpperInvariant(), Mathf.RoundToInt(50 * esc), jogador == 2 ? ITMUI.Branco : ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            tNome.font = ITMUI.FonteTitulo; ITMUI.Local(tNome.rectTransform, 0, 2 * esc, w - 10 * esc, 80 * esc); ITMUI.UmaLinha(tNome, Mathf.RoundToInt(50 * esc), 12);
            string tid = tituloId ?? ITMProgresso.Titulo(jogador);
            string tit = ITMProgresso.TextoTitulo(tid);
            if (string.IsNullOrEmpty(tit) && ITMMaestria.Nivel(id) >= 2) { tit = ITMMaestria.Titulo(id); tid = "m:" + id; }
            if (string.IsNullOrEmpty(tit)) tit = ITMElenco.Nomes[id].ToUpperInvariant();
            PlacaTitulo(g, tid, tit, 26 * esc, -h * 0.5f + 44 * esc, w * 0.86f, 54 * esc);
            return g;
        }

        // placa de um título: cor da raridade, etiqueta da raridade à esquerda, arco-íris nos míticos e nos de fama máxima
        public static Image PlacaTitulo(Transform pai, string id, string texto, float x, float y, float w, float h)
        {
            int r = ITMProgresso.RaridadeTitulo(id);
            var cr = ITMUI.Hex(ITMProgresso.CoresRaridadeTitulo[r]);
            var cf = ITMProgresso.CorTitulo(id); if (cf.HasValue) cr = cf.Value;
            var p = ITMUI.Img(pai, "PlacaTitulo", "Sprites/pilula", ITMUI.AzulEscuro);
            ITMUI.Local(p.rectTransform, x, y, w, h); ITMUI.Contorno(p, cr, Mathf.Max(2f, h * 0.06f));
            var et = ITMUI.Img(p.transform, "Raridade", "Sprites/pilula", cr);
            ITMUI.Local(et.rectTransform, -w * 0.5f + h * 1.35f, 0, h * 2.3f, h * 0.72f);
            var te = ITMUI.Txt(et.transform, "T", ITMProgresso.NomesRaridadeTitulo[r], Mathf.RoundToInt(h * 0.36f), ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            ITMUI.Encher(te.rectTransform); ITMUI.UmaLinha(te, Mathf.RoundToInt(h * 0.36f), 8);
            var tt = ITMUI.Txt(p.transform, "Titulo", texto, Mathf.RoundToInt(h * 0.5f), cr, TextAnchor.MiddleCenter);
            ITMUI.Local(tt.rectTransform, h * 1.2f, 0, w - h * 2.9f, h * 0.9f); ITMUI.UmaLinha(tt, Mathf.RoundToInt(h * 0.5f), 10);
            if (r >= 4 || ITMProgresso.Brilhante(id)) { tt.gameObject.AddComponent<ITMArcoIris>(); et.gameObject.AddComponent<ITMArcoIris>(); }
            return p;
        }
    }

    // um brilho diagonal que passa pelo cartão de 3 em 3 s
    public class ITMBrilhoPassa : MonoBehaviour
    {
        RectTransform faixa; float w;
        public void Por(RectTransform g, float lw, float lh)
        {
            w = lw;
            var masc = ITMUI.Novo(g, "Mascara"); masc.sizeDelta = new Vector2(lw, lh);
            masc.gameObject.AddComponent<RectMask2D>();
            var im = ITMUI.Img(masc, "Brilho", null, new Color(1f, 1f, 1f, 0.16f)); im.raycastTarget = false;
            faixa = im.rectTransform; ITMUI.Local(faixa, -lw, 0, lw * 0.18f, lh * 1.6f); faixa.localRotation = Quaternion.Euler(0, 0, -20f);
        }
        void Update()
        {
            if (faixa == null) return;
            float k = Mathf.Repeat(Time.unscaledTime, 3f) / 0.9f;
            faixa.anchoredPosition = new Vector2(Mathf.Lerp(-w, w, Mathf.Clamp01(k)), 0);
        }
    }
}
