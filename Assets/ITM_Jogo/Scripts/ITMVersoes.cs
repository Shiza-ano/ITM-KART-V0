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
        public static readonly string[] CoresEquipa = { "FFFFFF", "4CD964", "FF7A1A" };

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
            if (v == ITMVariantes.Sombra) return PlayerPrefs.GetInt("ITM_VarS_" + id, 0) == 1;
            return Pontos(id, EqDe(v)) >= Meta;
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
                if (id == 21) return "vence os 5 bosses com o Espectro (" + BossesVencidos(21) + "/5)";
                return "vence o boss ESPECTRO (Taça Mónaco) com esta personagem";
            }
            int eq = EqDe(v);
            return "evento de equipas: " + Pontos(id, eq) + "/" + Meta + " pontos pela EQUIPA " + NomesEquipa[eq];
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
                ITMAvisos.Mostrar("EQUIPA " + NomesEquipa[eq] + ": SEMANA COMPLETA!", "+" + PremioSemana + " moedas", ITMUI.Hex(CoresEquipa[eq]));
            }
            if (antes < Meta && depois >= Meta)
                ITMAvisos.Mostrar("VERSÃO NOVA: " + ITMElenco.Nomes[r.piloto].ToUpperInvariant(), "EQUIPA " + NomesEquipa[eq] + " desbloqueada (escolhe-a em VERSÃO)", ITMUI.Hex(CoresEquipa[eq]));
            return "EQUIPA " + NomesEquipa[eq] + " +" + ganho + (depois < Meta ? " (" + depois + "/" + Meta + ")" : "");
        }

        // boss vencido (evento 5 de uma taça) com esta personagem
        public static void BossVencido(int taca, int piloto)
        {
            if (piloto < 0) return;
            PlayerPrefs.SetInt("ITM_BossP_" + piloto + "_" + taca, 1);
            if (taca == ITMTacasAB.Lista.Length - 1 && piloto != 21 && PlayerPrefs.GetInt("ITM_VarS_" + piloto, 0) == 0)
            {
                PlayerPrefs.SetInt("ITM_VarS_" + piloto, 1);
                ITMAvisos.Mostrar("O ESPECTRO POSSUIU " + ITMElenco.Nomes[piloto].ToUpperInvariant() + "!", "versão " + ITMVariantes.Nome(piloto, ITMVariantes.Sombra) + " desbloqueada", ITMUI.Hex("B040FF"));
            }
            if (piloto == 21 && BossesVencidos(21) >= ITMTacasAB.Lista.Length && PlayerPrefs.GetInt("ITM_VarS_21", 0) == 0)
            {
                PlayerPrefs.SetInt("ITM_VarS_21", 1);
                ITMAvisos.Mostrar("ESPECTRO IMPONENTE!", "a forma final do Espectro é tua", ITMUI.Hex("B040FF"));
            }
            PlayerPrefs.Save();
        }

        // painel do menu principal: escolher a equipa da semana / ver os pontos
        public static void Painel(RectTransform palco, float cx, float cy)
        {
            var p = ITMUI.Img(palco, "Equipas", "Sprites/painel", new Color(0.05f, 0.07f, 0.25f, 0.9f));
            ITMUI.PosC(p.rectTransform, cx, cy, 460, 150);
            int eq = Equipa;
            ITMUI.Contorno(p, eq == 0 ? ITMUI.Hex("FFD23F") : ITMUI.Hex(CoresEquipa[eq]), 4f);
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
                return new Paleta { escuro = new Color(0.04f, 0.1f, 0.38f), claro = new Color(0.35f, 0.62f, 1f), brilho = new Color(1f, 0.35f, 0.62f), metal = 0.15f };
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
                    bool bc = m.HasProperty("_BaseColor"), cc = m.HasProperty("_Color");
                    if (!bc && !cc) continue;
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

        static void Peca(Transform pai, Material mBase, Color cor, Color brilho, Vector3 posMundo, Quaternion rotMundo, Vector3 escMundo)
        {
            var g = new GameObject("VersaoPeca");
            g.layer = pai.gameObject.layer;
            g.AddComponent<MeshFilter>().sharedMesh = ITMKit.ObterMesh(Forma.Cone, 0f);
            var m = new Material(mBase);
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", cor);
            if (m.HasProperty("_Color")) m.SetColor("_Color", cor);
            if (m.HasProperty("_EmissionColor")) { m.EnableKeyword("_EMISSION"); m.SetColor("_EmissionColor", brilho); }
            g.AddComponent<MeshRenderer>().sharedMaterial = m;
            g.transform.SetParent(pai, true);
            g.transform.position = posMundo; g.transform.rotation = rotMundo;
            var ls = pai.lossyScale;
            g.transform.localScale = new Vector3(escMundo.x / Mathf.Max(1e-4f, ls.x), escMundo.y / Mathf.Max(1e-4f, ls.y), escMundo.z / Mathf.Max(1e-4f, ls.z));
        }

        // chifres do Espectro na cabeça (o Imponente leva chifres maiores e uma coroa de espinhos)
        static void Chifres(GameObject go, ITMRig rig, Material mBase, Paleta pal, bool imponente, int id)
        {
            var cab = rig.cabeca != null ? rig.cabeca : go.transform;
            var b = Limites(cab);
            float hh = b.size.y, hw = Mathf.Max(b.size.x, b.size.z);
            var up = go.transform.up; var dir = go.transform.right;
            Vector3 topo = b.center + up * (hh * 0.30f);
            float k = imponente ? 1.6f : 1f;
            bool espectro = imponente && id == 21;
            if (!espectro) foreach (float ld in new[] { -1f, 1f })
            {
                var rot = Quaternion.AngleAxis(-ld * 24f, go.transform.forward) * go.transform.rotation;
                Peca(cab, mBase, pal.escuro, pal.brilho * 0.25f, topo + dir * ld * hw * 0.24f, rot, new Vector3(hw * 0.16f, hh * 0.42f * k, hw * 0.16f));
            }
            if (!imponente) return;
            for (int i = 0; i < 5; i++)   // coroa de espinhos a brilhar
            {
                float a = (i - 2) * 22f;
                var rot = Quaternion.AngleAxis(a, go.transform.forward) * go.transform.rotation;
                Peca(cab, mBase, pal.claro, pal.brilho * 1.2f, topo + up * (hh * 0.06f) + dir * ((i - 2) * hw * 0.11f) - go.transform.forward * hw * 0.12f, rot, new Vector3(hw * 0.08f, hh * 0.22f, hw * 0.08f));
            }
        }

        // espinhos nas costas, na cor da equipa (Dino: verdes; Magma: laranja a brilhar como chamas)
        static void Espinhos(GameObject go, ITMRig rig, Material mBase, Paleta pal)
        {
            var b = Limites(go.transform);
            var pai = rig.tronco != null ? rig.tronco : go.transform;
            var up = go.transform.up; var fr = go.transform.forward;
            float H = b.size.y, D = b.size.z;
            for (int i = 0; i < 3; i++)
            {
                float f = 0.48f + i * 0.12f;
                Vector3 pos = new Vector3(b.center.x, b.min.y + H * f, b.center.z) - fr * (D * 0.42f);
                var rot = Quaternion.AngleAxis(-40f, go.transform.right) * go.transform.rotation;
                Peca(pai, mBase, pal.claro, pal.brilho * 0.5f, pos, rot, new Vector3(H * 0.07f, H * 0.12f * (i == 1 ? 1.25f : 1f), H * 0.07f));
            }
            // Equipa Dino: os óculos de sol cor-de-rosa do Dino
            if (pal.brilho.r > 0.9f && pal.brilho.b > 0.5f && rig.cabeca != null)
            {
                var hb = Limites(rig.cabeca); float hw = Mathf.Max(hb.size.x, hb.size.z);
                var fr2 = go.transform.forward; var dir = go.transform.right;
                Vector3 c = hb.center + go.transform.up * (hb.size.y * 0.08f) + fr2 * (hb.size.z * 0.5f);
                Lente(rig.cabeca, mBase, c, go.transform.rotation, new Vector3(hw * 0.95f, hb.size.y * 0.07f, hw * 0.06f), new Color(1f, 0.35f, 0.62f));
                foreach (float ld in new[] { -1f, 1f })
                    Lente(rig.cabeca, mBase, c + dir * ld * hw * 0.22f + fr2 * hw * 0.02f, go.transform.rotation, new Vector3(hw * 0.36f, hb.size.y * 0.16f, hw * 0.05f), new Color(0.06f, 0.06f, 0.08f));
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
