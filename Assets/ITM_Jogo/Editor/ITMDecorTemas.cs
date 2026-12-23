using UnityEngine;

namespace ITMJogo.Editor
{
    // Objetos próprios de cada tema + peças partilhadas (caixas com UV em metros, árvores, carros, colisores).
    static partial class ITMDecor
    {
        static partial void ObjetoTemaParcial(Transform raiz, Juntador j, O o, string tema, ref bool feito)
        {
            feito = ObjetoComum(raiz, j, o) || ObjetoGenerico(raiz, j, o) || ObjetoColgaia(raiz, j, o) || ObjetoPorto(raiz, j, o) || ObjetoPizzaria(raiz, j, o);
        }

        static bool ObjetoComum(Transform raiz, Juntador j, O o)
        {
            if (o.t.StartsWith("malha:")) { MalhaTeste(raiz, o, o.t.Substring(6)); return true; }
            switch (o.t)
            {
                case "arvore": Arvore(j, o); return true;
                case "pinheiro": Pinheiro(j, o); return true;
                case "carro": Carro(j, o); return true;
                case "banco": Banco(j, o); return true;
            }
            return false;
        }

        // v0.8 TESTE (estilo novo): peça feita no Blender (Resources/ITM_Teste/<nome>.bytes), carregada ao arrancar
        // pelo ITMMalhaTeste. cor: bits 0-23 = tinta (0 = sem tinta), bit 25 = com colisor.
        static void MalhaTeste(Transform raiz, O o, string nome)
        {
            var g = Grupo(raiz, "Malha_" + nome, o.x, o.y, o.z, o.yaw);
            g.localScale = new Vector3(o.sx == 0 ? 1 : o.sx, o.sy == 0 ? 1 : o.sy, o.sz == 0 ? 1 : o.sz);
            g.gameObject.layer = LayerAmbiente;
            var mt = g.gameObject.AddComponent<ITMJogo.ITMMalhaTeste>();
            mt.nome = nome;
            mt.colide = (o.cor & (1 << 25)) != 0;
            int rgb = o.cor & 0xFFFFFF;
            if (rgb != 0) mt.tinta = new Color(((rgb >> 16) & 255) / 255f, ((rgb >> 8) & 255) / 255f, (rgb & 255) / 255f);
        }

        // ------------------------------------------------------------ peças base
        // Caixa com a base em y = 0 e UV em metros (tu × tv por repetição da textura): as texturas de fachada
        // ficam com o tamanho certo seja qual for o tamanho do prédio.
        public static Mesh CaixaUV(Vector3 tam, float tu, float tv, bool topo = true, bool fundo = false)
        {
            float x = tam.x * 0.5f, y = tam.y, z = tam.z * 0.5f;
            var v = new System.Collections.Generic.List<Vector3>();
            var uv = new System.Collections.Generic.List<Vector2>();
            var tri = new System.Collections.Generic.List<int>();
            System.Action<Vector3, Vector3, Vector3, Vector3, float, float> face = (a, b, c, d, lu, lv) =>
            {
                int k = v.Count;
                v.Add(a); v.Add(b); v.Add(c); v.Add(d);
                uv.Add(new Vector2(0, 0)); uv.Add(new Vector2(lu / tu, 0)); uv.Add(new Vector2(lu / tu, lv / tv)); uv.Add(new Vector2(0, lv / tv));
                tri.Add(k); tri.Add(k + 2); tri.Add(k + 1); tri.Add(k); tri.Add(k + 3); tri.Add(k + 2);
            };
            // a, b em baixo (esq→dir visto de fora), c, d em cima
            face(new Vector3(-x, 0, -z), new Vector3(x, 0, -z), new Vector3(x, y, -z), new Vector3(-x, y, -z), tam.x, y); // -z
            face(new Vector3(x, 0, z), new Vector3(-x, 0, z), new Vector3(-x, y, z), new Vector3(x, y, z), tam.x, y);     // +z
            face(new Vector3(x, 0, -z), new Vector3(x, 0, z), new Vector3(x, y, z), new Vector3(x, y, -z), tam.z, y);     // +x
            face(new Vector3(-x, 0, z), new Vector3(-x, 0, -z), new Vector3(-x, y, -z), new Vector3(-x, y, z), tam.z, y); // -x
            if (topo) face(new Vector3(-x, y, -z), new Vector3(x, y, -z), new Vector3(x, y, z), new Vector3(-x, y, z), tam.x, tam.z);
            if (fundo) face(new Vector3(-x, 0, z), new Vector3(x, 0, z), new Vector3(x, 0, -z), new Vector3(-x, 0, -z), tam.x, tam.z);
            var m = new Mesh { name = "CaixaUV" };
            m.SetVertices(v); m.SetUVs(0, uv); m.SetTriangles(tri, 0);
            m.RecalculateNormals(); m.RecalculateBounds();
            return m;
        }

        // Telhado de duas águas ao longo de x (comprimento c, largura l, altura h), base em y = 0.
        public static Mesh Telhado(float c, float l, float h, float tu)
        {
            float x = c * 0.5f, z = l * 0.5f;
            float inc = Mathf.Sqrt(z * z + h * h);
            var m = new Mesh { name = "Telhado" };
            m.vertices = new[]
            {
                new Vector3(-x, 0, -z), new Vector3(x, 0, -z), new Vector3(x, h, 0), new Vector3(-x, h, 0),   // água sul
                new Vector3(x, 0, z), new Vector3(-x, 0, z), new Vector3(-x, h, 0), new Vector3(x, h, 0),     // água norte
                new Vector3(-x, 0, z), new Vector3(-x, 0, -z), new Vector3(-x, h, 0),                          // empena oeste
                new Vector3(x, 0, -z), new Vector3(x, 0, z), new Vector3(x, h, 0),                             // empena este
            };
            m.uv = new[]
            {
                new Vector2(0, 0), new Vector2(c / tu, 0), new Vector2(c / tu, inc / tu), new Vector2(0, inc / tu),
                new Vector2(0, 0), new Vector2(c / tu, 0), new Vector2(c / tu, inc / tu), new Vector2(0, inc / tu),
                new Vector2(0, 0), new Vector2(l / tu, 0), new Vector2(l / tu * 0.5f, h / tu),
                new Vector2(0, 0), new Vector2(l / tu, 0), new Vector2(l / tu * 0.5f, h / tu),
            };
            m.triangles = new[] { 0, 2, 1, 0, 3, 2, 4, 6, 5, 4, 7, 6, 8, 10, 9, 11, 13, 12 };
            m.RecalculateNormals(); m.RecalculateBounds();
            return m;
        }

        // Colisor invisível (caixa) para os karts não atravessarem prédios.
        public static void Bloqueio(Transform pai, string nome, Vector3 centro, Quaternion rot, Vector3 tam)
        {
            var g = new GameObject(nome);
            g.transform.SetParent(pai, false);
            g.transform.localPosition = centro;
            g.transform.localRotation = rot;
            g.layer = LayerAmbiente;
            g.AddComponent<BoxCollider>().size = tam;
            GameObjectUtility_Static(g);
        }

        static void GameObjectUtility_Static(GameObject g)
        {
            UnityEditor.GameObjectUtility.SetStaticEditorFlags(g, UnityEditor.StaticEditorFlags.BatchingStatic);
        }

        static Matrix4x4 TRS(Vector3 p, Quaternion r, Vector3 s) { return Matrix4x4.TRS(p, r, s); }

        // ------------------------------------------------------------ peças partilhadas
        // 21/12 (noite): árvores, palmeiras e pinheiros dos pacotes da Asset Store do Augusto (kr_pk_*.bytes, só no PC dele por
        // causa da licença — não estão no GitHub). Se faltarem, ficam as antigas feitas de formas simples.
        static int Sorte(O o, int n) { return Mathf.Abs(Mathf.RoundToInt(o.x * 7.3f) * 31 + Mathf.RoundToInt(o.z * 5.1f) * 17) % n; }
        static readonly System.Collections.Generic.Dictionary<string, bool> temPlanta = new System.Collections.Generic.Dictionary<string, bool>();
        static bool Planta(Juntador j, O o, string nome, float altura, float larg = 1f)
        {
            bool tem;
            if (!temPlanta.TryGetValue(nome, out tem)) temPlanta[nome] = tem = System.IO.File.Exists("Assets/ITM_Jogo/Resources/ITM_Teste/kr_" + nome + ".bytes");
            if (!tem) return false;
            var d = ITMEstiloNovo.Malha("kr_" + nome); if (d == null || d.malha == null) return false;
            float k = Sorte(o, 101) / 100f, e = altura * (0.88f + 0.3f * k) / Mathf.Max(0.1f, d.malha.bounds.size.y);
            var mtx = TRS(new Vector3(o.x, o.y - 0.08f, o.z), Yaw(o.yaw + k * 360f), new Vector3(e * larg, e, e * larg));
            if (nome.StartsWith("pk_palma")) mtx = mtx * Matrix4x4.Translate(-PeDoTronco(nome, d.malha));   // 23/12: as palmeiras inclinadas estavam centradas pela copa (o tronco nascia na estrada)
            for (int i = 0; i < d.malha.subMeshCount && i < d.materiais.Length; i++)
            {
                string mn = d.materiais[i]; bool alfa = mn.StartsWith("ta_");
                var m = Mat("KR_" + mn, Color.white, "Assets/ITM_Jogo/Resources/ITM_Teste/kr_" + mn + ".png", 0.08f, null, null, alfa);
                if (alfa && m.GetFloat("_Cutoff") != 0.4f) { m.SetFloat("_Cutoff", 0.4f); m.SetFloat("_SpecularHighlights", 0f); m.EnableKeyword("_SPECULARHIGHLIGHTS_OFF"); UnityEditor.EditorUtility.SetDirty(m); }
                j.Add(d.malha, mtx, m, i);
            }
            return true;
        }

        static readonly System.Collections.Generic.Dictionary<string, Vector3> peTronco = new System.Collections.Generic.Dictionary<string, Vector3>();
        static Vector3 PeDoTronco(string nome, Mesh m)
        {
            Vector3 c; if (peTronco.TryGetValue(nome, out c)) return c;
            float lim = m.bounds.min.y + m.bounds.size.y * 0.05f; int n = 0; c = Vector3.zero;
            foreach (var v in m.vertices) if (v.y < lim) { c += v; n++; }
            c = n > 0 ? c / n : Vector3.zero; c.y = 0f; peTronco[nome] = c; return c;
        }

        static void Pinheiro(Juntador j, O o)
        {
            // s = (largura, altura, -), cor = 1 com neve
            string nv = o.cor == 1 ? "neve" : "";
            if (Planta(j, o, "pk_pinho" + nv + (o.sy > 16f ? 3 : o.sy > 10f ? 2 : 1), o.sy, 1.35f)) return;
            var p = new Vector3(o.x, o.y, o.z); float h = o.sy, l = Mathf.Max(o.sx, h * 0.45f);
            j.Add(malhaCilindro, TRS(p + Vector3.up * h * 0.1f, Quaternion.identity, new Vector3(l * 0.14f, h * 0.1f, l * 0.14f)), MatGenerico(0x5A3A22, null));
            for (int i = 0; i < 3; i++) j.Add(Cone(), TRS(p + Vector3.up * h * (0.36f + i * 0.24f), Quaternion.identity, new Vector3(l * (1f - i * 0.25f), h * 0.36f, l * (1f - i * 0.25f))), MatGenerico(o.cor == 1 ? 0xDCE8F2 : 0x2E5A2A, null));
        }

        static void Arvore(Juntador j, O o)
        {
            var p = new Vector3(o.x, o.y, o.z);
            float s = o.sy;
            if (Planta(j, o, "pk_tree0" + (1 + Sorte(o, 4)), 7.6f * s)) return;
            var tronco = Mat("Tronco", new Color(0.55f, 0.42f, 0.27f), null, 0.1f);
            int tom = rnd.Next(3);
            var folha = Mat("Copa_" + tom, new[] { new Color(0.24f, 0.52f, 0.2f), new Color(0.3f, 0.6f, 0.22f), new Color(0.2f, 0.45f, 0.24f) }[tom], null, 0.1f);
            j.Add(malhaCilindro, TRS(p + Vector3.up * 1.6f * s, Quaternion.identity, new Vector3(0.45f, 1.6f, 0.45f) * s), tronco);
            var rot = Yaw(o.yaw);
            j.Add(malhaEsfera, TRS(p + Vector3.up * 4.4f * s, rot, new Vector3(4.6f, 3.6f, 4.4f) * s), folha);
            j.Add(malhaEsfera, TRS(p + rot * new Vector3(1.3f, 5.4f, 0.4f) * s, rot, new Vector3(3.2f, 2.8f, 3.0f) * s), folha);
            j.Add(malhaEsfera, TRS(p + rot * new Vector3(-1.1f, 5.6f, -0.6f) * s, rot, new Vector3(3.0f, 2.6f, 3.2f) * s), folha);
        }

        static void Banco(Juntador j, O o)
        {
            var p = new Vector3(o.x, o.y, o.z); var r = Yaw(o.yaw);
            var madeira = Mat("MadeiraBanco", new Color(0.62f, 0.42f, 0.24f), null, 0.2f);
            var ferro = Mat("Metal", new Color(0.22f, 0.24f, 0.27f), null, 0.6f, null, null, false, 0.6f);
            j.Add(malhaCubo, TRS(p + r * new Vector3(0, 0.45f, 0), r, new Vector3(2.2f, 0.08f, 0.6f)), madeira);
            j.Add(malhaCubo, TRS(p + r * new Vector3(0, 0.85f, 0.28f), r * Quaternion.Euler(-12, 0, 0), new Vector3(2.2f, 0.4f, 0.06f)), madeira);
            foreach (float l in new[] { -0.95f, 0.95f })
                j.Add(malhaCubo, TRS(p + r * new Vector3(l, 0.22f, 0), r, new Vector3(0.08f, 0.45f, 0.55f)), ferro);
        }

        static readonly Color[] CoresCarros =
        {
            new Color(0.85f, 0.15f, 0.15f), new Color(0.95f, 0.95f, 0.95f), new Color(0.15f, 0.2f, 0.25f),
            new Color(0.2f, 0.35f, 0.75f), new Color(0.65f, 0.67f, 0.7f), new Color(0.95f, 0.75f, 0.15f),
        };

        // v0.9t: os carros estacionados passam a ser os do Car Kit do Kenney (CC0): sedan, desportivos, SUV, táxi, polícia,
        // carrinha (Ferramentas/kenney/kr.py --carros -> kc_<nome>.bytes). A pintura (submalha "p_") muda de cor de carro
        // para carro; os vidros (w_) ficam escuros. Se faltar a malha, fica o carro de caixas de antes.
        static readonly string[] CarrosKenney = { "sedan", "sedanSports", "hatchbackSports", "suv", "suvLuxury", "taxi", "police", "van" };
        static void Carro(Juntador j, O o)
        {
            int c = Mathf.Abs(o.cor & 0xFFFFFF);
            var d = ITMJogo.ITMEstiloNovo.Malha("kc_" + CarrosKenney[c % CarrosKenney.Length]);
            if (d != null && d.malha != null)
            {
                var r0 = Yaw(o.yaw);
                float e = 4.2f / Mathf.Max(0.5f, d.malha.bounds.size.z);
                var mtx = TRS(new Vector3(o.x, o.y, o.z), r0, Vector3.one * e);
                bool fixo = CarrosKenney[c % CarrosKenney.Length] == "taxi" || CarrosKenney[c % CarrosKenney.Length] == "police";
                for (int i = 0; i < d.malha.subMeshCount && i < d.materiais.Length; i++)
                {
                    string mn = d.materiais[i];
                    Material mat;
                    if (mn.StartsWith("w_")) mat = Mat("VidroCarroK", new Color(0.13f, 0.18f, 0.26f), null, 0.92f);
                    else if (mn.StartsWith("p_") && !fixo) mat = Mat("Carro_" + ((c / CarrosKenney.Length) % 6), CoresCarros[(c / CarrosKenney.Length) % 6], null, 0.75f, null, null, false, 0.3f);
                    else
                    {
                        int cc = 0xcccccc;
                        if (mn.Length >= 8) int.TryParse(mn.Substring(2, 6), System.Globalization.NumberStyles.HexNumber, null, out cc);
                        mat = MatGenerico(cc, null);
                    }
                    j.Add(d.malha, mtx, mat, i);
                }
                return;
            }
            var p = new Vector3(o.x, o.y, o.z); var r = Yaw(o.yaw);
            var pint = Mat("Carro_" + (o.cor % 6), CoresCarros[o.cor % 6], null, 0.75f, null, null, false, 0.3f);
            var vidro = Mat("VidroCarro", new Color(0.12f, 0.16f, 0.22f), null, 0.9f);
            var pneu = Mat("Pneu", new Color(0.08f, 0.08f, 0.08f), null, 0.1f);
            j.Add(malhaCubo, TRS(p + r * new Vector3(0, 0.65f, 0), r, new Vector3(1.8f, 0.7f, 4.2f)), pint);
            j.Add(malhaCubo, TRS(p + r * new Vector3(0, 1.25f, -0.2f), r, new Vector3(1.6f, 0.55f, 2.2f)), vidro);
            j.Add(malhaCubo, TRS(p + r * new Vector3(0, 1.54f, -0.2f), r, new Vector3(1.62f, 0.05f, 2.0f)), pint);
            foreach (float a in new[] { -1.35f, 1.35f })
                foreach (float l in new[] { -0.85f, 0.85f })
                    j.Add(malhaCilindro, TRS(p + r * new Vector3(l, 0.35f, a), r * Quaternion.Euler(0, 0, 90), new Vector3(0.7f, 0.15f, 0.7f)), pneu);
        }

        // ============================================================ COLÉGIO DE GAIA
        static bool ObjetoColgaia(Transform raiz, Juntador j, O o)
        {
            if (o.t.StartsWith("painel:")) { Painel(j, o, o.t.Substring(7)); return true; }
            switch (o.t)
            {
                case "bola_gigante": BolaGigante(raiz, o); return true;
                case "esmagador": Obstaculo(raiz, o, ITMJogo.ITMObstaculo.Tipo.Esmagador); return true;
                case "bomba": Obstaculo(raiz, o, ITMJogo.ITMObstaculo.Tipo.Bomba); return true;
                case "comboio": Obstaculo(raiz, o, ITMJogo.ITMObstaculo.Tipo.Comboio); return true;
                case "poste": Obstaculo(raiz, o, ITMJogo.ITMObstaculo.Tipo.Poste); return true;
                case "tnt": Obstaculo(raiz, o, ITMJogo.ITMObstaculo.Tipo.TNT); return true;
                case "atalho": Atalho(raiz, o); return true;
                case "atalho_pt": AtalhoPonto(o); return true;
                case "predio": Predio(raiz, j, o); return true;
                case "passagem": Passagem(raiz, j, o); return true;
                case "pavilhao": Pavilhao(raiz, j, o); return true;
                case "letreiro": Placa(raiz, o, "LetreiroColegio", "letreiro_colegio", new Color(0.09f, 0.16f, 0.36f)); return true;
                case "placa_itm": Placa(raiz, o, "PlacaITM", "placa_itm", new Color(1f, 0.84f, 0f)); return true;
                case "campo": Chao(raiz, o, "Campo", "campo", Vector2.one); return true;
                case "pista_vermelha": Chao(raiz, o, "PistaVermelha", "pista_atletismo", new Vector2(1f, o.sz / (o.sx * 2f))); return true;
                case "rede": Vedacao(raiz, j, o); return true;
                case "cesto": Cesto(raiz, o); return true;
                case "pintura_chao": PinturaChao(j, o); return true;
            }
            return false;
        }

        // Prédio da escola: fachada com janelas verdes (estilo 0, creme, telhado de telha)
        // ou ala nova (estilo 1, vidro e caixilhos verdes, cobertura plana com platibanda).
        static void Predio(Transform raiz, Juntador j, O o)
        {
            var p = new Vector3(o.x, o.y - 0.6f, o.z); var r = Yaw(o.yaw);
            float alt = o.sy + 0.6f;
            if (o.cor == 0)
            {
                var fach = Mat("FachadaEscola", Color.white, "fachada_escola", 0.08f);
                j.Add(CaixaUV(new Vector3(o.sx, alt, o.sz), 3.6f, 3.6f, true), TRS(p, r, Vector3.one), fach);
                // cornija e telhado
                var cornija = Mat("Cornija", new Color(0.95f, 0.95f, 0.92f), null, 0.1f);
                j.Add(CaixaUV(new Vector3(o.sx + 0.8f, 0.5f, o.sz + 0.8f), 4, 4), TRS(p + Vector3.up * alt, r, Vector3.one), cornija);
                var telha = Mat("Telha", Color.white, "telha", 0.15f);
                j.Add(Telhado(o.sx + 0.8f, o.sz + 0.8f, Mathf.Min(4.5f, o.sz * 0.3f), 4f), TRS(p + Vector3.up * (alt + 0.5f), r, Vector3.one), telha);
                // soco (base mais escura)
                var soco = Mat("SocoGranito", new Color(0.55f, 0.55f, 0.53f), null, 0.15f);
                j.Add(CaixaUV(new Vector3(o.sx + 0.2f, 1.4f, o.sz + 0.2f), 4, 4, false), TRS(p, r, Vector3.one), soco);
            }
            else
            {
                var fach = Mat("FachadaPatio", Color.white, "fachada_patio", 0.45f);
                j.Add(CaixaUV(new Vector3(o.sx, alt, o.sz), 4f, 3.6f, true), TRS(p, r, Vector3.one), fach);
                var plat = Mat("Platibanda", new Color(0.9f, 0.9f, 0.88f), null, 0.1f);
                j.Add(CaixaUV(new Vector3(o.sx + 0.4f, 1.0f, o.sz + 0.4f), 4, 4), TRS(p + Vector3.up * alt, r, Vector3.one), plat);
                // pala verde por cima da entrada (lado do pátio = -z local)
                var verde = Mat("VerdeCaixilho", new Color(0.24f, 0.4f, 0.32f), null, 0.3f);
                j.Add(malhaCubo, TRS(p + r * new Vector3(0, 4.4f, -o.sz * 0.5f - 1.5f), r, new Vector3(o.sx * 0.35f, 0.3f, 3f)), verde);
            }
            Bloqueio(raiz, "Predio_Colisor", p + Vector3.up * alt * 0.5f, r, new Vector3(o.sx, alt, o.sz));
        }

        // Arcada: bloco do prédio por cima da estrada, com vão livre de 6,2 m e moldura verde.
        static void Passagem(Transform raiz, Juntador j, O o)
        {
            var p = new Vector3(o.x, o.y, o.z); var r = Yaw(o.yaw);
            const float vao = 6.2f;
            float alt = o.sy - vao;
            var fach = Mat("FachadaEscola", Color.white, "fachada_escola", 0.08f);
            j.Add(CaixaUV(new Vector3(o.sx, alt, o.sz), 3.6f, 3.6f, true, true), TRS(p + Vector3.up * vao, r, Vector3.one), fach);
            var cornija = Mat("Cornija", new Color(0.95f, 0.95f, 0.92f), null, 0.1f);
            j.Add(CaixaUV(new Vector3(o.sx + 0.8f, 0.5f, o.sz + 0.8f), 4, 4), TRS(p + Vector3.up * o.sy, r, Vector3.one), cornija);
            var telha = Mat("Telha", Color.white, "telha", 0.15f);
            j.Add(Telhado(o.sx + 0.8f, o.sz + 0.8f, Mathf.Min(4.5f, o.sz * 0.3f), 4f), TRS(p + Vector3.up * (o.sy + 0.5f), r, Vector3.one), telha);
            // molduras do arco nas duas fachadas
            var verde = Mat("VerdeCaixilho", new Color(0.24f, 0.4f, 0.32f), null, 0.3f);
            foreach (float lado in new[] { -1f, 1f })
            {
                float zf = lado * (o.sz * 0.5f + 0.15f);
                j.Add(malhaCubo, TRS(p + r * new Vector3(0, vao + 0.3f, zf), r, new Vector3(o.sx, 0.6f, 0.3f)), verde);
                foreach (float l in new[] { -1f, 1f })
                    j.Add(malhaCubo, TRS(p + r * new Vector3(l * (o.sx * 0.5f - 0.3f), vao * 0.5f, zf), r, new Vector3(0.6f, vao, 0.3f)), verde);
            }
            // tecto do túnel com luzes
            var luz = Mat("LuzTunel", new Color(1f, 0.95f, 0.8f), null, 0.5f, new Color(2.4f, 2.2f, 1.7f));
            for (float z = -o.sz * 0.5f + 3f; z < o.sz * 0.5f - 2f; z += 5f)
                j.Add(malhaCubo, TRS(p + r * new Vector3(0, vao - 0.05f, z), r, new Vector3(o.sx * 0.5f, 0.06f, 0.5f)), luz);
            Bloqueio(raiz, "Arcada_Colisor", p + Vector3.up * (vao + alt * 0.5f), r, new Vector3(o.sx, alt, o.sz));
        }

        // Pavilhão desportivo: a pista entra por uma porta a sul e sai por outra a norte (eixo local z).
        static void Pavilhao(Transform raiz, Juntador j, O o)
        {
            var g = Grupo(raiz, "Pavilhao", o.x, o.y, o.z, o.yaw);
            var p = new Vector3(o.x, o.y, o.z); var r = Yaw(o.yaw);
            float hx = o.sx * 0.5f, hz = o.sz * 0.5f, h = o.sy;
            const float porta = 17f, altPorta = 8f, esp = 0.6f;
            var parede = Mat("PavilhaoParede", new Color(0.93f, 0.92f, 0.87f), "fachada_patio", 0.2f, null, new Vector2(1, 1));
            var paredeLisa = Mat("PavilhaoLisa", new Color(0.86f, 0.87f, 0.84f), null, 0.15f);
            var azul = Mat("PavilhaoTelhado", new Color(0.2f, 0.36f, 0.62f), null, 0.45f, null, null, false, 0.4f);
            var madeira = Mat("SoalhoPavilhao", new Color(0.83f, 0.6f, 0.36f), null, 0.6f);
            var verde = Mat("VerdeCaixilho", new Color(0.24f, 0.4f, 0.32f), null, 0.3f);
            // paredes laterais (com faixa de janelas em cima)
            foreach (float l in new[] { -1f, 1f })
            {
                j.Add(CaixaUV(new Vector3(esp, h, o.sz), 4, 3.6f), TRS(p + r * new Vector3((l * hx), 0, 0), r, Vector3.one), paredeLisa);
                j.Add(malhaCubo, TRS(p + r * new Vector3(l * (hx + 0.05f), h - 2.5f, 0), r, new Vector3(esp, 2.4f, o.sz - 6f)), Mat("VidroPavilhao", new Color(0.55f, 0.7f, 0.82f), null, 0.9f));
                Bloqueio(raiz, "Pavilhao_Parede", p + r * new Vector3((l * hx), h * 0.5f, 0), r, new Vector3(esp, h, o.sz));
            }
            // topos (sul/norte) com a porta
            float lado = (o.sx - porta) * 0.5f;
            foreach (float s in new[] { -1f, 1f })
            {
                foreach (float l in new[] { -1f, 1f })
                {
                    var c = r * new Vector3(l * (porta * 0.5f + lado * 0.5f), 0, (s * hz));
                    j.Add(CaixaUV(new Vector3(lado, h, esp), 4, 3.6f), TRS(p + c, r, Vector3.one), parede);
                    Bloqueio(raiz, "Pavilhao_Topo", p + c + Vector3.up * h * 0.5f, r, new Vector3(lado, h, esp));
                }
                j.Add(CaixaUV(new Vector3(porta, h - altPorta, esp), 4, 3.6f, true, true), TRS(p + r * new Vector3(0, altPorta, (s * hz)), r, Vector3.one), paredeLisa);
                j.Add(malhaCubo, TRS(p + r * new Vector3(0, altPorta + 0.2f, s * (hz + 0.35f)), r, new Vector3(porta + 1f, 0.4f, 0.2f)), verde);
            }
            // cobertura em arco (abóbada baixa feita de faixas)
            const int nf = 10;
            for (int i = 0; i < nf; i++)
            {
                float a0 = Mathf.Lerp(-1f, 1f, i / (float)nf), a1 = Mathf.Lerp(-1f, 1f, (i + 1) / (float)nf);
                float x0 = a0 * hx, x1 = a1 * hx, y0 = h + (1 - a0 * a0) * 4f, y1 = h + (1 - a1 * a1) * 4f;
                float lx = Mathf.Sqrt((x1 - x0) * (x1 - x0) + (y1 - y0) * (y1 - y0));
                float ang = Mathf.Atan2(y1 - y0, x1 - x0) * Mathf.Rad2Deg;
                j.Add(malhaCubo, TRS(p + r * new Vector3((x0 + x1) * 0.5f, (y0 + y1) * 0.5f, 0), r * Quaternion.Euler(0, 0, ang), new Vector3(lx + 0.05f, 0.25f, o.sz + 1f)), azul);
            }
            // soalho por baixo da pista (a pista passa por cima) e linhas do campo
            j.Add(malhaCubo, TRS(p + Vector3.up * -0.2f, r, new Vector3(o.sx - 1f, 0.2f, o.sz - 1f)), madeira);
            // cestos lá dentro e bancadas
            var cl = Grupo(g, "Cestos", 0, 0, 0, 0);
            foreach (float s in new[] { -1f, 1f })
            {
                CestoEm(cl, new Vector3(-hx + 3f, 0, s * (hz - 18f)), 90f);
                CestoEm(cl, new Vector3(hx - 3f, 0, s * (hz - 18f)), -90f);
            }
            var banc = Mat("Bancada", new Color(0.85f, 0.2f, 0.2f), null, 0.3f);
            for (int k = 0; k < 4; k++)
                j.Add(malhaCubo, TRS(p + r * new Vector3(hx - 2.5f - k * 1.0f, 0.4f + k * 0.55f, 0), r, new Vector3(1.0f, 0.8f + k * 1.1f, o.sz * 0.45f)), banc);
            // luzes (poucas, por causa do limite do URP)
            for (int k = -1; k <= 1; k++)
            {
                var lgo = new GameObject("LuzPavilhao");
                lgo.transform.SetParent(g, false);
                lgo.transform.localPosition = new Vector3(0, h - 1f, (k * hz) * 0.6f);
                var lz = lgo.AddComponent<Light>();
                lz.type = LightType.Point; lz.range = 40f; lz.intensity = 2.5f; lz.color = new Color(1f, 0.96f, 0.88f);
            }
            var luz = Mat("LuzTunel", new Color(1f, 0.95f, 0.8f), null, 0.5f, new Color(2.4f, 2.2f, 1.7f));
            for (float z = -hz + 6f; z < hz - 4f; z += 8f)
                j.Add(malhaCubo, TRS(p + r * new Vector3(0, h - 0.4f, z), r, new Vector3(6f, 0.15f, 0.8f)), luz);
        }

        static void Placa(Transform raiz, O o, string nome, string tex, Color fundo)
        {
            var g = Grupo(raiz, nome, o.x, o.y, o.z, o.yaw);
            var m = Mat(nome, Color.white, tex, 0.3f, new Color(0.25f, 0.25f, 0.25f));
            // o quad do Unity vê-se do lado -z; com +180 fica virado para +z local
            Prim(PrimitiveType.Quad, g, "Frente", new Vector3(0, 0, 0.12f), new Vector3(0, 180, 0), new Vector3(o.sx, o.sy, 1f), m);
            Prim(PrimitiveType.Cube, g, "Fundo", new Vector3(0, 0, -0.1f), Vector3.zero, new Vector3(o.sx + 0.4f, o.sy + 0.4f, 0.4f), Mat(nome + "_Fundo", fundo * 0.8f, null, 0.2f));
        }

        static void Chao(Transform raiz, O o, string nome, string tex, Vector2 til)
        {
            var m = Mat(nome, Color.white, tex, 0.1f, null, til);
            Prim(PrimitiveType.Quad, raiz, nome, new Vector3(o.x, o.y, o.z), new Vector3(90, o.yaw, 0), new Vector3(o.sx, o.sz, 1f), m);
        }

        static void Vedacao(Transform raiz, Juntador j, O o)
        {
            var p = new Vector3(o.x, o.y, o.z); var r = Yaw(o.yaw);
            float hx = o.sx * 0.5f, hz = o.sz * 0.5f, h = o.sy;
            var postes = Mat("PosteVerde", new Color(0.2f, 0.38f, 0.3f), null, 0.4f, null, null, false, 0.4f);
            var g = Grupo(raiz, "Vedacao", o.x, o.y, o.z, o.yaw);
            System.Action<Vector3, Vector3> lado = (a, b) =>
            {
                float c = Vector3.Distance(a, b);
                var m = Mat("Rede_" + Mathf.RoundToInt(c), Color.white, "rede", 0.2f, null, new Vector2(c / 2f, h / 2f), true);
                var mid = (a + b) * 0.5f + Vector3.up * h * 0.5f;
                float ang = Mathf.Atan2(b.x - a.x, b.z - a.z) * Mathf.Rad2Deg - 90f;
                Prim(PrimitiveType.Quad, g, "Rede", mid, new Vector3(0, ang, 0), new Vector3(c, h, 1f), m);
                int n = Mathf.Max(1, Mathf.RoundToInt(c / 4f));
                for (int k = 0; k <= n; k++)
                {
                    var q = Vector3.Lerp(a, b, k / (float)n);
                    j.Add(malhaCilindro, TRS(p + r * (q + Vector3.up * h * 0.5f), r, new Vector3(0.1f, h * 0.5f, 0.1f)), postes);
                }
            };
            var c0 = new Vector3(-hx, 0, -hz); var c1 = new Vector3(hx, 0, -hz); var c2 = new Vector3(hx, 0, hz); var c3 = new Vector3(-hx, 0, hz);
            lado(c0, c1); lado(c1, c2); lado(c2, c3); lado(c3, c0);
            // balizas do campo
            var branco = Mat("BrancoBaliza", Color.white, null, 0.5f);
            foreach (float s in new[] { -1f, 1f })
            {
                float x = s * (hx - 5f);
                foreach (float l in new[] { -3.66f, 3.66f })
                    j.Add(malhaCilindro, TRS(p + r * new Vector3(x, 1.22f, l), r, new Vector3(0.12f, 1.22f, 0.12f)), branco);
                j.Add(malhaCilindro, TRS(p + r * new Vector3(x, 2.44f, 0), r * Quaternion.Euler(90, 0, 0), new Vector3(0.12f, 3.66f, 0.12f)), branco);
            }
        }

        static void Cesto(Transform raiz, O o)
        {
            CestoEm(raiz, new Vector3(o.x, o.y, o.z), o.yaw);
        }

        static void CestoEm(Transform pai, Vector3 pos, float yaw)
        {
            var g = Grupo(pai, "Cesto", pos.x, pos.y, pos.z, yaw);
            var metal = Mat("Metal", new Color(0.22f, 0.24f, 0.27f), null, 0.6f, null, null, false, 0.6f);
            var tabela = Mat("TabelaCesto", new Color(0.95f, 0.95f, 0.95f), null, 0.4f);
            var aro = Mat("AroCesto", new Color(0.95f, 0.4f, 0.1f), null, 0.5f);
            Prim(PrimitiveType.Cylinder, g, "Poste", new Vector3(0, 1.6f, -1.2f), Vector3.zero, new Vector3(0.18f, 1.6f, 0.18f), metal, true);
            Prim(PrimitiveType.Cube, g, "Braco", new Vector3(0, 3.1f, -0.6f), Vector3.zero, new Vector3(0.12f, 0.12f, 1.2f), metal);
            Prim(PrimitiveType.Cube, g, "Tabela", new Vector3(0, 3.35f, 0), Vector3.zero, new Vector3(1.8f, 1.05f, 0.06f), tabela);
            Prim(PrimitiveType.Cylinder, g, "Aro", new Vector3(0, 3.05f, 0.3f), Vector3.zero, new Vector3(0.46f, 0.02f, 0.46f), aro);
        }

        static void PinturaChao(Juntador j, O o)
        {
            var p = new Vector3(o.x, o.y, o.z); var r = Yaw(o.yaw);
            var cores = new[] { new Color(1f, 0.8f, 0.1f), new Color(0.2f, 0.6f, 0.95f), new Color(0.95f, 0.3f, 0.45f), new Color(0.35f, 0.8f, 0.35f) };
            // jogo da macaca
            float[] zs = { -2.4f, -1.2f, 0f, 0f, 1.2f, 2.4f, 2.4f, 3.6f };
            float[] xs = { 0f, 0f, -0.6f, 0.6f, 0f, -0.6f, 0.6f, 0f };
            for (int k = 0; k < zs.Length; k++)
            {
                var c = cores[k % cores.Length];
                j.Add(malhaCubo, TRS(p + r * new Vector3(xs[k] - 5f, 0, zs[k]), r, new Vector3(1.1f, 0.02f, 1.1f)), Mat("Pintura_" + (k % cores.Length), c, null, 0.2f));
            }
            // círculo central
            for (int k = 0; k < 24; k++)
            {
                float a = k * Mathf.PI * 2f / 24f;
                j.Add(malhaCubo, TRS(p + r * new Vector3(4f + Mathf.Cos(a) * 2.5f, 0, Mathf.Sin(a) * 2.5f), r * Yaw(-a * Mathf.Rad2Deg), new Vector3(0.25f, 0.02f, 0.7f)), Mat("Pintura_0", cores[0], null, 0.2f));
            }
        }

        // ============================================================ PORTO e PIZZARIA (ver ITMDecorPorto.cs / ITMDecorPizzaria.cs)
        static partial void ObjetoPortoParcial(Transform raiz, Juntador j, O o, ref bool feito);
        static partial void ObjetoPizzariaParcial(Transform raiz, Juntador j, O o, ref bool feito);
        static bool ObjetoPorto(Transform raiz, Juntador j, O o) { bool f = false; ObjetoPortoParcial(raiz, j, o, ref f); return f; }
        static bool ObjetoPizzaria(Transform raiz, Juntador j, O o) { bool f = false; ObjetoPizzariaParcial(raiz, j, o, ref f); return f; }
    }
}
