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
                case 5: return "3 MELHORIAS GRÁTIS";
                case 10: return "UM EMOTE NOVO";
                case 15: return "UM PILOTO NOVO";
                case 20: return "5 MELHORIAS GRÁTIS";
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
                case 5: GomosGratis = GomosGratis + 3; return "3 MELHORIAS GRÁTIS";
                case 20: GomosGratis = GomosGratis + 5; return "5 MELHORIAS GRÁTIS";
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

        // v0.9q RECOLHER (como no FC Mobile): os prémios dos níveis ficam à espera e recolhem-se no passe, carregando no quadrado
        // (antes entravam sozinhos e não havia nada para "coletar"). Os níveis ganhos antes disto contam como recolhidos.
        static string ChaveRec { get { return "ITM_PasseRec_" + Mes; } }
        static long Rec
        {
            get
            {
                if (!PlayerPrefs.HasKey(ChaveRec)) { long m0 = 0; for (int n = 1; n <= NivelPasse; n++) m0 |= 1L << n; PlayerPrefs.SetString(ChaveRec, m0.ToString()); }
                long v; return long.TryParse(PlayerPrefs.GetString(ChaveRec, "0"), out v) ? v : 0;
            }
            set { PlayerPrefs.SetString(ChaveRec, value.ToString()); }
        }
        public static bool Recolhido(int n) { return (Rec & (1L << n)) != 0; }
        public static bool PorRecolher(int n) { return n >= 1 && n <= NivelPasse && !Recolhido(n); }
        public static int QuantosPorRecolher { get { int k = 0; for (int n = 1; n <= NivelPasse; n++) if (!Recolhido(n)) k++; return k; } }
        public static string Recolher(int n)
        {
            if (!PorRecolher(n)) return null;
            Rec = Rec | (1L << n);
            string p = DarPremio(n);
            PlayerPrefs.Save();
            return p;
        }

        // soma XP ao passe; devolve os níveis novos (o prémio fica por recolher no passe)
        public static List<string> GanharXP(int xp)
        {
            var novos = new List<string>();
            if (xp <= 0) return novos;
            long r0 = Rec;   // (garante a migração antes de subir de nível)
            int antes = NivelPasse;
            XPPasse = Mathf.Min(XPPasse + xp, Niveis * XPNivel);
            for (int n = antes + 1; n <= NivelPasse; n++)
            {
                novos.Add("PASSE NÍVEL " + n + ": " + TextoPremio(n) + " (recolhe no passe)");
                ITMAvisos.Mostrar("PASSE DE " + NomeMes + " · NÍVEL " + n + "!", TextoPremio(n) + " — recolhe no passe, no menu", ITMUI.Hex("B060FF"));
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
            if (r.modo == ITMModo.Modo.Corrida && !ITMTacasAB.EmBoss) ITMDificuldade.Resultado(r.lugar);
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
            // v0.9p evento de equipas (Dino vs Magma)
            string eqs = ITMEquipas.Fim(r); if (eqs.Length > 0) partes.Add(eqs);
            // rival da corrida
            if (r.modo == ITMModo.Modo.Corrida) { string rv = ITMRival.Fim(r.lugar); if (rv.Length > 0) partes.Add(rv); }
            // quilómetros e gomos grátis
            string kartId = ITMGaragemTeste.IdKart(ITMGaragemTeste.KartAtual());
            float km = KmDaCorrida();
            int gomos = SomarKm(kartId, km);
            if (km > 0f) partes.Add("+" + km.ToString("0.0") + " KM" + (gomos > 0 ? " · MELHORIA GRÁTIS!" : ""));
            // passe
            int xp = contra ? 50 : r.lugar == 1 ? 100 : r.lugar == 2 ? 70 : r.lugar == 3 ? 50 : 30;
            var niveis = GanharXP(xp);
            partes.Add("PASSE +" + xp + " XP" + (niveis.Count > 0 ? " · NÍVEL " + NivelPasse + "!" : ""));
            PlayerPrefs.Save();
            return string.Join("   ·   ", partes.ToArray());
        }
    }

    // v0.9o DESAFIO DE AMIGO NO CONTRA-RELÓGIO (sem internet): no fim de cada contra-relógio o jogo dá um CÓDIGO com o
    // mapa, o tempo e o nome (e copia-o). O amigo carrega em "COLAR CÓDIGO" nos DESAFIOS: esse tempo passa a ser o ALVO
    // dele nesse mapa (aparece no HUD) e batê-lo dá +300 moedas.  Ex.: ITM-0C1B2X4A7-AUGUSTO
    public static class ITMDesafioAmigo
    {
        const string B36 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ";
        public const int Premio = 300;

        static string Base36(long v, int casas)
        {
            var c = new char[casas];
            for (int i = casas - 1; i >= 0; i--) { c[i] = B36[(int)(v % 36)]; v /= 36; }
            return new string(c);
        }
        static long De36(string s)
        {
            long v = 0;
            foreach (char ch in s) { int k = B36.IndexOf(ch); if (k < 0) return -1; v = v * 36 + k; }
            return v;
        }
        static string Limpar(string nome)
        {
            var sb = new System.Text.StringBuilder();
            foreach (char ch in (nome ?? "").ToUpperInvariant())
            {
                char c = ch;
                if ("ÁÀÂÃ".IndexOf(c) >= 0) c = 'A'; else if ("ÉÊ".IndexOf(c) >= 0) c = 'E'; else if (c == 'Í') c = 'I';
                else if ("ÓÔÕ".IndexOf(c) >= 0) c = 'O'; else if (c == 'Ú') c = 'U'; else if (c == 'Ç') c = 'C';
                if (B36.IndexOf(c) >= 0) sb.Append(c);
                if (sb.Length >= 12) break;
            }
            return sb.Length > 0 ? sb.ToString() : "AMIGO";
        }
        static int Soma(int mapa, long cs, string nome) { int s = mapa * 7 + (int)(cs % 100000) * 13; foreach (char c in nome) s += c; return s % 1296; }

        public static string Codigo(string cena, float tempo, string nome)
        {
            int m = Mathf.Max(0, ITMMapas.Indice(cena));
            long cs = (long)Mathf.Round(tempo * 100f);
            string n = Limpar(nome);
            return "ITM-" + Base36(m, 2) + Base36(cs, 5) + Base36(Soma(m, cs, n), 2) + "-" + n;
        }

        // lê o código da área de transferência; devolve a mensagem para mostrar
        public static string Colar()
        {
            string txt = (GUIUtility.systemCopyBuffer ?? "").Trim().ToUpperInvariant();
            var p = txt.Split('-');
            if (p.Length != 3 || p[0] != "ITM" || p[1].Length != 9) return "NÃO HÁ NENHUM CÓDIGO COPIADO\n<size=30>copia o código que o teu amigo te mandou (ex.: ITM-0C1B2X4A7-NOME)</size>";
            long m = De36(p[1].Substring(0, 2)), cs = De36(p[1].Substring(2, 5)), chk = De36(p[1].Substring(7, 2));
            if (m < 0 || cs <= 0 || m >= ITMMapas.Lista.Length || chk != Soma((int)m, cs, p[2])) return "CÓDIGO INVÁLIDO";
            string cena = ITMMapas.Lista[m].cena;
            PlayerPrefs.SetInt("ITM_Alvo_" + cena, (int)cs);
            PlayerPrefs.SetString("ITM_AlvoNome_" + cena, p[2]);
            PlayerPrefs.Save();
            return "DESAFIO ACEITE!\n<size=32>" + p[2] + " fez " + ITMProgresso.Tempo(cs / 100f) + " em " + ITMMapas.Lista[m].nome + " (contra-relógio)</size>";
        }

        public static bool Alvo(string cena, out float tempo, out string nome)
        {
            int cs = PlayerPrefs.GetInt("ITM_Alvo_" + cena, 0);
            tempo = cs / 100f; nome = PlayerPrefs.GetString("ITM_AlvoNome_" + cena, "");
            return cs > 0;
        }

        // no fim do contra-relógio: copia o código do teu tempo e vê se bateste o alvo do amigo
        public static string Fim(string cena, float tempo, string nome)
        {
            string cod = Codigo(cena, tempo, nome);
            GUIUtility.systemCopyBuffer = cod;
            float alvo; string quem;
            string extra = "";
            if (Alvo(cena, out alvo, out quem) && tempo < alvo)
            {
                string chave = "ITM_AlvoBatido_" + cena + "_" + Mathf.RoundToInt(alvo * 100f);
                if (PlayerPrefs.GetInt(chave, 0) == 0) { PlayerPrefs.SetInt(chave, 1); ITMLoja.Ganhar(Premio); extra = "   ·   BATESTE O TEMPO DO " + quem + "! +" + Premio; }
                else extra = "   ·   continuas à frente do " + quem;
            }
            return "CÓDIGO PARA DESAFIAR AMIGOS: " + cod + " (já copiado)" + extra;
        }
    }

    // v0.9o RIVAL (como no Sonic Racing CrossWorlds): em cada corrida normal a solo um dos bots é o teu RIVAL — tem um
    // losango vermelho por cima, o HUD diz se vai à frente ou atrás e a que distância, e acabar à frente dele dá
    // +100 moedas e +50 XP do passe. É o bot com o piloto mais raro (o mais "perigoso").
    public static class ITMRival
    {
        public const int Premio = 100, XP = 50;
        public static KartGame.KartSystems.ArcadeKart Kart;
        static int cenaId = -1;
        static Transform marca;

        static bool Serve
        {
            get
            {
                var p = ITMPista.Atual;
                return p != null && ITMModo.Atual == ITMModo.Modo.Corrida && !ITMMultijogador.Ativo && !ITMTacasAB.EmBoss && !ITMPesadelo.Ativo;
            }
        }

        // chamado todos os frames pelo HUD: escolhe o rival uma vez por corrida e mexe o losango
        public static void Atualizar()
        {
            int cena = UnityEngine.SceneManagement.SceneManager.GetActiveScene().handle;
            if (cena != cenaId) { cenaId = cena; Kart = null; marca = null; if (Serve) Escolher(); }
            if (Kart == null || marca == null) return;
            marca.position = Kart.transform.position + Vector3.up * 2.9f + Vector3.up * 0.15f * Mathf.Sin(Time.time * 4f);
            marca.Rotate(0f, 180f * Time.deltaTime, 0f, Space.World);
        }

        static void Escolher()
        {
            var p = ITMPista.Atual;
            KartGame.KartSystems.ArcadeKart melhor = null; int rMelhor = -1;
            foreach (var k in p.Classificacao())
            {
                if (k == null || ITMPista.EJogador(k)) continue;
                int id = ITMPista.PilotoDe(k);
                int r = id >= 0 ? (int)ITMClasses.RaridadeDe(id) : 0;
                if (r > rMelhor) { rMelhor = r; melhor = k; }
            }
            Kart = melhor;
            if (Kart == null) return;
            var g = ITMPowerups.Peca(PrimitiveType.Cube, null, Kart.transform.position, new Vector3(0.55f, 0.55f, 0.55f), new Color(1f, 0.2f, 0.25f, 0.9f), true);
            g.name = "Rival";
            g.transform.rotation = Quaternion.Euler(45f, 0f, 45f);
            marca = g.transform;
            int pid = ITMPista.PilotoDe(Kart);
            ITMAvisos.Mostrar("RIVAL: " + Nome.ToUpperInvariant(), "acaba à frente dele: +" + Premio + " moedas e +" + XP + " XP do passe", ITMUI.Hex("E63946"));
        }

        public static string Nome { get { int id = Kart != null ? ITMPista.PilotoDe(Kart) : -1; return id >= 0 ? ITMElenco.Nomes[id] : "Rival"; } }

        // linha para o HUD: "RIVAL MAGMA · À FRENTE 34 m"
        public static string Linha(KartGame.KartSystems.ArcadeKart eu)
        {
            var p = ITMPista.Atual;
            if (Kart == null || p == null || eu == null) return "";
            int pe = p.Posicao(eu), pr = p.Posicao(Kart);
            float d = Vector3.Distance(eu.transform.position, Kart.transform.position);
            return "RIVAL " + Nome.ToUpperInvariant() + " · " + (pr < pe ? "À FRENTE " : "ATRÁS ") + Mathf.RoundToInt(d) + " m";
        }

        // no fim da corrida (jogador 1): ganhaste ao rival?
        public static string Fim(int lugarJogador)
        {
            var p = ITMPista.Atual;
            if (Kart == null || p == null) return "";
            int pr = p.Posicao(Kart);
            if (lugarJogador < pr)
            {
                ITMLoja.Ganhar(Premio);
                ITMJornada.GanharXP(XP);
                ITMProgresso.Somar("rivais_vencidos");
                return "VENCESTE O RIVAL " + Nome.ToUpperInvariant() + " +" + Premio;
            }
            return "O RIVAL " + Nome.ToUpperInvariant() + " GANHOU-TE";
        }
    }

    // v0.9o CONDUÇÃO ASSISTIDA (como no Mario Kart 8 Deluxe, para quem joga pouco): acelera sozinho (a não ser que estejas
    // a travar) e, perto da berma, puxa a direção com suavidade para dentro da estrada. Liga-se nas OPÇÕES; nas 3
    // primeiras corridas de sempre já vem ligada.
    public static class ITMAssistencia
    {
        public static bool Ligada
        {
            get { return PlayerPrefs.GetInt("ITM_Assist", ITMProgresso.Contador("corridas") < 3 ? 1 : 0) == 1; }
            set { PlayerPrefs.SetInt("ITM_Assist", value ? 1 : 0); PlayerPrefs.Save(); }
        }

        static int ultimo = -1;

        [RuntimeInitializeOnLoadMethod]
        static void Instalar() { KartGame.KartSystems.KeyboardInput.Assistencia = Aplicar; }

        static KartGame.KartSystems.InputData Aplicar(KartGame.KartSystems.KeyboardInput ki, KartGame.KartSystems.InputData d)
        {
            var p = ITMPista.Atual;
            if (ki == null || p == null || !p.Comecou || p.pontos == null || p.larguras == null || p.larguras.Length != p.pontos.Length) return d;
            if (ki.Jogador == 2 || !Ligada) return d;
            if (!d.Brake) d.Accelerate = true;
            float dist;
            Vector3 pos = ki.transform.position;
            // v0.9p lag: procura só à volta da última amostra (antes percorria a pista inteira todos os frames)
            int i = p.MaisProximo(pos, ultimo >= 0 && ultimo < p.pontos.Length ? ultimo : -1, out dist);
            if (dist > 30f) i = p.MaisProximo(pos, -1, out dist);
            ultimo = i;
            float larg = Mathf.Max(2f, p.larguras[i]);
            Vector3 a = p.PontoDaPista(i), b = p.PontoDaPista(i + 3);
            Vector3 frente = b - a; frente.y = 0f;
            if (frente.sqrMagnitude < 0.01f) return d;
            frente.Normalize();
            Vector3 direita = new Vector3(frente.z, 0f, -frente.x);
            float lado = Vector3.Dot(pos - a, direita) / larg;                  // -1 berma esquerda · +1 berma direita
            Vector3 olha = ki.transform.forward; olha.y = 0f; olha.Normalize();
            float rumo = Vector3.Dot(olha, direita);                              // > 0 a apontar para a direita
            float corr = 0f;
            if (Mathf.Abs(lado) > 0.55f) corr = -Mathf.Sign(lado) * Mathf.InverseLerp(0.55f, 1f, Mathf.Abs(lado));
            corr -= rumo * 0.6f * Mathf.Clamp01(Mathf.Abs(lado) * 1.5f);         // endireita quando vai de lado para a berma
            if (Mathf.Abs(d.TurnInput) < 0.2f || Mathf.Sign(d.TurnInput) == Mathf.Sign(corr))
                d.TurnInput = Mathf.Clamp(d.TurnInput + corr * 0.8f, -1f, 1f);
            return d;
        }
    }

    // v0.9o MODO FOTO (como as "action snapshots" do Angry Birds Go): F12 em qualquer ecrã guarda uma foto em alta
    // resolução na pasta Imagens\ITM Kart, para partilhar
    public class ITMFoto : MonoBehaviour
    {
        [RuntimeInitializeOnLoadMethod]
        static void Criar()
        {
            var g = new GameObject("ITM Foto");
            DontDestroyOnLoad(g);
            g.AddComponent<ITMFoto>();
        }

        void Update()
        {
            // v0.9o ADMIN em qualquer ecrã (garagem, corrida, menus): CTRL+SHIFT+ALT+C dá +10 000 moedas
            bool adm = (Input.GetKey(KeyCode.LeftControl) || Input.GetKey(KeyCode.RightControl)) && (Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift)) &&
                       (Input.GetKey(KeyCode.LeftAlt) || Input.GetKey(KeyCode.RightAlt) || Input.GetKey(KeyCode.AltGr));
            if (adm && Input.GetKeyDown(KeyCode.U)) ITMAdmin.TudoOuNada(true);    // v0.9p: libera tudo
            if (adm && Input.GetKeyDown(KeyCode.B)) ITMAdmin.TudoOuNada(false);   // v0.9p: tira tudo
            if (adm && Input.GetKeyDown(KeyCode.H)) ITMAdmin.AlternarHistoria();  // V2.1j: todos os biomas, pistas e mapas
            if (adm && Input.GetKeyDown(KeyCode.Z)) ITMAdmin.Zerar();             // V2.1j: zera o jogo (história, joias, desbloqueios)
            if (adm && Input.GetKeyDown(KeyCode.C))
            {
                ITMLoja.Ganhar(10000);
                ITMSons.Compra();
                ITMAvisos.Mostrar("ADMIN: +10 000 MOEDAS", "carteira: " + ITMLoja.Moedas.ToString("#,0").Replace(",", " "), ITMUI.Amarelo);
            }
            if (!Input.GetKeyDown(KeyCode.F12)) return;
            try
            {
                string pasta = System.IO.Path.Combine(System.Environment.GetFolderPath(System.Environment.SpecialFolder.MyPictures), "ITM Kart");
                System.IO.Directory.CreateDirectory(pasta);
                string f = System.IO.Path.Combine(pasta, "ITM_Kart_" + DateTime.Now.ToString("yyyyMMdd_HHmmss") + ".png");
                ScreenCapture.CaptureScreenshot(f, 2);
                ITMSons.Compra();
                ITMProgresso.Somar("fotos");
                ITMAvisos.Mostrar("FOTO GUARDADA!", "Imagens / ITM Kart", ITMUI.Hex("2F6BEA"));
            }
            catch (Exception e) { Debug.LogWarning("ITM foto: " + e.Message); }
        }
    }
}
