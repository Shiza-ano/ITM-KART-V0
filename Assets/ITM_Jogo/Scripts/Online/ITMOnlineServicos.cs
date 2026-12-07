using System.Threading.Tasks;
using Unity.Services.Multiplayer;   // (precisa do using para o WithRelayNetwork, que é um método de extensão)
using UnityEngine;

namespace ITMJogo
{
    // V2.2 ONLINE PELA INTERNET: salas com CÓDIGO através dos Unity Gaming Services (pacote com.unity.services.multiplayer).
    // O Relay da Unity liga os PCs sem mexer no router; quem cria a sala é o anfitrião (o Netcode arranca sozinho).
    // Precisa do projeto ligado aos serviços da Unity (Edit > Project Settings > Services). Sem isso, joga-se em REDE LOCAL.
    public static class ITMOnlineServicos
    {
        static Unity.Services.Multiplayer.ISession sessao;

        public static bool EmSessao { get { return sessao != null; } }

        static async Task Iniciar()
        {
            if (Unity.Services.Core.UnityServices.State != Unity.Services.Core.ServicesInitializationState.Initialized)
                await Unity.Services.Core.UnityServices.InitializeAsync();
            var auth = Unity.Services.Authentication.AuthenticationService.Instance;
            if (!auth.IsSignedIn)
            {
                // um perfil novo em cada arranque: assim dá para testar com 2 jogos abertos no mesmo PC (cada um é um jogador)
                try { auth.SwitchProfile("itm" + UnityEngine.Random.Range(10000000, 99999999)); } catch (System.Exception) { }
                await auth.SignInAnonymouslyAsync();
            }
        }

        // V2.2b MODO ESCOLA: as redes das escolas costumam bloquear o UDP (o Relay normal usa DTLS sobre UDP). Com o modo
        // escola a ligação ao Relay vai por WebSocket seguro (WSS, sobre TCP), que passa em muitas firewalls. Fica um pouco
        // mais lento (o TCP espera pelos pacotes perdidos), por isso só se usa quando é preciso. Cada PC escolhe o seu:
        // o anfitrião pode estar em casa com o normal e os amigos na escola com o modo escola.
        public static bool ModoEscola
        {
            get { return PlayerPrefs.GetInt("ITM_On_WSS", 0) == 1; }
            set { PlayerPrefs.SetInt("ITM_On_WSS", value ? 1 : 0); PlayerPrefs.Save(); }
        }
        public static bool UltimaComWss { get; private set; }

        static Unity.Services.Multiplayer.NetworkOptions Protocolo(bool wss)
        {
            return new Unity.Services.Multiplayer.NetworkOptions
            {
                RelayProtocol = wss ? Unity.Services.Multiplayer.RelayProtocol.WSS : Unity.Services.Multiplayer.RelayProtocol.Default
            };
        }

        // cria a sala e devolve o código (6 letras) para os amigos
        public static async Task<string> Criar(int maxJogadores, bool wss)
        {
            await Iniciar();
            ITMOnlineRede.Preparar();
            var opcoes = new Unity.Services.Multiplayer.SessionOptions { MaxPlayers = maxJogadores };
            opcoes = opcoes.WithRelayNetwork();
            if (wss) opcoes = opcoes.WithNetworkOptions(Protocolo(true));
            UltimaComWss = wss;
            sessao = await Unity.Services.Multiplayer.MultiplayerService.Instance.CreateSessionAsync(opcoes);
            return sessao != null ? sessao.Code : "";
        }

        public static async Task Entrar(string codigo, bool wss)
        {
            await Iniciar();
            ITMOnlineRede.Preparar();
            var opcoes = new Unity.Services.Multiplayer.JoinSessionOptions();
            if (wss) opcoes = opcoes.WithNetworkOptions(Protocolo(true));
            UltimaComWss = wss;
            sessao = await Unity.Services.Multiplayer.MultiplayerService.Instance.JoinSessionByCodeAsync(codigo, opcoes);
        }

        // erro de rede (vale a pena tentar outra vez com o modo escola)?
        public static bool ErroDeRede(System.Exception e)
        {
            string l = e != null ? (e.Message ?? "").ToLowerInvariant() : "";
            return !(l.Contains("not found") || l.Contains("invalid") || l.Contains("code") || l.Contains("full") ||
                     l.Contains("project") || l.Contains("unauthorized") || l.Contains("forbidden") || l.Contains("environment"));
        }

        public static async Task Sair()
        {
            var s = sessao;
            sessao = null;
            if (s == null) return;
            try { await s.LeaveAsync(); }
            catch (System.Exception e) { UnityEngine.Debug.LogWarning("ITM online: erro ao sair da sessão: " + e.Message); }
        }

        // mensagem curta e em português para os erros mais comuns
        public static string Explicar(System.Exception e)
        {
            string m = e != null ? (e.Message ?? "") : "";
            string l = m.ToLowerInvariant();
            if (l.Contains("project") || l.Contains("cloud") || l.Contains("environment") || l.Contains("unauthorized") || l.Contains("forbidden"))
                return "O JOGO NÃO ESTÁ LIGADO AOS SERVIÇOS DA UNITY. USA A REDE LOCAL (ver LEIA-ME).";
            if (l.Contains("not found") || l.Contains("invalid") || l.Contains("code"))
                return "CÓDIGO ERRADO OU A SALA JÁ FECHOU.";
            if (l.Contains("full")) return "A SALA ESTÁ CHEIA (MÁX. 5).";
            if (l.Contains("network") || l.Contains("connect") || l.Contains("timeout") || l.Contains("dns"))
                return "SEM INTERNET OU A REDE BLOQUEIA (JÁ TENTEI O MODO ESCOLA). USA A REDE LOCAL OU O HOTSPOT DO TELEMÓVEL.";
            return "NÃO DEU PARA LIGAR: " + (m.Length > 80 ? m.Substring(0, 80) : m).ToUpperInvariant();
        }
    }
}
