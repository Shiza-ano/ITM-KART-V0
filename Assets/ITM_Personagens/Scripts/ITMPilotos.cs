using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace ITMPersonagens
{
    // Põe as personagens ITM a conduzir os karts do Karting Microgame.
    // Desliga por completo o piloto original (PlayerIdle) e senta a nossa personagem no mesmo sítio;
    // ela inclina-se sozinha nas curvas (ITMInclinar).
    public class ITMPilotos : MonoBehaviour
    {
        [Tooltip("Personagem do jogador: 0 Paulo, 1 Kuma, 2 Mecha Paulo, 3 Animatronic, 4 Golden, 5 Dino, 6 Mecha Dino, 7 Indian Pride, 8 Team Dino, 9 Team Magma, 10 Mourão, 11 Jhonny B., 12 Santos, 13 Magma, 14 PNG Guy, 15 MJC, 16 Francesinha")]
        public int pilotoJogador = 0;
        [Tooltip("Lembra a última personagem escolhida com C/V")]
        public bool usarEscolhaGuardada = true;
        [Tooltip("Os bots também levam personagens ITM (escolhidas ao calhas)")]
        public bool personagensNosBots = true;
        [Tooltip("Aumenta ou diminui o tamanho dos pilotos")]
        [Range(0.6f, 1.6f)] public float ajusteTamanho = 1f;
        // V2.1o: saiu a lista "prefabs" (já não era usada e fazia entrar os 30 prefabs antigos em todas as builds)
        public bool mostrarAjuda = true;

        readonly List<ITMSentar.Lugar> pilotos = new List<ITMSentar.Lugar>();
        ITMSentar.Lugar jogador;

        IEnumerator Start()
        {
            yield return null;
            yield return null; // deixa o Animator pôr o piloto original na pose (para medir o lugar)
            Preparar();
        }

        void Preparar()
        {
            int total = ITMElenco.Total;
            if (usarEscolhaGuardada && PlayerPrefs.HasKey("ITM_Piloto")) pilotoJogador = PlayerPrefs.GetInt("ITM_Piloto");
            pilotoJogador = Mathf.Clamp(pilotoJogador, 0, total - 1);
            if (!ITMJogo.ITMLoja.PilotoDesbloqueado(pilotoJogador)) pilotoJogador = ITMJogo.ITMLoja.PilotoGratis;
            bool online = ITMJogo.ITMOnline.EmCorrida;   // V2.2: na corrida online o piloto é o escolhido na sala (pode ser um que não tens, em TUDO LIBERADO)
            if (online) pilotoJogador = Mathf.Clamp(ITMJogo.ITMOnline.PilotoLocal(pilotoJogador), 0, total - 1);

            var karts = new List<MonoBehaviour>();
            foreach (var mb in Todos()) if (mb != null && mb.GetType().Name == "ArcadeKart" && mb.gameObject.activeInHierarchy) karts.Add(mb);
            if (karts.Count == 0) { Debug.LogWarning("ITM: não encontrei karts (ArcadeKart) nesta cena."); return; }

            var livres = new List<int>();
            for (int i = 0; i < total; i++) if (i != pilotoJogador && i != 3 && i != 4 && !ITMJogo.ITMLoja.Raro(i) && !ITMJogo.ITMSkins.Removido(i)) livres.Add(i);
            // taça: os bots são os mesmos nas 4 corridas (para os pontos fazerem sentido)
            var fixos = ITMJogo.ITMModo.EmTaca ? ITMJogo.ITMModo.BotsFixos : null;
            bool guardar = fixos != null && fixos.Count == 0;
            int nBot = 0;

            foreach (var k in karts)
            {
                bool bot = Tem(k.gameObject, "KartAgent");
                var remoto = k.GetComponent<ITMJogo.ITMRemoto>();
                if (remoto != null)
                {
                    // V2.2 ONLINE: o kart de um amigo leva o piloto e a versão que ele escolheu
                    var pr = ITMSentar.Medir(k.transform);
                    pilotos.Add(pr);
                    int idr = Mathf.Clamp(remoto.piloto, 0, total - 1);
                    var gr = ITMSentar.Sentar(pr, idr, ajusteTamanho);
                    ITMJogo.ITMVariantes.Aplicar(gr, remoto.variante, idr);
                    if (gr != null) foreach (var r in gr.GetComponentsInChildren<Renderer>(true)) r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                }
                else if (Tem(k.gameObject, "ITMJogador2"))
                {
                    // multijogador local: o jogador 2 leva o piloto que escolheu
                    var p2 = ITMSentar.Medir(k.transform);
                    pilotos.Add(p2);
                    int id2 = Mathf.Clamp(PlayerPrefs.GetInt("ITM_Piloto2", 0), 0, total - 1);
                    var g2 = ITMSentar.Sentar(p2, id2, ajusteTamanho);
                    ITMJogo.ITMVariantes.Aplicar(g2, ITMJogo.ITMVariantes.Escolhida(id2), id2);
                    livres.Remove(id2);
                }
                else if (!bot && jogador == null)
                {
                    jogador = ITMSentar.Medir(k.transform);
                    pilotos.Add(jogador);
                    var g1 = ITMSentar.Sentar(jogador, pilotoJogador, ajusteTamanho);
                    int v1 = online ? ITMJogo.ITMOnline.VarianteLocal(0) : ITMJogo.ITMVariantes.Escolhida(pilotoJogador);
                    ITMJogo.ITMVariantes.Aplicar(g1, v1, pilotoJogador);
                }
                else if (personagensNosBots)
                {
                    var p = ITMSentar.Medir(k.transform);
                    pilotos.Add(p);
                    if (livres.Count == 0) for (int i = 0; i < total; i++) if (i != pilotoJogador && !ITMJogo.ITMSkins.Removido(i)) livres.Add(i);
                    int escolhido;
                    if (fixos != null && !guardar && nBot < fixos.Count) escolhido = fixos[nBot];
                    else
                    {
                        int idx = Random.Range(0, livres.Count);
                        escolhido = livres[idx];
                        if (guardar) fixos.Add(escolhido);
                    }
                    if (ITMJogo.ITMTacasAB.EmBoss && (nBot == 0 || !ITMJogo.ITMHistoria.BossComEscolta)) escolhido = ITMJogo.ITMTacasAB.Ativa.piloto;   // v0.9n: o boss da taça (V2.1: com escolta só o 1.º bot é o boss)
                    int amigo = nBot > 0 ? ITMJogo.ITMEspectroFinal.PilotoDoBot(nBot, pilotoJogador) : -1; if (amigo >= 0) escolhido = amigo;   // 23/12: última batalha
                    nBot++;
                    var gb = ITMSentar.Sentar(p, escolhido, ajusteTamanho);
                    if (amigo >= 0 && ITMJogo.ITMHistoria.RondaAtual == 0) ITMJogo.ITMVariantes.Aplicar(gb, ITMJogo.ITMVariantes.Sombra, escolhido);   // ronda 1: as sombras da malta
                    // V2.1q DESEMPENHO (testers: "baixa quando tenho gente à frente"): os pilotos dos BOTS não projetam
                    // sombras — cada um tem ~100 peças e cada peça desenhava outra vez para as sombras. O kart já tem a
                    // sombra redonda por baixo (ITMOito), por isso quase não se nota.
                    if (gb != null) foreach (var r in gb.GetComponentsInChildren<Renderer>(true)) r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                    livres.Remove(escolhido);
                }
            }
            Debug.Log("ITM: " + pilotos.Count + " piloto(s) ITM nos karts.");
        }

        // 23/12: a estafeta da última batalha troca o piloto do jogador a meio da corrida
        public bool TrocarJogador(int id)
        {
            if (jogador == null) return false;
            var g = ITMSentar.Sentar(jogador, Mathf.Clamp(id, 0, ITMElenco.Total - 1), ajusteTamanho);
            ITMJogo.ITMVariantes.Aplicar(g, ITMJogo.ITMVariantes.Escolhida(id), id);
            return g != null;
        }

        // ---------------------------------------------------------------- utilidades
        static IEnumerable<MonoBehaviour> Todos()
        {
#if UNITY_2022_2_OR_NEWER
            return Object.FindObjectsByType<MonoBehaviour>(FindObjectsSortMode.None);
#else
            return Object.FindObjectsByType<MonoBehaviour>(FindObjectsSortMode.InstanceID);
#endif
        }

        static bool Tem(GameObject g, string tipo)
        {
            foreach (var c in g.GetComponents<MonoBehaviour>()) if (c != null && c.GetType().Name == tipo) return true;
            return false;
        }
    }
}
