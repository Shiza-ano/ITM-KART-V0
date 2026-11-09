using System.Collections.Generic;
using ITMPersonagens;
using KartGame.KartSystems;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // v0.9l FASE DE TESTE · BARRA DE PROGRESSO no topo dos mapas de ponto A a ponto B (como no Angry Birds Go):
    // uma linha da partida até à bandeira de xadrez, com o retrato de cada piloto no sítio onde vai.
    // O jogador fica por cima, maior e com aro amarelo.
    public class ITMBarraProgresso : MonoBehaviour
    {
        const float Largura = 1000f, Y = 62f;
        class Marca { public RectTransform rt; public Image foto, aro; public ArcadeKart kart; public int id = -2; public float x = -1f; }
        readonly Dictionary<ArcadeKart, Marca> marcas = new Dictionary<ArcadeKart, Marca>();
        readonly List<KeyValuePair<ArcadeKart, float>> prog = new List<KeyValuePair<ArcadeKart, float>>();
        RectTransform palco, cheio;

        public static void Criar()
        {
            if (FindObjectOfType<ITMBarraProgresso>() != null) return;
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Barra Progresso", 6, out cv);
            var b = cv.gameObject.AddComponent<ITMBarraProgresso>();
            b.palco = palco;
            b.Montar();
        }

        void Montar()
        {
            var fundo = ITMUI.Img(palco, "Fundo", "Sprites/pilula", new Color(0.07f, 0.09f, 0.29f, 0.8f));
            ITMUI.PosC(fundo.rectTransform, 960, Y, Largura + 40, 22);
            var trilho = ITMUI.Img(palco, "Trilho", "Sprites/pilula", new Color(1f, 1f, 1f, 0.25f));
            ITMUI.PosC(trilho.rectTransform, 960, Y, Largura, 10);
            var c = ITMUI.Img(palco, "Feito", "Sprites/pilula", ITMUI.Amarelo);
            cheio = c.rectTransform;
            ITMUI.PosC(cheio, 960 - Largura / 2f, Y, 1, 10);
            // bandeira de xadrez na meta
            var meta = ITMUI.Novo(palco, "Meta"); ITMUI.PosC(meta, 960 + Largura / 2f + 26, Y - 4, 40, 30);
            for (int i = 0; i < 4; i++)
                for (int j = 0; j < 3; j++)
                {
                    var q = ITMUI.Img(meta, "Q", null, (i + j) % 2 == 0 ? Color.white : new Color(0.1f, 0.1f, 0.12f));
                    ITMUI.Local(q.rectTransform, -15 + i * 10, -10 + j * 10, 10, 10);
                }
            var haste = ITMUI.Img(palco, "Haste", null, Color.white); ITMUI.PosC(haste.rectTransform, 960 + Largura / 2f + 5, Y + 4, 3, 46);
        }

        Marca NovaMarca(ArcadeKart k, bool jogador)
        {
            var m = new Marca { kart = k };
            m.rt = ITMUI.Novo(palco, jogador ? "Jogador" : "Bot");
            float t = jogador ? 58f : 44f;
            m.aro = ITMUI.Img(m.rt, "Aro", "Sprites/circulo", jogador ? ITMUI.Amarelo : new Color(0.07f, 0.09f, 0.29f));
            ITMUI.Local(m.aro.rectTransform, 0, 0, t, t);
            m.foto = ITMUI.Img(m.rt, "Foto", "Sprites/circulo", Color.white);
            ITMUI.Local(m.foto.rectTransform, 0, 0, t - 8, t - 8);
            m.foto.preserveAspect = true;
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
                    if (id >= 0) { m.id = id; m.foto.sprite = ITMUI.Spr("Retratos/" + id.ToString("00") + "_" + ITMElenco.Ficheiros[id]); }
                    else m.id = -1;
                }
                float alvo = 960 - Largura / 2f + Largura * kv.Value;
                m.x = m.x < 0f ? alvo : Mathf.Lerp(m.x, alvo, Time.deltaTime * 6f);
                ITMUI.PosC(m.rt, m.x, Y, 1, 1);
                if (kv.Key == kj) fj = kv.Value;
            }
            // o jogador por cima dos outros
            if (kj != null && marcas.ContainsKey(kj)) marcas[kj].rt.SetAsLastSibling();
            float wf = Mathf.Max(1f, Largura * fj);
            ITMUI.PosC(cheio, 960 - Largura / 2f + wf / 2f, Y, wf, 10);
        }
    }
}
