using System.Collections.Generic;
using ITMPersonagens;
using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // v0.9l FASE DE TESTE · BARRA DE PROGRESSO no topo dos mapas de ponto A a ponto B (como no Angry Birds Go):
    // uma linha da partida até à bandeira de xadrez, com o retrato de cada piloto no sítio onde vai.
    // Só a cara de cada piloto (sem fundo); o jogador fica por cima e maior.
    public class ITMBarraProgresso : MonoBehaviour
    {
        const float Largura = 800f, Y = 40f, CX = 900f;   // v0.9m: mais curta e mais acima (não tapa o item nem o tempo)
        class Marca { public RectTransform rt; public Image foto, aro; public ArcadeKart kart; public int id = -2; public float x = -1f; }
        readonly Dictionary<ArcadeKart, Marca> marcas = new Dictionary<ArcadeKart, Marca>();
        readonly List<KeyValuePair<ArcadeKart, float>> prog = new List<KeyValuePair<ArcadeKart, float>>();
        RectTransform palco, cheio;

        public static void Criar()
        {
            if (FindFirstObjectByType<ITMBarraProgresso>() != null) return;
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Barra Progresso", 6, out cv);
            var b = cv.gameObject.AddComponent<ITMBarraProgresso>();
            b.palco = palco;
            b.Montar();
        }

        void Montar()
        {
            var fundo = ITMUI.Img(palco, "Fundo", "Sprites/pilula", new Color(0.071f, 0.078f, 0.165f, 0.8f));
            ITMUI.PosC(fundo.rectTransform, CX, Y, Largura + 40, 22);
            var trilho = ITMUI.Img(palco, "Trilho", "Sprites/pilula", new Color(1f, 1f, 1f, 0.25f));
            ITMUI.PosC(trilho.rectTransform, CX, Y, Largura, 10);
            var c = ITMUI.Img(palco, "Feito", "Sprites/pilula", ITMUI.Amarelo);
            cheio = c.rectTransform;
            ITMUI.PosC(cheio, CX - Largura / 2f, Y, 1, 10);
            // bandeira de xadrez na meta
            var meta = ITMUI.Novo(palco, "Meta"); ITMUI.PosC(meta, CX + Largura / 2f + 26, Y - 4, 40, 30);
            for (int i = 0; i < 4; i++)
                for (int j = 0; j < 3; j++)
                {
                    var q = ITMUI.Img(meta, "Q", null, (i + j) % 2 == 0 ? Color.white : new Color(0.1f, 0.1f, 0.12f));
                    ITMUI.Local(q.rectTransform, -15 + i * 10, -10 + j * 10, 10, 10);
                }
            var haste = ITMUI.Img(palco, "Haste", null, Color.white); ITMUI.PosC(haste.rectTransform, CX + Largura / 2f + 5, Y + 4, 3, 46);
        }

        // v0.9m: só a cara do piloto (retrato sem fundo), maior; o jogador ainda maior
        Marca NovaMarca(ArcadeKart k, bool jogador)
        {
            var m = new Marca { kart = k };
            m.rt = ITMUI.Novo(palco, jogador ? "Jogador" : "Bot");
            float t = jogador ? 96f : 72f;
            m.foto = ITMUI.Img(m.rt, "Cara", null, Color.white);
            ITMUI.Local(m.foto.rectTransform, 0, jogador ? 4 : 0, t, t);
            m.foto.preserveAspect = true;
            ITMUI.Sombra(m.foto, new Color(0, 0, 0, 0.45f), 3f);
            return m;
        }

        void Update()
        {
            var pista = ITMPista.Atual;
            if (pista == null) return;
            pista.Progressos(prog);
            var kj = pista.KartJogador;
            float fj = 0f;
            foreach (var kv in prog)
            {
                Marca m;
                if (!marcas.TryGetValue(kv.Key, out m)) { m = NovaMarca(kv.Key, kv.Key == kj); marcas[kv.Key] = m; }
                if (m.id == -2 || (m.id < 0 && Time.frameCount % 30 == 0))
                {
                    int id = ITMPista.PilotoDe(kv.Key);
                    if (id >= 0) { m.id = id; m.foto.sprite = ITMUI.Spr("Caras/" + id.ToString("00") + "_" + ITMElenco.Ficheiros[id]); }
                    else m.id = -1;
                }
                float alvo = CX - Largura / 2f + Largura * kv.Value;
                m.x = m.x < 0f ? alvo : Mathf.Lerp(m.x, alvo, Time.deltaTime * 6f);
                ITMUI.PosC(m.rt, m.x, Y, 1, 1);
                if (kv.Key == kj) fj = kv.Value;
            }
            // o jogador por cima dos outros
            if (kj != null && marcas.ContainsKey(kj)) marcas[kj].rt.SetAsLastSibling();
            float wf = Mathf.Max(1f, Largura * fj);
            ITMUI.PosC(cheio, CX - Largura / 2f + wf / 2f, Y, wf, 10);
        }
    }
}
