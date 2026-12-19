using System.Collections.Generic;
using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // REMAKE (18/12/2026): PÚBLICO ANIMADO — "poe onde achares melhor".
    // Fica só nos mapas onde faz sentido ter gente a ver (cidades, estádio, Mónaco, faroeste, Natal...), em duas
    // bancadas junto à META (uma de cada lado), e só onde há espaço livre: antes de montar cada bancada o jogo
    // procura um sítio sem paredes nem casas (9 a 17 m do centro da estrada). Se não houver, essa bancada não aparece.
    // 3 filas × 8 pessoas por bancada (48 no máximo, 2 peças cada + braços → ≈ 190 peças com 8 materiais partilhados).
    // Mexem-se sempre um bocadinho; quando o jogador passa a menos de 35 m saltam e levantam os braços; no fim da
    // corrida fazem a festa toda.
    public class ITMPublico : MonoBehaviour
    {
        static readonly HashSet<string> Mapas = new HashSet<string>
        {
            "ITM_Monaco", "ITM_MonacoAB", "ITM_Arena", "ITM_Colgaia", "ITM_Porto", "ITM_PortoAB", "ITM_NeoPorto", "ITM_Paulista",
            "ITM_Minhocao", "ITM_Favela", "ITM_RioAB", "ITM_Canyon", "ITM_CanyonAB", "ITM_Natal", "ITM_Liberdade", "ITM_FugaAulas",
        };
        static readonly string[] Camisolas = { "2EE6A6", "FF5C7A", "FFE14D", "3C7BFF", "F2F3FF", "B040FF", "FF8A3D", "1E2240" };
        static readonly string[] Peles = { "F1C7A1", "D9A273", "A66E45", "6E4429" };

        class Pessoa { public Transform corpo, bE, bD; public Vector3 base_; public float fase, salto; }
        readonly List<Pessoa> gente = new List<Pessoa>();
        ITMPista pista; Vector3 centro;

        public static void Montar(ITMPista p)
        {
            string cena = UnityEngine.SceneManagement.SceneManager.GetActiveScene().name;
            if (p == null || p.NumPontos < 20 || !Mapas.Contains(cena) || ITMOnline.EmCorrida) return;
            if (ITMGraficos.Nivel == 0) return;   // no BAIXO não há público (poupa o PC da escola)
            var g = new GameObject("ITM_Publico");
            var pub = g.AddComponent<ITMPublico>(); pub.pista = p;
            pub.Construir();
            if (pub.gente.Count == 0) Destroy(g);
        }

        void Construir()
        {
            int n = pista.NumPontos;
            Vector3 a = pista.PontoDaPista(n - 3), b = pista.PontoDaPista(3);
            centro = pista.PontoDaPista(0);
            Vector3 fr = b - a; fr.y = 0; if (fr.sqrMagnitude < 0.01f) fr = Vector3.forward; fr.Normalize();
            Vector3 lado = Vector3.Cross(Vector3.up, fr);
            var mats = new Dictionary<string, Material>();
            System.Func<string, Material> M = hex =>
            {
                Material m; if (mats.TryGetValue(hex, out m)) return m;
                m = ITMEstiloNovo.Toon(ITMUI.Hex(hex), null, 0f, 0.01f, 0.3f); mats[hex] = m; return m;
            };
            var rr = new System.Random(n * 7 + 3);
            foreach (float s in new[] { 1f, -1f })
            {
                for (float d = 9f; d <= 17f; d += 2f)
                {
                    Vector3 c = centro + lado * s * d + fr * (s > 0 ? -4f : 4f);
                    RaycastHit hit;
                    if (!Physics.Raycast(c + Vector3.up * 25f, Vector3.down, out hit, 60f, ~0, QueryTriggerInteraction.Ignore)) continue;
                    Vector3 chao = hit.point;
                    if (Mathf.Abs(chao.y - centro.y) > 3f) continue;   // falésia, rio, buraco...
                    var rot = Quaternion.LookRotation(-lado * s, Vector3.up);   // viradas para a pista
                    if (Physics.CheckBox(chao + Vector3.up * 1.8f + rot * new Vector3(0, 0, -1.6f), new Vector3(5f, 1.5f, 2.2f), rot, ~0, QueryTriggerInteraction.Ignore)) continue;
                    Bancada(chao, rot, M, rr);
                    break;
                }
            }
        }

        void Bancada(Vector3 chao, Quaternion rot, System.Func<string, Material> M, System.Random rr)
        {
            var raiz = new GameObject("Bancada").transform; raiz.SetPositionAndRotation(chao, rot); raiz.SetParent(transform, true);
            for (int f = 0; f < 3; f++)
            {
                Peca(PrimitiveType.Cube, raiz, new Vector3(0, 0.25f + f * 0.5f, -f * 1.1f), new Vector3(9.6f, 0.5f + f * 1f, 1.1f), M(f % 2 == 0 ? "3B4175" : "2A2F55"), true)
                    .transform.localPosition = new Vector3(0, (0.5f + f * 1f) * 0.5f, -f * 1.1f);
                for (int i = 0; i < 8; i++)
                {
                    var p = new Pessoa();
                    float x = -4.2f + i * 1.2f + (float)(rr.NextDouble() - 0.5) * 0.3f;
                    p.base_ = new Vector3(x, 0.5f + f * 1f, -f * 1.1f);
                    p.corpo = new GameObject("Pessoa").transform; p.corpo.SetParent(raiz, false); p.corpo.localPosition = p.base_;
                    string cam = Camisolas[rr.Next(Camisolas.Length)], pele = Peles[rr.Next(Peles.Length)];
                    Peca(PrimitiveType.Capsule, p.corpo, new Vector3(0, 0.55f, 0), new Vector3(0.5f, 0.45f, 0.4f), M(cam), false);
                    Peca(PrimitiveType.Sphere, p.corpo, new Vector3(0, 1.18f, 0), Vector3.one * 0.36f, M(pele), false);
                    p.bE = Braco(p.corpo, -0.3f, M(cam)); p.bD = Braco(p.corpo, 0.3f, M(cam));
                    p.fase = (float)rr.NextDouble() * 10f;
                    gente.Add(p);
                }
            }
            // faixa "ITM KART" atrás
            Peca(PrimitiveType.Cube, raiz, new Vector3(0, 3.6f, -3.0f), new Vector3(9.6f, 0.9f, 0.1f), M("2EE6A6"), true);
        }

        static Transform Braco(Transform corpo, float x, Material m)
        {
            var piv = new GameObject("Braco").transform; piv.SetParent(corpo, false); piv.localPosition = new Vector3(x, 0.85f, 0);
            var b = Peca(PrimitiveType.Capsule, piv, new Vector3(0, -0.25f, 0), new Vector3(0.14f, 0.26f, 0.14f), m, false);
            return piv;
        }

        static GameObject Peca(PrimitiveType t, Transform pai, Vector3 lp, Vector3 esc, Material m, bool colisor)
        {
            var g = GameObject.CreatePrimitive(t);
            if (!colisor) Destroy(g.GetComponent<Collider>());
            g.transform.SetParent(pai, false); g.transform.localPosition = lp; g.transform.localScale = esc;
            var r = g.GetComponent<Renderer>(); r.sharedMaterial = m;
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            return g;
        }

        void Update()
        {
            if (pista == null) return;
            float tempo = Time.time;
            var kj = pista.KartJogador;
            bool festa = pista.JogadorTerminou;
            float perto = kj != null ? (kj.transform.position - centro).magnitude : 999f;
            bool animado = festa || perto < 35f;
            if (perto > 150f && !festa) return;   // longe: nem se mexem (poupa CPU)
            foreach (var p in gente)
            {
                float t = tempo * (animado ? 9f : 2.5f) + p.fase;
                float y = animado ? Mathf.Abs(Mathf.Sin(t)) * 0.45f : Mathf.Abs(Mathf.Sin(t)) * 0.05f;
                p.corpo.localPosition = p.base_ + Vector3.up * y;
                float braco = animado ? 150f + 25f * Mathf.Sin(t * 1.3f) : 15f + 10f * Mathf.Sin(t);
                p.bE.localRotation = Quaternion.Euler(0, 0, -braco);
                p.bD.localRotation = Quaternion.Euler(0, 0, braco);
            }
        }
    }
}
