using UnityEngine;

namespace ITMJogo.Editor
{
    // Cenário da PIZZARIA ABANDONADA (interior): edifício, paredes com portais, mesas, palco com a banda
    // de robôs (originais ITM), máquinas arcade, cozinha, armazém, piscina de bolas, balões e luzes a piscar.
    static partial class ITMDecor
    {
        const int LayerChaoInterior = 9;

        static partial void ObjetoPizzariaParcial(Transform raiz, Juntador j, O o, ref bool feito)
        {
            feito = true;
            switch (o.t)
            {
                case "edificio": Edificio(raiz, j, o); break;
                case "parede": ParedeInterior(raiz, j, o, false); break;
                case "portal": ParedeInterior(raiz, j, o, true); break;
                case "suporte": Suporte(j, o); break;
                case "mesa": Mesa(j, o); break;
                case "palco": Palco(raiz, j, o); break;
                case "robo": Robo(raiz, o); break;
                case "balcao": Balcao(j, o); break;
                case "arcade": Arcade(raiz, j, o); break;
                case "premios": Premios(j, o); break;
                case "bancada": Bancada(raiz, j, o); break;
                case "forno": Forno(j, o); break;
                case "caixote": Caixote(raiz, j, o); break;
                case "piscina_bolas": PiscinaBolas(j, o); break;
                case "balao": Balao(raiz, o); break;
                case "cartaz": Cartaz(j, o); break;
                case "luz_teto": LuzTeto(raiz, j, o); break;
                default: feito = false; break;
            }
        }

        static Material Xadrez(float tx, float tz) { return Mat("ChaoXadrez_" + Mathf.RoundToInt(tx), new Color(0.8f, 0.78f, 0.74f), "xadrez", 0.35f, null, new Vector2(tx, tz)); }

        // ------------------------------------------------------------ edifício (chão, paredes exteriores, teto)
        static void Edificio(Transform raiz, Juntador j, O o)
        {
            var p = new Vector3(o.x, o.y, o.z);
            float hx = o.sx * 0.5f, hz = o.sz * 0.5f, h = o.sy;
            // chão de xadrez com colisor (camada "Ground", como o chão normal do jogo)
            var chao = Prim(PrimitiveType.Cube, raiz, "Chao", p + Vector3.down * 0.35f, Vector3.zero, new Vector3(o.sx + 2f, 0.5f, o.sz + 2f), Xadrez(o.sx / 4f, o.sz / 4f), true);
            chao.layer = LayerChaoInterior;
            UnityEditor.GameObjectUtility.SetStaticEditorFlags(chao, UnityEditor.StaticEditorFlags.BatchingStatic);
            var parede = Mat("ParedePizzaria", Color.white, "parede_pizzaria", 0.1f);
            var tabuas = Mat("Tabuas", Color.white, "tabuas", 0.1f);
            var teto = Mat("TetoPizzaria2", new Color(0.46f, 0.40f, 0.42f), "k5_painel", 0.05f, null, new Vector2(o.sx / 8f, o.sz / 8f));
            // paredes (caixas viradas para dentro: cada parede é uma caixa fina)
            System.Action<Vector3, Vector3> muro = (c, tam) =>
            {
                j.Add(CaixaUV(tam, 14f, tam.y, true), TRS(c, Quaternion.identity, Vector3.one), parede);
                Bloqueio(raiz, "ParedeExterior", c + Vector3.up * tam.y * 0.5f, Quaternion.identity, tam);
            };
            muro(p + new Vector3(0, 0, hz + 0.5f), new Vector3(o.sx + 2f, h, 1f));
            muro(p + new Vector3(0, 0, -hz - 0.5f), new Vector3(o.sx + 2f, h, 1f));
            muro(p + new Vector3(hx + 0.5f, 0, 0), new Vector3(1f, h, o.sz));
            muro(p + new Vector3(-hx - 0.5f, 0, 0), new Vector3(1f, h, o.sz));
            // janelas tapadas com tábuas (nas paredes compridas, por dentro)
            for (float x = -hx + 20f; x < hx - 10f; x += 40f)
            {
                j.Add(malhaCubo, TRS(p + new Vector3(x + 20f, 7f, hz - 0.05f), Quaternion.identity, new Vector3(6f, 2.6f, 0.15f)), tabuas);
                j.Add(malhaCubo, TRS(p + new Vector3(x + 20f, 7f, -hz + 0.05f), Quaternion.identity, new Vector3(6f, 2.6f, 0.15f)), tabuas);
            }
            // teto com vigas
            j.Add(malhaCubo, TRS(p + Vector3.up * (h + 0.25f), Quaternion.identity, new Vector3(o.sx + 2f, 0.5f, o.sz + 2f)), teto);
            var viga = Mat("VigaTeto", new Color(0.3f, 0.3f, 0.32f), null, 0.3f, null, null, false, 0.6f);
            for (float x = -hx + 10f; x < hx; x += 20f)
                j.Add(malhaCubo, TRS(p + new Vector3(x, h - 0.6f, 0), Quaternion.identity, new Vector3(0.6f, 1.2f, o.sz)), viga);
            // tubos e condutas no teto
            var conduta = Mat("Conduta", new Color(0.55f, 0.56f, 0.58f), null, 0.6f, null, null, false, 0.8f);
            foreach (float z in new[] { -hz * 0.5f, hz * 0.4f })
                j.Add(malhaCilindro, TRS(p + new Vector3(0, h - 2f, z), Quaternion.Euler(0, 0, 90), new Vector3(1.4f, hx, 1.4f)), conduta);
        }

        // 24/12: cada sala com o SEU chão ("piso:<textura>", por baixo da estrada) e as SUAS paredes ("forro:<textura>", 4 cm por dentro da parede). s.y do piso = metros por ladrilho
        static void PisoForro(Juntador j, O o)
        {
            string tex = o.t.Substring(o.t.IndexOf(':') + 1); bool piso = o.t[0] == 'p'; int c = o.cor & 0xFFFFFF; var cor = new Color(((c >> 16) & 255) / 255f, ((c >> 8) & 255) / 255f, (c & 255) / 255f);
            var m = Mat("Sala_" + tex + "_" + c.ToString("x6"), cor, tex, piso ? 0.32f : 0.14f); var p = new Vector3(o.x, o.y, o.z);
            if (piso) j.Add(CaixaUV(new Vector3(o.sx, 0.05f, o.sz), o.sy, o.sy, true), TRS(p + Vector3.down * 0.10f, Quaternion.identity, Vector3.one), m);
            else j.Add(CaixaUV(new Vector3(o.sx, o.sy, 0.06f), o.sz, o.sz, true), TRS(p, Yaw(o.yaw), Vector3.one), m);
        }

        static void ParedeInterior(Transform raiz, Juntador j, O o, bool portal)
        {
            var p = new Vector3(o.x, o.y, o.z); var r = Yaw(o.yaw);
            var parede = Mat("ParedePizzaria", Color.white, "parede_pizzaria", 0.1f);
            if (!portal)
            {
                j.Add(CaixaUV(new Vector3(o.sx, o.sy, o.sz), 14f, o.sy, true), TRS(p, r, Vector3.one), parede);
                Bloqueio(raiz, "ParedeInterior", p + Vector3.up * o.sy * 0.5f, r, new Vector3(o.sx, o.sy, o.sz));
                return;
            }
            // portal: vão de 8 m de altura (o resto da parede por cima) + moldura às riscas
            const float vao = 8.5f;
            if (o.sy > vao)
                j.Add(CaixaUV(new Vector3(o.sx, o.sy - vao, o.sz), 14f, o.sy - vao, true, true), TRS(p + Vector3.up * vao, r, Vector3.one), parede);
            var riscas = Mat("Riscas", Color.white, "chevron", 0.3f, new Color(0.12f, 0.1f, 0f), new Vector2(4f, 1f));
            j.Add(malhaCubo, TRS(p + r * new Vector3(0, vao + 0.4f, 0), r, new Vector3(o.sx, 0.8f, o.sz + 0.2f)), riscas);
            // o letreiro verde (um retângulo a flutuar) passou a ser o sinal de saída pendurado do kit (pi_saida, no JSON)
        }

        static void Suporte(Juntador j, O o)
        {
            // o topo fica ~0,8 m abaixo da estrada: nas subidas a caixa (plana) saía por cima do asfalto
            // e parecia um buraco de tijolo no meio da pista
            float sy = o.sy - 0.8f;
            if (sy < 0.3f) return;
            var p = new Vector3(o.x, o.y, o.z); var r = Yaw(o.yaw);
            var m = Mat("SuporteAndaime", new Color(0.62f, 0.3f, 0.22f), "tijolo", 0.1f);
            j.Add(CaixaUV(new Vector3(o.sx - 1.4f, sy, o.sz), 3f, 3f, false), TRS(p, r, Vector3.one), m);
        }

        static readonly Color[] CoresToalha = { new Color(0.8f, 0.15f, 0.15f), new Color(0.15f, 0.35f, 0.75f), new Color(0.15f, 0.55f, 0.25f), new Color(0.9f, 0.7f, 0.1f) };

        static void Mesa(Juntador j, O o)
        {
            var p = new Vector3(o.x, o.y, o.z); var r = Yaw(o.yaw);
            bool festa = o.cor == 99;
            var toalha = festa ? Mat("ToalhaFesta", new Color(0.95f, 0.45f, 0.75f), null, 0.2f) : Mat("Toalha_" + (o.cor % 4), CoresToalha[o.cor % 4], "xadrez", 0.15f, null, new Vector2(2, 2));
            var ferro = Mat("Metal", new Color(0.22f, 0.24f, 0.27f), null, 0.6f, null, null, false, 0.6f);
            var cadeira = Mat("CadeiraPlastico", new Color(0.85f, 0.25f, 0.2f), null, 0.3f);
            bool virada = rnd.NextDouble() < 0.25; // mesa caída (abandonada)
            if (virada)
            {
                j.Add(malhaCubo, TRS(p + r * new Vector3(0, 0.75f, 0), r * Quaternion.Euler(0, 0, 80), new Vector3(2.4f, 0.1f, 1.6f)), toalha);
            }
            else
            {
                j.Add(malhaCubo, TRS(p + Vector3.up * 0.8f, r, new Vector3(2.4f, 0.1f, 1.6f)), toalha);
                j.Add(malhaCilindro, TRS(p + Vector3.up * 0.4f, r, new Vector3(0.15f, 0.4f, 0.15f)), ferro);
                // caixa de pizza vazia em cima
                if (rnd.NextDouble() < 0.4)
                    j.Add(malhaCubo, TRS(p + r * new Vector3(R(-0.5f, 0.5f), 0.9f, 0), r * Yaw(R(0, 90)), new Vector3(0.7f, 0.08f, 0.7f)), Mat("CaixaPizza", new Color(0.82f, 0.68f, 0.48f), null, 0.1f));
            }
            for (int k = 0; k < 4; k++)
            {
                float a = k * 90f + R(-20, 20);
                var off = r * Yaw(a) * new Vector3(0, 0, 1.4f);
                bool caida = rnd.NextDouble() < 0.3;
                var rc = r * Yaw(a + 180) * (caida ? Quaternion.Euler(80, 0, 0) : Quaternion.identity);
                j.Add(malhaCubo, TRS(p + off + Vector3.up * (caida ? 0.25f : 0.45f), rc, new Vector3(0.5f, 0.06f, 0.5f)), cadeira);
                j.Add(malhaCubo, TRS(p + off + rc * new Vector3(0, caida ? 0.25f : 0.75f, -0.25f) + (caida ? Vector3.up * 0.25f : Vector3.zero), rc, new Vector3(0.5f, 0.6f, 0.06f)), cadeira);
            }
        }

        static void Palco(Transform raiz, Juntador j, O o)
        {
            var p = new Vector3(o.x, o.y, o.z); var r = Yaw(o.yaw);
            var madeira = Mat("PalcoMadeira", new Color(0.45f, 0.26f, 0.15f), null, 0.3f);
            var cortina = Mat("Cortina", new Color(0.45f, 0.06f, 0.12f), null, 0.15f);
            var estrela = Mat("EstrelaPalco", new Color(1f, 0.85f, 0.2f), null, 0.5f, new Color(1.2f, 1f, 0.2f));
            // o palco "olha" para +z local
            j.Add(CaixaUV(new Vector3(o.sx, o.sy, o.sz), 2f, 2f, true), TRS(p, r, Vector3.one), madeira);
            Bloqueio(raiz, "Palco", p + Vector3.up * o.sy * 0.5f, r, new Vector3(o.sx, o.sy, o.sz));
            // cortinas atrás e dos lados (rasgadas: faixas de alturas diferentes)
            for (float x = -o.sx * 0.5f; x < o.sx * 0.5f; x += 1.2f)
            {
                float hh = R(7f, 10f);
                j.Add(malhaCubo, TRS(p + r * new Vector3(x + 0.6f, o.sy + 10.5f - hh * 0.5f, -o.sz * 0.5f + 0.4f), r, new Vector3(1.15f, hh, 0.3f)), cortina);
            }
            j.Add(malhaCubo, TRS(p + r * new Vector3(0, o.sy + 11f, -o.sz * 0.5f + 0.5f), r, new Vector3(o.sx + 1f, 1.2f, 0.6f)), madeira);
            // estrelas e projetores
            for (int k = -2; k <= 2; k++)
                j.Add(malhaEsfera, TRS(p + r * new Vector3(k * 5f, o.sy + 9.2f, -o.sz * 0.5f + 0.8f), r, new Vector3(1.4f, 1.4f, 0.3f)), estrela);
            var g = Grupo(raiz, "LuzPalco", o.x, o.y, o.z, o.yaw);
            var lgo = new GameObject("Projetor");
            lgo.transform.SetParent(g, false);
            lgo.transform.localPosition = new Vector3(0, o.sy + 12f, o.sz * 0.5f + 6f);
            lgo.transform.localRotation = Quaternion.Euler(50, 180, 0);
            var l = lgo.AddComponent<Light>();
            l.type = LightType.Spot; l.spotAngle = 70f; l.range = 35f; l.intensity = 6f; l.color = new Color(1f, 0.55f, 0.75f);
            lgo.AddComponent<ITMPiscar>().intensidade = 6f;
        }

        // Robôs da banda (desenhos originais ITM): 0 = robô-pizza (guitarra), 1 = robô-chef (microfone), 2 = robô-caixa (bateria)
        static void Robo(Transform raiz, O o)
        {
            var g = Grupo(raiz, "Robo_" + o.cor, o.x, o.y, o.z, o.yaw);
            Color[] cores = { new Color(0.9f, 0.55f, 0.15f), new Color(0.85f, 0.85f, 0.88f), new Color(0.25f, 0.5f, 0.8f) };
            var corpo = Mat("Robo_" + o.cor, cores[o.cor % 3] * 0.8f, null, 0.5f, null, null, false, 0.6f);
            var metal = Mat("RoboMetal", new Color(0.35f, 0.36f, 0.38f), null, 0.6f, null, null, false, 0.8f);
            var olho = Mat("OlhoRobo", new Color(1f, 0.15f, 0.1f), null, 0.9f, new Color(3f, 0.3f, 0.2f));
            var preto = Mat("PretoRobo", new Color(0.05f, 0.05f, 0.06f), null, 0.4f);
            // pernas e tronco
            foreach (float l in new[] { -0.45f, 0.45f })
            {
                Prim(PrimitiveType.Cylinder, g, "Perna", new Vector3(l, 0.9f, 0), Vector3.zero, new Vector3(0.35f, 0.9f, 0.35f), metal);
                Prim(PrimitiveType.Cube, g, "Pe", new Vector3(l, 0.12f, 0.15f), Vector3.zero, new Vector3(0.5f, 0.25f, 0.8f), preto);
            }
            Prim(PrimitiveType.Cube, g, "Tronco", new Vector3(0, 2.6f, 0), Vector3.zero, new Vector3(1.6f, 1.8f, 1.0f), corpo);
            Prim(PrimitiveType.Cylinder, g, "Pescoco", new Vector3(0, 3.65f, 0), Vector3.zero, new Vector3(0.3f, 0.25f, 0.3f), metal);
            // cabeça
            var cab = Grupo(g, "Cabeca", 0, 4.4f, 0, R(-15, 15));
            cab.localRotation *= Quaternion.Euler(R(-8, 12), 0, R(-10, 10)); // ligeiramente torta (abandonado)
            if (o.cor % 3 == 0)
            {
                // cabeça de fatia de pizza (cunha)
                Prim(PrimitiveType.Cube, cab, "Fatia", new Vector3(0, 0.2f, 0), new Vector3(0, 0, 0), new Vector3(1.3f, 1.4f, 0.9f), Mat("Massa", new Color(0.95f, 0.75f, 0.35f), null, 0.3f));
                for (int k = 0; k < 3; k++)
                    Prim(PrimitiveType.Cylinder, cab, "Pepperoni", new Vector3(R(-0.4f, 0.4f), R(-0.2f, 0.6f), 0.46f), new Vector3(90, 0, 0), new Vector3(0.3f, 0.02f, 0.3f), Mat("Pepperoni", new Color(0.7f, 0.12f, 0.1f), null, 0.4f));
                Prim(PrimitiveType.Cube, cab, "Crosta", new Vector3(0, 0.95f, 0), Vector3.zero, new Vector3(1.45f, 0.3f, 1f), Mat("Crosta", new Color(0.75f, 0.48f, 0.2f), null, 0.2f));
            }
            else if (o.cor % 3 == 1)
            {
                Prim(PrimitiveType.Sphere, cab, "Cabeca", Vector3.zero, Vector3.zero, new Vector3(1.2f, 1.1f, 1.1f), corpo);
                Prim(PrimitiveType.Cylinder, cab, "Chapeu", new Vector3(0, 0.85f, 0), Vector3.zero, new Vector3(0.9f, 0.4f, 0.9f), Mat("ChapeuChef", Color.white, null, 0.2f));
                Prim(PrimitiveType.Sphere, cab, "ChapeuTopo", new Vector3(0, 1.35f, 0), Vector3.zero, new Vector3(1.2f, 0.6f, 1.2f), Mat("ChapeuChef", Color.white, null, 0.2f));
                Prim(PrimitiveType.Cube, cab, "Bigode", new Vector3(0, -0.2f, 0.55f), Vector3.zero, new Vector3(0.7f, 0.12f, 0.1f), preto);
            }
            else
            {
                Prim(PrimitiveType.Cube, cab, "Cabeca", Vector3.zero, Vector3.zero, new Vector3(1.2f, 1.0f, 1.0f), corpo);
                Prim(PrimitiveType.Cylinder, cab, "Antena", new Vector3(0, 0.75f, 0), Vector3.zero, new Vector3(0.06f, 0.3f, 0.06f), metal);
                Prim(PrimitiveType.Sphere, cab, "Bola", new Vector3(0, 1.1f, 0), Vector3.zero, Vector3.one * 0.22f, olho);
            }
            foreach (float l in new[] { -0.28f, 0.28f })
                Prim(PrimitiveType.Sphere, cab, "Olho", new Vector3(l, 0.1f, 0.52f), Vector3.zero, Vector3.one * 0.22f, olho);
            // braços (um caído)
            Prim(PrimitiveType.Cube, g, "BracoE", new Vector3(-1.05f, 2.4f, 0.2f), new Vector3(-20, 0, 10), new Vector3(0.3f, 1.6f, 0.3f), metal);
            Prim(PrimitiveType.Cube, g, "BracoD", new Vector3(1.05f, 2.2f, 0), new Vector3(0, 0, -4), new Vector3(0.3f, 1.6f, 0.3f), metal);
            // instrumento
            if (o.cor % 3 == 0)
                Prim(PrimitiveType.Cube, g, "Guitarra", new Vector3(0, 2.3f, 0.65f), new Vector3(0, 0, 35), new Vector3(0.5f, 1.8f, 0.12f), Mat("Guitarra", new Color(0.6f, 0.1f, 0.15f), null, 0.6f));
            else if (o.cor % 3 == 1)
                Prim(PrimitiveType.Cylinder, g, "Microfone", new Vector3(0, 1.8f, 1.2f), Vector3.zero, new Vector3(0.06f, 1.8f, 0.06f), metal);
            else
            {
                Prim(PrimitiveType.Cylinder, g, "Bombo", new Vector3(0, 0.8f, 1.3f), new Vector3(90, 0, 0), new Vector3(1.4f, 0.35f, 1.4f), Mat("Bombo", new Color(0.9f, 0.9f, 0.9f), null, 0.4f));
                foreach (float l in new[] { -1f, 1f })
                    Prim(PrimitiveType.Cylinder, g, "Prato", new Vector3(l, 2.2f, 1.2f), Vector3.zero, new Vector3(0.8f, 0.02f, 0.8f), Mat("Ouro", new Color(1f, 0.78f, 0.15f), null, 0.75f, new Color(0.35f, 0.25f, 0.02f), null, false, 0.8f));
            }
            // os olhos "seguem" o jogador (vira a cabeça devagar) — dá um arrepio
            cab.gameObject.AddComponent<ITMOlhar>();
        }

        static void Balcao(Juntador j, O o)
        {
            var p = new Vector3(o.x, o.y, o.z); var r = Yaw(o.yaw);
            j.Add(CaixaUV(new Vector3(o.sx, o.sy, o.sz), 2f, 2f, true), TRS(p, r, Vector3.one), Mat("BalcaoVermelho", new Color(0.6f, 0.12f, 0.12f), null, 0.4f));
            j.Add(malhaCubo, TRS(p + Vector3.up * (o.sy + 0.05f), r, new Vector3(o.sx + 0.3f, 0.1f, o.sz + 0.3f)), Mat("TampoInox", new Color(0.7f, 0.72f, 0.74f), null, 0.85f, null, null, false, 0.9f));
            // menu luminoso por cima
            j.Add(malhaCubo, TRS(p + r * new Vector3(0, 6.5f, -o.sz * 0.5f - 1f), r, new Vector3(o.sx * 0.8f, 2.5f, 0.3f)), Mat("MenuBalcao", Color.white, "cartaz0", 0.3f, new Color(0.6f, 0.6f, 0.6f)));
        }

        static void Arcade(Transform raiz, Juntador j, O o)
        {
            var p = new Vector3(o.x, o.y, o.z); var r = Yaw(o.yaw);
            Color[] cores = { new Color(0.15f, 0.15f, 0.5f), new Color(0.5f, 0.1f, 0.1f), new Color(0.1f, 0.35f, 0.15f), new Color(0.35f, 0.1f, 0.45f), new Color(0.1f, 0.1f, 0.12f), new Color(0.55f, 0.4f, 0.05f) };
            int c = o.cor % 6; float e = Mathf.Max(1f, o.sx); var E = Vector3.one * e;
            var caixa = Mat("Arcade_" + c, cores[c], null, 0.4f);
            var ecra = Mat("EcraArcade_" + c, Color.white, "arcade" + c, 0.9f, rnd.NextDouble() < 0.2 ? new Color(0.05f, 0.05f, 0.05f) : new Color(1.4f, 1.4f, 1.4f));
            // a máquina "olha" para +z local
            j.Add(CaixaUV(new Vector3(1.5f, 3.2f, 1.4f), 2, 2, true), TRS(p, r, E), caixa);
            j.Add(QuadUV(1.2f, 1.1f, 1, 1), TRS(p + r * (e * new Vector3(0, 1.85f, 0.72f)), r * Quaternion.Euler(-12, 0, 0), E), ecra);
            j.Add(malhaCubo, TRS(p + r * (e * new Vector3(0, 1.15f, 0.85f)), r * Quaternion.Euler(20, 0, 0), e * new Vector3(1.4f, 0.12f, 0.5f)), Mat("PainelArcade", new Color(0.1f, 0.1f, 0.1f), null, 0.3f));
            j.Add(malhaCubo, TRS(p + r * (e * new Vector3(0, 3.0f, 0.6f)), r, e * new Vector3(1.4f, 0.4f, 0.3f)), Mat("LetreiroArcade_" + c, cores[c] * 2.2f, null, 0.5f, cores[c] * 2.5f));
            Bloqueio(raiz, "Arcade", p + Vector3.up * 1.6f * e, r, e * new Vector3(1.5f, 3.2f, 1.4f));
        }

        static void Premios(Juntador j, O o)
        {
            var p = new Vector3(o.x, o.y, o.z); var r = Yaw(o.yaw);
            j.Add(CaixaUV(new Vector3(o.sx, o.sy, o.sz), 2, 2, true), TRS(p, r, Vector3.one), Mat("BalcaoVermelho", new Color(0.6f, 0.12f, 0.12f), null, 0.4f));
            // peluches (bolas coloridas) na prateleira
            for (int k = 0; k < 20; k++)
                j.Add(malhaEsfera, TRS(p + r * new Vector3(R(-o.sx * 0.45f, o.sx * 0.45f), o.sy + 0.5f + R(0, 1.5f), R(-0.8f, 0.8f)), Quaternion.identity, Vector3.one * R(0.6f, 1.1f)),
                    Mat("Peluche_" + (k % 5), CoresCasas[k % 5], null, 0.1f));
        }

        static void Bancada(Transform raiz, Juntador j, O o)
        {
            var p = new Vector3(o.x, o.y, o.z); var r = Yaw(o.yaw);
            var inox = Mat("TampoInox", new Color(0.7f, 0.72f, 0.74f), null, 0.85f, null, null, false, 0.9f);
            j.Add(CaixaUV(new Vector3(o.sx, 1.0f, o.sz), 2, 2, true), TRS(p, r, Vector3.one), inox);
            // tachos, pratos e massa espalhados
            for (float x = -o.sx * 0.5f + 1f; x < o.sx * 0.5f - 1f; x += R(2f, 4f))
                j.Add(malhaCilindro, TRS(p + r * new Vector3(x, 1.25f, R(-0.6f, 0.6f)), r, new Vector3(0.6f, 0.25f, 0.6f)), Mat("Tacho", new Color(0.5f, 0.5f, 0.52f), null, 0.8f, null, null, false, 0.9f));
            Bloqueio(raiz, "Bancada", p + Vector3.up * 0.5f, r, new Vector3(o.sx, 1f, o.sz));
        }

        static void Forno(Juntador j, O o)
        {
            var p = new Vector3(o.x, o.y, o.z); var r = Yaw(o.yaw);
            var tijolo = Mat("TijoloForno", Color.white, "tijolo", 0.1f);
            j.Add(malhaEsfera, TRS(p + Vector3.up * 1.2f, r, new Vector3(5.5f, 4.6f, 4.5f)), tijolo);
            j.Add(CaixaUV(new Vector3(5.6f, 1.2f, 4.6f), 2, 2, true), TRS(p, r, Vector3.one), tijolo);
            j.Add(malhaCubo, TRS(p + r * new Vector3(0, 2.1f, 2.1f), r, new Vector3(1.8f, 1.2f, 0.4f)), Mat("Brasas", new Color(1f, 0.35f, 0.05f), null, 0.4f, new Color(2.5f, 0.7f, 0.1f)));
            j.Add(malhaCilindro, TRS(p + Vector3.up * 5f, r, new Vector3(0.8f, 2f, 0.8f)), tijolo);
        }

        static void Caixote(Transform raiz, Juntador j, O o)
        {
            var p = new Vector3(o.x, o.y, o.z); var r = Yaw(o.yaw);
            var m = o.cor % 3 == 0 ? Mat("CaixaPizza", new Color(0.82f, 0.68f, 0.48f), null, 0.1f) : Mat("Caixote_" + (o.cor % 3), Color.white, "tabuas", 0.1f);
            j.Add(CaixaUV(new Vector3(o.sx, o.sy, o.sz), o.sx, o.sy, true), TRS(p, r, Vector3.one), m);
            if (rnd.NextDouble() < 0.4)
                j.Add(CaixaUV(new Vector3(o.sx * 0.7f, o.sy * 0.7f, o.sz * 0.7f), o.sx, o.sy, true), TRS(p + Vector3.up * o.sy, r * Yaw(R(-30, 30)), Vector3.one), m);
            Bloqueio(raiz, "Caixote", p + Vector3.up * o.sy * 0.5f, r, new Vector3(o.sx, o.sy, o.sz));
        }

        static void PiscinaBolas(Juntador j, O o)
        {
            var p = new Vector3(o.x, o.y, o.z); var r = Yaw(o.yaw);
            var rede = Mat("RedePiscina", new Color(0.95f, 0.3f, 0.6f), null, 0.3f);
            foreach (float s in new[] { -1f, 1f })
            {
                j.Add(malhaCubo, TRS(p + r * new Vector3(0, o.sy * 0.5f, s * o.sz * 0.5f), r, new Vector3(o.sx, o.sy, 0.3f)), rede);
                j.Add(malhaCubo, TRS(p + r * new Vector3(s * o.sx * 0.5f, o.sy * 0.5f, 0), r, new Vector3(0.3f, o.sy, o.sz)), rede);
            }
            Color[] cores = { new Color(1f, 0.2f, 0.2f), new Color(0.2f, 0.5f, 1f), new Color(1f, 0.85f, 0.1f), new Color(0.2f, 0.8f, 0.3f) };
            for (int k = 0; k < 260; k++)
                j.Add(malhaEsfera, TRS(p + r * new Vector3(R(-o.sx * 0.48f, o.sx * 0.48f), R(0.2f, o.sy - 0.1f), R(-o.sz * 0.48f, o.sz * 0.48f)), Quaternion.identity, Vector3.one * 0.6f),
                    Mat("Bola_" + (k % 4), cores[k % 4], null, 0.6f));
        }

        static void Balao(Transform raiz, O o)
        {
            var g = Grupo(raiz, "Balao", o.x, o.y, o.z, 0);
            Color[] cores = { new Color(1f, 0.25f, 0.3f), new Color(0.3f, 0.6f, 1f), new Color(1f, 0.85f, 0.2f), new Color(0.5f, 0.9f, 0.4f), new Color(0.9f, 0.4f, 1f) };
            Prim(PrimitiveType.Sphere, g, "Balao", Vector3.zero, Vector3.zero, new Vector3(1f, 1.25f, 1f), Mat("Balao_" + (o.cor % 5), cores[o.cor % 5], null, 0.85f));
            Prim(PrimitiveType.Cylinder, g, "Fio", new Vector3(0, -1.6f, 0), Vector3.zero, new Vector3(0.02f, 1f, 0.02f), Mat("Fio", Color.white, null, 0.1f));
            g.gameObject.AddComponent<ITMBalanco>().amplitude = 0.4f;
        }

        static void Cartaz(Juntador j, O o)
        {
            var p = new Vector3(o.x, o.y, o.z); var r = Yaw(o.yaw);
            j.Add(QuadUV(o.sx, o.sy, 1, 1), TRS(p, r * Quaternion.Euler(0, 0, R(-6, 6)), Vector3.one), Mat("Cartaz" + (o.cor % 3), Color.white, "cartaz" + (o.cor % 3), 0.2f, new Color(0.25f, 0.25f, 0.25f)));
        }

        static void LuzTeto(Transform raiz, Juntador j, O o)
        {
            var p = new Vector3(o.x, o.y, o.z);
            var metal = Mat("Metal", new Color(0.22f, 0.24f, 0.27f), null, 0.6f, null, null, false, 0.6f);
            var luz = Mat("LuzFluorescente", new Color(1f, 0.97f, 0.85f), null, 0.5f, new Color(2.6f, 2.5f, 2.1f));
            j.Add(malhaCubo, TRS(p, Quaternion.identity, new Vector3(3f, 0.25f, 0.8f)), metal);
            j.Add(malhaCubo, TRS(p + Vector3.down * 0.15f, Quaternion.identity, new Vector3(2.7f, 0.08f, 0.5f)), luz);
            j.Add(malhaCilindro, TRS(p + Vector3.up * 0.6f, Quaternion.identity, new Vector3(0.04f, 0.5f, 0.04f)), metal);
            var g = Grupo(raiz, "LuzTeto", o.x, o.y - 0.4f, o.z, 0);
            var l = g.gameObject.AddComponent<Light>();
            l.type = LightType.Point; l.range = 26f; l.intensity = 2.2f; l.color = new Color(1f, 0.92f, 0.78f);
            l.shadows = LightShadows.None;
            if (o.cor == 1) g.gameObject.AddComponent<ITMPiscar>().intensidade = 2.2f;
        }
    }
}
