using System.Collections.Generic;
using UnityEngine;

namespace ITMJogo
{
    // V2 GARAGEM COM VIDA: a oficina deixou de ser um cenário parado. Peças novas (feitas com formas simples, sem luzes a mais):
    //  - bandeira axadrezada na parede (V2.1: o ecrã com o nome dos mapas saiu);
    //  - 3 POSTERS de corridas (fotos dos mapas) com moldura na parede da direita e uma prateleira de TAÇAS de ouro;
    //  - FAÍSCAS de soldadura na bancada de vez em quando (com o clarão azul do maçarico);
    //  - máquina de equilibrar rodas com um PNEU A RODAR; pirilampo laranja a girar ao pé das escadas;
    //  - poeira a flutuar no foco do prato; um dos candeeiros a tremeluzir de vez em quando;
    //  - placa néon (sem texto) que pisca, cones, mangueira de ar enrolada, macaco hidráulico e uma lata de óleo.
    public class ITMGaragemVida : MonoBehaviour
    {
        Texture2D[] fotos;
        Transform pneu, pirilampo;
        ParticleSystem faiscas; Light clarao; float faiscaT = 2f;
        Light candeeiro; float tremeT;
        Renderer neon; Material neonLigado, neonDesligado; float neonT;
        static Material matPart;

        public static void Montar(Transform t, Light candeeiroTremido)
        {
            var v = t.gameObject.AddComponent<ITMGaragemVida>();
            v.candeeiro = candeeiroTremido;
            v.Construir(t);
        }

        static GameObject Caixa(Transform t, PrimitiveType p, Vector3 pos, Vector3 esc, string cor, float emis = 0f, float contorno = 0.008f, Vector3? rot = null)
        {
            var g = GameObject.CreatePrimitive(p);
            var c = g.GetComponent<Collider>(); if (c != null) Destroy(c);
            g.transform.SetParent(t, false); g.transform.localPosition = pos; g.transform.localScale = esc;
            if (rot.HasValue) g.transform.localRotation = Quaternion.Euler(rot.Value);
            var r = g.GetComponent<Renderer>();
            r.sharedMaterial = ITMEstiloNovo.Toon(ITMUI.Hex(cor), null, emis, emis > 0f ? 0f : contorno, 0.2f);
            if (emis > 0f) r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            return g;
        }

        static GameObject Quadro(Transform t, Vector3 pos, Vector3 rot, Vector2 tam, Texture2D tex, float emis)
        {
            var q = GameObject.CreatePrimitive(PrimitiveType.Quad);
            var c = q.GetComponent<Collider>(); if (c != null) Destroy(c);
            q.transform.SetParent(t, false); q.transform.localPosition = pos; q.transform.localRotation = Quaternion.Euler(rot);
            q.transform.localScale = new Vector3(tam.x, tam.y, 1f);
            q.GetComponent<Renderer>().sharedMaterial = ITMEstiloNovo.Toon(Color.white, tex, emis, 0f, 0f);
            return q;
        }

        void Construir(Transform t)
        {
            fotos = Resources.LoadAll<Texture2D>("ITM_UI/Mapas");
            // ---- (V2.1) o ecrã com o nome dos mapas saiu: no lugar dele há uma bandeira axadrezada de corrida
            Caixa(t, PrimitiveType.Cube, new Vector3(-1.85f, 3.05f, -5.94f), new Vector3(1.66f, 0.74f, 0.04f), "111216");
            for (int i = 0; i < 10; i++) for (int j = 0; j < 4; j++)
                Caixa(t, PrimitiveType.Cube, new Vector3(-1.85f - 0.72f + i * 0.16f, 3.05f - 0.24f + j * 0.16f, -5.91f), new Vector3(0.16f, 0.16f, 0.02f), (i + j) % 2 == 0 ? "f2f2f2" : "16161a", 0f, 0f);
            Caixa(t, PrimitiveType.Cube, new Vector3(-1.85f, 2.66f, -5.92f), new Vector3(1.5f, 0.02f, 0.03f), "3aa0ff", 1.6f);
            // ---- posters na parede da direita (viradas para +x) e prateleira de taças
            for (int k = 0; k < 3 && fotos != null && fotos.Length > 0; k++)
            {
                var tex = fotos[(k * 5 + 3) % fotos.Length];
                float z = -3.6f + k * 1.55f;
                Caixa(t, PrimitiveType.Cube, new Vector3(-5.97f, 2.55f, z), new Vector3(0.04f, 0.92f, 1.3f), k == 1 ? "ffc21f" : "1b1c22");
                Quadro(t, new Vector3(-5.94f, 2.55f, z), new Vector3(0, -90f, 0), new Vector2(1.18f, 0.8f), tex, 0.25f);
            }
            Caixa(t, PrimitiveType.Cube, new Vector3(-5.8f, 1.55f, -2.05f), new Vector3(0.36f, 0.05f, 2.6f), "8a5a34");
            for (int k = 0; k < 5; k++)
            {
                float z = -3.1f + k * 0.52f, h = 0.22f + (k % 3) * 0.06f;
                string cor = k == 2 ? "f0b93a" : k % 2 == 0 ? "c9ced6" : "c8743a";   // ouro, prata e bronze
                Caixa(t, PrimitiveType.Cylinder, new Vector3(-5.8f, 1.6f, z), new Vector3(0.1f, 0.03f, 0.1f), "1b1c22");
                Caixa(t, PrimitiveType.Cylinder, new Vector3(-5.8f, 1.6f + h * 0.5f, z), new Vector3(0.04f, h * 0.35f, 0.04f), cor, 0f, 0.004f);
                Caixa(t, PrimitiveType.Sphere, new Vector3(-5.8f, 1.6f + h, z), new Vector3(0.16f, 0.12f, 0.16f), cor, 0.15f);
            }
            // ---- máquina de equilibrar rodas com um pneu a rodar (à direita, à frente do armário)
            Caixa(t, PrimitiveType.Cube, new Vector3(-4.3f, 0.45f, -3.3f), new Vector3(0.6f, 0.9f, 0.5f), "2b6fd8");
            Caixa(t, PrimitiveType.Cube, new Vector3(-4.3f, 0.92f, -3.3f), new Vector3(0.62f, 0.04f, 0.52f), "1b1c22");
            Caixa(t, PrimitiveType.Cylinder, new Vector3(-4.0f, 0.72f, -3.3f), new Vector3(0.06f, 0.18f, 0.06f), "c9ced6", 0f, 0.004f, new Vector3(0, 0, 90f));
            pneu = new GameObject("PneuARodar").transform; pneu.SetParent(t, false); pneu.localPosition = new Vector3(-3.74f, 0.72f, -3.3f);
            var pn = Caixa(pneu, PrimitiveType.Cylinder, Vector3.zero, new Vector3(0.62f, 0.1f, 0.62f), "26262b", 0f, 0.008f, new Vector3(0, 0, 90f));
            Caixa(pneu, PrimitiveType.Cylinder, new Vector3(0.02f, 0, 0), new Vector3(0.36f, 0.105f, 0.36f), "c9ced6", 0f, 0.004f, new Vector3(0, 0, 90f));
            for (int k = 0; k < 5; k++)
            {
                var raio = Caixa(pneu, PrimitiveType.Cube, new Vector3(0.06f, 0, 0), new Vector3(0.02f, 0.3f, 0.04f), "8d939c", 0f, 0f);
                raio.transform.localRotation = Quaternion.Euler(k * 72f, 0, 0);
            }
            // ---- pirilampo laranja a girar por cima do patamar das escadas
            Caixa(t, PrimitiveType.Cylinder, new Vector3(-4.6f, 3.95f, -5.7f), new Vector3(0.18f, 0.04f, 0.18f), "1b1c22");
            Caixa(t, PrimitiveType.Sphere, new Vector3(-4.6f, 4.05f, -5.7f), new Vector3(0.16f, 0.14f, 0.16f), "ff8a1f", 1.2f);
            pirilampo = new GameObject("Pirilampo").transform; pirilampo.SetParent(t, false); pirilampo.localPosition = new Vector3(-4.6f, 4.05f, -5.7f);
            Caixa(pirilampo, PrimitiveType.Cube, new Vector3(0, 0, 0.35f), new Vector3(0.08f, 0.03f, 0.7f), "ffb040", 2.0f);
            // ---- placa néon "OPEN 24H" ao lado do portão (pisca de vez em quando)
            Caixa(t, PrimitiveType.Cube, new Vector3(-5.96f, 3.35f, 0.9f), new Vector3(0.04f, 0.42f, 1.2f), "15161c");
            var ng = Caixa(t, PrimitiveType.Cube, new Vector3(-5.93f, 3.35f, 0.9f), new Vector3(0.03f, 0.3f, 1.05f), "ff4fa0", 1.8f);
            neon = ng.GetComponent<Renderer>(); neonLigado = neon.sharedMaterial; neonDesligado = ITMEstiloNovo.Toon(ITMUI.Hex("4a1830"), null, 0f, 0f, 0f);
            // (V2.1) sem texto (o TextMesh via-se por cima de tudo): o néon desenha uma bandeira e uma seta
            Caixa(t, PrimitiveType.Cube, new Vector3(-5.9f, 3.35f, 0.62f), new Vector3(0.02f, 0.16f, 0.36f), "ffffff", 2.2f);
            Caixa(t, PrimitiveType.Cube, new Vector3(-5.9f, 3.35f, 1.12f), new Vector3(0.02f, 0.05f, 0.4f), "7ff6ff", 2.2f);
            Caixa(t, PrimitiveType.Cube, new Vector3(-5.9f, 3.35f, 1.34f), new Vector3(0.02f, 0.14f, 0.14f), "7ff6ff", 2.2f, 0f, new Vector3(45f, 0, 0));
            // ---- cones, mangueira de ar enrolada, macaco hidráulico e lata de óleo
            foreach (var c in new[] { new Vector3(-3.2f, 0, -2.4f), new Vector3(-3.6f, 0, -1.9f) })
            {
                Caixa(t, PrimitiveType.Cube, c + new Vector3(0, 0.02f, 0), new Vector3(0.34f, 0.04f, 0.34f), "ff6a10");
                Caixa(t, PrimitiveType.Cylinder, c + new Vector3(0, 0.24f, 0), new Vector3(0.18f, 0.22f, 0.18f), "ff6a10");
                Caixa(t, PrimitiveType.Cylinder, c + new Vector3(0, 0.26f, 0), new Vector3(0.2f, 0.04f, 0.2f), "f2f2f2", 0f, 0f);
            }
            for (int k = 0; k < 4; k++) Caixa(t, PrimitiveType.Cylinder, new Vector3(-0.7f, 1.6f - k * 0.05f, -5.85f), new Vector3(0.5f - k * 0.03f, 0.012f, 0.5f - k * 0.03f), "ffc21f", 0f, 0f, new Vector3(90f, 0, 0));
            Caixa(t, PrimitiveType.Cube, new Vector3(1.2f, 0.12f, -3.3f), new Vector3(0.9f, 0.12f, 0.3f), "d02a2a");
            Caixa(t, PrimitiveType.Cylinder, new Vector3(0.8f, 0.3f, -3.3f), new Vector3(0.12f, 0.2f, 0.12f), "c9ced6", 0f, 0.004f);
            Caixa(t, PrimitiveType.Cube, new Vector3(1.45f, 0.35f, -3.3f), new Vector3(0.04f, 0.5f, 0.04f), "1b1c22", 0f, 0f, new Vector3(0, 0, -35f));
            Caixa(t, PrimitiveType.Cube, new Vector3(-0.7f, 0.18f, -4.4f), new Vector3(0.24f, 0.36f, 0.16f), "1fa34a");
            Caixa(t, PrimitiveType.Cube, new Vector3(-0.7f, 0.38f, -4.4f), new Vector3(0.06f, 0.06f, 0.06f), "ffc21f");
            // ---- faíscas de soldadura na morsa da bancada (com clarão azul)
            var fg = new GameObject("Faiscas"); fg.transform.SetParent(t, false); fg.transform.localPosition = new Vector3(-1.25f, 1.15f, -5.3f);
            fg.transform.localRotation = Quaternion.Euler(-60f, 0, 0);
            faiscas = fg.AddComponent<ParticleSystem>();
            faiscas.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            var m = faiscas.main; m.loop = false; m.playOnAwake = false; m.startLifetime = new ParticleSystem.MinMaxCurve(0.25f, 0.6f);
            m.startSpeed = new ParticleSystem.MinMaxCurve(1.5f, 3.5f); m.startSize = new ParticleSystem.MinMaxCurve(0.015f, 0.035f);
            m.gravityModifier = 1.2f; m.maxParticles = 120; m.simulationSpace = ParticleSystemSimulationSpace.World;
            m.startColor = new ParticleSystem.MinMaxGradient(ITMUI.Hex("ffe08a"), ITMUI.Hex("ff8a1f"));
            var sh = faiscas.shape; sh.shapeType = ParticleSystemShapeType.Cone; sh.angle = 50f; sh.radius = 0.02f;
            var em = faiscas.emission; em.rateOverTime = 0f;
            var pr = fg.GetComponent<ParticleSystemRenderer>();
            if (matPart == null) { var shd = Shader.Find("Sprites/Default"); if (shd != null) matPart = new Material(shd); }
            if (matPart != null) pr.sharedMaterial = matPart;
            pr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            clarao = fg.AddComponent<Light>(); clarao.type = LightType.Point; clarao.range = 2.2f; clarao.intensity = 0f; clarao.color = ITMUI.Hex("9fd0ff");
            // ---- poeira a flutuar no foco do prato
            var pg = new GameObject("Poeira"); pg.transform.SetParent(t, false); pg.transform.localPosition = new Vector3(0, 1.8f, 0);
            var po = pg.AddComponent<ParticleSystem>();
            po.Stop(true, ParticleSystemStopBehavior.StopEmittingAndClear);
            var pm = po.main; pm.loop = true; pm.startLifetime = 9f; pm.startSpeed = 0.03f; pm.startSize = new ParticleSystem.MinMaxCurve(0.008f, 0.02f);
            pm.maxParticles = 80; pm.startColor = new Color(1f, 0.97f, 0.88f, 0.45f); pm.simulationSpace = ParticleSystemSimulationSpace.World;
            var ps2 = po.shape; ps2.shapeType = ParticleSystemShapeType.Box; ps2.scale = new Vector3(3.6f, 3.2f, 3.6f);
            var pe = po.emission; pe.rateOverTime = 8f;
            var vn = po.noise; vn.enabled = true; vn.strength = 0.05f; vn.frequency = 0.3f;
            var ppr = pg.GetComponent<ParticleSystemRenderer>(); if (matPart != null) ppr.sharedMaterial = matPart;
            ppr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            po.Play();
            MaisPecas(t);
        }

        // V2.1: oficina "a sério" — elevador com um carro tapado, carrinho de ferramentas, motor no suporte, compressor,
        // bidões de óleo, estante de pneus, extintor, relógio, quadro elétrico, banco, deitador e peças encostadas.
        void MaisPecas(Transform t)
        {
            // elevador de 2 colunas com um carro tapado por uma capa (lado esquerdo do ecrã, +x)
            foreach (float z in new[] { -4.4f, -0.9f })
            {
                Caixa(t, PrimitiveType.Cube, new Vector3(4.9f, 1.6f, z), new Vector3(0.28f, 3.2f, 0.28f), "d02a2a");
                Caixa(t, PrimitiveType.Cube, new Vector3(4.9f, 0.04f, z), new Vector3(0.6f, 0.08f, 0.6f), "1b1c22");
                Caixa(t, PrimitiveType.Cube, new Vector3(4.4f, 1.25f, z + (z < -2f ? 0.35f : -0.35f)), new Vector3(1.0f, 0.08f, 0.12f), "8d939c", 0f, 0.004f);
            }
            Caixa(t, PrimitiveType.Cube, new Vector3(4.9f, 3.15f, -2.65f), new Vector3(0.22f, 0.12f, 3.7f), "d02a2a");
            Caixa(t, PrimitiveType.Cube, new Vector3(4.2f, 1.62f, -2.65f), new Vector3(1.7f, 0.55f, 3.6f), "4a5a78", 0f, 0.01f);
            Caixa(t, PrimitiveType.Sphere, new Vector3(4.2f, 2.0f, -2.75f), new Vector3(1.55f, 0.7f, 2.0f), "4a5a78", 0f, 0.01f);
            foreach (var r in new[] { new Vector3(3.45f, 1.35f, -3.9f), new Vector3(3.45f, 1.35f, -1.4f) })
                Caixa(t, PrimitiveType.Cylinder, r, new Vector3(0.6f, 0.12f, 0.6f), "26262b", 0f, 0.006f, new Vector3(0, 0, 90f));
            Caixa(t, PrimitiveType.Cube, new Vector3(4.2f, 0.004f, -2.65f), new Vector3(2.2f, 0.004f, 4.4f), "f0c020", 0f, 0f);
            Caixa(t, PrimitiveType.Cube, new Vector3(4.2f, 0.006f, -2.65f), new Vector3(2.0f, 0.004f, 4.2f), "363946", 0f, 0f);
            // carrinho de ferramentas vermelho com gavetas e puxadores
            Caixa(t, PrimitiveType.Cube, new Vector3(3.2f, 0.62f, -5.45f), new Vector3(1.1f, 1.1f, 0.55f), "c81e1e");
            for (int k = 0; k < 6; k++)
            {
                Caixa(t, PrimitiveType.Cube, new Vector3(3.2f, 0.25f + k * 0.16f, -5.17f), new Vector3(1.02f, 0.012f, 0.012f), "1b1c22", 0f, 0f);
                Caixa(t, PrimitiveType.Cube, new Vector3(3.2f, 0.32f + k * 0.16f, -5.16f), new Vector3(0.5f, 0.025f, 0.02f), "d8dde5", 0f, 0f);
            }
            Caixa(t, PrimitiveType.Cube, new Vector3(3.2f, 1.2f, -5.45f), new Vector3(1.14f, 0.05f, 0.58f), "1b1c22");
            foreach (var w in new[] { new Vector3(2.75f, 0.05f, -5.25f), new Vector3(3.65f, 0.05f, -5.25f) })
                Caixa(t, PrimitiveType.Cylinder, w, new Vector3(0.1f, 0.03f, 0.1f), "1b1c22", 0f, 0f, new Vector3(90f, 0, 0));
            Caixa(t, PrimitiveType.Cube, new Vector3(3.0f, 1.27f, -5.4f), new Vector3(0.4f, 0.08f, 0.12f), "ffc21f");   // caixa de chaves
            Caixa(t, PrimitiveType.Cylinder, new Vector3(3.45f, 1.32f, -5.4f), new Vector3(0.12f, 0.1f, 0.12f), "2b6fd8");  // lata
            // motor no suporte (bloco, cabeça, coletor de escape)
            Caixa(t, PrimitiveType.Cube, new Vector3(3.4f, 0.25f, -3.3f), new Vector3(0.08f, 0.5f, 0.08f), "ffc21f");
            Caixa(t, PrimitiveType.Cube, new Vector3(3.4f, 0.03f, -3.3f), new Vector3(0.8f, 0.05f, 0.08f), "ffc21f");
            Caixa(t, PrimitiveType.Cube, new Vector3(3.4f, 0.75f, -3.3f), new Vector3(0.55f, 0.45f, 0.6f), "5a5f68");
            Caixa(t, PrimitiveType.Cube, new Vector3(3.4f, 1.05f, -3.3f), new Vector3(0.45f, 0.15f, 0.62f), "b02020");
            for (int k = 0; k < 4; k++)
                Caixa(t, PrimitiveType.Cylinder, new Vector3(3.1f, 0.85f, -3.52f + k * 0.15f), new Vector3(0.06f, 0.08f, 0.06f), "c8743a", 0f, 0.004f, new Vector3(0, 0, 90f));
            // compressor de ar (depósito deitado + motor + manómetro)
            Caixa(t, PrimitiveType.Cylinder, new Vector3(2.5f, 0.32f, -5.4f), new Vector3(0.42f, 0.38f, 0.42f), "d02a2a", 0f, 0.008f, new Vector3(0, 0, 90f));
            Caixa(t, PrimitiveType.Cube, new Vector3(2.5f, 0.62f, -5.4f), new Vector3(0.3f, 0.2f, 0.25f), "1b1c22");
            Caixa(t, PrimitiveType.Cylinder, new Vector3(2.5f, 0.42f, -5.18f), new Vector3(0.1f, 0.01f, 0.1f), "f2f2f2", 0.3f, 0f, new Vector3(90f, 0, 0));
            // bidões de óleo (azul, vermelho, amarelo) com aros
            int n = 0;
            foreach (var d in new[] { new Vector3(-5.35f, 0, -1.1f), new Vector3(-5.35f, 0, -0.45f), new Vector3(-4.75f, 0, -0.8f) })
            {
                string cor = n == 0 ? "1f5fd0" : n == 1 ? "c81e1e" : "f0b020"; n++;
                Caixa(t, PrimitiveType.Cylinder, d + new Vector3(0, 0.45f, 0), new Vector3(0.56f, 0.45f, 0.56f), cor);
                foreach (float y in new[] { 0.3f, 0.6f })
                    Caixa(t, PrimitiveType.Cylinder, d + new Vector3(0, y, 0), new Vector3(0.58f, 0.015f, 0.58f), "1b1c22", 0f, 0f);
                Caixa(t, PrimitiveType.Cylinder, d + new Vector3(0.12f, 0.91f, 0.1f), new Vector3(0.07f, 0.02f, 0.07f), "c9ced6", 0f, 0f);
            }
            // estante de pneus (3 prateleiras, 3 pneus de pé em cada)
            for (int k = 0; k < 4; k++)
                Caixa(t, PrimitiveType.Cube, new Vector3(3.4f, 0.05f + k * 0.62f, -1.6f), new Vector3(0.5f, 0.04f, 1.6f), "8d939c", 0f, 0.004f);
            foreach (float z in new[] { -2.38f, -0.82f })
                Caixa(t, PrimitiveType.Cube, new Vector3(3.4f, 0.95f, z), new Vector3(0.5f, 1.9f, 0.04f), "5a5f68", 0f, 0.004f);
            for (int k = 0; k < 3; k++) for (int j = 0; j < 3; j++)
            {
                Caixa(t, PrimitiveType.Cylinder, new Vector3(3.4f, 0.33f + k * 0.62f, -2.1f + j * 0.5f), new Vector3(0.48f, 0.09f, 0.48f), "222227", 0f, 0.006f, new Vector3(90f, 0, 0));
                Caixa(t, PrimitiveType.Cylinder, new Vector3(3.4f, 0.33f + k * 0.62f, -2.1f + j * 0.5f), new Vector3(0.26f, 0.095f, 0.26f), j == 1 ? "ffc21f" : "c9ced6", 0f, 0f, new Vector3(90f, 0, 0));
            }
            // extintor na parede do fundo (suporte + garrafa + mangueira) e placa vermelha por cima
            Caixa(t, PrimitiveType.Cube, new Vector3(-3.3f, 1.25f, -5.95f), new Vector3(0.3f, 0.3f, 0.02f), "d02a2a", 0.2f, 0f);
            Caixa(t, PrimitiveType.Cylinder, new Vector3(-3.3f, 0.55f, -5.8f), new Vector3(0.18f, 0.28f, 0.18f), "d02a2a");
            Caixa(t, PrimitiveType.Cylinder, new Vector3(-3.3f, 0.88f, -5.8f), new Vector3(0.07f, 0.05f, 0.07f), "1b1c22", 0f, 0f);
            Caixa(t, PrimitiveType.Cube, new Vector3(-3.18f, 0.6f, -5.72f), new Vector3(0.03f, 0.4f, 0.03f), "1b1c22", 0f, 0f, new Vector3(0, 0, 12f));
            // relógio de parede
            Caixa(t, PrimitiveType.Cylinder, new Vector3(-3.3f, 3.15f, -5.93f), new Vector3(0.5f, 0.02f, 0.5f), "1b1c22", 0f, 0f, new Vector3(90f, 0, 0));
            Caixa(t, PrimitiveType.Cylinder, new Vector3(-3.3f, 3.15f, -5.91f), new Vector3(0.44f, 0.02f, 0.44f), "f2f2f2", 0.2f, 0f, new Vector3(90f, 0, 0));
            Caixa(t, PrimitiveType.Cube, new Vector3(-3.3f, 3.22f, -5.89f), new Vector3(0.02f, 0.15f, 0.01f), "1b1c22", 0f, 0f);
            Caixa(t, PrimitiveType.Cube, new Vector3(-3.25f, 3.15f, -5.89f), new Vector3(0.11f, 0.02f, 0.01f), "1b1c22", 0f, 0f);
            // quadro elétrico com o triângulo amarelo e um cabo a descer
            Caixa(t, PrimitiveType.Cube, new Vector3(-0.3f, 3.1f, -5.9f), new Vector3(0.5f, 0.65f, 0.12f), "9aa0a8");
            Caixa(t, PrimitiveType.Cube, new Vector3(-0.3f, 3.15f, -5.83f), new Vector3(0.14f, 0.14f, 0.01f), "ffc21f", 0f, 0f, new Vector3(0, 0, 45f));
            Caixa(t, PrimitiveType.Cube, new Vector3(-0.3f, 3.85f, -5.88f), new Vector3(0.05f, 0.8f, 0.05f), "1b1c22", 0f, 0f);
            // banco alto ao pé da bancada e deitador de mecânico (com rodinhas) no chão
            Caixa(t, PrimitiveType.Cylinder, new Vector3(-2.75f, 0.72f, -4.8f), new Vector3(0.36f, 0.04f, 0.36f), "1b1c22");
            Caixa(t, PrimitiveType.Cylinder, new Vector3(-2.75f, 0.36f, -4.8f), new Vector3(0.05f, 0.36f, 0.05f), "c9ced6", 0f, 0.004f);
            Caixa(t, PrimitiveType.Cylinder, new Vector3(-2.75f, 0.03f, -4.8f), new Vector3(0.4f, 0.02f, 0.4f), "c9ced6", 0f, 0.004f);
            Caixa(t, PrimitiveType.Cube, new Vector3(-1.2f, 0.1f, -3.55f), new Vector3(0.45f, 0.05f, 1.0f), "c81e1e", 0f, 0.006f, new Vector3(0, 25f, 0));
            Caixa(t, PrimitiveType.Cube, new Vector3(-1.2f, 0.07f, -3.55f), new Vector3(0.4f, 0.03f, 0.95f), "1b1c22", 0f, 0f, new Vector3(0, 25f, 0));
            // peças encostadas à parede: escapes cromados e um para-choques de kart
            for (int k = 0; k < 3; k++)
                Caixa(t, PrimitiveType.Cylinder, new Vector3(0.1f + k * 0.14f, 0.5f, -5.75f), new Vector3(0.07f, 0.5f, 0.07f), "d8dde5", 0.1f, 0.004f, new Vector3(-12f, 0, 0));
            Caixa(t, PrimitiveType.Cube, new Vector3(-4.0f, 0.35f, -5.8f), new Vector3(1.0f, 0.7f, 0.08f), "2b6fd8", 0f, 0.008f, new Vector3(-10f, 0, 0));
            Caixa(t, PrimitiveType.Cube, new Vector3(-4.0f, 0.5f, -5.74f), new Vector3(0.9f, 0.08f, 0.02f), "f2f2f2", 0f, 0f, new Vector3(-10f, 0, 0));
            // tapete de óleo e ralo no chão
            Caixa(t, PrimitiveType.Cube, new Vector3(-3.0f, 0.005f, -1.3f), new Vector3(0.6f, 0.004f, 0.6f), "22232a", 0f, 0f);
            for (int k = 0; k < 5; k++)
                Caixa(t, PrimitiveType.Cube, new Vector3(-3.0f, 0.009f, -1.5f + k * 0.1f), new Vector3(0.5f, 0.003f, 0.03f), "4a4d58", 0f, 0f);
        }

        void Update()
        {
            float dt = Time.unscaledDeltaTime;
            if (pneu != null) pneu.Rotate(720f * dt, 0f, 0f, Space.Self);
            if (pirilampo != null) pirilampo.Rotate(0f, 300f * dt, 0f, Space.Self);
            // faíscas: uma rajada a cada 3-7 s, com o clarão azul
            faiscaT -= dt;
            if (faiscas != null && faiscaT <= 0f) { faiscaT = Random.Range(3f, 7f); faiscas.Emit(Random.Range(25, 45)); if (clarao != null) clarao.intensity = 2.5f; }
            if (clarao != null && clarao.intensity > 0f) clarao.intensity = Mathf.Max(0f, clarao.intensity - dt * 6f + Random.Range(-0.3f, 0.3f));
            // candeeiro a tremeluzir (de vez em quando, durante ~0,5 s)
            tremeT -= dt;
            if (candeeiro != null)
            {
                if (tremeT < -6f) tremeT = Random.Range(0.3f, 0.6f);
                candeeiro.intensity = tremeT > 0f ? (Random.value < 0.5f ? 0.3f : 1.6f) : 1.6f;
            }
            // néon "OPEN 24H": apaga 2 ou 3 vezes seguidas de 8 em 8 s
            neonT += dt;
            if (neon != null)
            {
                float u = neonT % 8f;
                bool off = u > 7.2f && ((int)(u * 10f) % 2 == 0);
                neon.sharedMaterial = off ? neonDesligado : neonLigado;
            }
        }
    }
}
