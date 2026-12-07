// Stubs do Netcode for GameObjects 2.x, do Unity Transport e dos Unity Gaming Services (Multiplayer/Sessions),
// só com as assinaturas REAIS usadas pelo modo online do ITM Kart (V2.2). Não é para correr.
#pragma warning disable 0067, 0649, 0169, 0414
using System;
using System.Collections.Generic;
using System.Threading.Tasks;

namespace Unity.Collections
{
    public enum Allocator { Invalid = 0, None = 1, Temp = 2, TempJob = 3, Persistent = 4 }
}

namespace Unity.Netcode
{
    public enum NetworkDelivery { Unreliable, UnreliableSequenced, Reliable, ReliableSequenced, ReliableFragmentedSequenced }

    public struct NetworkTime { public double Time { get { return 0; } } public float TimeAsFloat { get { return 0f; } } }

    public struct FastBufferWriter : IDisposable
    {
        public FastBufferWriter(int size, Unity.Collections.Allocator allocator, int maxSize = -1) { }
        public void WriteBytesSafe(byte[] value, int size = -1, int offset = 0) { }
        public void Dispose() { }
    }

    public struct FastBufferReader : IDisposable
    {
        public int Length { get { return 0; } }
        public int Position { get { return 0; } }
        public void ReadBytesSafe(ref byte[] value, int size, int offset = 0) { }
        public void Dispose() { }
    }

    public class CustomMessagingManager
    {
        public delegate void HandleNamedMessageDelegate(ulong senderClientId, FastBufferReader messagePayload);
        public void RegisterNamedMessageHandler(string name, HandleNamedMessageDelegate callback) { }
        public void UnregisterNamedMessageHandler(string name) { }
        public void SendNamedMessage(string messageName, ulong clientId, FastBufferWriter messageStream, NetworkDelivery networkDelivery = NetworkDelivery.ReliableSequenced) { }
        public void SendNamedMessageToAll(string messageName, FastBufferWriter messageStream, NetworkDelivery networkDelivery = NetworkDelivery.ReliableSequenced) { }
    }

    public abstract class NetworkTransport : UnityEngine.MonoBehaviour
    {
        public abstract ulong GetCurrentRtt(ulong clientId);
    }

    public class NetworkConfig
    {
        public NetworkTransport NetworkTransport;
        public bool EnableSceneManagement = true;
        public bool ConnectionApproval;
        public uint TickRate = 30;
    }

    public class NetworkManager : UnityEngine.MonoBehaviour
    {
        public const ulong ServerClientId = 0;
        public static NetworkManager Singleton { get { return null; } }
        public NetworkConfig NetworkConfig;
        public bool IsServer { get { return false; } }
        public bool IsHost { get { return false; } }
        public bool IsClient { get { return false; } }
        public bool IsListening { get { return false; } }
        public bool IsConnectedClient { get { return false; } }
        public bool ShutdownInProgress { get { return false; } }
        public ulong LocalClientId { get { return 0; } }
        public IReadOnlyList<ulong> ConnectedClientsIds { get { return null; } }
        public NetworkTime ServerTime { get { return default(NetworkTime); } }
        public NetworkTime LocalTime { get { return default(NetworkTime); } }
        public CustomMessagingManager CustomMessagingManager { get { return null; } }
        public string DisconnectReason { get { return ""; } }
        public event Action<ulong> OnClientConnectedCallback;
        public event Action<ulong> OnClientDisconnectCallback;
        public event Action OnClientStarted;
        public event Action OnServerStarted;
        public event Action OnTransportFailure;
        public bool StartHost() { return false; }
        public bool StartClient() { return false; }
        public bool StartServer() { return false; }
        public void Shutdown(bool discardMessageQueue = false) { }
        public void DisconnectClient(ulong clientId) { }
        public void DisconnectClient(ulong clientId, string reason) { }
    }
}

namespace Unity.Netcode.Transports.UTP
{
    public class UnityTransport : Unity.Netcode.NetworkTransport
    {
        public void SetConnectionData(string ipv4Address, ushort port, string listenAddress = null) { }
        public override ulong GetCurrentRtt(ulong clientId) { return 0; }
    }
}

namespace Unity.Services.Core
{
    public enum ServicesInitializationState { Uninitialized, Initializing, Initialized }
    public class InitializationOptions { }
    public static class UnityServices
    {
        public static ServicesInitializationState State { get { return ServicesInitializationState.Uninitialized; } }
        public static Task InitializeAsync() { return null; }
        public static Task InitializeAsync(InitializationOptions options) { return null; }
    }
}

namespace Unity.Services.Authentication
{
    public class SignInOptions { }
    public interface IAuthenticationService
    {
        bool IsSignedIn { get; }
        string PlayerId { get; }
        void SwitchProfile(string profile);
        Task SignInAnonymouslyAsync(SignInOptions options = null);
    }
    public static class AuthenticationService { public static IAuthenticationService Instance { get { return null; } } }
}

namespace Unity.Services.Multiplayer
{
    public class BaseSessionOptions { }
    public class SessionOptions : BaseSessionOptions
    {
        public int MaxPlayers { get; set; }
        public string Name { get; set; }
        public bool IsPrivate { get; set; }
    }
    public class JoinSessionOptions : BaseSessionOptions { }
    public enum RelayProtocol { Default, UDP, DTLS, WSS }
    public class NetworkOptions { public RelayProtocol RelayProtocol { get; set; } }
    public static class SessionOptionsExtensions
    {
        public static T WithRelayNetwork<T>(this T options) where T : SessionOptions { return options; }
        public static T WithNetworkOptions<T>(this T options, NetworkOptions networkOptions) where T : BaseSessionOptions { return options; }
    }
    public interface ISession
    {
        string Id { get; }
        string Code { get; }
        bool IsHost { get; }
        int PlayerCount { get; }
        int MaxPlayers { get; }
        Task LeaveAsync();
    }
    public interface IMultiplayerService
    {
        Task<ISession> CreateSessionAsync(SessionOptions sessionOptions);
        Task<ISession> JoinSessionByCodeAsync(string sessionCode, JoinSessionOptions sessionOptions = null);
    }
    public static class MultiplayerService { public static IMultiplayerService Instance { get { return null; } } }
}
