using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // V2.1l MISSÕES DAS PERSONAGENS (pedido dos fãs do Angry Birds Go): cada personagem tem 3 missões que só contam
    // quando corres COM ela. Dão joias: 2 + 3 + 5 = 10 por personagem.
    //   1) faz 3 corridas com ela · 2) fica 3 vezes no pódio com ela · 3) uma missão "de estilo" (depende da personagem):
    //   vencer 2 corridas, acertar 8 ataques, fazer 12 mini-turbos, usar 15 itens ou apanhar 40 moedas.
    // Abre-se no ecrã DESAFIOS (botão MISSÕES) e no mundo do modo história.
    // REMAKE: missões por PILOTO BASE (as skins contam para a base) e 5 por personagem: corridas, pódios, estilo,
    // PODER (usar o poder da personagem) e MESTRE (vencer no DIFÍCIL ou acima). Prémio final: título "FÃ N.º 1 DE …".
    // O ecrã é o separador MISSÕES da CADERNETA (ITMCarreiraUI).
    public static class ITMMissoes
    {
        public enum Tipo { Corridas, Podios, Vitorias, Acertos, MiniTurbos, Itens, Moedas, Poderes, VitoriasDificeis }
        public struct Missao { public Tipo tipo; public int meta, joias; }
        public const int PorPiloto = 5;
        static readonly Tipo[] estilos = { Tipo.Vitorias, Tipo.Acertos, Tipo.MiniTurbos, Tipo.Itens, Tipo.Moedas };
        static readonly int[] metasEstilo = { 2, 8, 12, 15, 40 };
        static readonly string[] etiquetas = { "ESTREIA", "PÓDIO", "ESTILO", "PODER", "MESTRE" };
        public static string Etiqueta(int k) { return etiquetas[Mathf.Clamp(k, 0, etiquetas.Length - 1)]; }

        public static Missao De(int piloto, int k)
        {
            if (k == 0) return new Missao { tipo = Tipo.Corridas, meta = 3, joias = 2 };
            if (k == 1) return new Missao { tipo = Tipo.Podios, meta = 3, joias = 3 };
            if (k == 3) return new Missao { tipo = Tipo.Poderes, meta = 10, joias = 5 };
            if (k == 4) return new Missao { tipo = Tipo.VitoriasDificeis, meta = 3, joias = 10 };
            int e = ((piloto * 7) % estilos.Length + estilos.Length) % estilos.Length;
            return new Missao { tipo = estilos[e], meta = metasEstilo[e], joias = 5 };
        }

        public static string Texto(Missao m, int piloto = -1)
        {
            switch (m.tipo)
            {
                case Tipo.Corridas: return "Faz " + m.meta + " corridas";
                case Tipo.Podios: return "Fica " + m.meta + " vezes no pódio";
                case Tipo.Vitorias: return "Vence " + m.meta + " corridas";
                case Tipo.Acertos: return "Acerta " + m.meta + " ataques nos outros";
                case Tipo.MiniTurbos: return "Faz " + m.meta + " turbos de drift";
                case Tipo.Itens: return "Usa " + m.meta + " itens";
                case Tipo.Poderes: return "Usa " + m.meta + " vezes o poder " + (piloto >= 0 ? ITMPoderes.De(piloto).nome : "da personagem");
                case Tipo.VitoriasDificeis: return "Vence " + m.meta + " corridas no DIFÍCIL ou no INSANO";
                default: return "Apanha " + m.meta + " moedas";
            }
        }

        public static string TituloFa(int p) { return "FÃ N.º 1 DE " + ITMElenco.Nomes[ITMSkins.Base(p)].ToUpperInvariant(); }

        static List<int> bases;
        public static List<int> Bases()
        {
            if (bases == null)
            {
                bases = new List<int>();
                for (int i = 0; i < ITMElenco.Total; i++) if (!ITMSkins.Removido(i) && ITMSkins.Base(i) == i) bases.Add(i);
            }
            return bases;
        }

        static string K(int p, int k) { return "ITM_Mis_" + p + "_" + k; }
        public static int Progresso(int p, int k) { return PlayerPrefs.GetInt(K(ITMSkins.Base(p), k), 0); }
        public static bool Feita(int p, int k) { return PlayerPrefs.GetInt(K(ITMSkins.Base(p), k) + "_ok", 0) == 1; }
        public static int FeitasDe(int p) { int n = 0; for (int k = 0; k < PorPiloto; k++) if (Feita(p, k)) n++; return n; }
        public static int FeitasTotal() { int n = 0; foreach (var p in Bases()) n += FeitasDe(p); return n; }
        public static int MaxTotal { get { return Bases().Count * PorPiloto; } }

        static int Conta(Tipo t, ITMResultado r)
        {
            var s = r.stats;
            bool corrida = r.modo != ITMModo.Modo.ContraRelogio;
            switch (t)
            {
                case Tipo.Corridas: return 1;
                case Tipo.Podios: return corrida && r.lugar >= 1 && r.lugar <= 3 ? 1 : 0;
                case Tipo.Vitorias: return r.Venceu ? 1 : 0;
                case Tipo.VitoriasDificeis: return r.Venceu && r.dificuldade >= 2 ? 1 : 0;
                case Tipo.Acertos: return s != null ? s.acertos : 0;
                case Tipo.MiniTurbos: return s != null ? s.miniTurbos + s.superTurbos + s.ultraTurbos : 0;
                case Tipo.Itens: return s != null ? s.itensUsados : 0;
                case Tipo.Poderes: return s != null ? s.poderes : 0;
                default: return s != null ? s.moedas : 0;
            }
        }

        // chamado no fim de cada corrida (com os desafios), para cada jogador
        public static void FimCorrida(ITMResultado r)
        {
            if (r == null || r.piloto < 0 || r.piloto >= ITMElenco.Total) return;
            int p = ITMSkins.Base(r.piloto);
            for (int k = 0; k < PorPiloto; k++)
            {
                if (Feita(p, k)) continue;
                var m = De(p, k);
                int n = Conta(m.tipo, r);
                if (n <= 0) continue;
                int v = Mathf.Min(m.meta, Progresso(p, k) + n);
                PlayerPrefs.SetInt(K(p, k), v);
                if (v >= m.meta)
                {
                    PlayerPrefs.SetInt(K(p, k) + "_ok", 1);
                    ITMGemas.Ganhar(m.joias, "MISSÃO DE " + ITMElenco.Nomes[p].ToUpperInvariant() + ": " + Texto(m, p));
                    if (FeitasDe(p) == PorPiloto)
                    {
                        ITMProgresso.DesbloquearTitulo("p:" + p);
                        ITMAvisos.Mostrar("MISSÕES COMPLETAS!", "título «" + TituloFa(p) + "»", ITMUI.Laranja);
                    }
                }
            }
            PlayerPrefs.Save();
        }

        public static void Abrir() { ITMCarreiraUI.Abrir(2); }
    }
}
