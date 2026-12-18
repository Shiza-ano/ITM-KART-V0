using UnityEngine;
using UnityEngine.SceneManagement;

namespace ITMJogo
{
    // V2.1l EVENTO DA SEMANA (pedido dos fãs do Angry Birds Go na simulação): todas as semanas um mapa, um modo e uma
    // REGRA ESPECIAL diferentes. A 1.ª vez que ficas no pódio (ou fazes 2 estrelas no apanha-fruta) nessa semana ganhas
    // 3 joias e 1 000 moedas. Abre-se no ecrã DESAFIOS (botão EVENTO DA SEMANA). O mapa do evento está aberto mesmo que
    // ainda não o tenhas desbloqueado na história.
    public static class ITMEventoSemana
    {
        public enum Regra { SoNatas, Turbos, Bombas, Insano, Ataques, Fruta }
        public struct Evento { public string nome, cena, texto; public ITMModo.Modo modo; public Regra regra; }

        public static readonly Evento[] Lista =
        {
            new Evento { nome = "NATAS À SOLTA", cena = "ITM_Porto", modo = ITMModo.Modo.Corrida, regra = Regra.SoNatas, texto = "Todas as caixas dão PASTEL DE NATA. Fica no pódio no Porto." },
            new Evento { nome = "SEMANA DO TURBO", cena = "ITM_CanyonAB", modo = ITMModo.Modo.Corrida, regra = Regra.Turbos, texto = "As caixas só dão TURBOS. Fica no pódio no Canyon A-B." },
            new Evento { nome = "CHUVA DE BOMBAS", cena = "ITM_Favela", modo = ITMModo.Modo.Corrida, regra = Regra.Bombas, texto = "As caixas só dão BOMBAS. Fica no pódio na Favela." },
            new Evento { nome = "BOTS INSANOS", cena = "ITM_Monaco", modo = ITMModo.Modo.Corrida, regra = Regra.Insano, texto = "Bots no INSANO. Fica no pódio no Mónaco." },
            new Evento { nome = "GUERRA TOTAL", cena = "ITM_Natal", modo = ITMModo.Modo.Corrida, regra = Regra.Ataques, texto = "As caixas só dão ATAQUES. Fica no pódio na Lapónia." },
            new Evento { nome = "FESTIVAL DA FRUTA", cena = "ITM_RioAB", modo = ITMModo.Modo.Fruta, regra = Regra.Fruta, texto = "Apanha-fruta no Rio A-B: faz 2 estrelas." },
            new Evento { nome = "NATAS NA CRIPTA", cena = "ITM_Espectro", modo = ITMModo.Modo.Corrida, regra = Regra.SoNatas, texto = "Todas as caixas dão PASTEL DE NATA. Fica no pódio no Espectro." },
            new Evento { nome = "TURBO NO GELO", cena = "ITM_Descida", modo = ITMModo.Modo.Corrida, regra = Regra.Turbos, texto = "As caixas só dão TURBOS. Fica no pódio na Descida dos Açores." },
            // REMAKE: eventos nos mapas novos
            new Evento { nome = "NATAS EM GAIA", cena = "ITM_CavesGaia", modo = ITMModo.Modo.Corrida, regra = Regra.SoNatas, texto = "Todas as caixas dão PASTEL DE NATA. Fica no pódio nas Caves de Gaia." },
            new Evento { nome = "NOITE NEON", cena = "ITM_NeoPorto", modo = ITMModo.Modo.Corrida, regra = Regra.Turbos, texto = "As caixas só dão TURBOS. Fica no pódio no Neo-Porto 2077." },
            new Evento { nome = "HORA DE PONTA", cena = "ITM_Paulista", modo = ITMModo.Modo.Corrida, regra = Regra.Insano, texto = "Bots no INSANO. Fica no pódio na Avenida Paulista." },
            new Evento { nome = "PROMOÇÃO NA 25", cena = "ITM_25Marco", modo = ITMModo.Modo.Corrida, regra = Regra.Bombas, texto = "As caixas só dão BOMBAS. Fica no pódio na 25 de Março." },
            new Evento { nome = "FRUTA NO TEMPLO", cena = "ITM_TemploAura", modo = ITMModo.Modo.Fruta, regra = Regra.Fruta, texto = "Apanha-fruta no Templo da Aura: faz 2 estrelas." },
            new Evento { nome = "GUERRA NA PONTE", cena = "ITM_Ponte25", modo = ITMModo.Modo.Corrida, regra = Regra.Ataques, texto = "As caixas só dão ATAQUES. Fica no pódio na Ponte 25 de Abril." },
            new Evento { nome = "DESCIDA DO EVERESTE", cena = "ITM_Evereste", modo = ITMModo.Modo.Corrida, regra = Regra.Turbos, texto = "As caixas só dão TURBOS. Fica no pódio no Monte Evereste." },
            new Evento { nome = "RIO DE LAVA", cena = "ITM_RioLava", modo = ITMModo.Modo.Corrida, regra = Regra.Ataques, texto = "As caixas só dão ATAQUES. Fica no pódio no Rio de Lava." },
        };

        public const int PremioJoias = 3, PremioMoedas = 1000;
        public static bool Ativo;   // a jogar o evento agora

        static int Semana { get { return (int)(System.DateTime.Now.Date - new System.DateTime(2026, 1, 5)).TotalDays / 7; } }
        public static Evento Atual { get { return Lista[((Semana % Lista.Length) + Lista.Length) % Lista.Length]; } }
        public static bool Feito { get { return PlayerPrefs.GetInt("ITM_EvSem_" + Semana, 0) == 1; } }
        public static int DiasAteAoProximo { get { int d = (int)(System.DateTime.Now.Date - new System.DateTime(2026, 1, 5)).TotalDays; return 7 - (d % 7); } }

        public static bool AplicaAqui { get { return Ativo && SceneManager.GetActiveScene().name == Atual.cena; } }

        // ITMItens.Sortear: as regras dos itens
        public static bool Item(out ITMItens.Item it)
        {
            it = ITMItens.Item.Nada;
            if (!AplicaAqui) return false;
            switch (Atual.regra)
            {
                case Regra.SoNatas: it = ITMItens.Item.Nata; return true;
                case Regra.Turbos: it = Random.value < 0.5f ? ITMItens.Item.TriploTurbo : ITMItens.Item.Turbo; return true;
                case Regra.Bombas: it = ITMItens.Item.Bomba; return true;
                case Regra.Ataques:
                    var a = new[] { ITMItens.Item.Bola, ITMItens.Item.Oleo, ITMItens.Item.Bomba, ITMItens.Item.Nata, ITMItens.Item.Picos, ITMItens.Item.Tornado };
                    it = a[Random.Range(0, a.Length)]; return true;
            }
            return false;
        }

        // ITMDificuldade.Atual
        public static bool Dificuldade(out int d) { d = 3; return AplicaAqui && Atual.regra == Regra.Insano; }

        // começar: vai à garagem (free play) e o JOGAR da garagem leva direto ao mapa do evento
        public static void Jogar()
        {
            var ev = Atual;
            int m = ITMMapas.Indice(ev.cena);
            if (m < 0 || !ITMMapas.Lista[m].Existe) { ITMAvisos.Mostrar("EVENTO DA SEMANA", "o mapa " + ev.cena + " ainda não foi criado no Unity", ITMUI.Vermelho); return; }
            Ativo = true;
            ITMHistoria.Sair(); ITMTacasAB.EventoAtivo = -1;
            PlayerPrefs.SetInt(ITMMultijogador.ChaveJogadores, 1);
            PlayerPrefs.SetString("ITM_Mapa", ev.cena);
            PlayerPrefs.Save();
            ITMModo.Atual = ev.modo;
            ITMSelecaoPersonagem.AbrirHistoriaAoEntrar = false;
            ITMSelecaoPersonagem.ComecarNaPartida = false;
            SceneManager.LoadScene(ITMSelecaoPersonagem.Cena);
        }

        // fim de uma corrida do evento (chamado com os desafios)
        public static void FimCorrida(ITMResultado r)
        {
            if (!AplicaAqui || r == null || r.jogador != 1 || Feito) return;
            bool ok = Atual.modo == ITMModo.Modo.Fruta ? r.lugar == 1 : r.lugar >= 1 && r.lugar <= 3;   // no apanha-fruta, lugar 1 = 2 ou 3 estrelas
            if (!ok) return;
            PlayerPrefs.SetInt("ITM_EvSem_" + Semana, 1);
            ITMLoja.Ganhar(PremioMoedas);
            ITMGemas.Ganhar(PremioJoias, "EVENTO DA SEMANA: " + Atual.nome);
            PlayerPrefs.Save();
        }

        // ------------------------------------------------------------ janela do evento (abre-se no ecrã DESAFIOS)
        public static void AbrirJanela()
        {
            Canvas cv;
            var palco = ITMUI.NovoCanvas("UI Evento Semana", 65, out cv);
            var esc = ITMUI.Img(palco, "Fundo", null, new Color(0.02f, 0.03f, 0.12f, 0.85f)); ITMUI.Encher(esc.rectTransform); esc.raycastTarget = true;
            var p = ITMUI.Img(palco, "Painel", "Sprites/painel", ITMUI.Hex("1a2170")); ITMUI.PosC(p.rectTransform, 960, 540, 1000, 620); ITMUI.Contorno(p, ITMUI.Amarelo, 6f);
            var ev = Atual;
            var t = ITMUI.Txt(p.transform, "T", "EVENTO DA SEMANA", 40, ITMUI.Amarelo, TextAnchor.MiddleCenter); ITMUI.Local(t.rectTransform, 0, 250, 900, 56); ITMUI.Contorno(t, ITMUI.AzulEscuro, 3f);
            var n = ITMUI.Txt(p.transform, "N", ev.nome, 64, Color.white, TextAnchor.MiddleCenter); ITMUI.Local(n.rectTransform, 0, 175, 900, 80); ITMUI.Contorno(n, ITMUI.AzulEscuro, 4f);
            int mi = ITMMapas.Indice(ev.cena);
            var foto = ITMUI.Img(p.transform, "Foto", mi >= 0 ? ITMMapas.Lista[mi].foto : null, Color.white); ITMUI.Local(foto.rectTransform, -250, 10, 400, 225); foto.preserveAspect = true;
            var tx = ITMUI.Txt(p.transform, "Tx", ev.texto + "\n\n<color=#FFD23F>PRÉMIO: " + PremioJoias + " JOIAS + " + PremioMoedas + " MOEDAS</color>\n<size=22>" + (Feito ? "<color=#3CC43A>JÁ GANHASTE O PRÉMIO DESTA SEMANA</color>" : "1 vez por semana") + " · novo evento daqui a " + DiasAteAoProximo + " dia(s)</size>", 28, Color.white, TextAnchor.MiddleLeft);
            ITMUI.Local(tx.rectTransform, 220, 10, 500, 260);
            var go = ITMUI.Botao(p.transform, "Jogar", "Sprites/hexagono", ITMUI.Hex("3cc43a"), "JOGAR", 44, Color.white, () => { Object.Destroy(cv.gameObject); Jogar(); });
            ITMUI.Local((RectTransform)go.transform, 180, -230, 320, 90);
            var f = ITMUI.Botao(p.transform, "Fechar", "Sprites/hexagono", ITMUI.Laranja, "FECHAR", 34, ITMUI.AzulEscuro, () => Object.Destroy(cv.gameObject));
            ITMUI.Local((RectTransform)f.transform, -180, -230, 300, 80);
        }
    }
}
