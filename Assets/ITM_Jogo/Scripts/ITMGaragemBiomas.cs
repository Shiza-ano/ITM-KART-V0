using UnityEngine;

namespace ITMJogo
{
    // V2.1j · GARAGENS DOS BIOMAS: no modo história cada bioma tem a SUA garagem (o interior todo diferente); só o prato que
    // roda, o kart a subir do chão e o painel de melhorias são os mesmos. Mesmo espaço da oficina do free play:
    // parede do fundo em z -6,2, parede da direita (no ecrã) em x -6,2, chão em y 0; a câmara vê x -6..3 e y 0..4,5.
    public partial class ITMGaragemTeste
    {
        static Transform gt;   // pai das peças da garagem do bioma (só durante a montagem)
        // V2.1k: as garagens dos biomas estavam claríssimas (não pareciam um interior): as cores das peças ficam a 62 %
        const float Escurecer = 0.62f;
        static Color Esc(string cor) { var c = ITMUI.Hex(cor); return new Color(c.r * Escurecer, c.g * Escurecer, c.b * Escurecer, 1f); }
        static GameObject C(float x, float y, float z, float sx, float sy, float sz, string cor, float yaw = 0f)
        {
            var g = Forma(PrimitiveType.Cube, gt, new Vector3(x, y, z), new Vector3(sx, sy, sz), Esc(cor), 0.008f);
            if (yaw != 0f) g.transform.localRotation = Quaternion.Euler(0, yaw, 0);
            return g;
        }
        static GameObject F(PrimitiveType tp, float x, float y, float z, float sx, float sy, float sz, string cor) { return Forma(tp, gt, new Vector3(x, y, z), new Vector3(sx, sy, sz), Esc(cor), 0.008f); }
        static GameObject B(PrimitiveType tp, float x, float y, float z, float sx, float sy, float sz, string cor, float em = 1.5f) { return Brilho(gt, tp, new Vector3(x, y, z), new Vector3(sx, sy, sz), cor, em); }
        static void Lz(float x, float y, float z, string cor, float alcance, float forca)
        {
            var g = new GameObject("LuzGaragem"); g.transform.SetParent(gt, false); g.transform.localPosition = new Vector3(x, y, z);
            var l = g.AddComponent<Light>(); l.type = LightType.Point; l.range = alcance; l.intensity = forca * 0.75f; l.color = ITMUI.Hex(cor); l.shadows = LightShadows.None;
        }
        static void Rodar(GameObject g, float rx, float ry, float rz) { g.transform.localRotation = Quaternion.Euler(rx, ry, rz); }

        // chão, parede do fundo, parede da direita e o círculo à volta do prato (comum), nas cores do bioma
        static void Sala(string chao, string fundo, string lado, string circulo)
        {
            C(0, -0.06f, -2f, 30f, 0.12f, 26f, chao);
            C(0, 2.2f, -6.2f, 30f, 4.4f, 0.4f, fundo);
            C(-6.2f, 2.2f, -1f, 0.4f, 4.4f, 14f, lado);
            for (int k = 0; k < 40; k++)
            {
                float a = k * Mathf.PI * 2f / 40f;
                C(Mathf.Sin(a) * 2.25f, 0.008f, Mathf.Cos(a) * 2.25f, 0.3f, 0.01f, 0.07f, circulo, a * Mathf.Rad2Deg);
            }
            // foco por cima do prato (o kart fica sempre bem iluminado, como na oficina do free play)
            var fg = new GameObject("Foco Prato"); fg.transform.SetParent(gt, false); fg.transform.localPosition = new Vector3(0, 4.2f, 0.6f);
            fg.transform.localRotation = Quaternion.Euler(84f, 0, 0);
            var fl = fg.AddComponent<Light>(); fl.type = LightType.Spot; fl.spotAngle = 50f; fl.range = 8f; fl.intensity = 1.8f; fl.color = ITMUI.Hex("f2f4ff"); fl.shadows = LightShadows.None;
        }

        static void OficinaBioma(Transform t, int b)
        {
            gt = t;
            switch (b)
            {
                case 0: Porto(); break;
                case 1: Brasil(); break;
                case 2: Atlantico(); break;
                case 3: Riviera(); break;     // Cidade Maluca
                case 5: Faroeste(); break;    // Dino vs Magma (o Canyon)
                // Guerra no Espaço (4) e Espectro (6): a garagem escura, cada uma com a cor do seu capítulo
                default: Espectro(); break;
            }
            gt = null;
        }

        // ------------------------------------------------------------ PORTO: armazém da Ribeira com azulejos
        static void Porto()
        {
            Sala("6a6a70", "f2f2ee", "e9e4da", "2b6fd8");
            // calçada de granito (cubos) no chão
            for (int i = -7; i <= 4; i++) for (int j = -6; j <= 3; j++)
                if ((i + j) % 3 == 0) C(i * 0.8f, 0.004f, -2f + j * 0.8f, 0.7f, 0.01f, 0.7f, "7c7c84");
            // painel de azulejos azuis e brancos na parede do fundo (com moldura)
            for (int i = 0; i < 14; i++) for (int j = 0; j < 6; j++)
            {
                float x = -5.2f + i * 0.42f, y = 0.9f + j * 0.42f;
                C(x, y, -5.98f, 0.38f, 0.38f, 0.02f, (i + j) % 2 == 0 ? "2b5fc8" : "f6f6f2");
                if ((i + j) % 2 == 0) C(x, y, -5.965f, 0.16f, 0.16f, 0.01f, "9cc4ff", 45f);
            }
            C(-2.47f, 0.7f, -5.96f, 6.0f, 0.12f, 0.05f, "1f3f8a"); C(-2.47f, 3.42f, -5.96f, 6.0f, 0.12f, 0.05f, "1f3f8a");
            // janela em arco com a vista da Ponte Luís I ao pôr do sol
            C(1.6f, 2.4f, -5.97f, 2.2f, 2.2f, 0.04f, "5a3a24");
            B(PrimitiveType.Cube, 1.6f, 2.4f, -5.94f, 1.9f, 1.9f, 0.02f, "ff9a5a", 1.3f);
            for (int k = 0; k <= 12; k++)
            {
                float u = k / 12f, x = 0.75f + u * 1.7f, y = 2.0f + Mathf.Sin(u * Mathf.PI) * 0.75f;
                C(x, y, -5.92f, 0.16f, 0.06f, 0.02f, "2a2f45");
            }
            C(1.6f, 2.72f, -5.92f, 1.9f, 0.05f, 0.02f, "2a2f45");
            B(PrimitiveType.Sphere, 2.1f, 3.0f, -5.925f, 0.36f, 0.36f, 0.01f, "fff0a0", 1.6f);
            // portão de madeira do armazém (parede da direita) com ferragens
            C(-5.98f, 1.5f, -2.5f, 0.06f, 3.0f, 2.4f, "7a4a26");
            for (int k = 0; k < 6; k++) C(-5.93f, 0.3f + k * 0.5f, -2.5f, 0.02f, 0.05f, 2.3f, "4a2a14");
            for (int k = 0; k < 2; k++) F(PrimitiveType.Cylinder, -5.9f, 1.4f, -2.0f - k * 1.0f, 0.12f, 0.02f, 0.12f, "1b1c22");
            // pipas de vinho do Porto empilhadas e garrafas na prateleira
            foreach (var p in new[] { new Vector3(-3.6f, 0.45f, -5.2f), new Vector3(-2.7f, 0.45f, -5.2f), new Vector3(-3.15f, 1.25f, -5.2f) })
            {
                var pipa = F(PrimitiveType.Cylinder, p.x, p.y, p.z, 0.82f, 0.45f, 0.82f, "8a5030"); Rodar(pipa, 90f, 0, 0);
                foreach (float dz in new[] { -0.28f, 0.28f }) { var aro = F(PrimitiveType.Cylinder, p.x, p.y, p.z + dz, 0.86f, 0.03f, 0.86f, "2a2a30"); Rodar(aro, 90f, 0, 0); }
                C(p.x, p.y, p.z + 0.46f, 0.25f, 0.25f, 0.02f, "c8102e");
            }
            C(2.2f, 1.2f, -5.75f, 1.5f, 0.05f, 0.45f, "7a4a26");
            for (int k = 0; k < 6; k++)
            {
                F(PrimitiveType.Cylinder, 1.62f + k * 0.23f, 1.42f, -5.7f, 0.1f, 0.18f, 0.1f, k % 2 == 0 ? "3a0a1a" : "1f3a1f");
                F(PrimitiveType.Cylinder, 1.62f + k * 0.23f, 1.66f, -5.7f, 0.04f, 0.06f, 0.04f, "1b1c22");
            }
            // corda com roupa a secar (cores das casas da Ribeira) e candeeiro de ferro
            C(-1.4f, 3.85f, -5.6f, 6.4f, 0.02f, 0.02f, "e9e4da");
            string[] roupa = { "ffcf3f", "ff6a5c", "4fb3ff", "7ed36a", "ff9ad5", "ffa64d" };
            for (int k = 0; k < 6; k++) C(-4.2f + k * 1.05f, 3.55f, -5.6f, 0.55f, 0.6f - (k % 2) * 0.15f, 0.02f, roupa[k]);
            F(PrimitiveType.Cylinder, -1.0f, 2.9f, -5.6f, 0.05f, 0.3f, 0.05f, "1b1c22");
            B(PrimitiveType.Sphere, -1.0f, 2.5f, -5.55f, 0.32f, 0.38f, 0.32f, "ffd27a", 1.8f);
            Lz(-1.0f, 2.4f, -4.8f, "ffcf8a", 7f, 1.6f);
            Lz(1.6f, 2.4f, -5.0f, "ff9a6a", 5f, 1.0f);
            // barco rabelo pequeno pendurado (decoração) por cima do portão
            C(-5.6f, 3.5f, -2.5f, 0.3f, 0.18f, 1.8f, "8a4a24");
            C(-5.6f, 3.9f, -2.5f, 0.04f, 0.6f, 0.04f, "5a3a24"); C(-5.55f, 3.9f, -2.5f, 0.02f, 0.45f, 0.7f, "f2e6c8");
        }

        // ------------------------------------------------------------ ATLÂNTICO NORTE: cabana polar com aurora e lareira
        static void Atlantico()
        {
            Sala("dfe8f0", "6a4a32", "5a3e2a", "4fd0ff");
            // tábuas de madeira na parede do fundo + vigas
            for (int k = 0; k < 10; k++) C(0, 0.25f + k * 0.44f, -5.98f, 30f, 0.04f, 0.02f, "4a3020");
            foreach (float x in new[] { -5.0f, -2.0f, 1.0f }) C(x, 2.2f, -5.9f, 0.3f, 4.4f, 0.3f, "3e2818");
            C(0, 4.1f, -5.6f, 30f, 0.3f, 0.6f, "3e2818");
            // neve acumulada no chão e nos cantos
            foreach (var n in new[] { new Vector4(-4.8f, -4.6f, 2.4f, 0.5f), new Vector4(2.4f, -5.0f, 1.8f, 0.4f), new Vector4(-5.4f, -1.0f, 1.4f, 0.35f), new Vector4(3.0f, -2.6f, 1.2f, 0.3f) })
                F(PrimitiveType.Sphere, n.x, 0, n.y, n.z, n.w, n.z * 0.8f, "ffffff");
            // janela grande com a aurora boreal e estrelas
            C(-3.4f, 2.5f, -5.95f, 2.6f, 1.8f, 0.05f, "3e2818");
            B(PrimitiveType.Cube, -3.4f, 2.5f, -5.92f, 2.3f, 1.5f, 0.02f, "0d1b4a", 1.0f);
            for (int k = 0; k < 3; k++)
            {
                var a = B(PrimitiveType.Cube, -3.4f, 2.6f + k * 0.18f, -5.905f, 2.2f, 0.12f, 0.01f, k == 0 ? "5affc8" : k == 1 ? "7ae0ff" : "b28bff", 2.2f);
                Rodar(a, 0, 0, -8f + k * 6f);
            }
            for (int k = 0; k < 8; k++) B(PrimitiveType.Sphere, -4.4f + k * 0.28f, 2.0f + (k * 37 % 5) * 0.1f, -5.9f, 0.04f, 0.04f, 0.01f, "ffffff", 2f);
            C(-3.4f, 2.5f, -5.9f, 0.05f, 1.5f, 0.02f, "3e2818"); C(-3.4f, 2.5f, -5.9f, 2.3f, 0.05f, 0.02f, "3e2818");
            C(-3.4f, 1.55f, -5.8f, 2.7f, 0.12f, 0.3f, "ffffff");   // neve no parapeito
            // sincelos pendurados na viga
            for (int k = 0; k < 14; k++)
            {
                var s = F(PrimitiveType.Cylinder, -5.6f + k * 0.62f, 3.82f, -5.35f, 0.1f, 0.18f + (k % 3) * 0.08f, 0.1f, "bfefff");
            }
            // lareira de pedra com fogo (luz laranja)
            C(1.6f, 0.9f, -5.75f, 1.8f, 1.8f, 0.5f, "8a8a94");
            C(1.6f, 0.6f, -5.5f, 1.0f, 0.9f, 0.1f, "1b1c22");
            for (int k = 0; k < 4; k++) B(PrimitiveType.Sphere, 1.4f + k * 0.13f, 0.4f + (k % 2) * 0.15f, -5.45f, 0.22f, 0.4f, 0.1f, k % 2 == 0 ? "ff7a1f" : "ffe14a", 2.4f);
            C(1.6f, 1.85f, -5.6f, 2.0f, 0.12f, 0.7f, "5a3e2a");
            Lz(1.6f, 0.8f, -4.9f, "ff8a3a", 6f, 2.2f);
            // esquis e trenó encostados, pinheiro com luzes
            for (int k = 0; k < 2; k++) { var e = C(-5.9f, 1.5f, -4.6f + k * 0.3f, 0.04f, 2.4f, 0.12f, k == 0 ? "d81e2e" : "2b6fd8"); Rodar(e, 8f, 0, 0); }
            C(3.0f, 0.15f, -4.4f, 0.9f, 0.08f, 1.6f, "d81e2e"); C(3.0f, 0.4f, -4.4f, 0.9f, 0.4f, 1.2f, "a8141e");
            F(PrimitiveType.Cylinder, -0.6f, 0.2f, -5.2f, 0.18f, 0.2f, 0.18f, "5a3a24");
            for (int k = 0; k < 3; k++) F(PrimitiveType.Cylinder, -0.6f, 0.7f + k * 0.5f, -5.2f, 1.2f - k * 0.35f, 0.35f, 1.2f - k * 0.35f, "2f8a5a");
            for (int k = 0; k < 9; k++) B(PrimitiveType.Sphere, -0.6f + Mathf.Sin(k * 1.7f) * (0.5f - k * 0.04f), 0.6f + k * 0.17f, -5.2f + Mathf.Cos(k * 1.7f) * (0.5f - k * 0.04f), 0.08f, 0.08f, 0.08f, k % 2 == 0 ? "ffd21f" : "ff3a3a", 2f);
            B(PrimitiveType.Sphere, -0.6f, 2.2f, -5.2f, 0.16f, 0.16f, 0.16f, "ffd21f", 2.5f);
            Lz(-3.4f, 2.6f, -5.2f, "8fffe0", 5f, 1.0f);
        }

        // ------------------------------------------------------------ BRASIL: barracão de praia colorido
        static void Brasil()
        {
            Sala("e8c87a", "ffd21f", "2fae4a", "2b4fd8");
            // tábuas de bambu na parede do fundo pintadas às riscas
            string[] cores = { "ffd21f", "2fae4a", "2b9bff", "ff6a3a" };
            for (int k = 0; k < 16; k++) C(-6f + k * 0.6f, 2.2f, -5.97f, 0.56f, 4.4f, 0.03f, cores[k % 4]);
            for (int k = 0; k < 3; k++) C(-1.5f, 0.9f + k * 1.3f, -5.93f, 9.6f, 0.06f, 0.06f, "a8743a");
            // bandeirinhas de festa (verde/amarelo/azul) penduradas
            for (int fio = 0; fio < 2; fio++)
                for (int k = 0; k < 18; k++)
                {
                    float x = -5.6f + k * 0.5f, y = 3.9f - fio * 0.5f - Mathf.Sin(k / 17f * Mathf.PI) * 0.35f;
                    var bd = C(x, y, -5.4f + fio * 0.6f, 0.26f, 0.26f, 0.01f, cores[(k + fio) % 3]);
                    Rodar(bd, 0, 0, 45f);
                }
            // pranchas de surf encostadas à parede
            string[] pr = { "ff4fa0", "2bd8c8", "ffd21f" };
            for (int k = 0; k < 3; k++)
            {
                var p = F(PrimitiveType.Sphere, -4.6f + k * 0.55f, 1.25f, -5.6f, 0.45f, 1.25f, 0.08f, pr[k]); Rodar(p, 0, 0, -6f + k * 4f);
                var r = F(PrimitiveType.Sphere, -4.6f + k * 0.55f, 1.25f, -5.55f, 0.1f, 1.1f, 0.02f, "ffffff"); Rodar(r, 0, 0, -6f + k * 4f);
            }
            // coqueiro de canto, rede de descanso, bola e baliza pequena
            for (int k = 0; k < 6; k++) F(PrimitiveType.Cylinder, 2.6f + k * 0.04f, 0.3f + k * 0.55f, -5.3f, 0.22f, 0.3f, 0.22f, "a8743a");
            for (int k = 0; k < 6; k++)
            {
                var fo = F(PrimitiveType.Sphere, 2.8f + Mathf.Cos(k * 1.05f) * 0.7f, 3.6f, -5.3f + Mathf.Sin(k * 1.05f) * 0.4f, 1.0f, 0.06f, 0.3f, "3ac24a");
                Rodar(fo, 0, k * 60f, -20f);
            }
            var rede = F(PrimitiveType.Sphere, -2.4f, 1.3f, -5.4f, 2.0f, 0.35f, 0.5f, "ff6a3a");
            C(-3.45f, 2.0f, -5.4f, 0.03f, 1.4f, 0.03f, "a8743a"); C(-1.35f, 2.0f, -5.4f, 0.03f, 1.4f, 0.03f, "a8743a");
            F(PrimitiveType.Sphere, 1.0f, 0.18f, -3.8f, 0.36f, 0.36f, 0.36f, "ffffff");
            C(-5.9f, 0.7f, -3.0f, 0.04f, 1.4f, 2.0f, "ffffff"); C(-5.7f, 0.7f, -3.0f, 0.4f, 0.04f, 2.0f, "ffffff");
            // cordão de lâmpadas coloridas
            string[] lamp = { "ffd21f", "ff3a3a", "3aff7a", "3aa0ff" };
            for (int k = 0; k < 16; k++) B(PrimitiveType.Sphere, -5.6f + k * 0.55f, 3.35f - Mathf.Sin(k / 15f * Mathf.PI) * 0.3f, -5.0f, 0.1f, 0.13f, 0.1f, lamp[k % 4], 2.2f);
            // areia espalhada no chão
            foreach (var a in new[] { new Vector3(-3.5f, -4.0f, 1.6f), new Vector3(2.4f, -3.6f, 1.2f), new Vector3(-1.2f, -5.0f, 1.0f) })
                F(PrimitiveType.Sphere, a.x, 0, a.y, a.z, 0.12f, a.z * 0.7f, "f6dc90");
            Lz(-1f, 3.2f, -4.6f, "ffe0a0", 8f, 1.4f);
            Lz(2.6f, 2.0f, -4.6f, "a0ffc0", 4f, 0.8f);
        }

        // ------------------------------------------------------------ FAROESTE: estábulo / saloon
        static void Faroeste()
        {
            Sala("a8743a", "8a5030", "7a4426", "ffd21f");
            for (int k = 0; k < 22; k++) C(-6f + k * 0.42f, 2.2f, -5.97f, 0.38f, 4.4f, 0.03f, k % 2 == 0 ? "8a5030" : "7a4628");
            for (int k = 0; k < 12; k++) C(k * 0.8f - 5.6f, 0.004f, -2f, 0.04f, 0.01f, 26f, "8a5a2a");   // tábuas do chão
            // portas de saloon (vaivém) na parede da direita
            for (int k = 0; k < 2; k++)
            {
                C(-5.95f, 1.3f, -2.9f + k * 0.85f, 0.05f, 1.0f, 0.8f, "c8823a");
                for (int r = 0; r < 4; r++) C(-5.92f, 0.95f + r * 0.22f, -2.9f + k * 0.85f, 0.02f, 0.05f, 0.7f, "8a5030");
            }
            // fardos de palha, barris, cato num vaso e roda de carroça na parede
            foreach (var f in new[] { new Vector3(-4.2f, 0.3f, -5.2f), new Vector3(-3.3f, 0.3f, -5.3f), new Vector3(-3.75f, 0.85f, -5.25f) })
            {
                C(f.x, f.y, f.z, 0.85f, 0.55f, 0.6f, "e8c46a");
                C(f.x, f.y, f.z, 0.87f, 0.04f, 0.62f, "a8743a");
            }
            foreach (float x in new[] { 2.4f, 3.0f })
            {
                F(PrimitiveType.Cylinder, x, 0.45f, -5.3f, 0.6f, 0.45f, 0.6f, "7a4426");
                F(PrimitiveType.Cylinder, x, 0.7f, -5.3f, 0.62f, 0.03f, 0.62f, "2a2a30"); F(PrimitiveType.Cylinder, x, 0.2f, -5.3f, 0.62f, 0.03f, 0.62f, "2a2a30");
            }
            F(PrimitiveType.Cylinder, 1.1f, 0.2f, -5.4f, 0.4f, 0.2f, 0.4f, "c8552c");
            F(PrimitiveType.Capsule, 1.1f, 0.75f, -5.4f, 0.22f, 0.45f, 0.22f, "3aa04a");
            var br = F(PrimitiveType.Capsule, 1.28f, 0.8f, -5.4f, 0.12f, 0.2f, 0.12f, "3aa04a"); Rodar(br, 0, 0, -50f);
            var roda = F(PrimitiveType.Cylinder, -1.2f, 2.4f, -5.9f, 1.3f, 0.04f, 1.3f, "5a3a24"); Rodar(roda, 90f, 0, 0);
            for (int k = 0; k < 6; k++) { var raio = C(-1.2f, 2.4f, -5.86f, 0.06f, 1.2f, 0.02f, "a8743a"); Rodar(raio, 0, 0, k * 30f); }
            // cartazes de PROCURADO, ferraduras e chapéu de cowboy pendurado
            foreach (var cz in new[] { new Vector3(0.6f, 2.6f, 0), new Vector3(1.4f, 2.5f, 1) })
            {
                C(cz.x, cz.y, -5.95f, 0.6f, 0.8f, 0.01f, "f0dca0");
                C(cz.x, cz.y + 0.05f, -5.94f, 0.36f, 0.36f, 0.01f, "8a6a4a");
                C(cz.x, cz.y + 0.3f, -5.94f, 0.48f, 0.08f, 0.01f, "3a2010");
            }
            for (int k = 0; k < 3; k++) { var fe = F(PrimitiveType.Cylinder, -4.4f + k * 0.5f, 3.2f, -5.92f, 0.3f, 0.02f, 0.3f, "9aa0aa"); Rodar(fe, 90f, 0, 0); }
            F(PrimitiveType.Cylinder, 2.7f, 3.0f, -5.85f, 0.7f, 0.02f, 0.7f, "4a2a14"); F(PrimitiveType.Cylinder, 2.7f, 3.15f, -5.85f, 0.38f, 0.16f, 0.38f, "4a2a14");
            // lanternas a petróleo com luz quente e um laço enrolado
            foreach (float x in new[] { -2.6f, 2.0f })
            {
                C(x, 3.0f, -5.7f, 0.04f, 0.4f, 0.04f, "1b1c22");
                B(PrimitiveType.Cylinder, x, 2.7f, -5.7f, 0.2f, 0.16f, 0.2f, "ffb040", 2.2f);
                Lz(x, 2.6f, -5.2f, "ffb060", 6f, 1.5f);
            }
            var laco = F(PrimitiveType.Cylinder, -5.9f, 2.4f, -4.4f, 0.6f, 0.02f, 0.6f, "c9a46a"); Rodar(laco, 0, 0, 90f);
            // estrela de xerife grande na parede
            for (int k = 0; k < 3; k++) { var es = C(-2.6f, 1.6f, -5.94f, 0.5f, 0.12f, 0.02f, "ffc93c"); Rodar(es, 0, 0, k * 60f); }
            F(PrimitiveType.Cylinder, -2.6f, 1.6f, -5.93f, 0.2f, 0.01f, 0.2f, "e8a020").transform.localRotation = Quaternion.Euler(90f, 0, 0);
        }

        // ------------------------------------------------------------ RIVIERA DO FUTURO: showroom de néon com vista da cidade
        static void Riviera()
        {
            Sala("e8ecf2", "1a1440", "221a50", "ff4fa0");
            // chão branco brilhante com linhas de néon
            for (int k = -5; k <= 5; k++) B(PrimitiveType.Cube, k * 1.2f, 0.004f, -2f, 0.03f, 0.005f, 26f, k % 2 == 0 ? "40e0ff" : "ff4fa0", 1.6f);
            // parede de vidro com a cidade à noite (prédios com janelas a brilhar)
            B(PrimitiveType.Cube, -1.2f, 2.3f, -5.96f, 9.6f, 3.6f, 0.02f, "2a1a6a", 0.9f);
            for (int k = 0; k < 14; k++)
            {
                float x = -5.6f + k * 0.68f, h = 0.8f + (k * 53 % 7) * 0.3f;
                C(x, 0.5f + h / 2f, -5.93f, 0.55f, h, 0.02f, "120c30");
                for (int j = 0; j < (int)(h / 0.25f); j++) B(PrimitiveType.Cube, x, 0.65f + j * 0.25f, -5.915f, 0.38f, 0.05f, 0.005f, (k + j) % 3 == 0 ? "ff7ad0" : "7affff", 2f);
            }
            B(PrimitiveType.Sphere, 1.8f, 3.6f, -5.92f, 0.5f, 0.5f, 0.01f, "ffd0f0", 1.6f);
            for (int k = 0; k < 6; k++) C(-5.2f + k * 1.6f, 2.3f, -5.9f, 0.08f, 3.6f, 0.06f, "d8dde5");   // caixilhos
            // colunas brancas com aros de luz, braço robótico e ecrãs holográficos
            foreach (float x in new[] { -4.4f, 2.6f })
            {
                F(PrimitiveType.Cylinder, x, 2.2f, -4.6f, 0.4f, 2.2f, 0.4f, "f4f6f8");
                for (int k = 0; k < 3; k++) B(PrimitiveType.Cylinder, x, 0.8f + k * 1.2f, -4.6f, 0.44f, 0.03f, 0.44f, "40e0ff", 2f);
            }
            F(PrimitiveType.Cylinder, -2.8f, 0.2f, -4.4f, 0.6f, 0.2f, 0.6f, "2b2e36");
            var b1 = C(-2.8f, 1.0f, -4.4f, 0.22f, 1.4f, 0.22f, "f4f6f8"); Rodar(b1, 0, 0, 18f);
            var b2 = C(-2.45f, 1.9f, -4.4f, 0.18f, 1.0f, 0.18f, "f4f6f8"); Rodar(b2, 0, 0, -50f);
            B(PrimitiveType.Sphere, -2.05f, 2.2f, -4.4f, 0.16f, 0.16f, 0.16f, "ff4fa0", 2.5f);
            foreach (var h in new[] { new Vector3(-5.9f, 2.0f, -3.4f), new Vector3(-5.9f, 2.2f, -1.6f) })
            {
                var ec = B(PrimitiveType.Cube, h.x, h.y, h.z, 0.02f, 1.0f, 1.4f, "40e0ff", 1.3f);
                for (int k = 0; k < 4; k++) B(PrimitiveType.Cube, h.x + 0.01f, h.y + 0.3f - k * 0.18f, h.z, 0.01f, 0.05f, 1.1f - k * 0.2f, "ffffff", 2.2f);
            }
            // anel de néon por cima do prato
            for (int k = 0; k < 32; k++)
            {
                float a = k * Mathf.PI * 2f / 32f;
                var g = B(PrimitiveType.Cube, Mathf.Sin(a) * 2.0f, 3.5f, Mathf.Cos(a) * 2.0f, 0.4f, 0.05f, 0.1f, k % 2 == 0 ? "ff4fa0" : "40e0ff", 2f);
                Rodar(g, 0, a * Mathf.Rad2Deg, 0);
            }
            Lz(0, 3.0f, -1.0f, "c080ff", 9f, 1.6f);
            Lz(-1.2f, 2.0f, -5.2f, "40e0ff", 6f, 1.2f);
        }

        // ------------------------------------------------------------ REINO DO ESPECTRO: cripta assombrada (com piada)
        static void Espectro()
        {
            Sala("2a2238", "3a2a4a", "302240", "b040ff");
            // pedras da parede (tijolos irregulares)
            for (int j = 0; j < 9; j++) for (int i = 0; i < 14; i++)
            {
                float x = -6f + i * 0.72f + (j % 2) * 0.36f, y = 0.25f + j * 0.48f;
                C(x, y, -5.97f, 0.66f, 0.42f, 0.04f, (i * 7 + j * 3) % 4 == 0 ? "4a3a5a" : "433352");
            }
            // janelas góticas com a lua e morcegos
            foreach (float x in new[] { -3.8f, 1.4f })
            {
                C(x, 2.4f, -5.93f, 1.2f, 2.0f, 0.04f, "1b1428");
                B(PrimitiveType.Cube, x, 2.3f, -5.9f, 0.9f, 1.6f, 0.01f, "2a1060", 1.0f);
                B(PrimitiveType.Sphere, x + 0.15f, 2.6f, -5.89f, 0.45f, 0.45f, 0.01f, "f4f0d0", 1.8f);
                var topo = C(x, 3.2f, -5.92f, 0.7f, 0.7f, 0.04f, "1b1428"); Rodar(topo, 0, 0, 45f);
                C(x, 2.3f, -5.88f, 0.05f, 1.6f, 0.02f, "1b1428"); C(x, 2.2f, -5.88f, 0.9f, 0.05f, 0.02f, "1b1428");
                for (int k = 0; k < 2; k++) { var m = F(PrimitiveType.Sphere, x - 0.2f + k * 0.35f, 2.0f + k * 0.3f, -5.88f, 0.22f, 0.06f, 0.01f, "0a0612"); }
            }
            // velas a pingar num candelabro, teias, abóboras e um caldeirão verde
            for (int k = 0; k < 5; k++)
            {
                float x = -1.8f + k * 0.28f, h = 0.3f + (k % 3) * 0.12f;
                F(PrimitiveType.Cylinder, x, 1.2f + h / 2f, -5.6f, 0.1f, h / 2f, 0.1f, "f4f0e0");
                B(PrimitiveType.Sphere, x, 1.25f + h, -5.6f, 0.06f, 0.1f, 0.06f, "ffb040", 2.6f);
            }
            C(-1.24f, 1.15f, -5.6f, 1.5f, 0.06f, 0.3f, "6a5a7a");
            Lz(-1.2f, 1.8f, -5.0f, "ffa050", 5f, 1.4f);
            for (int k = 0; k < 6; k++) { var tl = C(-5.6f + k * 0.12f, 3.7f - k * 0.12f, -5.9f, 1.0f - k * 0.12f, 0.01f, 0.01f, "d8d0e8"); Rodar(tl, 0, 0, -40f); }
            for (int k = 0; k < 5; k++) { var tl = C(-5.6f, 3.7f, -5.9f, 1.2f, 0.01f, 0.01f, "d8d0e8"); Rodar(tl, 0, 0, -10f - k * 18f); }
            foreach (var a in new[] { new Vector4(-4.6f, -4.8f, 0.7f, 0), new Vector4(-4.0f, -5.2f, 0.5f, 1), new Vector4(2.6f, -4.8f, 0.6f, 0) })
            {
                for (int k = -1; k <= 1; k++) F(PrimitiveType.Sphere, a.x + k * a.z * 0.3f, a.z * 0.45f, a.y, a.z * 0.5f, a.z * 0.85f, a.z * 0.7f, "ff7a1a");
                B(PrimitiveType.Cube, a.x, a.z * 0.5f, a.y + a.z * 0.36f, a.z * 0.5f, a.z * 0.12f, 0.02f, "ffd21f", 2.2f);
                F(PrimitiveType.Cylinder, a.x, a.z * 0.95f, a.y, 0.06f, 0.1f, 0.06f, "3aa04a");
            }
            F(PrimitiveType.Cylinder, 0.6f, 0.35f, -4.9f, 0.9f, 0.35f, 0.9f, "1b1c22");
            B(PrimitiveType.Cylinder, 0.6f, 0.71f, -4.9f, 0.8f, 0.02f, 0.8f, "6aff4a", 2f);
            for (int k = 0; k < 4; k++) B(PrimitiveType.Sphere, 0.5f + Mathf.Sin(k * 2f) * 0.2f, 0.85f + k * 0.18f, -4.9f + Mathf.Cos(k * 2f) * 0.2f, 0.12f, 0.12f, 0.12f, "8aff6a", 2f);
            Lz(0.6f, 1.2f, -4.6f, "6aff4a", 4f, 1.2f);
            // fantasminha simpático a espreitar e correntes penduradas
            F(PrimitiveType.Capsule, -5.6f, 2.0f, -3.2f, 0.5f, 0.6f, 0.4f, "f4f6ff");
            F(PrimitiveType.Sphere, -5.38f, 2.15f, -3.32f, 0.08f, 0.1f, 0.05f, "1b1c22"); F(PrimitiveType.Sphere, -5.38f, 2.15f, -3.08f, 0.08f, 0.1f, 0.05f, "1b1c22");
            for (int k = 0; k < 8; k++) { var el = F(PrimitiveType.Cylinder, 2.9f, 3.9f - k * 0.18f, -5.5f, 0.12f, 0.02f, 0.12f, "6a6a74"); Rodar(el, k % 2 == 0 ? 90f : 0f, 0, k % 2 == 0 ? 0 : 90f); }
            Lz(0, 3.2f, -2f, "a060ff", 9f, 1.2f);
        }
    }
}
