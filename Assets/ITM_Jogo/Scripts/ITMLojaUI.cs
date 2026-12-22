using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // 22/12/2026 (noite) — LOJA nova. Abre-se no menu (LOJA) e no galpão (tecla L ou o balcão). Seis separadores:
    //  DESTAQUES  8 artigos por dia, com 25% de desconto (mudam à meia-noite)
    //  SKINS      versões das personagens · JOIAS
    //  EMOTES     danças e gestos do pódio · MOEDAS
    //  KARTS      os que ainda não ganhaste, antes do tempo · JOIAS (a jogar são de graça)
    //  MÓVEIS     49 peças para o galpão · MOEDAS
    //  OBRAS      estruturas, paredes, chão, teto, portão, néon e luz · MOEDAS
    // As personagens base não se vendem: ganham-se na história. Preços e contas em REMAKE/LOJA_PRECOS.md (Ferramentas/remake/precos_loja.py).
    public static class ITMLojaUI
    {
        const int Moedas = 0, Joias = 1; public const float Desconto = 0.25f;
        static readonly string[] Abas = { "DESTAQUES", "SKINS", "EMOTES", "KARTS", "MÓVEIS", "OBRAS" };
        static int aba, filtro; static readonly int[] paginas = new int[6];
        static string porConfirmar; static float confirmarAte;

        class Artigo { public string id, nome, sub, letra; public int preco, cheio, moeda; public bool tem, fechado; public Sprite icone; public Color cor = ITMUI.Laranja, faixa = ITMUI.Linha; public ITMObras.Obra obra; public System.Action dar; public float larg = 190f; }
        class Ctx { public Transform raiz; public System.Action fechar; public System.Action<ITMGalpao.Deco> aoComprar; }

        public static GameObject Abrir(Transform palco, System.Action fechar, System.Action<ITMGalpao.Deco> aoComprar = null)
        {
            var raiz = ITMUI.Img(palco, "Loja", null, new Color(0.03f, 0.06f, 0.16f, 0.98f)); ITMUI.Encher(raiz.rectTransform); raiz.rectTransform.offsetMin = new Vector2(-900f, -60f); raiz.rectTransform.offsetMax = new Vector2(900f, 60f); raiz.raycastTarget = true;
            var meio = new GameObject("Meio", typeof(RectTransform)).GetComponent<RectTransform>(); meio.SetParent(raiz.transform, false); meio.anchorMin = meio.anchorMax = meio.pivot = new Vector2(0.5f, 0.5f); meio.sizeDelta = new Vector2(1920f, 1080f); meio.anchoredPosition = Vector2.zero;   // no menu o ecrã é mais largo do que 1920: a loja fica ao meio
            Desenhar(new Ctx { raiz = meio, fechar = fechar, aoComprar = aoComprar }); return raiz.gameObject;
        }

        static string N(int n) { return n.ToString("N0", System.Globalization.CultureInfo.InvariantCulture).Replace(",", " "); }
        static Sprite Icone(string n) { return Resources.Load<Texture2D>("ITM_UI/" + n) != null ? ITMUI.Spr(n) : null; }
        static Color Rar(int r) { return ITMUI.Hex(ITMClasses.CoresRaridade[Mathf.Clamp(r, 0, 6)]); }

        // ------------------------------------------------------------ os artigos de cada separador
        static Artigo Skin(int id)
        {
            int r = (int)ITMClasses.RaridadeDe(id); bool esp = ITMDesbloqueios.Especial(id);
            return new Artigo { id = "skin" + id, nome = ITMElenco.Nomes[id].ToUpperInvariant(), sub = esp ? "ganha-se na história" : "skin de " + ITMElenco.Nomes[ITMSkins.Base(id)], faixa = Rar(r), tem = ITMLoja.PilotoDesbloqueado(id), fechado = esp, moeda = Joias, cheio = ITMGemas.PrecoSkin(id), icone = ITMUI.Spr(ITMVariantes.Cabeca(id, 0)), dar = () => ITMLoja.DarPiloto(id) };
        }
        static Artigo Emote(int i)
        {
            return new Artigo { id = "emote" + i, nome = ITMEmote.Nome(i).ToUpperInvariant(), sub = "dança ou gesto do pódio", tem = ITMLoja.EmoteDesbloqueado(i), moeda = Moedas, cheio = ITMLoja.PrecoEmote, icone = Icone("Emotes/" + i), cor = Color.HSVToRGB((i * 0.137f) % 1f, 0.55f, 0.95f), letra = "♪", dar = () => ITMLoja.DarEmote(i) };
        }
        static Artigo Kart(int k)
        {
            int p = ITMGaragemTeste.PrecoJoias(k);
            return new Artigo { id = "kart" + k, nome = ITMGaragemTeste.NomeKart(k).ToUpperInvariant(), sub = p < 0 ? ITMGaragemTeste.OndeSeGanha(k) : "ou de graça: " + ITMGaragemTeste.OndeSeGanha(k), faixa = Rar(ITMGaragemTeste.Raridade(k)), tem = ITMGaragemTeste.Aberto(k), fechado = p < 0, moeda = Joias, cheio = Mathf.Max(0, p), icone = Icone("Karts/" + ITMGaragemTeste.IdKart(k)), letra = "KART", larg = 290f, dar = () => ITMGaragemTeste.Dar(ITMGaragemTeste.IdKart(k)) };
        }
        static Artigo Movel(Ctx c, int i)
        {
            var d = ITMGalpao.Decos[i];
            return new Artigo { id = "movel" + d.id, nome = d.nome, sub = d.desc, tem = ITMGalpao.Tem(d.id), moeda = Moedas, cheio = d.preco, icone = Icone("Deco/" + d.id), cor = Color.HSVToRGB((i * 0.13f) % 1f, 0.6f, 0.95f), larg = 230f, dar = () => { PlayerPrefs.SetInt("ITM_Deco_" + d.id, 1); PlayerPrefs.Save(); if (c.aoComprar != null) c.aoComprar(d); } };
        }
        static Artigo Obra(int cat, int i)
        {
            var o = ITMObras.Lista[cat][i];
            return new Artigo { id = "obra" + cat + "_" + i, nome = o.nome, sub = ITMObras.Nomes[cat].ToLowerInvariant() + (o.desc.Length > 0 ? " · " + o.desc : ""), tem = ITMObras.Tem(cat, i), moeda = Moedas, cheio = o.preco, obra = o, larg = 330f, dar = () => ITMObras.Dar(cat, i) };
        }

        static List<Artigo> Lista(Ctx c)
        {
            var l = new List<Artigo>();
            if (aba == 0) return Destaques(c);
            if (aba == 1) for (int id = 0; id < ITMElenco.Total; id++) { if (ITMSkins.Removido(id) || ITMSkins.EBase(id)) continue; if (filtro == 0 || (int)ITMClasses.RaridadeDe(id) == filtro - 1) l.Add(Skin(id)); }
            if (aba == 2) for (int i = 0; i < ITMEmote.Total; i++) if (i != ITMLoja.EmoteGratis) l.Add(Emote(i));
            if (aba == 3) for (int k = 0; k < ITMGaragemTeste.Total; k++) if (ITMGaragemTeste.IdKart(k) != "colegio") l.Add(Kart(k));
            if (aba == 4) for (int i = 0; i < ITMGalpao.Decos.Length; i++) if (filtro == 0 || ITMGalpao.Decos[i].grupo == filtro - 1) l.Add(Movel(c, i));
            if (aba == 5) for (int o = 0; o < ITMObras.Lista.Length; o++) if (filtro == 0 || o == filtro - 1) for (int i = 1; i < ITMObras.Lista[o].Length; i++) l.Add(Obra(o, i));
            foreach (var a in l) a.preco = a.cheio;
            var ord = new List<Artigo>(); foreach (var a in l) if (!a.tem && !a.fechado) ord.Add(a); ord.Sort((x, y) => x.preco != y.preco ? x.preco.CompareTo(y.preco) : string.CompareOrdinal(x.nome, y.nome));   // do mais barato para o mais caro; o que já tens vai para o fim
            foreach (var a in l) if (!a.tem && a.fechado) ord.Add(a); foreach (var a in l) if (a.tem) ord.Add(a); return ord;
        }
        // 3 skins, 1 emote, 1 kart, 2 móveis e 1 obra; a data é a semente, por isso todos veem os mesmos no mesmo dia
        static List<Artigo> Destaques(Ctx c)
        {
            var r = new System.Random(System.DateTime.Now.Year * 1000 + System.DateTime.Now.DayOfYear); var l = new List<Artigo>();
            System.Action<List<Artigo>, int> Tirar = (de, n) => { while (n > 0 && de.Count > 0) { int k = r.Next(de.Count); l.Add(de[k]); de.RemoveAt(k); n--; } };
            var sk = new List<Artigo>(); for (int id = 0; id < ITMElenco.Total; id++) if (!ITMSkins.Removido(id) && !ITMSkins.EBase(id) && !ITMDesbloqueios.Especial(id)) sk.Add(Skin(id));
            var em = new List<Artigo>(); for (int i = 0; i < ITMEmote.Total; i++) if (i != ITMLoja.EmoteGratis) em.Add(Emote(i));
            var ka = new List<Artigo>(); for (int k = 0; k < ITMGaragemTeste.Total; k++) if (ITMGaragemTeste.PrecoJoias(k) > 0 && ITMGaragemTeste.IdKart(k) != "colegio") ka.Add(Kart(k));
            var mo = new List<Artigo>(); for (int i = 0; i < ITMGalpao.Decos.Length; i++) mo.Add(Movel(c, i));
            var ob = new List<Artigo>(); for (int o = 0; o < 5; o++) for (int i = 1; i < ITMObras.Lista[o].Length; i++) ob.Add(Obra(o, i));
            Tirar(sk, 3); Tirar(ka, 1); Tirar(mo, 2); Tirar(em, 1); Tirar(ob, 1);
            foreach (var a in l) a.preco = a.moeda == Joias ? Mathf.CeilToInt(a.cheio * (1f - Desconto)) : Mathf.RoundToInt(a.cheio * (1f - Desconto) / 10f) * 10; return l;
        }

        static string[] Filtros()
        {
            var f = new List<string>(); if (aba == 1) { f.Add("TODAS"); f.AddRange(ITMClasses.NomesRaridade); } if (aba == 4) { f.Add("TODOS"); f.AddRange(ITMGalpao.Grupos); } if (aba == 5) { f.Add("TODAS"); f.AddRange(ITMObras.Nomes); } return f.ToArray();
        }

        static void Carteira(Transform p, string icone, string valor, float x, float w, Color cor)
        {
            var c = ITMUI.Img(p, "Cart" + icone, "Sprites/pilula", ITMUI.AzulEscuro); ITMUI.PosC(c.rectTransform, x, 80, w, 76); c.pixelsPerUnitMultiplier = 128f / 76f; ITMUI.Contorno(c, ITMUI.Linha, 2f);
            var i = ITMUI.Img(c.transform, "I", "Sprites/" + icone, Color.white); i.preserveAspect = true; ITMUI.Local(i.rectTransform, -w / 2 + 44, 0, 56, 56); var t = ITMUI.Txt(c.transform, "V", valor, 40, cor, TextAnchor.MiddleLeft); ITMUI.Local(t.rectTransform, 40, 0, w - 100, 60); ITMUI.UmaLinha(t, 40, 18);
        }

        static void Desenhar(Ctx c)
        {
            for (int i = c.raiz.childCount - 1; i >= 0; i--) Object.Destroy(c.raiz.GetChild(i).gameObject);
            var topo = ITMUI.Img(c.raiz, "Topo", null, ITMUI.Azul); ITMUI.PosC(topo.rectTransform, 960, 72, 3600, 150);
            var t = ITMUI.Txt(c.raiz, "Titulo", "LOJA", 88, ITMUI.Laranja, TextAnchor.MiddleLeft); ITMUI.PosC(t.rectTransform, 290, 78, 440, 120); t.font = ITMUI.FonteTitulo; ITMUI.Contorno(t, ITMUI.AzulEscuro, 4f);
            Carteira(c.raiz, "moeda", N(ITMLoja.Moedas), 1170, 280, ITMUI.Amarelo); Carteira(c.raiz, "joia", N(ITMGemas.Joias), 1440, 220, ITMUI.AzulCeu);
            var fechar = ITMUI.Botao(c.raiz, "Fechar", "Sprites/painel", ITMUI.AzulEscuro, "VOLTAR", 34, Color.white, () => { ITMSons.Passar(); if (c.fechar != null) c.fechar(); }); ITMUI.PosC((RectTransform)fechar.transform, 1710, 80, 250, 76);
            for (int i = 0; i < Abas.Length; i++)
            {
                int k = i; bool sel = i == aba; var b = ITMUI.Botao(c.raiz, "Aba" + i, "Sprites/painel", sel ? ITMUI.Laranja : ITMUI.Painel, Abas[i], 32, sel ? ITMUI.AzulEscuro : Color.white, () => { aba = k; filtro = 0; ITMSons.Passar(); Desenhar(c); });
                ITMUI.PosC((RectTransform)b.transform, 215 + i * 298, 200, 284, 72); ITMUI.Contorno(b.GetComponent<Image>(), ITMUI.Linha, 2f);
            }
            var fs = Filtros(); float fw = fs.Length > 0 ? Mathf.Min(220f, 1770f / fs.Length) : 0f;
            for (int i = 0; i < fs.Length; i++)
            {
                int k = i; bool sel = i == filtro; var b = ITMUI.Botao(c.raiz, "Filtro" + i, "Sprites/pilula", sel ? ITMUI.AzulCeu : ITMUI.AzulEscuro, fs[i], 21, sel ? ITMUI.AzulEscuro : ITMUI.AzulCeu, () => { filtro = k; paginas[aba] = 0; ITMSons.Passar(); Desenhar(c); });
                ITMUI.PosC((RectTransform)b.transform, 66 + fw * (i + 0.5f), 268, fw - 10f, 44); b.GetComponent<Image>().pixelsPerUnitMultiplier = 128f / 44f;
            }
            string frase = aba == 0 ? "8 artigos com 25% de desconto · mudam à meia-noite (faltam " + (23 - System.DateTime.Now.Hour) + " h " + (59 - System.DateTime.Now.Minute) + " min)" : aba == 2 ? "o emote equipado é o que fazes no pódio · vê-os a mexer na GARAGEM" : aba == 3 ? "todos se ganham a jogar; as joias só servem para os ter mais cedo" : "";
            if (frase.Length > 0) { var tf = ITMUI.Txt(c.raiz, "Frase", frase, 28, ITMUI.AzulCeu, TextAnchor.MiddleCenter); ITMUI.PosC(tf.rectTransform, 960, 268, 1500, 44); }

            var lista = Lista(c); int porPag = 8, pags = Mathf.Max(1, Mathf.CeilToInt(lista.Count / (float)porPag)); paginas[aba] = Mathf.Clamp(paginas[aba], 0, pags - 1);
            for (int s = 0; s < porPag; s++) { int i = paginas[aba] * porPag + s; if (i >= lista.Count) break; Cartao(c, lista[i], 292 + (s % 4) * 445, 468 + (s / 4) * 356); }
            if (pags > 1)
            {
                for (int q = -1; q <= 1; q += 2) { int dq = q; var b = ITMUI.Botao(c.raiz, "Pag" + q, "Sprites/circulo", ITMUI.Azul, q < 0 ? "<" : ">", 44, Color.white, () => { paginas[aba] = (paginas[aba] + dq + pags) % pags; ITMSons.Passar(); Desenhar(c); }); ITMUI.PosC((RectTransform)b.transform, 960 + q * 130, 1040, 66, 66); }
                var tp = ITMUI.Txt(c.raiz, "Pag", (paginas[aba] + 1) + " / " + pags, 32, Color.white, TextAnchor.MiddleCenter); ITMUI.PosC(tp.rectTransform, 960, 1040, 160, 50);
            }
            int tens = 0; foreach (var a in lista) if (a.tem) tens++; var tt = ITMUI.Txt(c.raiz, "Tens", "tens " + tens + " de " + lista.Count, 26, ITMUI.AzulCeu, TextAnchor.MiddleRight); ITMUI.PosC(tt.rectTransform, 1660, 1040, 380, 44);
        }

        static void Cartao(Ctx c, Artigo a, float x, float y)
        {
            var cx = ITMUI.Img(c.raiz, "Cartao_" + a.id, "Sprites/painel", a.tem ? new Color(0.10f, 0.20f, 0.46f, 1f) : ITMUI.Painel); ITMUI.PosC(cx.rectTransform, x, y, 424, 338); ITMUI.Contorno(cx, a.tem ? ITMUI.AzulCeu : a.faixa, 3f);
            if (a.obra != null) ITMGalpaoJogo.Amostra(cx.transform, a.obra, 0, 74, 340, 158);
            else
            {
                var ic = ITMUI.Img(cx.transform, "Icone", a.icone != null ? null : "Sprites/hexagono", a.icone != null ? Color.white : a.cor); if (a.icone != null) ic.sprite = a.icone; ic.preserveAspect = true; ITMUI.Local(ic.rectTransform, 0, 74, a.larg, 172);
                if (a.icone == null && a.letra != null) { var li = ITMUI.Txt(ic.transform, "L", a.letra, 60, ITMUI.AzulEscuro, TextAnchor.MiddleCenter); ITMUI.Local(li.rectTransform, 0, 0, 170, 90); }
            }
            var tn = ITMUI.Txt(cx.transform, "Nome", a.nome, 28, Color.white, TextAnchor.MiddleCenter); ITMUI.Local(tn.rectTransform, 0, -34, 394, 38); ITMUI.UmaLinha(tn, 28, 14);
            var ts = ITMUI.Txt(cx.transform, "Sub", a.sub, 23, ITMUI.AzulCeu, TextAnchor.MiddleCenter); ITMUI.Local(ts.rectTransform, 0, -68, 394, 30); ITMUI.UmaLinha(ts, 23, 13);
            if (a.tem && a.id.StartsWith("emote"))
            {
                int em = int.Parse(a.id.Substring(5)); bool eq = ITMLoja.EmoteEquipado == em; var be = ITMUI.Botao(cx.transform, "Equipar", "Sprites/painel", eq ? ITMUI.AzulEscuro : ITMUI.Azul, eq ? "EQUIPADO" : "EQUIPAR", 28, eq ? ITMUI.Laranja : Color.white, () => { ITMLoja.EmoteEquipado = em; ITMSons.Clique(); Desenhar(c); });
                ITMUI.Local((RectTransform)be.transform, 0, -122, 330, 58); return;
            }
            if (a.tem || a.fechado) { var te = ITMUI.Txt(cx.transform, "Estado", a.tem ? "É TEU" : "SÓ A JOGAR", 28, a.tem ? ITMUI.Laranja : ITMUI.AzulCeu, TextAnchor.MiddleCenter); ITMUI.Local(te.rectTransform, 0, -122, 380, 46); return; }
            int saldo = a.moeda == Joias ? ITMGemas.Joias : ITMLoja.Moedas; bool chega = saldo >= a.preco, conf = porConfirmar == a.id && Time.unscaledTime < confirmarAte;
            var b = ITMUI.Botao(cx.transform, "Comprar", "Sprites/painel", conf ? ITMUI.AzulTurbo : chega ? ITMUI.Laranja : new Color(0.25f, 0.32f, 0.5f), "", 28, ITMUI.AzulEscuro, () =>
            {
                if (!chega) { ITMSons.Erro(); ITMAvisos.Mostrar("AINDA NÃO CHEGA", "faltam " + N(a.preco - saldo) + (a.moeda == Joias ? " joias" : " moedas"), ITMUI.Vermelho); return; }
                if (!(porConfirmar == a.id && Time.unscaledTime < confirmarAte)) { porConfirmar = a.id; confirmarAte = Time.unscaledTime + 5f; ITMSons.Clique(); Desenhar(c); return; }   // 2.º clique em 5 s
                porConfirmar = null; bool ok = a.moeda == Joias ? ITMGemas.Gastar(a.preco) : ITMLoja.Gastar(a.preco);
                if (ok) { a.dar(); ITMSons.Compra(); ITMSons.Fanfarra(); ITMAvisos.Mostrar("É TEU!", a.nome, ITMUI.Laranja); } else ITMSons.Erro(); Desenhar(c);
            });
            ITMUI.Local((RectTransform)b.transform, 0, -122, 330, 58); var cor = chega || conf ? ITMUI.AzulEscuro : Color.white;
            if (conf) { var tc = ITMUI.Txt(b.transform, "C", "CONFIRMAR?", 30, cor, TextAnchor.MiddleCenter); ITMUI.Local(tc.rectTransform, 0, 0, 320, 50); return; }
            var im = ITMUI.Img(b.transform, "M", a.moeda == Joias ? "Sprites/joia" : "Sprites/moeda", Color.white); im.preserveAspect = true; im.raycastTarget = false; ITMUI.Local(im.rectTransform, a.preco < a.cheio ? -120 : -70, 0, 46, 46);
            var tp = ITMUI.Txt(b.transform, "P", N(a.preco) + (a.preco < a.cheio ? "   <size=22>antes " + N(a.cheio) + "</size>" : ""), 34, cor, TextAnchor.MiddleLeft); ITMUI.Local(tp.rectTransform, a.preco < a.cheio ? 40 : 60, 0, a.preco < a.cheio ? 260 : 200, 50);
            if (a.preco < a.cheio) { var et = ITMUI.Img(cx.transform, "Etiqueta", "Sprites/pilula", ITMUI.Vermelho); ITMUI.Local(et.rectTransform, 150, 140, 110, 44); et.pixelsPerUnitMultiplier = 128f / 44f; var tx = ITMUI.Txt(et.transform, "T", "-25%", 26, Color.white, TextAnchor.MiddleCenter); ITMUI.Local(tx.rectTransform, 0, 0, 100, 40); }
        }
    }
}
