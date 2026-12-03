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

        // cria a sala e devolve o código (6 letras) para os amigos
        public static async Task<string> Criar(int maxJogadores)
        {
            await Iniciar();
            ITMOnlineRede.Preparar();
            var opcoes = new Unity.Services.Multiplayer.SessionOptions { MaxPlayers = maxJogadores };
            opcoes = opcoes.WithRelayNetwork();
            sessao = await Unity.Services.Multiplayer.MultiplayerService.Instance.CreateSessionAsync(opcoes);
            return sessao != null ? sessao.Code : "";
        }

        public static async Task Entrar(string codigo)
        {
            await Iniciar();
            ITMOnlineRede.Preparar();
            sessao = await Unity.Services.Multiplayer.MultiplayerService.Instance.JoinSessionByCodeAsync(codigo);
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
                return "SEM INTERNET (OU A REDE DA ESCOLA BLOQUEIA). TENTA A REDE LOCAL.";
            return "NÃO DEU PARA LIGAR: " + (m.Length > 80 ? m.Substring(0, 80) : m).ToUpperInvariant();
        }
    }
}
