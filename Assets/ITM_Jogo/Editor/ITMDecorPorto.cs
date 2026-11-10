using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace ITMJogo.Editor
{
    // Cenário do mapa PORTO: a ponte de dois tabuleiros (com o metro), as casas da Ribeira,
    // as caves de Gaia, a Serra do Pilar, a Sé, a torre e os barcos rabelos.
    static partial class ITMDecor
    {
        static partial void ObjetoPortoParcial(Transform raiz, Juntador j, O o, ref bool feito)
        {
            feito = true;
            switch (o.t)
            {
                case "ponte": Ponte(raiz, j, o); break;
                case "metro": Metro(raiz, j, o); break;
                case "casa_porto": CasaPorto(raiz, j, o); break;
                case "cave": Cave(raiz, j, o); break;
                case "mosteiro": Mosteiro(j, o); break;
                case "torre_clerigos": Torre(j, o); break;
                case "se": Se(j, o); break;
                case "rabelo": Rabelo(raiz, o); break;
                default: feito = false; break;
            }
        }

        // Quad virado para +z local (vê-se de +z), com UV de 0..cols × 0..linhas (para módulos de janelas).
        static Mesh QuadUV(float w, float h, float cols, float linhas)
        {
            var m = new Mesh { name = "QuadUV" };
            m.vertices = new[] { new Vector3(w * 0.5f, 0, 0), new Vector3(-w * 0.5f, 0, 0), new Vector3(-w * 0.5f, h, 0), new Vector3(w * 0.5f, h, 0) };
            m.uv = new[] { new Vector2(0, 0), new Vector2(cols, 0), new Vector2(cols, linhas), new Vector2(0, linhas) };
            m.triangles = new[] { 0, 2, 1, 0, 3, 2 };
            m.RecalculateNormals(); m.RecalculateBounds();
            return m;
        }

        static Material Ferro() { return Mat("FerroPonte", new Color(0.28f, 0.27f, 0.27f), null, 0.35f, null, null, false, 0.55f); }
        static Material Granito() { return Mat("Granito", Color.white, "granito", 0.12f, null, new Vector2(1, 1)); }

        // Segmento (caixa) entre dois pontos, com espessura (largura x, altura).
        static void Viga(Juntador j, Vector3 a, Vector3 b, float larg, float alt, Material m)
        {
            var d = b - a;
            if (d.sqrMagnitude < 1e-4f) return;
            var cima = Mathf.Abs(d.normalized.y) > 0.98f ? Vector3.forward : Vector3.up;
            var rot = Quaternion.LookRotation(d.normalized, cima);
            j.Add(malhaCubo, TRS((a + b) * 0.5f, rot, new Vector3(larg, alt, d.magnitude + 0.05f)), m);
        }

        // ------------------------------------------------------------ PONTE (dois tabuleiros + arco de ferro)
        static void ChaoSolido(Transform pai, string nome, Vector3 centro, Quaternion rot, Vector3 tam)
        {
            var g = new GameObject(nome);
            g.transform.SetParent(pai, false);
            g.transform.localPosition = centro;
            g.transform.localRotation = rot;
            g.layer = LayerPista;
            g.AddComponent<BoxCollider>().size = tam;
            GameObjectUtility.SetStaticEditorFlags(g, StaticEditorFlags.BatchingStatic);
        }

        static void Ponte(Transform raiz, Juntador j, O o)
        {
            var p = new Vector3(o.x, o.y, o.z); var r = Yaw(o.yaw);
            float meio = o.sx * 0.5f, top = o.sy, bai = o.sz;
            float apice = top - 2.2f;
            var ferro = Ferro(); var gran = Granito();
            System.Func<float, float> arco = t => -1.5f + (apice + 1.5f) * (1f - (t / meio) * (t / meio));
            System.Func<float, float, float, Vector3> W = (ax, ay, az) => p + r * new Vector3(ax, ay, az);
            const int seg = 30;
            foreach (float xr in new[] { -8f, 8f })
            {
                for (int i = 0; i < seg; i++)
                {
                    float z0 = Mathf.Lerp(-meio, meio, i / (float)seg), z1 = Mathf.Lerp(-meio, meio, (i + 1) / (float)seg);
                    // dois banzos (de cima e de baixo) e diagonais da treliça
                    float esp0 = Mathf.Lerp(4.5f, 2.2f, 1f - Mathf.Abs(z0) / meio), esp1 = Mathf.Lerp(4.5f, 2.2f, 1f - Mathf.Abs(z1) / meio);
                    Vector3 a0 = W(xr, arco(z0), z0), a1 = W(xr, arco(z1), z1);
                    Vector3 b0 = W(xr, arco(z0) - esp0, z0), b1 = W(xr, arco(z1) - esp1, z1);
                    // por baixo do tabuleiro de baixo o arco cortava a estrada (que entra na ponte na diagonal): não se faz
                    if (Mathf.Min(arco(z0) - esp0, arco(z1) - esp1) < bai + 0.5f) continue;
                    Viga(j, a0, a1, 1.1f, 0.9f, ferro);
                    Viga(j, b0, b1, 1.1f, 0.9f, ferro);
                    Viga(j, a0, b1, 0.35f, 0.35f, ferro);
                    Viga(j, a0, b0, 0.4f, 0.4f, ferro);
                    // pendurais do tabuleiro de baixo e montantes do de cima
                    float zm = (z0 + z1) * 0.5f, ym = arco(zm);
                    if (ym > bai + 1.5f && Mathf.Abs(zm) < 26f && i % 2 == 0)
                        Viga(j, W(xr, ym - 1f, zm), W(xr, bai - 0.4f, zm), 0.25f, 0.25f, ferro);
                    if (ym < top - 3f && i % 2 == 0)
                        Viga(j, W(xr, ym, zm), W(xr, top - 1.8f, zm), 0.6f, 0.6f, ferro);
                }
            }
            // contraventamento entre os dois arcos
            for (int i = 1; i < seg; i += 3)
            {
                float z = Mathf.Lerp(-meio, meio, i / (float)seg);
                if (arco(z) - 0.5f < bai + 3f) continue;
                Viga(j, W(-8f, arco(z) - 0.5f, z), W(8f, arco(z) - 0.5f, z), 0.4f, 0.4f, ferro);
            }
            // tabuleiro de cima (viga-caixão + chão do metro), de pilar a pilar
            float fim = meio + 40f;
            j.Add(CaixaUV(new Vector3(20f, 1.7f, fim * 2f), 4, 4, true, true), TRS(W(-2.3f, top - 1.88f, 0), r, Vector3.one), ferro);
            j.Add(CaixaUV(new Vector3(20.6f, 0.3f, fim * 2f), 4, 4), TRS(W(-2.3f, top - 0.45f, 0), r, Vector3.one), Mat("PasseioPonte", new Color(0.55f, 0.55f, 0.55f), null, 0.1f));
            for (float z = -fim; z <= fim; z += 6f)
                Viga(j, W(-12.3f, top - 2.0f, z), W(7.7f, top - 2.0f, z + 3f), 0.25f, 0.25f, ferro);
            // tabuleiro de baixo
            j.Add(CaixaUV(new Vector3(16f, 1.3f, 44f), 4, 4, true, true), TRS(W(0, bai - 1.55f, 0), r, Vector3.one), ferro);
            // os dois tabuleiros são chão a sério (antes só a estrada tinha colisão e as bordas deixavam cair)
            ChaoSolido(raiz, "ChaoTabuleiroCima", W(-2.3f, top - 0.15f - 0.4f, 0), r, new Vector3(20.6f, 0.8f, fim * 2f));
            // (só no meio, onde a estrada já está à altura do tabuleiro: nas pontas fazia um degrau que não deixava passar)
            ChaoSolido(raiz, "ChaoTabuleiroBaixo", W(0, bai - 0.25f - 0.4f, 0), r, new Vector3(16f, 0.8f, 44f));
            // pilares de granito: as torres a seguir ao arco e os pilares do viaduto (o tabuleiro de baixo passa ao lado)
            foreach (float s in new[] { -1f, 1f })
            {
                foreach (float zp in new[] { meio + 12f, meio + 30f })
                {
                    float largura = zp < meio + 20f ? 9f : 5f;
                    var base0 = W(-2.3f, -6f, (s * zp));
                    j.Add(CaixaUV(new Vector3(21f, top - 1.9f + 6f, largura), 4, 4, true), TRS(base0, r, Vector3.one), gran);
                    j.Add(CaixaUV(new Vector3(22f, 0.6f, largura + 0.8f), 4, 4, true), TRS(W(-2.3f, top - 2.5f, (s * zp)), r, Vector3.one), gran);
                    Bloqueio(raiz, "PilarPonte", base0 + Vector3.up * (top + 4f) * 0.5f, r, new Vector3(21f, top + 4f, largura));
                }
                // maciço de granito onde nasce o arco (junto ao cais)
                j.Add(CaixaUV(new Vector3(22f, 7f, 8f), 4, 4, true), TRS(W(0, -6f, (s * meio)), r, Vector3.one), gran);
            }
            // candeeiros no tabuleiro de cima (lado este)
            var metal = Mat("Metal", new Color(0.22f, 0.24f, 0.27f), null, 0.6f, null, null, false, 0.6f);
            var luz = Mat("LuzCandeeiro", new Color(1f, 0.93f, 0.7f), null, 0.5f, new Color(2.2f, 1.9f, 1.2f));
            for (float z = -fim + 10f; z < fim; z += 22f)
            {
                j.Add(malhaCilindro, TRS(W(7.3f, top + 2.2f, z), r, new Vector3(0.18f, 2.2f, 0.18f)), metal);
                j.Add(malhaEsfera, TRS(W(7.3f, top + 4.6f, z), r, Vector3.one * 0.6f), luz);
            }
        }

        // ------------------------------------------------------------ METRO (carris + composição que vai e vem)
        static void Metro(Transform raiz, Juntador j, O o)
        {
            var g = Grupo(raiz, "Metro", o.x, o.y, o.z, o.yaw);
            var p = new Vector3(o.x, o.y, o.z); var r = Yaw(o.yaw);
            var aco = Mat("Carril", new Color(0.55f, 0.55f, 0.58f), null, 0.8f, null, null, false, 0.9f);
            var travessa = Mat("Travessa", new Color(0.35f, 0.3f, 0.26f), null, 0.1f);
            float L = o.sz;
            foreach (float l in new[] { -0.72f, 0.72f })
                j.Add(malhaCubo, TRS(p + r * new Vector3(l, -0.2f, 0), r, new Vector3(0.1f, 0.14f, L)), aco);
            for (float z = -L * 0.5f; z <= L * 0.5f; z += 1.2f)
                j.Add(malhaCubo, TRS(p + r * new Vector3(0, -0.17f, z), r, new Vector3(2.2f, 0.04f, 0.3f)), travessa);
            // postes da catenária
            var poste = Mat("PosteCatenaria", new Color(0.4f, 0.42f, 0.45f), null, 0.4f, null, null, false, 0.5f);
            for (float z = -L * 0.5f; z <= L * 0.5f; z += 16f)
            {
                j.Add(malhaCubo, TRS(p + r * new Vector3(-2.4f, 3f, z), r, new Vector3(0.25f, 6f, 0.25f)), poste);
                j.Add(malhaCubo, TRS(p + r * new Vector3(-1.2f, 5.8f, z), r, new Vector3(2.6f, 0.15f, 0.15f)), poste);
            }
            j.Add(malhaCubo, TRS(p + r * new Vector3(0, 5.6f, 0), r, new Vector3(0.04f, 0.04f, L)), poste);
            // composição (2 carruagens), animada
            var comboio = new GameObject("Composicao").transform;
            comboio.SetParent(g, false);
            var vv = comboio.gameObject.AddComponent<ITMVaiVem>();
            vv.distancia = L - 40f; vv.velocidade = 11f; vv.pausa = 3f;
            var branco = Mat("MetroBranco", new Color(0.93f, 0.94f, 0.95f), null, 0.6f);
            var azul = Mat("MetroAzul", new Color(0.12f, 0.3f, 0.62f), null, 0.5f);
            var amarelo = Mat("MetroAmarelo", new Color(1f, 0.8f, 0.1f), null, 0.5f);
            var vidro = Mat("MetroVidro", new Color(0.1f, 0.14f, 0.2f), null, 0.95f);
            var cinza = Mat("MetroCinza", new Color(0.25f, 0.25f, 0.28f), null, 0.3f);
            foreach (float zc in new[] { -9f, 9f })
            {
                Prim(PrimitiveType.Cube, comboio, "Carruagem", new Vector3(0, 1.95f, zc), Vector3.zero, new Vector3(2.65f, 3.0f, 17.6f), branco);
                Prim(PrimitiveType.Cube, comboio, "Janelas", new Vector3(0, 2.45f, zc), Vector3.zero, new Vector3(2.7f, 1.1f, 16.6f), vidro);
                Prim(PrimitiveType.Cube, comboio, "Faixa", new Vector3(0, 1.25f, zc), Vector3.zero, new Vector3(2.7f, 0.35f, 17.4f), azul);
                Prim(PrimitiveType.Cube, comboio, "Saia", new Vector3(0, 0.45f, zc), Vector3.zero, new Vector3(2.4f, 0.5f, 16f), cinza);
                Prim(PrimitiveType.Cube, comboio, "Teto", new Vector3(0, 3.55f, zc), Vector3.zero, new Vector3(2.2f, 0.25f, 15f), cinza);
            }
            foreach (float s in new[] { -1f, 1f })
            {
                Prim(PrimitiveType.Cube, comboio, "Frente", new Vector3(0, 1.9f, s * 18.05f), Vector3.zero, new Vector3(2.6f, 2.9f, 0.5f), amarelo);
                Prim(PrimitiveType.Cube, comboio, "Parabrisas", new Vector3(0, 2.6f, s * 18.32f), Vector3.zero, new Vector3(2.2f, 1.2f, 0.1f), vidro);
            }
            Prim(PrimitiveType.Cube, comboio, "Pantografo", new Vector3(0, 4.6f, 0), new Vector3(0, 0, 0), new Vector3(1.2f, 0.08f, 0.6f), cinza);
            Prim(PrimitiveType.Cube, comboio, "PantografoBraco", new Vector3(0, 4.15f, 0), new Vector3(35, 0, 0), new Vector3(0.08f, 1.0f, 0.08f), cinza);
        }

        // ------------------------------------------------------------ CASAS (Ribeira / Porto / Gaia)
        static readonly Color[] CoresPorto =
        {
            new Color(0.86f, 0.62f, 0.25f), new Color(0.72f, 0.28f, 0.2f), new Color(0.35f, 0.52f, 0.72f), new Color(0.95f, 0.82f, 0.38f),
            new Color(0.88f, 0.55f, 0.58f), new Color(0.95f, 0.94f, 0.9f), new Color(0.42f, 0.6f, 0.42f), new Color(1f, 1f, 1f),
        };

        static void CasaPorto(Transform raiz, Juntador j, O o)
        {
            var p = new Vector3(o.x, o.y, o.z); var r = Yaw(o.yaw);
            int c = o.cor % 8;
            Material parede = c == 7 ? Mat("Azulejo", Color.white, "azulejo", 0.5f) : Mat("CasaPorto_" + c, CoresPorto[c], null, 0.1f);
            j.Add(CaixaUV(new Vector3(o.sx, o.sy, o.sz), 2.2f, 2.2f, true), TRS(p, r, Vector3.one), parede);
            // janelas na frente (+z) e nas traseiras (-z)
            int cols = Mathf.Max(1, Mathf.RoundToInt(o.sx / 2.7f));
            int andares = Mathf.Max(1, Mathf.RoundToInt((o.sy - 1f) / 3.2f));
            var jan = Mat("JanelaPorto", Color.white, "janela_porto", 0.3f, null, null, true);
            var q = QuadUV(o.sx - 0.6f, andares * 3.2f, cols, andares);
            j.Add(q, TRS(p + r * new Vector3(0, o.sy - andares * 3.2f - 0.3f, o.sz * 0.5f + 0.04f), r, Vector3.one), jan);
            j.Add(q, TRS(p + r * new Vector3(0, o.sy - andares * 3.2f - 0.3f, -o.sz * 0.5f - 0.04f), r * Quaternion.Euler(0, 180, 0), Vector3.one), jan);
            // cornija branca, telhado de telha e chaminé
            var branco = Mat("CornijaBranca", new Color(0.95f, 0.94f, 0.9f), null, 0.15f);
            j.Add(CaixaUV(new Vector3(o.sx + 0.3f, 0.35f, o.sz + 0.3f), 4, 4), TRS(p + Vector3.up * o.sy, r, Vector3.one), branco);
            j.Add(Telhado(o.sx + 0.3f, o.sz + 0.3f, 2.0f, 3f), TRS(p + Vector3.up * (o.sy + 0.35f), r, Vector3.one), Mat("Telha", Color.white, "telha", 0.15f));
            if (rnd.NextDouble() < 0.5)
                j.Add(malhaCubo, TRS(p + r * new Vector3(o.sx * 0.25f, o.sy + 2.0f, o.sz * 0.2f), r, new Vector3(0.6f, 1.6f, 0.6f)), branco);
            // rés-do-chão: porta escura
            j.Add(malhaCubo, TRS(p + r * new Vector3(0, 1.6f, o.sz * 0.5f + 0.02f), r, new Vector3(1.4f, 2.4f, 0.05f)), Mat("PortaMadeira", new Color(0.3f, 0.2f, 0.14f), null, 0.2f));
            Bloqueio(raiz, "Casa_Colisor", p + Vector3.up * o.sy * 0.5f, r, new Vector3(o.sx, o.sy, o.sz));
        }

        static void Cave(Transform raiz, Juntador j, O o)
        {
            var p = new Vector3(o.x, o.y, o.z); var r = Yaw(o.yaw);
            var cal = Mat("CalBranca", new Color(0.96f, 0.94f, 0.88f), null, 0.08f);
            j.Add(CaixaUV(new Vector3(o.sx, o.sy, o.sz), 4, 4, true), TRS(p, r, Vector3.one), cal);
            j.Add(Telhado(o.sx + 0.6f, o.sz + 0.6f, 3.2f, 3f), TRS(p + Vector3.up * o.sy, r, Vector3.one), Mat("Telha", Color.white, "telha", 0.15f));
            // portões em arco (escuros) e placa
            var porta = Mat("PortaoCave", new Color(0.22f, 0.13f, 0.09f), null, 0.2f);
            int n = Mathf.Max(2, Mathf.FloorToInt(o.sx / 7f));
            for (int k = 0; k < n; k++)
            {
                float x = Mathf.Lerp(-o.sx * 0.5f + 3.5f, o.sx * 0.5f - 3.5f, n == 1 ? 0.5f : k / (float)(n - 1));
                j.Add(malhaCubo, TRS(p + r * new Vector3(x, 1.8f, o.sz * 0.5f + 0.03f), r, new Vector3(2.6f, 3.6f, 0.06f)), porta);
                j.Add(malhaCilindro, TRS(p + r * new Vector3(x, 3.6f, o.sz * 0.5f + 0.03f), r * Quaternion.Euler(90, 0, 0), new Vector3(2.6f, 0.03f, 2.6f)), porta);
            }
            var placa = Mat("PlacaCave" + (o.cor % 3), Color.white, "placa_cave" + (o.cor % 3), 0.2f, new Color(0.15f, 0.15f, 0.15f));
            j.Add(QuadUV(Mathf.Min(o.sx - 2f, 16f), Mathf.Min(o.sx - 2f, 16f) * 0.25f, 1, 1), TRS(p + r * new Vector3(0, o.sy - 2.6f, o.sz * 0.5f + 0.06f), r, Vector3.one), placa);
            Bloqueio(raiz, "Cave_Colisor", p + Vector3.up * o.sy * 0.5f, r, new Vector3(o.sx, o.sy, o.sz));
        }

        // ------------------------------------------------------------ MARCOS
        // v0.9o MOSTEIRO DA SERRA DO PILAR (como o verdadeiro): igreja REDONDA branca com pilastras de granito, cornija e
        // balaustrada, um tambor mais pequeno com janelas, a cúpula cor de telha com a lanterna e a cruz, o portal virado
        // para a ponte (-x local), a torre sineira e a ala do claustro com telhado. A base (o socalco de granito com arcos)
        // vem do porto_jardim.py. Respeita o rumo (o.yaw).
        static void Mosteiro(Juntador j, O o)
        {
            var p = new Vector3(o.x, o.y, o.z);
            var r = Yaw(o.yaw);
            System.Func<float, float, float, Vector3> L = (x, y, z) => p + r * new Vector3(x, y, z);
            var cal = Mat("CalBranca", new Color(0.96f, 0.94f, 0.88f), null, 0.08f);
            var gran = Granito();
            var telhaC = Mat("CupulaTelha", new Color(0.78f, 0.38f, 0.22f), null, 0.25f);
            var vidro = Mat("JanelaEscura", new Color(0.16f, 0.18f, 0.24f), null, 0.6f);
            var telha = Mat("Telha", Color.white, "telha", 0.15f);
            // embasamento de granito e corpo redondo (22 m de diâmetro, 13 m de altura)
            j.Add(malhaCilindro, TRS(L(0, 0.6f, 0), r, new Vector3(23.4f, 0.6f, 23.4f)), gran);
            j.Add(malhaCilindro, TRS(L(0, 7.7f, 0), r, new Vector3(22f, 6.5f, 22f)), cal);
            for (int k = 0; k < 16; k++)
            {
                float a = k * Mathf.PI * 2f / 16f;
                var q = Quaternion.Euler(0, a * Mathf.Rad2Deg, 0);
                j.Add(malhaCubo, TRS(L(Mathf.Sin(a) * 11f, 7.6f, Mathf.Cos(a) * 11f), r * q, new Vector3(1.1f, 13.2f, 0.5f)), gran);
                if (k % 2 == 1)   // janelas altas entre as pilastras
                    j.Add(malhaCubo, TRS(L(Mathf.Sin(a) * 11.02f, 8.5f, Mathf.Cos(a) * 11.02f), r * q, new Vector3(1.6f, 3.4f, 0.2f)), vidro);
            }
            // cornija + balaustrada à volta
            j.Add(malhaCilindro, TRS(L(0, 14.5f, 0), r, new Vector3(23.6f, 0.35f, 23.6f)), gran);
            for (int k = 0; k < 48; k++)
            {
                float a = k * Mathf.PI * 2f / 48f;
                j.Add(malhaCubo, TRS(L(Mathf.Sin(a) * 11.4f, 15.4f, Mathf.Cos(a) * 11.4f), r, new Vector3(0.35f, 1.0f, 0.35f)), cal);
            }
            j.Add(malhaCilindro, TRS(L(0, 16.0f, 0), r, new Vector3(23.4f, 0.12f, 23.4f)), gran);
            // tambor com janelas e a cúpula cor de telha
            j.Add(malhaCilindro, TRS(L(0, 17.6f, 0), r, new Vector3(15f, 2.8f, 15f)), cal);
            for (int k = 0; k < 8; k++)
            {
                float a = (k + 0.5f) * Mathf.PI * 2f / 8f;
                j.Add(malhaCubo, TRS(L(Mathf.Sin(a) * 7.52f, 17.8f, Mathf.Cos(a) * 7.52f), r * Quaternion.Euler(0, a * Mathf.Rad2Deg, 0), new Vector3(1.4f, 2.2f, 0.2f)), vidro);
            }
            j.Add(malhaCilindro, TRS(L(0, 20.5f, 0), r, new Vector3(15.6f, 0.25f, 15.6f)), gran);
            j.Add(malhaEsfera, TRS(L(0, 20.6f, 0), r, new Vector3(15f, 14f, 15f)), telhaC);
            // lanterna, cupulim e cruz
            j.Add(malhaCilindro, TRS(L(0, 29.0f, 0), r, new Vector3(2.8f, 1.6f, 2.8f)), cal);
            j.Add(malhaEsfera, TRS(L(0, 30.6f, 0), r, new Vector3(3.2f, 2.6f, 3.2f)), telhaC);
            j.Add(malhaCubo, TRS(L(0, 32.8f, 0), r, new Vector3(0.25f, 2.2f, 0.25f)), gran);
            j.Add(malhaCubo, TRS(L(0, 33.3f, 0), r, new Vector3(1.2f, 0.25f, 0.25f)), gran);
            // portal virado para a ponte (-x): frontão de granito com a porta
            j.Add(CaixaUV(new Vector3(4f, 12f, 9f), 3, 3, true), TRS(L(-11.2f, 0, 0), r, Vector3.one), gran);
            j.Add(malhaCubo, TRS(L(-13.25f, 2.6f, 0), r, new Vector3(0.15f, 5.2f, 3.2f)), Mat("PortaMadeira", new Color(0.36f, 0.22f, 0.12f), null, 0.1f));
            j.Add(malhaCubo, TRS(L(-13.25f, 8.4f, 0), r, new Vector3(0.15f, 2.4f, 2.4f)), vidro);
            j.Add(Telhado(9.4f, 4.4f, 2.4f, 2f), TRS(L(-11.2f, 12f, 0), r * Quaternion.Euler(0, 90, 0), Vector3.one), gran);
            // torre sineira (granito, com o sino à mostra e um cupulim)
            var t0 = L(-6f, 0, -14f);
            j.Add(CaixaUV(new Vector3(6f, 22f, 6f), 3, 3, true), TRS(t0, r, Vector3.one), cal);
            foreach (float sx in new[] { -1f, 1f }) foreach (float sz in new[] { -1f, 1f })
                j.Add(malhaCubo, TRS(L(-6f + sx * 2.85f, 11f, -14f + sz * 2.85f), r, new Vector3(0.6f, 22f, 0.6f)), gran);
            j.Add(CaixaUV(new Vector3(6.6f, 0.6f, 6.6f), 3, 3, true), TRS(L(-6f, 22f, -14f), r, Vector3.one), gran);
            j.Add(CaixaUV(new Vector3(5f, 4f, 5f), 3, 3, true), TRS(L(-6f, 22.6f, -14f), r, Vector3.one), cal);
            j.Add(malhaEsfera, TRS(L(-6f, 24.4f, -14f), r, new Vector3(1.6f, 1.8f, 1.6f)), Mat("Sino", new Color(0.72f, 0.55f, 0.2f), null, 0.6f, null, null, false, 0.8f));
            j.Add(malhaEsfera, TRS(L(-6f, 26.6f, -14f), r, new Vector3(5.2f, 4.6f, 5.2f)), telhaC);
            // ala do claustro (retangular, com telhado de telha e cunhais de granito)
            var c0 = L(17f, 0, 0);
            j.Add(CaixaUV(new Vector3(12f, 10f, 22f), 4, 4, true), TRS(c0, r, Vector3.one), cal);
            j.Add(Telhado(22.6f, 12.6f, 3f, 3f), TRS(L(17f, 10f, 0), r * Quaternion.Euler(0, 90, 0), Vector3.one), telha);
            foreach (float sx in new[] { -1f, 1f }) foreach (float sz in new[] { -1f, 1f })
                j.Add(malhaCubo, TRS(L(17f + sx * 5.8f, 5f, sz * 10.8f), r, new Vector3(0.7f, 10f, 0.7f)), gran);
            for (int k = 0; k < 5; k++)
                foreach (float sx in new[] { -1f, 1f })
                    j.Add(malhaCubo, TRS(L(17f + sx * 6.02f, 6f, -8.8f + k * 4.4f), r, new Vector3(0.2f, 2.2f, 1.4f)), vidro);
        }

        static void Torre(Juntador j, O o)
        {
            var p = new Vector3(o.x, o.y, o.z);
            var gran = Granito();
            float y = 0f;
            float[] larg = { 12f, 10f, 9f, 8f, 7f, 6f, 4.5f };
            float[] alt = { 16f, 14f, 12f, 10f, 8f, 6f, 5f };
            for (int k = 0; k < larg.Length; k++)
            {
                j.Add(CaixaUV(new Vector3(larg[k], alt[k], larg[k]), 3, 3, true), TRS(p + Vector3.up * y, Quaternion.identity, Vector3.one), gran);
                j.Add(CaixaUV(new Vector3(larg[k] + 0.8f, 0.6f, larg[k] + 0.8f), 3, 3, true), TRS(p + Vector3.up * (y + alt[k]), Quaternion.identity, Vector3.one), gran);
                y += alt[k] + 0.6f;
            }
            var cupula = Mat("Cupula", new Color(0.62f, 0.64f, 0.66f), null, 0.3f);
            j.Add(malhaEsfera, TRS(p + Vector3.up * (y + 1.5f), Quaternion.identity, new Vector3(4.5f, 5f, 4.5f)), cupula);
            j.Add(malhaCubo, TRS(p + Vector3.up * (y + 6f), Quaternion.identity, new Vector3(0.4f, 3f, 0.4f)), gran);
            j.Add(malhaCubo, TRS(p + Vector3.up * (y + 6.6f), Quaternion.identity, new Vector3(1.8f, 0.4f, 0.4f)), gran);
        }

        static void Se(Juntador j, O o)
        {
            var p = new Vector3(o.x, o.y, o.z);
            var gran = Granito();
            var telha = Mat("Telha", Color.white, "telha", 0.15f);
            j.Add(CaixaUV(new Vector3(18f, 16f, 36f), 3, 3, true), TRS(p, Quaternion.identity, Vector3.one), gran);
            j.Add(Telhado(36.5f, 18.5f, 5f, 3f), TRS(p + Vector3.up * 16f, Quaternion.Euler(0, 90, 0), Vector3.one), telha);
            foreach (float s in new[] { -1f, 1f })
            {
                var t = p + new Vector3(s * 8f, 0, -16f);
                j.Add(CaixaUV(new Vector3(8f, 28f, 8f), 3, 3, true), TRS(t, Quaternion.identity, Vector3.one), gran);
                // ameias
                for (int k = 0; k < 4; k++)
                    j.Add(malhaCubo, TRS(t + new Vector3(-3f + k * 2f, 28.6f, -3.6f), Quaternion.identity, new Vector3(0.9f, 1.2f, 0.8f)), gran);
                j.Add(malhaEsfera, TRS(t + Vector3.up * 29.5f, Quaternion.identity, new Vector3(4f, 4f, 4f)), Mat("Cupula", new Color(0.62f, 0.64f, 0.66f), null, 0.3f));
            }
            // rosácea
            j.Add(malhaCilindro, TRS(p + new Vector3(0, 11f, -18.05f), Quaternion.Euler(90, 0, 0), new Vector3(4.5f, 0.05f, 4.5f)), Mat("Rosacea", new Color(0.2f, 0.28f, 0.5f), null, 0.8f));
        }

        static readonly Color[] CoresVela = { new Color(0.92f, 0.9f, 0.84f), new Color(0.75f, 0.2f, 0.18f), new Color(0.15f, 0.3f, 0.55f) };

        static void Rabelo(Transform raiz, O o)
        {
            var g = Grupo(raiz, "Rabelo", o.x, o.y, o.z, o.yaw);
            var madeira = Mat("MadeiraBarco", new Color(0.42f, 0.27f, 0.15f), null, 0.3f);
            var escura = Mat("MadeiraEscura", new Color(0.25f, 0.16f, 0.1f), null, 0.3f);
            var vela = Mat("Vela_" + (o.cor % 3), CoresVela[o.cor % 3], null, 0.1f);
            var pipa = Mat("Pipa", new Color(0.55f, 0.36f, 0.2f), null, 0.3f);
            Prim(PrimitiveType.Cube, g, "Casco", new Vector3(0, 0.3f, 0), Vector3.zero, new Vector3(4.2f, 1.2f, 16f), madeira);
            Prim(PrimitiveType.Cube, g, "Proa", new Vector3(0, 0.7f, 8.6f), new Vector3(-20, 45, 0), new Vector3(2.9f, 1.2f, 2.9f), madeira);
            Prim(PrimitiveType.Cube, g, "Popa", new Vector3(0, 1.4f, -8f), Vector3.zero, new Vector3(4f, 1.6f, 2f), escura);
            Prim(PrimitiveType.Cube, g, "Leme", new Vector3(0, 3f, -10.5f), new Vector3(-30, 0, 0), new Vector3(0.3f, 0.3f, 7f), escura);
            Prim(PrimitiveType.Cylinder, g, "Mastro", new Vector3(0, 6f, 1.5f), Vector3.zero, new Vector3(0.3f, 5.5f, 0.3f), escura);
            Prim(PrimitiveType.Cube, g, "Vela", new Vector3(0, 7f, 1.75f), Vector3.zero, new Vector3(6.5f, 6.5f, 0.05f), vela);
            Prim(PrimitiveType.Cube, g, "Verga", new Vector3(0, 10.3f, 1.75f), Vector3.zero, new Vector3(7f, 0.2f, 0.2f), escura);
            for (int k = 0; k < 6; k++)
                Prim(PrimitiveType.Cylinder, g, "Pipa", new Vector3(-1.1f + (k % 2) * 2.2f, 1.45f, -4f + (k / 2) * 2.4f), new Vector3(0, 0, 90), new Vector3(1.1f, 0.7f, 1.1f), pipa);
            g.gameObject.AddComponent<ITMBalanco>();
        }
    }
}
