using System.Collections.Generic;
using UnityEngine;

namespace ITMPersonagens
{
    // Senta uma personagem ITM num kart do Karting, no lugar do piloto original.
    // O piloto original (PlayerIdle) é desligado por completo; a nossa personagem fica presa
    // ao kart e inclina-se nas curvas (ITMInclinar).
    public static class ITMSentar
    {
        public class Lugar
        {
            public Transform kart, pai;
            public Bounds caixa; // no espaço do kart
            public int layer;
            public GameObject atual;
            public int id = -1;
            public string pose = ""; // "banheira" no Chuveiro
            // v0.7.1: 0 = caixa (fundo da personagem no fundo da caixa); 1 = ASSENTO marcado no carro (ITM_LugarA);
            // 2 = anca do piloto original (karts dos assets: 4x4, Hover). Nos modos 1 e 2 alinha-se o RABO da personagem.
            public int modo;
            public Vector3 assento;   // no espaço do kart
        }

        // Mede onde estava o piloto original e desliga-o. Chamar depois de o Animator já o ter posto sentado.
        public static Lugar Medir(Transform kart)
        {
            var l = new Lugar { kart = kart, layer = kart.gameObject.layer, pai = kart };
            Transform orig = Procurar(kart, "PlayerIdle");
            var rends = new List<Renderer>();
            if (orig != null) rends.AddRange(orig.GetComponentsInChildren<SkinnedMeshRenderer>(true));
            if (rends.Count == 0)
            {
                // kart sem "PlayerIdle": procura o boneco pelo osso "Hips"
                var hips = Procurar(kart, "Hips");
                if (hips != null && hips.parent != null)
                {
                    orig = hips.parent;
                    rends.AddRange(orig.GetComponentsInChildren<SkinnedMeshRenderer>(true));
                }
            }
            bool tem = false;
            foreach (var r in rends)
            {
                if (!r.gameObject.activeInHierarchy) continue;
                Juntar(ref l.caixa, ref tem, r.bounds, kart);
            }
            if (!tem)
            {
                foreach (var r in kart.GetComponentsInChildren<Renderer>()) Juntar(ref l.caixa, ref tem, r.bounds, kart);
                Vector3 c = l.caixa.center;
                l.caixa = new Bounds(new Vector3(c.x, l.caixa.max.y, c.z - l.caixa.extents.z * 0.15f), new Vector3(0.5f, l.caixa.size.y * 1.2f, 0.6f));
            }
            // anca do piloto original (o osso "Hips" fica ~9 % da altura sentada acima do banco)
            var anca = Procurar(orig != null ? orig : kart, "Hips");
            if (anca != null && tem)
            {
                l.assento = kart.InverseTransformPoint(anca.position) - Vector3.up * (0.09f * l.caixa.size.y);
                l.modo = 2;
            }
            AjustarLugar(l, kart);
            if (orig != null)
            {
                l.layer = orig.gameObject.layer;
                l.pai = orig.parent != null ? orig.parent : kart;
                // desliga o piloto original e o script que o animava
                orig.gameObject.SetActive(false);
            }
            foreach (var mb in kart.GetComponentsInChildren<MonoBehaviour>(true))
                if (mb != null && mb.GetType().Name == "KartPlayerAnimator") mb.enabled = false;
            return l;
        }

        // Carros especiais: cada um tem o seu lugar (marcador ITM_Lugar na carroçaria, em relação ao lugar do kart clássico):
        // mais à frente / atrás, mais baixo (o tanque só mostra o tronco na escotilha) e mais pequeno nas cabines fechadas.
        static void AjustarLugar(Lugar l, Transform kart)
        {
            Transform m = null;
            foreach (var t in kart.GetComponentsInChildren<Transform>(true))
                if (t.name.StartsWith("ITM_Lugar")) { m = t; break; }
            if (m == null || m.parent == null) return;
            bool absoluto = m.name.StartsWith("ITM_LugarA");
            float e = Mathf.Clamp(m.localScale.x, 0.3f, 2f);
            var c = l.caixa;
            Vector3 tam = new Vector3(c.size.x * e, c.size.y * e, c.size.z * e);
            if (absoluto)
            {
                // o marcador é o fundo / centro da personagem na carroçaria
                Vector3 a = kart.InverseTransformPoint(m.position);
                l.caixa = new Bounds(new Vector3(a.x, a.y + tam.y * 0.5f, a.z), tam);
                l.assento = a; l.modo = 1;
            }
            else
            {
                Vector3 d = kart.InverseTransformPoint(m.position) - kart.InverseTransformPoint(m.parent.position);
                float baixo = c.min.y + d.y;
                l.caixa = new Bounds(new Vector3(c.center.x + d.x, baixo + tam.y * 0.5f, c.center.z + d.z), tam);
                l.modo = 0;   // relativos (Fúria, Tacho, Foguete, Cachorro): como estavam
            }
            int corte = absoluto ? 11 : 10;
            l.pose = m.name.Length > corte ? m.name.Substring(corte) : "";
        }

        // REMAKE: pilotos 10 % maiores dentro do kart (pedido do Augusto)
        public const float EscalaRemake = 1.1f;

        // Cria e senta a personagem "id" no lugar medido.
        public static GameObject Sentar(Lugar l, int id, float ajuste = 1f)
        {
            if (l.atual != null) Object.Destroy(l.atual);
            l.id = id;
            GameObject go = ITMElenco.Criar(id);
            go.name = "Piloto ITM: " + ITMElenco.Nomes[id];
            var rig = go.GetComponent<ITMRig>();
            if (rig != null) rig.Sentar(true);
            foreach (var t in go.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = l.layer;

            var tr = go.transform;
            tr.SetParent(null, false);
            tr.rotation = l.kart.rotation;
            tr.position = l.kart.TransformPoint(l.caixa.center);
            tr.localScale = Vector3.one;
            Bounds cb = LimitesLocal(go, l.kart);
            float s = l.caixa.size.y / Mathf.Max(0.01f, cb.size.y) * ajuste * EscalaRemake;
            tr.localScale = Vector3.one * s;
            cb = LimitesLocal(go, l.kart);
            Vector3 off = new Vector3(l.caixa.center.x - cb.center.x, l.caixa.min.y - cb.min.y, l.caixa.center.z - cb.center.z);
            Vector3 rabo;
            if (l.modo != 0 && l.pose != "banheira" && Rabo(go, rig, l.kart, s, out rabo))
                off = new Vector3(l.assento.x - rabo.x, l.assento.y - rabo.y, l.assento.z - rabo.z);
            tr.position += l.kart.TransformVector(off);
            // 25/12: Dyaze e Vírus — a auréola, as espadas, a capa e os espigões contavam para o tamanho (ficavam pequenos e fora do banco):
            // o lugar mede-se com um piloto de corpo igual e sem acessórios, e a capa dobra-se para trás do banco
            if (id >= 94 && id <= 97)
            {
                var antes = l.atual; l.atual = null; var molde = Sentar(l, 93, ajuste); tr.position = molde.transform.position; tr.rotation = molde.transform.rotation; tr.localScale = molde.transform.lossyScale;
                molde.name = "molde"; molde.transform.SetParent(null, true); molde.SetActive(false); Object.Destroy(molde); l.atual = antes; l.id = id; ITMPele.CapaSentada(go, id);
            }
            tr.SetParent(l.pai, true);
            var inc = go.AddComponent<ITMInclinar>();
            inc.kart = l.kart.GetComponent<KartGame.KartSystems.ArcadeKart>();
            if (l.pose == "banheira") go.AddComponent<ITMBanheira>().gato = id == ITMBanheira.JoaoSujo;
            l.atual = go;
            return go;
        }

        // ponto onde a personagem sentada assenta no banco: entre as duas ancas, menos a grossura da coxa
        static bool Rabo(GameObject go, ITMRig rig, Transform kart, float escala, out Vector3 p)
        {
            p = Vector3.zero;
            if (rig == null || rig.pernaE == null || rig.pernaD == null) return false;
            Vector3 meio = (rig.pernaE.position + rig.pernaD.position) * 0.5f;
            meio -= go.transform.up * (0.085f * escala);
            p = kart.InverseTransformPoint(meio);
            return true;
        }

        public static Transform Procurar(Transform t, string nome)
        {
            if (t.name == nome) return t;
            for (int i = 0; i < t.childCount; i++)
            {
                var r = Procurar(t.GetChild(i), nome);
                if (r != null) return r;
            }
            return null;
        }

        static void Juntar(ref Bounds b, ref bool tem, Bounds mundo, Transform refT)
        {
            Vector3 mn = mundo.min, mx = mundo.max;
            for (int i = 0; i < 8; i++)
            {
                var c = new Vector3((i & 1) == 0 ? mn.x : mx.x, (i & 2) == 0 ? mn.y : mx.y, (i & 4) == 0 ? mn.z : mx.z);
                var p = refT.InverseTransformPoint(c);
                if (!tem) { b = new Bounds(p, Vector3.zero); tem = true; } else b.Encapsulate(p);
            }
        }

        static Bounds LimitesLocal(GameObject go, Transform refT)
        {
            Bounds b = new Bounds(); bool tem = false;
            foreach (var r in go.GetComponentsInChildren<Renderer>()) Juntar(ref b, ref tem, r.bounds, refT);
            return b;
        }
    }
}
