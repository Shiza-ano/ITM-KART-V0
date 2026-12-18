using UnityEngine;

namespace ITMJogo
{
    // v0.9n TAÇAS (ao estilo do Angry Birds Go): cada mapa A-B é uma taça com 5 eventos —
    //   1. CORRIDA A-B (acabar nos 3 primeiros) · 2. 3 VOLTAS no circuito da mesma terra (3 primeiros)
    //   3. CONTRA-RELÓGIO (medalha de PRATA) · 4. APANHA-FRUTA (2 estrelas) · 5. BOSS (ganhar-lhe, 1 contra 1)
    // O boss só abre com os 4 eventos feitos e só aceita um kart da raridade pedida (ou melhor) no nível LENDA:
    // a 1.ª taça vence-se com um LENDA COMUM, a última só com um LENDA CELESTIAL. Prémios dos bosses: JDM, Ninja, Pesadelo, Dragão, Coroa. Vencer o boss abre a taça seguinte.
    public static class ITMTacasAB
    {
        public struct TacaAB
        {
            public string nome, cena, voltas, boss, cor;
            public string cenaBoss;   // v0.9q: descida própria para a corrida do boss (o Espectro tem a QUEDA DO ESPECTRO)
            public int piloto, raridade;
        }

        public static readonly TacaAB[] Lista =
        {
            // v0.9o: bosses SÓ das raridades de topo e por ordem (Mítico, Mítico, Lendário, Lendário, Celestial) e cada um
            // dá o PRÓPRIO PILOTO quando perde (além do kart). Coxinha no Rio, Francesinha no Porto, Dino nos Açores
            // (crateras verdes, "jurássico"), Magma no Canyon e o Espectro no Mónaco.
            new TacaAB { nome = "TAÇA RIO", cena = "ITM_RioAB", voltas = "ITM_Favela", boss = "COXINHA", piloto = 28, raridade = 0, cor = "2F9E4A" },
            new TacaAB { nome = "TAÇA PORTO", cena = "ITM_PortoAB", voltas = "ITM_Porto", boss = "FRANCESINHA", piloto = 16, raridade = 1, cor = "2F6BEA" },
            new TacaAB { nome = "TAÇA AÇORES", cena = "ITM_Descida", voltas = "ITM_Colgaia", boss = "DINO", piloto = 5, raridade = 2, cor = "7CC44A" },
            new TacaAB { nome = "TAÇA CANYON", cena = "ITM_CanyonAB", voltas = "ITM_Canyon", boss = "MAGMA", piloto = 13, raridade = 3, cor = "E8742A" },
            // REMAKE (18/12/2026): 6 taças novas com as descidas novas (o Espectro continua a ser a última)
            new TacaAB { nome = "TAÇA GAIA", cena = "ITM_FugaAulas", voltas = "ITM_CavesGaia", boss = "GUNA DO PORTO", piloto = 23, raridade = 1, cor = "2EE6A6" },
            new TacaAB { nome = "TAÇA SÃO PAULO", cena = "ITM_Minhocao", voltas = "ITM_Paulista", boss = "O DOUTOR", piloto = 34, raridade = 2, cor = "FF5C7A" },
            new TacaAB { nome = "TAÇA ORIENTE", cena = "ITM_TemploAura", voltas = "ITM_ClubeLiteratura", boss = "YUMI HOSHINO", piloto = 38, raridade = 2, cor = "FF9AD6" },
            new TacaAB { nome = "TAÇA HIMALAIA", cena = "ITM_Evereste", voltas = "ITM_Liberdade", boss = "AURÉLIO SUPREMO", piloto = 36, raridade = 3, cor = "7FE7FF" },
            new TacaAB { nome = "TAÇA FUTURO", cena = "ITM_Reentrada", voltas = "ITM_BolsaCripto", boss = "FRANCISCO MOEDAS", piloto = 37, raridade = 3, cor = "16C784" },
            new TacaAB { nome = "TAÇA ALARME", cena = "ITM_Autodestruicao", voltas = "ITM_Hospital", boss = "PREPÚCIO LOPEZ", piloto = 35, raridade = 4, cor = "FF8A3A" },
            new TacaAB { nome = "TAÇA ESPECTRO", cena = "ITM_EspectroAB", voltas = "ITM_Espectro", boss = "ESPECTRO", piloto = 21, raridade = 4, cor = "B040FF" },   // v0.9q: era a Taça Mónaco
        };
        // ordem antiga (o progresso guardado era pelo número da taça; agora é pelo mapa)
        static readonly string[] OrdemAntiga = { "ITM_Descida", "ITM_RioAB", "ITM_PortoAB", "ITM_CanyonAB", "ITM_MonacoAB" };

        // dificuldade fixa de cada taça (0 FÁCIL · 1 NORMAL · 2 DIFÍCIL · 3 INSANO)
        static readonly int[] dificuldade = { 1, 1, 2, 2, 1, 2, 2, 2, 3, 3, 3 };   // REMAKE: + 6 taças novas
        public static int Dificuldade(int t) { return dificuldade[Mathf.Clamp(t, 0, dificuldade.Length - 1)]; }

        // v0.9o BOSS COM PERSONALIDADE: a frase do boss no início (no auge) e quando perde (ao estilo do AB Go)
        public static readonly string[] FraseInicio =
        {
            "SOU PANADINHA POR FORA E RÁPIDA POR DENTRO. NO MORRO, ENTRE PIPAS E BANDEIRINHAS, NINGUÉM ME APANHA!",
            "AQUI NO PORTO QUEM MANDA É O MOLHO. NOITE DE SÃO JOÃO E VAIS SAIR DAQUI A ARDER!",
            "ESTAS CRATERAS SÃO DO TEMPO DOS DINOSSAUROS... E EU AINDA CÁ ESTOU!",
            "SENTES O CALOR, COWBOY? É O CANYON A DERRETER O TEU KART!",
            "EM GAIA SOU EU QUE MANDO. OLHA O MARTELINHO, MOÇO!",
            "TENHO CONSULTA MARCADA COM A TUA DERROTA. NÃO FALTES.",
            "HOJE O POEMA É SOBRE TI... A VER-ME DE LONGE.",
            "SENTES ISTO? É A AURA. NO CUME SÓ CABE UM.",
            "INVESTI TUDO EM GANHAR-TE. O RISCO É ZERO.",
            "O ALARME TOCOU E EU AINDA ESTOU A DANÇAR. APANHA-ME SE CONSEGUIRES!",
            "NINGUÉM ME VÊ PASSAR... SÓ ME VÊEM A CORTAR A META.",
        };
        public static readonly string[] FraseDerrota =
        {
            "FIQUEI FRIA... LEVA-ME CONTIGO, AO MENOS VOU QUENTINHA NO KART.",
            "CARAGO! ATÉ O OVO ESTRELADO CAIU... ESTÁ BEM, JUNTO-ME A TI.",
            "RRRAWR... EXTINTO OUTRA VEZ. ESTÁ BEM, CORRO DO TEU LADO.",
            "ARREFECI... O TEU KART É MAIS QUENTE DO QUE EU.",
            "CARAGO... ATÉ O MARTELO SE PARTIU. ESTÁ BEM, GANHASTE.",
            "O DIAGNÓSTICO É CLARO: ÉS MAIS RÁPIDO DO QUE EU.",
            "FICA PARA O PRÓXIMO CAPÍTULO... DESTA VEZ GANHASTE TU.",
            "A MINHA AURA... FOI-SE. RESPEITO.",
            "PERDI TUDO. ATÉ AS MOEDAS FALSAS.",
            "AY, AY, AY... ESTA SALSA ACABOU MAL.",
            "IMPOSSÍVEL... VENCESTE A PRÓPRIA SOMBRA.",
        };

        public static readonly string[] NomesEvento = { "CORRIDA A-B", "3 VOLTAS", "CONTRA-RELÓGIO", "APANHA-FRUTA", "BOSS" };
        public static readonly string[] Objetivos = { "ACABA NOS 3 PRIMEIROS!", "ACABA NOS 3 PRIMEIROS!", "GANHA A MEDALHA DE PRATA!", "APANHA FRUTA PARA 2 ESTRELAS!", "VENCE O BOSS ATÉ À META!" };
        public static readonly int[] Premios = { 150, 150, 200, 200, 600 };

        // evento em curso (lançado da janela da taça): taça * 10 + evento, ou -1
        public static int EventoAtivo = -1;
        public static int TacaAtiva { get { return EventoAtivo < 0 ? -1 : EventoAtivo / 10; } }
        public static int EventoAtivoIdx { get { return EventoAtivo < 0 ? -1 : EventoAtivo % 10; } }
        // V2.1: o DESBLOQUEIO da história (1 contra 1 com o personagem) usa o mesmo código do boss (cartão, aura, perseguição)
        public static bool EmBoss { get { return (EventoAtivo >= 0 && EventoAtivo % 10 == 4) || ITMHistoria.EmDesbloqueio; } }
        public static TacaAB Ativa { get { return ITMHistoria.EmDesbloqueio ? ITMHistoria.TacaDesbloqueio : Lista[Mathf.Clamp(TacaAtiva, 0, Lista.Length - 1)]; } }

        public static int IndiceDe(string cena)
        {
            for (int i = 0; i < Lista.Length; i++) if (Lista[i].cena == cena) return i;
            return -1;
        }

        public static bool Feito(int t, int e)
        {
            string cena = Lista[Mathf.Clamp(t, 0, Lista.Length - 1)].cena;
            if (PlayerPrefs.GetInt("ITM_TacaAB2_" + cena + "_" + e, 0) == 1) return true;
            if (cena == "ITM_EspectroAB" && PlayerPrefs.GetInt("ITM_TacaAB2_ITM_MonacoAB_" + e, 0) == 1) return true;   // progresso da antiga Taça Mónaco
            if (cena == "ITM_EspectroAB") cena = "ITM_MonacoAB";
            int velho = System.Array.IndexOf(OrdemAntiga, cena);   // progresso da versão anterior (pelo número)
            return velho >= 0 && PlayerPrefs.GetInt("ITM_TacaAB_" + velho + "_" + e, 0) == 1;
        }
        public static int Feitos(int t) { int n = 0; for (int e = 0; e < 5; e++) if (Feito(t, e)) n++; return n; }

        public static bool Aberta(int t)
        {
            if (t <= 0) return true;
            if (t >= Lista.Length) return false;
            if (ITMProgresso.Flag("adm_tacas")) return true;
            return Feito(t - 1, 4);
        }

        public static int BossesVencidos() { int n = 0; for (int t = 0; t < Lista.Length; t++) if (Feito(t, 4)) n++; return n; }
        public static bool TacaQuaseFeita() { for (int t = 0; t < Lista.Length; t++) if (BossAberto(t)) return true; return false; }

        public static bool BossAberto(int t) { for (int e = 0; e < 4; e++) if (!Feito(t, e)) return false; return true; }

        // o kart escolhido na garagem serve para o boss? (raridade igual ou melhor, no nível LENDA)
        public static bool KartServe(int t)
        {
            int k = ITMGaragemTeste.KartAtual(), nivel = PlayerPrefs.GetInt(ITMGaragemTeste.ChaveNivel, 1);
            return nivel >= 5 && ITMGaragemTeste.Raridade(k) >= Lista[Mathf.Clamp(t, 0, Lista.Length - 1)].raridade;
        }

        public static string Requisito(int t)
        {
            int r = Lista[Mathf.Clamp(t, 0, Lista.Length - 1)].raridade;
            return "PRECISAS DE UM KART <color=#" + ITMGaragemTeste.CoresRaridade[r] + ">" + ITMGaragemTeste.NomesRaridade[r] + "</color> (OU MELHOR) NO NÍVEL LENDA";
        }

        // velocidade do boss: só um pouco abaixo do máximo de um kart da raridade pedida no LENDA (todo melhorado);
        // com drifts e turbos dá para o apanhar — com um kart pior, não.
        public static float KmhBoss()
        {
            // v0.9q: o boss anda TANTO quanto o melhor kart LENDA da raridade pedida (antes ia 3 km/h abaixo e bastava ter
            // o kart certo). Para o ganhar é preciso conduzir bem: mini-turbos, truques, vácuo e itens.
            int r = Ativa.raridade;
            return ITMGaragemTeste.KmhMaxRaridade(r, true) + 1f + (Ativa.piloto == 21 ? 2f : 0f);
        }

        public static void Marcar(int t, int e)
        {
            if (Feito(t, e)) return;
            PlayerPrefs.SetInt("ITM_TacaAB2_" + Lista[Mathf.Clamp(t, 0, Lista.Length - 1)].cena + "_" + e, 1);
            PlayerPrefs.Save();
            ITMDesafios.TrofeuGanho();   // v0.9o: o desafio semanal "eventos das taças" voltou a contar
        }

        // o modo do jogo e o mapa de cada evento
        public static ITMModo.Modo ModoDe(int e)
        {
            return e == 2 ? ITMModo.Modo.ContraRelogio : e == 3 ? ITMModo.Modo.Fruta : ITMModo.Modo.Corrida;
        }

        public static string MapaDe(int t, int e) { var tc = Lista[Mathf.Clamp(t, 0, Lista.Length - 1)]; return e == 1 ? tc.voltas : (e == 4 && !string.IsNullOrEmpty(tc.cenaBoss) ? tc.cenaBoss : tc.cena); }

        // fim de um evento: diz se passou (e guarda); lugar = posição (corridas), medalha (contra-relógio), estrelas (fruta)
        // v0.9p MISSÕES (como no Angry Birds Go): cada evento de cada taça tem 3 mini-desafios; cada um dá 75 moedas da 1.ª vez
        public static readonly string[] TextosMissao = { "faz 3 mini-turbos", "faz 2 truques no ar", "apanha 15 moedas", "acerta 2 vezes com poderes ou itens",
            "arranque perfeito", "não saias da pista", "não leves com nada", "faz 4 saltos", "usa o poder 2 vezes", "ganha a corrida" };
        public const int PremioMissao = 75;
        public static int Missao(int t, int e, int k)
        {
            int m = (t * 7 + e * 3 + k * 4) % TextosMissao.Length;
            if (e == 2 && (m == 3 || m == 6 || m == 9 || m == 8)) m = (m + 5) % TextosMissao.Length;   // contra-relógio: sozinho na pista
            if (e == 2 && (m == 3 || m == 6 || m == 9 || m == 8)) m = 0;
            return m;
        }
        public static bool MissaoFeita(int t, int e, int k) { return PlayerPrefs.GetInt("ITM_Mis_" + Lista[Mathf.Clamp(t, 0, Lista.Length - 1)].cena + "_" + e + "_" + k, 0) == 1; }
        static bool Cumpre(int m, ITMStatsCorrida s, int lugar)
        {
            switch (m)
            {
                case 0: return s.miniTurbos + s.superTurbos + s.ultraTurbos >= 3;
                case 1: return s.truques >= 2;
                case 2: return s.moedas >= 15;
                case 3: return s.acertos >= 2;
                case 4: return s.arranque == 1;
                case 5: return s.foraPista == 0;
                case 6: return s.atingido == 0;
                case 7: return s.saltos >= 4;
                case 8: return s.itensUsados >= 2;
                default: return lugar == 1;
            }
        }
        // avalia as 3 missões do evento em curso; devolve o texto para o fim da corrida
        public static string AvaliarMissoes(int lugar)
        {
            if (EventoAtivo < 0) return "";
            int t = TacaAtiva, e = EventoAtivoIdx; var s = ITMEventos.De(1);
            var partes = new System.Collections.Generic.List<string>(); int ganho = 0;
            for (int k = 0; k < 3; k++)
            {
                int m = Missao(t, e, k);
                bool ok = MissaoFeita(t, e, k) || Cumpre(m, s, lugar);
                if (ok && !MissaoFeita(t, e, k)) { PlayerPrefs.SetInt("ITM_Mis_" + Lista[t].cena + "_" + e + "_" + k, 1); ganho += PremioMissao; }
                partes.Add((ok ? "<color=#4CD964>✔</color> " : "<color=#FF6B6B>✘</color> ") + TextosMissao[m]);
            }
            if (ganho > 0) ITMLoja.Ganhar(ganho);
            return "MISSÕES:  " + string.Join("   ", partes.ToArray()) + (ganho > 0 ? "   <color=#FFD23F>+" + ganho + "</color>" : "");
        }

        public static bool Avaliar(int lugar, int medalha, int estrelas)
        {
            if (EventoAtivo < 0) return false;
            int e = EventoAtivoIdx;
            bool ok = e == 0 || e == 1 ? lugar >= 1 && lugar <= 3
                    : e == 2 ? medalha >= 2
                    : e == 3 ? estrelas >= 2
                    : lugar == 1;
            if (ok)
            {
                bool primeira = !Feito(TacaAtiva, e);
                ITMEquipas.EventoCom(TacaAtiva, e, PlayerPrefs.GetInt("ITM_Piloto", 0));   // V2: segredo do Imponente
                Marcar(TacaAtiva, e);
                if (primeira) { ITMLoja.Ganhar(Premios[e]); ITMGemas.Ganhar(e == 4 ? ITMGemas.PorBoss : ITMGemas.PorEvento, e == 4 ? "boss vencido" : "evento novo da taça"); }
                // v0.9o: o boss dá o kart da raridade seguinte (o que precisas para o boss a seguir)
                if (e == 4)
                {
                    // REMAKE: as 4 primeiras e a última dão os karts de sempre; as 6 taças novas dão joias e moedas (karts ficam para depois)
                    if (TacaAtiva < 4) ITMGaragemTeste.Dar(ITMGaragemTeste.PremioBoss[TacaAtiva]);
                    else if (TacaAtiva == Lista.Length - 1) ITMGaragemTeste.Dar("coroa");
                    else if (primeira) { ITMLoja.Ganhar(800); ITMGemas.Ganhar(ITMGemas.PorBoss, "boss de taça nova"); }
                    // V2.1m: o boss da taça JÁ NÃO dá o piloto — os personagens ganham-se só no MODO HISTÓRIA
                    // (antes dava para ter o Coxinha, a Francesinha, o Dino, o Magma e o Espectro sem tocar na história)
                }
            }
            return ok;
        }
    }
}
