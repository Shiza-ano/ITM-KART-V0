using ITMPersonagens;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // v0.9o: cartão do BOSS ao estilo do Angry Birds Go — no início da corrida entra de lado com a cara dele em grande,
    // o nome e a frase de quem está no auge; quando perde, volta a aparecer caído (de lado, cinzento) com a frase de derrota.
    public class ITMCartaoBoss : MonoBehaviour
    {
        RectTransform cartao;
        float t;
        bool derrota;
        const float Dur = 4.2f;

        public static void Mostrar(bool derrota)
        {
            if (ITMTacasAB.EventoAtivo < 0 && !ITMHistoria.EmDesbloqueio) return;
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI CartaoBoss", 60, out cv);
            var c = cv.gameObject.AddComponent<ITMCartaoBoss>();
            c.derrota = derrota;
            c.Montar(palco);
        }

        void Montar(RectTransform palco)
        {
            var tc = ITMTacasAB.Ativa;
            int t_ = Mathf.Clamp(ITMTacasAB.TacaAtiva, 0, ITMTacasAB.FraseInicio.Length - 1);
            var cor = ITMUI.Hex(tc.cor);
            var p = ITMUI.Img(palco, "Cartao", "Sprites/painel", derrota ? ITMUI.Hex("3a3d44") : ITMUI.Hex("12164a"));
            cartao = p.rectTransform; ITMUI.PosC(cartao, 1420, derrota ? 300 : 760, 860, 300);
            ITMUI.Contorno(p, derrota ? ITMUI.Hex("9a9aa0") : cor, 6f);
            ITMUI.Sombra(p, new Color(0, 0, 0, 0.5f), 10f);
            var faixa = ITMUI.Img(cartao, "Faixa", "Sprites/painel", derrota ? ITMUI.Hex("6b6f78") : cor);
            ITMUI.Local(faixa.rectTransform, 90, 118, 560, 62);
            string rotulo = ITMHistoria.EmDesbloqueio ? (derrota ? "DERROTADO: " : (ITMHistoria.EmPistaBoss ? "BOSS: " : "RONDA " + (ITMHistoria.RondaAtual + 1) + "/3: ")) : (derrota ? "DERROTADO: " : "BOSS: ");
            var nome = ITMUI.Txt(faixa.transform, "Nome", rotulo + tc.boss, 34, Color.white, TextAnchor.MiddleCenter);
            ITMUI.Encher(nome.rectTransform); ITMUI.Contorno(nome, ITMUI.AzulEscuro, 3f); ITMUI.UmaLinha(nome, 34, 18);
            var cara = ITMUI.Img(cartao, "Cara", null, derrota ? new Color(0.65f, 0.65f, 0.7f) : Color.white); cara.preserveAspect = true;
            cara.sprite = ITMUI.Spr("Caras/" + tc.piloto.ToString("00") + "_" + ITMElenco.Ficheiros[tc.piloto]);
            ITMUI.Local(cara.rectTransform, -300, derrota ? -10 : 10, 290, 290);
            if (derrota) cara.rectTransform.localRotation = Quaternion.Euler(0, 0, -28f);
            string fr = ITMHistoria.EmDesbloqueio ? ITMHistoria.FraseRival(derrota) : (derrota ? ITMTacasAB.FraseDerrota[t_] : ITMTacasAB.FraseInicio[t_]);
            var frase = ITMUI.Txt(cartao, "Frase", "“" + fr + "”", 34, Color.white, TextAnchor.MiddleLeft);
            ITMUI.Local(frase.rectTransform, 110, -20, 560, 170); ITMUI.Contorno(frase, ITMUI.AzulEscuro, 2f);
            cartao.anchoredPosition += new Vector2(1000f, 0f);
            if (!derrota) ITMSons.Erro(); else ITMSons.Fanfarra();
        }

        void Update()
        {
            t += Time.unscaledDeltaTime;
            if (cartao == null) return;
            float entra = Mathf.Clamp01(t / 0.35f), sai = Mathf.Clamp01((t - (Dur - 0.4f)) / 0.4f);
            float x = 1420f + 1000f * (1f - Mathf.SmoothStep(0f, 1f, entra)) + 1100f * Mathf.SmoothStep(0f, 1f, sai);
            cartao.anchoredPosition = new Vector2(x, cartao.anchoredPosition.y);
            float tremer = derrota ? 0f : Mathf.Sin(t * 30f) * 2f * Mathf.Clamp01(1f - t);
            cartao.localRotation = Quaternion.Euler(0, 0, (derrota ? -4f : 3f) + tremer);
            if (t > Dur) Destroy(gameObject);
        }
    }
}
