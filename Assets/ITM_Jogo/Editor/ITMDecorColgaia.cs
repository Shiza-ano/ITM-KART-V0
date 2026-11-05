using UnityEngine;

namespace ITMJogo.Editor
{
    // Peças novas do Colégio de Gaia (v0.6): painéis com textura (portas, cacifos, quadros, placas, ecrãs)
    // e as bolas gigantes que rolam pela pista (componente ITMBolaGigante, em jogo).
    static partial class ITMDecor
    {
        // "painel:<textura>": a textura toda num retângulo (s.x largura × s.y altura) com a base em y, virado para +z local;
        // por trás uma caixa com s.z de espessura (cor "c"). Bit 1<<24 = brilha (ecrãs, placas iluminadas).
        static void Painel(Juntador j, O o, string tex)
        {
            var p = new Vector3(o.x, o.y, o.z); var r = Yaw(o.yaw);
            bool brilha = (o.cor & Brilha) != 0;
            float esp = Mathf.Max(0.02f, o.sz);
            var m = Mat("Painel_" + tex + (brilha ? "_luz" : ""), Color.white, tex, 0.25f, brilha ? (Color?)new Color(0.9f, 0.9f, 0.9f) : null);
            // o quad do Unity vê-se do lado -z: rodado 180 graus fica virado para +z
            j.Add(malhaQuad, TRS(p + r * new Vector3(0f, o.sy * 0.5f, esp * 0.5f + 0.012f), r * Quaternion.Euler(0f, 180f, 0f), new Vector3(o.sx, o.sy, 1f)), m);
            if (o.sz > 0.021f)
                j.Add(malhaCubo, TRS(p + r * new Vector3(0f, o.sy * 0.5f, 0f), r, new Vector3(o.sx, o.sy, esp)), MatGenerico(o.cor & 0xFFFFFF, null));
        }

        // bola gigante: centro em (x, y + raio, z); s = (diâmetro, amplitude para cada lado, período); r = rumo da pista
        // (a bola anda na perpendicular, de um lado ao outro); c: 0 futebol, 1 basquetebol; c >> 8 = fase (0..99)
        static void BolaGigante(Transform raiz, O o)
        {
            float diam = Mathf.Max(1f, o.sx);
            var g = Grupo(raiz, "BolaGigante", o.x, o.y + diam * 0.5f, o.z, o.yaw);
            g.gameObject.layer = 0;
            var rb = g.gameObject.AddComponent<Rigidbody>();
            rb.isKinematic = true;
            rb.useGravity = false;
            var sc = g.gameObject.AddComponent<SphereCollider>();
            sc.radius = diam * 0.5f;
            // 0 futebol · 1 basquetebol · 2 praia · 3 neve · 4 lua · 5 papel amarrotado · 6 almôndega · 7 pedregulho
            string[] texs = { "bola_futebol", "bola_basquete", "bola_praia", "bola_neve", "bola_lua", "bola_papel", "bola_almondega", "bola_rocha" };
            int tipo = Mathf.Clamp(o.cor & 255, 0, texs.Length - 1);
            var m = Mat("BolaGigante_" + texs[tipo], Color.white, texs[tipo], tipo == 2 ? 0.6f : 0.3f);
            var vis = Prim(PrimitiveType.Sphere, g, "Bola", Vector3.zero, Vector3.zero, Vector3.one * diam, m);
            var b = g.gameObject.AddComponent<ITMBolaGigante>();
            b.amplitude = Mathf.Max(0f, o.sy);
            b.periodo = Mathf.Max(1f, o.sz);
            b.fase = ((o.cor >> 8) & 255) / 100f;
            b.visual = vis.transform;
            // sombra falsa no chão (lê-se melhor onde a bola vai passar)
            var sombra = Mat("SombraBola", new Color(0.05f, 0.05f, 0.06f), null, 0f);
            var sb = Prim(PrimitiveType.Cylinder, raiz, "SombraBolaPista", new Vector3(o.x, o.y + 0.03f, o.z), new Vector3(0, o.yaw, 0), new Vector3(o.sy * 2f + diam, 0.005f, diam * 0.5f), sombra);
            sb.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        }

        // v0.6.4 obstáculos temáticos (ITMObstaculo, em jogo): centro da estrada, r = rumo da pista;
        // s = (meia-largura da estrada, período em s, fase 0..1), c = estilo. O aspeto é feito em jogo.
        static void Obstaculo(Transform raiz, O o, ITMJogo.ITMObstaculo.Tipo tipo)
        {
            var g = Grupo(raiz, "Obstaculo_" + tipo, o.x, o.y, o.z, o.yaw);
            var ob = g.gameObject.AddComponent<ITMJogo.ITMObstaculo>();
            ob.tipo = tipo;
            ob.estilo = o.cor & 255;
            ob.largura = Mathf.Max(2f, o.sx);
            ob.periodo = Mathf.Max(4f, o.sy);
            ob.fase = Mathf.Repeat(o.sz, 1f);
        }

        // v0.6.4 atalho "só com turbo" (ITMAtalho, em jogo): "atalho" = a rampa (s.x = fator da velocidade mínima);
        // os "atalho_pt" que vêm a seguir são os pontos do caminho (c = modo do troço: 0 conduzir, 1 voo com turbo, 2 voo livre)
        static ITMJogo.ITMAtalho ultimoAtalho;
        static void Atalho(Transform raiz, O o)
        {
            var g = Grupo(raiz, "Atalho", o.x, o.y, o.z, o.yaw);
            ultimoAtalho = g.gameObject.AddComponent<ITMJogo.ITMAtalho>();
            ultimoAtalho.fatorTurbo = 1.03f;   // v0.7.1: um mini-turbo azul já chega
            ultimoAtalho.pontos.Add(new Vector3(o.x, o.y, o.z));
            ultimoAtalho.modos.Add(0);
        }

        static void AtalhoPonto(O o)
        {
            if (ultimoAtalho == null) return;
            ultimoAtalho.pontos.Add(new Vector3(o.x, o.y, o.z));
            ultimoAtalho.modos.Add(o.cor & 255);
        }
    }
}
