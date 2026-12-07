using System.Collections.Generic;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace ITMJogo
{
    // V2.2 MODO ONLINE "JOGAR COM AMIGOS" (2 a 5 jogadores, só amigos, sem bots).
    //  - uma SALA com código (pela internet, Unity Relay) ou com o IP do anfitrião (rede local);
    //  - o anfitrião escolhe o mapa (3 voltas ou A-B) e as regras: TUDO LIBERADO ou O MEU JOGO, velocidade igual,
    //    itens, poderes e voltas; cada um escolhe o piloto, a versão e o kart e carrega em PRONTO;
    //  - na corrida cada PC conduz o SEU kart e manda a posição ~20 vezes por segundo; os outros karts aparecem a
    //    seguir essas posições (ITMRemoto). Os itens e poderes correm em todos os PCs e quem é atingido decide no SEU PC;
    //  - no fim: classificação, tempos, pontos da sala, destaques e votação REVANCHE / VOLTAR À SALA.
    // Este script guarda a sala e trata as mensagens; a rede está no ITMOnlineRede e a corrida no ITMOnlineCorrida.
    public class ITMOnline : MonoBehaviour
    {
        public const int MaxJogadores = 5, Protocolo = 1;
        public const float TempoDepoisDoPrimeiro = 30f;     // a corrida acaba 30 s depois de o 1.º cortar a meta
        public const float TempoVotacao = 20f;
        public static readonly int[] PontosLugar = { 10, 8, 6, 4, 2 };
        public static string Versao { get { return Application.version + "/p" + Protocolo + "/m" + ITMMapas.Lista.Length; } }

        static ITMOnline inst;
        static readonly List<ITMJogadorOnline> vazia = new List<ITMJogadorOnline>();

        // ------------------------------------------------------------ estado público (para a UI e para a corrida)
        public static bool Ativo { get { return inst != null && inst.ligado; } }
        public static bool ALigar { get { return inst != null && inst.aLigar; } }
        public static bool EmCorrida { get { return inst != null && inst.ligado && inst.corrida; } }
        public static bool EAnfitriao { get { return inst != null && inst.anfitriao; } }
        public static bool PelaInternet { get { return inst != null && inst.internet; } }
        public static string Codigo { get { return inst != null ? inst.codigo : ""; } }
        public static ITMRegrasOnline Regras { get { return inst != null ? inst.regras : new ITMRegrasOnline(); } }
        public static ITMRegrasOnline RegrasCorrida { get { return inst != null && inst.regrasCorrida != null ? inst.regrasCorrida : Regras; } }
        public static List<ITMJogadorOnline> Jogadores { get { return inst != null ? inst.jogadores : vazia; } }
        public static int MeuLugar { get { return inst != null ? inst.meuLugar : -1; } }
        public static ITMJogadorOnline Eu { get { return De(MeuLugar); } }
        public static ITMJogadorOnline De(int lugar)
        {
            if (inst == null) return null;
            foreach (var j in inst.jogadores) if (j.lugar == lugar) return j;
            return null;
        }

        // corrida
        public static string CenaCorrida { get { return inst != null ? inst.cena : ""; } }
        public static int[] Grelha { get { return inst != null && inst.grelha != null ? inst.grelha : new int[0]; } }
        public static int Semente { get { return inst != null ? inst.semente : 0; } }
        public static double T0 { get { return inst != null ? inst.t0 : -1; } }
        public static float Passo01 { get { return inst != null ? inst.passo01 : 0.5f; } }
        public static bool HaResultados { get { return inst != null && inst.haResultados; } }
        public static double FimVotos { get { return inst != null ? inst.fimVotos : 0; } }
        public static int VotosRevanche { get { return inst != null ? inst.votosRev : 0; } }
        public static int VotosSala { get { return inst != null ? inst.votosSala : 0; } }
        public static double PrimeiroFim { get { return inst != null ? inst.primeiroFimT : -1; } }

        public static event System.Action Mudou;                 // a sala mudou (jogadores, escolhas, regras)
        public static event System.Action<int, string> Frase;    // (lugar, texto): chat rápido e avisos
        public static event System.Action<string> Erro;          // não deu para ligar / perdeu-se a ligação
        public static event System.Action Resultados;            // chegaram os resultados da corrida
        public static string MotivoSaida = "";                   // mostrado no menu depois de sair

        // ------------------------------------------------------------ estado interno
        bool ligado, aLigar, anfitriao, internet, corrida, haResultados;
        string codigo = "";
        int meuLugar = -1;
        readonly ITMRegrasOnline regras = new ITMRegrasOnline();
        ITMRegrasOnline regrasCorrida;
        readonly List<ITMJogadorOnline> jogadores = new List<ITMJogadorOnline>();
        float salaSujaT = -1f, proxSalaT, ligarAte = -1f;
        bool salaSuja;
        readonly Dictionary<ulong, float> semOla = new Dictionary<ulong, float>();
        // corrida (anfitrião)
        string cena = "";
        int[] grelha; int semente; double t0 = -1; float passo01 = 0.5f;
        float irEm = -1f;
        bool partidaEnviada, resultadosEnviados;
        double primeiroFimT = -1, fimVotos;
        int votosRev, votosSala;
        bool decidido;
        List<int> ultimaClassificacao;
        bool runInBackgroundAntes;

        static ITMOnline Garantir()
        {
            if (inst != null) return inst;
            var go = new GameObject("ITM_Online");
            DontDestroyOnLoad(go);
            inst = go.AddComponent<ITMOnline>();
            return inst;
        }

        void Awake()
        {
            SceneManager.sceneLoaded += AoCarregarCena;
            ITMOnlineRede.AoReceber = Receber;
            ITMOnlineRede.AoLigar = QuandoLiga;
            ITMOnlineRede.AoDesligar = QuandoDesliga;
            ITMOnlineRede.AoFalhar = () => SairPorErro("A LIGAÇÃO À REDE FALHOU.");
        }

        void OnDestroy()
        {
            SceneManager.sceneLoaded -= AoCarregarCena;
            if (inst == this) inst = null;
        }

        void OnApplicationQuit() { if (ligado) ITMOnlineRede.Desligar(); }

        // ================================================================== LIGAR
        public static void CriarInternet()
        {
            var o = Garantir(); if (o.ligado || o.aLigar) return;
            o.Comecar(true, true);
            o.CriarInternetAsync();
        }

        async void CriarInternetAsync()
        {
            bool wss = ITMOnlineServicos.ModoEscola;
            try
            {
                string c;
                try { c = await ITMOnlineServicos.Criar(MaxJogadores, wss); }
                catch (System.Exception e1)
                {
                    // V2.2b: a rede bloqueou o Relay normal (UDP)? tenta logo outra vez pelo modo escola (WebSocket)
                    if (wss || !aLigar || !ITMOnlineServicos.ErroDeRede(e1)) throw;
                    Debug.LogWarning("ITM online: o Relay normal falhou (" + e1.Message + "); a tentar o MODO ESCOLA (WebSocket)");
                    await ITMOnlineServicos.Sair();
                    ITMOnlineRede.Destruir();
                    await System.Threading.Tasks.Task.Delay(400);   // o NetworkManager velho só desaparece no fim do frame
                    wss = true;
                    c = await ITMOnlineServicos.Criar(MaxJogadores, true);
                    ITMOnlineServicos.ModoEscola = true;   // nesta rede funciona assim: fica ligado para a próxima
                }
                if (!aLigar) { await ITMOnlineServicos.Sair(); return; }   // cancelou entretanto
                codigo = c;
                if (!ITMOnlineRede.EAnfitriao) { SairPorErro("A SALA FOI CRIADA, MAS O JOGO NÃO FICOU COMO ANFITRIÃO."); return; }
                FicouAnfitriao();
            }
            catch (System.Exception e) { Debug.LogWarning("ITM online: " + e); SairPorErro(ITMOnlineServicos.Explicar(e)); }
        }

        public static void EntrarInternet(string cod)
        {
            cod = (cod ?? "").Trim().ToUpperInvariant().Replace(" ", "");
            if (cod.Length < 4) { var e = Erro; if (e != null) e("ESCREVE O CÓDIGO DA SALA (6 LETRAS)."); return; }
            var o = Garantir(); if (o.ligado || o.aLigar) return;
            o.Comecar(true, false);
            o.codigo = cod;
            o.tentouWss = false;
            o.EntrarInternetAsync(cod, ITMOnlineServicos.ModoEscola);
        }

        async void EntrarInternetAsync(string cod, bool wss)
        {
            try
            {
                try { await ITMOnlineServicos.Entrar(cod, wss); }
                catch (System.Exception e1)
                {
                    if (wss || !aLigar || !ITMOnlineServicos.ErroDeRede(e1)) throw;
                    Debug.LogWarning("ITM online: o Relay normal falhou (" + e1.Message + "); a tentar o MODO ESCOLA (WebSocket)");
                    await ITMOnlineServicos.Sair();
                    ITMOnlineRede.Destruir();
                    await System.Threading.Tasks.Task.Delay(400);   // o NetworkManager velho só desaparece no fim do frame
                    wss = true;
                    await ITMOnlineServicos.Entrar(cod, true);
                }
                if (!aLigar) { await ITMOnlineServicos.Sair(); return; }
                tentouWss = wss;
                ligarAte = Time.realtimeSinceStartup + 15f;   // espera pela ligação do Netcode e pela resposta do anfitrião
            }
            catch (System.Exception e) { Debug.LogWarning("ITM online: " + e); SairPorErro(ITMOnlineServicos.Explicar(e)); }
        }
        bool tentouWss;

        // V2.2b: entrou na sessão mas o Netcode não chegou ao anfitrião em 15 s (UDP bloqueado): sai e entra pelo modo escola
        async void TentarOutraVezComWss()
        {
            string cod = codigo;
            ligarAte = -1f;
            await ITMOnlineServicos.Sair();
            ITMOnlineRede.Destruir();
            await System.Threading.Tasks.Task.Delay(400);
            if (!aLigar) return;
            Debug.LogWarning("ITM online: sem resposta do anfitrião; a tentar o MODO ESCOLA (WebSocket)");
            EntrarInternetAsync(cod, true);
        }

        public static void CriarLan()
        {
            var o = Garantir(); if (o.ligado || o.aLigar) return;
            o.Comecar(false, true);
            if (!ITMOnlineRede.ComecarAnfitriaoLan()) { o.SairPorErro("NÃO DEU PARA ABRIR A SALA (A PORTA " + ITMOnlineRede.PortaLan + " ESTÁ OCUPADA?)."); return; }
            o.codigo = ITMOnlineRede.IpLocal();
            o.FicouAnfitriao();
        }

        public static void EntrarLan(string ip)
        {
            ip = (ip ?? "").Trim();
            if (ip.Length < 7) { var e = Erro; if (e != null) e("ESCREVE O IP DO ANFITRIÃO (EX.: 192.168.1.20)."); return; }
            var o = Garantir(); if (o.ligado || o.aLigar) return;
            o.Comecar(false, false);
            o.codigo = ip;
            if (!ITMOnlineRede.ComecarClienteLan(ip)) { o.SairPorErro("ESSE IP NÃO É VÁLIDO."); return; }
            o.ligarAte = Time.realtimeSinceStartup + 10f;
        }

        void Comecar(bool net, bool anf)
        {
            aLigar = true; ligado = false; internet = net; anfitriao = anf; corrida = false; haResultados = false;
            jogadores.Clear(); semOla.Clear(); meuLugar = -1; codigo = ""; ultimaClassificacao = null;
            runInBackgroundAntes = Application.runInBackground;
            Application.runInBackground = true;   // ao trocar de janela o jogo não pode parar (os outros continuam a correr)
            MotivoSaida = "";
        }

        void FicouAnfitriao()
        {
            aLigar = false; ligado = true; anfitriao = true;
            var eu = NovoJogadorLocal();
            eu.lugar = 0; eu.cliente = ITMOnlineRede.MeuId; eu.pronto = true;
            jogadores.Add(eu);
            meuLugar = 0;
            regras.mapa = Mathf.Clamp(PlayerPrefs.GetInt("ITM_On_Mapa", PrimeiroMapa()), 0, ITMMapas.Lista.Length - 1);
            if (!ITMMapas.Lista[regras.mapa].Existe) regras.mapa = PrimeiroMapa();
            SujarSala();
            Avisar();
        }

        static int PrimeiroMapa()
        {
            for (int i = 0; i < ITMMapas.Lista.Length; i++) if (ITMMapas.Lista[i].Existe) return i;
            return 0;
        }

        // o meu jogador (nome, título e a última escolha online guardada)
        static ITMJogadorOnline NovoJogadorLocal()
        {
            var j = new ITMJogadorOnline();
            j.nome = ITMProgresso.Nome(1);
            j.titulo = ITMProgresso.TextoTitulo(ITMProgresso.Titulo(1));
            j.piloto = PlayerPrefs.GetInt("ITM_On_Piloto", PlayerPrefs.GetInt("ITM_Piloto", 0));
            j.variante = PlayerPrefs.GetInt("ITM_On_Variante", ITMVariantes.Escolhida(j.piloto));
            j.kart = PlayerPrefs.GetInt("ITM_On_Kart", ITMGaragemTeste.KartAtual());
            j.ouro = PlayerPrefs.GetInt("ITM_On_Ouro", 0) == 1;
            Validar(j, Regras.tudoLiberado);
            return j;
        }

        // ------------------------------------------------------------ escolhas válidas (O MEU JOGO = só o que tens na conta)
        public static bool PilotoValido(int id, bool tudo)
        {
            if (id < 0 || id >= ITMPersonagens.ITMElenco.Total || ITMSkins.Removido(id)) return false;
            return tudo || ITMLoja.PilotoDesbloqueado(id);
        }
        public static bool VarianteValida(int id, int v, bool tudo)
        {
            if (v < 0 || v >= ITMVariantes.Total || !ITMVariantes.Existe(id, v)) return false;
            return tudo || v == ITMVariantes.Normal || ITMVariantes.Desbloqueada(id, v);
        }
        public static bool KartValido(int k, bool tudo)
        {
            if (k < 0 || k >= ITMGaragemTeste.Total) return false;
            return tudo || ITMGaragemTeste.Aberto(k);
        }

        public static void Validar(ITMJogadorOnline j, bool tudo)
        {
            if (!PilotoValido(j.piloto, tudo)) j.piloto = ITMLoja.PilotoGratis;
            if (!VarianteValida(j.piloto, j.variante, tudo)) j.variante = ITMVariantes.Normal;
            if (!KartValido(j.kart, tudo)) j.kart = 0;
            if (tudo) j.nivel = 5;
            else
            {
                int[] g; bool ouroLigado;
                ITMGaragemTeste.ProgressoDe(j.kart, out g, out ouroLigado);
                j.nivel = ITMGaragemTeste.SoLenda(j.kart) ? 5 : ITMGaragemTeste.NivelDeGomos(g[0] + g[1] + g[2] + g[3]);
            }
            bool podeOuro = j.nivel == 5 && (tudo || ITMGemas.DouradoComprado(ITMGaragemTeste.IdKart(j.kart)));
            if (!podeOuro) j.ouro = false;
        }

        // velocidade, aceleração, manobra e força do MEU kart na corrida online
        public static void StatsLocais(bool ab, out float kmh, out float acel, out float vir, out float forca)
        {
            var r = RegrasCorrida;
            var e = Eu;
            if (r.igualar || e == null)
            {
                kmh = ab ? 132f : 112f; acel = 12.4f; vir = 4.3f; forca = 1.5f;   // a meio da tabela dos karts LENDA
                return;
            }
            int k = Mathf.Clamp(e.kart, 0, ITMGaragemTeste.Total - 1);
            int[] g = { ITMGaragemTeste.Segmentos, ITMGaragemTeste.Segmentos, ITMGaragemTeste.Segmentos, ITMGaragemTeste.Segmentos };
            if (!r.tudoLiberado) { bool o; ITMGaragemTeste.ProgressoDe(k, out g, out o); }
            kmh = ITMGaragemTeste.Kmh(k, g[0], ab);
            acel = ITMGaragemTeste.Acel(k, g[1]);
            vir = ITMGaragemTeste.Viragem(k, g[2]);
            forca = ITMGaragemTeste.Forca(k, g[3]);
            if (!r.tudoLiberado && e.ouro && e.nivel == 5 && ITMGemas.DouradoComprado(ITMGaragemTeste.IdKart(k))) kmh += ITMVariantes.BonusDourado;
        }

        public static int PilotoLocal(int padrao) { var e = EmCorrida ? Eu : null; return e != null ? e.piloto : padrao; }
        public static int VarianteLocal(int padrao) { var e = EmCorrida ? Eu : null; return e != null ? e.variante : padrao; }

        // ================================================================== SAIR
        public static void Sair(string motivo = "")
        {
            if (inst == null) return;
            inst.Fechar(motivo);
        }

        void SairPorErro(string msg)
        {
            bool estava = ligado || aLigar;
            Fechar(msg);
            if (estava) { var e = Erro; if (e != null) e(msg); }
        }

        async void Fechar(string motivo)
        {
            bool estavaNaCorrida = corrida;
            bool net = internet;
            ligado = aLigar = corrida = anfitriao = haResultados = false;
            jogadores.Clear(); meuLugar = -1; codigo = ""; regrasCorrida = null;
            Application.runInBackground = runInBackgroundAntes;
            MotivoSaida = motivo ?? "";
            if (estavaNaCorrida || SceneManager.GetActiveScene().name != ITMMenuPrincipal.Cena)
            {
                Time.timeScale = 1f;
                if (Application.CanStreamedLevelBeLoaded(ITMMenuPrincipal.Cena)) SceneManager.LoadScene(ITMMenuPrincipal.Cena);
            }
            Avisar();
            await System.Threading.Tasks.Task.Yield();   // não desligar a rede dentro de uma chamada da própria rede
            if (net) await ITMOnlineServicos.Sair();
            if (!ligado && !aLigar) ITMOnlineRede.Destruir();   // (se entretanto não se abriu outra sala)
        }

        // ================================================================== AÇÕES DA SALA
        public static void MudarEscolha(int piloto, int variante, int kart, bool ouro)
        {
            var e = Eu; if (e == null) return;
            e.piloto = piloto; e.variante = variante; e.kart = kart; e.ouro = ouro;
            Validar(e, Regras.tudoLiberado);
            PlayerPrefs.SetInt("ITM_On_Piloto", e.piloto); PlayerPrefs.SetInt("ITM_On_Variante", e.variante);
            PlayerPrefs.SetInt("ITM_On_Kart", e.kart); PlayerPrefs.SetInt("ITM_On_Ouro", e.ouro ? 1 : 0);
            inst.EnviarEscolha();
        }

        public static void Pronto(bool p)
        {
            var e = Eu; if (e == null) return;
            e.pronto = p;
            inst.EnviarEscolha();
        }

        void EnviarEscolha()
        {
            var e = Eu; if (e == null) return;
            if (anfitriao) { SujarSala(); Avisar(); return; }
            var w = new ITMEscritor(ITMMsg.Escolha);
            EscreverPerfil(w, e);
            w.B(e.pronto);
            ITMOnlineRede.Enviar(ITMOnlineRede.IdAnfitriao, w.Bytes(), true);
            Avisar();
        }

        static void EscreverPerfil(ITMEscritor w, ITMJogadorOnline j) { w.I(j.piloto).I(j.variante).I(j.kart).I(j.nivel).B(j.ouro); }
        static void LerPerfil(ITMLeitor r, ITMJogadorOnline j) { j.piloto = r.I(); j.variante = r.I(); j.kart = r.I(); j.nivel = Mathf.Clamp(r.I(), 1, 5); j.ouro = r.B(); }

        public static void MudarRegras(System.Action<ITMRegrasOnline> mudar)
        {
            if (!EAnfitriao || EmCorrida) return;
            mudar(inst.regras);
            inst.regras.voltas = Mathf.Clamp(inst.regras.voltas, 1, 5);
            PlayerPrefs.SetInt("ITM_On_Mapa", inst.regras.mapa);
            // ao mudar de regra (TUDO LIBERADO <-> O MEU JOGO) as escolhas voltam a ser validadas
            var e = Eu; if (e != null) Validar(e, inst.regras.tudoLiberado);
            foreach (var j in inst.jogadores) if (j.lugar != 0) j.pronto = false;   // regras novas: confirmam outra vez
            inst.SujarSala();
            Avisar();
        }

        public static void Expulsar(int lugar)
        {
            if (!EAnfitriao || lugar == 0) return;
            var j = De(lugar); if (j == null) return;
            ITMOnlineRede.Expulsar(j.cliente, "O ANFITRIÃO TIROU-TE DA SALA.");
        }

        public static void Dizer(int frase)
        {
            if (!Ativo) return;
            var w = new ITMEscritor(ITMMsg.Chat).I(MeuLugar).I(frase);
            inst.Difundir(w.Bytes(), true);
            var f = Frase; if (f != null) f(MeuLugar, ITMFrasesOnline.De(frase));
            ITMOnlineCorrida.Balao(MeuLugar, ITMFrasesOnline.De(frase));
        }

        // o anfitrião pode começar? (devolve o motivo se não puder)
        public static string PodeComecar()
        {
            if (!EAnfitriao) return "SÓ O ANFITRIÃO COMEÇA";
            if (Jogadores.Count < 2) return "À ESPERA DE AMIGOS (MÍN. 2)";
            foreach (var j in Jogadores) if (j.lugar != 0 && !j.pronto) return "FALTA " + j.nome + " FICAR PRONTO";
            var m = ITMMapas.Lista[Mathf.Clamp(Regras.mapa, 0, ITMMapas.Lista.Length - 1)];
            if (!m.Existe) return "ESTE MAPA NÃO ESTÁ NA BUILD";
            return null;
        }

        public static void ComecarCorrida()
        {
            if (PodeComecar() != null) return;
            inst.EnviarIr();
        }

        // grelha: 1.ª corrida ao calhas; depois, pela ordem inversa da última (quem ganhou parte atrás, como no Mario Kart)
        void EnviarIr()
        {
            var lugares = new List<int>();
            foreach (var j in jogadores) lugares.Add(j.lugar);
            var rnd = new System.Random(System.Environment.TickCount);
            if (ultimaClassificacao != null && ultimaClassificacao.Count > 0)
            {
                var ord = new List<int>();
                for (int i = ultimaClassificacao.Count - 1; i >= 0; i--) if (lugares.Contains(ultimaClassificacao[i])) ord.Add(ultimaClassificacao[i]);
                foreach (var l in lugares) if (!ord.Contains(l)) ord.Insert(0, l);   // quem entrou depois parte à frente
                lugares = ord;
            }
            else
                for (int i = lugares.Count - 1; i > 0; i--) { int k = rnd.Next(i + 1); int t = lugares[i]; lugares[i] = lugares[k]; lugares[k] = t; }
            var m = ITMMapas.Lista[Mathf.Clamp(regras.mapa, 0, ITMMapas.Lista.Length - 1)];
            var w = new ITMEscritor(ITMMsg.Ir).S(m.cena).I(rnd.Next(1, int.MaxValue));
            regras.Escrever(w);
            w.I(lugares.Count);
            foreach (var l in lugares) w.I(l);
            AnfitriaoParaTodos(w.Bytes());
        }

        public static void Votar(int v)
        {
            var e = Eu; if (e == null || !HaResultados) return;
            e.voto = v;
            if (EAnfitriao) inst.ContarVotos();
            else ITMOnlineRede.Enviar(ITMOnlineRede.IdAnfitriao, new ITMEscritor(ITMMsg.Voto).I(v).Bytes(), true);
            Avisar();
        }

        // ================================================================== CORRIDA (chamado pelo ITMOnlineCorrida)
        public static void CenaPronta()
        {
            if (!EmCorrida) return;
            var e = Eu; if (e != null) e.cenaPronta = true;
            if (EAnfitriao) return;
            ITMOnlineRede.Enviar(ITMOnlineRede.IdAnfitriao, new ITMEscritor(ITMMsg.CenaPronta).Bytes(), true);
        }

        public static void Terminei(float tempo, float melhorVolta)
        {
            var e = Eu; if (e == null || e.terminou || !EmCorrida) return;
            e.terminou = true; e.tempo = tempo; e.melhorVolta = melhorVolta;
            var w = new ITMEscritor(ITMMsg.Fim).I(MeuLugar).F(tempo).F(melhorVolta);
            inst.Difundir(w.Bytes(), true);
            if (EAnfitriao) inst.AlguemTerminou();
            Avisar();
        }

        // eventos da corrida (estado do kart, itens, pancadas...): o ITMOnlineCorrida monta a mensagem
        public static void Mandar(byte[] m, bool fiavel) { if (EmCorrida) inst.Difundir(m, fiavel); }

        // ================================================================== ENVIO
        // um evento meu para todos: o cliente manda ao anfitrião (que reencaminha); o anfitrião manda a todos os clientes
        void Difundir(byte[] m, bool fiavel)
        {
            if (!ligado) return;
            if (anfitriao) { foreach (var id in ITMOnlineRede.Clientes()) if (id != ITMOnlineRede.MeuId) ITMOnlineRede.Enviar(id, m, fiavel); }
            else ITMOnlineRede.Enviar(ITMOnlineRede.IdAnfitriao, m, fiavel);
        }

        // mensagem do anfitrião para todos (incluindo ele próprio, que a trata logo)
        void AnfitriaoParaTodos(byte[] m)
        {
            foreach (var id in ITMOnlineRede.Clientes()) if (id != ITMOnlineRede.MeuId) ITMOnlineRede.Enviar(id, m, true);
            Tratar(ITMOnlineRede.MeuId, m);
        }

        void SujarSala() { salaSuja = true; }

        void EnviarSala()
        {
            salaSuja = false;
            proxSalaT = Time.realtimeSinceStartup + 2f;
            foreach (var j in jogadores) j.ping = ITMOnlineRede.Ping(j.cliente);
            var w = new ITMEscritor(ITMMsg.Sala);
            regras.Escrever(w);
            w.B(corrida);
            w.I(jogadores.Count);
            foreach (var j in jogadores)
            {
                w.I(j.lugar).U(j.cliente).S(j.nome).S(j.titulo);
                EscreverPerfil(w, j);
                w.B(j.pronto).I(j.ping).I(j.pontos).I(j.vitorias).I(j.corridas);
            }
            var b = w.Bytes();
            foreach (var id in ITMOnlineRede.Clientes()) if (id != ITMOnlineRede.MeuId) ITMOnlineRede.Enviar(id, b, true);
        }

        static void Avisar() { var m = Mudou; if (m != null) m(); }

        // ================================================================== RECEÇÃO
        void QuandoLiga(ulong id)
        {
            if (anfitriao)
            {
                if (id != ITMOnlineRede.MeuId) semOla[id] = Time.realtimeSinceStartup + 10f;
                return;
            }
            if (id != ITMOnlineRede.MeuId) return;
            // liguei-me ao anfitrião: apresento-me
            var eu = NovoJogadorLocal();
            var w = new ITMEscritor(ITMMsg.Ola).I(Protocolo).S(Versao).S(eu.nome).S(eu.titulo);
            EscreverPerfil(w, eu);
            ITMOnlineRede.Enviar(ITMOnlineRede.IdAnfitriao, w.Bytes(), true);
        }

        void QuandoDesliga(ulong id, string motivo)
        {
            if (!ligado && !aLigar) return;
            if (!anfitriao)
            {
                // o cliente perdeu a ligação ao anfitrião (ou foi expulso)
                string m = !string.IsNullOrEmpty(motivo) ? motivo : aLigar ? "NÃO DEU PARA ENTRAR NA SALA." : "O ANFITRIÃO FECHOU A SALA (OU A LIGAÇÃO CAIU).";
                SairPorErro(m);
                return;
            }
            if (id == ITMOnlineRede.MeuId) return;
            semOla.Remove(id);
            ITMJogadorOnline saiu = null;
            foreach (var j in jogadores) if (j.cliente == id) saiu = j;
            if (saiu == null) return;
            jogadores.Remove(saiu);
            if (corrida)
            {
                AnfitriaoParaTodos(new ITMEscritor(ITMMsg.Saiu).I(saiu.lugar).S(saiu.nome).Bytes());
                VerFimCorrida();
                if (haResultados) ContarVotos();
            }
            else AnfitriaoParaTodos(new ITMEscritor(ITMMsg.Aviso).S(saiu.nome + " SAIU DA SALA").Bytes());
            SujarSala();
            Avisar();
        }

        void Receber(ulong de, byte[] b)
        {
            if (b == null || b.Length == 0) return;
            try { Tratar(de, b); }
            catch (System.Exception e) { Debug.LogWarning("ITM online: mensagem " + b[0] + " com erro: " + e.Message); }
        }

        void Tratar(ulong de, byte[] b)
        {
            var r = new ITMLeitor(b);
            byte t = r.tipo;
            if (ITMMsg.EDifusao(t))
            {
                int origem = r.I();
                if (anfitriao)
                {
                    if (de != ITMOnlineRede.MeuId)
                    {
                        // segurança: um cliente só fala por ele próprio
                        var dj = DoCliente(de);
                        if (dj == null || dj.lugar != origem) return;
                        foreach (var id in ITMOnlineRede.Clientes())
                            if (id != de && id != ITMOnlineRede.MeuId) ITMOnlineRede.Enviar(id, b, t != ITMMsg.Estado);
                    }
                }
                if (origem == meuLugar) return;
                TratarDifusao(t, origem, r);
                return;
            }
            if (anfitriao && de != ITMOnlineRede.MeuId)
            {
                switch (t)
                {
                    case ITMMsg.Ola: Ola(de, r); break;
                    case ITMMsg.Escolha:
                        {
                            var j = DoCliente(de); if (j == null) return;
                            LerPerfil(r, j); j.pronto = r.B();
                            SujarSala(); Avisar();
                            break;
                        }
                    case ITMMsg.CenaPronta:
                        {
                            var j = DoCliente(de); if (j != null) j.cenaPronta = true;
                            break;
                        }
                    case ITMMsg.Voto:
                        {
                            var j = DoCliente(de); if (j == null) return;
                            j.voto = r.I(); ContarVotos();
                            break;
                        }
                }
                return;
            }
            // mensagens do anfitrião (ou do próprio anfitrião para si)
            switch (t)
            {
                case ITMMsg.Sala: if (!anfitriao) LerSala(r); break;
                case ITMMsg.Ir: Ir(r); break;
                case ITMMsg.Partida: t0 = r.D(); passo01 = r.F(); break;
                case ITMMsg.Resultados: LerResultados(r); break;
                case ITMMsg.Votos:
                    votosRev = r.I(); votosSala = r.I(); fimVotos = ITMOnlineRede.Tempo + r.F();
                    Avisar();
                    break;
                case ITMMsg.VoltarSala: VoltarSala(); break;
                case ITMMsg.Aviso:
                    {
                        string s = r.S();
                        var f = Frase; if (f != null) f(-1, s);
                        break;
                    }
                case ITMMsg.Saiu:
                    {
                        int l = r.I(); string n = r.S();
                        var j = De(l); if (j != null && !anfitriao) jogadores.Remove(j);
                        ITMOnlineCorrida.Saiu(l, n);
                        var f = Frase; if (f != null) f(-1, n + " SAIU DA SALA");
                        Avisar();
                        break;
                    }
            }
        }

        ITMJogadorOnline DoCliente(ulong id)
        {
            foreach (var j in jogadores) if (j.cliente == id) return j;
            return null;
        }

        void Ola(ulong de, ITMLeitor r)
        {
            semOla.Remove(de);
            int prot = r.I(); string ver = r.S();
            var j = new ITMJogadorOnline();
            j.nome = Limpar(r.S()); j.titulo = r.S();
            LerPerfil(r, j);
            if (prot != Protocolo || ver != Versao) { ITMOnlineRede.Expulsar(de, "O TEU JOGO É DIFERENTE DO DO ANFITRIÃO (VERSÃO " + ver + " / " + Versao + "). USEM O MESMO .EXE."); return; }
            if (corrida) { ITMOnlineRede.Expulsar(de, "A SALA ESTÁ A MEIO DE UMA CORRIDA. TENTA DAQUI A POUCO."); return; }
            if (jogadores.Count >= MaxJogadores) { ITMOnlineRede.Expulsar(de, "A SALA ESTÁ CHEIA (MÁX. 5)."); return; }
            if (DoCliente(de) != null) return;
            int lugar = 1;
            while (De(lugar) != null && lugar < MaxJogadores) lugar++;
            j.lugar = lugar; j.cliente = de; j.pronto = false;
            // nomes iguais: o segundo fica com um número
            string baseN = string.IsNullOrEmpty(j.nome) ? "JOGADOR" : j.nome; int n = 2;
            while (NomeUsado(j.nome)) j.nome = baseN + " " + n++;
            jogadores.Add(j);
            jogadores.Sort((a, c) => a.lugar.CompareTo(c.lugar));
            SujarSala();
            AnfitriaoParaTodos(new ITMEscritor(ITMMsg.Aviso).S(j.nome + " ENTROU NA SALA").Bytes());
            Avisar();
        }

        bool NomeUsado(string n) { foreach (var o in jogadores) if (o.nome == n) return true; return false; }

        static string Limpar(string n)
        {
            n = (n ?? "").Replace("<", "").Replace(">", "").Trim();
            if (n.Length > 14) n = n.Substring(0, 14);
            return n.ToUpperInvariant();
        }

        void LerSala(ITMLeitor r)
        {
            bool tudoAntes = regras.tudoLiberado;
            regras.Ler(r);
            r.B();   // corrida (só informativo)
            int n = r.I();
            var novos = new List<ITMJogadorOnline>();
            for (int i = 0; i < n; i++)
            {
                var j = new ITMJogadorOnline();
                j.lugar = r.I(); j.cliente = r.U(); j.nome = r.S(); j.titulo = r.S();
                LerPerfil(r, j);
                j.pronto = r.B(); j.ping = r.I(); j.pontos = r.I(); j.vitorias = r.I(); j.corridas = r.I();
                // guarda o que é da corrida (estado local) para não se perder com a sala nova
                var velho = De(j.lugar);
                if (velho != null && velho.cliente == j.cliente)
                {
                    j.cenaPronta = velho.cenaPronta; j.terminou = velho.terminou; j.tempo = velho.tempo; j.melhorVolta = velho.melhorVolta;
                    j.acertos = velho.acertos; j.atingido = velho.atingido; j.voto = velho.voto; j.lugarFinal = velho.lugarFinal;
                }
                novos.Add(j);
            }
            jogadores.Clear(); jogadores.AddRange(novos);
            bool primeira = meuLugar < 0;
            meuLugar = -1;
            foreach (var j in jogadores) if (j.cliente == ITMOnlineRede.MeuId) meuLugar = j.lugar;
            if (meuLugar >= 0 && aLigar)
            {
                aLigar = false; ligado = true; ligarAte = -1f;
                if (internet && ITMOnlineServicos.UltimaComWss) ITMOnlineServicos.ModoEscola = true;   // V2.2b: nesta rede só dá assim
            }
            // regra mudou para O MEU JOGO: a minha escolha tem de ser uma coisa que eu tenho
            var e = Eu;
            if (e != null && !corrida)
            {
                var antes = new int[] { e.piloto, e.variante, e.kart, e.nivel, e.ouro ? 1 : 0 };
                Validar(e, regras.tudoLiberado);
                bool mudou = antes[0] != e.piloto || antes[1] != e.variante || antes[2] != e.kart || antes[3] != e.nivel || antes[4] != (e.ouro ? 1 : 0);
                if (mudou || (primeira && meuLugar >= 0) || tudoAntes != regras.tudoLiberado) EnviarEscolha();
            }
            Avisar();
        }

        void TratarDifusao(byte t, int origem, ITMLeitor r)
        {
            switch (t)
            {
                case ITMMsg.Estado:
                    {
                        double tm = r.D(); Vector3 p = r.V(); Quaternion q = r.Q(); Vector3 v = r.V(); byte fl = r.Y();
                        ITMOnlineCorrida.Estado(origem, tm, p, q, v, fl);
                        break;
                    }
                case ITMMsg.Item: { int it = r.I(); bool poder = r.B(); ITMOnlineCorrida.Item(origem, it, poder); break; }
                case ITMMsg.Atingido:
                    {
                        int atac = r.I(); string arma = r.S(); float dur = r.F();
                        var v = De(origem); if (v != null) v.atingido++;
                        var a = De(atac); if (a != null && atac != origem) a.acertos++;
                        ITMOnlineCorrida.Atingido(origem, atac, arma, dur);
                        break;
                    }
                case ITMMsg.EscudoFim: ITMOnlineCorrida.EscudoFim(origem); break;
                case ITMMsg.Partiu: ITMOnlineCorrida.Partiu(origem); break;
                case ITMMsg.Fim:
                    {
                        float tempo = r.F(), melhor = r.F();
                        var j = De(origem);
                        if (j != null) { j.terminou = true; j.tempo = tempo; j.melhorVolta = melhor; }
                        ITMOnlineCorrida.Fim(origem);
                        if (anfitriao) AlguemTerminou();
                        Avisar();
                        break;
                    }
                case ITMMsg.Chat:
                    {
                        string s = ITMFrasesOnline.De(r.I());
                        var f = Frase; if (f != null) f(origem, s);
                        ITMOnlineCorrida.Balao(origem, s);
                        break;
                    }
                case ITMMsg.Empurrao:
                    {
                        int alvo = r.I(); Vector3 imp = r.V();
                        if (alvo == meuLugar) ITMOnlineCorrida.Empurrao(origem, imp);
                        break;
                    }
            }
        }

        // ------------------------------------------------------------ IR PARA A CORRIDA
        void Ir(ITMLeitor r)
        {
            cena = r.S(); semente = r.I();
            regrasCorrida = new ITMRegrasOnline(); regrasCorrida.Ler(r);
            int n = r.I(); grelha = new int[n];
            for (int i = 0; i < n; i++) grelha[i] = r.I();
            t0 = -1; passo01 = 0.5f; haResultados = false; partidaEnviada = resultadosEnviados = decidido = false;
            primeiroFimT = -1; votosRev = votosSala = 0;
            foreach (var j in jogadores) j.LimparCorrida();
            corrida = true;
            irEm = Time.realtimeSinceStartup;
            // corrida normal: sem história, sem taças, sem evento da semana, 1 jogador neste PC
            PlayerPrefs.SetInt(ITMMultijogador.ChaveJogadores, 1);
            ITMTacasAB.EventoAtivo = -1;
            ITMHistoria.Sair();
            ITMEventoSemana.Ativo = false;
            ITMModo.Atual = ITMModo.Modo.Corrida;
            ITMSelecaoPersonagem.GuardarChassis();
            Avisar();
            ITMCarregamento.Ir(cena);
        }

        void AlguemTerminou()
        {
            if (primeiroFimT < 0) primeiroFimT = ITMOnlineRede.Tempo;
            VerFimCorrida();
        }

        void VerFimCorrida()
        {
            if (!anfitriao || !corrida || resultadosEnviados || !partidaEnviada) return;
            bool todos = true;
            foreach (var j in jogadores) if (!j.terminou) todos = false;
            bool tempo = primeiroFimT >= 0 && ITMOnlineRede.Tempo - primeiroFimT > TempoDepoisDoPrimeiro;
            if (todos || tempo || jogadores.Count == 0) EnviarResultados();
        }

        void EnviarResultados()
        {
            resultadosEnviados = true;
            var acabaram = new List<ITMJogadorOnline>(); var faltam = new List<ITMJogadorOnline>();
            foreach (var j in jogadores) (j.terminou ? acabaram : faltam).Add(j);
            acabaram.Sort((a, b) => a.tempo.CompareTo(b.tempo));
            faltam.Sort((a, b) => ITMOnlineCorrida.ProgressoDe(b.lugar).CompareTo(ITMOnlineCorrida.ProgressoDe(a.lugar)));
            var ordem = new List<ITMJogadorOnline>(acabaram); ordem.AddRange(faltam);
            ultimaClassificacao = new List<int>();
            var w = new ITMEscritor(ITMMsg.Resultados).I(ordem.Count);
            for (int i = 0; i < ordem.Count; i++)
            {
                var j = ordem[i];
                int pts = j.terminou ? PontosLugar[Mathf.Min(i, PontosLugar.Length - 1)] : 1;
                j.pontos += pts; j.corridas++;
                if (i == 0 && j.terminou) j.vitorias++;
                ultimaClassificacao.Add(j.lugar);
                w.I(j.lugar).I(i + 1).B(j.terminou).F(j.tempo).F(j.melhorVolta).I(pts).I(j.acertos).I(j.atingido).I(j.pontos).I(j.vitorias).I(j.corridas);
            }
            w.F(TempoVotacao);
            AnfitriaoParaTodos(w.Bytes());
            SujarSala();
        }

        void LerResultados(ITMLeitor r)
        {
            int n = r.I();
            for (int i = 0; i < n; i++)
            {
                int lugar = r.I();
                var j = De(lugar) ?? new ITMJogadorOnline();
                j.lugarFinal = r.I(); j.terminou = r.B(); j.tempo = r.F(); j.melhorVolta = r.F(); r.I();
                j.acertos = r.I(); j.atingido = r.I(); j.pontos = r.I(); j.vitorias = r.I(); j.corridas = r.I();
                j.voto = -1;
            }
            fimVotos = ITMOnlineRede.Tempo + r.F();
            votosRev = votosSala = 0; decidido = false;
            haResultados = true;
            var ev = Resultados; if (ev != null) ev();
            Avisar();
        }

        void ContarVotos()
        {
            if (!anfitriao || !haResultados || decidido) return;
            int rev = 0, sal = 0, faltam = 0;
            foreach (var j in jogadores) { if (j.voto == 0) rev++; else if (j.voto == 1) sal++; else faltam++; }
            votosRev = rev; votosSala = sal;
            float resta = Mathf.Max(0f, (float)(fimVotos - ITMOnlineRede.Tempo));
            AnfitriaoParaTodos(new ITMEscritor(ITMMsg.Votos).I(rev).I(sal).F(resta).Bytes());
            if (faltam == 0 || resta <= 0f) Decidir();
        }

        void Decidir()
        {
            if (decidido) return;
            decidido = true;
            bool revanche = jogadores.Count >= 2 && votosRev >= votosSala && votosRev > 0;
            if (revanche) EnviarIr();
            else AnfitriaoParaTodos(new ITMEscritor(ITMMsg.VoltarSala).Bytes());
        }

        void VoltarSala()
        {
            corrida = false; haResultados = false;
            foreach (var j in jogadores) { j.LimparCorrida(); if (j.lugar != 0) j.pronto = false; }
            if (anfitriao) SujarSala();
            Time.timeScale = 1f;
            SceneManager.LoadScene(ITMMenuPrincipal.Cena);
            Avisar();
        }

        void AoCarregarCena(Scene s, LoadSceneMode m)
        {
            if (s.name != ITMMenuPrincipal.Cena) return;
            if (ligado && !corrida) ITMOnlineUI.AbrirSala();
            else if (!string.IsNullOrEmpty(MotivoSaida))
            {
                string msg = MotivoSaida; MotivoSaida = "";
                ITMAvisos.Mostrar("SAÍSTE DA SALA ONLINE", msg, ITMUI.Hex("B040FF"));
            }
        }

        // ================================================================== CICLO
        void Update()
        {
            float agora = Time.realtimeSinceStartup;
            if (aLigar && ligarAte > 0f && agora > ligarAte)
            {
                if (internet && !anfitriao && !tentouWss) { tentouWss = true; TentarOutraVezComWss(); return; }
                SairPorErro(internet ? "O ANFITRIÃO NÃO RESPONDEU. TENTA OUTRA VEZ." : "NÃO ENCONTREI A SALA NESSE IP. ESTÃO NA MESMA REDE? A FIREWALL DO WINDOWS DEIXOU? (PORTA " + ITMOnlineRede.PortaLan + ")");
                return;
            }
            if (!ligado || !anfitriao) return;
            // quem se liga e não se apresenta em 10 s sai
            if (semOla.Count > 0)
            {
                ulong fora = ulong.MaxValue;
                foreach (var kv in semOla) if (agora > kv.Value) fora = kv.Key;
                if (fora != ulong.MaxValue) { semOla.Remove(fora); ITMOnlineRede.Expulsar(fora, "SEM RESPOSTA DO JOGO."); }
            }
            if ((salaSuja && agora > salaSujaT) || agora > proxSalaT) { salaSujaT = agora + 0.15f; EnviarSala(); }
            if (!corrida) return;
            // todos com a cena carregada (ou 25 s de espera): PARTIDA daqui a 2,5 s, ao mesmo tempo para todos
            if (!partidaEnviada)
            {
                bool todos = true;
                foreach (var j in jogadores) if (!j.cenaPronta) todos = false;
                if ((todos && jogadores.Count > 0) || agora - irEm > 25f)
                {
                    partidaEnviada = true;
                    var w = new ITMEscritor(ITMMsg.Partida).D(ITMOnlineRede.Tempo + 2.5).F(Random.value);
                    AnfitriaoParaTodos(w.Bytes());
                }
                return;
            }
            if (!resultadosEnviados) VerFimCorrida();
            else if (haResultados && !decidido && ITMOnlineRede.Tempo > fimVotos) Decidir();
        }
    }
}
