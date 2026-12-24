using System.Collections.Generic;
using UnityEngine;

namespace ITMJogo
{
    // Efeitos dos emotes exclusivos (chamas, bolhas, moscas, laser, moldura...), feitos com peças simples.
    // "id" = personagem dona do emote.
    public partial class ITMEmoteFX : MonoBehaviour
    {
        public int id;

        class Peca { public Transform t; public Renderer r; public Vector3 vel; public float vida, dur, tam; public Color cor; }
        readonly List<Peca> pecas = new List<Peca>();
        readonly List<Transform> fixos = new List<Transform>();
        Transform raiz, boca, volante, bandeira;
        // v0.9r: adereços dos emotes novos (malagueta, esponja, frigideira, bolha, microfone, equalizador, onda de choque)
        Transform adereco, frigideira, bolha, onda, estrela;
        // v0.9u: adereços dos emotes remodelados (bandeira Dino, punho de lava, prancheta + caneta + carimbo da MJC, fendas de lava)
        Transform adereco2, carimbo, fendas;
        Transform haltE, haltD;   // v0.9x: halteres do Santos Gym
        bool aderecoEsq;
        float ondaCiclo = 4.6f, ondaIni = 2.65f, ondaDur = 0.75f, ondaRaio = 2.6f; Color ondaCor = new Color(1f, 0.95f, 0.8f, 0.5f);
        readonly List<Transform> barras = new List<Transform>();
        ITMPersonagens.ITMRig rig;
        float fase0 = -1f;
        bool estourou, aterrou, dropou;
        float h = 1.8f, prox, t;
        int camada;

        void Start()
        {
            var rs = GetComponentsInChildren<Renderer>();
            if (rs.Length > 0)
            {
                Bounds b = rs[0].bounds;
                for (int i = 1; i < rs.Length; i++) b.Encapsulate(rs[i].bounds);
                h = Mathf.Max(0.3f, b.size.y / Mathf.Max(0.0001f, transform.lossyScale.y));
            }
            camada = gameObject.layer;
            // v0.7.1: o fogo do Dragão sai da BOCA do modelo (antes saía de um ponto fixo à altura da testa)
            foreach (var tr in GetComponentsInChildren<Transform>(true)) if (tr.name == "Boca") { boca = tr; break; }
            raiz = new GameObject("EmoteFX").transform;
            // v0.9r: os efeitos ficam PARADOS no sítio onde a personagem está (não saltam nem rodam com ela): a frigideira,
            // a moldura, o equalizador e a onda de choque ficam no chão/atrás em vez de irem atrás do corpo
            if (transform.parent != null)
            {
                raiz.SetParent(transform.parent, false);
                raiz.localPosition = transform.localPosition; raiz.localRotation = transform.localRotation; raiz.localScale = transform.localScale;
            }
            else raiz.SetParent(transform, false);
            rig = GetComponentInChildren<ITMPersonagens.ITMRig>();
            switch (id)
            {
                case 16: // malagueta gigante na mão
                    adereco = Grupo("Malagueta");
                    for (int i = 0; i < 5; i++)
                        Parte(adereco, PrimitiveType.Sphere, new Vector3(0, -i * h * 0.045f, i * i * h * 0.006f), Vector3.one * h * (0.085f - i * 0.012f), new Color(0.85f, 0.08f, 0.05f, 1f));
                    Parte(adereco, PrimitiveType.Cylinder, new Vector3(0, h * 0.05f, 0), new Vector3(h * 0.025f, h * 0.03f, h * 0.025f), new Color(0.2f, 0.6f, 0.15f, 1f));
                    break;
                case 24: // esponja amarela com verde, bolha gigante e estrela de brilho
                    adereco = Grupo("Esponja");
                    Parte(adereco, PrimitiveType.Cube, Vector3.zero, new Vector3(h * 0.12f, h * 0.06f, h * 0.08f), new Color(1f, 0.85f, 0.2f, 1f));
                    Parte(adereco, PrimitiveType.Cube, new Vector3(0, h * 0.04f, 0), new Vector3(h * 0.12f, h * 0.02f, h * 0.08f), new Color(0.2f, 0.65f, 0.3f, 1f));
                    bolha = Grupo("Bolha");
                    Parte(bolha, PrimitiveType.Sphere, Vector3.zero, Vector3.one, new Color(0.7f, 0.92f, 1f, 0.28f));
                    Parte(bolha, PrimitiveType.Sphere, new Vector3(-0.22f, 0.25f, 0.3f), Vector3.one * 0.18f, new Color(1f, 1f, 1f, 0.6f));
                    estrela = Grupo("Ting");
                    Parte(estrela, PrimitiveType.Cube, Vector3.zero, new Vector3(h * 0.26f, h * 0.035f, h * 0.02f), new Color(1f, 1f, 0.85f, 1f));
                    Parte(estrela, PrimitiveType.Cube, Vector3.zero, new Vector3(h * 0.035f, h * 0.26f, h * 0.02f), new Color(1f, 1f, 0.85f, 1f));
                    Parte(estrela, PrimitiveType.Sphere, Vector3.zero, Vector3.one * h * 0.09f, new Color(1f, 1f, 0.7f, 0.5f));
                    break;
                case 8: // bandeira azul da Team Dino (com o dino verde) na mão esquerda
                    adereco = Grupo("BandeiraDino"); aderecoEsq = true;
                    Parte(adereco, PrimitiveType.Cylinder, new Vector3(0, -h * 0.2f, 0), new Vector3(h * 0.025f, h * 0.32f, h * 0.025f), new Color(0.85f, 0.85f, 0.88f, 1f));
                    Parte(adereco, PrimitiveType.Sphere, new Vector3(0, -h * 0.53f, 0), Vector3.one * h * 0.045f, new Color(1f, 0.85f, 0.2f, 1f));
                    Parte(adereco, PrimitiveType.Cube, new Vector3(h * 0.15f, -h * 0.4f, 0), new Vector3(h * 0.28f, h * 0.18f, h * 0.012f), new Color(0.15f, 0.4f, 0.95f, 1f));
                    Parte(adereco, PrimitiveType.Sphere, new Vector3(h * 0.15f, -h * 0.4f, 0), new Vector3(h * 0.09f, h * 0.09f, h * 0.02f), new Color(0.3f, 0.85f, 0.3f, 1f));
                    Parte(adereco, PrimitiveType.Cube, new Vector3(h * 0.15f, -h * 0.315f, 0), new Vector3(h * 0.28f, h * 0.012f, h * 0.014f), Color.white);
                    break;
                case 9: // punho a ferver em lava (cresce enquanto carrega) + onda de lava no chão ao esmurrar
                    adereco = Grupo("PunhoLava");
                    Parte(adereco, PrimitiveType.Sphere, Vector3.zero, Vector3.one * h * 0.12f, new Color(1f, 0.55f, 0.08f, 1f));
                    Parte(adereco, PrimitiveType.Sphere, Vector3.zero, Vector3.one * h * 0.07f, new Color(1f, 0.95f, 0.5f, 1f));
                    Parte(adereco, PrimitiveType.Sphere, Vector3.zero, Vector3.one * h * 0.2f, new Color(1f, 0.25f, 0.05f, 0.3f));
                    onda = Grupo("OndaLava");
                    Parte(onda, PrimitiveType.Cylinder, Vector3.zero, new Vector3(1f, 0.01f, 1f), new Color(1f, 0.45f, 0.05f, 0.6f));
                    ondaCiclo = 4.4f; ondaIni = 1.45f; ondaDur = 0.6f; ondaRaio = 2.2f; ondaCor = new Color(1f, 0.45f, 0.05f, 0.7f);
                    break;
                case 13: // fendas de lava no chão (crescem enquanto treme) + onda na aterragem
                    fendas = Grupo("Fendas");
                    for (int i = 0; i < 10; i++)
                    {
                        float a = i * Mathf.PI * 2f / 10f + (i % 2) * 0.2f, rr = h * (0.35f + 0.15f * (i % 3));
                        var g = Parte(fendas, PrimitiveType.Cube, new Vector3(Mathf.Cos(a) * rr, h * 0.008f, Mathf.Sin(a) * rr), new Vector3(h * 0.38f, h * 0.012f, h * 0.035f), new Color(1f, 0.45f, 0.05f, 1f));
                        g.localRotation = Quaternion.Euler(0, -a * Mathf.Rad2Deg + 10f * (i % 3), 0);
                    }
                    Parte(fendas, PrimitiveType.Cylinder, new Vector3(0, h * 0.005f, 0), new Vector3(h * 0.6f, h * 0.006f, h * 0.6f), new Color(0.12f, 0.08f, 0.06f, 1f));
                    onda = Grupo("OndaAterragem");
                    Parte(onda, PrimitiveType.Cylinder, Vector3.zero, new Vector3(1f, 0.01f, 1f), new Color(1f, 0.5f, 0.1f, 0.6f));
                    ondaCiclo = 4.2f; ondaIni = 2.3f; ondaDur = 0.6f; ondaRaio = 2.8f; ondaCor = new Color(1f, 0.5f, 0.1f, 0.6f);
                    break;
                case 15: // prancheta (mão esquerda), caneta (mão direita) e carimbo vermelho de FALTA por cima da cabeça
                {
                    adereco = Grupo("Prancheta"); aderecoEsq = true;
                    Parte(adereco, PrimitiveType.Cube, new Vector3(0, -h * 0.05f, h * 0.02f), new Vector3(h * 0.17f, h * 0.22f, h * 0.012f), new Color(0.55f, 0.36f, 0.18f, 1f));
                    Parte(adereco, PrimitiveType.Cube, new Vector3(0, -h * 0.06f, h * 0.028f), new Vector3(h * 0.15f, h * 0.18f, h * 0.004f), new Color(0.97f, 0.97f, 0.95f, 1f));
                    Parte(adereco, PrimitiveType.Cube, new Vector3(0, h * 0.055f, h * 0.03f), new Vector3(h * 0.07f, h * 0.025f, h * 0.012f), new Color(0.7f, 0.72f, 0.75f, 1f));
                    for (int i = 0; i < 4; i++)
                        Parte(adereco, PrimitiveType.Cube, new Vector3(0, -h * (0.01f + i * 0.035f), h * 0.031f), new Vector3(h * 0.11f, h * 0.006f, h * 0.002f), new Color(0.35f, 0.45f, 0.75f, 1f));
                    adereco2 = Grupo("Caneta");
                    Parte(adereco2, PrimitiveType.Cylinder, new Vector3(0, -h * 0.04f, 0), new Vector3(h * 0.014f, h * 0.06f, h * 0.014f), new Color(0.15f, 0.3f, 0.85f, 1f));
                    carimbo = Grupo("Carimbo");
                    var disco = Parte(carimbo, PrimitiveType.Cylinder, Vector3.zero, new Vector3(h * 0.32f, h * 0.012f, h * 0.32f), new Color(0.9f, 0.1f, 0.1f, 1f));
                    disco.localRotation = Quaternion.Euler(90, 0, 0);
                    var aro = Parte(carimbo, PrimitiveType.Cylinder, new Vector3(0, 0, h * 0.008f), new Vector3(h * 0.25f, h * 0.012f, h * 0.25f), Color.white);
                    aro.localRotation = Quaternion.Euler(90, 0, 0);
                    foreach (float a in new[] { 45f, -45f })
                    {
                        var x = Parte(carimbo, PrimitiveType.Cube, new Vector3(0, 0, h * 0.016f), new Vector3(h * 0.2f, h * 0.045f, h * 0.01f), new Color(0.9f, 0.1f, 0.1f, 1f));
                        x.localRotation = Quaternion.Euler(0, 0, a);
                    }
                    break;
                }
                case 27: // onda de choque da aterragem
                    onda = Grupo("Onda");
                    Parte(onda, PrimitiveType.Cylinder, Vector3.zero, new Vector3(1f, 0.01f, 1f), new Color(1f, 0.95f, 0.8f, 0.45f));
                    break;
                case 28: // frigideira aos pés
                {
                    frigideira = Grupo("Frigideira");
                    var cinza = new Color(0.16f, 0.16f, 0.18f, 1f);
                    Parte(frigideira, PrimitiveType.Cylinder, new Vector3(0, h * 0.01f, 0), new Vector3(h * 0.95f, h * 0.012f, h * 0.95f), cinza);
                    for (int i = 0; i < 16; i++)
                    {
                        float a = i * Mathf.PI * 2f / 16f;
                        var g = Parte(frigideira, PrimitiveType.Cube, new Vector3(Mathf.Cos(a) * h * 0.47f, h * 0.05f, Mathf.Sin(a) * h * 0.47f), new Vector3(h * 0.2f, h * 0.09f, h * 0.03f), cinza);
                        g.localRotation = Quaternion.Euler(0, -a * Mathf.Rad2Deg + 90f, 0);
                    }
                    Parte(frigideira, PrimitiveType.Cylinder, new Vector3(0, h * 0.025f, 0), new Vector3(h * 0.88f, h * 0.004f, h * 0.88f), new Color(1f, 0.8f, 0.25f, 0.65f));   // óleo
                    var cabo = Parte(frigideira, PrimitiveType.Cube, new Vector3(h * 0.78f, h * 0.07f, 0), new Vector3(h * 0.6f, h * 0.05f, h * 0.08f), new Color(0.35f, 0.2f, 0.1f, 1f));
                    cabo.localRotation = Quaternion.Euler(0, 0, 8f);
                    break;
                }
                case 30: case 32: // microfone + equalizador holográfico atrás + 2 focos
                {
                    adereco = Grupo("Microfone");
                    Parte(adereco, PrimitiveType.Cylinder, new Vector3(0, -h * 0.03f, 0), new Vector3(h * 0.035f, h * 0.06f, h * 0.035f), new Color(0.1f, 0.1f, 0.12f, 1f));
                    Parte(adereco, PrimitiveType.Sphere, new Vector3(0, h * 0.045f, 0), Vector3.one * h * 0.065f, new Color(0.75f, 0.78f, 0.82f, 1f));
                    for (int i = 0; i < 11; i++)
                    {
                        var g = Parte(raiz, PrimitiveType.Cube, new Vector3((i - 5) * h * 0.12f, 0, -h * 0.55f), new Vector3(h * 0.09f, h * 0.3f, h * 0.02f),
                                      i % 2 == 0 ? new Color(0.2f, 0.95f, 0.9f, 0.6f) : new Color(1f, 0.35f, 0.75f, 0.6f));
                        barras.Add(g);
                    }
                    for (int i = -1; i <= 1; i += 2)
                    {
                        var f = Parte(raiz, PrimitiveType.Cylinder, new Vector3(i * h * 0.55f, h * 1.3f, h * 0.1f), new Vector3(h * 0.35f, h * 0.75f, h * 0.35f), new Color(1f, 0.95f, 0.8f, 0.09f));
                        f.localRotation = Quaternion.Euler(0, 0, -i * 22f);
                    }
                    break;
                }
                case 6: // laser do visor: sai do VISOR e acompanha a cabeça quando ela roda (antes saía do meio da cabeça, parado)
                    LaserDoVisor();
                    break;
                case 19: // v0.9x: dois halteres (barra prateada e discos pretos) para as roscas
                    haltE = Grupo("HaltereE"); haltD = Grupo("HaltereD");
                    foreach (var g in new[] { haltE, haltD })
                    {
                        var barra = Parte(g, PrimitiveType.Cylinder, Vector3.zero, new Vector3(h * 0.025f, h * 0.09f, h * 0.025f), new Color(0.8f, 0.82f, 0.86f, 1f));
                        barra.localRotation = Quaternion.Euler(0, 0, 90);
                        foreach (float s in new[] { -1f, 1f })
                        {
                            var d = Parte(g, PrimitiveType.Cylinder, new Vector3(s * h * 0.08f, 0, 0), new Vector3(h * 0.08f, h * 0.02f, h * 0.08f), new Color(0.12f, 0.12f, 0.14f, 1f));
                            d.localRotation = Quaternion.Euler(0, 0, 90);
                        }
                    }
                    break;
                case 14: // fundo de "transparência" (xadrez) atrás do PNG
                    for (int x = 0; x < 4; x++)
                        for (int y = 0; y < 5; y++)
                            Fixo(PrimitiveType.Cube, new Vector3((x - 1.5f) * h * 0.2f, h * (0.1f + y * 0.2f), -h * 0.25f), new Vector3(h * 0.2f, h * 0.2f, h * 0.01f),
                                 (x + y) % 2 == 0 ? new Color(0.85f, 0.85f, 0.85f, 0.7f) : new Color(1f, 1f, 1f, 0.7f));
                    break;
                case 17: // moscas em órbita
                    for (int i = 0; i < 8; i++) Fixo(PrimitiveType.Sphere, Vector3.zero, Vector3.one * h * 0.04f, new Color(0.08f, 0.08f, 0.08f, 1f));
                    break;
                case 20: // brilho na careca
                    Fixo(PrimitiveType.Cube, new Vector3(h * 0.12f, h * 1.05f, h * 0.05f), Vector3.one * h * 0.09f, new Color(1f, 1f, 0.85f, 1f));
                    Fixo(PrimitiveType.Sphere, new Vector3(h * 0.12f, h * 1.05f, h * 0.05f), Vector3.one * h * 0.22f, new Color(1f, 1f, 0.8f, 0.3f));
                    break;
                case 31: case 33: // VOLTA DE HONRA: volante nas mãos e bandeira de xadrez
                {
                    volante = new GameObject("Volante").transform; volante.SetParent(transform, false);   // segue o corpo (está "sentado" no kart) volante.localPosition = new Vector3(0, h * 0.42f, h * 0.36f);
                    for (int i = 0; i < 12; i++)
                    {
                        float a = i * Mathf.PI * 2f / 12f;
                        var g = ITMPowerups.Peca(PrimitiveType.Cube, volante, new Vector3(Mathf.Cos(a) * h * 0.13f, Mathf.Sin(a) * h * 0.13f, 0), new Vector3(h * 0.07f, h * 0.07f, h * 0.05f), new Color(0.1f, 0.1f, 0.12f, 1f), true);
                        g.layer = camada;
                    }
                    var hub = ITMPowerups.Peca(PrimitiveType.Cube, volante, Vector3.zero, new Vector3(h * 0.2f, h * 0.05f, h * 0.04f), new Color(0.85f, 0.1f, 0.15f, 1f), true); hub.layer = camada;
                    bandeira = new GameObject("Bandeira").transform; bandeira.SetParent(transform, false); bandeira.localPosition = new Vector3(h * 0.32f, h * 1.05f, 0);
                    var pau = ITMPowerups.Peca(PrimitiveType.Cylinder, bandeira, new Vector3(0, h * 0.2f, 0), new Vector3(h * 0.025f, h * 0.3f, h * 0.025f), new Color(0.85f, 0.85f, 0.88f, 1f), true); pau.layer = camada;
                    for (int x = 0; x < 4; x++)
                        for (int y = 0; y < 3; y++)
                        {
                            var q = ITMPowerups.Peca(PrimitiveType.Cube, bandeira, new Vector3(h * (0.05f + x * 0.08f), h * (0.36f + y * 0.08f), 0), new Vector3(h * 0.08f, h * 0.08f, h * 0.01f), (x + y) % 2 == 0 ? Color.white : new Color(0.05f, 0.05f, 0.05f, 1f), true);
                            q.layer = camada;
                        }
                    break;
                }
                case 25: // v0.9r QUADRO A SÉRIO: paisagem pintada atrás (céu, colinas, rio, árvores ao longe, névoa "sfumato"),
                         // moldura dourada larga com bisel e cantos trabalhados, placa por baixo e um foco de museu
                {
                    float w = h * 0.95f, a = h * 1.2f, y0 = h * 0.02f, z = -h * 0.32f, e = h * 0.09f;
                    float cy = (a + y0) * 0.5f, alt = a - y0;
                    // céu em faixas (de cima para baixo: azul fundo -> azul esverdeado -> âmbar)
                    Color[] ceu = { new Color(0.22f, 0.32f, 0.42f), new Color(0.38f, 0.48f, 0.5f), new Color(0.55f, 0.6f, 0.52f), new Color(0.72f, 0.66f, 0.45f) };
                    for (int i = 0; i < ceu.Length; i++)
                        Fixo(PrimitiveType.Cube, new Vector3(0, a - alt * (i + 0.5f) / 8f, z - e * 0.6f), new Vector3(w, alt / 8f + 0.001f, e * 0.1f), ceu[i]);
                    // terra: colinas (cubos rodados), caminho e rio sinuosos, árvores ao longe
                    Fixo(PrimitiveType.Cube, new Vector3(0, y0 + alt * 0.25f, z - e * 0.6f), new Vector3(w, alt * 0.5f, e * 0.1f), new Color(0.42f, 0.38f, 0.25f));
                    for (int i = 0; i < 4; i++)
                    {
                        float x = (i - 1.5f) * w * 0.3f, ht = alt * (0.12f + 0.05f * (i % 2));
                        var c = FixoT(PrimitiveType.Cube, new Vector3(x, y0 + alt * 0.5f, z - e * 0.55f), new Vector3(w * 0.32f, ht, e * 0.1f), i % 2 == 0 ? new Color(0.36f, 0.4f, 0.28f) : new Color(0.45f, 0.42f, 0.3f));
                        c.localRotation = Quaternion.Euler(0, 0, (i % 2 == 0 ? 12f : -9f));
                    }
                    for (int i = 0; i < 5; i++)   // rio a serpentear até ao horizonte
                    {
                        float u = i / 4f;
                        var r = FixoT(PrimitiveType.Cube, new Vector3(w * 0.28f * Mathf.Sin(u * 5f) + w * 0.18f, y0 + alt * (0.08f + 0.36f * u), z - e * 0.5f),
                                      new Vector3(w * (0.16f - 0.025f * i), alt * 0.035f, e * 0.08f), new Color(0.55f, 0.66f, 0.68f));
                        r.localRotation = Quaternion.Euler(0, 0, 25f * Mathf.Cos(u * 5f));
                    }
                    for (int i = 0; i < 6; i++)   // árvores pequeninas no horizonte
                        Fixo(PrimitiveType.Sphere, new Vector3((i - 2.5f) * w * 0.16f + (i % 2) * w * 0.04f, y0 + alt * 0.53f, z - e * 0.5f), new Vector3(w * 0.05f, alt * 0.06f, e * 0.08f), new Color(0.22f, 0.28f, 0.18f));
                    // névoa sfumato (camadas transparentes por cima da paisagem)
                    Fixo(PrimitiveType.Cube, new Vector3(0, y0 + alt * 0.55f, z - e * 0.45f), new Vector3(w, alt * 0.12f, e * 0.05f), new Color(0.85f, 0.85f, 0.75f, 0.25f));
                    Fixo(PrimitiveType.Cube, new Vector3(0, cy, z - e * 0.4f), new Vector3(w, alt, e * 0.05f), new Color(0.35f, 0.3f, 0.15f, 0.12f));
                    // moldura: barra larga dourada + bisel interior escuro + filete claro
                    var ouro = new Color(0.82f, 0.62f, 0.2f); var ouroEsc = new Color(0.5f, 0.35f, 0.1f); var ouroCl = new Color(1f, 0.85f, 0.45f);
                    Fixo(PrimitiveType.Cube, new Vector3(0, a + e * 0.5f, z), new Vector3(w + e * 2f, e, e), ouro);
                    Fixo(PrimitiveType.Cube, new Vector3(0, y0 - e * 0.5f, z), new Vector3(w + e * 2f, e, e), ouro);
                    Fixo(PrimitiveType.Cube, new Vector3(-w * 0.5f - e * 0.5f, cy, z), new Vector3(e, alt + e * 2f, e), ouro);
                    Fixo(PrimitiveType.Cube, new Vector3(w * 0.5f + e * 0.5f, cy, z), new Vector3(e, alt + e * 2f, e), ouro);
                    float bi = e * 0.25f;
                    Fixo(PrimitiveType.Cube, new Vector3(0, a - bi * 0.5f, z + e * 0.1f), new Vector3(w, bi, e * 0.6f), ouroEsc);
                    Fixo(PrimitiveType.Cube, new Vector3(0, y0 + bi * 0.5f, z + e * 0.1f), new Vector3(w, bi, e * 0.6f), ouroEsc);
                    Fixo(PrimitiveType.Cube, new Vector3(-w * 0.5f + bi * 0.5f, cy, z + e * 0.1f), new Vector3(bi, alt, e * 0.6f), ouroEsc);
                    Fixo(PrimitiveType.Cube, new Vector3(w * 0.5f - bi * 0.5f, cy, z + e * 0.1f), new Vector3(bi, alt, e * 0.6f), ouroEsc);
                    Fixo(PrimitiveType.Cube, new Vector3(0, a + e * 0.5f, z + e * 0.52f), new Vector3(w + e * 2f, e * 0.15f, e * 0.05f), ouroCl);
                    Fixo(PrimitiveType.Cube, new Vector3(0, y0 - e * 0.5f, z + e * 0.52f), new Vector3(w + e * 2f, e * 0.15f, e * 0.05f), ouroCl);
                    // cantos trabalhados (rosetas) e ornamento no topo
                    for (int i = 0; i < 4; i++)
                    {
                        float x = (i % 2 == 0 ? -1 : 1) * (w * 0.5f + e * 0.5f), yy = i < 2 ? a + e * 0.5f : y0 - e * 0.5f;
                        Fixo(PrimitiveType.Sphere, new Vector3(x, yy, z + e * 0.4f), Vector3.one * e * 1.5f, ouro);
                        Fixo(PrimitiveType.Sphere, new Vector3(x, yy, z + e * 0.9f), Vector3.one * e * 0.6f, ouroCl);
                    }
                    var top = FixoT(PrimitiveType.Cube, new Vector3(0, a + e * 1.2f, z), new Vector3(e * 1.6f, e * 1.6f, e * 0.8f), ouro);
                    top.localRotation = Quaternion.Euler(0, 0, 45f);
                    // placa de museu por baixo e foco de luz quente por cima
                    Fixo(PrimitiveType.Cube, new Vector3(0, y0 - e * 1.6f, z + e * 0.2f), new Vector3(w * 0.35f, e * 0.6f, e * 0.15f), ouroCl);
                    Fixo(PrimitiveType.Cube, new Vector3(0, y0 - e * 1.6f, z + e * 0.3f), new Vector3(w * 0.25f, e * 0.15f, e * 0.05f), new Color(0.15f, 0.1f, 0.05f));
                    var foco = FixoT(PrimitiveType.Cylinder, new Vector3(0, a + e * 3.5f, h * 0.35f), new Vector3(e * 1.2f, e * 0.8f, e * 1.2f), new Color(0.12f, 0.12f, 0.12f));
                    foco.localRotation = Quaternion.Euler(-30f, 0, 0);
                    var luz = FixoT(PrimitiveType.Cylinder, new Vector3(0, cy + h * 0.15f, h * 0.05f), new Vector3(w * 0.9f, alt * 0.75f, w * 0.5f), new Color(1f, 0.9f, 0.6f, 0.07f));
                    luz.localRotation = Quaternion.Euler(-12f, 0, 0);
                    break;
                }
            }
            id = ITMEmote.ComoRK(id); if (id >= ITMEmote.PrimeiroRK) IniciarRK();   // REMAKE: emotes das bases e skins novas
        }

        void OnDestroy()
        {
            if (raiz != null && raiz.parent != transform) Destroy(raiz.gameObject);
        }

        void LaserDoVisor()
        {
            Transform visor = null, cabeca = null;
            foreach (var tr in GetComponentsInChildren<Transform>(true))
            {
                if (tr.name == "Visor" && visor == null) visor = tr;
                if (tr.name == "Cabeca" && cabeca == null) cabeca = tr;
            }
            var rig = GetComponentInChildren<ITMPersonagens.ITMRig>();
            if (rig != null && rig.cabeca != null) cabeca = rig.cabeca;
            if (visor == null || cabeca == null)
            {
                // personagem sem visor: fica como antes
                Fixo(PrimitiveType.Cube, new Vector3(0, h * 0.85f, h * 1.2f), new Vector3(h * 0.04f, h * 0.04f, h * 2.2f), new Color(1f, 0.3f, 0.65f, 0.85f));
                return;
            }
            float escala = transform.lossyScale.y;
            float comp = h * 2.2f * escala;                // comprimento no mundo
            Vector3 frente = cabeca.forward;
            Vector3 inicio = visor.position + frente * (visor.lossyScale.z * 0.5f);
            Vector3[] grossura = { Vector3.one * h * 0.04f * escala, Vector3.one * h * 0.1f * escala };
            Color[] cores = { new Color(1f, 0.3f, 0.65f, 0.85f), new Color(1f, 0.4f, 0.7f, 0.25f) };
            for (int i = 0; i < 2; i++)
            {
                var g = ITMPowerups.Peca(PrimitiveType.Cube, cabeca, Vector3.zero, Vector3.one, cores[i], true);
                g.layer = camada;
                var t = g.transform;
                t.position = inicio + frente * comp * 0.5f;
                t.rotation = cabeca.rotation;
                Vector3 ls = cabeca.lossyScale;
                t.localScale = new Vector3(grossura[i].x / Mathf.Max(1e-4f, ls.x), grossura[i].y / Mathf.Max(1e-4f, ls.y), comp / Mathf.Max(1e-4f, ls.z));
                fixos.Add(t);
            }
            // um brilho no próprio visor
            var b = ITMPowerups.Peca(PrimitiveType.Sphere, cabeca, Vector3.zero, Vector3.one, new Color(1f, 0.5f, 0.8f, 0.5f), true);
            b.layer = camada;
            b.transform.position = inicio;
            Vector3 l2 = cabeca.lossyScale;
            b.transform.localScale = new Vector3(h * 0.14f * escala / Mathf.Max(1e-4f, l2.x), h * 0.14f * escala / Mathf.Max(1e-4f, l2.y), h * 0.14f * escala / Mathf.Max(1e-4f, l2.z));
            fixos.Add(b.transform);
        }

        void Fixo(PrimitiveType tipo, Vector3 pos, Vector3 esc, Color cor)
        {
            var g = ITMPowerups.Peca(tipo, raiz, pos, esc, cor, true);
            g.layer = camada;
            fixos.Add(g.transform);
        }

        Transform FixoT(PrimitiveType tipo, Vector3 pos, Vector3 esc, Color cor)
        {
            Fixo(tipo, pos, esc, cor);
            return fixos[fixos.Count - 1];
        }

        Transform Grupo(string n)
        {
            var g = new GameObject(n).transform; g.SetParent(raiz, false); g.gameObject.layer = camada;
            return g;
        }

        Transform Parte(Transform pai, PrimitiveType tipo, Vector3 pos, Vector3 esc, Color cor)
        {
            var g = ITMPowerups.Peca(tipo, pai, pos, esc, cor, cor.a < 0.99f);
            g.layer = camada;
            return g.transform;
        }

        // ponta da mão direita/esquerda (no mundo): cotovelo + direção do antebraço (o braço em repouso aponta para baixo)
        Vector3 Mao(bool direita)
        {
            Transform b = rig != null ? (direita ? rig.bracoD : rig.bracoE) : null, a = rig != null ? (direita ? rig.antebracoD : rig.antebracoE) : null;
            if (b == null || a == null) return transform.TransformPoint(new Vector3(direita ? h * 0.3f : -h * 0.3f, h * 0.6f, h * 0.2f));
            float comp = Vector3.Distance(b.position, a.position);
            return a.position - a.up * comp * 0.95f;
        }

        Vector3 Cabeca()
        {
            if (rig != null && rig.cabeca != null) return raiz.InverseTransformPoint(rig.cabeca.position) + new Vector3(0, h * 0.08f, 0);
            return new Vector3(0, h * 0.85f, 0);
        }

        Vector3 BocaLocal(out Vector3 dir)
        {
            dir = Vector3.forward;
            if (boca != null)
            {
                Vector3 f = boca.parent != null ? boca.parent.forward : boca.forward;
                dir = raiz.InverseTransformDirection(f).normalized;
                return raiz.InverseTransformPoint(boca.position + f * 0.03f * h);
            }
            if (rig != null && rig.cabeca != null)
            {
                dir = raiz.InverseTransformDirection(rig.cabeca.forward).normalized;
                return raiz.InverseTransformPoint(rig.cabeca.position) + dir * h * 0.12f;
            }
            return new Vector3(0, h * 0.7f, h * 0.15f);
        }

        void Emitir(Vector3 pos, Vector3 vel, float tam, Color cor, float dur, PrimitiveType tipo = PrimitiveType.Sphere)
        {
            Peca p = null;
            foreach (var q in pecas) if (q.vida <= 0f) { p = q; break; }
            if (p == null)
            {
                if (pecas.Count > 60) return;
                var g = ITMPowerups.Peca(tipo, raiz, pos, Vector3.one * tam, cor, true);
                g.layer = camada;
                p = new Peca { t = g.transform, r = g.GetComponent<Renderer>() };
                pecas.Add(p);
            }
            p.t.gameObject.SetActive(true);
            p.t.localPosition = pos; p.vel = vel; p.vida = dur; p.dur = dur; p.tam = tam; p.cor = cor;
        }

        static Vector3 Ao(float r) { return new Vector3(Random.Range(-r, r), Random.Range(-r, r), Random.Range(-r, r)); }

        void Update()
        {
            if (raiz == null) return;
            t += Time.deltaTime;
            // emissões contínuas
            if (Time.time >= prox)
            {
                prox = Time.time + 0.06f;
                switch (id)
                {
                    case 0: Emitir(new Vector3(Random.Range(-h, h) * 0.5f, h * 1.4f, Random.Range(-h, h) * 0.3f), new Vector3(0, -h * 0.6f, 0), h * 0.04f, Random.value < 0.5f ? new Color(0.1f, 0.7f, 0.3f, 1f) : new Color(1f, 0.85f, 0.1f, 1f), 1.6f, PrimitiveType.Cube); break;
                    case 2: Emitir(new Vector3(Random.Range(-0.1f, 0.1f) * h, h * 0.02f, 0), new Vector3(0, -h * 1.4f, 0) + Ao(h * 0.2f), h * 0.08f, Random.value < 0.5f ? new Color(0.3f, 0.8f, 1f, 0.9f) : new Color(1f, 0.6f, 0.1f, 0.9f), 0.35f); break;
                    case 4: if (Random.value < 0.5f) Emitir(new Vector3(0, h * 0.6f, 0) + Ao(h * 0.3f), Ao(h * 1.2f), h * 0.03f, new Color(1f, 0.85f, 0.2f, 1f), 0.4f, PrimitiveType.Cube); break;
                    case 7: Emitir(new Vector3(Random.Range(-h, h) * 0.4f, h * 1.3f, Random.Range(-h, h) * 0.3f), new Vector3(0, -h * 0.4f, 0), h * 0.05f, new Color(1f, 0.55f, 0.05f, 1f), 2f); break;
                    case 8:
                    {
                        float c = t % 4.6f;
                        if (c < 1.8f && Random.value < 0.25f)   // pó dos passos da marcha
                            Emitir(new Vector3(Random.Range(-0.15f, 0.15f) * h, h * 0.03f, Random.Range(-0.1f, 0.1f) * h), new Vector3(0, h * 0.2f, 0) + Ao(h * 0.25f), h * 0.07f, new Color(0.75f, 0.7f, 0.6f, 0.5f), 0.5f);
                        else if (c >= 3.1f && c < 4.3f)          // RUGIDO: ondas azuis a sair da boca
                        {
                            Vector3 d; Vector3 o = BocaLocal(out d);
                            Emitir(o, (d + Vector3.up * 0.6f).normalized * h * 2.2f + Ao(h * 0.3f), h * Random.Range(0.08f, 0.14f), Random.value < 0.5f ? new Color(0.3f, 0.6f, 1f, 0.6f) : new Color(0.6f, 0.95f, 0.6f, 0.6f), 0.5f);
                        }
                        if (c >= 2.8f && Random.value < 0.3f)    // pó das patadas do T-rex
                            Emitir(new Vector3(Random.Range(-0.3f, 0.3f) * h, h * 0.03f, Random.Range(-0.2f, 0.2f) * h), new Vector3(0, h * 0.3f, 0) + Ao(h * 0.4f), h * 0.09f, new Color(0.7f, 0.62f, 0.5f, 0.55f), 0.6f);
                        break;
                    }
                    case 9:
                    {
                        float c = t % 4.4f;
                        if (c < 1.45f)   // brasas à volta do punho a carregar
                        {
                            Vector3 m = raiz.InverseTransformPoint(Mao(true));
                            Emitir(m + Ao(h * 0.12f), new Vector3(0, h * 0.5f, 0) + Ao(h * 0.2f), h * Random.Range(0.025f, 0.05f), Random.value < 0.5f ? new Color(1f, 0.5f, 0.05f, 1f) : new Color(1f, 0.85f, 0.2f, 1f), 0.45f, PrimitiveType.Cube);
                        }
                        if (c >= 1.45f && !aterrou)
                        {   // MURRO NO CHÃO: lava a saltar em coroa
                            aterrou = true;
                            for (int i = 0; i < 26; i++)
                            {
                                float a = i * Mathf.PI * 2f / 26f;
                                Emitir(new Vector3(Mathf.Cos(a) * h * 0.25f, h * 0.05f, h * 0.35f + Mathf.Sin(a) * h * 0.25f), new Vector3(Mathf.Cos(a) * h * 0.9f, h * Random.Range(1.2f, 2.2f), Mathf.Sin(a) * h * 0.9f), h * Random.Range(0.06f, 0.11f), Random.value < 0.5f ? new Color(1f, 0.35f, 0.05f, 1f) : new Color(1f, 0.8f, 0.1f, 1f), 0.8f);
                            }
                        }
                        if (c < 1.45f) aterrou = false;
                        if (c >= 1.8f && c < 3.2f)   // vapor de lava a subir à volta (bíceps)
                            Emitir(new Vector3(Random.Range(-0.4f, 0.4f) * h, h * 0.1f, Random.Range(-0.3f, 0.3f) * h), new Vector3(0, h * 1.2f, 0) + Ao(h * 0.15f), h * 0.08f, Random.value < 0.5f ? new Color(1f, 0.35f, 0.05f, 0.85f) : new Color(1f, 0.8f, 0.1f, 0.85f), 0.6f);
                        else if (c >= 3.2f && Random.value < 0.5f)
                            Emitir(raiz.InverseTransformPoint(Mao(true)) + Ao(h * 0.08f), new Vector3(0, h * 0.6f, 0) + Ao(h * 0.2f), h * 0.04f, new Color(1f, 0.6f, 0.1f, 1f), 0.5f, PrimitiveType.Cube);
                        break;
                    }
                    case 13:
                    {
                        float c = t % 4.2f;
                        if (c < 1.5f && Random.value < 0.4f + 0.4f * c)   // brasas a sair das fendas
                        {
                            float a = Random.value * Mathf.PI * 2f, rr = h * Random.Range(0.3f, 0.65f);
                            Emitir(new Vector3(Mathf.Cos(a) * rr, h * 0.02f, Mathf.Sin(a) * rr), new Vector3(0, h * Random.Range(0.4f, 1f), 0) + Ao(h * 0.1f), h * 0.05f, new Color(1f, 0.45f + Random.value * 0.35f, 0.05f, 1f), 0.6f, PrimitiveType.Cube);
                        }
                        else if (c >= 1.5f && c < 2.3f)   // GÉISER de lava por baixo
                            for (int i = 0; i < 3; i++)
                                Emitir(new Vector3(Random.Range(-0.2f, 0.2f) * h, h * 0.05f, Random.Range(-0.2f, 0.2f) * h), new Vector3(0, h * Random.Range(2.5f, 3.6f), 0) + Ao(h * 0.3f), h * Random.Range(0.1f, 0.16f), Random.value < 0.4f ? new Color(1f, 0.85f, 0.2f, 1f) : new Color(1f, 0.35f + Random.value * 0.2f, 0.05f, 1f), 0.55f);
                        if (c >= 2.3f && !aterrou)
                        {   // aterragem: pedras e lava em anel
                            aterrou = true;
                            for (int i = 0; i < 22; i++)
                            {
                                float a = i * Mathf.PI * 2f / 22f;
                                Emitir(new Vector3(Mathf.Cos(a) * h * 0.3f, h * 0.05f, Mathf.Sin(a) * h * 0.3f), new Vector3(Mathf.Cos(a), 0.5f, Mathf.Sin(a)) * h * 1.7f, h * 0.1f, i % 3 == 0 ? new Color(0.25f, 0.2f, 0.18f, 1f) : new Color(1f, 0.5f, 0.08f, 1f), 0.7f, i % 3 == 0 ? PrimitiveType.Cube : PrimitiveType.Sphere);
                            }
                        }
                        if (c < 2.3f) aterrou = false;
                        if (c >= 2.9f && Random.value < 0.5f)   // fumo cinzento no fim
                            Emitir(new Vector3(Random.Range(-0.4f, 0.4f) * h, h * 0.1f, Random.Range(-0.4f, 0.4f) * h), new Vector3(0, h * 0.5f, 0) + Ao(h * 0.1f), h * 0.14f, new Color(0.45f, 0.42f, 0.4f, 0.45f), 1.2f);
                        break;
                    }
                    case 15:
                    {
                        float c = t % 4.8f;
                        if (c >= 2.5f && !dropou)
                        {   // carimbo: pedacinhos vermelhos
                            dropou = true;
                            Vector3 cb = Cabeca() + new Vector3(0, h * 0.32f, 0);
                            for (int i = 0; i < 16; i++) Emitir(cb, Random.onUnitSphere * h * 1.1f, h * 0.035f, new Color(0.95f, 0.15f, 0.15f, 1f), 0.45f, PrimitiveType.Cube);
                        }
                        if (c < 2.5f) dropou = false;
                        break;
                    }
                    case 16:
                    {
                        float c = t % 4.6f;
                        if (c >= 1.2f && c < 4.0f && Random.value < 0.6f)   // fumo a sair pelas orelhas
                        {
                            Vector3 cb = Cabeca(); float lado = Random.value < 0.5f ? -1f : 1f;
                            Emitir(cb + new Vector3(lado * h * 0.13f, 0, 0), new Vector3(lado * h * 0.5f, h * 0.9f, 0) + Ao(h * 0.1f), h * 0.07f, new Color(0.92f, 0.92f, 0.95f, 0.7f), 0.7f);
                        }
                        if (c >= 1.8f && c < 4.0f)   // FOGO pela boca
                        {
                            Vector3 d; Vector3 o = BocaLocal(out d);
                            for (int i = 0; i < 3; i++)
                                Emitir(o, d * h * 2.6f + Ao(h * 0.25f), h * Random.Range(0.07f, 0.12f), Random.value < 0.4f ? new Color(1f, 0.85f, 0.15f, 0.9f) : (Random.value < 0.5f ? new Color(1f, 0.4f, 0.05f, 0.9f) : new Color(0.9f, 0.1f, 0.05f, 0.9f)), 0.4f);
                        }
                        break;
                    }
                    case 17:
                    {
                        float c = t % 4.8f;
                        bool cheiro = (c >= 1.4f && c < 2.4f) || c >= 3.6f;
                        if (cheiro && Random.value < 0.7f)   // nuvem verde de mau cheiro
                        {
                            Vector3 o = c < 2.4f ? raiz.InverseTransformPoint(Mao(false)) + new Vector3(0, -h * 0.25f, 0) : new Vector3(0, h * 0.6f, 0) + Ao(h * 0.25f);
                            Emitir(o + Ao(h * 0.08f), new Vector3(0, h * 0.35f, 0) + Ao(h * 0.2f), h * Random.Range(0.08f, 0.14f), new Color(0.45f, 0.65f, 0.15f, 0.45f), 1.1f);
                        }
                        break;
                    }
                    case 18: Emitir(new Vector3(Random.Range(-0.2f, 0.2f) * h, h * 0.05f, -h * 0.3f), new Vector3(0, h * 0.3f, -h * 0.8f) + Ao(h * 0.2f), h * 0.12f, new Color(0.75f, 0.72f, 0.68f, 0.5f), 0.9f); break;
                    case 19: if ((t % 6f) > 4.6f || Random.value < 0.15f) Emitir(new Vector3(0, h * 0.7f, h * 0.2f) + Ao(h * 0.1f), new Vector3(0, -h * 0.5f, 0) + Ao(h * 0.3f), h * 0.035f, new Color(0.6f, 0.85f, 1f, 0.9f), 0.5f); break;
                    case 21: Emitir(new Vector3(0, h * 0.5f, 0) + Ao(h * 0.5f), new Vector3(0, h * 0.4f, 0), h * 0.06f, new Color(0.65f, 0.2f, 1f, 0.8f), 1.2f); break;
                    case 24:
                    {
                        float c = t % 4.8f;
                        if (c < 2.0f)   // espuma e brilhos a sair da esponja
                        {
                            Vector3 m = raiz.InverseTransformPoint(Mao(true));
                            Emitir(m + Ao(h * 0.05f), new Vector3(0, h * 0.25f, 0) + Ao(h * 0.15f), h * Random.Range(0.04f, 0.08f), new Color(0.85f, 0.97f, 1f, 0.55f), 1.2f);
                            if (Random.value < 0.4f) Emitir(m + Ao(h * 0.15f), Ao(h * 0.3f), h * 0.035f, new Color(1f, 1f, 0.8f, 1f), 0.35f, PrimitiveType.Cube);
                        }
                        else if (c >= 3.3f && !estourou)
                        {   // POP: a bolha rebenta em muitas bolhinhas
                            estourou = true;
                            Vector3 cb = new Vector3(0, h * 0.85f, 0);
                            for (int i = 0; i < 26; i++)
                            {
                                Vector3 d = Random.onUnitSphere;
                                Emitir(cb + d * h * 0.6f, d * h * 1.6f, h * Random.Range(0.05f, 0.1f), new Color(0.75f, 0.95f, 1f, 0.6f), 0.7f);
                            }
                        }
                        if (c < 3.3f) estourou = false;
                        break;
                    }
                    case 26:
                    {
                        float c = t % 5f;   // v0.9x: SOPRO AZUL refeito (sopra no ar, a varrer, entre 2,4 e 3,9 s)
                        if (c >= 2.4f && c < 3.9f)
                        {
                            Vector3 o = new Vector3(0, h * 0.62f, h * 0.3f), dir = Vector3.forward;
                            if (boca != null)
                            {
                                Vector3 f = boca.parent != null ? boca.parent.forward : boca.forward;
                                o = raiz.InverseTransformPoint(boca.position + f * 0.03f * h);
                                dir = raiz.InverseTransformDirection(f).normalized;
                            }
                            for (int i = 0; i < 3; i++)
                                Emitir(o, dir * h * 2.8f + new Vector3(Random.Range(-0.25f, 0.25f) * h, Random.Range(-0.12f, 0.12f) * h, 0f), h * 0.09f,
                                       Random.value < 0.5f ? new Color(0.25f, 0.6f, 1f, 0.85f) : new Color(0.8f, 0.95f, 1f, 0.85f), 0.45f);
                        }
                        break;
                    }
                    case 27:
                    {
                        float c = t % 4.6f;
                        if (c < 2.2f && Random.value < 0.4f)   // penas castanhas e brancas
                            Emitir(new Vector3(Random.Range(-0.6f, 0.6f) * h, h * (0.8f + c * 0.5f), 0), new Vector3(0, -h * 0.3f, 0) + Ao(h * 0.2f), h * 0.05f, Random.value < 0.5f ? Color.white : new Color(0.45f, 0.28f, 0.12f, 1f), 1.5f, PrimitiveType.Cube);
                        else if (c >= 2.2f && c < 2.65f)       // riscos de velocidade no picado
                            for (int i = 0; i < 2; i++)
                                Emitir(new Vector3(Random.Range(-0.4f, 0.4f) * h, h * (0.5f + 1.6f * (1f - (c - 2.2f) / 0.45f)) + Random.Range(0f, 0.5f) * h, Random.Range(-0.2f, 0.2f) * h), new Vector3(0, h * 3f, 0), h * 0.03f, new Color(1f, 1f, 1f, 0.8f), 0.25f, PrimitiveType.Cube);
                        if (c >= 2.65f && !aterrou)
                        {   // poeira da aterragem
                            aterrou = true;
                            for (int i = 0; i < 20; i++)
                            {
                                float a = i * Mathf.PI * 2f / 20f;
                                Emitir(new Vector3(Mathf.Cos(a) * h * 0.3f, h * 0.05f, Mathf.Sin(a) * h * 0.3f), new Vector3(Mathf.Cos(a), 0.25f, Mathf.Sin(a)) * h * 1.5f, h * 0.12f, new Color(0.75f, 0.68f, 0.55f, 0.6f), 0.7f);
                            }
                        }
                        if (c < 2.65f) aterrou = false;
                        break;
                    }
                    case 28:
                    {
                        float c = t % 4.4f;
                        if (c >= 0.5f && c < 2.6f)
                        {   // óleo a borbulhar e salpicos
                            Emitir(new Vector3(Random.Range(-0.4f, 0.4f) * h, h * 0.03f, Random.Range(-0.4f, 0.4f) * h), new Vector3(0, h * 0.25f, 0), h * Random.Range(0.03f, 0.06f), new Color(1f, 0.85f, 0.3f, 0.7f), 0.4f);
                            if (Random.value < 0.5f) Emitir(new Vector3(Random.Range(-0.3f, 0.3f) * h, h * 0.05f, Random.Range(-0.3f, 0.3f) * h), new Vector3(Random.Range(-0.6f, 0.6f) * h, h * 1.4f, Random.Range(-0.6f, 0.6f) * h), h * 0.025f, new Color(1f, 0.9f, 0.5f, 0.9f), 0.45f);
                        }
                        else if (c >= 2.6f && c < 3.3f && Random.value < 0.8f)   // migalhas a voar no rodopio
                            Emitir(new Vector3(0, h * 0.6f, 0) + Ao(h * 0.3f), Ao(h * 1.6f), h * 0.035f, new Color(0.85f, 0.55f, 0.2f, 1f), 0.6f, PrimitiveType.Cube);
                        else if (c >= 3.3f && Random.value < 0.4f)               // brilhos dourados
                            Emitir(new Vector3(0, h * 0.6f, 0) + Ao(h * 0.5f), new Vector3(0, h * 0.3f, 0), h * 0.04f, new Color(1f, 0.82f, 0.25f, 1f), 0.6f, PrimitiveType.Cube);
                        break;
                    }
                    case 30: case 32:
                    {
                        float c = t % 4.8f;
                        if (c < 3.2f && Random.value < 0.35f)   // notas musicais a subir
                            Emitir(new Vector3(Random.Range(-0.6f, 0.6f) * h, h * 0.9f, Random.Range(-0.2f, 0.2f) * h), new Vector3(Random.Range(-0.1f, 0.1f) * h, h * 0.45f, 0), h * 0.06f, Random.value < 0.5f ? new Color(0.2f, 0.95f, 0.9f, 1f) : new Color(1f, 0.35f, 0.75f, 1f), 1.4f, PrimitiveType.Cube);
                        if (c >= 3.4f && !dropou)
                        {   // DROP: confettis
                            dropou = true;
                            for (int i = 0; i < 40; i++)
                                Emitir(new Vector3(Random.Range(-0.8f, 0.8f) * h, h * 1.9f, Random.Range(-0.5f, 0.5f) * h), new Vector3(Random.Range(-0.5f, 0.5f) * h, -h * Random.Range(0.3f, 0.7f), 0), h * 0.04f, Color.HSVToRGB(Random.value, 0.7f, 1f), 1.6f, PrimitiveType.Cube);
                        }
                        if (c < 3.4f) dropou = false;
                        break;
                    }
                    case 31: case 33:   // fumo dos pneus a acelerar (enquanto "conduz")
                        if (t % 4f < 2.2f) Emitir(new Vector3(Random.Range(-0.25f, 0.25f) * h, h * 0.05f, -h * 0.35f), new Vector3(0, h * 0.35f, -h * 1.1f) + Ao(h * 0.2f), h * 0.12f, new Color(0.8f, 0.8f, 0.82f, 0.55f), 0.8f);
                        else if (Random.value < 0.4f) Emitir(new Vector3(0, h * 1.3f, 0) + Ao(h * 0.4f), new Vector3(0, -h * 0.4f, 0) + Ao(h * 0.3f), h * 0.04f, Random.value < 0.5f ? new Color(1f, 0.85f, 0.2f, 1f) : new Color(0.9f, 0.15f, 0.2f, 1f), 1.2f, PrimitiveType.Cube);
                        break;
                    case 29:   // v0.9x: corações cor-de-rosa a voar quando ela manda o beijinho (4,2 a 4,8 s)
                    {
                        float c29 = t % 5.6f;
                        if (c29 >= 4.2f && c29 < 4.8f) Emitir(new Vector3(h * 0.15f, h * 0.75f, h * 0.25f) + Ao(h * 0.05f), new Vector3(Random.Range(-0.2f, 0.2f) * h, h * 0.35f, h * 1.1f), h * 0.06f, new Color(1f, 0.35f, 0.6f, 1f), 0.9f, PrimitiveType.Cube);
                        else if (Random.value < 0.15f) Emitir(new Vector3(0, h * 0.9f, 0) + Ao(h * 0.4f), Ao(h * 0.3f), h * 0.03f, new Color(1f, 0.55f, 0.8f, 1f), 0.8f, PrimitiveType.Cube);
                        break;
                    }
                    case 5:   // v0.9x RUGIDO: pó a cada passo e "ondas" do rugido a sair da boca
                    {
                        float c5 = t % 4.6f;
                        if (c5 < 2.4f && Mathf.Repeat(c5, 0.6f) < 0.12f)
                            for (int i = 0; i < 3; i++) Emitir(new Vector3(Random.Range(-0.3f, 0.3f) * h, h * 0.03f, Random.Range(-0.2f, 0.25f) * h), new Vector3(Random.Range(-0.6f, 0.6f) * h, h * 0.25f, Random.Range(-0.6f, 0.6f) * h), h * 0.07f, new Color(0.62f, 0.5f, 0.38f, 0.7f), 0.6f);
                        if (c5 >= 3.0f && c5 < 4.2f)
                        {
                            Vector3 d; Vector3 o = BocaLocal(out d);
                            Emitir(o, (d + Vector3.up * 0.8f).normalized * h * 1.6f + Ao(h * 0.15f), h * 0.07f, new Color(1f, 1f, 1f, 0.55f), 0.5f, PrimitiveType.Cube);
                        }
                        break;
                    }
                    case 12:   // v0.9x FIT CHECK: pó a sair dos ombros quando os sacode
                    {
                        float c12 = t % 5.2f;
                        if (c12 >= 1.2f && c12 < 2.4f) Emitir(new Vector3((c12 < 1.8f ? -0.22f : 0.22f) * h, h * 0.78f, h * 0.05f) + Ao(h * 0.04f), Ao(h * 0.35f) + Vector3.up * h * 0.2f, h * 0.035f, new Color(0.85f, 0.82f, 0.75f, 0.7f), 0.5f);
                        break;
                    }
                    case 6:   // v0.9x: tiros de plasma dos braços (0,8 a 2,4 s)
                    {
                        float c6 = t % 5f;
                        if (c6 >= 0.8f && c6 < 2.4f && Mathf.Repeat(c6 - 0.8f, 0.2f) < 0.07f)
                        {
                            bool esq = Mathf.Repeat(Mathf.Floor((c6 - 0.8f) * 5f), 2f) < 1f;
                            Emitir(raiz.InverseTransformPoint(Mao(!esq)), Vector3.forward * h * 4f, h * 0.08f, new Color(1f, 0.35f, 0.7f, 0.95f), 0.4f);
                        }
                        break;
                    }
                }
            }
            if (id >= ITMEmote.PrimeiroRK) AtualizarRK();
            // peças a mexer
            foreach (var p in pecas)
            {
                if (p.vida <= 0f) continue;
                p.vida -= Time.deltaTime;
                if (p.vida <= 0f) { p.t.gameObject.SetActive(false); continue; }
                p.t.localPosition += p.vel * Time.deltaTime;
                float k = p.vida / p.dur;
                p.t.localScale = Vector3.one * p.tam * (0.4f + 0.6f * k);
                var c = p.cor; c.a *= Mathf.Clamp01(k * 2f);
                ITMPowerups.CorTransp(p.r, c);
            }
            // peças fixas animadas
            if (id == 17)
            {
                // v0.9u: quando ele as enxota, as moscas afastam-se e aceleram; depois voltam
                float c = t % 4.8f, enx = c >= 2.4f && c < 3.6f ? Mathf.Sin((c - 2.4f) / 1.2f * Mathf.PI) : 0f;
                for (int i = 0; i < fixos.Count; i++)
                {
                    float a = t * (6f + 6f * enx) + i * 0.785f, rr = h * (0.4f + 0.45f * enx + 0.05f * (i % 3));
                    fixos[i].localPosition = new Vector3(Mathf.Cos(a) * rr, h * (0.9f + 0.15f * Mathf.Sin(t * 9f + i) + 0.2f * enx * Mathf.Sin(i * 2.1f)), Mathf.Sin(a) * rr);
                }
            }
            if (id == 6)   // v0.9x: o laser só aparece na fase da varredura (2,4 a 4,2 s), a piscar
            {
                float c6 = t % 5f; bool lig = c6 >= 2.4f && c6 < 4.2f;
                foreach (var f in fixos) f.gameObject.SetActive(lig && Mathf.Repeat(t, 0.6f) < 0.45f);
            }
            if (haltE != null)   // halteres do Santos Gym (só nas roscas)
            {
                float c19 = t % 6f; bool ver = c19 >= 2.9f && c19 < 4.6f;
                haltE.gameObject.SetActive(ver); haltD.gameObject.SetActive(ver);
                if (ver)
                {
                    haltE.position = Mao(false); haltD.position = Mao(true);
                    if (rig != null && rig.antebracoE != null) haltE.rotation = rig.antebracoE.rotation;
                    if (rig != null && rig.antebracoD != null) haltD.rotation = rig.antebracoD.rotation;
                }
            }
            if ((id == 31 || id == 33) && volante != null)
            {
                float c = t % 4f;
                volante.gameObject.SetActive(c < 2.2f); bandeira.gameObject.SetActive(c >= 2.6f);
                volante.localRotation = Quaternion.Euler(-25f, 0, -40f * Mathf.Sin(c * 5.5f));
                bandeira.localRotation = Quaternion.Euler(0, 25f * Mathf.Sin((c - 2.6f) * 12f), 0);
            }
            if (adereco != null)   // adereço na mão direita
            {
                float c16 = t % 4.6f;
                bool ver = id == 16 ? c16 < 1.3f : id == 24 ? (t % 4.8f) < 2.0f : id == 8 ? (t % 4.6f) < 2.8f
                         : id == 9 ? (t % 4.4f) < 1.55f : id == 15 ? (t % 4.8f) < 3.6f : true;
                adereco.gameObject.SetActive(ver);
                if (ver)
                {
                    adereco.position = Mao(!aderecoEsq);
                    var ante = rig != null ? (aderecoEsq ? rig.antebracoE : rig.antebracoD) : null;
                    if (ante != null) adereco.rotation = ante.rotation;
                    if (id == 9) adereco.localScale = Vector3.one * (0.4f + 0.9f * Mathf.SmoothStep(0, 1, Mathf.Min(1f, (t % 4.4f) / 1.3f))) * (1f + 0.08f * Mathf.Sin(t * 25f));
                    if (id == 16) { adereco.localScale = Vector3.one * (c16 > 0.4f ? Mathf.Lerp(1f, 0.55f, (c16 - 0.4f) / 0.8f) : 1f); }   // vai encolhendo às dentadas
                }
            }
            if (adereco2 != null)   // caneta da MJC na mão direita
            {
                bool ver = (t % 4.8f) < 3.6f;
                adereco2.gameObject.SetActive(ver);
                if (ver) { adereco2.position = Mao(true); if (rig != null && rig.antebracoD != null) adereco2.rotation = rig.antebracoD.rotation; }
            }
            if (carimbo != null)   // carimbo vermelho "FALTA" por cima da cabeça
            {
                float c = t % 4.8f;
                bool ver = c >= 2.5f && c < 3.7f;
                carimbo.gameObject.SetActive(ver);
                if (ver)
                {
                    float u = (c - 2.5f) / 1.2f;
                    float pop = u < 0.15f ? Mathf.Lerp(1.6f, 1f, u / 0.15f) : u > 0.85f ? Mathf.Lerp(1f, 0.01f, (u - 0.85f) / 0.15f) : 1f;
                    carimbo.localPosition = Cabeca() + new Vector3(0, h * 0.32f, 0);
                    carimbo.localScale = Vector3.one * pop;
                    carimbo.localRotation = Quaternion.Euler(0, 0, -12f);
                }
            }
            if (fendas != null)   // fendas de lava (Erupção): aparecem enquanto o chão treme e brilham até à aterragem
            {
                float c = t % 4.2f;
                bool ver = c < 3.2f;
                fendas.gameObject.SetActive(ver);
                if (ver) fendas.localScale = Vector3.one * Mathf.Max(0.05f, (c < 1f ? Mathf.SmoothStep(0.2f, 1f, c) : 1f) * (c > 2.9f ? (3.2f - c) / 0.3f : 1f));
            }
            if (bolha != null)
            {
                float c = t % 4.8f;
                bool ver = c >= 2.0f && c < 3.3f;
                bolha.gameObject.SetActive(ver);
                if (ver)
                {
                    float u = Mathf.Clamp01((c - 2.0f) / 0.35f);
                    float r = h * 0.75f * Mathf.SmoothStep(0, 1, u) * (1f + 0.04f * Mathf.Sin(t * 9f));
                    float sobe = h * 0.35f * Mathf.SmoothStep(0, 1, (c - 2.0f) / 1.3f);
                    bolha.localPosition = new Vector3(0, h * 0.75f + sobe, 0);
                    bolha.localScale = new Vector3(r * 2f, r * 2.1f, r * 2f);
                }
            }
            if (estrela != null)
            {
                float c = t % 4.8f;
                bool ver = c >= 3.75f;
                estrela.gameObject.SetActive(ver);
                if (ver)
                {
                    float u = (c - 3.75f) / 1.05f;
                    estrela.localPosition = Cabeca() + new Vector3(h * 0.2f, -h * 0.02f, h * 0.18f);
                    estrela.localScale = Vector3.one * (Mathf.Sin(Mathf.Min(1f, u * 2.5f) * Mathf.PI * 0.5f) * (1f + 0.15f * Mathf.Sin(t * 20f)));
                    estrela.localRotation = Quaternion.Euler(0, 0, t * 200f);
                }
            }
            if (onda != null)
            {
                float c = t % ondaCiclo;
                bool ver = c >= ondaIni && c < ondaIni + ondaDur;
                onda.gameObject.SetActive(ver);
                if (ver)
                {
                    float u = (c - ondaIni) / ondaDur;
                    float r = h * (0.4f + ondaRaio * u);
                    onda.localPosition = new Vector3(0, h * 0.02f, id == 9 ? h * 0.35f : 0f);
                    onda.localScale = new Vector3(r, 1f, r);
                    var oc = ondaCor; oc.a *= 1f - u;
                    foreach (var ren in onda.GetComponentsInChildren<Renderer>()) ITMPowerups.CorTransp(ren, oc);
                }
            }
            if (frigideira != null)
            {
                float c = t % 4.4f;
                bool ver = c < 3.45f;
                frigideira.gameObject.SetActive(ver);
                float s = c > 3.2f ? Mathf.Clamp01((3.45f - c) / 0.25f) : Mathf.Clamp01(c / 0.25f);
                frigideira.localScale = Vector3.one * Mathf.Max(0.01f, s);
                frigideira.localPosition = new Vector3(0, 0, 0);
            }
            if (barras.Count > 0)   // equalizador ao ritmo (6 batidas por segundo... ~ 115 bpm a dobrar)
            {
                float c = t % 4.8f;
                bool drop = c >= 3.2f && c < 3.8f;
                for (int i = 0; i < barras.Count; i++)
                {
                    float v = 0.25f + 0.75f * Mathf.Abs(Mathf.Sin(t * 6f + i * 0.7f) * Mathf.Sin(t * 2.3f + i * 1.9f));
                    if (drop) v = 1.3f;
                    float alt = h * (0.2f + 1.1f * v);
                    var bl = barras[i];
                    bl.localScale = new Vector3(h * 0.09f, alt, h * 0.02f);
                    bl.localPosition = new Vector3(bl.localPosition.x, alt * 0.5f, bl.localPosition.z);
                }
            }
            if (id == 20 && fixos.Count > 0) fixos[0].Rotate(0, 0, 360f * Time.deltaTime, Space.Self);
            if (id == 14) foreach (var f in fixos) f.gameObject.SetActive(Mathf.Repeat(t * 1.6f, 1f) < 0.5f);
        }
    }
}
