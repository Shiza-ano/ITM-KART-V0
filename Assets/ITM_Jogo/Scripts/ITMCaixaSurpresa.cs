using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // Caixa "?" : dá um prémio ao calhas (turbo, super turbo ou moedas) e volta a aparecer.
    public class ITMCaixaSurpresa : MonoBehaviour
    {
        public float reaparecer = 5f;

        Renderer[] rends;
        Collider col;
        float escondidaT;
        Vector3 basePos;
        float fase;

        void Awake()
        {
            rends = GetComponentsInChildren<Renderer>();
            col = GetComponent<Collider>();
            basePos = transform.position;
            fase = Random.value * 6f;
        }

        void Update()
        {
            if (ITMPerto.Longe(basePos, 90f) && escondidaT <= 0f) return;   // v0.6.4: longe da câmara não roda
            transform.Rotate(20f * Time.deltaTime, 70f * Time.deltaTime, 0f, Space.Self);
            transform.position = basePos + Vector3.up * Mathf.Sin(Time.time * 2.2f + fase) * 0.25f;
            if (escondidaT > 0f)
            {
                escondidaT -= Time.deltaTime;
                float s = escondidaT < 0.4f ? 1f - escondidaT / 0.4f : 0f;
                transform.localScale = Vector3.one * Mathf.Max(0.01f, s);
                if (escondidaT <= 0f) { Mostrar(true); transform.localScale = Vector3.one; }
                else if (escondidaT < 0.4f) Mostrar(true, false);
            }
        }

        void Mostrar(bool m, bool comColisao = true)
        {
            foreach (var r in rends) r.enabled = m;
            if (col) col.enabled = m && comColisao;
        }

        void OnTriggerEnter(Collider other)
        {
            if (escondidaT > 0f) return;
            var k = other.GetComponentInParent<ArcadeKart>();
            if (k == null) return;
            bool jogador = ITMPista.EJogador(k);
            var itens = k.GetComponent<ITMItens>();
            if (itens != null)
            {
                // dá um power-up (se ainda não tiver um); no contra-relógio só dá um pequeno turbo
                if (ITMModo.ContraRelogio) ITMMoeda.Turbo(k, 3f, 0.8f, "caixa");
                else if (!itens.Ocupado)
                {
                    int pos = 1, total = 1;
                    if (ITMPista.Atual != null)
                    {
                        var cl = ITMPista.Atual.Classificacao();
                        pos = cl.IndexOf(k) + 1; total = cl.Count;
                    }
                    var item = ITMItens.SortearPara(k, pos, total);   // REMAKE: posição + distância ao 1.º
                    itens.Receber(item);
                    if (jogador) ITMPista.Mensagem(ITMItens.Nome(item) + "!");
                }
                // V2.1 (tester): quem já tem item NÃO ganha turbo (guardar o item dava um turbo grátis a cada caixa)
                Mostrar(false);
                escondidaT = reaparecer;
                return;
            }
            float r = Random.value;
            if (r < 0.55f)
            {
                ITMMoeda.Turbo(k, 8f, 2f, "caixa");
                if (jogador) ITMPista.Mensagem("TURBO!");
            }
            else if (r < 0.8f)
            {
                ITMMoeda.Turbo(k, 4f, 1.2f, "caixa");
                ITMPista.ApanhouMoeda(k, 3);
                if (jogador) ITMPista.Mensagem("+3 MOEDAS!");
            }
            else
            {
                ITMMoeda.Turbo(k, 14f, 2.8f, "caixa");
                if (jogador) ITMPista.Mensagem("SUPER TURBO!!");
            }
            if (jogador) ITMSons.Caixa();
            Mostrar(false);
            escondidaT = reaparecer;
        }
    }
}
