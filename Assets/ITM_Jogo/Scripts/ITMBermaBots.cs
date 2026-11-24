using System.Collections.Generic;
using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // v0.6.6: nos mapas SEM muros (Cidade das Nuvens) os bots continuavam a cair. Agora há um muro INVISÍVEL na borda
    // da estrada que só os bots sentem: os karts dos jogadores ignoram-no (Physics.IgnoreCollision), por isso o jogador
    // continua a poder cair se se distrair. Camada 2 ("Ignore Raycast"): a câmara e os raios não o veem.
    public static class ITMBermaBots
    {
        // V2.1 DESLIGADO: os muros invisíveis eram caixas direitas e horizontais; nas curvas com subidas/descidas ficavam
        // por cima da estrada e os karts "batiam no nada" (no vídeo do Rio A-B o kart desfez-se a 129 km/h numa curva).
        // O IgnoreCollision dos jogadores também se perde quando um colisor é desligado e ligado. Os bots novos (KartAgent)
        // seguem a linha da pista e o ITMPista repõe-nos se caírem, por isso já não são precisos.
        public static bool Ligado = false;

        public static void Criar(Vector3[] pontos, float[] larguras, List<ArcadeKart> jogadores)
        {
            if (!Ligado) return;
            if (pontos == null || larguras == null || pontos.Length < 4 || larguras.Length != pontos.Length) return;
            int n = pontos.Length;
            // só se a pista não tiver muros: testa 24 pontos — há parede logo a seguir à berma?
            int comMuro = 0, testes = 0;
            for (int i = 0; i < n; i += Mathf.Max(1, n / 24))
            {
                Vector3 f = pontos[(i + 1) % n] - pontos[i]; f.y = 0f;
                if (f.sqrMagnitude < 0.0001f) continue;
                Vector3 dir = Vector3.Cross(Vector3.up, f.normalized);
                testes++;
                RaycastHit hit;
                if (Physics.Raycast(pontos[i] + Vector3.up * 0.5f, dir, out hit, larguras[i] + 2.5f, (1 << 10) | (1 << 11), QueryTriggerInteraction.Ignore)) comMuro++;
            }
            if (testes == 0 || comMuro > testes / 4) return;

            var raiz = new GameObject("ITM_BermaBots").transform;
            var colisores = new List<Collider>();
            for (int i = 0; i < n; i++)
            {
                Vector3 a = pontos[i], b = pontos[(i + 1) % n];
                Vector3 f = b - a; f.y = 0f;
                float comp = f.magnitude;
                if (comp < 0.05f || comp > 30f) continue;
                f /= comp;
                Vector3 dir = Vector3.Cross(Vector3.up, f);
                float w = (larguras[i] + larguras[(i + 1) % n]) * 0.5f + 0.6f;
                // V2: nas curvas angulares o muro de DENTRO entrava na estrada do pedaço seguinte (os bots "batiam em
                // nada" e eram atirados para trás). Nas curvas de mais de 20 graus fica só o muro de fora.
                Vector3 fa = a - pontos[(i - 1 + n) % n]; fa.y = 0f;
                Vector3 fb = pontos[(i + 2) % n] - b; fb.y = 0f;
                float curva1 = fa.sqrMagnitude > 0.0025f ? Vector3.SignedAngle(fa, f, Vector3.up) : 0f;
                float curva2 = fb.sqrMagnitude > 0.0025f ? Vector3.SignedAngle(f, fb, Vector3.up) : 0f;
                float curva = Mathf.Abs(curva1) > Mathf.Abs(curva2) ? curva1 : curva2;
                for (int s = -1; s <= 1; s += 2)
                {
                    if (Mathf.Abs(curva) > 20f && s == (curva > 0f ? 1 : -1)) continue;
                    var g = new GameObject("Berma");
                    g.layer = 2;
                    g.transform.SetParent(raiz, false);
                    g.transform.position = (a + b) * 0.5f + dir * (s * w) + Vector3.up * 0.6f;
                    g.transform.rotation = Quaternion.LookRotation(f, Vector3.up);
                    var bc = g.AddComponent<BoxCollider>();
                    bc.size = new Vector3(0.3f, 2.2f, comp + 0.6f);
                    colisores.Add(bc);
                }
            }
            foreach (var k in jogadores)
            {
                if (k == null) continue;
                foreach (var c in k.GetComponentsInChildren<Collider>(true))
                    foreach (var m in colisores) Physics.IgnoreCollision(c, m, true);
            }
        }
    }
}
