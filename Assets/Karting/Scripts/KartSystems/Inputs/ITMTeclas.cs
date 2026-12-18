using UnityEngine;

namespace KartGame.KartSystems
{
    // REMAKE (18/12/2026): TECLAS À ESCOLHA (Opções > COMANDOS). Cada jogador pode trocar a tecla principal de cada ação;
    // os comandos (gamepad) e as teclas de reserva (Q para o item, setas para o jogador 1 a solo) continuam a funcionar.
    // Fica aqui (assembly KartGame) para o KeyboardInput e o jogo (ITMConducao) lerem a mesma tabela.
    public static class ITMTeclas
    {
        public enum Acao { Acelerar, Travar, Esquerda, Direita, Drift, Salto, Item }
        public static readonly string[] NomesAcao = { "ACELERAR", "TRAVAR / ITEM PARA TRÁS", "VIRAR À ESQUERDA", "VIRAR À DIREITA", "DRIFT / SALTO CARREGADO", "SALTO / TRUQUE", "USAR ITEM / SEGURAR" };
        static readonly KeyCode[] porDefeito1 = { KeyCode.W, KeyCode.S, KeyCode.A, KeyCode.D, KeyCode.LeftShift, KeyCode.Space, KeyCode.E };
        static readonly KeyCode[] porDefeito2 = { KeyCode.UpArrow, KeyCode.DownArrow, KeyCode.LeftArrow, KeyCode.RightArrow, KeyCode.RightShift, KeyCode.RightControl, KeyCode.Return };
        static readonly KeyCode[,] cache = new KeyCode[3, 7];
        static bool lido;

        static string Chave(int j, Acao a) { return "ITM_Tecla_" + j + "_" + (int)a; }
        public static KeyCode PorDefeito(int j, Acao a) { return (j == 2 ? porDefeito2 : porDefeito1)[(int)a]; }

        public static KeyCode Tecla(int j, Acao a)
        {
            j = j == 2 ? 2 : 1;
            if (!lido)
            {
                for (int jj = 1; jj <= 2; jj++)
                    for (int k = 0; k < 7; k++) cache[jj, k] = (KeyCode)PlayerPrefs.GetInt(Chave(jj, (Acao)k), (int)PorDefeito(jj, (Acao)k));
                lido = true;
            }
            return cache[j, (int)a];
        }

        public static void Definir(int j, Acao a, KeyCode k)
        {
            j = j == 2 ? 2 : 1;
            // se a tecla já estava noutra ação (deste ou do outro jogador), as duas trocam
            for (int jj = 1; jj <= 2; jj++)
                for (int x = 0; x < 7; x++)
                    if ((jj != j || x != (int)a) && Tecla(jj, (Acao)x) == k)
                    {
                        PlayerPrefs.SetInt(Chave(jj, (Acao)x), (int)Tecla(j, a)); cache[jj, x] = Tecla(j, a);
                    }
            PlayerPrefs.SetInt(Chave(j, a), (int)k); cache[j, (int)a] = k;
            PlayerPrefs.Save();
        }

        public static void Repor(int j)
        {
            for (int k = 0; k < 7; k++) PlayerPrefs.DeleteKey(Chave(j, (Acao)k));
            lido = false;
        }

        public static bool Tem(int j, Acao a) { return Input.GetKey(Tecla(j, a)); }
        public static bool Carregou(int j, Acao a) { return Input.GetKeyDown(Tecla(j, a)); }
        public static float Eixo(int j) { return (Tem(j, Acao.Direita) ? 1f : 0f) - (Tem(j, Acao.Esquerda) ? 1f : 0f); }

        public static string Nome(KeyCode k)
        {
            switch (k)
            {
                case KeyCode.LeftShift: return "SHIFT ESQ.";
                case KeyCode.RightShift: return "SHIFT DIR.";
                case KeyCode.LeftControl: return "CTRL ESQ.";
                case KeyCode.RightControl: return "CTRL DIR.";
                case KeyCode.LeftAlt: return "ALT";
                case KeyCode.Space: return "ESPAÇO";
                case KeyCode.Return: return "ENTER";
                case KeyCode.KeypadEnter: return "ENTER (NUM.)";
                case KeyCode.UpArrow: return "SETA ↑";
                case KeyCode.DownArrow: return "SETA ↓";
                case KeyCode.LeftArrow: return "SETA ←";
                case KeyCode.RightArrow: return "SETA →";
                case KeyCode.Backspace: return "APAGAR";
                case KeyCode.Tab: return "TAB";
                case KeyCode.Mouse0: return "RATO ESQ.";
                case KeyCode.Mouse1: return "RATO DIR.";
            }
            string s = k.ToString();
            if (s.StartsWith("Alpha")) return s.Substring(5);
            if (s.StartsWith("Keypad")) return "NUM " + s.Substring(6);
            return s.ToUpperInvariant();
        }
        public static string NomeDe(int j, Acao a) { return Nome(Tecla(j, a)); }
    }
}
