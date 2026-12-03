using System.Collections.Generic;
using UnityEngine;

namespace ITMJogo
{
    // V2.2 ONLINE: a única parte que fala com o Netcode for GameObjects (pacote com.unity.netcode.gameobjects 2.x).
    // Não usa NetworkObjects nem prefabs de rede (o jogo monta os karts e os pilotos em código): só o NetworkManager, o
    // UnityTransport e MENSAGENS COM NOME ("ITMK") — cada jogador manda o estado do SEU kart e os eventos (itens,
    // pancadas, fim) e o anfitrião reencaminha para os outros. Assim nada precisa de ser preparado no Editor.
    public static class ITMOnlineRede
    {
        public const string NomeMsg = "ITMK";
        public const ushort PortaLan = 7788;

        static Unity.Netcode.NetworkManager nm;
        static Unity.Netcode.Transports.UTP.UnityTransport transporte;
        static bool registado;

        public static System.Action<ulong, byte[]> AoReceber;     // (de quem, bytes)
        public static System.Action<ulong> AoLigar;               // anfitrião: entrou um cliente · cliente: liguei-me (id = o meu)
        public static System.Action<ulong, string> AoDesligar;    // (quem saiu, motivo) · no cliente, id = o meu = perdi a ligação
        public static System.Action AoFalhar;                     // falha do transporte (rede caiu)

        public static Unity.Netcode.NetworkManager Gestor { get { return nm; } }
        public static bool Ligado { get { return nm != null && nm.IsListening; } }
        public static bool EAnfitriao { get { return nm != null && nm.IsServer; } }
        public static bool ClienteLigado { get { return nm != null && nm.IsConnectedClient; } }
        public static ulong MeuId { get { return nm != null ? nm.LocalClientId : 0UL; } }
        public static ulong IdAnfitriao { get { return Unity.Netcode.NetworkManager.ServerClientId; } }

        // relógio partilhado (o do anfitrião): serve para começar a corrida ao mesmo tempo e para suavizar os karts
        public static double Tempo
        {
            get
            {
                if (nm != null && nm.IsListening) return nm.ServerTime.Time;
                return Time.realtimeSinceStartupAsDouble;
            }
        }

        // cria o NetworkManager por código (objeto desligado enquanto se configura: o Awake do NetworkManager já o encontra pronto)
        public static Unity.Netcode.NetworkManager Preparar()
        {
            if (nm != null) return nm;
            var existente = Unity.Netcode.NetworkManager.Singleton;
            if (existente != null) { nm = existente; transporte = existente.GetComponent<Unity.Netcode.Transports.UTP.UnityTransport>(); Ligar(); return nm; }
            var go = new GameObject("ITM_Rede");
            go.SetActive(false);
            Object.DontDestroyOnLoad(go);
            transporte = go.AddComponent<Unity.Netcode.Transports.UTP.UnityTransport>();
            nm = go.AddComponent<Unity.Netcode.NetworkManager>();
            if (nm.NetworkConfig == null) nm.NetworkConfig = new Unity.Netcode.NetworkConfig();
            nm.NetworkConfig.NetworkTransport = transporte;
            nm.NetworkConfig.EnableSceneManagement = false;   // as cenas são mudadas pelo jogo (ITMCarregamento)
            nm.NetworkConfig.ConnectionApproval = false;
            go.SetActive(true);
            Ligar();
            return nm;
        }

        static void Ligar()
        {
            nm.OnClientConnectedCallback -= QuandoLiga; nm.OnClientConnectedCallback += QuandoLiga;
            nm.OnClientDisconnectCallback -= QuandoDesliga; nm.OnClientDisconnectCallback += QuandoDesliga;
            nm.OnClientStarted -= Registar; nm.OnClientStarted += Registar;
            nm.OnServerStarted -= Registar; nm.OnServerStarted += Registar;
            nm.OnTransportFailure -= QuandoFalha; nm.OnTransportFailure += QuandoFalha;
        }

        static void Registar()
        {
            if (nm == null || nm.CustomMessagingManager == null) return;
            if (registado) nm.CustomMessagingManager.UnregisterNamedMessageHandler(NomeMsg);
            nm.CustomMessagingManager.RegisterNamedMessageHandler(NomeMsg, QuandoRecebe);
            registado = true;
        }

        static void QuandoRecebe(ulong de, Unity.Netcode.FastBufferReader leitor)
        {
            int n = leitor.Length - leitor.Position;
            if (n <= 0) return;
            var b = new byte[n];
            leitor.ReadBytesSafe(ref b, n);
            var a = AoReceber; if (a != null) a(de, b);
        }

        static void QuandoLiga(ulong id) { var a = AoLigar; if (a != null) a(id); }
        static void QuandoDesliga(ulong id)
        {
            string motivo = "";
            try { if (nm != null && !nm.IsServer) motivo = nm.DisconnectReason; } catch (System.Exception) { }
            var a = AoDesligar; if (a != null) a(id, motivo ?? "");
        }
        static void QuandoFalha() { var a = AoFalhar; if (a != null) a(); }

        // ------------------------------------------------------------ rede local (LAN): IP + porta, sem contas nem serviços
        public static bool ComecarAnfitriaoLan()
        {
            Preparar();
            transporte.SetConnectionData("127.0.0.1", PortaLan, "0.0.0.0");
            bool ok = nm.StartHost();
            if (ok) Registar();
            return ok;
        }

        public static bool ComecarClienteLan(string ip)
        {
            Preparar();
            transporte.SetConnectionData(ip, PortaLan);
            bool ok = nm.StartClient();
            if (ok) Registar();
            return ok;
        }

        // ------------------------------------------------------------ enviar
        public static void Enviar(ulong para, byte[] dados, bool fiavel)
        {
            if (nm == null || !nm.IsListening || nm.CustomMessagingManager == null || dados == null || dados.Length == 0) return;
            var entrega = fiavel ? Unity.Netcode.NetworkDelivery.ReliableFragmentedSequenced : Unity.Netcode.NetworkDelivery.Unreliable;
            using (var w = new Unity.Netcode.FastBufferWriter(dados.Length + 16, Unity.Collections.Allocator.Temp))
            {
                w.WriteBytesSafe(dados);
                nm.CustomMessagingManager.SendNamedMessage(NomeMsg, para, w, entrega);
            }
        }

        // só no anfitrião: os ids dos clientes ligados (inclui o próprio anfitrião)
        public static List<ulong> Clientes()
        {
            var r = new List<ulong>();
            if (nm == null || !nm.IsServer) return r;
            foreach (var id in nm.ConnectedClientsIds) r.Add(id);
            return r;
        }

        public static int Ping(ulong id)
        {
            if (nm == null || !nm.IsListening || nm.NetworkConfig == null || nm.NetworkConfig.NetworkTransport == null) return 0;
            if (nm.IsServer && id == nm.LocalClientId) return 0;
            try { return (int)nm.NetworkConfig.NetworkTransport.GetCurrentRtt(id); } catch (System.Exception) { return 0; }
        }

        public static void Expulsar(ulong id, string motivo)
        {
            if (nm == null || !nm.IsServer || id == nm.LocalClientId) return;
            try { nm.DisconnectClient(id, motivo); } catch (System.Exception) { }
        }

        public static void Desligar()
        {
            registado = false;
            if (nm == null) return;
            try
            {
                if (nm.CustomMessagingManager != null) nm.CustomMessagingManager.UnregisterNamedMessageHandler(NomeMsg);
                if (nm.IsListening) nm.Shutdown();
            }
            catch (System.Exception e) { Debug.LogWarning("ITM online: erro ao desligar a rede: " + e.Message); }
        }

        // apaga o NetworkManager (a próxima sala cria um novo, limpo)
        public static void Destruir()
        {
            Desligar();
            if (nm != null)
            {
                nm.OnClientConnectedCallback -= QuandoLiga;
                nm.OnClientDisconnectCallback -= QuandoDesliga;
                nm.OnClientStarted -= Registar;
                nm.OnServerStarted -= Registar;
                nm.OnTransportFailure -= QuandoFalha;
                Object.Destroy(nm.gameObject);
            }
            nm = null; transporte = null;
        }

        // IP deste PC na rede local (para o anfitrião dizer aos amigos)
        public static string IpLocal()
        {
            try
            {
                foreach (var ip in System.Net.Dns.GetHostEntry(System.Net.Dns.GetHostName()).AddressList)
                {
                    if (ip.AddressFamily != System.Net.Sockets.AddressFamily.InterNetwork) continue;
                    string s = ip.ToString();
                    if (s.StartsWith("127.") || s.StartsWith("169.254.")) continue;
                    return s;
                }
            }
            catch (System.Exception) { }
            return "?";
        }
    }
}
