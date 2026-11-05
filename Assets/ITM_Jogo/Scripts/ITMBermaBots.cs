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
        public static void Criar(Vector3[] pontos, float[] larguras, List<ArcadeKart> jogadores)
        {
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
                for (int s = -1; s <= 1; s += 2)
                {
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
