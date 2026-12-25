using System.Collections.Generic;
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
        public enum Tipo { Esmagador, Bomba, Comboio, Poste, TNT }
        public Tipo tipo;
        // esmagador: 0 prensa de pizza · 1 medusa · 2 agrafador · 3 rochedo · 4 pipa de vinho do Porto · 5 âncora
        //            6 prensa robótica (Mecha) · 7 cristal de sombra (Espectro) · 8 pata do Dino (Dino vs Magma)
        //            V2: 9 SURDO de samba gigante (Rio) · 10 coluna de BASALTO (Açores)
        // V2 bomba:  9 BIGORNA (Canyon) · 10 SATÉLITE em queda (Galáctico) · 11 PINHA gigante (Açores) · 12 BOLA DE CANHÃO (Batalha)
        // V2 comboio: 7 limpa-pistas ZAMBONI (Arena) · 8 TRATOR com atrelado de feno (Açores) · 9 TRIO ELÉTRICO (Rio)
        //            10 CAMIÃO BLINDADO da Equipa Mecha · 11 CARRUAGEM FANTASMA (Espectro) — todos sem carris
        // V2 poste:  7 boneco de CRASH TEST (Arena) · 8 BANDEIROLA de comissário (Mónaco) · 9 OURIÇO anti-tanque (Batalha)
        //            10 pilha de TOROS (Açores) · 11 CAIXOTE de peças robóticas (Mecha) · 12 LÁPIDE (Espectro)
        // bomba:     0 presente · 1 raio · 2 meteoro · 3 vaso de flores · 4 coco · 5 pedra · 6 garrafa de champanhe
        //            7 míssil da Equipa Mecha · 8 orbe de sombra do Espectro
        // comboio:   0 metro do Porto · 1 comboio do faroeste · 2 carrinho de praia · 3 elétrico do Porto · 4 carro desportivo
        //            5 vagoneta da mina · 6 carrinha "pão de forma" (2, 4 e 6 sem carris nem cancelas)
        // poste:     0 manequim de treino · 1 pilha de pneus · 2 boneco de neve · 3 cone de obras · 4 cacto · 5 barril · 6 prancha de surf
        // TNT (v0.9o): caixote de dinamite — rebenta quando um kart lhe toca (arranca uma peça) e volta a aparecer 5 s depois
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

        // v0.9o: estilo dos obstáculos de cada mapa A-B também aqui (assim os mapas criados antes já mostram os obstáculos
        // próprios; o TNT, os saltos e os atalhos precisam de voltar a criar o mapa no Unity: ITM > Jogo > 2b)
        //                                                                     esmagador, bomba, comboio, poste
        static readonly Dictionary<string, int[]> EstilosAB = new Dictionary<string, int[]>
        {
            // V2: cada mapa com obstáculos SÓ dele (antes havia rochedos, meteoros, pilhas de pneus e carrinhos repetidos)
            { "ITM_Descida", new[] { 10, 11, 8, 10 } }, { "ITM_PortoAB", new[] { 4, 3, 3, 3 } }, { "ITM_RioAB", new[] { 9, 4, 6, 6 } },
            { "ITM_CanyonAB", new[] { 3, 5, 5, 4 } },
            { "ITM_Mecha", new[] { 6, 7, 10, 11 } }, { "ITM_Espectro", new[] { 7, 8, 11, 12 } }, { "ITM_EspectroAB", new[] { 7, 8, 11, 12 } },
            { "ITM_MechaEspectro", new[] { 6, 7, 11, 12 } }, { "ITM_Batalha", new[] { 8, 12, 1, 9 } },
            { "ITM_Arena", new[] { 0, 0, 7, 7 } }, { "ITM_Canyon", new[] { 3, 9, 1, 4 } }, { "ITM_Favela", new[] { 9, 4, 9, 6 } },
            { "ITM_Galactico", new[] { 1, 10, 4, 3 } }, { "ITM_Monaco", new[] { 5, 6, 4, 8 } }, { "ITM_Natal", new[] { 0, 0, 0, 2 } },
            { "ITM_Colgaia", new[] { 2, 5, 6, 0 } }, { "ITM_Pizzaria", new[] { 0, 0, 0, 0 } }, { "ITM_Porto", new[] { 4, 3, 0, 3 } },
            // REMAKE: mapas novos (estilos dos mapas parecidos)
            { "ITM_Evereste", new[] { 10, 11, 8, 10 } }, { "ITM_Minhocao", new[] { 4, 3, 3, 3 } },
            { "ITM_Reentrada", new[] { 1, 10, 4, 3 } }, { "ITM_Autodestruicao", new[] { 6, 7, 10, 11 } },
            { "ITM_RioLava", new[] { 8, 12, 1, 9 } },
            // 25/12: os 9 mapas que faltavam
            { "ITM_GrutaGelo", new[] { 7, 8, 5, 2 } }, { "ITM_LagoGelado", new[] { 0, 11, 7, 2 } }, { "ITM_Degelo", new[] { 10, 12, 5, 9 } },
            { "ITM_Aeroporto", new[] { 6, 10, 6, 3 } }, { "ITM_Sambodromo", new[] { 9, 4, 9, 8 } }, { "ITM_PortoSeguro", new[] { 6, 10, 10, 11 } },
            { "ITM_PortoRuinas", new[] { 4, 12, 3, 9 } }, { "ITM_PaulistaRuinas", new[] { 8, 12, 10, 9 } }, { "ITM_ColegioRuinas", new[] { 2, 8, 11, 12 } },
        };

        void Start()
        {
            int[] est;
            if (tipo != Tipo.TNT && EstilosAB.TryGetValue(UnityEngine.SceneManagement.SceneManager.GetActiveScene().name, out est)) estilo = est[(int)tipo];
            mpb = new MaterialPropertyBlock();
            t = fase * periodo;
            alvoBomba = transform.position;
            switch (tipo)
            {
                case Tipo.Esmagador: FazerEsmagador(); break;
                case Tipo.Bomba: FazerBomba(); break;
                case Tipo.Comboio: FazerComboio(); break;
                case Tipo.Poste: FazerPoste(); enabled = false; break;
                case Tipo.TNT: FazerTNT(); TrocarTNT(); break;
            }
            for (int i = 0; i < 2; i++) if (pecas[i] != null) pos0[i] = pecas[i].localPosition;
            Aviso(0f);
        }

        // 22/12: cada mapa tem os SEUS obstáculos modelados (Ferramentas/remake/kit56/obst.py): Resources/ITM_Teste/ob_<mapa>_<s|b|c|p|r|t>.bytes
        // s = esmagador, b = o que cai, c = o que atravessa, p = fixo, r = bola gigante, t = explosivo. Se não houver modelo, fica o antigo.
        public static bool Modelo(Transform pai, char peca, float escala = 1f, float yaw = 0f)
        {
            string n = "ob_" + UnityEngine.SceneManagement.SceneManager.GetActiveScene().name.Replace("ITM_", "") + "_" + peca;
            if (Resources.Load<TextAsset>("ITM_Teste/" + n) == null) return false;
            var g = ITMKitModelo.Criar(n, pai); if (g == null) return false;
            g.localScale = Vector3.one * escala; g.localRotation = Quaternion.Euler(0f, yaw, 0f); return true;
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

        static Material matAlvo;
        Renderer Marca(Transform pai, Vector3 pos, Vector3 esc)
        {
            // 22/12: alvo pintado no chão (anel + riscas, vê-se a estrada por baixo) em vez de um disco vermelho opaco
            var g = ITMPowerups.Peca(PrimitiveType.Quad, pai, pos + Vector3.up * 0.04f, new Vector3(esc.x, esc.z, 1f), new Color(1f, 0.15f, 0.1f, 0.5f), true);
            g.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);
            if (matAlvo == null) matAlvo = new Material(Shader.Find("Sprites/Default")) { name = "ITM_Alvo", renderQueue = 3050, mainTexture = ITMTransparencia.TexAlvo() };
            var rr = g.GetComponent<Renderer>(); rr.sharedMaterial = matAlvo; return rr;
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
                if (!Modelo(cab, 's', largura * 0.92f / 5.5f)) switch (estilo)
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
                    case 3: // rochedo pendurado num guindaste de madeira
                        P(PrimitiveType.Sphere, cab, new Vector3(0, 1.2f, 0), new Vector3(w, 2.4f, 4.4f), new Color(0.62f, 0.36f, 0.24f));
                        P(PrimitiveType.Sphere, cab, new Vector3(w * 0.2f, 1.9f, 0.6f), new Vector3(w * 0.6f, 1.6f, 2.6f), new Color(0.72f, 0.44f, 0.3f));
                        P(PrimitiveType.Cylinder, cab, new Vector3(0, 6f, 0), new Vector3(0.12f, 4f, 0.12f), new Color(0.4f, 0.3f, 0.2f));
                        break;
                    case 4: // pipa de vinho do Porto (deitada)
                        P(PrimitiveType.Cylinder, cab, new Vector3(0, 1.3f, 0), new Vector3(2.6f, w * 0.5f, 2.6f), new Color(0.5f, 0.3f, 0.16f), new Vector3(0, 0, 90));
                        foreach (float xp in new[] { -0.35f, 0f, 0.35f })
                            P(PrimitiveType.Cylinder, cab, new Vector3(xp * w, 1.3f, 0), new Vector3(2.7f, 0.08f, 2.7f), new Color(0.25f, 0.25f, 0.27f), new Vector3(0, 0, 90));
                        P(PrimitiveType.Cylinder, cab, new Vector3(0, 6f, 0), new Vector3(0.15f, 4f, 0.15f), new Color(0.3f, 0.3f, 0.3f));
                        break;
                    case 5: // âncora de iate
                        P(PrimitiveType.Cube, cab, new Vector3(0, 0.3f, 0), new Vector3(w, 0.6f, 1.2f), new Color(0.2f, 0.22f, 0.26f));
                        P(PrimitiveType.Cube, cab, new Vector3(0, 2.4f, 0), new Vector3(0.7f, 4f, 0.7f), new Color(0.2f, 0.22f, 0.26f));
                        foreach (float xs in new[] { -1f, 1f })
                            P(PrimitiveType.Cube, cab, new Vector3(xs * w * 0.45f, 0.9f, 0), new Vector3(0.6f, 1.6f, 1.2f), new Color(0.2f, 0.22f, 0.26f), new Vector3(0, 0, xs * 25f));
                        P(PrimitiveType.Cylinder, cab, new Vector3(0, 7f, 0), new Vector3(0.18f, 3f, 0.18f), new Color(0.75f, 0.75f, 0.7f));
                        break;
                    case 6: // prensa robótica da base Mecha: bloco de aço com riscas de perigo, néon azul e pistão duplo
                        P(PrimitiveType.Cube, cab, new Vector3(0, 0.55f, 0), new Vector3(w, 1.1f, 4.4f), new Color(0.32f, 0.35f, 0.42f));
                        for (int k = 0; k < 6; k++)
                            P(PrimitiveType.Cube, cab, new Vector3((k - 2.5f) * w / 6f, 0.12f, 2.22f), new Vector3(w / 12f, 0.24f, 0.05f), k % 2 == 0 ? new Color(1f, 0.82f, 0.1f) : new Color(0.08f, 0.08f, 0.1f), new Vector3(0, 0, 35));
                        P(PrimitiveType.Cube, cab, new Vector3(0, 1.12f, 0), new Vector3(w * 0.9f, 0.08f, 4.2f), new Color(0.25f, 0.85f, 1f));
                        foreach (float xs in new[] { -0.25f, 0.25f })
                            P(PrimitiveType.Cylinder, cab, new Vector3(xs * w, 5.6f, 0), new Vector3(0.55f, 4.6f, 0.55f), new Color(0.7f, 0.74f, 0.8f));
                        break;
                    case 7: // cristal de sombra do Espectro: monólito de obsidiana com cristais roxos a brilhar
                        P(PrimitiveType.Cube, cab, new Vector3(0, 1.0f, 0), new Vector3(w, 2.0f, 4.2f), new Color(0.08f, 0.05f, 0.12f));
                        for (int k = 0; k < 5; k++)
                            P(PrimitiveType.Cube, cab, new Vector3((k - 2f) * w / 5.5f, -0.15f, (k % 2 == 0 ? 0.9f : -0.9f)), new Vector3(0.5f, 1.4f, 0.5f), new Color(0.75f, 0.3f, 1f), new Vector3(0, k * 30f, 45f));
                        P(PrimitiveType.Sphere, cab, new Vector3(0, 1.0f, 2.12f), new Vector3(1.2f, 1.2f, 0.2f), new Color(0.85f, 0.5f, 1f));
                        P(PrimitiveType.Cylinder, cab, new Vector3(0, 6f, 0), new Vector3(0.14f, 4f, 0.14f), new Color(0.35f, 0.2f, 0.5f));
                        break;
                    case 8: // pata do Dino (azul, com garras amarelas) que desce do céu
                        P(PrimitiveType.Sphere, cab, new Vector3(0, 0.9f, 0), new Vector3(w, 1.8f, 4.4f), new Color(0.18f, 0.42f, 0.92f));
                        P(PrimitiveType.Cylinder, cab, new Vector3(0, 4.5f, -0.3f), new Vector3(w * 0.55f, 3.2f, 2.6f), new Color(0.15f, 0.36f, 0.85f));
                        for (int k = 0; k < 3; k++)
                            P(PrimitiveType.Sphere, cab, new Vector3((k - 1) * w * 0.32f, 0.35f, 2.1f), new Vector3(0.6f, 0.6f, 1.1f), new Color(1f, 0.85f, 0.2f));
                        break;
                    case 9: // V2 surdo de samba gigante (pele branca, aro dourado, faixas verde e amarela) com a baqueta por cima
                        P(PrimitiveType.Cylinder, cab, new Vector3(0, 1.1f, 0), new Vector3(w, 1.1f, 4.4f), ITMUI.Branco);
                        P(PrimitiveType.Cylinder, cab, new Vector3(0, 0.05f, 0), new Vector3(w * 1.02f, 0.06f, 4.5f), ITMUI.Hex("d4a020"));
                        P(PrimitiveType.Cylinder, cab, new Vector3(0, 2.2f, 0), new Vector3(w * 1.04f, 0.12f, 4.6f), ITMUI.Hex("d4a020"));
                        P(PrimitiveType.Cylinder, cab, new Vector3(0, 1.1f, 0), new Vector3(w * 1.01f, 0.3f, 4.45f), ITMUI.Hex("1fa34a"));
                        P(PrimitiveType.Cylinder, cab, new Vector3(0, 1.6f, 0), new Vector3(w * 1.01f, 0.12f, 4.45f), ITMUI.Amarelo);
                        P(PrimitiveType.Cylinder, cab, new Vector3(0, 5f, 0), new Vector3(0.35f, 3f, 0.35f), ITMUI.Hex("8a5a34"));
                        P(PrimitiveType.Sphere, cab, new Vector3(0, 8f, 0), Vector3.one * 1.1f, ITMUI.Branco);
                        break;
                    case 10: // V2 coluna de basalto (prismas hexagonais escuros com musgo)
                        for (int k = 0; k < 5; k++)
                            P(PrimitiveType.Cylinder, cab, new Vector3((k - 2) * w * 0.18f, 2.6f + (k % 2) * 0.6f, (k % 3 - 1) * 0.8f), new Vector3(w * 0.22f, 3f, 1.6f), ITMUI.Hex("2a2a30"));
                        P(PrimitiveType.Cube, cab, new Vector3(0, 0.25f, 0), new Vector3(w, 0.5f, 4.2f), ITMUI.Hex("1f1f24"));
                        P(PrimitiveType.Sphere, cab, new Vector3(w * 0.2f, 6.2f, 0), new Vector3(w * 0.6f, 0.6f, 2.2f), ITMUI.Hex("3a6a2a"));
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
            if (!Modelo(cai, 'b')) switch (estilo)
            {
                case 1: // raio: coluna amarela que vem do céu
                    P(PrimitiveType.Cylinder, cai, new Vector3(0, 20f, 0), new Vector3(0.7f, 20f, 0.7f), new Color(1f, 0.95f, 0.3f));
                    P(PrimitiveType.Sphere, cai, Vector3.zero, Vector3.one * 2.2f, new Color(1f, 1f, 0.6f));
                    break;
                case 9: // V2 bigorna preta (com o "ACME" do desenho animado)
                    P(PrimitiveType.Cube, cai, new Vector3(0, 0.6f, 0), new Vector3(2.6f, 1.2f, 1.6f), ITMUI.Hex("2a2a30"));
                    P(PrimitiveType.Cube, cai, new Vector3(0, 1.5f, 0), new Vector3(3.6f, 0.7f, 1.8f), ITMUI.Hex("34343c"));
                    P(PrimitiveType.Cylinder, cai, new Vector3(2.1f, 1.5f, 0), new Vector3(0.7f, 0.9f, 0.7f), ITMUI.Hex("2a2a30"), new Vector3(0, 0, 90));
                    P(PrimitiveType.Cube, cai, new Vector3(0, 0.6f, 0.82f), new Vector3(1.6f, 0.4f, 0.02f), ITMUI.Vermelho);
                    break;
                case 10: // V2 satélite em queda (corpo dourado, painéis solares azuis e antena)
                    P(PrimitiveType.Cube, cai, Vector3.zero, new Vector3(1.6f, 1.6f, 1.6f), ITMUI.Hex("d4a020"));
                    foreach (float sx in new[] { -1f, 1f }) P(PrimitiveType.Cube, cai, new Vector3(sx * 2.4f, 0, 0), new Vector3(2.8f, 0.08f, 1.4f), ITMUI.Hex("2b6fd8"));
                    P(PrimitiveType.Cylinder, cai, new Vector3(0, 1.4f, 0), new Vector3(0.1f, 0.8f, 0.1f), ITMUI.Hex("c9ced6"));
                    P(PrimitiveType.Sphere, cai, new Vector3(0, 2.2f, 0), new Vector3(1f, 0.3f, 1f), ITMUI.Branco);
                    P(PrimitiveType.Sphere, cai, new Vector3(0, 1.8f, 0), new Vector3(1.6f, 2.8f, 1.6f), new Color(1f, 0.55f, 0.15f, 0.8f));
                    break;
                case 11: // V2 pinha gigante
                    P(PrimitiveType.Sphere, cai, Vector3.zero, new Vector3(1.8f, 2.6f, 1.8f), ITMUI.Hex("8a5a34"));
                    for (int k = 0; k < 4; k++) P(PrimitiveType.Cylinder, cai, new Vector3(0, -0.9f + k * 0.6f, 0), new Vector3(2f - Mathf.Abs(k - 1.5f) * 0.4f, 0.12f, 2f - Mathf.Abs(k - 1.5f) * 0.4f), ITMUI.Hex("6a4426"));
                    P(PrimitiveType.Cylinder, cai, new Vector3(0, 1.5f, 0), new Vector3(0.18f, 0.3f, 0.18f), ITMUI.Hex("3a2a1a"));
                    break;
                case 12: // V2 bola de canhão a arder
                    P(PrimitiveType.Sphere, cai, Vector3.zero, Vector3.one * 2.4f, ITMUI.AzulEscuro);
                    P(PrimitiveType.Cylinder, cai, new Vector3(0, 1.4f, 0), new Vector3(0.12f, 0.5f, 0.12f), ITMUI.Hex("c9a46a"));
                    P(PrimitiveType.Sphere, cai, new Vector3(0, 1.95f, 0), Vector3.one * 0.5f, new Color(1f, 0.6f, 0.1f));
                    break;
                case 2: // meteoro
                    P(PrimitiveType.Sphere, cai, Vector3.zero, Vector3.one * 3f, new Color(0.3f, 0.22f, 0.2f));
                    P(PrimitiveType.Sphere, cai, new Vector3(0, 1.6f, 0), new Vector3(2.4f, 3.5f, 2.4f), new Color(1f, 0.45f, 0.1f));
                    break;
                case 3: // vaso de flores (cai de uma janela)
                    P(PrimitiveType.Cylinder, cai, Vector3.zero, new Vector3(2f, 1.2f, 2f), new Color(0.75f, 0.35f, 0.2f));
                    P(PrimitiveType.Sphere, cai, new Vector3(0, 1.4f, 0), new Vector3(2.4f, 1.4f, 2.4f), new Color(0.25f, 0.6f, 0.25f));
                    P(PrimitiveType.Sphere, cai, new Vector3(0.5f, 1.9f, 0.3f), Vector3.one * 0.6f, new Color(1f, 0.3f, 0.5f));
                    break;
                case 4: // coco gigante
                    P(PrimitiveType.Sphere, cai, Vector3.zero, new Vector3(2.6f, 2.8f, 2.6f), new Color(0.42f, 0.27f, 0.13f));
                    break;
                case 5: // pedra
                    P(PrimitiveType.Sphere, cai, Vector3.zero, new Vector3(3f, 2.4f, 2.7f), new Color(0.65f, 0.4f, 0.28f));
                    break;
                case 6: // garrafa de champanhe
                    P(PrimitiveType.Cylinder, cai, Vector3.zero, new Vector3(1.4f, 2f, 1.4f), new Color(0.1f, 0.35f, 0.15f));
                    P(PrimitiveType.Cylinder, cai, new Vector3(0, 2.6f, 0), new Vector3(0.6f, 0.8f, 0.6f), new Color(1f, 0.82f, 0.3f));
                    break;
                case 7: // míssil da Equipa Mecha (branco e azul, aletas, ponta vermelha)
                    P(PrimitiveType.Cylinder, cai, new Vector3(0, 1.5f, 0), new Vector3(1.1f, 1.6f, 1.1f), new Color(0.92f, 0.94f, 0.98f));
                    P(PrimitiveType.Sphere, cai, new Vector3(0, -0.1f, 0), new Vector3(1.1f, 1.1f, 1.1f), new Color(0.9f, 0.15f, 0.15f));
                    P(PrimitiveType.Cylinder, cai, new Vector3(0, 2.2f, 0), new Vector3(1.15f, 0.25f, 1.15f), new Color(0.18f, 0.42f, 0.92f));
                    foreach (float a in new[] { 0f, 90f })
                        P(PrimitiveType.Cube, cai, new Vector3(0, 3.0f, 0), new Vector3(2.0f, 0.8f, 0.12f), new Color(0.18f, 0.42f, 0.92f), new Vector3(0, a, 0));
                    break;
                case 8: // orbe de sombra do Espectro (núcleo roxo com aro de fumo escuro)
                    P(PrimitiveType.Sphere, cai, Vector3.zero, Vector3.one * 2.6f, new Color(0.12f, 0.05f, 0.18f));
                    P(PrimitiveType.Sphere, cai, Vector3.zero, Vector3.one * 1.6f, new Color(0.8f, 0.4f, 1f));
                    P(PrimitiveType.Cylinder, cai, Vector3.zero, new Vector3(3.6f, 0.08f, 3.6f), new Color(0.45f, 0.2f, 0.7f));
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
            bool carrinho = estilo == 2 || estilo == 4 || estilo == 6 || estilo >= 7;   // V2: os novos também andam sem carris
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
            if (!Modelo(tr, 'c', 1f, 90f)) switch (estilo)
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
                case 3: // elétrico antigo do Porto (amarelo e creme)
                    P(PrimitiveType.Cube, tr, new Vector3(0, 1.9f, 0), new Vector3(10f, 2.6f, 2.5f), new Color(0.96f, 0.78f, 0.2f));
                    P(PrimitiveType.Cube, tr, new Vector3(0, 2.4f, 0), new Vector3(9.4f, 1f, 2.55f), new Color(0.95f, 0.92f, 0.82f));
                    P(PrimitiveType.Cube, tr, new Vector3(0, 3.3f, 0), new Vector3(10.4f, 0.25f, 2.7f), new Color(0.35f, 0.2f, 0.12f));
                    P(PrimitiveType.Cylinder, tr, new Vector3(0, 4.3f, 0), new Vector3(0.08f, 1f, 0.08f), new Color(0.2f, 0.2f, 0.2f), new Vector3(0, 0, 30));
                    break;
                case 4: // carro desportivo vermelho (rápido!)
                    P(PrimitiveType.Cube, tr, new Vector3(0, 0.6f, 0), new Vector3(4.4f, 0.6f, 1.9f), new Color(0.85f, 0.08f, 0.08f));
                    P(PrimitiveType.Cube, tr, new Vector3(-0.3f, 1.05f, 0), new Vector3(2f, 0.45f, 1.6f), new Color(0.1f, 0.12f, 0.16f));
                    foreach (float x in new[] { -1.4f, 1.4f }) foreach (float z in new[] { -0.9f, 0.9f })
                        P(PrimitiveType.Cylinder, tr, new Vector3(x, 0.35f, z), new Vector3(0.7f, 0.12f, 0.7f), new Color(0.08f, 0.08f, 0.08f), new Vector3(90, 0, 0));
                    break;
                case 5: // vagoneta da mina cheia de ouro
                    P(PrimitiveType.Cube, tr, new Vector3(0, 1.1f, 0), new Vector3(3.2f, 1.4f, 2f), new Color(0.4f, 0.28f, 0.18f));
                    P(PrimitiveType.Sphere, tr, new Vector3(0, 1.9f, 0), new Vector3(2.8f, 0.9f, 1.7f), new Color(1f, 0.8f, 0.2f));
                    foreach (float x in new[] { -1f, 1f }) foreach (float z in new[] { -0.9f, 0.9f })
                        P(PrimitiveType.Cylinder, tr, new Vector3(x, 0.35f, z), new Vector3(0.6f, 0.08f, 0.6f), new Color(0.2f, 0.2f, 0.2f), new Vector3(90, 0, 0));
                    break;
                case 7: // V2 ZAMBONI (limpa-pistas) azul e branca com a escova a girar por baixo
                    P(PrimitiveType.Cube, tr, new Vector3(0, 1.3f, 0), new Vector3(4.6f, 1.6f, 2.2f), ITMUI.Hex("2b6fd8"));
                    P(PrimitiveType.Cube, tr, new Vector3(-0.9f, 2.5f, 0), new Vector3(1.6f, 1.0f, 2.0f), ITMUI.Branco);
                    P(PrimitiveType.Cube, tr, new Vector3(1.2f, 2.3f, 0), new Vector3(1.4f, 0.12f, 1.8f), ITMUI.Hex("9adcff"));
                    P(PrimitiveType.Cylinder, tr, new Vector3(-2.5f, 0.45f, 0), new Vector3(0.9f, 1.15f, 0.9f), ITMUI.Hex("3a3a40"), new Vector3(90, 0, 0));
                    foreach (float x in new[] { -1.5f, 1.6f }) foreach (float z in new[] { -1.05f, 1.05f })
                        P(PrimitiveType.Cylinder, tr, new Vector3(x, 0.4f, z), new Vector3(0.75f, 0.12f, 0.75f), ITMUI.AzulEscuro, new Vector3(90, 0, 0));
                    P(PrimitiveType.Sphere, tr, new Vector3(-0.9f, 3.1f, 0), new Vector3(0.4f, 0.25f, 0.4f), new Color(1f, 0.6f, 0.1f));
                    break;
                case 8: // V2 TRATOR verde com atrelado de fardos de feno
                    P(PrimitiveType.Cube, tr, new Vector3(3.6f, 1.5f, 0), new Vector3(2.6f, 1.2f, 1.4f), ITMUI.Laranja);
                    P(PrimitiveType.Cube, tr, new Vector3(2.4f, 2.6f, 0), new Vector3(1.3f, 1.6f, 1.5f), ITMUI.Laranja);
                    P(PrimitiveType.Cylinder, tr, new Vector3(4.3f, 2.5f, 0.4f), new Vector3(0.18f, 0.6f, 0.18f), ITMUI.Hex("2a2a2a"));
                    foreach (float z in new[] { -0.95f, 0.95f })
                    {
                        P(PrimitiveType.Cylinder, tr, new Vector3(2.3f, 1.0f, z), new Vector3(2f, 0.3f, 2f), ITMUI.AzulEscuro, new Vector3(90, 0, 0));
                        P(PrimitiveType.Cylinder, tr, new Vector3(4.4f, 0.55f, z), new Vector3(1.1f, 0.22f, 1.1f), ITMUI.AzulEscuro, new Vector3(90, 0, 0));
                        P(PrimitiveType.Cylinder, tr, new Vector3(-2.5f, 0.5f, z), new Vector3(1f, 0.2f, 1f), ITMUI.AzulEscuro, new Vector3(90, 0, 0));
                    }
                    P(PrimitiveType.Cube, tr, new Vector3(-2.5f, 1.0f, 0), new Vector3(4.6f, 0.3f, 2.2f), ITMUI.Hex("8a5a34"));
                    for (int k = 0; k < 3; k++) P(PrimitiveType.Cylinder, tr, new Vector3(-4f + k * 1.5f, 1.9f, 0), new Vector3(1.4f, 0.9f, 1.4f), ITMUI.Hex("e8c46a"), new Vector3(90, 0, 0));
                    break;
                case 9: // V2 TRIO ELÉTRICO do Carnaval: camião com colunas de som, luzes e a cobertura colorida
                    P(PrimitiveType.Cube, tr, new Vector3(0, 1.8f, 0), new Vector3(9f, 2.4f, 2.6f), ITMUI.Branco);
                    P(PrimitiveType.Cube, tr, new Vector3(5.1f, 1.5f, 0), new Vector3(1.6f, 2f, 2.4f), ITMUI.Amarelo);
                    for (int k = 0; k < 6; k++)
                        foreach (float z in new[] { -1.32f, 1.32f })
                        {
                            P(PrimitiveType.Cube, tr, new Vector3(-3.6f + k * 1.4f, 1.8f, z), new Vector3(1.1f, 1.8f, 0.05f), ITMUI.AzulEscuro);
                            P(PrimitiveType.Cylinder, tr, new Vector3(-3.6f + k * 1.4f, 1.8f, z * 1.02f), new Vector3(0.8f, 0.03f, 0.8f), ITMUI.Hex("3a3a40"), new Vector3(90, 0, 0));
                        }
                    P(PrimitiveType.Cube, tr, new Vector3(0, 3.2f, 0), new Vector3(9.2f, 0.25f, 2.8f), ITMUI.Hex("ff4fa0"));
                    for (int k = 0; k < 8; k++) P(PrimitiveType.Sphere, tr, new Vector3(-4f + k * 1.15f, 3.45f, 0), Vector3.one * 0.35f, k % 3 == 0 ? new Color(1f, 0.2f, 0.6f) : k % 3 == 1 ? new Color(1f, 0.85f, 0.1f) : new Color(0.2f, 0.9f, 0.4f));
                    foreach (float x in new[] { -3.2f, 0.4f, 5f }) foreach (float z in new[] { -1.2f, 1.2f })
                        P(PrimitiveType.Cylinder, tr, new Vector3(x, 0.55f, z), new Vector3(1.1f, 0.18f, 1.1f), ITMUI.AzulEscuro, new Vector3(90, 0, 0));
                    break;
                case 10: // V2 CAMIÃO BLINDADO da Equipa Mecha (cinzento com faixas laranja e luz rotativa)
                    P(PrimitiveType.Cube, tr, new Vector3(0, 1.9f, 0), new Vector3(7f, 2.6f, 2.6f), ITMUI.Hex("6a6e78"));
                    P(PrimitiveType.Cube, tr, new Vector3(4.2f, 1.6f, 0), new Vector3(1.6f, 2f, 2.4f), ITMUI.Hex("4a4e58"));
                    P(PrimitiveType.Cube, tr, new Vector3(4.95f, 2f, 0), new Vector3(0.1f, 0.6f, 2f), ITMUI.Hex("9adcff"));
                    foreach (float z in new[] { -1.32f, 1.32f }) P(PrimitiveType.Cube, tr, new Vector3(0, 1.9f, z), new Vector3(7f, 0.4f, 0.05f), ITMUI.AzulTurbo);
                    P(PrimitiveType.Sphere, tr, new Vector3(4.2f, 2.8f, 0), new Vector3(0.5f, 0.35f, 0.5f), new Color(1f, 0.5f, 0.1f));
                    foreach (float x in new[] { -2.6f, -0.6f, 4f }) foreach (float z in new[] { -1.2f, 1.2f })
                        P(PrimitiveType.Cylinder, tr, new Vector3(x, 0.6f, z), new Vector3(1.2f, 0.2f, 1.2f), ITMUI.AzulEscuro, new Vector3(90, 0, 0));
                    break;
                case 11: // V2 CARRUAGEM FANTASMA (roxa e preta, a flutuar, com cavalos espetrais)
                    P(PrimitiveType.Cube, tr, new Vector3(0, 2.4f, 0), new Vector3(3.6f, 2.2f, 2.2f), ITMUI.Hex("1a0a26"));
                    P(PrimitiveType.Cube, tr, new Vector3(0, 3.6f, 0), new Vector3(3.8f, 0.2f, 2.4f), ITMUI.Hex("3a1a50"));
                    foreach (float z in new[] { -1.12f, 1.12f }) P(PrimitiveType.Cube, tr, new Vector3(0, 2.6f, z), new Vector3(1.2f, 0.9f, 0.05f), new Color(0.75f, 0.3f, 1f));
                    foreach (float x in new[] { -1.3f, 1.3f }) foreach (float z in new[] { -1.15f, 1.15f })
                        P(PrimitiveType.Cylinder, tr, new Vector3(x, 1.1f, z), new Vector3(1.4f, 0.08f, 1.4f), ITMUI.Hex("2a1240"), new Vector3(90, 0, 0));
                    for (int k = 0; k < 2; k++)
                    {
                        P(PrimitiveType.Capsule, tr, new Vector3(4f, 2f, (k - 0.5f) * 1.1f), new Vector3(0.8f, 1.2f, 0.8f), new Color(0.7f, 0.9f, 1f, 0.6f), new Vector3(0, 0, 90));
                        P(PrimitiveType.Sphere, tr, new Vector3(5.3f, 2.8f, (k - 0.5f) * 1.1f), new Vector3(0.6f, 0.8f, 0.5f), new Color(0.7f, 0.9f, 1f, 0.6f));
                    }
                    break;
                case 6: // carrinha "pão de forma" às cores
                    P(PrimitiveType.Cube, tr, new Vector3(0, 1.4f, 0), new Vector3(4.2f, 1.2f, 1.9f), new Color(0.2f, 0.65f, 0.75f));
                    P(PrimitiveType.Cube, tr, new Vector3(0, 2.4f, 0), new Vector3(4f, 0.9f, 1.85f), new Color(0.97f, 0.95f, 0.9f));
                    foreach (float x in new[] { -1.4f, 1.4f }) foreach (float z in new[] { -0.9f, 0.9f })
                        P(PrimitiveType.Cylinder, tr, new Vector3(x, 0.4f, z), new Vector3(0.7f, 0.12f, 0.7f), new Color(0.08f, 0.08f, 0.08f), new Vector3(90, 0, 0));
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
            if (!Modelo(transform, 'p')) switch (estilo)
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
                case 3: // cone de obras
                    P(PrimitiveType.Cube, transform, new Vector3(0, 0.08f, 0), new Vector3(1.4f, 0.16f, 1.4f), new Color(0.15f, 0.15f, 0.15f));
                    P(PrimitiveType.Cylinder, transform, new Vector3(0, 0.9f, 0), new Vector3(1f, 0.75f, 1f), new Color(1f, 0.45f, 0.05f));
                    P(PrimitiveType.Cylinder, transform, new Vector3(0, 1.05f, 0), new Vector3(0.85f, 0.12f, 0.85f), Color.white);
                    P(PrimitiveType.Cylinder, transform, new Vector3(0, 1.75f, 0), new Vector3(0.5f, 0.15f, 0.5f), new Color(1f, 0.45f, 0.05f));
                    raio = 0.65f; alto = 1.9f;
                    break;
                case 4: // cacto
                    a = new Color(0.25f, 0.6f, 0.25f);
                    P(PrimitiveType.Capsule, transform, new Vector3(0, 1.4f, 0), new Vector3(0.9f, 1.4f, 0.9f), a);
                    P(PrimitiveType.Capsule, transform, new Vector3(0.7f, 1.6f, 0), new Vector3(0.45f, 0.6f, 0.45f), a);
                    P(PrimitiveType.Capsule, transform, new Vector3(-0.7f, 1.9f, 0), new Vector3(0.45f, 0.5f, 0.45f), a);
                    raio = 0.6f; alto = 2.8f;
                    break;
                case 5: // barril vermelho
                    P(PrimitiveType.Cylinder, transform, new Vector3(0, 0.75f, 0), new Vector3(1.2f, 0.75f, 1.2f), new Color(0.8f, 0.15f, 0.12f));
                    foreach (float y in new[] { 0.35f, 1.15f }) P(PrimitiveType.Cylinder, transform, new Vector3(0, y, 0), new Vector3(1.25f, 0.06f, 1.25f), new Color(0.2f, 0.2f, 0.22f));
                    raio = 0.65f; alto = 1.5f;
                    break;
                case 6: // prancha de surf espetada na areia
                {
                    // V2.1: no vídeo do Rio A-B a prancha laranja via-se de noite como uma "mancha castanha". Agora: monte de
                    // areia clara, prancha branca com riscas cor-de-rosa/turquesa, quilha e uma risca néon que brilha no escuro.
                    P(PrimitiveType.Sphere, transform, new Vector3(0, 0.05f, 0), new Vector3(1.5f, 0.45f, 1.1f), ITMUI.Hex("f2d9a0"));
                    P(PrimitiveType.Capsule, transform, new Vector3(0, 1.45f, 0), new Vector3(0.85f, 1.5f, 0.16f), ITMUI.Hex("f7f7f2"), new Vector3(0, 0, 6f));
                    P(PrimitiveType.Cube, transform, new Vector3(0.11f, 1.45f, 0.0f), new Vector3(0.16f, 2.6f, 0.17f), ITMUI.Hex("ff3d8b"), new Vector3(0, 0, 6f));
                    P(PrimitiveType.Cube, transform, new Vector3(-0.12f, 1.45f, 0.0f), new Vector3(0.07f, 2.5f, 0.17f), ITMUI.Hex("19d3c5"), new Vector3(0, 0, 6f));
                    var neon = P(PrimitiveType.Cube, transform, new Vector3(0.0f, 1.45f, -0.09f), new Vector3(0.05f, 2.3f, 0.02f), ITMUI.Hex("7ff6ff"), new Vector3(0, 0, 6f));
                    var rn = neon.GetComponent<Renderer>(); if (rn != null) rn.sharedMaterial = ITMEstiloNovo.Toon(ITMUI.Hex("7ff6ff"), null, 2.2f, 0f, 0f);
                    P(PrimitiveType.Cube, transform, new Vector3(-0.2f, 2.55f, -0.14f), new Vector3(0.05f, 0.3f, 0.22f), ITMUI.AzulEscuro, new Vector3(0, 0, 6f));
                    raio = 0.55f; alto = 2.8f;
                    break;
                }
                case 7: // V2 boneco de CRASH TEST (amarelo e preto com os alvos redondos)
                    a = ITMUI.Amarelo; b = ITMUI.AzulEscuro;
                    P(PrimitiveType.Capsule, transform, new Vector3(0, 1.2f, 0), new Vector3(0.9f, 0.8f, 0.6f), a);
                    P(PrimitiveType.Sphere, transform, new Vector3(0, 2.3f, 0), Vector3.one * 0.6f, a);
                    foreach (float sx in new[] { -0.3f, 0.3f }) P(PrimitiveType.Capsule, transform, new Vector3(sx, 0.35f, 0), new Vector3(0.3f, 0.4f, 0.3f), a);
                    foreach (float y in new[] { 1.4f, 2.3f })
                    {
                        P(PrimitiveType.Cylinder, transform, new Vector3(0, y, 0.31f), new Vector3(0.36f, 0.02f, 0.36f), b, new Vector3(90, 0, 0));
                        P(PrimitiveType.Cube, transform, new Vector3(0, y, 0.33f), new Vector3(0.36f, 0.06f, 0.01f), a);
                    }
                    raio = 0.55f; alto = 2.6f;
                    break;
                case 8: // V2 BANDEIROLA de comissário de pista (posto com a bandeira amarela)
                    P(PrimitiveType.Cube, transform, new Vector3(0, 0.6f, 0), new Vector3(1.2f, 1.2f, 1.2f), ITMUI.Branco);
                    P(PrimitiveType.Cube, transform, new Vector3(0, 0.62f, 0.61f), new Vector3(1.0f, 0.3f, 0.02f), ITMUI.Vermelho);
                    P(PrimitiveType.Cylinder, transform, new Vector3(0, 2.1f, 0), new Vector3(0.08f, 1.1f, 0.08f), ITMUI.Hex("c9ced6"));
                    P(PrimitiveType.Cube, transform, new Vector3(0.55f, 2.8f, 0), new Vector3(1.0f, 0.7f, 0.03f), ITMUI.Amarelo);
                    raio = 0.7f; alto = 1.6f;
                    break;
                case 9: // V2 OURIÇO anti-tanque (3 vigas de aço cruzadas) com sacos de areia
                    for (int k = 0; k < 3; k++) P(PrimitiveType.Cube, transform, new Vector3(0, 0.9f, 0), new Vector3(0.22f, 2.2f, 0.22f), ITMUI.Hex("5a5e66"), new Vector3(k == 0 ? 55f : k == 1 ? -55f : 0, k == 2 ? 0 : k * 60f, k == 2 ? 90f : 0));
                    for (int k = 0; k < 4; k++) P(PrimitiveType.Capsule, transform, new Vector3(Mathf.Cos(k * 1.57f) * 0.9f, 0.18f, Mathf.Sin(k * 1.57f) * 0.9f), new Vector3(0.5f, 0.35f, 0.5f), ITMUI.Hex("c8a96a"), new Vector3(0, 0, 90));
                    raio = 0.9f; alto = 1.8f;
                    break;
                case 10: // V2 pilha de TOROS de criptoméria
                    for (int k = 0; k < 6; k++)
                    {
                        int fila = k < 3 ? 0 : k < 5 ? 1 : 2; float x = (k < 3 ? k - 1 : k < 5 ? k - 3.5f : 0) * 0.62f;
                        P(PrimitiveType.Cylinder, transform, new Vector3(x, 0.3f + fila * 0.54f, 0), new Vector3(0.6f, 1.1f, 0.6f), ITMUI.Hex("7a4a26"), new Vector3(90, 0, 0));
                        P(PrimitiveType.Cylinder, transform, new Vector3(x, 0.3f + fila * 0.54f, 1.11f), new Vector3(0.5f, 0.01f, 0.5f), ITMUI.Hex("d8a868"), new Vector3(90, 0, 0));
                    }
                    raio = 0.95f; alto = 1.5f;
                    break;
                case 11: // V2 CAIXOTE de peças robóticas (com braço mecânico e luz)
                    P(PrimitiveType.Cube, transform, new Vector3(0, 0.6f, 0), new Vector3(1.4f, 1.2f, 1.4f), ITMUI.Hex("6a6e78"));
                    P(PrimitiveType.Cube, transform, new Vector3(0, 1.22f, 0), new Vector3(1.45f, 0.06f, 1.45f), ITMUI.AzulTurbo);
                    P(PrimitiveType.Cylinder, transform, new Vector3(0.3f, 1.7f, 0), new Vector3(0.15f, 0.5f, 0.15f), ITMUI.Hex("c9ced6"), new Vector3(0, 0, 25));
                    P(PrimitiveType.Sphere, transform, new Vector3(0.55f, 2.2f, 0), Vector3.one * 0.3f, ITMUI.AzulTurbo);
                    P(PrimitiveType.Sphere, transform, new Vector3(-0.4f, 1.3f, 0.4f), Vector3.one * 0.18f, new Color(0.2f, 1f, 0.6f));
                    raio = 0.75f; alto = 1.3f;
                    break;
                case 12: // V2 LÁPIDE rachada com velas roxas
                    P(PrimitiveType.Cube, transform, new Vector3(0, 0.15f, 0), new Vector3(1.6f, 0.3f, 1f), ITMUI.Hex("5a5a62"));
                    P(PrimitiveType.Cube, transform, new Vector3(0, 1.1f, 0), new Vector3(1.2f, 1.7f, 0.3f), ITMUI.Hex("7a7a84"));
                    P(PrimitiveType.Cylinder, transform, new Vector3(0, 1.95f, 0), new Vector3(1.2f, 0.15f, 1.2f), ITMUI.Hex("7a7a84"), new Vector3(90, 0, 0));
                    P(PrimitiveType.Cube, transform, new Vector3(0, 1.2f, 0.16f), new Vector3(0.12f, 0.8f, 0.02f), ITMUI.Hex("3a3a42"));
                    P(PrimitiveType.Cube, transform, new Vector3(0, 1.35f, 0.16f), new Vector3(0.5f, 0.12f, 0.02f), ITMUI.Hex("3a3a42"));
                    foreach (float sx in new[] { -0.6f, 0.6f })
                    {
                        P(PrimitiveType.Cylinder, transform, new Vector3(sx, 0.45f, 0.35f), new Vector3(0.12f, 0.15f, 0.12f), ITMUI.Branco);
                        P(PrimitiveType.Sphere, transform, new Vector3(sx, 0.66f, 0.35f), new Vector3(0.08f, 0.12f, 0.08f), new Color(0.75f, 0.3f, 1f));
                    }
                    raio = 0.7f; alto = 2f;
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

        // ---------------------------------------------------------------- TNT
        Transform caixaTNT;
        float tntVoltaEm = -1f;
        void TrocarTNT()
        {
            if (caixaTNT == null) return; var velhas = caixaTNT.GetComponentsInChildren<Renderer>();
            if (Modelo(caixaTNT, 't')) foreach (var r in velhas) r.enabled = false;
        }

        void FazerTNT()
        {
            caixaTNT = Vazio("TNT", transform, Vector3.zero);
            var verm = new Color(0.82f, 0.1f, 0.08f);
            P(PrimitiveType.Cube, caixaTNT, new Vector3(0, 0.8f, 0), new Vector3(1.6f, 1.6f, 1.6f), verm);
            foreach (float y in new[] { 0.25f, 1.35f }) P(PrimitiveType.Cube, caixaTNT, new Vector3(0, y, 0), new Vector3(1.65f, 0.14f, 1.65f), new Color(0.15f, 0.1f, 0.08f));
            P(PrimitiveType.Cylinder, caixaTNT, new Vector3(0, 1.8f, 0), new Vector3(0.08f, 0.2f, 0.08f), new Color(0.9f, 0.85f, 0.75f));
            P(PrimitiveType.Sphere, caixaTNT, new Vector3(0, 2.02f, 0), Vector3.one * 0.18f, new Color(1f, 0.7f, 0.2f));
            // v0.9o: as letras "TNT" são peças sólidas coladas a cada face (antes eram texto da UI, que se via através da
            // caixa — parecia transparente, com os TNT de todas as faces uns por cima dos outros)
            var amarelo = new Color(1f, 0.85f, 0.2f);
            for (int i = 0; i < 4; i++)
            {
                var face = Vazio("Face" + i, caixaTNT, Vector3.zero);
                face.localRotation = Quaternion.Euler(0, i * 90f, 0);
                const float z = 0.815f, y = 0.8f, h = 0.62f, e = 0.11f, prof = 0.03f;
                foreach (float x in new[] { -0.46f, 0.46f })   // os dois T
                {
                    P(PrimitiveType.Cube, face, new Vector3(x, y + h / 2 - e / 2, z), new Vector3(0.36f, e, prof), amarelo);
                    P(PrimitiveType.Cube, face, new Vector3(x, y, z), new Vector3(e, h, prof), amarelo);
                }
                // o N do meio (visto de fora: perna esquerda, diagonal, perna direita)
                P(PrimitiveType.Cube, face, new Vector3(-0.13f, y, z), new Vector3(e, h, prof), amarelo);
                P(PrimitiveType.Cube, face, new Vector3(0.13f, y, z), new Vector3(e, h, prof), amarelo);
                P(PrimitiveType.Cube, face, new Vector3(0f, y, z), new Vector3(e, Mathf.Sqrt(0.26f * 0.26f + h * h), prof), amarelo,
                  new Vector3(0, 0, -Mathf.Atan2(0.26f, h) * Mathf.Rad2Deg));
            }
        }

        void TNT()
        {
            if (caixaTNT == null) return;
            if (tntVoltaEm > 0f)
            {
                if (Time.time < tntVoltaEm) return;
                tntVoltaEm = -1f; caixaTNT.gameObject.SetActive(true); caixaTNT.localScale = Vector3.one * 0.1f;
            }
            caixaTNT.localScale = Vector3.Lerp(caixaTNT.localScale, Vector3.one, Time.deltaTime * 6f);
            foreach (var k in ITMPowerups.Karts())
            {
                if (k == null) continue;
                // v0.9q: hitbox do tamanho da caixa (antes era uma esfera de 2,7 m: rebentava sem se tocar)
                Vector3 d = k.transform.position - transform.position;
                if (Mathf.Abs(d.y) > 2.2f || new Vector2(d.x, d.z).sqrMagnitude > 1.65f * 1.65f) continue;
                ITMPowerups.Atingir(k, null, "tnt", 1.6f);
                if (k.Rigidbody != null) k.Rigidbody.linearVelocity = k.Rigidbody.linearVelocity * 0.35f + Vector3.up * 7f;
                if (ITMPista.EJogador(k)) { ITMPista.Mensagem("BUUUM!"); ITMSons.Explosao(); ITMCamaraColisao.Abanar(0.9f); }
                else { float dd = ITMSons.PelaDistancia(k.transform.position); if (dd > 0.05f) ITMSons.Explosao(dd * 0.7f); }   // V2.1r: TNT com explosão
                var b = GameObject.CreatePrimitive(PrimitiveType.Sphere);
                Destroy(b.GetComponent<Collider>());
                b.transform.position = transform.position + Vector3.up;
                b.GetComponent<Renderer>().sharedMaterial = ITMEstiloNovo.Toon(new Color(1f, 0.6f, 0.1f), null, 1.5f, 0f, 0f);
                b.AddComponent<ITMCrescerSumir>().ate = 7f;
                caixaTNT.gameObject.SetActive(false);
                tntVoltaEm = Time.time + 5f;
                break;
            }
        }

        // ================================================================ jogo
        void Update()
        {
            bool comecou = ITMPista.Atual == null || ITMPista.Atual.Comecou;
            if (!comecou && tipo != Tipo.Esmagador && tipo != Tipo.TNT) return;
            t += Time.deltaTime;
            switch (tipo)
            {
                case Tipo.Esmagador: Esmagador(); break;
                case Tipo.Bomba: Bomba(); break;
                case Tipo.Comboio: Comboio(); break;
                case Tipo.TNT: TNT(); break;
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
                // V2.1s: som ao descer e ao subir (só passa uma vez por ciclo)
                int fase = c >= desc + 1.65f ? 2 : c >= desc + 1f ? 1 : 0;
                if (fase != faseSom[i]) { if (fase == 1) ITMSons.Obstaculo("cai", pecas[i].position); else if (fase == 2) ITMSons.Obstaculo("sobe", pecas[i].position, 0.7f); faseSom[i] = fase; }
            }
        }

        readonly int[] faseSom = { -1, -1 };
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
                    if (k.Rigidbody != null) k.Rigidbody.linearVelocity *= 0.6f;
                    if (ITMPista.EJogador(k)) { ITMPista.Mensagem("ESMAGADO!"); ITMSons.Impacto(); }
                }
            }
        }

        // ---------------------------------------------------------------- BOMBA
        bool caiuSom;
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
                caiuSom = false;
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
                if (queda > 0f && !caiuSom) { caiuSom = true; ITMSons.Obstaculo("cai", alvoBomba); }   // V2.1s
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
                        k.Rigidbody.linearVelocity = transform.forward * (l.z >= 0f ? 8f : -8f) + transform.right * 5f + Vector3.up * 3f;
                    if (ITMPista.EJogador(k)) { ITMPista.Mensagem(estilo == 2 ? "OLHA O MATE!" : "ATROPELADO!"); ITMSons.Impacto(); }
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
