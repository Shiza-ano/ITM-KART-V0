using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace ITMJogo
{
    // V2.2 ONLINE — fim da corrida: (1) quando cortas a meta, painel "À ESPERA DOS OUTROS" com quem já acabou e o tempo
    // que falta (30 s depois do 1.º); (2) RESULTADOS com lugar, tempo, melhor volta, pontos da sala, destaques e a
    // votação REVANCHE / VOLTAR À SALA (20 s; empate = revanche).
    public class ITMOnlineFim : MonoBehaviour
    {
        public ITMPista pista;
        Canvas cvEspera, cvRes;
        RectTransform palcoEspera, palcoRes;
        Text tEspera, tVotos;
        float primeiroVisto = -1f, atualizarT;
        bool recompensado, votei;
        Button bRev, bSala;

        void Start() { ITMOnline.Resultados += MostrarResultados; ITMOnline.Mudou += QuandoMuda; }
        void OnDestroy() { ITMOnline.Resultados -= MostrarResultados; ITMOnline.Mudou -= QuandoMuda; }

        void QuandoMuda() { atualizarT = 0f; }

        void Update()
        {
            if (!ITMOnline.EmCorrida) return;
            if (primeiroVisto < 0f) foreach (var j in ITMOnline.Jogadores) if (j.terminou) { primeiroVisto = Time.time; break; }
            var e = ITMOnline.Eu;
            if (e != null && e.terminou && cvEspera == null && cvRes == null) CriarEspera();
            if (Time.time >= atualizarT)
            {
                atualizarT = Time.time + 0.25f;
                if (tEspera != null && cvRes == null) tEspera.text = TextoEspera();
                if (tVotos != null) tVotos.text = TextoVotos();
            }
        }

        // ------------------------------------------------------------ À ESPERA DOS OUTROS
        void CriarEspera()
        {
            palcoEspera = ITMUI.NovoCanvas("UI Online Espera", 45, out cvEspera);
            var p = ITMUI.Img(palcoEspera, "Painel", "Sprites/painel", new Color(0.071f, 0.078f, 0.165f, 0.88f));
            ITMUI.PosC(p.rectTransform, 1640, 470, 500, 520); ITMUI.Contorno(p, ITMUI.Hex("B040FF"), 4f);
            var t = ITMUI.Txt(p.transform, "T", "À ESPERA DOS OUTROS", 34, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.Local(t.rectTransform, 0, 220, 460, 50); ITMUI.Contorno(t, ITMUI.AzulEscuro, 3f);
            tEspera = ITMUI.Txt(p.transform, "Lista", "", 28, Color.white, TextAnchor.UpperLeft);
            ITMUI.Local(tEspera.rectTransform, 0, -30, 440, 420); tEspera.supportRichText = true;
        }

        string TextoEspera()
        {
            var l = Ordem(false);
            var sb = new System.Text.StringBuilder();
            int i = 1;
            foreach (var j in l)
            {
                string tempo = j.terminou ? ITMProgresso.Tempo(j.tempo) : "<color=#9fb0ff>a correr...</color>";
                string eu = j.lugar == ITMOnline.MeuLugar ? "<color=#FFD23F>" : "<color=#FFFFFF>";
                sb.Append(eu).Append(i++).Append(".º ").Append(j.nome).Append("</color>  ").Append(tempo).Append('\n');
            }
            if (primeiroVisto > 0f)
            {
                int falta = Mathf.Max(0, Mathf.CeilToInt(ITMOnline.TempoDepoisDoPrimeiro - (Time.time - primeiroVisto)));
                sb.Append("\n<size=24>a corrida acaba daqui a <color=#FFD23F>").Append(falta).Append(" s</color></size>");
            }
            return sb.ToString();
        }

        // quem acabou primeiro (pelo tempo), depois os que ainda correm (pela posição na pista)
        List<ITMJogadorOnline> Ordem(bool finais)
        {
            var l = new List<ITMJogadorOnline>(ITMOnline.Jogadores);
            if (finais) l.Sort((a, b) => a.lugarFinal.CompareTo(b.lugarFinal));
            else l.Sort((a, b) =>
            {
                if (a.terminou != b.terminou) return a.terminou ? -1 : 1;
                if (a.terminou) return a.tempo.CompareTo(b.tempo);
                return ITMOnlineCorrida.ProgressoDe(b.lugar).CompareTo(ITMOnlineCorrida.ProgressoDe(a.lugar));
            });
            return l;
        }

        // ------------------------------------------------------------ RESULTADOS
        void MostrarResultados()
        {
            if (cvEspera != null) { Destroy(cvEspera.gameObject); cvEspera = null; }
            if (cvRes != null) Destroy(cvRes.gameObject);
            votei = false;
            Cursor.lockState = CursorLockMode.None; Cursor.visible = true;
            foreach (var c in FindObjectsByType<Canvas>(FindObjectsSortMode.None))
                if (c.isRootCanvas && c.gameObject.name != "ITM Avisos" && c.gameObject.name != "UI Online") c.enabled = false;
            var e = ITMOnline.Eu;
            if (e != null && e.terminou == false && pista != null && pista.KartJogador != null) pista.KartJogador.SetCanMove(false);

            palcoRes = ITMUI.NovoCanvas("UI Online Resultados", 55, out cvRes);
            var escuro = ITMUI.Img(cvRes.transform, "Escuro", null, new Color(0.03f, 0.04f, 0.15f, 0.72f));
            ITMUI.Encher(escuro.rectTransform); escuro.rectTransform.SetAsFirstSibling();
            var tit = ITMUI.Txt(palcoRes, "Titulo", "RESULTADOS", 84, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(tit.rectTransform, 960, 90, 1200, 110); ITMUI.Contorno(tit, ITMUI.AzulEscuro, 5f);
            var m = ITMMapas.Lista[Mathf.Clamp(ITMOnline.RegrasCorrida.mapa, 0, ITMMapas.Lista.Length - 1)];
            var sub = ITMUI.Txt(palcoRes, "Sub", m.nome + "  ·  " + (ITMOnline.RegrasCorrida.tudoLiberado ? "TUDO LIBERADO" : "O MEU JOGO") + (ITMOnline.RegrasCorrida.igualar ? " · VELOCIDADE IGUAL" : ""), 28, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(sub.rectTransform, 960, 160, 1400, 40); ITMUI.Contorno(sub, ITMUI.AzulEscuro, 3f);

            // cabeçalho
            string[] cab = { "", "PILOTO", "TEMPO", "MELHOR VOLTA", "ACERTOS", "PONTOS", "TOTAL" };
            float[] xs = { 330, 600, 930, 1130, 1310, 1450, 1590 };
            for (int c = 0; c < cab.Length; c++)
            {
                var h = ITMUI.Txt(palcoRes, "Cab" + c, cab[c], 24, new Color(0.75f, 0.8f, 1f), c == 1 ? TextAnchor.MiddleLeft : TextAnchor.MiddleCenter);
                ITMUI.PosC(h.rectTransform, c == 1 ? xs[c] + 60 : xs[c], 214, c == 1 ? 360 : 200, 34);
            }
            var lista = Ordem(true);
            int lugarMeu = 0, acabaram = 0;
            for (int i = 0; i < lista.Count; i++)
            {
                var j = lista[i];
                if (j.terminou) acabaram++;
                if (j.lugar == ITMOnline.MeuLugar) lugarMeu = j.lugarFinal;
                float y = 270 + i * 104;
                bool meu = j.lugar == ITMOnline.MeuLugar;
                var fila = ITMUI.Img(palcoRes, "Fila" + i, "Sprites/painel", meu ? new Color(1f, 0.82f, 0.25f, 0.28f) : new Color(1f, 1f, 1f, 0.08f));
                ITMUI.PosC(fila.rectTransform, 960, y, 1480, 92);
                var lg = ITMUI.Txt(palcoRes, "Lugar" + i, j.lugarFinal + ".º", 56, i == 0 ? ITMUI.Amarelo : Color.white, TextAnchor.MiddleCenter);
                ITMUI.PosC(lg.rectTransform, xs[0], y, 140, 80); ITMUI.Contorno(lg, ITMUI.AzulEscuro, 4f);
                var cara = ITMUI.Img(palcoRes, "Cara" + i, "Caras/" + j.piloto.ToString("00") + "_" + ITMPersonagens.ITMElenco.Ficheiros[Mathf.Clamp(j.piloto, 0, ITMPersonagens.ITMElenco.Ficheiros.Length - 1)], Color.white);
                cara.preserveAspect = true; ITMUI.PosC(cara.rectTransform, 450, y, 80, 80);
                var nm = ITMUI.Txt(palcoRes, "Nome" + i, j.nome + (string.IsNullOrEmpty(j.titulo) ? "" : "\n<size=20><color=#C9B8FF>" + j.titulo + "</color></size>"), 32, Color.white, TextAnchor.MiddleLeft);
                ITMUI.PosC(nm.rectTransform, 680, y, 380, 86); ITMUI.Contorno(nm, ITMUI.AzulEscuro, 3f);
                Celula(xs[2], y, j.terminou ? ITMProgresso.Tempo(j.tempo) : "NÃO ACABOU", j.terminou ? Color.white : new Color(1f, 0.5f, 0.5f));
                Celula(xs[3], y, j.melhorVolta > 0f ? ITMProgresso.Tempo(j.melhorVolta) : "-", Color.white);
                Celula(xs[4], y, j.acertos.ToString(), Color.white);
                int pts = j.terminou ? ITMOnline.PontosLugar[Mathf.Clamp(j.lugarFinal - 1, 0, ITMOnline.PontosLugar.Length - 1)] : 1;
                Celula(xs[5], y, "+" + pts, ITMUI.Hex("7CFF8A"));
                Celula(xs[6], y, j.pontos + (j.vitorias > 0 ? "  <size=22>(" + j.vitorias + " V)</size>" : ""), ITMUI.Amarelo);
            }

            // destaques
            var dest = Destaques(lista);
            var td = ITMUI.Txt(palcoRes, "Destaques", dest, 28, Color.white, TextAnchor.MiddleCenter);
            ITMUI.PosC(td.rectTransform, 960, 830, 1600, 60); ITMUI.Contorno(td, ITMUI.AzulEscuro, 3f);

            // votação
            bRev = ITMUI.Botao(palcoRes, "Revanche", "Sprites/botao", ITMUI.Laranja, "REVANCHE", 40, ITMUI.AzulEscuro, () => Votar(0));
            ITMUI.PosC((RectTransform)bRev.transform, 700, 925, 400, 96);
            bSala = ITMUI.Botao(palcoRes, "Sala", "Sprites/botao", ITMUI.Hex("3cc43a"), "VOLTAR À SALA", 36, Color.white, () => Votar(1));
            ITMUI.PosC((RectTransform)bSala.transform, 1140, 925, 420, 96);
            var bs = ITMUI.Botao(palcoRes, "SairSala", "Sprites/painel", ITMUI.Vermelho, "SAIR DA SALA", 26, Color.white, () => ITMOnline.Sair());
            ITMUI.PosC((RectTransform)bs.transform, 1700, 1010, 300, 64);
            tVotos = ITMUI.Txt(palcoRes, "Votos", "", 28, ITMUI.Amarelo, TextAnchor.MiddleCenter);
            ITMUI.PosC(tVotos.rectTransform, 920, 1010, 1000, 44); ITMUI.Contorno(tVotos, ITMUI.AzulEscuro, 3f);

            // recompensas e missão (só para mim)
            if (!recompensado)
            {
                recompensado = true;
                string premioMissao = e != null && e.terminou ? ITMMissaoOnline.Corrida(lugarMeu, acabaram, false) : null;   // a missão conta as corridas que TU acabaste
                if (premioMissao != null)
                {
                    // V2.2b: o prémio aparece aqui, entre a tabela e os destaques (o aviso do topo tapava o título)
                    var pm = ITMUI.Img(palcoRes, "Missao", "Sprites/pilula", ITMUI.Hex("5A1E9E"));
                    ITMUI.PosC(pm.rectTransform, 960, 772, 1300, 46); ITMUI.Contorno(pm, ITMUI.Hex("B040FF"), 3f);
                    var tpm = ITMUI.Txt(pm.transform, "T", premioMissao, 24, Color.white, TextAnchor.MiddleCenter); ITMUI.Encher(tpm.rectTransform);
                    tpm.rectTransform.offsetMin = new Vector2(24, 2); tpm.rectTransform.offsetMax = new Vector2(-24, -2); ITMUI.UmaLinha(tpm, 24, 14);
                    ITMSons.Fanfarra();
                }
                if (!ITMOnline.RegrasCorrida.tudoLiberado && acabaram >= 2 && e != null && e.terminou)
                {
                    int[] premio = { 300, 200, 150, 100, 100 };
                    int moedas = premio[Mathf.Clamp(lugarMeu - 1, 0, premio.Length - 1)];
                    ITMLoja.Ganhar(moedas);
                    ITMAvisos.Mostrar("+" + moedas + " MOEDAS", "corrida online no modo O MEU JOGO", ITMUI.Amarelo);
                }
            }
            if (lugarMeu == 1) ITMSons.Fanfarra();
        }

        void Celula(float x, float y, string s, Color c)
        {
            var t = ITMUI.Txt(palcoRes, "C", s, 32, c, TextAnchor.MiddleCenter);
            ITMUI.PosC(t.rectTransform, x, y, 200, 80); ITMUI.Contorno(t, ITMUI.AzulEscuro, 3f);
        }

        static string Destaques(List<ITMJogadorOnline> l)
        {
            ITMJogadorOnline cert = null, saco = null, volta = null;
            foreach (var j in l)
            {
                if (j.acertos > 0 && (cert == null || j.acertos > cert.acertos)) cert = j;
                if (j.atingido > 0 && (saco == null || j.atingido > saco.atingido)) saco = j;
                if (j.melhorVolta > 0f && (volta == null || j.melhorVolta < volta.melhorVolta)) volta = j;
            }
            var p = new List<string>();
            if (volta != null) p.Add("MELHOR VOLTA: <color=#FFD23F>" + volta.nome + "</color> (" + ITMProgresso.Tempo(volta.melhorVolta) + ")");
            if (cert != null) p.Add("MAIS CERTEIRO: <color=#FFD23F>" + cert.nome + "</color> (" + cert.acertos + ")");
            if (saco != null) p.Add("SACO DE PANCADA: <color=#FF9F9F>" + saco.nome + "</color> (" + saco.atingido + ")");
            return p.Count > 0 ? string.Join("   ·   ", p.ToArray()) : "CORRIDA LIMPA: NINGUÉM ACERTOU EM NINGUÉM!";
        }

        void Votar(int v)
        {
            votei = true;
            ITMOnline.Votar(v);
            if (bRev != null) bRev.interactable = v != 0;
            if (bSala != null) bSala.interactable = v != 1;
        }

        string TextoVotos()
        {
            int resta = Mathf.Max(0, Mathf.CeilToInt((float)(ITMOnline.FimVotos - ITMOnlineRede.Tempo)));
            return "REVANCHE " + ITMOnline.VotosRevanche + "  ·  SALA " + ITMOnline.VotosSala + "  ·  decide-se em " + resta + " s" + (votei ? "" : "  ·  VOTA!");
        }
    }
}
