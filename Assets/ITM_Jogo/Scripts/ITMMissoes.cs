using ITMPersonagens;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // V2.1l MISSÕES DAS PERSONAGENS (pedido dos fãs do Angry Birds Go): cada personagem tem 3 missões que só contam
    // quando corres COM ela. Dão joias: 2 + 3 + 5 = 10 por personagem.
    //   1) faz 3 corridas com ela · 2) fica 3 vezes no pódio com ela · 3) uma missão "de estilo" (depende da personagem):
    //   vencer 2 corridas, acertar 8 ataques, fazer 12 mini-turbos, usar 15 itens ou apanhar 40 moedas.
    // Abre-se no ecrã DESAFIOS (botão MISSÕES) e no mundo do modo história.
    public static class ITMMissoes
    {
        public enum Tipo { Corridas, Podios, Vitorias, Acertos, MiniTurbos, Itens, Moedas }
        public struct Missao { public Tipo tipo; public int meta, joias; }
        static readonly Tipo[] estilos = { Tipo.Vitorias, Tipo.Acertos, Tipo.MiniTurbos, Tipo.Itens, Tipo.Moedas };
        static readonly int[] metasEstilo = { 2, 8, 12, 15, 40 };

        public static Missao De(int piloto, int k)
        {
            if (k == 0) return new Missao { tipo = Tipo.Corridas, meta = 3, joias = 2 };
            if (k == 1) return new Missao { tipo = Tipo.Podios, meta = 3, joias = 3 };
            int e = ((piloto * 7) % estilos.Length + estilos.Length) % estilos.Length;
            return new Missao { tipo = estilos[e], meta = metasEstilo[e], joias = 5 };
        }

        public static string Texto(Missao m)
        {
            switch (m.tipo)
            {
                case Tipo.Corridas: return "Faz " + m.meta + " corridas";
                case Tipo.Podios: return "Fica " + m.meta + " vezes no pódio";
                case Tipo.Vitorias: return "Vence " + m.meta + " corridas";
                case Tipo.Acertos: return "Acerta " + m.meta + " ataques nos outros";
                case Tipo.MiniTurbos: return "Faz " + m.meta + " turbos de drift";
                case Tipo.Itens: return "Usa " + m.meta + " itens";
                default: return "Apanha " + m.meta + " moedas";
            }
        }

        static string K(int p, int k) { return "ITM_Mis_" + p + "_" + k; }
        public static int Progresso(int p, int k) { return PlayerPrefs.GetInt(K(p, k), 0); }
        public static bool Feita(int p, int k) { return PlayerPrefs.GetInt(K(p, k) + "_ok", 0) == 1; }
        public static int FeitasDe(int p) { int n = 0; for (int k = 0; k < 3; k++) if (Feita(p, k)) n++; return n; }
        public static int FeitasTotal() { int n = 0; for (int p = 0; p < ITMElenco.Total; p++) if (!ITMSkins.Removido(p)) n += FeitasDe(p); return n; }
        public static int MaxTotal { get { return ITMSkins.Ativos * 3; } }   // V2.1m: 33 × 3 = 99 (o Indian Pride saiu)

        static int Conta(Tipo t, ITMResultado r)
        {
            var s = r.stats;
            bool corrida = r.modo != ITMModo.Modo.ContraRelogio;
            switch (t)
            {
                case Tipo.Corridas: return 1;
                case Tipo.Podios: return corrida && r.lugar >= 1 && r.lugar <= 3 ? 1 : 0;
                case Tipo.Vitorias: return r.Venceu ? 1 : 0;
                case Tipo.Acertos: return s != null ? s.acertos : 0;
                case Tipo.MiniTurbos: return s != null ? s.miniTurbos + s.superTurbos + s.ultraTurbos : 0;
                case Tipo.Itens: return s != null ? s.itensUsados : 0;
                default: return s != null ? s.moedas : 0;
            }
        }

        // chamado no fim de cada corrida (com os desafios), para cada jogador
        public static void FimCorrida(ITMResultado r)
        {
            if (r == null || r.piloto < 0 || r.piloto >= ITMElenco.Total) return;
            int p = r.piloto;
            for (int k = 0; k < 3; k++)
            {
                if (Feita(p, k)) continue;
                var m = De(p, k);
                int n = Conta(m.tipo, r);
                if (n <= 0) continue;
                int v = Mathf.Min(m.meta, Progresso(p, k) + n);
                PlayerPrefs.SetInt(K(p, k), v);
                if (v >= m.meta)
                {
                    PlayerPrefs.SetInt(K(p, k) + "_ok", 1);
                    ITMGemas.Ganhar(m.joias, "MISSÃO DE " + ITMElenco.Nomes[p].ToUpperInvariant() + ": " + Texto(m));
                }
            }
            PlayerPrefs.Save();
        }

        // ------------------------------------------------------------ ecrã das missões (uma página por 8 personagens)
        static int pagina;
        public static void Abrir() { pagina = 0; Desenhar(null); }

        static void Desenhar(GameObject velho)
        {
            if (velho != null) Object.Destroy(velho);
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Missoes", 65, out cv);
            var raiz = cv.gameObject;
            var esc = ITMUI.Img(palco, "Fundo", null, new Color(0.02f, 0.03f, 0.12f, 0.95f)); ITMUI.Encher(esc.rectTransform); esc.raycastTarget = true;
            var t = ITMUI.Txt(palco, "T", "MISSÕES DAS PERSONAGENS", 54, ITMUI.Amarelo, TextAnchor.MiddleCenter); ITMUI.PosC(t.rectTransform, 960, 60, 1500, 70); ITMUI.Contorno(t, ITMUI.AzulEscuro, 4f);
            var st = ITMUI.Txt(palco, "S", "só contam a correr COM a personagem · " + FeitasTotal() + " / " + MaxTotal + " feitas · cada personagem dá até 10 joias", 24, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(st.rectTransform, 960, 115, 1500, 34);
            // primeiro as personagens que já tens
            var ids = new System.Collections.Generic.List<int>();
            for (int i = 0; i < ITMElenco.Total; i++) if (!ITMSkins.Removido(i) && ITMLoja.PilotoDesbloqueado(i)) ids.Add(i);
            for (int i = 0; i < ITMElenco.Total; i++) if (!ITMSkins.Removido(i) && !ITMLoja.PilotoDesbloqueado(i)) ids.Add(i);
            int porPag = 8, nPag = Mathf.Max(1, Mathf.CeilToInt(ids.Count / (float)porPag));
            pagina = Mathf.Clamp(pagina, 0, nPag - 1);
            for (int j = 0; j < porPag; j++)
            {
                int idx = pagina * porPag + j;
                if (idx >= ids.Count) break;
                int id = ids[idx];
                bool tem = ITMLoja.PilotoDesbloqueado(id);
                float x = j % 2 == 0 ? 500 : 1420, y = 230 + (j / 2) * 200;
                var c = ITMUI.Img(palco, "C" + id, "Sprites/painel", tem ? new Color(0.071f, 0.078f, 0.165f, 0.95f) : new Color(0.1f, 0.1f, 0.14f, 0.9f));
                ITMUI.PosC(c.rectTransform, x, y, 880, 180); ITMUI.Contorno(c, FeitasDe(id) == 3 ? ITMUI.Hex("3CC43A") : ITMUI.AzulEscuro, 4f);
                var cara = ITMUI.Img(c.transform, "Cara", "Caras/" + id.ToString("00") + "_" + ITMElenco.Ficheiros[id], tem ? Color.white : new Color(0.15f, 0.15f, 0.2f)); cara.preserveAspect = true;
                ITMUI.Local(cara.rectTransform, -360, 0, 140, 140);
                var nm = ITMUI.Txt(c.transform, "N", ITMElenco.Nomes[id].ToUpperInvariant() + "  <size=20><color=#FFD23F>" + FeitasDe(id) + "/3</color></size>", 28, Color.white, TextAnchor.MiddleLeft);
                ITMUI.Local(nm.rectTransform, 60, 62, 620, 40); ITMUI.Contorno(nm, ITMUI.AzulEscuro, 2f);
                if (!tem)
                {
                    var lk = ITMUI.Txt(c.transform, "L", "ganha esta personagem no MODO HISTÓRIA para fazer as missões dela", 22, new Color(1, 1, 1, 0.6f), TextAnchor.MiddleLeft);
                    ITMUI.Local(lk.rectTransform, 60, -10, 620, 80);
                    continue;
                }
                for (int k = 0; k < 3; k++)
                {
                    var m = De(id, k); bool ok = Feita(id, k); int pr = Progresso(id, k);
                    var l = ITMUI.Txt(c.transform, "M" + k, Texto(m) + "  <color=#" + (ok ? "3CC43A" : "FFD23F") + ">" + (ok ? "FEITA" : pr + "/" + m.meta) + "</color>  <size=18><color=#7FFFF0>+" + m.joias + " joias</color></size>", 22, ok ? new Color(1, 1, 1, 0.7f) : Color.white, TextAnchor.MiddleLeft);
                    ITMUI.Local(l.rectTransform, 60, 22 - k * 36, 620, 34); ITMUI.UmaLinha(l, 22, 12);
                }
            }
            var f = ITMUI.Botao(palco, "Fechar", "Sprites/hexagono", ITMUI.Laranja, "FECHAR", 34, ITMUI.AzulEscuro, () => Object.Destroy(raiz));
            ITMUI.PosC((RectTransform)f.transform, 960, 1020, 300, 72);
            if (pagina > 0) { var a = ITMUI.Botao(palco, "Ant", "Sprites/hexagono", ITMUI.Amarelo, "◀", 44, ITMUI.AzulEscuro, () => { pagina--; Desenhar(raiz); }); ITMUI.PosC((RectTransform)a.transform, 600, 1020, 140, 72); }
            if (pagina < nPag - 1) { var s = ITMUI.Botao(palco, "Seg", "Sprites/hexagono", ITMUI.Amarelo, "▶", 44, ITMUI.AzulEscuro, () => { pagina++; Desenhar(raiz); }); ITMUI.PosC((RectTransform)s.transform, 1320, 1020, 140, 72); }
            var pg = ITMUI.Txt(palco, "Pg", "página " + (pagina + 1) + " / " + nPag, 24, Color.white, TextAnchor.MiddleCenter); ITMUI.PosC(pg.rectTransform, 960, 965, 400, 30);
        }
    }
}
