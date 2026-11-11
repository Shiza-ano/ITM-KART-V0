using System;
using System.Collections.Generic;
using ITMPersonagens;
using UnityEngine;

namespace ITMJogo
{
    // v0.9o A JORNADA (o que faz voltar todos os dias), feita a partir da simulação dos 100 jogadores:
    //  - 1.ª VITÓRIA DO DIA: +300 moedas;
    //  - QUILÓMETROS DE CADA KART: cada corrida soma os km da pista ao kart da garagem; a cada 20 km ganha-se um GOMO
    //    GRÁTIS (gasta-se em qualquer kart, na garagem, em vez das moedas);
    //  - MAPA DA SEMANA: um mapa por semana com os PRÉMIOS A DOBRAR; 5 pódios nele dão +1 500 moedas e +500 XP do passe;
    //  - PASSE DO MÊS (grátis): 30 níveis de 1 000 XP (100/70/50/30 XP por corrida, +200 por desafio feito); cada nível dá
    //    um prémio e a cada 5 há um grande (gomos grátis, um emote, um piloto, a versão prateada, um kart). Recomeça todos
    //    os meses.
    public static class ITMJornada
    {
        static string Hoje { get { return DateTime.Now.ToString("yyyyMMdd"); } }
        static string Mes { get { return DateTime.Now.ToString("yyyyMM"); } }
        public static int Semana
        {
            get
            {
                var d = DateTime.Now;
                var cal = System.Globalization.CultureInfo.InvariantCulture.Calendar;
                return d.Year * 100 + cal.GetWeekOfYear(d, System.Globalization.CalendarWeekRule.FirstFourDayWeek, DayOfWeek.Monday);
            }
        }
        static readonly string[] NomesMes = { "JANEIRO", "FEVEREIRO", "MARÇO", "ABRIL", "MAIO", "JUNHO", "JULHO", "AGOSTO", "SETEMBRO", "OUTUBRO", "NOVEMBRO", "DEZEMBRO" };
        public static string NomeMes { get { return NomesMes[DateTime.Now.Month - 1]; } }

        // ------------------------------------------------------------ 1.ª vitória do dia
        public const int BonusVitoriaDia = 300;
        public static bool VitoriaDoDiaPorGanhar { get { return PlayerPrefs.GetString("ITM_VitDia", "") != Hoje; } }

        // ------------------------------------------------------------ gomos grátis
        public static int GomosGratis
        {
            get { return PlayerPrefs.GetInt("ITM_GomosGratis", 0); }
            set { PlayerPrefs.SetInt("ITM_GomosGratis", Mathf.Max(0, value)); PlayerPrefs.Save(); }
        }
        public static bool UsarGomoGratis() { if (GomosGratis <= 0) return false; GomosGratis = GomosGratis - 1; return true; }

        // ------------------------------------------------------------ quilómetros de cada kart
        public const float KmPorGomo = 20f;
        public static float Km(string kartId) { return PlayerPrefs.GetFloat("ITM_KmKart_" + kartId, 0f); }
        public static float KmTotal { get { return PlayerPrefs.GetFloat("ITM_KmTotal", 0f); } }
        // falta quanto (km) para o próximo gomo grátis
        public static float KmParaGomo { get { return KmPorGomo - Mathf.Repeat(KmTotal, KmPorGomo); } }

        static int SomarKm(string kartId, float km)
        {
            if (km <= 0f) return 0;
            float antes = KmTotal, depois = antes + km;
            PlayerPrefs.SetFloat("ITM_KmTotal", depois);
            if (!string.IsNullOrEmpty(kartId)) PlayerPrefs.SetFloat("ITM_KmKart_" + kartId, Km(kartId) + km);
            int gomos = Mathf.FloorToInt(depois / KmPorGomo) - Mathf.FloorToInt(antes / KmPorGomo);
            if (gomos > 0) GomosGratis = GomosGratis + gomos;
            return gomos;
        }

        // comprimento da corrida que acabou de se fazer (km)
        static float KmDaCorrida()
        {
            var p = ITMPista.Atual;
            if (p == null || p.pontos == null || p.pontos.Length < 2) return 0f;
            int n = p.fimIdx > 0 ? Mathf.Min(p.fimIdx, p.pontos.Length - 1) : p.pontos.Length;
            float m = 0f;
            for (int i = 0; i < n; i++) m += Vector3.Distance(p.pontos[i], p.pontos[(i + 1) % p.pontos.Length]);
            if (p.fimIdx <= 0) m *= Mathf.Max(1, p.voltas);
            return m / 1000f;
        }

        // ------------------------------------------------------------ mapa da semana
        public const int MetaSemana = 5, PremioSemana = 1500, XPSemana = 500;
        public static int MapaDaSemana
        {
            get
            {
                var disp = new List<int>();
                for (int m = 0; m < ITMMapas.Lista.Length; m++) if (ITMMapas.Lista[m].Disponivel && !string.IsNullOrEmpty(ITMMapas.Lista[m].cena)) disp.Add(m);
                if (disp.Count == 0) return 0;
                return disp[new System.Random(Semana * 7 + 3).Next(disp.Count)];
            }
        }
        public static string NomeMapaSemana { get { return ITMMapas.Lista[Mathf.Clamp(MapaDaSemana, 0, ITMMapas.Lista.Length - 1)].nome; } }
        public static bool EMapaDaSemana(string cena) { return ITMMapas.Lista[Mathf.Clamp(MapaDaSemana, 0, ITMMapas.Lista.Length - 1)].cena == cena; }
        public static int ProgressoSemana { get { return PlayerPrefs.GetInt("ITM_MS_" + Semana, 0); } }

        // ------------------------------------------------------------ passe do mês
        public const int Niveis = 30, XPNivel = 1000;
        public static int XPPasse
        {
            get { return PlayerPrefs.GetString("ITM_Passe_Mes", "") == Mes ? PlayerPrefs.GetInt("ITM_Passe_XP", 0) : 0; }
            private set { PlayerPrefs.SetString("ITM_Passe_Mes", Mes); PlayerPrefs.SetInt("ITM_Passe_XP", value); }
        }
        public static int NivelPasse { get { return Mathf.Min(Niveis, XPPasse / XPNivel); } }
        public static float ProgressoNivel { get { return NivelPasse >= Niveis ? 1f : (XPPasse % XPNivel) / (float)XPNivel; } }

        public static string TextoPremio(int nivel)
        {
            switch (nivel)
            {
                case 5: return "3 GOMOS GRÁTIS";
                case 10: return "UM EMOTE NOVO";
                case 15: return "UM PILOTO NOVO";
                case 20: return "5 GOMOS GRÁTIS";
                case 25: return "VERSÃO PRATEADA DO TEU PILOTO";
                case 30: return "UM KART NOVO + 3 000 MOEDAS";
            }
            return "250 MOEDAS";
        }

        // dá o prémio do nível e devolve o texto do que deu
        static string DarPremio(int nivel)
        {
            switch (nivel)
            {
                case 5: GomosGratis = GomosGratis + 3; return "3 GOMOS GRÁTIS";
                case 20: GomosGratis = GomosGratis + 5; return "5 GOMOS GRÁTIS";
                case 10:
                {
                    var falta = new List<int>();
                    for (int e = 0; e < ITMEmote.Total; e++) if (!ITMLoja.EmoteDesbloqueado(e)) falta.Add(e);
                    if (falta.Count == 0) { ITMLoja.Ganhar(1500); return "1 500 MOEDAS (já tinhas os emotes todos)"; }
                    int esc = falta[UnityEngine.Random.Range(0, falta.Count)];
                    ITMLoja.DarEmote(esc);
                    return "O EMOTE " + ITMEmote.Nome(esc);
                }
                case 15:
                {
                    var falta = new List<int>();
                    foreach (int id in ITMClasses.Ordem)
                        if (!ITMLoja.PilotoDesbloqueado(id) && !ITMDesbloqueios.Especial(id)) falta.Add(id);
                    if (falta.Count == 0) { ITMLoja.Ganhar(3000); return "3 000 MOEDAS (já tinhas os pilotos todos)"; }
                    int esc = falta[0];   // o mais barato que falta (a ordem é por raridade)
                    ITMLoja.DarPiloto(esc);
                    return ITMElenco.Nomes[esc].ToUpperInvariant();
                }
                case 25:
                {
                    int id = PlayerPrefs.GetInt("ITM_Piloto", 0);
                    if (ITMVariantes.Desbloqueada(id, ITMVariantes.Prata)) { ITMLoja.Ganhar(2000); return "2 000 MOEDAS (já tinhas o prateado)"; }
                    ITMVariantes.DarPrata(id);
                    return "O " + ITMElenco.Nomes[id].ToUpperInvariant() + " PRATEADO";
                }
                case 30:
                {
                    ITMLoja.Ganhar(3000);
                    string kart = ITMGaragemTeste.DarKartQueFalta();
                    return kart != null ? "O KART " + kart + " + 3 000 MOEDAS" : "3 000 MOEDAS";
                }
            }
            ITMLoja.Ganhar(250);
            return "250 MOEDAS";
        }

        // soma XP ao passe; devolve os níveis novos (com o prémio) para mostrar
        public static List<string> GanharXP(int xp)
        {
            var novos = new List<string>();
            if (xp <= 0) return novos;
            int antes = NivelPasse;
            XPPasse = Mathf.Min(XPPasse + xp, Niveis * XPNivel);
            for (int n = antes + 1; n <= NivelPasse; n++)
            {
                string p = DarPremio(n);
                novos.Add("PASSE NÍVEL " + n + ": " + p);
                ITMAvisos.Mostrar("PASSE DE " + NomeMes + " · NÍVEL " + n + "!", p, ITMUI.Hex("B060FF"));
            }
            PlayerPrefs.Save();
            return novos;
        }

        // ------------------------------------------------------------ fim de uma corrida (só o jogador 1)
        // premioBase: as moedas que a corrida já deu (o mapa da semana dá outras tantas). Devolve uma linha para o ecrã.
        public static string FimCorrida(ITMResultado r, int premioBase)
        {
            if (r == null || r.jogador != 1) return "";
            var partes = new List<string>();
            bool contra = r.modo == ITMModo.Modo.ContraRelogio;
            // 1.ª vitória do dia
            if (r.Venceu && VitoriaDoDiaPorGanhar)
            {
                PlayerPrefs.SetString("ITM_VitDia", Hoje);
                ITMLoja.Ganhar(BonusVitoriaDia);
                partes.Add("1.ª VITÓRIA DO DIA +" + BonusVitoriaDia);
            }
            // iniciante: +50 % nas primeiras 10 corridas (os primeiros dias decidem se o jogador fica)
            int feitas = ITMProgresso.Contador("corridas");
            if (feitas <= 10 && premioBase > 0)
            {
                int extra = Mathf.RoundToInt(premioBase * 0.5f);
                ITMLoja.Ganhar(extra);
                partes.Add("INICIANTE " + Mathf.Min(feitas, 10) + "/10 +" + extra);
            }
            // mapa da semana: prémio a dobrar e pódios para o objetivo
            if (EMapaDaSemana(r.mapa))
            {
                if (premioBase > 0) { ITMLoja.Ganhar(premioBase); partes.Add("MAPA DA SEMANA ×2 +" + premioBase); }
                bool conta = contra || r.lugar <= 3;
                int antes = ProgressoSemana;
                if (conta && antes < MetaSemana)
                {
                    PlayerPrefs.SetInt("ITM_MS_" + Semana, antes + 1);
                    if (antes + 1 >= MetaSemana)
                    {
                        ITMLoja.Ganhar(PremioSemana);
                        GanharXP(XPSemana);
                        ITMAvisos.Mostrar("MAPA DA SEMANA COMPLETO!", "+" + PremioSemana + " moedas e +" + XPSemana + " XP do passe", ITMUI.Amarelo);
                    }
                }
            }
            // quilómetros e gomos grátis
            string kartId = ITMGaragemTeste.IdKart(ITMGaragemTeste.KartAtual());
            float km = KmDaCorrida();
            int gomos = SomarKm(kartId, km);
            if (km > 0f) partes.Add("+" + km.ToString("0.0") + " KM" + (gomos > 0 ? " · GOMO GRÁTIS!" : ""));
            // passe
            int xp = contra ? 50 : r.lugar == 1 ? 100 : r.lugar == 2 ? 70 : r.lugar == 3 ? 50 : 30;
            var niveis = GanharXP(xp);
            partes.Add("PASSE +" + xp + " XP" + (niveis.Count > 0 ? " · NÍVEL " + NivelPasse + "!" : ""));
            PlayerPrefs.Save();
            return string.Join("   ·   ", partes.ToArray());
        }
    }
}
