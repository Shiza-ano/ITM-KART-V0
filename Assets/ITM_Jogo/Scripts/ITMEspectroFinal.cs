using System.Collections.Generic;
using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // A ÚLTIMA BATALHA (23/12/2026): o boss do REINO DO ESPECTRO (3 voltas), 3 rondas com regras diferentes.
    //  Ronda 1  AS SOMBRAS: o Espectro e 4 cópias roxas de amigos que já libertaste. Tens de chegar em 1.º.
    //  Ronda 2  A ESTAFETA: 1 contra 1, e a cada quarto da corrida (25, 50 e 75 %) entra outro amigo para o teu lugar, com um turbo.
    //  Ronda 3  TODOS CONTRA ELE: o Espectro tem 100 de vida. Cada item teu tira 15; enquanto vais à frente tira 0,6 por segundo; e de 5
    //           em 5 segundos um dos libertados acerta-lhe (tira 2,5). Ganhas se a vida acabar ou se chegares à meta antes dele.
    public class ITMEspectroFinal : MonoBehaviour
    {
        public const float DanoItem = 15f, DanoAmigo = 2.5f, CadaAmigo = 5f, DanoFrente = 0.6f;

        // os amigos já libertados (o Espectro não conta; o fato Mecha também não, porque é do Paulo)
        static readonly List<int> amigos = new List<int>();
        static void Juntar(int menos)
        {
            amigos.Clear();
            for (int id = 0; id < ITMPersonagens.ITMElenco.Total; id++)
                if (id != 21 && id != menos && ITMEquipas.Casa(id) != 0 && ITMLoja.PilotoDesbloqueado(id)) amigos.Add(id);
            for (int i = amigos.Count - 1; i > 0; i--) { int j = Random.Range(0, i + 1); int t = amigos[i]; amigos[i] = amigos[j]; amigos[j] = t; }
        }
        // chamado pelo ITMPilotos: quem conduz o bot n (1..4); -1 = escolha normal
        public static int PilotoDoBot(int n, int pilotoJogador)
        {
            if (!ITMHistoria.EmFinal || !ITMHistoria.BossComEscolta) return -1;
            if (n == 1 || amigos.Count == 0) Juntar(pilotoJogador);
            return n - 1 < amigos.Count ? amigos[n - 1] : -1;
        }

        ITMPista pista; ArcadeKart boss, eu; int ronda, trocas, golpes, fila, acertosAntes; bool fechado;
        float vida = 100f, vidaVista = 100f, proxAmigo, avisoT; Image barra, cara; Text tVida, tAviso; RectTransform raizAviso;

        public static void Criar(ITMPista p, ArcadeKart b)
        {
            if (p == null || b == null) return;
            var e = new GameObject("ITM Espectro Final").AddComponent<ITMEspectroFinal>(); e.pista = p; e.boss = b; e.eu = p.KartJogador;
        }

        void Start()
        {
            ronda = ITMHistoria.RondaAtual; ITMHistoria.FinalVencido = false;
            if (amigos.Count == 0 || ronda == 1) Juntar(ITMPista.PilotoDe(eu));
            fila = ronda == 2 ? 4 : 0; acertosAntes = ITMEventos.De(1).acertos; proxAmigo = Time.time + 6f;
            Canvas cv; var palco = ITMUI.NovoCanvas("UI Espectro Final", 31, out cv);
            cv.transform.SetParent(transform, false);
            raizAviso = ITMUI.Novo(palco, "Aviso"); ITMUI.PosC(raizAviso, 960, 300, 900, 120);
            cara = ITMUI.Img(raizAviso, "Cara", null, Color.white); cara.preserveAspect = true; cara.raycastTarget = false; ITMUI.Local(cara.rectTransform, -380, 0, 120, 120);
            tAviso = ITMUI.Txt(raizAviso, "T", "", 42, ITMUI.Amarelo, TextAnchor.MiddleLeft); ITMUI.Local(tAviso.rectTransform, 80, 0, 760, 60); ITMUI.Contorno(tAviso, ITMUI.AzulEscuro, 4f); ITMUI.UmaLinha(tAviso, 42, 20); tAviso.raycastTarget = false;
            raizAviso.gameObject.SetActive(false);
            if (ronda == 2)
            {
                var fundo = ITMUI.Img(palco, "Vida", "Sprites/pilula", new Color(0.05f, 0.03f, 0.12f, 0.9f)); fundo.raycastTarget = false; ITMUI.PosC(fundo.rectTransform, 960, 196, 760, 50); ITMUI.Contorno(fundo, ITMUI.Hex("B040FF"), 4f);
                barra = ITMUI.Img(fundo.transform, "B", null, ITMUI.Hex("B040FF")); barra.raycastTarget = false;
                tVida = ITMUI.Txt(fundo.transform, "T", "", 26, Color.white, TextAnchor.MiddleCenter); ITMUI.Encher(tVida.rectTransform); ITMUI.Contorno(tVida, ITMUI.AzulEscuro, 3f); tVida.raycastTarget = false;
                Barra();
            }
            Avisar(21, ronda == 0 ? "CHEGA EM 1.º: SÃO SOMBRAS, NÃO SÃO AMIGOS!" : ronda == 1 ? "ESTAFETA: VÃO ENTRAR 3 AMIGOS A MEIO!" : "TODOS CONTRA O ESPECTRO: TIRA-LHE A VIDA!", 4f);
        }

        void Avisar(int id, string s, float dur)
        {
            cara.sprite = ITMUI.Spr(ITMVariantes.Cabeca(id, 0)); cara.enabled = cara.sprite != null;
            tAviso.text = s; avisoT = dur; raizAviso.gameObject.SetActive(true); raizAviso.localScale = Vector3.one * 0.4f;
        }
        void Barra()
        {
            const float W = 720f; float w = W * Mathf.Clamp01(vidaVista / 100f);
            ITMUI.Local(barra.rectTransform, -W * 0.5f + w * 0.5f, 0, w, 32);
            tVida.text = "ESPECTRO  " + Mathf.CeilToInt(Mathf.Max(0f, vida));
        }

        void Update()
        {
            if (pista == null || boss == null || eu == null) return;
            float dt = Time.deltaTime;
            if (avisoT > 0f)
            {
                avisoT -= dt; raizAviso.localScale = Vector3.Lerp(raizAviso.localScale, Vector3.one, dt * 10f);
                if (avisoT <= 0f) raizAviso.gameObject.SetActive(false);
            }
            if (fechado || !pista.Comecou) return;
            if (pista.JogadorTerminou)
            {   // fica decidido no instante em que passas a meta (a cerimónia demora e entretanto ele também chega)
                fechado = true; if (ronda == 2) ITMHistoria.FinalVencido = vida <= 0f || !pista.Terminou(boss);
                raizAviso.gameObject.SetActive(false); if (barra != null) barra.transform.parent.gameObject.SetActive(false);
                return;
            }
            if (ronda == 1) Estafeta();
            else if (ronda == 2) Todos(dt);
        }

        void Estafeta()
        {
            float prog = pista.Avanco(eu);
            if (trocas >= 3 || trocas >= amigos.Count || prog < 0.25f * (trocas + 1)) return;
            int id = amigos[trocas]; trocas++;
            var ps = FindFirstObjectByType<ITMPersonagens.ITMPilotos>();
            if (ps == null || !ps.TrocarJogador(id)) return;
            ITMAnimPiloto.De(eu);   // liga a cara com expressão ao piloto novo
            ITMMoeda.Turbo(eu, 9f, 2.2f, "estafeta"); ITMSons.Fanfarra(); ITMCamaraColisao.Abanar(0.25f);
            Avisar(id, "AGORA CONDUZ " + ITMPersonagens.ITMElenco.Nomes[id].ToUpperInvariant() + "!", 2.6f);
        }

        // 24/12: o Espectro "ganha" a meio da última ronda; as correntes do Dyaze partem-se e acabas o combate com o DEUS DA MORTE
        int deus; float deusT;
        void DeusDaMorte(float dt)
        {
            if (deus == 0 && (vida <= 50f || pista.Avanco(eu) > 0.6f))
            {
                deus = 1; deusT = 2.6f; ITMMoeda.Turbo(boss, 10f, 2.4f, "espectro"); ITMCamaraColisao.Abanar(0.5f);
                Avisar(21, "JÁ CHEGA. ESTA CORRIDA É MINHA.", 2.4f);
            }
            else if (deus == 1 && (deusT -= dt) <= 0f)
            {
                deus = 2; var ps = FindFirstObjectByType<ITMPersonagens.ITMPilotos>();
                if (ps == null || !ps.TrocarJogador(ITMHistoria.DeusDaMorte)) return;
                ITMAnimPiloto.De(eu); ITMMoeda.Turbo(eu, 14f, 4f, "deus"); ITMSons.Fanfarra(); ITMCamaraColisao.Abanar(0.8f);
                Avisar(ITMHistoria.DeusDaMorte, "AS CORRENTES PARTIRAM-SE!", 3.4f);
            }
        }

        void Todos(float dt)
        {
            DeusDaMorte(dt); if (deus == 1) vida = Mathf.Max(vida, 12f);   // não acaba antes de ele entrar
            if (vida > 0f)
            {
                int a = ITMEventos.De(1).acertos;
                if (a > acertosAntes && !ITMDano.GolpeRecente(boss, 0.8f)) acertosAntes = a;   // acertaste num amigo: não conta
                else if (a > acertosAntes) { vida -= DanoItem * (a - acertosAntes); acertosAntes = a; Avisar(Mathf.Max(0, ITMPista.PilotoDe(eu)), "ACERTASTE! -" + DanoItem.ToString("0"), 1.6f); }
                if (pista.MetrosDe(eu) > pista.MetrosDe(boss) + 3f) vida -= DanoFrente * dt;
                if (Time.time >= proxAmigo && amigos.Count > 0)
                {
                    proxAmigo = Time.time + CadaAmigo; golpes++; vida -= DanoAmigo;
                    int id = amigos[fila % amigos.Count]; fila++;
                    if (avisoT <= 0.3f) Avisar(id, ITMPersonagens.ITMElenco.Nomes[id].ToUpperInvariant() + " ACERTOU-LHE!", 1.7f);
                    if (golpes % 4 == 0)   // de 4 em 4 golpes ele roda mesmo
                        foreach (var k in pista.Classificacao()) if (k != null && k != eu && k != boss) { ITMPowerups.Atingir(boss, k, "amigos", 0.6f); break; }
                }
                if (vida <= 0f)
                {
                    vida = 0f; ITMHistoria.FinalVencido = true; ITMSons.Fanfarra(); ITMCamaraColisao.Abanar(0.6f);
                    Avisar(21, "O ESPECTRO FICOU SEM FORÇAS! CHEGA À META!", 4f);
                }
            }
            else if (boss.Rigidbody != null) { boss.SetCanMove(false); boss.Rigidbody.linearVelocity *= Mathf.Clamp01(1f - dt * 1.5f); }
            vidaVista = Mathf.MoveTowards(vidaVista, vida, dt * 40f); Barra();
        }
    }
}
