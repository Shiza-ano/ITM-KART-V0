using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // v0.9o RECOMPENSA DIÁRIA: abrir o jogo uma vez por dia dá moedas, a crescer até ao 7.º dia seguido.
    // Falhar um dia volta ao dia 1. Depois do dia 7 recomeça (mantém-se o prémio grande a cada 7 dias seguidos).
    //   dia: 1 → 100 · 2 → 150 · 3 → 200 · 4 → 300 · 5 → 400 · 6 → 500 · 7 → 1000
    public class ITMDiaria : MonoBehaviour
    {
        public static readonly int[] Premios = { 100, 150, 200, 300, 400, 500, 1000 };
        const string ChaveData = "ITM_Diaria_Data", ChaveDia = "ITM_Diaria_Dia";
        public System.Action aoFechar;

        static int Hoje() { var d = System.DateTime.Now.Date; return d.Year * 10000 + d.Month * 100 + d.Day; }
        static System.DateTime Data(int v) { return new System.DateTime(v / 10000, (v / 100) % 100, v % 100); }

        public static bool Disponivel { get { return PlayerPrefs.GetInt(ChaveData, 0) != Hoje(); } }

        // em que dia da série está hoje (0..6): continua se recebeu ontem, senão volta ao 0
        public static int DiaDeHoje()
        {
            int ult = PlayerPrefs.GetInt(ChaveData, 0), dia = PlayerPrefs.GetInt(ChaveDia, -1);
            if (ult == 0 || dia < 0) return 0;
            if (ult == Hoje()) return dia;
            double dias;
            try { dias = (System.DateTime.Now.Date - Data(ult)).TotalDays; } catch (System.Exception) { return 0; }
            return dias <= 1.01 ? (dia + 1) % Premios.Length : 0;
        }

        public static ITMDiaria Abrir()
        {
            Canvas cv;
            ITMUI.NovoCanvas("UI Diaria", 45, out cv);
            var d = cv.gameObject.AddComponent<ITMDiaria>();
            d.Montar(cv);
            return d;
        }

        Button receber;
        Text tBotao;
        int dia;

        void Montar(Canvas cv)
        {
            var palco = (RectTransform)cv.transform.Find("Palco");
            var escuro = ITMUI.Img(cv.transform, "Escuro", null, new Color(0.02f, 0.03f, 0.12f, 0.8f));
            ITMUI.Encher(escuro.rectTransform); escuro.raycastTarget = true; escuro.rectTransform.SetAsFirstSibling();
            var painel = ITMEstiloUI.Painel(palco, 210, 210, 1710, 870, ITMUI.Amarelo);
            var fita = ITMUI.Img(palco, "Fita", "Sprites/pilula", ITMUI.Amarelo);
            ITMUI.PosC(fita.rectTransform, 960, 215, 760, 96); fita.pixelsPerUnitMultiplier = 128f / 96f;
            fita.rectTransform.localRotation = Quaternion.Euler(0, 0, -2f);
            ITMUI.Contorno(fita, ITMUI.AzulEscuro, 5f);
            var tf = ITMUI.Txt(fita.rectTransform, "T", "PRÉMIO DIÁRIO", 56, ITMUI.AzulEscuro, TextAnchor.MiddleCenter);
            ITMUI.Encher(tf.rectTransform);
            var sub = ITMUI.Txt(palco, "Sub", "Volta todos os dias seguidos: o prémio cresce até ao 7.º dia!", 30, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(sub.rectTransform, 960, 310, 1400, 44); ITMUI.Contorno(sub, ITMUI.AzulEscuro, 2f);

            dia = DiaDeHoje();
            for (int i = 0; i < Premios.Length; i++)
            {
                bool feito = i < dia, hoje = i == dia, grande = i == Premios.Length - 1;
                float x = 960 + (i - 3) * 196;
                var c = ITMUI.Img(palco, "Dia" + i, "Sprites/painel", feito ? ITMUI.Hex("2BA84A") : hoje ? ITMUI.Laranja : new Color(0.118f, 0.133f, 0.250f, 0.95f));
                ITMUI.PosC(c.rectTransform, x, 520, grande ? 184 : 172, grande ? 290 : 260);
                c.pixelsPerUnitMultiplier = 1.5f;
                ITMUI.Contorno(c, hoje ? ITMUI.Amarelo : ITMUI.AzulEscuro, hoje ? 6f : 3f);
                var td = ITMUI.Txt(c.transform, "D", "DIA " + (i + 1), 30, feito || hoje ? Color.white : new Color(1, 1, 1, 0.7f), TextAnchor.MiddleCenter);
                ITMUI.Local(td.rectTransform, 0, grande ? 110 : 96, 160, 40); ITMUI.Contorno(td, ITMUI.AzulEscuro, 2f);
                var m = ITMUI.Img(c.transform, "Moeda", "Sprites/moeda", Color.white); m.preserveAspect = true;
                ITMUI.Local(m.rectTransform, 0, 10, grande ? 110 : 84, grande ? 110 : 84);
                var tv = ITMUI.Txt(c.transform, "V", Premios[i].ToString(), grande ? 44 : 38, ITMUI.Amarelo, TextAnchor.MiddleCenter);
                ITMUI.Local(tv.rectTransform, 0, grande ? -92 : -80, 170, 50); ITMUI.Contorno(tv, ITMUI.AzulEscuro, 3f);
                if (feito)
                {
                    var ok = ITMUI.Txt(c.transform, "Ok", "✔", 70, Color.white, TextAnchor.MiddleCenter);
                    ITMUI.Local(ok.rectTransform, 0, 10, 120, 100); ITMUI.Contorno(ok, ITMUI.Hex("1d6a1c"), 4f);
                }
                if (hoje) c.gameObject.AddComponent<ITMPulsar>();
            }

            bool disp = Disponivel;
            receber = ITMUI.Botao(palco, "Receber", "Sprites/hexagono", disp ? ITMUI.Hex("3cc43a") : ITMUI.Hex("6b7486"),
                                  disp ? "RECEBER " + Premios[dia] : "VOLTA AMANHÃ", 44, Color.white, Receber);
            ITMUI.PosC((RectTransform)receber.transform, 960, 770, 440, 110);
            tBotao = ITMUI.TextoDe(receber);
            ITMUI.Contorno(tBotao, ITMUI.AzulEscuro, 3f);
            var fechar = ITMUI.Botao(palco, "Fechar", "Sprites/hexagono", ITMUI.Laranja, "FECHAR", 30, ITMUI.AzulEscuro, Fechar);
            ITMUI.PosC((RectTransform)fechar.transform, 1500, 790, 240, 76);
        }

        void Receber()
        {
            if (!Disponivel) { Fechar(); return; }
            int premio = Premios[dia];
            ITMLoja.Ganhar(premio);
            PlayerPrefs.SetInt(ChaveData, Hoje());
            PlayerPrefs.SetInt(ChaveDia, dia);
            PlayerPrefs.Save();
            ITMSons.Fanfarra();
            ITMAvisos.Mostrar("PRÉMIO DIÁRIO: +" + premio + " MOEDAS", dia == Premios.Length - 1 ? "7 dias seguidos! Amanhã recomeça no dia 1." : "Volta amanhã para o dia " + (dia + 2) + " (" + Premios[dia + 1] + " moedas).", ITMUI.Amarelo);
            Fechar();
        }

        void Update() { if (Input.GetKeyDown(KeyCode.Escape)) Fechar(); else if (Input.GetKeyDown(KeyCode.Return)) Receber(); }

        public void Fechar()
        {
            if (aoFechar != null) aoFechar();
            Destroy(gameObject);
        }
    }

    // faz um elemento da UI pulsar devagar (o dia de hoje no prémio diário)
    public class ITMPulsar : MonoBehaviour
    {
        void Update() { transform.localScale = Vector3.one * (1f + 0.05f * Mathf.Sin(Time.unscaledTime * 4f)); }
    }
}
