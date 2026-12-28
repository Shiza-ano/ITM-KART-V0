using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace ITMJogo
{
    // ESTILO NOVO (desde a v0.8; inspiração Angry Birds Go): malhas feitas no Blender por código (Resources/ITM_Teste/*.bytes,
    // Ferramentas/estilo_novo/), sombreado toon com contorno preto, pinturas dos karts da garagem e o contorno das personagens.
    // v0.9o: saíram o interruptor CTRL+SHIFT+ALT+G, o Kart ITM remodelado do sistema antigo e o mapa VALE DO TESTE.
    public static class ITMEstiloNovo
    {

        // ------------------------------------------------------------ malhas (.bytes de Resources/ITM_Teste)
        public class Dados { public Mesh malha; public string[] materiais; }
        static readonly Dictionary<string, Dados> cache = new Dictionary<string, Dados>();

        public static Dados Malha(string nome)
        {
            Dados d;
            if (cache.TryGetValue(nome, out d) && (d == null || d.malha != null)) return d;   // 21/12: ao abrir outra cena no Editor as malhas eram destruídas e os mapas seguintes do 2b ficavam SEM adereços, casas e palmeiras
            d = null;
            var ta = Resources.Load<TextAsset>("ITM_Teste/" + nome);
            if (ta != null)
            {
                try { d = Ler(ta.bytes, nome); }
                catch (System.Exception e) { Debug.LogWarning("ITM estilo novo: não consegui ler " + nome + ": " + e.Message); d = null; }
            }
            else Debug.LogWarning("ITM estilo novo: falta Resources/ITM_Teste/" + nome + ".bytes");
            cache[nome] = d;
            return d;
        }

        // 22/12: modelo 5.6 (uma malha, cor em cada vértice, material "vivo")
        public static bool Vivo(string nome) { if (Resources.Load<TextAsset>("ITM_Teste/" + nome) == null) return false; var d = Malha(nome); return d != null && d.materiais.Length > 0 && d.materiais[0] == "vivo"; }
        static Material vivo, vivoOuro;
        public static Material MatVivo(bool ouro)
        {
            var m = ouro ? vivoOuro : vivo; if (m != null) return m;
            var sh = Resources.Load<Shader>("ITM_Shaders/ITM_Vivo"); if (sh == null) sh = Shader.Find("Universal Render Pipeline/Lit");
            m = new Material(sh) { name = ouro ? "ITM_VivoOuro" : "ITM_VivoKart" };
            if (ouro) { ITMPersonagens.ITMPele.Pintar(m, H("7a4c10"), H("ffd268"), 0.75f, 0.9f, false, Color.black, 0f); vivoOuro = m; } else vivo = m;
            var tx = TexKart(); if (tx != null && m.HasProperty("_TexOn")) { m.SetTexture("_TexKart", tx); m.SetFloat("_TexOn", 1f); }
            return m;
        }

        // 28/12: texturas dos LENDA (madeira, cabedal, carbono, latão, pneu...), 9 camadas de 512x512 num só ficheiro (Ferramentas/remake/lendas_57/tex_jogo.py)
        static Texture2DArray texKart; static bool semTex;
        static Texture2DArray TexKart()
        {
            if (texKart != null || semTex) return texKart;
            var ta = Resources.Load<TextAsset>("ITM_Shaders/ITM_TexKart");
            if (ta == null || !SystemInfo.supports2DArrayTextures) { semTex = true; return null; }
            try
            {
                using (var r = new BinaryReader(new MemoryStream(ta.bytes)))
                {
                    if (new string(r.ReadChars(4)) != "ITMT") throw new System.Exception("formato");
                    int n = r.ReadInt32(), lado = r.ReadInt32();
                    var a = new Texture2DArray(lado, lado, n, TextureFormat.RGBA32, true, true) { name = "ITM_TexKart", wrapMode = TextureWrapMode.Repeat, filterMode = FilterMode.Trilinear, anisoLevel = 4 };
                    var t = new Texture2D(2, 2, TextureFormat.RGBA32, false, true);
                    for (int k = 0; k < n; k++) { if (!t.LoadImage(r.ReadBytes(r.ReadInt32()))) throw new System.Exception("camada " + k); a.SetPixels32(t.GetPixels32(), k); }
                    a.Apply(true, true); Object.DestroyImmediate(t); texKart = a;
                }
            }
            catch (System.Exception e) { Debug.LogWarning("ITM: texturas dos karts não carregaram (" + e.Message + "); ficam lisos."); texKart = null; semTex = true; }
            return texKart;
        }

        static Material vidro;
        static Material Vidro()
        {
            if (vidro == null) vidro = new Material(Shader.Find("Sprites/Default")) { name = "ITM_VidroKart", color = new Color(0.7f, 0.9f, 1f, 0.34f), renderQueue = 3050 };
            return vidro;
        }

        static Dados Ler(byte[] b, string nome)
        {
            using (var r = new BinaryReader(new MemoryStream(b)))
            {
                var magia = new string(r.ReadChars(4));
                if (magia != "ITM1") throw new System.Exception("formato");
                int nv = r.ReadInt32(), ns = r.ReadInt32();
                var v = new Vector3[nv]; var n = new Vector3[nv]; var uv = new Vector2[nv]; var c = new Color32[nv];
                for (int i = 0; i < nv; i++)
                {
                    v[i] = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle());
                    n[i] = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle());
                    uv[i] = new Vector2(r.ReadSingle(), r.ReadSingle());
                    c[i] = new Color32(r.ReadByte(), r.ReadByte(), r.ReadByte(), r.ReadByte());
                }
                var m = new Mesh { name = "ITMNovo_" + nome };
                if (nv > 65000) m.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
                m.vertices = v; m.normals = n; m.uv = uv; m.colors32 = c;
                m.subMeshCount = ns;
                var mats = new string[ns];
                for (int s = 0; s < ns; s++)
                {
                    int ln = r.ReadInt32();
                    mats[s] = System.Text.Encoding.UTF8.GetString(r.ReadBytes(ln));
                    int ni = r.ReadInt32();
                    var idx = new int[ni];
                    for (int k = 0; k < ni; k++) idx[k] = r.ReadInt32();
                    m.SetTriangles(idx, s);
                }
                m.RecalculateBounds();
                return new Dados { malha = m, materiais = mats };
            }
        }

        // ------------------------------------------------------------ material toon (com contorno)
        static Shader shToon;
        static bool procurouShader;
        static readonly Dictionary<string, Material> mats = new Dictionary<string, Material>();

        public static Material Toon(Color cor, Texture tex = null, float emissao = 0f, float contorno = 0.012f, float brilho = 0.25f, float sombraClara = 0f, float reflexo = 0f)
        {
            string k = cor.ToString() + (tex != null ? tex.name : "") + emissao + "_" + contorno + "_" + brilho + "_" + sombraClara + "_" + reflexo;
            Material m;
            if (mats.TryGetValue(k, out m) && m != null) return m;
            if (!procurouShader)
            {
                procurouShader = true;
                shToon = Resources.Load<Shader>("ITM_Teste/ITM_Toon");
                if (shToon == null) shToon = Shader.Find("ITM/Toon");
                if (shToon != null && !shToon.isSupported) shToon = null;
            }
            if (shToon != null)
            {
                m = new Material(shToon) { name = "ITMNovo_Toon" };
                m.SetColor("_BaseColor", cor);
                if (tex != null) m.SetTexture("_BaseMap", tex);
                m.SetColor("_Emissao", cor * emissao);
                m.SetFloat("_Contorno", contorno);
                m.SetFloat("_Brilho", brilho);
                m.SetFloat("_Reflexo", reflexo);
                // pele e caras: sombra mais clara e corte mais suave (senão a sombra da cara parecia barba)
                if (sombraClara > 0f)
                {
                    m.SetColor("_Sombra", Color.Lerp(new Color(0.58f, 0.6f, 0.78f), new Color(0.95f, 0.88f, 0.9f), sombraClara));
                    m.SetFloat("_Suave", 0.05f + 0.2f * sombraClara);
                }
            }
            else
            {
                // sem o shader (não devia acontecer): Lit normal, para pelo menos se ver
                m = new Material(Shader.Find("Universal Render Pipeline/Lit")) { name = "ITMNovo_Lit" };
                m.SetColor("_BaseColor", cor);
                if (tex != null) m.SetTexture("_BaseMap", tex);
            }
            mats[k] = m;
            return m;
        }

        static Color H(string h) { return ITMUI.Hex(h); }

        // põe uma malha nova como filha de "pai", com um material por submalha (cores pela tabela "cores")
        // v0.9i fase de teste: sem os emblemas ITM nos karts novos (a submalha "emblema" fica vazia)
        public static bool SemEmblema = true;
        static readonly Dictionary<Mesh, Mesh> semEmb = new Dictionary<Mesh, Mesh>();
        static Mesh TirarEmblema(Dados d)
        {
            int e = System.Array.IndexOf(d.materiais, "emblema");
            if (e < 0) return d.malha;
            Mesh m;
            if (semEmb.TryGetValue(d.malha, out m) && m != null) return m;
            m = Object.Instantiate(d.malha); m.name = d.malha.name + "_SemEmblema";
            m.SetTriangles(new int[0], e);
            semEmb[d.malha] = m;
            return m;
        }

        // 28/12: as rodas dos níveis 1 a 4 (estilo toon) passam a "vivo" com textura quando o kart também a tem; as cores vêm da paleta do kart
        static readonly Dictionary<string, Dados> rodasVivas = new Dictionary<string, Dados>();
        static readonly Dictionary<Mesh, bool> temTex = new Dictionary<Mesh, bool>();
        static bool TemTextura(Mesh m)
        {
            bool b; if (temTex.TryGetValue(m, out b)) return b;
            b = false; var c = m.colors32; for (int i = 0; i < c.Length && !b; i += 7) b = c[i].a < 255;
            temTex[m] = b; return b;
        }
        static bool ComTextura(Transform t)
        {
            if (TexKart() == null) return false;
            for (int n = 0; t != null && n < 4; n++, t = t.parent)
                foreach (Transform f in t)
                {
                    if (!f.name.StartsWith("EstiloNovo_kg_")) continue;
                    var mf = f.GetComponent<MeshFilter>(); return mf != null && mf.sharedMesh != null && TemTextura(mf.sharedMesh);
                }
            return false;
        }
        static Dados RodaViva(string nome, Dados d, System.Func<string, Material> material)
        {
            string ch = nome; var cs = new Color[d.materiais.Length];
            for (int s = 0; s < cs.Length; s++)
            {
                var m = material(d.materiais[s]); cs[s] = m != null && m.HasProperty("_BaseColor") ? m.GetColor("_BaseColor") : Color.gray;
                ch += "_" + (Color32)cs[s];
            }
            Dados r; if (rodasVivas.TryGetValue(ch, out r) && r.malha != null) return r;
            var v = d.malha.vertices; var nn = d.malha.normals; float raio = 1f;
            foreach (var p in v) raio = Mathf.Max(raio, Mathf.Sqrt(p.y * p.y + p.z * p.z));
            var V = new List<Vector3>(); var N = new List<Vector3>(); var U = new List<Vector2>(); var C = new List<Color32>(); var I = new List<int>();
            for (int s = 0; s < cs.Length; s++)
            {
                int tipo; float liso, metal = 0f;
                switch (d.materiais[s])
                {
                    case "pneu": tipo = 10; liso = raio / 64f; break;
                    case "madeira": case "madeira_esc": tipo = 3; liso = 0.4f; break;
                    case "ferrugem": tipo = 14; liso = 0.2f; metal = 0.3f; break;
                    case "chapa": tipo = 16; liso = 0.45f; metal = 0.6f; break;
                    case "metal": case "jante": tipo = 5; liso = 0.72f; metal = 0.85f; break;
                    case "det": tipo = 1; liso = 0.7f; break;
                    default: tipo = 11; liso = 0.45f; break;
                }
                Color32 cor = cs[s]; cor.a = (byte)(255 - 8 * tipo);
                var novo = new Dictionary<int, int>();
                foreach (int i in d.malha.GetTriangles(s))
                {
                    int k; if (!novo.TryGetValue(i, out k)) { k = V.Count; novo[i] = k; V.Add(v[i]); N.Add(nn[i]); U.Add(new Vector2(liso, metal)); C.Add(cor); }
                    I.Add(k);
                }
            }
            var malha = new Mesh { name = "ITMViva_" + nome };
            malha.SetVertices(V); malha.SetNormals(N); malha.SetUVs(0, U); malha.colors32 = C.ToArray(); malha.SetTriangles(I, 0); malha.RecalculateBounds();
            r = new Dados { malha = malha, materiais = new[] { "vivo" } }; rodasVivas[ch] = r; return r;
        }

        public static GameObject Por(Transform pai, string nome, System.Func<string, Material> material, int camada)
        {
            var d = Malha(nome);
            if (d == null) return null;
            if (nome.StartsWith("roda_") && !nome.StartsWith("roda_l5_") && pai != null && ComTextura(pai)) { var rv = RodaViva(nome, d, material); if (rv != null) d = rv; }
            var go = new GameObject("EstiloNovo_" + nome);
            go.layer = camada;
            go.transform.SetParent(pai, false);
            go.AddComponent<MeshFilter>().sharedMesh = SemEmblema && nome.StartsWith("kg_") ? TirarEmblema(d) : d.malha;
            var mr = go.AddComponent<MeshRenderer>();
            var ms = new Material[d.materiais.Length];
            for (int i = 0; i < ms.Length; i++) ms[i] = material(d.materiais[i]);
            mr.sharedMaterials = ms;
            return go;
        }

        // ------------------------------------------------------------ KART ITM
        // as 8 pinturas dos karts ITM (mesma ordem de Ferramentas/carros_itm.py CORES): corpo, detalhe, escuro, jantes, emblema
        public static readonly string[][] Pinturas =
        {
            new[] { "121214", "ffc93c", "1c1c20", "e8b43a", "coroa" },
            new[] { "1f4fd8", "ffffff", "16245e", "d8dde5", "estrela" },
            new[] { "f2f2f2", "16161a", "1a1a1a", "2b2e36", "raio" },
            new[] { "1c0e0e", "ff5a1f", "3a0e0e", "2b2e36", "chama" },
            new[] { "ffc93c", "2b2f8f", "2b2f8f", "d8dde5", "raio" },
            new[] { "2b2f8f", "ffc93c", "12164a", "ffc93c", "itm" },
            new[] { "ed5c94", "40cccc", "2b2f8f", "d8dde5", "estrela" },
            new[] { "1fa34a", "ffd23f", "12164a", "d8dde5", "estrela" },
        };

        // materiais de cada submalha dos karts novos (pintura k = 0..7, a mesma ordem de Pinturas)
        public static System.Func<string, Material> CoresKart(int k, Texture2D emb = null)
        {
            return CoresPaleta(Pinturas[Mathf.Clamp(k, 0, Pinturas.Length - 1)], false, emb);
        }

        // paleta p = corpo, detalhe, escuro, jantes, emblema[, néon]. "ouro" = versão DOURADA (corpo, chapa, madeira... a ouro)
        public static System.Func<string, Material> CoresPaleta(string[] p, bool ouro, Texture2D emb = null)
        {
            Color corpo = H(p[0]), det = H(p[1]), esc = H(p[2]), jante = H(p[3]);
            Color neon = p.Length > 5 ? H(p[5]) : H("40e0ff");
            if (emb == null) emb = Resources.Load<Texture2D>("ITM_KartTex/" + p[4]);
            Color oiro = H("f0b93a"), oiroEsc = H("9a6a18");
            return nome =>
            {
                if (nome == "vivo") return MatVivo(ouro);
                if (nome == "vidro_claro") return Vidro();   // 28/12: para-brisas transparentes dos LENDA 5.7
                // v0.9e: cores lisas das carroçarias dos karts da IA ("cor_rrggbb"); no dourado ficam ouro claro/escuro
                if (nome.StartsWith("cor_") && nome.Length >= 10)
                {
                    var c = H(nome.Substring(4, 6));
                    if (ouro) { float l = c.r * 0.3f + c.g * 0.59f + c.b * 0.11f; return Toon(Color.Lerp(oiroEsc, oiro, Mathf.Clamp01(l * 1.6f)), null, 0.05f, 0.008f, 0.9f, 0f, 0.7f); }
                    float lum = c.r * 0.3f + c.g * 0.59f + c.b * 0.11f;
                    if (lum < 0.13f) c = Color.Lerp(c, new Color(0.2f, 0.2f, 0.23f), 0.55f);   // pretos menos fechados (o Pesadelo mal se via)
                    return Toon(c, null, 0f, 0.008f, 0.3f);
                }
                // v0.9o DOURADO = kart TODO banhado a ouro (só as luzes, o néon e as chamas continuam a brilhar como eram)
                if (ouro)
                    switch (nome)
                    {
                        case "luz": case "farolin": case "neon": case "chama": case "chama2": case "aureola": case "olho_neon": case "olho_amarelo": case "gema": case "agua": case "bolha":
                            break;
                        case "pneu": return Toon(H("5a4214"), null, 0f, 0.012f, 0.35f, 0f, 0.3f);
                        case "det": case "escuro": case "preto": case "banco": case "veludo": case "madeira_esc": case "ferrugem": case "camo": case "carbono": case "vidro":
                            return Toon(H("c08a20"), null, 0.02f, 0.012f, 0.8f, 0f, 0.7f);
                        default:
                            return Toon(oiro, null, 0.05f, 0.012f, 0.95f, 0f, 0.85f);
                    }
                switch (nome)
                {
                    case "corpo": return Toon(corpo, null, 0f, 0.012f, 0.35f);
                    case "det": return Toon(det);
                    case "escuro": return Toon(esc);
                    case "preto": return Toon(H("1b1c22"), null, 0f, 0.012f, 0.1f);
                    case "metal": return Toon(H("c9ced6"), null, 0f, 0.008f, 0.8f, 0f, 0.8f);
                    case "banco": return Toon(H("2a2c33"), null, 0f, 0.012f, 0.05f);
                    case "luz": return Toon(H("fff4d6"), null, 0.9f, 0.006f);
                    case "farolin": return Toon(H("ff3030"), null, 0.9f, 0.006f);
                    case "emblema": return Toon(Color.white, emb, 0f, 0f, 0f);
                    case "pneu": return Toon(H("26262b"), null, 0f, 0.012f, 0.05f);
                    case "jante": return Toon(jante, null, 0f, 0.008f, 0.7f, 0f, 0.65f);
                    case "madeira": return Toon(H("b8763c"), null, 0f, 0.01f, 0.05f);
                    case "madeira_esc": return Toon(H("7a4a26"), null, 0f, 0.01f, 0.05f);
                    case "corda": return Toon(H("c9a46a"), null, 0f, 0.006f, 0f);
                    case "chapa": return Toon(H("9aa1aa"), null, 0f, 0.012f, 0.5f);
                    case "ferrugem": return Toon(H("9a5a32"), null, 0f, 0.008f, 0.1f);
                    case "neon": return Toon(neon, null, 1.2f, 0.004f);
                    // v0.8c: materiais dos 12 karts da garagem (Ferramentas/estilo_novo/karts_garagem.py)
                    case "cartao": return Toon(H("c8a06a"), null, 0f, 0.01f, 0f);
                    case "fita": return Toon(H("d9d2bf"), null, 0f, 0.004f, 0.1f);
                    case "pao": return Toon(H("e0a050"), null, 0f, 0.012f, 0.15f);
                    case "pao_velho": return Toon(H("a8783c"), null, 0f, 0.012f, 0.05f);
                    case "salsicha": return Toon(H("c8452c"), null, 0f, 0.012f, 0.45f);
                    case "mostarda": return Toon(H("ffd21f"), null, 0.1f, 0.006f, 0.4f);
                    case "ketchup": return Toon(H("d81e1e"), null, 0f, 0.006f, 0.4f);
                    case "alface": return Toon(H("6cc23a"), null, 0f, 0.006f, 0.1f);
                    case "caldo": return Toon(H("7fc23a"), null, 0.15f, 0.006f, 0.5f);
                    case "inox": return Toon(H("b9c2cc"), null, 0f, 0.012f, 0.9f, 0f, 0.8f);
                    case "louca": return Toon(H("f4f6f8"), null, 0f, 0.012f, 0.6f);
                    case "agua": return Toon(H("7fd8ff"), null, 0.25f, 0.004f, 0.8f);
                    case "pato": return Toon(H("ffd21f"), null, 0f, 0.008f, 0.3f);
                    case "bico": return Toon(H("ff8a1f"), null, 0f, 0.004f, 0.2f);
                    case "bolha": return Toon(H("bff4ff"), null, 0.35f, 0.004f, 0.9f);
                    case "vidro": return Toon(H("22324a"), null, 0f, 0.01f, 0.9f, 0f, 0.5f);
                    case "chama": return Toon(H("ff7a1f"), null, 1.1f, 0.004f);
                    case "chama2": return Toon(H("ffe14a"), null, 1.3f, 0f);
                    case "ouro": return Toon(H("f0b93a"), null, 0.05f, 0.008f, 0.95f, 0f, 0.85f);
                    case "veludo": return Toon(H("a0142a"), null, 0f, 0.01f, 0.1f);
                    case "branco": return Toon(H("f4f4f2"), null, 0f, 0.008f, 0.2f);
                    case "cobre": return Toon(H("d0703a"), null, 0f, 0.012f, 0.9f, 0f, 0.75f);
                    case "camo": return Toon(H("3c5a2a"), null, 0f, 0.004f, 0.1f);
                    case "laca": return Toon(corpo, null, 0f, 0.012f, 0.9f, 0f, 0.35f);          // pintura de laca com reflexo
                    case "carbono": return Toon(H("26272d"), null, 0f, 0.01f, 0.6f, 0f, 0.25f);
                    // v0.9: materiais dos 10 karts novos
                    case "vermelho": return Toon(H("c8102e"), null, 0f, 0.012f, 0.5f, 0f, 0.2f);
                    case "tortilha": return Toon(H("e8b04a"), null, 0f, 0.012f, 0.15f);
                    case "tortilha_esc": return Toon(H("b8742a"), null, 0f, 0.004f, 0f);
                    case "carne": return Toon(H("7a3e1e"), null, 0f, 0.006f, 0.1f);
                    case "palha": return Toon(H("e8c46a"), null, 0f, 0.01f, 0.05f);
                    case "pimento": return Toon(H("3aa83a"), null, 0f, 0.006f, 0.5f);
                    case "membrana": return Toon(H("ff9a3a"), null, 0.1f, 0.006f, 0.1f);
                    case "olho_amarelo": return Toon(H("ffd21f"), null, 1.4f, 0.004f);
                    case "azul": return Toon(H("2b6fd8"), null, 0f, 0.012f, 0.5f, 0f, 0.2f);
                    case "rosa": return Toon(H("ff6fb0"), null, 0f, 0.012f, 0.4f, 0f, 0.15f);
                    case "laranja": return Toon(H("ff8a1f"), null, 0f, 0.012f, 0.5f, 0f, 0.2f);
                    case "laranja_esc": return Toon(H("d0601a"), null, 0f, 0.008f, 0.3f);
                    case "aureola": return Toon(H("ffd84a"), null, 1.3f, 0.006f, 0.9f);
                    case "gema": return Toon(H("d0103a"), null, 0.3f, 0.006f, 0.95f, 0f, 0.6f);
                    case "olho_neon": return Toon(H("ff2020"), null, 1.5f, 0f);
                    case "titanio": return Toon(H("6a5acd"), null, 0.05f, 0.008f, 0.9f, 0f, 0.7f);   // v0.9v: escape de titânio queimado (JDM)
                }
                return Toon(Color.magenta);
            };
        }

        // cópia do material sem a linha preta (LENDA da garagem, para comparar)
        static readonly Dictionary<Material, Material> semLinha = new Dictionary<Material, Material>();
        public static Material SemLinha(Material m)
        {
            if (m == null || !m.HasProperty("_Contorno")) return m;
            Material c;
            if (semLinha.TryGetValue(m, out c) && c != null) return c;
            c = new Material(m) { name = m.name + "_SemLinha" };
            c.SetFloat("_Contorno", 0f);
            semLinha[m] = c;
            return c;
        }

        // ------------------------------------------------------------ CONTORNO por cima de modelos antigos (v0.8c)
        // Põe em cada peça uma "casca" com normais suavizadas e o shader ITM/Contorno: o modelo continua igual
        // (materiais dele), só ganha o contorno preto. Peças mais pequenas do que "minimo" (olhos, botões) ficam sem.
        static Shader shContorno;
        static readonly Dictionary<float, Material> matsContorno = new Dictionary<float, Material>();
        static readonly Dictionary<Mesh, Mesh> cascas = new Dictionary<Mesh, Mesh>();

        public static void Contornar(GameObject go, float espessura = 0.006f, float minimo = 0.03f)
        {
            if (go == null) return;
            if (shContorno == null)
            {
                shContorno = Resources.Load<Shader>("ITM_Teste/ITM_Contorno");
                if (shContorno == null) shContorno = Shader.Find("ITM/Contorno");
                if (shContorno == null || !shContorno.isSupported) { shContorno = null; return; }
            }
            Material m;
            if (!matsContorno.TryGetValue(espessura, out m) || m == null)
            {
                m = new Material(shContorno) { name = "ITMNovo_Contorno" };
                m.SetFloat("_Contorno", espessura);
                matsContorno[espessura] = m;
            }
            var lista = go.GetComponentsInChildren<MeshFilter>(true);
            foreach (var mf in lista)
            {
                if (mf.sharedMesh == null || mf.name.StartsWith("Contorno_")) continue;
                if (mf.transform.Find("Contorno_" + mf.name) != null) continue;   // já tem (v0.9n: as personagens HD já vêm contornadas)
                var mr = mf.GetComponent<MeshRenderer>();
                if (mr == null || !mr.enabled) continue;
                var tam = mr.bounds.size;
                if (Mathf.Max(tam.x, Mathf.Max(tam.y, tam.z)) < minimo) continue;
                var casca = Casca(mf.sharedMesh);
                if (casca == null) continue;
                var c = new GameObject("Contorno_" + mf.name);
                c.layer = mf.gameObject.layer;
                c.transform.SetParent(mf.transform, false);
                c.AddComponent<MeshFilter>().sharedMesh = casca;
                var r = c.AddComponent<MeshRenderer>();
                r.sharedMaterial = m;
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                r.receiveShadows = false;
            }
        }

        static Mesh Casca(Mesh m)
        {
            Mesh c;
            if (cascas.TryGetValue(m, out c)) return c;
            c = null;
            if (m.isReadable)
            {
                var v = m.vertices; var n = m.normals;
                if (v.Length > 0 && n.Length == v.Length)
                {
                    // normais médias por posição: nos cantos dos cubos a casca fica fechada
                    var soma = new Dictionary<Vector3, Vector3>();
                    var chave = new Vector3[v.Length];
                    for (int i = 0; i < v.Length; i++)
                    {
                        var k = new Vector3(Mathf.Round(v[i].x * 2000f), Mathf.Round(v[i].y * 2000f), Mathf.Round(v[i].z * 2000f));
                        chave[i] = k;
                        Vector3 a; soma.TryGetValue(k, out a); soma[k] = a + n[i];
                    }
                    var nn = new Vector3[v.Length];
                    for (int i = 0; i < v.Length; i++) { var s = soma[chave[i]]; nn[i] = s.sqrMagnitude > 1e-8f ? s.normalized : n[i]; }
                    var tris = new List<int>();
                    for (int s = 0; s < m.subMeshCount; s++) tris.AddRange(m.GetTriangles(s));
                    c = new Mesh { name = "Casca_" + m.name };
                    if (v.Length > 65000) c.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
                    c.vertices = v; c.normals = nn; c.triangles = tris.ToArray();
                    c.RecalculateBounds();
                }
            }
            cascas[m] = c;
            return c;
        }

        // ------------------------------------------------------------ PERSONAGEM (Paulo)
        static readonly string[] Ossos = { "Tronco", "PernaE", "CanelaE", "PernaD", "CanelaD", "BracoE", "AntebracoE", "BracoD", "AntebracoD", "Cabeca" };

    }
}
