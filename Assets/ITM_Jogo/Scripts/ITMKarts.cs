using System;
using System.Collections.Generic;
using UnityEngine;

namespace ITMJogo
{
    // Lista dos karts que se podem escolher.
    //  - Karts ITM: o kart clássico do Karting com carenagem nova (cores dos karts da arte do menu).
//  - Carros especiais (ITMKartsEspeciais): Fúria e Tacho, carroçarias novas no mesmo chassis.
    //  - Karts do Karting: os prefabs "_Player" que vieram com o asset (4x4, Roadster, Muscle, HotRod...).
    // A lista de prefabs (ITM_Karts.asset em Resources) é criada automaticamente pelo editor.
    public static class ITMKarts
    {
        public const string Chave = "ITM_KartEscolhido";

        public struct Skin
        {
            public Color corpo, detalhe, chassis, rodas;
            public string painel, nariz, lados; // texturas em Resources/ITM_KartTex (ou "logo")
        }

        static Color H(string h) { return ITMUI.Hex(h); }

        // cores dos karts da arte do menu e outros no mesmo estilo
        public static readonly Skin[] Skins =
        {
            new Skin { corpo = H("141414"), detalhe = H("FFC93C"), chassis = H("2A2A2A"), rodas = H("1A1A1A"), painel = "coroa" },             // preto e dourado (coroa)
            new Skin { corpo = H("1F4FD8"), detalhe = H("FFFFFF"), chassis = H("16245E"), rodas = H("1A1A1A"), painel = "estrela" },           // azul (Dino)
            new Skin { corpo = H("F2F2F2"), detalhe = H("16161A"), chassis = H("1A1A1A"), rodas = H("1A1A1A"), painel = "raio" },              // branco e preto
            new Skin { corpo = H("1C0E0E"), detalhe = H("FF5A1F"), chassis = H("3A0E0E"), rodas = H("140808"), lados = "chama", painel = "chama" }, // magma (chamas)
            new Skin { corpo = H("FFC93C"), detalhe = H("2B2F8F"), chassis = H("2B2F8F"), rodas = H("1A1A1A"), painel = "raio" },              // amarelo e azul
            new Skin { corpo = H("2B2F8F"), detalhe = H("FFC93C"), chassis = H("12164A"), rodas = H("1A1A1A"), painel = "coroa", lados = "logo" }, // ITM
            new Skin { corpo = H("ED5C94"), detalhe = H("40CCCC"), chassis = H("2B2F8F"), rodas = H("1A1A1A"), painel = "estrela" },           // rosa favela
            new Skin { corpo = H("1FA34A"), detalhe = H("FFD23F"), chassis = H("12164A"), rodas = H("1A1A1A"), painel = "estrela" },           // verde e amarelo
        };

        public struct Opcao
        {
            public GameObject prefab;
            public int skin;        // -1 = kart original do asset
            public string chave;    // guardada no PlayerPrefs
        }

        static List<Opcao> opcoes;
        static ITMKartsLista lista;

        public static ITMKartsLista Lista
        {
            get
            {
                if (lista == null) lista = Resources.Load<ITMKartsLista>("ITM_Karts");
                return lista;
            }
        }

        public static GameObject Classico
        {
            get { var l = Lista; return l != null && l.karts != null && l.karts.Length > 0 ? l.karts[0] : null; }
        }

        // Karts tirados do jogo. Quem já os tinha comprado recebe as moedas de volta uma vez (Migrar),
        // e se estava a usar um, volta ao kart grátis (ou, se era uma cor do Kart ITM, fica com essa cor).
        // v0.6: eram iguais uns aos outros. v0.7: o grupo reduziu para 12 karts (1 por papel / raridade).
        public static readonly string[] Removidos =
        {
            "itm:7", "asset:KartClassic_Player",
            "asset:4x4_Edge_Player", "asset:4x4_Monster_Player", "asset:4x4_Tiger_Player",
            "asset:Roadster_Bullet_Player", "asset:Roadster_Kraken_Player", "asset:Roadster_Tiger_Player", "asset:Roadster_Player",
            "asset:Muscle_Phoenix_Player", "asset:Muscle_Scallop_Player", "asset:Muscle_Twotone_Player", "asset:Muscle_Wasp_Player",
        };
        public static readonly string[] RemovidosV07 =
        {
            "itm:1", "itm:2", "itm:3", "itm:4", "itm:6",            // agora são CORES do Kart ITM (itm:5)
            "esp:fusca", "esp:bolha",
            "asset:4x4_Snow_Player", "asset:TinyKart_Player", "asset:Roadster_Pouncer_Player", "asset:HotRod_Player", "asset:Muscle_Player",
        };

        public static bool Removido(string chave)
        {
            foreach (var r in Removidos) if (r == chave) return true;
            foreach (var r in RemovidosV07) if (r == chave) return true;
            return false;
        }

        // ------------------------------------------------------------ Kart ITM com cores (v0.7)
        // O Kart ITM (itm:5) é UM kart; as cores são "decalques" que se escolhem na seta ao lado do kart.
        // Ordem das cores = pinturas ITMKarts.Skins: 5 ITM, 1 Dino, 2 Raio, 3 Magma, 4 Amarelo, 6 Favela.
        public const string KartITM = "itm:5";
        public static readonly int[] CoresITM = { 5, 1, 2, 3, 4, 6 };
        public static readonly string[] NomesCoresITM = { "ITM", "DINO", "RAIO", "MAGMA", "AMARELO", "FAVELA" };
        public static int CorITM(int jogador) { return Mathf.Clamp(PlayerPrefs.GetInt("ITM_CorITM" + jogador, 0), 0, CoresITM.Length - 1); }
        public static void EscolherCorITM(int jogador, int i) { PlayerPrefs.SetInt("ITM_CorITM" + jogador, Mathf.Clamp(i, 0, CoresITM.Length - 1)); PlayerPrefs.Save(); }
        // pintura a usar para esta opção (o Kart ITM usa a cor escolhida pelo jogador)
        public static int SkinDe(Opcao o, int jogador) { return o.chave == KartITM ? CoresITM[CorITM(jogador)] : o.skin; }

        public static void Migrar()
        {
            if (PlayerPrefs.GetInt("ITM_Migrado_v06", 0) != 1)
            {
                Devolver(Removidos);
                PlayerPrefs.SetInt("ITM_Migrado_v06", 1);
            }
            if (PlayerPrefs.GetInt("ITM_Migrado_v07", 0) != 1)
            {
                // quem usava uma cor do Kart ITM fica com essa cor
                for (int j = 1; j <= 2; j++)
                {
                    string ch = j == 1 ? PlayerPrefs.GetString(Chave, ITMLoja.KartGratis) : PlayerPrefs.GetString(ITMMultijogador.ChaveKart2, "");
                    if (!ch.StartsWith("itm:")) continue;
                    int n; if (!int.TryParse(ch.Substring(4), out n)) continue;
                    int idx = System.Array.IndexOf(CoresITM, n);
                    if (idx >= 0) EscolherCorITM(j, idx);
                }
                Devolver(RemovidosV07);
                PlayerPrefs.SetInt("ITM_Migrado_v07", 1);
            }
            if (Removido(PlayerPrefs.GetString(Chave, ITMLoja.KartGratis))) PlayerPrefs.SetString(Chave, ITMLoja.KartGratis);
            if (Removido(PlayerPrefs.GetString(ITMMultijogador.ChaveKart2, ""))) PlayerPrefs.SetString(ITMMultijogador.ChaveKart2, ITMLoja.KartGratis);
            PlayerPrefs.Save();
        }

        static void Devolver(string[] lista)
        {
            int devolver = 0;
            foreach (var r in lista)
            {
                string k = "ITM_Comprado_K_" + r;
                if (PlayerPrefs.GetInt(k, 0) == 1) { devolver += ITMLoja.PrecoDoKart(r); PlayerPrefs.DeleteKey(k); }
            }
            if (devolver > 0) ITMLoja.Ganhar(devolver);
        }

        public static List<Opcao> Opcoes
        {
            get
            {
                if (opcoes != null) return opcoes;
                Migrar();
                opcoes = new List<Opcao>();
                var l = Lista;
                if (l == null || l.karts == null || l.karts.Length == 0) return opcoes;
                for (int s = 0; s < Skins.Length; s++)
                    if (!Removido("itm:" + s)) opcoes.Add(new Opcao { prefab = l.karts[0], skin = s, chave = "itm:" + s });
                for (int e = 0; e < ITMKartsEspeciais.Total; e++)
                    if (!Removido(ITMKartsEspeciais.Chaves[e])) opcoes.Add(new Opcao { prefab = l.karts[0], skin = ITMKartsEspeciais.Base + e, chave = ITMKartsEspeciais.Chaves[e] });
                foreach (var k in l.karts)
                    if (k != null && !Removido("asset:" + k.name)) opcoes.Add(new Opcao { prefab = k, skin = -1, chave = "asset:" + k.name });
                // da raridade mais comum para a mais rara (ordem estável dentro de cada raridade)
                var ordem = new Dictionary<string, int>();
                for (int i = 0; i < opcoes.Count; i++) ordem[opcoes[i].chave] = i;
                opcoes.Sort((a, b) =>
                {
                    int c = ITMClasses.RaridadeKart(a.chave).CompareTo(ITMClasses.RaridadeKart(b.chave));
                    return c != 0 ? c : ordem[a.chave].CompareTo(ordem[b.chave]);
                });
                return opcoes;
            }
        }

        public static int IndiceEscolhido()
        {
            string c = PlayerPrefs.GetString(Chave, "itm:5");
            var o = Opcoes;
            for (int i = 0; i < o.Count; i++) if (o[i].chave == c) return i;
            return 0;
        }

        public static void Guardar(int i)
        {
            var o = Opcoes;
            if (i >= 0 && i < o.Count) { PlayerPrefs.SetString(Chave, o[i].chave); PlayerPrefs.Save(); }
        }

        // ------------------------------------------------------------ cópia só visual (menus)
        // Cria o kart sem física nem scripts (para mostrar no ecrã de escolha).
        public static GameObject CriarVisual(GameObject prefab, Transform pai)
        {
            var suporte = new GameObject("tmp");
            suporte.SetActive(false);
            var go = UnityEngine.Object.Instantiate(prefab, suporte.transform);
            go.name = prefab.name;
            Despir(go);
            go.transform.SetParent(pai, false);
            UnityEngine.Object.Destroy(suporte);
            return go;
        }

        static bool Manter(Component c)
        {
            if (c is Transform || c is MeshFilter || c is MeshRenderer || c is SkinnedMeshRenderer || c is Animator) return true;
            var ns = c.GetType().Namespace;
            return ns != null && ns.StartsWith("TMPro");
        }

        static bool NecessarioParaOutros(Component c, Component[] todos)
        {
            foreach (var o in todos)
            {
                if (o == null || o == c || o.gameObject != c.gameObject) continue;
                foreach (RequireComponent rc in o.GetType().GetCustomAttributes(typeof(RequireComponent), true))
                {
                    foreach (var t in new[] { rc.m_Type0, rc.m_Type1, rc.m_Type2 })
                        if (t != null && t.IsAssignableFrom(c.GetType())) return true;
                }
            }
            return false;
        }

        // ordem para apagar: primeiro quem depende dos outros
        static int Prioridade(Component c)
        {
            if (c is MonoBehaviour) return 0;
            if (c is Renderer) return 1;
            if (c is Joint) return 2;
            if (c is Collider) return 3;
            if (c is Rigidbody) return 5;
            return 4;
        }

        static void Despir(GameObject go)
        {
            for (int volta = 0; volta < 12; volta++)
            {
                var todos = go.GetComponentsInChildren<Component>(true);
                var apagar = new List<Component>();
                foreach (var c in todos)
                    if (c != null && !Manter(c) && !NecessarioParaOutros(c, todos)) apagar.Add(c);
                if (apagar.Count == 0) break;
                int menor = int.MaxValue;
                foreach (var c in apagar) menor = Mathf.Min(menor, Prioridade(c));
                foreach (var c in apagar) if (Prioridade(c) == menor) UnityEngine.Object.DestroyImmediate(c);
            }
            foreach (var a in go.GetComponentsInChildren<Animator>(true)) a.cullingMode = AnimatorCullingMode.AlwaysAnimate;
        }

        // ------------------------------------------------------------ carenagem ITM
        static readonly Dictionary<string, Material> mats = new Dictionary<string, Material>();

        public static Material Mat(Color c, float brilho, Texture tex = null, bool recorte = false)
        {
            string k = ColorUtility.ToHtmlStringRGBA(c) + brilho + (tex != null ? tex.name : "") + recorte;
            Material m;
            if (mats.TryGetValue(k, out m) && m != null) return m;
            var sh = Shader.Find("Universal Render Pipeline/Lit");
            if (sh == null) sh = Shader.Find("Standard");
            m = new Material(sh);
            m.color = c;
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", c);
            if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", brilho);
            if (m.HasProperty("_Glossiness")) m.SetFloat("_Glossiness", brilho);
            if (tex != null)
            {
                m.mainTexture = tex;
                if (m.HasProperty("_BaseMap")) m.SetTexture("_BaseMap", tex);
            }
            if (recorte)
            {
                m.SetFloat("_AlphaClip", 1f);
                m.SetFloat("_Cutoff", 0.5f);
                m.EnableKeyword("_ALPHATEST_ON");
                m.SetOverrideTag("RenderType", "TransparentCutout");
                m.renderQueue = 2450;
            }
            mats[k] = m;
            return m;
        }

        static Texture2D Tex(string nome)
        {
            if (string.IsNullOrEmpty(nome)) return null;
            if (nome == "logo") return Resources.Load<Texture2D>("ITM_UI/logo_itm_kart");
            return Resources.Load<Texture2D>("ITM_KartTex/" + nome);
        }

        static Transform Procurar(Transform t, string nome)
        {
            if (t.name == nome) return t;
            for (int i = 0; i < t.childCount; i++)
            {
                var r = Procurar(t.GetChild(i), nome);
                if (r != null) return r;
            }
            return null;
        }

        // Limites da malha do renderer no espaço do kart.
        static Bounds LimitesLocal(Renderer r, Transform kart)
        {
            Mesh m = null;
            var smr = r as SkinnedMeshRenderer;
            if (smr != null) m = smr.sharedMesh;
            else { var mf = r.GetComponent<MeshFilter>(); if (mf != null) m = mf.sharedMesh; }
            Bounds mb = m != null ? m.bounds : new Bounds(r.transform.InverseTransformPoint(r.bounds.center), Vector3.one);
            Bounds b = new Bounds(); bool tem = false;
            for (int i = 0; i < 8; i++)
            {
                var p = new Vector3((i & 1) == 0 ? mb.min.x : mb.max.x, (i & 2) == 0 ? mb.min.y : mb.max.y, (i & 4) == 0 ? mb.min.z : mb.max.z);
                var l = kart.InverseTransformPoint(r.transform.TransformPoint(p));
                if (!tem) { b = new Bounds(l, Vector3.zero); tem = true; } else b.Encapsulate(l);
            }
            return b;
        }

        // Pinta o kart clássico e põe-lhe a carenagem ITM.
        public static void AplicarSkin(GameObject kart, int s)
        {
            if (ITMKartsEspeciais.E(s)) { ITMKartsEspeciais.Aplicar(kart, s - ITMKartsEspeciais.Base); return; }
            if (kart == null || s < 0 || s >= Skins.Length) return;
            // karts ITM remodelados (Ferramentas/carros_itm.py): nariz redondo com emblema, pontões, motor atrás
            if (ITMKartsEspeciais.BaseITM + s < ITMKartsEspeciaisDados.Total) { ITMKartsEspeciais.Aplicar(kart, ITMKartsEspeciais.BaseITM + s); return; }
            var sk = Skins[s];
            Renderer corpo = null;
            foreach (var r in kart.GetComponentsInChildren<Renderer>(true))
            {
                if (r.name == "Kart_Body") { corpo = r; break; }
                if (corpo == null && r.sharedMaterial != null && r.sharedMaterial.name.StartsWith("KartBody")) corpo = r;
            }
            if (corpo == null) { Debug.LogWarning("ITM: não encontrei o corpo do kart em " + kart.name); return; }

            corpo.sharedMaterial = Mat(sk.chassis, 0.5f);
            foreach (var r in kart.GetComponentsInChildren<Renderer>(true))
                if (r.name.StartsWith("Wheel")) r.sharedMaterial = Mat(sk.rodas, 0.25f);

            var velho = Procurar(kart.transform, "ITM_Carenagem");
            if (velho != null) UnityEngine.Object.Destroy(velho.gameObject);

            Bounds lb = LimitesLocal(corpo, kart.transform);
            // o modelo original está em centímetros: 197 cm de comprimento, centro em (0, 34.4, -4.6)
            float k = lb.size.z / 197f;
            Vector3 c0 = lb.center;
            Func<float, float, float, Vector3> P = (x, y, z) => c0 + new Vector3(x, y - 34.4f, z + 4.6f) * k;
            Func<float, float, float, Vector3> S = (x, y, z) => new Vector3(x, y, z) * k;

            var kit = new GameObject("ITM_Carenagem").transform;
            kit.SetParent(kart.transform, false);
            int camada = corpo.gameObject.layer;

            var mCorpo = Mat(sk.corpo, 0.7f);
            var mDet = Mat(sk.detalhe, 0.6f);

            // nariz (frente) com a ponta arredondada
            var nariz = Peca(PrimitiveType.Cube, kit, "Nariz", P(0, 15, 78), Vector3.zero, S(54, 22, 30), mCorpo, camada);
            Peca(PrimitiveType.Capsule, kit, "NarizPonta", P(0, 15, 93), new Vector3(0, 0, 90), new Vector3(22 * k, 27 * k, 22 * k), mCorpo, camada);
            Peca(PrimitiveType.Cube, kit, "NarizRisca", P(0, 26.2f, 67), Vector3.zero, S(46, 0.8f, 5), mDet, camada);
            // painel da frente (inclinado, à frente do volante)
            Peca(PrimitiveType.Cube, kit, "Painel", P(0, 21, 46), new Vector3(24, 0, 0), S(42, 6, 34), mCorpo, camada);
            // pontões laterais
            for (int lado = -1; lado <= 1; lado += 2)
            {
                var pod = Peca(PrimitiveType.Cube, kit, "Pontao", P(lado * 43, 11, -6), Vector3.zero, S(20, 15, 68), mCorpo, camada);
                Peca(PrimitiveType.Capsule, kit, "PontaoFrente", P(lado * 43, 11, 28), new Vector3(90, 0, 0), new Vector3(20 * k, 10 * k, 15 * k), mCorpo, camada);
                Peca(PrimitiveType.Cube, kit, "PontaoRisca", P(lado * 43, 18.9f, -6), Vector3.zero, S(7, 0.8f, 68), mDet, camada);
                var tl = Tex(sk.lados);
                if (tl != null)
                {
                    bool chama = sk.lados == "chama";
                    // chamas: ocupam o pontão e apontam sempre para trás; logo: mais pequeno e sem espelhar
                    float w = chama ? 0.85f : 0.42f, h = chama ? 0.85f : 0.95f;
                    var d = Peca(PrimitiveType.Quad, pod.transform, "Decal", new Vector3(lado * 0.51f, 0, 0), new Vector3(0, -lado * 90, 0), new Vector3(w, h, 1f), Mat(Color.white, 0.5f, tl, true), camada);
                    if (lado < 0 && chama) d.transform.localScale = new Vector3(-w, h, 1f);
                }
            }
            // para-choques de trás
            Peca(PrimitiveType.Cube, kit, "ParaChoques", P(0, 9, -99), Vector3.zero, S(104, 9, 9), mDet, camada);

            var tp = Tex(sk.painel);
            if (tp != null)
                Peca(PrimitiveType.Quad, nariz.transform, "Decal", new Vector3(0, 0.53f, 0.05f), new Vector3(90, 0, 0), new Vector3(26f / 54f, 26f / 30f, 1f), Mat(Color.white, 0.5f, tp, true), camada);
            var tn = Tex(sk.nariz);
            if (tn != null)
                Peca(PrimitiveType.Quad, nariz.transform, "Logo", new Vector3(0, 0.51f, -0.05f), new Vector3(90, 0, 0), new Vector3(44f / 54f, 22f / 30f, 1f), Mat(Color.white, 0.5f, tn, true), camada);

            // a carenagem acompanha o chassis (que salta com a suspensão)
            var osso = Procurar(kart.transform, "KartBase");
            kit.SetParent(osso != null ? osso : corpo.transform, true);
            ITMVidaCarro.Ligar(kart, kit);
        }

        static GameObject Peca(PrimitiveType t, Transform pai, string nome, Vector3 pos, Vector3 rot, Vector3 esc, Material m, int camada)
        {
            var g = GameObject.CreatePrimitive(t);
            g.name = nome;
            var c = g.GetComponent<Collider>();
            if (c != null) UnityEngine.Object.DestroyImmediate(c);
            g.layer = camada;
            g.transform.SetParent(pai, false);
            g.transform.localPosition = pos;
            g.transform.localRotation = Quaternion.Euler(rot);
            g.transform.localScale = esc;
            var r = g.GetComponent<Renderer>();
            r.sharedMaterial = m;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.On;
            return g;
        }
    }
}
