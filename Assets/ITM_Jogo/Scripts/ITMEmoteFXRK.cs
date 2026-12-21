using System.Collections.Generic;
using UnityEngine;

namespace ITMJogo
{
    // REMAKE (18/12/2026): adereços e efeitos dos 57 emotes exclusivos novos (ids 34–90; poses em ITMEmotesRK.cs).
    public partial class ITMEmoteFX
    {
        // onde: 0 mão direita · 1 mão esquerda · 2 preso ao corpo (roda e salta com a personagem) · 3 no chão (parado)
        class PropRK { public Transform t; public int onde; public bool segue; public int[] fases; }
        readonly List<PropRK> propsRK = new List<PropRK>();
        readonly List<Transform> pecasRK = new List<Transform>();
        Transform espRK;
        float proxRK, cAnt = -1f, uRK, cRK;
        int fRK;

        static Color C(uint hex, float a = 1f) { return new Color(((hex >> 16) & 255) / 255f, ((hex >> 8) & 255) / 255f, (hex & 255) / 255f, a); }
        static Vector3 V(float x, float y, float z) { return new Vector3(x, y, z); }

        Transform P(Transform pai, PrimitiveType tp, Vector3 pos, Vector3 esc, Color cor, float rx = 0, float ry = 0, float rz = 0)
        {
            var g = Parte(pai, tp, pos * h, esc * h, cor);
            if (rx != 0 || ry != 0 || rz != 0) g.localRotation = Quaternion.Euler(rx, ry, rz);
            return g;
        }

        PropRK Prop(Transform g, int onde, bool segue, params int[] fases)
        {
            if (onde == 2) { g.SetParent(transform, false); g.localPosition = Vector3.zero; g.localRotation = Quaternion.identity; g.localScale = Vector3.one; }
            var p = new PropRK { t = g, onde = onde, segue = segue, fases = fases != null && fases.Length > 0 ? fases : null };
            propsRK.Add(p);
            return p;
        }

        // ------------------------------------------------------------------ adereços (medidas em alturas da personagem)
        Transform Copo() { var g = Grupo("Copo"); P(g, PrimitiveType.Cylinder, V(0, 0.03f, 0), V(0.012f, 0.03f, 0.012f), C(0xeef6ff, 0.7f)); P(g, PrimitiveType.Cylinder, V(0, 0.1f, 0), V(0.035f, 0.05f, 0.035f), C(0xf3d36b, 0.75f)); return g; }
        Transform Garrafa() { var g = Grupo("Garrafa"); P(g, PrimitiveType.Cylinder, V(0, -0.07f, 0), V(0.05f, 0.07f, 0.05f), C(0x1f5a2a)); P(g, PrimitiveType.Cylinder, V(0, -0.17f, 0), V(0.022f, 0.04f, 0.022f), C(0x1f5a2a)); P(g, PrimitiveType.Cylinder, V(0, -0.21f, 0), V(0.026f, 0.015f, 0.026f), C(0xe3b341)); P(g, PrimitiveType.Cube, V(0, -0.07f, 0.026f), V(0.04f, 0.04f, 0.004f), C(0xf2ecd8)); return g; }
        Transform Moeda() { var g = Grupo("Moeda"); P(g, PrimitiveType.Cylinder, V(0, 0.04f, 0), V(0.07f, 0.006f, 0.07f), C(0xf2c230), 90); P(g, PrimitiveType.Cylinder, V(0, 0.04f, 0.004f), V(0.05f, 0.002f, 0.05f), C(0xffe27a), 90); return g; }
        Transform Livro(uint capa) { var g = Grupo("Livro"); P(g, PrimitiveType.Cube, V(0, 0.05f, 0.1f), V(0.12f, 0.15f, 0.03f), C(capa), -20); P(g, PrimitiveType.Cube, V(0.004f, 0.05f, 0.1f), V(0.11f, 0.14f, 0.034f), C(0xf7f1e1), -20); P(g, PrimitiveType.Cube, V(0, 0.075f, 0.118f), V(0.065f, 0.018f, 0.002f), C(0xe8c34a), -20); return g; }   // 21/12: mais pequeno e à frente da mão (entrava na cabeça)
        Transform Martelo() { var g = Grupo("Martelo"); P(g, PrimitiveType.Cylinder, V(0, -0.11f, 0), V(0.022f, 0.11f, 0.022f), C(0xffd21f)); P(g, PrimitiveType.Cylinder, V(0, -0.25f, 0), V(0.075f, 0.065f, 0.075f), C(0xe8262c), 0, 0, 90); P(g, PrimitiveType.Cylinder, V(0.07f, -0.25f, 0), V(0.077f, 0.012f, 0.077f), C(0x1d6fe0), 0, 0, 90); P(g, PrimitiveType.Cylinder, V(-0.07f, -0.25f, 0), V(0.077f, 0.012f, 0.077f), C(0x1d6fe0), 0, 0, 90); return g; }
        // 21/12: guitarra mais baixa (à cintura) e com o braço quase na horizontal — antes subia a 52° e atravessava a cara.
        // esc: 1 = elétrica do Jhonny, 0,85 = viola do mariachi
        Transform Guitarra(uint corpo, uint braco, float esc = 1f)
        {
            var g = Grupo("Guitarra");
            Vector3 piv = V(0f, 0.4f, 0.24f);
            System.Func<float, float, float, Vector3> Q = (x, y, z) => piv + (V(x, y, z) - piv) * esc;
            System.Func<float, float, float, Vector3> E = (x, y, z) => V(x, y, z) * esc;
            P(g, PrimitiveType.Sphere, Q(0.05f, 0.36f, 0.25f), E(0.22f, 0.24f, 0.07f), C(corpo));
            P(g, PrimitiveType.Sphere, Q(0.0f, 0.45f, 0.25f), E(0.16f, 0.16f, 0.065f), C(corpo));
            P(g, PrimitiveType.Cylinder, Q(0.02f, 0.39f, 0.288f), E(0.06f, 0.004f, 0.06f), C(0x111111), 90);
            P(g, PrimitiveType.Cube, Q(-0.2f, 0.46f, 0.265f), E(0.045f, 0.34f, 0.028f), C(braco), 0, 0, 70);
            P(g, PrimitiveType.Cube, Q(-0.385f, 0.527f, 0.265f), E(0.06f, 0.09f, 0.028f), C(0x222222), 0, 0, 70);
            for (int k = 0; k < 4; k++) P(g, PrimitiveType.Cube, Q(-0.17f, 0.445f + 0.008f * k, 0.282f), E(0.003f, 0.3f, 0.002f), C(0xdddddd), 0, 0, 70);
            return g;
        }
        Transform Espada() { var g = Grupo("Espada"); P(g, PrimitiveType.Cylinder, V(0, 0.02f, 0), V(0.025f, 0.05f, 0.025f), C(0x5a3a1c)); P(g, PrimitiveType.Cube, V(0, -0.05f, 0), V(0.14f, 0.025f, 0.035f), C(0xd6a93a)); P(g, PrimitiveType.Cube, V(0, -0.22f, 0), V(0.035f, 0.32f, 0.012f), C(0xd8dde3)); return g; }
        Transform Luneta() { var g = Grupo("Luneta"); P(g, PrimitiveType.Cylinder, V(0, -0.05f, 0), V(0.035f, 0.07f, 0.035f), C(0xb8862b)); P(g, PrimitiveType.Cylinder, V(0, -0.14f, 0), V(0.045f, 0.05f, 0.045f), C(0x3a2414)); P(g, PrimitiveType.Cylinder, V(0, -0.2f, 0), V(0.05f, 0.012f, 0.05f), C(0xd6a93a)); return g; }
        Transform Taco() { var g = Grupo("Taco"); P(g, PrimitiveType.Cylinder, V(0, 0.02f, 0), V(0.026f, 0.06f, 0.026f), C(0x111111)); P(g, PrimitiveType.Cylinder, V(0, -0.3f, 0), V(0.012f, 0.32f, 0.012f), C(0xcfd4d8)); P(g, PrimitiveType.Cube, V(0.03f, -0.63f, 0), V(0.09f, 0.035f, 0.045f), C(0x9aa2a8)); return g; }
        Transform Bandeira(uint a, uint b) { var g = Grupo("Bandeira"); P(g, PrimitiveType.Cylinder, V(0, -0.35f, 0), V(0.015f, 0.42f, 0.015f), C(0xdedede)); P(g, PrimitiveType.Cube, V(0.13f, -0.66f, 0), V(0.24f, 0.08f, 0.01f), C(a)); P(g, PrimitiveType.Cube, V(0.13f, -0.58f, 0), V(0.24f, 0.08f, 0.01f), C(b)); return g; }
        Transform Spray(uint cor) { var g = Grupo("Spray"); P(g, PrimitiveType.Cylinder, V(0, -0.05f, 0), V(0.05f, 0.075f, 0.05f), C(cor)); P(g, PrimitiveType.Cylinder, V(0, -0.13f, 0), V(0.035f, 0.012f, 0.035f), C(0xeeeeee)); P(g, PrimitiveType.Cube, V(0, -0.15f, 0.012f), V(0.012f, 0.012f, 0.02f), C(0x222222)); return g; }
        Transform Abobora() { var g = Grupo("Abobora"); P(g, PrimitiveType.Sphere, V(0, -0.06f, 0.05f), V(0.22f, 0.17f, 0.22f), C(0xf07a12)); P(g, PrimitiveType.Cylinder, V(0, 0.03f, 0.05f), V(0.17f, 0.005f, 0.17f), C(0x231208)); P(g, PrimitiveType.Cube, V(-0.05f, -0.04f, 0.16f), V(0.04f, 0.04f, 0.01f), C(0x1a0d05), 0, 0, 45); P(g, PrimitiveType.Cube, V(0.05f, -0.04f, 0.16f), V(0.04f, 0.04f, 0.01f), C(0x1a0d05), 0, 0, 45); P(g, PrimitiveType.Cube, V(0, -0.1f, 0.16f), V(0.1f, 0.02f, 0.01f), C(0x1a0d05)); return g; }
        Transform Bambu() { var g = Grupo("Bambu"); P(g, PrimitiveType.Cylinder, V(0, -0.06f, 0), V(0.03f, 0.13f, 0.03f), C(0x7cb342)); for (int k = 0; k < 3; k++) P(g, PrimitiveType.Cylinder, V(0, 0.02f - 0.07f * k, 0), V(0.035f, 0.008f, 0.035f), C(0x4e7d23)); P(g, PrimitiveType.Sphere, V(0.04f, -0.18f, 0), V(0.08f, 0.02f, 0.035f), C(0x5aa02c), 0, 0, 30); return g; }
        Transform Sino() { var g = Grupo("Sino"); P(g, PrimitiveType.Sphere, V(0, -0.05f, 0), V(0.08f, 0.09f, 0.08f), C(0xf0c23a)); P(g, PrimitiveType.Cylinder, V(0, -0.09f, 0), V(0.095f, 0.01f, 0.095f), C(0xd9a520)); P(g, PrimitiveType.Sphere, V(0, 0.01f, 0), V(0.05f, 0.03f, 0.03f), C(0xc8102e)); return g; }
        Transform Tabuleiro()
        {
            var g = Grupo("Tabuleiro"); P(g, PrimitiveType.Cube, V(0.05f, 0.02f, 0.06f), V(0.32f, 0.012f, 0.22f), C(0xb8bec4));
            for (int k = 0; k < 6; k++) { var q = V(-0.06f + 0.11f * (k % 3), 0.04f, 0.01f + 0.1f * (k / 3)); P(g, PrimitiveType.Cylinder, q, V(0.075f, 0.018f, 0.075f), C(0xe8b04a)); P(g, PrimitiveType.Cylinder, q + V(0, 0.012f, 0), V(0.05f, 0.006f, 0.05f), C(0x7a4416)); }
            return g;
        }
        Transform Cartola() { var g = Grupo("Cartola"); P(g, PrimitiveType.Cylinder, V(0, 0.08f, 0), V(0.12f, 0.07f, 0.12f), C(0x101010)); P(g, PrimitiveType.Cylinder, V(0, 0.015f, 0), V(0.19f, 0.006f, 0.19f), C(0x101010)); P(g, PrimitiveType.Cylinder, V(0, 0.03f, 0), V(0.125f, 0.014f, 0.125f), C(0x0b2a6e)); return g; }
        Transform Varinha() { var g = Grupo("Varinha"); P(g, PrimitiveType.Cylinder, V(0, -0.1f, 0), V(0.014f, 0.13f, 0.014f), C(0x3b2414)); P(g, PrimitiveType.Sphere, V(0, -0.25f, 0), V(0.04f, 0.04f, 0.04f), C(0x8cff6a, 0.9f)); return g; }
        Transform Coco() { var g = Grupo("Coco"); P(g, PrimitiveType.Sphere, V(0, 0.04f, 0), V(0.11f, 0.1f, 0.11f), C(0x6b4423)); P(g, PrimitiveType.Cylinder, V(0.02f, 0.11f, 0), V(0.008f, 0.05f, 0.008f), C(0xff5fa2), 0, 0, -15); P(g, PrimitiveType.Sphere, V(-0.03f, 0.09f, 0), V(0.05f, 0.015f, 0.04f), C(0xffd33a)); return g; }
        Transform Telemovel() { var g = Grupo("Telemovel"); P(g, PrimitiveType.Cube, V(0, -0.06f, 0), V(0.065f, 0.12f, 0.01f), C(0x15171a)); P(g, PrimitiveType.Cube, V(0, -0.06f, 0.006f), V(0.055f, 0.1f, 0.002f), C(0x2bff7a, 0.95f)); return g; }
        Transform Bloco() { var g = Grupo("Bloco"); P(g, PrimitiveType.Cube, V(0, 0.06f, 0.02f), V(0.11f, 0.14f, 0.012f), C(0xf8f8f2), -25); P(g, PrimitiveType.Cube, V(0, 0.12f, 0.022f), V(0.11f, 0.02f, 0.014f), C(0x2a7de1), -25); return g; }
        Transform Caneta() { var g = Grupo("Caneta"); P(g, PrimitiveType.Cylinder, V(0, -0.05f, 0), V(0.012f, 0.06f, 0.012f), C(0x1a3aa8)); return g; }
        Transform Apito() { var g = Grupo("Apito"); P(g, PrimitiveType.Cylinder, V(0, 0.02f, 0.03f), V(0.03f, 0.03f, 0.03f), C(0xc9ced3), 0, 0, 90); P(g, PrimitiveType.Cube, V(0, 0.02f, -0.01f), V(0.02f, 0.02f, 0.05f), C(0xc9ced3)); return g; }
        Transform Maraca(uint cor) { var g = Grupo("Maraca"); P(g, PrimitiveType.Cylinder, V(0, -0.05f, 0), V(0.018f, 0.06f, 0.018f), C(0x6b3d17)); P(g, PrimitiveType.Sphere, V(0, -0.14f, 0), V(0.085f, 0.095f, 0.085f), C(cor)); P(g, PrimitiveType.Cylinder, V(0, -0.14f, 0), V(0.088f, 0.012f, 0.088f), C(0xffffff)); return g; }
        Transform BolaNeve() { var g = Grupo("BolaNeve"); P(g, PrimitiveType.Sphere, V(0, 0.02f, 0.02f), V(0.08f, 0.08f, 0.08f), C(0xf4f9ff)); return g; }
        Transform Prenda(uint caixa, uint fita)
        {
            var g = Grupo("Prenda");
            P(g, PrimitiveType.Cube, V(0, 0.45f, 0.24f), V(0.22f, 0.18f, 0.2f), C(caixa));
            P(g, PrimitiveType.Cube, V(0, 0.45f, 0.24f), V(0.04f, 0.185f, 0.205f), C(fita));
            P(g, PrimitiveType.Cube, V(0, 0.45f, 0.24f), V(0.225f, 0.185f, 0.04f), C(fita));
            P(g, PrimitiveType.Sphere, V(-0.03f, 0.56f, 0.24f), V(0.06f, 0.04f, 0.03f), C(fita), 0, 0, 30);
            P(g, PrimitiveType.Sphere, V(0.03f, 0.56f, 0.24f), V(0.06f, 0.04f, 0.03f), C(fita), 0, 0, -30);
            return g;
        }
        Transform Saco() { var g = Grupo("Saco"); P(g, PrimitiveType.Sphere, V(0.16f, 0.5f, -0.24f), V(0.22f, 0.26f, 0.19f), C(0xb3121d)); P(g, PrimitiveType.Cylinder, V(0.14f, 0.64f, -0.2f), V(0.05f, 0.025f, 0.05f), C(0xd9a520)); return g; }   // 21/12: às costas, do tamanho do tronco (era maior que a cabeça)
        Transform Volante() { var g = Grupo("Volante"); P(g, PrimitiveType.Cylinder, V(0, 0.55f, 0.32f), V(0.28f, 0.015f, 0.28f), C(0x1b1b1b), 70); P(g, PrimitiveType.Cylinder, V(0, 0.55f, 0.32f), V(0.1f, 0.03f, 0.1f), C(0xe33b2e), 70); return g; }
        Transform Prancha(bool skate)
        {
            var g = Grupo(skate ? "Skate" : "Prancha");
            if (skate)
            {
                P(g, PrimitiveType.Cube, V(0, 0.05f, 0), V(0.62f, 0.02f, 0.17f), C(0x2b2b2b));
                P(g, PrimitiveType.Cube, V(0, 0.062f, 0), V(0.6f, 0.004f, 0.15f), C(0xff4d6d));
                for (int k = 0; k < 4; k++) P(g, PrimitiveType.Cylinder, V(k < 2 ? -0.2f : 0.2f, 0.02f, k % 2 == 0 ? -0.06f : 0.06f), V(0.045f, 0.015f, 0.045f), C(0xf5f0dc), 90);
            }
            else
            {
                P(g, PrimitiveType.Sphere, V(0, 0.03f, 0), V(1.0f, 0.03f, 0.28f), C(0xf7f4ea));
                P(g, PrimitiveType.Cube, V(0, 0.046f, 0), V(0.85f, 0.004f, 0.04f), C(0x1d8fe0));
            }
            return g;
        }

        // ------------------------------------------------------------------ montagem
        void IniciarRK()
        {
            switch (id)
            {
                case 35: Prop(Maraca(0xe8262c), 0, true, 0, 1); Prop(Maraca(0xffd21f), 1, true, 0, 1); break;
                case 37: Prop(Moeda(), 0, false, 3); break;
                case 38: Prop(Livro(0xff8fb8), 1, false, 0, 1); break;
                case 39: Prop(Copo(), 0, false, 0, 1, 2); break;
                case 40: { var g = Grupo("Emblema"); P(g, PrimitiveType.Sphere, V(0, 0.62f, 0.15f), V(0.08f, 0.08f, 0.02f), C(0xb35cff, 0.9f)); Prop(g, 2, false); break; }
                case 41: espRK = P(Grupo("Bola"), PrimitiveType.Sphere, Vector3.zero, V(0.13f, 0.13f, 0.13f), C(0xf5f5f5)); for (int k = 0; k < 6; k++) Parte(espRK, PrimitiveType.Sphere, Quaternion.Euler(k * 72, k * 50, 0) * V(0, 0.42f, 0), V(0.32f, 0.32f, 0.32f), C(0x111111)); break;
                case 42: Prop(Martelo(), 0, true, 0, 1, 2, 3); break;
                case 45: Prop(Bambu(), 0, true); break;
                case 46: Prop(Sino(), 0, false, 0); break;
                case 47:
                    for (int k = 0; k < 9; k++)
                    {
                        float a = k * 0.7f, r = 0.25f + 0.08f * (k % 3);
                        var o = P(Grupo("Osso" + k), PrimitiveType.Capsule, V(Mathf.Cos(a) * r, 0.03f, Mathf.Sin(a) * r), V(0.04f, 0.09f, 0.04f), C(0xece3c8), 90, k * 40, 0);
                        pecasRK.Add(o.parent);
                    }
                    break;
                case 48: Prop(Tabuleiro(), 1, false); break;
                case 49: Prop(Saco(), 2, false, 0); break;
                case 50: Prop(Cartola(), 0, false, 0); break;
                case 51: Prop(Guitarra(0xd11f2f, 0x2a2a2a), 2, false); break;
                case 53:
                    for (int k = 0; k < 10; k++)
                    {
                        float a = k * 0.628f, r = 0.6f + 0.1f * (k % 2);   // 21/12: lascas menores (eram metade da altura da personagem)
                        var g = Grupo("Gelo" + k); g.localPosition = V(Mathf.Cos(a) * r, 0, Mathf.Sin(a) * r) * h;
                        P(g, PrimitiveType.Cube, V(0, 0.13f, 0), V(0.06f, 0.26f, 0.06f), C(0xa8e4ff, 0.8f), 12 * Mathf.Sin(a), a * 57f, 12 * Mathf.Cos(a) + 45 * (k % 2));
                        pecasRK.Add(g);
                    }
                    break;
                case 56:
                {
                    var g = Grupo("Carregar");
                    for (int k = 0; k < 8; k++) { float a = k * 0.785f; P(g, PrimitiveType.Sphere, V(Mathf.Cos(a) * 0.14f, 1.12f + Mathf.Sin(a) * 0.14f, 0.05f), V(0.05f, 0.05f, 0.05f), C(0xffffff, 0.3f + 0.08f * k)); }
                    Prop(g, 2, false, 1); espRK = g;
                    break;
                }
                case 57: Prop(Bloco(), 1, false, 0, 1, 2); break;
                case 58:
                {
                    Prop(Varinha(), 0, true);
                    var c = Grupo("Caldeirao"); P(c, PrimitiveType.Sphere, V(0, 0.13f, 0.48f), V(0.34f, 0.26f, 0.34f), C(0x1a1a1f)); P(c, PrimitiveType.Cylinder, V(0, 0.24f, 0.48f), V(0.28f, 0.01f, 0.28f), C(0x5cff4a, 0.9f));
                    for (int k = 0; k < 3; k++) P(c, PrimitiveType.Cylinder, V(Mathf.Cos(k * 2.1f) * 0.12f, 0.02f, 0.48f + Mathf.Sin(k * 2.1f) * 0.12f), V(0.03f, 0.05f, 0.03f), C(0x1a1a1f));
                    Prop(c, 3, false, 0);
                    break;
                }
                case 60: { var g = Grupo("Prato"); P(g, PrimitiveType.Cylinder, V(0, 0.005f, 0), V(0.95f, 0.01f, 0.95f), C(0xfafafa)); P(g, PrimitiveType.Cylinder, V(0, 0.012f, 0), V(0.7f, 0.004f, 0.7f), C(0xd8501e, 0.9f)); Prop(g, 3, false); break; }
                case 61: Prop(Luneta(), 0, true, 0); Prop(Espada(), 0, true, 1, 2); break;
                case 62: Prop(Taco(), 0, true, 0, 1, 2); break;
                case 63: Prop(Copo(), 0, false, 0); Prop(Garrafa(), 0, true, 1, 2); break;
                case 64: Prop(Prancha(false), 2, false, 0); break;
                case 65:
                {
                    Prop(Bandeira(0xe8262c, 0xffffff), 0, true, 0, 1);
                    var g = Bandeira(0xe8262c, 0xffffff); g.localPosition = V(0.35f, 0.07f, 0.2f) * h; g.localRotation = Quaternion.Euler(180, 0, 0);
                    Prop(g, 3, false, 2);
                    P(Grupo("Monte"), PrimitiveType.Sphere, V(0.35f, 0, 0.2f), V(0.3f, 0.12f, 0.3f), C(0xf4f9ff));
                    break;
                }
                case 66:
                {
                    var g = Grupo("Aureola");
                    for (int k = 0; k < 14; k++) { float a = k * 0.449f; P(g, PrimitiveType.Sphere, V(Mathf.Cos(a) * 0.16f, 1.1f, Mathf.Sin(a) * 0.16f), V(0.045f, 0.03f, 0.045f), C(0xffe680)); }
                    Prop(g, 2, false);
                    break;
                }
                case 67:
                    for (int k = 0; k < 6; k++)
                    {
                        float a = k * 1.047f; var g = Grupo("Raio" + k); g.localPosition = V(Mathf.Cos(a) * 0.7f, 0, Mathf.Sin(a) * 0.7f) * h;
                        for (int s = 0; s < 4; s++) P(g, PrimitiveType.Cube, V(0.05f * ((s % 2) * 2 - 1), 0.25f + 0.32f * s, 0), V(0.03f, 0.36f, 0.03f), C(0xff1a1a, 0.95f), 0, 0, (s % 2) * 50 - 25);
                        pecasRK.Add(g);
                    }
                    break;
                case 70:
                {
                    var g = Grupo("Pop"); g.localPosition = V(0, 0.85f, -0.45f) * h;
                    for (int k = 0; k < 8; k++) P(g, PrimitiveType.Cube, Vector3.zero, V(0.18f, 1.3f, 0.01f), C(k % 2 == 0 ? 0xffe600u : 0xff2d55u), 0, 0, k * 22.5f);
                    P(g, PrimitiveType.Cylinder, V(0, 0, 0.01f), V(0.85f, 0.005f, 0.85f), C(0xffe600), 90);
                    espRK = g;
                    break;
                }
                case 73:
                {
                    Prop(Apito(), 0, false, 0);
                    var g = Grupo("Sirene"); pecasRK.Add(P(g, PrimitiveType.Sphere, V(-0.18f, 0.88f, 0), V(0.07f, 0.05f, 0.07f), C(0xff2020, 0.9f))); pecasRK.Add(P(g, PrimitiveType.Sphere, V(0.18f, 0.88f, 0), V(0.07f, 0.05f, 0.07f), C(0x2060ff, 0.9f)));
                    Prop(g, 2, false);
                    break;
                }
                case 74: espRK = P(Grupo("Shuriken"), PrimitiveType.Cube, Vector3.zero, V(0.12f, 0.12f, 0.01f), C(0x2a2d33), 0, 0, 45); Parte(espRK, PrimitiveType.Cube, Vector3.zero, V(1f, 1f, 1f), C(0x5a5f66)).localRotation = Quaternion.Euler(0, 0, 45); break;
                case 77: Prop(Spray(0xff3fa4), 0, true, 0, 1); break;
                case 78: espRK = P(Grupo("Basket"), PrimitiveType.Sphere, Vector3.zero, V(0.14f, 0.14f, 0.14f), C(0xe8701e)); Parte(espRK, PrimitiveType.Cylinder, Vector3.zero, V(1.02f, 0.04f, 1.02f), C(0x1a1a1a)); Parte(espRK, PrimitiveType.Cylinder, Vector3.zero, V(1.02f, 0.04f, 1.02f), C(0x1a1a1a)).localRotation = Quaternion.Euler(90, 0, 0); break;
                case 79: Prop(Abobora(), 1, false, 0); break;
                // 80: sem volante (21/12) — o Rali roda um volante imaginário
                case 81: Prop(Bloco(), 1, false, 1); Prop(Caneta(), 0, true, 1); Prop(Bloco(), 0, false, 2); break;
                case 82: Prop(Coco(), 0, false, 1); break;
                case 83: espRK = Prancha(true); Prop(espRK, 2, false); break;
                case 84: Prop(Guitarra(0xc98a3c, 0x5a3416, 0.85f), 2, false, 0, 1); break;
                case 87: Prop(Telemovel(), 1, true, 0, 1); break;
                case 88: Prop(Prenda(0xc8102e, 0xf2c230), 2, false, 0, 1, 3); break;
                case 89: espRK = BolaNeve(); break;
                case 90: Prop(Livro(0x6b2fb3), 1, false); break;
            }
        }

        // ------------------------------------------------------------------ cada fotograma
        void AtualizarRK()
        {
            float u, c; int f = ITMEmote.FaseRK(id, t, out u, out c);
            fRK = f; uRK = u; cRK = c;
            foreach (var p in propsRK)
            {
                bool ver = p.fases == null || System.Array.IndexOf(p.fases, f) >= 0;
                if (p.t.gameObject.activeSelf != ver) p.t.gameObject.SetActive(ver);
                if (!ver || p.onde > 1) continue;
                bool d = p.onde == 0;
                p.t.position = Mao(d);
                var ante = rig != null ? (d ? rig.antebracoD : rig.antebracoE) : null;
                p.t.rotation = p.segue && ante != null ? ante.rotation : transform.rotation;
            }
            Especiais(f, u, c);
            if (Time.time >= proxRK) { proxRK = Time.time + 0.06f; EmitirRK(f, u, c); cAnt = c; }
        }

        bool Passou(float em)
        {
            if (cAnt < 0f) return false;
            if (cRK >= cAnt) return cAnt < em && cRK >= em;
            return em > cAnt || em <= cRK;   // deu a volta ao ciclo
        }

        Vector3 MaoL(bool d) { return raiz.InverseTransformPoint(Mao(d)); }
        Vector3 Pe() { return raiz.InverseTransformPoint(transform.position); }

        void Cai(float prob, float raio, PrimitiveType tp, params Color[] cores)
        {
            if (Random.value > prob) return;
            Emitir(V(Random.Range(-raio, raio) * h, h * 1.6f, Random.Range(-raio, raio) * h), V(Random.Range(-0.15f, 0.15f) * h, -h * 0.75f, Random.Range(-0.15f, 0.15f) * h), h * Random.Range(0.03f, 0.05f), cores[Random.Range(0, cores.Length)], 2.2f, tp);
        }
        void Sobe(float prob, float raio, float tam, params Color[] cores)
        {
            if (Random.value > prob) return;
            float a = Random.value * 6.283f;
            Emitir(Pe() + V(Mathf.Cos(a) * raio * h, h * Random.Range(0f, 0.3f), Mathf.Sin(a) * raio * h), V(0, h * Random.Range(0.6f, 1.1f), 0) + Ao(h * 0.08f), h * tam * Random.Range(0.7f, 1.3f), cores[Random.Range(0, cores.Length)], 1.1f);
        }
        void Jato(Vector3 o, Vector3 dir, float vel, float tam, float dur, float abre, params Color[] cores)
        {
            Emitir(o, dir.normalized * vel * h + Ao(h * abre), h * tam * Random.Range(0.7f, 1.3f), cores[Random.Range(0, cores.Length)], dur);
        }
        void Rebenta(Vector3 o, int n, float vel, float tam, float dur, PrimitiveType tp, params Color[] cores)
        {
            for (int k = 0; k < n; k++) Emitir(o, Random.onUnitSphere * vel * h + V(0, vel * 0.4f * h, 0), h * tam * Random.Range(0.7f, 1.3f), cores[k % cores.Length], dur, tp);
        }
        void Anel(float tam, Color cor)
        {
            for (int k = 0; k < 12; k++) { float a = k * 0.5236f; Emitir(Pe() + V(0, h * 0.03f, 0), V(Mathf.Cos(a), 0.05f, Mathf.Sin(a)) * h * 2.2f, h * tam, cor, 0.5f); }
        }

        static readonly Color Ouro = new Color(1f, 0.82f, 0.2f, 1f), Branco = new Color(1f, 1f, 1f, 0.9f), Neve = new Color(0.95f, 0.98f, 1f, 0.9f);
        static readonly Color[] Confetis = { C(0xff3b5c), C(0xffd21f), C(0x2bd66a), C(0x2a8cff), C(0xb35cff), C(0xff8a1f) };

        void EmitirRK(int f, float u, float c)
        {
            Vector3 d; Vector3 boca;
            switch (id)
            {
                case 34: if (f == 1 || f == 3) Jato(V(0, h * 0.62f, h * 0.15f) + Ao(h * 0.12f), Vector3.up, 0.3f, 0.025f, 0.6f, 0.1f, Ouro, Branco); break;
                case 35: if (f == 0 && Random.value < 0.4f) Jato(V(Random.Range(-0.4f, 0.4f) * h, h * 1.1f, 0), Vector3.up, 0.5f, 0.04f, 1.2f, 0.15f, Confetis); break;
                case 36:
                    if (f == 1 || f == 2) { Sobe(0.9f, 0.35f, 0.07f, C(0xffd54a, 0.7f), C(0xb35cff, 0.6f), C(0xffffff, 0.5f)); Sobe(0.6f, 0.25f, 0.05f, C(0xffe27a, 0.8f)); }
                    if (Passou(4.5f)) Anel(0.06f, C(0xffd54a, 0.8f));
                    break;
                case 37: if (f == 2) { Cai(0.95f, 0.7f, PrimitiveType.Cylinder, Ouro, C(0xffe27a)); Cai(0.7f, 0.7f, PrimitiveType.Cylinder, Ouro); } break;
                case 38: if (f == 2 && Random.value < 0.5f) Jato(V(Random.Range(-0.3f, 0.3f) * h, h * 0.95f, h * 0.1f), Vector3.up, 0.5f, 0.045f, 1f, 0.2f, C(0xff6fae), C(0xffb3d1)); if (f == 0 && Random.value < 0.2f) Jato(MaoL(false) + V(0, h * 0.15f, 0), Vector3.up, 0.3f, 0.02f, 1f, 0.2f, C(0xfff2a0)); break;
                case 39:
                    if ((f == 1 || f == 2) && Random.value < 0.6f) Jato(MaoL(true) + V(0, h * 0.12f, 0), Vector3.up, 0.35f, 0.015f, 0.6f, 0.05f, C(0xfff0b0, 0.9f));
                    if (Passou(3.8f)) Rebenta(V(0, h * 1.3f, 0), 14, 0.6f, 0.035f, 1.6f, PrimitiveType.Cube, Ouro, Branco, C(0x111111));
                    break;
                case 40: if (f >= 2) { Sobe(0.9f, 0.3f, 0.08f, C(0x8a2be2, 0.6f), C(0x4b0082, 0.6f), C(0xd59bff, 0.5f)); } break;
                case 41: if (f == 2) Cai(0.9f, 0.8f, PrimitiveType.Cube, C(0x009c3b), C(0xffdf00), C(0x002776), Branco); if (Passou(2.3f)) Rebenta(V(0, h * 0.1f, h * 0.5f), 6, 0.4f, 0.03f, 0.5f, PrimitiveType.Sphere, Branco); break;
                case 42:
                    for (int k = 0; k < 4; k++) if (Passou(0.5f * k + 0.3f)) Rebenta(MaoL(true) + V(0, 0, h * 0.15f), 6, 0.5f, 0.03f, 0.4f, PrimitiveType.Cube, C(0xffe600), C(0xff3b5c));
                    if (f == 4 && Random.value < 0.35f) Rebenta(V(Random.Range(-1f, 1f) * h, h * Random.Range(1.4f, 1.9f), -h * 0.6f), 5, 0.5f, 0.025f, 0.9f, PrimitiveType.Sphere, Confetis[Random.Range(0, 6)]);
                    break;
                case 43:
                    Cai(0.5f, 1f, PrimitiveType.Sphere, Neve);
                    if (f >= 1) { boca = BocaLocal(out d); Jato(boca, d + V(0, -0.1f, 0), f == 2 ? 2.2f : 0.6f, f == 2 ? 0.08f : 0.04f, 0.7f, 0.25f, C(0xdff4ff, 0.6f), C(0xa8e4ff, 0.6f)); }
                    break;
                case 44:
                    if (f == 0 && u > 0.4f) Jato(MaoL(true), V(0, 1, 0.4f), 1.4f, 0.025f, 0.8f, 0.4f, Branco, C(0xeeeeee));
                    if (Passou(2.65f)) { Anel(0.08f, C(0xd8c7a6, 0.7f)); Rebenta(Pe(), 8, 0.4f, 0.05f, 0.6f, PrimitiveType.Sphere, C(0xd8c7a6, 0.7f)); }
                    break;
                case 45: Cai(0.12f, 0.6f, PrimitiveType.Cube, C(0x5aa02c), C(0x7cb342)); break;
                case 46:
                    Cai(0.5f, 1f, PrimitiveType.Sphere, Neve);
                    if (f == 0 && Random.value < 0.3f) Jato(MaoL(true), Vector3.up, 0.3f, 0.02f, 0.4f, 0.3f, Ouro);
                    if (f == 2 && Random.value < 0.8f) Rebenta(V(0, h * 0.7f, h * 0.2f), 2, 0.8f, 0.025f, 0.35f, PrimitiveType.Cube, C(0xff2020), C(0x20c040));
                    break;
                case 47: if (Passou(1.25f)) Rebenta(Pe() + V(0, h * 0.2f, 0), 10, 0.5f, 0.07f, 0.8f, PrimitiveType.Sphere, C(0xcbbf9e, 0.7f)); if (f == 2 && Random.value < 0.3f) Emitir(Pe() + Ao(h * 0.3f), V(0, h * 0.2f, 0), h * 0.05f, C(0xcbbf9e, 0.5f), 0.6f); break;
                case 48:
                    if (f == 1) for (int k = 0; k < 3; k++) if (Passou(1.2f + k * 0.533f + 0.3f)) Emitir(MaoL(true), V(0, h * 1.2f, h * 1.6f), h * 0.07f, C(0xe8b04a), 1.2f, PrimitiveType.Cylinder);
                    if (f == 2 && u < 0.55f) Jato(MaoL(true), Vector3.down, 0.4f, 0.015f, 0.6f, 0.15f, C(0x7a4416), C(0x9b5a22));
                    break;
                case 49:
                    Cai(0.4f, 1f, PrimitiveType.Sphere, Neve);
                    if (f == 1) for (int k = 0; k < 2; k++) if (Passou(1.6f + 0.7f * k + 0.4f)) Emitir(MaoL(true), V(Random.Range(-0.4f, 0.4f) * h, h * 1.3f, h * 1.4f), h * 0.1f, Confetis[Random.Range(0, 6)], 1.3f, PrimitiveType.Cube);
                    break;
                case 50: if (f == 2) { Cai(0.95f, 0.9f, PrimitiveType.Cube, Confetis); Cai(0.6f, 0.9f, PrimitiveType.Cube, C(0x1a3aa8), C(0xc8102e)); } if (Passou(1.9f)) Emitir(MaoL(true), V(0, h * 2.2f, 0), h * 0.14f, C(0x101010), 1.4f, PrimitiveType.Cylinder); break;
                case 51:
                    if (Random.value < 0.5f) Jato(V(0.05f * h, h * 0.5f, h * 0.3f), V(Random.Range(-1f, 1f), 1, 0.5f), 0.7f, 0.035f, 0.9f, 0.2f, C(0xffffff), C(0xffe600), C(0x00e5ff));
                    if (f == 2) { for (int s = -1; s <= 1; s += 2) Jato(V(s * h * 0.9f, 0, -h * 0.2f), Vector3.up, 2.2f, 0.09f, 0.45f, 0.15f, C(0xffb020, 0.9f), C(0xff4010, 0.9f), C(0xffe680, 0.9f)); }
                    break;
                case 52: if (Random.value < 0.6f) Emitir(V(-1.4f * h, h * Random.Range(0.2f, 1.6f), -h * Random.Range(0.3f, 0.9f)), V(h * 1.6f, 0, 0), h * Random.Range(0.03f, 0.07f), Random.value < 0.7f ? C(0xff1a3a, 0.8f) : C(0xffffff, 0.6f), 1.8f); break;
                case 53: if (Passou(1.6f)) { Anel(0.08f, C(0xa8e4ff, 0.8f)); Rebenta(Pe(), 10, 0.7f, 0.04f, 0.7f, PrimitiveType.Cube, C(0xdff4ff), C(0x7fd0ff)); } if (f == 2) Sobe(0.6f, 0.6f, 0.04f, C(0xdff4ff, 0.8f)); break;
                case 54: { int n = f == 3 ? 3 : 1; for (int k = 0; k < n; k++) Emitir(V(0, h * 0.6f, 0) + Ao(h * 0.55f), Ao(h * 0.1f), h * 0.04f, Random.value < 0.5f ? Branco : C(0xbfefff), 0.35f, PrimitiveType.Cube); break; }
                case 55: if (f == 1) for (int k = 0; k < 3; k++) Emitir(V(0, h * 0.55f, h * 0.1f) + Ao(h * 0.45f), Vector3.zero, h * Random.Range(0.06f, 0.14f), Confetis[Random.Range(0, 6)], 0.18f, PrimitiveType.Cube); break;
                case 56: if (f == 0 && Random.value < 0.25f) Emitir(V(0, h * 0.6f, -h * 0.1f) + Ao(h * 0.4f), Vector3.zero, h * 0.05f, Random.value < 0.5f ? C(0xff8a1f) : C(0x2a8cff), 0.12f, PrimitiveType.Cube); break;
                case 57: if (Passou(4.0f)) Rebenta(V(0, h * 1.2f, h * 0.1f), 10, 0.5f, 0.06f, 1.5f, PrimitiveType.Cube, Branco, C(0xf8f8f2)); break;
                case 58:
                    if (f == 0 && Random.value < 0.6f) Emitir(V(0, h * 0.25f, h * 0.48f) + Ao(h * 0.08f), V(0, h * 0.4f, 0), h * 0.04f, C(0x5cff4a, 0.8f), 0.6f);
                    if (f >= 1) { float a = t * 7f; Emitir(V(Mathf.Cos(a) * h * 0.5f, h * (0.2f + Mathf.Repeat(t, 1f) * 1.2f), Mathf.Sin(a) * h * 0.5f), V(0, h * 0.3f, 0), h * 0.04f, Random.value < 0.5f ? C(0x8cff6a, 0.9f) : C(0xb35cff, 0.9f), 0.8f); Jato(MaoL(true), Vector3.up, 0.3f, 0.03f, 0.5f, 0.3f, C(0x8cff6a, 0.9f)); }
                    break;
                case 59: if (f >= 1) Cai(0.9f, 0.8f, PrimitiveType.Cube, C(0x4caf50), C(0xe53935), C(0xff8f00), C(0x8bc34a)); break;
                case 60: if (f == 1 && u > 0.5f) for (int k = 0; k < 2; k++) Jato(V(0, h * 0.5f, 0), V(Random.Range(-1f, 1f), 1f, Random.Range(-1f, 1f)), 1.2f, 0.05f, 0.8f, 0.3f, C(0xd8501e), C(0xb8340e)); if (f == 0 && Random.value < 0.3f) Jato(V(0, h * 0.6f, 0) + Ao(h * 0.2f), Vector3.up, 0.3f, 0.04f, 0.7f, 0.1f, C(0xffffff, 0.4f)); break;
                case 61: if (Passou(2.8f)) Rebenta(V(0, h * 1.2f, 0), 12, 0.6f, 0.04f, 1.4f, PrimitiveType.Cylinder, Ouro, C(0xffe27a)); if (f == 1 && Random.value < 0.3f) Jato(MaoL(true), Vector3.up, 0.2f, 0.02f, 0.3f, 0.3f, Branco); break;
                case 62: if (Passou(1.75f)) Emitir(Pe() + V(0, h * 0.05f, h * 0.3f), V(h * 0.5f, h * 2.6f, h * 3.5f), h * 0.05f, Branco, 2f); if (f == 3) Cai(0.7f, 0.8f, PrimitiveType.Cube, Confetis); break;
                case 63: if (f == 2) for (int k = 0; k < 3; k++) { Vector3 m = MaoL(true); Jato(m + V(0, h * 0.1f, h * 0.1f), V(0, 1, 1), 2.2f, 0.035f, 0.7f, 0.35f, C(0xfff7d6, 0.85f), C(0xffffff, 0.8f)); } break;
                case 64: if (f == 0) { Jato(Pe() + V(-h * 0.5f, h * 0.05f, 0), V(-1, 0.8f, 0), 1.4f, 0.06f, 0.6f, 0.3f, C(0xffffff, 0.8f), C(0x4fc3f7, 0.8f)); Jato(Pe() + V(h * 0.5f, h * 0.02f, 0), V(0.5f, 1.2f, 0.4f), 0.8f, 0.05f, 0.5f, 0.3f, C(0x29b6f6, 0.7f)); } break;
                case 65: Cai(0.7f, 1.1f, PrimitiveType.Sphere, Neve); if (Random.value < 0.4f) Emitir(V(1.3f * h, h * Random.Range(0.3f, 1.5f), Random.Range(-0.5f, 0.5f) * h), V(-h * 2f, -h * 0.2f, 0), h * 0.03f, Neve, 1.3f); if (Passou(2.3f)) Anel(0.07f, C(0xf4f9ff, 0.8f)); break;
                case 66:
                    Sobe(0.8f, 0.35f, 0.04f, C(0xfff3c4, 0.8f), C(0xffffff, 0.7f));
                    if (f == 1) Emitir(V(Random.Range(-0.25f, 0.25f) * h, h * 2.4f, Random.Range(-0.25f, 0.25f) * h), V(0, -h * 2.5f, 0), h * 0.1f, C(0xfff6d0, 0.5f), 0.8f);
                    if (Passou(2.9f)) Rebenta(V(0, h * 0.8f, 0), 14, 1.1f, 0.05f, 0.8f, PrimitiveType.Sphere, Ouro, Branco);
                    break;
                case 67: if (f >= 1) Sobe(0.7f, 0.4f, 0.035f, C(0xff2a1a, 0.9f), C(0x8a0f18, 0.8f)); if (Passou(2.9f)) { Anel(0.08f, C(0xff2a1a, 0.8f)); Rebenta(Pe(), 8, 0.6f, 0.05f, 0.6f, PrimitiveType.Cube, C(0x3a0f14), C(0xff1a1a)); } break;
                case 68: Cai(0.9f, 0.9f, PrimitiveType.Cube, C(0x00c853), C(0xffd600), C(0x2962ff), C(0xff4081), C(0xffffff)); if (Random.value < 0.4f) Emitir(V(0, h * 0.55f, h * 0.15f) + Ao(h * 0.3f), Ao(h * 0.2f), h * 0.025f, Ouro, 0.3f, PrimitiveType.Cube); break;
                case 69: if (f >= 1) { float a = t * 2.5f + Random.value; float r = h * Random.Range(0.6f, 1.1f); Emitir(V(Mathf.Cos(a) * r, h * Random.Range(0.6f, 1.6f), -Mathf.Abs(Mathf.Sin(a)) * r - h * 0.2f), V(-Mathf.Sin(a), 0, Mathf.Cos(a)) * h * 1.2f, h * 0.08f, Random.value < 0.6f ? C(0xf2701b, 0.6f) : C(0x24508a, 0.6f), 1.2f); } break;
                case 70: for (int k = 0; k < 4; k++) if (Passou(k * 1.0f + 0.05f)) Rebenta(V(0, h * 0.85f, -h * 0.4f), 10, 0.9f, 0.04f, 0.5f, PrimitiveType.Sphere, C(0xff2d55), C(0x00d1ff), C(0xffe600)); break;
                case 71:
                case 72:
                {
                    Color a = id == 71 ? C(0xffd21f, 0.9f) : C(0x9effd6, 0.8f), b = id == 71 ? C(0xff6a00, 0.9f) : C(0x2bff9a, 0.8f), q = id == 71 ? C(0xe0100a, 0.9f) : C(0x0f8a6a, 0.8f);
                    if (f == 1) { boca = BocaLocal(out d); for (int k = 0; k < 3; k++) Jato(boca, d, 2.8f, Random.Range(0.07f, 0.12f), 0.45f, 0.25f, a, b, q); }
                    if (f == 2) Sobe(0.5f, 0.3f, 0.06f, id == 71 ? C(0x777777, 0.4f) : C(0x2bff9a, 0.4f));
                    break;
                }
                case 73: if (f == 0 && Random.value < 0.5f) { boca = BocaLocal(out d); Jato(boca, d, 0.8f, 0.03f, 0.4f, 0.15f, C(0xffffff, 0.6f)); } break;
                case 74: if (c > 1.3f && c < 2.1f) for (int k = 0; k < 3; k++) Emitir(Pe() + V(Random.Range(-0.4f, 1.5f) * h, h * Random.Range(0f, 0.6f), Random.Range(-0.4f, 0.4f) * h), V(0, h * 0.5f, 0) + Ao(h * 0.3f), h * Random.Range(0.15f, 0.3f), C(0x9aa0a6, 0.75f), 0.9f); break;
                case 75: if (f <= 1) Sobe(0.8f, 0.2f, 0.06f, C(0xffffff, 0.45f)); if (f == 0 && Random.value < 0.5f) Emitir(V(0, h * 0.5f, 0) + Ao(h * 0.3f), Ao(h * 0.6f), h * 0.02f, C(0xffcc40), 0.3f); break;
                case 76: Sobe(0.7f, 0.35f, 0.025f, Ouro, C(0xfff2a0)); if (Passou(2.85f)) Rebenta(V(0, h * 0.9f, 0), 14, 1f, 0.04f, 0.9f, PrimitiveType.Cube, Ouro, Branco); break;
                case 77: if (f == 1) { Color[] tinta = { C(0xff3fa4, 0.7f), C(0x00d1ff, 0.7f), C(0xffe600, 0.7f) }; Color cc = tinta[Mathf.FloorToInt(u * 3f) % 3]; for (int k = 0; k < 2; k++) Jato(MaoL(true) + V(0, 0, h * 0.1f), V(0, 0.1f, 1), 1.6f, 0.06f, 0.7f, 0.2f, cc); } break;
                case 78: if (Passou(3.25f)) { Anel(0.06f, C(0xd8c7a6, 0.7f)); Rebenta(V(0, h * 1.6f, h * 0.2f), 10, 0.6f, 0.03f, 1f, PrimitiveType.Cube, C(0xe8701e), Branco); } break;
                case 79:
                    if (f == 1 && Random.value < 0.8f) Jato(V(0, h * 0.8f, h * 0.2f), V(Random.Range(-1f, 1f), Random.Range(0.2f, 1f), Random.Range(0.3f, 1f)), 1.8f, 0.06f, 0.8f, 0.2f, C(0x15101e));
                    if (f == 2) Cai(0.9f, 0.8f, PrimitiveType.Cube, C(0xff7a12), C(0x8a2be2), C(0x2bd66a), C(0xff3b5c));
                    break;
                case 80: if (f == 0) Jato(Pe() + V(Random.Range(-0.4f, 0.4f) * h, h * 0.1f, -h * 0.4f), V(0, 0.6f, -1), 1.6f, 0.05f, 0.7f, 0.3f, C(0x5a3a1c, 0.9f), C(0x7a5230, 0.8f)); if (Passou(3.25f)) { Anel(0.08f, C(0x9b7a52, 0.7f)); } break;
                case 81: if (Passou(3.0f)) Rebenta(MaoL(true), 10, 0.6f, 0.04f, 1f, PrimitiveType.Capsule, C(0xe53935), Branco, C(0x2a8cff)); break;
                case 82: if (Random.value < 0.3f) Emitir(V(0, h * 0.6f, 0) + Ao(h * 0.6f), Vector3.zero, h * 0.03f, C(0xffe066), 0.3f, PrimitiveType.Cube); if (f == 2 && Random.value < 0.5f) Emitir(V(0, h * 0.95f, h * 0.15f) + Ao(h * 0.08f), Vector3.zero, h * 0.04f, Branco, 0.2f, PrimitiveType.Cube); break;
                case 83: if (Passou(1.8f)) { Anel(0.05f, C(0xcccccc, 0.7f)); } if (f == 0 && Random.value < 0.4f) Emitir(Pe() + V(Random.Range(-0.3f, 0.3f) * h, h * 0.02f, 0), V(0, h * 0.2f, -h * 0.6f), h * 0.04f, C(0xbbbbbb, 0.5f), 0.5f); break;
                case 84: if (Random.value < (f == 1 ? 0.8f : 0.35f)) Jato(V(0.05f * h, h * 0.55f, h * 0.3f), V(Random.Range(-1f, 1f), 1.2f, 0.3f), 0.6f, 0.04f, 1.2f, 0.15f, Confetis); if (f == 2) Cai(0.8f, 0.6f, PrimitiveType.Sphere, C(0xc8102e), C(0xe8262c)); break;
                case 85: if (f == 3) Cai(0.9f, 0.9f, PrimitiveType.Cube, Ouro, C(0x6b8e23), C(0xffe27a)); if (f == 2 && u > 0.4f && Random.value < 0.5f) Emitir(MaoL(true) + Ao(h * 0.06f), V(0, h * 0.3f, 0), h * 0.03f, Ouro, 0.4f, PrimitiveType.Cube); break;
                case 86:
                    Sobe(f >= 1 ? 0.95f : 0.5f, 0.3f, 0.1f, C(0x14051f, 0.75f), C(0x3a0f55, 0.7f), C(0x000000, 0.7f));
                    if (f == 2) Jato(MaoL(false), V(0, 0, 1), 1.8f, 0.09f, 0.7f, 0.25f, C(0x2a0a40, 0.7f), C(0x8a1f2a, 0.6f));
                    break;
                case 87:
                    if (f == 2) { Emitir(V(Random.Range(-0.8f, 0.8f) * h, 0, Random.Range(-0.5f, 0.2f) * h), V(0, h * 2f, 0), h * 0.06f, C(0x16c784), 1.1f, PrimitiveType.Cube); if (Random.value < 0.6f) Emitir(V(Random.Range(-0.8f, 0.8f) * h, 0, Random.Range(-0.5f, 0.2f) * h), V(0, h * 1.6f, 0), h * 0.06f, C(0xf7931a), 1.2f, PrimitiveType.Cylinder); }
                    if (f == 1 && Random.value < 0.4f) Jato(MaoL(false), Vector3.up, 0.5f, 0.03f, 0.5f, 0.3f, C(0x16c784));
                    break;
                case 88: if (Passou(2.25f)) Rebenta(V(0, h * 0.6f, h * 0.3f), 14, 1.2f, 0.04f, 1.2f, PrimitiveType.Cube, C(0xc8102e), C(0x1f8a3a), Ouro, Branco); if (f == 2) Cai(0.7f, 0.8f, PrimitiveType.Cube, C(0xc8102e), C(0x1f8a3a), Ouro); break;
                case 89: Cai(0.6f, 1f, PrimitiveType.Sphere, Neve); if (f == 0 && Random.value < 0.5f) Emitir(Pe() + V(0, h * 0.05f, h * 0.25f) + Ao(h * 0.1f), V(0, h * 0.3f, 0), h * 0.03f, Neve, 0.4f); break;
                case 90:
                    if (f == 1 && Random.value < 0.4f) Jato(V(Random.Range(-0.3f, 0.3f) * h, h * 0.9f, h * 0.15f), Vector3.up, 0.5f, 0.045f, 1f, 0.2f, C(0xff6fae), C(0xffb3d1));
                    if (f == 2 && Random.value < 0.6f) { float a = t * 3f + Random.value * 6f; Emitir(V(Mathf.Cos(a) * h * 0.6f, h * Random.Range(0.4f, 1.4f), Mathf.Sin(a) * h * 0.6f), V(-Mathf.Sin(a), 0.3f, Mathf.Cos(a)) * h * 0.8f, h * 0.06f, C(0xf7f1e1), 1f, PrimitiveType.Cube); }
                    break;
            }
        }

        // peças com animação própria (bola, prancha, gelo, raios, ossos, banda desenhada...)
        void Especiais(int f, float u, float c)
        {
            switch (id)
            {
                case 41:   // bola: toques entre os pés, remate para a frente
                    if (espRK == null) break;
                    if (f == 0) { float s = Mathf.Abs(Mathf.Sin(t * 9f)); espRK.localPosition = Pe() + V(Mathf.Sin(t * 4.5f) * 0.08f * h, h * (0.15f + 0.35f * s), h * 0.22f); }
                    else if (f == 1) { float k = Mathf.Clamp01((u - 0.45f) * 2f); espRK.localPosition = Pe() + V(0, h * (0.2f + 0.8f * k - 0.5f * k * k), h * (0.25f + 3.5f * k)); }
                    else espRK.localPosition = Pe() + V(0, -h * 3f, 0);
                    break;
                case 47:   // ossos espalhados só enquanto está desfeito
                    foreach (var o in pecasRK) o.gameObject.SetActive(f == 1 || f == 2);
                    break;
                case 53:   // estacas de gelo a crescer do chão
                    for (int k = 0; k < pecasRK.Count; k++) { float e = f == 2 ? Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(u * 3f - k * 0.08f)) : 0f; pecasRK[k].localScale = new Vector3(1f, Mathf.Max(0.001f, e), 1f); pecasRK[k].gameObject.SetActive(e > 0.01f); }
                    break;
                case 56: if (espRK != null) espRK.localRotation = Quaternion.Euler(0, 0, -t * 300f); break;
                case 67:
                    for (int k = 0; k < pecasRK.Count; k++) pecasRK[k].gameObject.SetActive(f >= 1 && Mathf.Repeat(t * 7f + k * 0.37f, 1f) < 0.35f);
                    break;
                case 70: if (espRK != null) { float k = Mathf.Clamp01(1.4f - u * 1.4f); float e = 0.75f + 0.45f * k * k; espRK.localScale = new Vector3(e, e, 1f); espRK.localRotation = Quaternion.Euler(0, 0, f * 30f + u * 10f); } break;
                case 73:
                    if (pecasRK.Count == 2) { bool a = Mathf.Repeat(t * 4f, 1f) < 0.5f; pecasRK[0].gameObject.SetActive(a); pecasRK[1].gameObject.SetActive(!a); }
                    break;
                case 74:   // shuriken: sai da mão na última fase e voa para a frente a rodar
                    if (espRK == null) break;
                    if (f == 3 && u > 0.35f) { float k = (u - 0.35f) / 0.65f; espRK.gameObject.SetActive(true); espRK.localPosition = V(0, h * 0.75f, h * (0.3f + 4f * k)); espRK.localRotation = Quaternion.Euler(90, t * 1200f, 0); }
                    else espRK.gameObject.SetActive(false);
                    break;
                case 78:   // bola de basquete: drible, na mão, cai pelo cesto imaginário
                    if (espRK == null) break;
                    if (f == 0) { float s = Mathf.Abs(Mathf.Sin(t * 6f)); Vector3 m = MaoL(true); espRK.localPosition = V(m.x, Mathf.Lerp(h * 0.07f, m.y - h * 0.07f, s), m.z + h * 0.05f); }
                    else if (f == 1 || f == 2) espRK.localPosition = MaoL(true) + V(0, h * 0.1f, h * 0.05f);
                    else espRK.localPosition = V(0, Mathf.Max(h * 0.07f, h * 1.6f - u * u * h * 4f), h * 0.3f);
                    break;
                case 83:   // kickflip: a prancha roda no salto
                    if (espRK != null) espRK.localRotation = Quaternion.Euler(f == 1 ? Mathf.SmoothStep(0f, 360f, u) : 0f, 0, 0);
                    break;
                case 89:   // bola de neve: feita no chão, na mão, atirada
                    if (espRK == null) break;
                    if (f == 0) { espRK.position = Mao(true); espRK.localScale = Vector3.one * Mathf.Lerp(0.3f, 1f, u); }
                    else if (f == 1 || (f == 2 && u < 0.45f)) { espRK.position = Mao(true); espRK.localScale = Vector3.one; }
                    else if (f == 2) { float k = (u - 0.45f) / 0.55f; espRK.localPosition = V(h * 0.2f, h * (1.3f + 0.6f * k - 1.2f * k * k), h * (0.4f + 4.5f * k)); if (k > 0.95f) Rebenta(espRK.localPosition, 6, 0.4f, 0.04f, 0.5f, PrimitiveType.Sphere, Neve); }
                    else espRK.localPosition = V(0, -h * 3f, 0);
                    break;
            }
        }
    }
}
