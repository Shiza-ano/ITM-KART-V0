using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // Power-ups (como no Mario Kart / SuperTuxKart): a caixa "?" dá um item, que fica guardado
    // até ser usado (ESPAÇO para o jogador; os bots usam sozinhos).
    //  TURBO · ESCUDO (protege de um ataque) · ÓLEO (mancha que faz piões) · NATA (pastel de nata
    //  teleguiado que persegue o kart da frente) · MOEDAS (+3)
    public class ITMItens : MonoBehaviour
    {
        public enum Item { Nada, Turbo, Escudo, Oleo, Nata, Moedas }

        public static string Nome(Item i)
        {
            switch (i)
            {
                case Item.Turbo: return "TURBO";
                case Item.Escudo: return "ESCUDO";
                case Item.Oleo: return "ÓLEO";
                case Item.Nata: return "PASTEL DE NATA";
                case Item.Moedas: return "MOEDAS";
            }
            return "";
        }

        public static string Icone(Item i)
        {
            switch (i)
            {
                case Item.Turbo: return "Itens/turbo";
                case Item.Escudo: return "Itens/escudo";
                case Item.Oleo: return "Itens/oleo";
                case Item.Nata: return "Itens/nata";
                case Item.Moedas: return "Itens/moedas";
            }
            return null;
        }

        public ArcadeKart kart;
        public bool bot;
        public Item item;
        public float escudoT, giroT;
        float usarEm;
        GameObject bolha;

        public bool Ocupado { get { return item != Item.Nada; } }

        void Awake() { if (kart == null) kart = GetComponent<ArcadeKart>(); }

        // Item ao calhas, melhor para quem vai atrás.
        public static Item Sortear(int posicao, int total)
        {
            float atras = total > 1 ? (posicao - 1f) / (total - 1f) : 0f; // 0 = 1.º, 1 = último
            float r = Random.value;
            if (atras > 0.6f)
                return r < 0.4f ? Item.Nata : r < 0.75f ? Item.Turbo : r < 0.9f ? Item.Escudo : Item.Moedas;
            if (atras > 0.25f)
                return r < 0.3f ? Item.Turbo : r < 0.55f ? Item.Nata : r < 0.75f ? Item.Oleo : r < 0.9f ? Item.Escudo : Item.Moedas;
            return r < 0.35f ? Item.Oleo : r < 0.6f ? Item.Escudo : r < 0.8f ? Item.Moedas : Item.Turbo;
        }

        public void Receber(Item i)
        {
            item = i;
            usarEm = Time.time + Random.Range(1.2f, 4f);
            if (!bot) ITMSons.Caixa();
        }

        void Update()
        {
            if (escudoT > 0f)
            {
                escudoT -= Time.deltaTime;
                if (bolha != null) bolha.transform.Rotate(0, 90 * Time.deltaTime, 0);
                if (escudoT <= 0f && bolha != null) Destroy(bolha);
            }
            if (giroT > 0f)
            {
                giroT -= Time.deltaTime;
                if (kart != null && kart.Rigidbody != null) kart.Rigidbody.angularVelocity = new Vector3(0, 9f, 0);
                if (giroT <= 0f && kart != null)
                {
                    bool acabou = !bot && ITMPista.Atual != null && ITMPista.Atual.JogadorTerminou;
                    if (!acabou) kart.SetCanMove(true);
                }
            }

            if (item == Item.Nada || giroT > 0f) return;
            if (!bot)
            {
                if (Input.GetKeyDown(KeyCode.Space) || Input.GetKeyDown(KeyCode.LeftShift) || Input.GetKeyDown(KeyCode.JoystickButton1)) Usar();
            }
            else if (Time.time > usarEm) Usar();
        }

        public void Usar()
        {
            var i = item;
            item = Item.Nada;
            switch (i)
            {
                case Item.Turbo:
                    ITMMoeda.Turbo(kart, 11f, 2.2f, "item");
                    if (!bot) ITMPista.Mensagem("TURBO!");
                    break;
                case Item.Escudo:
                    escudoT = 9f;
                    if (bolha == null) bolha = CriarBolha();
                    if (!bot) ITMPista.Mensagem("ESCUDO!");
                    break;
                case Item.Oleo:
                    ITMOleo.Largar(kart);
                    break;
                case Item.Nata:
                    ITMNata.Lancar(kart);
                    if (!bot) ITMPista.Mensagem("NATA LANÇADA!");
                    break;
                case Item.Moedas:
                    ITMPista.ApanhouMoeda(kart, 3);
                    ITMMoeda.Turbo(kart, 4f, 1f, "item");
                    if (!bot) ITMPista.Mensagem("+3 MOEDAS!");
                    break;
            }
        }

        // Foi atingido (nata ou óleo): o escudo protege, senão faz um pião.
        public void Atingido()
        {
            if (escudoT > 0f)
            {
                escudoT = 0f;
                if (bolha != null) Destroy(bolha);
                if (!bot) ITMPista.Mensagem("O ESCUDO SALVOU-TE!");
                return;
            }
            if (giroT > 0f) return;
            giroT = 1.3f;
            if (kart != null)
            {
                kart.SetCanMove(false);
                var rb = kart.Rigidbody;
                if (rb != null) rb.velocity *= 0.25f;
            }
            if (!bot) { ITMPista.Mensagem("UPS!"); ITMSons.Erro(); }
        }

        GameObject CriarBolha()
        {
            var b = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            b.name = "Escudo";
            Destroy(b.GetComponent<Collider>());
            b.transform.SetParent(transform, false);
            b.transform.localPosition = new Vector3(0, 0.6f, 0);
            b.transform.localScale = new Vector3(2.4f, 2.0f, 2.8f);
            var sh = Shader.Find("Sprites/Default");
            var m = new Material(sh);
            m.color = new Color(0.35f, 0.75f, 1f, 0.28f);
            b.GetComponent<Renderer>().sharedMaterial = m;
            return b;
        }
    }
}
