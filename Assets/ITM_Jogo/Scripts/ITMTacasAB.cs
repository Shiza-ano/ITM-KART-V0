using UnityEngine;

namespace ITMJogo
{
    // v0.9n TAÇAS (ao estilo do Angry Birds Go): cada mapa A-B é uma taça com 5 eventos —
    //   1. CORRIDA A-B (acabar nos 3 primeiros) · 2. 3 VOLTAS no circuito da mesma terra (3 primeiros)
    //   3. CONTRA-RELÓGIO (medalha de PRATA) · 4. APANHA-FRUTA (2 estrelas) · 5. BOSS (ganhar-lhe, 1 contra 1)
    // O boss só abre com os 4 eventos feitos e só aceita um kart da raridade pedida (ou melhor) no nível LENDA:
    // a 1.ª taça vence-se com um LENDA COMUM, a última só com um LENDA CELESTIAL. Prémios dos bosses: JDM, Ninja, Pesadelo, Trono, Coroa. Vencer o boss abre a taça seguinte.
    public static class ITMTacasAB
    {
        public struct TacaAB
        {
            public string nome, cena, voltas, boss, cor;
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
            new TacaAB { nome = "TAÇA MÓNACO", cena = "ITM_MonacoAB", voltas = "ITM_Monaco", boss = "ESPECTRO", piloto = 21, raridade = 4, cor = "B040FF" },
        };
        // ordem antiga (o progresso guardado era pelo número da taça; agora é pelo mapa)
        static readonly string[] OrdemAntiga = { "ITM_Descida", "ITM_RioAB", "ITM_PortoAB", "ITM_CanyonAB", "ITM_MonacoAB" };

        // dificuldade fixa de cada taça (0 FÁCIL · 1 NORMAL · 2 DIFÍCIL · 3 INSANO)
        static readonly int[] dificuldade = { 1, 1, 2, 2, 3 };
        public static int Dificuldade(int t) { return dificuldade[Mathf.Clamp(t, 0, dificuldade.Length - 1)]; }

        // v0.9o BOSS COM PERSONALIDADE: a frase do boss no início (no auge) e quando perde (ao estilo do AB Go)
        public static readonly string[] FraseInicio =
        {
            "SOU PANADINHA POR FORA E RÁPIDA POR DENTRO. NO MORRO NINGUÉM ME APANHA!",
            "AQUI NO PORTO QUEM MANDA É O MOLHO. VAIS SAIR DAQUI A ARDER!",
            "ESTAS CRATERAS SÃO DO TEMPO DOS DINOSSAUROS... E EU AINDA CÁ ESTOU!",
            "SENTES O CALOR? É O CANYON A DERRETER O TEU KART!",
            "NINGUÉM ME VÊ PASSAR... SÓ ME VÊEM A CORTAR A META.",
        };
        public static readonly string[] FraseDerrota =
        {
            "FIQUEI FRIA... LEVA-ME CONTIGO, AO MENOS VOU QUENTINHA NO KART.",
            "CARAGO! ATÉ O OVO ESTRELADO CAIU... ESTÁ BEM, JUNTO-ME A TI.",
            "RRRAWR... EXTINTO OUTRA VEZ. ESTÁ BEM, CORRO DO TEU LADO.",
            "ARREFECI... O TEU KART É MAIS QUENTE DO QUE EU.",
            "IMPOSSÍVEL... VENCESTE A PRÓPRIA SOMBRA.",
        };

        public static readonly string[] NomesEvento = { "CORRIDA A-B", "3 VOLTAS", "CONTRA-RELÓGIO", "APANHA-FRUTA", "BOSS" };
        public static readonly string[] Objetivos = { "ACABA NOS 3 PRIMEIROS!", "ACABA NOS 3 PRIMEIROS!", "GANHA A MEDALHA DE PRATA!", "APANHA FRUTA PARA 2 ESTRELAS!", "VENCE O BOSS ATÉ À META!" };
        public static readonly int[] Premios = { 150, 150, 200, 200, 600 };

        // evento em curso (lançado da janela da taça): taça * 10 + evento, ou -1
        public static int EventoAtivo = -1;
        public static int TacaAtiva { get { return EventoAtivo < 0 ? -1 : EventoAtivo / 10; } }
        public static int EventoAtivoIdx { get { return EventoAtivo < 0 ? -1 : EventoAtivo % 10; } }
        public static bool EmBoss { get { return EventoAtivo >= 0 && EventoAtivo % 10 == 4; } }
        public static TacaAB Ativa { get { return Lista[Mathf.Clamp(TacaAtiva, 0, Lista.Length - 1)]; } }

        public static int IndiceDe(string cena)
        {
            for (int i = 0; i < Lista.Length; i++) if (Lista[i].cena == cena) return i;
            return -1;
        }

        public static bool Feito(int t, int e)
        {
            string cena = Lista[Mathf.Clamp(t, 0, Lista.Length - 1)].cena;
            if (PlayerPrefs.GetInt("ITM_TacaAB2_" + cena + "_" + e, 0) == 1) return true;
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
            int r = Ativa.raridade;
            return ITMGaragemTeste.KmhMaxRaridade(r, true) - 3f;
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

        public static string MapaDe(int t, int e) { var tc = Lista[Mathf.Clamp(t, 0, Lista.Length - 1)]; return e == 1 ? tc.voltas : tc.cena; }

        // fim de um evento: diz se passou (e guarda); lugar = posição (corridas), medalha (contra-relógio), estrelas (fruta)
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
                Marcar(TacaAtiva, e);
                if (primeira) ITMLoja.Ganhar(Premios[e]);
                // v0.9o: o boss dá o kart da raridade seguinte (o que precisas para o boss a seguir)
                if (e == 4)
                {
                    ITMGaragemTeste.Dar(ITMGaragemTeste.PremioBoss[Mathf.Clamp(TacaAtiva, 0, ITMGaragemTeste.PremioBoss.Length - 1)]);
                    int bossId = Ativa.piloto;   // v0.9o: o boss junta-se a ti (desbloqueia o piloto)
                    if (bossId >= 0 && !ITMLoja.PilotoDesbloqueado(bossId))
                    {
                        PlayerPrefs.SetInt("ITM_Comprado_P_" + bossId, 1); PlayerPrefs.Save();
                        ITMAvisos.Mostrar("PILOTO NOVO: " + Ativa.boss, "Venceste o boss e ele juntou-se a ti. Já o podes escolher na garagem.", ITMUI.Amarelo);
                    }
                }
            }
            return ok;
        }
    }
}
