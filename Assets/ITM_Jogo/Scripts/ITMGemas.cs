using UnityEngine;

namespace ITMJogo
{
    // V2.1 JOIAS (antes "gemas"): a moeda rara do jogo, ganha-se SÓ a jogar a história e os eventos (não há compras com
    // dinheiro). Sistema pensado para ser justo: dá para ter tudo o que importa só a jogar; as joias servem para atalhos e
    // para o que é cosmético.
    //   GANHAR (máximo da história ≈ 270):
    //     · 1 joia a cada 3 estrelas novas numa pista (24 pistas × 4 = 96)
    //     · 3 por personagem desbloqueado (23 × 3 = 69)
    //     · 10 por cada boss de bioma vencido (6 × 10 = 60)
    //     · 15 por ter as 48 estrelas de um bioma (6 × 15 = 90)
    //     · 2 por semana completa do evento de equipas · 1 por dia com os 3 desafios do dia feitos
    //   GASTAR:
    //     · DOURADO de um kart no nível LENDA (+4 km/h): Comum 4 · Raro 5 · Épico 6 · Lendário 8 · Celestial 10
    //     · SKINS de personagem: 6 + 2 × raridade da personagem base (6 a 18)
    //     · KART antes do tempo (sem esperar pela história): Comum 12 · Raro 18 · Épico 26 · Lendário 40 (a Coroa não se compra)
    //     · TROCA: 5 joias = 1 000 moedas (para os gomos)
    public static class ITMGemas
    {
        const string Chave = "ITM_Gemas";
        public static readonly int[] PrecoDourado = { 4, 5, 5, 6, 8, 9, 10 };   // V2.1s: 7 raridades (como as personagens)
        public static readonly int[] PrecoKart = { 12, 18, 22, 26, 33, 40, -1 };
        public const int PorEvento = 1, PorBoss = 10, PorSemanaEquipas = 2, PorPersonagem = 3, PorBiomaPerfeito = 15, PorDiaDesafios = 1;
        public const int TrocaJoias = 5, TrocaMoedas = 1000;

        public static int Gemas
        {
            get { return PlayerPrefs.GetInt(Chave, 0); }
            private set { PlayerPrefs.SetInt(Chave, Mathf.Max(0, value)); PlayerPrefs.Save(); }
        }
        public static int Joias { get { return Gemas; } }
        public static void AdmDefinir(int n) { Gemas = n; }   // V2.1p: painel de admin (separador GERAL)

        public static string Nome(int n) { return n == 1 ? "JOIA" : "JOIAS"; }

        public static void Ganhar(int n, string porque)
        {
            if (n <= 0) return;
            Gemas = Gemas + n;
            ITMAvisos.Mostrar("+" + n + " " + Nome(n), porque + " · tens " + Gemas, ITMUI.Hex("3FE0D0"));
            if (PlayerPrefs.GetInt("ITM_DicaJoias", 0) == 0)   // V2.1l: a 1.ª joia explica para que servem
            {
                PlayerPrefs.SetInt("ITM_DicaJoias", 1);
                ITMAvisos.Mostrar("PARA QUE SERVEM AS JOIAS?", "compram KARTS, DOURADOS e SKINS · ganham-se no MODO HISTÓRIA, nas MISSÕES e no EVENTO DA SEMANA", ITMUI.Hex("3FE0D0"));
            }
        }

        public static void DefinirGemas(int n) { Gemas = n; }   // modo admin

        public static bool Gastar(int n)
        {
            if (n < 0 || Gemas < n) return false;
            Gemas = Gemas - n;
            return true;
        }

        public static int Preco(int raridadeKart) { return PrecoDourado[Mathf.Clamp(raridadeKart, 0, PrecoDourado.Length - 1)]; }
        public static int PrecoDoKart(int raridadeKart) { return PrecoKart[Mathf.Clamp(raridadeKart, 0, PrecoKart.Length - 1)]; }
        public static int PrecoSkin(int idPersonagem) { return 6 + 2 * (int)ITMClasses.RaridadeDe(idPersonagem); }

        // os comandos de ADM do dourado continuam a abrir tudo
        public static bool DouradoComprado(string kartId)
        {
            return PlayerPrefs.GetInt("ITM_OuroG_" + kartId, 0) == 1 || ITMProgresso.Flag("adm_kartouro") || ITMProgresso.Flag("adm_karts");
        }

        public static bool ComprarDourado(string kartId, int raridadeKart)
        {
            if (DouradoComprado(kartId)) return true;
            if (!Gastar(Preco(raridadeKart))) return false;
            PlayerPrefs.SetInt("ITM_OuroG_" + kartId, 1);
            PlayerPrefs.Save();
            return true;
        }

        // 5 joias → 1 000 moedas
        public static bool Trocar()
        {
            if (!Gastar(TrocaJoias)) return false;
            ITMLoja.Ganhar(TrocaMoedas);
            PlayerPrefs.Save();
            return true;
        }

        // 1 joia por dia com os 3 desafios do dia feitos (chamado no fim de cada corrida)
        public static void VerDesafiosDoDia()
        {
            int feitos = 0, total = 0;
            foreach (var d in ITMDesafios.DoDia()) { total++; if (d.feito) feitos++; }
            if (total == 0 || feitos < total) return;
            string hoje = System.DateTime.Now.ToString("yyyyMMdd");
            if (PlayerPrefs.GetString("ITM_JoiaDia", "") == hoje) return;
            PlayerPrefs.SetString("ITM_JoiaDia", hoje);
            Ganhar(PorDiaDesafios, "os 3 desafios de hoje");
        }
    }
}
