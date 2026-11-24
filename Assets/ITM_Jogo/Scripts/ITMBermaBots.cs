using System.Collections.Generic;
using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // V2.1 PAREDES INVISÍVEIS NAS BERMAS, EM TODOS OS MAPAS E PARA TODOS (pedido do Augusto: "é muito fácil sair da pista,
    // prefiro barreiras invisíveis que impeçam de toda a forma o kart sair"). Substitui o muro dos bots da v0.6.6.
    // O que mudou em relação ao muro antigo (que fazia "bater no nada"):
    //  - a parede segue a BORDA da estrada ponto a ponto (polilinha) em vez de caixas direitas centradas em cada troço:
    //    nas curvas o lado de dentro já não entra na estrada;
    //  - cada pedaço inclina com a estrada (subidas, descidas) em vez de ficar na horizontal;
    //  - nas curvas muito apertadas, onde a borda de dentro "dobra para trás", não se põe esse pedaço;
    //  - 3,5 m de altura (os karts já não passam por cima do muro de tijolo baixo), camada "Ignore Raycast" (a câmara,
    //    os raios dos bots e a aderência não a veem) e sem atrito (desliza-se ao longo dela, não prende).
    public static class ITMBermaBots
    {
        public static bool Ligado = true;
        const float Folga = 1.0f;      // metros para lá da meia-largura do asfalto: fim do lancil (o muro de tijolo está a 1,15)
        const float Altura = 3.5f;
        static PhysicsMaterial semAtrito;

        public static void Criar(Vector3[] pontos, float[] larguras, List<ArcadeKart> jogadores)
        {
            if (!Ligado || pontos == null || larguras == null || pontos.Length < 4 || larguras.Length != pontos.Length) return;
            int n = pontos.Length;
            var pista = ITMPista.Atual;
            bool circuito = pista == null || pista.fimIdx <= 0;
            if (semAtrito == null)
                semAtrito = new PhysicsMaterial("ITM_ParedeInvisivel") { dynamicFriction = 0f, staticFriction = 0f, bounciness = 0f,
                    frictionCombine = PhysicsMaterialCombine.Minimum, bounceCombine = PhysicsMaterialCombine.Minimum };
            var raiz = new GameObject("ITM_ParedesInvisiveis").transform;

            // direção e "direita" em cada ponto (média do troço de trás e do da frente)
            var dirs = new Vector3[n]; var dir = new Vector3[n];
            for (int i = 0; i < n; i++)
            {
                int a = circuito ? (i - 1 + n) % n : Mathf.Max(0, i - 1);
                int b = circuito ? (i + 1) % n : Mathf.Min(n - 1, i + 1);
                Vector3 f = pontos[b] - pontos[a]; f.y = 0f;
                if (f.sqrMagnitude < 1e-6f) f = i > 0 ? dirs[i - 1] : Vector3.forward;
                dirs[i] = f.normalized;
                dir[i] = Vector3.Cross(Vector3.up, dirs[i]);
            }
            // V2.1: nos A-B os pontos depois da meta são o caminho de REGRESSO à partida (passa por outros sítios e acaba
            // por trás da grelha). As paredes dele cortavam a estrada e a grelha: os karts ficavam presos "no nada".
            int segs = circuito ? n : Mathf.Min(n - 1, pista != null && pista.fimIdx > 0 ? pista.fimIdx + 30 : n - 1);
            for (int s = -1; s <= 1; s += 2)
            {
                for (int i = 0; i < segs; i++)
                {
                    int j = (i + 1) % n;
                    Vector3 ea = pontos[i] + dir[i] * (s * (larguras[i] + Folga));
                    Vector3 eb = pontos[j] + dir[j] * (s * (larguras[j] + Folga));
                    Vector3 d = eb - ea;
                    Vector3 dh = d; dh.y = 0f;
                    float comp = d.magnitude;
                    if (comp < 0.05f || comp > 40f) continue;
                    // borda de dentro a dobrar para trás numa curva apertada: não pôr
                    if (dh.sqrMagnitude < 1e-6f || Vector3.Dot(dh.normalized, dirs[i]) < 0.25f) continue;
                    var g = new GameObject("Berma");
                    g.layer = 2;
                    g.transform.SetParent(raiz, false);
                    var rot = Quaternion.LookRotation(d / comp, Vector3.up);
                    g.transform.SetPositionAndRotation((ea + eb) * 0.5f + Vector3.up * (Altura * 0.5f - 0.4f), rot);
                    var bc = g.AddComponent<BoxCollider>();
                    bc.size = new Vector3(0.5f, Altura, comp + 0.25f);
                    bc.center = new Vector3(s * 0.25f, 0f, 0f);   // a espessura fica para FORA da estrada
                    bc.sharedMaterial = semAtrito;
                }
            }
        }
    }
}
