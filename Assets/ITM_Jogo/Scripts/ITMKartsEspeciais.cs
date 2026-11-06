using System.Collections.Generic;
using UnityEngine;

namespace ITMJogo
{
    // Carros especiais: carroçarias novas montadas no chassis do kart clássico (rodas, física e piloto continuam os dele).
    //   0 = Fúria  (superdesportivo genérico, sem marcas)
    //   1 = Tacho  (panela com caldo verde)
    // A geometria vem de ITMKartsEspeciaisDados.cs (gerado por Ferramentas/carros_especiais.py), em centímetros
    // no espaço do modelo do kart clássico, tal como a carenagem de ITMKarts.AplicarSkin.
    public static class ITMKartsEspeciais
    {
        public const int Base = 100;   // valor de "skin" a partir do qual o kart é especial

        public static readonly string[] Nomes = { "Fúria", "Tacho", "Foguete", "JDM 09", "Cachorro-Quente", "Fusca Azul", "Bolha", "Chuveiro", "Tanque", "Pesadelo" };
        public static readonly string[] Chaves = { "esp:furia", "esp:tacho", "esp:foguete", "esp:jdm09", "esp:hotdog", "esp:fusca", "esp:bolha", "esp:chuveiro", "esp:tanque", "esp:pesadelo" };
        public static readonly string[] Descricoes =
        {
            "Superdesportivo ITM sem defeitos: rápido, ágil e com bons mini-turbos.",
            "O tacho da avó com caldo verde. Leve e muito ágil.",
            "Carro-foguete: o mais rápido em reta, mas custa a virar.",
            "Sedan de 2009 rebaixado. Mais lento, mas o rei dos mini-turbos.",
            "Salsicha, mostarda e ketchup. Escorrega... e carrega mini-turbos a escorregar.",
            "O clássico redondinho, em azul. Nunca avaria.",
            "Uma bolha de sabão com rodas: só se vê o contorno.",
            "Banheira com chuveiro: mais rápida do que o Tacho, drift aberto.",
            "Tanque de lagartas: rápido e impossível de empurrar, mas vira pouco.",
            "CELESTIAL. O carro de pesadelo: turbina à frente, asas atrás e néons vermelhos. O melhor do jogo.",
        };
        public static int Total { get { return Mathf.Min(Nomes.Length, ITMKartsEspeciaisDados.Total); } }

        public static bool E(int skin) { return skin >= Base && skin < Base + Total; }

        static readonly Dictionary<string, Material> mats = new Dictionary<string, Material>();
        static readonly Dictionary<int, Mesh> malhas = new Dictionary<int, Mesh>();

        // modelos dos karts ITM (remodelados ao estilo do menu): vêm a seguir aos especiais nos dados
        public static int BaseITM { get { return Nomes.Length; } }

        public static void Aplicar(GameObject kart, int n)
        {
            if (kart == null || n < 0 || n >= ITMKartsEspeciaisDados.Total) return;
            Renderer corpo = null;
            foreach (var r in kart.GetComponentsInChildren<Renderer>(true))
            {
                if (r.name == "Kart_Body") { corpo = r; break; }
                if (corpo == null && r.sharedMaterial != null && r.sharedMaterial.name.StartsWith("KartBody")) corpo = r;
            }
            if (corpo == null) { Debug.LogWarning("ITM: não encontrei o corpo do kart em " + kart.name); return; }

            var velho = Procurar(kart.transform, "ITM_Carenagem");
            if (velho != null) Object.Destroy(velho.gameObject);

            // medir antes de esconder o corpo original (tem o banco e o volante antigos)
            Bounds lb = LimitesLocal(corpo, kart.transform);
            float k = lb.size.z / 197f;
            corpo.enabled = false;

            var rodas = new List<Transform>();
            var rodasR = new List<Renderer>();
            foreach (var r in kart.GetComponentsInChildren<Renderer>(true))
                if (r.name.StartsWith("Wheel"))
                {
                    r.sharedMaterial = Mat("roda", Color.black, 0.3f, 0f, Color.black, 0f, null);
                    r.enabled = true;
                    rodas.Add(r.transform);
                    rodasR.Add(r);
                }
            var falsasVelhas = kart.GetComponent<ITMRodasFalsas>();
            if (falsasVelhas != null) Object.Destroy(falsasVelhas);

            var kit = new GameObject("ITM_Carenagem").transform;
            kit.SetParent(kart.transform, false);
            // origem do espaço em cm: P(x, y, z) = centro + (x, y - 34.4, z + 4.6) * k
            kit.localPosition = lb.center + new Vector3(0f, -34.4f, 4.6f) * k;
            kit.localRotation = Quaternion.identity;
            kit.localScale = Vector3.one * k;
            int camada = corpo.gameObject.layer;

            // malhas (corpo, panela...)
            var nomesM = ITMKartsEspeciaisDados.Malhas(n);
            for (int i = 0; i < nomesM.Length; i++)
            {
                var go = new GameObject("Carro_" + nomesM[i]);
                go.layer = camada;
                go.transform.SetParent(kit, false);
                go.AddComponent<MeshFilter>().sharedMesh = Malha(n, i);
                var mr = go.AddComponent<MeshRenderer>();
                mr.sharedMaterial = MatDados(nomesM[i]);
            }

            // peças simples
            var p = ITMKartsEspeciaisDados.Pecas(n);
            var pm = ITMKartsEspeciaisDados.PecasMat(n);
            var pn = ITMKartsEspeciaisDados.PecasNome(n);
            var jantes = new List<Transform>();
            var pneus = new List<Transform>();
            for (int i = 0, j = 0; i + 9 < p.Length; i += 10, j++)
            {
                if (pn[j].StartsWith("ITM_Lugar"))
                {
                    // marcador (invisível) do lugar do piloto: ITMSentar lê-o
                    var lg = new GameObject(pn[j]).transform;
                    lg.SetParent(kit, false);
                    lg.localPosition = new Vector3(p[i + 1], p[i + 2], p[i + 3]);
                    lg.localScale = new Vector3(p[i + 7], p[i + 8], p[i + 9]);
                    continue;
                }
                PrimitiveType tipo = PrimitiveType.Cube;
                switch ((int)p[i])
                {
                    case 1: tipo = PrimitiveType.Sphere; break;
                    case 2: tipo = PrimitiveType.Cylinder; break;
                    case 3: tipo = PrimitiveType.Capsule; break;
                    case 4: tipo = PrimitiveType.Quad; break;
                }
                var g = GameObject.CreatePrimitive(tipo);
                var col = g.GetComponent<Collider>();
                if (col != null) Object.DestroyImmediate(col);
                g.name = pn[j];
                g.layer = camada;
                g.transform.SetParent(kit, false);
                g.transform.localPosition = new Vector3(p[i + 1], p[i + 2], p[i + 3]);
                g.transform.localRotation = Quaternion.Euler(p[i + 4], p[i + 5], p[i + 6]);
                g.transform.localScale = new Vector3(p[i + 7], p[i + 8], p[i + 9]);
                g.GetComponent<Renderer>().sharedMaterial = MatDados(pm[j]);
                // as jantes ficam junto às rodas (por fora); penduram-se na roda mais próxima para rodarem com ela
                if (pn[j].StartsWith("Jante")) jantes.Add(g.transform);
                if (pn[j] == "Pneu") pneus.Add(g.transform);
            }
            if (pneus.Count > 0)
            {
                // o carro tem pneus próprios, nas cavas certas: escondem-se as rodas do kart e os pneus copiam-lhes o rodar e o virar
                foreach (var r in rodasR) r.enabled = false;
                var eixos = new List<Transform>();
                foreach (var pneu in pneus)
                {
                    var eixo = new GameObject("RodaITM").transform;
                    eixo.SetParent(kit, false);
                    eixo.localPosition = pneu.localPosition;
                    pneu.SetParent(eixo, true);
                    eixos.Add(eixo);
                }
                foreach (var j in jantes)
                {
                    Transform melhor = null; float d = float.MaxValue;
                    foreach (var e in eixos)
                    {
                        float dd = (e.localPosition - j.localPosition).sqrMagnitude;
                        if (dd < d) { d = dd; melhor = e; }
                    }
                    if (melhor != null) j.SetParent(melhor, true);
                }
                var rf = kart.AddComponent<ITMRodasFalsas>();
                rf.Ligar(eixos, rodas);
                jantes.Clear();
            }
            foreach (var j in jantes)
            {
                Transform melhor = null; float d = float.MaxValue;
                foreach (var r in rodas)
                {
                    float dd = (r.GetComponent<Renderer>().bounds.center - j.position).sqrMagnitude;
                    if (dd < d) { d = dd; melhor = r; }
                }
                if (melhor != null) j.SetParent(melhor, true);
            }

            // a carroçaria acompanha o chassis (que salta com a suspensão)
            var osso = Procurar(kart.transform, "KartBase");
            kit.SetParent(osso != null ? osso : corpo.transform, true);
            ITMVidaCarro.Ligar(kart, kit);
            ITMEstiloNovo.DepoisDoKart(kart, n, kit);   // v0.8 teste do estilo novo (CTRL+SHIFT+ALT+G)
        }

        static Mesh Malha(int carro, int i)
        {
            int chave = carro * 100 + i;
            Mesh m;
            if (malhas.TryGetValue(chave, out m) && m != null) return m;
            var v = ITMKartsEspeciaisDados.V(carro, i);
            var nn = ITMKartsEspeciaisDados.N(carro, i);
            var t = ITMKartsEspeciaisDados.T(carro, i);
            var vs = new Vector3[v.Length / 3];
            var ns = new Vector3[vs.Length];
            for (int k = 0; k < vs.Length; k++)
            {
                vs[k] = new Vector3(v[k * 3], v[k * 3 + 1], v[k * 3 + 2]);
                ns[k] = new Vector3(nn[k * 3], nn[k * 3 + 1], nn[k * 3 + 2]);
            }
            m = new Mesh { name = "ITM_Especial_" + carro + "_" + i };
            if (vs.Length > 65000) m.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
            m.vertices = vs;
            m.normals = ns;
            m.triangles = t;
            m.RecalculateBounds();
            malhas[chave] = m;
            return m;
        }

        static Material MatDados(string chave)
        {
            Material m;
            if (mats.TryGetValue(chave, out m) && m != null) return m;
            var d = ITMKartsEspeciaisDados.Materiais;
            for (int i = 0; i + 7 < d.Length; i += 8)
            {
                if (d[i] != chave) continue;
                float liso = Num(d[i + 2]), metal = Num(d[i + 3]), ei = Num(d[i + 5]), alfa = Num(d[i + 7]);
                Color em = string.IsNullOrEmpty(d[i + 4]) ? Color.black : ITMUI.Hex(d[i + 4].TrimStart('#'));
                var cor = ITMUI.Hex(d[i + 1].TrimStart('#'));
                cor.a = alfa;
                return Mat(chave, cor, liso, metal, em, ei, d[i + 6]);
            }
            return Mat(chave, Color.magenta, 0.3f, 0f, Color.black, 0f, null);
        }

        static float Num(string s)
        {
            float f;
            return float.TryParse(s, System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out f) ? f : 0f;
        }

        static Material Mat(string chave, Color c, float liso, float metal, Color emissao, float intensidade, string tex)
        {
            Material m;
            if (mats.TryGetValue(chave, out m) && m != null) return m;
            if (tex == "bolha")
            {
                // bolha de sabão: só o contorno irisado (Resources/ITM_Shaders/ITM_Bolha.shader)
                var shB = Shader.Find("ITM/Bolha");
                if (shB == null) shB = Resources.Load<Shader>("ITM_Shaders/ITM_Bolha");
                if (shB != null)
                {
                    m = new Material(shB) { name = "ITM_" + chave };
                    m.SetColor("_Color", new Color(1f, 1f, 1f, 1f));
                    m.renderQueue = (int)UnityEngine.Rendering.RenderQueue.Transparent + 10;
                    mats[chave] = m;
                    return m;
                }
                tex = null;
            }
            var sh = Shader.Find("Universal Render Pipeline/Lit");
            if (sh == null) sh = Shader.Find("Standard");
            m = new Material(sh) { name = "ITM_" + chave };
            m.color = c;
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", c);
            if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", liso * 0.85f);
            if (m.HasProperty("_Glossiness")) m.SetFloat("_Glossiness", liso * 0.85f);
            if (m.HasProperty("_Metallic")) m.SetFloat("_Metallic", metal);
            if (c.a < 0.99f) Transparente(m);
            if (intensidade > 0f)
            {
                m.EnableKeyword("_EMISSION");
                m.SetColor("_EmissionColor", emissao * intensidade);
                m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeEmissive;
            }
            if (!string.IsNullOrEmpty(tex))
            {
                var t = tex == "logo" ? Resources.Load<Texture2D>("ITM_UI/logo_itm_kart") : Resources.Load<Texture2D>("ITM_KartTex/" + tex);
                if (t != null)
                {
                    m.mainTexture = t;
                    if (m.HasProperty("_BaseMap")) m.SetTexture("_BaseMap", t);
                    m.SetFloat("_AlphaClip", 1f);
                    m.SetFloat("_Cutoff", 0.5f);
                    m.EnableKeyword("_ALPHATEST_ON");
                    m.SetOverrideTag("RenderType", "TransparentCutout");
                    m.renderQueue = 2450;
                }
            }
            mats[chave] = m;
            return m;
        }

        // Vidro: material Lit do URP em modo transparente.
        static void Transparente(Material m)
        {
            if (m.HasProperty("_Surface")) m.SetFloat("_Surface", 1f);
            if (m.HasProperty("_Blend")) m.SetFloat("_Blend", 0f);
            m.SetOverrideTag("RenderType", "Transparent");
            m.SetInt("_SrcBlend", (int)UnityEngine.Rendering.BlendMode.SrcAlpha);
            m.SetInt("_DstBlend", (int)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
            m.SetInt("_ZWrite", 0);
            m.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
            m.DisableKeyword("_ALPHATEST_ON");
            m.renderQueue = (int)UnityEngine.Rendering.RenderQueue.Transparent;
            // Built-in (Standard)
            if (m.HasProperty("_Mode")) { m.SetFloat("_Mode", 3f); m.EnableKeyword("_ALPHAPREMULTIPLY_ON"); }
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

        // Limites da malha do renderer no espaço do kart (igual ao ITMKarts).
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
                var q = new Vector3((i & 1) == 0 ? mb.min.x : mb.max.x, (i & 2) == 0 ? mb.min.y : mb.max.y, (i & 4) == 0 ? mb.min.z : mb.max.z);
                var l = kart.InverseTransformPoint(r.transform.TransformPoint(q));
                if (!tem) { b = new Bounds(l, Vector3.zero); tem = true; } else b.Encapsulate(l);
            }
            return b;
        }
    }

    // Pneus dos carros especiais: seguem o rodar (e o virar das da frente) das rodas escondidas do kart.
    public class ITMRodasFalsas : MonoBehaviour
    {
        Transform[] falsas, reais;
        Quaternion[] r0, f0;

        public void Ligar(List<Transform> eixos, List<Transform> rodas)
        {
            int n = eixos.Count;
            falsas = new Transform[n]; reais = new Transform[n]; r0 = new Quaternion[n]; f0 = new Quaternion[n];
            var inv = Quaternion.Inverse(transform.rotation);
            for (int i = 0; i < n; i++)
            {
                falsas[i] = eixos[i];
                Vector3 pf = transform.InverseTransformPoint(eixos[i].position);
                float d = float.MaxValue;
                foreach (var r in rodas)
                {
                    if (r == null) continue;
                    var rr = r.GetComponent<Renderer>();
                    Vector3 pr = transform.InverseTransformPoint(rr != null ? rr.bounds.center : r.position);
                    // mesmo lado e mesmo eixo (frente / trás)
                    float dd = (pr - pf).sqrMagnitude + (Mathf.Sign(pr.x) != Mathf.Sign(pf.x) ? 1000f : 0f);
                    if (dd < d) { d = dd; reais[i] = r; }
                }
                r0[i] = reais[i] != null ? inv * reais[i].rotation : Quaternion.identity;
                f0[i] = inv * eixos[i].rotation;
            }
        }

        void LateUpdate()
        {
            if (falsas == null) return;
            var q = transform.rotation;
            var inv = Quaternion.Inverse(q);
            for (int i = 0; i < falsas.Length; i++)
            {
                if (falsas[i] == null || reais[i] == null) continue;
                var delta = (inv * reais[i].rotation) * Quaternion.Inverse(r0[i]);
                falsas[i].rotation = q * delta * f0[i];
            }
        }
    }
}
