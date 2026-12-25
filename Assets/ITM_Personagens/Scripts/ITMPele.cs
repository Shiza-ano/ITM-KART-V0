using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace ITMPersonagens
{
    // 22/12: PERSONAGENS 5.6. O corpo, a roupa e o cabelo passam a ser UMA malha com pele (dobra nos cotovelos, joelhos e anca) com a cor
    // em cada vértice; do modelo antigo ficam a cabeça, os olhos, a boca e os acessórios. Os ficheiros são feitos por
    // Ferramentas/remake/personagens_56/exporta.py -> Resources/ITM_Pers56/<id>.bytes. Se o ficheiro não existir, fica o modelo antigo inteiro.
    public class ITMPele : MonoBehaviour
    {
        public float meia, fundo;          // meia largura e frente do corpo (m), para os emotes não meterem os braços lá dentro

        class Dados
        {
            public int total; public HashSet<int> ficam = new HashSet<int>(); public Dictionary<int, float[]> muda = new Dictionary<int, float[]>();
            public string[] ossos; public Vector3[] v, n; public Color32[] c; public List<Vector4> m; public BoneWeight[] w; public int[] t; public float meia, fundo; public Mesh malha;
        }
        static readonly Dictionary<int, Dados> cache = new Dictionary<int, Dados>();
        static Material mat, matContorno;
        public static bool Ligada = true;

        static Dados Ler(int id)
        {
            Dados d; if (cache.TryGetValue(id, out d)) return d;
            cache[id] = null;
            var ta = Resources.Load<TextAsset>("ITM_Pers56/" + id); if (ta == null) return null;
            d = new Dados();
            using (var r = new BinaryReader(new MemoryStream(ta.bytes)))
            {
                r.ReadBytes(4); d.total = r.ReadInt32(); int nf = r.ReadInt32(), nm = r.ReadInt32(), no = r.ReadInt32(), nv = r.ReadInt32(); d.meia = r.ReadSingle(); d.fundo = r.ReadSingle();
                for (int i = 0; i < nf; i++) d.ficam.Add(r.ReadInt32());
                for (int i = 0; i < nm; i++) { int k = r.ReadInt32(); var a = new float[6]; for (int j = 0; j < 6; j++) a[j] = r.ReadSingle(); d.muda[k] = a; }
                d.ossos = new string[no]; for (int i = 0; i < no; i++) d.ossos[i] = System.Text.Encoding.UTF8.GetString(r.ReadBytes(r.ReadInt32()));
                d.v = new Vector3[nv]; d.n = new Vector3[nv]; d.c = new Color32[nv]; d.m = new List<Vector4>(nv); d.w = new BoneWeight[nv];
                for (int i = 0; i < nv; i++)
                {
                    d.v[i] = new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle());
                    d.n[i] = new Vector3(r.ReadSByte() / 127f, r.ReadSByte() / 127f, r.ReadSByte() / 127f); r.ReadSByte();
                    d.c[i] = new Color32(r.ReadByte(), r.ReadByte(), r.ReadByte(), r.ReadByte());
                    d.m.Add(new Vector4(r.ReadByte() / 255f, r.ReadByte() / 255f, r.ReadByte() / 255f, r.ReadByte() / 255f));
                    int a0 = r.ReadByte(), a1 = r.ReadByte(), a2 = r.ReadByte(), a3 = r.ReadByte(); float w0 = r.ReadByte(), w1 = r.ReadByte(), w2 = r.ReadByte(), w3 = r.ReadByte(), s = Mathf.Max(1f, w0 + w1 + w2 + w3);
                    d.w[i] = new BoneWeight { boneIndex0 = a0, boneIndex1 = a1, boneIndex2 = a2, boneIndex3 = a3, weight0 = w0 / s, weight1 = w1 / s, weight2 = w2 / s, weight3 = w3 / s };
                }
                int nt = r.ReadInt32(); d.t = new int[nt]; for (int i = 0; i < nt; i++) d.t[i] = r.ReadInt32();
            }
            cache[id] = d; return d;
        }

        // antes de montar as peças antigas: diz ao ITMKit quais ficam e quais mudam de sítio
        public static void Preparar(int id)
        {
            ITMKit.conta = 0; ITMKit.ficam = null; ITMKit.muda = null;
            var d = Ligada ? Ler(id) : null; if (d == null) return;
            ITMKit.ficam = d.ficam; ITMKit.muda = d.muda;
        }

        static string Limpo(string n) { int i = n.LastIndexOf('_'); int k; return i > 0 && int.TryParse(n.Substring(i + 1), out k) ? n.Substring(0, i) : n; }

        public static void Vestir(GameObject go, int id)
        {
            int feitas = ITMKit.conta; ITMKit.ficam = null; ITMKit.muda = null;
            var d = Ligada ? Ler(id) : null; if (d == null || go == null) return;
            if (feitas != d.total) Debug.LogWarning("ITM: a personagem " + id + " mudou de peças (" + feitas + " em vez de " + d.total + "): correr o exporta.py outra vez");
            if (mat == null)
            {
                var sh = Resources.Load<Shader>("ITM_Shaders/ITM_Vivo") ?? Shader.Find("Universal Render Pipeline/Lit");
                mat = new Material(sh) { name = "ITM_Vivo" };
                var sc = Resources.Load<Shader>("ITM_Teste/ITM_Contorno"); if (sc != null) { matContorno = new Material(sc) { name = "ITMNovo_Contorno" }; matContorno.SetFloat("_Contorno", 0.006f); }
            }
            var todos = new Dictionary<string, Transform>();
            foreach (var t in go.GetComponentsInChildren<Transform>(true)) { string n = Limpo(t.name); if (!todos.ContainsKey(n)) todos[n] = t; }
            var ossos = new Transform[d.ossos.Length]; var bind = new Matrix4x4[ossos.Length]; var raiz = go.transform;
            for (int i = 0; i < ossos.Length; i++)
            {
                Transform t; ossos[i] = d.ossos[i] != "raiz" && todos.TryGetValue(d.ossos[i], out t) ? t : raiz;
                bind[i] = ossos[i].worldToLocalMatrix * raiz.localToWorldMatrix;
            }
            if (d.malha == null)
            {
                var m = new Mesh { name = "Pele56_" + id, indexFormat = d.v.Length > 65000 ? UnityEngine.Rendering.IndexFormat.UInt32 : UnityEngine.Rendering.IndexFormat.UInt16 };
                m.vertices = d.v; m.normals = d.n; m.colors32 = d.c; m.SetUVs(0, d.m); m.boneWeights = d.w; m.triangles = d.t; m.bindposes = bind; m.RecalculateBounds(); d.malha = m;
            }
            var g = new GameObject("Pele56"); g.transform.SetParent(raiz, false);
            var s = g.AddComponent<SkinnedMeshRenderer>();
            s.sharedMesh = d.malha; s.bones = ossos; s.rootBone = raiz;
            s.sharedMaterials = matContorno != null ? new[] { mat, matContorno } : new[] { mat };
            var bb = d.malha.bounds; s.localBounds = bb;
            var p = go.AddComponent<ITMPele>(); p.meia = d.meia; p.fundo = d.fundo;
            if (id == 94 || id == 95 || id == 97) go.AddComponent<ITMEfeitos>().tipo = id == 95 ? ITMEfeitos.Tipo.AuraVirus : ITMEfeitos.Tipo.AuraFogo;   // 24/12: Dyaze e Vírus
        }

        // 25/12: sentado no kart, a capa e as abas do casaco (presas ao tronco, atrás e abaixo da cintura) encolhem para cima do banco
        static readonly Dictionary<int, Mesh> sentadas = new Dictionary<int, Mesh>();
        public static void CapaSentada(GameObject go, int id)
        {
            var d = Ler(id); if (d == null || d.malha == null) return; Mesh m;
            if (!sentadas.TryGetValue(id, out m) || m == null)
            {
                int tr = System.Array.IndexOf(d.ossos, "Tronco"); var v = (Vector3[])d.v.Clone();
                for (int i = 0; i < v.Length; i++)
                    if (d.w[i].boneIndex0 == tr && d.w[i].weight0 > 0.99f && v[i].z < -0.10f && v[i].y < 0.66f) { float f = 0.66f - v[i].y; v[i].y = 0.66f - f * 0.12f; v[i].z = Mathf.Max(v[i].z, -0.30f); }
                m = Object.Instantiate(d.malha); m.name = "Pele56_" + id + "_sentada"; m.vertices = v; m.RecalculateBounds(); sentadas[id] = m;
            }
            foreach (var s in go.GetComponentsInChildren<SkinnedMeshRenderer>(true)) if (s.sharedMesh == d.malha) s.sharedMesh = m;
        }

        // versões (prata, ouro, possuído, equipas): o shader pinta pela luminosidade da cor de cada vértice
        public static bool Pintar(Material m, Color escuro, Color claro, float gama, float metal, bool guardaPele, Color cabelo, float usaCabelo)
        {
            if (m == null || !m.HasProperty("_VerMistura")) return false;
            m.SetFloat("_VerMistura", 1f); m.SetColor("_VerEscuro", escuro); m.SetColor("_VerClaro", claro); m.SetFloat("_VerGama", gama); m.SetFloat("_VerMetal", metal);
            m.SetFloat("_VerPele", guardaPele ? 1f : 0f); m.SetColor("_VerCabelo", new Color(cabelo.r, cabelo.g, cabelo.b, usaCabelo)); return true;
        }
    }
}
