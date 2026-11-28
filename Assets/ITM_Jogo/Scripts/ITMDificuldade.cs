using UnityEngine;

namespace ITMJogo
{
    // Dificuldade (escolhida antes de cada corrida) e prémio em moedas no fim.
    // v0.6.4 "cilindrada" (como no Mario Kart): a dificuldade muda a velocidade máxima de TODOS (jogadores e bots).
    // Os karts andam todos à mesma velocidade (± 2-8 %): o que os distingue é aceleração, mini-turbo, drift e resposta.
    public static class ITMDificuldade
    {
        public const string Chave = "ITM_Dificuldade";
        public static readonly string[] Nomes = { "FÁCIL", "NORMAL", "DIFÍCIL", "INSANO" };
        static readonly float[] acelBots = { 5.6f, 6.6f, 7.6f, 8.6f };   // v0.6: aceleração mais natural (como os karts dos jogadores)
        static readonly float[] viragemBots = { 4.0f, 4.2f, 4.4f, 4.6f };   // V2.1o: no INSANO viravam 4,9 (melhor que qualquer kart: máx. 4,6)
        public static readonly float[] Multiplicador = { 0.6f, 1f, 1.6f, 2.4f };
        // prémio base por lugar (1.º, 2.º, ...); multiplicado pela dificuldade
        static readonly int[] premioBase = { 180, 130, 90, 60, 40, 25 };   // v0.9o: +50 % (a garagem passou a usar as moedas a sério)

        public static int Atual
        {
            get
            {
                // v0.9o: nas TAÇAS a dificuldade é fixa (sobe de taça para taça); fora delas escolhe-se no ecrã dos mapas
                if (ITMHistoria.Ativo) return ITMHistoria.Dificuldade;   // V2.1: a história tem a dificuldade de cada bioma
                int dEv; if (ITMEventoSemana.Dificuldade(out dEv)) return dEv;   // V2.1l: evento "BOTS INSANOS"
                if (ITMTacasAB.EventoAtivo >= 0) return ITMTacasAB.Dificuldade(ITMTacasAB.TacaAtiva);
                return Mathf.Clamp(PlayerPrefs.GetInt(Chave, 1), 0, Nomes.Length - 1);
            }
            set { PlayerPrefs.SetInt(Chave, Mathf.Clamp(value, 0, Nomes.Length - 1)); PlayerPrefs.Save(); }
        }

        // velocidade máxima de todos os karts em cada dificuldade (km/h no conta-quilómetros)
        public static readonly float[] Cilindrada = { 105f, 120f, 135f, 150f };   // v0.6.4b: +10-15 km/h (estava lento)
        public static float KmhClasse { get { return Cilindrada[Atual]; } }
        public static float KmhBots { get { return KmhClasse * FatorBots; } }
        // os bots andam quase à velocidade da classe (antes iam de 86 % a 112 %: diferenças grandes demais)
        static readonly float[] fatorBots = { 0.90f, 0.95f, 0.98f, 1.0f };   // V2.1o: no INSANO os bots já não passam o teu kart (eram 1,01 × ritmo até 1,09)
        static readonly float[] fatorAcelBots = { 0.9f, 1f, 1.06f, 1.12f };   // V2.1o: era 1,12 / 1,25
        public static float FatorBots { get { return fatorBots[Atual] * Ritmo; } }
        // v0.9o RITMO JUSTO (entre corridas, nunca a meio): 3 derrotas seguidas fora do pódio → bots 2 % mais lentos;
        // 3 vitórias seguidas → 2 % mais rápidos; no máximo ±8 % em cada dificuldade. Nada de "acelerar do nada" na corrida.
        public static float Ritmo { get { return 1f + Mathf.Clamp(PlayerPrefs.GetFloat("ITM_Ritmo_" + Atual, 0f), -0.08f, 0.03f); } }   // V2.1o: para cima no máximo +3 %
        public static void Resultado(int lugar)
        {
            string k = "ITM_RitmoSeq_" + Atual;
            int seq = PlayerPrefs.GetInt(k, 0);   // > 0 vitórias seguidas · < 0 derrotas seguidas
            if (lugar == 1) seq = seq > 0 ? seq + 1 : 1; else if (lugar > 3) seq = seq < 0 ? seq - 1 : -1; else seq = 0;
            float r = PlayerPrefs.GetFloat("ITM_Ritmo_" + Atual, 0f);
            if (seq >= 3) { r += 0.02f; seq = 0; }
            if (seq <= -3) { r -= 0.02f; seq = 0; }
            PlayerPrefs.SetFloat("ITM_Ritmo_" + Atual, Mathf.Clamp(r, -0.08f, 0.08f));
            PlayerPrefs.SetInt(k, seq);
        }
        public static float FatorAcelBots { get { return fatorAcelBots[Atual]; } }
        public static float AcelBots { get { return acelBots[Atual]; } }
        public static float ViragemBots { get { return viragemBots[Atual]; } }

        public static int Premio(int lugar)
        {
            int i = Mathf.Clamp(lugar - 1, 0, premioBase.Length - 1);
            return Mathf.RoundToInt(premioBase[i] * Multiplicador[Atual]);
        }
    }
}
