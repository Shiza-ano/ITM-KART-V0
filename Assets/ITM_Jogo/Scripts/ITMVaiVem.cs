using UnityEngine;

namespace ITMJogo
{
    // Move um objeto para a frente e para trás ao longo do seu eixo z local (ex.: o metro na ponte).
    public class ITMVaiVem : MonoBehaviour
    {
        public float distancia = 120f;   // percurso total (de -d/2 a +d/2)
        public float velocidade = 10f;   // m/s
        public float pausa = 4f;         // segundos parado em cada ponta
        public float aceleracao = 3f;

        Vector3 origem;
        float pos, v, espera;
        int sentido = 1;

        void Start()
        {
            origem = transform.localPosition;
            pos = -distancia * 0.5f;
        }

        void Update()
        {
            float dt = Time.deltaTime;
            if (espera > 0f) { espera -= dt; return; }
            float alvo = sentido * distancia * 0.5f;
            float falta = Mathf.Abs(alvo - pos);
            // trava antes de chegar à estação
            float travagem = v * v / (2f * aceleracao);
            if (falta <= travagem + 0.05f) v = Mathf.Max(0.6f, v - aceleracao * dt);
            else v = Mathf.Min(velocidade, v + aceleracao * dt);
            pos = Mathf.MoveTowards(pos, alvo, v * dt);
            if (Mathf.Approximately(pos, alvo)) { sentido = -sentido; espera = pausa; v = 0f; }
            transform.localPosition = origem + transform.localRotation * Vector3.forward * pos;
        }
    }
}
