using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // 22/12/2026 — OBRAS DO GALPÃO: tudo o que se escolhe na tecla C (e na LOJA, separador OBRAS).
    // 8 categorias: estrutura (4 predefinidas), paredes, chão, teto, portão, néon, luz e rua (4 estilos, 23/12). O 1.º de cada uma é de graça; os outros
    // compram-se UMA vez com moedas e depois trocam-se quando se quiser.
    public static class ITMObras
    {
        public class Obra { public string nome, desc, cor, cor2, tipo; public int preco; public Obra(string n, string t, int p, string c, string c2, string d) { nome = n; tipo = t; preco = p; cor = c; cor2 = c2; desc = d; } }
        public const int Estrutura = 0, Parede = 1, Chao = 2, Teto = 3, Portao = 4, Neon = 5, Luz = 6, Rua = 7;
        public static readonly string[] Nomes = { "ESTRUTURA", "PAREDES", "CHÃO", "TETO", "PORTÃO", "NÉON", "LUZ", "RUA" };
        static readonly string[] Chaves = { "ITM_Galpao_Estrutura", "ITM_Galpao_Parede", "ITM_Galpao_Chao", "ITM_Galpao_Teto", "ITM_Galpao_Portao", "ITM_Galpao_Neon", "ITM_Galpao_Luz", "ITM_Galpao_Rua" };
        // (a ordem não muda: o número fica guardado no save; novos só no fim)
        public static readonly Obra[][] Lista =
        {
            new[]
            {
                new Obra("ARMAZÉM", "armazem", 0, "6f84a6", "2a2e36", "o galpão de sempre: tudo no rés do chão"),
                new Obra("GARAGEM DE TIJOLO", "tijolo", 5000, "b86a4a", "f2b41e", "colunas de betão, vigas amarelas e 1.º andar"),
                new Obra("LOFT INDUSTRIAL", "loft", 6500, "a86c34", "1e2024", "1.º andar com sala e cozinha, teto de madeira"),
                new Obra("SHOWROOM", "show", 8000, "f4f4f6", "40c0ff", "escritório de vidro e linhas de luz"),
            },
            new[]
            {
                new Obra("AÇO AZUL", "chapa", 0, "6f84a6", "61759a", "chapa ondulada"),
                new Obra("AÇO BORDÔ", "chapa", 300, "5a2a30", "4a2228", "chapa ondulada"),
                new Obra("VERDE MILITAR", "chapa", 300, "2a4a3a", "223e30", "chapa ondulada"),
                new Obra("BRANCO", "reboco", 300, "e8e4da", "d8d2c6", "parede lisa pintada"),
                new Obra("PRETO", "chapa", 300, "1a1a22", "121218", "chapa ondulada"),
                new Obra("TIJOLO À VISTA", "f_k5_tijolo", 800, "c8785a", "3a2a24", "como nas garagens antigas"),
                new Obra("TIJOLO BRANCO", "f_k5_tijolo", 900, "f0ece4", "2a2c32", "tijolo pintado de branco"),
                new Obra("MADEIRA", "f_k5_tabuas", 900, "c08a54", "4a3018", "tábuas ao alto"),
                new Obra("BETÃO À VISTA", "betao", 700, "b8b6b0", "8a8884", "painéis de 2 m com os furos da cofragem"),
                new Obra("OFICINA BICOLOR", "bicolor", 600, "c8202e", "f0eee8", "1,5 m de cor, risca e branco"),
                new Obra("PRETO COM LEDS", "led", 1500, "14161c", "0c0e12", "linhas de luz com a cor do néon"),
            },
            new[]
            {
                new Obra("BETÃO", "liso", 0, "8a8a86", "7e7e7a", "placas de 4 m"),
                new Obra("MADEIRA", "f_k5_tabuas", 400, "a87048", "8a5a38", "tábuas corridas"),
                new Obra("ASFALTO", "liso", 300, "2a2e36", "262a32", "preto de oficina"),
                new Obra("AZULEJO", "f_azulejo", 400, "e8e8e8", "d8d8d8", "branco e fácil de lavar"),
                new Obra("MOSAICO DE GARAGEM", "faixas", 900, "a4a8ae", "4a4e56", "cinza com faixas para os carros"),
                new Obra("XADREZ", "xadrez", 1000, "f0f0ee", "1c1c20", "branco e preto, de 1 em 1 m"),
                new Obra("VERMELHO E PRETO", "xadrez", 1000, "b0202a", "1c1c20", "de 1 em 1 m"),
                new Obra("BRILHANTE", "brilho", 1300, "3a3e48", "343842", "resina que reflete as luzes"),
            },
            new[]
            {
                new Obra("CLARABOIAS", "claraboia", 0, "2e3440", "c8e0ff", "chapa com janelas de luz"),
                new Obra("BRANCO", "branco", 400, "e8e8ea", "ffffff", "mais claro"),
                new Obra("MADEIRA", "madeira", 700, "a86c34", "4a3018", "tábuas e vigas"),
                new Obra("PRETO COM LEDS", "leds", 1200, "101218", "f4faff", "hexágonos de luz"),
            },
            new[]
            {
                new Obra("CHAPA DE ENROLAR", "enrolar", 0, "6a7080", "ffc23d", "o rolo por cima"),
                new Obra("VIDRO SECCIONADO", "vidro", 900, "a8d0e0", "1e2024", "painéis de vidro que sobem para o teto"),
                new Obra("CELEIRO", "celeiro", 700, "8a5a32", "2a2c32", "duas folhas de madeira a correr"),
                new Obra("ARCO DE NÉON", "arco", 1100, "14161c", "40e0ff", "com a cor do teu néon"),
            },
            new[]
            {
                new Obra("AZUL", "neon", 0, "2563eb", "2563eb", ""), new Obra("LARANJA", "neon", 200, "ff8a2b", "ff8a2b", ""), new Obra("ROXO", "neon", 200, "b04aff", "b04aff", ""), new Obra("VERDE", "neon", 200, "40c070", "40c070", ""),
                new Obra("VERMELHO", "neon", 200, "ff2a3a", "ff2a3a", ""), new Obra("ROSA", "neon", 300, "ff4aa8", "ff4aa8", ""), new Obra("CIANO", "neon", 300, "40e0ff", "40e0ff", ""), new Obra("DOURADO", "neon", 500, "ffc23d", "ffc23d", ""),
            },
            new[]
            {
                new Obra("DIA", "dia", 0, "f4f6ff", "ffffff", "luz branca de armazém"),
                new Obra("QUENTE", "quente", 300, "ffc88a", "ffb060", "fim de tarde"),
                new Obra("NOITE", "noite", 500, "2a2a5a", "8a6aff", "escuro, mandam os néons e os candeeiros"),
            },
            new[]
            {
                new Obra("NORMAL", "rua_normal", 0, "7fb060", "c8784a", "a rua do Porto: casas, árvores e gente"),
                new Obra("MECHA", "rua_mecha", 7000, "3a5a78", "40e0ff", "a base da Team Dino: hangares, reatores e mísseis"),
                new Obra("DESTRUÍDA", "rua_destruida", 6000, "5a4a3c", "ff8a2b", "depois da guerra: ruínas, carros queimados e fogo"),
                new Obra("ESPECTRO", "rua_espectro", 9000, "3a1c5c", "c86aff", "o reino dele: castelo, torres e ilhas no ar"),
            },
        };
        public static int Atual(int c) { return Mathf.Clamp(PlayerPrefs.GetInt(Chaves[c], 0), 0, Lista[c].Length - 1); }
        public static Obra Em(int c) { return Lista[c][Atual(c)]; }
        // o que já estava escolhido antes desta versão continua a ser do jogador
        public static bool Tem(int c, int i) { return i == 0 || ITMProgresso.Flag("adm_galpao") || PlayerPrefs.GetInt("ITM_Obra_" + c + "_" + i, 0) == 1 || Atual(c) == i; }
        public static void Escolher(int c, int i) { int a = Atual(c); if (a > 0) PlayerPrefs.SetInt("ITM_Obra_" + c + "_" + a, 1); PlayerPrefs.SetInt(Chaves[c], i); PlayerPrefs.Save(); }
        public static void Dar(int c, int i) { PlayerPrefs.SetInt("ITM_Obra_" + c + "_" + i, 1); PlayerPrefs.Save(); }
        public static bool Comprar(int c, int i) { if (Tem(c, i)) return true; if (!ITMLoja.Gastar(Lista[c][i].preco)) return false; Dar(c, i); return true; }
    }

    // malha feita por caixas com as texturas à medida (UV em metros); uma submalha por material
    public class ITMCaixas
    {
        readonly List<Vector3> v = new List<Vector3>(); readonly List<Vector2> uv = new List<Vector2>();
        readonly List<Material> mats = new List<Material>(); readonly List<List<int>> tris = new List<List<int>>();
        List<int> De(Material m) { int k = mats.IndexOf(m); if (k < 0) { mats.Add(m); tris.Add(new List<int>()); k = mats.Count - 1; } return tris[k]; }
        void Face(List<int> t, Vector3 c, Vector3 u, Vector3 w, float m, Vector2 o)
        {
            int n = v.Count; v.Add(c - u - w); v.Add(c - u + w); v.Add(c + u + w); v.Add(c + u - w);
            float a = u.magnitude / m, b = w.magnitude / m; uv.Add(o + new Vector2(-a, -b)); uv.Add(o + new Vector2(-a, b)); uv.Add(o + new Vector2(a, b)); uv.Add(o + new Vector2(a, -b));
            t.Add(n); t.Add(n + 1); t.Add(n + 2); t.Add(n); t.Add(n + 2); t.Add(n + 3);
        }
        // metros = tamanho da imagem; du = desvio (para a textura seguir de um troço para o outro)
        public void Caixa(Material m, Vector3 c, Vector3 s, float metros = 1f, float du = 0f, bool soCima = false)
        {
            var t = De(m); var h = s / 2f; Vector3 X = Vector3.right * h.x, Y = Vector3.up * h.y, Z = Vector3.forward * h.z;
            var oF = new Vector2((c.x + du) / metros, c.y / metros); var oC = new Vector2((c.x + du) / metros, c.z / metros); var oL = new Vector2(c.z / metros, c.y / metros);
            Face(t, c + Y, X, Z, metros, oC); if (soCima) return;
            Face(t, c + Z, -X, Y, metros, new Vector2(-oF.x, oF.y)); Face(t, c - Z, X, Y, metros, oF); Face(t, c + X, Z, Y, metros, oL); Face(t, c - X, -Z, Y, metros, new Vector2(-oL.x, oL.y)); Face(t, c - Y, X, -Z, metros, new Vector2(oC.x, -oC.y));
        }
        public Transform Fazer(Transform pai, string nome, Vector3 pos, float yaw)
        {
            var g = new GameObject(nome); g.transform.SetParent(pai, false); g.transform.localPosition = pos; g.transform.localRotation = Quaternion.Euler(0f, yaw, 0f);
            var me = new Mesh { name = nome }; me.SetVertices(v); me.SetUVs(0, uv); me.subMeshCount = tris.Count; for (int i = 0; i < tris.Count; i++) me.SetTriangles(tris[i], i);
            me.RecalculateNormals(); me.RecalculateBounds(); g.AddComponent<MeshFilter>().sharedMesh = me; g.AddComponent<MeshRenderer>().sharedMaterials = mats.ToArray();
            return g.transform;
        }
    }

    public partial class ITMGalpaoJogo
    {
        // ------------------------------------------------------------ o armazém (paredes, chão, teto, portão e estrutura escolhidos)
        const float MEZ = 4.4f, MEZ_Z = -9.6f;
        static bool TemMezanino { get { return ITMObras.Atual(ITMObras.Estrutura) > 0; } }
        static Material Tex(string f, string cor) { return ITMKitModelo.Mat(f + "@" + cor); }
        static float Metros(string f) { return f == "f_k5_tijolo" ? 2.6f : f == "f_k5_tabuas" ? 2.4f : f == "f_azulejo" ? 1.6f : f == "f_k5_pedra" ? 5f : 4f; }
        static Material Neon(float brilho = 2f) { return M(ITMGalpao.CorNeon, brilho); }

        void Colidir(Vector3 c, Vector3 t, float rz = 0f)
        {
            var g = new GameObject("Colisor"); g.transform.SetParent(raiz, false); g.transform.localPosition = c; g.transform.localRotation = Quaternion.Euler(0f, 0f, rz); g.AddComponent<BoxCollider>().size = t;
        }

        // um troço de parede de l x h: a frente é o lado +z (para dentro do galpão)
        void Troco(Vector3 pos, float yaw, float l, float y0, float y1, float du, bool primeiro)
        {
            var o = ITMObras.Em(ITMObras.Parede); var c = new ITMCaixas(); float h = y1 - y0, m = (y0 + y1) / 2f; bool chao = y0 < 0.1f;
            if (o.tipo == "chapa")
            {
                var a = M(o.cor, 0f, 0.3f, 0.3f); var b = M(o.cor2, 0f, 0.3f, 0.3f); int n = Mathf.Max(1, Mathf.RoundToInt(l / 0.5f)); float p = l / n;
                for (int i = 0; i < n; i++) c.Caixa(i % 2 == 0 ? a : b, new Vector3(-l / 2 + p * (i + 0.5f), m, i % 2 == 0 ? 0.03f : 0f), new Vector3(p, h, 0.3f));
            }
            else if (o.tipo.StartsWith("f_"))
            {
                c.Caixa(Tex(o.tipo, o.cor), new Vector3(0, m, 0), new Vector3(l, h, 0.3f), Metros(o.tipo), du);
                if (chao) c.Caixa(M(o.cor2), new Vector3(0, 0.13f, 0.17f), new Vector3(l, 0.26f, 0.06f));
            }
            else if (o.tipo == "reboco")
            {
                c.Caixa(Tex("f_k5_reboco", o.cor), new Vector3(0, m, 0), new Vector3(l, h, 0.3f), 4f, du);
                if (chao) c.Caixa(M("8a8478"), new Vector3(0, 0.13f, 0.17f), new Vector3(l, 0.26f, 0.05f));
            }
            else if (o.tipo == "betao")
            {
                c.Caixa(M("6a6864"), new Vector3(0, m, -0.03f), new Vector3(l, h, 0.3f)); var b = Tex("f_betao", o.cor); int nx = Mathf.Max(1, Mathf.RoundToInt(l / 2f)), ny = Mathf.Max(1, Mathf.RoundToInt(h / 2.25f)); float px = l / nx, py = h / ny;
                for (int i = 0; i < nx; i++) for (int j = 0; j < ny; j++)
                    {
                        var q = new Vector3(-l / 2 + px * (i + 0.5f), y0 + py * (j + 0.5f), 0.02f); c.Caixa(b, q, new Vector3(px - 0.03f, py - 0.03f, 0.3f), 4f, du + j * 1.3f);
                        for (int k = 0; k < 4; k++) c.Caixa(M("5a5854"), q + new Vector3((k % 2 == 0 ? -1 : 1) * px * 0.32f, (k < 2 ? -1 : 1) * py * 0.32f, 0.151f), new Vector3(0.06f, 0.06f, 0.01f));
                    }
            }
            else if (o.tipo == "bicolor")
            {
                if (chao)
                {
                    c.Caixa(M(o.cor, 0f, 0.6f), new Vector3(0, 0.75f, 0.02f), new Vector3(l, 1.5f, 0.3f)); c.Caixa(M("1c1c20"), new Vector3(0, 1.56f, 0.03f), new Vector3(l, 0.12f, 0.3f)); c.Caixa(M("f4c81e"), new Vector3(0, 1.68f, 0.03f), new Vector3(l, 0.08f, 0.3f));
                }
                c.Caixa(Tex("f_k5_reboco", o.cor2), new Vector3(0, chao ? (y1 + 1.5f) / 2f : m, 0), new Vector3(l, chao ? h - 1.5f : h, 0.3f), 4f, du);
            }
            else   // led
            {
                int nx = Mathf.Max(1, Mathf.RoundToInt(l / 2f)); float px = l / nx; c.Caixa(M(o.cor2), new Vector3(0, m, -0.03f), new Vector3(l, h, 0.3f));
                for (int i = 0; i < nx; i++) c.Caixa(M(o.cor, 0f, 0.55f), new Vector3(-l / 2 + px * (i + 0.5f), m, 0.02f), new Vector3(px - 0.04f, h, 0.3f));
                if (primeiro) c.Caixa(Neon(1.6f), new Vector3(-l / 2, m, 0.16f), new Vector3(0.07f, h, 0.05f)); if (chao) c.Caixa(Neon(1.6f), new Vector3(0, 0.1f, 0.18f), new Vector3(l, 0.05f, 0.05f));
            }
            c.Fazer(raiz, "Parede", pos, yaw);
        }

        void Chao()
        {
            var o = ITMObras.Em(ITMObras.Chao); int nx = 11, nz = 8; float lx = 2 * L / nx, lz = 2 * P / nz;
            Cubo(raiz, new Vector3(0, -0.06f, 0), new Vector3(2 * L, 0.1f, 2 * P), M("14161c"));   // juntas entre as placas
            // o URP só dá 8 luzes por peça: o chão são 88 placas de 4 x 3,75 m, cada uma apanha as luzes que tem por cima
            for (int i = 0; i < nx; i++) for (int j = 0; j < nz; j++)
                {
                    var c = new ITMCaixas(); var pos = new Vector3(-L + lx * (i + 0.5f), -0.05f, -P + lz * (j + 0.5f)); bool par = (i * 7 + j * 3) % 5 < 2;
                    if (o.tipo == "liso" || o.tipo == "brilho")
                    {
                        float s = o.tipo == "brilho" ? 0.92f : 0.42f; var claro = Color.Lerp(ITMUI.Hex(o.cor), Color.white, o.tipo == "brilho" ? 0.03f : 0.14f);
                        c.Caixa(par ? Mat("chaoB_" + o.nome, Color.Lerp(claro, Color.black, 0.04f), 0f, s) : Mat("chaoA_" + o.nome, claro, 0f, s), Vector3.zero, new Vector3(o.tipo == "brilho" ? lx : lx - 0.05f, 0.1f, o.tipo == "brilho" ? lz : lz - 0.05f), 1f, 0f, true);
                    }
                    else if (o.tipo.StartsWith("f_")) c.Caixa(Tex(o.tipo, o.cor), Vector3.zero, new Vector3(lx, 0.1f, lz), Metros(o.tipo), 0f, true);
                    else
                    {
                        var A = Mat("chaoA_" + o.nome, ITMUI.Hex(o.cor), 0f, 0.6f); var B_ = Mat("chaoB_" + o.nome, ITMUI.Hex(o.cor2), 0f, 0.6f); var am = M("f2c22e", 0f, 0.5f);
                        for (int a = 0; a < 4; a++) for (int b = 0; b < 4; b++)
                            {
                                int gx = i * 4 + a, gz = j * 4 + b; bool esc;
                                if (o.tipo == "xadrez") esc = (gx + gz) % 2 == 0;
                                else esc = gx % 9 == 4 || gz == 6 || gz == 27 || gx == 0 || gx == 43;   // faixas onde andam os carros
                                bool canto = o.tipo == "faixas" && (gz == 6 || gz == 27) && gx % 9 == 4;
                                c.Caixa(canto ? am : esc ? B_ : A, new Vector3(-lx / 2 + lx / 4 * (a + 0.5f), 0, -lz / 2 + lz / 4 * (b + 0.5f)), new Vector3(lx / 4 - 0.02f, 0.1f, lz / 4 - 0.02f), 1f, 0f, true);
                            }
                    }
                    c.Fazer(raiz, "Chao", pos, 0f);
                }
        }

        void Teto(Material aco)
        {
            var e = ITMObras.Em(ITMObras.Estrutura).tipo; var o = ITMObras.Em(ITMObras.Teto);
            Cubo(raiz, new Vector3(0, ALT + 0.15f, 0), new Vector3(2 * L, 0.3f, 2 * P), M(o.tipo == "madeira" ? "4a3018" : o.cor));
            if (e == "loft") return;   // o loft traz o teto de madeira e as vigas
            if (o.tipo == "madeira") for (int i = 0; i < 22; i++) { var c = new ITMCaixas(); c.Caixa(Tex("f_k5_tabuas", i % 3 == 0 ? "b8783a" : i % 3 == 1 ? "a86c34" : "c08040"), Vector3.zero, new Vector3(1.96f, 0.1f, 2 * P - 0.2f), 2.4f, i * 0.7f); c.Fazer(raiz, "Forro", new Vector3(-L + 1f + i * 2f, ALT - 0.07f, 0), 0f); }
            if (o.tipo == "leds")
                for (int i = 0; i < 6; i++) for (int j = 0; j < 4; j++)
                    {
                        var cen = new Vector3(-17.5f + i * 7f, ALT - 0.12f, -9f + j * 6.4f + (i % 2) * 1.6f); if (cen.z > P - 2.4f) continue;
                        for (int k = 0; k < 6; k++) { float a = k * 60f * Mathf.Deg2Rad; Cubo(raiz, cen + new Vector3(Mathf.Cos(a), 0, Mathf.Sin(a)) * 1.73f, new Vector3(0.09f, 0.05f, 2f), M(o.cor2, 1.5f), false, -k * 60f); }
                    }
            for (int k = 0; k < 7; k++)
            {
                float x = -L + 3f + k * 6.3f;
                if (e == "armazem" && ITMGalpaoMoveis.Modelo(raiz, "asna", new Vector3(x, ALT - 1.15f, 0)) == null) Cubo(raiz, new Vector3(x, ALT - 0.4f, 0), new Vector3(0.35f, 0.5f, 2 * P), aco);
                if (o.tipo == "claraboia" || o.tipo == "branco") Cubo(raiz, new Vector3(x + 3.1f, ALT - 0.05f, 0), new Vector3(2.4f, 0.1f, 2 * P - 6f), M(o.cor2, 0.6f));
            }
        }

        // o vão do portão tem 8 m x 5 m e fica sempre aberto para o pátio
        void OPortao(Material aco)
        {
            var o = ITMObras.Em(ITMObras.Portao); var am = M("ffc23d");
            for (int k = -1; k <= 1; k += 2) Cubo(raiz, new Vector3(k * 4f, 2.6f, P - 0.1f), new Vector3(0.18f, 5.2f, 0.4f), aco);
            if (o.tipo == "vidro")
            {
                var f = M(o.cor2, 0f, 0.5f, 0.5f); var vi = ITMKitModelo.Mat("v_" + o.cor);
                System.Action<Vector3, float> Folha = (c, rx) =>
                {
                    var g = new GameObject("Folha").transform; g.SetParent(raiz, false); g.localPosition = c; g.localRotation = Quaternion.Euler(rx, 0, 0);
                    Cubo(g, Vector3.zero, new Vector3(7.8f, 1.1f, 0.03f), vi); for (int s = -1; s <= 1; s += 2) Cubo(g, new Vector3(0, s * 0.57f, 0), new Vector3(7.9f, 0.09f, 0.08f), f); for (int i = 0; i < 6; i++) Cubo(g, new Vector3(-3.9f + i * 1.56f, 0, 0), new Vector3(0.09f, 1.2f, 0.08f), f);
                };
                Folha(new Vector3(0, 4.75f, P - 0.3f), -25f); for (int i = 0; i < 3; i++) Folha(new Vector3(0, 5.5f + i * 0.02f, P - 1.2f - i * 1.2f), -90f);   // uma a virar e três deitadas junto ao teto
                for (int k = -1; k <= 1; k += 2) Cubo(raiz, new Vector3(k * 4f, 5.5f, P - 2.4f), new Vector3(0.1f, 0.12f, 4.4f), f);
            }
            else if (o.tipo == "celeiro")
            {
                Cubo(raiz, new Vector3(0, 5.3f, P - 0.32f), new Vector3(16.6f, 0.12f, 0.12f), M(o.cor2, 0f, 0.5f, 0.6f));
                for (int k = -1; k <= 1; k += 2)
                {
                    var c = new ITMCaixas(); var ma = Tex("f_k5_tabuas", "a8703e"); var es = Tex("f_k5_tabuas", "6a4426"); c.Caixa(ma, Vector3.zero, new Vector3(4.1f, 5f, 0.1f), 2.4f);
                    for (int s = -1; s <= 1; s += 2) { c.Caixa(es, new Vector3(0, s * 2.35f, -0.08f), new Vector3(4.1f, 0.3f, 0.08f), 2.4f); c.Caixa(es, new Vector3(s * 1.9f, 0, -0.08f), new Vector3(0.3f, 5f, 0.08f), 2.4f); }
                    c.Caixa(es, new Vector3(0, 0, -0.08f), new Vector3(4.1f, 0.3f, 0.08f), 2.4f); c.Fazer(raiz, "Folha", new Vector3(k * 6.15f, 2.65f, P - 0.36f), 0f);
                    for (int s = -1; s <= 1; s += 2) B(raiz, PrimitiveType.Cylinder, new Vector3(k * 6.15f + s * 1.4f, 5.3f, P - 0.42f), new Vector3(0.36f, 0.04f, 0.36f), M(o.cor2), false, 0f, 90f);
                }
            }
            else if (o.tipo == "arco")
            {
                for (int n = 0; n < 2; n++)
                {
                    float w = 4.15f + n * 0.3f, h = 5.15f + n * 0.3f, z = P - 0.24f; var m = n == 0 ? Neon(2.4f) : M("f4faff", 1.6f);
                    for (int k = -1; k <= 1; k += 2) Cubo(raiz, new Vector3(k * w, h / 2f, z), new Vector3(0.09f, h, 0.09f), m); Cubo(raiz, new Vector3(0, h, z), new Vector3(2f * w + 0.09f, 0.09f, 0.09f), m);
                }
                Luz(raiz, new Vector3(0, 4.4f, P - 1f), ITMUI.Hex(ITMGalpao.CorNeon), 7f, 2f);
            }
            else
            {
                B(raiz, PrimitiveType.Cylinder, new Vector3(0, 5.25f, P - 0.35f), new Vector3(0.75f, 4.1f, 0.75f), M("6a7080", 0f, 0.4f, 0.5f)).localRotation = Quaternion.Euler(0, 0, 90f);
                Cubo(raiz, new Vector3(0, 4.75f, P), new Vector3(8f, 0.7f, 0.12f), M("6a7080", 0f, 0.4f, 0.5f));
                for (int k = 0; k < 8; k++) Cubo(raiz, new Vector3(-3.5f + k, 4.5f, P - 0.08f), new Vector3(0.5f, 0.2f, 0.05f), k % 2 == 0 ? am : M("1a1a1e"));
            }
        }

        void Estrutura()
        {
            var aco = M("2a2e36", 0f, 0.5f, 0.7f); var amarelo = M("ffc23d");
            Colidir(new Vector3(0, -0.25f, 0), new Vector3(2 * L, 0.5f, 2 * P)); Chao();
            for (int k = 0; k < 11; k++) Troco(new Vector3(-L + 2f + k * 4f, 0, -P), 0f, 4f, 0f, ALT, k * 4f, true);
            for (int k = 0; k < 8; k++)
            {
                float z = -P + 3.75f * (k + 0.5f); Troco(new Vector3(-L, 0, z), 90f, 3.75f, 0f, ALT, -k * 3.75f, true); Troco(new Vector3(L, 0, z), -90f, 3.75f, 0f, ALT, k * 3.75f, true);
            }
            for (int s = -1; s <= 1; s += 2) for (int k = 0; k < 4; k++) Troco(new Vector3(s * (4f + 4.5f * (k + 0.5f)), 0, P), 180f, 4.5f, 0f, ALT, -s * k * 4.5f, true);
            for (int k = 0; k < 2; k++) Troco(new Vector3(-2f + k * 4f, 0, P), 180f, 4f, 5f, ALT, k * 4f, false);
            Colidir(new Vector3(0, ALT / 2, -P), new Vector3(2 * L, ALT, 0.36f)); for (int s = -1; s <= 1; s += 2) { Colidir(new Vector3(s * L, ALT / 2, 0), new Vector3(0.36f, ALT, 2 * P)); Colidir(new Vector3(s * 13f, ALT / 2, P), new Vector3(18f, ALT, 0.36f)); }
            Colidir(new Vector3(0, 7f, P), new Vector3(8f, 4f, 0.36f));
            OPortao(aco); Teto(aco);
            // linhas amarelas no chão (corredores)
            Cubo(raiz, new Vector3(0, 0.01f, -9.5f), new Vector3(2 * L - 2f, 0.02f, 0.15f), amarelo);
            Cubo(raiz, new Vector3(14.5f, 0.01f, 0), new Vector3(0.15f, 0.02f, 2 * P - 2f), amarelo);
            var sol = Luz(raiz, new Vector3(0, 30, 0), new Color(1f, 0.97f, 0.9f), 100f, 1.05f, LightType.Directional); sol.transform.rotation = Quaternion.Euler(70f, 30f, 0f); sol.shadows = LightShadows.Soft;
            var luz = ITMObras.Em(ITMObras.Luz).tipo; if (luz == "quente") { sol.color = new Color(1f, 0.78f, 0.52f); sol.intensity = 0.95f; } else if (luz == "noite") { sol.color = new Color(0.45f, 0.5f, 1f); sol.intensity = 0.28f; }
            if (TemMezanino) Mezanino();
            if (!ITMGalpao.Tem("luzes"))
            {
                // galpão novo: uma lâmpada só, caixas e pó
                B(raiz, PrimitiveType.Cylinder, new Vector3(0, 6.5f, 0), new Vector3(0.02f, 2.5f, 0.02f), M("111111"));
                B(raiz, PrimitiveType.Sphere, new Vector3(0, 4f, 0), new Vector3(0.3f, 0.35f, 0.3f), M("fff0c0", 2f));
                Luz(raiz, new Vector3(0, 3.8f, 0), new Color(1f, 0.88f, 0.6f), 18f, 2.2f).gameObject.AddComponent<ITMGalpaoPisca>();
                var cart = M("a87a4a"); var r = new System.Random(3);
                for (int k = 0; k < 14; k++)
                {
                    float x = (float)(r.NextDouble() * 30 - 15), z = (float)(r.NextDouble() * 18 - 8), s = 0.6f + (float)r.NextDouble() * 0.6f, ry = (float)r.NextDouble() * 90f; if (TemMezanino && z < -6f) z += 7f;
                    var cx = Cubo(raiz, new Vector3(x, s / 2, z), new Vector3(s, s, s), cart, true, ry);
                    if (ITMGalpaoMoveis.Modelo(raiz, "caixote", new Vector3(x, 0, z), cx.localEulerAngles.y, s) != null) cx.GetComponent<Renderer>().enabled = false;
                }
            }
        }

        // 23/12: os janelões mostram a rua escolhida (fotografia tirada no jogo), em vez de um verde e um branco lisos
        static void Vista(Transform t, string malha)
        {
            var d = ITMEstiloNovo.Malha(malha); if (t == null || d == null) return; var r = t.GetComponent<Renderer>(); var ms = r.sharedMaterials;
            var tex = Resources.Load<Texture2D>("ITM_Teste/vista_" + Rua); if (tex == null) tex = Resources.Load<Texture2D>("ITM_Teste/vista_rua_normal"); if (tex == null) return;
            for (int i = 0; i < ms.Length && i < d.materiais.Length; i++)
                if (d.materiais[i] == "f_vista") { var m = new Material(Shader.Find("Universal Render Pipeline/Unlit")) { name = "VistaRua" }; m.SetTexture("_BaseMap", tex); m.SetColor("_BaseColor", Color.white); ms[i] = m; }
            r.sharedMaterials = ms;
        }

        // 1.º andar por cima dos karts (z -14,8 a -9,6, a 4,4 m), com escada à esquerda: sobe de x = -8,5 a x = -16
        void Mezanino()
        {
            var e = ITMObras.Em(ITMObras.Estrutura).tipo; Vista(ITMKitModelo.Criar("kr_ge_" + e, raiz), "kr_ge_" + e);
            Colidir(new Vector3(0, MEZ - 0.12f, -12.2f), new Vector3(43.6f, 0.24f, 5.2f)); Colidir(new Vector3(-17.2f, MEZ - 0.12f, -8.6f), new Vector3(2.5f, 0.24f, 2f));
            float ang = -Mathf.Atan2(MEZ, 7.5f) * Mathf.Rad2Deg; Colidir(new Vector3(-12.25f, MEZ / 2f - 0.1f, -8.4f), new Vector3(8.75f, 0.16f, 1.4f), ang);
            for (int s = 0; s < 2; s++) Colidir(new Vector3(-12.25f, MEZ / 2f + 0.55f, s == 0 ? -9.12f : -7.68f), new Vector3(8.75f, 1.1f, 0.06f), ang);
            Colidir(new Vector3(-20.1f, MEZ + 0.55f, MEZ_Z), new Vector3(3.4f, 1.1f, 0.1f)); Colidir(new Vector3(2.92f, MEZ + 0.55f, MEZ_Z), new Vector3(37.8f, 1.1f, 0.1f));
            Colidir(new Vector3(-17.2f, MEZ + 0.55f, -7.62f), new Vector3(2.5f, 1.1f, 0.1f)); Colidir(new Vector3(-18.4f, MEZ + 0.55f, -8.6f), new Vector3(0.1f, 1.1f, 2f));
            foreach (float x in new[] { -21.4f, -7.3f, 0f, 7.3f, 14.6f, 21.4f }) Colidir(new Vector3(x, e == "tijolo" ? ALT / 2f : 2.1f, MEZ_Z - 0.2f), new Vector3(e == "tijolo" ? 0.62f : 0.36f, e == "tijolo" ? ALT : 4.2f, e == "tijolo" ? 0.62f : 0.36f));
            if (e == "show") { Colidir(new Vector3(-5.5f, MEZ + 2f, -11.1f), new Vector3(13f, 4f, 0.08f)); Colidir(new Vector3(7.5f, MEZ + 2f, -11.1f), new Vector3(9f, 4f, 0.08f)); }
            // móveis de cima
            System.Action<float, float, float, float, float> Mov = (x, z, w, h, d) => Colidir(new Vector3(x, MEZ + h / 2f, z), new Vector3(w, h, d));
            float sx = e == "loft" ? -9f : e == "tijolo" ? 4f : -8f; Mov(sx, -13.2f, 3.8f, 0.9f, 1.1f); if (e != "tijolo") { float cx = e == "loft" ? 6f : 8f, cz = e == "loft" ? -13.1f : -13.4f; Mov(cx, cz - 1.25f, 5.1f, 2f, 0.7f); Mov(cx, cz + 0.6f, 4.1f, 1f, 0.95f); }
            var quente = new Color(1f, 0.86f, 0.64f); foreach (float x in new[] { -16f, -5f, 6f, 17f }) { Luz(raiz, new Vector3(x, 7.6f, -11.8f), e == "show" ? new Color(0.85f, 0.94f, 1f) : quente, 8f, 1.7f); Luz(raiz, new Vector3(x, 3.6f, -11.2f), quente, 6f, 1.5f); }
        }

        // ------------------------------------------------------------ ARRUMAR (tecla R): agarrar um móvel, levá-lo e largá-lo
        // As posições ficam guardadas (ITM_GPos_<id> = x;y;z;rumo); ITM_GGuard_<id> = 1 → está nos arrumos.
        static readonly HashSet<string> Fixos = new HashSet<string> { "luzes", "plantas" };
        // peças de parede: encostam à parede mais perto; o número é o rumo da peça quando a frente dela é +z
        static readonly Dictionary<string, float> DeParede = new Dictionary<string, float> { { "neon", 0f }, { "posters", 0f }, { "graffiti", 180f }, { "kartparede", 0f }, { "quadros", 0f }, { "neonkart", 0f } };
        static readonly Dictionary<string, Vector4> SitioMez = new Dictionary<string, Vector4> { { "dino", new Vector4(-16.6f, 0f, -3.4f, 60f) }, { "kartparede", new Vector4(15.5f, 0f, 14.7f, 180f) }, { "posters", new Vector4(-21.8f, -0.6f, -2.6f, 90f) }, { "arcade", new Vector4(-6.4f, 0f, -6.2f, 0f) }, { "jukebox", new Vector4(-4f, 0f, -6.2f, 0f) } };
        // sítio de origem dos móveis novos (os que não couberem procuram um lugar livre)
        static readonly Dictionary<string, Vector4> SitioNovo = new Dictionary<string, Vector4>
        {
            { "quadros", new Vector4(-14.6f, 2.3f, 14.7f, 180f) }, { "neonkart", new Vector4(8.5f, 5.4f, 14.7f, 180f) },
        };
        string levo; Transform levoT; float levoRumo; float levoDesde; Vector3 levoAntes; Quaternion levoAntesR; readonly List<Collider> levoCol = new List<Collider>();

        static string Pos(string id) { return PlayerPrefs.GetString("ITM_GPos_" + id, ""); }
        public static bool Guardado(string id) { return PlayerPrefs.GetInt("ITM_GGuard_" + id, 0) == 1; }
        Vector4 SitioDe(ITMGalpao.Deco d)
        {
            var ci = System.Globalization.CultureInfo.InvariantCulture; var p = Pos(d.id).Split(';'); float x, y, z, r; Vector4 s;
            if (p.Length == 4 && float.TryParse(p[0], System.Globalization.NumberStyles.Float, ci, out x) && float.TryParse(p[1], System.Globalization.NumberStyles.Float, ci, out y) && float.TryParse(p[2], System.Globalization.NumberStyles.Float, ci, out z) && float.TryParse(p[3], System.Globalization.NumberStyles.Float, ci, out r))
            {
                s = new Vector4(x, y, z, r); bool mez = y > 3.5f && z < MEZ_Z; if (!mez || TemMezanino || DeParede.ContainsKey(d.id)) return s;   // estava no 1.º andar e já não há 1.º andar: volta ao sítio
            }
            if (TemMezanino && SitioMez.TryGetValue(d.id, out s)) return s;
            if (Sitio.TryGetValue(d.id, out s) || SitioNovo.TryGetValue(d.id, out s)) return s;
            return Livre(d);
        }
        void GuardarSitio(string id, Transform t)
        {
            var ci = System.Globalization.CultureInfo.InvariantCulture; var p = t.position;
            PlayerPrefs.SetString("ITM_GPos_" + id, p.x.ToString("0.00", ci) + ";" + p.y.ToString("0.00", ci) + ";" + p.z.ToString("0.00", ci) + ";" + t.eulerAngles.y.ToString("0.0", ci)); PlayerPrefs.SetInt("ITM_GGuard_" + id, 0); PlayerPrefs.Save();
        }
        // procura um retângulo livre no chão, do fundo para o portão, sem tapar o caminho do meio nem as peças que já lá estão
        Vector4 Livre(ITMGalpao.Deco d)
        {
            float r = d.raio; Physics.SyncTransforms();
            for (float z = 12f; z >= -6.5f; z -= 0.75f) for (float x = -18f; x <= 13f; x += 0.75f)
                {
                    if (Mathf.Abs(x) < 2f + r && z > 4f) continue; if (TemMezanino && x < -7f && z < -5f) continue;   // a entrada e a escada ficam livres
                    if (x < -11f && z > 7f) continue;   // a loja
                    bool ok = true;
                    foreach (var kv in decoT) if (kv.Value != null && !Fixos.Contains(kv.Key) && !DeParede.ContainsKey(kv.Key)) { var dc = System.Array.Find(ITMGalpao.Decos, q => q.id == kv.Key); var p = kv.Value.position; if (new Vector2(p.x - x, p.z - z).magnitude < r + (dc != null ? dc.raio : 1.4f) * 0.9f) { ok = false; break; } }
                    if (ok && !Physics.CheckBox(new Vector3(x, 1f, z), new Vector3(r * 0.8f, 0.8f, r * 0.8f), Quaternion.identity, ~0, QueryTriggerInteraction.Ignore)) return new Vector4(x, 0f, z, z > 5f ? 180f : 0f);
                }
            return new Vector4(Random.Range(-10f, 10f), 0f, 20f, 180f);   // não cabe cá dentro: fica no pátio, à porta
        }

        // devolve true enquanto se leva um móvel
        bool Arrumar(float dt)
        {
            if (levoT == null) return false;
            float raio = 1.4f; var d = System.Array.Find(ITMGalpao.Decos, q => q.id == levo); if (d != null) raio = d.raio;
            float offP; bool parede = DeParede.TryGetValue(levo, out offP); var f = Quaternion.Euler(0, yawCam, 0) * Vector3.forward; var alvo = jogador.position + f * (2.3f + raio);
            if (Input.GetKeyDown(KeyCode.Q)) levoRumo -= 15f; if (Input.GetKeyDown(KeyCode.E)) levoRumo += 15f;
            alvo.x = Mathf.Clamp(Mathf.Round(alvo.x * 4f) / 4f, -L + 0.4f, L - 0.4f); alvo.z = Mathf.Round(alvo.z * 4f) / 4f; if (jogador.position.z < P) alvo.z = Mathf.Clamp(alvo.z, -P + 0.4f, P - 0.4f); else alvo.z = Mathf.Max(P + 0.6f, alvo.z);
            if (parede)
            {
                float de = alvo.x + L, dd = L - alvo.x, df = alvo.z + P, dp = P - alvo.z, m = Mathf.Min(Mathf.Min(de, dd), Mathf.Min(df, dp)); float rumo;
                if (m == de) { alvo.x = -L + 0.24f; rumo = 90f; } else if (m == dd) { alvo.x = L - 0.24f; rumo = -90f; } else if (m == df) { alvo.z = -P + 0.24f; rumo = 0f; } else { alvo.z = P - 0.24f; rumo = 180f; }
                alvo.y = levoT.position.y + Input.GetAxis("Mouse ScrollWheel") * 3f; alvo.y = Mathf.Clamp(alvo.y, -2f, 6.5f); levoT.rotation = Quaternion.Euler(0, rumo + offP, 0);
            }
            else
            {
                RaycastHit h; alvo.y = jogador.position.y > 3.5f && alvo.z < MEZ_Z && Physics.Raycast(alvo + Vector3.up * 1.2f, Vector3.down, out h, 3f) ? MEZ : 0f; levoT.rotation = Quaternion.Slerp(levoT.rotation, Quaternion.Euler(0, levoRumo, 0), 14f * dt);
            }
            levoT.position = Vector3.Lerp(levoT.position, alvo, parede ? 1f : 16f * dt);
            txtPrompt.text = "<color=#FFC23D>" + (d != null ? d.nome : "") + "</color>\n<size=28>" + (parede ? "RODA DO RATO: subir/descer" : "Q / E: rodar") + "  ·  CLIQUE ou R: LARGAR  ·  G: GUARDAR NOS ARRUMOS  ·  ESC: cancelar</size>";
            if (Time.unscaledTime - levoDesde > 0.3f && (Input.GetMouseButtonDown(0) || Input.GetKeyDown(KeyCode.R))) {   // (o clique que fechou a loja não conta)
                levoT.position = alvo; if (!parede) levoT.rotation = Quaternion.Euler(0, levoRumo, 0); GuardarSitio(levo, levoT); ITMSons.Clique(); Largar(); }
            else if (Input.GetKeyDown(KeyCode.G)) { PlayerPrefs.SetInt("ITM_GGuard_" + levo, 1); PlayerPrefs.Save(); var id = levo; Largar(); PorDeco(System.Array.Find(ITMGalpao.Decos, q => q.id == id)); ITMSons.Passar(); Aviso("<size=36>GUARDADO NOS ARRUMOS</size>\n<size=26>volta a pô-lo na tecla C → ARRUMOS</size>", 2.2f); }
            else if (Input.GetKeyDown(KeyCode.Escape)) { levoT.position = levoAntes; levoT.rotation = levoAntesR; Largar(); }
            return true;
        }
        void Pegar(string id, Transform t)
        {
            levo = id; levoT = t; levoDesde = Time.unscaledTime; levoRumo = Mathf.Round(t.eulerAngles.y / 15f) * 15f; levoAntes = t.position; levoAntesR = t.rotation; levoCol.Clear();
            foreach (var c in t.GetComponentsInChildren<Collider>()) if (c.enabled) { c.enabled = false; levoCol.Add(c); } ITMSons.Passar();
        }
        void Largar()
        {
            foreach (var c in levoCol) if (c != null) c.enabled = true; var t = levoT; levoT = null; levo = null; if (t != null) foreach (var q in pontos) if (q.t == t) q.p = t.position; Destinos();
        }
        void TentarPegar()
        {
            string melhor = null; Transform mt = null; float dm = 99f; var f = Quaternion.Euler(0, yawCam, 0) * Vector3.forward;
            foreach (var kv in decoT)
            {
                if (kv.Value == null || Fixos.Contains(kv.Key) || !ITMGalpao.Tem(kv.Key)) continue; var dc = System.Array.Find(ITMGalpao.Decos, q => q.id == kv.Key); var v = kv.Value.position - jogador.position; if (!DeParede.ContainsKey(kv.Key) && Mathf.Abs(v.y) > 2.5f) continue; v.y = 0f;
                float dist = v.magnitude - (dc != null ? dc.raio : 1.4f); if (dist > 2.6f) continue; float n = dist + (Vector3.Dot(v.normalized, f) < 0f ? 1.5f : 0f); if (n < dm) { dm = n; melhor = kv.Key; mt = kv.Value; }
            }
            if (melhor == null) { ITMSons.Erro(); Aviso("<size=34>CHEGA-TE A UM MÓVEL PARA O ARRUMAR</size>", 1.6f); } else Pegar(melhor, mt);
        }

        // ------------------------------------------------------------ PERSONALIZAR (tecla C): painel à direita, o galpão vê-se à esquerda
        static int obraCat; static bool reabrir; static Vector3 voltaPos; static float voltaYaw;
        void AbrirPersonalizar()
        {
            lojaAberta = true; Cursor.lockState = CursorLockMode.None; Cursor.visible = true; if (loja != null) Destroy(loja);
            var fundo = ITMUI.Img(palco, "Personalizar", "Sprites/painel", new Color(0.03f, 0.06f, 0.16f, 0.96f)); ITMUI.PosC(fundo.rectTransform, 1420, 540, 960, 1040); ITMUI.Contorno(fundo, ITMUI.Laranja, 3f); loja = fundo.gameObject;
            var t = ITMUI.Txt(fundo.transform, "T", "OBRAS NO GALPÃO", 54, ITMUI.Laranja, TextAnchor.MiddleLeft); ITMUI.Local(t.rectTransform, -150, 460, 600, 70); t.font = ITMUI.FonteTitulo;
            var mo = ITMUI.Img(fundo.transform, "Moeda", "Sprites/moeda", Color.white); mo.preserveAspect = true; ITMUI.Local(mo.rectTransform, 260, 460, 52, 52); var tm = ITMUI.Txt(fundo.transform, "TM", ITMLoja.Moedas.ToString("N0").Replace(",", " "), 38, ITMUI.Amarelo, TextAnchor.MiddleLeft); ITMUI.Local(tm.rectTransform, 380, 460, 170, 60);
            int nc = ITMObras.Nomes.Length + 1;
            for (int i = 0; i < nc; i++)
            {
                int k = i; bool sel = i == obraCat; var b = ITMUI.Botao(fundo.transform, "Cat" + i, "Sprites/painel", sel ? ITMUI.Laranja : ITMUI.Painel, i < ITMObras.Nomes.Length ? ITMObras.Nomes[i] : "ARRUMOS", 20, sel ? ITMUI.AzulEscuro : Color.white, () => { obraCat = k; ITMSons.Passar(); AbrirPersonalizar(); });
                ITMUI.Local((RectTransform)b.transform, -368 + (i % 5) * 184, 382 - (i / 5) * 66, 174, 58); ITMUI.Contorno(b.GetComponent<Image>(), ITMUI.Linha, 2f);
            }
            if (obraCat < ITMObras.Nomes.Length) Cartoes(fundo.transform); else Arrumos(fundo.transform);
            var campoBg = ITMUI.Img(fundo.transform, "Campo", "Sprites/painel", ITMUI.Painel); ITMUI.Local(campoBg.rectTransform, -215, -460, 440, 66); ITMUI.Contorno(campoBg, ITMUI.Linha, 2f);
            var tx = ITMUI.Txt(campoBg.transform, "Texto", "", 28, Color.white, TextAnchor.MiddleLeft); ITMUI.Local(tx.rectTransform, 0, 0, 400, 56); tx.supportRichText = false;
            var campo = campoBg.gameObject.AddComponent<InputField>(); campo.textComponent = tx; campo.characterLimit = 24; campo.text = ITMGalpao.Nome;
            var ph = ITMUI.Txt(campoBg.transform, "Ph", "nome do teu galpão", 28, new Color(1, 1, 1, 0.35f), TextAnchor.MiddleLeft); ITMUI.Local(ph.rectTransform, 0, 0, 400, 56); campo.placeholder = ph;
            campo.onEndEdit.AddListener(v => { PlayerPrefs.SetString("ITM_Galpao_Nome", v.Trim()); PlayerPrefs.Save(); if (txtNome != null) txtNome.text = string.IsNullOrEmpty(v.Trim()) ? "O MEU GALPÃO" : v.Trim().ToUpperInvariant(); });
            var ok = ITMUI.Botao(fundo.transform, "Ok", "Sprites/painel", ITMUI.Azul, "FECHAR", 32, Color.white, () => { ITMSons.Passar(); FecharLoja(); }); ITMUI.Local((RectTransform)ok.transform, 235, -460, 420, 66);
        }
        void Cartoes(Transform f)
        {
            var l = ITMObras.Lista[obraCat]; int atual = ITMObras.Atual(obraCat); int cols = l.Length > 8 ? 4 : l.Length > 4 ? 4 : 2, lin = Mathf.CeilToInt(l.Length / (float)cols); float w = 900f / cols, h = 690f / lin;
            for (int i = 0; i < l.Length; i++)
            {
                int k = i; var o = l[i]; bool tem = ITMObras.Tem(obraCat, i), usa = i == atual; float x = -450f + w * (i % cols + 0.5f), y = 262f - h * (i / cols + 0.5f) + 8f;
                var b = ITMUI.Botao(f, "Obra" + i, "Sprites/painel", usa ? new Color(0.12f, 0.24f, 0.55f) : ITMUI.Painel, null, 0, Color.white, () =>
                {
                    if (k == ITMObras.Atual(obraCat)) return;
                    if (!ITMObras.Tem(obraCat, k)) { if (!ITMObras.Comprar(obraCat, k)) { ITMSons.Erro(); Aviso("<size=40>FALTAM " + (o.preco - ITMLoja.Moedas) + " MOEDAS</size>", 1.6f); return; } ITMSons.Compra(); }
                    ITMObras.Escolher(obraCat, k); ITMSons.Fanfarra(); Refazer(true);
                });
                ITMUI.Local((RectTransform)b.transform, x, y, w - 14f, h - 14f); ITMUI.Contorno(b.GetComponent<Image>(), usa ? ITMUI.Laranja : ITMUI.Linha, usa ? 4f : 2f);
                float am = h - 118f; Amostra(b.transform, o, 0f, h / 2f - 20f - am / 2f, w - 44f, am);
                var tn = ITMUI.Txt(b.transform, "N", o.nome, 24, Color.white, TextAnchor.MiddleCenter); ITMUI.Local(tn.rectTransform, 0, -h / 2f + 76f, w - 30f, 34); ITMUI.UmaLinha(tn, 24, 12);
                var te = ITMUI.Txt(b.transform, "P", usa ? "EM USO" : tem ? "USAR" : o.preco.ToString("N0").Replace(",", " ") + " moedas", 24, usa ? ITMUI.Laranja : tem ? ITMUI.AzulCeu : ITMUI.Amarelo, TextAnchor.MiddleCenter); ITMUI.Local(te.rectTransform, 0, -h / 2f + 38f, w - 30f, 34);
            }
        }
        // amostra: fotografia da estrutura, textura ou as duas cores
        public static void Amostra(Transform pai, ITMObras.Obra o, float x, float y, float w, float h)
        {
            var foto = Resources.Load<Texture2D>("ITM_UI/Obras/" + o.tipo); var im = ITMUI.Img(pai, "Amostra", null, Color.white); ITMUI.Local(im.rectTransform, x, y, w, h); im.raycastTarget = false;
            if (foto != null) { im.sprite = ITMUI.Spr("Obras/" + o.tipo); return; }
            im.color = ITMUI.Hex(o.cor);
            if (o.tipo.StartsWith("f_")) { var tx = Resources.Load<Texture2D>("ITM_Teste/kr_" + o.tipo.Substring(2)); if (tx != null) { Object.DestroyImmediate(im); var g = new GameObject("Tex", typeof(RectTransform)); g.transform.SetParent(pai, false); var r = g.AddComponent<RawImage>(); r.texture = tx; r.color = ITMUI.Hex(o.cor); r.raycastTarget = false; r.uvRect = new Rect(0, 0, w / Mathf.Max(1f, h), 1f); ITMUI.Local(r.rectTransform, x, y, w, h); } return; }
            if (o.tipo == "xadrez" || o.tipo == "chapa") { int n = o.tipo == "chapa" ? 12 : 8, m = o.tipo == "chapa" ? 1 : 4; for (int i = 0; i < n; i++) for (int j = 0; j < m; j++) if ((i + j) % 2 == 0) { var q = ITMUI.Img(im.transform, "q", null, ITMUI.Hex(o.cor2)); q.raycastTarget = false; ITMUI.Local(q.rectTransform, -w / 2 + w / n * (i + 0.5f), -h / 2 + h / m * (j + 0.5f), w / n, h / m); } }
            else if (o.cor2 != o.cor) { var q = ITMUI.Img(im.transform, "q", null, ITMUI.Hex(o.cor2)); q.raycastTarget = false; ITMUI.Local(q.rectTransform, 0, -h * 0.36f, w, h * 0.28f); }
        }
        void Arrumos(Transform f)
        {
            var guard = new List<ITMGalpao.Deco>(); foreach (var d in ITMGalpao.Decos) if (ITMGalpao.Tem(d.id) && Guardado(d.id)) guard.Add(d);
            var tt = ITMUI.Txt(f, "TA", guard.Count == 0 ? "Não tens nada guardado.\n\n<size=26>Para mudar um móvel de sítio: chega-te a ele e carrega em R.\nLevas o móvel à tua frente, Q/E rodam-no e o CLIQUE larga-o.\nG guarda-o aqui.</size>" : "Clica num móvel para o voltar a pôr no galpão.", 32, Color.white, TextAnchor.UpperCenter); ITMUI.Local(tt.rectTransform, 0, 170, 860, 160);
            for (int i = 0; i < guard.Count && i < 16; i++) { var d = guard[i]; var b = ITMUI.Botao(f, "G" + i, "Sprites/painel", ITMUI.Azul, d.nome, 22, Color.white, () => { PlayerPrefs.SetInt("ITM_GGuard_" + d.id, 0); PlayerPrefs.DeleteKey("ITM_GPos_" + d.id); PlayerPrefs.Save(); FecharLoja(); PorDeco(d); Destinos(); Transform g; if (decoT.TryGetValue(d.id, out g) && g != null && !Fixos.Contains(d.id)) Pegar(d.id, g); }); ITMUI.Local((RectTransform)b.transform, -228 + (i % 2) * 456, 60 - (i / 2) * 58, 440, 50); }
            var rep = ITMUI.Botao(f, "Repor", "Sprites/painel", ITMUI.Painel, "PÔR TUDO NO SÍTIO DE ORIGEM", 28, Color.white, () => { foreach (var d in ITMGalpao.Decos) { PlayerPrefs.DeleteKey("ITM_GPos_" + d.id); PlayerPrefs.DeleteKey("ITM_GGuard_" + d.id); } PlayerPrefs.Save(); ITMSons.Passar(); Refazer(true); }); ITMUI.Local((RectTransform)rep.transform, 0, -385, 620, 62); ITMUI.Contorno(rep.GetComponent<Image>(), ITMUI.Linha, 2f);
        }
        // volta a montar o galpão com as obras novas, contigo no mesmo sítio
        void Refazer(bool painel) { reabrir = painel; voltaPos = jogador.position; voltaYaw = yawCam; ITMGalpao.Comecar(); }
        void Retomar() { if (!reabrir) return; reabrir = false; if (!TemMezanino && voltaPos.y > 2f) voltaPos = new Vector3(0, 0.1f, 8f); cc.enabled = false; jogador.position = voltaPos + Vector3.up * 0.05f; cc.enabled = true; yawCam = voltaYaw; var al = jogador.position + Vector3.up * 1.3f; camT.position = CamDentro(al, al + Quaternion.Euler(pitchCam, yawCam, 0) * new Vector3(0, 0.6f, -5.2f)); camT.LookAt(al); AbrirPersonalizar(); }
    }
}
