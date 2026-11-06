using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace ITMJogo
{
    // v0.8 TESTE · ESTILO NOVO (inspiração: Angry Birds Go). Liga/desliga com CTRL+SHIFT+ALT+G no menu principal.
    // Com ele ligado:
    //   - o KART ITM (todas as cores) usa a carroçaria nova feita no Blender (Ferramentas/estilo_novo/kart_itm.py):
    //     uma peça só, arredondada, com pneus gordos e jantes, em sombreado "toon" com contorno preto;
    //   - o PAULO usa o modelo novo (Ferramentas/estilo_novo/paulo.py), nos mesmos ossos (emotes e sentar funcionam);
    //   - aparece o mapa de teste "VALE DO TESTE" na escolha de mapas.
    // Tudo o que é deste teste: este ficheiro, ITMMalhaTeste.cs, ITMGaragemTeste.cs (CTRL+SHIFT+ALT+K), Resources/ITM_Teste/, Ferramentas/estilo_novo/,
    // o mapa ITM_TesteToon e as 2 linhas que o chamam (ITMElenco.Criar e ITMKartsEspeciais.Aplicar). Para tirar: apagar isso.
    public static class ITMEstiloNovo
    {
        const string Chave = "ITM_EstiloNovo";
        public static bool Ativo { get { return PlayerPrefs.GetInt(Chave, 0) == 1; } }
        public static void Alternar() { PlayerPrefs.SetInt(Chave, Ativo ? 0 : 1); PlayerPrefs.Save(); }

        public const string CenaTeste = "ITM_TesteToon";

        // ------------------------------------------------------------ malhas (.bytes de Resources/ITM_Teste)
        public class Dados { public Mesh malha; public string[] materiais; }
        static readonly Dictionary<string, Dados> cache = new Dictionary<string, Dados>();

        public static Dados Malha(string nome)
        {
            Dados d;
            if (cache.TryGetValue(nome, out d)) return d;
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

        public static Material Toon(Color cor, Texture tex = null, float emissao = 0f, float contorno = 0.012f, float brilho = 0.25f, float sombraClara = 0f)
        {
            string k = cor.ToString() + (tex != null ? tex.name : "") + emissao + "_" + contorno + "_" + brilho + "_" + sombraClara;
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
        public static GameObject Por(Transform pai, string nome, System.Func<string, Material> material, int camada)
        {
            var d = Malha(nome);
            if (d == null) return null;
            var go = new GameObject("EstiloNovo_" + nome);
            go.layer = camada;
            go.transform.SetParent(pai, false);
            go.AddComponent<MeshFilter>().sharedMesh = d.malha;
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
            var p = Pinturas[Mathf.Clamp(k, 0, Pinturas.Length - 1)];
            Color corpo = H(p[0]), det = H(p[1]), esc = H(p[2]), jante = H(p[3]);
            if (emb == null) emb = Resources.Load<Texture2D>("ITM_KartTex/" + p[4]);
            return nome =>
            {
                switch (nome)
                {
                    case "corpo": return Toon(corpo, null, 0f, 0.012f, 0.35f);
                    case "det": return Toon(det);
                    case "escuro": return Toon(esc);
                    case "preto": return Toon(H("1b1c22"), null, 0f, 0.012f, 0.1f);
                    case "metal": return Toon(H("c9ced6"), null, 0f, 0.008f, 0.8f);
                    case "banco": return Toon(H("2a2c33"), null, 0f, 0.012f, 0.05f);
                    case "luz": return Toon(H("fff4d6"), null, 0.9f, 0.006f);
                    case "farolin": return Toon(H("ff3030"), null, 0.9f, 0.006f);
                    case "emblema": return Toon(Color.white, emb, 0f, 0f, 0f);
                    case "pneu": return Toon(H("26262b"), null, 0f, 0.012f, 0.05f);
                    case "jante": return Toon(jante, null, 0f, 0.008f, 0.7f);
                    case "madeira": return Toon(H("b8763c"), null, 0f, 0.01f, 0.05f);
                    case "madeira_esc": return Toon(H("7a4a26"), null, 0f, 0.01f, 0.05f);
                    case "corda": return Toon(H("c9a46a"), null, 0f, 0.006f, 0f);
                    case "chapa": return Toon(H("9aa1aa"), null, 0f, 0.012f, 0.5f);
                    case "ferrugem": return Toon(H("9a5a32"), null, 0f, 0.008f, 0.1f);
                    case "neon": return Toon(H("40e0ff"), null, 1.2f, 0.004f);
                }
                return Toon(Color.magenta);
            };
        }

        public static void DepoisDoKart(GameObject kart, int n, Transform kit)
        {
            if (!Ativo || kart == null || kit == null) return;
            int k = n - ITMKartsEspeciais.BaseITM;
            if (k < 0 || k >= Pinturas.Length) return;
            var emb = Resources.Load<Texture2D>("ITM_KartTex/" + Pinturas[k][4]);
            int camada = kit.gameObject.layer;
            foreach (var r in kit.GetComponentsInChildren<Renderer>(true)) r.enabled = false;   // esconde o modelo antigo
            var cor = CoresKart(k, emb);
            Por(kit, "kart_itm", cor, camada);
            // pneus novos nos pivôs que já rodam e viram (RodaITM)
            foreach (Transform t in kit.GetComponentsInChildren<Transform>(true))
            {
                if (t.name != "RodaITM") continue;
                var roda = Por(t, t.localPosition.z > 0f ? "kart_itm_roda_f" : "kart_itm_roda_t", cor, camada);
                if (roda != null && t.localPosition.x < 0f) roda.transform.localScale = new Vector3(-1f, 1f, 1f);
            }
        }

        // ------------------------------------------------------------ PERSONAGEM (Paulo)
        static readonly string[] Ossos = { "Tronco", "PernaE", "CanelaE", "PernaD", "CanelaD", "BracoE", "AntebracoE", "BracoD", "AntebracoD", "Cabeca" };

        public static void DepoisDeCriar(GameObject go, int id, bool forcar = false)
        {
            if ((!Ativo && !forcar) || go == null || id != 0) return;
            if (Malha("paulo_Cabeca") == null) return;
            // 1) encontrar os ossos (grupos sem malha) antes de apagar as peças antigas
            var ossos = new Dictionary<string, Transform>();
            foreach (var t in go.GetComponentsInChildren<Transform>(true))
            {
                if (t == go.transform || t.GetComponent<MeshFilter>() != null) continue;
                foreach (var o in Ossos)
                    if (!ossos.ContainsKey(o) && (t.name == o || t.name.StartsWith(o + "_"))) ossos[o] = t;
            }
            // 2) apagar as peças antigas já (o Sentar mede o tamanho logo a seguir, no mesmo frame)
            var velhas = new List<GameObject>();
            foreach (var mf in go.GetComponentsInChildren<MeshFilter>(true)) velhas.Add(mf.gameObject);
            foreach (var v in velhas) Object.DestroyImmediate(v);
            var estampa = Resources.Load<Texture2D>("ITM_Decals/estampa_baiano");
            System.Func<string, Material> cor = nome =>
            {
                switch (nome)
                {
                    case "pele": return Toon(H("a86c45"), null, 0f, 0.006f, 0.15f, 0.7f);
                    case "pele_esc": return Toon(H("8a5536"), null, 0f, 0.004f, 0f, 0.7f);
                    case "cabelo": return Toon(H("1d1612"), null, 0f, 0.007f, 0.2f);
                    case "tshirt": return Toon(H("12a191"), null, 0f, 0.006f, 0.1f);
                    case "ganga": return Toon(H("2f4a86"), null, 0f, 0.006f, 0.1f);
                    case "branco": return Toon(H("f4f4f2"), null, 0f, 0.006f, 0.2f);
                    case "sola": return Toon(H("2b2b30"), null, 0f, 0.005f, 0f);
                    case "olho": return Toon(H("0b0b0e"), null, 0f, 0f, 0.6f);
                    case "brilho": return Toon(Color.white, null, 0.6f, 0f, 0f);
                    case "boca": return Toon(H("5a1a1a"), null, 0f, 0.003f, 0f);
                    case "lingua": return Toon(H("d0605a"), null, 0f, 0f, 0.2f);
                    case "dente": return Toon(H("f6f3ec"), null, 0f, 0.002f, 0.1f);
                    case "estampa": return Toon(Color.white, estampa, 0f, 0f, 0f);
                }
                return Toon(Color.magenta);
            };
            int camada = go.layer;
            Por(go.transform, "paulo_Raiz", cor, camada);
            foreach (var kv in ossos) Por(kv.Value, "paulo_" + kv.Key, cor, camada);
        }

        // ------------------------------------------------------------ mapa de teste na lista
        public static ITMMapas.Mapa MapaTeste()
        {
            return new ITMMapas.Mapa
            {
                cena = CenaTeste, nome = "VALE DO TESTE", foto = "Mapas/teste_toon",
                descricao = "TESTE do estilo novo (Angry Birds Go): pista de terra, vedações, torre de madeira.\n<size=22>só aparece com CTRL+SHIFT+ALT+G</size>"
            };
        }
    }
}
