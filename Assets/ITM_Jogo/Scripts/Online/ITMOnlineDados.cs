using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace ITMJogo
{
    // V2.2 ONLINE: dados da sala e das mensagens (sem nada da rede: isso fica no ITMOnline / ITMOnlineRede).
    //  - cada jogador tem um LUGAR (0 = anfitrião, 1..4 = amigos, pela ordem de entrada);
    //  - as mensagens são bytes simples: 1 byte com o tipo e depois os campos (BinaryWriter / BinaryReader).

    public class ITMJogadorOnline
    {
        public int lugar = -1;
        public ulong cliente;
        public string nome = "", titulo = "";
        public int piloto, variante, kart, nivel = 5;
        public bool ouro, pronto;
        public int ping;
        // placar da sala (soma enquanto jogam juntos)
        public int pontos, vitorias, corridas;
        // corrida atual
        public bool cenaPronta, terminou, saiu;
        public float tempo = -1f, melhorVolta = -1f;
        public int acertos, atingido, voto = -1, lugarFinal;

        public void LimparCorrida()
        {
            cenaPronta = terminou = saiu = false;
            tempo = melhorVolta = -1f;
            acertos = atingido = 0; voto = -1; lugarFinal = 0;
        }
    }

    public class ITMRegrasOnline
    {
        public int mapa;                 // índice em ITMMapas.Lista
        public bool tudoLiberado = true; // false = "O MEU JOGO" (cada um com o que tem na conta)
        public bool igualar = true;      // todos com a mesma velocidade (o kart só muda o aspeto e o estilo)
        public bool itens = true;        // caixas de itens nas pistas
        public bool poderes = true;      // poderes das personagens (nas descidas A-B)
        public int voltas = 3;           // só nos circuitos (1..5)

        public void Escrever(ITMEscritor w)
        {
            w.I(mapa); w.B(tudoLiberado); w.B(igualar); w.B(itens); w.B(poderes); w.I(voltas);
        }
        public void Ler(ITMLeitor r)
        {
            mapa = r.I(); tudoLiberado = r.B(); igualar = r.B(); itens = r.B(); poderes = r.B(); voltas = Mathf.Clamp(r.I(), 1, 5);
        }
        public ITMRegrasOnline Copia()
        {
            return new ITMRegrasOnline { mapa = mapa, tudoLiberado = tudoLiberado, igualar = igualar, itens = itens, poderes = poderes, voltas = voltas };
        }
    }

    // tipos de mensagens
    public static class ITMMsg
    {
        // anfitrião -> todos
        public const byte Sala = 1, Ir = 2, Partida = 3, Resultados = 4, Votos = 5, VoltarSala = 6, Aviso = 7, Saiu = 8;
        // cliente -> anfitrião
        public const byte Ola = 20, Escolha = 21, CenaPronta = 22, Voto = 23;
        // de um jogador para todos (o anfitrião reencaminha); levam sempre o lugar de quem as mandou
        public const byte Estado = 40, Item = 41, Atingido = 42, EscudoFim = 43, Partiu = 44, Fim = 45, Chat = 46, Empurrao = 47;

        public static bool EDifusao(byte t) { return t >= 40 && t < 60; }
    }

    public class ITMEscritor
    {
        readonly MemoryStream ms = new MemoryStream(64);
        readonly BinaryWriter w;
        public ITMEscritor(byte tipo) { w = new BinaryWriter(ms); w.Write(tipo); }
        public ITMEscritor I(int v) { w.Write(v); return this; }
        public ITMEscritor F(float v) { w.Write(v); return this; }
        public ITMEscritor D(double v) { w.Write(v); return this; }
        public ITMEscritor B(bool v) { w.Write(v); return this; }
        public ITMEscritor Y(byte v) { w.Write(v); return this; }
        public ITMEscritor U(ulong v) { w.Write(v); return this; }
        public ITMEscritor S(string v) { w.Write(v ?? ""); return this; }
        public ITMEscritor V(Vector3 v) { w.Write(v.x); w.Write(v.y); w.Write(v.z); return this; }
        public ITMEscritor Q(Quaternion q) { w.Write(q.x); w.Write(q.y); w.Write(q.z); w.Write(q.w); return this; }
        public byte[] Bytes() { w.Flush(); return ms.ToArray(); }
    }

    public class ITMLeitor
    {
        readonly BinaryReader r;
        public readonly byte tipo;
        public ITMLeitor(byte[] b) { r = new BinaryReader(new MemoryStream(b)); tipo = r.ReadByte(); }
        public int I() { return r.ReadInt32(); }
        public float F() { return r.ReadSingle(); }
        public double D() { return r.ReadDouble(); }
        public bool B() { return r.ReadBoolean(); }
        public byte Y() { return r.ReadByte(); }
        public ulong U() { return r.ReadUInt64(); }
        public string S() { return r.ReadString(); }
        public Vector3 V() { return new Vector3(r.ReadSingle(), r.ReadSingle(), r.ReadSingle()); }
        public Quaternion Q() { return new Quaternion(r.ReadSingle(), r.ReadSingle(), r.ReadSingle(), r.ReadSingle()); }
    }

    // frases rápidas (chat sem escrever: nada de palavrões nem textos compridos na sala)
    public static class ITMFrasesOnline
    {
        public static readonly string[] Lista = { "BORA!", "GG!", "AHAHAH", "DESCULPA!", "ESPERA AÍ!", "REVANCHE?", "BOA CORRIDA!", "VOU GANHAR!" };
        public static string De(int i) { return Lista[Mathf.Clamp(i, 0, Lista.Length - 1)]; }
    }

    // contadores da missão online e títulos que ela dá
    public static class ITMMissaoOnline
    {
        public const int Meta = 3;                                   // corridas online acabadas (com pelo menos 1 amigo)
        public const string TituloPiloto = "x:piloto online";        // missão: 3 corridas online
        public const string TituloRei = "x:rei da sala";             // bónus: ganhar uma corrida online contra 2 ou mais amigos
        public const int PremioMoedas = 1500;

        public static int Feitas { get { return ITMProgresso.Contador("online_corridas"); } }
        public static int Vitorias { get { return ITMProgresso.Contador("online_vitorias"); } }
        public static bool Completa { get { return ITMProgresso.TituloDesbloqueado(TituloPiloto); } }

        // chamado no fim de cada corrida online (lugar 1 = venceu; jogadores = quantos acabaram a corrida na sala)
        // V2.2b: devolve o texto do prémio (ou null) para aparecer DENTRO do ecrã de resultados — o aviso do topo ficava por
        // cima do título "RESULTADOS"
        public static string Corrida(int lugar, int jogadores, bool aviso = true)
        {
            if (jogadores < 2) return null;
            string msg = null;
            int n = ITMProgresso.Somar("online_corridas");
            if (lugar == 1) ITMProgresso.Somar("online_vitorias");
            if (n >= Meta && !ITMProgresso.TituloDesbloqueado(TituloPiloto))
            {
                ITMProgresso.DesbloquearTitulo(TituloPiloto);
                ITMLoja.Ganhar(PremioMoedas);
                msg = "MISSÃO ONLINE COMPLETA! título PILOTO ONLINE + " + PremioMoedas + " moedas (equipa-o no PERFIL)";
                if (aviso) ITMAvisos.Mostrar("MISSÃO ONLINE COMPLETA!", "título PILOTO ONLINE + " + PremioMoedas + " moedas · equipa-o no PERFIL", ITMUI.Hex("B040FF"));
            }
            if (lugar == 1 && jogadores >= 3 && !ITMProgresso.TituloDesbloqueado(TituloRei))
            {
                ITMProgresso.DesbloquearTitulo(TituloRei);
                msg = (msg != null ? msg + "   ·   " : "") + "REI DA SALA! ganhaste a 2 ou mais amigos";
                if (aviso) ITMAvisos.Mostrar("REI DA SALA!", "ganhaste a 2 ou mais amigos · título REI DA SALA", ITMUI.Amarelo);
            }
            PlayerPrefs.Save();
            return msg;
        }
    }

    // grelha de partida igual em todos os PCs: os 5 lugares da cena (jogador + 4 bots) ordenados pela pista
    public static class ITMGrelhaOnline
    {
        public static List<Pose> Ordenar(List<Pose> lugares, Vector3[] pontos)
        {
            var r = new List<Pose>(lugares);
            if (pontos == null || pontos.Length < 4) return r;
            Vector3 o = pontos[0], f = pontos[3] - pontos[0]; f.y = 0f;
            if (f.sqrMagnitude < 0.01f) f = Vector3.forward;
            f.Normalize();
            Vector3 dir = Vector3.Cross(Vector3.up, f);
            r.Sort((a, b) =>
            {
                float fa = Vector3.Dot(a.position - o, f), fb = Vector3.Dot(b.position - o, f);
                if (Mathf.Abs(fa - fb) > 0.6f) return fb.CompareTo(fa);       // mais à frente primeiro
                return Vector3.Dot(a.position - o, dir).CompareTo(Vector3.Dot(b.position - o, dir));   // depois da esquerda para a direita
            });
            return r;
        }
    }
}
