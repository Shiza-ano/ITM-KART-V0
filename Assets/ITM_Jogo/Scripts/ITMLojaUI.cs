using ITMPersonagens;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // 21/12/2026 — LOJA (protótipo): um ecrã só, com 3 separadores — DECORAÇÃO do galpão, PILOTOS e KARTS.
    // Abre-se no menu principal (botão LOJA) e dentro do galpão (tecla L). Cartões em grelha de 4 x 2, com páginas.
    // Pilotos compram-se com moedas (ITMLoja); os karts continuam a ganhar-se nos biomas (o cartão diz onde).
    public static class ITMLojaUI
    {
        static int aba, pagina;

        public static GameObject Abrir(Transform palco, System.Action fechar, System.Action<ITMGalpao.Deco> aoComprar = null)
        {
            var raiz = ITMUI.Img(palco, "Loja", null, new Color(0.02f, 0.04f, 0.1f, 0.94f));
            ITMUI.Encher(raiz.rectTransform);
            var c = new Ctx { raiz = raiz.transform, fechar = fechar, aoComprar = aoComprar };
            Desenhar(c);
            return raiz.gameObject;
        }

        class Ctx { public Transform raiz, conteudo; public System.Action fechar; public System.Action<ITMGalpao.Deco> aoComprar; public Text moedas; }

        static void Desenhar(Ctx c)
        {
            for (int i = c.raiz.childCount - 1; i >= 0; i--) Object.Destroy(c.raiz.GetChild(i).gameObject);
            var t = ITMUI.Txt(c.raiz, "Titulo", "LOJA", 84, ITMUI.Laranja, TextAnchor.MiddleLeft);
            ITMUI.PosC(t.rectTransform, 300, 90, 480, 110); t.font = ITMUI.FonteTitulo; ITMUI.Contorno(t, ITMUI.AzulEscuro, 4f);
            c.moedas = ITMUI.Txt(c.raiz, "Moedas", ITMLoja.Moedas + " moedas  ·  galpão " + Mathf.RoundToInt(ITMGalpao.Completo() * 100f) + "%", 34, ITMUI.Amarelo, TextAnchor.MiddleRight);
            ITMUI.PosC(c.moedas.rectTransform, 1500, 90, 700, 60);
            string[] abas = { "DECORAÇÃO", "PILOTOS", "KARTS" };
            for (int i = 0; i < 3; i++)
            {
                int k = i;
                var b = ITMUI.Botao(c.raiz, "Aba" + i, "Sprites/painel", i == aba ? ITMUI.Laranja : ITMUI.Painel, abas[i], 34, i == aba ? ITMUI.AzulEscuro : Color.white, () => { aba = k; pagina = 0; ITMSons.Passar(); Desenhar(c); });
                ITMUI.PosC((RectTransform)b.transform, 260 + i * 330, 205, 310, 70);
                ITMUI.Contorno(b.GetComponent<Image>(), ITMUI.Linha, 2f);
            }
            var fechar = ITMUI.Botao(c.raiz, "Fechar", "Sprites/painel", ITMUI.Azul, "VOLTAR", 34, Color.white, () => { ITMSons.Passar(); if (c.fechar != null) c.fechar(); });
            ITMUI.PosC((RectTransform)fechar.transform, 1720, 205, 260, 70);

            int total = aba == 0 ? ITMGalpao.Decos.Length : aba == 1 ? ITMClasses.OrdemBases.Length : ITMGaragemTeste.Total;
            int porPag = 8, pags = Mathf.Max(1, Mathf.CeilToInt(total / (float)porPag));
            pagina = Mathf.Clamp(pagina, 0, pags - 1);
            for (int s = 0; s < porPag; s++)
            {
                int i = pagina * porPag + s; if (i >= total) break;
                float x = 300 + (s % 4) * 440, y = 430 + (s / 4) * 372;
                Cartao(c, i, x, y);
            }
            if (pags > 1)
            {
                var ant = ITMUI.Botao(c.raiz, "Ant", "Sprites/circulo", ITMUI.Azul, "<", 50, Color.white, () => { pagina = (pagina + pags - 1) % pags; ITMSons.Passar(); Desenhar(c); });
                ITMUI.PosC((RectTransform)ant.transform, 820, 1030, 80, 80);
                var seg = ITMUI.Botao(c.raiz, "Seg", "Sprites/circulo", ITMUI.Azul, ">", 50, Color.white, () => { pagina = (pagina + 1) % pags; ITMSons.Passar(); Desenhar(c); });
                ITMUI.PosC((RectTransform)seg.transform, 1100, 1030, 80, 80);
                var tp = ITMUI.Txt(c.raiz, "Pag", (pagina + 1) + " / " + pags, 34, Color.white, TextAnchor.MiddleCenter); ITMUI.PosC(tp.rectTransform, 960, 1030, 200, 60);
            }
        }

        // imagens tiradas pelo ESTÚDIO (Deco/ e Karts/); sem imagem fica a letra
        static Sprite Icone(string n) { return Resources.Load<Texture2D>("ITM_UI/" + n) != null ? ITMUI.Spr(n) : null; }

        static void Cartao(Ctx c, int i, float x, float y)
        {
            string nome, sub, estado; int preco = 0; bool tem; Sprite icone = null; Color corIc = ITMUI.Laranja;
            if (aba == 0)
            {
                var d = ITMGalpao.Decos[i]; nome = d.nome; sub = d.desc; preco = d.preco; tem = ITMGalpao.Tem(d.id);
                corIc = Color.HSVToRGB((i * 0.13f) % 1f, 0.6f, 0.95f); icone = Icone("Deco/" + d.id);
            }
            else if (aba == 1)
            {
                int id = ITMClasses.OrdemBases[i]; tem = ITMLoja.PilotoDesbloqueado(id);
                nome = ITMElenco.Nomes[id].ToUpperInvariant(); sub = ITMClasses.RaridadeDe(id).ToString().ToUpperInvariant(); preco = ITMLoja.PrecoDoPiloto(id);
                icone = ITMUI.Spr(ITMVariantes.Cabeca(id, 0));
            }
            else
            {
                tem = ITMGaragemTeste.Aberto(i); nome = ITMGaragemTeste.NomeKart(i).ToUpperInvariant(); sub = tem ? "já está no teu galpão" : ITMGaragemTeste.OndeSeGanha(i); icone = Icone("Karts/" + ITMGaragemTeste.IdKart(i));
            }
            estado = tem ? "É TEU" : aba == 2 ? "GANHA-SE A JOGAR" : preco + " MOEDAS";
            var cx = ITMUI.Img(c.raiz, "Cartao" + i, "Sprites/painel", tem ? new Color(0.12f, 0.22f, 0.5f, 1f) : ITMUI.Painel);
            ITMUI.PosC(cx.rectTransform, x, y, 410, 356); ITMUI.Contorno(cx, tem ? ITMUI.Laranja : ITMUI.Linha, 3f);
            var ic = ITMUI.Img(cx.transform, "Icone", icone != null ? null : "Sprites/hexagono", icone != null ? Color.white : corIc);
            if (icone != null) ic.sprite = icone;
            ic.preserveAspect = true; ITMUI.Local(ic.rectTransform, 0, 84, aba == 2 ? 250 : 180, 180);
            if (!tem && aba != 0 && icone != null) ic.color = new Color(0.08f, 0.08f, 0.12f);
            if (icone == null)
            {
                var ini = ITMUI.Txt(ic.transform, "Ini", aba == 2 ? "KART" : nome.Substring(0, 1), aba == 2 ? 40 : 70, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
                ITMUI.Local(ini.rectTransform, 0, 0, 150, 150); ini.font = ITMUI.FonteTitulo;
            }
            var tn = ITMUI.Txt(cx.transform, "Nome", nome, 30, Color.white, TextAnchor.MiddleCenter); ITMUI.Local(tn.rectTransform, 0, -30, 380, 44); ITMUI.UmaLinha(tn, 30, 14);
            var ts = ITMUI.Txt(cx.transform, "Sub", sub, 20, ITMUI.AzulCeu, TextAnchor.MiddleCenter); ITMUI.Local(ts.rectTransform, 0, -76, 380, 50); ts.horizontalOverflow = HorizontalWrapMode.Wrap;
            if (tem || aba == 2)
            {
                var te = ITMUI.Txt(cx.transform, "Estado", estado, 28, tem ? ITMUI.Laranja : ITMUI.AzulCeu, TextAnchor.MiddleCenter); ITMUI.Local(te.rectTransform, 0, -140, 380, 50);
                return;
            }
            int k = i;
            var b = ITMUI.Botao(cx.transform, "Comprar", "Sprites/painel", ITMUI.Laranja, "COMPRAR · " + preco, 26, ITMUI.AzulEscuro, () =>
            {
                bool ok = false;
                if (aba == 0) { var d = ITMGalpao.Decos[k]; ok = ITMGalpao.Comprar(d); if (ok && c.aoComprar != null) c.aoComprar(d); }
                else if (aba == 1) ok = ITMLoja.ComprarPiloto(ITMClasses.OrdemBases[k]);
                if (ok) { ITMSons.Compra(); ITMSons.Fanfarra(); } else ITMSons.Erro();
                Desenhar(c);
            });
            ITMUI.Local((RectTransform)b.transform, 0, -140, 300, 60);
        }
    }
}
