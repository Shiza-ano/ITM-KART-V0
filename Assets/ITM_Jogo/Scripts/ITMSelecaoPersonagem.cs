using ITMPersonagens;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace ITMJogo
{
    // v0.9o ECRÃ DE ESCOLHA: só encadeia os ecrãs novos — GARAGEM (piloto + kart; no 2 jogadores, uma para cada
    // jogador) -> MAPAS (ITMEscolhaMapa) -> TAÇAS (ITMJanelaTaca) -> corrida. O menu antigo (cartas, grelha de karts,
    // grelha de pistas) foi apagado: aparecia por baixo das janelas novas sempre que uma se fechava.
    public class ITMSelecaoPersonagem : MonoBehaviour
    {
        public const string Cena = "ITM_SelecaoPersonagem";
        // vindo do fim da corrida ("OUTRO MAPA"): abre logo nos mapas
        public static bool ComecarNaPartida;
        // vindo do fim de um evento de taça ("VOLTAR À TAÇA"): abre a janela dessa taça
        public static int AbrirTacaAoEntrar = -1;
        // V2.1: ao entrar abre o ecrã do MODO HISTÓRIA (biomas / pista) em vez da garagem
        public static bool AbrirHistoriaAoEntrar;
        [Tooltip("Mapa escolhido por defeito")]
        public string pista = "ITM_Favela";

        public static readonly string[] Descricoes =
        {
            "O original. Bom em tudo e sempre com estilo.",
            "O peluche do Paulo, de quimono e faixa preta. Pequeno, fofo e perigoso.",   // V2.1n: Kuma (era o Paulo Judo)
            "Versão robô: blindado, pesado e barulhento.",
            "Algo correu mal na oficina da escola...",
            "Brilha no escuro. Lenda da 6.ª noite.",
            "A mascote do ITM agarrada ao volante.",
            "O Dino com upgrade de metal.",
            "Orgulho, cor e muita velocidade.",
            "Membro fiel da Team Dino.",
            "Da Team Magma. Quente nas retas.",
            "Estiloso dentro e fora da pista.",
            "Cabelo ao vento, barba feita e pé no acelerador.",
            "Casaco de cabedal e zero medo das curvas.",
            "Um kaiju de lava. Ninguém o ultrapassa.",
            "Literalmente um PNG. Ainda tem o fundo transparente.",
            "A diretora de curso do ITM. Ninguém lhe escapa nas curvas.",
            "Especialidade do Porto: molho picante e travagem a fundo.",
            "Veste um saco do lixo. As moscas seguem-no para todo o lado.",
            "Buzzcut loiro e pé pesado no acelerador.",
            "O Santos depois de um ano de ginásio. Só pensa em proteína.",
            "Calmo, simpático e sempre um passo à frente nas curvas.",
            "Ninguém sabe de onde veio. Só se vê a aura roxa a passar.",
            "Direto do Rio, de chinelo e fio de ouro.",
            "Boné em cima da cabeça, fato de treino e muita lábia.",
            "O João depois de um banho a sério. Tão limpo que ganhou asas e auréola.",
            "Sorriso enigmático, olhar de quem já sabe a tua próxima curva.",
            "Dragão azul lendário. Deixa um rasto de aura azul por onde passa.",
            "Gavião preto e branco, de olho afiado e aura de bancada.",
            "Panadinha por fora, frango com catupiry por dentro.",
            "A versão feminina do Paulo. Mesmo estilo, mais caracóis.",
        };

        public static bool Bloqueado(int id) { return !ITMLoja.PilotoDesbloqueado(id); }

        int mapa;
        bool DoisJogadores { get { return ITMMultijogador.Ativo; } }

        void Start()
        {
            Time.timeScale = 1f;
            ITMDesbloqueios.Verificar();
            ITMModo.Terminar();   // uma taça ou série que estivesse a meio acaba aqui
            mapa = ITMMapas.Indice(PlayerPrefs.GetString("ITM_Mapa", pista));
            if (Camera.main == null)   // fundo liso por trás das janelas (nunca fica o ecrã "sem câmara")
            {
                var c = new GameObject("Camara Fundo").AddComponent<Camera>();
                c.clearFlags = CameraClearFlags.SolidColor; c.backgroundColor = ITMUI.Hex("0d1140"); c.cullingMask = 0;
            }
            bool partida = ComecarNaPartida;
            ComecarNaPartida = false;
            if (DoisJogadores) { ITMHistoria.Sair(); AbrirHistoriaAoEntrar = false; ITMHistoriaUI.AbrirNaPista = ITMHistoriaUI.AbrirGaragemAoEntrar = false; }   // V2.1j: 2 jogadores = só free play
            if (AbrirHistoriaAoEntrar && !DoisJogadores) { AbrirHistoriaAoEntrar = false; AbrirHistoria(); return; }
            AbrirHistoriaAoEntrar = false;
            if (AbrirTacaAoEntrar >= 0 && !DoisJogadores) { int t = AbrirTacaAoEntrar; AbrirTacaAoEntrar = -1; AbrirTaca(t); return; }
            AbrirTacaAoEntrar = -1;
            if (partida) AbrirMapas(); else AbrirGaragem();
        }

        // V2.1 MODO HISTÓRIA: o ecrã dos biomas; o FREE PLAY segue para a garagem e os mapas de sempre
        void AbrirHistoria()
        {
            ITMHistoriaUI.Abrir(() => { ITMHistoria.Sair(); AbrirGaragem(); });
        }

        void AbrirGaragem()
        {
            ITMGaragemTeste.FiltroKarts = null; ITMGaragemTeste.TemaBioma = -1;   // V2.1: no free play há todos os karts
            ITMGaragemTeste.Abrir(p =>
            {
                PlayerPrefs.SetInt("ITM_Piloto", Mathf.Clamp(p, 0, ITMElenco.Total - 1));
                GuardarChassis();
                if (DoisJogadores) AbrirGaragem2();
                else if (ITMEventoSemana.Ativo)   // V2.1l: evento da semana — direto ao mapa e ao modo do evento
                {
                    var ev = ITMEventoSemana.Atual;
                    int mi = ITMMapas.Indice(ev.cena);
                    if (mi >= 0) { mapa = mi; ITMModo.Atual = ev.modo; ITMTacasAB.EventoAtivo = -1; Iniciar(); }
                    else AbrirMapas();
                }
                else AbrirMapas();
            });
            // V2.1m: o VOLTAR da garagem do free play volta à escolha HISTÓRIA / FREE PLAY (antes ia direto ao menu)
            if (!DoisJogadores) ITMGaragemTeste.AoVoltar = () => { ITMEventoSemana.Ativo = false; AbrirHistoria(); };
        }

        // garagem do jogador 2 (voltar = garagem do jogador 1)
        void AbrirGaragem2()
        {
            ITMGaragemTeste.AbrirJogador2(p2 =>
            {
                PlayerPrefs.SetInt(ITMMultijogador.ChavePiloto2, Mathf.Clamp(p2, 0, ITMElenco.Total - 1));
                PlayerPrefs.SetString(ITMMultijogador.ChaveKart2, ITMLoja.KartGratis);   // chassis (o modelo vem da garagem)
                PlayerPrefs.Save();
                AbrirMapas();
            }, AbrirGaragem);
        }

        // o chassis por baixo do modelo da garagem é sempre o do kart grátis
        public static void GuardarChassis()
        {
            var o = ITMKarts.Opcoes;
            for (int i = 0; i < o.Count; i++) if (o[i].chave == ITMLoja.KartGratis) { ITMKarts.Guardar(i); break; }
            PlayerPrefs.Save();
        }

        void AbrirMapas()
        {
            ITMEscolhaMapa.Abrir(mapa, i =>
            {
                int m = ITMEscolhaMapa.ModoEscolhido;
                // V2.1: as taças antigas saíram do free play (passaram a ser o MODO HISTÓRIA)
                ITMTacasAB.EventoAtivo = -1;
                ITMModo.Atual = m == 2 ? ITMModo.Modo.ContraRelogio : m == 3 ? ITMModo.Modo.Fruta : ITMModo.Modo.Corrida;
                mapa = i;
                Iniciar();
            }, DoisJogadores ? (System.Action)AbrirGaragem2 : AbrirGaragem);
        }

        void AbrirTaca(int t)
        {
            ITMJanelaTaca.Abrir(Mathf.Max(0, t), (cena, modo) =>
            {
                ITMModo.Atual = modo;
                mapa = ITMMapas.Indice(cena);
                Iniciar();
            }, AbrirMapas);
        }

        void Iniciar()
        {
            ITMHistoria.Sair();   // V2.1: corrida do free play
            var m = ITMMapas.Lista[Mathf.Clamp(mapa, 0, ITMMapas.Lista.Length - 1)];
            if (!m.Disponivel) { ITMSons.Erro(); AbrirMapas(); return; }
            PlayerPrefs.SetString("ITM_Mapa", m.cena);
            PlayerPrefs.Save();
            ITMCarregamento.Ir(m.cena);
        }
    }
}
