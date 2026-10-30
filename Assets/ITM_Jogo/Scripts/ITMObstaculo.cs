using KartGame.KartSystems;
using UnityEngine;

namespace ITMJogo
{
    // Obstáculos temáticos das pistas (v0.6.4). Todos AVISAM antes de acontecer:
    //  - ESMAGADOR: duas cabeças (uma por cada metade da estrada, desencontradas: há sempre um lado livre).
    //               1 s antes treme e aparece a sombra vermelha no chão; desce, fica 0,5 s e volta a subir.
    //  - BOMBA:     cai qualquer coisa do céu num círculo vermelho (raio 5 m) com contagem 3-2-1.
    //  - COMBOIO:   passagem de nível: 3 s de luzes e cancelas, depois o comboio atravessa a pista (~4 s).
    //  - POSTE:     obstáculo fixo (pneus, manequim, boneco de neve). Só bate, não atordoa.
    // O construtor dos mapas só põe o componente no sítio (centro da estrada, virado no sentido da pista);
    // o aspeto é feito aqui, em jogo, conforme o "estilo".
    public class ITMObstaculo : MonoBehaviour
    {
        public enum Tipo { Esmagador, Bomba, Comboio, Poste }
        public Tipo tipo;
        // esmagador: 0 prensa de pizza · 1 medusa · 2 agrafador
        // bomba:     0 presente · 1 raio · 2 meteoro
        // comboio:   0 metro do Porto · 1 comboio do faroeste · 2 carrinho de praia (devagar, sem cancelas)
        // poste:     0 manequim de treino · 1 pilha de pneus · 2 boneco de neve
        public int estilo;
        public float periodo = 5f, fase, largura = 6f;   // largura = meia-largura da estrada

        Transform[] pecas = new Transform[2];
        Renderer[] avisos;
        TextMesh contagem;
        Transform[] cancelas;
        float alturaEsmagador = 6f, percursoComboio = 30f, comprimentoComboio = 18f, travessia = 4f;

        Vector3[] pos0 = new Vector3[2];
        float t;
        bool explodiu, sorteou;
        float[] ultimoGolpe = new float[2];
        Vector3 alvoBomba;
        MaterialPropertyBlock mpb;

        void Start()
        {
            mpb = new MaterialPropertyBlock();
            t = fase * periodo;
            alvoBomba = transform.position;
            switch (tipo)
            {
                case Tipo.Esmagador: FazerEsmagador(); break;
                case Tipo.Bomba: FazerBomba(); break;
                case Tipo.Comboio: FazerComboio(); break;
                case Tipo.Poste: FazerPoste(); enabled = false; break;
            }
            for (int i = 0; i < 2; i++) if (pecas[i] != null) pos0[i] = pecas[i].localPosition;
            Aviso(0f);
        }

        // ================================================================ construção
        Transform Vazio(string nome, Transform pai, Vector3 pos)
        {
            var g = new GameObject(nome).transform;
            if (pai != null) g.SetParent(pai, false);
            g.localPosition = pos;
            if (pai != null) g.localRotation = Quaternion.identity;
            return g;
        }

        GameObject P(PrimitiveType tp, Transform pai, Vector3 pos, Vector3 esc, Color cor, Vector3 rot = default(Vector3))
        {
            var g = ITMPowerups.Peca(tp, pai, pos, esc, cor);
            g.transform.localRotation = Quaternion.Euler(rot);
            return g;
        }

        Renderer Marca(Transform pai, Vector3 pos, Vector3 esc)
        {
            var g = ITMPowerups.Peca(PrimitiveType.Cylinder, pai, pos, esc, new Color(1f, 0.15f, 0.1f, 0.5f), true);
            return g.GetComponent<Renderer>();
        }

        void FazerEsmagador()
        {
            avisos = new Renderer[2];
            float w = largura * 0.95f;
            for (int i = 0; i < 2; i++)
            {
                float x = (i == 0 ? -0.5f : 0.5f) * largura;
                var cab = Vazio("Cabeca" + i, transform, new Vector3(x, alturaEsmagador, 0f));
                pecas[i] = cab;
                switch (estilo)
                {
                    case 1: // medusa: chapéu cor-de-rosa e tentáculos
                        P(PrimitiveType.Sphere, cab, new Vector3(0, 1.1f, 0), new Vector3(w, 1.8f, 4.4f), new Color(1f, 0.45f, 0.8f));
                        for (int k = 0; k < 6; k++)
                            P(PrimitiveType.Cylinder, cab, new Vector3((k - 2.5f) * w / 7f, 0.1f, (k % 2 == 0 ? 0.8f : -0.8f)), new Vector3(0.18f, 1.1f, 0.18f), new Color(0.95f, 0.6f, 0.95f));
                        break;
                    case 2: // agrafador gigante
                        P(PrimitiveType.Cube, cab, new Vector3(0, 0.6f, 0), new Vector3(w, 1.2f, 4.2f), new Color(0.75f, 0.1f, 0.12f));
                        P(PrimitiveType.Cube, cab, new Vector3(0, 0.05f, 0), new Vector3(w * 0.95f, 0.15f, 4f), new Color(0.75f, 0.77f, 0.8f));
                        P(PrimitiveType.Cylinder, cab, new Vector3(0, 6f, 0), new Vector3(0.6f, 5f, 0.6f), new Color(0.2f, 0.2f, 0.22f));
                        break;
                    default: // prensa de pizza: disco de aço com pistão
                        P(PrimitiveType.Cylinder, cab, new Vector3(0, 0.3f, 0), new Vector3(w, 0.3f, 4.6f), new Color(0.7f, 0.72f, 0.75f));
                        P(PrimitiveType.Cylinder, cab, new Vector3(0, 0.75f, 0), new Vector3(w * 0.7f, 0.15f, 3.4f), new Color(0.8f, 0.15f, 0.1f));
                        P(PrimitiveType.Cylinder, cab, new Vector3(0, 6f, 0), new Vector3(0.7f, 5.2f, 0.7f), new Color(0.35f, 0.36f, 0.4f));
                        break;
                }
                avisos[i] = Marca(transform, new Vector3(x, 0.05f, 0f), new Vector3(w, 0.01f, 4.6f));
            }
        }

        void FazerBomba()
        {
            avisos = new Renderer[] { Marca(null, transform.position + Vector3.up * 0.05f, new Vector3(10f, 0.01f, 10f)) };
            var cai = Vazio("Cai", null, transform.position);
            pecas[0] = cai;
            switch (estilo)
            {
                case 1: // raio: coluna amarela que vem do céu
                    P(PrimitiveType.Cylinder, cai, new Vector3(0, 20f, 0), new Vector3(0.7f, 20f, 0.7f), new Color(1f, 0.95f, 0.3f));
                    P(PrimitiveType.Sphere, cai, Vector3.zero, Vector3.one * 2.2f, new Color(1f, 1f, 0.6f));
                    break;
                case 2: // meteoro
                    P(PrimitiveType.Sphere, cai, Vector3.zero, Vector3.one * 3f, new Color(0.3f, 0.22f, 0.2f));
                    P(PrimitiveType.Sphere, cai, new Vector3(0, 1.6f, 0), new Vector3(2.4f, 3.5f, 2.4f), new Color(1f, 0.45f, 0.1f));
                    break;
                default: // presente de Natal
                    P(PrimitiveType.Cube, cai, Vector3.zero, Vector3.one * 2.4f, new Color(0.8f, 0.1f, 0.12f));
                    P(PrimitiveType.Cube, cai, Vector3.zero, new Vector3(2.5f, 2.5f, 0.45f), new Color(1f, 0.82f, 0.2f));
                    P(PrimitiveType.Cube, cai, Vector3.zero, new Vector3(0.45f, 2.5f, 2.5f), new Color(1f, 0.82f, 0.2f));
                    break;
            }
            cai.gameObject.SetActive(false);
            contagem = new GameObject("Contagem").AddComponent<TextMesh>();
            contagem.font = ITMUI.Fonte;
            contagem.GetComponent<MeshRenderer>().sharedMaterial = ITMUI.Fonte.material;
            contagem.fontSize = 120; contagem.characterSize = 0.1f;
            contagem.anchor = TextAnchor.MiddleCenter; contagem.alignment = TextAlignment.Center;
            contagem.color = new Color(1f, 0.25f, 0.15f);
            contagem.text = "";
        }

        void FazerComboio()
        {
            bool carrinho = estilo == 2;
            percursoComboio = largura + (carrinho ? 6f : 22f);
            comprimentoComboio = carrinho ? 3f : 18f;
            travessia = carrinho ? 7f : 4f;
            if (!carrinho)
            {
                // carris e travessas
                foreach (float z in new[] { -0.75f, 0.75f })
                    P(PrimitiveType.Cube, transform, new Vector3(0, 0.04f, z), new Vector3(largura * 2f + 6f, 0.08f, 0.12f), new Color(0.45f, 0.45f, 0.48f));
                for (float x = -largura - 2.5f; x <= largura + 2.5f; x += 1.2f)
                    P(PrimitiveType.Cube, transform, new Vector3(x, 0.02f, 0), new Vector3(0.35f, 0.04f, 2.2f), new Color(0.35f, 0.25f, 0.18f));
                // postes com luzes e cancelas, fora da estrada
                avisos = new Renderer[4];
                cancelas = new Transform[2];
                int a = 0;
                for (int s = 0; s < 2; s++)
                {
                    float lado = s == 0 ? -1f : 1f;
                    float zl = -lado * 2.2f;   // cada cancela fecha a metade da estrada do seu lado
                    var poste = Vazio("Poste", transform, new Vector3(lado * (largura + 1f), 0, zl));
                    P(PrimitiveType.Cylinder, poste, new Vector3(0, 1.6f, 0), new Vector3(0.22f, 1.6f, 0.22f), new Color(0.95f, 0.95f, 0.95f));
                    P(PrimitiveType.Cube, poste, new Vector3(0, 3f, 0), new Vector3(1.3f, 0.55f, 0.25f), new Color(0.1f, 0.1f, 0.1f));
                    for (int l = 0; l < 2; l++)
                    {
                        var luz = Marca(poste, new Vector3((l - 0.5f) * 0.65f, 3f, -lado * 0.15f), new Vector3(0.45f, 0.05f, 0.45f));
                        luz.transform.localRotation = Quaternion.Euler(90, 0, 0);
                        avisos[a++] = luz;
                    }
                    // braço da cancela (roda em z: 80° = levantado)
                    var braco = Vazio("Cancela", poste, new Vector3(0, 1.1f, 0));
                    P(PrimitiveType.Cube, braco, new Vector3(-lado * largura * 0.5f, 0, 0), new Vector3(largura, 0.18f, 0.12f), new Color(0.9f, 0.1f, 0.1f));
                    P(PrimitiveType.Cube, braco, new Vector3(-lado * largura * 0.5f, 0, -0.07f), new Vector3(largura * 0.3f, 0.19f, 0.02f), Color.white);
                    cancelas[s] = braco;
                }
            }
            // o comboio (ou o carrinho) anda ao longo do x local, de um lado ao outro
            var tr = Vazio("Comboio", transform, new Vector3(-percursoComboio * 2f, 0, 0));
            pecas[0] = tr;
            switch (estilo)
            {
                case 1: // faroeste: locomotiva preta com chaminé e um vagão vermelho
                    P(PrimitiveType.Cylinder, tr, new Vector3(4.5f, 1.8f, 0), new Vector3(1.8f, 2.6f, 1.8f), new Color(0.12f, 0.12f, 0.13f), new Vector3(0, 0, 90));
                    P(PrimitiveType.Cube, tr, new Vector3(1.2f, 2.2f, 0), new Vector3(2.4f, 2.8f, 2.4f), new Color(0.15f, 0.12f, 0.12f));
                    P(PrimitiveType.Cylinder, tr, new Vector3(6.2f, 3.6f, 0), new Vector3(0.7f, 0.8f, 0.7f), new Color(0.1f, 0.1f, 0.1f));
                    P(PrimitiveType.Cube, tr, new Vector3(7.3f, 0.7f, 0), new Vector3(0.6f, 0.9f, 2.4f), new Color(0.8f, 0.15f, 0.1f), new Vector3(0, 0, 30));
                    P(PrimitiveType.Cube, tr, new Vector3(-5.5f, 1.8f, 0), new Vector3(8f, 2.6f, 2.6f), new Color(0.6f, 0.12f, 0.1f));
                    for (int i = 0; i < 4; i++)
                        P(PrimitiveType.Cylinder, tr, new Vector3(-8f + i * 4.6f, 0.6f, 1.25f), new Vector3(1.1f, 0.1f, 1.1f), new Color(0.15f, 0.15f, 0.15f), new Vector3(90, 0, 0));
                    break;
                case 2: // carrinho de vendedor de praia (guarda-sol às riscas)
                    P(PrimitiveType.Cube, tr, new Vector3(0, 1f, 0), new Vector3(2.4f, 1.1f, 1.4f), new Color(0.2f, 0.6f, 0.95f));
                    P(PrimitiveType.Cylinder, tr, new Vector3(0, 2.4f, 0), new Vector3(0.08f, 1f, 0.08f), Color.white);
                    P(PrimitiveType.Cylinder, tr, new Vector3(0, 3.3f, 0), new Vector3(2.6f, 0.12f, 2.6f), new Color(1f, 0.85f, 0.2f));
                    P(PrimitiveType.Cylinder, tr, new Vector3(0, 3.42f, 0), new Vector3(1.4f, 0.1f, 1.4f), new Color(1f, 0.3f, 0.3f));
                    foreach (float x in new[] { -0.8f, 0.8f })
                        P(PrimitiveType.Cylinder, tr, new Vector3(x, 0.4f, 0.72f), new Vector3(0.8f, 0.06f, 0.8f), new Color(0.1f, 0.1f, 0.1f), new Vector3(90, 0, 0));
                    P(PrimitiveType.Capsule, tr, new Vector3(-1.8f, 0.9f, 0), new Vector3(0.6f, 0.9f, 0.6f), new Color(0.75f, 0.5f, 0.35f));
                    break;
                default: // metro do Porto: duas carruagens amarelas e cinzentas
                    for (int c = 0; c < 2; c++)
                    {
                        float x0 = c == 0 ? 4.5f : -4.5f;
                        P(PrimitiveType.Cube, tr, new Vector3(x0, 1.9f, 0), new Vector3(8.6f, 2.8f, 2.6f), new Color(0.8f, 0.82f, 0.85f));
                        P(PrimitiveType.Cube, tr, new Vector3(x0, 0.75f, 0), new Vector3(8.7f, 0.6f, 2.65f), new Color(1f, 0.78f, 0.05f));
                        P(PrimitiveType.Cube, tr, new Vector3(x0, 2.3f, 0), new Vector3(8f, 0.9f, 2.7f), new Color(0.12f, 0.15f, 0.2f));
                    }
                    P(PrimitiveType.Cube, tr, new Vector3(8.85f, 2f, 0), new Vector3(0.2f, 2.4f, 2.4f), new Color(1f, 0.78f, 0.05f));
                    break;
            }
            tr.gameObject.SetActive(false);
        }

        void FazerPoste()
        {
            Color a, b;
            float raio = 0.7f, alto = 2.4f;
            switch (estilo)
            {
                case 1: // pilha de pneus vermelhos e brancos
                    for (int i = 0; i < 4; i++)
                        P(PrimitiveType.Cylinder, transform, new Vector3(0, 0.22f + i * 0.44f, 0), new Vector3(1.5f, 0.22f, 1.5f), i % 2 == 0 ? new Color(0.85f, 0.1f, 0.1f) : new Color(0.95f, 0.95f, 0.95f));
                    raio = 0.75f; alto = 1.8f;
                    break;
                case 2: // boneco de neve
                    a = new Color(0.97f, 0.97f, 1f);
                    P(PrimitiveType.Sphere, transform, new Vector3(0, 0.7f, 0), Vector3.one * 1.5f, a);
                    P(PrimitiveType.Sphere, transform, new Vector3(0, 1.75f, 0), Vector3.one * 1.05f, a);
                    P(PrimitiveType.Sphere, transform, new Vector3(0, 2.5f, 0), Vector3.one * 0.7f, a);
                    P(PrimitiveType.Cylinder, transform, new Vector3(0, 2.5f, 0.45f), new Vector3(0.12f, 0.2f, 0.12f), new Color(1f, 0.5f, 0.1f), new Vector3(90, 0, 0));
                    P(PrimitiveType.Cylinder, transform, new Vector3(0, 2.95f, 0), new Vector3(0.6f, 0.25f, 0.6f), new Color(0.1f, 0.1f, 0.12f));
                    break;
                default: // manequim de treino (azul e amarelo)
                    a = new Color(0.15f, 0.35f, 0.85f); b = new Color(1f, 0.85f, 0.1f);
                    P(PrimitiveType.Capsule, transform, new Vector3(0, 1.1f, 0), new Vector3(1.1f, 1.1f, 1.1f), a);
                    P(PrimitiveType.Cylinder, transform, new Vector3(0, 1.3f, 0), new Vector3(1.15f, 0.12f, 1.15f), b);
                    P(PrimitiveType.Sphere, transform, new Vector3(0, 2.5f, 0), Vector3.one * 0.6f, b);
                    break;
            }
            var col = gameObject.AddComponent<CapsuleCollider>();
            col.radius = raio; col.height = alto; col.center = new Vector3(0, alto * 0.5f, 0);
            gameObject.layer = 0;
        }

        // ================================================================ jogo
        void Update()
        {
            bool comecou = ITMPista.Atual == null || ITMPista.Atual.Comecou;
            if (!comecou && tipo != Tipo.Esmagador) return;
            t += Time.deltaTime;
            switch (tipo)
            {
                case Tipo.Esmagador: Esmagador(); break;
                case Tipo.Bomba: Bomba(); break;
                case Tipo.Comboio: Comboio(); break;
            }
        }

        void Aviso(float k, int so = -1)
        {
            if (avisos == null) return;
            for (int i = 0; i < avisos.Length; i++)
            {
                if (avisos[i] == null || (so >= 0 && i != so)) continue;
                bool liga = k > 0.01f;
                if (avisos[i].enabled != liga) avisos[i].enabled = liga;
                if (liga)
                {
                    mpb.SetColor("_Color", new Color(1f, 0.15f, 0.1f, 0.2f + 0.6f * k));
                    avisos[i].SetPropertyBlock(mpb);
                }
            }
        }

        bool Perto(ArcadeKart k, float dist)
        {
            return (k.transform.position - transform.position).sqrMagnitude < dist * dist;
        }

        // ---------------------------------------------------------------- ESMAGADOR
        void Esmagador()
        {
            for (int i = 0; i < 2; i++)
            {
                if (pecas[i] == null) continue;
                float c = Mathf.Repeat(t + i * periodo * 0.5f, periodo);
                float desc = periodo - 2.65f;                 // tempo parado lá em cima
                float y; float aviso = 0f; bool baixo = false;
                if (c < desc) y = 1f;
                else if (c < desc + 1f) { y = 1f; aviso = c - desc; }
                else if (c < desc + 1.15f) { y = 1f - (c - desc - 1f) / 0.15f; aviso = 1f; }
                else if (c < desc + 1.65f) { y = 0f; baixo = true; aviso = 1f; }
                else y = Mathf.Clamp01((c - desc - 1.65f) / 1f);
                var p = pos0[i];
                float treme = aviso > 0f && y > 0.99f ? Mathf.Sin(Time.time * 60f) * 0.08f : 0f;
                pecas[i].localPosition = new Vector3(p.x + treme, p.y - (1f - y) * alturaEsmagador, p.z);
                Aviso(aviso, i);
                if (y < 0.15f || baixo) Esmagar(i, p.x);
            }
        }

        void Esmagar(int i, float xCentro)
        {
            if (Time.time - ultimoGolpe[i] < 0.8f) return;
            foreach (var k in ITMPowerups.Karts())
            {
                if (k == null || !Perto(k, largura + 6f)) continue;
                Vector3 l = transform.InverseTransformPoint(k.transform.position);
                if (Mathf.Abs(l.x - xCentro) < largura * 0.5f && Mathf.Abs(l.z) < 2.6f && l.y > -1f && l.y < 3f)
                {
                    ultimoGolpe[i] = Time.time;
                    ITMPowerups.Atingir(k, null, "esmagador", 1.5f);
                    if (k.Rigidbody != null) k.Rigidbody.velocity *= 0.6f;
                    if (ITMPista.EJogador(k)) { ITMPista.Mensagem("ESMAGADO!"); ITMSons.Erro(); }
                }
            }
        }

        // ---------------------------------------------------------------- BOMBA
        void Bomba()
        {
            float c = Mathf.Repeat(t, periodo);
            float ini = periodo - 3.2f;
            var peca = pecas[0];
            if (c < ini)
            {
                if (explodiu || !sorteou)
                {
                    // cada vez cai num sítio diferente da largura da estrada
                    alvoBomba = transform.position + transform.right * Random.Range(-largura * 0.55f, largura * 0.55f);
                    sorteou = true;
                }
                explodiu = false;
                Aviso(0f);
                if (contagem != null && contagem.text != "") contagem.text = "";
                if (peca != null && peca.gameObject.activeSelf) peca.gameObject.SetActive(false);
                return;
            }
            float k = (c - ini) / 3f;   // 0..1 (passa um bocadinho no fim)
            avisos[0].transform.position = alvoBomba + Vector3.up * 0.06f;
            Aviso(0.4f + 0.6f * Mathf.Abs(Mathf.Sin(c * (4f + 8f * k))));
            if (contagem != null)
            {
                contagem.transform.position = alvoBomba + Vector3.up * 3.5f;
                var cam = Camera.main;
                if (cam != null) contagem.transform.rotation = Quaternion.LookRotation(contagem.transform.position - cam.transform.position);
                string s = k < 1f ? Mathf.CeilToInt(3f - k * 3f).ToString() : "";
                if (contagem.text != s) contagem.text = s;
            }
            if (peca != null)
            {
                if (!peca.gameObject.activeSelf) peca.gameObject.SetActive(true);
                float queda = Mathf.Clamp01((k - 0.66f) / 0.34f);
                peca.position = alvoBomba + Vector3.up * Mathf.Lerp(45f, 1f, queda * queda);
            }
            if (k >= 1f && !explodiu)
            {
                explodiu = true;
                ITMPowerups.Explosao(alvoBomba + Vector3.up * 0.5f, 5f, null);
                if (peca != null) peca.gameObject.SetActive(false);
            }
        }

        // ---------------------------------------------------------------- COMBOIO
        void Comboio()
        {
            float c = Mathf.Repeat(t, periodo);
            float vel = (percursoComboio * 2f + comprimentoComboio) / travessia;
            float iniComboio = periodo - travessia - 0.5f, iniAviso = iniComboio - 3f;
            bool aviso = c >= iniAviso;
            Aviso(aviso ? (Mathf.Repeat(Time.time * 2f, 1f) < 0.5f ? 1f : 0.15f) : 0f);
            if (cancelas != null)
            {
                float desce = aviso ? Mathf.Clamp01((c - iniAviso) / 1.2f) : 0f;
                if (c > periodo - 0.5f) desce = Mathf.Clamp01((periodo - c) / 0.5f);
                foreach (var cn in cancelas)
                    if (cn != null) cn.localRotation = Quaternion.Euler(0f, 0f, Mathf.Lerp(80f, 0f, desce) * -Mathf.Sign(cn.parent.localPosition.x));
            }
            var tr = pecas[0];
            if (tr == null) return;
            bool passa = c >= iniComboio && c < iniComboio + travessia;
            if (tr.gameObject.activeSelf != passa) tr.gameObject.SetActive(passa);
            if (!passa) return;
            float x = -percursoComboio - comprimentoComboio * 0.5f + (c - iniComboio) * vel;
            tr.localPosition = new Vector3(x, 0f, 0f);
            // quem estiver em cima da linha leva com ele
            foreach (var k in ITMPowerups.Karts())
            {
                if (k == null || !Perto(k, percursoComboio + comprimentoComboio)) continue;
                Vector3 l = transform.InverseTransformPoint(k.transform.position);
                if (Mathf.Abs(l.z) < 2.2f && Mathf.Abs(l.x - x) < comprimentoComboio * 0.5f + 1f && l.y > -1f && l.y < 4f)
                {
                    var it = k.GetComponent<ITMItens>();
                    if (it != null && it.giroT > 0f) continue;
                    ITMPowerups.Atingir(k, null, "comboio", 1.5f);
                    if (k.Rigidbody != null)
                        k.Rigidbody.velocity = transform.forward * (l.z >= 0f ? 8f : -8f) + transform.right * 5f + Vector3.up * 3f;
                    if (ITMPista.EJogador(k)) { ITMPista.Mensagem(estilo == 2 ? "OLHA O MATE!" : "ATROPELADO!"); ITMSons.Erro(); }
                }
            }
        }

        void OnDestroy()
        {
            if (tipo != Tipo.Bomba) return;
            if (avisos != null && avisos[0] != null) Destroy(avisos[0].gameObject);
            if (pecas[0] != null) Destroy(pecas[0].gameObject);
            if (contagem != null) Destroy(contagem.gameObject);
        }
    }
}
