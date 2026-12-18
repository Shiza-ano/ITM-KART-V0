using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // REMAKE (18/12/2026): Opções > COMANDOS — mudar as teclas de cada jogador (pedido do Augusto).
    // Carrega no botão da ação e depois na tecla nova (ESC cancela). Se a tecla já estava noutra ação, as duas trocam.
    public class ITMComandosUI : MonoBehaviour
    {
        RectTransform palco, corpo;
        int espJ = 0; ITMTeclas.Acao espA; Text espT;
        static System.Array todas;
        static ITMComandosUI inst; static int fechouFrame = -1;
        public static bool Bloqueia { get { return inst != null || Time.frameCount == fechouFrame; } }
        void Awake() { inst = this; }
        void OnDestroy() { if (inst == this) inst = null; fechouFrame = Time.frameCount; }

        public static void Abrir()
        {
            Canvas cv;
            var p = ITMUI.NovoCanvas("UI Comandos", 70, out cv);
            var ui = cv.gameObject.AddComponent<ITMComandosUI>();
            ui.palco = p;
            ITMEstiloUI.Fundo(p, ITMUI.AzulTurbo);
            var t = ITMUI.Txt(p, "Titulo", "COMANDOS", 64, ITMUI.Branco, TextAnchor.MiddleLeft);
            t.font = ITMUI.FonteTitulo; ITMUI.Pos(t.rectTransform, 70, 30, 900, 120); ITMUI.Sombra(t, ITMUI.AzulEscuro, 6f);
            var s = ITMUI.Txt(p, "Sub", "carrega numa ação e depois na tecla nova · ESC cancela · se a tecla já estiver noutra ação, trocam", 26, ITMUI.AzulCeu, TextAnchor.MiddleLeft);
            ITMUI.Pos(s.rectTransform, 72, 118, 1850, 160);
            var f = ITMUI.Botao(p, "Voltar", "Sprites/hexagono", ITMUI.Laranja, "VOLTAR", 34, ITMUI.AzulEscuro, () => { ITMSons.Passar(); Destroy(cv.gameObject); });
            ITMUI.PosC((RectTransform)f.transform, 960, 1022, 300, 76);
            ui.Desenhar();
        }

        void Desenhar()
        {
            if (corpo != null) Destroy(corpo.gameObject);
            corpo = ITMUI.Novo(palco, "Corpo"); ITMUI.Pos(corpo, 0, 180, 1920, 970);
            for (int j = 1; j <= 2; j++)
            {
                int jj = j;
                float x0 = j == 1 ? 80 : 990;
                var pn = ITMEstiloUI.Painel(corpo, x0, 0, x0 + 850, 770, j == 1 ? ITMUI.Laranja : ITMUI.AzulTurbo);
                var tt = ITMUI.Txt(pn.transform, "J", "JOGADOR " + j, 40, j == 1 ? ITMUI.Laranja : ITMUI.AzulTurbo, TextAnchor.MiddleLeft);
                tt.font = ITMUI.FonteTitulo; ITMUI.Local(tt.rectTransform, -120, 330, 520, 60);
                var rp = ITMUI.Botao(pn.transform, "Repor", "Sprites/pilula", ITMUI.Azul, "REPOR", 24, ITMUI.Branco, () => { ITMTeclas.Repor(jj); ITMSons.Clique(); Desenhar(); });
                ITMUI.Local((RectTransform)rp.transform, 310, 330, 160, 54);
                for (int a = 0; a < 7; a++)
                {
                    var ac = (ITMTeclas.Acao)a;
                    float y = 240 - a * 82;
                    var nm = ITMUI.Txt(pn.transform, "A" + a, ITMTeclas.NomesAcao[a], 26, ITMUI.Branco, TextAnchor.MiddleLeft);
                    ITMUI.Local(nm.rectTransform, -170, y, 440, 60); ITMUI.UmaLinha(nm, 26, 14);
                    var b = ITMUI.Botao(pn.transform, "K" + a, "Sprites/botao", ITMUI.Amarelo, ITMTeclas.NomeDe(j, ac), 28, ITMUI.AzulEscuro, null);
                    var bt = ITMUI.TextoDe(b);
                    b.onClick.AddListener(() => { espJ = jj; espA = ac; espT = bt; bt.text = "CARREGA NUMA TECLA..."; ITMSons.Clique(); });
                    ITMUI.Local((RectTransform)b.transform, 230, y, 320, 64); ITMUI.UmaLinha(bt, 28, 12);
                }
                var cm = ITMUI.Txt(pn.transform, "Comando", "COMANDO " + j + ":  A acelera · X trava · manípulo vira · RB/LB drift · Y salto · B item", 22, ITMUI.AzulCeu, TextAnchor.MiddleCenter);
                ITMUI.Local(cm.rectTransform, 0, -345, 800, 40); ITMUI.UmaLinha(cm, 22, 12);
            }
        }

        void Update()
        {
            if (espJ == 0) { if (Input.GetKeyDown(KeyCode.Escape)) { Destroy(gameObject); } return; }
            if (!Input.anyKeyDown) return;
            if (Input.GetKeyDown(KeyCode.Escape)) { espJ = 0; Desenhar(); return; }
            if (todas == null) todas = System.Enum.GetValues(typeof(KeyCode));
            foreach (KeyCode k in todas)
            {
                if (k == KeyCode.None || k == KeyCode.Escape || k == KeyCode.Mouse0 || (k >= KeyCode.JoystickButton0)) continue;
                if (Input.GetKeyDown(k))
                {
                    ITMTeclas.Definir(espJ, espA, k);
                    espJ = 0; ITMSons.Compra(); Desenhar();
                    return;
                }
            }
        }
    }
}
