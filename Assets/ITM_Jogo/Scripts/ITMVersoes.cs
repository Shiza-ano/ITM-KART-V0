using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // v0.9p VERSÕES NOVAS PARA TODAS AS PERSONAGENS (além de normal, prateada e dourada):
    //  - POSSUÍDO pelo Espectro: vence o boss ESPECTRO (Taça Mónaco) com essa personagem. O Magma possuído chama-se
    //    MAGMA IMPONENTE. O ESPECTRO IMPONENTE (a forma final do Espectro) ganha-se vencendo os 5 bosses com o Espectro.
    //  - EQUIPA DINO / EQUIPA MAGMA: EVENTO DE EQUIPAS — cada semana escolhes uma equipa no menu; cada corrida dá pontos
    //    à personagem com que correste; aos 300 pontos ganha a versão dessa equipa (fica para sempre).
    public static class ITMEquipas
    {
        public const int Meta = 300, MetaSemana = 1500, PremioSemana = 1000;
        public static readonly string[] NomesEquipa = { "", "DINO", "MAGMA" };
        public static readonly string[] CoresEquipa = { "FFFFFF", "3A7AF0", "FF7A1A" };

        // A EQUIPA DE CADA UM NA HISTÓRIA (escolhida pelo Augusto a 23/12/2026): 15 contra 15. O Paulo começa na Dino.
        // Fora da história só muda uma coisa: a versão da equipa de ORIGEM vem de graça com a personagem; a da outra equipa ganha-se
        // a dar-lhe pontos (evento de equipas).
        static readonly int[] TeamDino = { 0, 5, 8, 15, 12, 10, 11, 20, 29, 30, 37, 14, 1, 27, 28, 91, 92 }, TeamMagma = { 13, 21, 17, 23, 38, 31, 34, 36, 25, 26, 3, 16, 35, 22, 18, 93, 95 };
        public static int Casa(int id) { return System.Array.IndexOf(TeamDino, id) >= 0 ? 1 : System.Array.IndexOf(TeamMagma, id) >= 0 ? 2 : 0; }

        public static int Equipa { get { return PlayerPrefs.GetInt("ITM_Eq_" + ITMJornada.Semana, 0); } }
        public static void Escolher(int e)
        {
            if (Equipa != 0 || e < 1 || e > 2) return;
            PlayerPrefs.SetInt("ITM_Eq_" + ITMJornada.Semana, e); PlayerPrefs.Save();
        }
        public static int PontosSemana { get { return PlayerPrefs.GetInt("ITM_EqSem_" + ITMJornada.Semana, 0); } }
        public static int Pontos(int id, int eq) { return PlayerPrefs.GetInt("ITM_EqPts_" + eq + "_" + id, 0); }
        static int EqDe(int v) { return v == ITMVariantes.EqDino ? 1 : 2; }

        public static bool Tem(int id, int v)
        {
            if (ITMProgresso.Flag("adm_ver_" + v + "_" + id)) return true;
            if (v == ITMVariantes.Sombra)
            {
                if (PlayerPrefs.GetInt("ITM_VarS_" + id, 0) == 1) return true;
                // V2.1q: vencer o ESPECTRO no modo história abre TODOS os possuídos de uma vez — menos os 2 Imponentes
                return !Imponente(id) && (PlayerPrefs.GetInt("ITM_TodosPossuidos", 0) == 1 || ITMHistoria.BiomaFeito(ITMHistoria.Biomas.Length - 1));
            }
            return Pontos(id, EqDe(v)) >= Meta || EqDe(v) == Casa(id) && ITMLoja.PilotoDesbloqueado(id);
        }

        public static int BossesVencidos(int piloto)
        {
            int n = 0;
            for (int t = 0; t < ITMTacasAB.Lista.Length; t++) if (PlayerPrefs.GetInt("ITM_BossP_" + piloto + "_" + t, 0) == 1) n++;
            return n;
        }

        public static string Como(int id, int v)
        {
            if (v == ITMVariantes.Sombra)
            {
                if (Imponente(id)) return "??? — SEGREDO";
                return "vence o ESPECTRO no modo história (Reino do Espectro): abre todos os possuídos";
            }
            int eq = EqDe(v);
            return "evento de equipas: " + Pontos(id, eq) + "/" + Meta + " pontos pela EQUIPA " + NomesEquipa[eq] + (eq == Casa(id) ? " (é a equipa de origem: vem de graça com a personagem)" : "");
        }

        // fim de cada corrida: pontos para a personagem e para a semana da equipa
        public static string Fim(ITMResultado r)
        {
            int eq = Equipa;
            if (eq == 0 || r == null || r.modo == ITMModo.Modo.ContraRelogio || r.piloto < 0) return "";
            int ganho = r.lugar == 1 ? 60 : r.lugar == 2 ? 45 : r.lugar == 3 ? 35 : 20;
            int antes = Pontos(r.piloto, eq), depois = antes + ganho;
            PlayerPrefs.SetInt("ITM_EqPts_" + eq + "_" + r.piloto, depois);
            int sAntes = PontosSemana;
            PlayerPrefs.SetInt("ITM_EqSem_" + ITMJornada.Semana, sAntes + ganho);
            if (sAntes < MetaSemana && sAntes + ganho >= MetaSemana)
            {
                ITMLoja.Ganhar(PremioSemana);
                ITMGemas.Ganhar(ITMGemas.PorSemanaEquipas, "semana de equipas");
                ITMAvisos.Mostrar("EQUIPA " + NomesEquipa[eq] + ": SEMANA COMPLETA!", "+" + PremioSemana + " moedas", ITMUI.Hex(CoresEquipa[eq]));
            }
            if (antes < Meta && depois >= Meta)
                ITMAvisos.Mostrar("VERSÃO NOVA: " + ITMElenco.Nomes[r.piloto].ToUpperInvariant(), "EQUIPA " + NomesEquipa[eq] + " desbloqueada (escolhe-a em VERSÃO)", ITMUI.Hex(CoresEquipa[eq]));
            return "EQUIPA " + NomesEquipa[eq] + " +" + ganho + (depois < Meta ? " (" + depois + "/" + Meta + ")" : "");
        }

        // V2: os Imponentes (Espectro e Magma) são SECRETOS
        public static bool Imponente(int id) { return id == 21 || id == 13; }
        public const string TituloImponente = "x:arauto do fim";   // título roxo especial do segredo

        // boss vencido (evento 5 de uma taça) com esta personagem
        public static void BossVencido(int taca, int piloto)
        {
            if (piloto < 0) return;
            PlayerPrefs.SetInt("ITM_BossP_" + piloto + "_" + taca, 1);
            // V2: a Taça do Espectro vencida pela 1.ª vez abre TODOS os possuídos (e o próprio Espectro junta-se a ti)
            if (taca == ITMTacasAB.Lista.Length - 1 && PlayerPrefs.GetInt("ITM_TodosPossuidos", 0) == 0)
            {
                PlayerPrefs.SetInt("ITM_TodosPossuidos", 1);
                ITMAvisos.Mostrar("O ESPECTRO POSSUIU TODOS!", "todas as versões POSSUÍDO estão abertas", ITMUI.Hex("B040FF"));
            }
            PlayerPrefs.Save();
        }

        // V2.1q SEGREDO DO IMPONENTE (agora no modo história): depois de venceres o Espectro, faz a corrida e o desafio da pista dele
        // (QUEDA DO ESPECTRO) com 3 ★ cada, a correr com o ESPECTRO ou com o MAGMA → versão IMPONENTE + título ARAUTO DO FIM.
        public static void EventoHistoria(int b, int p, int e, int estrelas, int piloto)
        {
            int ub = ITMHistoria.Biomas.Length - 1;
            if (!Imponente(piloto) || b != ub || p != ITMHistoria.PistaBoss(ub) || e == ITMHistoria.EventoDesbloqueio || estrelas < 3) return;
            if (!ITMHistoria.BiomaFeito(ub)) return;
            PlayerPrefs.SetInt("ITM_ImpH_" + piloto + "_" + e, 1);
            int n = 0;   // 23/12: o mapa tem 2 eventos (corrida e desafio)
            foreach (int k in new[] { 0, ITMHistoria.Desafio(ub, p) }) if (PlayerPrefs.GetInt("ITM_ImpH_" + piloto + "_" + k, 0) == 1) n++;
            if (n >= 2 && PlayerPrefs.GetInt("ITM_VarS_" + piloto, 0) == 0)
            {
                PlayerPrefs.SetInt("ITM_VarS_" + piloto, 1);
                ITMProgresso.DesbloquearTitulo(TituloImponente);
                ITMAvisos.Mostrar(ITMElenco.Nomes[piloto].ToUpperInvariant() + " IMPONENTE!", "segredo descoberto · título ARAUTO DO FIM", ITMUI.Hex("B040FF"));
            }
            PlayerPrefs.Save();
        }

        // (antigo) V2 SEGREDO DO IMPONENTE: depois de venceres a Taça do Espectro, volta a fazer os 5 eventos dela com o ESPECTRO
        // (ou com o MAGMA): ganhas a versão IMPONENTE dessa personagem e o título roxo "ARAUTO DO FIM".
        // Chamado em cada evento passado, ANTES de o marcar (só conta se o boss já tinha sido vencido antes).
        public static void EventoCom(int taca, int e, int piloto)
        {
            if (!Imponente(piloto) || taca != ITMTacasAB.Lista.Length - 1) return;
            if (!ITMTacasAB.Feito(taca, 4)) return;   // tem de ser a REPETIÇÃO da taça
            PlayerPrefs.SetInt("ITM_ImpEv_" + piloto + "_" + e, 1);
            int n = 0;
            for (int k = 0; k < 5; k++) if (PlayerPrefs.GetInt("ITM_ImpEv_" + piloto + "_" + k, 0) == 1) n++;
            if (n >= 5 && PlayerPrefs.GetInt("ITM_VarS_" + piloto, 0) == 0)
            {
                PlayerPrefs.SetInt("ITM_VarS_" + piloto, 1);
                ITMProgresso.DesbloquearTitulo(TituloImponente);
                ITMAvisos.Mostrar(ITMElenco.Nomes[piloto].ToUpperInvariant() + " IMPONENTE!", "segredo descoberto · título ARAUTO DO FIM", ITMUI.Hex("B040FF"));
            }
            PlayerPrefs.Save();
        }

        // painel do menu principal: escolher a equipa da semana / ver os pontos
        public static void Painel(RectTransform palco, float cx, float cy)
        {
            var p = ITMUI.Img(palco, "Equipas", "Sprites/painel", new Color(0.071f, 0.078f, 0.165f, 0.9f));
            ITMUI.PosC(p.rectTransform, cx, cy, 460, 150);
            int eq = Equipa;
            ITMUI.Contorno(p, eq == 0 ? ITMUI.Amarelo : ITMUI.Hex(CoresEquipa[eq]), 4f);
            var t = ITMUI.Txt(p.transform, "T", "EVENTO DE EQUIPAS · DINO vs MAGMA", 24, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.Local(t.rectTransform, 0, 46, 430, 36); ITMUI.Contorno(t, ITMUI.AzulEscuro, 2f);
            if (eq == 0)
            {
                for (int e = 1; e <= 2; e++)
                {
                    int ee = e;
                    var b = ITMUI.Botao(p.transform, "Eq" + e, "Sprites/pilula", ITMUI.Hex(CoresEquipa[e]), "EQUIPA " + NomesEquipa[e], 24, Color.white, () => { Escolher(ee); ITMSons.Compra(); Object.Destroy(p.gameObject); Painel(palco, cx, cy); });
                    ITMUI.Local((RectTransform)b.transform, e == 1 ? -105 : 105, -10, 200, 56);
                }
                var s = ITMUI.Txt(p.transform, "S", "escolhe a tua equipa desta semana", 18, Color.white, TextAnchor.MiddleCenter);
                ITMUI.Local(s.rectTransform, 0, -54, 430, 26);
            }
            else
            {
                int ps = PontosSemana;
                var s = ITMUI.Txt(p.transform, "S", "<color=#" + CoresEquipa[eq] + ">EQUIPA " + NomesEquipa[eq] + "</color>  ·  " + Mathf.Min(ps, MetaSemana) + "/" + MetaSemana + " pontos esta semana" + (ps >= MetaSemana ? " ✔" : " (+" + PremioSemana + ")"), 20, Color.white, TextAnchor.MiddleCenter);
                ITMUI.Local(s.rectTransform, 0, -2, 440, 30); ITMUI.Contorno(s, ITMUI.AzulEscuro, 2f);
                var s2 = ITMUI.Txt(p.transform, "S2", "cada personagem ganha a versão EQUIPA " + NomesEquipa[eq] + " aos " + Meta + " pontos", 17, new Color(1, 1, 1, 0.8f), TextAnchor.MiddleCenter);
                ITMUI.Local(s2.rectTransform, 0, -42, 440, 26);
            }
        }
    }

    // aspeto das versões novas: recolore a personagem, põe chifres (possuído), espinhos nas costas (equipas) e a aura
    public static class ITMVisualVersao
    {
        struct Paleta { public Color escuro, claro, brilho, pele; public float metal; }

        static Paleta De(int v, bool imponente)
        {
            if (v == ITMVariantes.Sombra)
                return imponente ? new Paleta { escuro = new Color(0.05f, 0.01f, 0.08f), claro = new Color(0.62f, 0.32f, 0.95f), brilho = new Color(0.9f, 0.35f, 1f), pele = new Color(0.45f, 0.35f, 0.6f), metal = 0.5f }
                                 : new Paleta { escuro = new Color(0.07f, 0.03f, 0.11f), claro = new Color(0.5f, 0.3f, 0.78f), brilho = new Color(0.75f, 0.25f, 1f), pele = new Color(0.55f, 0.47f, 0.66f), metal = 0.3f };
            if (v == ITMVariantes.EqDino)   // v0.9p: as cores do Dino (azul, com os óculos cor-de-rosa)
                return new Paleta { escuro = new Color(0.118f, 0.133f, 0.250f), claro = new Color(0.35f, 0.62f, 1f), brilho = new Color(1f, 0.35f, 0.62f), metal = 0.15f };
            return new Paleta { escuro = new Color(0.32f, 0.05f, 0.02f), claro = new Color(1f, 0.58f, 0.18f), brilho = new Color(1f, 0.45f, 0.08f), metal = 0.2f };
        }

        static bool Pele(Color c)
        {
            float h, s, v; Color.RGBToHSV(c, out h, out s, out v);
            return h >= 0.02f && h <= 0.12f && s >= 0.2f && s <= 0.72f && v >= 0.3f;
        }

        public static void Aplicar(GameObject go, int v, int id)
        {
            bool imponente = v == ITMVariantes.Sombra && (id == 21 || id == 13);
            var pal = De(v, imponente);
            var brilham = new List<Renderer>();
            Material base0 = null;
            foreach (var r in go.GetComponentsInChildren<Renderer>(true))
            {
                if (r == null || r is ParticleSystemRenderer || r is TrailRenderer || r.name.StartsWith("Contorno_")) continue;
                var ms = r.materials;
                bool brilha = false;
                for (int i = 0; i < ms.Length; i++)
                {
                    var m = ms[i];
                    if (m == null || m.renderQueue >= 3000) continue;
                    if (m.HasProperty("_VerMistura") && !(imponente && id == 21))   // corpo 5.6
                    { ITMPersonagens.ITMPele.Pintar(m, pal.escuro, pal.claro, 0.9f, pal.metal, v != ITMVariantes.Sombra, new Color(1f, 0.78f, 0.16f), v == ITMVariantes.EqDino ? 1f : 0f); if (base0 == null) base0 = new Material(Shader.Find("Universal Render Pipeline/Lit")) { color = pal.claro }; continue; }
                    bool bc = m.HasProperty("_BaseColor"), cc = m.HasProperty("_Color");
                    if (!bc && !cc) continue;
                    ITMPersonagens.ITMKit.DegradeParaCor(m);   // REMAKE: degradês
                    Color c = bc ? m.GetColor("_BaseColor") : m.GetColor("_Color");
                    float h, s, val; Color.RGBToHSV(c, out h, out s, out val);
                    float lum = c.r * 0.3f + c.g * 0.59f + c.b * 0.11f;
                    string nm = m.name.ToLowerInvariant();
                    bool olho = (nm.Contains("olho") && !nm.Contains("sobrolho")) || nm.Contains("pupila") || nm.Contains("iris");
                    if (imponente && id == 21)
                    {
                        // ESPECTRO IMPONENTE: as cores dele ficam; as runas e o núcleo brilham o dobro e os olhos acendem
                        if (m.HasProperty("_EmissionColor") && m.IsKeywordEnabled("_EMISSION")) { m.SetColor("_EmissionColor", m.GetColor("_EmissionColor") * 2.2f); brilha = true; }
                        if (olho && m.HasProperty("_EmissionColor")) { m.EnableKeyword("_EMISSION"); m.SetColor("_EmissionColor", new Color(0.82f, 0.45f, 1f) * 1.8f); brilha = true; }
                        if (m.HasProperty("_Metallic")) m.SetFloat("_Metallic", Mathf.Max(m.GetFloat("_Metallic"), 0.45f));
                        continue;
                    }
                    // v0.9q EQUIPA DINO: o cabelo / boné / capuz fica AMARELO (como o boné do Dino); a roupa azul
                    if (v == ITMVariantes.EqDino && (nm.Contains("cabelo") || nm.Contains("bone") || nm.Contains("veu") || nm.Contains("capuz")))
                    {
                        var am = Color.Lerp(new Color(0.85f, 0.55f, 0.05f), new Color(1f, 0.85f, 0.2f), Mathf.Clamp01(lum * 1.6f + 0.35f)); am.a = c.a;
                        if (bc) m.SetColor("_BaseColor", am);
                        if (cc) m.SetColor("_Color", am);
                        if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", 0.55f);
                        continue;
                    }
                    if (lum < 0.08f)
                    {
                        // olhos: no possuído acendem (o cabelo e o resto do preto ficam pretos)
                        if (v == ITMVariantes.Sombra && olho && m.HasProperty("_EmissionColor")) { m.EnableKeyword("_EMISSION"); m.SetColor("_EmissionColor", pal.brilho * 1.4f); brilha = true; }
                        continue;
                    }
                    Color n;
                    if (Pele(c)) { if (v != ITMVariantes.Sombra) continue; n = Color.Lerp(c, pal.pele, 0.65f); }
                    else n = Color.Lerp(pal.escuro, pal.claro, Mathf.Pow(lum, 0.9f));
                    // detalhes muito vivos (lava do Magma, visores, luzes) passam a brilhar na cor da versão
                    if (v != ITMVariantes.EqDino && val > 0.8f && s > 0.55f && m.HasProperty("_EmissionColor"))
                    {
                        m.EnableKeyword("_EMISSION"); m.SetColor("_EmissionColor", pal.brilho * 0.9f); n = Color.Lerp(n, pal.brilho, 0.6f); brilha = true;
                    }
                    n.a = c.a;
                    if (bc) m.SetColor("_BaseColor", n);
                    if (cc) m.SetColor("_Color", n);
                    if (m.HasProperty("_Metallic")) m.SetFloat("_Metallic", pal.metal);
                    if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", 0.6f);
                    if (base0 == null) base0 = m;
                }
                r.materials = ms;
                if (brilha) brilham.Add(r);
            }
            if (imponente && id == 21) ITMImponente.Montar(go);   // v0.9q: asas, ombreiras, lâminas, coroa, halo, capa
            var rig = go.GetComponent<ITMRig>();
            if (base0 != null && rig != null && !rig.plano)
            {
                if (v == ITMVariantes.Sombra) Chifres(go, rig, base0, pal, imponente, id);
                else Espinhos(go, rig, base0, pal);
            }
            if (go.GetComponent<ITMAuraDourada>() == null)
            {
                var au = go.AddComponent<ITMAuraDourada>();
                au.cor = pal.brilho; au.gema = pal.brilho; au.joias = brilham;
            }
        }

        static Bounds Limites(Transform t)
        {
            var rs = t.GetComponentsInChildren<Renderer>();
            Bounds b = new Bounds(t.position, Vector3.zero); bool tem = false;
            foreach (var r in rs) { if (r is ParticleSystemRenderer) continue; if (!tem) { b = r.bounds; tem = true; } else b.Encapsulate(r.bounds); }
            return b;
        }

        static GameObject Peca(Transform pai, Material mBase, Color cor, Color brilho, Vector3 posMundo, Quaternion rotMundo, Vector3 escMundo, Forma forma = Forma.Cone)
        {
            var g = new GameObject("VersaoPeca");
            g.layer = pai.gameObject.layer;
            g.AddComponent<MeshFilter>().sharedMesh = ITMKit.ObterMesh(forma, 0f);
            var m = new Material(mBase);
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", cor);
            if (m.HasProperty("_Color")) m.SetColor("_Color", cor);
            if (m.HasProperty("_EmissionColor")) { m.EnableKeyword("_EMISSION"); m.SetColor("_EmissionColor", brilho); }
            g.AddComponent<MeshRenderer>().sharedMaterial = m;
            g.transform.SetParent(pai, true);
            g.transform.position = posMundo; g.transform.rotation = rotMundo;
            var ls = pai.lossyScale;
            g.transform.localScale = new Vector3(escMundo.x / Mathf.Max(1e-4f, ls.x), escMundo.y / Mathf.Max(1e-4f, ls.y), escMundo.z / Mathf.Max(1e-4f, ls.z));
            return g;
        }

        // V2.1 POSSUÍDO MELHORADO, sem partículas nem materiais partilhados (a 1.ª tentativa rebentava a garagem):
        // auréola PARTIDA (5 de 6 pedaços) a rodar devagar por cima da cabeça e 2 CRISTAIS escuros a flutuar ao lado dos
        // ombros. Tudo medido pela cabeça (como os chifres) e preso à cabeça/tronco, por isso acompanha o boneco.
        static void Possesso(GameObject go, ITMRig rig, Transform cab, Bounds b, Material mBase, Paleta pal)
        {
            float hh = b.size.y, hw = Mathf.Max(b.size.x, b.size.z);
            if (hh < 1e-4f || hw < 1e-4f) return;
            var up = go.transform.up; var dir = go.transform.right; var fr = go.transform.forward;
            var piv = new GameObject("AureolaPartida").transform;
            piv.gameObject.layer = cab.gameObject.layer;
            piv.SetParent(cab, true);
            piv.position = b.center + up * (hh * 0.78f) - fr * (hw * 0.06f);
            piv.rotation = Quaternion.AngleAxis(-16f, dir) * go.transform.rotation;
            float r = hw * 0.4f;
            for (int k = 0; k < 6; k++)
            {
                if (k == 4) continue;   // falta um pedaço: está partida
                float a = k * 60f;
                Vector3 local = new Vector3(Mathf.Sin(a * Mathf.Deg2Rad) * r, (k % 2) * hh * 0.02f, Mathf.Cos(a * Mathf.Deg2Rad) * r);
                var rot = piv.rotation * Quaternion.Euler(0f, a + 90f, (k - 2) * 6f);
                Peca(piv, mBase, Color.Lerp(pal.brilho, Color.white, 0.25f), pal.brilho * 1.6f, piv.position + piv.rotation * local, rot,
                     new Vector3(r * 0.92f, hh * 0.035f, hh * 0.05f), Forma.Cubo);
            }
            piv.gameObject.AddComponent<ITMPossuidoMexe>().girar = 22f;
            var corpo = rig.tronco != null ? rig.tronco : go.transform;
            foreach (float ld in new[] { -1f, 1f })
            {
                var cp = new GameObject("CristalPossuido").transform;
                cp.gameObject.layer = corpo.gameObject.layer;
                cp.SetParent(corpo, true);
                cp.position = b.center - up * (hh * 0.85f) + dir * ld * (hw * 0.95f) - fr * (hw * 0.15f);
                cp.rotation = go.transform.rotation;
                Peca(cp, mBase, pal.escuro, pal.brilho * 0.7f, cp.position, go.transform.rotation * Quaternion.Euler(0f, 45f, ld * 12f),
                     new Vector3(hw * 0.11f, hh * 0.24f, hw * 0.11f), Forma.Cubo);
                Peca(cp, mBase, pal.escuro, pal.brilho * 0.7f, cp.position + up * (hh * 0.16f), go.transform.rotation * Quaternion.Euler(0f, 45f, 0f),
                     new Vector3(hw * 0.075f, hh * 0.1f, hw * 0.075f));
                var mx = cp.gameObject.AddComponent<ITMPossuidoMexe>(); mx.girar = 40f * ld; mx.flutuar = hh * 0.06f; mx.fase = ld;
            }
        }

        // a "bola" principal da cabeça (peça Cabeca), para a largura; se não houver, a cabeça toda
        // V2.1p: a ESFERA da cabeça (peças "Cabeca", "Cabeca_22", "Cabeca_K"...: a maior), sem orelhas, cabelo nem bonés.
        // Antes só se aceitava o nome exato "Cabeca" e no Paulo, Kuma, Santos, Paula... a caixa incluía o cabelo e as orelhas.
        static Bounds EsferaCabeca(Transform cab)
        {
            Renderer melhor = null; float vol = 0f;
            foreach (var r in cab.GetComponentsInChildren<Renderer>())
            {
                string n = r.name;
                if (!(n == "Cabeca" || n.StartsWith("Cabeca_") || n == "Cara" || n == "Elmo")) continue;
                var s = r.bounds.size; float v = s.x * s.y * s.z;
                if (v > vol) { vol = v; melhor = r; }
            }
            return melhor != null ? melhor.bounds : LimitesCabeca(cab);
        }

        static Bounds LimitesCabeca(Transform cab)
        {
            foreach (var r in cab.GetComponentsInChildren<Renderer>())
                if (r.name == "Cabeca" || r.name == "Cara" || r.name == "Elmo") return r.bounds;
            return Limites(cab);
        }

        // v0.9q: o ponto mais alto da cabeça (cabelo, boné, elmo...) numa coluna à volta de "ponto" (no plano da cabeça):
        // os chifres assentam AÍ (antes ficavam a voar quando a caixa da cabeça era maior do que a cabeça)
        static bool Topo(Transform cab, Vector3 ponto, float raio, Vector3 up, out Vector3 topo)
        {
            topo = ponto; float melhor = float.MinValue; bool achou = false;
            foreach (var mf in cab.GetComponentsInChildren<MeshFilter>())
            {
                if (mf.sharedMesh == null || mf.name.StartsWith("Versao") || mf.name.StartsWith("Imp") || mf.name.StartsWith("Contorno_")) continue;
                var vs = mf.sharedMesh.vertices; var tr = mf.transform;
                for (int i = 0; i < vs.Length; i++)
                {
                    var w = tr.TransformPoint(vs[i]);
                    var d = w - ponto; d -= up * Vector3.Dot(d, up);
                    if (d.sqrMagnitude > raio * raio) continue;
                    float h = Vector3.Dot(w, up);
                    if (h > melhor) { melhor = h; topo = w; achou = true; }
                }
            }
            if (achou) topo = ponto + up * (melhor - Vector3.Dot(ponto, up));
            return achou;
        }

        // chifres do possuído na cabeça (o Imponente leva chifres maiores e uma coroa de espinhos)
        static void Chifres(GameObject go, ITMRig rig, Material mBase, Paleta pal, bool imponente, int id)
        {
            var cab = rig.cabeca != null ? rig.cabeca : go.transform;
            var b = LimitesCabeca(cab);
            float hh = b.size.y, hw = Mathf.Max(b.size.x, b.size.z);
            var up = go.transform.up; var dir = go.transform.right;
            float k = imponente ? 1.6f : 1f;
            bool espectro = id == 21;
            float alto = hh * 0.42f * k;
            if (!espectro) foreach (float ld in new[] { -1f, 1f })
            {
                var col = b.center + dir * ld * hw * 0.22f;
                Vector3 topo;
                if (!Topo(cab, col, hw * 0.1f, up, out topo)) topo = b.center + up * (hh * 0.30f) + dir * ld * hw * 0.24f;
                topo -= up * (alto * 0.18f);   // enterra um pouco a base (fica "a sair" do cabelo)
                var rot = Quaternion.AngleAxis(-ld * 24f, go.transform.forward) * go.transform.rotation;
                Peca(cab, mBase, pal.escuro, pal.brilho * 0.25f, topo, rot, new Vector3(hw * 0.16f, alto, hw * 0.16f));
                if (!imponente)
                {
                    // V2: chifre CURVO — uma segunda ponta dobrada para fora e para trás, com a ponta a brilhar
                    var rot2 = Quaternion.AngleAxis(-ld * 34f, go.transform.forward) * Quaternion.AngleAxis(-28f, go.transform.right) * go.transform.rotation;
                    Peca(cab, mBase, pal.escuro, pal.brilho * 0.6f, topo + (rot * Vector3.up) * (alto * 0.72f), rot2, new Vector3(hw * 0.1f, alto * 0.62f, hw * 0.1f));
                }
            }
            if (!imponente && !espectro) Possesso(go, rig, cab, b, mBase, pal);
            if (!imponente || espectro) return;
            Vector3 meio;
            if (!Topo(cab, b.center, hw * 0.12f, up, out meio)) meio = b.center + up * (hh * 0.4f);
            for (int i = 0; i < 5; i++)   // coroa de espinhos a brilhar
            {
                float a = (i - 2) * 22f;
                var rot = Quaternion.AngleAxis(a, go.transform.forward) * go.transform.rotation;
                Peca(cab, mBase, pal.claro, pal.brilho * 1.2f, meio - up * (hh * 0.04f) + dir * ((i - 2) * hw * 0.11f) - go.transform.forward * hw * 0.12f, rot, new Vector3(hw * 0.08f, hh * 0.22f, hw * 0.08f));
            }
        }

        // espinhos nas costas, na cor da equipa (Dino: AMARELOS como os do Dino; Magma: laranja a brilhar como chamas)
        static void Espinhos(GameObject go, ITMRig rig, Material mBase, Paleta pal)
        {
            bool dino = pal.brilho.r > 0.9f && pal.brilho.b > 0.5f;
            var pai = rig.tronco != null ? rig.tronco : go.transform;
            var up = go.transform.up; var fr = go.transform.forward;
            // v0.9q: pelas peças do TRONCO (antes era o corpo todo: com asas ou cauda os espinhos iam parar fora do corpo)
            Bounds b = new Bounds(); bool tem = false;
            foreach (Transform ch in pai)
            {
                var r = ch.GetComponent<Renderer>(); if (r == null || ch.name.StartsWith("Contorno_")) continue;
                if (!tem) { b = r.bounds; tem = true; } else b.Encapsulate(r.bounds);
            }
            if (!tem) b = Limites(go.transform);
            float H = Limites(go.transform).size.y, D = Mathf.Abs(Vector3.Dot(b.size, new Vector3(Mathf.Abs(fr.x), Mathf.Abs(fr.y), Mathf.Abs(fr.z))));
            float bh = b.size.y;
            { var corpo = Limites(go.transform); var dr = go.transform.right; b.center += dr * Vector3.Dot(corpo.center - b.center, dr); }   // centrado de lado pelo corpo
            var corEsp = dino ? new Color(1f, 0.8f, 0.12f) : pal.claro;
            var brEsp = dino ? new Color(0.25f, 0.18f, 0f) : pal.brilho * 0.5f;
            int n = dino ? 4 : 3;
            // quem já tem espinhos/crista (Dragão, Gavião...): na Equipa Dino ficam AMARELOS e não leva espinhos extra
            bool jaTem = false;
            foreach (var r in go.GetComponentsInChildren<Renderer>())
            {
                string rn = r.name;
                if (!(rn.StartsWith("Espinho") || rn.StartsWith("CaudaEsp") || rn.StartsWith("Crista"))) continue;
                jaTem = true;
                if (dino) { var m = r.material; if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", corEsp); if (m.HasProperty("_Color")) m.SetColor("_Color", corEsp); }
            }
            if (jaTem) n = 0;
            for (int i = 0; i < n; i++)
            {
                float f = 0.25f + i * (0.55f / n);
                Vector3 pos = b.center + up * (b.min.y - b.center.y + bh * f) - fr * (D * 0.45f);
                var rot = Quaternion.AngleAxis(-40f, go.transform.right) * go.transform.rotation;
                Peca(pai, mBase, corEsp, brEsp, pos, rot, new Vector3(H * 0.07f, H * 0.12f * (i == n / 2 ? 1.25f : 1f), H * 0.07f));
            }
            if (dino && rig.cabeca != null) Oculos(go, rig.cabeca, mBase);
        }

        // o ponto mais à FRENTE da personagem numa linha (para os óculos assentarem na cara e não ficarem a flutuar)
        static bool Frente(Transform raiz, Vector3 ponto, float raio, Vector3 fr, out float melhor)
        {
            melhor = float.MinValue; bool achou = false;
            foreach (var mf in raiz.GetComponentsInChildren<MeshFilter>())
            {
                if (mf.sharedMesh == null || mf.name.StartsWith("Versao") || mf.name.StartsWith("Imp") || mf.name.StartsWith("Contorno_")) continue;
                var vs = mf.sharedMesh.vertices; var tr = mf.transform;
                for (int i = 0; i < vs.Length; i++)
                {
                    var w = tr.TransformPoint(vs[i]); var d = w - ponto; d -= fr * Vector3.Dot(d, fr);
                    if (d.sqrMagnitude > raio * raio) continue;
                    float h = Vector3.Dot(w, fr); if (h > melhor) { melhor = h; achou = true; }
                }
            }
            return achou;
        }

        // v0.9q ÓCULOS DA EQUIPA DINO (como os do Dino: aro cor-de-rosa e lentes pretas): procurados os OLHOS em toda a
        // personagem (a Coxinha tem a cara na barriga), do tamanho dos olhos (antes a Francesinha ficava com uns óculos
        // do tamanho da cabeça) e encostados à frente da cara (antes flutuavam à frente dos capacetes)
        static void Oculos(GameObject go, Transform cab, Material mBase)
        {
            var fr = go.transform.forward; var dir = go.transform.right; var up = go.transform.up; var rot = go.transform.rotation;
            Bounds eb = new Bounds(); bool tem = false; Transform pai = cab;
            // V2.1r: procura os olhos PRIMEIRO na cabeça; só se lá não houver é que procura no corpo todo (Coxinha).
            // O João o Limpo tem um patinho ao ombro com olhos ("HD_PatoOlho") e os óculos ficavam enormes, entre a cara
            // e o pato, a flutuar.
            for (int passo = 0; passo < 2 && !tem; passo++)
                foreach (var r in (passo == 0 ? cab : go.transform).GetComponentsInChildren<Renderer>())
                {
                    var m = r.sharedMaterial; if (m == null || r.name.StartsWith("Contorno_") || r.name.StartsWith("HD_Pato") || r.name.StartsWith("Versao")) continue;
                    string nm = m.name.ToLowerInvariant();
                    bool olho = (nm.Contains("olho") && !nm.Contains("sobrolho")) || nm.Contains("pupila") || nm.Contains("iris");
                    if (!olho || r.bounds.size.magnitude < 0.01f) continue;
                    if (!tem) { eb = r.bounds; tem = true; pai = r.transform.parent != null ? r.transform.parent : cab; } else eb.Encapsulate(r.bounds);
                }
            bool olhosNaCabeca = tem && pai.IsChildOf(cab);
            if (!tem)   // capacete sem olhos à vista (Team Dino/Magma Guy): os óculos vão por cima da viseira
                foreach (var r in cab.GetComponentsInChildren<Renderer>())
                    if (r.name.StartsWith("Viseira") || r.name.StartsWith("Visor")) { if (!tem) { eb = r.bounds; tem = true; } else eb.Encapsulate(r.bounds); }
            var hb = EsferaCabeca(cab); float hw = Mathf.Min(Mathf.Max(hb.size.x, hb.size.z), hb.size.y * 1.4f);
            Vector3 absDir = new Vector3(Mathf.Abs(dir.x), Mathf.Abs(dir.y), Mathf.Abs(dir.z));
            float larg, alt; Vector3 c;
            if (tem)
            {
                float vao = Vector3.Dot(eb.size, absDir);
                larg = Mathf.Clamp(vao * 1.2f, hw * 0.3f, hw * 0.7f);   // V2.1p: no máx. 70 % da cabeça (eram 85 %: o Cria ficava com uma máscara)
                alt = Mathf.Clamp(Vector3.Dot(eb.size, new Vector3(Mathf.Abs(up.x), Mathf.Abs(up.y), Mathf.Abs(up.z))) * 1.15f, larg * 0.28f, larg * 0.45f);
                c = eb.center;
            }
            else { larg = hw * 0.6f; alt = larg * 0.34f; c = hb.center + up * (hb.size.y * 0.06f); }
            // encosta à superfície mais à frente naquela zona (capacetes, visores, focinhos)
            float frente;
            // v0.9u: com olhos, os óculos ficam à frente dos olhos e nunca vão parar à pala de um boné (Cria do Rio)
            float frenteOlhos = tem ? Vector3.Dot(c, fr) + Vector3.Dot(eb.extents, new Vector3(Mathf.Abs(fr.x), Mathf.Abs(fr.y), Mathf.Abs(fr.z))) : 0f;
            if (Frente(olhosNaCabeca ? cab : go.transform, c, larg * 0.5f, fr, out frente) && (!tem || frente - frenteOlhos < hw * 0.08f)) c += fr * (frente - Vector3.Dot(c, fr) + hw * 0.015f);
            else if (tem) c += fr * (frenteOlhos - Vector3.Dot(c, fr) + hw * 0.02f);
            else c += fr * (hw * 0.5f);
            var rosa = new Color(1f, 0.35f, 0.62f); var preto = new Color(0.05f, 0.05f, 0.07f);
            float esp = Mathf.Max(0.01f, hw * 0.035f);
            Lente(pai, mBase, c, rot, new Vector3(larg, alt, esp), rosa);                                                        // aro
            foreach (float ld in new[] { -1f, 1f })
                Lente(pai, mBase, c + dir * ld * larg * 0.24f + fr * esp * 0.4f, rot, new Vector3(larg * 0.4f, alt * 0.66f, esp), preto);   // lentes
            Lente(pai, mBase, c + up * alt * 0.28f + fr * esp * 0.7f, rot, new Vector3(larg * 0.85f, alt * 0.1f, esp * 0.5f), new Color(1f, 0.7f, 0.85f));   // brilho
            // V2.1p HASTES CURTAS: saem do aro direto para trás e entram na cabeça logo ali (15 % do raio para dentro).
            // Antes iam até à "orelha" calculada pela caixa da cabeça e ficavam barras cor-de-rosa a voar ao lado da cara
            // (Kuma, Paulo, João o Sujo, Cria do Rio... em todas as personagens da EQUIPA DINO).
            float ex = Mathf.Max(0.01f, Vector3.Dot(hb.extents, absDir));
            float ez = Mathf.Max(0.01f, Vector3.Dot(hb.extents, new Vector3(Mathf.Abs(fr.x), Mathf.Abs(fr.y), Mathf.Abs(fr.z))));
            float frenteC = Vector3.Dot(c - hb.center, fr);                       // a que distância do centro da cabeça está o aro
            float xa = Mathf.Min(larg * 0.5f, ex * 0.95f);
            float sup = ez * Mathf.Sqrt(Mathf.Max(0f, 1f - (xa / ex) * (xa / ex)));   // superfície da cabeça atrás da ponta do aro
            float comp = Mathf.Clamp(frenteC - sup + ez * 0.15f, esp * 3f, ez * 0.9f);
            foreach (float ld in new[] { -1f, 1f })
            {
                Lente(pai, mBase, c + dir * ld * larg * 0.5f - fr * esp, rot, new Vector3(esp * 1.2f, alt * 0.55f, esp * 2f), rosa);   // dobradiça
                var p0 = c + dir * ld * larg * 0.48f + up * alt * 0.2f - fr * esp;
                Lente(pai, mBase, p0 - fr * (comp * 0.5f), rot, new Vector3(esp * 0.9f, alt * 0.16f, comp), rosa);
            }
        }

        static void Lente(Transform pai, Material mBase, Vector3 pos, Quaternion rot, Vector3 esc, Color cor)
        {
            var g = GameObject.CreatePrimitive(PrimitiveType.Cube);
            Object.Destroy(g.GetComponent<Collider>());
            g.name = "VersaoOculos"; g.layer = pai.gameObject.layer;
            var m = new Material(mBase);
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", cor);
            if (m.HasProperty("_Color")) m.SetColor("_Color", cor);
            if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", 0.85f);
            g.GetComponent<Renderer>().sharedMaterial = m;
            g.transform.SetParent(pai, true); g.transform.position = pos; g.transform.rotation = rot;
            var ls = pai.lossyScale; g.transform.localScale = new Vector3(esc.x / Mathf.Max(1e-4f, ls.x), esc.y / Mathf.Max(1e-4f, ls.y), esc.z / Mathf.Max(1e-4f, ls.z));
        }
    }
}
