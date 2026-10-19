using System.Collections.Generic;
using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // Placa de turbo no chão (substitui as rampas, que só davam saltos e bugs).
    // As setas brilham a correr para a frente; quem passa por cima ganha um turbo.
    public class ITMPlacaTurbo : MonoBehaviour
    {
        public Renderer[] setas;
        readonly Dictionary<ArcadeKart, float> ultima = new Dictionary<ArcadeKart, float>();
        MaterialPropertyBlock mpb;

        void Update()
        {
            if (setas == null) return;
            if (mpb == null) mpb = new MaterialPropertyBlock();
            for (int i = 0; i < setas.Length; i++)
            {
                if (setas[i] == null) continue;
                float k = Mathf.Repeat(Time.time * 2.2f - i * 0.25f, 1f);
                float b = Mathf.Lerp(0.35f, 2.2f, Mathf.Pow(1f - k, 3f));
                var c = new Color(1f, 0.62f, 0.1f) * b;
                mpb.SetColor("_EmissionColor", c);
                setas[i].SetPropertyBlock(mpb);
            }
        }

        void OnTriggerEnter(Collider other)
        {
            var k = other.GetComponentInParent<ArcadeKart>();
            if (k == null) return;
            float t;
            if (ultima.TryGetValue(k, out t) && Time.time - t < 1f) return;
            ultima[k] = Time.time;
            ITMMoeda.Turbo(k, 8f, 1.3f, "placa");
            if (ITMPista.EJogador(k)) { ITMPista.Mensagem("TURBO!"); ITMSons.Caixa(); }
        }
    }
}
